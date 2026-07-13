# AI 工作日志（只追加，不重写历史）

每次会话结束前追加记录。格式：日期时间、执行者、目标、改动、验证、遗留/下一步。

## 2026-07-13 — Codex /root

- 目标：理解解压消费模拟器需求，建立项目骨架和可跨 AI 交接的规则体系。
- 使用 skills：`spec-driven-development`、`planning-and-task-breakdown`、`incremental-implementation`、`frontend-ui-engineering`、`test-driven-development`、`source-driven-development`、`shipping-and-launch`。
- 已完成：规格、阶段计划、依赖图、AI 读写规则、环境与来源文档框架。
- 工具注意：规划 skill 引用的 Definition of Done 文件在本机缺失，已用仓库级验收规则补足。
- 验证：待最小应用落地后补充。
- 下一步：完成 Task 0.2，建立环境并运行测试/编译/启动烟测。

### 本次续记

- 新增：Python 3.12.13 `.venv`、Streamlit 1.58.0、pytest 8.4.2。
- 新增：`streamlit_app.py`、`app_pages/` 5 个页面、`src/` 领域骨架、32 件原创商品、6 个测试。
- TDD 记录：测试先因缺少 `src` 失败；实现后 AppTest 揭示重复 URL；新增回归测试再次失败；改为文件页并声明唯一 URL 后通过。
- 验证：`pytest -q` 为 6 passed；compileall 通过；本地 `/_stcore/health` 返回 `ok`。
- 完成：Task 0.2 与 Checkpoint 0。
- 下一步：Task 1.1，先写每日收入领域规则的失败测试。

## 2026-07-13 — Codex /root（心动商品与图片要求）

- 目标：确认所有正式商品需要图片，增加“喜欢的人的抱抱、亲亲”等高价心动商品。
- 使用 skills：`spec-driven-development`、`planning-and-task-breakdown`、`incremental-implementation`、`frontend-ui-engineering`、`test-driven-development`、`imagegen`。
- 规格变化：正式商城每件商品必须有仓库内原创图片和替代文本；缺图占位不得算完成。图片统一在 Task 2.1 生成和接入。
- TDD：先增加心动收藏数量、名称和最低价测试，确认 0 件导致失败，再加入 6 件商品使其通过。
- 商品：抱抱 ¥8,888,888；亲亲 ¥18,888,888；系列最高价 ¥188,888,888。总目录由 32 件增至 38 件。
- 验证：`pytest -q` 为 7 passed；compileall 通过。
- 下一步：继续 Task 1.1；Task 2.1 使用 imagegen 生产原创商品图，禁止抓取未授权网图。

## 2026-07-13 — Codex /root（Task 1.1 每日收入领域逻辑）

- 目标：完成随机收入、金额校验、同日限领和可注入随机源。
- 使用 skills：`planning-and-task-breakdown`、`incremental-implementation`、`test-driven-development`。
- TDD RED：新增 `tests/test_income.py` 后因 `src.income` 不存在而失败。
- GREEN：新增 `IncomeItem`、`IncomeClaim`、`AlreadyClaimedError`、12 种奖金池及领取函数。
- 规则：基础工资固定存在；每日随机 2–4 项不重复奖金；所有金额为正整数；总额由明细计算；固定随机种子可复现；同日二次领取抛出中文错误。
- 验证：收入专项 5 passed；全套 `pytest -q` 为 12 passed；compileall 通过。
- 完成：Task 1.1。
- 下一步：Task 1.2，先以集成测试定义 SQLite 事务和余额更新，再接工资页面。

## 2026-07-13 — Codex /root（Task 1.2 收入页面与持久化）

- 目标：收入记录、余额和同日锁跨应用重启持久化，并启用工资到账页面。
- 使用 skills：`incremental-implementation`、`test-driven-development`、`frontend-ui-engineering`、`source-driven-development`。
- 官方依据：Streamlit Session State 不替代持久化；AppTest 支持切页/点击/重跑；SQLite 连接上下文负责事务提交与异常回滚；`st.rerun` 用于领取后刷新按钮状态。来源已写入 `docs/SOURCES.md`。
- TDD RED 1：`src.storage` 缺失导致集成测试收集失败；GREEN 后 3 个存储测试通过。
- TDD RED 2：工资页仍是禁用骨架按钮且无稳定 key；GREEN 后 AppTest 验证点击、到账通知、禁用状态及重启锁定。
- 新增：`src/storage.py`、`src/runtime.py`、`tests/test_storage.py`、`tests/test_salary_page.py`。
- 修改：首页读取持久化余额；工资页显示收入表、总收入、虚拟余额、幻想银行娱乐通知和庆祝反馈。
- 验证：全套 `pytest -q` 为 16 passed；compileall 通过；本地健康端点返回 `ok`。
- 完成：Task 1.2 与 Checkpoint 1。
- 下一步：Task 2.1，从图片契约与资产完整性失败测试开始，再用 imagegen 生成原创商品图。

## 2026-07-13 — Codex /root（Task 2.1 商城浏览与原创商品图）

- 目标：为 38 件商品提供本地原创图片、替代文本、商城图片卡片及组合筛选。
- 使用 skills：`imagegen`、`incremental-implementation`、`frontend-ui-engineering`、`test-driven-development`。
- TDD RED 1：`Product` 没有图片路径，随后目录测试确认 `digital-01` 缺图。
- GREEN 1：为 `Product`/目录增加 `image_path`、`image_alt`；用 imagegen 生成 6 张分类图集，裁切为 `assets/products/` 下 38 张 WebP。
- TDD RED 2：商城缺少稳定筛选控件；GREEN 后 AppTest 验证心动收藏筛选与“抱抱”关键词组合后只显示目标商品。
- 视觉决定：统一使用墨绿、米白、琥珀色的温暖杂志插画；心动收藏采用匿名/象征场景，不使用可识别真人；无品牌、文字或水印。
- 新增文档：`docs/ASSETS.md` 记录资产来源和后续规则。
- 验证：全套 `pytest -q` 为 18 passed；compileall 通过；本地健康端点返回 `ok`。
- 完成：Task 2.1。
- 下一步：Task 2.2，从购物车规则与 SQLite 原子结算失败测试开始。

## 2026-07-13 — Codex /root（Task 2.2 购物车与原子结算）

- 目标：加入购物车、合并数量、余额校验、原子结算和购买记录。
- 使用 skills：`incremental-implementation`、`test-driven-development`、`frontend-ui-engineering`、`source-driven-development`。
- 官方依据：Python 3.12 `sqlite3` 的参数绑定和连接事务；SQLite 文档指出插入需提交，项目使用同一连接上下文保证完整提交或回滚。来源见 `docs/SOURCES.md`。
- TDD RED：购物车模块和结算接口缺失，测试收集失败。
- GREEN：新增 `src/cart.py`，并在 SQLite 中添加 `checkouts` 与 `purchases` 表；结算中先检查余额，随后在一个事务内写入结算单、购买行、余额扣减。
- 幂等：`checkout_id` 为主键，重复调用同一 ID 返回原收据且不会再次扣余额。
- UI：商品卡可加车；购物车显示数量、明细、小计和合计；成功结算后清空购物车并显示反馈；余额不足显示错误。
- 验证：购物车/结算单测 5 passed，商城端到端 AppTest 通过；全套 `pytest -q` 为 24 passed；compileall 和健康端点通过。
- 完成：Task 2.2。
- 下一步：Task 2.3 收藏室，从已购商品统计和分类展示的失败测试开始。

## 2026-07-13 — Codex /root（Task 2.3 收藏室）

- 目标：将购买记录变为有展示感的分类收藏室，并统一首页资产统计。
- 使用 skills：`incremental-implementation`、`test-driven-development`、`frontend-ui-engineering`。
- TDD RED：`src.collection` 缺失，收藏逻辑测试无法导入。
- GREEN：新增收藏模型、房间分组和汇总；数码→数码仓库、汽车→车库、房产→房产馆、精神/离谱→奇怪藏品、心动→心动收藏馆。
- 修改：`Profile` 直接统计购买表中的收藏数量和总价值；收藏页显示空状态或每个房间的图片、数量、买入单价、收藏价值及全局完成度。
- 验证：收藏逻辑/页面测试 3 passed；全套 `pytest -q` 为 27 passed；compileall 和健康端点通过。
- 完成：Task 2.3 与 Checkpoint 2。
- 遗留：购买时间需要数据库 schema 变更，受 `AGENTS.md` 的“先询问”规则约束，未自行增加。
- 下一步：Task 3.1 现实愿望替身；开始数据库变更前需征求用户许可。

## 2026-07-13 — Codex /root（Task 3.1 现实愿望替身）

- 授权：用户在上一轮“下一步”确认后，视为允许新增愿望替身数据库表。
- 目标：添加现实愿望、生成虚拟版本、持久化并支持反思状态流转。
- 使用 skills：`spec-driven-development`、`planning-and-task-breakdown`、`incremental-implementation`、`test-driven-development`、`frontend-ui-engineering`、`source-driven-development`。
- TDD RED：`src.wishes` 缺失导致导入失败。
- GREEN：新增愿望领域模型/校验、`wishlist_substitutes` 表、持久化方法和页面。
- 状态：初始“已虚拟拥有”；可更新为“还想买、欲望已消失、加入现实愿望清单、已经现实购买、其实根本不需要”。
- 安全边界：现实价格只保存为参考，不扣虚拟余额、不生成购买记录、不触发真实交易。
- 验证：愿望专项与页面测试 5 passed；全套 `pytest -q` 为 32 passed；compileall 和健康端点通过。
- 完成：Task 3.1。
- 下一步：Task 3.2 成就与每日任务；若需要新表，先征求用户许可。

## 2026-07-13 — Codex /root（Task 3.2 成就与每日任务）

- 授权：用户询问剩余步骤并要求开始下一步，视为允许本任务新增奖励账本表。
- 目标：实现行为触发、一次性奖励的基础成就和每日任务。
- 使用 skills：`spec-driven-development`、`planning-and-task-breakdown`、`incremental-implementation`、`test-driven-development`、`frontend-ui-engineering`。
- TDD RED：缺少 `evaluate_achievements` 与 `complete_daily_task`，3 个奖励测试失败。
- GREEN：新增成就解锁表与每日奖励表；唯一键确保成就仅一次、每日任务仅当天一次。奖励只增加虚拟余额。
- 行为：首次领取、首次购买、购买精神服务解锁成就；领取工资、查看收藏室、购买精神服务完成每日任务。首页显示进度和已解锁成就。
- 验证：奖励专项 3 passed；全套 `pytest -q` 为 35 passed；compileall 与健康端点通过。
- 完成：Task 3.2 与 Checkpoint 3。
- 下一步：Task 4.1 UI、无障碍、性能检查；随后 Task 4.2 上线准备。

## 2026-07-13 — Codex /root（Task 4.1 UI、无障碍、性能：自动化部分）

- 目标：收紧全页基础可用性，验证原创商品图的体积与规格，并为人工视觉验收留下可追踪清单。
- 使用 skills：`incremental-implementation`、`test-driven-development`、`frontend-ui-engineering`。
- TDD RED：`shared_styles` 尚不存在，质量测试无法导入；GREEN 后共享样式提供可见 `:focus-visible` 焦点和窄屏布局规则。
- 新增：`tests/test_quality.py`，检查商品 WebP、512×512 尺寸、单张 120KB 上限及五个 Streamlit 页面独立烟测；新增 `docs/QUALITY_CHECKLIST.md`。
- 修改：`src/ui.py` 提供全局可访问性样式，`streamlit_app.py` 在导航前统一应用。
- 验证：全套 `pytest -q` → 38 passed；`python -m compileall -q streamlit_app.py src app_pages scripts` → 通过；本地 `/_stcore/health` → `ok`。
- 遗留：当前执行环境没有浏览器视觉/屏幕阅读器工具，320px、768px、1024px、1440px 和真实手机的人工作业仍待完成；故 Task 4.1 未勾选，Task 4.2 不得启动。
- 下一步：按 `docs/QUALITY_CHECKLIST.md` 完成人工验收，记录结果后再进入 Task 4.2。

## 2026-07-13 — Codex /root（Task 4.1a/4.1b 花得爽购物体验）

- 需求变化：用户要求购物车可取消已选商品；余额不足不能只给惩罚式提示，需提供梦想补贴、随机奖金、未来借款和世界首富模式。
- 使用 skills：`spec-driven-development`、`planning-and-task-breakdown`、`incremental-implementation`、`test-driven-development`、`frontend-ui-engineering`。
- 规格与计划：先更新 `docs/SPEC.md` 和 `docs/IMPLEMENTATION_PLAN.md`；未新增生产依赖、未改变数据库 schema。
- TDD RED 1：购物车缺少 `remove_product_from_cart`；GREEN 后数量递减，归零即删除。
- TDD RED 2：商城高价商品结算仍只有旧余额不足提示；GREEN 后展示四种梦想支持按钮。
- 新增：`src/dream_support.py`，以可注入随机源计算补贴；`tests/test_dream_support.py`。
- 修改：`src/storage.py` 增加受校验的虚拟余额入账方法；商城将支持金额持久化到既有 `profile` 余额，不创建债务或支持历史；购物车每一行增加“移除一件”。
- 验证：相关测试 13 passed；全套 `pytest -q` → 45 passed；`python -m compileall -q streamlit_app.py src app_pages scripts` → 通过；本地 `/_stcore/health` → `ok`。
- 下一步：完成 `docs/QUALITY_CHECKLIST.md` 的人工浏览器/手机验收，随后再启动 Task 4.2。

## 2026-07-13 — Codex /root（Task 4.2 部署与回滚准备）

- 授权与状态：用户确认 Task 4.1 人工验收通过；用户未授权执行真实部署，因此仅准备发布材料。
- 使用 skills：`shipping-and-launch`、`source-driven-development`。
- 官方依据：重新核对 Community Cloud 的根目录执行与文件布局、`requirements.txt`/Python 版本要求、Cloud logs/Analytics、自动更新与休眠行为；来源见 `docs/SOURCES.md`。
- 新增：`docs/DEPLOYMENT.md`，包含 GitHub/Cloud 发布步骤、首小时监控、触发条件与非破坏性 Git 回滚方案。
- 修改：`README.md` 更新为当前功能、本地运行、Cloud 发布和 SQLite 数据限制；状态、计划和来源已同步。
- 验证：`pip check` → No broken requirements found；全套 `pytest -q` → 45 passed；`python -m compileall -q streamlit_app.py src app_pages scripts` → 通过；本地 `/_stcore/health` → `ok`。
- 遗留：本工作区尚无 Git 仓库，且 Community Cloud 应用尚未创建；因此不能声称云端构建或回滚已验证。
- 下一步：用户创建 GitHub 仓库和 `v0.1.0` 标签后，在 Community Cloud 创建应用并按 `docs/DEPLOYMENT.md` 完成发布后烟测与监控。
