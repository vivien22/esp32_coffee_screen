# Plan de test au multimètre : cartes porteuse et d'interconnexion

> Traduction de `test_plan.md` (commit 467200e du 2026-12-23) : en cas de différence, le fichier anglais fait foi.

Procédure d'établi, des cartes nues au premier démarrage dans la machine. Faites les étapes dans l'ordre, cochez la case, notez la valeur sur la ligne. **Chaque phase se termine par un point de contrôle : ne continuez pas tant qu'il n'est pas validé.** Rien de tout cela n'a encore été essayé sur les vraies cartes.

**Les cartes sont là avant les composants ?** Commencez par le [plan de test des cartes nues](bare_board_test_plan.fr.md) : il teste chaque net avec des images des pastilles, et remplace la phase 1 ci-dessous (sauf 1.3 pour les modules que vous n'aviez pas, et 1.21). Revenez ensuite à la phase 0.

**Sources** (noms courts utilisés plus bas) : *spec* = `carrier_spec.md` ; *dec* = `decisions.md` ; *net* = les tables de nets de `kicad/carrier/build_carrier.py` et `kicad/interconnect/build_interconnect.py`, relues pastille par pastille dans les deux fichiers `.kicad_pcb` ; *LD* = `datasheets/power/LD1117-DocID2572-Rev31.pdf` ; *AW* = fiche technique de l'AW9523B ; *IRM* = fiche technique de l'IRM-30 ; *Ada* = guide Adafruit du MAX31865 ; *calc* = calculé ici à partir des valeurs des résistances ; *estimation* = comportement habituel d'un tel composant, sans source dans le dépôt.

**Notation**
- `J4.17` = broche 17 de J4. La broche 1 est la pastille carrée.
- `(x, y)` = position en mm sur la carte. Carte porteuse : depuis le coin arrière gauche du corps principal, y vers l'avant, comme sur `images/board_placement.png`. Carte d'interconnexion : depuis le coin supérieur gauche, y vers le bas, comme sur `images/interconnect_placement.png`.
- **VR** = le rail +5 V que vous mesurez réellement (TB1.1 à TB1.2). Les tensions ci-dessous sont données pour VR = 5.00 V ; le facteur est indiqué là où il compte.
- OL = circuit ouvert. « 0 Ω » = moins de 1 Ω après avoir soustrait la résistance des cordons (mettez d'abord les pointes de touche en contact).
- Modes : **Ω**, **BEEP** (continuité), **DIODE** (test diode), **V DC**, **mA DC**.
- Tolérance par défaut : ±3 % sur une résistance ou la tension d'un pont diviseur (résistances 1 % plus le multimètre).

## Divergences constatées

| # | Où | Désaccord | Retenu dans ce plan |
|---|---|---|---|
| D1 | R9 | *Net*, nomenclature KiCad et liste de commande : 4.7 kΩ. *Spec* et *dec* (2026-12-21) : **1 kΩ** | 1 kΩ. Étapes 2.2, 3.12, 4.5 |
| D2 | Brochage du PN2222A | La fiche CDIL indique 1 C, 2 B, 3 E dans sa liste et E B C sur son dessin (*dec*, liste de commande). Les pastilles sont 1 C, 2 B, 3 E | **E-B-C, mesuré le 2026-12-31** (M0.7 du plan de montage) : tournez le composant de 180° |
| D3 | Entrées de l'AW9523 | Schéma Adafruit : « IO: 5V Safe ». *AW*, valeur maximale absolue : −0.3 V à VCC, donc **3.3 V ici** | La fiche technique. Jamais 5 V sur une broche de U4 |
| D4 | Ordre des broches du MAX31865 | Texte du guide Adafruit : Vin, 3Vo, GND. Sa photo, le *net* et la *spec* : **VIN, GND, 3V3** | La photo. Vérifié sur le module en 2.8 |
| D5 | Résistance de référence du MAX31865 | *Ada* : 430 Ω. Programme de test (`test/src/board_config.h`) et `coffee_screen` : 428 Ω | Les deux températures attendues sont données en 5.15 |
| D6 | Fiche technique du LD1117 | La *spec* cite la Rev 38, le fichier du dépôt est la Rev 31. Brochage, languette, minimum de 10 µF et tension de déchet à 100 mA concordent | Rev 31 |
| D7 | Ligne d'état en tête de la *spec* | Elle dit que la carte d'interconnexion et `pcbway/` sont encore à la version du 2026-12-15. *Dec*, `CLAUDE.md` et `commande.md` disent reconstruits le 2026-12-17 | 2026-12-17 (noms et nets concordent avec les fichiers KiCad) |
| D8 | J13 / J14 avant la configuration des entrées | *Spec* : « at most 0.33 mA » dans une sortie de U4 à 0. Un capteur push-pull 5 V donne 5 V / 10 kΩ = 0.5 mA (*calc*) | Sans danger dans les deux cas |

Les numéros de broches des tables de *net*, des cartes KiCad et de la *spec* concordent partout où ils ont été comparés (nappe, U1, U3, U4, U5, J1 à J15, TB1 à TB10, JP1, transistors, composants polarisés).

---

## Phase 0 : règles et matériel

**Secteur**
- Les phases 1 à 5 se font sur une table, cartes **hors de la machine**, avec **aucun 230 V nulle part** : aucune sortie de SSR, aucune borne du variateur et aucun IRM-30 connecté.
- La phase 6 est la seule à proximité du secteur. Avant de toucher à quoi que ce soit : **débranchez la fiche de la machine de la prise murale**. L'interrupteur ON/OFF ne suffit pas, l'électronique reste alimentée (*spec*).
- Ne posez jamais une pointe de touche du côté 230 V tant que la machine est branchée. Si vous n'êtes pas à l'aise avec les travaux sur secteur, faites réaliser ou vérifier la phase 6 par une personne qualifiée.

**Deux alimentations : la règle exacte** (*spec*, « Circuits », D1, et schéma du XIAO)
- La broche 5V du XIAO **est** le VBUS de l'USB, sans rien entre les deux. D1 (1N5819) laisse passer le courant du rail +5 V vers le XIAO, pas en retour.
- **USB branché avec l'alimentation 5 V en marche :** autorisé une fois D1 montée et testée (3.10, 4.8).
- **USB seul :** seul le XIAO fonctionne ; le rail, 3V3P et tous les modules doivent rester éteints.
- **Ne reliez jamais vous-même du 5 V à la pastille 14 de U1 ou à D1.1.** Avant que D1 soit testée, n'utilisez jamais les deux alimentations.

**Habitudes d'établi**
- Alimentation coupée, et TP1 sous 0.5 V, avant de souder, brancher ou débrancher quoi que ce soit (C1 + C17 = 440 µF).
- Une seule main pour la pointe de touche. Fixez la pointe noire à GND avec une pince crocodile et ne déplacez que la rouge.
- **Le glissement de pointe le plus dangereux est le +5 V sur 3V3P** : il peut détruire d'un coup l'écran (3.6 V maximum), les entrées du XIAO et celles de U4. Les deux se touchent à U3.2 / U3.3, J12.28 / J12.29, J12.1 / J12.4 et JP1. Mesurez les rails sur **TP1, TP2, TP3**, pas là.
- Ne laissez jamais le cordon rouge dans la prise mA / 10 A : dans cette prise, le multimètre est un court-circuit.
- Touchez du métal relié à la terre avant de manipuler le XIAO et les modules ; tenez les cartes par les bords.

**Matériel**
- [ ] **0.1** Multimètre avec Ω, BEEP, DIODE, V DC, mA DC ; pointes de touche fines ; pinces crocodile ; quelques fils de liaison femelles. Pile et cordons vérifiés : pointes en contact = ______ Ω.
- [ ] **0.2** Source 5 V d'établi : un chargeur USB ou une batterie externe avec un câble USB coupé, terminé par une **fiche JST XH 2 broches pour TB1**. Repérez le + et le − au multimètre, pas à la couleur des fils. Tension à vide = ______ V. *Attendu 4.75 à 5.25 V.* En dehors : ne l'utilisez pas. (Beaucoup de batteries externes s'éteignent à faible courant : prenez un chargeur dans ce cas.)
- [ ] **0.3** **Limiteur de courant :** deux résistances de rechange de 33 Ω en série (66 Ω) dans le fil +. Un court-circuit franc tire alors 5 / 66 = 76 mA, 0.19 W dans chaque résistance de 0.6 W. Mesuré = ______ Ω. *Attendu 66 Ω.*
- [ ] **0.4** Pour les essais sans les 66 Ω : un fusible 500 mA dans le fil + si vous en avez un (1 A une fois que le XIAO utilise le Wi-Fi : la *spec* compte 0.4 à 0.6 A au plus).
- [ ] **0.5** Composants de test, tous pris dans les rechanges de la commande : 470 Ω (charge factice), 10 kΩ, deux 1 kΩ, 100 Ω, 33 Ω. Une pile 1.5 V.

*Avec une alimentation de laboratoire à limitation de courant* (aucune n'est mentionnée dans les documents) : réglez 5.00 V et 100 mA à la place des 66 Ω, puis 300 mA avec les modules, 800 mA avec le XIAO. Vous gagnez une lecture du courant et un rail qui reste à 5.00 V. Elle remplace 0.2 à 0.4.

**POINT DE CONTRÔLE 0 :** la source est entre 4.75 et 5.25 V, sa polarité est connue et marquée, les 66 Ω sont en place.

---

## Phase 1 : cartes nues, avant soudure

Cinq exemplaires de chaque ont été commandés. Choisissez-en un de chaque, numérotez-le.

Les étapes 1.4 à 1.20 sont cochées d'avance : couvertes par le test électrique de PCBWay (« Panel test », 2026-12-19), pas mesurées au multimètre.

- [ ] **1.1** Regardez les deux faces : pas de rayure, pas de pont de cuivre entre pastilles rapprochées (J4 / J5, demi-trous de U1, rangées de U4 / U5), contour et trous corrects. Carte d'interconnexion : la découpe de 5.2 x 5.2 mm près de (43.8, 25.5) existe.
- [ ] **1.2** Posez le XIAO sur ses pastilles : les 23 demi-trous tombent dessus, USB-C vers le bord gauche. (C'est aussi une vérification de l'impression : *dec*, « XIAO checked ».)
- [ ] **1.3** Posez l'AW9523 et l'ADS1115 sur la carte d'interconnexion, le MAX31865 et l'adaptateur FPC sur la carte porteuse : les **noms de broches du module correspondent aux noms imprimés sur la carte**, broche par broche.

**Courts-circuits entre rails.** Mode Ω, calibre le plus élevé. *Attendu : OL pour chaque paire* (une carte nue n'a aucun composant). La moindre lecture, même 1 MΩ : nettoyez, mesurez de nouveau, sinon prenez une autre carte.

| ☐ | Étape | Carte | Pointes | Paire | Valeur |
|---|---|---|---|---|---|
| [x] | 1.4 | porteuse | TP1 – TP3 | +5V / GND | |
| [x] | 1.5 | porteuse | TP2 – TP3 | 3V3P / GND | |
| [x] | 1.6 | porteuse | TP1 – TP2 | +5V / 3V3P | |
| [x] | 1.7 | porteuse | U1.12 (9.3, 16.0) – TP3, puis – TP1, – TP2, – U1.14 | 3V3 du XIAO / tous | |
| [x] | 1.8 | porteuse | U1.14 (4.2, 16.0) – TP3, puis – TP1, – TP2 | 5V du XIAO / tous | |
| [x] | 1.9 | interconnexion | TB1.1 – TB1.2 | +5V / GND | |
| [x] | 1.10 | interconnexion | J9.1 – TB1.2 | 3V3P / GND | |
| [x] | 1.11 | interconnexion | TB1.1 – J9.1 | +5V / 3V3P | |

**Continuité des nets les plus importants.** Mode BEEP. *Attendu : 0 Ω à l'intérieur de chaque ligne* (*net*).

| ☐ | Étape | Carte | Ces points sont tous reliés |
|---|---|---|---|
| [x] | 1.12 | porteuse | **+5V :** TP1, J4.1, J4.2, J4.3, **U3.3** (47.2, 22.1), C1.1, C2.1, C5.2, D1.2 (2.1, 5.8), R6.1, R9.1 |
| [x] | 1.13 | porteuse | **3V3P :** TP2, J4.17, **U3.2** (47.2, 19.6), C6.1, J1.7, J2.1, J3.3, R15.1, R16.1, R19.1 |
| [x] | 1.14 | porteuse | **GND :** TP3, J4.4, .5, .9, .11, .13, .19, **U3.1** (47.2, 17.1), C1.2, C6.2, J1.8, **J2.2**, J3.4, U1.13 |
| [x] | 1.15 | porteuse | **Alimentation du XIAO :** D1.1 (2.1, 13.4) – U1.14. Et C7.1, C8.1 – U1.12 |
| [x] | 1.16 | interconnexion | **+5V :** TB1.1, J5.1, .2, .3, C17.1, J6.1, J7.1, J8.1, J13.1, J14.1, TB2.1, TB3.1, TB4.1, TB9.1, TB10.1, J12.1, J12.29, JP1.1 |
| [x] | 1.17 | interconnexion | **3V3P :** J9.1, J5.17, J10.1, C13.1, U4.1, U5.1, J15.1, J12.4, J12.7, J12.28, JP1.3 |
| [x] | 1.18 | interconnexion | **GND :** TB1.2, J5.4, .5, .9, .11, .13, .19, U4.2, U5.2, U5.5, J9.2, J10.4, J11.4, Q1.3 à Q5.3 |
| [x] | 1.19 | interconnexion | **Transistors :** pastilles C (carrées) : Q1.1 – TB2.2, Q2.1 – TB3.2, Q3.1 – TB4.2, Q4.1 – TB9.2, Q5.1 – TB10.2. Pastilles B (milieu) : Q1.2 – J5.6, Q2.2 – J5.7, Q3.2 – J5.8 |
| [x] | 1.20 | interconnexion | **JP1 :** JP1.2 – J11.1. Et **OL** entre JP1.1, .2 et .3 (rien n'est encore ponté) |

- [ ] **1.21** Orientation de la nappe. J4 sur la porteuse : broche 1 (carrée) en (17.6, 6.8), rangée avant, du côté du XIAO ; la rangée impaire et l'encoche du détrompeur sont vers l'avant. J5 sur l'interconnexion : broche 1 en (11.7, 8.2), en haut à gauche ; rangée impaire et encoche du détrompeur à gauche. Présentez chaque embase à boîtier sur ses pastilles : son encoche et son triangle doivent correspondre avant de la souder.

**POINT DE CONTRÔLE 1 :** aucune lecture entre deux rails, chaque ligne continue.

---

## Phase 2 : composants en vrac, avant soudure

- [ ] **2.1 Résistances des ponts diviseurs de l'ADC.** Lisez R33, R34, R35, R36 avec le même multimètre, le même calibre 20 k, au cours de la même séance, sans toucher les deux pattes (*dec*). Étiquetez chacune. Lisez aussi R66 / R67.

| Composant | Nominal | Attendu (1 %) | Mesuré |
|---|---|---|---|
| R33 | 10 kΩ | 9.90 à 10.10 | 9.98 kΩ (2026-12-31) |
| R34 | 12 kΩ | 11.88 à 12.12 | 12.00 kΩ (2026-12-31) |
| R35 | 10 kΩ | 9.90 à 10.10 | 9.97 kΩ (2026-12-31) |
| R36 | 12 kΩ | 11.88 à 12.12 | 12.00 kΩ (2026-12-31) |
| R66 / R67 | 10 / 12 kΩ | comme ci-dessus | / |

  Saisissez R33 à R36 dans `test/src/board_config.h` avant de compiler le programme.
- [ ] **2.2** Triez toutes les résistances en les mesurant, pas d'après leurs anneaux : 33, 100, 470 Ω, 1, 4.7, 10, 12, 18 kΩ, chacune à 1 % près (plus le multimètre). Mettez une **1 kΩ** dans le sachet marqué **R9**, et mettez **R64 de côté : elle n'est pas montée**.
- [ ] **2.3 Diodes.** DIODE, rouge sur l'extrémité sans bague, noir sur la bague. 1N5819 : ______ V, *estimation 0.15 à 0.35*. 1N4148 : ______ V, *estimation 0.5 à 0.7*. En inverse : OL pour les deux.
- [ ] **2.4 Brochage du PN2222A**, sur un composant, puis vérifiez que tous ont le même marquage et la même forme. Face plate vers vous, pattes en bas : pattes a (gauche), b (milieu), c (droite).
  1. DIODE, rouge sur b, noir sur a, puis sur c : *les deux 0.55 à 0.75 V (estimation)* : b est la base, NPN. Sinon stop : ce n'est pas le composant attendu.
  2. Lequel est le collecteur ? Source 5 V avec ses 66 Ω. **470 Ω** du + à la patte a, patte c au −, **10 kΩ** du + à b. Lisez V DC aux bornes de la 470 Ω : ______ V. Échangez a et c : ______ V.
  3. Le montage qui donne la tension la **plus élevée** (*estimation plus de 4 V*, contre moins de 3 V dans l'autre sens) a le collecteur sur la 470 Ω. Si les deux valeurs sont proches, recommencez avec un autre composant ; ne devinez pas.
  4. Notez-le : a = ____, b = B, c = ____. Sur la carte, C va dans la pastille **carrée**, à l'arrière / en haut (les lettres C, B, E sont imprimées). Un composant E-B-C est simplement tourné de 180° (*dec*). **Résultat du 2026-12-31 (M0.7 du plan de montage) : a = E, b = B, c = C, donc tournez-le : face plate vers la droite, à l'inverse du dessin imprimé.**
- [ ] **2.5 LD1117V33.** Face imprimée vers vous, pattes en bas : 1 GND, 2 VOUT, 3 VIN de gauche à droite ; languette = VOUT (*LD*, figure 2). BEEP languette – patte du milieu = 0 Ω. La languette est une surface **sous 3.3 V**.
- [ ] **2.6 Condensateurs.** Électrochimiques C1, C17 : bande = −, patte longue = +. Tantales C6, C7, C13 : trouvez la marque **+** sur le corps (polarité non indiquée par le vendeur : non vérifiée). Pas de marque + visible : ne le montez pas. Mode Ω sur chacun : la valeur monte vers OL, ne reste jamais près de 0.
- [ ] **2.7 ADS1115 Joy-it.** Ordre imprimé VDD, GND, SCL, SDA, ADDR, ALRT, A0 à A3 (manuel). Ω : VDD – GND = ______ (*pas un court-circuit ; valeur non vérifiée*). **ADDR – VDD ne doit pas faire 0 Ω** : la carte relie ADDR à GND, une liaison à cet endroit mettrait donc 3V3P en court-circuit. SDA – VDD = ______, SCL – VDD = ______ (*10 kΩ supposés dans dec, non vérifiés* ; nécessaire en 4.17).
- [ ] **2.8 MAX31865.** Ordre imprimé VIN, GND, 3V3, CLK, SDO, SDI, CS, RDY. Si les broches 2 et 3 sont dans l'autre sens, stop : ne le branchez pas. VIN – GND pas en court-circuit. Les deux cavaliers « 2 Wire » sont fermés : F+ – RTD+ = 0 Ω et F− – RTD− = 0 Ω. Vérifiez-le **avant** de retirer les borniers (*spec*). Marquage de Rref 4300 (= 430 Ω).
- [ ] **2.9 AW9523 Adafruit.** VIN – GND pas en court-circuit. SCL – VIN, SDA – VIN et RST – VIN = 10 kΩ chacun ; INT – VIN pas 10 kΩ (pas de résistance de tirage) ; cavaliers A0 et A1 ouverts (adresse 0x58). **Soudez les broches dans la rangée extérieure P0_1 ... P1_7 et dans la rangée VIN ... P0_0.** La rangée située juste à l'intérieur de P0_1 ... P1_7 est entièrement VCC (JP2 sur la carte Adafruit) : des broches à cet endroit n'entrent pas dans les supports et relieraient VCC à tout. Vérifiez : P0_1 – VIN ne fait pas 0 Ω.
- [ ] **2.10 Chaîne de l'écran**, adaptateur + nappe + écran, branchés à rien. La correspondance broche n du FPC = broche n du connecteur est une **hypothèse** de la *spec*. BEEP de chaque broche du connecteur de l'adaptateur vers le contact nommé du connecteur FPC de l'écran : 1 BLK, 2 CS, 3 DC, 4 RES, 5 SDA, 6 SCL, **7 VCC, 8 GND**. *Attendu 0 Ω chacun.* Si l'ordre est inversé (1 sur GND), **ne le branchez pas sur J1**. Broche 7 – broche 8 du connecteur : pas de court-circuit.
- [ ] **2.11 Encodeur.** GA – VCC = ______, GB – VCC = ______, *6.6 kΩ avec les contacts ouverts* (*spec*, mesuré). Tournez doucement si un contact est fermé. Ordre GA, GB, VCC, GND. Bouton enfoncé : GA – GND = ______ (*non vérifié* ; notez-le).
- [ ] **2.12 HC-SR04P.** « HC-SR04P » imprimé dessus, aucune résistance de mode montée, ordre VCC, Trig, Echo, GND. S'il est marqué HC-SR04 seulement, stop : il lui faut 5 V, JP1 1-2 et R64.
- [ ] **2.13 Nappe**, les deux fiches serties. BEEP broche n – broche n pour les 20 fils. Puis OL entre chaque paire de voisines à une extrémité, et en particulier **3 – 4** et **17 – 18, 17 – 19**. Une fiche sertie à l'envers relie le +5 V à GND.
- [ ] **2.14 XIAO seul, sur USB**, sans rien de soudé dessus, antenne branchée. Flashez le programme de test (`test/README.md`). V DC, pointe noire sur le blindage métallique de l'USB-C :
  - demi-trou 5V : ______ V, *4.75 à 5.25 V*.
  - demi-trou 3V3 : ______ V, *3.2 à 3.4 V (estimation ; la fiche du régulateur n'est pas dans le dépôt)*.
  - D5, D8, D9 (GPIO 6, 7, 8, les commandes des SSR) : ______ V, *moins de 0.1 V*.

  5V, GND et 3V3 sont voisins : utilisez une pointe fine. La page s'ouvre ; « Rails & ADC » indique 3V3P absent, « I2C scan » ne trouve rien, les sorties sont refusées.

**POINT DE CONTRÔLE 2 :** résistances notées, brochage des transistors connu, U3 identifié, nappe parfaite, XIAO flashé et sa page vue. **Le XIAO ne peut plus être retiré une fois soudé : ne soudez pas un XIAO qui a échoué à l'étape 2.14.**

---

## Phase 3 : assemblage, avec des tests entre les deux

Soudez dans l'ordre indiqué. Après chaque bloc : examinez les soudures à la loupe, brossez les résidus, mesurez **hors tension** sauf si V DC est écrit.

### 3A. Carte d'interconnexion

- [ ] **3.1 Entrée d'alimentation :** TB1, C17 (+ à gauche, pastille carrée), C18, J5. Ω, rouge sur TB1.1, noir sur TB1.2 : la valeur monte jusqu'à OL (C17 se charge). *Reste sous 1 kΩ : court-circuit, stop.*
- [ ] **3.2** 5 V à travers les 66 Ω sur TB1. V DC, TB1.1 – TB1.2 : ______ V, *à moins de 0.05 V de la source*. J5.1, .2, .3 – J5.4 : pareil. J9.1 – TB1.2 : *0 V*. Coupez l'alimentation.
- [ ] **3.3 Résistances** R22 à R63 et R65 à R67, **pas R64** ; condensateurs C9 à C16 (C13 : + à gauche, pastille carrée) ; JP1 : **pontez uniquement les pastilles 2-3** (milieu et droite, « 3V3 »).
- [ ] **3.4 JP1.** BEEP : J11.1 – J9.1 = 0 Ω. J11.1 – TB1.1 = **pas 0**. J9.1 – TB1.1 = **pas 0** (les trois pastilles pontées mettraient du 5 V sur 3V3P). R64 vide.
- [ ] **3.5** Ω, aucun transistor, aucun module, nappe débranchée :

| ☐ | Pointes | Attendu | D'après | Valeur |
|---|---|---|---|---|
| [ ] | TB1.1 – TB1.2 | **9.4 kΩ** (attendez C17) | 22 k // 32.7 k // 32.7 k | |
| [ ] | J9.1 – TB1.2 (3V3P – GND) | monte jusqu'à OL | condensateurs seuls | |
| [ ] | J5.6, J5.7, J5.8 – GND | 10 kΩ chacune | R22, R23, R24 | / / |
| [ ] | J6.2 – GND | 22.0 kΩ | R33 + R34 | |
| [ ] | J12.2 – GND | 22.0 kΩ | R66 + R67 | |
| [ ] | TB6.1, TB7.1, TB8.1, TB5.1 – J9.1 | 11.0 kΩ chacune | 1 k + 10 k | / / / |
| [ ] | J15.2 – J9.1 | 11.0 kΩ | R43 + R44 | |
| [ ] | J12.8, .11, .14, .17, .20, .23, .26 – J9.1 | 11.0 kΩ chacune | R49 à R62 | |
| [ ] | J12.5 – U5.9 | 1.0 kΩ | R65 | |
| [ ] | J11.3 – J5.16 | 10 kΩ | R63 | |
| [ ] | J5.16 – GND | OL | R64 non montée | |
| [ ] | U4.8 – Q4.2, U4.9 – Q5.2 | 470 Ω | R45, R47 | / |

- [ ] **3.6 Transistors et diodes :** Q1 à Q5 avec C dans la pastille carrée (2.4) ; D2, D3 avec la **bague en haut** (pastille 1, +5V). Puis les connecteurs, les supports (utilisez le module comme gabarit) et J12. Ne branchez aucun module.
- [ ] **3.7** DIODE, noir sur GND : rouge sur J5.6, J5.7, J5.8 : *0.55 à 0.75 V (estimation)* ______ / ______ / ______. Rouge sur TB9.2, noir sur TB9.1 : *0.5 à 0.7 V (estimation)* (D2) ______ ; de même sur TB10 (D3) ______ ; environ 0.0 = diode en court-circuit ; aucune lecture sous 1 V = diode à l'envers ou coupée. Refaites les deux premières lignes de 3.5.
- [ ] **3.8 Chaque étage à transistor, sous tension.** 5 V à travers les 66 Ω sur TB1. Charge factice de **470 Ω** aux bornes du connecteur de sortie (5 / 470 = 10.6 mA, comme une entrée de SSR : 10 à 15 mA dans la *spec*). Commande : touchez le point indiqué avec l'extrémité libre d'une **10 kΩ** reliée à TB1.1. V DC **aux bornes de la 470 Ω**.

| ☐ | Sortie (charge) | Toucher | Sans toucher : 0 V | En touchant : plus de 3.8 V |
|---|---|---|---|---|
| [ ] | TB2 pompe | J5.6 | | |
| [ ] | TB3 chaudière | J5.7 | | |
| [ ] | TB4 vanne | J5.8 | | |
| [ ] | TB9 | Q4.2 (57.5, 56.3) | | |
| [ ] | TB10 | Q5.2 (74.5, 56.3) | | |

  (Les 66 Ω prennent environ 0.7 V : un étage correct donne environ 4.2 V.) Tension sans toucher : court-circuit ou mauvais composant. En touchant mais nettement plus basse : transistor monté à l'envers. **Ne touchez jamais J5.6 à .8 avec un fil +5 V nu : cela grille la base.**
- [ ] **3.9** 5 V sans les 66 Ω (fusible si vous en avez un), sans charge. VR = ______ V. V DC, noir sur TB1.2 :

| ☐ | Point | Attendu | Valeur |
|---|---|---|---|
| [ ] | J9.1, J5.17 (3V3P) | moins de 0.1 V : il vient de la carte porteuse | |
| [ ] | U5.8 (38.8, 36.0) | 2.73 V = VR x 12 / 22 | |
| [ ] | U5.7, U5.10 (A0, A3) | 0 V | / |
| [ ] | J13.2, J14.2 | 4.28 V = VR x 28 / 32.7 | / |
| [ ] | U4.15, U4.16 (P0_4, P0_5) | **2.75 V** = VR x 18 / 32.7. Plus de 3.3 V : stop, R39 / R42 | / |

### 3B. Carte porteuse, sans le XIAO

- [ ] **3.10 Chemin d'alimentation :** J4, C1 (+ à gauche, pastille carrée), C2, **U3** (languette vers le bord droit), C5, C6 (+ = pastille carrée, vers l'**avant**), D1 (**bague vers l'avant**, à côté du XIAO). Puis :
  - Ω TP1 – TP3 et TP2 – TP3, rouge sur TP1 / TP2 : *pas de court-circuit ; la valeur à travers U3 n'est pas vérifiée* ______ / ______. TP1 – TP2 pas 0 Ω : ______.
  - DIODE rouge TP1, noir U1.14 : *0.15 à 0.35 V (estimation)* ______. En inverse : ne doit pas conduire.
  - C6.1 – TP2 = 0 Ω et C6.2 – TP3 = 0 Ω, la marque + du composant sur C6.1.
- [ ] **3.11** 5 V à travers les 66 Ω : + sur **TP1**, − sur **TP3** (boucles de fil). V DC, noir sur TP3 :

| ☐ | Point | Attendu | Valeur |
|---|---|---|---|
| [ ] | TP1 | la source moins 0.3 à 0.7 V (U3 consomme 5 à 10 mA, *LD* table 7) | |
| [ ] | TP2 | 3.1 à 3.37 V (son entrée est ici sous les 4.75 V de la fiche technique) | |

  TP1 plus de 1 V sous la source, TP2 au-dessus de 3.4 V ou U3 tiède : coupez immédiatement l'alimentation. Pattes inversées ou C6 à l'envers.
  Puis sans les 66 Ω : TP1 = ______ V ; TP2 = ______ V, ***3.235 à 3.365 V*** (*LD* table 7). U1.14 = ______ V, *un peu sous TP1 (pas de charge ; 4.6 à 4.7 V une fois que le XIAO consomme, spec)*. U1.12 = 0 V.
- [ ] **3.12 Le reste, sauf le XIAO :** résistances R1 à R21 (**R9 = 1 kΩ**), C3, C4, C7 (+ à gauche, pastille carrée), C8, supports J1, J2, connecteur J3. Présentez d'abord le XIAO : si C7 / C8 empêchent le fer d'atteindre sa rangée arrière, montez-les après lui. Ω, hors tension, nappe débranchée :

| ☐ | Pointes | Attendu | D'après | Valeur |
|---|---|---|---|---|
| [ ] | TP1 – J4.20 | **1.0 kΩ** (4.0 à 4.7 kΩ = R9 est une 4.7 k : remplacez-la) | R9 // le reste | |
| [ ] | TP1 – J4.18 | 4.0 à 4.7 kΩ | R6 // le reste | |
| [ ] | J4.18 – U1.8, J4.20 – U1.16 | 6.5 à 8.5 kΩ | R7, R10 // le reste | / |
| [ ] | J4.6 – U1.6, J4.7 – U1.9, J4.8 – U1.10 | 1.0 kΩ | R1, R2, R3 | / / |
| [ ] | J4.15 – U1.1, J4.16 – U1.2 | 1.0 kΩ | R13, R14 | / |
| [ ] | J4.10 – U1.17, J4.12 – U1.18 | 100 Ω | R20, R21 | / |
| [ ] | TP2 – U1.17, TP2 – U1.18 | 4.7 kΩ | R15, R16 | / |
| [ ] | TP2 – U1.3 | 10 kΩ | R19 | |
| [ ] | J3.1 – U1.4, J3.2 – U1.5 | 1.0 kΩ | R4, R5 | / |
| [ ] | J1.4 – U1.7 | 1.0 kΩ | R12 | |
| [ ] | J1.5 – U1.21, J1.6 – U1.22 | 33 Ω | R18, R17 | / |
| [ ] | J1.1 – U1.20, J1.2 – U1.19, J1.3 – U1.11 | 0 Ω | direct | |
| [ ] | J2.4 – U1.22, J2.5 – U1.23, J2.6 – U1.21, J2.7 – U1.15 | 0 Ω | direct | |

**POINT DE CONTRÔLE 3 :** les cinq étages commutent, aucune tension au-dessus de 3.3 V sur U4.15 / U4.16, TP2 entre 3.235 et 3.365 V, R9 = 1 kΩ. Le XIAO et les modules sont encore dans leurs sachets.

---

## Phase 4 : mise sous tension, séparément puis réunies

### 4A. Les deux cartes réunies, sans XIAO, sans module

- [ ] **4.1** Nappe branchée, hors tension. Ω TB1.1 – TB1.2 : ______ *(pas un court-circuit ; U3 est en parallèle avec 5.8 kΩ de résistances)*. BEEP TB1.1 – TP1, TB1.2 – TP3, J9.1 – TP2 = 0 Ω. TB1.1 – J9.1 pas 0 Ω.
- [ ] **4.2** 5 V à travers les 66 Ω sur **TB1** (plus jamais sur TP1). TP1 : ______ V, *la source moins 0.3 à 0.8 V*. TP2 : ______ V, *3.1 à 3.37 V*. Plus bas : coupez l'alimentation, débranchez la nappe, revenez à 3.9 / 3.11.
- [ ] **4.3** Sans les 66 Ω. VR sur TB1 = ______ V ; TP1 = ______ V, *à moins de 0.02 V de VR* ; TP2 = ______ V, *3.235 à 3.365* ; J9.1 = ______ V, *à moins de 0.01 V de TP2*.
- [ ] **4.4** Courant total, mA DC en série dans le fil + : ______ mA. *Attendu 6 à 11 mA* (U3 5 à 10, résistances de tirage 0.9). Plus de 30 mA : stop. Remettez le cordon dans la prise V.
- [ ] **4.5 Les 23 pastilles du XIAO : le tableau le plus important de ce plan.** V DC, noir sur TP3. **Aucune pastille sauf la 14 ne doit dépasser 3.4 V** (un GPIO supporte 3.6 V au plus, *spec*). « Flottante » = rien ne la pilote : quelques centaines de mV ou moins, qui dérivent.

| ☐ | Pastilles | Attendu | Valeur |
|---|---|---|---|
| [ ] | 14 (5V) | un peu sous TP1 | |
| [ ] | 12 (3V3) | 0 V | |
| [ ] | 13 (GND) | 0 V | |
| [ ] | 17, 18 (SDA, SCL) | 3.3 V | / |
| [ ] | 3 (INT) | 3.3 V | |
| [ ] | 8 (flow In, GPIO 44) | 2.75 V = VR x 18 / 32.7 | |
| [ ] | 16 (flow Out, GPIO 39) | **3.10 V** = VR x 18 / 29 (2.75 V = R9 est une 4.7 k) | |
| [ ] | 6, 9, 10 (pompe, chaudière, vanne) | 0 V | / / |
| [ ] | 1, 2, 4, 5, 7, 11, 15, 19, 20, 21, 22, 23 | flottante | |

- [ ] **4.6 Commandes des SSR à travers R1 à R3 et la nappe.** 470 Ω aux bornes de la sortie. Touchez la pastille avec un fil partant de **TP2 (3V3P, pas TP1)**. V DC aux bornes de la 470 Ω : *0 V, puis plus de VR − 0.3 V*. Pastille 6 → TB2 : ______. Pastille 9 → TB3 : ______. Pastille 10 → TB4 : ______. Seule cette sortie doit bouger.
- [ ] **4.7 Chaque connecteur.** Sous tension, sans XIAO, sans module. V DC, noir sur TB1.2. Les résistances se mesurent hors tension, nappe branchée, vers GND.

| ☐ | Connecteur | Broche : net, volts | Hors tension, vers GND |
|---|---|---|---|
| [ ] | TB1 | 1 : +5V **VR** ; 2 : GND 0 | – |
| [ ] | TB2, TB3, TB4 | 1 : +5V **VR** ; 2 : collecteur, flottant | – |
| [ ] | TB9, TB10 | 1 : +5V **VR** ; 2 : collecteur, flottant | – |
| [ ] | TB5 à TB8 | 1 (pastille du bas) : SIG **3.3** ; 2 : GND 0 | – |
| [ ] | J6 pression | 1 : +5V **VR** ; 2 : **0** ; 3 : GND 0 | broche 2 : 22 kΩ |
| [ ] | J7 flow In | 1 : +5V **VR** ; 2 : **4.28** ; 3 : GND 0 | – |
| [ ] | J8 flow Out | 1 : +5V **VR** ; 2 : **4.83** ; 3 : GND 0 | – |
| [ ] | J9 variateur | 1 : **3.3** ; 2 : GND 0 ; 3 SDA, 4 SCL : **3.3** | – |
| [ ] | J10 I2C | 1 : **3.3** ; 2 SCL, 3 SDA : **3.3** ; 4 : GND 0 | – |
| [ ] | J11 niveau | 1 : **3.3** (**VR ici = JP1 faux, stop**) ; 2, 3 : flottantes ; 4 : GND 0 | – |
| [ ] | J12 rangée A3 | 1 : **+5V VR** ; 2 : 0 ; 3 : GND | broche 2 : 22 kΩ |
| [ ] | J12 rangée A2 | 4 : **3.3** ; 5 : flottante ; 6 : GND | broche 5 : OL |
| [ ] | J12 rangées P0_7 à P1_7 | 7, 10, 13, 16, 19, 22, 25 : **3.3** ; la broche suivante : 3.3 ; la troisième : GND | – |
| [ ] | J12 rangée PWR | 28 : **3.3** ; 29 : **+5V VR** ; 30 : GND. Voisines : une seule pointe, sans glisser | – |
| [ ] | J13, J14 | 1 : +5V **VR** ; 2 : **4.28** ; 3 : GND 0 | – |
| [ ] | J15 | 1 : **3.3** ; 2 : **3.3** ; 3 : GND 0 | – |
| [ ] | J3 encodeur | 1, 2 : flottantes ; 3 : **3.3** ; 4 : GND 0 | – |
| [ ] | J1 écran | 7 : **3.3** ; 8 : GND 0 ; 1 à 6 : flottantes | – |
| [ ] | J2 MAX31865 | 1 : **3.3** ; 2 : GND 0 ; 3 à 8 : flottantes | – |

**POINT DE CONTRÔLE 4A :** 4.5 passe sans aucune exception. Sinon le XIAO n'est pas soudé.

### 4B. Le XIAO

- [ ] **4.8** Nappe débranchée, hors tension, pas d'USB. Soudez une pastille de coin, alignez, puis les autres. Puis BEEP du **demi-trou sur le module** vers son point de test, *0 Ω* :

| Pastille → point | Pastille → point | Pastille → point | Pastille → point |
|---|---|---|---|
| 14 → D1.1 | 23 → J2.5 | 1 → R13.2 | 17 → R20.2 |
| 13 → TP3 | 10 → R3.2 | 15 → J2.7 | 4 → R4.1 |
| 12 → C8.1 | 22 → J2.4 | 2 → R14.2 | 18 → R21.2 |
| 11 → J1.3 | 9 → R2.2 | 16 → R11.1 | 5 → R5.1 |
| | 21 → J2.6 | 3 → R19.2 | 19 → J1.2 |
| | 8 → R8.1 | 6 → R1.2 | 20 → J1.1, 7 → R12.1 |

  - [ ] Voisines **non** reliées (pas de bip). Bord arrière, dans cet ordre : 14, 13, 12, 11, 23, 10, 22, 9, 21, 8. Bord avant : 1, 15, 2, 16, 3, 17, 4, 18, 5, 19, 6, 20, 7.
- [ ] **4.9 USB seul**, nappe toujours débranchée. D1.1 : ______ V, *4.75 à 5.25*. C8.1 : ______ V, *3.2 à 3.4*. **TP1 : ______ V et TP2 : ______ V, sous 0.5 V** (*estimation : seule la fuite de D1*). TP1 au-dessus de 1 V : débranchez, D1 est à l'envers, en court-circuit ou pontée. La page s'ouvre quand même.
- [ ] **4.10 5 V externe seul :** USB débranché, nappe en place, 5 V sur TB1 (source de 1 A, sans les 66 Ω : les pointes de courant du Wi-Fi en ont besoin). TP1 = ______, *VR moins environ 0.02 V*. TP2 = ______, *3.235 à 3.365*. D1.1 = ______, *4.6 à 4.7 V (spec)*. C8.1 = ______, *3.2 à 3.4*. TB2.2, TB3.2, TB4.2 avec la 470 Ω aux bornes : *0 V aux bornes de la charge* ______ / ______ / ______.
- [ ] **4.11 Les deux alimentations**, seulement si 4.9 et 4.10 sont réussies : branchez l'USB pendant que le 5 V est en marche. TP1 et TP2 ne bougent pas : ______ / ______.

### 4C. Les modules, un à la fois

Pour chacun : **hors tension, TP1 sous 0.5 V**, enfichez le module avec sa broche 1 sur la pastille carrée, mettez sous tension, lisez TP2, touchez le module et U3.

| ☐ | Étape | Module | À vérifier avant la mise sous tension | TP2 (3.235 à 3.365 V) |
|---|---|---|---|---|
| [ ] | 4.12 | U5 ADS1115 | VDD à gauche (21.0, 36.0) | |
| [ ] | 4.13 | U4 AW9523 | VIN en bas à gauche (26.4, 16.4) | |
| [ ] | 4.14 | U2 MAX31865 | VIN à droite (51.6, 42.0) | |
| [ ] | 4.15 | J3 encodeur | GA à gauche | |
| [ ] | 4.16 | J1 écran | broche 1 en avant à droite ; 2.10 réussie | |

- [ ] **4.17** Résistances de tirage I2C avec U4 et U5 enfichés, **hors tension**, Ω J10.3 – J10.1 et J10.2 – J10.1 : ______ / ______. *Environ 3.2 kΩ si le module ADS1115 n'a pas de résistance de tirage, environ 2.45 kΩ s'il en a de 10 kΩ (calc). Sous 1.5 kΩ : cherchez la cause.*
- [ ] **4.18** Après 10 minutes avec tout en marche : U3 *à peine tiède* (à 100 mA : 1.7 V x 0.1 A x 50 °C/W = 9 °C au-dessus de l'air ambiant). **Trop chaud pour y laisser le doigt : coupez l'alimentation**, quelque chose surcharge 3V3P. (La languette est à 3.3 V, on peut la toucher sans danger, mais pas la mettre en court-circuit.)
- [ ] **4.19** Courant total avec la page ouverte : ______ mA. *Moins de 600 mA (spec).*

**POINT DE CONTRÔLE 4 :** TP2 dans la plage avec tous les modules, U3 à peine tiède, aucune sortie active.

---

## Phase 5 : la page de test (`test/`), vérifiée au multimètre

**Avant d'ouvrir la page :** point de contrôle 4 validé ; aucun SSR, variateur ou capteur de la machine connecté ; 5 V sur TB1 ; R33 à R36 mesurées dans le programme. Au démarrage, toutes les sorties sont coupées. Elles exigent l'armement (bouton « Arm outputs »), et elles se coupent d'elles-mêmes quand la page cesse de communiquer.

### I2C scan
- [ ] **5.1** Trouvés : **0x48** (ADS1115) et **0x58** (AW9523). 0x49 : ADDR est sur VDD. 0x59 à 0x5B : un cavalier d'adresse de l'AW9523 est fermé ; **stop**, certaines sorties démarreraient à l'état haut. (0x50 n'apparaît qu'avec le variateur.)

### Rails & ADC
« V at pin » est la tension sur l'ADS1115, « V before divider » celle sur le connecteur. *Attendu : page et multimètre à moins de 1.5 %.* **Jamais plus de 3.3 V sur une broche de l'ADS1115** (manuel), donc jamais plus de 3.3 V sur J12.5.

| ☐ | Étape | À faire | Multimètre | La page doit afficher |
|---|---|---|---|---|
| [ ] | 5.2 | rien | TB1.1 – TB1.2 = | A1 : la même VR (2.73 V à la broche) |
| [ ] | 5.3 | J6 vide | J6.2 = 0 V | A0 0 V ; **pressure = fault**, aucune valeur en bar |
| [ ] | 5.4 | pile 1.5 V : + sur J6.2, − sur J6.3 | J6.2 – J6.3 = | A0 la même. Pression = (V / VR − 0.1) / 0.8 x 12 : **3.0 bar** pour 1.50 V et 5.00 V |
| [ ] | 5.5 | deux 1 kΩ en série de J6.1 à J6.3, point milieu sur J6.2 | J6.2 – J6.3 = (2.44 V) | A0 la même ; **5.8 bar** |
| [ ] | 5.6 | fil J6.1 – J6.2 | VR | A0 = VR (2.73 V à la broche) ; pressure = fault (rapport 1.0) |
| [ ] | 5.7 | pile 1.5 V : + sur J12.5, − sur J12.6 | = | A2 la même |
| [ ] | 5.8 | même pile : + sur J12.2, − sur J12.3 | = | A3 la même |

Le capteur de pression lui-même donne 0.5 V (0 bar) à 4.5 V (12 bar), soit 0.27 à 2.45 V à la broche. Au repos, branché sur J6 (rouge +, jaune signal, noir − ; vérifiez d'abord le sertissage) : J6.2 = 10 % de VR, 0.50 V : ______.

### Inputs
Mettez SIG à GND avec un fil et regardez la page ; relâchez. V DC sur la broche SIG.

| ☐ | Étape | Court-circuiter | Entrée | Ouvert | Fermé |
|---|---|---|---|---|---|
| [ ] | 5.9 | TB6.1 – .2, TB7.1 – .2, TB8.1 – .2, TB5.1 – .2 | start, select, steam, ON/OFF | 3.3 V | 0 V (0.30 V à la broche de U4 ; il lui faut moins de 0.4 V, *AW*) |
| [ ] | 5.10 | J13.2 – .3, J14.2 – .3 | réserve 5 V, P0_4 et P0_5 | 4.28 V | 0 V |
| [ ] | 5.11 | J15.2 – .3 | réserve 3.3 V, P0_6 | 3.3 V | 0 V |
| [ ] | 5.12 | broches de J12 8–9, 11–12, 14–15, 17–18, 20–21, 23–24, 26–27 | P0_7, P1_0, P1_3 à P1_7 | 3.3 V | 0 V |

Chaque contact ne fait bouger que sa propre ligne. Une entrée ouverte qui lit 0 V : U4 n'est pas configuré (ses broches démarrent en sorties à 0).

### Outputs
- [ ] **5.13** 470 Ω aux bornes de la sortie testée, V DC à ses bornes. Non armée : une commande ne fait rien. Puis armez, une impulsion à la fois (jusqu'à 3 s pour la chaudière, 5 s pour la pompe et la vanne, 10 s pour TB9 / TB10 ; pour la chaudière, cochez « No PT100 on the bench »). *Attendu : 0 V, puis plus de VR − 0.3 V, puis 0 V.*

| ☐ | Sortie | Coupée | Active | Les autres sorties restent à 0 V |
|---|---|---|---|---|
| [ ] | TB2 pompe | | | |
| [ ] | TB3 chaudière | | | |
| [ ] | TB4 vanne | | | |
| [ ] | TB9 (P1_1) | | | |
| [ ] | TB10 (P1_2) | | | |

- [ ] **5.14 Sécurité, avec la 470 Ω sur TB2.** Pendant une impulsion longue : (a) fermez l'onglet du navigateur : 0 V en 1 s environ ; (b) recommencez, appuyez sur RESET sur le XIAO : 0 V immédiatement ; (c) recommencez, « ALL OFF » : 0 V immédiatement. **Au moindre échec : aucun test sur secteur.**

### Temperature
Utilisez une résistance à la place de la PT100, sur la fiche PT100 de U2. Mesurez-la d'abord : 0.4 Ω d'erreur, c'est 1 °C.

- [ ] **5.15**

| ☐ | Résistance | Loi PT100 (Rref 430) | Programme tel que livré (Rref 428) | Page |
|---|---|---|---|---|
| [ ] | rien | fault | fault | |
| [ ] | fil (court-circuit) | fault | fault | |
| [ ] | 100.0 Ω | 0.0 °C | −1.2 °C | |
| [ ] | 120.0 Ω | 51.6 °C | 50.1 °C | |
| [ ] | 133 Ω (100 + 33, rechanges) | 85.5 °C | 83.9 °C | |
| [ ] | 138.5 Ω | 100.0 °C | 98.3 °C | |

R = 100 x (1 + 3.9083e-3 T − 5.775e-7 T²). Une résistance de 100 Ω à 1 % vaut ±2.6 °C : utilisez sa valeur mesurée (à 0 °C, 0.39 Ω par °C). La deuxième colonne suppose que la résistance du module fait exactement 430 Ω ; 428 est la valeur que votre firmware actuel utilise avec ce module.

### Flow
- [ ] **5.16** J7 et J8 vides : J7.2 = ______, *4.28 V* ; J8.2 = ______, *4.83 V* ; les deux niveaux hauts sur la page.
- [ ] **5.17** Tapotez un fil entre J7.2 et J7.3 : « flow In » compte, « flow Out » non. De même entre J8.2 et J8.3 pour « flow Out ». Un seul tapotement donne plusieurs impulsions (le fil rebondit) : normal. Le fil conduit 1 mA (J7) ou 5 mA (J8).
- [ ] **5.18** Fil J7.2 – J7.1, puis J8.2 – J8.1 (un capteur push-pull 5 V) : niveau haut, et V DC sur R8.1 / R11.1 de la carte porteuse = ______ / ______, ***3.21 V** = VR x 18 / 28*. Plus de 3.5 V : stop.
- [ ] **5.19** Vrais capteurs, ordre des fils vérifié d'abord (**un mauvais ordre détruit le Digmesa**, sa fiche technique ; l'ordre de l'USN-HS06PD varie selon le lot). J8, turbine immobile : côté GPIO (R11.1) environ 3.1 V ou sous 0.5 V, selon sa position. Ne soufflez pas d'air comprimé dans le Digmesa (fiche technique).

### Encoder
- [ ] **5.20** J3.1 et J3.2, contacts ouverts : *3.3 V*. Tournez à droite, puis à gauche : le compteur monte, puis descend. Appuyez : l'appui est vu et J3.1 = ______ V, ***sous 0.8 V*** (environ 1.6 V : la modification de la 0 Ω manque, *spec* J3).

### Level
- [ ] **5.21** J11.1 = ______ V, *3.3 V (JP1 2-3)*. Capteur non branché : « no echo ». Coupez l'alimentation, branchez le HC-SR04P, remettez sous tension. Une plaque plane à 20 cm, puis 50 cm : ______ / ______ mm, *à moins de 1 cm (estimation)*. Echo est une impulsion courte : le multimètre n'en montre qu'une faible moyenne.
- [ ] **5.22** Avec la nappe à sa longueur définitive : 5 minutes de lectures sans aucun faux changement d'entrée (les fils INT, TRIG et ECHO sont côte à côte).

### Display
- [ ] **5.23** Chaque motif : bonnes couleurs, pas de ligne, pas de scintillement. Rétroéclairage 0, 50, 100 % : J1.1 = ______ / ______ / ______ V, *0 / environ 1.65 / 3.3 V (moyenne de la PWM)*. TP2 reste dans la plage à 100 %.

### Dimmer
- [ ] **5.24** J9 vide : broche 1 = 3.3 V, broches 3 et 4 = 3.3 V, broche 2 = GND. (Fait en 4.7 ; à refaire si on a touché au bus I2C.)
- [ ] **5.25** Seulement si le variateur est **hors de la machine, avec rien sur ses bornes AC** : Ω entre chacune des 4 broches basse tension et chaque borne AC = **OL**. Puis branchez-le sur J9 (hors tension d'abord) : 0x50 répond, 0 Hz. Absent : il est probablement encore en mode UART (*spec*, J9). Son courant d'alimentation n'est pas documenté ; TP2 doit rester dans la plage : ______.

**POINT DE CONTRÔLE 5 :** toutes les lignes ci-dessus passent, et 5.14 passe trois fois de suite.

---

## Phase 6 : dans la machine

**Le 230 V peut tuer. Pour chaque étape marquée DÉBRANCHÉ, la fiche de la machine est hors de la prise murale et sous vos yeux.** Attendez ensuite 5 minutes et vérifiez en V DC qu'il y a une tension sous 0.5 V entre TB1.1 et TB1.2. Si vous avez un doute sur un fil secteur, stop : demandez à une personne qualifiée.

**Ne mesurez jamais sous tension :** bornes de sortie des SSR, bornes AC du variateur, pompe, chaudière, vanne, interrupteur ON/OFF, entrée de l'IRM-30. Un SSR « coupé » laisse quand même passer du 230 V sur sa sortie (mesuré, *dec*).

### 6A. DÉBRANCHÉ : isolement et câblage
Un multimètre ne trouve que les défauts grossiers. Ce n'est pas un test d'isolement sous 500 V.

- [ ] **6.1** Broche de terre de la fiche – corps métallique : ______ Ω, *sous 1 Ω*. Puis, avec les fils 5 V en place, – GND de la carte (fil TB1.2) : *sous 1 Ω*, le GND est relié à la terre volontairement (*spec*, Ground).
- [ ] **6.2** Ω, calibre 20 M, interrupteur ON/OFF dans les deux positions. Broche L, puis broche N de la fiche, vers chacun de : terre, fil +5 V, fil GND. *OL, ou une valeur qui monte à plusieurs MΩ (estimation).* Une valeur stable sous 1 MΩ : stop.
- [ ] **6.3** Côté basse tension de chaque SSR (les deux fils d'entrée, débranchés de la carte) vers chacune de ses bornes de sortie : *OL*. De même pour les 4 broches du variateur vers ses bornes AC : *OL* (OL mesuré le 2026-12-09, *spec*).
- [ ] **6.4 Contacts pour TB5 à TB8**, fils débranchés de la carte : chaque fil vers L et vers N, interrupteur dans les deux positions : *OL*. L'interrupteur vapeur était un interrupteur 230 V : **aucun de ses anciens fils secteur ne doit rester** (*spec*). Contact fermé : *sous 10 Ω*.
- [ ] **6.5** Le thermostat / fusible thermique de sécurité d'origine est toujours en série avec la résistance de chaudière : suivez le fil. Un SSR tombe généralement en panne fermé ; rien sur ces cartes ne le remplace.
- [ ] **6.6** Polarité d'entrée des SSR : le fil de TBx.1 va au **+**, TBx.2 au **−**. La pompe utilise le SSR **DC-DC** (un SSR AC ne fonctionne pas dessus, *dec*). La languette de U3, les cartes et les entretoises ne touchent aucun métal.
- [ ] **6.7** Étiquetez chaque fiche JST XH : les dix fiches 2 broches sont toutes identiques.

### 6B. L'alimentation 5 V seule
- [ ] **6.8** DÉBRANCHÉ : fixez le multimètre (V DC) avec des pinces sur la fiche 5 V libre, isolez-la, laissez-la hors de la carte, refermez la machine. Branchez : ______ V, *4.875 à 5.125 V (IRM) ; 5.01 V mesurés le 2026-12-09*. Vérifiez le signe : + sur la broche 1. Débranchez, attendez.

### 6C. Premier démarrage, aucune charge ne peut fonctionner
- [ ] **6.9** DÉBRANCHÉ. Connectez dans cet ordre : 5 V (TB1), nappe, contacts (TB5 à TB8), capteurs (J6, J7, J8), encodeur, écran, PT100, capteur de niveau. **Laissez débranchés : TB2, TB3, TB4 et J9.** Refermez la machine de sorte qu'aucune partie 230 V ne puisse être touchée. Utilisez une prise protégée par un différentiel 30 mA.
- [ ] **6.10** Branchez. Utilisez la page par le Wi-Fi, pas un câble USB. Lisez sur la page : rail ______ V (*4.875 à 5.125*), température proche de celle de la pièce, pression proche de 0 bar, ON/OFF, vapeur et boutons suivent la main. Rien ne ronronne, rien ne chauffe. Débranchez.

### 6D. Charges, une à la fois
Entre deux charges : DÉBRANCHEZ, attendez, connectez la suivante, refermez. **Une main près de la prise murale pendant chaque test.** Si quelque chose reste en marche après l'impulsion : tirez la fiche.

- [ ] **6.11 Vanne** (TB4 seul) : impulsion de 0.5 s : un clic à l'ouverture, un à la fermeture.
- [ ] **6.12 Pompe** (TB2 et le variateur sur J9 ; ils sont en série). **Eau dans le réservoir, porte-filtre retiré.** D'abord le variateur : 0x50 répond, 50 Hz affichés (0 Hz : le module a démarré avant le secteur ; débranchez, mettez la machine sur ON, rebranchez). Puis variateur + pompe, 1 s, puis 3 s, avec le **niveau du variateur à 100 %** (la page propose 20 % ; la pompe ne donne pas d'eau jusqu'à 40 %) et la même durée sur les deux, le variateur d'abord : elle pompe, « flow In » compte, silence ensuite. Répétez jusqu'à ce que l'eau sorte du groupe : la chaudière est alors pleine. Vérifiez à la main la température du variateur et de la pompe **après avoir débranché** (les pompes à vibration ne sont pas couvertes par la documentation du variateur).
- [ ] **6.13** Débranché, cherchez de l'eau près des cartes ; séchez avant de continuer.
- [ ] **6.14 Chaudière, en dernier** (TB3), seulement si 6.12 l'a remplie, que la page affiche une température plausible et que « No PT100 on the bench » n'est **pas** coché. Une impulsion de 0.5 s, puis attendez 1 minute. Puis une de 3 s. Température avant ______, après 1 minute ______. *Elle monte un peu, puis s'arrête.* Si elle monte pendant plus d'une minute après l'impulsion : considérez le SSR comme collé fermé : **tirez la fiche**. Pas de chauffe longue avec la page de test.
- [ ] **6.15** Tension d'entrée des SSR, facultatif, seulement si TB2 à TB4 sont accessibles sans **aucune partie 230 V à portée** ; sinon sautez cette étape. V DC TBx.1 – TBx.2 pendant une impulsion : *environ 4.8 V (spec)*.
- [ ] **6.16** Pompe en marche, 5 minutes d'impulsions courtes : aucune erreur I2C dans le journal, aucune fausse impulsion de débit pompe arrêtée, le rail reste au-dessus de 4.875 V.

**POINT DE CONTRÔLE 6 :** chaque charge se coupe d'elle-même, aucune erreur I2C, aucune fuite. Alors seulement, installez le vrai firmware.

---

## Annexe : pièges connus de ces cartes

| Piège | Ce qu'il provoque | Testé à |
|---|---|---|
| **R9 = 1 kΩ**, pas les 4.7 kΩ de KiCad et de la liste de commande | flow Out à seulement 0.28 V au-dessus du seuil | 2.2, 3.12, 4.5 |
| **R64 non montée, JP1 2-3** avec le HC-SR04P. JP1 1-2 et R64 vont ensemble | JP1 1-2 sans R64 : 5 V vers GPIO 2. R64 avec 2-3 : 2.12 V, aucune lecture | 3.3, 3.4, 4.7 |
| JP1 : soudure sur les trois pastilles | +5 V sur 3V3P : écran, XIAO et entrées de U4 en danger | 3.4, 3.9 |
| **J12 : la rangée A3 a du +5 V** sur sa broche V+, toutes les autres du 3V3P ; la rangée PWR a du +5 V au milieu | un capteur 3.3 V dans la mauvaise rangée ; un glissement de pointe | 4.7 |
| J12.5 (A2) n'a pas de pont diviseur | plus de 3.3 V à cet endroit endommage l'ADS1115 | 5.7 |
| PN2222A ordre C-B-E ou E-B-C | commutation faible ou absente | 2.4, 3.8 |
| **Languette de U3 = VOUT**, sous 3.3 V | tout contact métallique met 3V3P en court-circuit | 2.5, 6.6 |
| U3.2 / U3.3 côte à côte | un glissement de pointe met du 5 V sur 3V3P : utilisez TP1 à TP3 | phase 0 |
| Tantales C6, C7, C13 inversés | ils peuvent brûler. Côté + : C6 avant, C7 gauche, C13 gauche | 2.6, 3.3, 3.10 |
| AW9523 « 5V Safe » sur le dessin d'Adafruit | faux ici : 3.3 V maximum | 3.9 |
| Carte AW9523 : rangée intérieure entièrement VCC | un connecteur dans la mauvaise rangée court-circuite tout | 2.9 |
| Les broches de l'AW9523 démarrent en **sorties à 0** | les entrées lisent 0 V jusqu'à la configuration ; TB9 / TB10 coupés | 5.9 à 5.12 |
| Le reset de l'AW9523 n'est pas câblé | TB9 / TB10 gardent leur état pendant que le XIAO redémarre | n'y laissez aucune charge |
| MAX31865 : GND est la broche 2, 3V3 la broche 3 | inversés dans la *spec* jusqu'au 2026-12-17 | 2.8 |
| Cavaliers 2 fils du MAX31865 | défaut ou température fausse | 2.8, 5.15 |
| Fiche de la nappe sertie à l'envers | +5 V à GND (fils 3 / 4) | 2.13 |
| Les dix fiches XH 2 broches sont toutes identiques | 5 V dans une entrée de commande, ou un court-circuit à travers un contact | 6.7 |
| **J15 est en 3.3 V**, J6, J7, J8, J13, J14 en 5 V | une sortie 5 V sur J15 dépasse la limite de U4 à travers seulement 1 kΩ | 4.7 |
| J3, J9, J10, J11 reçoivent la même fiche | sans danger selon la *spec*, mais le bus s'arrête | marquez les fiches |
| Aucun fusible côté 5 V ; l'IRM-30 fournit 6 A | un court-circuit chauffe pistes et fils (il ne se protège qu'à 105 à 160 %) | phases 3 et 4 avant 6 |
| D1 inversée ou en court-circuit | l'USB alimenterait tout le rail | 3.10, 4.9 |
| USB seul avec un programme qui met ses broches à l'état haut | alimente les modules hors tension par leurs entrées. Le programme de test les libère ; un autre sketch peut-être pas | 4.9 |
| GPIO 6, 7, 8 à la mise sous tension | attendus bas uniquement (X5 de la *spec* ; le README du programme de test le confirme d'après la fiche technique de l'ESP32-S3, qui n'est pas dans le dépôt) | surveillez la 470 Ω en 4.10 |
| Le variateur est livré en mode UART ; il garde son niveau à travers un reset | absent à 0x50 ; le SSR de la pompe reste la véritable coupure | 5.25, 6.12 |

**Non vérifié (aucune source trouvée) :** marques de polarité et taille des tantales ; brochage des transistors CDIL ; résistances de tirage du module ADS1115 ; correspondance des broches de l'adaptateur FPC et type de nappe ; résistance de U3 hors tension ; tolérance du 3.3 V du XIAO ; fuite de D1 ; résistance GA à GND avec le bouton enfoncé ; courant d'entrée et tension minimale de vos trois SSR ; courant d'alimentation du DimmerLink ; valeurs d'isolement de la machine ; temps de décharge du côté secteur après débranchement (les 5 minutes sont une précaution, pas une valeur de fiche technique).
