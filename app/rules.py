"""Versioned triage policy. v1 is a limited prototype; v2 expands indicators."""
import re

BASE = ("保證獲利","解除分期","手續費","先墊付","付款連結","驗證碼")
ADDED = ("緊急匯款","改帳戶","新帳戶","借錢","醫療費","押金","保證金","OTP")
NEGATED = ("不要求付款","沒有連結","沒有索取資料")

def redact(text: str) -> str:
    text = re.sub(r"[\w.+-]+@[\w.-]+\.[A-Za-z]{2,}", "[EMAIL]", text)
    text = re.sub(r"(?<!\d)(?:09\d{2}[- ]?\d{3}[- ]?\d{3}|\d{8,})(?!\d)", "[NUMBER]", text)
    text = re.sub(r"(?i)\bhttps?://[^\s]+", "[URL]", text)
    text = re.sub(r"(?i)\b(?:sk-|AIza)[A-Za-z0-9_-]+", "[SECRET]", text)
    return text[:2000]

def assess(message: str, version: str = "v2") -> dict:
    if version not in {"v1","v2"}:
        raise ValueError("unknown policy version")
    terms = BASE + (ADDED if version == "v2" else ())
    matched = [t for t in terms if t.casefold() in message.casefold()]
    risk = "high" if matched else ("low" if any(t in message for t in NEGATED) else "review")
    return {"risk":risk,"signals":matched,"policy":version,
            "guidance":"停止付款並獨立查證；需要時交由人工覆核。" if risk == "high"
            else "仍需獨立核實；不能據此保證安全。"}
