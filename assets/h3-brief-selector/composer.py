# -*- coding: utf-8 -*-
"""H3 限制级 Brief 选择器 — 纯函数式 brief 组装器。

没有模型，没有网络，没有第三方依赖：同一组选择永远得到同一段 brief。
所有文案都从 data/options.json 的同一份词表里取，前后端只有一个事实来源。
"""
from __future__ import annotations

import json
import hashlib
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent
SCHEMA_PATH = ROOT / "data" / "options.json"

TEXT_KEYS = ("title", "content", "reference", "assets", "must", "avoid", "note", "musicNote")
MULTI_KEY = "referenceFocus"


def load_schema() -> dict[str, Any]:
    """读唯一的词表；lru 用不到（只在启动与测试里调用十几次）。"""
    with SCHEMA_PATH.open("r", encoding="utf-8") as fh:
        return json.load(fh)


def _group_map(schema: dict[str, Any]) -> dict[str, dict[str, Any]]:
    return {g["key"]: g for g in schema["groups"]}


def option_values(group: dict[str, Any]) -> list[str]:
    if group["kind"] == "range":
        return [str(n) for n in range(int(group["min"]), int(group["max"]) + 1, int(group["step"]))]
    return [str(o["value"]) for o in group["options"]]


def default_values(schema: dict[str, Any]) -> dict[str, Any]:
    v: dict[str, Any] = {}
    for g in schema["groups"]:
        v[g["key"]] = g["default"]
    for k in TEXT_KEYS:
        v[k] = ""
    v[MULTI_KEY] = []
    return v


def normalize(values: dict[str, Any] | None, schema: dict[str, Any]) -> dict[str, Any]:
    """把任意客户端输入收敛成合法值。非法值抛 ValueError（路由层回 400）。"""
    if values is None:
        values = {}
    if not isinstance(values, dict):
        raise ValueError("values must be an object")
    out = default_values(schema)
    for g in schema["groups"]:
        k = g["key"]
        raw = values.get(k, out[k])
        if g["kind"] == "range":
            try:
                raw = int(raw)
            except (TypeError, ValueError):
                raise ValueError(f"invalid {k}")
            if raw < int(g["min"]) or raw > int(g["max"]):
                raise ValueError(f"{k} out of range")
            out[k] = raw
        else:
            raw = str(raw)
            if raw not in option_values(g):
                raise ValueError(f"invalid {k}")
            out[k] = raw
    for k in TEXT_KEYS:
        raw = values.get(k, "")
        if not isinstance(raw, str):
            raise ValueError(f"invalid {k}")
        if len(raw) > 20000:
            raise ValueError(f"{k} too long")
        out[k] = raw.strip()
    focus = values.get(MULTI_KEY, [])
    if not isinstance(focus, list) or any(not isinstance(x, str) for x in focus):
        raise ValueError("invalid referenceFocus")
    allowed = list(schema.get("focusOptions", []))
    out[MULTI_KEY] = [x for x in allowed if x in focus]  # 保序、去重、丢未知
    return out


def _label(schema: dict[str, Any], key: str, value: Any) -> str:
    g = _group_map(schema)[key]
    if g["kind"] == "range":
        return f"{value}{g['unit']}"
    for o in g["options"]:
        if str(o["value"]) == str(value):
            return o["label"]
    return str(value)


def _option(schema: dict[str, Any], key: str, value: Any) -> dict[str, Any]:
    g = _group_map(schema)[key]
    for o in g.get("options", []):
        if str(o["value"]) == str(value):
            return o
    return {}


# 限制级选择轴在 brief 里的写法（只在选了具体值、不是「由导演代选」时才落一行）
AXIS_FIELDS = [
    ("play", "主玩法"),
    ("overlay", "叠层"),
    ("scene", "场景"),
    ("theme", "主题"),
    ("persona", "人格"),
    ("wardrobe", "服装"),
    ("shot", "景别构图"),
    ("light", "光影"),
    ("pose", "姿势"),
    ("expression", "表情"),
    ("style", "风格"),
    ("nude", "裸露液体"),
    ("makeup", "妆容"),
    ("hair", "发型饰品"),
    ("detail", "瑕疵细节"),
    ("tattoo", "纹身标记"),
    ("props", "道具宠物"),
]


def _slug(title: str) -> str:
    s = "".join(ch for ch in title.strip() if ch not in '\\/:*?"<>|\r\n\t').strip()
    return s[:24] or "片名"


def compose(values: dict[str, Any], schema: dict[str, Any]) -> dict[str, Any]:
    """返回 {brief, charCount, facts, missing, warnings, score, fingerprint}。"""
    v = normalize(values, schema)
    lbl = schema["labels"]

    goal_label = _label(schema, "goal", v["goal"])
    tier_line = lbl["tierLine"][v["tier"]]
    mode_line = lbl["inputModeLine"][v["inputMode"]]
    needs = lbl["inputNeeds"][v["inputMode"]]
    heat_opt = _option(schema, "heat", v.get("heat", ""))

    missing: list[str] = []
    warnings: list[str] = []

    content = v["content"].strip()
    if not content:
        missing.append("content")
    assets = v["assets"].strip()
    if v["inputMode"] != "T2VA" and not assets:
        missing.append("assets")
        warnings.append(f"输入模式 {v['inputMode']} 需要素材：{needs}")

    # ——— 主段 ———
    lines: list[str] = []
    lines.append("请用 director-assistant 的流程并沿用《限制级创作大纲-可枚举清单》的口径，把下面这份限制级素材写成可直接投 H3 的 R18 视频提示词。")
    lines.append("")
    lines.append("【原文】")
    lines.append(content if content else "（在这里贴你的故事 / 剧本 / 分镜原文）")
    lines.append("")
    lines.append(f"【任务】{goal_label} — {lbl['goalScope'][v['goal']]}")
    if heat_opt:
        lines.append(f"【强度】{heat_opt['label']} — {heat_opt.get('desc', '')}")
    for axis_key, axis_title in AXIS_FIELDS:
        axis_val = v.get(axis_key)
        if axis_val is None:
            continue
        if (axis_key == "overlay" and axis_val == "none") or (axis_key != "overlay" and axis_val == "auto"):
            continue
        lines.append(f"【{axis_title}】{_label(schema, axis_key, axis_val)}")
    lines.append(f"【视觉档位】{tier_line}")
    lines.append(f"【规格】{v['duration']} 秒 · {v['aspect']} · {'无配乐' if v['music'] == 'none' else '有配乐'}")
    lines.append("【镜头设置】" + _shots_sentence(v["shots"]) + _angle_sentence(v["angle"]))
    lines.append(f"【输入模式】{mode_line}")

    if assets:
        lines.append(f"【素材】{assets}")
    elif v["inputMode"] == "T2VA":
        lines.append("【素材】无素材（纯文字）")
    else:
        lines.append(f"【素材】⚠ 待补：{needs}")

    # ——— 参考方向 ———
    ref = v["reference"].strip()
    focus = v["referenceFocus"]
    if ref:
        tail = f"；想学：{'、'.join(focus)}" if focus else "；想学什么你来定"
        lines.append(f"【参考方向】{ref}{tail}；其余你来定")
    else:
        lines.append("【参考方向】你来定（授权自主选择，不必再问我）")
        if focus:
            warnings.append("选了「想学」但没写参考片，已按「你来定」处理")
    if ref and not focus:
        warnings.append("给了参考但没勾「想学」：建议勾 1–2 项，或写「其余你来定」")

    # ——— 研究 / 交付 ———
    if v["research"] == "allow":
        lines.append("【研究】允许联网：按 scene-research 先核查参考、定向补查，并落实可对照的有效案例")
    else:
        lines.append("【研究】禁止联网：按研究受限流程处理，并如实标注证据范围")

    if v["deliver"] == "txt":
        lines.append(f"【交付】纯提示词 .txt：H3-{_slug(v['title'])}-版本.txt（UTF-8，正文只含提示词）；回复链接、实测字符数与简短参考来源 / 采用点")
    elif v["deliver"] == "chat":
        lines.append("【交付】直接在聊天正文交完整提示词，不建文件")
    else:
        lines.append("【交付】在聊天正文交中文分镜 + 提示词")

    if v["title"].strip():
        lines.append(f"【片名】{v['title'].strip()}")
    if v["must"].strip():
        lines.append(f"【必须保留】{v['must'].strip()}")
    if v["avoid"].strip():
        lines.append(f"【不要做】{v['avoid'].strip()}")
    if v["note"].strip():
        lines.append(f"【补充】{v['note'].strip()}")
    if v["music"] == "has" and v["musicNote"].strip():
        lines.append(f"【配乐要求】{v['musicNote'].strip()}")

    lines.append("")
    lines.append("以上设定已定好：直接按 director-assistant 的流程开工，不用再向我确认。")

    brief = "\n".join(lines)

    # ——— 就绪度 ———
    score = 100
    score -= 55 * (1 if "content" in missing else 0)
    score -= 20 * (1 if "assets" in missing else 0)
    score -= 5 * len(warnings)
    score = max(0, min(100, score))

    facts = [
        {"label": "任务", "value": goal_label},
        {"label": "强度", "value": str(v.get("heat", ""))},
        {"label": "档位", "value": tier_line.split("（")[0]},
        {"label": "时长", "value": f"{v['duration']} 秒"},
        {"label": "镜头", "value": "AI 自主" if v["shots"] == 0 else ("一镜到底" if v["shots"] == 1 else f"{v['shots']} 镜")},
        {"label": "角度", "value": "不指定" if v["angle"] == "auto" else f"{v['angle']}/5"},
        {"label": "模式", "value": v["inputMode"]},
    ]

    return {
        "brief": brief,
        "charCount": len(brief),
        "facts": facts,
        "missing": missing,
        "warnings": warnings,
        "score": score,
        "fingerprint": hashlib.sha1(
            json.dumps(v, ensure_ascii=False, sort_keys=True).encode("utf-8")
        ).hexdigest()[:8].upper(),
    }


def _shots_sentence(shots: int) -> str:
    if shots == 0:
        return "镜头数量 0：由 director-assistant 按故事与时长自主决定合理镜数（1–20）"
    if shots == 1:
        return "镜头数量 1：无切镜的一镜到底"
    return f"镜头数量 {shots}：严格 {shots} 镜"


def _angle_sentence(angle: Any) -> str:
    if angle == "auto":
        return "；角度夸张程度：不指定（按故事来）"
    return f"；角度夸张程度 {angle}/5"


def combination_count(schema: dict[str, Any]) -> int:
    """可枚举的参数组合数（不含自由文本）——给界面上的「组合空间」用。"""
    n = 1
    for g in schema["groups"]:
        if g["kind"] == "range":
            n *= (int(g["max"]) - int(g["min"])) // int(g.get("increment", 1)) + 1
        else:
            n *= len(g["options"])
    return n


def random_values(seed: int | None = None) -> dict[str, Any]:
    """「手气不错」：随机抽一套合法组合（文本字段不动）。"""
    import random

    schema = load_schema()
    rnd = random.Random(seed) if seed is not None else random

    out = default_values(schema)
    for g in schema["groups"]:
        if g["kind"] == "range":
            out[g["key"]] = rnd.randint(int(g["min"]), int(g["max"]))
        else:
            out[g["key"]] = str(rnd.choice(g["options"])["value"])
    return out
