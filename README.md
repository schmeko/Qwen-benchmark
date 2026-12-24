# Qwen 3.6 contre Qwen 4 en local : raisonnement et longues conversations

**Attention : ce test compare des versions « abliterated » (modifiées pour retirer les refus), faites par deux auteurs différents et compressées différemment (Q3_K_M et Q2_K_XL). Ce ne sont pas les modèles officiels, et les résultats ne disent rien de sûr sur ceux-ci.**

**État : tests en cours.** Les questions difficiles sont finies. Les longues conversations ne le sont pas.

> **Sécurité.** La notation exécute du code Python écrit par les modèles. Un filtre refuse les imports et fonctions dangereux, mais ce n'est pas une vraie protection. Lancez les tests **uniquement dans un environnement isolé** (machine virtuelle ou PC sans données importantes). `python scores.py`, sans option, n'exécute pas ce code.

> **Transparence.** Ce benchmark a été préparé avec l'aide de Claude (Anthropic), alors qu'un modèle Claude (Opus 5.5) sert de repère. Son score de 100 % est donc à lire avec prudence : les questions peuvent l'avantager sans qu'on l'ait voulu.

## But

Savoir lequel de ces deux fichiers utiliser sur un PC avec une carte graphique de 8 Go et 16 Go de RAM, pour :

1. des questions difficiles de raisonnement ;
2. de longues conversations, jusqu'à environ 240 000 tokens (un token est un petit morceau de mot).

Les questions sont écrites en français, mais **la qualité du français n'a pas été évaluée**.

## Méthode

### 1. Questions difficiles (fini)

**27 questions différentes, posées 3 fois chacune**, soit 81 réponses par modèle. Ce ne sont pas 81 questions différentes.

| Catégorie | Questions |
|---|---|
| Code | 8 |
| Maths | 5 |
| Technique (réseau, électricité, automate, mécanique, chimie...) | 9 |
| Logique, optimisation, document | 5 |

- Chaque question est posée seule, sans consigne système aux modèles Qwen. Longueur maximale : 40 000 tokens, réflexion comprise.
- **Deuxième chance :** seules les réponses coupées par cette limite ont été reposées, avec 120 000 tokens. Les réponses fausses mais complètes n'ont pas été reposées. Les scores avant et après sont donc donnés séparément.

### 2. Longues conversations (en cours)

Chaque conversation compte 30 messages. Chaque message contient un dossier de relevés et une question. Les mêmes questions sont posées à plusieurs tailles : seule la quantité de texte change.

| Essai | Taille visée | Fenêtre du modèle | Répétitions |
|---|---|---|---|
| `plein` | 30 000, 150 000, 200 000 et 240 000 tokens | assez grande pour tout garder | 3 |
| `glisse` : LM Studio efface le début | 150 000 | 65 536 | 3 |
| `milieu` : LM Studio efface le milieu | 150 000 | 65 536 | 3 |
| `resume` : le modèle résume la conversation | 150 000 | 65 536 | 3 |
| `arret` : LM Studio refuse de continuer | 150 000 | 65 536 | 1 |

Cela fait au plus 1 320 réponses pour les deux modèles. L'essai `arret` peut en donner moins, car il s'interrompt après trois refus de suite.

Sept genres de questions : calcul suivi d'un message à l'autre, rappel, formule, code, total, information absente (la bonne réponse est « INCONNU ») et logique. Une règle donnée une seule fois au début (`CODE`) doit être appliquée à chaque réponse.

## Matériel et versions

| Élément | Version |
|---|---|
| Processeur | AMD Ryzen 7 8700F |
| Mémoire (RAM) | 16 Go, dont 15,7 Go utilisables |
| Carte graphique | NVIDIA GeForce RTX 5060, 8 Go, pilote 621.47 |
| Système | Windows 11 Pro 10.0.26300 |
| LM Studio | 0.4.30+2 |
| Moteur | llama.cpp de LM Studio, CUDA 12, 2.89.0 |
| SDK LM Studio | 2.1.0 |
| Python / Node.js | 3.13.14 / 24.22.1 |
| Claude Code (pour le repère) | 2.1.355 |

Versions relevées le 24/12/2026, pendant les tests. Pour les questions difficiles, la version du moteur n'a pas été enregistrée : elle est déduite, car le script prend la plus récente installée.

## Modèles

| | Qwen 3.6 | Qwen 4 |
|---|---|---|
| Dépôt Hugging Face | `mradermacher/Huihui-Qwen3.6-35B-A3B-abliterated-i1-GGUF` | `SC117/Qwen4-35B-A3B-abliterated-UD-GGUF` |
| Fichier | `Huihui-Qwen3.6-35B-A3B-abliterated.i1-Q3_K_M.gguf` | `Qwen4-35B-A3B-abliterated-UD-Q2_K_XL-00001-of-00002.gguf` et `-00002-of-00002.gguf` |
| Quantification (compression) | Q3_K_M | Q2_K_XL |
| Taille | 16,8 Go | 27,7 Go |
| Empreinte SHA-256 | à compléter | à compléter |
| Révision du dépôt | à compléter | à compléter |

Repère : Claude Opus 5.5 (`claude-opus-5-5`), effort moyen, sans outil, seulement sur les questions difficiles.

## Réglages

Identiques pour les deux modèles Qwen :

- température 0,6 ; top_p 0,95 ; top_k 20 ;
- cache K et V en q8_0, flash attention activée, un seul modèle à la fois ;
- questions difficiles : moteur lancé directement, fenêtre de 49 152 tokens, tirage aléatoire fixé (100, 200 et 300) ;
- deuxième chance : application LM Studio, fenêtre de 131 072, tirage non fixé ;
- longues conversations : application LM Studio, 16 000 tokens au plus par réponse, tirage non fixé.

Une différence : dans LM Studio, la part du modèle placée en RAM change selon le modèle et la fenêtre, pour tenir dans la carte graphique. Cela joue surtout sur la vitesse.

## Notation

- Automatique, sans IA. Les réponses attendues sont calculées par programme.
- Questions à plusieurs résultats et code : note partielle possible, entre 0 et 1.
- Code : le programme du modèle est exécuté sur des cas de test. SQL : la requête est exécutée sur de petites bases.
- Conversations : juste ou faux. Une réponse fausse est classée « réponse fausse », « dit inconnu » ou « sans reponse » (vide ou sans ligne `REPONSE:`).

## Résultats

### Questions difficiles

Calculés par `python scores.py`, qui donne aussi le détail par catégorie.

**Avant la deuxième chance (40 000 tokens)**

| Modèle | Score moyen | Réponses parfaites | Coupées | Temps moyen |
|---|---|---|---|---|
| Qwen 3.6 | 53,3 % | 37/81 | 22 | 418 s |
| Qwen 4 | 70,8 % | 54/81 | 6 | 233 s |
| Opus 5.5 (repère) | 100 % | 81/81 | 0 | non comparable |

**Après la deuxième chance (120 000 tokens, réponses coupées seulement)**

| Modèle | Score moyen | Réponses parfaites | Encore coupées |
|---|---|---|---|
| Qwen 3.6 | 66,9 % | 48/81 | 1 |
| Qwen 4 | 76,9 % | 59/81 | 0 |
| Opus 5.5 (repère) | 100 % | 81/81 | 0 |

### Longues conversations

Tests en cours.

## Limites

- Fichiers non officiels, d'auteurs et de compressions différents : l'écart peut venir de là, et pas seulement du modèle.
- 27 questions et 3 essais, c'est peu. Un petit écart ne prouve rien.
- La deuxième chance aide surtout le modèle le plus souvent coupé, ici Qwen 3.6.
- Refaire les tests ne donnera pas exactement les mêmes réponses, car le tirage n'est pas fixé partout.
- La réflexion des modèles n'a pas été enregistrée pour la première série de questions difficiles.
- Les temps d'Opus passent par Internet, avec 4 questions à la fois : ils ne sont pas comparables. Il a aussi tourné en même temps que Qwen au début, ce qui a pu ralentir Qwen.
- Le PC manquait presque toujours de RAM, ce qui peut réduire la vitesse.

## Incidents et changements pendant les tests

- **Nuit du 22 au 23/12/2026 :** le correcteur ne reconnaissait pas « RÉPONSE » avec un accent. Il a été corrigé pendant la première série. Les scores ci-dessus sont recalculés avec le correcteur final, sauf pour le code Python, dont la notation n'utilise pas cette ligne.
- **23/12/2026, 07:44 :** lanceur coupé, puis relancé là où il s'était arrêté. Aucune réponse enregistrée n'a été perdue.
- **24/12/2026, 00:26 :** le moteur a planté pendant une conversation (Qwen 3.6, 150 000 tokens, message 13). Le script a compté à tort trois erreurs du modèle. Elles ont été retirées, puis les trois questions ont été reposées. `long.py` a été corrigé : après une panne, il recharge le modèle et repose la question. Les questions, les réglages et la notation n'ont pas changé.
- **Version publiée :** dans `long.py`, une étiquette a été renommée en « réponse fausse », car l'ancienne était trompeuse. C'est la seule différence avec le script utilisé.

## Refaire les tests

À faire dans un environnement isolé, sous Windows, avec une carte NVIDIA. Il faut installer LM Studio, Python et Node.js, puis télécharger les deux modèles dans LM Studio.

1. Vérifier le correcteur :

   ```
   python ultra.py check
   ```

2. Lancer les questions difficiles, 3 fois chacune :

   ```
   python ultra.py run 3
   ```

3. Préparer les longues conversations. Dans les réglages de LM Studio, la protection de chargement (« model loading guardrails ») était désactivée pour ces tests, car les modèles sont trop gros pour elle sur ce PC. L'ordinateur peut alors manquer de mémoire : pensez à la réactiver après.

   ```
   cd lmstudio
   npm ci
   cd ..
   lms server start
   ```

4. Lancer la deuxième chance, puis les conversations. Cela dure plusieurs jours :

   ```
   python long.py run
   ```

5. Voir les scores :

   ```
   python ultra.py report
   python long.py report
   ```

Les nouvelles réponses s'écrivent à côté des scripts, pas dans `resultats/`. Chaque réponse est enregistrée dès qu'elle est finie : la même commande reprend où elle s'était arrêtée. `ultra.py report` et `long.py report` exécutent à nouveau le code des modèles.

Le repère Opus est facultatif. Il demande un compte Claude et consomme son quota : `python opus.py run 3`.

## Fichiers

| Fichier | Rôle |
|---|---|
| `ultra_tasks.py` | Les 27 questions difficiles et leur correcteur |
| `ultra.py`, `opus.py` | Posent les questions difficiles à Qwen et à Opus |
| `long_tasks.py`, `long.py` | Questions et lanceur des longues conversations |
| `lmstudio/` | Lien entre les scripts Python et LM Studio (`pont.mjs`) et ses dépendances |
| `prompt_lab.py`, `prompt_hard.py`, `duel/bilan.txt` | Outils de correction utilisés par les autres scripts. Contiennent aussi d'anciennes questions, hors de ce benchmark |
| `solutions2.py` | Deuxième calcul, indépendant, de plusieurs réponses attendues |
| `essai_long.py`, `faux_lm.py` | Test du lanceur avec un faux LM Studio |
| `essai_debordement.py` | Essai de ce que LM Studio efface quand la fenêtre déborde |
| `scores.py` | Scores des questions difficiles, avant et après la deuxième chance |
| `resultats/ultra.jsonl`, `resultats/opus.jsonl` | Réponses brutes aux questions difficiles |
| `resultats/ultra_long.jsonl` | Réponses brutes de la deuxième chance |
| `resultats/sonde.jsonl` | Tailles de fenêtre qui se chargent, avec la mémoire et la vitesse |
| `plab/`, `opus_vide/` | Dossiers de travail vides, nécessaires aux scripts |

## Auteur et licence

- Auteur : Schmeko
- Licence de ce projet : MIT, voir `LICENSE`
- Modèles : les deux fichiers indiquent la licence Apache 2.0
