"""Opus 5.5, medium effort, no tools, on the same hard set, through the logged-in claude command. usage: opus.py run <reps> | report (three models side by side)."""
import json, os, shutil, subprocess, sys, threading, time
from concurrent.futures import ThreadPoolExecutor
import ultra as X, ultra_tasks as U
sys.stdout.reconfigure(encoding="utf-8"); RES = os.path.join(X.D, "opus.jsonl"); M = "claude-opus-5-5"; PAR = 4  # questions at once; each claude process needs RAM and the local model already fills it
def rows(): return [json.loads(l) for l in open(RES, encoding="utf-8")] if os.path.exists(RES) else []
def ask(text):
    cmd = [shutil.which("claude"), "-p", "--model", M, "--effort", "medium", "--tools", "", "--safe-mode", "--strict-mcp-config", "--disable-slash-commands", "--no-session-persistence", "--system-prompt", "Reponds a la demande.", "--output-format", "json"]
    t = time.time(); p = subprocess.run(cmd, input=text, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=3600, cwd=os.path.join(X.D, "opus_vide"), env=dict(os.environ, CLAUDE_CODE_MAX_OUTPUT_TOKENS=str(X.MAXT)))
    r = json.loads(p.stdout); assert not r["is_error"] and M in r["modelUsage"], str(r.get("result"))[:200]
    n = r["usage"]["output_tokens"]; s = time.time() - t
    return {"answer": r["result"], "tok": n, "s": s, "fin": "length" if r["stop_reason"] == "max_tokens" else "stop", "tps": n / s, "models": list(r["modelUsage"])}
if sys.argv[1] == "report":
    local = X.rows
    X.rows = lambda: local() + rows(); X.G["Opus 5.5"] = None
    X.report()
else:
    lock = threading.Lock(); done = {(r["t"], r["rep"]) for r in rows()}
    def one(job):
        rep, t = job
        while True:
            try: r = ask(U.T[t][0]); break
            except Exception as e: print(time.strftime("%d %H:%M"), "ATTENTE", t, rep, repr(e)[:250], flush=True); time.sleep(1800)
        with lock:  # the code graders share one temporary file
            r.update(m="Opus 5.5", t=t, rep=rep, score=U.T[t][1](r["answer"]))
            with open(RES, "a", encoding="utf-8") as f: f.write(json.dumps(r, ensure_ascii=False) + "\n")
            print(time.strftime("%d %H:%M"), rep, t, "%.2f" % r["score"], r["tok"], "tok %.0f s" % r["s"], r["fin"], flush=True)
    with ThreadPoolExecutor(PAR) as p: list(p.map(one, [(rep, t) for rep in range(1, int(sys.argv[2]) + 1) for t in U.T if (t, rep) not in done]))
    print("FINI", flush=True)
