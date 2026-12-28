# S2 / S3 評估與一次自我改進

## 資料與指標
- 固定 10 題、每題含 id、query、expected risk、expected knowledge ID；見 data/evaluation.json。
- 合成且人工可解釋標籤，並非真實新聞樣本或獨立驗證集。
- 風險正確率 = 正確風險標籤題數 ÷ 10。
- 來源命中率@3 = 預期 KB 出現在檢索 top 3 的題數 ÷ 10。
- 聯合正確率 = 風險和來源均正確題數 ÷ 10。錯誤計失敗。
- 不把來源命中誤稱為生成答案 faithfulness；也不把小樣本正確率推廣成真實環境準確率。

## 重現流程
1. app/rules.py 的 BASE 為舊版 v1（有限的典型詐騙關鍵詞）。
2. 在同一組題目執行 v1，記錄風險分流錯誤與實際檢索 ID。
3. 以規則修改（ADDED）擴充冒名主管緊急匯款、新帳戶、感情借款等訊號，成 v2，保留 v1 以便重現。
4. 再跑同一份資料，產出前後數據與所有 v1 失敗案例，不人工改數字。
5. 此為開發階段的一次人工監督改進；兩版本在交付包中已預置，回放基線失敗與修正，不宣稱自主程式重訓。
6. 由於本組合成資料用於規則迭代，存在資料洩漏/過度配適風險；下一步應建立另行保留的真實去識別化資料。

```powershell
uv run --locked python -m app.evaluate
uv run --locked python -m app.evaluate --live
```

## 實跑結果
- [本次離線元件實測與前後比較](evidence/eval-offline-components.md)
- [本次離線逐題 JSON](evidence/eval-offline-components.json)
- Live Agent：需使用者配置 API 後執行，結果為 evidence/eval-live-agent.md 和 .json。未執行就不得聲稱有 live 數字。
- Offline 模式使用規則分流、真實 MCP client/server 與 Chroma 檢索；不需模型金鑰。Live 模式由模型決定工具呼叫；風險標籤仍由同一規則工具產出，非生成文本評估。
