# AI 协作总规则

本文件对仓库根目录及全部子目录生效。任何 AI 或开发者开始工作前，必须按顺序阅读：

1. `AGENTS.md`
2. `docs/PROJECT_STATUS.md`
3. `docs/SPEC.md`
4. `docs/IMPLEMENTATION_PLAN.md`
5. `docs/AI_WORKLOG.md` 最近一条记录
6. 与当前任务相关的源码和测试

## 项目最终目标

交付一个可部署到 Streamlit Community Cloud 的中文解压消费模拟器。用户通过领取荒诞虚拟收入、购买现实或离谱商品、布置收藏室，在不花真钱的前提下获得消费爽感；同时通过“现实愿望替身”帮助用户观察并克制真实消费冲动。

## 强制工作流与 Skills

以下 skill 位于 `C:\Users\98533\.codex\skills\<skill-name>\SKILL.md`。开始对应工作前必须完整阅读其 `SKILL.md`：

1. 新功能或需求变化：`spec-driven-development`
2. 拆任务和排阶段：`planning-and-task-breakdown`
3. 多文件实现：`incremental-implementation`
4. 用户界面：`frontend-ui-engineering`
5. 逻辑、行为或缺陷修复：`test-driven-development`
6. Streamlit/Python API 决策：`source-driven-development`
7. 准备上线：`shipping-and-launch`

不得声称使用了未读取的 skill。若 skill 缺失或其引用文件缺失，记录在 `docs/AI_WORKLOG.md`，并采用项目现有规范继续。

## 每次工作的读写协议

开始前：

- 在 `docs/PROJECT_STATUS.md` 找到当前阶段、进行中任务和下一步。
- 确认 `docs/IMPLEMENTATION_PLAN.md` 中任务依赖已满足。
- 若需求或架构有变化，先更新 `docs/SPEC.md` 和计划，再改代码。
- 若存在不确定的第三方 API，先查官方文档，并把关键来源写入 `docs/SOURCES.md`。

实现时：

- 一次只完成一个小型垂直切片，保持应用可运行。
- 行为代码严格执行 RED → GREEN → REFACTOR；先运行测试确认失败，再写最小实现。
- 不提交密钥、用户隐私、真实银行信息或受版权保护的商品图。
- 不修改与当前任务无关的文件；不删除失败测试来“修复”构建。
- 数据模型、依赖、部署配置或范围发生实质变化时，先更新文档。

结束前（无论完成、部分完成或阻塞都必须执行）：

- 更新 `docs/PROJECT_STATUS.md`：阶段、任务状态、验证结果、明确下一步。
- 在 `docs/AI_WORKLOG.md` 追加一条记录：日期、执行者、做了什么、文件、命令结果、遗留问题。
- 更新 `docs/IMPLEMENTATION_PLAN.md` 中相应复选框；只有验收和验证都通过才能勾选。
- 运行与改动相称的测试；不得把“未运行”写成“通过”。
- 若用户可见行为变化，更新 `CHANGELOG.md`。

## 技术边界

- Python 3.12 为部署基线；本地环境见 `docs/ENVIRONMENT.md`。
- UI 使用 Streamlit，入口固定为 `streamlit_app.py`。
- 业务规则放在 `src/`，页面只负责编排和展示，避免把逻辑塞进页面脚本。
- MVP 本地持久化计划使用 SQLite；骨架阶段允许内存演示状态，但必须明确标记。
- 金额统一使用整数“元”，禁止浮点数金额。
- 商品名称与图片使用原创/自制素材；不暗示真实银行、品牌或投资收益。

## 权限边界

始终执行：输入校验、测试、格式化、更新状态和工作日志。

先询问用户：新增生产依赖、改变数据库结构、删除用户数据、修改最终目标、执行真实部署。

绝不执行：提交 secrets、伪造测试结果、使用真钱支付、冒充真实银行通知、未经许可抓取或使用有版权的商品图片。

