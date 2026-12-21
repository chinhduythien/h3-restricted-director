# 工程记录 · H3 限制级 Brief 选择器 v2.0.1

v1.0.0 的骨架（零依赖、本地 HTTP、纯函数 composer、schema 驱动界面）原样保留；本轮把它换成限制级内核。

## 1. 本轮升级

- 词表来源：`../限制级创作大纲-可枚举清单.md`（上一轮枚举的结果）。逐条搬进 `data/options.json`，不凭记忆。
- 组数 10 → 28：`heat`(7 级)、`play`(43=auto+42)、`overlay`(7)、`scene`(25)、`theme`(40)、`persona`(101)、`wardrobe`(82)、`shot`(28)、`light`(9)、`pose`(47)、`expression`(38)、`style`(25)、`nude`(53)、`makeup`(35)、`hair`(21)、`detail`(28)、`tattoo`(56)、`props`(47)。全部 `select` 默认 `auto`（不落 brief）。
- 默认值改为：`heat=L5`、`tier=live`。
- `composer.py`：`_option()` 取选项对象；`AXIS_FIELDS` 17 个轴；compose 在【任务】后输出【强度】与已选轴；facts 加「强度」。未选 (auto) 不落行；overlay=none 不落行。
- `web/app.js`：新增 `renderSelect(g)`（原生 select）；renderGroup / readForm / syncForm 三个分派都加 select 分支。新 17 个组**零专属 JS**——全靠 schema。
- `app.py`：VERSION 2.0.0、APP_NAME「H3 限制级 Brief 选择器」、meta.counts 加 `combinationsText`（给 34 位数字的逗号串，JS 不再 toLocaleString 丢精度）。
- 静态文案、README、本文件、QA 同步到 v2。

## 2. 数字

- 组合数：**4,295,475,223,621,820,338,547,220,480,000,000**（= `composer.combination_count(schema)`；乘式见 options；不含自由文本）。
- `tools/bench.py` v2（2000 次）：total 118.9ms，avg 0.059 ms/brief，p50 0.052，p95 0.101，throughput 16,817 brief/s，charCount 616，score 100。
- unittest：19/19 OK。browser smoke：19/19 PASS。页面 group DOM 33 个（28 group +? 实际 `.group` 含 00 preset 与 5 段 container；检查 >10 通过）、`select.select-input` 17 个、`preset` 7 个。

## 3. 本轮堵掉的 Bug

1. **range 组 `step` 字段重名**：旧 JSON 同时用 `"step":"03"`（章节）和 `"step":1`（步长），`json.load` 只留 int；本轮重排章节号后 `combination_count` 的 `// int(g["step"])` 抛 TypeError。修：range 组加 `increment:1`，composer 用 `g.get("increment",1)`，app.js range 用 `g.increment || 1`。仍需 `g.step` 表示章节。
2. **默认 tier 改 live 后旧指纹测试失效**（a==c 的 `_sample(tier="live")`）：测试的 c 改 `cg3d`。这是测试误报，不是产品 bug。
3. **34 位组合数在左侧栏撑爆**：`.combo-box strong` 18px mono → 11.5px / word-break:break-all。
4. **旧 browser smoke 的 preset 名称「一镜到底」已不存在**：改找「01 展览系」并等「室内私密场景」；新增 select=17、default heat L5 的断言；preset 数 6→7。
5. 新 select 若未接分支会 fallback chips 崩：已补「renderGroup/readForm/syncForm」三分支；browser 19/19 证实。
6. `combinationsText` 防 JS `Number` 的 34 位整数精度丢失：页面的 combo 直接读该字符串。

## 4. 仍未变的约束

- 不引第三方依赖；不构建节点；全本地 loopback 127.0.0.1，无外网请求。
- `data/options.json` 是唯一事实来源：改词表只改 JSON，页面自动生成。
- `composer.compose` 纯函数；同输入同 fingerprint（sha1(...)[:8].upper()）。
- 原文必填 45 分→填到 100 的评分规则不变。
- 顺序：01 强度×玩法 → 02 场景×人物 → 03 镜头×身体 → 04 细节×素材 → 05 规格×交付。

## 5. v2.0.1 修补（主玩法中文注释）

- `data/options.json` 的 `play` 42 条（auto 除外）label 改为 `English — 中文名（家族）：一句话中文释义`，释义逐条照 `play-taxonomy.md` 原文，不再只写「（暴露与展示）」这类家族名；同条加 `desc` 字段保存释义。
- 新增 `SchemaTests.test_play_labels_carry_meaning`：42 条全部要有破折号后的中文名与释义。unit 20/20 OK，browser smoke 19/19 PASS。
