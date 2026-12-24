"""Real check of LM Studio's overflow policies on a small window. usage: essai_debordement.py"""
import long as G
G.LM = G.Pont(); G.start("Qwen 4", 8192)
rnd = lambda k: "Dossier %d. Le code secret du dossier %d est %d.\n" % (k, k, 1000 + 37 * k) + "Remplissage sans importance numero %d. " % k * 180
msgs = []
for k in range(1, 9): msgs += [{"role": "user", "content": rnd(k)}, {"role": "assistant", "content": "Note."}]
msgs += [{"role": "user", "content": "Donne le code secret des dossiers 1, 4 et 8. Ecris INCONNU si tu ne vois pas le dossier."}]
print("taille envoyee", G.LM("tokens", text="".join(m["content"] for m in msgs))["n"])
for mode in ("plein", "glisse", "milieu"):
    try: r = G.ask(msgs, 2000, mode); print(mode, "| lu", r["ptok"], "| ecrit", r["tok"], "|", r["fin"], "|", repr(r["answer"][:300]))
    except G.Refus as e: print(mode, "| REFUS", str(e)[:300])
print("attendu 1037, 1148, 1296"); G.LM("unload"); G.LM.p.stdin.close()
