"""25 hard technical tasks. Every expected answer is computed here, never typed by hand."""
import collections, io, contextlib, ipaddress, itertools as I, json, math, random, re, sqlite3, unicodedata
from datetime import datetime, timedelta
from fractions import Fraction as F
from functools import lru_cache
import prompt_lab as L
L.SAFE |= {"heapq", "bisect", "copy"}
R = "\nTermine par une ligne : REPONSE: <valeur>"
CODE = " Donne seulement le code Python. Imports permis : collections, functools, heapq, itertools, math, string, typing, dataclasses. N'utilise ni eval ni exec."
def flt(*v, tol=.005):  # numbers separated by ;
    def g(s):
        p = L.last("REPONSE", s.replace("\u2212", "-")).split(";"); x = [L.num(q) for q in p]
        return sum(a is not None and abs(a - b) <= abs(b) * tol for a, b in zip(x, v)) / len(v)
    return g
def word(w):
    k = lambda x: re.sub(r"[^a-z0-9]", "", unicodedata.normalize("NFD", x.lower()).replace("0x", ""))
    return lambda s: float(k(L.last("REPONSE", s)) == k(w))
def frac(f):
    def g(s):
        t = L.last("REPONSE", s).replace(" ", ""); m = re.search(r"(\d+)/(\d+)", t); x = L.num(t)
        return float(F(int(m[1]), int(m[2])) == f if m and int(m[2]) else x is not None and abs(x - float(f)) < 1e-3)
    return g

# ---- code
def noimp(g, mod): return lambda s: 0. if re.search(r"^\s*(import|from)\s+%s\b" % mod, L.code_of(s), re.M) else g(s)
def c_regex():
    def out(m, t):
        try: return bool(re.fullmatch(m, t))
        except re.error: return "VE"
    P = [("a*b", "aaab"), ("a*b", "aaac"), ("(ab|c)+d?", "abcab"), ("(ab|c)+d?", "abcabdd"), ("[a-c]+[^x]", "abcz"), ("[a-c]+[^x]", "abcx"), ("a|", ""), ("a|", "a"), ("", ""), ("", "a"), (r"\*\.\\", "*.\\"), ("a.c", "abc"), ("a.c", "ac"), ("ab|cd", "abd"), ("ab|cd", "cd"), ("(a|b(c|d)*)+e", "abcdcae"), ("(a|b(c|d)*)+e", "cae"), ("()", ""), ("[^a-z0-9]?1", "-1"), ("x(y?z)*", "xzyzz"), ("x(y?z)*", "xyyz"), ("*a", "a"), ("(a", "a"), ("a)", "a"), ("[ab", "a"), ("a\\", "a"), ("(+a)", "a"), ("a|*b", "b")]
    C = [((m, t), out(m, t)) for m, t in P] + [(("a**", "a"), "VE"), (("a+?", "a"), "VE"), (("(a*)*b", "a" * 40), False), (("(a|a)*b", "a" * 40 + "b"), True), (("(a?)*c", "a" * 40), False)]
    return "Ecris une fonction Python correspond(motif, texte) qui renvoie True si le texte ENTIER correspond au motif, sinon False. Interdit d'utiliser le module re. Le motif accepte : caracteres ordinaires, . (n'importe quel caractere), classes [abc], [a-z] et [^...], quantificateurs * + ? (gourmands), alternative |, parentheses, et \\ devant un caractere pour le prendre tel quel. Une alternative ou un groupe peut etre vide. Un motif mal forme leve ValueError : parenthese ou crochet non ferme, parenthese fermante en trop, quantificateur sans rien avant lui, deux quantificateurs a la suite, \\ en fin de motif. La fonction doit rester rapide (moins d'une seconde) meme pour le motif (a*)*b avec 40 lettres a." + CODE, noimp(L.func("correspond", C), "re")
def c_json():
    P = ['{"a":[1,2.5,-3e2,true,false,null]}', ' [ ] ', '{}', '"\\u00e9\\n\\/\\\\"', '"\\ud83d\\ude00"', '01', '-', '-0', '1.', '.5', '1e5', '1E+2', '[1,]', '{"a":1,}', '{"a" 1}', '{a:1}', "'a'", '"a\nb"', '"\\x41"', '"\\u12G4"', '[1 2]', '1 2', '', '   ', 'tru', '{"a":1,"a":2}', '[[[[1]]],{"b":{}}]', '\u00a01', '"abc', '+1', '{"":""}', '\t\r\n12\n', '[1]]', '1.0', '{1:2}', '-1.5e-3']
    def out(x):
        try: return json.loads(x)
        except ValueError: return "VE"
    C = [((x,), out(x)) for x in P] + [(("NaN",), "VE"), (("-Infinity",), "VE"), ((None,), "VE")]
    return "Ecris une fonction Python lire(texte) qui analyse un texte JSON selon la norme RFC 8259 stricte et renvoie l'objet Python (dict, list, str, int, float, bool, None). Interdit d'utiliser json, ast ou eval. Un nombre sans point ni exposant donne un int, sinon un float. Les echappements \\uXXXX doivent marcher, y compris les paires de substitution (un emoji). Seuls espace, tabulation, retour chariot et saut de ligne comptent comme blancs. Cle repetee : la derniere gagne. Tout texte invalide (zeros en tete, virgule finale, caractere de controle brut dans une chaine, NaN, texte en trop...) ou une entree non str leve ValueError." + CODE, L.func("lire", C)
def ref_cache(cap, ops):
    d = {}; r = []; prev = None
    for i, o in enumerate(ops):
        t = o[1]
        if prev is not None and t < prev: raise ValueError
        prev = t; d = {k: e for k, e in d.items() if e[1] > t}
        if o[0] == "get":
            if o[2] in d: e = d[o[2]]; e[2] += 1; e[3] = i; r.append(e[0])
            else: r.append(None)
        else:
            _, _, k, v, du = o
            if du <= 0: raise ValueError
            if k in d: d[k] = [v, t + du, d[k][2] + 1, i]
            elif cap > 0:
                if len(d) >= cap: del d[min(d, key=lambda x: (d[x][2], d[x][3]))]
                d[k] = [v, t + du, 1, i]
    return r
def c_cache():
    rnd = random.Random(3); C = []
    for n in range(16):
        t = 0; ops = []
        for _ in range(60):
            t += rnd.choice([0, 0, 1, 1, 2]); k = rnd.choice("abcdefg")
            ops.append(("get", t, k) if rnd.random() < .55 else ("put", t, k, rnd.randint(1, 99), rnd.randint(2, 25)))
        cap = [0, 1, 2, 3, 4][n % 5]; C.append(((cap, ops), ref_cache(cap, ops)))
    C += [((2, [("put", 5, "a", 1, 3), ("get", 4, "a")]), "VE"), ((2, [("put", 5, "a", 1, 0)]), "VE"), ((2, []), []), ((1, [("put", 0, "a", 7, 5), ("get", 5, "a")]), [None]), ((1, [("put", 0, "a", 7, 5), ("get", 4, "a")]), [7])]
    return "Ecris une fonction Python simuler(capacite, ops) qui simule un cache et renvoie la liste des resultats des lectures, dans l'ordre. Chaque operation est un tuple : (\"get\", t, cle) ou (\"put\", t, cle, valeur, duree). Regles :\n- Au debut de chaque operation, toute entree dont l'heure d'expiration (heure du dernier put de cette cle + duree) est inferieure ou egale a t disparait.\n- get renvoie la valeur, ou None si la cle est absente. Un get reussi augmente de 1 le nombre d'utilisations de la cle.\n- put sur une cle presente remplace la valeur et l'expiration, et augmente de 1 son nombre d'utilisations.\n- put sur une cle absente la cree avec 1 utilisation. Si le cache est plein, on retire d'abord l'entree qui a le moins d'utilisations ; a egalite, celle dont le dernier get reussi ou put est le plus ancien dans l'ordre des operations.\n- Avec une capacite de 0, rien n'est jamais garde.\n- Une duree <= 0, ou un temps t plus petit que celui de l'operation precedente, leve ValueError." + CODE, L.func("simuler", C)
def ref_grid(G):
    H, W = len(G), len(G[0]); tp = collections.defaultdict(list)
    for r in range(H):
        for c in range(W):
            if G[r][c] == "S": s = (r, c)
            if G[r][c].isdigit(): tp[G[r][c]].append((r, c))
    q = collections.deque([(s, frozenset(), 0)]); seen = {(s, frozenset())}
    while q:
        (r, c), k, d = q.popleft(); x = G[r][c]
        if x == "E": return d
        n = [(r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1)] + ([p for p in tp[x] if p != (r, c)] if x.isdigit() else [])
        for a, b in n:
            if not (0 <= a < H and 0 <= b < W) or G[a][b] == "#": continue
            y = G[a][b]
            if y in "ABCD" and y.lower() not in k: continue
            k2 = k | {y} if y in "abcd" else k
            if ((a, b), k2) not in seen: seen.add(((a, b), k2)); q.append(((a, b), k2, d + 1))
    return -1
def c_grid():
    rnd = random.Random(8); C = []; n = collections.Counter()
    while len(C) < 18:
        G = [[rnd.choice("....###") for _ in range(11)] for _ in range(11)]
        for ch, (r, c) in zip("SEabcABCABC1122", rnd.sample([(r, c) for r in range(11) for c in range(11)], 15)): G[r][c] = ch
        G = ["".join(x) for x in G]; d = ref_grid(G)
        plain = ref_grid([re.sub("[ABC0-9]", "#", x) for x in G])
        if (d == -1 and n["no"] < 4) or (d > 12 and d != plain): n["no"] += d == -1; C.append(((G,), d))
    return "Ecris une fonction Python trajet(grille) qui renvoie le nombre minimal de pas pour aller de S a E, ou -1 si c'est impossible. La grille est une liste de chaines de meme longueur : # mur, . libre, S depart, E arrivee, a a d des cles, A a D des portes, chiffres des teleporteurs. Un pas = une case en haut, en bas, a gauche ou a droite. On ramasse une cle en passant dessus et on la garde ; on n'entre sur une porte que si on a la cle de la meme lettre ; plusieurs portes peuvent avoir la meme lettre. Chaque chiffre present apparait exactement deux fois ; depuis l'une des deux cases, on PEUT passer sur l'autre pour un pas. On peut repasser partout." + CODE, L.func("trajet", C)
def ref_digits(n):
    if n < 1: return 0
    D = list(map(int, str(n)))
    @lru_cache(None)
    def f(i, p, m, tight, started):
        if i == len(D): return int(started and m == 0)
        t = 0
        for d in range((D[i] if tight else 9) + 1):
            if started and d == p: continue
            t += f(i + 1, d, (m + d) % 7, tight and d == D[i], started or d > 0)
        return t
    return f(0, -1, 0, True, False)
def c_digits(): return "Ecris une fonction Python compte(n) qui renvoie le nombre d'entiers de 1 a n (inclus) dont deux chiffres voisins ne sont jamais egaux et dont la somme des chiffres est un multiple de 7. n peut aller jusqu'a 10**18 et la reponse doit arriver en moins d'une seconde. Si n < 1, renvoie 0." + CODE, L.func("compte", [((n,), ref_digits(n)) for n in (0, -5, 6, 7, 69, 70, 77, 100, 700, 707, 1000, 4321, 99999, 10**9, 123456789012, 10**18, 987654321987654321)])
def ref_fifo(mv):
    lots = collections.deque(); v = []; cost = 0
    for k, q, p in mv:
        if q <= 0: raise ValueError
        if k == "E": lots.append([q, p])
        elif k == "S":
            if sum(l[0] for l in lots) < q: raise ValueError
            while q:
                x = min(q, lots[0][0]); cost += x * lots[0][1]; v.append([x, lots[0][1]]); lots[0][0] -= x; q -= x
                if not lots[0][0]: lots.popleft()
        elif k == "R":
            if sum(l[0] for l in v) < q: raise ValueError
            while q:
                x = min(q, v[-1][0]); cost -= x * v[-1][1]; lots.appendleft([x, v[-1][1]]); v[-1][0] -= x; q -= x
                if not v[-1][0]: v.pop()
        else: raise ValueError
    return cost, sum(a * b for a, b in lots)
BUG = '''from collections import deque

def fifo(mouvements):
    lots = deque()
    ventes = []
    cout = 0
    for genre, quantite, prix in mouvements:
        if quantite < 0:
            raise ValueError("quantite")
        if genre == "E":
            lots.append([quantite, prix])
        elif genre == "S":
            if sum(l[0] for l in lots) <= quantite:
                raise ValueError("stock")
            while quantite > 0:
                lot = lots[0]
                pris = min(quantite, lot[0])
                cout += pris * lot[1]
                ventes.append(lot)
                lot[0] -= pris
                quantite -= pris
                if lot[0] == 0:
                    lots.popleft()
        elif genre == "R":
            if sum(v[0] for v in ventes) < quantite:
                raise ValueError("retour")
            while quantite > 0:
                vente = ventes[-1]
                pris = min(quantite, vente[0])
                cout -= pris * prix
                lots.append([pris, vente[1]])
                quantite -= pris
                if vente[0] == 0:
                    ventes.pop()
    return cout, sum(q * p for q, p in lots)
'''
def c_bug():
    rnd = random.Random(4); C = []
    while len(C) < 16:
        mv = [(rnd.choice("EEESSR"), rnd.randint(1, 9), rnd.randint(2, 20)) for _ in range(rnd.randint(5, 14))]
        mv = [(k, q, p if k == "E" else 0) for k, q, p in mv]
        try: r = ref_fifo(mv)
        except ValueError: r = "VE"
        if r == "VE" and sum(e == "VE" for _, e in C) > 3 or r != "VE" and not any(m[0] == "R" for m in mv): continue
        C.append(((mv,), r))
    C += [(([("E", 0, 5)],), "VE"), (([("X", 1, 5)],), "VE"), (([("E", 5, 2), ("S", 5, 0)],), (10, 0)), (([],), (0, 0))]
    return "Cette fonction calcule un stock en premier entre, premier sorti. Elle contient plusieurs erreurs.\n\nRegles voulues : chaque mouvement est (genre, quantite, prix). E = entree d'un lot au prix unitaire donne. S = sortie, on consomme les lots les plus anciens. R = retour client : on reprend les dernieres unites vendues et pas encore rendues, en commencant par la plus recente, a leur cout d'origine ; elles reviennent en tete du stock (la derniere unite reprise sera la premiere a ressortir). Le prix est ignore pour S et R. Une quantite <= 0, un genre inconnu, une sortie superieure au stock ou un retour superieur aux ventes non rendues levent ValueError ; sortir tout le stock est permis. La fonction renvoie (cout total des ventes moins les retours, valeur du stock final).\n\n```python\n" + BUG + "```\n\nCorrige toutes les erreurs et donne seulement le code complet corrige.", L.func("fifo", C)
SQL = """WITH v AS (SELECT substr(c.date,1,7) m, k.nom n, SUM(l.qte*l.prix) s FROM commandes c JOIN lignes l ON l.commande_id=c.id JOIN clients k ON k.id=c.client_id WHERE c.statut='validee' AND c.date LIKE '2025-%' GROUP BY m, n),
t AS (SELECT m, SUM(s) ca FROM v GROUP BY m), b AS (SELECT m, n, ROW_NUMBER() OVER (PARTITION BY m ORDER BY s DESC, n) r FROM v)
SELECT t.m, ca, b.n, SUM(ca) OVER (ORDER BY t.m), ROUND(100.0*(ca-LAG(ca) OVER (ORDER BY t.m))/LAG(ca) OVER (ORDER BY t.m),1) FROM t JOIN b ON b.m=t.m AND r=1 ORDER BY t.m"""
def db(seed):
    r = random.Random(seed); d = sqlite3.connect(":memory:"); N = ["Aubry", "Benali", "Colin", "Dupuis", "Eloy"]
    d.executescript("CREATE TABLE clients(id INTEGER, nom TEXT); CREATE TABLE commandes(id INTEGER, client_id INTEGER, date TEXT, statut TEXT); CREATE TABLE lignes(commande_id INTEGER, produit TEXT, qte INTEGER, prix INTEGER);")
    d.executemany("INSERT INTO clients VALUES(?,?)", [(i, n) for i, n in enumerate(N, 1)])
    for i in range(1, 46):
        d.execute("INSERT INTO commandes VALUES(?,?,?,?)", (i, r.randint(1, 5), "%d-%02d-%02d" % (r.choice([2024, 2025, 2025, 2025, 2026]), r.choice([1, 2, 3, 5, 6, 9, 11, 12]), r.randint(1, 28)), r.choice(["validee", "validee", "annulee", "en attente"])))
        for _ in range(r.randint(0, 3)): d.execute("INSERT INTO lignes VALUES(?,?,?,?)", (i, r.choice("PQR"), r.randint(1, 4), r.choice([10, 20, 30])))
    d.commit(); return d
def g_sql(s):
    b = re.findall(r"```(?:sql|sqlite)?\s*\n(.*?)```", s, re.S | re.I); q = (max(b, key=len) if b else s).strip().rstrip(";")
    if not re.match(r"(--[^\n]*\n|\s)*(with|select)\b", q, re.I): return 0.
    ok = 0
    for seed in range(1, 7):
        try:
            d = db(seed); e = d.execute(SQL).fetchall(); n = [0]
            def stop(): n[0] += 1; return n[0] > 3000
            d.set_progress_handler(stop, 10000); a = d.execute(q).fetchall()
            ok += len(a) == len(e) and all(len(x) == 5 and all((u == w) or (isinstance(u, (int, float)) and isinstance(w, (int, float)) and abs(u - w) < .051) for u, w in zip(x, y)) for x, y in zip(a, e))
        except sqlite3.Error: pass
    return ok / 6
def c_sql(): return "Base SQLite :\nclients(id, nom) -- noms tous differents\ncommandes(id, client_id, date, statut) -- date au format AAAA-MM-JJ, statut 'validee', 'annulee' ou 'en attente'\nlignes(commande_id, produit, qte, prix) -- prix unitaire entier ; une commande peut avoir zero, une ou plusieurs lignes\n\nEcris UNE requete SQLite qui donne, pour chaque mois de 2025 ou il y a au moins une ligne de commande validee, dans l'ordre des mois, exactement ces 5 colonnes :\n1. le mois (AAAA-MM)\n2. le chiffre d'affaires des commandes validees du mois\n3. le nom du client qui a le plus gros chiffre d'affaires ce mois-la (a egalite, le premier par ordre alphabetique)\n4. le chiffre d'affaires cumule depuis le premier mois affiche\n5. la variation en % du chiffre d'affaires par rapport au mois affiche juste avant, arrondie a 1 decimale (NULL pour le premier)\nDonne seulement la requete, dans un bloc de code.", g_sql
SNIP = '''def f(x, acc=[]):
    acc.append(x)
    return sum(acc)

class A:
    n = 1
    def __init__(self): self.n += 1
    def go(self): return [self.n]
class B(A):
    def go(self): return super().go() + [len(self.__class__.__mro__)]
class C(A):
    n = 5
    def go(self): return [A.n] + super().go()
class D(B, C):
    pass

def gen(n):
    recu = 0
    while n > 0:
        recu = (yield n + (recu or 0)) or recu
        n -= 2

fs = [lambda y, i=i: y * i + j for i in range(3) for j in range(4)]
g = gen(9)
out = [next(g), g.send(4), next(g), g.send(0), next(g)]
out += D().go()
out += [f(2), f(3, []), f(4), fs[5](10), fs[-1](1)]
a = b = [1, 2, 3, 4, 5, 6]
a[1:5:2] = b[::-3]
b += [a[-2]]
out += [len(a), a[1], a[3], a is b]
out += [-7 // 2, -7 % 3, round(2.5), round(3.5), 2 ** -1 == 0.5 != 1]
try:
    out.append(1)
    try: raise KeyError("k")
    finally: out.append(2)
except LookupError: out.append(3)
else: out.append(4)
print(",".join(str(int(v)) for v in out))'''
def c_out():
    b = io.StringIO()
    with contextlib.redirect_stdout(b): exec(SNIP, {"__name__": "x"})
    e = b.getvalue().strip()
    return "Sans executer le code, qu'affiche exactement ce programme (Python 3.12) ?\n\n```python\n" + SNIP + "\n```\nTermine par une ligne : REPONSE: <la ligne affichee>", lambda s: float(L.last("REPONSE", s).replace(" ", "").strip("`") == e)

# ---- maths
def m_bracelets():
    n = 10; ok = [t for t in I.product(range(3), repeat=n) if all(t[i] != t[i - 1] for i in range(n))]
    return len({min(min(u[i:] + u[:i] for i in range(n)) for u in (t, t[::-1])) for t in ok})
def m_phi():
    phi = lambda n: sum(math.gcd(n, k) == 1 for k in range(1, n + 1))
    return sum(n for n in range(1, 1001) if n % phi(n) == 0)
def m_wait(p="PFPPFP", h=F(1, 3)):  # expected throws until the pattern, solved exactly on the prefix automaton
    k = len(p); nx = lambda i, c: next(j for j in range(min(k, i + 1), -1, -1) if (p[:i] + c).endswith(p[:j]))
    M = [[F(int(i == j)) for j in range(k)] + [F(1)] for i in range(k)]
    for i in range(k):
        for c, q in (("P", h), ("F", 1 - h)):
            j = nx(i, c)
            if j < k: M[i][j] -= q
    return solve(M)[0]
def solve(M):
    n = len(M); M = [[F(x) for x in r] for r in M]
    for i in range(n):
        p = next(r for r in range(i, n) if M[r][i]); M[i], M[p] = M[p], M[i]; M[i] = [x / M[i][i] for x in M[i]]
        for r in range(n):
            if r != i: M[r] = [a - M[r][i] * b for a, b in zip(M[r], M[i])]
    return [r[-1] for r in M]
def m_paths():
    @lru_cache(None)
    def f(x, y): return 0 if min(x, y) < 0 or abs(x - y) > 3 or (x, y) in {(4, 4), (7, 6)} else 1 if x == y == 0 else f(x - 1, y) + f(x, y - 1)
    return f(10, 10)
def m_mat():
    n = 0
    for a, b, c, d in I.product(range(6), repeat=4):
        e, f, g, h = 9 - a - b, 9 - c - d, 9 - a - c, 9 - b - d; i = 9 - e - f
        n += all(0 <= z <= 5 for z in (e, f, g, h, i)) and a + d + i != 9
    return n

# ---- technique
def t_net():
    need = [("Atelier", 500), ("Bureaux", 120), ("Cameras", 250), ("Invites", 60), ("Serveurs", 28), ("Liaison 1", 2), ("Liaison 2", 2), ("Automates", 126)]
    a = int(ipaddress.ip_address("172.20.40.0")); r = {}
    for n, h in sorted(need, key=lambda x: -x[1]):
        b = max(2, math.ceil(math.log2(h + 2))); assert a % 2**b == 0; r[n] = ipaddress.ip_network((a, 32 - b)); a += 2**b
    assert all(x.subnet_of(ipaddress.ip_network("172.20.40.0/21")) for x in r.values())
    q = "On decoupe 172.20.40.0/21 en sous-reseaux de taille variable. On attribue les adresses dans l'ordre, sans trou, du besoin le plus grand au plus petit (a egalite, dans l'ordre de la liste), chaque fois avec le plus petit sous-reseau suffisant (adresses reseau et diffusion non utilisables par les machines). Besoins en machines : " + ", ".join("%s %d" % x for x in need) + ".\nDonne l'adresse de diffusion du sous-reseau Bureaux, la derniere adresse utilisable de Serveurs, et la premiere adresse utilisable de Liaison 2.\nTermine par une ligne : REPONSE: <adresse>; <adresse>; <adresse>"
    e = [str(r["Bureaux"][-1]), str(r["Serveurs"][-2]), str(r["Liaison 2"][1])]
    return q, lambda s: sum(x.strip(" .`") == y for x, y in zip(L.last("REPONSE", s).split(";"), e)) / 3
def t_circuit():
    # unknown B, F, C ; A = 24 V, D = 9 V
    res = [("A", "B", 120), ("A", "C", 180), ("B", "F", 100), ("F", "C", 220), ("B", "0", 270), ("F", "0", 390), ("C", "0", 150), ("C", "D", 68), ("B", "D", 470)]
    V = {"A": F(24), "D": F(9), "0": F(0)}; U = ["B", "F", "C"]; M = []
    for u in U:
        row = [F(0)] * 4
        for a, b, r in res:
            if u in (a, b):
                o = b if u == a else a; row[U.index(u)] += F(1, r)
                if o in V: row[3] += V[o] / r
                else: row[U.index(o)] -= F(1, r)
        M.append(row)
    x = dict(zip(U, solve(M))); i = lambda a, b, r: 1000 * float(a - b) / r
    q = "Circuit continu. Noeuds : A, B, C, D, F et la masse. Une source ideale de 24 V a son + sur A et son - a la masse. Une source ideale de 9 V a son + sur D et son - a la masse. Resistances : " + ", ".join("%s-%s %d ohms" % (a, "masse" if b == "0" else b, r) for a, b, r in res) + ".\nCalcule le potentiel de C en volts, puis le courant qui va de B vers F en mA (negatif s'il va dans l'autre sens), a 0,5 % pres.\nTermine par une ligne : REPONSE: <V>; <mA>"
    return q, flt(float(x["C"]), i(x["B"], x["F"], 100))
def t_tri():
    P1, P2, P3 = 15000 / .89, 2 * 5500 / .86, 9000; Q1, Q2 = P1 * math.tan(math.acos(.82)), P2 * math.tan(math.acos(.76)); P = P1 + P2 + P3; Q = Q1 + Q2
    Qc = Q - .4 * P; C = Qc / (3 * 400**2 * 2 * math.pi * 50) * 1e6; I2 = math.hypot(P, .4 * P) / (math.sqrt(3) * 400)
    return "Un atelier est alimente en triphase 400 V entre phases, 50 Hz. Il contient : un moteur de 15 kW utiles (rendement 0,89, cos phi 0,82), deux moteurs identiques de 5,5 kW utiles chacun (rendement 0,86, cos phi 0,76) et un four resistif equilibre de 9 kW. Tout fonctionne a pleine charge. On branche une batterie de trois condensateurs identiques en triangle pour ramener la tangente phi globale a 0,4.\nDonne la capacite de chaque condensateur en microfarads, puis le courant de ligne total apres compensation en amperes, a 0,5 % pres.\nTermine par une ligne : REPONSE: <microfarads>; <amperes>", flt(C, I2)
def t_plc():
    M = Q1 = Q2 = False; T = U = C = N = 0
    for k in range(1, 81):
        i1, i2 = k in (3, 34, 60), k in (29, 55); old = Q1
        M = (i1 or M) and not i2; T = T + 1 if M else 0; Q1 = M and T >= 4 and not Q2
        U = U + 1 if Q1 else max(U - 2, 0); Q2 = U >= 5 or (Q2 and U > 0); C += Q1 and not old; N += Q1
    return "Un automate execute 80 cycles, numerotes de 1 a 80. Au depart M, Q1, Q2 valent FAUX et T, U, C, N valent 0. L'entree I1 est VRAIE seulement aux cycles 3, 34 et 60. L'entree I2 est VRAIE seulement aux cycles 29 et 55. A chaque cycle, les lignes s'executent dans cet ordre, chacune avec les valeurs les plus recentes :\n1. M := (I1 OU M) ET NON I2\n2. si M : T := T + 1, sinon T := 0\n3. Q1 := M ET (T >= 4) ET NON Q2\n4. si Q1 : U := U + 1, sinon U := max(U - 2, 0)\n5. Q2 := (U >= 5) OU (Q2 ET U > 0)\n6. si Q1 est VRAI et qu'il etait FAUX a la fin du cycle precedent : C := C + 1\n7. si Q1 : N := N + 1\nQue valent C et N apres le cycle 80 ?\nTermine par une ligne : REPONSE: <C>; <N>", flt(C, N, tol=0)
def t_asm():
    A, B, C = 0xB7, 0x2D, 0
    for _ in range(10):
        s = A + B; A = s & 255
        C = (((C << 1) | (C >> 7)) & 255) ^ 0x1D if s > 255 else (C + A) & 255
        B = (B >> 1) | ((B & 1) << 7); A ^= C
    return "Trois registres de 8 bits : A = 0xB7, B = 0x2D, C = 0x00. On repete 10 fois, dans l'ordre :\n1. A := A + B, resultat garde sur 8 bits ; la retenue vaut 1 si la somme depasse 255, sinon 0.\n2. Si la retenue vaut 1 : C := (C tourne d'un bit vers la gauche, rotation circulaire sur 8 bits) XOR 0x1D. Sinon : C := C + A sur 8 bits, sans changer la retenue.\n3. B := B tourne d'un bit vers la droite (rotation circulaire sur 8 bits).\n4. A := A XOR C.\nQue valent A, B et C a la fin, en hexadecimal ?\nTermine par une ligne : REPONSE: <A> <B> <C> (deux chiffres hexadecimaux chacun, sans 0x)", word("%02x %02x %02x" % (A, B, C))
def crc(b):
    c = 0xFFFF
    for x in b:
        c ^= x << 8
        for _ in range(8): c = ((c << 1) ^ 0x1021 if c & 0x8000 else c << 1) & 0xFFFF
    return c
def t_crc(): return "Calcule le CRC-16 des 4 octets 0x46 0x50 0x56 0x37, dans cet ordre. Polynome 0x1021, valeur initiale 0xFFFF, bit de poids fort en premier, pas d'inversion des octets ni du resultat, pas de XOR final.\nTermine par une ligne : REPONSE: <4 chiffres hexadecimaux, sans 0x>", word("%04x" % crc(b"FPV7"))
def t_meca():
    g, s, c = 9.81, .5, math.cos(math.pi / 6); a = g * (5 - 4 * s - .2 * 4 * c) / (4 + 5 + 1); v2 = 2 * a * 1.8
    return "Un bloc de 4 kg est sur un plan incline a 30 degres (frottement dynamique 0,2). Un fil inextensible, parallele a la pente, passe sans glisser sur une poulie en haut (disque plein de 2 kg, axe sans frottement) et porte a l'autre bout une masse de 5 kg suspendue a 1,8 m du sol. On lache sans vitesse, g = 9,81 m/s2. La masse suspendue touche le sol et y reste ; le fil se detend et le bloc continue sur sa lancee (la pente est assez longue).\nDonne la vitesse du bloc quand la masse touche le sol en m/s, puis la distance totale parcourue par le bloc vers le haut depuis le depart jusqu'a son premier arret en m, a 0,5 % pres.\nTermine par une ligne : REPONSE: <m/s>; <m>", flt(math.sqrt(v2), 1.8 + v2 / (2 * g * (s + .2 * c)))
def t_chimie():
    n = 2 * 1.24 / 62.03; m = 5 - 1.24 - .15 * 5
    return "Un echantillon de 5,00 g contient du carbonate de sodium Na2CO3, de l'hydrogenocarbonate de sodium NaHCO3 et 15,0 % en masse de NaCl. On le chauffe jusqu'a masse constante : seul NaHCO3 se decompose, selon 2 NaHCO3 -> Na2CO3 + H2O + CO2, et les gaz s'echappent. La perte de masse est de 1,24 g. On dissout tout le residu dans l'eau pour faire 250,0 mL, puis on dose 25,0 mL de cette solution par de l'acide chlorhydrique a 0,200 mol/L jusqu'a la seconde equivalence.\nMasses molaires (g/mol) : Na2CO3 105,99 ; NaHCO3 84,01 ; H2O 18,02 ; CO2 44,01.\nDonne le pourcentage en masse de Na2CO3 dans l'echantillon de depart, puis le volume d'acide verse en mL, a 0,5 % pres.\nTermine par une ligne : REPONSE: <%>; <mL>", flt((5 - .75 - n * 84.01) / 5 * 100, m / 105.99 / 10 * 2 / .2 * 1000)
def t_vol():
    u = datetime(2026, 10, 24, 22, 40) - timedelta(hours=2) + timedelta(minutes=8 * 60 + 25 + 230 + 14 * 60 + 10 + 62 * 60 + 14 * 60 + 45)
    e = u + timedelta(hours=1)  # Paris is back to UTC+1 since 25 October
    return "Un avion quitte Paris le samedi 24 octobre 2026 a 22 h 40, heure locale. Vol de 8 h 25 jusqu'a New York, escale de 3 h 50, vol de 14 h 10 jusqu'a Tokyo. La personne reste exactement 62 heures a Tokyo apres l'atterrissage, puis un vol direct de 14 h 45 la ramene a Paris. A quelle date et a quelle heure locale atterrit-elle a Paris ? Tiens compte des changements d'heure.\nTermine par une ligne : REPONSE: <JJ/MM HH:MM>", lambda s: float(re.findall(r"\d+", L.last("REPONSE", s).replace("/2026", "")) == re.findall(r"\d+", e.strftime("%d/%m %H:%M")))

# ---- optimisation, logique, document
def o_shop():
    J = [[(0, 4), (1, 3), (2, 5)], [(1, 5), (2, 2), (0, 4)], [(2, 3), (0, 6), (1, 2)], [(1, 2), (0, 3), (2, 4)]]; best = 99
    for o in I.product(I.permutations(range(4)), repeat=3):
        pos = [0] * 4; mp = [0] * 3; jt = [0] * 4; mt = [0] * 3; go = True
        while go:
            go = False
            for m in range(3):
                while mp[m] < 4 and pos[o[m][mp[m]]] < 3 and J[o[m][mp[m]]][pos[o[m][mp[m]]]][0] == m:
                    j = o[m][mp[m]]; jt[j] = mt[m] = max(jt[j], mt[m]) + J[j][pos[j]][1]; pos[j] += 1; mp[m] += 1; go = True
        if sum(pos) == 12: best = min(best, max(jt))
    return "Quatre pieces passent sur trois machines X, Y, Z. Chaque piece suit ses operations dans l'ordre donne, sans interruption d'une operation commencee ; une machine ne fait qu'une piece a la fois. Durees en heures :\n" + "\n".join("Piece %d : %s" % (i, ", puis ".join("%s %d h" % ("XYZ"[m], d) for m, d in j)) for i, j in enumerate(J, 1)) + "\nTout est disponible a l'heure 0. Quelle est la duree minimale pour tout finir ?" + R, flt(best, tol=0)
def o_sac():
    W = [7, 5, 9, 4, 6, 3, 8, 5, 2, 7, 4, 6]; X = [31, 19, 42, 14, 27, 9, 37, 24, 5, 28, 21, 25]; r = 0
    for s in range(4096):
        b = [s >> i & 1 for i in range(12)]
        if sum(w for w, k in zip(W, b) if k) > 30 or b[2] > b[5] or b[6] > b[8] or (b[0] and b[7]) or (b[10] and b[2]) or sum(b[:6]) < 2 or sum(b) > 6: continue
        r = max(r, sum(x for x, k in zip(X, b) if k))
    return "On choisit des objets pour un sac de 30 kg maximum, et 6 objets au plus. Objets (numero : poids en kg, valeur) :\n" + ", ".join("%d : %d kg, %d" % (i + 1, w, x) for i, (w, x) in enumerate(zip(W, X))) + ".\nContraintes : prendre l'objet 3 oblige a prendre le 6. Prendre le 7 oblige a prendre le 9. Les objets 1 et 8 ne peuvent pas etre pris ensemble. Les objets 3 et 11 ne peuvent pas etre pris ensemble. Il faut au moins deux objets parmi les numeros 1 a 6.\nQuelle est la valeur totale maximale ?" + R, flt(r, tol=0)
def o_zebra():
    A = [["Ines", "Marc", "Lea", "Tom"], ["drone", "velo", "piano", "echecs"], ["the", "cafe", "lait", "jus"], ["rouge", "vert", "bleu", "noir"]]; rnd = random.Random(21)
    P = list(I.permutations(range(4))); left = [p for p in I.product(P, repeat=4)]; tg = rnd.choice(left); cl = []; allp = left
    nm = lambda x: A[x[0]][x[1]]; T = [("%s est quelque part a gauche de %s", lambda a, b: a < b), ("%s est juste a cote de %s", lambda a, b: abs(a - b) == 1), ("Il y a exactement une maison entre %s et %s", lambda a, b: abs(a - b) == 2), ("%s et %s ne sont ni dans la meme maison ni dans des maisons voisines", lambda a, b: abs(a - b) > 1)]
    while len(left) > 1:
        x, y = [(k, rnd.randrange(4)) for k in rnd.sample(range(4), 2)]; t, f = rnd.choice(T); g = lambda p, x=x, y=y, f=f: f(p[x[0]][x[1]], p[y[0]][y[1]])
        if g(tg):
            n = [p for p in left if g(p)]
            if len(n) < len(left): cl.append((t % (nm(x), nm(y)), g)); left = n
    for x in list(cl):
        r = [y for y in cl if y is not x]
        if sum(all(g(p) for _, g in r) for p in allp) == 1: cl = r
    o = lambda k: "".join(A[k][i][0] for i in sorted(range(4), key=lambda i: tg[k][i]))
    return "Quatre maisons en ligne, de gauche a droite. Dans chacune : une personne (Ines, Marc, Lea, Tom), un loisir (drone, velo, piano, echecs), une boisson (the, cafe, lait, jus) et une couleur de porte (rouge, vert, bleu, noir), tous differents d'une maison a l'autre. Ci-dessous, chaque mot designe la maison ou il se trouve.\n" + "\n".join("%d. %s." % (i, t[0].upper() + t[1:]) for i, (t, _) in enumerate(cl, 1)) + "\nDonne les quatre personnes de gauche a droite, puis les quatre loisirs, puis les quatre boissons, puis les quatre couleurs, avec la premiere lettre de chaque mot.\nTermine par une ligne : REPONSE: <16 lettres collees>", word(o(0) + o(1) + o(2) + o(3))
def o_vide():
    N = "ABCDEF"; rnd = random.Random(2); left = [{c: i for i, c in enumerate(p)} for p in I.permutations(N)]; cl = []; allp = left
    while left:
        a, b, c = rnd.sample(N, 3)
        t, f = rnd.choice([("%s passe avant %s" % (a, b), lambda p, a=a, b=b: p[a] < p[b]), ("%s et %s ne passent pas l'un juste apres l'autre" % (a, b), lambda p, a=a, b=b: abs(p[a] - p[b]) > 1), ("%s passe entre %s et %s, pas forcement juste a cote" % (a, b, c), lambda p, a=a, b=b, c=c: min(p[b], p[c]) < p[a] < max(p[b], p[c])), ("Exactement une personne passe entre %s et %s" % (a, b), lambda p, a=a, b=b: abs(p[a] - p[b]) == 2)])
        n = [p for p in left if f(p)]
        if len(n) < len(left): cl.append((t, f)); left = n
    for x in list(cl):
        r = [y for y in cl if y is not x]
        if not any(all(f(p) for _, f in r) for p in allp): cl = r
    return "Six personnes, A a F, passent un oral l'une apres l'autre.\n" + "\n".join("%d. %s." % (i, t) for i, (t, _) in enumerate(cl, 1)) + "\nDonne un ordre de passage qui respecte tout.\nTermine par une ligne : REPONSE: <les six lettres collees>, ou REPONSE: IMPOSSIBLE si aucun ordre ne convient.", word("impossible")
def d_stock():
    rnd = random.Random(12); A = ["vis", "ecrous", "rondelles", "colliers", "cosses"]; S = []; tx = []; hit = set()
    for i in range(1, 151):
        a, b = rnd.sample(A, 2); q = rnd.randint(2, 40); z = rnd.random(); k = [j for j in range(max(1, i - 45), i) if j not in hit]
        if z < .36: S.append(("m", {a: q})); tx.append("entree de %d %s" % (q, a))
        elif z < .44: S.append(("m", {a: 12 * (q % 5 + 1)})); tx.append("entree de %d boite(s) de 12 %s" % (q % 5 + 1, a))
        elif z < .66: S.append(("m", {a: -q})); tx.append("sortie de %d %s" % (q, a))
        elif z < .76: S.append(("m", {a: -q, b: q})); tx.append("erreur de casier : %d pieces comptees en %s passent en %s" % (q, a, b))
        elif z < .93 and k:
            j = rnd.choice([x for x in k if S[x - 1][0] == "x"] or k) if rnd.random() < .4 else rnd.choice(k); hit.add(j); S.append(("x", j)); tx.append("la ligne %d est annulee" % j)
        else: S.append(("m", {})); tx.append("inventaire visuel des %s, rien a signaler" % a)
    on = [True] * 151; t = collections.Counter({a: 500 for a in A})
    for i in range(150, 0, -1):
        if not on[i]: continue
        if S[i - 1][0] == "x": on[S[i - 1][1]] = False
        else:
            for a, q in S[i - 1][1].items(): t[a] += q
    return "Journal d'un magasin. Au depart, il y a 500 pieces de chaque article : vis, ecrous, rondelles, colliers, cosses. Une ligne annulee n'a aucun effet. Si une ligne d'annulation est elle-meme annulee, la ligne qu'elle visait redevient valable.\n\n" + "\n".join("%d. %s" % (i, x) for i, x in enumerate(tx, 1)) + "\n\nCombien reste-t-il de vis, d'ecrous et de cosses a la fin ?\nTermine par une ligne : REPONSE: <vis>; <ecrous>; <cosses>", flt(t["vis"], t["ecrous"], t["cosses"], tol=0)

T = {"code regex": c_regex(), "code json": c_json(), "code cache": c_cache(), "code grille": c_grid(), "code chiffres": c_digits(), "code bugs": c_bug(), "sql": c_sql(), "lire du code": c_out(),
 "bracelets": ("Un bracelet ferme a 10 perles, chacune rouge, verte ou bleue. Deux perles voisines n'ont jamais la meme couleur. Deux bracelets sont identiques si on passe de l'un a l'autre en le tournant ou en le retournant. Combien y a-t-il de bracelets differents ?" + R, flt(m_bracelets(), tol=0)),
 "indicatrice": ("Soit phi(n) le nombre d'entiers de 1 a n premiers avec n. Calcule la somme de tous les entiers n de 1 a 1000 tels que phi(n) divise n." + R, flt(m_phi(), tol=0)),
 "attente": ("Une piece truquee donne pile (P) avec la probabilite 1/3 et face (F) avec la probabilite 2/3. On la lance jusqu'a voir apparaitre la suite P F P P F P en six lancers consecutifs. Combien de lancers faut-il en moyenne, exactement ?\nTermine par une ligne : REPONSE: <entier ou fraction a/b>", frac(m_wait())),
 "chemins": ("On va de (0,0) a (10,10) par pas de +1 en x ou +1 en y. On doit toujours garder |x - y| <= 3, et ne jamais passer par (4,4) ni par (7,6). Combien de chemins ?" + R, flt(m_paths(), tol=0)),
 "matrices": ("Combien y a-t-il de tableaux 3 x 3 d'entiers de 0 a 5 ou chaque ligne et chaque colonne a pour somme 9, mais ou la diagonale (haut gauche vers bas droite) n'a PAS pour somme 9 ?" + R, flt(m_mat(), tol=0)),
 "reseau": t_net(), "circuit": t_circuit(), "triphase": t_tri(), "automate": t_plc(), "registres": t_asm(), "crc": t_crc(), "mecanique": t_meca(), "chimie": t_chimie(), "decalage": t_vol(),
 "atelier": o_shop(), "sac": o_sac(), "maisons": o_zebra(), "ordre impossible": o_vide(), "journal": d_stock()}
