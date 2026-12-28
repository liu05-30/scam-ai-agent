# 10 分鐘線上發表 / 3 分鐘 Q&A

錄製前：API Key 已設定、Docker 運作、CI 綠燈；勿在錄影顯示 .env。

| 時間 | 展示內容 |
|---|---|
| 0:00–1:00 | 企業客服接到疑似詐騙訊息，人工查核成本高；本系統做初步分流 |
| 1:00–2:30 | README 架構圖：LLM → 自建迴圈 → risk tool、MCP client/server → Chroma |
| 2:30–4:30 | 執行 live CLI，輸入假客服案例，展示 steps、trace 中兩個工具、KB 引用 |
| 4:30–5:30 | 展示 --ticket 的拒絕：輸入 NO，說明只有 YES 才寫本機工單 |
| 5:30–7:00 | 展示 eval-offline-components.md 的實測 10 題兩版本數字及失敗案例 |
| 7:00–8:00 | docker compose up --build、瀏覽器 localhost:8000 的操作畫面 |
| 8:00–9:00 | GitHub Actions 真實綠燈、治理說明、評分對照 |
| 9:00–10:00 | 結論：原型限制，真實環境需更大資料與人工覆核 |

示範指令（PowerShell）：

```powershell
uv run --locked python -m app.cli "網購客服說重複扣款，要我操作ATM解除分期。" --output docs/evidence/live-demo.json
uv run --locked python -m app.cli "主管要求緊急匯款" --ticket --output docs/evidence/ticket-denied.json
```

若 API 失敗，離線 Demo 可備援，但須明確說明非 LLM 自主呼叫。不要以備援冒充 Live。

## Q&A
- Agent 和普通問答有何不同？模型透過 tool_calls 選擇工具，自建迴圈執行並回傳結果，直到完成或六輪停止。
- MCP 是什麼？標準工具通訊協定。主程式透過 stdio 真實呼叫另一個 FastMCP Python process，不是直接呼叫檢索函式。
- RAG 如何引用？知識文字轉成 2048 維自建 n-gram 哈希向量，由 Chroma cosine top-3 搜索，回覆列出實際檢索 ID。
- 自我改進怎麼做？保留 v1 規則，從基線失敗案例擴充指標，再跑同一份 10 題；結果以實測報告為準。這是人工監督的規則改進，不是自動微調或重新訓練模型。
- 為何使用人工確認？本機工單屬寫入操作，需要使用者明確同意；沒有匯款或外部通知能力。
- 有哪些限制？小型合成資料、規則易漏判、字符向量非深度語意、生成文仍可能出錯、服務未對外部署。

完成後把可觀看的錄影連結填入 docs/evidence/demo-link.md，注意老師若指定其他提交方式依其規定。
