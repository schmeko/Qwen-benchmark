"""Vraie différence ou hasard ? Écart entre Qwen 4 et Qwen 3.6, avec un intervalle à 95 %. Usage : python incertitude.py
Méthode (bootstrap) : on tire au sort les questions, avec remise, 20 000 fois, et on recalcule l'écart à chaque fois.
Les notes viennent de scores.py et scores_long.py (note corrigée). Aucun modèle n'est lancé, aucun code des modèles n'est exécuté.
shortcut: les questions d'une même conversation sont tirées comme si elles étaient indépendantes, l'incertitude réelle est donc un peu plus grande. À revoir s'il y a un jour plus de 3 conversations."""
import collections, contextlib, os, random, sys
with open(os.devnull, "w", encoding="utf-8") as nul, contextlib.redirect_stdout(nul): import scores as H, scores_long as C  # sans réafficher leurs tableaux
sys.stdout.reconfigure(encoding="utf-8"); random.seed(1); A, B = C.M; N = 20000
def calcul(d):
    """d : écart de chaque question, entre -1 et 1 -> écart moyen en points, bas et haut de l'intervalle, conclusion"""
    x = sorted(sum(random.choices(d, k=len(d))) for _ in range(N)); e, bas, haut = (round(100 * v / len(d), 1) for v in (sum(d), x[int(.025 * N)], x[int(.975 * N)]))
    return e, bas, haut, B + " devant" if bas > 0 else A + " devant" if haut < 0 else "trop petit pour conclure"
assert calcul([1] * 9) == (100, 100, 100, "Qwen 4 devant") and calcul([-1] * 9)[3] == "Qwen 3.6 devant" and calcul([1, -1] * 9)[3] == "trop petit pour conclure"
def ligne(nom, R, question, note):
    g = collections.defaultdict(list); [g[r["m"], question(r)].append(note(r)) for r in R if r["m"] in (A, B)]; moy = lambda m, q: sum(g[m, q]) / len(g[m, q])
    Q = sorted({q for _, q in g}); e, bas, haut, fin = calcul([moy(B, q) - moy(A, q) for q in Q]); p = lambda v: ("%+.1f" % v).replace(".", ",")
    return [nom, len(Q), p(e), "%s à %s" % (p(bas), p(haut)), fin]
dur = lambda nom, R: ligne(nom, R, lambda r: r["t"], lambda r: r["note"])
conv = lambda nom, f: ligne(nom, [r for r in C.R if f(r)], lambda r: (r["seed"], r["n"]), lambda r: r["cor"])
TETE = ["Questions différentes", "Écart, en points", "Intervalle à 95 %", "Conclusion"]

C.table("Écart entre Qwen 4 et Qwen 3.6 (positif : Qwen 4 devant)", ["Partie", *TETE], [
    dur("Questions difficiles, avant la deuxième chance", H.first), dur("Questions difficiles, après la deuxième chance", H.second),
    conv("Conversations, tous les essais sauf `arret`", lambda r: r["mode"] != "arret"), conv("Conversations, `plein`", C.full),
    conv("Conversations, `glisse` et `milieu`", lambda r: r["mode"] in ("glisse", "milieu")), conv("Conversations, `resume`", lambda r: r["mode"] == "resume")])
C.table("Par catégorie de questions difficiles, après la deuxième chance", ["Catégorie", *TETE], [dur(c, [r for r in H.second if r["t"] in H.CAT[c]]) for c in H.CAT])
C.table("Par genre de question des conversations, quand tout tient dans la fenêtre (`plein`)", ["Genre", *TETE], [conv(k, lambda r, k=k: C.full(r) and r["kind"] == k) for k in C.KINDS])
