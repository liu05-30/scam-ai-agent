# AI 使用說明

本專案採用 ChatGPT 輔助生成初始程式碼、合成知識庫與評估題、測試、文件、Docker/CI 設定及 Demo 腳本。執行時可接 Google Gemini 或其他 OpenAI 相容模型，以模型工具呼叫實現 Agent loop。離線規則模式沒有 LLM。

實際負責人應閱讀程式、在自己的環境重跑測試、驗證 API、Docker、CI、錄製 Demo 並核對 GitHub tag。不得將 AI 生成的測試資料稱為真實客戶資料，亦不得捏造評估、企業實際採用或個人分工。

本交付包內附的 local-pytest 與離線評估證據來自建置環境的實際執行；使用者須確認重現結果。線上模型、Docker、GitHub Actions 及影片的證據必須自行驗證。若個別項目無法重現，更新 README 證據狀態並如實說明。
