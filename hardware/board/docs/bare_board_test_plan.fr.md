# Plan de test des cartes nues : porteuse et interconnexion

> Version française de `bare_board_test_plan.md` : en cas de différence, le fichier anglais fait foi.

À faire quand les cartes arrivent, **avant les composants et avant toute soudure** : un défaut trouvé maintenant coûte une carte sur cinq, pas les composants soudés dessus. Ce plan remplace la phase 1 du [plan de test des cartes équipées](test_plan.fr.md), qui prend la suite une fois les composants arrivés (la phase B8 dit où). Rien n'a encore été essayé sur les vraies cartes.

**Lu dans :** `kicad/carrier/carrier.kicad_pcb` et `kicad/interconnect/interconnect.kicad_pcb`, inchangés depuis le tag `ordered-2026-12`. Dans les Gerbers de cuivre commandés, le net et la position de chaque pastille sont les mêmes que dans KiCad (comparés le 2026-12-24). Tous les tableaux de nets, de pastilles et de trous, ainsi que les images, sont écrits par `tools/bare_board_tables.py` : ne les modifiez pas à la main.

**Ce que sont ces cartes**
- Deux couches de cuivre, 1.6 mm d'épaisseur. Aucune couche interne : rien n'échappe à l'œil, sauf ce qui est sous le vernis.
- **Aucune tension secteur, ni 12 ou 24 V, sur l'une ou l'autre carte.** La tension la plus haute est le +5V. Le 230 V reste sur les SSR, le variateur et l'alimentation, qui sont hors des cartes.
- **Test électrique fait en usine par PCBWay** (« Panel test » du 2026-12-19 dans le suivi de commande). Les étapes B3 à B6 sont donc cochées d'avance : considérées comme réussies, **pas mesurées au multimètre**. Décochez une étape si vous la refaites.

<!-- BEGIN coverage -->

| Carte | Couches de cuivre | Nets de deux pastilles ou plus | Nets testés de bout en bout | Pastilles touchées | Pastilles seules sur leur net |
|---|---|---|---|---|---|
| porteuse | 2 | 39 | 39 | 127 / 129 | J2.3, J2.8 |
| interconnexion | 2 | 59 | 59 | 264 / 266 | U4.6, U5.6 |

<!-- END coverage -->

**Notation**
- `J4.17` = broche 17 de J4. La broche 1 est la pastille carrée. Les noms sont ceux imprimés sur la carte ; pour U1, J1 à J15 et TB1 à TB10, le nom est imprimé à côté avec la fonction.
- `(x, y)` = position en mm. Porteuse : depuis le coin arrière gauche du corps principal (sans les languettes), y vers l'avant. Interconnexion : depuis le coin supérieur gauche, y vers le bas. Tenez les cartes comme sur les images.
- **OL** = circuit ouvert. **Ω** et **BEEP** = les modes du multimètre.
- Sur les images, un trait relie deux pastilles à toucher. Ce n'est pas le tracé de la piste. Le point plein marque la pastille où garder la pointe.

**Si vous manquez de temps**, le plus utile est : la phase B1, la phase B3, les tableaux d'alimentation de B4 et B5, et les lignes GND B6.1 et B6.19. Le reste vérifie qu'aucun signal n'est coupé.

---

## Phase B0 : matériel et méthode

- [ ] **B0.1** Multimètre avec BEEP et Ω. Pointes en contact = ______ Ω : à soustraire de toutes les mesures ci-dessous.
- [ ] **B0.2** Deux pointes fines. Pour les pastilles de U1 (0.8 mm de large), une aiguille à coudre tenue dans chaque pince crocodile convient. Ne rayez rien : l'aiguille se pose sur la pastille, pas sur le vernis vert.
- [ ] **B0.3** Pied à coulisse, réglet, loupe ou appareil photo du téléphone avec zoom, lampe forte pour éclairer la carte de côté.
- [ ] **B0.4** Mains propres, cartes tenues par les bords, sur une table sèche et non conductrice. Tenez les pointes par le plastique : vos doigts sur deux pastilles se lisent comme quelques centaines de kΩ à quelques MΩ (*estimation*).

**Ce que donne une carte nue.** Il n'y a que du cuivre, donc deux réponses correctes seulement :
- **Relié :** moins de 1 Ω, résistance des cordons soustraite. Les plus longues pistes fines (0.25 mm de large, environ 10 cm) valent environ 0.2 Ω (*calculé pour 35 µm de cuivre*). Entre 1 et 5 Ω : nettoyez les pastilles et recommencez ; si la valeur reste, considérez que c'est un défaut.
- **Non relié : OL** sur le calibre le plus élevé. L'affichage peut bouger un instant, le temps que les plans de cuivre se chargent. Une valeur stable, même 10 MΩ, n'est pas normale : nettoyez à l'alcool isopropylique, séchez, mesurez de nouveau.

---

## Phase B1 : réception

- [ ] **B1.1** Comptez : porteuses ______ / 5, interconnexions ______ / 5. Numérotez chaque carte au feutre, dans un coin sans pastille.
- [x] **B1.2** Test électrique en usine : fait, étape « Panel test » du suivi PCBWay, 2026-12-19 15:47 (GMT+8). Les phases B3 à B6 ne sont donc plus qu'une confirmation facultative.
- [ ] **B1.3** Les deux cartes portent **Rev 1.0**. Vernis vert, impression blanche sur la face avant seulement (rien n'a été commandé au dos), pastilles argentées (étain sans plomb), pas de cuivre nu apparent.
- [ ] **B1.4** Les deux faces, éclairées de côté : aucune rayure qui traverse le vernis, aucun pont de cuivre ou d'étain entre pastilles proches. Regardez de près les deux rangées de U1, J4 / J5, les rangées de U4 et U5, et JP1. Les vias sont recouverts de vernis : c'est voulu.
- [ ] **B1.5** L'impression est lisible, surtout le + de C1, C6, C7, C13 et C17, les bandes de D1, D2 et D3, et les lettres C, B, E de Q1 à Q5. Un contour fin un peu pâle est sans importance.
- [ ] **B1.6** Regardez chaque carte devant la lumière : tous les trous sont ouverts. Les trous de fixation H1 à H4 n'ont **pas de métal** sur leur paroi ; tous les autres en ont.

<!-- BEGIN drills -->

| Carte | Perçage | Trous | Utilisé par |
|---|---|---|---|
| porteuse | 0.3 mm | 152 | vias (recouverts de vernis) |
| porteuse | 0.8 mm | 58 | C1, C2, C3, C4, C5, C6, C7, C8, R1, R2, R3, R4, R5, R6, R7, R8, R9, R10, R11, R12, R13, R14, R15, R16, R17, R18, R19, R20, R21 |
| porteuse | 1 mm | 43 | J1, J2, J3, J4, TP1, TP2, TP3 |
| porteuse | 1.1 mm | 2 | D1 |
| porteuse | 1.2 mm | 3 | U3 |
| interconnexion | 0.3 mm | 160 | vias (recouverts de vernis) |
| interconnexion | 0.8 mm | 131 | C9, C10, C11, C12, C13, C14, C15, C16, C17, C18, D2, D3, Q1, Q2, Q3, Q4, Q5, R22, R23, R24, R25, R26, R27, R28, R29, R30, R31, R32, R33, R34, R35, R36, R37, R38, R39, R40, R41, R42, R43, R44, R45, R46, R47, R48, R49, R50, R51, R52, R53, R54, R55, R56, R57, R58, R59, R60, R61, R62, R63, R64, R65, R66, R67 |
| interconnexion | 0.95 mm | 18 | J6, J7, J8, J13, J14, J15 |
| interconnexion | 1 mm | 106 | J5, J9, J12, TB1, TB2, TB3, TB4, TB5, TB6, TB7, TB8, TB9, TB10, U4, U5 |
| interconnexion | 1.1 mm | 8 | J10, J11 |

<!-- END drills -->

- [ ] **B1.7** Contour de la porteuse. *Attendu à 0.3 mm près (limite choisie ici) :* longueur totale avec les languettes **82.0** = ______ ; longueur du corps **68.0** = ______ ; largeur du corps **58.0** = ______ ; largeur des languettes **42.0** = ______ mm.
- [ ] **B1.8** Contour de l'interconnexion : **100.0** x **70.0** = ______ x ______ mm.
- [ ] **B1.9** Épaisseur à trois endroits, vernis compris : ______ / ______ / ______ mm. *Attendu 1.6 mm à 10 % près (tolérance usuelle, estimation).* Elle compte pour la longueur des vis.
- [ ] **B1.10** Planéité : posée sur une vitre, la carte ne bascule pas et aucun coin ne se lève de plus de 0.7 mm environ (*limite usuelle, estimation*).
- [ ] **B1.11** Posez chaque carte sur son gabarit à l'échelle 1 (`images/carrier_1to1.pdf`, `images/interconnect_1to1.pdf`, imprimés à 100 % ; vérifiez d'abord l'échelle du tirage au réglet) : contour, trous et pastilles tombent sur le dessin.

**Trous de fixation.** Au pied à coulisse, la distance entre deux bords est plus facile à prendre que l'entraxe. *Attendu à 0.2 mm près (limite choisie ici).*

- [ ] **B1.12** Porteuse : H1 est près de D1, H2 près de J3, H3 à l'avant droit, H4 à l'avant près du logo de la tasse. Une vis M2.5 passe librement dans chacun.

![Porteuse, trous de fixation](../images/bare_board/carrier_mechanical.png)

<!-- BEGIN carrier_holes -->

| Trou | Position | Diamètre | Usage |
|---|---|---|---|
| H1 | (6.5, 9) | 2.7 mm | vis dans le plot du boîtier |
| H2 | (6.5, 59) | 2.7 mm | vis longue : adaptateur FPC, entretoise, carte, plot |
| H3 | (51.5, 59) | 2.7 mm | vis dans le plot du boîtier, sous le MAX31865 |
| H4 | (32.54, 64.7) | 2.7 mm | entretoise nylon du MAX31865 |

| Entre | Entraxe | Becs intérieurs (bords les plus proches) | Becs extérieurs (bords les plus éloignés) | Valeur (mm) |
|---|---|---|---|---|
| H1 – H2 | 50.00 | 47.30 | 52.70 | ____ |
| H2 – H3 | 45.00 | 42.30 | 47.70 | ____ |
| H2 – H4 | 26.66 | 23.96 | 29.36 | ____ |
| H3 – H4 | 19.80 | 17.10 | 22.50 | ____ |

<!-- END carrier_holes -->

- [ ] **B1.13** Interconnexion : les quatre coins, H1 en haut à gauche, H2 en haut à droite, H3 en bas à gauche, H4 en bas à droite.

![Interconnexion, trous de fixation](../images/bare_board/interconnect_mechanical.png)

<!-- BEGIN interconnect_holes -->

| Trou | Position | Diamètre | Usage |
|---|---|---|---|
| H1 | (4, 4) | 4.0 mm | entretoise adhésive AHS 4,8 |
| H2 | (96, 4) | 4.0 mm | entretoise adhésive AHS 4,8 |
| H3 | (4, 66) | 4.0 mm | entretoise adhésive AHS 4,8 |
| H4 | (96, 66) | 4.0 mm | entretoise adhésive AHS 4,8 |

| Entre | Entraxe | Becs intérieurs (bords les plus proches) | Becs extérieurs (bords les plus éloignés) | Valeur (mm) |
|---|---|---|---|---|
| H1 – H2 | 92.00 | 88.00 | 96.00 | ____ |
| H3 – H4 | 92.00 | 88.00 | 96.00 | ____ |
| H1 – H3 | 62.00 | 58.00 | 66.00 | ____ |
| H2 – H4 | 62.00 | 58.00 | 66.00 | ____ |

<!-- END interconnect_holes -->

- [ ] **B1.14** Interconnexion, la découpe à (43.8, 25.5), pour l'entretoise de l'ADS1115 : 5.2 x 5.2 mm = ______ x ______ mm, traversante, bords nets. Une rondelle de 6 mm ne doit pas passer au travers.

**POINT DE CONTRÔLE B1 :** le contour, les trous et la découpe sont bons sur au moins deux cartes de chaque type.

---

## Phase B2 : essais de montage avec les pièces déjà en main

Rien n'est soudé ici. Sautez les lignes dont vous n'avez pas la pièce : test_plan.fr.md les reprend (étapes 1.2 et 1.3).

- [ ] **B2.1 XIAO sur U1.** USB-C vers le bord gauche, sur le contour imprimé. Les 23 demi-trous tombent sur les 23 pastilles, et chaque pastille dépasse du module d'environ 1 mm, assez pour le fer. Les noms imprimés sur la porteuse sont en face des mêmes noms sur le module. **Ne soudez pas de barrettes sur le XIAO : il se soude à plat sur la porteuse.**
- [ ] **B2.2 Extension d'E/S sur U4.** La carte prévue est l'**Adafruit AW9523 (produit 4886)**, 38.1 x 17.8 mm. Elle sera enfichée sur deux supports femelles 1 x 11, donc démontable. Posez-la sur U4 : ses deux rangées **extérieures** de 11 trous tombent sur les deux rangées de la carte, écartées de 12.7 mm. Regardez à travers les trous.
- [ ] **B2.3** Comparez les 22 noms un par un, module et carte. Rangée du bas, depuis la gauche : VIN, GND, SCL, SDA, INT, RST, P1_0, P1_1, P1_2, P1_3, P0_0. Rangée du haut, depuis la gauche : P1_7, P1_6, P1_5, P1_4, P0_7, P0_6, P0_5, P0_4, P0_3, P0_2, P0_1. Un nom qui diffère : arrêtez, c'est une erreur de conception. Le module a une autre rangée de trous juste à l'intérieur de celle du haut : elle est entièrement au VCC. Pas de barrette à cet endroit.
- [ ] **B2.4** Posée sans soudure, l'extension ne permet que ce contrôle de position. Des broches posées dans des trous de 1.0 mm ne touchent que par hasard, et les résistances autour de U4 manquent. Pour un essai électrique dès maintenant, voir l'annexe.
- [ ] **B2.5 Porteuse dans son boîtier.** Les trous H1, H2 et H3 tombent sur trois petits plots, et la carte descend à plat sans forcer contre les colonnes des coins. Profondeur du trou des plots ______ mm (*3 à 3.5*), diamètre du trou ______ mm (*un peu moins de 2*). Ces deux valeurs décident des vis de la liste de quincaillerie (`liste_quincaillerie.fr.md`) : carte 1.6 + trou 3.5 = 5.1 mm, donc une vis de **5 mm** (4 mm si le trou ne fait que 3 mm) : une vis plus longue toucherait le fond avant de serrer la carte.
- [ ] **B2.6** Le quatrième plot, à (51.5, 9), ne reçoit pas de vis mais il est sous C1 : diamètre ______ mm. *Attendu 5 mm ou moins ; la pastille de C1 est à 0.6 mm d'un plot de 5 mm.*
- [ ] **B2.7** Intérieur du boîtier, au fond : largeur ______ mm (*60*), longueur ______ mm (*85*). Ces deux valeurs n'ont jamais été mesurées au pied à coulisse.
- [ ] **B2.8 Adaptateur FPC** (point X23 de la spec) : connecteur vers l'avant. Quand son trou de gauche est au-dessus de H2, ses 8 trous de barrette sont au-dessus des 8 pastilles de J1. Vérifiez avec deux ou trois pattes de résistance coupées, ou des aiguilles, à travers les deux cartes. Épaisseur de l'adaptateur ______ mm, diamètre de son trou ______ mm. Avec 1.5 mm et l'entretoise de 11 mm, la vis longue est une **18 mm avec une rondelle de 0.5 mm** (3.4 mm dans le plot) ; une 16 mm ne tiendrait que sur 1.9 mm.
- [ ] **B2.9 MAX31865 :** ses 8 trous sur J2, VIN à droite, ses noms identiques à ceux imprimés (VIN, GND, 3Vo, CLK, SDO, SDI, CS, RDY). Son trou avant gauche tombe sur H4. Diamètre de ce trou : ______ mm. *Lu à 2.5 mm dans le fichier d'Adafruit : une vis M2.5 peut être trop juste. Essayez-en une avant d'en acheter un lot.*
- [ ] **B2.10 Ouvertures du boîtier** (point X24) : la carte nue en place, marquez au crayon, en coordonnées de la porteuse : paroi gauche y 19.9 à 29.9 (USB-C), paroi arrière x 15.2 à 42.9 (nappe), paroi avant x 8.3 à 47 (encodeur, écran, PT100). **Ne découpez pas encore :** il faut les fiches en place pour confirmer.
- [ ] **B2.11 Place de la carte d'interconnexion** (point X12). **Machine débranchée de la prise murale.** Présentez la carte nue : 100 x 70 mm, plus la place des fiches sur les bords gauche et droit. Loin de la chaudière et des fils 230 V, sur une surface plane et propre pour quatre embases de 7.1 mm. Longueur de nappe nécessaire de J5 à J4 : ______ cm (*30 supposés*). Longueur des fils 5 V jusqu'à TB1 : ______ cm. N'achetez pas encore de fil secteur : sa section n'est écrite nulle part dans le dépôt.

**POINT DE CONTRÔLE B2 :** le XIAO et l'extension tombent en place et leurs noms concordent. Sinon, ne soudez rien, sur aucune carte.

---

## Phase B3 : courts-circuits entre alimentations

Mode **Ω, calibre le plus élevé**. *Attendu : **OL** à chaque ligne.* Ce sont tous les rails des deux cartes ; 3V3 et 5V_XIAO sont les alimentations propres au XIAO, LVL_VCC est l'alimentation du capteur de niveau, reliée à rien tant que JP1 n'est pas ponté.

<!-- BEGIN rails -->

| ☐ | Étape | Carte | Pointes | Rails | Valeur |
|---|---|---|---|---|---|
| [x] | B3.1 | porteuse | TP1 (25.0, 50.0) – TP3 (25.0, 58.0) | +5V / GND |  |
| [x] | B3.2 | porteuse | TP2 (25.0, 54.0) – TP3 (25.0, 58.0) | 3V3P / GND |  |
| [x] | B3.3 | porteuse | U1.12 (9.3, 16.0) – TP3 (25.0, 58.0) | 3V3 / GND |  |
| [x] | B3.4 | porteuse | U1.14 (4.2, 16.0) – TP3 (25.0, 58.0) | 5V_XIAO / GND |  |
| [x] | B3.5 | porteuse | TP2 (25.0, 54.0) – TP1 (25.0, 50.0) | 3V3P / +5V |  |
| [x] | B3.6 | porteuse | U1.12 (9.3, 16.0) – TP1 (25.0, 50.0) | 3V3 / +5V |  |
| [x] | B3.7 | porteuse | U1.14 (4.2, 16.0) – TP1 (25.0, 50.0) | 5V_XIAO / +5V |  |
| [x] | B3.8 | porteuse | U1.12 (9.3, 16.0) – TP2 (25.0, 54.0) | 3V3 / 3V3P |  |
| [x] | B3.9 | porteuse | U1.14 (4.2, 16.0) – TP2 (25.0, 54.0) | 5V_XIAO / 3V3P |  |
| [x] | B3.10 | porteuse | U1.14 (4.2, 16.0) – U1.12 (9.3, 16.0) | 5V_XIAO / 3V3 |  |
| [x] | B3.11 | interconnexion | TB1.1 (9.8, 52.2) – TB1.2 (9.8, 54.8) | +5V / GND |  |
| [x] | B3.12 | interconnexion | J9.1 (11.9, 39.1) – TB1.2 (9.8, 54.8) | 3V3P / GND |  |
| [x] | B3.13 | interconnexion | J11.1 (61.5, 25.0) – TB1.2 (9.8, 54.8) | LVL_VCC / GND |  |
| [x] | B3.14 | interconnexion | J9.1 (11.9, 39.1) – TB1.1 (9.8, 52.2) | 3V3P / +5V |  |
| [x] | B3.15 | interconnexion | J11.1 (61.5, 25.0) – TB1.1 (9.8, 52.2) | LVL_VCC / +5V |  |
| [x] | B3.16 | interconnexion | J11.1 (61.5, 25.0) – J9.1 (11.9, 39.1) | LVL_VCC / 3V3P |  |

<!-- END rails -->

**POINT DE CONTRÔLE B3 :** seize fois OL. Une carte qui échoue ici est mise de côté : n'essayez pas de brûler le court-circuit.

---

## Phase B4 : continuité de la porteuse

Mode **BEEP**, puis lisez les Ω si le multimètre les affiche. *Attendu : moins de 1 Ω sur chaque pastille de la ligne.* Gardez la première pointe immobile et touchez les autres pastilles : la première est l'autre bout du net, les suivantes vérifient ses branches. Notez la valeur la plus haute.

### Alimentations et GND
![Porteuse, alimentations et GND](../images/bare_board/carrier_power.png)

<!-- BEGIN carrier_power -->

| ☐ | Étape | Net | Gardez une pointe sur | Touchez avec l'autre (la plus loin d'abord) | Ω |
|---|---|---|---|---|---|
| [x] | B4.1 | +5V | TP1 (25.0, 50.0) | J4.2 (17.6, 4.2), J4.1 (17.6, 6.8), J4.3 (20.1, 6.8), U3.3 (47.2, 22.1) |  |
| [x] | B4.2 | +5V | TP1 (25.0, 50.0) | C1.1 (48.5, 5.0), C2.1, D1.2, C5.2, R9.1, R6.1 |  |
| [x] | B4.3 | 3V3P | TP2 (25.0, 54.0) | J4.17 (37.9, 6.8), U3.2 (47.2, 19.6), J2.1 (51.6, 42.0), J1.7 (9.9, 48.0), J3.3 (16.7, 59.5) |  |
| [x] | B4.4 | 3V3P | TP2 (25.0, 54.0) | C6.1 (56.1, 20.1), R19.1 (37.6, 47.0), R15.1 (37.6, 50.3), R16.1 (37.6, 53.6) |  |
| [x] | B4.5 | GND | TP3 (25.0, 58.0) | J4.4 (20.1, 4.2), J4.19, J4.13, J4.11, J4.9, J4.5, U3.1, U1.13, J2.2, J1.8, J3.4 |  |
| [x] | B4.6 | GND | TP3 (25.0, 58.0) | C1.2 (51.0, 5.0), C2.2, C6.2, C5.1, C7.2, C8.2, R11.2, C3.2, R8.2, C4.2 |  |
| [x] | B4.7 | 5V_XIAO | U1.14 (4.2, 16.0) | D1.1 (2.1, 13.4) |  |
| [x] | B4.8 | 3V3 | U1.12 (9.3, 16.0) | C8.1 (16.6, 12.5), C7.1 (10.6, 12.5) |  |

<!-- END carrier_power -->

### Commandes des trois SSR
Le net change de nom à la résistance : PUMP côté nappe, PUMP_IO côté XIAO. Sur une carte nue, les deux ne sont **pas** reliés.

![Porteuse, commandes des SSR](../images/bare_board/carrier_ssr.png)

<!-- BEGIN carrier_ssr -->

| ☐ | Étape | Net | Gardez une pointe sur | Touchez avec l'autre (la plus loin d'abord) | Ω |
|---|---|---|---|---|---|
| [x] | B4.9 | PUMP | J4.6 (22.7, 4.2) | R1.1 (31.6, 15.0) |  |
| [x] | B4.10 | PUMP_IO | U1.6 (16.9, 33.8) | R1.2 (31.6, 22.6) |  |
| [x] | B4.11 | BOIL | J4.7 (25.2, 6.8) | R2.1 (34.7, 15.0) |  |
| [x] | B4.12 | BOIL_IO | U1.9 (16.9, 16.0) | R2.2 (34.7, 22.6) |  |
| [x] | B4.13 | VALV | J4.8 (25.2, 4.2) | R3.1 (37.8, 15.0) |  |
| [x] | B4.14 | VALV_IO | U1.10 (14.4, 16.0) | R3.2 (37.8, 22.6) |  |

<!-- END carrier_ssr -->

### Bus I2C et interruption
![Porteuse, I2C](../images/bare_board/carrier_i2c.png)

<!-- BEGIN carrier_i2c -->

| ☐ | Étape | Net | Gardez une pointe sur | Touchez avec l'autre (la plus loin d'abord) | Ω |
|---|---|---|---|---|---|
| [x] | B4.15 | SDA | J4.10 (27.7, 4.2) | R20.1 (40.9, 15.0) |  |
| [x] | B4.16 | SDA_IO | U1.17 (10.6, 33.8) | R15.2 (47.8, 50.3), R20.2 (40.9, 22.6) |  |
| [x] | B4.17 | SCL | J4.12 (30.3, 4.2) | R21.1 (44.0, 15.0) |  |
| [x] | B4.18 | SCL_IO | U1.18 (13.1, 33.8) | R16.2 (47.8, 53.6), R21.2 (44.0, 22.6) |  |
| [x] | B4.19 | INT | J4.14 (32.8, 4.2) | R19.2 (47.8, 47.0), U1.3 (9.3, 33.8) |  |

<!-- END carrier_i2c -->

### Débitmètres et niveau d'eau
![Porteuse, débit et niveau](../images/bare_board/carrier_flow_level.png)

<!-- BEGIN carrier_flow_level -->

| ☐ | Étape | Net | Gardez une pointe sur | Touchez avec l'autre (la plus loin d'abord) | Ω |
|---|---|---|---|---|---|
| [x] | B4.20 | FIN | J4.18 (37.9, 4.2) | R6.2 (29.1, 33.8), R7.1 (32.4, 26.2) |  |
| [x] | B4.21 | FIN_IO | U1.8 (19.5, 16.0) | R7.2 (32.4, 33.8), R8.1 (35.7, 26.2), C3.1 (25.8, 25.8) |  |
| [x] | B4.22 | FOUT | J4.20 (40.4, 4.2) | R9.2 (39.0, 33.8), R10.1 (42.3, 26.2) |  |
| [x] | B4.23 | FOUT_IO | U1.16 (8.1, 33.8) | R11.1 (45.6, 26.2), R10.2 (42.3, 33.8), C4.1 (25.8, 31.9) |  |
| [x] | B4.24 | TRIG | J4.15 (35.3, 6.8) | R13.1 (48.9, 26.2) |  |
| [x] | B4.25 | TRIG_IO | U1.1 (4.2, 33.8) | R13.2 (48.9, 33.8) |  |
| [x] | B4.26 | ECHO | J4.16 (35.3, 4.2) | R14.1 (52.2, 26.2) |  |
| [x] | B4.27 | ECHO_IO | U1.2 (6.8, 33.8) | R14.2 (52.2, 33.8) |  |

<!-- END carrier_flow_level -->

### Écran
![Porteuse, écran](../images/bare_board/carrier_display.png)

<!-- BEGIN carrier_display -->

| ☐ | Étape | Net | Gardez une pointe sur | Touchez avec l'autre (la plus loin d'abord) | Ω |
|---|---|---|---|---|---|
| [x] | B4.28 | BLK | J1.1 (17.6, 48.0) | U1.20 (18.2, 33.8) |  |
| [x] | B4.29 | LCD_CS | J1.2 (17.6, 45.5) | U1.19 (15.7, 33.8) |  |
| [x] | B4.30 | DC | J1.3 (15.0, 48.0) | U1.11 (11.9, 16.0) |  |
| [x] | B4.31 | RES | J1.4 (15.0, 45.5) | R12.2 (47.8, 56.9) |  |
| [x] | B4.32 | RES_IO | U1.7 (19.5, 33.8) | R12.1 (37.6, 56.9) |  |
| [x] | B4.33 | MOSI_LCD | J1.5 (12.5, 48.0) | R18.1 (28.5, 15.0) |  |
| [x] | B4.34 | SCK_LCD | J1.6 (12.5, 45.5) | R17.1 (25.4, 15.0) |  |

<!-- END carrier_display -->

### Module de température et encodeur
![Porteuse, SPI et encodeur](../images/bare_board/carrier_spi_encoder.png)

<!-- BEGIN carrier_spi_encoder -->

| ☐ | Étape | Net | Gardez une pointe sur | Touchez avec l'autre (la plus loin d'abord) | Ω |
|---|---|---|---|---|---|
| [x] | B4.35 | MOSI | J2.6 (38.9, 42.0) | U1.21 (18.2, 16.0), R18.2 (28.5, 22.6) |  |
| [x] | B4.36 | SCK | J2.4 (44.0, 42.0) | U1.22 (15.7, 16.0), R17.2 (25.4, 22.6) |  |
| [x] | B4.37 | MISO | J2.5 (41.4, 42.0) | U1.23 (13.1, 16.0) |  |
| [x] | B4.38 | MAX_CS | J2.7 (36.3, 42.0) | U1.15 (5.5, 33.8) |  |
| [x] | B4.39 | GA | J3.1 (11.6, 59.5) | R4.2 (19.4, 37.0) |  |
| [x] | B4.40 | GA_IO | U1.4 (11.9, 33.8) | R4.1 (11.8, 37.0) |  |
| [x] | B4.41 | GB | J3.2 (14.1, 59.5) | R5.2 (19.4, 40.6) |  |
| [x] | B4.42 | GB_IO | U1.5 (14.4, 33.8) | R5.1 (11.8, 40.6) |  |

<!-- END carrier_spi_encoder -->

---

## Phase B5 : continuité de la carte d'interconnexion

Même méthode, même valeur attendue.

### Alimentations et GND
![Interconnexion, alimentations et GND](../images/bare_board/interconnect_power.png)

<!-- BEGIN interconnect_power -->

| ☐ | Étape | Net | Gardez une pointe sur | Touchez avec l'autre (la plus loin d'abord) | Ω |
|---|---|---|---|---|---|
| [x] | B5.1 | +5V | TB1.1 (9.8, 52.2) | J12.1 (75.6, 18.5), TB10.1, J12.29, JP1.1, TB4.1, TB9.1, TB3.1, J5.2, J5.1, J5.3, TB2.1, J8.1, J14.1, J13.1, J7.1, J6.1 |  |
| [x] | B5.2 | +5V | TB1.1 (9.8, 52.2) | D3.1 (85.9, 51.8), D2.1, R35.1, R40.1, R37.1, C18.1, C17.1 |  |
| [x] | B5.3 | 3V3P | J9.1 (11.9, 39.1) | J12.4 (75.6, 21.1), J12.7, J12.10, J12.13, J12.16, J12.19, J12.22, J12.28, J12.25, JP1.3, J15.1, J10.1, U4.1, J5.17, U5.1 |  |
| [x] | B5.4 | 3V3P | J9.1 (11.9, 39.1) | R26.2 (96.8, 21.5), R30.2, R32.2, R28.2, R62.2, R60.2, R44.2, R58.2, C13.1, R56.2, R54.2, R52.2, R50.2, C12.1 |  |
| [x] | B5.5 | GND | TB1.2 (9.8, 54.8) | TB6.2 (90.2, 11.0), TB5.2, TB8.2, TB7.2, J12.3, J12.6, J12.9, J12.12, J12.15, J12.18, J12.21, J12.24, J12.27, J12.30, J11.4, Q5.3, Q3.3, J10.4, Q2.3, Q4.3, J5.4, J15.3, U4.2, Q1.3, J5.5, J5.9, J8.3, J5.11, J14.3, J5.13, U5.5, J5.19, J7.3, U5.2, J13.3, J6.3, J9.2 |  |
| [x] | B5.6 | GND | TB1.2 (9.8, 54.8) | C11.2 (85.4, 12.5), R48.2, R64.2, C14.2, R24.2, R46.2, R23.2, C13.2, R22.2, C15.2, R36.2, C10.2, R34.2, R42.2, C9.2, R67.2, C16.2, R39.2, C12.2, C18.2, C17.2 |  |

<!-- END interconnect_power -->

### Sorties vers les SSR (pompe, chaudière, vanne)
![Interconnexion, SSR](../images/bare_board/interconnect_ssr.png)

<!-- BEGIN interconnect_ssr -->

| ☐ | Étape | Net | Gardez une pointe sur | Touchez avec l'autre (la plus loin d'abord) | Ω |
|---|---|---|---|---|---|
| [x] | B5.7 | PUMP | J5.6 (14.3, 13.2) | R22.1 (53.4, 32.2), Q1.2 (49.0, 36.0) |  |
| [x] | B5.8 | BOIL | J5.7 (11.7, 15.8) | R23.1 (62.4, 32.2), Q2.2 (58.0, 36.0) |  |
| [x] | B5.9 | VALV | J5.8 (14.3, 15.8) | R24.1 (71.4, 32.2), Q3.2 (67.0, 36.0) |  |
| [x] | B5.10 | PUMP_SSR | TB2.2 (51.8, 46.0) | Q1.1 (49.0, 33.5) |  |
| [x] | B5.11 | BOIL_SSR | TB3.2 (60.8, 46.0) | Q2.1 (58.0, 33.5) |  |
| [x] | B5.12 | VALV_SSR | TB4.2 (69.8, 46.0) | Q3.1 (67.0, 33.5) |  |

<!-- END interconnect_ssr -->

### Bus I2C, interruption, niveau d'eau
![Interconnexion, I2C et niveau](../images/bare_board/interconnect_i2c_level.png)

<!-- BEGIN interconnect_i2c_level -->

| ☐ | Étape | Net | Gardez une pointe sur | Touchez avec l'autre (la plus loin d'abord) | Ω |
|---|---|---|---|---|---|
| [x] | B5.13 | SDA | J9.3 (11.9, 44.2) | J10.3 (55.0, 25.0), U4.4 (34.0, 16.4), J5.10 (14.3, 18.3), U5.4 (28.6, 36.0) |  |
| [x] | B5.14 | SCL | J9.4 (11.9, 46.7) | J10.2 (52.4, 25.0), U4.3 (31.4, 16.4), J5.12 (14.3, 20.9), U5.3 (26.0, 36.0) |  |
| [x] | B5.15 | INT | J5.14 (14.3, 23.4) | U4.5 (36.5, 16.4) |  |
| [x] | B5.16 | TRIG | J5.15 (11.7, 26.0) | J11.2 (64.0, 25.0) |  |
| [x] | B5.17 | ECHO | J5.16 (14.3, 26.0) | R64.1 (63.0, 20.2), R63.2 (60.0, 20.2) |  |
| [x] | B5.18 | ECHO_S | J11.3 (66.6, 25.0) | R63.1 (52.4, 20.2) |  |
| [x] | B5.19 | LVL_VCC | J11.1 (61.5, 25.0) | JP1.2 (61.6, 15.2), C14.1 (66.4, 29.8) |  |

<!-- END interconnect_i2c_level -->

### Pression, entrées analogiques, débitmètres
![Interconnexion, capteurs](../images/bare_board/interconnect_sensors.png)

<!-- BEGIN interconnect_sensors -->

| ☐ | Étape | Net | Gardez une pointe sur | Touchez avec l'autre (la plus loin d'abord) | Ω |
|---|---|---|---|---|---|
| [x] | B5.20 | PRESS | J6.2 (18.3, 46.0) | R33.1 (25.9, 22.0) |  |
| [x] | B5.21 | A0 | U5.7 (36.2, 36.0) | R34.1 (28.9, 22.0), R33.2 (25.9, 29.6), C9.1 (25.7, 32.4) |  |
| [x] | B5.22 | A1 | U5.8 (38.8, 36.0) | R36.1 (34.9, 22.0), R35.2 (31.9, 29.6), C10.1 (32.0, 32.4) |  |
| [x] | B5.23 | A2_IN | J12.5 (78.1, 21.1) | R65.1 (37.8, 22.0) |  |
| [x] | B5.24 | A2 | U5.9 (41.3, 36.0) | R65.2 (37.8, 29.6), C15.1 (38.4, 32.4) |  |
| [x] | B5.25 | A3_IN | J12.2 (78.1, 18.5) | R66.1 (19.9, 22.0) |  |
| [x] | B5.26 | A3 | U5.10 (43.8, 36.0) | R67.1 (22.9, 22.0), C16.1 (19.3, 32.4), R66.2 (19.9, 29.6) |  |
| [x] | B5.27 | FIN | J5.18 (14.3, 28.5) | J7.2 (29.0, 46.0) |  |
| [x] | B5.28 | FOUT | J5.20 (14.3, 31.0) | J8.2 (40.3, 46.0) |  |

<!-- END interconnect_sensors -->

### Start, select, vapeur et ON/OFF
![Interconnexion, commandes](../images/bare_board/interconnect_controls.png)

<!-- BEGIN interconnect_controls -->

| ☐ | Étape | Net | Gardez une pointe sur | Touchez avec l'autre (la plus loin d'abord) | Ω |
|---|---|---|---|---|---|
| [x] | B5.29 | TB6_SIG | TB6.1 (90.2, 13.5) | R27.1 (76.7, 4.0) |  |
| [x] | B5.30 | P0_0 | U4.11 (51.8, 16.4) | R27.2 (84.3, 4.0), R28.1 (76.7, 7.4) |  |
| [x] | B5.31 | TB7_SIG | TB7.1 (90.2, 59.0) | R29.1 (89.2, 48.5) |  |
| [x] | B5.32 | P0_1 | U4.12 (51.8, 3.7) | R29.2 (96.8, 48.5), R30.1 (89.2, 51.9) |  |
| [x] | B5.33 | TB8_SIG | TB8.1 (90.2, 43.8) | R31.1 (89.2, 33.3) |  |
| [x] | B5.34 | P0_2 | U4.13 (49.2, 3.7) | R31.2 (96.8, 33.3), R32.1 (89.2, 36.7) |  |
| [x] | B5.35 | TB5_SIG | TB5.1 (90.2, 28.7) | R25.1 (89.2, 18.2) |  |
| [x] | B5.36 | P0_3 | U4.14 (46.7, 3.7) | R25.2 (96.8, 18.2), R26.1 (89.2, 21.5), C11.1 (85.4, 10.0) |  |

<!-- END interconnect_controls -->

### Entrées de réserve J13 à J15
![Interconnexion, entrées de réserve](../images/bare_board/interconnect_spare_in.png)

<!-- BEGIN interconnect_spare_in -->

| ☐ | Étape | Net | Gardez une pointe sur | Touchez avec l'autre (la plus loin d'abord) | Ω |
|---|---|---|---|---|---|
| [x] | B5.37 | J13_SIG | J13.2 (23.8, 66.0) | R38.1 (23.8, 51.8), R37.2 (20.8, 59.4) |  |
| [x] | B5.38 | P0_4 | U4.15 (44.1, 3.7) | R38.2 (23.8, 59.4), R39.1 (26.8, 51.8) |  |
| [x] | B5.39 | J14_SIG | J14.2 (37.0, 66.0) | R41.1 (37.0, 51.8), R40.2 (34.0, 59.4) |  |
| [x] | B5.40 | P0_5 | U4.16 (41.6, 3.7) | R41.2 (37.0, 59.4), R42.1 (40.0, 51.8) |  |
| [x] | B5.41 | J15_SIG | J15.2 (49.0, 66.0) | R43.1 (47.5, 51.8) |  |
| [x] | B5.42 | P0_6 | U4.17 (39.0, 3.7) | R43.2 (47.5, 59.4), R44.1 (50.5, 51.8) |  |

<!-- END interconnect_spare_in -->

### Sorties de réserve TB9 et TB10
![Interconnexion, sorties de réserve](../images/bare_board/interconnect_spare_out.png)

<!-- BEGIN interconnect_spare_out -->

| ☐ | Étape | Net | Gardez une pointe sur | Touchez avec l'autre (la plus loin d'abord) | Ω |
|---|---|---|---|---|---|
| [x] | B5.43 | P1_1 | U4.8 (44.1, 16.4) | R45.1 (62.9, 51.8) |  |
| [x] | B5.44 | TB9_B | Q4.2 (57.5, 56.3) | R46.1 (65.9, 51.8), R45.2 (62.9, 59.4) |  |
| [x] | B5.45 | TB9_OUT | TB9.2 (64.2, 66.0) | Q4.1 (57.5, 53.8), D2.2 (68.9, 59.4) |  |
| [x] | B5.46 | P1_2 | U4.9 (46.7, 16.4) | R47.1 (79.9, 51.8) |  |
| [x] | B5.47 | TB10_B | Q5.2 (74.5, 56.3) | R48.1 (82.9, 51.8), R47.2 (79.9, 59.4) |  |
| [x] | B5.48 | TB10_OUT | TB10.2 (81.2, 66.0) | Q5.1 (74.5, 53.8), D3.2 (85.9, 59.4) |  |

<!-- END interconnect_spare_out -->

### Broches libres sur J12
![Interconnexion, J12, première moitié](../images/bare_board/interconnect_j12_a.png)

<!-- BEGIN interconnect_j12_a -->

| ☐ | Étape | Net | Gardez une pointe sur | Touchez avec l'autre (la plus loin d'abord) | Ω |
|---|---|---|---|---|---|
| [x] | B5.49 | J12_P0_7 | J12.8 (78.1, 23.6) | R49.1 (20.2, 6.3) |  |
| [x] | B5.50 | P0_7 | U4.18 (36.5, 3.7) | R49.2 (20.2, 13.9), R50.1 (23.1, 6.3) |  |
| [x] | B5.51 | J12_P1_0 | J12.11 (78.1, 26.1) | R51.1 (26.0, 6.3) |  |
| [x] | B5.52 | P1_0 | U4.7 (41.6, 16.4) | R52.1 (28.9, 6.3), R51.2 (26.0, 13.9) |  |
| [x] | B5.53 | J12_P1_3 | J12.14 (78.1, 28.7) | R53.1 (31.8, 6.3) |  |
| [x] | B5.54 | P1_3 | U4.10 (49.2, 16.4) | R54.1 (34.7, 6.3), R53.2 (31.8, 13.9) |  |
| [x] | B5.55 | J12_P1_4 | J12.17 (78.1, 31.2) | R55.1 (37.6, 6.3) |  |
| [x] | B5.56 | P1_4 | U4.19 (34.0, 3.7) | R55.2 (37.6, 13.9), R56.1 (40.5, 6.3) |  |

<!-- END interconnect_j12_a -->

![Interconnexion, J12, seconde moitié](../images/bare_board/interconnect_j12_b.png)

<!-- BEGIN interconnect_j12_b -->

| ☐ | Étape | Net | Gardez une pointe sur | Touchez avec l'autre (la plus loin d'abord) | Ω |
|---|---|---|---|---|---|
| [x] | B5.57 | J12_P1_5 | J12.20 (78.1, 33.8) | R57.1 (43.4, 6.3) |  |
| [x] | B5.58 | P1_5 | U4.20 (31.4, 3.7) | R57.2 (43.4, 13.9), R58.1 (46.3, 6.3) |  |
| [x] | B5.59 | J12_P1_6 | J12.23 (78.1, 36.3) | R59.1 (49.2, 6.3) |  |
| [x] | B5.60 | P1_6 | U4.21 (28.9, 3.7) | R60.1 (52.1, 6.3), R59.2 (49.2, 13.9) |  |
| [x] | B5.61 | J12_P1_7 | J12.26 (78.1, 38.8) | R61.1 (55.0, 6.3) |  |
| [x] | B5.62 | P1_7 | U4.22 (26.3, 3.7) | R62.1 (57.9, 6.3), R61.2 (55.0, 13.9) |  |

<!-- END interconnect_j12_b -->

**POINT DE CONTRÔLE B4 / B5 :** chaque ligne sonne. Une ligne muette sur un net dont vous avez besoin : prenez une autre carte.

---

## Phase B6 : isolement

Mode **Ω, calibre le plus élevé**. *Attendu : **OL** partout.* Sur les longues listes, vous pouvez aller plus vite en BEEP : il trouve un vrai pont, mais pas une fuite de quelques kΩ.

### Chaque net par rapport aux alimentations
Le cuivre de GND entoure chaque pastille et chaque piste sur les deux faces : un court-circuit vers GND est le défaut le plus probable. Gardez une pointe sur le rail et promenez l'autre sur les pastilles listées, une par net. Pour le +5V et le 3V3P, seuls les nets qui passent à moins de 0.5 mm du rail sont listés.

**Porteuse**

<!-- BEGIN carrier_sweep -->

| ☐ | Étape | Gardez une pointe sur | Promenez l'autre sur | Valeur |
|---|---|---|---|---|
| [x] | B6.1 | TP3 (25.0, 58.0) = GND | **U1:** 1–11, 15–23; **J4:** 6–8, 10, 12, 15, 16, 18, 20; **J1:** 4–6; **J3:** 1, 2; **J2:** 3, 8 (36 nets) |  |
| [x] | B6.2 | TP1 (25.0, 50.0) = +5V | **J4:** 6, 10, 14, 18, 20; **U1:** 6, 8, 9, 16; **J1:** 5, 6 (11 nets) |  |
| [x] | B6.3 | TP2 (25.0, 54.0) = 3V3P | **U1:** 3, 11, 17, 18; **J4:** 10, 20; J3.1, J1.4 (8 nets) |  |

<!-- END carrier_sweep -->

**Interconnexion**

<!-- BEGIN interconnect_sweep -->

| ☐ | Étape | Gardez une pointe sur | Promenez l'autre sur | Valeur |
|---|---|---|---|---|
| [x] | B6.19 | TB1.2 (9.8, 54.8) = GND | **U4:** 3–22; **J12:** 2, 5, 8, 11, 14, 17, 20, 23, 26; **J5:** 6–8, 15, 16, 18, 20; **U5:** 6–10; **Q5:** 1, 2; **Q4:** 1, 2; TB8.1, TB7.1, TB6.1, TB5.1, TB4.2, TB3.2, TB2.2, J6.2, J15.2, J14.2, J13.2, J11.3 (57 nets) |  |
| [x] | B6.20 | TB1.1 (9.8, 52.2) = +5V | **U4:** 4–11, 15, 16; **J5:** 16, 20; TB9.2, TB4.2, TB3.2, TB2.2, J14.2, J13.2, J12.5 (19 nets) |  |
| [x] | B6.21 | J9.1 (11.9, 39.1) = 3V3P | **U4:** 3, 4, 7, 10, 12, 13, 15–17, 19–22; **J12:** 5, 8, 11, 14, 23, 26; **J5:** 6, 8, 16, 20; TB6.1, TB2.2, J15.2, J11.3 (27 nets) |  |

<!-- END interconnect_sweep -->

### Nets côte à côte sur une grande longueur
Pistes à moins de 0.5 mm l'une de l'autre sur au moins 5 mm. Le plus petit écart commandé est de 0.30 mm sur la porteuse et de 0.25 mm sur l'interconnexion.

**Porteuse**

<!-- BEGIN carrier_close -->

| ☐ | Étape | Nets | Pointes | Écart | Côte à côte sur | Valeur |
|---|---|---|---|---|---|---|
| [x] | B6.4 | ECHO_IO / SCL_IO | U1.2 (6.8, 33.8) – U1.18 (13.1, 33.8) | 0.30 mm | 25 mm |  |
| [x] | B6.5 | MAX_CS / SDA_IO | U1.15 (5.5, 33.8) – U1.17 (10.6, 33.8) | 0.30 mm | 20 mm |  |
| [x] | B6.6 | SCK / SDA_IO | J2.4 (44.0, 42.0) – R15.2 (47.8, 50.3) | 0.30 mm | 17 mm |  |
| [x] | B6.7 | ECHO_IO / FOUT_IO | U1.2 (6.8, 33.8) – U1.16 (8.1, 33.8) | 0.30 mm | 16 mm |  |
| [x] | B6.8 | MISO / SCK | J2.5 (41.4, 42.0) – J2.4 (44.0, 42.0) | 0.30 mm | 13 mm |  |
| [x] | B6.9 | INT / RES | U1.3 (9.3, 33.8) – J1.4 (15.0, 45.5) | 0.35 mm | 12 mm |  |
| [x] | B6.10 | MAX_CS / RES_IO | U1.15 (5.5, 33.8) – U1.7 (19.5, 33.8) | 0.30 mm | 11 mm |  |
| [x] | B6.11 | SCK / SCK_LCD | R17.2 (25.4, 22.6) – J1.6 (12.5, 45.5) | 0.35 mm | 9 mm |  |
| [x] | B6.12 | BOIL_IO / MOSI | U1.9 (16.9, 16.0) – U1.21 (18.2, 16.0) | 0.30 mm | 8 mm |  |
| [x] | B6.13 | ECHO / VALV | J4.16 (35.3, 4.2) – J4.8 (25.2, 4.2) | 0.30 mm | 7 mm |  |
| [x] | B6.14 | INT / PUMP | J4.14 (32.8, 4.2) – J4.6 (22.7, 4.2) | 0.31 mm | 6 mm |  |
| [x] | B6.15 | MAX_CS / TRIG_IO | U1.15 (5.5, 33.8) – U1.1 (4.2, 33.8) | 0.34 mm | 6 mm |  |
| [x] | B6.16 | RES / SCK_LCD | J1.4 (15.0, 45.5) – J1.6 (12.5, 45.5) | 0.31 mm | 6 mm |  |
| [x] | B6.17 | INT / SCL_IO | U1.3 (9.3, 33.8) – U1.18 (13.1, 33.8) | 0.31 mm | 5 mm |  |
| [x] | B6.18 | ECHO / TRIG | J4.16 (35.3, 4.2) – J4.15 (35.3, 6.8) | 0.30 mm | 5 mm |  |

<!-- END carrier_close -->

**Interconnexion**

<!-- BEGIN interconnect_close -->

| ☐ | Étape | Nets | Pointes | Écart | Côte à côte sur | Valeur |
|---|---|---|---|---|---|---|
| [x] | B6.22 | J12_P0_7 / J12_P1_0 | J12.8 (78.1, 23.6) – J12.11 (78.1, 26.1) | 0.25 mm | 41 mm |  |
| [x] | B6.23 | J12_P1_5 / P0_3 | J12.20 (78.1, 33.8) – R26.1 (89.2, 21.5) | 0.25 mm | 30 mm |  |
| [x] | B6.24 | J12_P1_4 / J12_P1_5 | J12.17 (78.1, 31.2) – J12.20 (78.1, 33.8) | 0.25 mm | 28 mm |  |
| [x] | B6.25 | SDA / VALV | J5.10 (14.3, 18.3) – J5.8 (14.3, 15.8) | 0.25 mm | 28 mm |  |
| [x] | B6.26 | SCL / SDA | U4.3 (31.4, 16.4) – U4.4 (34.0, 16.4) | 0.25 mm | 27 mm |  |
| [x] | B6.27 | PUMP / SCL | R22.1 (53.4, 32.2) – J10.2 (52.4, 25.0) | 0.25 mm | 22 mm |  |
| [x] | B6.28 | J12_P1_0 / P1_6 | J12.11 (78.1, 26.1) – R59.2 (49.2, 13.9) | 0.28 mm | 20 mm |  |
| [x] | B6.29 | BOIL / VALV | J5.7 (11.7, 15.8) – J5.8 (14.3, 15.8) | 0.25 mm | 18 mm |  |
| [x] | B6.30 | ECHO / TRIG | J5.16 (14.3, 26.0) – J5.15 (11.7, 26.0) | 0.25 mm | 16 mm |  |
| [x] | B6.31 | J12_P1_6 / J12_P1_7 | J12.23 (78.1, 36.3) – J12.26 (78.1, 38.8) | 0.25 mm | 14 mm |  |
| [x] | B6.32 | P0_5 / P1_0 | U4.16 (41.6, 3.7) – U4.7 (41.6, 16.4) | 0.25 mm | 13 mm |  |
| [x] | B6.33 | J12_P1_6 / P0_3 | J12.23 (78.1, 36.3) – R26.1 (89.2, 21.5) | 0.25 mm | 12 mm |  |
| [x] | B6.34 | P0_4 / P1_0 | U4.15 (44.1, 3.7) – U4.7 (41.6, 16.4) | 0.28 mm | 12 mm |  |
| [x] | B6.35 | P0_2 / P0_6 | U4.13 (49.2, 3.7) – U4.17 (39.0, 3.7) | 0.29 mm | 11 mm |  |
| [x] | B6.36 | PUMP / VALV | J5.6 (14.3, 13.2) – J5.8 (14.3, 15.8) | 0.25 mm | 11 mm |  |
| [x] | B6.37 | A3_IN / P0_4 | J12.2 (78.1, 18.5) – U4.15 (44.1, 3.7) | 0.25 mm | 9 mm |  |
| [x] | B6.38 | J12_P1_3 / P0_5 | J12.14 (78.1, 28.7) – U4.16 (41.6, 3.7) | 0.44 mm | 8 mm |  |
| [x] | B6.39 | ECHO_S / TRIG | J11.3 (66.6, 25.0) – J11.2 (64.0, 25.0) | 0.25 mm | 8 mm |  |
| [x] | B6.40 | J12_P1_0 / J12_P1_7 | J12.11 (78.1, 26.1) – J12.26 (78.1, 38.8) | 0.25 mm | 8 mm |  |
| [x] | B6.41 | A2_IN / P1_2 | J12.5 (78.1, 21.1) – R47.1 (79.9, 51.8) | 0.25 mm | 8 mm |  |
| [x] | B6.42 | P0_6 / P1_2 | U4.17 (39.0, 3.7) – U4.9 (46.7, 16.4) | 0.25 mm | 8 mm |  |
| [x] | B6.43 | J12_P1_3 / P1_2 | J12.14 (78.1, 28.7) – R47.1 (79.9, 51.8) | 0.28 mm | 7 mm |  |
| [x] | B6.44 | P1_2 / SCL | U4.9 (46.7, 16.4) – J10.2 (52.4, 25.0) | 0.25 mm | 7 mm |  |
| [x] | B6.45 | A2_IN / ECHO_S | J12.5 (78.1, 21.1) – J11.3 (66.6, 25.0) | 0.25 mm | 6 mm |  |
| [x] | B6.46 | FOUT / SCL | J5.20 (14.3, 31.0) – J5.12 (14.3, 20.9) | 0.27 mm | 6 mm |  |
| [x] | B6.47 | BOIL_SSR / P1_1 | TB3.2 (60.8, 46.0) – R45.1 (62.9, 51.8) | 0.46 mm | 6 mm |  |
| [x] | B6.48 | A0 / A3 | U5.7 (36.2, 36.0) – U5.10 (43.8, 36.0) | 0.27 mm | 6 mm |  |
| [x] | B6.49 | A3 / SCL | R67.1 (22.9, 22.0) – J5.12 (14.3, 20.9) | 0.26 mm | 6 mm |  |
| [x] | B6.50 | P1_5 / P1_6 | U4.20 (31.4, 3.7) – U4.21 (28.9, 3.7) | 0.26 mm | 5 mm |  |

<!-- END interconnect_close -->

### Pastilles voisines
Les pastilles de U1 sont les plus serrées des deux cartes. Les paires déjà testées avec une alimentation ne sont pas répétées.

<!-- BEGIN fine_pitch -->

| ☐ | Étape | Carte | Pastilles | Une pointe sur chacune de deux voisines | Écart | Valeur |
|---|---|---|---|---|---|---|
| [x] | B6.51 | porteuse | U1, bord arrière, depuis la gauche | 14 – 13 – 12 – 11 – 23 – 10 – 22 – 9 – 21 – 8 | 0.47 mm |  |
| [x] | B6.52 | porteuse | U1, bord avant, depuis la gauche | 1 – 15 – 2 – 16 – 3 – 17 – 4 – 18 – 5 – 19 – 6 – 20 – 7 | 0.47 mm |  |
| [x] | B6.53 | porteuse | J4 | 6–8, 7–8, 8–10, 10–12, 12–14, 14–16, 15–16, 16–18, 18–20 | 0.84 mm |  |
| [x] | B6.54 | interconnexion | J5 | 6–8, 7–8, 8–10, 10–12, 12–14, 14–16, 15–16, 16–18, 18–20 | 0.84 mm |  |
| [x] | B6.55 | interconnexion | U4 | 3–4, 4–5, 5–6, 6–7, 7–8, 8–9, 9–10, 10–11, 12–13, 13–14, 14–15, 15–16, 16–17, 17–18, 18–19, 19–20, 20–21, 21–22 | 0.84 mm |  |
| [x] | B6.56 | interconnexion | U5 | 3–4, 6–7, 7–8, 8–9, 9–10 | 0.84 mm |  |

<!-- END fine_pitch -->

**POINT DE CONTRÔLE B6 :** OL partout.

---

## Phase B7 : les deux cartes ensemble

La nappe ne se branche pas sur des cartes nues : il faut les connecteurs J4 et J5. Ce qui se vérifie dès maintenant, c'est que les deux bouts concordent. Le script a comparé les 20 nets de J4 et J5 dans les fichiers de conception : ils sont identiques, broche par broche.

- [ ] **B7.1** Porteuse, noms imprimés à J4 : la ligne du bas porte les broches impaires 1 à 19, celle du haut les paires 2 à 20, de gauche à droite. Ils correspondent au tableau.
- [ ] **B7.2** Interconnexion, noms imprimés à J5 : une ligne par paire, broche impaire à gauche, paire à droite, 1 / 2 en haut. Ils correspondent au tableau.
- [ ] **B7.3** La broche 1 est la pastille carrée sur les deux cartes : J4.1 à (17.6, 6.8), J5.1 à (11.7, 8.2). L'encoche imprimée est du côté de la rangée impaire sur les deux : vers l'avant à J4, vers la gauche à J5.
- [ ] **B7.4** La nappe, si vous l'avez : 20 fils, 19 pas = ______ mm. *Attendu 24.1 mm (pas de 1.27).* Ne la sertissez pas encore.

Le tableau servira aussi plus tard, nappe branchée : chaque ligne sonnera alors du point de la porteuse au point de l'interconnexion (test_plan.fr.md, 2.13 et 4.1).

<!-- BEGIN ribbon -->

| Broche | Net sur les deux cartes | Point suivant, porteuse | Point suivant, interconnexion |
|---|---|---|---|
| 1 | +5V | TP1 (25.0, 50.0) | TB1.1 (9.8, 52.2) |
| 2 | +5V | TP1 (25.0, 50.0) | TB1.1 (9.8, 52.2) |
| 3 | +5V | TP1 (25.0, 50.0) | TB1.1 (9.8, 52.2) |
| 4 | GND | TP3 (25.0, 58.0) | TB1.2 (9.8, 54.8) |
| 5 | GND | TP3 (25.0, 58.0) | TB1.2 (9.8, 54.8) |
| 6 | PUMP | R1.1 (31.6, 15.0) | Q1.2 (49.0, 36.0) |
| 7 | BOIL | R2.1 (34.7, 15.0) | Q2.2 (58.0, 36.0) |
| 8 | VALV | R3.1 (37.8, 15.0) | Q3.2 (67.0, 36.0) |
| 9 | GND | TP3 (25.0, 58.0) | TB1.2 (9.8, 54.8) |
| 10 | SDA | R20.1 (40.9, 15.0) | J9.3 (11.9, 44.2) |
| 11 | GND | TP3 (25.0, 58.0) | TB1.2 (9.8, 54.8) |
| 12 | SCL | R21.1 (44.0, 15.0) | J9.4 (11.9, 46.7) |
| 13 | GND | TP3 (25.0, 58.0) | TB1.2 (9.8, 54.8) |
| 14 | INT | U1.3 (9.3, 33.8) | U4.5 (36.5, 16.4) |
| 15 | TRIG | R13.1 (48.9, 26.2) | J11.2 (64.0, 25.0) |
| 16 | ECHO | R14.1 (52.2, 26.2) | R63.2 (60.0, 20.2) |
| 17 | 3V3P | TP2 (25.0, 54.0) | J9.1 (11.9, 39.1) |
| 18 | FIN | R7.1 (32.4, 26.2) | J7.2 (29.0, 46.0) |
| 19 | GND | TP3 (25.0, 58.0) | TB1.2 (9.8, 54.8) |
| 20 | FOUT | R10.1 (42.3, 26.2) | J8.2 (40.3, 46.0) |

<!-- END ribbon -->

---

## Phase B8 : résultat et suite

- [ ] **B8.1** Porteuse retenue : n° ______. Tous les points de contrôle passés : ______. Réserve : n° ______.
- [ ] **B8.2** Interconnexion retenue : n° ______. Tous les points de contrôle passés : ______. Réserve : n° ______.
- [ ] **B8.3** Sur chaque carte de réserve, au moins B1.4, la phase B3 et la ligne GND de B6 (B6.1 ou B6.19). Notez sur papier : cette page garde un seul jeu de valeurs. « Exporter les résultats » l'enregistre avant « Tout effacer ».
- [ ] **B8.4** Cartes remises dans un sachet fermé, au sec, à l'abri des doigts, jusqu'à l'arrivée des composants.

**Avant la première soudure :** la soudure pour électronique et un flux non corrosif ne sont dans aucune des commandes. La graisse à souder commandée est corrosive (H314) : jamais sur ces cartes.

**Si une ligne échoue**
1. Nettoyez les deux pastilles à l'alcool isopropylique, vérifiez les cordons, mesurez de nouveau.
2. Testez **la même ligne sur une deuxième carte**. Elle échoue aussi : c'est probablement une erreur de conception ou de fichier de fabrication, qui touche les cinq cartes. **Ne soudez rien**, notez l'étape et le net. Elle passe : c'est un défaut de cette seule carte, prenez-en une autre.
3. Photographiez les deux faces autour des pastilles de la ligne, et notez l'étape, le net et la valeur. PCBWay en a besoin pour une réclamation, et la carte ne doit pas avoir été soudée.

**Ce qu'un multimètre ne voit pas :** une piste presque coupée qui conduit encore, un écart plus mince que commandé qui isole encore, une paroi de trou fragile qui cassera à la chaleur du fer, et un défaut qui n'apparaît que sous courant. Les cartes n'ont que deux couches, l'œil complète donc le multimètre : suivez la piste du regard quand une valeur est douteuse.

**Ce qui attend les composants**

| Impossible à tester sur des cartes nues | Où |
|---|---|
| Valeurs et sens des composants, ordre des pattes des transistors, sertissage de la nappe | [test_plan.fr.md](test_plan.fr.md), phase 2 |
| Ponts diviseurs, résistances de rappel, JP1, étages à transistor, régulateur 3.3 V | phase 3 |
| Alimentation par la nappe, les 23 pastilles du XIAO, les modules | phase 4 |
| I2C, entrées, sorties, capteurs, écran | phase 5 |
| Tout ce qui touche au 230 V | phase 6 |

**Reprenez test_plan.fr.md à sa phase 0, puis à la phase 2.** De sa phase 1, il ne reste que deux étapes : 1.3 pour les modules que vous n'aviez pas, et 1.21 avec les connecteurs de nappe en main. R9 se soude en 1 kΩ et R64 ne se monte pas : ce plan-là le rappelle au bon moment, et cela ne change rien ici. R4 et R8 existent sur la porteuse (encodeur et débit In) ; l'étage de rétroéclairage optionnel qui portait autrefois ces noms n'est pas sur la carte.

---

## Annexe (facultative) : l'extension d'E/S seule, sur une plaque d'essai

Utile maintenant seulement si vous voulez savoir tôt si l'extension fonctionne, par exemple pour la renvoyer à temps. Sinon, la page de test s'en charge à la phase 5 de test_plan.fr.md. Il faut le XIAO, un câble USB et une plaque d'essai.

Le programme de test des cartes ne convient pas : il utilise les GPIO 40 et 41, qui sont des demi-trous impossibles à enficher sur une plaque d'essai. `test_expander/` est un petit programme à part, qui utilise D4 (SDA) et D5 (SCL).

- [ ] **B9.1** Extension : soudez les deux barrettes de 11 broches dans les deux rangées **extérieures**. C'est la soudure définitive, la même qu'à l'étape 2.9 de test_plan.fr.md. Avant de mettre sous tension : VIN – GND = ______ Ω, *pas un court-circuit*.
- [ ] **B9.2** XIAO : **aucune barrette soudée.** Accrochez des grippe-fils, ou posez une barrette de la plaque d'essai légèrement en biais dans ses trous ronds, pour 3V3, GND, D4 et D5 seulement. Le contact est médiocre : ne bougez rien pendant l'essai.
- [ ] **B9.3** Quatre fils, USB débranché : 3V3 – VIN, GND – GND, D4 – SDA, D5 – SCL. **Jamais la broche 5V.** Les résistances de rappel sont sur le module.
- [ ] **B9.4** Flashez `test_expander/` (`pio run -t upload` depuis ce dossier) et ouvrez le moniteur série à 115200. Il écrit les adresses I2C trouvées. *Attendu : 0x58, identifiant de puce 0x23.*
- [ ] **B9.5** Sorties : tapez `o`. Chaque broche passe à l'état haut à son tour pendant 2 s, et son nom s'affiche. V DC entre la broche et GND : *environ 3.3 V sur cette broche, 0 V sur les autres*. Broches en défaut : ______.
- [ ] **B9.6** Entrées : tapez `i`. Rien n'est branché sur les broches, elles lisent donc n'importe quoi. Reliez une broche à GND avec un fil, puis à 3V3 : le programme écrit 0, puis 1, pour cette broche. Faites-le pour les 16 broches. **Retirez le fil avant de retaper `o` :** une sortie reliée à GND est un court-circuit. Broches en défaut : ______.

Ce programme a été compilé, pas essayé sur du matériel.
