"""Second, independent solution of the technical tasks, read from the task text. Run: python solutions2.py"""
import itertools as I, math, re, collections
import ultra_tasks as U
def ok(t, a): s = U.T[t][1]("RÉPONSE : " + a); print("%-17s %s %s" % (t, "OK " if s == 1 else "DIFFERENT", a)); return s == 1
q = lambda t: U.T[t][0]
def matrices():
    rows = [r for r in I.product(range(6), repeat=3) if sum(r) == 9]
    return str(sum(all(a[i] + b[i] + c[i] == 9 for i in range(3)) and a[0] + b[1] + c[2] != 9 for a in rows for b in rows for c in rows))
def circuit():
    E = [(a, b, int(r)) for a, b, r in re.findall(r"([A-D F])-(masse|[A-DF]) (\d+) ohms", q("circuit"))]; assert len(E) == 9
    V = collections.defaultdict(float, A=24., D=9.)
    for _ in range(5000):
        for u in "BFC":
            L = [(b if u == a else a, r) for a, b, r in E if u in (a, b)]; V[u] = sum(V[o] / r for o, r in L) / sum(1 / r for _, r in L)
    return "%.5f; %.5f" % (V["C"], (V["B"] - V["F"]) * 10)
def automate():
    m = q1 = q2 = 0; t = u = c = n = 0
    for k in range(1, 81):
        before = q1
        if k in (3, 34, 60): m = 1
        if k in (29, 55): m = 0
        t = t + 1 if m else 0
        q1 = int(bool(m) and t >= 4 and not q2)
        if q1: u += 1; n += 1
        else: u = max(0, u - 2)
        if u >= 5: q2 = 1
        elif u == 0: q2 = 0
        c += q1 > before
    return "%d; %d" % (c, n)
def registres():
    a, b, c = "10110111", "00101101", "00000000"; add = lambda x, y: format(int(x, 2) + int(y, 2), "09b")
    for _ in range(10):
        s = add(a, b); a = s[1:]
        c = format(int(c[1:] + c[0], 2) ^ 29, "08b") if s[0] == "1" else add(c, a)[1:]
        b = b[-1] + b[:-1]; a = "".join(str(int(x != y)) for x, y in zip(a, c))
    return " ".join("%02X" % int(x, 2) for x in (a, b, c))
def crc():
    m = int.from_bytes(b"FPV7", "big") << 16; m ^= 0xFFFF << 32
    for i in range(47, 15, -1):
        if m >> i & 1: m ^= 0x11021 << (i - 16)
    return "%04X" % m
def meca():
    v = math.sqrt(2 * (5 * 9.81 * 1.8 - 4 * 9.81 * .9 - .2 * 4 * 9.81 * math.cos(math.radians(30)) * 1.8) / 10)
    return "%.5f; %.5f" % (v, 1.8 + 4 * v * v / 2 / (4 * 9.81 * .5 + .2 * 4 * 9.81 * math.cos(math.radians(30))))
def chimie():
    h = 1.24 * 2 * 84.01 / (18.02 + 44.01); c = 4.25 - h; mol = c / 105.99 + h / 84.01 / 2
    return "%.4f; %.4f" % (c / 5 * 100, mol / 10 * 2 / .2 * 1000)
def decalage():
    from datetime import datetime as D, timedelta as H, timezone as Z
    t = D(2026, 10, 24, 22, 40, tzinfo=Z(H(hours=2))) + H(hours=8 + 3 + 14 + 62 + 14, minutes=25 + 50 + 10 + 45)
    return t.astimezone(Z(H(hours=1))).strftime("%d/%m %H:%M")
def atelier():
    J = [[(x, int(d)) for x, d in re.findall(r"([XYZ]) (\d+) h", l)] for l in q("atelier").split("\n") if l.startswith("Piece")]
    best = [99]
    def go(p, jt, mt):
        if max(jt) >= best[0]: return
        if all(x == 3 for x in p): best[0] = max(jt); return
        for j in range(4):
            if p[j] < 3:
                m, d = J[j][p[j]]; e = max(jt[j], mt[m]) + d; go(p[:j] + (p[j] + 1,) + p[j + 1:], jt[:j] + (e,) + jt[j + 1:], {**mt, m: e})
    go((0,) * 4, (0,) * 4, dict(X=0, Y=0, Z=0)); return str(best[0])
def sac():
    O = {int(a): (int(b), int(c)) for a, b, c in re.findall(r"(\d+) : (\d+) kg, (\d+)", q("sac"))}; best = 0
    for k in range(7):
        for s in I.combinations(O, k):
            s = set(s)
            if sum(O[i][0] for i in s) <= 30 and not (3 in s and 6 not in s) and not (7 in s and 9 not in s) and not {1, 8} <= s and not {3, 11} <= s and len(s & set(range(1, 7))) >= 2: best = max(best, sum(O[i][1] for i in s))
    return str(best)
RULES = [(r"(\w+) est quelque part a gauche de (\w+)", lambda a, b: a < b), (r"(\w+) est juste a cote de (\w+)", lambda a, b: abs(a - b) == 1), (r"Il y a exactement une maison entre (\w+) et (\w+)", lambda a, b: abs(a - b) == 2), (r"(\w+) et (\w+) ne sont ni dans.*", lambda a, b: abs(a - b) > 1),
         (r"(\w) passe avant (\w)", lambda a, b: a < b), (r"(\w) et (\w) ne passent pas.*", lambda a, b: abs(a - b) > 1), (r"(\w) passe entre (\w) et (\w),.*", lambda a, b, c: b < a < c or c < a < b), (r"Exactement une personne passe entre (\w) et (\w)", lambda a, b: abs(a - b) == 2)]
def clues(t):
    C = []
    for l in re.findall(r"^\d+\. (.*)\.$", q(t), re.M):
        h = [(m.groups(), f) for r, f in RULES if (m := re.fullmatch(r, l))]; assert len(h) == 1, l; C.append(([x.lower() for x in h[0][0]], h[0][1]))
    return C
def maisons():
    A = ["ines marc lea tom", "drone velo piano echecs", "the cafe lait jus", "rouge vert bleu noir"]; C = clues("maisons"); S = []
    for p in I.product(*(list(I.permutations(a.split())) for a in A)):
        d = {w: i for r in p for i, w in enumerate(r)}
        if all(f(*(d[x] for x in n)) for n, f in C): S.append("".join(w[0] for r in p for w in r))
    assert len(S) == 1, S; return S[0]
def impossible():
    C = clues("ordre impossible"); return "".join(next((p for p in I.permutations("abcdef") if all(f(*(p.index(x) for x in n)) for n, f in C)), "IMPOSSIBLE"))
def journal():
    L = {int(a): b for a, b in re.findall(r"^(\d+)\. (.*)$", q("journal"), re.M)}; assert len(L) == 150
    by = {}
    for i, l in L.items():
        if m := re.fullmatch(r"la ligne (\d+) est annulee", l): assert int(m[1]) not in by and int(m[1]) < i; by[int(m[1])] = i
    valid = lambda i: i not in by or not valid(by[i]); s = collections.Counter()
    for i, l in L.items():
        if not valid(i) or "annulee" in l or "inventaire" in l: continue
        if m := re.fullmatch(r"entree de (\d+) (\w+)", l): s[m[2]] += int(m[1])
        elif m := re.fullmatch(r"entree de (\d+) boite\(s\) de 12 (\w+)", l): s[m[2]] += 12 * int(m[1])
        elif m := re.fullmatch(r"sortie de (\d+) (\w+)", l): s[m[2]] -= int(m[1])
        else: m = re.fullmatch(r"erreur de casier : (\d+) pieces comptees en (\w+) passent en (\w+)", l); s[m[2]] -= int(m[1]); s[m[3]] += int(m[1])
    return "; ".join(str(500 + s[x]) for x in ("vis", "ecrous", "cosses"))
if __name__ == "__main__":
    F = dict(matrices=matrices, circuit=circuit, automate=automate, registres=registres, crc=crc, mecanique=meca, chimie=chimie, decalage=decalage, atelier=atelier, sac=sac, maisons=maisons, journal=journal); F["ordre impossible"] = impossible
    r = [ok(t, f()) for t, f in F.items()]; print("%d/%d identiques" % (sum(r), len(r)))
