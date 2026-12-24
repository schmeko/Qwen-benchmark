import sys, tempfile, faux_lm, long
long.D = tempfile.mkdtemp(prefix="essai_long_"); long.LM = faux_lm.faux; long.say = lambda *a: None
for c in long.CONF: long.conv("Qwen 4", *c, 1)
long.report(); R = long.load("long.jsonl"); assert len(R) == 240
P = [r for r in R if r["mode"] == "plein"]; assert all(r["ok"] and r["code_ok"] and not r["perdu"] for r in P)
G = [r for r in R if r["mode"] in ("glisse", "milieu")]; bad = [(r["mode"], r["n"], r["kind"], r["src"], r["premier"]) for r in G if r["exp"] is not None and r["ok"] == r["perdu"]]; print("desaccords perdu/visible :", bad); assert len(bad) <= 3
n = len(R); [long.conv("Qwen 4", *c, 1) for c in long.CONF]; assert len(long.load("long.jsonl")) == n
# engine crashes: several of them spread over one conversation must not lose or fake a single answer; a permanent crash must stop the run
import types
class Panne:
    asks = 0; dead = False; p = types.SimpleNamespace(stdin=types.SimpleNamespace(close=lambda: None), wait=lambda t: None)
    def __call__(s, op, **q):
        if op == "ask":
            Panne.asks += 1
            if Panne.dead or Panne.asks % 6 == 0: raise long.Refus("terminated")
        return {} if op == "unload" else faux_lm.faux(op, **q)
long.D = tempfile.mkdtemp(prefix="essai_panne_"); long.Pont = Panne; long.start = lambda m, c: None; long.time = types.SimpleNamespace(sleep=lambda s: None, strftime=lambda f: "")
long.stage("Qwen 4", 0, lambda: long.conv("Qwen 4", "plein", 30000, 1)); R = long.load("long.jsonl"); assert [r["n"] for r in R] == list(range(1, 31)) and all(r["ok"] for r in R)
Panne.dead = True
try: long.stage("Qwen 4", 0, lambda: long.conv("Qwen 4", "plein", 30000, 2)); raise AssertionError("aurait du s'arreter")
except SystemExit: assert len(long.load("long.jsonl")) == 30
print("ESSAI OK")
