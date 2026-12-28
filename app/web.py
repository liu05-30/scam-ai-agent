"""Minimal local-only demo UI. Dangerous tools denied on HTTP."""
import asyncio
import html
import json
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import parse_qs
from app.agent import run_agent

PAGE = """<!doctype html><html lang="zh-Hant"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>企業防詐風險助理</title><style>
*{box-sizing:border-box}body{font:16px system-ui;background:#f3f5f7;color:#142638;margin:0}
main{max-width:850px;margin:48px auto;padding:28px;background:white;border:1px solid #dae2e8;border-radius:14px}
small{color:#526777}textarea{width:100%;padding:14px;border:1px solid #a9bccb;border-radius:8px;font:inherit;resize:vertical}
button{background:#173e59;color:white;padding:12px 20px;border:0;border-radius:8px;font:inherit;cursor:pointer}
pre{white-space:pre-wrap;overflow-wrap:anywhere;background:#f4f6f8;padding:16px;border-radius:8px;font-size:14px}
h1{font-size:26px}label{display:block;margin:14px 0}
</style><main><small>企業客服 · 風險分流</small><h1>企業智慧防詐 AI Agent</h1>
<p>輸入合成或去識別化的可疑訊息，分析風險並檢索知識庫。請勿輸入個資或金鑰。</p>
<form method="post" action="/analyze"><label for="message">可疑訊息</label><textarea id="message" name="message" rows="5" maxlength="2000" required>網購客服說重複扣款，要我操作ATM解除分期。</textarea>
<label><input type="checkbox" name="offline" value="1"> 離線規則模式（不使用 LLM）</label>
<button type="submit">開始分析</button></form>RESULT</main></html>"""

class Handler(BaseHTTPRequestHandler):
    def reply(self, status, content, typ="text/html; charset=utf-8"):
        body=content.encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type",typ)
        self.send_header("Content-Length",str(len(body)))
        self.send_header("X-Content-Type-Options","nosniff")
        self.send_header("Cache-Control","no-store")
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.path=="/health":
            self.reply(200,'{"status":"ok"}',"application/json")
        elif self.path=="/":
            self.reply(200,PAGE.replace("RESULT",""))
        else:
            self.reply(404,"Not found","text/plain")

    def do_POST(self):
        if self.path!="/analyze":
            return self.reply(404,"Not found","text/plain")
        try:
            n=int(self.headers.get("Content-Length","0"))
            if not 0<n<=24000:
                raise ValueError("invalid length")
            data=parse_qs(self.rfile.read(n).decode("utf-8"))
            message=data.get("message",[""])[0]
            result=asyncio.run(run_agent(message,offline="offline" in data))
            content=html.escape(json.dumps(result,ensure_ascii=False,indent=2))
            self.reply(200,PAGE.replace("RESULT",f"<h2>分析結果</h2><pre>{content}</pre>"))
        except Exception as e:
            self.reply(400,PAGE.replace("RESULT",f"<p>執行失敗：{html.escape(type(e).__name__)}。請檢查 API 設定或使用離線模式。</p>"))

    def log_message(self, format, *args):
        pass

if __name__=="__main__":
    import os
    port=int(os.getenv("PORT","8000"))
    print(f"Agent demo service listening on port {port}",flush=True)
    HTTPServer(("0.0.0.0",port),Handler).serve_forever()
