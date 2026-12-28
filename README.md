# 企業智慧防詐騙與風險分析 AI Agent 平台

Enterprise AI Fraud Triage Agent｜路線 A｜教學用企業客服風險分流原型

客服人員接收疑似詐騙通報時，Agent 自主選擇工具，取得可疑訊號及知識庫引用，產出風險分流與安全處置建議。不是自動認定詐騙、金融決策或真實通報系統。所有知識與測題均為教學用自編資料。

## 1. 快速啟動（Windows PowerShell）

先將 ZIP 解壓至原專案（保留原有 .git 與 .env；覆蓋同名的專案程式與設定檔）。
在專案根目錄執行：

```powershell
uv sync --locked
if (!(Test-Path .env)) { Copy-Item .env.example .env }
notepad .env
```

在 [Google AI Studio](https://aistudio.google.com/apikey) 自行取得 Gemini API 金鑰，填入 .env。勿將金鑰貼在訊息、截圖、GitHub 或影片中。模型與額度視帳號供應；若預設模型不可用，依 [Gemini OpenAI compatibility](https://ai.google.dev/gemini-api/docs/openai) 與 AI Studio 可用模型清單更改 OPENAI_MODEL，須支援 Chat Completions 工具呼叫。亦支援其他 OpenAI 相容端點。API 可能產生費用，請先確認額度。

**一行啟動（S4）**：確認 Docker Desktop 已開啟、.env 存在後：

```powershell
docker compose up --build
```

開啟 http://localhost:8000 。使用合成案例進行 Demo；未設 API 金鑰時可勾選「離線規則模式」。此模式仍經真實 MCP 與 ChromaDB，但不是模型工具選擇的證據。停止服務：Ctrl+C，另執行 docker compose down。

CLI（清楚呈現工具及步數）：

```powershell
uv run --locked python -m app.cli "網購客服說重複扣款，要我操作ATM解除分期。" --output docs/evidence/live-demo.json
uv run --locked python -m app.cli --offline "抽獎中獎，要先匯款手續費"
uv run --locked python -m app.cli "主管要求緊急匯款" --ticket
```

工單命令在 CLI 顯示確切操作，輸入 YES 才寫入本機模擬工單；其他輸入一律拒絕。網頁不允許建立工單。無實際寄信、匯款、封鎖、對外通報等能力。

## 2. 架構圖

```mermaid
flowchart TD
  U[客服提交已去識別化訊息] --> A[自建 Agent Loop: 最多 6 輪]
  A <--> L[OpenAI 相容 LLM / Gemini]
  A --> R[本機 assess_risk v1/v2]
  A --> C[MCP Client: stdio]
  C <--> M[自建 FastMCP Server]
  M --> V[ChromaDB 向量檢索]
  V --> K[自編知識 KB01-KB10]
  A --> P{要求建立工單且人工確認?}
  P -->|是| T[本機模擬工單]
  P -->|否| D[拒絕執行]
  R --> A
  M --> A
  T --> A
  D --> A
  A --> O[風險、建議、可追溯引用、工具 trace]
  A --> G[最小化稽核紀錄]
```

- Agent：不使用框架代理迴圈；模型輸出 tool_calls，由 Python 驗證參數與權限，執行白名單工具，以 tool 訊息回傳，重複到完成或 6 輪上限，每輪最多 3 次工具。
- RAG：自編 10 份短文件；使用決定性的字符 n-gram 哈希向量、cosine 距離與 ChromaDB top-3。不是大型語意 embedding 模型。資料僅存在本機記憶體向量庫，不下載 embedding 模型。
- 引用：返回檢索實際 ID、標題、文字與檔案定位，例如 data/knowledge.json#KB03；並非真實案件引用或官方裁決。
- 自我改進：固定 10 題比較舊規則與改善規則，匯出逐題結果及失敗案例；人工調整規則，未聲稱 Agent 自動改寫程式。
- 官方防詐資訊參考：[警政署165全民防騙網](https://165.npa.gov.tw/)。知識庫由 AI 輔助自編，並未擷取或冒充官方逐字資料。

## 3. 評分對照（老師簡化版 50 分）

| 代碼 | 分數 | 實作位置 | 證據（完成實跑後確認路徑） |
|---|---:|---|---|
| S1 | 12 | [app/agent.py](app/agent.py)、[mcp_server/server.py](mcp_server/server.py)、[app/mcp_client.py](app/mcp_client.py) | docs/evidence/live-demo.json（待使用者產生）、人工確認拒絕/同意證據、[測試](docs/evidence/local-pytest.txt) |
| S2 | 8 | [app/rag.py](app/rag.py)、[data/evaluation.json](data/evaluation.json) | [離線評估](docs/evidence/eval-offline-components.md)、[逐題結果](docs/evidence/eval-offline-components.json)；可另跑 live |
| S3 | 8 | [app/rules.py](app/rules.py)、[app/evaluate.py](app/evaluate.py)、[docs/EVAL.md](docs/EVAL.md) | [前後比較](docs/evidence/eval-offline-components.md)；同測題、含失敗案例 |
| S4 | 8 | [Dockerfile](Dockerfile)、[compose.yaml](compose.yaml)、[CI](.github/workflows/ci.yml) | [本機 HTTP 測試](docs/evidence/local-web-smoke.txt)；docs/evidence/docker.png、docs/evidence/ci.png（待使用者實跑與截圖） |
| S5 | 4 | 本 README、[治理](docs/GOVERNANCE.md)、[AI 使用](docs/AI_USAGE.md)、[AGENTS](AGENTS.md)、[分工](CONTRIBUTIONS.md) | 上列文件 |
| S6 | 10 | [線上 Demo 腳本](docs/DEMO.md) | docs/evidence/demo-link.md（待錄製及填入有效網址） |
| 加分項目 | 0 | 未實作，無加分主張 | 不適用 |

以上為評分需求對照，而非教師核定分數。證據檔缺失時不得聲稱完成。提交前請更新待驗證的連結並確認 v1.0 tag 已包含所有資料。

## 4. 評估與測試

```powershell
uv run --locked pytest -q
uv run --locked python -m app.evaluate
# 有有效 API 金鑰、且額度允許時，額外執行：
uv run --locked python -m app.evaluate --live
```

離線評估不需 API Key；每個版本皆跑 10 題，可能需一至數分鐘。Live 版會發出多次模型呼叫，須注意用量。執行錯誤計為失敗且 exit code 非零。結果寫往 docs/evidence。請閱讀 [評估設計](docs/EVAL.md)。

## 5. 提交

完整操作見 [START_HERE.md](START_HERE.md)，包含 GitHub、截圖、v1.0 tag、線上發表。不要提交 .env、runtime 或真實客戶資料。此專案不需要部署到雲端。

## 最終實作驗證紀錄

| 項目 | 實測結果 | 證據 |
|---|---|---|
| S1 Agent 與 MCP | Gemini Live 模式成功呼叫工具 | [AI 執行結果](docs/evidence/live-demo.json) |
| S1 安全控制 | 人工拒絕及同意皆正常 | [拒絕](docs/evidence/ticket-denied.json) / [同意](docs/evidence/ticket-approved.json) |
| S2 RAG 評估 | 10 題來源命中率 100% | [評估報告](docs/evidence/eval-offline-components.md) |
| S3 自我改進 | 聯合正確率由 80% 提升至 100% | [前後比較](docs/evidence/eval-offline-components.json) |
| S4 Docker | 容器成功啟動及運作 | [Docker 截圖](docs/evidence/docker.png) |
| S4 CI | GitHub Actions 通過 | [CI 截圖](docs/evidence/ci.png) |
| S4 pytest | Docker 環境 8 項測試全數通過 | [測試紀錄](docs/evidence/docker-pytest.txt) |
| S5 文件 | 個人分工、治理及 AI 使用說明 | [分工文件](CONTRIBUTIONS.md) / [治理說明](docs/GOVERNANCE.md) |

評估結果來自 10 題合成測試資料，不代表真實詐騙案件的整體辨識準確率。本專案為個人期末專案，使用 ChatGPT 輔助開發。

