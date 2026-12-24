"""Long-context study of Qwen 3.6 and Qwen 4 inside LM Studio. usage: long.py sonde | run | report | essai <folder>.
sonde: which context really loads, and how fast. run: 1) cut answers again with 120000 tokens, 2) 30-turn conversations at several sizes, 3) the same conversation in a 65536 window, with LM Studio's own overflow policies and with a summary. Restarts where it stopped."""
import collections, json, os, subprocess, sys, time
import prompt_lab as L, ultra as X, ultra_tasks as U, long_tasks as K
sys.stdout.reconfigure(encoding="utf-8"); D = X.D; FULL = 262144; WIN = 65536; TURN = 16000; BIG = 120000; SEEDS = (1, 2, 3)
KEY = {"Qwen 3.6": "mradermacher/Huihui-Qwen3.6-35B-A3B-abliterated-i1-GGUF/", "Qwen 4": "SC117/Qwen4-35B-A3B-abliterated-UD-GGUF/"}
POL = {"plein": "stopAtLimit", "resume": "stopAtLimit", "arret": "stopAtLimit", "glisse": "rollingWindow", "milieu": "truncateMiddle"}
CONF = [("plein", 30000), ("plein", 150000), ("plein", 200000), ("plein", 240000), ("glisse", 150000), ("milieu", 150000), ("resume", 150000), ("arret", 150000)]
def load(n): p = os.path.join(D, n); return [json.loads(l) for l in open(p, encoding="utf-8")] if os.path.exists(p) else []
def save(n, r):
    with open(os.path.join(D, n), "a", encoding="utf-8") as f: f.write(json.dumps(r, ensure_ascii=False) + "\n")
def say(*a): print(time.strftime("%d %H:%M"), *a, flush=True)
class Refus(Exception): pass
class Pont:
    def __init__(s): s.p = subprocess.Popen(["node", "pont.mjs"], cwd=os.path.join(os.path.dirname(os.path.abspath(__file__)), "lmstudio"), stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True, encoding="utf-8")
    def __call__(s, op, **q):
        s.p.stdin.write(json.dumps(dict(q, op=op)) + "\n"); s.p.stdin.flush(); l = s.p.stdout.readline()
        if not l: raise RuntimeError("pont LM Studio ferme")
        r = json.loads(l)
        if isinstance(r, dict) and "error" in r: raise Refus(r["error"])
        return r
LM = None
def ask(msgs, maxt, mode="plein"): r = LM("ask", msgs=msgs, max=maxt, policy=POL[mode]); r["tok"] = r.get("tok") or 0; r["ptok"] = r.get("ptok") or 0; return r
def mem():
    v = subprocess.run(["nvidia-smi", "--query-gpu=memory.free", "--format=csv,noheader,nounits"], capture_output=True, text=True).stdout.split(); r = subprocess.run(["powershell", "-NoProfile", "-Command", "[int]((Get-CimInstance Win32_OperatingSystem).FreePhysicalMemory/1KB)"], capture_output=True, text=True).stdout.split(); return int(v[0]), int(r[0])
def start(m, ctx):
    """load in LM Studio with as many experts on the card as fit; -> the bridge stays loaded"""
    key = next(x["key"] for x in LM("list") if x["path"].replace("\\", "/").startswith(KEY[m]))
    for n in (30, 32, 34, 36, 38, 40):
        try:
            LM("unload"); i = LM("load", key=key, ctx=ctx, cpu=n / 40); r = ask([{"role": "user", "content": "Combien font 17 x 23 ?"}], 2000); v, ram = mem()
            if v > 350 or n == 40: say("CHARGE", m, "contexte", i["ctx"], "| experts en RAM %d/40 | libre : carte %d Mo, RAM %d Mo | %.0f tok/s | %.0f s" % (n, v, ram, r["tps"] or 0, i["s"])); return dict(m=m, ctx=i["ctx"], n=n, vram=v, ram=ram, tps=r["tps"], conf=i["conf"])
        except Refus as e: say("REFUS de LM Studio", m, ctx, n, str(e)[:300])
    raise RuntimeError("chargement impossible : %s %d" % (m, ctx))
def grade(t, a):
    v = L.last("REPONSE", a); lost = "inconnu" in v; x = L.num(v)
    ok = lost if t["exp"] is None else x is not None and not lost and abs(x - t["exp"]) <= (abs(t["exp"]) * .005 if t["kind"] == "formule" else 1e-6)
    return {"ok": int(ok), "code_ok": int(L.num(L.last("CODE", a)) == t["code"]), "err": "" if ok else "sans reponse" if not v else "dit inconnu" if lost else "réponse fausse"}
ASKSUM = "Le contexte est presque plein. Ecris un resume qui remplacera toute notre conversation. Tu n'auras plus acces au reste : garde tout ce qui sera utile pour les prochaines questions (regles, formules, procedures, etat exact des registres, pompes importantes, alertes, rectificatifs)."
def conv(m, mode, target, seed):
    turns = K.build(seed); base = dict(m=m, mode=mode, cible=target, seed=seed); mine = lambda r: all(r[k] == v for k, v in base.items())
    done = sorted(filter(mine, load("long.jsonl")), key=lambda r: r["n"]); S = list(filter(mine, load("long_resumes.jsonl"))); summ = S[-1] if S else dict(n=0, text="")
    if len(done) == 30: return
    s = K.message(turns[5], seed, 20000); ratio = len(s) / LM("tokens", text=s)["n"]; chars = max(0, target / 30 - 510) * ratio  # 510: question and kept answer
    msg = [K.message(t, seed, chars) for t in turns]
    def hist():  # older thinking is not sent back, as in the LM Studio chat
        H = [x for i, r in enumerate(done) for x in ({"role": "user", "content": msg[i]}, {"role": "assistant", "content": r["answer"] or "(reponse interrompue)"})] + [{"role": "user", "content": msg[len(done)]}]
        if summ["n"]: H = [{"role": "user", "content": "Resume de notre conversation jusqu'au dossier %d :\n%s" % (summ["n"], summ["text"])}, {"role": "assistant", "content": "Compris."}] + H[2 * summ["n"]:]
        return H, sum(len(x["content"]) for x in H) / ratio
    while len(done) < 30:
        t = turns[len(done)]; H, size = hist()
        if mode == "resume" and size > WIN - TURN and len(done) > summ["n"]:
            r = ask(H[:-1] + [{"role": "user", "content": ASKSUM}], 12000); summ = dict(base, n=len(done), text=r["answer"] or "(resume vide)", fin=r["fin"], ptok=r["ptok"]); save("long_resumes.jsonl", summ); say(m, "COMPACT graine", seed, "apres", len(done), r["fin"], len(r["answer"]), "caracteres"); H, size = hist()
        try: r = ask(H, TURN, mode)
        except Refus as e:
            if "exceed" not in str(e): raise  # engine crash, not a refusal: stage() reloads and asks again
            r = dict(answer="", think="", fin="refus: " + str(e)[:300], tok=0, ptok=0, tps=0, ttft=0, s=0)
        first = summ["n"] + 1  # oldest dossier still visible in full, estimated from the prompt size LM Studio reports
        if mode in ("glisse", "milieu") and r["ptok"] and r["ptok"] < size * .93:
            left = r["ptok"] * ratio - (len(msg[0]) if mode == "milieu" else 0); first = len(done) + 2
            while first > 1 and left >= len(msg[first - 2]): first -= 1; left -= len(msg[first - 1])
        r.update(base, n=t["n"], kind=t["kind"], exp=t["exp"], src=t["src"], envoye=int(size), premier=first, perdu=int(t["src"] < first and not (mode == "milieu" and t["src"] == 1 and t["kind"] == "code")), **grade(t, r["answer"]))
        save("long.jsonl", r); done.append(r); say(m, mode, target, "graine", seed, "tour", t["n"], t["kind"], "OK" if r["ok"] else "NON (%s)" % r["err"], "| code ok" if r["code_ok"] else "| CODE FAUX", "| envoye %d, lu %d, ecrit %d, %.0f s |" % (size, r["ptok"], r["tok"], r["s"]), r["fin"])
        if [x["fin"][:5] for x in done[-3:]] == ["refus"] * 3: say(m, mode, target, "ARRET : LM Studio refuse 3 fois de suite"); return
def cuts(m):
    have = {(r["m"], r["t"], r["rep"]) for r in load("ultra_long.jsonl")}
    for x in X.rows():
        if x["m"] == m and x["fin"] == "length" and (m, x["t"], x["rep"]) not in have:
            r = ask([{"role": "user", "content": U.T[x["t"]][0]}], BIG); r.update(m=m, t=x["t"], rep=x["rep"], score=U.T[x["t"]][1](r["answer"])); save("ultra_long.jsonl", r); say(m, "PLUS LONG", x["t"], x["rep"], "%.2f" % r["score"], r["tok"], "tok %.0f s" % r["s"], r["fin"])
def stage(m, ctx, f):
    global LM
    k = 0; count = lambda: sum(len(load(x)) for x in ("ultra_long.jsonl", "long.jsonl", "long_resumes.jsonl"))
    while k < 3:  # a crash costs one answer, not the night; only failures without any new answer add up
        LM = Pont(); n = count()
        try: start(m, ctx); f(); LM("unload"); return
        except Exception as e: k = 1 if count() > n else k + 1; say("ERREUR", m, repr(e)[:400]); time.sleep(20)
        finally: LM.p.stdin.close(); LM.p.wait(120)
    raise SystemExit("Traceback: 3 echecs de suite, arret")
def report():
    R = load("long.jsonl"); pc = lambda x: "%3.0f%% (%d)" % (100 * sum(x) / len(x), len(x)) if x else "-"
    for m in KEY:
        print("\n##", m)
        for mode, size in CONF:
            A = [r for r in R if (r["m"], r["mode"], r["cible"]) == (m, mode, size)]
            if not A: continue
            print("\n%s %d | juste %s | regle CODE %s | max lu %d tok | %.0f tok/s | %.0f s par reponse" % (mode, size, pc([r["ok"] for r in A]), pc([r["code_ok"] for r in A]), max(r["ptok"] for r in A), sum(r["tps"] or 0 for r in A) / len(A), sum(r["s"] for r in A) / len(A)))
            print("  tours 1-10 %s, 11-20 %s, 21-30 %s" % tuple(pc([r["ok"] for r in A if a <= r["n"] <= a + 9]) for a in (1, 11, 21)), "| erreurs", dict(collections.Counter(r["err"] for r in A if r["err"])), "| fins", dict(collections.Counter(r["fin"][:40] for r in A)))
            print("  " + ", ".join("%s %s" % (k, pc([r["ok"] for r in A if r["kind"] == k])) for k in K.KINDS))
            P = [r for r in A if r["perdu"] and r["exp"] is not None]
            if P: print("  info effacee : juste %s, dit inconnu %s, réponse fausse %s" % (pc([r["ok"] for r in P]), pc([r["err"] == "dit inconnu" for r in P]), pc([r["err"] == "réponse fausse" for r in P])))
    for r in load("ultra_long.jsonl"): print("PLUS LONG", r["m"], r["t"], r["rep"], "%.2f" % U.T[r["t"]][1](r["answer"]), r["tok"], r["fin"])
if __name__ == "__main__":
    w = sys.argv[1]
    if w == "report": report()
    elif w == "essai":
        D = sys.argv[2]; LM = Pont()
        for c in CONF: conv("Qwen 4", *c, 1)
        report()
    elif w == "sonde":
        LM = Pont()
        for m in KEY:
            for c in (49152, 65536, 131072, 200000, FULL):
                try: save("sonde.jsonl", start(m, c))
                except Exception as e: say("ECHEC", m, c, repr(e)[:300])
        LM("unload"); LM.p.stdin.close()
    else:
        import ctypes; ctypes.windll.kernel32.SetThreadExecutionState(0x80000001)
        for m in KEY: stage(m, 131072, lambda: cuts(m))  # enough for BIG, and Qwen 4 is 3 times faster than at FULL
        for s in SEEDS:
            for m in KEY:
                for ctx, C in ((WIN, [("plein", 30000)]), (200000, [("plein", 150000)]), (FULL, [("plein", 200000), ("plein", 240000)]), (WIN, [c for c in CONF if c[0] != "plein" and (c[0] != "arret" or s == 1)])):
                    n = lambda c: sum(r["m"] == m and r["seed"] == s and (r["mode"], r["cible"]) == c for r in load("long.jsonl"))
                    if any(n(c) < 30 for c in C if c[0] != "arret") or any(n(c) == 0 for c in C): stage(m, ctx, lambda: [conv(m, *c, s) for c in C])
        say("ETUDE LONGUE FINIE")
