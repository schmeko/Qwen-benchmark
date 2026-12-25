"""Scores des 27 questions difficiles, calculés à partir des réponses brutes de resultats/. Usage : python scores.py
Le code Python écrit par les modèles n'est PAS exécuté : pour ces questions, on reprend la note enregistrée pendant le test.
Pour l'exécuter et recalculer aussi ces notes (environnement isolé seulement) : python scores.py --executer-code"""
import json, os, sys
import ultra_tasks as U
sys.stdout.reconfigure(encoding="utf-8"); D = os.path.join(os.path.dirname(os.path.abspath(__file__)), "resultats"); RUN = "--executer-code" in sys.argv
CAT = {"Code": ["code regex", "code json", "code cache", "code grille", "code chiffres", "code bugs", "sql", "lire du code"],
       "Maths": ["bracelets", "indicatrice", "attente", "chemins", "matrices"],
       "Technique": ["reseau", "circuit", "triphase", "automate", "registres", "crc", "mecanique", "chimie", "decalage"],
       "Logique, optimisation, document": ["atelier", "sac", "maisons", "ordre impossible", "journal"]}
assert sorted(t for c in CAT.values() for t in c) == sorted(U.T)
def load(n): return [json.loads(l) for l in open(os.path.join(D, n), encoding="utf-8")]
def note(r): return r["score"] if r["t"].startswith("code") and not RUN else U.T[r["t"]][1](r["answer"])
first = load("ultra.jsonl") + load("opus.jsonl"); redo = {(r["m"], r["t"], r["rep"]): r for r in load("ultra_long.jsonl")}
cut = {(r["m"], r["t"], r["rep"]) for r in first if r["fin"] == "length"}; assert cut == set(redo), "reprises et réponses coupées ne correspondent pas"
for r in first + list(redo.values()):
    r["note"] = note(r)
    if abs(r["note"] - r["score"]) > 1e-6: print("NOTE DIFFÉRENTE de celle du test :", r["m"], r["t"], r["rep"], r["score"], "->", r["note"])
models = list(dict.fromkeys(r["m"] for r in first)); second = [redo.get((r["m"], r["t"], r["rep"]), r) for r in first]
def pick(R, m, c=None): x = [r for r in R if r["m"] == m and (c is None or r["t"] in CAT[c])]; assert len(x) == 3 * len(CAT[c] if c else U.T); return x
def pct(x): return ("%.1f %%" % (100 * sum(r["note"] for r in x) / len(x))).replace(".", ",")
def full(x): return "%d/%d" % (sum(r["note"] == 1 for r in x), len(x))
print("| Modèle | Score avant | Parfaites avant | Coupées | Score après | Parfaites après | Encore coupées | Temps moyen (1re chance) |\n|---|---|---|---|---|---|---|---|")
for m in models:
    a, b = pick(first, m), pick(second, m)
    print("|", " | ".join([m, pct(a), full(a), str(sum(r["fin"] == "length" for r in a)), pct(b), full(b), str(sum(r["fin"] in ("length", "maxPredictedTokensReached") for r in b)), "%.0f s" % (sum(r["s"] for r in a) / len(a))]), "|")
for name, R in (("avant", first), ("après", second)):
    qwen = [m for m in models if "Qwen" in m]  # les temps d'Opus, par Internet, ne sont pas comparables
    print("\nPar catégorie, %s la deuxième chance :\n\n| Catégorie | Questions |" % name, " | ".join(models + ["Temps moyen, " + m for m in qwen]), "|\n|---|---|" + "---|" * len(models + qwen))
    for c in CAT: print("| %s | %d x 3 |" % (c, len(CAT[c])), " | ".join(["%s (%s)" % (pct(pick(R, m, c)), full(pick(R, m, c))) for m in models] + ["%.0f s" % (sum(r["s"] for r in x) / len(x)) for m in qwen for x in [pick(R, m, c)]]), "|")
