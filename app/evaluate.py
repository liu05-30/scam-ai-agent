"""Run SAME ten labeled synthetic cases twice; persist actual observations."""
import argparse
import asyncio
import json
import platform
from datetime import datetime, timezone
from pathlib import Path
from app.agent import run_agent

ROOT = Path(__file__).resolve().parents[1]

async def evaluate(offline=True):
    cases = json.loads((ROOT/"data/evaluation.json").read_text(encoding="utf-8"))
    versions = {}
    for version in ("v1","v2"):
        rows = []
        for c in cases:
            try:
                r = await run_agent(c["query"],version,offline)
                ids = [i["id"] for i in r["citations"]]
                correct = r["risk"] == c["risk"]
                hit = c["source"] in ids
                rows.append({"id":c["id"],"expected_risk":c["risk"],"risk":r["risk"],
                             "expected_source":c["source"],"retrieved":ids,
                             "risk_correct":correct,"source_hit":hit,"joint_correct":correct and hit,
                             "request_id":r["request_id"],"trace":r["trace"],"error":None})
            except Exception as e:
                rows.append({"id":c["id"],"expected_risk":c["risk"],"expected_source":c["source"],
                             "risk_correct":False,"source_hit":False,"joint_correct":False,
                             "error":type(e).__name__})
            print(version,c["id"],"PASS" if rows[-1]["joint_correct"] else "FAIL",flush=True)
        versions[version] = {"rows":rows, "n":len(rows),
                **{key:int(sum(row[key] for row in rows)) for key in ("risk_correct","source_hit","joint_correct")},
                "errors":sum(bool(row["error"]) for row in rows)}
    return {"timestamp":datetime.now(timezone.utc).isoformat(),"python":platform.python_version(),
            "mode":"offline-components" if offline else "live-agent",
            "dataset":"data/evaluation.json","versions":versions}

def write_report(result, out):
    out.mkdir(parents=True,exist_ok=True)
    label = result["mode"]
    (out/f"eval-{label}.json").write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    before, after = (result["versions"][v] for v in ("v1","v2"))
    lines=["# S2 / S3 實際評估報告", "",f"- 時間：{result['timestamp']}",f"- 模式：{label}",
           "- 資料：同一組 10 題合成題，非真實客戶或獨立測試集。", "",
           "| 版本 | 風險正確 | 來源命中@3 | 聯合正確 | 執行錯誤 |","|---|---:|---:|---:|---:|"]
    for v,r in result["versions"].items():
        lines.append(f"| {v} | {r['risk_correct']}/{r['n']} | {r['source_hit']}/{r['n']} | {r['joint_correct']}/{r['n']} | {r['errors']} |")
    lines += ["",f"聯合正確率差：{(after['joint_correct']/after['n']-before['joint_correct']/before['n'])*100:+.1f} 個百分點。",
              "", "## 基線失敗案例與修正", ""]
    for row in before["rows"]:
        if not row["joint_correct"]:
            nxt = next(x for x in after["rows"] if x["id"]==row["id"])
            lines.append(f"- {row['id']}：預期風險 {row['expected_risk']}，v1={row.get('risk','ERROR')}，v2={nxt.get('risk','ERROR')}；來源預期 {row['expected_source']}，v1={row.get('retrieved',[])}，v2={nxt.get('retrieved',[])}。")
    lines += ["", "規則 v2 增加緊急匯款、新帳戶、借錢等指標；詳見 app/rules.py。",
              "來源命中不是生成答案的 faithfulness；聯合正確率定義為風險標籤正確且預期來源出現在 top 3。",
              "離線模式測試風險規則、真實 MCP 與 Chroma；不宣稱測到 LLM 自主工具選擇。Live 模式另含 LLM 工具流程，仍不評生成文字品質。", ""]
    (out/f"eval-{label}.md").write_text("\n".join(lines),encoding="utf-8")

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--live",action="store_true")
    p.add_argument("--out",type=Path,default=ROOT/"docs/evidence")
    a=p.parse_args()
    result=asyncio.run(evaluate(not a.live))
    write_report(result,a.out)
    print(json.dumps({v:{k:x for k,x in r.items() if k!="rows"} for v,r in result["versions"].items()},ensure_ascii=False,indent=2))
    return int(any(r["errors"] for r in result["versions"].values()))

if __name__=="__main__":
    raise SystemExit(main())
