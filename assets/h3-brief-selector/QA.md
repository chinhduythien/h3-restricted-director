# QA 记录 · H3 限制级 Brief 选择器 v2.0.1

## 2026-12-20 三次真点自检（tests/selfcheck_three.mjs）

- 01 展览系（L2 · 单人）→ 就绪度 100 · 874 字符 · exports/H3-雨夜天台·展览系L2-20261220-235504.txt · 截图 01-雨夜天台·展览系L2.png
- 02 手忙系（L5 · 单人）→ 就绪度 100 · 900 字符 · exports/H3-午后书房·手忙系L5-20261220-235506.txt · 截图 02-午后书房·手忙系L5.png
- 04 双人系（L6）→ 就绪度 100 · 852 字符 · exports/H3-酒店套房·双人系L6-20261220-235507.txt · 截图 03-酒店套房·双人系L6.png
- 流程：localStorage 清空 → 填原文 → 真点 preset 卡 → 填片名 → 真点「存到 exports」→ 截图；0 page exception。

## 2026-12-20 v2.0.1 修补复测

| 项 | 结果 |
|---|---|
| `python -m unittest tests.test_composer -q` | **20/20 OK**（含新增 `test_play_labels_carry_meaning`） |
| `node tests/browser_smoke.mjs` | **19/19 PASS**，0 page exception |
| `/api/meta` play 下拉 | 43 条，首条 `1. Controlled nude display — 受控裸体展示（暴露与展示）：主动摆好姿势把身体朝镜头展示：开腿坐、仰躺全身、站姿展示、背身回眸` |
| `/api/health` | version `2.0.1` |

## 2026-12-20 v2 升级后实测

| 项 | 结果 |
|---|---|
| `python -m unittest discover -s tests` | **19/19 OK**（Schema 8、Compose 7、HttpSmoke 4） |
| `node tests/browser_smoke.mjs` | **19/19 PASS**，0 page exception |
| `/api/health` | `{"ok":true,"app":"h3-brief-selector","version":"2.0.1","name":"H3 限制级 Brief 选择器"}` |
| `/api/meta` | groups 28（kind=select 17）、combinations 4,295,475,223,621,820,338,547,220,480,000,000 |
| `tools/bench.py` | avg 0.059ms, p50 0.052, p95 0.101, 16,817 brief/s |
| 浏览器 | 初始 score 45、combo 数字、heat 默认 L5、select 17、preset 7、原文→100、select play→brief 含【主玩法】、展览系 preset→含「室内私密场景」、音乐/ I2VA/ assets →100、dice 不崩、0 errors |
| 截图 | `tests/shot-live.png`（1600 窗口） |

## 回归点（v2 新增 / 改过）

- 页面 `.group` DOM 有 33 个容器（28 组 + 00 搭配 + 分段），`select.select-input` 17 个。
- `#comboCount` 文本为 `4,295,475,223,621,820,338,547,220,480,000,000`（`combinationsText`，勿让 JS Number 吃 34 位）。
- `heat` 默认 L5，`tier` 默认 live；`play`/其余 select 默认 auto 不落行；overlay 默认 none。
- `play` 选 `play05` 后 brief 出现 `【主玩法】`；点 01 展览系后 brief 出现 `室内私密场景`。
- composer 全量词表编译：`composer.load_schema()` → `composer.combination_count` = 4295475223621820338547220480000000；`random_values` 20 seed 都无 `error`。
- 旧指纹测试：默认 tier 已从 cg3d 改 live，故 sensitivity 对照改 `tier="cg3d"`；`_sample()` 默认仍 100 分。
- `combination_count` 改用 `increment`；`app.js` range input 用 `g.increment || 1`。

## 常驻故障排查

1. 双击没窗口 → `runtime-path.txt` 的 pythonw.exe 路径变了；改后重试。快捷方式从解压目录跑 `install_shortcut.vbs` 重建。
2. 端口 17321 占 → 自动找 17322+，地址在 `%LOCALAPPDATA%\H3BriefSelector\instance.json`。
3. 刷新不丢 → localStorage `h3-brief-selector.values.v1`；「全部重置」清空。
4. 日志 → `%LOCALAPPDATA%\H3BriefSelector\app.log`（512KB 轮转）。
5. 改词表：只改 `data/options.json` 并重启 app。旧 counts 若写死在测试里需同步改。
