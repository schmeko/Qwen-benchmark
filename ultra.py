"""Qwen 3.6 against Qwen 4 on the hard set. usage: ultra.py check | run <reps> | report. Stops and restarts without losing anything."""
import collections, ctypes, glob, inspect, json, os, subprocess, sys, time, urllib.request
import prompt_lab as L, ultra_tasks as U
H = os.path.expanduser("~"); D = os.path.dirname(os.path.abspath(__file__)); RES = os.path.join(D, "ultra.jsonl"); M = H + "/.lmstudio/models/"
G = {"Qwen 3.6": M + "mradermacher/Huihui-Qwen3.6-35B-A3B-abliterated-i1-GGUF/Huihui-Qwen3.6-35B-A3B-abliterated.i1-Q3_K_M.gguf",
     "Qwen 4": M + "SC117/Qwen4-35B-A3B-abliterated-UD-GGUF/Qwen4-35B-A3B-abliterated-UD-Q2_K_XL-00001-of-00002.gguf"}
MAXT = 40000
def rows(): return [json.loads(l) for l in open(RES, encoding="utf-8")] if os.path.exists(RES) else []
def server(m):
    b = H + "/.lmstudio/extensions/backends/"; exe = sorted(glob.glob(b + "llama.cpp-win-x86_64-nvidia-cuda12-avx2-*/llama-server.exe"))[-1]
    env = dict(os.environ); env["PATH"] += ";" + ";".join(glob.glob(b + "vendor/win-llama-cuda12-vendor-v*"))
    a = "--host 127.0.0.1 --port 8099 --jinja --ctx-size 49152 --n-gpu-layers all --n-cpu-moe 30 --threads 8 --parallel 1 --cache-type-k q8_0 --cache-type-v q8_0 --flash-attn on --lazy-mode on --load-mode none"
    p = subprocess.Popen([exe, "--model", G[m]] + a.split(), env=env, stdout=subprocess.DEVNULL, stderr=open(os.path.join(D, "server.log"), "w"))
    for _ in range(150):
        try: urllib.request.urlopen(L.URL + "/health", timeout=3); return p
        except Exception: time.sleep(2)
        if p.poll() is not None: break
    p.kill(); raise SystemExit("server did not start, see server.log")
def ask(text, seed):
    body = {"messages": [{"role": "user", "content": text}], "temperature": .6, "top_p": .95, "top_k": 20, "seed": seed, "max_tokens": MAXT}
    t = time.time(); r = json.load(urllib.request.urlopen(urllib.request.Request(L.URL + "/v1/chat/completions", json.dumps(body).encode(), {"Content-Type": "application/json"}), timeout=5400))
    c = r["choices"][0]; return {"answer": c["message"].get("content") or "", "tok": r["usage"]["completion_tokens"], "s": time.time() - t, "fin": c["finish_reason"], "tps": r.get("timings", {}).get("predicted_per_second")}
def report():
    d = collections.defaultdict(list)
    for r in rows(): d[r["t"], r["m"]].append((U.T[r["t"]][1](r["answer"]), r))
    print("%-17s" % "task", *("%-26s" % m for m in G))
    for t in U.T: print("%-17s" % t, *("%-26s" % (" ".join("%.2f%s" % (s, "c" if r["fin"] == "length" else "") for s, r in d[t, m]) or "-") for m in G))
    for m in G:
        x = [y for t in U.T for y in d[t, m]]
        if x: print(m, "| mean %.1f%%" % (100 * sum(s for s, _ in x) / len(x)), "| perfect %d/%d" % (sum(s == 1 for s, _ in x), len(x)), "| cut", sum(r["fin"] == "length" for _, r in x), "| %.0f s, %.0f tokens, %.0f tok/s" % tuple(sum(r[k] or 0 for _, r in x) / len(x) for k in ("s", "tok", "tps")))
def check():
    code = lambda *f: "```python\nimport collections\nfrom functools import lru_cache\n" + "\n".join(inspect.getsource(x) for x in f) + "\n```"
    for t, name, f in (("code cache", "simuler", U.ref_cache), ("code grille", "trajet", U.ref_grid), ("code chiffres", "compte", U.ref_digits), ("code bugs", "fifo", U.ref_fifo)):
        assert U.T[t][1](code(f).replace(f.__name__, name)) == 1, t
    assert U.T["code bugs"][1]("```python\n" + U.BUG + "```") < .6 and U.T["sql"][1]("```sql\n" + U.SQL + "\n```") == 1 and U.T["sql"][1]("DROP TABLE clients") == 0
    brute = lambda n: sum(all(a != b for a, b in zip(str(k), str(k)[1:])) and sum(map(int, str(k))) % 7 == 0 for k in range(1, n + 1))
    assert all(U.ref_digits(n) == brute(n) for n in (6, 7, 77, 100, 707, 4321, 30000)) and U.crc(b"123456789") == 0x29B1
    assert U.m_wait("PP", U.F(1, 2)) == 6 and U.m_wait("PFP", U.F(1, 2)) == 10
    for t, (q, g) in U.T.items(): assert g("REPONSE: rien") == 0 and g("") == 0, t
    print(len(U.T), "tasks, graders OK")
if __name__ == "__main__":
    if sys.argv[1] == "check": check()
    elif sys.argv[1] == "report": report()
    else:
        ctypes.windll.kernel32.SetThreadExecutionState(0x80000001); done = {(r["m"], r["t"], r["rep"]) for r in rows()}
        for rep in range(1, int(sys.argv[2]) + 1):
            for m in G:  # one model at a time
                todo = [t for t in U.T if (m, t, rep) not in done]
                if not todo: continue
                p = server(m)
                try:
                    for t in todo:
                        try: r = ask(U.T[t][0], rep * 100)
                        except Exception as e:
                            print("ERR", m, t, rep, repr(e)[:150], flush=True); p.kill(); p.wait(); p = server(m); continue
                        r.update(m=m, t=t, rep=rep, score=U.T[t][1](r["answer"]))
                        with open(RES, "a", encoding="utf-8") as f: f.write(json.dumps(r, ensure_ascii=False) + "\n")
                        print(time.strftime("%d %H:%M"), m, rep, t, "%.2f" % r["score"], "%d tok %.0f s" % (r["tok"], r["s"]), r["fin"], flush=True)
                finally: p.kill(); p.wait()
        report()
