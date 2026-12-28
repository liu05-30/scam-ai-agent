# Coding Agent 指引

- 目標：路線 A S1–S6，保持 Python 3.11、uv、OpenAI compatible、FastMCP、ChromaDB，勿任意增加服務。
- 進入專案根目錄執行 uv sync --locked、uv run --locked pytest -q。
- 先理解 app/agent.py、app/rules.py、mcp_server/server.py。
- 不得移除 MCP 真實 subprocess 呼叫、步數限制、人工確認或引用校驗。
- 不得讀取或提交 .env；不得製造評估結果、個資、真實案件或 CI 綠燈。
- 變更評估規則需保留基線、同一份測題與實測輸出，更新 docs/EVAL.md。
- 更改依賴需更新 uv.lock、重跑測試；改動後先在本機驗證再提交。
