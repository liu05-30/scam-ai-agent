# 四小時快速操作｜Windows PowerShell

這是完整程式包，不需重新手動建立每個檔案。專案使用合成資料；請勿提交真實客戶資訊。
請依序操作，每一段完成才做下一段。

## 01 解壓縮（約 5 分鐘）
將下載的 scam-ai-agent.zip 放到「下載」資料夾。打開 PowerShell：

```powershell
cd C:\Users\User\scam-ai-agent
# 若實際 Windows 帳號不同，改用：cd "$HOME\scam-ai-agent"
Expand-Archive -LiteralPath "$HOME\Downloads\scam-ai-agent.zip" -DestinationPath (Get-Location) -Force
dir -Force
uv sync --locked
```

ZIP 內不含 .git 或 .env；會覆蓋同名 starter 檔案（如 pyproject.toml/README/.gitignore）。若你已在原專案自行修改其他內容，先備份。
原 uv init 的 src 或 main.py 可保留，但不再使用，請勿誤執行它。依賴以本 ZIP 的 lock 為準。若 uv 版本過舊無法讀取 lock，先更新 uv。

## 02 離線驗證（約 5–10 分鐘）
```powershell
uv run --locked pytest -q
uv run --locked python -m app.cli --offline "網購客服說重複扣款，要我操作ATM解除分期。"
uv run --locked python -m app.evaluate
```

應看到 pytest 成功，離線輸出有 assess_risk、search_knowledge、KB 引用。
eval 自動更新 docs/evidence/eval-offline-components.md 與 .json。若有差異以你的實測為準。

## 03 API 設定（約 10–20 分鐘）
到 https://aistudio.google.com/apikey 使用 Google 帳號取得金鑰，確認模型與額度。
```powershell
if (!(Test-Path .env)) { Copy-Item .env.example .env }
notepad .env
```
在記事本填入（若之前是空白範本就完整替換）：
```ini
OPENAI_API_KEY=你的實際金鑰
OPENAI_BASE_URL=https://generativelanguage.googleapis.com/v1beta/openai/
OPENAI_MODEL=gemini-3.5-flash-lite
```
儲存。金鑰與模型可改；若 404/429，檢查 AI Studio 模型與額度，不要盲目重試。不要把金鑰截圖傳出。
```powershell
git check-ignore .env
uv run --locked python -m app.cli "網購客服說重複扣款，要我操作ATM解除分期。" --output docs/evidence/live-demo.json
```
git check-ignore 必須顯示 .env。Live JSON 必須有 mode=live、steps、兩個必要工具及 references/citations。
若模型不支援工具呼叫，換成帳號可用、明確支援工具呼叫的模型。不以離線結果取代 S1 的真實模型證據。

## 04 人工確認（約 5 分鐘）
```powershell
uv run --locked python -m app.cli "主管突然要求緊急匯款到新帳戶" --ticket --output docs/evidence/ticket-denied.json
```
看到確認提示輸入 NO。應顯示 denied。
再執行：
```powershell
uv run --locked python -m app.cli "主管突然要求緊急匯款到新帳戶" --ticket --output docs/evidence/ticket-approved.json
```
看到提示輸入 YES，應顯示 created（僅本機模擬工單）。
如 Live 模型沒有成功呼叫工單，可用 --offline --ticket 驗證人工確認機制，並誠實註明是離線證據。

## 05 Docker（約 15–30 分鐘）
先打開 Docker Desktop。確認 .env 存在。
```powershell
docker info
docker compose up --build
```
保持此視窗開啟，瀏覽器輸入 http://localhost:8000 ，送出合成案例。
將成功操作畫面儲存為 docs/evidence/docker.png（勿拍金鑰）。
停止時 Ctrl+C，再 docker compose down。

## 06 GitHub 與 CI（約 15–30 分鐘）
先填寫 CONTRIBUTIONS.md 真實組員分工。確認 README 的證據對照。
在 GitHub 建立空 repo，名稱 scam-ai-agent；不要勾選 README 初始化。若已有 remote 先用 git remote -v 檢查，不要盲目覆蓋。
```powershell
git status
git check-ignore .env
git add .
git diff --cached --name-only
```
**先確認清單沒有 .env、runtime、.venv、私人檔案，才執行 commit。** 如已有敏感資料被 tracked，請先停止上傳並處理。
```powershell
git commit -m "Complete enterprise fraud agent project"
git branch -M main
git remote -v
# 以下僅限還沒有 origin，並把 YOUR_ACCOUNT 換成 GitHub 帳號：
git remote add origin https://github.com/YOUR_ACCOUNT/scam-ai-agent.git
git push -u origin main
```
進入 GitHub repo → Actions，等 CI 測試通過，保存真實綠燈截圖 docs/evidence/ci.png。
若失敗，先看 log 修正；不能用本機成功代替 CI 綠燈。
如果使用 GitHub Desktop，也可 Add Local Repository 後 Publish Repository。

## 07 線上發表（約 30–45 分鐘）
依 docs/DEMO.md 錄製畫面，口頭介紹架構、成功分析、人工確認、前後實測比較、Docker/CI。
上傳至老師可觀看的位置，更新 docs/evidence/demo-link.md。
若教師另有影片平台/時長規定，依教師要求。

## 08 最終 v1.0 tag（約 10 分鐘）
先核對 S1–S6 證據路徑、填寫分工和影片連結。確認 GitHub main 上有 CI 綠燈。
```powershell
git status
git add .
git diff --cached --name-only
git commit -m "Add verified demo and grading evidence"
git push
```
若沒有新變更，git commit 會提示 nothing to commit，直接繼續。
待最後 commit 的 CI 通過後：
```powershell
git tag -a v1.0 -m "Final graded submission"
git push origin v1.0
git show v1.0 --stat
```
不要在證據未齊時提前建立 tag。若已有 v1.0 tag，先確認老師允許更改後再處理，不自行強制覆蓋。
在 GitHub 用 tag 選單選 v1.0，確認 README、文件、證據均存在；繳交 repo 的正確 URL。
最終截止：2027/01/10 23:59（依老師公告）。

## 建置環境 vs 你的電腦
本 ZIP 的實際 pytest 和離線評估結果在 docs/evidence。API、Docker、GitHub、影片需在你的 Windows/GitHub 帳號實際驗證；四小時是目標而非保證。你可以把錯誤截圖（遮蔽金鑰）傳給 ChatGPT，逐項排除。
