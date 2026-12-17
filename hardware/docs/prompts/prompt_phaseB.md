# Cartes de la machine à café : phase B, KiCad et export PCBWay

Dépôt : `C:\Users\Vivien\Desktop\coffee\projets\esp32_coffee_screen`, branche `main`. Il y a deux cartes reliées par une nappe de
20 fils :
- la carte porteuse (« carrier », XIAO ESP32-S3 Plus, 58 x 68 mm et deux languettes de 42 x 7 mm) ;
- la carte d'interconnexion (100 x 70 mm, AW9523 + ADS1115).

La phase A (tout ce qu'il fallait faire avant KiCad) est terminée. Tout est poussé : au 2026-12-17, `main` = `origin/main` =
`00c6b5e` (marges et répartition, sérigraphie de J11, liste « To do in KiCad », trou de l'ADS1115 élargi). **Ta tâche : refaire
les deux cartes dans KiCad, puis l'export PCBWay.** Tu ne commandes rien.

## À régler avec moi avant de placer la carte porteuse

J'ai demandé : « Le plot au-dessus à droite de C1 : prévoir 8 mm min entre le bord du boîtier et la carte ». Rien n'a été changé :
- dans `tools/board_placement.py`, la carte est déjà à 8,5 mm de la paroi arrière et à 9 mm de la paroi droite à cet endroit
  (intérieur supposé de 60 x 85 mm, jamais mesuré au pied à coulisse) ;
- le plot d'angle, dessiné en 8 x 8 mm, ne laisse que 0,5 mm et 1 mm jusqu'à la carte.

Pose-moi la question : est-ce que je voulais 8 mm entre le **plot** et la carte (coin davantage échancré, C1 déplacé) ?
Attends ma réponse avant de placer la carte porteuse. Le schéma peut se faire avant.

## Règles

- J'écris en français, réponds-moi en français. Les documents et les scripts du dépôt sont en anglais.
- Commence par `git fetch` et compare avec `origin/main` : j'ajoute parfois des notes depuis le cloud. Signale tout écart avant
  de travailler.
- Fais des commits locaux seulement. **Ne pousse que si j'écris « pousse ».**
- Avant chaque commit :
  - lance `git status` et ne stage que tes fichiers ;
  - garde les fins de ligne (`git ls-files --eol`). La plupart des `tools/*.py`, `order_list.md`, `README.md` et `CLAUDE.md`
    sont en CRLF dans la copie de travail ; `carrier_spec.md`, `decisions.md`, `review_2026-12-16.md` et
    `tools/enclosure_overview.py` sont en LF. `sed -i` casse le CRLF : édite avec Python (`newline=''`) ou avec l'outil Edit.
- Les sources font foi dans cet ordre :
  1. `docs/decisions.md`, `tools/board_placement.py`, `tools/interconnect_placement.py` ;
  2. puis `docs/carrier_spec.md`, `docs/order_list.md`, `docs/enclosure_measurements.md`, `tools/board_schematic.py`,
     `tools/enclosure_overview.py`.
- Les positions se prennent dans les deux scripts de placement. Si tu dois déplacer une pièce dans KiCad :
  - reporte-le dans le script, la spec et les images ;
  - lance `python <script>.py --check` sur les deux scripts de placement ;
  - régénère les images et **regarde-les** avant de committer.

  Utilise le Python simple (Pillow), pas celui de PlatformIO.
- N'invente aucune cote ni aucun brochage : marque « non vérifié » ce que tu n'as pas lu dans une fiche technique. Les fiches
  sont dans `docs/`. La fiche du LD1117 n'y est pas : son brochage est déjà dans `decisions.md` (ST DocID2572, lu le
  2026-12-17).
- Ne commande rien, ne paie rien, ne saisis aucune donnée personnelle. Ne commande rien chez PCBWay.
- Lis aussi tes notes de mémoire `esp32-carrier-board`, `kicad-carrier` et `kicad-interconnect-setup`. Quand elles
  contredisent le dépôt, le dépôt fait foi.

## Décidé, à ne pas rouvrir

- Hauteur intérieure du boîtier : 28 mm du fond au couvercle. Plots du couvercle de 3 mm, amovibles.
- U3 = LD1117V33, TO-220 debout, à (47.2, 19.6), non tourné :
  - broche 1 vers l'arrière, languette (VOUT) vers le bord droit ;
  - **1 GND, 2 VOUT (3V3P), 3 VIN (+5V)** ;
  - perçage 1,2 mm.
- C5 (1 µF) au pas de 5,08 mm à x 52.6, C6 (tantale) à x 56.1, C1 (RAD FC 220/10) à (49.3, 4.5).
- Q1 à Q5 = PN2222A, TO-92 en ligne (`TO-92_Inline_Wide`), C B E depuis l'arrière.
- R45 / R47 = 470 Ω. C17 220 µF + C18 100 nF à TB1. C11 à gauche de TB6.
- ADS1115 (U5) : trou d'entretoise carré à coins arrondis de 5,2 x 5,2 mm (rayon 1,6), jeu de ± 1 mm dans les deux sens, découpe
  sur Edge.Cuts, non métallisée. Rondelles de 6 mm des deux côtés ; entretoise de 10 mm plus la rondelle.
- Connecteurs PSS 254 :
  - J3 et J9 : PSS 254/4W coudées, pas 2,54, perçage 1,0, pastille 1,8 ;
  - J10 et J11 : PSS 254/4G droites, perçage 1,1, contour 10,2 x 6.
- Sérigraphie de J11 : VCC, TRIG D0, ECHO D1, GND.
- Pas de filtre RC sur GA / GB. Q4 de rétroéclairage absent (BLK directement sur GPIO 10).
- X6 (scintillement du rétroéclairage) : essai sur table, réglé par le firmware (PWM, 5 kHz proposé). Rien à faire sur la carte.
- Je commande les cartes **avant** de recevoir les composants : garde la marge des empreintes des scripts.

**À la réception des pièces seulement (ne bloque rien) :**
- hauteurs du FIS (corps de 8 mm d'après le dessin Fischer du BL 120 G, supposé identique au BL1 20 Z) et de la PFL enfichée ;
- taille et trous de l'ADS1115 ;
- géométrie des PSS 254 ;
- brochage du PN2222A ;
- polarité des tantales, disque de C5 ;
- diamètre du plot (51.5, 9) ;
- joint du boîtier ;
- fils et cosses.

## Avant de commencer

Lis dans `docs/decisions.md` :
- la section **« To do in KiCad »**, qui est la liste complète de cette phase ;
- toutes les sections du 2026-12-16 et du 2026-12-17, en particulier « U3 = LD1117V33 », « J3, J9, J10 = PSS 254 », « Two ADC
  inputs on J12 », « C5 / U3 swapped, and margins », « More margin and an even spacing » ;
- le tableau de renumérotation (section « Water level back to Trig / Echo »).

Les projets KiCad 10 existent dans `fabrication/kicad/carrier/` et `fabrication/kicad/interconnect/`. Le serveur MCP `kicad` est
disponible. Ces projets sont **en retard** : anciens noms, anciens composants, ancien câblage, MCP1700 en TO-92 avec un
mauvais brochage, interconnexion en 86 x 78. Les Gerbers actuels de `fabrication/pcbway/` sont faux.

## Carte porteuse

- Schéma : renumérotation et câblage du 2026-12-16 :
  - RES de l'écran sur GPIO 43 via R12 ;
  - débit Out sur GPIO 39 ;
  - Trig / Echo sur GPIO 1 / 2 via R13 / R14, nappe 15 / 16 ;
  - ERC 0.
- U3 : remplace le symbole MCP1700 par un symbole et une empreinte TO-220 vertical, 1 GND, 2 VOUT, 3 VIN, perçage 1,2 mm.
- C5 au pas de 5,08 ; D1 en vraie DO-41 à x 2.1 ; J1 à x 17.56.
- J3 : PSS 254 coudée. La bibliothèque KiCad n'a pas de KK 254 coudé (`Molex_KK-254..._Horizontal` n'existe pas, et
  `PinHeader_1x04_Horizontal` n'a pas le bon contour). Crée une empreinte à nous :
  - pastilles 1,8, perçage 1,0 ;
  - contour d'après le script : corps de 3,05 à 11,25 mm devant la rangée, pointes à 12,65 mm, 10,16 de large.
- Toutes les positions viennent de `tools/board_placement.py`, marges du 2026-12-17 comprises.

## Carte d'interconnexion (100 x 70 mm)

- Composants :
  - ADS1115 (U5) avec le trou élargi de l'entretoise ;
  - TB1 à TB10 en JST XH : TB1 et TB5 à TB8 coudés (S2B-XH-A), les autres droits ;
  - C17 / C18.
- J9 : PSS coudée (même empreinte que J3).
- J10 / J11 : `Molex_KK-254_AE-6410-04A_1x04_P2.54mm_Vertical`. Vérifie son contour et son perçage par rapport au script.
- J12 en 3 x 10 avec R49 à R62, R65 à R67, C15, C16. Mets en évidence que la rangée A3 est alimentée en +5 V.
- JP1 (SolderJumper_3_Open), R63 / R64, C14.
- Q1 à Q5 : TO-92_Inline_Wide, C B E.
- Toutes les positions viennent de `tools/interconnect_placement.py`.

## Les deux cartes

- Classes de nets : +5V 0,6 mm, 3V3P 0,4 mm, aussi dans le DSN : `netclass_assignments` est vide dans les deux `.kicad_pro`.
- Condensateurs polarisés (C1, C6, C7, C13, C17) : marque le + vers l'alimentation.
- Sérigraphie de 0,8 mm (trait de 0,15 mm), sur la face du dessus, sous les composants. Propose où mettre les noms qui ne
  tiennent pas : broches de J4, de J5 et du XIAO.
- Pièges connus :
  - relancer `place_interconnect.py` efface les retouches manuelles de sérigraphie ;
  - `import_routing.py` contient des correctifs à coordonnées fixes, à revoir ;
  - `import_ses` du MCP réécrit la carte depuis une ancienne copie : utilise le lecteur SES du dépôt ;
  - Freerouting 2.1.0 se lance à la main (`~/.kicad-mcp/freerouting.jar`, Java 21) ;
  - `board.Remove` échoue : utilise `RemoveNative` ;
  - écris les scripts Python d'aide avec l'outil Write.
- Routage, ERC, DRC, puis **vérification broche par broche des nets** des composants dont l'ordre compte : U3, Q1 à Q5, J3, J4 /
  J5, J9 à J12, diodes, tantales, C1, C17.
- Vérifie les distances minimales de la spec (pastilles 0,55 mm, corps 0,5 mm, têtes de vis 0,75 mm, bord 1,0 / 0,6 mm) et les
  perçages par rapport aux scripts.

## Sorties

- `images/carrier_1to1.pdf` et l'équivalent pour l'interconnexion, pour que je pose les pièces sur papier.
- `fabrication/pcbway/` : Gerbers, perçages, zips et `commande.md` à jour, avec les valeurs lues dans les fichiers KiCad.
- Les rendus `pcb.png` des deux cartes, et le README mis à jour (il dit aujourd'hui que KiCad est en retard).
- Reporte tout changement de placement dans la spec, les scripts et les images.
- `docs/decisions.md` : coche ce qui est fait dans « To do in KiCad ».

## Points d'arrêt

1. **Après la carte porteuse** (schéma, placement, routage, DRC, vérification des nets) : montre-moi le rendu, le résultat du
   DRC et le tableau des nets vérifiés. Attends ma validation avant l'interconnexion.
2. **À la fin** : commit local, puis présente :
   - le résultat ;
   - ce qui reste ouvert ;
   - la liste « à vérifier sur les pièces ».

   Arrête-toi là.
