# Streamlit Community Cloud 部署、监控与回滚

本文件是 Task 4.2 的可执行清单。它准备发布，不替代用户在 Streamlit Community Cloud 的实际发布操作。

## 发布边界

- 当前工作区尚不是 Git 仓库；发布者必须先创建 GitHub 仓库并保留可回退的提交历史。
- 入口文件为仓库根目录的 `streamlit_app.py`，依赖为根目录的 `requirements.txt`，主题配置为 `.streamlit/config.toml`。
- Python 版本设为 3.12；`requirements.txt` 固定 `streamlit==1.58.0`。
- 不设置 secrets。不得上传 `.streamlit/secrets.toml`、本地 `data/` 数据库或任何个人信息。
- Community Cloud 本地 SQLite 仅适合作为可重置演示数据；不要向用户承诺云端进度永久保存。

## 发布前

- [x] 用户已确认 Task 4.1 的人工 UI/无障碍验收通过。
- [x] 自动化测试、编译检查和本地健康检查在 2026-07-13 通过。
- [x] 图片为仓库内原创 WebP，且有体积和尺寸自动检查。
- [x] `requirements.txt`、入口文件和 Streamlit 配置均位于官方支持的位置。
- [ ] 发布者已在 GitHub 创建私有或公开仓库，并确认 `.gitignore` 生效。
- [ ] 发布者已创建首个可回滚标签，例如 `v0.1.0`。

## 发布步骤（由用户执行）

1. 在 GitHub 仓库推送当前代码和文档，确认不含 `data/`、`.venv/` 和 secrets。
2. 打开 [Streamlit Community Cloud](https://share.streamlit.io/)，切换到与 GitHub 仓库所有者一致的 workspace。
3. 创建应用，选择仓库与目标分支，入口填写 `streamlit_app.py`，Python 选择 3.12。
4. 等待构建完成；如失败，优先在应用右下角 **Manage app → Cloud logs** 查看报错。
5. 打开应用 URL，完成发布后烟测：
   - 首页能加载；
   - 领取一次虚拟收入；
   - 购买一件商品，或对高价商品触发梦想支持后购买；
   - 收藏室显示购买结果；
   - 愿望替身能创建和更新状态。

## 发布后首小时监控

- 第 0、15、60 分钟查看 Cloud logs，确认无重复异常、导入失败或 SQLite 写入错误。
- 在 **Manage app → Analytics** 查看访问和错误迹象；用户反馈出现时记录时间、页面、复现步骤，不记录个人数据。
- 若页面出现 “Oh no.”、关键流程无法购买、商品图批量丢失，或用户数据被意外暴露，立即回滚。
- Cloud 应用无访问约 12 小时后可能休眠；首次唤醒变慢属于平台行为，应在产品说明中预期管理。

## 回滚方案

### 触发条件

- 应用无法启动或 Cloud logs 出现持续异常。
- “领取 → 结算 → 收藏”关键流程失败。
- 虚拟余额、购买记录出现不一致，或发现安全/隐私问题。

### 操作

1. 在 GitHub 将部署分支恢复到上一个已验证标签：创建回退分支，或执行 `git revert <有问题的提交>` 后推送。不要使用破坏性重写历史。
2. Community Cloud 会根据 GitHub 推送自动更新；在 Cloud logs 中等待新版本启动完成。
3. 对应用 URL 执行一次首页和关键流程烟测，确认 Cloud logs 安静。
4. 记录回滚时间、原因、回退提交和验证结果到 `docs/AI_WORKLOG.md`。

### 数据说明

本版本没有破坏性数据库迁移。Cloud 上的 SQLite 数据是可丢弃演示数据；代码回滚不会也不应承诺恢复其本地文件数据。

## 官方依据

- [Community Cloud 文件组织](https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app/file-organization)：Cloud 从仓库根目录运行应用，入口、`requirements.txt` 和 `.streamlit/config.toml` 的位置符合官方约定。
- [Community Cloud 依赖](https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app/app-dependencies)：Python 版本与依赖文件应明确；本项目无需 `packages.txt`。
- [管理应用](https://docs.streamlit.io/deploy/streamlit-community-cloud/manage-your-app)：Cloud logs、Analytics、自动随 GitHub 推送更新和休眠行为的操作依据。
