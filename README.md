# H3 限制级导演

**把一句话梗概、故事、剧本或分镜，写成可以直接交给 MiniMax H3 的限制级（18+）视频提示词。**

[![Version](https://img.shields.io/badge/version-1.0.0-blue)](#)
[![Language](https://img.shields.io/badge/language-%E4%B8%AD%E6%96%87-brightgreen)](#)
[![License](https://img.shields.io/badge/license-MIT-green)](LICENSE)
[![Adult](https://img.shields.io/badge/adult-18%2B-critical)](#)

H3 限制级导演是一份面向成年创作者的**中文、可复用限制级（18+）Agent 技能包**：读 `SKILL.md` 就能开工。没有 API、没有依赖、不需要联网——会读本地文件的 AI 就能用。

> English: H3 Restricted Director is a Chinese-language, adult (18+) skill pack for turning a one-line premise into ready-to-paste MiniMax H3 video prompts. Start with [`SKILL.md`](SKILL.md).

> 内容范围：面向成年创作者的虚构创作，限制级（18+）。示例文本含成人向内容。

---

## 30 秒上手

1. 把本仓库下载/克隆到本地。
2. 把文件夹路径告诉能读本地文件的 AI：

   ```
   先读这个文件夹的 SKILL.md，然后按 H3 限制级导演 的写法写一条：
   原文：小旅馆的午后，白色蕾丝窗帘透进逆光，两个人一镜到底。
   时长：15 秒　画幅：9:16　镜头：1（一镜到底）　视觉档位：真人电影档
   ```

3. 拿到的交付物是一份 `.txt`，**只有三行字段**：

   ```text
   integrated_multimodal_description: [Shot 1] ...
   overall_soundscape: ...
   non_diegetic_music: N/A
   ```

**装成 DSH 技能**：把整个文件夹复制到 `%USERPROFILE%\.dsh\skills\h3-restricted-director\`，让 `SKILL.md` 直接位于该目录下即可。

**在 GitHub 上阅读**：从 [`使用说明书.md`](使用说明书.md) 开始看有目录的完整手册。

---

## 包里有什么

| 路径 | 是什么 |
|---|---|
| [`SKILL.md`](SKILL.md) | **入口**：AI 先读这个（`name: h3-restricted-director`） |
| [`使用说明书.md`](使用说明书.md) | 给人看：结构、四种用法、30 秒上手、FAQ |
| [`references/01-H3提示词写作法.md`](references/01-H3提示词写作法.md) | 主课：字段、句法、时间、镜头 |
| [`references/02-Brief输入模板.md`](references/02-Brief输入模板.md) | 填空式 Brief 模板 |
| [`references/03-逐项检查清单.md`](references/03-逐项检查清单.md) | 交稿前逐条打勾 |
| [`references/04-改稿口令表.md`](references/04-改稿口令表.md) | 「换一个体位」「更快」等改稿口令怎么改 |
| [`示例库/`](示例库/) | 19 份林小雨系列实战稿（v1–v15 + brief/来源） |
| [`assets/h3-prompt-writing/`](assets/h3-prompt-writing/) | H3 官方形态的字段 / 语法基线 |
| [`assets/director-assistant-V2/`](assets/director-assistant-V2/) | 导演设计层：叙事、分镜、表演、连续性 |
| [`assets/h3-brief-selector/`](assets/h3-brief-selector/) | 离线 Brief 选择器（Windows，可选） |
| [`assets/限制级创作大纲-可枚举清单.md`](assets/限制级创作大纲-可枚举清单.md) | 选词词表 |

---

## 核心写法（速览）

1. **三行输出**：`integrated_multimodal_description:` → `overall_soundscape:` → `non_diegetic_music: N/A`，严格这个顺序。
2. **第一句定调**：画幅 + 风格档 + 摄影方式 + 时长 + 镜头结构，例如
   `[Shot 1] Live-action, 9:16 vertical, handheld smartphone first-person POV, Shunji Iwai-style backlit 35mm film, 15 seconds long, one continuous unbroken take with no cuts.`
3. **一镜到底 = 全文只有 `[Shot 1]`**，写清 `one continuous unbroken take with no cuts`。
4. **时间闭环**：开头 `15 seconds long` → 节拍 → 结尾 `…through 00:15.000.`
5. **人物卡一次说全**：年龄（18+）、身高、发型、脸、衣服；之后只叫名字。四轴：Frame / Face / Voice / Wardrobe & blocking。
6. **写可拍的东西**：手在哪、膝盖怎么分、镜头怎么抖、床怎么响。写可见结果，不写 FACS 编号。

完整规则在 [`SKILL.md`](SKILL.md) 与 [`references/01-H3提示词写作法.md`](references/01-H3提示词写作法.md)。

---

## 四种用法

- **A · 直接指路**：把 `SKILL.md` 路径发给 AI，说「先读它」。
- **B · DSH 技能**：复制文件夹到 `%USERPROFILE%\.dsh\skills\h3-restricted-director\`，新会话里就能看到 `h3-restricted-director`。
- **C · Brief 选择器**：打开 `assets/h3-brief-selector/` 的本地小工具，一路点选生成 brief（详见该目录 README）。
- **D · 人肉照着写**：读 `references/01-H3提示词写作法.md`，按八步走，交稿前用 `03-逐项检查清单.md` 对。

---

## 文档地图

| 我想…… | 看这个 |
|---|---|
| 马上让 AI 干活 | [`SKILL.md`](SKILL.md) |
| 学写法 | [`references/01-H3提示词写作法.md`](references/01-H3提示词写作法.md) |
| 填 Brief | [`references/02-Brief输入模板.md`](references/02-Brief输入模板.md) |
| 检查能不能交 | [`references/03-逐项检查清单.md`](references/03-逐项检查清单.md) |
| 按一句话口令改稿 | [`references/04-改稿口令表.md`](references/04-改稿口令表.md) |
| 看真实范文 | [`示例库/`](示例库/) |
| 装/看 FAQ | [`使用说明书.md`](使用说明书.md) |

---

## 版本

- 当前：**v1.0.0** · 2026-12-21
- 变更记录：[`CHANGELOG.md`](CHANGELOG.md)
- 许可证：[`LICENSE`](LICENSE)（MIT）
