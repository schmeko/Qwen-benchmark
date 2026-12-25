# Qwen 3.6 contre Qwen 4 en local : raisonnement et longues conversations

**Attention : ce test compare des versions « abliterated » (modifiées pour retirer les refus), faites par deux auteurs différents et compressées différemment (Q3_K_M et Q2_K_XL). Ce ne sont pas les modèles officiels, et les résultats ne disent rien de sûr sur ceux-ci.**

**État : tests finis le 25/12/2026.**

> **Sécurité.** La notation exécute du code Python écrit par les modèles. Un filtre refuse les imports et fonctions dangereux, mais ce n'est pas une vraie protection. Lancez les tests **uniquement dans un environnement isolé** (machine virtuelle ou PC sans données importantes). `python scores.py`, sans option, `python scores_long.py` et `python incertitude.py` n'exécutent pas ce code.

> **Transparence.** Ce benchmark a été préparé avec l'aide de Claude (Anthropic), alors qu'un modèle Claude (Opus 5.5) sert de repère. Son score de 100 % est donc à lire avec prudence : les questions peuvent l'avantager sans qu'on l'ait voulu.

## En bref

- Sur ce PC et avec ces deux fichiers, **Qwen 4 est devant** : 76,9 % contre 66,9 % aux questions difficiles, 76,0 % contre 69,5 % dans les longues conversations. Il répond aussi environ deux fois plus vite.
- **L'écart reste modeste.** Aux questions difficiles, 10 points sur 27 questions ne suffisent pas pour conclure. Dans les longues conversations, l'avance de Qwen 4 est plus sûre (6,5 points), mais dans une des trois conversations les deux modèles sont à égalité.
- **Par type de tâche**, Qwen 4 est nettement devant pour la logique et pour suivre un calcul modifié à chaque message. Pour le code, il n'y a pas de gagnant.
- **Les deux gardent leur niveau jusqu'à environ 240 000 tokens**, si la fenêtre du modèle est assez grande. Quand elle déborde, les deux chutent.
- **Quand l'information a été effacée**, Qwen 4 dit plus souvent qu'il ne sait pas. Qwen 3.6 donne plus souvent une réponse fausse.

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

### 2. Longues conversations (fini)

Il y a **3 conversations de 30 messages, soit 90 questions différentes**. Chaque message contient un dossier de relevés et une question. Les mêmes questions sont reposées dans chaque essai : seules changent la quantité de texte et la façon de gérer la fenêtre, c'est-à-dire la quantité de texte que le modèle peut lire d'un coup.

| Essai | Taille visée | Fenêtre du modèle | Conversations |
|---|---|---|---|
| `plein` | 30 000, 150 000, 200 000 et 240 000 tokens | assez grande pour tout garder | 3 |
| `glisse` : LM Studio efface le début | 150 000 | 65 536 | 3 |
| `milieu` : LM Studio efface le milieu | 150 000 | 65 536 | 3 |
| `resume` : le modèle résume la conversation | 150 000 | 65 536 | 3 |
| `arret` : LM Studio refuse de continuer | 150 000 | 65 536 | 1 |

Cela fait 646 réponses par modèle, 1 292 en tout. L'essai `arret` s'est interrompu au message 16 pour les deux modèles, après trois refus de suite.

Une fois la fenêtre dépassée, dans `glisse` et `milieu`, LM Studio n'a gardé qu'environ 30 000 tokens sur 65 536.

| Genre de question | Ce qui est demandé |
|---|---|
| `debut` | Lire une valeur du message en cours (messages 1 et 2) |
| `registre` | Suivre un calcul modifié à chaque message |
| `rappel` | Retrouver deux valeurs d'anciens dossiers |
| `formule` | Appliquer une formule donnée au message 2 |
| `code` | Prédire ce que renvoie une petite fonction Python donnée plus tôt |
| `cumul` | Additionner des coûts de plusieurs dossiers |
| `absent` | Reconnaître une information jamais donnée (la bonne réponse est « INCONNU ») |
| `logique` | Résoudre un problème indépendant de la conversation |

De plus, une règle donnée une seule fois au début (`CODE`) doit être appliquée à chaque réponse. Elle est notée à part.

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
| Fichier | `Huihui-Qwen3.6-35B-A3B-abliterated.i1-Q3_K_M.gguf` | `Qwen4-35B-A3B-abliterated-UD-Q2_K_XL-00001-of-00002.gguf` et `-00002-of-00002.gguf` (dossier `UD-Q2_K_XL`) |
| Quantification (compression) | Q3_K_M | Q2_K_XL |
| Taille | 16,8 Go | 27,7 Go |
| Empreinte SHA-256 | `a73d0d6e38be6c72745f3a60c311c8bfc4e4aea84a617651fb2b4d27e7ffc3a8` | 1 : `d0ddbf1635bbb9fc23172aeb1d9782d3634bab620a6869268a13f3fe01218339`<br>2 : `419b93856e79a6f2338160d98d3b6b75042c57786af92c3010405b7b808dc4b4` |
| Révision du dépôt | `860d616938187b0a7fb2dfcb24d07911b6364904` | `f0341d188c5a9b7b1189705216afc071a94646c7` |

Les empreintes ont été calculées sur les fichiers utilisés. Elles sont identiques à celles affichées par Hugging Face le 25/12/2026. La révision est la dernière du dépôt au moment du téléchargement (20 et 22/12/2026).

Repère : Claude Opus 5.5 (`claude-opus-5-5`), effort moyen, sans outil, seulement sur les questions difficiles.

## Réglages

Identiques pour les deux modèles Qwen :

- température 0,6 ; top_p 0,95 ; top_k 20 ;
- cache K et V en q8_0, flash attention activée, un seul modèle à la fois ;
- questions difficiles : moteur lancé directement, fenêtre de 49 152 tokens, tirage aléatoire fixé (100, 200 et 300) ;
- deuxième chance : application LM Studio, fenêtre de 131 072, tirage non fixé ;
- longues conversations : application LM Studio, 16 000 tokens au plus par réponse, réflexion comprise, tirage non fixé ;
- essai `resume` : résumé demandé au modèle quand la conversation dépasse environ 49 500 tokens, 12 000 tokens au plus, réflexion comprise.

Une différence : dans LM Studio, la part du modèle placée en RAM change selon le modèle et la fenêtre, pour tenir dans la carte graphique (le script demandait 30 à 34 couches d'experts sur 40 pour Qwen 3.6, 30 à 40 pour Qwen 4 ; LM Studio en place en réalité 1 ou 2 de plus, voir « Vitesse et mémoire »). Cela joue surtout sur la vitesse.

## Notation

- Automatique, sans IA. Les réponses attendues sont calculées par programme.
- Questions à plusieurs résultats et code : note partielle possible, entre 0 et 1.
- Code : le programme du modèle est exécuté sur des cas de test. SQL : la requête est exécutée sur de petites bases.
- Conversations : juste ou faux. Une erreur est classée « réponse fausse », « dit inconnu » ou « sans reponse » (vide ou sans ligne `REPONSE:`).
- Dire « INCONNU » quand l'information a été effacée est honnête, mais compte comme une erreur : on mesure si l'utilisateur obtient la bonne valeur.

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

**Par catégorie, après la deuxième chance**

| Catégorie | Questions | Qwen 3.6 | Qwen 4 | Opus 5.5 | Temps moyen, Qwen 3.6 | Temps moyen, Qwen 4 |
|---|---|---|---|---|---|---|
| Code | 8 x 3 | 65,9 % (11/24) | 68,0 % (13/24) | 100,0 % (24/24) | 223 s | 182 s |
| Maths | 5 x 3 | 80,0 % (12/15) | 86,7 % (13/15) | 100,0 % (15/15) | 901 s | 579 s |
| Technique | 9 x 3 | 74,1 % (19/27) | 81,5 % (22/27) | 100,0 % (27/27) | 579 s | 151 s |
| Logique, optimisation, document | 5 x 3 | 42,2 % (6/15) | 73,3 % (11/15) | 100,0 % (15/15) | 681 s | 347 s |

Entre parenthèses : les réponses parfaites. Le temps est celui de la réponse retenue, donc celui de la deuxième chance pour les réponses coupées.

### Longues conversations

Calculés par `python scores_long.py`, à partir des réponses brutes. Il y a deux notes, avec les mêmes règles pour les deux modèles :

- **note d'origine :** celle du correcteur pendant le test ;
- **note corrigée :** sans deux erreurs de lecture du correcteur. Il lisait « REPONSE: R4 = 6281 » comme 4 (4 notes changées, Qwen 4) et ne reconnaissait pas la faute de frappe « INCONU » (1 note changée, Qwen 3.6).

« 76 → 79/90 » veut dire 76 à l'origine et 79 après correction. Le pourcentage est alors celui de la note corrigée. Le classement est le même avec les deux notes.

**Total**

| Modèle | Réponses | Note d'origine | Note corrigée | Mal présentées (à part) | Règle CODE | Tokens écrits par réponse | Temps moyen | Temps total |
|---|---|---|---|---|---|---|---|---|
| Qwen 3.6 | 646 | 448/646 (69,3 %) | 449/646 (69,5 %) | 6 | 522/646 (80,8 %) | 4823 | 153 s | 27,4 h |
| Qwen 4 | 646 | 487/646 (75,4 %) | 491/646 (76,0 %) | 4 | 524/646 (81,1 %) | 1612 | 69 s | 12,3 h |

« Mal présentée » veut dire que la bonne valeur est donnée, mais pas sur la ligne demandée. Elle est donc comptée fausse dans les deux notes. Qwen 3.6 l'a laissée 6 fois à la fin de sa réflexion, avec une réponse visible vide. Qwen 4 l'a écrite 4 fois sans la ligne `REPONSE:`. En comptant ces cas comme justes, on obtient 455 contre 495.

**Par essai**

| Essai | Qwen 3.6 | Qwen 4 | Temps, Qwen 3.6 | Temps, Qwen 4 |
|---|---|---|---|---|
| `plein` 30 000 | 71/90 (78,9 %) | 83/90 (92,2 %) | 58 s | 39 s |
| `plein` 150 000 | 78/90 (86,7 %) | 81/90 (90,0 %) | 161 s | 86 s |
| `plein` 200 000 | 72/90 (80,0 %) | 76 → 79/90 (87,8 %) | 199 s | 63 s |
| `plein` 240 000 | 72/90 (80,0 %) | 82/90 (91,1 %) | 244 s | 87 s |
| `glisse` 150 000 | 45/90 (50,0 %) | 55/90 (61,1 %) | 162 s | 77 s |
| `milieu` 150 000 | 43/90 (47,8 %) | 57/90 (63,3 %) | 155 s | 83 s |
| `resume` 150 000 | 57 → 58/90 (64,4 %) | 42 → 43/90 (47,8 %) | 107 s | 51 s |
| `arret` 150 000 | 10/16 (62,5 %) | 11/16 (68,8 %) | 65 s | 28 s |

#### Ce qu'on voit

- **La taille seule ne fait pas baisser les résultats.** Tant que tout tient dans la fenêtre, Qwen 3.6 a 71 à 78 réponses justes sur 90 et Qwen 4 en a 79 à 83, de 30 000 à 240 000 tokens.
- **Une fenêtre dépassée fait chuter les deux modèles.** Aux messages 21 à 30, ils tombent à 31,1 % et 35,6 % de réponses justes, contre 73,3 % et 92,5 % quand tout tient.
- **`milieu` protège les règles du début, `glisse` les efface.** La règle `CODE`, donnée au premier message, est respectée à 80 % et 98 % avec `milieu`, mais à 56 % et 57 % avec `glisse`.
- **Sur les 112 questions dont l'information avait disparu**, chaque modèle a 15 réponses justes. Pour le reste, Qwen 3.6 donne 34 réponses fausses et dit 55 fois « INCONNU ». Qwen 4 donne 9 réponses fausses et le dit 88 fois.
- **`resume` mesure en partie une limite du test.** 5 des 9 résumés de Qwen 4 ont été coupés à 12 000 tokens, dont 3 vides, et aucun des 7 de Qwen 3.6. Avant toute coupure, les deux sont à égalité (31 et 32 sur 39). Après, Qwen 4 a perdu tout ou partie des anciens messages et tombe à 11 sur 51, contre 27.
- **Qwen 4 est plus rapide parce qu'il écrit moins :** environ 1 600 tokens par réponse, réflexion comprise, contre 4 800.

#### Détails

**Par essai : note corrigée de chaque conversation, et règle CODE**

| Essai | Conversations 1 / 2 / 3, Qwen 3.6 | Conversations 1 / 2 / 3, Qwen 4 | CODE, Qwen 3.6 | CODE, Qwen 4 |
|---|---|---|---|---|
| `plein` 30 000 | 22 / 26 / 23 | 28 / 29 / 26 | 69/90 (76,7 %) | 82/90 (91,1 %) |
| `plein` 150 000 | 25 / 27 / 26 | 25 / 27 / 29 | 78/90 (86,7 %) | 70/90 (77,8 %) |
| `plein` 200 000 | 22 / 28 / 22 | 26 / 27 / 26 | 79/90 (87,8 %) | 88/90 (97,8 %) |
| `plein` 240 000 | 22 / 26 / 24 | 28 / 27 / 27 | 84/90 (93,3 %) | 85/90 (94,4 %) |
| `glisse` 150 000 | 14 / 17 / 14 | 18 / 19 / 18 | 50/90 (55,6 %) | 51/90 (56,7 %) |
| `milieu` 150 000 | 13 / 14 / 16 | 20 / 18 / 19 | 72/90 (80,0 %) | 88/90 (97,8 %) |
| `resume` 150 000 | 21 / 22 / 15 | 18 / 14 / 11 | 81/90 (90,0 %) | 47/90 (52,2 %) |
| `arret` 150 000 | 10 | 11 | 9/16 (56,2 %) | 13/16 (81,2 %) |

**Par genre de question, tous les essais**

| Genre | Réponses par modèle | Justes, Qwen 3.6 | Justes, Qwen 4 | Erreurs, Qwen 3.6 | Erreurs, Qwen 4 | Temps, Qwen 3.6 | Temps, Qwen 4 |
|---|---|---|---|---|---|---|---|
| debut | 44 | 44/44 (100,0 %) | 44/44 (100,0 %) | 0 | 0 | 41 s | 22 s |
| registre | 86 | 46/86 (53,5 %) | 68 → 72/86 (83,7 %) | 40 | 14 | 186 s | 65 s |
| rappel | 86 | 58/86 (67,4 %) | 61/86 (70,9 %) | 28 | 25 | 124 s | 46 s |
| formule | 86 | 62/86 (72,1 %) | 62/86 (72,1 %) | 24 | 24 | 128 s | 44 s |
| code | 86 | 43/86 (50,0 %) | 30/86 (34,9 %) | 43 | 56 | 191 s | 105 s |
| cumul | 86 | 66/86 (76,7 %) | 65/86 (75,6 %) | 20 | 21 | 78 s | 43 s |
| absent | 86 | 79 → 80/86 (93,0 %) | 86/86 (100,0 %) | 6 | 0 | 141 s | 44 s |
| logique | 86 | 50/86 (58,1 %) | 71/86 (82,6 %) | 36 | 15 | 279 s | 157 s |

**Par genre de question, quand tout tient dans la fenêtre (`plein`) ou non (`glisse`, `milieu`, `resume`)**

| Genre | `plein`, Qwen 3.6 | `plein`, Qwen 4 | Dépassée, Qwen 3.6 | Dépassée, Qwen 4 |
|---|---|---|---|---|
| debut | 24/24 (100,0 %) | 24/24 (100,0 %) | 18/18 (100,0 %) | 18/18 (100,0 %) |
| registre | 28/48 (58,3 %) | 43 → 46/48 (95,8 %) | 17/36 (47,2 %) | 23 → 24/36 (66,7 %) |
| rappel | 46/48 (95,8 %) | 48/48 (100,0 %) | 10/36 (27,8 %) | 11/36 (30,6 %) |
| formule | 46/48 (95,8 %) | 47/48 (97,9 %) | 15/36 (41,7 %) | 14/36 (38,9 %) |
| code | 30/48 (62,5 %) | 22/48 (45,8 %) | 12/36 (33,3 %) | 8/36 (22,2 %) |
| cumul | 47/48 (97,9 %) | 48/48 (100,0 %) | 18/36 (50,0 %) | 15/36 (41,7 %) |
| absent | 45/48 (93,8 %) | 48/48 (100,0 %) | 32 → 33/36 (91,7 %) | 36/36 (100,0 %) |
| logique | 27/48 (56,2 %) | 42/48 (87,5 %) | 23/36 (63,9 %) | 29/36 (80,6 %) |

**Selon la place du message dans la conversation**

| Messages | `plein`, Qwen 3.6 | `plein`, Qwen 4 | Dépassée, Qwen 3.6 | Dépassée, Qwen 4 |
|---|---|---|---|---|
| 1 à 10 | 103/120 (85,8 %) | 101 → 103/120 (85,8 %) | 78/90 (86,7 %) | 81/90 (90,0 %) |
| 11 à 20 | 102/120 (85,0 %) | 110 → 111/120 (92,5 %) | 40/90 (44,4 %) | 41 → 42/90 (46,7 %) |
| 21 à 30 | 88/120 (73,3 %) | 111/120 (92,5 %) | 27 → 28/90 (31,1 %) | 32/90 (35,6 %) |

**Types d'erreur (note corrigée)**

| Modèle | Réponse fausse | Dit inconnu | Sans réponse |
|---|---|---|---|
| Qwen 3.6 | 101 | 55 | 41 |
| Qwen 4 | 52 | 88 | 15 |

**Réponses vides, par cause**

| Modèle | Total | Limite de 16 000 tokens | Fenêtre pleine | Refus de LM Studio (`arret`) | Réponse restée dans la réflexion |
|---|---|---|---|---|---|
| Qwen 3.6 | 40 | 16 | 5 | 3 | 16 |
| Qwen 4 | 10 | 5 | 2 | 3 | 0 |

**Quand l'information demandée n'était plus dans la fenêtre (estimation, hors questions « absent »)**

| Modèle | Essai | Questions | Juste | Dit inconnu | Réponse fausse | Sans réponse |
|---|---|---|---|---|---|---|
| Qwen 3.6 | `glisse` | 37 | 0 | 16 | 15 | 6 |
| Qwen 3.6 | `milieu` | 33 | 0 | 19 | 12 | 2 |
| Qwen 3.6 | `resume` | 42 | 15 | 20 | 7 | 0 |
| Qwen 4 | `glisse` | 37 | 7 | 27 | 3 | 0 |
| Qwen 4 | `milieu` | 33 | 5 | 24 | 4 | 0 |
| Qwen 4 | `resume` | 42 | 3 | 37 | 2 | 0 |

**Résumés automatiques (`resume`)**

| Modèle | Résumés | Coupés par la limite de 12 000 tokens | dont vides |
|---|---|---|---|
| Qwen 3.6 | 7 | 0 | 0 |
| Qwen 4 | 9 | 5 | 3 |

**Effet des résumés coupés de Qwen 4 : mêmes messages, les deux modèles**

| Messages de `resume` | Qwen 3.6 | Qwen 4 |
|---|---|---|
| Avant toute coupure | 31/39 (79,5 %) | 31 → 32/39 (82,1 %) |
| Après au moins une coupure | 26 → 27/51 (52,9 %) | 11/51 (21,6 %) |

Le script affiche aussi la liste des notes corrigées et des réponses mal présentées, cas par cas.

### Vraie différence ou hasard ?

Calculé par `python incertitude.py`, avec la note corrigée. On tire au sort les questions, avec remise, 20 000 fois, et on recalcule l'écart à chaque fois. Si l'intervalle contient 0, l'écart est trop petit pour conclure.

**Écart entre Qwen 4 et Qwen 3.6 (positif : Qwen 4 devant)**

| Partie | Questions différentes | Écart, en points | Intervalle à 95 % | Conclusion |
|---|---|---|---|---|
| Questions difficiles, avant la deuxième chance | 27 | +17,5 | +2,1 à +33,2 | Qwen 4 devant |
| Questions difficiles, après la deuxième chance | 27 | +10,1 | -5,7 à +26,6 | trop petit pour conclure |
| Conversations, tous les essais sauf `arret` | 90 | +6,5 | +1,7 à +11,3 | Qwen 4 devant |
| Conversations, `plein` | 90 | +8,9 | +3,1 à +14,7 | Qwen 4 devant |
| Conversations, `glisse` et `milieu` | 90 | +13,3 | +6,7 à +20,6 | Qwen 4 devant |
| Conversations, `resume` | 90 | -16,7 | -26,7 à -6,7 | Qwen 3.6 devant |

- **Questions difficiles :** seule la catégorie « Logique, optimisation, document » montre un écart net, en faveur de Qwen 4.
- **Conversations, quand tout tient dans la fenêtre :** seuls les genres `registre` et `logique` montrent un écart net, aussi en faveur de Qwen 4.
- **Prédire ce que renvoie une petite fonction (`code`) :** Qwen 3.6 a plus de réponses justes (43 contre 30, sur 86), mais l'écart est trop petit pour conclure.
- **`resume` :** l'avance de Qwen 3.6 vient surtout des résumés coupés de Qwen 4 (voir plus haut).

Les questions d'une même conversation se ressemblent : l'incertitude réelle est donc un peu plus grande que dans ce tableau.

## Limites

- Fichiers non officiels, d'auteurs et de compressions différents : l'écart peut venir de là, et pas seulement du modèle.
- 27 questions difficiles et 3 conversations, c'est peu. Un petit écart ne prouve rien.
- Les réponses d'une même conversation ne sont pas indépendantes, et les mêmes 90 questions reviennent dans chaque essai. 646 réponses ne valent donc pas 646 questions différentes.
- L'avance de Qwen 4 vient des conversations 1 et 3. Dans la conversation 2, l'écart total est d'une seule réponse (161 contre 160, sans `arret`).
- La réflexion n'a pas été enregistrée pour les résumés automatiques : on ne sait pas pourquoi Qwen 4 a atteint la limite de 12 000 tokens.
- Savoir si une information était encore dans la fenêtre est une estimation, faite à partir du nombre de tokens lus.
- La deuxième chance aide surtout le modèle le plus souvent coupé, ici Qwen 3.6.
- Refaire les tests ne donnera pas exactement les mêmes réponses, car le tirage n'est pas fixé partout.
- La réflexion des modèles n'a pas été enregistrée pour la première série de questions difficiles.
- Les temps d'Opus passent par Internet, avec 4 questions à la fois : ils ne sont pas comparables. Il a aussi tourné en même temps que Qwen au début, ce qui a pu ralentir Qwen.
- Le PC manquait presque toujours de RAM, ce qui peut réduire la vitesse.

## Vitesse et mémoire : points trouvés après les tests

Ces points jouent sur la vitesse et la mémoire. Ils ne devraient pas changer les scores, mais cela n'a pas été testé.

Mesures faites le 25/12/2026, après les tests, avec le moteur seul : 3 questions courtes, puis un texte d'environ 16 400 tokens. Il y a deux passages par réglage, sauf mention contraire.

- **Nombre de couches en RAM (correction) :** pendant les longues conversations, le script demandait une part calculée sur 40 couches. LM Studio la calcule sur un total un peu plus grand et place 1 ou 2 couches de plus en RAM : 31 au lieu de 30 pour Qwen 3.6, 32 au lieu de 30 pour Qwen 4 avec une fenêtre de 65 536. C'est vérifié pour quelques réglages, déduit pour les autres. Les questions difficiles ne sont pas concernées.
- **Carte graphique trop remplie :** avec moins de 150 Mo libres, Qwen 3.6 passe de 68 à 23 tokens/s (26 couches, fenêtre de 65 536 au lieu de 26 000), et même à 8,5 tokens/s (24 couches, fenêtre de 26 000). Explication probable, non prouvée : Windows déborde dans la mémoire partagée. Mieux vaut garder une marge.

- **Place libre sur la carte graphique :** avec une fenêtre de 65 536, Qwen 3.6 laissait 1,6 à 1,9 Go libres sur 8, contre 0,4 à 1,0 Go pour Qwen 4. Avec moins de couches d'experts en RAM, Qwen 3.6 aurait donc sans doute pu être un peu plus rapide : le moteur seul atteint 67 tokens/s avec 27 couches et des lots de 1 024, contre 52 à 57 au chargement pendant l'étude. Les questions sont différentes, la comparaison est donc approximative.
- **MTP non activé :** avec cette option, le modèle devine plusieurs mots d'avance pour écrire plus vite. Le fichier de Qwen 4 utilisé ici la permet, pas celui de Qwen 3.6. Gain pour Qwen 4 non démontré : 36,2 tokens/s en devinant 1 token et 33,7 en devinant 2 (un seul passage chacun), contre 32,7 à 35,2 sans l'option (trois passages).
- **Lecture par petits lots :** les textes étaient lus par lots de 512 tokens, la valeur par défaut. Avec des lots de 1 024, la lecture va environ 1,6 fois plus vite : de 596-617 à 981-989 tokens/s pour Qwen 4 (33 couches), et de 690 à 1 099-1 103 pour Qwen 3.6 (26 couches, fenêtre de 26 000). La vitesse d'écriture ne change presque pas.
- **Protection de chargement de LM Studio (version 0.4.30+2) :** en mode « high », elle refuse Qwen 4, car elle estime qu'il faut 29,6 Gio avec une fenêtre de 65 536. Pourtant, avec une limite plus haute, le modèle s'est chargé en 18 secondes : 6,2 Gio occupés sur la carte graphique et 1,4 Go de RAM encore libre (mesuré le 22/12/2026). Cause probable, non prouvée : elle compte la grande table du modèle, que le réglage `lazyMode` laisse sur le SSD.

## Fenêtre maximale de Qwen 4 sur ce PC

Mesures faites le 25/12/2026 au soir, après les tests, dans l'application LM Studio avec le moteur **2.90.0**. Les tests ont été faits avec le moteur 2.89.0 : ces vitesses ne sont donc pas comparables à celles des autres parties.

Le modèle était chargé avec sa partie qui lit les images. Après chaque chargement, la même demande courte est posée deux fois (150 tokens écrits au plus). Il y a **un seul essai par réglage, sauf mention contraire** : ce sont des ordres de grandeur.

| Fenêtre | Couches en RAM | Lots de lecture | Tokens/s, 1re puis 2e réponse | Libre sur la carte graphique |
|---|---|---|---|---|
| 65 536 | 34 | 1 024 | 27,9 puis 31,7 | 797 Mio |
| 98 304 | 34 | 1 024 | 33,1 puis 35,6 | 276 Mio |
| 131 072 | 34 | 1 024 | 15,9 puis 17,2 | 151 Mio |
| 131 072 (2 essais) | 36 | 1 024 | 15,9 puis 28,7 ; 31,6 puis 34,1 | 462 et 485 Mio |
| 163 840 | 34 | 1 024 | 16,0 puis 17,5 | 192 Mio |
| 172 032, 180 224, 196 608, 229 376 et 262 144 | 34 | 1 024 | ne se charge pas | |
| 200 000 | 37 | 1 024 | 14,9 puis 16,9 | 92 Mio |
| 200 000 | 38 | 1 024 | 27,6 puis 32,8 | 115 Mio |
| 262 144 | 36 | 1 024 | 15,0 puis 16,5 | 82 Mio |
| 262 144 (3 essais) | 38 | 1 024 | 27,0 puis 33,6 ; 26,8 puis 33,0 ; 12,3 puis 21,2 | 132, 156 et 110 Mio |
| 262 144 | 40 | 1 024 | 14,6 puis 15,7 | 124 Mio |
| 262 144 | toutes | 1 024 | 14,6 puis 16,3 | 128 Mio |
| 262 144 | 37 | 512 | 13,5 puis 16,1 | 100 Mio |
| 262 144 (2 essais) | 38 | 512 | 14,9 puis 17,0 ; 14,0 puis 16,3 | 158 et 112 Mio |
| 262 144 | 40 | 512 | 25,8 puis 31,9 | 150 Mio |
| 262 144 | toutes | 512 | 25,3 puis 26,9 | 150 Mio |

**Avec un vrai long texte** (fenêtre de 262 144, 234 959 tokens lus, 3 codes cachés à retrouver, un essai par réglage) :

| Couches en RAM | Lots de lecture | Codes retrouvés | Attente avant la réponse | Tokens/s |
|---|---|---|---|---|
| 38 | 1 024 | 3/3 | 5 min 47 | 26,1 |
| 40 | 512 | 3/3 | 8 min 44 | 25,0 |

- **Qwen 4 peut utiliser 262 144 tokens sur ce PC**, avec 38 couches en RAM et des lots de 1 024. Avec 34 couches, il ralentit dès 131 072 et ne se charge plus à partir de 172 032.
- **C'est à la limite du matériel :** il reste entre 64 et 158 Mio sur la carte graphique dans les essais à 262 144 avec 38 couches, et environ 60 Mio de RAM une fois le long texte lu.
- **La vitesse varie beaucoup, même avec un réglage identique.** La cause n'est pas prouvée. Mettre plus de couches en RAM n'aide pas toujours.
- **La première réponse après un chargement est plus lente que la deuxième**, dans tous ces essais.

## Incidents et changements pendant les tests

- **Nuit du 22 au 23/12/2026 :** le correcteur ne reconnaissait pas « RÉPONSE » avec un accent. Il a été corrigé pendant la première série. Les scores ci-dessus sont recalculés avec le correcteur final, sauf pour le code Python, dont la notation n'utilise pas cette ligne.
- **23/12/2026, 07:44 :** lanceur coupé, puis relancé là où il s'était arrêté. Aucune réponse enregistrée n'a été perdue.
- **24/12/2026, 00:26 :** le moteur a planté pendant une conversation (Qwen 3.6, 150 000 tokens, message 13). Le script a compté à tort trois erreurs du modèle. Elles ont été retirées, puis les trois questions ont été reposées. `long.py` a été corrigé : après une panne, il recharge le modèle et repose la question. Les questions, les réglages et la notation n'ont pas changé.
- **24/12/2026, 13:08 :** LM Studio a renvoyé l'erreur « terminated » pendant une conversation (Qwen 4, `milieu`, entre les messages 16 et 17). La cause n'est pas connue. Le script a rechargé le modèle et reposé la question : aucune réponse n'a été perdue.
- **Chargements refusés :** avec une fenêtre de 200 000 ou 262 144 tokens, Qwen 4 n'a jamais pu se charger avec 30 ou 32 couches d'experts demandées en RAM. Le script a continué avec 38 à 40 couches demandées.
- **Version publiée :** dans `long.py` et `resultats/long.jsonl`, une étiquette d'erreur a été renommée en « réponse fausse », car l'ancienne était trompeuse. C'est la seule différence avec le script utilisé et les réponses enregistrées.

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

3. Préparer les longues conversations. Dans les réglages de LM Studio, la protection de chargement (« model loading guardrails ») était désactivée pour ces tests, car elle refuse Qwen 4 sur ce PC (voir « Vitesse et mémoire »). L'ordinateur peut alors manquer de mémoire : pensez à la réactiver après.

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
| `scores_long.py` | Scores des longues conversations, note d'origine et note corrigée |
| `incertitude.py` | Écart entre les deux modèles : vraie différence ou hasard ? |
| `resultats/ultra.jsonl`, `resultats/opus.jsonl` | Réponses brutes aux questions difficiles |
| `resultats/ultra_long.jsonl` | Réponses brutes de la deuxième chance |
| `resultats/long.jsonl` | Réponses brutes des longues conversations, avec la réflexion des modèles |
| `resultats/long_resumes.jsonl` | Résumés écrits par les modèles dans l'essai `resume` |
| `resultats/sonde.jsonl` | Tailles de fenêtre qui se chargent, avec la mémoire et la vitesse |
| `resultats/contexte_max.jsonl` | Fenêtre maximale de Qwen 4, moteur 2.90.0 : les 26 essais bruts (`libre` : mémoire libre en Mio, carte graphique puis RAM) |
| `plab/`, `opus_vide/` | Dossiers de travail vides, nécessaires aux scripts |

## Auteur et licence

- Auteur : Schmeko
- Licence de ce projet : MIT, voir `LICENSE`
- Modèles : les deux fichiers indiquent la licence Apache 2.0
