import re

# Sender domains you have judged bad. Add more as you find them.
BLOCKED_SENDER_DOMAINS = {"freshersindia.in"}

def sender_domain(sender: str) -> str:
    m = re.search(r"@([\w.-]+)", sender or "")
    return m.group(1).lower() if m else ""

def is_blocked(sender: str) -> bool:
    d = sender_domain(sender)
    return any(d == b or d.endswith("." + b) for b in BLOCKED_SENDER_DOMAINS)