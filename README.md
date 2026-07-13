# 下班后幻想账户

一个中文 Streamlit 解压消费模拟器：领取荒诞虚拟收入、购买原创幻想商品、布置收藏室，并用“现实愿望替身”观察真实消费冲动。

所有金额、收入、补贴和“幻想银行”文案均为虚构娱乐内容；不接入真实支付、借贷、投资或银行卡信息。

## 功能

- 每日虚拟工资与随机职场奖金
- 38 件带原创本地插画的幻想商品，含领导道歉、心动收藏和离谱商品
- 购物车、原子结算、收藏室、成就与每日任务
- 可逐件移除购物车商品；余额不足时可领取梦想补贴、随机奖金、未来借款或开启世界首富模式
- 现实愿望替身：只记录参考价，不会扣除虚拟余额

## 本地运行

需要 Python 3.12。

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements-dev.txt
streamlit run streamlit_app.py
```

测试与编译检查：

```powershell
pytest -q
python -m compileall -q streamlit_app.py src app_pages scripts
```

## 部署到 Streamlit Community Cloud

1. 将本目录放入 GitHub 仓库；不要提交 `.venv/`、`data/` 或 `.streamlit/secrets.toml`。
2. 在 Community Cloud 选择仓库、分支和入口文件 `streamlit_app.py`。
3. 使用 Python 3.12，确认根目录 `requirements.txt` 中固定了 `streamlit==1.58.0`。
4. 部署后完成一次“领取 → 加入商品 → 结算 → 收藏室”的烟测，并在 Cloud 日志中确认没有异常。

详细的上线、监控和回滚步骤见 [部署指南](docs/DEPLOYMENT.md)。

## 数据限制

MVP 使用本地 SQLite。Streamlit Community Cloud 的本地磁盘不应被视为永久用户数据存储：重启、重建或迁移后数据可能丢失。因此云端版本应作为可随时重置的单用户演示；如需保留真实用户进度，必须先选择外部持久化方案并获得用户授权。

## 协作与状态

开始开发前请阅读 [AGENTS.md](AGENTS.md)。当前进度在 [项目状态](docs/PROJECT_STATUS.md)，历史操作在 [AI 工作日志](docs/AI_WORKLOG.md)。
