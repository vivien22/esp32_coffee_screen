# Plan de montage des deux cartes, sans les spares

Écrit le 2026-12-31, les cartes nues et les composants étant arrivés. En français seulement (document personnel). Rien n'a encore été essayé sur les vraies cartes.

**Comment s'en servir.** Ce plan donne l'**ordre de soudure**. Les mesures sont celles du [plan de test](test_plan.fr.md) : les renvois « test 3.5 » pointent vers ses étapes. **Quand une valeur diffère entre les deux, celle d'ici compte** : l'autre plan suppose toutes les pièces montées, et son ordre met des pièces hautes avant les résistances.

**Choix retenus**
- **Spares non soudés** : entrées J13 à J15, sorties TB9 / TB10, J12 et les entrées ADC A2 / A3, avec leurs composants. Ils sont tous sur l'interconnexion ; la porteuse se monte en entier. On peut les ajouter plus tard (phase M8).
- **Niveau d'eau : I2C ou Trig/Echo au choix.** J10 et J11 sont soudés tous les deux, avec R63, C14 et JP1 sur 3.3 V. On change en déplaçant la fiche, sans rien ressouder sur la carte (phase M6).
- **R9 = 1 kΩ**, et non 4.7 kΩ comme dans KiCad (décision du 2026-12-21).
- **R64 reste vide** : elle ne sert qu'avec un capteur 5 V.

**L'ordre en bref**

| Phase | Quoi | Condition pour continuer |
|---|---|---|
| M0 | Trier, mesurer, préparer les modules et les supports | brochage des transistors connu, XIAO testé seul |
| M1 | Interconnexion, blocs I1 à I6 | les trois étages SSR commutent |
| M2 | Porteuse sans le XIAO, blocs P1 à P4 | TP2 entre 3.235 et 3.365 V |
| M3 | Les deux cartes reliées par la nappe, sans XIAO ni module | les 23 pastilles du XIAO ont la bonne tension |
| M4 | XIAO, puis C7 et C8 | USB seul, puis 5 V seul, corrects |
| M5 | Modules, un par un | 3V3P stable |
| M6 | Module de niveau d'eau | distance lue, ou 0x57 vu |
| M7 | Mise en boîtier, puis phase 6 du plan de test | |
| M8 | Spares, plus tard | |

---

## Phase M0 : avant de souder

**À avoir, et qui n'est dans aucune commande**
- [ ] **M0.1** Soudure **pour électronique**, 0.5 à 0.8 mm, et flux **no-clean ou RMA**. **La graisse à souder commandée est corrosive (H314) : jamais sur ces cartes.**
- [ ] **M0.2** Alcool isopropylique, tresse à dessouder, gaine thermo, pince coupante, loupe, support de carte. Panne fine, et une plus large pour les pastilles GND.
- [ ] **M0.3** Matériel de test : source 5 V, **deux 33 Ω en série (66 Ω)** comme limiteur, 470 Ω, 10 kΩ, fiche XH 2 broches pour TB1, pile 1.5 V, fusible 500 mA, **puis 1 A à partir de M4.8** (test 0.1 à 0.5).

**Deux pièces à ne pas prendre trop vite**
- [x] **M0.4 XIAO.** Une fois soudé à plat, il ne se retire plus. D'après nos notes, il n'y en a qu'un, et c'est la passerelle Wi-Fi actuelle de la machine : faites d'abord l'étape A de `mise_en_route_esp32_fr.html` (dépôt `coffee_screen`, dossier `docs`). Il n'est soudé qu'en M4. **Fait le 2027-01-02 : le NANO est la passerelle dans la machine (R4 relié, −61 dBm), mémoire du XIAO et réglages du R4 sauvegardés. Café avec le NANO pas encore fait.**
- [ ] **M0.5 MAX31865.** On retire ses borniers. Vérifiez que ce n'est pas celui qui travaille aujourd'hui dans la machine.

**Trier et mesurer**
- [ ] **M0.6** Toutes les résistances au multimètre, pas aux anneaux. R33 à R36 : même calibre, même séance, étiquetées et notées dans `test/src/board_config.h` (test 2.1, 2.2). Mettez une **1 kΩ dans le sachet R9**.
- [x] **M0.7** PN2222A (marquage CPN 2222A) : **E – B – C**, face plate vers soi, pattes en bas. Mesuré le 2026-12-31 au mode diode, 10 kΩ entre la base et la patte sous la pointe rouge : 0.826 V avec le rouge à droite, 1.577 V avec le rouge à gauche. Le collecteur est donc à droite.
- [x] **M0.8** 1N5819 au test diode : 0.227 V, OL en inverse. LD1117V33 (marquage LD33V) : languette reliée à la patte du milieu, bip. Mesuré le 2026-12-31 (test 2.3, 2.5).
- [ ] **M0.9** Tantales C6, C7, C13 : repérez le **+** sur le corps. Sans marque visible, ne les montez pas (test 2.6).
- [ ] **M0.10** Modules et câbles : ADS1115, MAX31865, AW9523, chaîne de l'écran, encodeur (test 2.7 à 2.11).
- [x] **M0.11** XIAO seul sur USB, antenne branchée, programme de test flashé, page ouverte (test 2.14). **Fait le 2027-01-02 : page ouverte, −26 dBm sur le répéteur, 3V3P et modules absents ; 5V, 3V3, D5, D8, D9 bons, valeurs non notées.**
- [ ] **M0.12** Essais à blanc sur les cartes nues, si ce n'est pas fait : phase B2 du [plan des cartes nues](bare_board_test_plan.fr.md). Présentez aussi U3 debout dans le boîtier, couvercle posé (environ 25 mm au-dessus du fond pour 28 mm, estimation). S'il faut l'incliner, pliez ses pattes avant de le souder.

**Couper les supports.** Trois barrettes femelles FIS BL1 20 Z, un contact perdu à chaque coupe. Il n'y a **pas de rechange en 11 ni en 10**.

| Barrette | Coupe | Pour |
|---|---|---|
| A | 11 + 1 perdu + 8 | U4 (une rangée) et J2 |
| B | 11 + 1 perdu + 8 de reste | U4 (l'autre rangée) |
| C | 10 + 1 perdu + 9 de reste | U5 |

- [ ] **M0.13** Tirez le contact sacrifié, sciez au milieu de son logement, limez. J1 est un support 2 x 4 à part : rien à couper.

**Préparer les modules.** Barrettes mâles **sous** le module, plastique contre lui, broches longues vers le bas, soudées par-dessus. Coupe des deux barrettes de 40 : la première en 11 + 11 + 8 + 4 + 4 ; dans la seconde, **gardez 3 x 10 pour J12** (spare), le reste sert à l'ADS1115.
- [ ] **M0.14** AW9523 : deux barrettes de 11 dans les rangées **extérieures**. La rangée juste à l'intérieur de P0_1 ... P1_7 est tout entière au VCC : n'y mettez rien (test 2.9).
- [ ] **M0.15** ADS1115 : une barrette de 10. Regardez si elle est déjà soudée, et dans quel sens.
- [ ] **M0.16** MAX31865 : vérifiez les deux cavaliers « 2 Wire » (test 2.8) **avant** de retirer les borniers. Puis une barrette de 8 dessous, et un connecteur XH coudé 2 broches dessus, dans les deux trous du milieu, pour la PT100 : écartez ses pattes de 0.5 mm chacune, ouverture du côté opposé à la barrette.
- [ ] **M0.17** Adaptateur FPC : barrette 2 x 4, seulement si le test 2.10 est bon.

---

## Phase M1 : carte d'interconnexion

Couleur = bloc de soudure. **Barré = spare, on ne soude pas.** Ne laissez pas de soudure dans ces trous.

![Interconnexion, blocs de soudure](../images/assembly/interconnect_blocks.png)

Pour les connecteurs, soudez une seule broche, vérifiez que la pièce est droite et plaquée, puis soudez le reste. Après chaque bloc : loupe, alcool, mesure **hors tension** sauf mention contraire.

### Bloc I1 : le cavalier JP1
- [x] **M1.1** Pontez à la soudure les pastilles **2-3** seulement (milieu et droite, côté « 3V3 »). **Jamais les trois** : cela mettrait 5 V sur le rail 3.3 V.
- [x] **M1.2** J11.1 – J9.1 = 0 Ω. J11.1 – TB1.1 = OL. J9.1 – TB1.1 = OL.

### Bloc I2 : les résistances

![Interconnexion, valeurs des résistances](../images/assembly/interconnect_resistors.png)

| ☐ | Étape | Valeur | Composants | Nombre |
|---|---|---|---|---|
| [x] | M1.3 | 1 kΩ | R25, R27, R29, R31 | 4 |
| [x] | M1.4 | 10 kΩ | R22, R23, R24, R26, R28, R30, R32, R33 (mesurée), R35 (mesurée), R63 | 10 |
| [x] | M1.5 | 12 kΩ | R34 (mesurée), R36 (mesurée) | 2 |

Mesures sur les pastilles, en Ω :

| ☐ | Étape | Pointes | Attendu | Valeur |
|---|---|---|---|---|
| [x] | M1.6 | TB1.1 – TB1.2 (+5V – GND) | **22.0 kΩ** (R35 + R36 ; l'autre plan dit 9.4) | 22 kΩ |
| [x] | M1.7 | J9.1 – TB1.2 (3V3P – GND) | OL | OL |
| [x] | M1.8 | J5.6, J5.7, J5.8 – GND | 10 kΩ chacune | 10 kΩ |
| [x] | M1.9 | J6.2 – GND | 22.0 kΩ | 22 kΩ |
| [x] | M1.10 | TB5.1, TB6.1, TB7.1, TB8.1 – J9.1 | 11.0 kΩ chacune | 10.92 kΩ |
| [x] | M1.11 | J11.3 – J5.16 | 10 kΩ (R63) | 10 kΩ |
| [x] | M1.12 | J5.16 – GND | OL (R64 vide) | OL |

### Bloc I3 : condensateurs et transistors

| ☐ | Étape | Composant | Sens |
|---|---|---|---|
| [x] | M1.13 | C9, C10, C11, C12, C14, C18 : 100 nF | aucun |
| [x] | M1.14 | C13 : 10 µF tantale | **+ à gauche**, pastille carrée |
| [x] | M1.15 | Q1, Q2, Q3 : PN2222A | **face plate vers la droite, à l'inverse du dessin imprimé** : C tombe dans la pastille carrée (en haut), E en bas (M0.7) |

- [x] **M1.16** DIODE, noir sur GND, rouge sur J5.6, J5.7, J5.8 : 0.55 à 0.75 V (estimation) **0.909 / 0.909 / 0.911 V** (2027-01-01), au-dessus de l'estimation : à confirmer par M1.31.
- [x] **M1.17** J9.1 – TB1.2 : monte jusqu'à OL. Une valeur qui reste près de 0 : C13 ou un pont de soudure.

### Bloc I4 : les connecteurs

| ☐ | Étape | Composants | Type | Ouverture |
|---|---|---|---|---|
| [x] | M1.18 | TB1 | XH 2 broches coudé | bord gauche |
| [x] | M1.19 | TB5, TB6, TB7, TB8 | XH 2 broches coudé | bord droit |
| [x] | M1.20 | TB2, TB3, TB4 | XH 2 broches droit | **côté des fentes vers le haut** de la carte |
| [x] | M1.21 | J6, J7, J8 | XH 3 broches droit | **côté des fentes vers le haut** de la carte |
| [x] | M1.22 | J9 (variateur) | PSS 254/4W coudé | bord gauche |
| [x] | M1.23 | **J10 (I2C) et J11 (niveau)** | PSS 254/4G droit | **languette de verrouillage du même côté sur les deux**, vers le bas de la carte |

**Le sens des connecteurs droits compte.**
- **XH droits :** le corps dépasse de 3.5 mm d'un côté des broches et de 2.5 mm de l'autre. Le grand côté va vers le bas de la carte. À l'envers, +5V et GND sont échangés sur J6 à J8 : le débitmètre Digmesa n'y survit pas.
- **J10 et J11 :** le contour imprimé est symétrique et ne montre pas le sens. S'ils sont montés tous les deux pareil, le même câble ira sur l'un et sur l'autre.

- [x] **M1.24** Refaites M1.6 et M1.7. Puis, pour J10 : J10.1 – J9.1, J10.2 – J5.12, J10.3 – J5.10, J10.4 – TB1.2 = 0 Ω chacune.

### Bloc I5 : les supports
- [x] **M1.25** U5 (1 x 10), puis U4 (deux fois 1 x 11). Enfichez le module dans ses supports pour les tenir d'équerre, soudez une broche à chaque bout, **retirez le module**, finissez.
- [x] **M1.26** BEEP : pas de pont entre broches voisines.

### Bloc I6 : les pièces hautes
- [x] **M1.27** J5 (nappe) : **encoche à gauche**, broche 1 en haut à gauche.
- [x] **M1.28** C17, 220 µF : **+ à gauche**, pastille carrée.
- [x] **M1.29** Ω TB1.1 – TB1.2 : monte lentement vers 22 kΩ. *Reste sous 1 kΩ : court-circuit, stop.*

### Sous tension, sans module
- [x] **M1.30** 5 V à travers les 66 Ω sur TB1 : TB1.1 – TB1.2 = ______ V, à moins de 0.05 V de la source. J9.1 = 0 V (test 3.2). **Mesuré le 2027-01-01, sans les 66 Ω : TB1 = 5.00 V ; J9.1 descend lentement vers 0 V.**
- [x] **M1.31** Étages SSR : test 3.8, lignes **TB2, TB3 et TB4 seulement**. Charge de 470 Ω : 0 V sans toucher, plus de 3.8 V en touchant ______ / ______ / ______. **Fait autrement le 2027-01-02, par la page de test du XIAO et sans charge : TB2, TB3 et TB4 passent de 0 à environ 5 V. Sous le courant réel : à voir avec les SSR.**
- [x] **M1.32** Sans les 66 Ω : J9.1 sous 0.1 V ; U5.8 = **2.73 V** ______ ; U5.7 = 0 V. Les autres lignes du test 3.9 ne s'appliquent pas. **Mesuré le 2027-01-01 : U5.8 = 2.71 V (calcul avec R35 / R36 mesurées : 2.73 V) ; J9.1 descend lentement vers 0 V ; U5.7 = 0 V.**

**POINT DE CONTRÔLE M1 :** trois étages corrects, 2.73 V sur U5.8. Coupez, rangez les modules.

---

## Phase M2 : carte porteuse, sans le XIAO

![Porteuse, blocs de soudure](../images/assembly/carrier_blocks.png)

### Bloc P1 : les résistances et les points de test

![Porteuse, valeurs des résistances](../images/assembly/carrier_resistors.png)

| ☐ | Étape | Valeur | Composants | Nombre |
|---|---|---|---|---|
| [x] | M2.1 | 1 kΩ | R1, R2, R3, R4, R5, **R9**, R12, R13, R14 | 9 |
| [x] | M2.2 | 4.7 kΩ | R6, R15, R16 | 3 |
| [x] | M2.3 | 10 kΩ | R7, R10, R19 | 3 |
| [x] | M2.4 | 18 kΩ | R8, R11 | 2 |
| [x] | M2.5 | 33 Ω | R17, R18 | 2 |
| [x] | M2.6 | 100 Ω | R20, R21 | 2 |

- [ ] **M2.7** TP1, TP2, TP3 : une petite boucle de patte coupée dans chacun, pour y accrocher une pince.
- [x] **M2.8** Le tableau complet du test 3.12, sur les pastilles nues. En particulier TP1 – J4.20 = **1.0 kΩ** (R9) : ______. Les valeurs sont inchangées. **Mesuré le 2027-01-02 : TP1 – J4.20 = 0.982 kΩ ; J4.18 – U1.8 et J4.20 – U1.16 = 8.33 kΩ (calcul : 8.4) ; les autres résistances du tableau sont bonnes, valeurs non notées.**
- [x] **M2.9** TP1 – TP3 = environ 15.4 kΩ (calculé) : ______. TP2 – TP3 = OL. TP1 – TP2 = OL. **Mesuré le 2027-01-02 : 15.27 kΩ, OL, OL.**

### Bloc P2 : diode et condensateurs

| ☐ | Étape | Composant | Sens |
|---|---|---|---|
| [ ] | M2.10 | D1 : 1N5819 | **bague vers l'avant**, côté XIAO, pastille carrée |
| [ ] | M2.11 | C2 : 100 nF ; C3, C4 : 1 nF ; C5 : 1 µF | aucun |
| [ ] | M2.12 | C6 : 10 µF tantale | **+ vers l'avant**, pastille carrée |

**Ne montez pas C7 et C8** : ils gêneraient le fer sur la rangée arrière du XIAO.

- [ ] **M2.13** DIODE, rouge TP1, noir U1.14 : 0.15 à 0.35 V (estimation) ______. En sens inverse : ne conduit pas.

### Bloc P3 : supports et connecteur bas

| ☐ | Étape | Composant | Sens |
|---|---|---|---|
| [ ] | M2.14 | J3 (encodeur) : PSS 254/4W coudé | ouverture vers l'avant |
| [ ] | M2.15 | J2 (MAX31865) : support 1 x 8 | broche 1 à droite |
| [ ] | M2.16 | J1 (écran) : support 2 x 4 | broche 1 en avant à droite |

### Bloc P4 : les pièces hautes

Avant de souder J4, posez J4 et le XIAO à blanc : votre panne doit atteindre les pastilles 8 et 11 du XIAO par-dessus J4. Il y a environ 5 mm entre les deux, et J4 fait 9 mm de haut.

| ☐ | Étape | Composant | Sens |
|---|---|---|---|
| [ ] | M2.17 | J4 (nappe) | **encoche vers l'avant**, côté XIAO |
| [ ] | M2.18 | C1 : 220 µF | **+ à gauche**, pastille carrée. Coupez ses pattes à ras : un plot du boîtier est juste dessous |
| [ ] | M2.19 | U3 : LD1117V33, **en dernier** | **languette vers le bord droit**. Elle est à 3.3 V : rien de métallique ne doit la toucher |

- [ ] **M2.20** Hors tension : TP1 – TP3, TP2 – TP3 et TP1 – TP2 pas en court-circuit (test 3.10).
- [ ] **M2.21** 5 V à travers les 66 Ω, + sur TP1, − sur TP3 : TP2 = ______ V, *3.1 à 3.37* (test 3.11).
- [ ] **M2.22** Sans les 66 Ω : TP2 = ______ V, ***3.235 à 3.365***. U3 reste froid. U1.12 = 0 V.

**POINT DE CONTRÔLE M2 :** TP2 dans la plage, R9 = 1 kΩ. Le XIAO est encore dans son sachet.

---

## Phase M3 : les deux cartes ensemble, sans XIAO ni module

- [ ] **M3.1** Nappe : mesurez d'abord la longueur voulue dans la machine. **Fil rouge = broche 1 aux deux bouts.** Les deux sorties sont différentes : à J4 la nappe part du côté opposé à l'encoche, à J5 du côté de l'encoche. Posez les deux fiches à blanc sur les cartes et marquez-les avant de presser.
- [ ] **M3.2** Test 2.13 : 1-1 à 20-20, aucun pont, surtout 3 – 4, 17 – 18 et 17 – 19. Une fiche à l'envers met le +5 V sur GND.
- [ ] **M3.3** Nappe branchée, hors tension, TB1.1 – TB1.2 : pas de court-circuit. Les résistances seules font environ 9 kΩ (l'autre plan dit 5.8) ; U3 en parallèle peut donner moins : ______.
- [ ] **M3.4** Mise sous tension **par TB1**, à travers les 66 Ω puis sans (test 4.2, 4.3).
- [ ] **M3.5** Courant total : ______ mA. *Attendu 5.5 à 10.5 mA environ ; plus de 30 mA : stop.*
- [x] **M3.6 Test 4.5, les 23 pastilles du XIAO. Le plus important de tous.** Aucune ne dépasse 3.4 V, sauf la 14. Toutes les valeurs du tableau restent valables. **Fait le 2027-01-02 : les 23 pastilles sont bonnes, valeurs non notées.**
- [x] **M3.7** Commandes SSR à travers la nappe (test 4.6). **Fait le 2027-01-02 avec M1.31.**
- [x] **M3.8** Connecteurs (test 4.7), **sans** les lignes TB9, TB10, J12, J13, J14 et J15. J11.1 = **3.3 V** : 5 V ici veut dire JP1 faux, stop. Les pastilles vides de J12, J13, J14, TB9 et TB10 portent quand même le 5 V : attention à la pointe. **Fait le 2027-01-02 : tous les connecteurs sont bons, valeurs non notées.**

**POINT DE CONTRÔLE M3 :** M3.6 sans aucune exception. Sinon, on ne soude pas le XIAO.

---

## Phase M4 : le XIAO

Bloc P5 sur l'image : le XIAO (M4.1 à M4.5). Bloc P6 : C7 et C8 (M4.6).

- [x] **M4.1** M0.4 et M0.11 faits. Tout débranché : nappe, USB, 5 V. Antenne retirée. **Aucune barrette sur le XIAO.** USB-C vers le bord gauche.
- [x] **M4.2** Nettoyez, mettez du flux sur les deux rangées. Étamez **une seule** pastille de coin, la **8** (en haut à droite, « 44 FIN »).
- [x] **M4.3** Refondez-la en plaquant le module. Vérifiez l'alignement des 23 pastilles. Pointez le coin opposé, la **1** (en bas à gauche, « 1 TRIG »). Vérifiez encore : c'est le dernier moment pour corriger.
- [x] **M4.4** Soudez les autres, panne fine. GND (13) demande plus de temps. Un pont : flux et tresse. L'écart n'est que de 0.47 mm.
- [x] **M4.5** Loupe, puis BEEP de tout le tableau du test 4.8, voisines comprises. La pastille 12 se vérifie sur le trou encore vide C8.1. **Fait le 2027-01-02, soudé à 350 °C, étain 60 %, sans flux ajouté : les 23 pastilles sont bonnes. Entre voisines, normal : 2 – 39 et 11 – 44 = 1.3 MΩ, 3 – 40 = 14.58 kΩ (R19 + R15).**
- [x] **M4.6** C7 (tantale, **+ à gauche**) puis C8 (100 nF). C8.1 – TP3 : pas de court-circuit.
- [x] **M4.7** Antenne remise. **USB seul**, nappe débranchée : TP1 et TP2 sous 0.5 V (test 4.9). **Mesuré le 2027-01-02 : D1.1 = 4.96 V, 3V3 = 3.29 V, TP1 = 10 mV, TP2 = 0.01 mV.**
- [ ] **M4.8** Débranchez l'USB. **Hors tension, rebranchez la nappe.** Puis **5 V seul** par TB1, **sans les 66 Ω**, avec une source d'au moins 1 A (test 4.10). Puis les deux ensemble (test 4.11). **Mesuré le 2027-01-02, 5 V seul : TP1 = 5.00 V, TP2 = 3.30 V, D1.1 = 4.65 V, 3V3 = 3.29 V. Les deux ensemble : le XIAO ne redémarre pas et voit 3V3P ; TP1 et TP2 non relevés.**

---

## Phase M5 : les modules, un par un

À chaque fois : **USB et 5 V débranchés, TP1 sous 0.5 V**, enficher, remettre sous tension, lire TP2 (3.235 à 3.365 V), toucher le module et U3.

| ☐ | Étape | Module | Repère | TP2 |
|---|---|---|---|---|
| [x] | M5.1 | ADS1115 sur U5 | VDD à gauche | 3.30 V |
| [x] | M5.2 | AW9523 sur U4 | VIN en bas à gauche | 3.30 V |
| [ ] | M5.3 | MAX31865 sur J2 | VIN à droite | |
| [ ] | M5.4 | Encodeur sur J3 | GA à gauche | |
| [ ] | M5.5 | Écran sur J1 | broche 1 en avant à droite, test 2.10 réussi | |

**M5.1, le 2027-01-02 :** vu en 0x48, rail lu à 5.01 V, A0 = 0 V. **Mais ce module est trop lent pour la machine : 6.6 ms par mesure à 860 SPS au lieu de 1.2 ms, alors que le firmware en lance une toutes les 2.5 ms. À remplacer avant d'y brancher la pression** (`decisions.md`).

**M5.2, le 2027-01-02 :** vu en 0x58, les quatre contacts (TB5 à TB8) fonctionnent. INT restait bas à cause des entrées libres sans résistance : il remonte dès que seuls les quatre contacts le commandent, comme dans le firmware de la machine. Rien à souder.

**M5.3 à M5.5 reportés (2027-01-02) :** le MAX31865, l'encodeur et l'écran seront branchés au moment de la bascule (le MAX31865 sert aujourd'hui dans la machine). Avant l'écran : test 2.10 de la nappe.

**Débitmètre Out sur J8, le 2027-01-02 :** lu par la page de test pendant que le R4 faisait tourner la pompe, vanne fermée, 70 %, 30 s, pic de 11.1 bar : 37 à 38 Hz stables, 1.23 ml/s (30.68 impulsions/ml). Pas pesé. **Même capteur sur J7, même essai (pic de 10.8 bar) :** 38 Hz aussi, et J8 reste à 0. Les deux entrées comptent. Le capteur In lui-même n'a pas été essayé.

- [ ] **M5.6** Résistances I2C, échauffement et courant (test 4.17 à 4.19, inchangés). **Le 2027-01-02, avec l'ADS1115 et l'AW9523 seulement : U3 froid. À refaire avec l'écran et le MAX31865. Résistances I2C et courant non mesurés.**
- [ ] **M5.7** Page de test : phase 5 du plan de test. **Sautez 5.7, 5.8, 5.10, 5.11, 5.12**, et TB9 / TB10 dans 5.13. **5.21 et 5.22 se font en M6.**

**Normal sans les spares :** sur la page, A2, A3 et les entrées P0_4 à P0_7, P1_0 et P1_3 à P1_7 affichent n'importe quoi, et le compteur INT peut monter tout seul. Ces broches sont en l'air. Seules les lignes start, select, vapeur et ON/OFF comptent. Le firmware de la machine ignore déjà ces broches.

---

## Phase M6 : le module de niveau d'eau

**Essai bref le 2027-01-02 :** capteur de niveau branché sur J11, la distance s'affiche sur la page de test (Trig / Echo). Valeur non notée, pas comparée à une règle.

Le même câble droit à 4 fils va sur J10 et sur J11, car les broches sont dans le même ordre. **Un seul des deux est branché à la fois.** Avant d'y mettre le module, fiche en place sur J10 puis sur J11 : fil VCC – pastille carrée = 0 Ω, fil GND – broche 4 = 0 Ω. Le firmware de la machine cherche tout seul le mode utilisé.

| | Trig/Echo : **J11** | I2C : **J10** |
|---|---|---|
| Module | tel quel, aucune résistance de mode | **résistance de 10 kΩ à souder sur le module** (broche 7 de la puce ; 9 laissée libre) |
| Broches 1 à 4 | VCC, TRIG, ECHO, GND | 3V3P, SCL, SDA, GND |
| JP1, R63, C14 | utilisés | sans rôle, rien à changer |
| Page de test | étape 5.21 | seulement 0x57 dans le scan I2C : la page ne lit pas la distance dans ce mode |

- [ ] **M6.1** Commencez par **J11**, sans toucher au module : « HC-SR04P » ou RCWL-9610A imprimé, ordre VCC, Trig, Echo, GND. Puis test 5.21. Si rien n'est lu : le programme de test envoie une impulsion d'environ 10 µs, alors que la fiche de la puce demande plus de 10 µs. Il faudra l'allonger à 20 µs. Finissez par le test 5.22, en ne regardant que les quatre entrées utilisées.
- [ ] **M6.2** Pour passer en I2C : **la résistance d'abord, le câble ensuite.** L'emplacement sur le module est M1 selon la plupart des sources, R6 ou R8 selon d'autres : vérifiez à l'ohmmètre qu'il va à la broche 7 de la puce.
- [ ] **M6.3** Module sur J10, hors tension : refaites le test 4.17. Sous tension, le scan montre 0x57 **et toujours** 0x48 et 0x58.

**Ne branchez jamais sur J10 un module encore en Trig/Echo.** Sa sortie Echo bloque le bus I2C : plus de boutons, de variateur ni de pression.

---

## Phase M7 : mise en boîtier

- [ ] **M7.1** Avant de fermer quoi que ce soit : mesurez les hauteurs modules enfichés, elles fixent la longueur des entretoises (`liste_quincaillerie.fr.md`).
- [ ] **M7.2** Porteuse, dans cet ordre : vis de l'entretoise du MAX31865 **par-dessous** en H4 ; carte dans le boîtier, vis H1 et H3 ; MAX31865 (il cache H3) ; adaptateur FPC avec la vis longue en H2.
- [ ] **M7.3** Interconnexion : vis de l'entretoise de l'ADS1115 par-dessous **avant** de coller la carte sur ses quatre embases.
- [ ] **M7.4** Étiquetez les fiches XH 2 broches des deux côtés : elles sont toutes identiques. La fiche 5 V branchée sur une entrée de bouton envoie 5 V dans l'AW9523.

**Pas encore décidé, à régler avant la machine**
- Fil du 5 V jusqu'à TB1 : le 0.14 mm² commandé est donné pour 0.8 A, c'est juste. Conseil : 0.34 mm² (AWG22), le maximum des contacts XH.
- Fil secteur : aucune section n'est écrite dans le dépôt. À faire valider par une personne qualifiée.

La suite est la **phase 6 du plan de test**, machine débranchée de la prise murale.

---

## Phase M8 : ajouter les spares plus tard

| Fonction | Pièces à ajouter |
|---|---|
| Entrée 5 V J13 | J13, R37 (4.7 k), R38 (10 k), R39 (18 k) |
| Entrée 5 V J14 | J14, R40 (4.7 k), R41 (10 k), R42 (18 k) |
| Entrée 3.3 V J15 | J15, R43 (1 k), R44 (10 k) |
| Sortie TB9 | TB9, Q4, D2, R45 (470 Ω), R46 (10 k) |
| Sortie TB10 | TB10, Q5, D3, R47 (470 Ω), R48 (10 k) |
| Broches libres | J12, R49 à R61 impaires (1 k), R50 à R62 paires (10 k) |
| ADC A2 | J12, R65 (1 k), C15 |
| ADC A3 | J12, R66 (10 k), R67 (12 k), C16 |

- Q4 et Q5 se montent comme Q1 à Q3 : face plate vers la droite, à l'inverse du dessin imprimé.
- Rien n'est bloqué : R49 à R62 sont sous U4, R65 à R67, C15 et C16 sous U5. Ces modules se débranchent.
- Il faut sortir la carte de la machine, car les soudures sont dessous. Prévoyez de nouvelles embases adhésives.
- Les quantités achetées suffisent. **Rangez ces pièces dans un sachet « spares »** : il ne restera que 2 résistances de 1 kΩ et aucun connecteur XH 3 broches d'avance.
- Refaites ensuite les lignes correspondantes des tests 3.5 à 3.9, avec leurs valeurs d'origine.
