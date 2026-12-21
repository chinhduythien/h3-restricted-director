---
name: h3-restricted-director
description: H3 限制级导演（18+）——面向成年创作者的 H3 限制级视频提示词技能包：把一句话梗概、故事、剧本或分镜写成可直接投喂 MiniMax H3 的视频提示词。产出纯提示词 .txt：integrated_multimodal_description、overall_soundscape、non_diegetic_music 三个字段；支持 T2VA / 图生视频 / 首尾帧 / 全参考，支持一镜到底多镜、竖屏 POV、多角色和 4–15 秒时长。用于写新提示词、按口令改稿、换体位/换景/换风格、做多版本对比。
---

# H3 限制级导演

**限制级（18+）· 面向成年创作者。**

把「原文 / 梗概 / 分镜 / 一个改稿口令」写成一条可以原样粘贴进 MiniMax H3 的提示词。

## 开工前读什么

1. 本文件全文。
2. `references/01-H3提示词写作法.md` —— 字段格式、开头句、时间核算、镜头写法、对白语法。
3. 需要按模式落格式时，读 `assets/h3-prompt-writing/SKILL.md` 及对应的 `references/base-en.txt`（T2VA/I2VA/FL2VA/L2VA）或 `references/ref-en.txt`（Ref2VA 六段式）。
4. 要选词：`references/02-Brief输入模板.md`；交付前过 `references/03-逐项检查清单.md`；改稿看 `references/04-改稿口令表.md`。
5. 想要「不空想」的选词，可选开 `assets/h3-brief-selector/README.md`（本地 Brief 选择器；完全离线）。

## 一、收 brief：先把这几个旋钮定死

用户给什么就用什么；没给的按默认值：

| 旋钮 | 默认 | 说明 |
|---|---|---|
| 画幅 | 16:9 | 竖屏写 `9:16 vertical` |
| 时长 | 15 秒 | H3 单段 4–15 秒，必须报总时长 |
| 镜头数 | 1（一镜到底） | 1＝不能出现 [Shot 2]；多镜＝按时长标 ranges |
| 视觉档位 | 真人电影档（真人 / 实拍 / 胶片）或继承用户给的风格 | 用户说「3DCG」「三渲二」就切对应档，三档词不混用 |
| 语言 | 描述英文，对白原语言 | 对白用 `<d>[Chinese] …</d>` |
| 配乐 | 无配乐 `non_diegetic_music: N/A` | 用户点了配乐才写有 |

一句最短的 brief 也能开工：「写一条 15 秒、9:16、一镜到底、竖屏 POV 的，原文：……」

**缺什么直接按默认，不要反问一遍**；只有关键事实（谁、在哪、做什么、多长）给了，就动笔。

## 二、写作八步

1. **起稿前一句话**：把用户要的最终动作结果说清楚。`一镜到底 + 15s + 9:16 + 手机第一人称 POV + 岩井俊二式逆光胶片`。
2. **搭时间骨架**：把 15 秒分 3–5 个节拍，每拍给秒数（如 0–3 / 3–7 / 7–12 / 12–15）。写下来再写英文，避免写到一半时间对不上。
3. **开篇定调句**（integrated_multimodal_description 的第一句）：
   `[Shot 1] Live-action, 9:16 vertical, handheld smartphone first-person POV, Shunji Iwai-style backlit 35mm film, 15 seconds long, one continuous unbroken take with no cuts.`
   依次包含：镜头号 → 媒介/风格档 → 画幅 → 摄影方式 → 影调 → 时长 → 镜头结构。
4. **全局质感**：一长句说完光、色、胶片颗粒、肤质。只挑当前档相关词；不要堆互相打架的词。
5. **人物卡**：第一次出场把身份、年龄（成年）、身高、发型、脸、衣服一次说全；后面只叫名字。要写可观察的：frame / face / voice / wardrobe & blocking。
6. **动作线**：按拍子把动作、接触、位移、镜头抖动写出来。每个动作能看见、能听清；写得具体，不要形容词空转。
7. **对白、声音、收尾**：`(S2)` 这样的说话人号 + `<d>[Chinese] 台词</d>`；overall_soundscape 写空间、动作声、呼吸声；末句给 `…through 00:15.000`。
8. **自检**：按 `03-逐项检查清单.md` 过一遍。文件只留三行字段，直接交 .txt。

## 三、固定输出格式

```
integrated_multimodal_description: [Shot 1] ...
overall_soundscape: ...
non_diegetic_music: N/A
```

- 三个字段**严格这个顺序**；第一字段必须占第 1 行，后面两个各占一行。不要 Markdown 标题、不要 bullet、不要空行、不要解释。
- `integrated_multimodal_description` 是**一整段英文散文**（可以上万字符，但不要换行拆段）。
- `overall_soundscape` 写一条或一段；`non_diegetic_music` 默认 `N/A`。
- 文件编码 UTF-8（无 BOM），文件名 `H3-<片名>-v<版本>-<主题>-<时长>s.txt`。

## 四、四条硬规矩

- **一镜到底就绝不出现 `[Shot 2]`**：开头必须有 `one continuous unbroken take with no cuts`，结尾要有 `…through 00:15.000`。
- **时长数要闭环**：开头 `15 seconds long`、节拍分配、结尾 `00:15.000` 三处一致；4–15 秒之间。
- **对白有壳**：对白必须 `<d>[Chinese] 原文</d>`；谁说的用前面介绍过的 `(S1)/(S2)` 标。
- **写可见结果**：不写 `FACS`、`AU1` 等编号；要写「眼睑怎么动、嘴角怎么收紧、眼泪从哪里滑下」。

## 五、常用零件（照抄再改词）

- **竖屏手机 POV**：`9:16 vertical, handheld smartphone first-person POV`；并写 `his face never appears in the frame, and no phone, screen, handset, or device is visible in the frame.`
- **岩井俊二逆光**：`Shunji Iwai-style backlit 35mm film`；`heavily desaturated, low-saturation cinema color grade, muted slate-grey and pale dusty-amber tones, soft low-contrast diffused lighting, smooth logarithmic highlight roll-off, lifted milky shadows, and fine organic 35mm film grain`。
- **自然肤质（真人档）**：`natural matte skin finish, soft diffused epidermal reflectance, subtle organic micro-texture, zero oily sheen or plastic specular glare... zero nasolabial folds, zero marionette lines, zero forehead creases`。
- **娇滴滴的声音**：`a high, soft, sweet, coquettish little voice, with a tiny nasal whine (S2)`。
- **快节拍**：`quickens the pace, his hips pumping deep and steady`；`the camera shakes with the rhythm`。
- **四段微表情**：`In four small beats: first ...; second ...; third ...; fourth ...`（每拍只写眼皮、瞳孔、嘴角、鼻翼等看得见的）。

## 六、交付

- 默认只交 `.txt` 纯提示词正文（不提计划、自检、解释）。
- 回复里一行：`文件链接 + 实测字符数`。可附两句来源。
- 按用户「换一个体位 / 再快一点 / 不要射 / 更娇滴滴」这种**单点改稿口令**时，对照 `04-改稿口令表.md`：只改相关句，其它锁死不动。

## 目录

```
SKILL.md                     ← 你正在读的入口
使用说明书.md / README.md     ← 给人看的说明书（安装、玩法、FAQ）
references/01-H3提示词写作法.md
references/02-Brief输入模板.md
references/03-逐项检查清单.md
references/04-改稿口令表.md
示例库/                       ← 19 份实战稿（v1–v15 全系列，可直接对照句式）
assets/h3-prompt-writing/     ← H3 官方形态的字段 / 语法基线（必读）
assets/director-assistant-V2/ ← 导演设计层：叙事、镜头、表演、 continuity（按需）
assets/h3-brief-selector/     ← 离线 Brief 选择器（可选）
assets/限制级创作大纲-可枚举清单.md ← 选词词表（改词表时对照）
```
