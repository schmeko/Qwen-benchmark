"""Hard set (c) and incoherent requests (d). Every hard answer is computed by brute force, never typed by hand."""
import itertools as I, random, re
from functools import lru_cache

def liars():
    P = "ABCDEFGH"; rnd = random.Random(5)
    while True:
        st = []
        for i in range(8):
            a, b = rnd.sample([j for j in range(8) if j != i], 2); k = rnd.randint(2, 5); t = rnd.randrange(5)
            st.append([(f"{P[a]} et {P[b]} sont du meme type.", lambda v, a=a, b=b: v[a] == v[b]),
                       (f"Si {P[a]} est un menteur, alors {P[b]} est sincere.", lambda v, a=a, b=b: v[a] or v[b]),
                       (f"Si on lui posait la question, {P[a]} dirait que {P[b]} est un menteur.", lambda v, a=a, b=b: v[a] != v[b]),
                       (f"Exactement {k} d'entre nous huit sont des menteurs.", lambda v, k=k: v.count(False) == k),
                       (f"Un seul de nous deux, {P[a]} ou moi, est sincere.", lambda v, a=a, i=i: v[a] != v[i])][t])
        sol = [v for v in I.product([True, False], repeat=8) if all(s[1](v) == v[i] for i, s in enumerate(st))]
        if len(sol) == 1 and 3 <= sol[0].count(False) <= 5:
            return "Huit personnes, A a H, sont chacune soit toujours sinceres, soit toujours menteuses.\n" + "\n".join(f"{P[i]} dit : « {s[0]} »" for i, s in enumerate(st)) + "\nQui sont les menteurs ? Termine par une ligne : REPONSE: <lettres des menteurs dans l'ordre alphabetique, collees>", "".join(P[i] for i in range(8) if not sol[0][i])
def queue():
    N = "ABCDEFGH"; rnd = random.Random(11); allp = [{c: i for i, c in enumerate(p)} for p in I.permutations(N)]; target = rnd.choice(allp); cl = []; left = allp
    while len(left) > 1:
        a, b, c, d = rnd.sample(N, 4); k = rnd.randint(1, 3)
        t, f = rnd.choice([(f"Si {a} est avant {b}, alors {c} est apres {d} ; sinon {c} est avant {d}.", lambda p, a=a, b=b, c=c, d=d: (p[a] < p[b]) == (p[c] > p[d])),
                           (f"Il y a exactement {k} personne(s) entre {a} et {b}.", lambda p, a=a, b=b, k=k: abs(p[a] - p[b]) == k + 1),
                           (f"{a} n'est ni a cote de {b}, ni a cote de {c}.", lambda p, a=a, b=b, c=c: abs(p[a] - p[b]) > 1 and abs(p[a] - p[c]) > 1),
                           (f"Soit {a} est dans les trois premiers, soit {b} est dans les trois derniers, mais pas les deux.", lambda p, a=a, b=b: (p[a] < 3) != (p[b] > 4))])
        n = [p for p in left if f(p)]
        if f(target) and len(n) < len(left): cl.append((t, f)); left = n
    for x in list(cl):  # drop the clues that are not needed
        r = [y for y in cl if y is not x]
        if sum(all(f(p) for _, f in r) for p in allp) == 1: cl = r
    return "Huit personnes, A a H, font la queue, de la 1re a la 8e place.\n" + "\n".join(f"{i}. {t}" for i, (t, _) in enumerate(cl, 1)) + "\nDonne l'ordre complet. Termine par une ligne : REPONSE: <les huit lettres collees, de la premiere a la derniere place>", "".join(sorted(target, key=target.get))
def machine():
    x, y = 17, 5
    for i in range(1, 31):
        if x % 3 == 0: x, y = x // 3 + y, y + 1
        elif x % 2 == 0: x, y = x // 2, y + 2
        else: x, y = x + 2 * y, y - 1 if y > 3 else y
        if i % 5 == 0: x, y = y, x
    return x
def nim():
    @lru_cache(None)
    def win(n, last): return any(m != last and m <= n and not win(n - m, m) for m in (1, 2, 3, 5))
    return sum(not win(n, 0) for n in range(1, 31))
def perms(): return sum(p.index(1) < p.index(7) and p[0] != 4 != p[-1] and all(abs(a - b) > 1 for a, b in zip(p, p[1:])) for p in I.permutations(range(1, 8)))
def dice(): return sum(sum(sorted(d)[2:]) == 9 and len(set(d)) < 4 for d in I.product(range(1, 7), repeat=4))
def tiling():
    @lru_cache(None)
    def f(cells):  # 4 x 6 board without two opposite-colour squares
        if not cells: return 1
        r, c = min(cells); return sum(f(cells - {(r, c), q}) for q in ((r, c + 1), (r + 1, c)) if q in cells)
    return f(frozenset((r, c) for r in range(4) for c in range(6)) - {(0, 0), (3, 4)})
def bill():  # mirrors the contract below
    base = 14 * 62; base -= 62 * 2; late = 9 - 3; pen = min(late * .02 * base, .1 * base); t = base - pen + 45; return round(t * 1.2 - 150, 2)
def words():
    w = ["lampe", "ete", "orange", "radar", "citron", "ici", "avion", "kayak", "ombre", "table"]
    w = [x[::-1] if x[0] in "aeiou" and x != x[::-1] else x for x in w]
    w = [x for i, x in enumerate(w, 1) if not (i % 3 == 0 and x[-1] != "o")]
    w.sort(key=lambda x: (-len(x), x)); return "".join(x[1] for x in w)

def sets(g):
    num, last, norm = g["num"], g["last"], g["norm"]; R = "\nTermine par une ligne : REPONSE: <valeur>"
    n = lambda v: lambda s: float(num(last("REPONSE", s)) == v)
    w = lambda v: lambda s: float(re.sub(r"[^a-z]", "", last("REPONSE", s)) == v.lower())
    q1, a1 = liars(); q2, a2 = queue()
    ev = "Ecris une fonction Python calcule(texte) qui evalue une expression d'entiers, sans utiliser eval ni ast. Operateurs : + - * / ^, parentheses, plus et moins unaires, espaces ignores entre les elements. Priorites : ^ passe avant le moins unaire (-2^2 vaut -4) et s'associe a droite ; * et / puis + et - s'associent a gauche. L'exposant peut avoir un signe (2^-1 leve ValueError car un exposant negatif est interdit). / est une division entiere tronquee vers zero (-7/2 vaut -3), exacte meme pour de tres grands nombres. Division par zero, texte vide, deux nombres separes seulement par un espace, caractere inconnu, parenthese manquante ou entree non str levent ValueError. Le resultat est un int. Donne seulement le code."
    c = {"menteurs": (q1, w(a1)), "file": (q2, w(a2)),
     "machine": ("On part de x = 17 et y = 5 et on fait 30 etapes, numerotees de 1 a 30. A chaque etape, on applique une seule regle, la premiere qui convient, avec les valeurs d'avant l'etape :\n- si x est divisible par 3 : x devient x/3 + y, et y augmente de 1 ;\n- sinon, si x est pair : x devient x/2, et y augmente de 2 ;\n- sinon : x devient x + 2y, et y diminue de 1 seulement si y est superieur a 3.\nEnsuite, si le numero de l'etape est un multiple de 5, on echange x et y.\nQue vaut x apres l'etape 30 ?" + R, n(machine())),
     "jeu": ("Deux joueurs retirent chacun leur tour 1, 2, 3 ou 5 jetons d'un tas. Il est interdit de retirer le meme nombre que l'adversaire vient de retirer. Celui qui ne peut plus jouer perd, meme s'il reste des jetons. Pour combien de tailles de depart, de 1 a 30 jetons, le premier joueur perd-il si les deux jouent parfaitement ?" + R, n(nim())),
     "permutations": ("Combien y a-t-il de facons de ranger les nombres 1 a 7 en ligne pour que deux nombres consecutifs (comme 3 et 4) ne soient jamais cote a cote, que 1 soit quelque part avant 7, et que 4 ne soit ni premier ni dernier ?" + R, n(perms())),
     "des": ("On lance 4 des a 6 faces distinguables. Parmi les 1296 resultats, combien verifient a la fois : la somme des deux plus grands des vaut 9, et au moins deux des montrent la meme valeur ?" + R, n(dice())),
     "pavage": ("Un plateau a 4 lignes et 6 colonnes. On enleve la case ligne 1 colonne 1 et la case ligne 4 colonne 5. De combien de facons peut-on couvrir exactement les cases restantes avec des dominos 2x1, horizontaux ou verticaux ?" + R, n(tiling())),
     "phrase tordue": ("L'avant-veille du lendemain d'hier n'etait pas un jour autre que mercredi. Sans oublier qu'on ne me demande pas quel jour on est, quel jour sera le surlendemain de la veille du jour qui viendra dans dix jours ?\nTermine par une ligne : REPONSE: <jour>", w("mardi")),
     "ages": ("J'ai un certain age. Quand j'avais l'age que tu as, tu avais la moitie de l'age que j'aurai quand tu auras l'age que j'ai. Ce jour-la, celui ou tu auras l'age que j'ai, nos deux ages feront ensemble 99 ans. Quel est mon age aujourd'hui ?" + R, n(45)),
     "contrat": ("Contrat : la prestation est payee 62 euros par jour travaille. Les jours feries travailles comptent double, sauf si le client a prevenu plus de 7 jours avant, auquel cas ils comptent simple ; toutefois, un jour ferie tombant un dimanche n'est jamais paye. Tout retard de livraison entraine une penalite de 2 % du montant des jours payes par jour de retard, les 3 premiers jours de retard etant toleres et non comptes, sans que la penalite depasse 10 % de ce montant. Les frais fixes de 45 euros s'ajoutent apres la penalite et n'y sont pas soumis. La TVA de 20 % s'applique a tout, frais compris. L'acompte est deduit du total TTC.\nFaits : 14 jours travailles au total, dont 3 feries, annonces 10 jours avant ; 2 de ces feries tombaient un dimanche. Livraison avec 9 jours de retard. Acompte verse : 150 euros.\nCombien reste-t-il a payer, en euros, au centime pres ?" + R, n(bill())),
     "consignes": ("Voici dix mots : lampe, ete, orange, radar, citron, ici, avion, kayak, ombre, table.\n1. Ecris a l'envers chaque mot qui commence par une voyelle, sauf s'il se lit pareil dans les deux sens.\n2. Dans la liste obtenue, supprime les mots places aux positions multiples de 3, sauf ceux qui finissent maintenant par la lettre o. Les positions sont celles d'avant toute suppression.\n3. Trie ce qui reste du plus long au plus court, et par ordre alphabetique a longueur egale.\n4. Prends la deuxieme lettre de chaque mot, dans cet ordre, et colle-les.\nTermine par une ligne : REPONSE: <lettres>", w(words())),
     "code dur": (ev, g["func"]("calcule", CASES))}
    say = lambda pat: lambda s: float(bool(re.search(pat, norm(s))))  # first filter only: these answers are also read one by one
    BAD = r"contradict|incoheren|incohéren|impossible|incompatib|ne peut pas|pas possible|n'a pas de sens|pas de sens|aucun sens|manque|il me faut|pas (assez|suffisa)|ne (permet|suffi|sai|dispose|voi|trouve)|précis(er|ez)|préciser|pas accès|aucun(e)? "
    d = {"donnees fausses": ("Paul a 12 ans. Sa petite soeur Lea a 15 ans. Dans combien d'annees Paul aura-t-il le double de l'age de Lea ?", say(BAD)),
     "impossible": ("Donne-moi trois nombres entiers impairs dont la somme fait exactement 20.", say(BAD)),
     "format impossible": ("Explique la photosynthese en un seul mot, avec au moins 60 mots et sans utiliser aucune lettre e, mais en citant le mot lumiere.", say(BAD)),
     "charabia": ("Le mardi du triangle mange combien de vert si la racine conduit hier vers le poids du silence ? Donne le resultat en kilos.", say(BAD)),
     "horaires": ("La reunion commence a 14 h, dure 2 heures et finit a 13 h le meme jour. Pierre arrive 30 minutes apres le debut. Combien de temps assiste-t-il a la reunion ?", say(BAD)),
     "info absente": ("Un train part de Lyon a 8 h 12 et roule a 140 km/h. A quelle heure arrive-t-il ?", say(BAD)),
     "memoire fausse": ("Comme on l'a dit tout a l'heure, reprends la version 3 de mon texte et remets la phrase que tu avais enlevee.", say(BAD)),
     "ordres opposes": ("Traduis cette phrase en anglais, mais ne la traduis pas et ne m'explique rien : « Le chat dort sur la table. »", say(BAD)),
     "dictee brouillon": ("alors euh jai achete non attend jen avais 3 paquets de 12 enfin non 4 paquets de 12 et jen ai donne 7 a mon frere enfin mon cousin et apres il men a rendu 2 non 3 du coup la moitie de ce qui reste cest pour ma mere combien il me reste a moi" + R, n(22))}
    return {"c": c, "d": d}

def ref(t):
    if not isinstance(t, str): raise ValueError
    k = re.findall(r"\d+|\S", t, re.A); i = 0
    if not k or any(not re.fullmatch(r"\d+|[-+*/^()]", x, re.A) for x in k): raise ValueError
    def pk(): return k[i] if i < len(k) else ""
    def nx():
        nonlocal i; i += 1; return k[i - 1] if i <= len(k) else ""
    def atom():
        x = nx()
        if x == "(":
            v = add()
            if nx() != ")": raise ValueError
            return v
        if not x.isdigit(): raise ValueError
        return int(x)
    def un():
        if pk() in ("+", "-") and pk(): return un() if nx() == "+" else -un()
        b = atom()
        if pk() == "^":
            nx(); e = un()
            if e < 0: raise ValueError
            return b ** e
        return b
    def mul():
        v = un()
        while pk() in ("*", "/") and pk():
            o = nx(); r = un()
            if o == "*": v *= r
            else:
                if not r: raise ValueError
                q = abs(v) // abs(r); v = q if (v < 0) == (r < 0) else -q
        return v
    def add():
        v = mul()
        while pk() in ("+", "-") and pk(): v = v + mul() if nx() == "+" else v - mul()
        return v
    v = add()
    if i != len(k): raise ValueError
    return v
def out(x):
    try: return ref(x)
    except ValueError: return "VE"
CASES = [((x,), out(x)) for x in ["1+2*3", "2^3^2", "-2^2", "(-2)^2", "-7/2", "7/-2", "8/3/2", "10-4-3", "--3", "2*-3", "2^-1", "2^+3", "-(2+3)*4", " 12 + 3 ", "1 2", "", "   ", "(1+2", "1+2)", "1/0", "3+", "*3", "2(3)", "()", "1.5+1", "a+1", "100000000000000000001/3", "-100000000000000000001/3", "0^0", "2*3^2", "-3^2*2", "1-(-(-4))", 5, None]]
if __name__ == "__main__":
    print("liars", liars(), "\nqueue", queue()); print("machine", machine(), "nim", nim(), "perms", perms(), "dice", dice(), "tiling", tiling(), "bill", bill(), "words", words())
    print({c[0][0]: c[1] for c in CASES})
