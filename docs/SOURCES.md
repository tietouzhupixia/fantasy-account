# 官方技术来源

框架相关决策只记录官方来源；新增重要 API 时继续追加。

- Streamlit 多页应用推荐使用 `st.Page` 与 `st.navigation`：https://docs.streamlit.io/develop/concepts/multipage-apps/page-and-navigation
- `st.navigation` API（当前文档 1.58.0）：https://docs.streamlit.io/develop/api-reference/navigation/st.navigation
- Community Cloud 文件布局与根目录启动：https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app/file-organization
- Community Cloud 依赖文件与 Python 版本一致性：https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app/app-dependencies
- Community Cloud 管理应用、Cloud logs、Analytics、自动随 GitHub 推送更新和休眠行为：https://docs.streamlit.io/deploy/streamlit-community-cloud/manage-your-app
- Streamlit Session State 跨重跑/多页共享，但绑定 WebSocket，不替代持久化存储：https://docs.streamlit.io/develop/api-reference/caching-and-state/st.session_state
- Streamlit AppTest 可切换页面、点击按钮并显式重新运行：https://docs.streamlit.io/develop/api-reference/app-testing/st.testing.v1.apptest
- Python 3.12 `sqlite3` 连接上下文管理器用于提交成功事务或回滚异常事务：https://docs.python.org/3.12/library/sqlite3.html#how-to-use-the-connection-context-manager
- Streamlit `st.rerun()` 会立即停止当前执行并从顶部重跑，用于领取后刷新按钮状态：https://docs.streamlit.io/develop/api-reference/execution-flow/st.rerun
