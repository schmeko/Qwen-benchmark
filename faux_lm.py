"""Stand-in for the LM Studio bridge: right when the needed text is still visible, so the scores to expect are known. Used by essai_long.py."""
import long_tasks as K
A = {t["tail"]: t for t in K.build(1)}; N = lambda M: sum(len(m["content"]) for m in M) * 10 // 24
def faux(op, msgs=None, max=0, policy="", text="", **_):
    if op == "tokens": return {"n": len(text) * 10 // 24}
    M = list(msgs); assert [m["role"] for m in M] == ["user", "assistant"] * (len(M) // 2) + ["user"]; W = 65536 if policy != "stopAtLimit" else 262144
    while N(M) > W - 16000: M = M[2:] if policy == "rollingWindow" else M[:2] + M[4:]
    q = M[-1]["content"]; t = next((t for k, t in A.items() if q.endswith(k)), None); txt = "".join(m["content"] for m in M)
    see = t and all("=== DOSSIER %d ===" % i in txt for i in ([t["src"]] if t["kind"] == "code" else range(t["src"], t["n"] + 1)))
    a = "resume" if not t else "bla\nRÉPONSE : %s\n**CODE: %d**" % ("INCONNU" if t["exp"] is None or not see else t["exp"], t["code"] if "Cette regle CODE" in txt else 0)
    return dict(answer=a, think="", fin="eosFound", tok=9, ptok=N(M), tps=1, ttft=0, s=0)
