# -*- coding: utf-8 -*-
"""H3 限制级 Brief 选择器 — 单进程本地 Web 后端。

启动：pythonw.exe app.py --launch（无窗口）
- 只监听 127.0.0.1；只读本目录的静态文件；没有外网请求。
- 单实例：第二次双击只把已有页面重新拉到前台。
- 退出：页面右上角「退出」→ POST /api/shutdown。
"""
from __future__ import annotations

import argparse
import json
import logging
import os
import shutil
import socket
import subprocess
import sys
import threading
import time
import urllib.request
import webbrowser
from logging.handlers import RotatingFileHandler
from pathlib import Path
from urllib.parse import urlparse

import composer

APP_ID = "h3-brief-selector"
APP_NAME = "H3 限制级 Brief 选择器"
VERSION = "2.0.1"
ROOT = Path(__file__).resolve().parent
WEB = ROOT / "web"
EXPORTS = ROOT / "exports"
STATE_DIR = Path(os.environ.get("LOCALAPPDATA") or Path.home()) / "H3BriefSelector"
STATE_FILE = STATE_DIR / "instance.json"
LOG_FILE = STATE_DIR / "app.log"
LOCK_FILE = STATE_DIR / "instance.lock"

log = logging.getLogger("h3-brief-selector")


# --------------------------------------------------------------------------- #
# 状态文件 / 单实例
# --------------------------------------------------------------------------- #
def _state_dir() -> None:
    STATE_DIR.mkdir(parents=True, exist_ok=True)


def _atomic_write(path: Path, text: str) -> None:
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(text, encoding="utf-8")
    os.replace(tmp, path)


def _read_state() -> dict | None:
    try:
        return json.loads(STATE_FILE.read_text(encoding="utf-8"))
    except Exception:
        return None


def _alive_url() -> str | None:
    st = _read_state()
    if not st:
        return None
    try:
        port = int(st.get("port", 0))
        with urllib.request.urlopen(
            f"http://127.0.0.1:{port}/api/health", timeout=0.8
        ) as r:
            d = json.loads(r.read().decode("utf-8"))
        if d.get("app") == APP_ID and d.get("ok"):
            return f"http://127.0.0.1:{port}/"
    except Exception:
        return None
    return None


def _try_lock():
    """Windows 文件锁；成功返回打开的文件对象（调用方须保留引用），失败返回 None。"""
    fh = open(LOCK_FILE, "a+b")
    try:
        import msvcrt

        fh.seek(0)
        msvcrt.locking(fh.fileno(), msvcrt.LK_NBLCK, 1)
        return fh
    except Exception:
        try:
            fh.close()
        except Exception:
            pass
        return None


def _find_app_browser() -> str | None:
    """找能开 --app 独立窗口的 Chromium 浏览器；找不到就退回系统浏览器标签。"""
    env = os.environ.get("H3_BRIEF_BROWSER")
    if env and Path(env).is_file():
        return env
    local = os.environ.get("LOCALAPPDATA", "")
    pf = os.environ.get("ProgramFiles", r"C:\Program Files")
    pf86 = os.environ.get("ProgramFiles(x86)", r"C:\Program Files (x86)")
    cand = [
        Path(local) / "Google/Chrome/Application/chrome.exe",
        Path(pf) / "Google/Chrome/Application/chrome.exe",
        Path(pf86) / "Google/Chrome/Application/chrome.exe",
        Path(pf86) / "Microsoft/Edge/Application/msedge.exe",
        Path(pf) / "Microsoft/Edge/Application/msedge.exe",
    ]
    for p in cand:
        if p.is_file():
            return str(p)
    for name in ("chrome", "msedge"):
        got = shutil.which(name)
        if got:
            return got
    return None


def open_browser(url: str) -> bool:
    """优先用 Chromium 的 --app 模式：只有一个窗口、没有地址栏，像独立软件。"""
    exe = _find_app_browser()
    if exe:
        try:
            subprocess.Popen(
                [exe, f"--app={url}", "--window-size=1600,1020", "--no-first-run", "--no-default-browser-check"],
                stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
            )
            return True
        except Exception:
            pass
    try:
        if webbrowser.open(url, new=2):
            return True
    except Exception:
        pass
    try:
        os.startfile(url)  # type: ignore[attr-defined]
        return True
    except Exception:
        pass
    try:
        import ctypes

        ctypes.windll.user32.MessageBoxW(0, f"请手动打开：\n{url}", APP_NAME, 0x40)
    except Exception:
        pass
    return False


# --------------------------------------------------------------------------- #
# HTTP
# --------------------------------------------------------------------------- #
def make_handler(schema: dict):
    from http.server import SimpleHTTPRequestHandler

    class Handler(SimpleHTTPRequestHandler):
        server_version = "H3BriefSelector/" + VERSION

        def __init__(self, *args, **kwargs):
            super().__init__(*args, directory=str(WEB), **kwargs)

        def log_message(self, fmt, *args):  # 只写文件，不污染窗口
            log.info("%s - %s", self.address_string(), fmt % args)

        def end_headers(self):
            self.send_header("X-Content-Type-Options", "nosniff")
            self.send_header("Referrer-Policy", "no-referrer")
            self.send_header(
                "Content-Security-Policy",
                "default-src 'self'; script-src 'self'; style-src 'self' 'unsafe-inline'; "
                "img-src 'self' data:; connect-src 'self'; base-uri 'none'; form-action 'none'",
            )
            super().end_headers()

        # ---- helpers ---------------------------------------------------- #
        def _json(self, code: int, obj: dict):
            data = json.dumps(obj, ensure_ascii=False).encode("utf-8")
            self.send_response(code)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(data)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            try:
                self.wfile.write(data)
            except (BrokenPipeError, ConnectionResetError):
                pass

        def _error(self, code: int, message: str):
            self._json(code, {"ok": False, "error": {"message": message}})

        def _body(self) -> dict:
            try:
                n = int(self.headers.get("Content-Length") or 0)
            except ValueError:
                raise ValueError("bad Content-Length")
            if n > 1_000_000:
                raise ValueError("payload too large")
            raw = self.rfile.read(n) if n else b"{}"
            try:
                obj = json.loads(raw.decode("utf-8"))
            except Exception:
                raise ValueError("body must be JSON")
            if not isinstance(obj, dict):
                raise ValueError("body must be a JSON object")
            return obj

        # ---- GET -------------------------------------------------------- #
        def do_GET(self):
            path = urlparse(self.path).path
            if path == "/api/health":
                return self._json(200, {"ok": True, "app": APP_ID, "version": VERSION, "name": APP_NAME})
            if path == "/api/meta":
                return self._json(200, {
                    "ok": True,
                    "app": schema["app"],
                    "groups": schema["groups"],
                    "focusOptions": schema.get("focusOptions", []),
                    "presets": schema.get("presets", []),
                    "labels": schema.get("labels", {}),
                    "counts": {
                        "combinations": composer.combination_count(schema),
                        "combinationsText": format(composer.combination_count(schema), ","),
                        "axes": len(schema["groups"]),
                    },
                })
            if path == "/api/library":
                return self._json(200, {"ok": True, "files": self._list_exports()})
            if path in ("/favicon.ico", "/favicon.svg"):
                p = WEB / "favicon.svg"
                if p.exists():
                    data = p.read_bytes()
                    self.send_response(200)
                    self.send_header("Content-Type", "image/svg+xml")
                    self.send_header("Content-Length", str(len(data)))
                    self.send_header("Cache-Control", "max-age=3600")
                    self.end_headers()
                    self.wfile.write(data)
                    return
            return super().do_GET()

        # ---- POST ------------------------------------------------------- #
        def do_POST(self):
            path = urlparse(self.path).path
            try:
                if path == "/api/compose":
                    body = self._body()
                    out = composer.compose(body.get("values", {}), schema)
                    out["ok"] = True
                    return self._json(200, out)
                if path == "/api/suggest":
                    body = self._body()
                    seed = body.get("seed")
                    seed = int(seed) if isinstance(seed, (int, float)) else None
                    return self._json(200, {"ok": True, "values": composer.random_values(seed)})
                if path == "/api/save":
                    return self._save(self._body())
                if path == "/api/shutdown":
                    self._json(200, {"ok": True, "bye": True})
                    t = threading.Timer(0.15, self.server.shutdown)
                    t.daemon = True
                    t.start()
                    return
                self._error(404, "unknown endpoint")
            except ValueError as e:
                self._error(400, str(e))
            except Exception as e:  # noqa: BLE001
                log.exception("api error %s", path)
                self._error(500, f"internal error: {e}")

        def _list_exports(self) -> list[dict]:
            try:
                files = sorted(EXPORTS.glob("*.txt"), key=lambda p: p.stat().st_mtime, reverse=True)[:50]
                return [{"name": p.name, "mtime": int(p.stat().st_mtime)} for p in files]
            except Exception:
                return []

        def _save(self, body: dict):
            values = body.get("values", {})
            out = composer.compose(values, schema)
            if out["missing"]:
                return self._error(400, "brief 还没写完整：还缺必填项")
            EXPORTS.mkdir(parents=True, exist_ok=True)
            ts = time.strftime("%Y%m%d-%H%M%S")
            safe = "".join(ch for ch in str(values.get("title", "")).strip() if ch not in '\\/:*?"<>|\r\n\t')[:24]
            name = f"H3-{safe or 'brief'}-{ts}.txt"
            p = EXPORTS / name
            i = 2
            while p.exists():
                p = EXPORTS / f"H3-{safe or 'brief'}-{ts}-{i}.txt"
                i += 1
            p.write_text(out["brief"], encoding="utf-8")
            return self._json(200, {"ok": True, "name": p.name, "path": str(p), "charCount": out["charCount"]})

        # 不实现 do_PUT / do_DELETE：405 由默认返回。
        def do_PUT(self):
            return self._error(405, "method not allowed")

    return Handler


# --------------------------------------------------------------------------- #
# 主程序
# --------------------------------------------------------------------------- #
def _pick_port(start: int = 17321) -> int:
    for p in range(start, start + 40):
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        try:
            s.bind(("127.0.0.1", p))
            return p
        except OSError:
            continue
        finally:
            s.close()
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    s.bind(("127.0.0.1", 0))
    p = s.getsockname()[1]
    s.close()
    return p


def _setup_logging(quiet: bool) -> None:
    _state_dir()
    log.setLevel(logging.INFO)
    h = RotatingFileHandler(LOG_FILE, maxBytes=512_000, backupCount=1, encoding="utf-8")
    h.setFormatter(logging.Formatter("%(asctime)s %(levelname)s %(message)s"))
    log.addHandler(h)
    if not quiet:
        print(f"[{APP_NAME}] {VERSION}")


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(add_help=True)
    ap.add_argument("--launch", action="store_true", help="打开浏览器（桌面快捷方式用）")
    ap.add_argument("--no-browser", action="store_true", help="不自动打开浏览器（测试用）")
    ap.add_argument("--port", type=int, default=17321)
    ap.add_argument("--quiet", action="store_true")
    args = ap.parse_args(argv)

    _setup_logging(args.quiet)

    # 已有实例：直接把它叫出来，不再起第二个服务器。
    url = _alive_url()
    if url and not args.no_browser:
        open_browser(url)
        return 0

    lock_fh = _try_lock()
    if lock_fh is None:
        # 另一个进程可能正处于启动中：最多等 4 秒，等它把 instance.json 写好。
        for _ in range(40):
            time.sleep(0.1)
            u = _alive_url()
            if u:
                if not args.no_browser:
                    open_browser(u)
                return 0
        lock_fh = _try_lock()
        if lock_fh is None:
            log.warning("lock busy, give up")
            return 1

    schema = composer.load_schema()
    port = args.port if args.port else _pick_port()
    try:
        from http.server import ThreadingHTTPServer

        class Server(ThreadingHTTPServer):
            daemon_threads = True
            allow_reuse_address = True

        httpd = Server(("127.0.0.1", port), make_handler(schema))
    except OSError:
        port = _pick_port(port + 1)
        httpd = Server(("127.0.0.1", port), make_handler(schema))

    url = f"http://127.0.0.1:{port}/"
    _atomic_write(STATE_FILE, json.dumps({"pid": os.getpid(), "port": port, "started": time.time()}, ensure_ascii=False))

    if not args.no_browser:
        threading.Timer(0.35, lambda: open_browser(url)).start()

    log.info("serving %s (pid %s)", url, os.getpid())
    if not args.quiet:
        print(f"serving {url} (pid {os.getpid()})", flush=True)

    try:
        httpd.serve_forever(poll_interval=0.25)
    except KeyboardInterrupt:
        pass
    finally:
        try:
            httpd.server_close()
        except Exception:
            pass
        st = _read_state()
        if st and st.get("pid") == os.getpid():
            try:
                STATE_FILE.unlink()
            except OSError:
                pass
        try:
            lock_fh.close()
        except Exception:
            pass
        log.info("bye")
    return 0


if __name__ == "__main__":
    sys.exit(main())
