"""Scores des longues conversations, calculés à partir des réponses brutes de resultats/. Usage : python scores_long.py
Les questions et les bonnes réponses sont refaites par long_tasks.py. Le code écrit par les modèles n'est jamais exécuté.
Note d'origine : celle donnée pendant le test. Note corrigée : mêmes règles, sans deux erreurs de lecture du correcteur (voir corrige).
Dans les tableaux, « 76 → 79/90 » veut dire 76 à l'origine et 79 après correction. Le pourcentage est celui de la note corrigée.
Mal présentée : bonne valeur, mais pas sur la ligne REPONSE demandée (voir ailleurs). Comptée à part, dans aucune des deux notes."""
import collections, re
import long as G, long_tasks as K, prompt_lab as L
def corrige(t, a):
    """« REPONSE: R4 = 6281 » était lu 4 : on lit ce qui suit le dernier « = ». INCONU et INCONNO, fautes de frappe, valent INCONNU."""
    v = re.sub(r"\binc+on+[uo]\b", "inconnu", L.last("REPONSE", a)); return G.grade(t, "REPONSE: " + (v if "inconnu" in v else v.rsplit("=", 1)[-1]))
def ailleurs(t, r):
    """bonne valeur à la fin de la réflexion (la réponse visible est vide), ou à la fin du texte sans ligne REPONSE"""
    if not r["answer"].strip(): return "réflexion" if r["fin"] == "eosFound" and corrige(t, r["think"])["ok"] else ""
    z = [] if L.last("REPONSE", r["answer"]) else re.findall(r"-?\d[\d  .,\u202f]*", re.sub(r"(?im)^.*code.*$", "", r["answer"].replace("*", "")))
    return "texte" if z and corrige(t, "REPONSE: " + z[-1])["ok"] else ""
t = dict(exp=6281, kind="registre", code=0)
assert corrige(t, "REPONSE: R4 = 6281")["ok"] and not corrige(t, "REPONSE: R4 = 4")["ok"] and corrige(dict(t, exp=None), "REPONSE: INCONU")["ok"] and not corrige(t, "REPONSE: INCONU")["ok"]

R = G.load("resultats/long.jsonl"); S = G.load("resultats/long_resumes.jsonl"); M = list(G.KEY); OVER = ("glisse", "milieu", "resume"); T = {s: K.build(s) for s in G.SEEDS}
assert R and S, "il manque resultats/long.jsonl ou resultats/long_resumes.jsonl"
for r in R:
    t = T[r["seed"]][r["n"] - 1]; g = G.grade(t, r["answer"]); c = corrige(t, r["answer"])
    if any(g[k] != r[k] for k in g): print("NOTE DIFFÉRENTE de celle du test :", r["m"], r["mode"], r["cible"], r["seed"], r["n"], r["err"], "->", g["err"])
    r.update(cor=c["ok"], err=c["err"], ail=ailleurs(t, r), vide=not r["answer"].strip(), fin="refus" if r["fin"].startswith("refus") else r["fin"])
    r["coupe"] = any(s["m"] == "Qwen 4" and s["seed"] == r["seed"] and s["n"] < r["n"] and s["fin"] != "eosFound" for s in S)  # un résumé de Qwen 4 a déjà été coupé dans cette conversation
def pick(m, f=lambda r: True): return [r for r in R if r["m"] == m and f(r)]
def tot(A, k): return sum(r[k] for r in A)
def part(A, k): return ("%d/%d (%.1f %%)" % (tot(A, k), len(A), 100 * tot(A, k) / len(A))).replace(".", ",")
def note(A): a, b = tot(A, "ok"), tot(A, "cor"); return ("%d → " % a if a != b else "") + part(A, "cor")
def sec(A): return "%.0f s" % (tot(A, "s") / len(A))
def table(title, head, rows): print("\n**%s**\n\n| %s |\n|%s" % (title, " | ".join(head), "---|" * len(head))); [print("|", " | ".join(map(str, x)), "|") for x in rows]
def both(f, *cells): return [c(pick(m, f)) for c in cells for m in M]
def where(r): return ["`%s` %s" % (r["mode"], format(r["cible"], ",").replace(",", " ")), r["seed"], r["n"]]

table("Total", ["Modèle", "Réponses", "Note d'origine", "Note corrigée", "Mal présentées (à part)", "Règle CODE", "Tokens écrits par réponse", "Temps moyen", "Temps total"],
      [[m, len(A), part(A, "ok"), part(A, "cor"), sum(bool(r["ail"]) for r in A), part(A, "code_ok"), "%.0f" % (tot(A, "tok") / len(A)), sec(A), ("%.1f h" % (tot(A, "s") / 3600)).replace(".", ",")] for m in M for A in [pick(m)]])
ESSAIS = [("`%s` %s" % (a, format(b, ",").replace(",", " ")), lambda r, a=a, b=b: (r["mode"], r["cible"]) == (a, b)) for a, b in G.CONF]
table("Par essai", ["Essai", *M, *["Temps, " + m for m in M]], [[n, *both(f, note, sec)] for n, f in ESSAIS])
seeds = lambda A: " / ".join(str(sum(r["cor"] for r in A if r["seed"] == s)) for s in G.SEEDS if any(r["seed"] == s for r in A))
table("Par essai : note corrigée de chaque conversation, et règle CODE", ["Essai", *["Conversations 1 / 2 / 3, " + m for m in M], *["CODE, " + m for m in M]], [[n, *both(f, seeds, lambda A: part(A, "code_ok"))] for n, f in ESSAIS])
KINDS = ["debut", *K.KINDS]; full = lambda r: r["mode"] == "plein"; over = lambda r: r["mode"] in OVER; miss = lambda A: len(A) - tot(A, "cor")
table("Par genre de question, tous les essais", ["Genre", "Réponses par modèle", *["Justes, " + m for m in M], *["Erreurs, " + m for m in M], *["Temps, " + m for m in M]], [[k, len(pick(M[0], f)), *both(f, note, miss, sec)] for k in KINDS for f in [lambda r: r["kind"] == k]])
table("Par genre de question, quand tout tient dans la fenêtre (`plein`) ou non (`glisse`, `milieu`, `resume`)", ["Genre", *["`plein`, " + m for m in M], *["Dépassée, " + m for m in M]], [[k, *both(lambda r: full(r) and r["kind"] == k, note), *both(lambda r: over(r) and r["kind"] == k, note)] for k in KINDS])
table("Selon la place du message dans la conversation", ["Messages", *["`plein`, " + m for m in M], *["Dépassée, " + m for m in M]], [["%d à %d" % (a, a + 9), *both(lambda r: full(r) and a <= r["n"] < a + 10, note), *both(lambda r: over(r) and a <= r["n"] < a + 10, note)] for a in (1, 11, 21)])
ERR = ["réponse fausse", "dit inconnu", "sans reponse"]; errs = lambda A: [sum(r["err"] == e for r in A) for e in ERR]
table("Types d'erreur (note corrigée)", ["Modèle", "Réponse fausse", "Dit inconnu", "Sans réponse"], [[m, *errs(pick(m))] for m in M])
FIN = {"maxPredictedTokensReached": "Limite de 16 000 tokens", "contextLengthReached": "Fenêtre pleine", "refus": "Refus de LM Studio (`arret`)", "eosFound": "Réponse restée dans la réflexion"}
table("Réponses vides, par cause", ["Modèle", "Total", *FIN.values()], [[m, len(A), *[sum(r["fin"] == f for r in A) for f in FIN]] for m in M for A in [pick(m, lambda r: r["vide"])]])
table("Quand l'information demandée n'était plus dans la fenêtre (estimation, hors questions « absent »)", ["Modèle", "Essai", "Questions", "Juste", "Dit inconnu", "Réponse fausse", "Sans réponse"], [[m, "`%s`" % e, len(A), tot(A, "cor"), x[1], x[0], x[2]] for m in M for e in OVER for A in [pick(m, lambda r: r["mode"] == e and r["perdu"] and r["exp"] is not None)] for x in [errs(A)]])
table("Résumés automatiques (`resume`)", ["Modèle", "Résumés", "Coupés par la limite de 12 000 tokens", "dont vides"], [[m, len(A), sum(s["fin"] != "eosFound" for s in A), sum(s["text"] == "(resume vide)" for s in A)] for m in M for A in [[s for s in S if s["m"] == m]]])
table("Effet des résumés coupés de Qwen 4 : mêmes messages, les deux modèles", ["Messages de `resume`", *M], [[n, *both(lambda r: r["mode"] == "resume" and r["coupe"] == c, note)] for n, c in (("Avant toute coupure", False), ("Après au moins une coupure", True))])
table("Notes corrigées, cas par cas", ["Modèle", "Essai", "Conversation", "Message", "Bonne réponse", "Écrit par le modèle"], [[r["m"], *where(r), "INCONNU" if r["exp"] is None else r["exp"], L.last("REPONSE", r["answer"])] for r in R if r["ok"] != r["cor"]])
table("Justes mais mal présentées, cas par cas", ["Modèle", "Essai", "Conversation", "Message", "Bonne réponse", "Où"], [[r["m"], *where(r), "INCONNU" if r["exp"] is None else r["exp"], "fin de la réflexion, réponse vide" if r["ail"] == "réflexion" else "dans le texte, sans ligne REPONSE"] for r in R if r["ail"]])
