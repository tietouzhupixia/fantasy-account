# 项目环境

## 统一基线

- 部署 Python：3.12（Streamlit Community Cloud 高级设置中选择同版本）
- Web：Streamlit 1.58.x
- 测试：pytest 8.x
- 操作系统：本地 Windows PowerShell；部署 Linux
- 入口：仓库根目录 `streamlit_app.py`
- 当前本地环境：`.venv`，Python 3.12.13，已安装 `requirements-dev.txt`
- 创建环境所用解释器：Codex bundled Python（仅本机工具路径，不应写入应用代码）

## 第一次初始化（Windows PowerShell）

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements-dev.txt
```

若没有 Python 3.12，先安装 3.12；不要默默换版本。Cloud 与本地版本应保持一致。

当前机器没有 `py` 启动器，系统 `python.exe` 只是 Microsoft Store 占位符。现有 `.venv` 已可直接使用；若需重建，可用本机已安装的任意 Python 3.12 完成，不要依赖某个用户目录的绝对路径。

## 日常命令

```powershell
.\.venv\Scripts\Activate.ps1
streamlit run streamlit_app.py
pytest -q
python -m compileall streamlit_app.py src app_pages
```

## 环境规则

- `.venv/`、缓存、SQLite 运行数据不得提交。
- 生产依赖只写 `requirements.txt`；开发依赖写 `requirements-dev.txt`。
- 新增依赖前先询问，并在工作日志说明原因和官方来源。
- secrets 仅放 `.streamlit/secrets.toml`（已忽略），只提交示例文件。
- 从仓库根目录启动，保持本地与 Community Cloud 路径语义一致。
