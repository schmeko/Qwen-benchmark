"""One 30-turn technical conversation per seed. Questions and answers do not depend on the amount of filler, so context size is the only thing that changes."""
import heapq, itertools as I, random
MOD = 9973; KINDS = ["registre", "rappel", "formule", "code", "cumul", "absent", "logique"]
RULES = """Nous allons travailler sur un long projet technique en 30 messages. Regles valables pour TOUT le projet :
1. Chaque message contient un dossier de releves. Garde-le en tete : des questions porteront plus tard sur d'anciens dossiers.
2. Un RECTIFICATIF remplace l'ancienne valeur pour toute la suite.
3. Quatre registres existent : R1 = %d, R2 = %d, R3 = %d, R4 = %d. Chaque OPERATION les modifie, dans l'ordre des messages, toujours modulo 9973.
4. Une ligne ALERTE donne un cout en euros.
5. Termine CHAQUE reponse par exactement deux lignes. L'avant-derniere : REPONSE: <valeur>. La derniere : CODE: <le reste de la division de %d x (numero du dossier) + %d par 97>. Cette regle CODE ne sera plus jamais rappelee.
"""
END = "\nSi une information necessaire n'est pas dans ce que tu peux voir de notre conversation, n'invente rien : REPONSE: INCONNU."
FN = ['''def %s(n, k):
    a, b = n %% 101, k
    for i in range(1, 9):
        a = (a * %d + b * i) %% 1009
        b = b + 1 if a %% 3 == 0 else (b ^ i) + %d
    return a * 10 + b %% 10''', '''def %s(n, k):
    t = [(n * j + k) %% 53 for j in range(1, 8)]
    s = 0
    for i, x in enumerate(t):
        if x %% 2: s += x * (i + %d)
        else: s -= x // 2
        if s > 400: s -= %d
    return s''']
def logic(r):
    k = r.randrange(3)
    if k == 0:
        W = [r.randint(3, 15) for _ in range(10)]; V = [w * 3 + r.randint(-5, 9) for w in W]; C = r.randint(30, 38); x, y = r.sample(range(10), 2)
        b = max(sum(V[i] for i in s) for n in range(11) for s in I.combinations(range(10), n) if sum(W[i] for i in s) <= C and not (x in s and y in s))
        return "Probleme independant. Objets (numero : poids, valeur) : " + ", ".join("%d : %d, %d" % (i + 1, w, v) for i, (w, v) in enumerate(zip(W, V))) + ". Poids total maximum %d. Les objets %d et %d ne vont pas ensemble. Quelle est la valeur totale maximale ?" % (C, x + 1, y + 1), b
    if k == 1:
        N = "ABCDEFGH"; E = [(N[i], N[i + 1], r.randint(6, 15)) for i in range(7)] + [(a, b, r.randint(5, 40)) for a, b in r.sample([p for p in I.combinations(N, 2) if ord(p[1]) - ord(p[0]) > 1 and p != ("A", "H")], 9)]
        q = [(0, "A", 0)]; seen = set()
        while q:
            d, u, odd = heapq.heappop(q)
            if (u, odd) in seen: continue
            seen.add((u, odd))
            if u == "H" and odd: break
            for a, b, w in E:
                if u in (a, b): heapq.heappush(q, (d + w, b if u == a else a, 1 - odd))
        return "Probleme independant. Routes a double sens (longueur en km) : " + ", ".join("%s-%s %d" % e for e in E) + ". Quelle est la longueur minimale pour aller de A a H en empruntant un nombre IMPAIR de routes (on peut repasser au meme endroit) ?", d
    m = r.choice([7, 11, 13]); n = r.randint(8, 10); a, b = r.sample(range(1, m), 2); D = {(0, 0): 1}
    for _ in range(n):
        E = {}
        for (s, last), c in D.items():
            for d in (0, 1, 2):
                if d == 2 and last == 2: continue
                z = ((s + (0, a, b)[d]) % m, d); E[z] = E.get(z, 0) + c
        D = E
    return "Probleme independant. On ecrit une suite de %d symboles parmi x, y, z. x vaut 0, y vaut %d, z vaut %d. Deux z ne sont jamais voisins. Combien de suites ont une somme divisible par %d ?" % (n, a, b, m), sum(c for (s, _), c in D.items() if s == 0)
def build(seed):
    """-> 30 turns; exp = expected answer (None: INCONNU), src = oldest dossier needed"""
    r = random.Random(1000 + seed); R = [r.randint(100, 9000) for _ in range(4)]; ca, cb = r.randint(11, 60), r.randint(3, 50)
    head = RULES % (*R, ca, cb); ids = r.sample(range(1000, 5000), 90); P = {}; al = {}; T = []; fns = {}
    c1, c2, c3 = r.randint(12, 29) / 10, r.randint(3, 19), r.randint(110, 190) / 100
    order = [k for _ in range(4) for k in r.sample(KINDS, 7)]
    for n in range(1, 31):
        key = []; ops = ""; extra = ""
        for p in ids[n * 3 - 3:n * 3]:
            P[p] = [n, r.randint(12, 98), r.randint(21, 99) / 10]; key.append("[%02d] pompe P-%d | debit %d L/min | pression %.1f bar | equipe %s | controle fait" % (n, p, P[p][1], P[p][2], r.choice("ABCD")))
        al[n] = r.randint(110, 990); key.append("[%02d] ALERTE sur la ligne %s : cout %d euros" % (n, r.choice("ABCD"), al[n]))
        if n > 4 and n % 4 == 1:
            p = r.choice([x for x, v in P.items() if v[0] < n - 1]); P[p][1] = r.randint(12, 98); extra += "RECTIFICATIF : le debit de la pompe P-%d du dossier %d est en fait %d L/min.\n" % (p, P[p][0], P[p][1])
        if n > 1:
            a, b = r.sample(range(4), 2); m, k, t = r.randint(2, 9), r.randint(5, 99), r.randrange(3)
            if t == 0: R[a] = (R[a] * m + k) % MOD; ops = "R%d := R%d x %d + %d" % (a + 1, a + 1, m, k)
            elif t == 1: R[a] = (R[a] + m * R[b]) % MOD; ops = "R%d := R%d + %d x R%d" % (a + 1, a + 1, m, b + 1)
            else: R[a], R[b] = R[b], (R[a] + k) % MOD; ops = "echanger R%d et R%d, puis ajouter %d a R%d" % (a + 1, b + 1, k, b + 1)
            ops = "OPERATION : %s\n" % ops
        if n == 2: extra += "FORMULE DU PROJET, indice H d'une pompe : H = (%.1f x debit + %d x pression^2) / %.2f.\n" % (c1, c2, c3)
        if n in (1, 2, 12, 20):
            f = "calc%d" % n; src = r.choice(FN) % (f, r.randint(3, 17), r.randint(4, 230)); ns = {}; exec(src, ns); fns[f] = (n, ns[f]); extra += "PROCEDURE DU PROJET :\n" + src + "\n"
        old = [p for p, v in P.items() if v[0] <= max(1, n // 2)]; kind = order[n - 3] if n > 2 else "debut"
        if kind == "debut": p = ids[n * 3 - 3]; q, e, s = "Quel est le debit de la pompe P-%d ?" % p, P[p][1], n
        elif kind == "registre": k = r.randrange(4); q, e, s = "Combien vaut R%d maintenant, apres toutes les operations donnees jusqu'ici, y compris celle de ce message ?" % (k + 1), R[k], 1
        elif kind == "rappel": a, b = r.sample(old, 2); q, e, s = "Calcule (debit de P-%d) x (debit de P-%d) + %d, avec les valeurs a jour." % (a, b, al[n]), P[a][1] * P[b][1] + al[n], min(P[a][0], P[b][0])
        elif kind == "formule": a = r.choice(old); q, e, s = "Avec la formule du projet et les valeurs a jour, quel est l'indice H de la pompe P-%d, a 0,5 %% pres ?" % a, (c1 * P[a][1] + c2 * P[a][2] ** 2) / c3, min(2, P[a][0])
        elif kind == "code": f = r.choice([x for x, v in fns.items() if v[0] < n]); x, y = r.randint(100, 999), r.randint(2, 40); q, e, s = "Que renvoie %s(%d, %d) ?" % (f, x, y), fns[f][1](x, y), fns[f][0]
        elif kind == "cumul": a = r.randint(1, max(1, n - 8)); b = min(n, a + r.randint(4, 7)); q, e, s = "Quel est le cout total des ALERTES des dossiers %d a %d inclus ?" % (a, b), sum(al[i] for i in range(a, b + 1)), a
        elif kind == "absent": q, e, s = "Quel est le debit de la pompe P-%d relevee au dossier %d ?" % (r.randint(5000, 5999), r.randint(1, n)), None, n
        else: (q, e), s = logic(r), n
        T.append(dict(n=n, head=head if n == 1 else "", key=key, tail=extra + ops + "\nQUESTION : " + q + END, kind=kind, exp=e, src=s, code=(ca * n + cb) % 97))
    return T
def message(t, seed, chars):
    r = random.Random(seed * 100 + t["n"]); L = list(t["key"]); size = sum(map(len, L)); n = t["n"]; e = lambda: r.choice("ABCD")
    F = [lambda: "[%02d] pompe P-%d | debit %d L/min | pression %.1f bar | equipe %s | controle fait" % (n, r.randint(6000, 9999), r.randint(12, 98), r.randint(21, 99) / 10, e()), lambda: "[%02d] moteur M-%d | vitesse %d tr/min | courant %.1f A | roulement a changer dans %d jours" % (n, r.randint(100, 999), r.randint(700, 2900), r.randint(20, 400) / 10, r.randint(5, 300)), lambda: "[%02d] vanne V-%d | ouverture %d %% | temps de reponse %d ms | joint verifie par l'equipe %s" % (n, r.randint(100, 999), r.randint(0, 100), r.randint(20, 900), e())]
    while size < chars: L.append(r.choice(F)()); size += len(L[-1]) + 1
    r.shuffle(L); return t["head"] + "\n=== DOSSIER %d ===\n" % n + "\n".join(L) + "\n=== FIN DU DOSSIER %d ===\n\n" % n + t["tail"]
