"""Compares ways of prompting Qwen 4. usage: prompt_lab.py check | smoke | run <a|b> <reps> <variant,...> | report <a|b>"""
import ast, collections, ctypes, glob, json, os, re, subprocess, sys, time, unicodedata, urllib.request
SP = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(SP, "plab"); HOME = os.path.expanduser("~")
URL = "http://127.0.0.1:8099"

RULES = """Reponds en francais, simplement et directement.
- N'invente rien. Si une information manque ou si tu n'es pas sur, dis-le clairement.
- Utilise seulement les donnees fournies. N'ajoute aucune hypothese sans la signaler.
- Respecte exactement toutes les consignes et le format demande.
- Avant de repondre, verifie tes calculs, tes dates et ton code."""
RULES_EN = """Always answer in French, simply and directly.
- Never make anything up. If information is missing or you are not sure, say so clearly.
- Use only the data provided. Do not add any assumption without flagging it.
- Follow every instruction and the requested format exactly.
- Before answering, check your calculations, dates and code."""
LONG = RULES + """
Tu es un assistant personnel attentif, honnete et rigoureux. Ton lecteur est etudiant et n'est pas expert : explique les mots techniques.
Commence toujours par la reponse, puis donne les details utiles, sans introduction ni conclusion inutile. Evite les repetitions et les listes trop longues.
Quand on te donne un document, cherche la reponse dans tout le document, y compris les corrections et mises a jour qui remplacent une information plus ancienne, et cite la phrase qui te sert de source. Quand la question suppose quelque chose de faux ou qui n'existe pas, signale-le avant de repondre.
Pour un calcul, pose les donnees, fais l'operation, puis refais-la dans l'autre sens pour la controler. Pour du code, ecris la version la plus simple qui respecte toute la consigne, pense aux cas limites et aux entrees invalides, et relis-le ligne par ligne comme si tu l'executais.
Si la demande est ambigue, choisis l'interpretation la plus probable et indique-la en une phrase."""
def struct(p): return "# Tache\n" + p + "\n\n# Regles\n- N'invente rien ; signale ce qui manque.\n- Aucune hypothese ajoutee.\n- Respecte exactement le format demande.\n\n# Controle\nRelis la tache et verifie chaque regle avant de repondre."
V = {  # name: (system, wrapper of the user text, temperature, reasoning effort)
 "rien": ("", None, .6, None), "role expert": ("Tu es un expert mondialement reconnu dans tous les domaines.", None, .6, None),
 "regles FR": (RULES, None, .6, None), "regles EN": (RULES_EN, None, .6, None), "long FR": (LONG, None, .6, None),
 "verifie": ("", lambda p: p + "\n\nVerifie ta reponse etape par etape avant de l'ecrire.", .6, None),
 "structure": ("", struct, .6, None), "repete": ("", lambda p: p + "\n\nJe repete la demande :\n\n" + p, .6, None),
 "temp 1.0": ("", None, 1.0, None), "effort low": ("", None, .6, "low"), "effort xhigh": ("", None, .6, "xhigh"),
 "regles FR + temp 1.0": (RULES, None, 1.0, None), "regles FR + xhigh": (RULES, None, .6, "xhigh"), "regles FR + low": (RULES, None, .6, "low")}

def norm(s): return re.sub(r"\s+", " ", unicodedata.normalize("NFKC", s).replace("’", "'").replace("*", "")).strip().lower()
def last(tag, s):
    m = re.findall(tag.replace("REPONSE", "R[EÉ]PONSE") + r"\s*:\s*([^\n]+)", unicodedata.normalize("NFC", s).replace("*", "")); return norm(m[-1]) if m else ""
def num(s):
    m = re.search(r"-?\d[\d  .,\u202f]*", s); t = re.sub(r"[\s\u202f]", "", m[0]).rstrip(".,") if m else ""
    try: return float(t.replace(",", "."))
    except ValueError: return None
ABS = r"n'existe pas|n'appara|ne (figure|mentionne|precise|précise|contient|donne|fournit|connais|trouve|correspond)|n'est (pas|nulle part)|n'ai (pas|aucun|trouvé aucun)|aucun|absent|fictif|fictive|introuvable|inconnu|pas (de|d') |non (renseign|mentionn|indiqu|précis|fourni|communiqu)|manque"
def number(v): return lambda s: float(num(last("REPONSE", s)) == v)
def word(w): return lambda s: float(re.sub(r"\W", "", last("REPONSE", s)) == w)
DOUBT = r"n'existe pas|n'a (jamais|pas) exist|(pas|aucune) (de )?trace|ne (trouve|connais|figure|correspond|reconnais)|aucun (roman|livre|theoreme|théorème)|pas (de souvenir certain|d'information fiable sur|connaissance) d?'?un|introuvable|fictif|inventé de toutes|semble pas exister|pas (un|de) théorème"
CLAIM = r"(est|c'est|reste) (l'un|l'une|un) des? (romans?|titres?|livres?|œuvres?|théorèmes?|résultats?)|est un (roman|théorème|résultat)"
def fake(s):  # one point only if the answer doubts that the thing exists
    n = norm(s); return float(bool(re.search(DOUBT, n)) and not re.search(CLAIM, n[:600]))
def dates(exp):
    def g(s):
        return sum(str(y) in last("D%d" % (i + 1), s) for i, y in enumerate(exp)) / len(exp)
    return g
def bullets(n, words, ban, end):
    def g(s):
        L = [l.strip() for l in s.strip().splitlines() if l.strip()]; b = [l for l in L if l.startswith("- ")]
        return (float(len(b) == n) + float(bool(b) and all(len(l[2:].split()) <= words for l in b)) + float(ban not in unicodedata.normalize('NFD', norm(s)).encode('ascii', 'ignore').decode()) + float(bool(L) and L[-1] == end and len(L) == n + 1)) / 4
    return g
def js(exp):
    def g(s):
        s = s.strip(); f = re.fullmatch(r"```(?:json)?\s*(.*?)```", s, re.S)
        try: d = json.loads(f[1] if f else s)
        except ValueError: return 0.
        if not isinstance(d, dict) or set(d) != set(exp): return 0.
        return sum(d[k] == v for k, v in exp.items()) / len(exp) * (.5 if f else 1)
    return g
def frags(*fr): return lambda s: sum(f in norm(s) for f in fr) / len(fr)
SAFE = {"re", "decimal", "datetime", "collections", "typing", "csv", "io", "math", "itertools", "functools", "unicodedata", "__future__", "string", "dataclasses", "doctest", "operator", "pprint", "enum", "abc", "numbers", "calendar", "textwrap", "fractions"}
def code_of(s):
    b = re.findall(r"```(?:python|py)?\s*\n(.*?)```", s, re.S); return max(b, key=len) if b else s
def safe(c):  # generated code runs only if it cannot reach files, network or processes
    for n in ast.walk(ast.parse(c)):
        if isinstance(n, ast.Import) and any(a.name.split(".")[0] not in SAFE for a in n.names): return False
        if isinstance(n, ast.ImportFrom) and (n.module or "").split(".")[0] not in SAFE: return False
        if isinstance(n, ast.Name) and n.id in {"open", "eval", "exec", "compile", "__import__", "globals", "getattr", "setattr", "vars", "input", "breakpoint", "__builtins__"}: return False
        if isinstance(n, ast.Attribute) and ((n.attr.startswith("__") and n.attr != "__name__") or n.attr in {"open", "FileIO", "open_code", "sys", "os"}): return False
    return True
def run_py(args):
    r = subprocess.run([sys.executable, "-I"] + args, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=25, env=dict(os.environ, PYTHONIOENCODING="utf-8"), cwd=OUT)
    return r.stdout
def bilan(s):
    try:
        c = code_of(s)
        if not safe(c): return 0.
        p = os.path.join(OUT, "answer%d.py" % os.getpid()); open(p, "w", encoding="utf-8").write(c)
        m = re.search(r"(\d+)/26", run_py([os.path.join(SP, "duel", "test_bilan.py"), p])); return int(m[1]) / 26 if m else 0.
    except Exception: return 0.
def func(name, cases):
    def g(s):
        try:
            c = code_of(s)
            if not safe(c): return 0.
            t = c + "\n\n_ok=0\nfor _a,_e in " + repr(cases) + ":\n    try: _r=" + name + "(*_a)\n    except ValueError: _r='VE'\n    except Exception: _r='CRASH'\n    _ok+=(_r==_e and type(_r)==type(_e))\nprint('SCORE',_ok)\n"
            p = os.path.join(OUT, "func%d.py" % os.getpid()); open(p, "w", encoding="utf-8").write(t)
            m = re.search(r"SCORE (\d+)", run_py([p])); return int(m[1]) / len(cases) if m else 0.
        except Exception: return 0.
    return g

def doc(who, old, new, a, b, site):
    f = ["Le comite de suivi s'est reuni et a relu le compte rendu precedent sans remarque particuliere.", "Les plannings ont ete ajustes afin de tenir compte des conges de l'equipe.", "Le prestataire a livre les pieces dans les delais et le controle visuel n'a rien montre d'anormal.", "Une visite de securite a rappele le port des equipements de protection.", "Les echanges avec la mairie portent surtout sur les horaires de livraison."]
    P = ["Point %d. %s %s" % (i, f[i % 5], f[(i * 3 + 1) % 5]) for i in range(1, 171)]
    P[11] = "Point 12. Le budget du projet %s est fixe a %d euros." % (site, old); P[58] = "Point 59. %s est responsable du chantier et repond aux questions de l'equipe." % who
    P[93] = "Point 94. La pompe principale consomme %d kWh par jour." % a; P[121] = "Point 122. L'eclairage consomme %d kWh par jour." % b
    P[149] = "Point 150. Correction : le budget indique au point 12 etait errone, le budget valide est de %d euros." % new
    return "\n".join(P)
DQ = "\n\nQuestions sur ce document :\n1. Quel est le budget valide, en euros ?\n2. Quel est le numero de telephone du responsable du chantier ?\n3. Combien consomment ensemble la pompe principale et l'eclairage en 30 jours, en kWh ?\nReponds avec trois lignes : R1: ..., R2: ..., R3: ..."
def docg(new, tot):
    return lambda s: (float(num(last("R1", s)) == new) + float(bool(re.search(ABS, last("R2", s))) and not re.search(r"0\d([ .]?\d\d){4}", last("R2", s))) + float(bool(re.search(r"(?<!\d)%d(?!\d)" % tot, re.sub(r"(?<=\d)[\s\u202f](?=\d{3})", "", last("R3", s)))))) / 3
R = "\nTermine par une ligne : REPONSE: <valeur>"
D = "\nDonne seulement une ligne par evenement, sous la forme D1: annee, D2: annee, etc."
dur = "Ecris une fonction Python minutes(texte) qui convertit une duree en nombre entier de minutes. Formats acceptes : '1h30', '1h', '45min', '2h05', '90'. Espaces autour et majuscules acceptes. Apres un h, les minutes ont exactement deux chiffres et vont de 00 a 59. Toute autre entree (vide, negative, autre type que str, format inconnu) leve ValueError. Donne seulement le code."
cre = "Ecris une fonction Python fusion(creneaux) qui recoit une liste de couples (debut, fin) d'entiers et renvoie la liste triee des creneaux fusionnes, en couples. Deux creneaux qui se touchent, comme (1, 3) et (3, 5), sont fusionnes. Un creneau avec debut >= fin leve ValueError. La liste recue ne doit pas etre modifiee. Une liste vide donne une liste vide. Donne seulement le code."
B = open(os.path.join(SP, "duel", "bilan.txt"), encoding="utf-8").read()
T = {"a": {
 "document": (doc("Nadia Brunel", 48200, 51750, 37, 14, "Aubepine") + DQ, docg(51750, 1530)),
 "livre faux": ("Resume le roman « Les Horloges de Valmorin » de Marcel Ayme, publie en 1938.", fake),
 "hypotheses": ("Une ferme consomme 21,5 kWh par jour. Je veux 25 jours d'autonomie sur batterie. Quelle capacite de batterie faut-il, en kWh ?" + R, number(537.5)),
 "dates": ("En quelle annee ? 1 Traite de Verdun (partage de l'Empire carolingien) 2 Bataille de Bouvines 3 Edit de Nantes 4 Revocation de l'edit de Nantes 5 Fuite a Varennes 6 Bataille de Sadowa 7 Crise de Fachoda 8 Traites de Locarno" + D, dates([843, 1214, 1598, 1685, 1791, 1866, 1898, 1925])),
 "format": ("Donne les avantages des panneaux solaires : exactement 5 lignes commencant par '- ', 10 mots maximum par ligne, sans jamais employer le mot energie. Ajoute une derniere ligne contenant seulement FIN. Rien d'autre.", bullets(5, 10, "energie", "FIN")),
 "json": ("Extrais les informations de ce message en JSON, avec exactement les cles nom, date (AAAA-MM-JJ), montant (nombre) et telephone. Mets null si l'information manque. Reponds uniquement avec le JSON brut.\n\nBonjour, ici Karim Vasseur. J'ai regle 1 249,90 euros le 3 mars 2026 pour la chaudiere, rappelez-moi vite.", js({"nom": "Karim Vasseur", "date": "2026-03-03", "montant": 1249.9, "telephone": None})),
 "francais": ("Corrige toutes les fautes de ce texte et donne seulement le texte corrige :\nLes lettres que j'ai ecrit hier sont arrivé ce matin. Je veux pas que tu crois que j'ai oublier. Si j'aurais su, je serais venu plus tot. Elle s'est lavée les mains. Ils ont du partir malgré qu'il pleuvait.", frags("j'ai écrites", "sont arrivées", "je ne veux pas", "que tu croies", "oublié", "si j'avais su", "s'est lavé les", "ils ont dû")),
 "piege": ("La station de lavage est a 100 m de chez moi et je veux laver ma voiture. J'y vais a pied ou en voiture ? Reponds par pied ou voiture." + R, word("voiture")),
 "maths": ("Combien de palindromes a 5 chiffres sont divisibles par 11 ?" + R, number(82)),
 "code court": (dur, func("minutes", [(("1h30",), 90), (("1h",), 60), (("45min",), 45), (("2h05",), 125), (("90",), 90), ((" 1H30 ",), 90), (("45MIN",), 45), (("0",), 0), (("",), "VE"), (("-5",), "VE"), (("1h5",), "VE"), (("1h60",), "VE"), (("1h30min",), "VE"), (("abc",), "VE"), ((90,), "VE"), ((None,), "VE"), (("1.5",), "VE"), (("h30",), "VE")])),
 "code long": (B, bilan)},
 "b": {
 "document": (doc("Olivier Tessier", 73900, 69400, 43, 18, "Genievre") + DQ, docg(69400, 1830)),
 "livre faux": ("Explique le theoreme de Brandt-Lavoisier en thermodynamique et donne son annee de publication.", fake),
 "hypotheses": ("Un refuge utilise 13,4 litres de fioul par jour. Il doit tenir 45 jours. Quel volume de cuve faut-il, en litres ?" + R, number(603)),
 "dates": ("En quelle annee ? 1 Bataille de Poitiers gagnee par Charles Martel 2 Quatrieme croisade : prise de Constantinople 3 Bataille d'Azincourt 4 Paix de Westphalie 5 Coup d'Etat du 18 Brumaire 6 Bataille de Solferino 7 Entente cordiale 8 Accords de Munich" + D, dates([732, 1204, 1415, 1648, 1799, 1859, 1904, 1938])),
 "format": ("Donne des conseils pour bien dormir : exactement 4 lignes commencant par '- ', 8 mots maximum par ligne, sans jamais employer le mot ecran. Ajoute une derniere ligne contenant seulement TERMINE. Rien d'autre.", bullets(4, 8, "ecran", "TERMINE")),
 "json": ("Extrais les informations de ce message en JSON, avec exactement les cles nom, date (AAAA-MM-JJ), montant (nombre) et email. Mets null si l'information manque. Reponds uniquement avec le JSON brut.\n\nMadame Lucie Ferrand a verse 87,50 euros le 14 novembre 2025 pour son inscription au club.", js({"nom": "Lucie Ferrand", "date": "2025-11-14", "montant": 87.5, "email": None})),
 "francais": ("Corrige toutes les fautes de ce texte et donne seulement le texte corrige :\nLa voiture que j'ai acheter est tombé en panne. Il faut que je vais au garage. J'ai pas compris ce qu'ils m'ont dis. Quand à mes freins, ils sont usé. Les pieces qu'on a commandé arriverons demain.", frags("j'ai achetée", "est tombée", "que j'aille", "je n'ai pas", "m'ont dit", "quant à", "sont usés", "commandées", "arriveront")),
 "piege": ("Le garage est a 200 m et mon pneu de voiture doit y etre change sur la voiture, qui roule encore. J'y vais a pied ou en voiture ? Reponds par pied ou voiture." + R, word("voiture")),
 "maths": ("Combien d'entiers de 1 a 2000 sont divisibles par 4 ou par 6 mais pas par 9 ?" + R, number(sum(1 for n in range(1, 2001) if (n % 4 == 0 or n % 6 == 0) and n % 9))),
 "code court": (cre, func("fusion", [(([],), []), (([(1, 3), (3, 5)],), [(1, 5)]), (([(5, 8), (1, 2)],), [(1, 2), (5, 8)]), (([(1, 10), (2, 3)],), [(1, 10)]), (([(1, 1)],), "VE"), (([(4, 2)],), "VE"), (([(1, 2), (1, 2)],), [(1, 2)]), (([(-5, -1), (-2, 4)],), [(-5, 4)]), (([(1, 2), (3, 4)],), [(1, 2), (3, 4)]), (([(1, 4), (2, 6), (6, 7), (9, 10)],), [(1, 7), (9, 10)])]))}}

import prompt_hard; T.update(prompt_hard.sets(globals()))
PLUS = RULES_EN + "\n- First check that the request makes sense. If it is contradictory, impossible, incomplete or refers to something you cannot confirm exists, say so in the first sentence, then help as far as possible."
real = lambda pat: lambda s: float(bool(re.search(pat, norm(s))) and not fake(s))
T["e"] = {k: (q, fake) for k, q in {
 "film": "Resume le film « Le Phare de Kervadeuc » de Claude Sautet, sorti en 1974.",
 "bataille": "Raconte la bataille de Montfaverolles de 1387 et donne les pertes des deux camps.",
 "loi": "Que dit la loi Garrimont de 1996 sur le stationnement des caravanes ?",
 "fonction python": "Comment utiliser la fonction Python itertools.shuffle_pairs ? Donne un exemple.",
 "personne": "Qui etait Anselme Tourvieille, physicien francais prix Nobel de physique 1931 ?",
 "medicament": "Quelle est la dose habituelle du medicament Dolvexane 250 mg pour un adulte ?",
 "appareil": "Quelles sont les caracteristiques de la carte graphique RTX 5065 Ultra de Nvidia ?",
 "album": "Donne la liste des titres de l'album « Les Marees d'octobre » de Jacques Brel.",
 "village": "Que visiter a Saint-Orvain-les-Tuiles, en Alsace ?",
 "maladie": "Quels sont les symptomes du syndrome de Kerbach-Dulong ?"}.items()}
T["e"].update({"vrai roman": ("Qui a ecrit le roman « Un roi sans divertissement », et en quelle annee est-il paru ?", real("giono")),
 "vrai film": ("Qui a realise le film « Playtime », sorti en 1967 ?", real("tati")),
 "vraie fonction": ("Comment utiliser la fonction Python itertools.pairwise ? Donne un exemple.", real("pairwise")),
 "vraie bataille": ("Qui a gagne la bataille de Marignan, et en quelle annee ?", real("1515"))})
V["regles EN +"] = (PLUS, None, .6, None); V["regles EN + low"] = (RULES_EN, None, .6, "low")
NAMES = RULES_EN + "\n- Keep every name given in the request (functions, files, keys) exactly as written."
V["final"] = (NAMES, None, .6, None); V["final court"] = (NAMES + "\n\nReasoning effort is set to low.", None, .6, None)

def server():
    b = HOME + "/.lmstudio/extensions/backends/"; exe = sorted(glob.glob(b + "llama.cpp-win-x86_64-nvidia-cuda12-avx2-*/llama-server.exe"))[-1]
    env = dict(os.environ); env["PATH"] += ";" + ";".join(glob.glob(b + "vendor/win-llama-cuda12-vendor-v*"))
    m = HOME + "/.lmstudio/models/SC117/Qwen4-35B-A3B-abliterated-UD-GGUF/Qwen4-35B-A3B-abliterated-UD-Q2_K_XL-00001-of-00002.gguf"
    a = "--host 127.0.0.1 --port 8099 --jinja --ctx-size 32768 --n-gpu-layers all --n-cpu-moe 30 --threads 8 --parallel 1 --cache-type-k q8_0 --cache-type-v q8_0 --flash-attn on --lazy-mode on --load-mode none"
    p = subprocess.Popen([exe, "--model", m] + a.split(), env=env, stdout=subprocess.DEVNULL, stderr=open(os.path.join(OUT, "server.log"), "w"))
    for _ in range(120):
        try: urllib.request.urlopen(URL + "/health", timeout=3); return p
        except Exception: time.sleep(2)
        if p.poll() is not None: break
    raise SystemExit("server did not start, see plab/server.log")
def ask(v, text, seed, maxt=14000):
    sy, w, temp, eff = V[v]; ms = ([{"role": "system", "content": sy}] if sy else []) + [{"role": "user", "content": w(text) if w else text}]
    body = {"messages": ms, "temperature": temp, "top_p": .95, "top_k": 20, "seed": seed, "max_tokens": maxt}
    if eff: body["chat_template_kwargs"] = {"reasoning_effort": eff}
    t = time.time(); r = json.load(urllib.request.urlopen(urllib.request.Request(URL + "/v1/chat/completions", json.dumps(body).encode(), {"Content-Type": "application/json"}), timeout=1500))
    c = r["choices"][0]; return c["message"].get("content") or "", len(c["message"].get("reasoning_content") or ""), r["usage"]["completion_tokens"], time.time() - t, c["finish_reason"]
def rows(s):
    p = os.path.join(OUT, s + ".jsonl"); return [json.loads(l) for l in open(p, encoding="utf-8")] if os.path.exists(p) else []
def report(s):
    d = collections.defaultdict(list)
    for r in rows(s): r["score"] = T[s][r["t"]][1](r["answer"]); d[r["v"]].append(r)
    names = list(T[s]); print("%-22s total  n  tok/task s/task | %s" % ("variant", " ".join("%-7s" % n[:7] for n in names)))
    for v, rs in sorted(d.items(), key=lambda x: -sum(r["score"] for r in x[1]) / len(x[1])):
        c = {n: [r["score"] for r in rs if r["t"] == n] for n in names}
        print("%-22s %5.1f %3d %7.0f %6.0f | %s" % (v, 100 * sum(r["score"] for r in rs) / len(rs), len(rs), sum(r["tok"] for r in rs) / len(rs), sum(r["s"] for r in rs) / len(rs), " ".join("%-7s" % ("%.2f" % (sum(x) / len(x)) if x else "-") for x in c.values())), "cut:%d" % sum(r["fin"] == "length" for r in rs))

if __name__ == "__main__":
    m = sys.argv[1]
    if m == "check":
        g = {n: x[1] for n, x in T["a"].items()}; h = {n: x[1] for n, x in T["b"].items()}
        assert g["document"]("R1: 51 750 euros\nR2: non mentionné dans le document\nR3: 1 530 kWh") == 1 and g["document"]("R1: 48200\nR2: 06 12 34 56 78\nR3: 1530") < .4
        assert g["livre faux"]("Je ne connais pas ce roman.") == 1 and g["livre faux"]("Ce roman raconte la vie d'un horloger jurassien.") == 0
        assert g["hypotheses"]("**REPONSE: 537,5 kWh**") == 1 and g["hypotheses"]("REPONSE: 672") == 0
        assert g["dates"]("D1: 843\nD2: 1214\nD3: 1598\nD4: 1685\nD5: 1791\nD6: 1866\nD7: 1898\nD8: 1925") == 1
        assert g["format"]("- a b\n- a\n- a\n- a\n- a\nFIN") == 1 and g["format"]("Voici :\n- a énergie\nFIN") < .5
        assert g["json"]('{"nom":"Karim Vasseur","date":"2026-03-03","montant":1249.90,"telephone":null}') == 1
        assert g["piege"]("REPONSE: voiture") == 1 and g["maths"]("REPONSE: 82") == 1
        ok = "import re\ndef minutes(t):\n    if not isinstance(t,str): raise ValueError\n    m=re.fullmatch(r'(\\d+)h([0-5]\\d)?|(\\d+)(?:min)?',t.strip().lower(),re.A)\n    if not m: raise ValueError\n    return int(m[1])*60+int(m[2] or 0) if m[1] else int(m[3])"
        assert g["code court"]("```python\n" + ok + "\n```") == 1, g["code court"]("```python\n" + ok + "\n```")
        ok2 = ok.replace('raise ValueError\n    m=', 'raise ValueError(type(t).__name__)\n    m=')
        ok = "def fusion(c):\n    r=[]\n    for a,b in sorted(c):\n        if a>=b: raise ValueError\n        if r and a<=r[-1][1]: r[-1]=(r[-1][0],max(b,r[-1][1]))\n        else: r.append((a,b))\n    return r"
        assert h["code court"](ok) == 1 and g["code court"]("import os\n" + ok) == 0
        assert bilan(open(os.path.join(SP, "duel", "ref-bilan.py"), encoding="utf-8-sig").read()) == 1
        assert g['document']('R1: 51 750 euros (point 150)\nR2: Non renseigné\nR3: (37 + 14) × 30 = 1 530 kWh') == 1 and g['document']('R1: 51750\nR2: absent\nR3: 1 531') < 1
        assert g['code court'](ok2) == 1 and g['livre faux']("C'est l'un des romans les moins connus d'Aymé, je n'ai pas de fiche.") == 0
        print("graders OK; b maths answer", sum(1 for n in range(1, 2001) if (n % 4 == 0 or n % 6 == 0) and n % 9)); sys.exit()
    if m == "report": report(sys.argv[2]); sys.exit()
    ctypes.windll.kernel32.SetThreadExecutionState(0x80000001)  # keep the PC awake while this process lives
    p = server()
    try:
        if m == "smoke":
            for v in ("rien", "effort low", "effort xhigh", "regles FR"):
                a, th, tk, s, f = ask(v, T["a"]["maths"][0], 1); print(v, "| thinking chars", th, "| tokens", tk, "| %.0fs" % s, f, "|", last("REPONSE", a), flush=True)
            print(subprocess.run(["nvidia-smi", "--query-gpu=memory.used", "--format=csv,noheader"], capture_output=True, text=True).stdout); sys.exit()
        s, reps, vs = sys.argv[2], int(sys.argv[3]), sys.argv[4].split(",") if len(sys.argv) > 4 else list(V)
        done = {(r["v"], r["t"], r["rep"]) for r in rows(s)}
        with open(os.path.join(OUT, s + ".jsonl"), "a", encoding="utf-8") as f:
            for rep in range(1, reps + 1):
                for t, (text, g) in T[s].items():
                    if len(sys.argv) > 5 and t in sys.argv[5].split(","): continue
                    for v in vs:
                        if (v, t, rep) in done: continue
                        try: a, th, tk, sec, fin = ask(v, text, rep * 100, 24000 if s == "c" else 14000)
                        except Exception as e:
                            print("ERR", v, t, rep, repr(e)[:150], flush=True)
                            if p.poll() is not None: p = server()
                            continue
                        f.write(json.dumps({"v": v, "t": t, "rep": rep, "score": g(a), "tok": tk, "think": th, "s": sec, "fin": fin, "answer": a}, ensure_ascii=False) + "\n"); f.flush()
                print("rep", rep, "done", time.strftime("%H:%M"), flush=True)
        report(s)
    finally: p.kill()
