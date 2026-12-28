import asyncio
import json
from pathlib import Path
import pytest

from app.rules import assess, redact
from app.rag import embedding, retrieve
from app.agent import run_agent, create_ticket, MAX_STEPS
from app import agent

def test_policy_regression():
    q="主管要求緊急匯款到新帳戶"
    assert assess(q,"v1")["risk"]=="review"
    assert assess(q,"v2")["risk"]=="high"
    assert assess("官方平台通知，不要求付款")["risk"]=="low"

def test_redaction():
    result=redact("09" + "12345678 user@example.com https://example.com/path")
    assert "0912345678" not in result and "user@example.com" not in result and "https://" not in result

def test_embedding():
    v=embedding("投資保證獲利")
    assert len(v)==2048 and sum(x*x for x in v)==pytest.approx(1)

def test_chroma_search():
    refs=retrieve("客服重複扣款，ATM解除分期")
    assert len(refs)==3
    assert "KB02" in {x["id"] for x in refs}

def test_mcp_real_offline_agent(tmp_path,monkeypatch):
    monkeypatch.setattr(agent,"ROOT",tmp_path)
    r=asyncio.run(run_agent("抽獎中獎，要先匯款手續費",offline=True))
    assert r["risk"]=="high"
    assert "KB03" in {x["id"] for x in r["citations"]}
    assert {x["tool"] for x in r["trace"]}=={"assess_risk","search_knowledge"}
    assert r["mode"]=="offline"

def test_ticket_requires_approval(tmp_path,monkeypatch):
    monkeypatch.setattr(agent,"ROOT",tmp_path)
    denied=create_ticket(lambda _:False,"demo","high")
    assert denied["status"]=="denied"
    assert not (tmp_path/"runtime/tickets.jsonl").exists()
    granted=create_ticket(lambda _:True,"demo","high")
    assert granted["status"]=="created"
    assert json.loads((tmp_path/"runtime/tickets.jsonl").read_text())["risk"]=="high"

class FakeMCP:
    async def __aenter__(self): return self
    async def __aexit__(self,*args): return False

def test_model_step_cap(tmp_path,monkeypatch):
    from types import SimpleNamespace as NS
    monkeypatch.setattr(agent,"ROOT",tmp_path)
    calls=[]
    def complete(**kwargs):
        calls.append(kwargs)
        return NS(choices=[NS(message=NS(content="premature",tool_calls=[]))])
    sdk=NS(chat=NS(completions=NS(create=complete)))
    with pytest.raises(RuntimeError,match="步數上限"):
        asyncio.run(run_agent("測試",model_client=(sdk,"fake"),mcp_factory=FakeMCP))
    assert len(calls)==MAX_STEPS

def test_mock_model_tool_flow(tmp_path,monkeypatch):
    from types import SimpleNamespace as NS
    monkeypatch.setattr(agent,"ROOT",tmp_path)
    class Call:
        def __init__(self,name):
            self.id=name
            self.function=NS(name=name,arguments="{}")
        def model_dump(self,**kw):
            return {"id":self.id,"type":"function","function":{"name":self.id,"arguments":"{}"}}
    rounds=iter([
        NS(content=None,tool_calls=[Call("assess_risk"),Call("search_knowledge")]),
        NS(content="請查證 [KB03]",tool_calls=[])
    ])
    async def mocked_search(client,query): return [{"id":"KB03","title":"中獎","text":"手續費","source":"test"}]
    monkeypatch.setattr(agent,"search",mocked_search)
    def complete(**kwargs):
        return NS(choices=[NS(message=next(rounds))])
    sdk=NS(chat=NS(completions=NS(create=complete)))
    r=asyncio.run(run_agent("中獎手續費",model_client=(sdk,"fake"),mcp_factory=FakeMCP))
    assert r["steps"]==2 and r["risk"]=="high"
    assert len(r["trace"])==2
