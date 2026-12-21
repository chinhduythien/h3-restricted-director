# -*- coding: utf-8 -*-
"""H3 限制级 Brief 选择器 —— 纯标准库单元测试 + HTTP 冒烟。

运行：python -m unittest discover -s tests -v
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
import time
import unittest
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import composer  # noqa: E402

SCHEMA = composer.load_schema()


def _sample(**over):
    v = composer.default_values(SCHEMA)
    v["content"] = "雨夜，天台。她攥着那封信，转身要走；他追上去，在楼梯口拉住她的手。"
    v.update(over)
    return v


class SchemaTests(unittest.TestCase):
    def test_every_group_is_unique_and_well_formed(self):
        keys = [g["key"] for g in SCHEMA["groups"]]
        self.assertEqual(len(keys), len(set(keys)))
        for g in SCHEMA["groups"]:
            self.assertIn(g["kind"], ("cards", "tiercards", "chips", "range", "select"))
            if g["kind"] != "range":
                vals = [str(o["value"]) for o in g["options"]]
                self.assertEqual(len(vals), len(set(vals)), g["key"])
                self.assertIn(str(g["default"]), vals, g["key"])
            else:
                self.assertLess(g["min"], g["max"])
                self.assertGreaterEqual(g["default"], g["min"])
                self.assertLessEqual(g["default"], g["max"])

    def test_defaults_are_valid_and_cover(self):
        v = composer.default_values(SCHEMA)
        out = composer.compose(v, SCHEMA)
        self.assertEqual(out["missing"], ["content"])
        self.assertEqual(out["score"], 45)
        self.assertIn("【原文】", out["brief"])

    def test_combination_count_is_the_public_one(self):
        self.assertEqual(composer.combination_count(SCHEMA), 4_295_475_223_621_820_338_547_220_480_000_000)
        self.assertGreater(len(SCHEMA["presets"]), 0)
        for p in SCHEMA["presets"]:
            self.assertEqual(len(p["name"]), len(p["name"].strip()))

    def test_all_presets_are_valid(self):
        for p in SCHEMA["presets"]:
            v = composer.default_values(SCHEMA)
            v.update(p["values"])
            composer.normalize(v, SCHEMA)  # 不应抛
            composer.compose(v, SCHEMA)

    def test_focus_options_are_unique(self):
        self.assertEqual(len(SCHEMA["focusOptions"]), len(set(SCHEMA["focusOptions"])))

    def test_restricted_axis_groups(self):
        keys = [g["key"] for g in SCHEMA["groups"]]
        for k in ("heat", "play", "overlay", "scene", "theme", "persona", "wardrobe",
                  "shot", "light", "pose", "expression", "style", "nude", "makeup",
                  "hair", "detail", "tattoo", "props"):
            self.assertIn(k, keys)
        by_key = {g["key"]: g for g in SCHEMA["groups"]}
        self.assertEqual(by_key["heat"]["default"], "L5")
        self.assertEqual(len(by_key["heat"]["options"]), 7)
        self.assertEqual(len(by_key["play"]["options"]), 43)
        self.assertEqual(by_key["overlay"]["default"], "none")
        self.assertEqual(by_key["tier"]["default"], "live")

    def test_restricted_axes_reach_the_brief(self):
        v = _sample(heat="L4", play="play05", overlay="rough", scene="scene01",
                    theme="theme01", persona="persona04", wardrobe="wardrobe28",
                    shot="shot01", light="light01", pose="pose01", expression="expression01",
                    style="style01", nude="nude01", makeup="makeup01", hair="hair01",
                    detail="detail01", tattoo="tattoo01", props="props01")
        out = composer.compose(v, SCHEMA)
        self.assertEqual(out["missing"], [])
        for s in ("【强度】", "【主玩法】", "【叠层】", "【场景】", "【主题】", "【人格】",
                  "【服装】", "【景别构图】", "【光影】", "【姿势】", "【表情】", "【风格】",
                  "【裸露液体】", "【妆容】", "【发型饰品】", "【瑕疵细节】", "【纹身标记】", "【道具宠物】"):
            self.assertIn(s, out["brief"])

    def test_play_labels_carry_meaning(self):
        play = next(g for g in SCHEMA["groups"] if g["key"] == "play")
        options = [o for o in play["options"] if o["value"] != "auto"]
        self.assertEqual(len(options), 42)
        for o in options:
            self.assertIn("—", o["label"])
            tail = o["label"].split("—", 1)[1].strip()
            self.assertIn("：", tail)
            self.assertGreaterEqual(len(tail), 10)
            self.assertTrue(o.get("desc"))
        self.assertIn("受控裸体展示", options[0]["label"])
        self.assertIn("暴露风险", options[-1]["label"])

    def test_auto_axes_stay_out_of_the_brief(self):
        out = composer.compose(_sample(), SCHEMA)
        self.assertNotIn("【主玩法】", out["brief"])
        self.assertNotIn("【叠层】", out["brief"])
        self.assertIn("【强度】", out["brief"])  # heat 永远是具体档位（默认 L5）


class ComposeTests(unittest.TestCase):
    def test_ready_brief_is_100(self):
        v = _sample(
            goal="new", tier="cg3d", duration=12, shots=2, angle="3", aspect="9:16",
            music="has", musicNote="低沉大提琴长音，随转折渐起。", inputMode="T2VA",
            research="allow", deliver="txt", reference="《花样年华》",
            referenceFocus=["运镜", "光色"], must="第 2 镜一定要有她甩手",
            avoid="不要加旁白", note="整体克制一点。", title="雨夜天台",
        )
        out = composer.compose(v, SCHEMA)
        self.assertEqual(out["missing"], [])
        self.assertEqual(out["warnings"], [])
        self.assertEqual(out["score"], 100)
        self.assertEqual(out["charCount"], len(out["brief"]))
        for s in ("【原文】", "【视觉档位】", "【规格】12 秒", "【镜头设置】镜头数量 2",
                  "【配乐要求】", "【必须保留】", "【不要做】", "【片名】雨夜天台"):
            self.assertIn(s, out["brief"])

    def test_validation(self):
        with self.assertRaises(ValueError):
            composer.compose(_sample(duration=99), SCHEMA)
        with self.assertRaises(ValueError):
            composer.compose(_sample(tier="nope"), SCHEMA)
        with self.assertRaises(ValueError):
            composer.compose(_sample(content=123), SCHEMA)
        # 未知的「想学」项按词表保序去重时丢掉，不报错
        self.assertEqual(composer.normalize(_sample(referenceFocus=["不存在"]), SCHEMA)["referenceFocus"], [])

    def test_missing_assets_for_image_modes(self):
        v = _sample(inputMode="I2VA")
        out = composer.compose(v, SCHEMA)
        self.assertIn("assets", out["missing"])
        v["assets"] = "图1 = 首帧"
        self.assertEqual(composer.compose(v, SCHEMA)["missing"], [])

    def test_empty_reference_with_focus_warns(self):
        w = composer.compose(_sample(referenceFocus=["运镜"]), SCHEMA)["warnings"]
        self.assertTrue(any("想学" in x for x in w))

    def test_fingerprint_is_stable_and_sensitive(self):
        a = composer.compose(_sample(), SCHEMA)["fingerprint"]
        b = composer.compose(_sample(), SCHEMA)["fingerprint"]
        c = composer.compose(_sample(tier="cg3d"), SCHEMA)["fingerprint"]
        self.assertEqual(a, b)
        self.assertNotEqual(a, c)
        self.assertEqual(len(a), 8)

    def test_random_values_valid(self):
        for seed in range(20):
            rv = composer.random_values(seed)
            out = composer.compose({**composer.default_values(SCHEMA), **rv, "content": "x"}, SCHEMA)
            self.assertNotIn("error", out)

    def test_normalize_dedups_focus(self):
        v = _sample(referenceFocus=["运镜", "运镜", "光色"])
        out = composer.normalize(v, SCHEMA)
        self.assertEqual(out["referenceFocus"], ["运镜", "光色"])


class HttpSmokeTests(unittest.TestCase):
    """真的起一个子进程 server，走 /api/* 的 happy path 和 400。"""

    @classmethod
    def setUpClass(cls):
        cls.port = 17499
        env = os.environ.copy()
        cls.tmp = Path(os.environ.get("TEMP", ".")) / f"h3bs-test-{os.getpid()}"
        cls.tmp.mkdir(parents=True, exist_ok=True)
        env["LOCALAPPDATA"] = str(cls.tmp)
        cls.proc = subprocess.Popen(
            [sys.executable, str(ROOT / "app.py"), "--no-browser", "--port", str(cls.port), "--quiet"],
            cwd=str(ROOT), env=env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
        )
        cls.base = f"http://127.0.0.1:{cls.port}"
        for _ in range(80):
            try:
                with urllib.request.urlopen(cls.base + "/api/health", timeout=0.4) as r:
                    if json.loads(r.read())["ok"]:
                        return
            except Exception:
                time.sleep(0.1)
        raise RuntimeError("server did not start")

    @classmethod
    def tearDownClass(cls):
        try:
            urllib.request.urlopen(urllib.request.Request(cls.base + "/api/shutdown", data=b"{}", headers={"Content-Type": "application/json"}), timeout=1)
        except Exception:
            pass
        try:
            cls.proc.wait(timeout=3)
        except Exception:
            cls.proc.kill()

    def _post(self, path, obj):
        req = urllib.request.Request(self.base + path, data=json.dumps(obj, ensure_ascii=False).encode("utf-8"), headers={"Content-Type": "application/json"})
        with urllib.request.urlopen(req, timeout=2) as r:
            return json.loads(r.read())

    def test_meta_has_labels(self):
        with urllib.request.urlopen(self.base + "/api/meta", timeout=2) as r:
            m = json.loads(r.read())
        self.assertTrue(m["ok"])
        self.assertIn("labels", m)
        self.assertIn("inputNeeds", m["labels"])
        self.assertEqual(m["counts"]["combinations"], 4_295_475_223_621_820_338_547_220_480_000_000)
        self.assertEqual(m["counts"]["combinationsText"], "4,295,475,223,621,820,338,547,220,480,000,000")

    def test_static_index(self):
        with urllib.request.urlopen(self.base + "/", timeout=2) as r:
            html = r.read().decode("utf-8")
        self.assertIn("briefForm", html)

    def test_compose_and_bad(self):
        out = self._post("/api/compose", {"values": _sample()})
        self.assertTrue(out["ok"])
        self.assertEqual(out["score"], 100)
        bad = urllib.request.Request(self.base + "/api/compose", data=b'{"values":{"duration":999}}', headers={"Content-Type": "application/json"})
        with self.assertRaises(urllib.error.HTTPError) as cm:
            urllib.request.urlopen(bad, timeout=2)
        self.assertEqual(cm.exception.code, 400)

    def test_save_and_library(self):
        out = self._post("/api/save", {"values": _sample()})
        self.assertTrue(out["ok"])
        p = Path(out["path"])
        try:
            self.assertTrue(p.exists())
            self.assertIn("【原文】", p.read_text(encoding="utf-8"))
            with urllib.request.urlopen(self.base + "/api/library", timeout=2) as r:
                names = [f["name"] for f in json.loads(r.read())["files"]]
            self.assertIn(out["name"], names)
        finally:
            try:
                p.unlink()
            except OSError:
                pass


if __name__ == "__main__":
    unittest.main(verbosity=2)
