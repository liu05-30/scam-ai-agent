import argparse
import asyncio
import json
import sys
from pathlib import Path
from app.agent import run_agent

def main():
    p = argparse.ArgumentParser(description="企業智慧防詐 AI Agent")
    p.add_argument("message", nargs="?")
    p.add_argument("--offline",action="store_true",help="規則模式；非 LLM 自主呼叫證據")
    p.add_argument("--policy",choices=["v1","v2"],default="v2")
    p.add_argument("--ticket",action="store_true",help="要求建立模擬工單，仍需人工確認")
    p.add_argument("--output",type=Path,help="將分析報告存為 JSON；只對合成示例使用")
    args = p.parse_args()
    message = args.message or input("輸入可疑訊息：")
    def confirm(detail):
        return input(f"\n{detail}\n確認執行？輸入 YES 才會建立：").strip()=="YES"
    try:
        result = asyncio.run(run_agent(message,args.policy,args.offline,confirm,args.ticket))
    except Exception as exc:
        print(f"執行失敗（{type(exc).__name__}）：請檢查 API 設定、模型或 MCP；不輸出不完整分析。",file=sys.stderr)
        if isinstance(exc,RuntimeError):
            print(str(exc),file=sys.stderr)
        return 1
    content = json.dumps(result,ensure_ascii=False,indent=2)
    print(content)
    if args.output:
        args.output.parent.mkdir(parents=True,exist_ok=True)
        args.output.write_text(content+"\n",encoding="utf-8")
    return 0

if __name__=="__main__":
    raise SystemExit(main())
