# Brief 输入模板（复制这段，填了就发）

最短可用版：

```
用 H3 限制级导演 写一条 H3 提示词。
原文：<一句话梗概或一段故事>
时长：15 秒　画幅：9:16　镜头：1（一镜到底）　视觉档位：真人电影档
风格：岩井俊二式逆光胶片
```

—— 只要「原文」有，其它不写就用默认（16:9 / 15 秒 / 一镜到底 / 按原文定风格）。

完整版（想指定什么就留什么，不填的整行删掉）：

```
【原文】在这里贴梗概 / 剧本 / 分镜（必填）
【片名】林小雨·酒店逆光
【时长】15 秒（4–15）
【画幅】9:16 竖屏（或 16:9 横屏）
【镜头数】1 = 一镜到底；N = 严格 N 镜；0 = 你定
【视觉档位】真人电影档 / 3DCG 档 / 三渲二档
【风格】Shunji Iwai-style backlit 35mm film；重度去饱和、低对比、胶片颗粒
【场景】小旅馆，午后，白色蕾丝窗帘，逆光
【人物】林小雨：18 岁大一学生，150cm 娇小，黑双马尾+藏青缎带，圆脸圆眼；陈鑫：20 岁，高瘦
【服装】…
【必须保留】动作、台词、数字、朝向（原话照抄）
【不要做】不要切镜 / 不要出现手机 / 不要射 / …
【对白】中文台词（保留原语言）
【配乐】无
【补充】…
```

## 各轴怎么填（选填）

| 轴 | 可写的例子 |
|---|---|
| 时长 | 4 / 5 / 8 / 10 / 12 / 15 秒——H3 单段上限 15；要长就拆多段 |
| 画幅 | `9:16`（竖屏手机）、`16:9`（横屏）、`1:1`、`4:3`、`21:9` |
| 镜头数 | **1 = 一镜到底**（全文只有一个 `[Shot 1]`）；N=2,3…写 `At 00:02.400, the camera cuts to`；0=导演自动 |
| 景别 | extreme wide / wide / medium / medium close-up / close-up / extreme close-up |
| 角度 | eye level / low angle / high angle / bird's-eye / over-the-shoulder / POV |
| 运动 | static / push-in / pull-back / pan / tilt / orbit / tracking / handheld |
| 光 | backlit / rim light / soft window light / practical lamp / golden hour / overcast |
| 色 | heavily desaturated, low-saturation / muted slate-grey, pale dusty-amber / lifted milky shadows |
| 质感 | fine organic 35mm film grain / smooth logarithmic highlight roll-off / natural matte skin finish |
| 风格锚 | Shunji Iwai-style backlit 35mm film；单条就够，别堆一长串 |
| 拍法 | one continuous unbroken take with no cuts / handheld smartphone first-person POV |
| 声 | …；配乐留 `non_diegetic_music: N/A` |

## 改稿这样说（一句只改一件事）

- 「换一个体位，其它别动」→ 只换动作章，时间骨架、人物卡、风格锚不动。
- 「更快」「再快一点」→ 改速度短语和抽的频率，镜头抖跟上，不新加镜头。
- 「一镜到底」→ 去 `[Shot 2]` 以外所有 shot；开头换成 `one continuous unbroken take with no cuts`。
- 「不要射」→ 删全部射精句，改「持续动作到 00:15.000」。
- 「更娇滴滴」→ 改声线、语气词、小动作，不换骨架。
- 「把拍打换成揉胸」→ 把动作词逐句替换，其它不动。
- 「全裸」→ 改服装与身体描述，别改身份/场景。
- 「换成竖屏手机 POV」→ 改画幅、摄影方式和「脸不出镜、无手机」的禁句。

## 一句话原则

**一句话 brief 也能开工；不明确的按默认，不问第二遍。** 改稿时用户指哪儿改哪儿，别顺手换掉没被点名的东西。
