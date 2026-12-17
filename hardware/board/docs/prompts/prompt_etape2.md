# Projet cartes de la machine à café : finir la préparation, puis KiCad et export PCBWay

Dépôt : `C:\Users\Vivien\Desktop\coffee\projets\esp32_coffee_screen`, branche `main`. Deux cartes reliées par une nappe de
20 fils : la carte porteuse (« carrier », XIAO ESP32-S3 Plus) et la carte d'interconnexion (100 x 70 mm, AW9523 + ADS1115).

Il y a deux phases. **Phase A : tout ce qui doit être fait avant KiCad.** À la fin, arrête-toi et attends ma validation.
**Phase B : KiCad et export PCBWay**, seulement après mon accord.

## Règles

- J'écris en français, réponds-moi en français. Les documents et les scripts du dépôt sont en anglais.
- Commence par `git fetch` et compare avec `origin/main` (j'ajoute parfois des notes depuis le cloud). Signale tout écart
  avant de travailler.
- Commits locaux seulement. **Ne pousse que si j'écris « pousse ».**
- Avant chaque commit : `git status`, ne stage que tes fichiers, garde les fins de ligne (`git ls-files --eol` : la plupart
  des `tools/*.py` et `order_list.md` sont en CRLF dans la copie de travail, les autres docs en LF ; `sed -i` casse le CRLF).
- Font foi : `docs/decisions.md`, `tools/board_placement.py`, `tools/interconnect_placement.py`. Puis `carrier_spec.md`,
  `order_list.md`, `enclosure_measurements.md`, `board_schematic.py`, `enclosure_overview.py`.
- Spec, scripts et images restent cohérents. Lance `python <script>.py --check` (les deux scripts de placement), régénère les
  images et **regarde-les** avant de committer. Python simple (Pillow), pas celui de PlatformIO.
- Ne commande rien, ne paie rien, ne saisis aucune donnée personnelle.
- N'invente aucune cote ni aucun brochage : marque « non vérifié » ce que tu n'as pas lu dans une fiche technique.
  Les fiches sont dans `docs/` (AW9523B notamment) ; lis-les avant de dire qu'une valeur est inconnue.
- Lis aussi tes notes de mémoire `esp32-carrier-board`, `kicad-carrier`, `kicad-interconnect-setup`. Quand elles
  contredisent le dépôt, le dépôt fait foi.

## État au 2026-12-17

La liste des constats est dans `docs/review_2026-12-16.md` (32 points).

**Déjà décidé et appliqué** (ne pas rouvrir) :
- Hauteur intérieure du boîtier : **28 mm du fond au couvercle** (ne retire pas l'épaisseur des parois). Plots du couvercle de
  3 mm, amovibles.
- U3 = LD1117V33 TO-220 debout, x 47.2, y 19.6, non tourné (broche 1 vers l'arrière, languette = VOUT vers le bord droit),
  perçage 1,2 mm. C5 (1 µF, pas 5,08) à x 52.6, C6 (tantale) à x 56.1. U3 peut se rabattre à gauche sur R17 à R21.
- Q1 à Q5 = PN2222A, TO-92 **en ligne** au pas de 2,54, C B E depuis l'arrière ; si la pièce est E-B-C on la tourne de 180°.
- R45 / R47 = 470 Ω. C1 = RAD FC 220/10, déplacé à y 4.5. C17 220 µF + C18 100 nF à TB1. C11 (100 nF, ON/OFF) conservé.
- ADS1115 : entretoise dans une fente de 3,2 x 5,2 mm.
- PSS 254/4W coudées (J3, J9) : pas 2,54, perçage 1,0, pastille 1,8. PSS 254/4G droites (J10, J11) : perçage 1,1,
  contour 10,2 x 6.
- Pas de filtre RC sur GA / GB de l'encodeur (refusé).
- J'ai l'antenne U.FL. J'ai des fils pré-sertis JST XH 3 points mâles et femelles : pas de changement de commande.
- Je commande les cartes **avant** de recevoir les composants : garde de la marge sur les empreintes.

**Ouvert, à la réception des pièces seulement (ne bloque rien)** : hauteurs du FIS et de la PFL enfichée ; taille du module
ADS1115 et position de ses trous ; géométrie des PSS 254 ; brochage du PN2222A ; polarité des tantales, disque C5 ; diamètre
du plot (51.5, 9) ; hauteur du joint du boîtier ; section des fils et des cosses.

## Phase A : avant KiCad

1. **Marges et répartition (point 32).** Donne un peu plus de marge partout où c'est possible **sans réorganiser les cartes**.
   En particulier, sur la carte d'interconnexion, répartis régulièrement les connecteurs et les résistances sur la partie
   droite (TB5 à TB8 et leurs paires de résistances, J12, C11). Les noms des composants ne changent pas. Montre-moi avant /
   après.
2. **Cohérence des documents.** Cherche les textes périmés : anciennes positions (U3, C5, C6, C1, Q1 à Q3), « 1 kΩ » pour
   R45 / R47, « hauteur à mesurer » ou « 28 mm hors tout », anciennes empreintes TO-92 en triangle, listes « To do in KiCad »
   et « To measure » de `decisions.md`, légendes des images, `board_schematic.py`, `CLAUDE.md` du dépôt (parle encore de
   codes Farnell et de la branche xiao). Corrige.
3. **Liste de commande.** Cherche l'article résistance 470 Ω chez Reichelt (MF0207, 1 %) et remplace la mention « not
   checked ». Si le site ne répond pas, dis-le.
4. Mets à jour `review_2026-12-16.md`, passe les deux `--check`, régénère et regarde les images, commit local, donne-moi le
   tableau des constats (fait / ouvert) et **arrête-toi**.

## Phase B : KiCad et export PCBWay (après ma validation)

Les projets KiCad 10 existent déjà dans `fabrication/kicad/carrier/` et `fabrication/kicad/interconnect/` (serveur MCP
`kicad` disponible). Ils sont **en retard** : anciens noms, anciens composants, MCP1700 en TO-92 avec un mauvais brochage.
Les Gerbers actuels de `fabrication/pcbway/` sont faux, il ne faut pas les commander.

Avant de commencer, lis dans `docs/decisions.md` toutes les sections du 2026-12-16 et du 2026-12-17 (en particulier « To do in
KiCad », « U3 = LD1117V33 », « J3, J9, J10 = PSS 254 », « Two ADC inputs on J12 », « C5 / U3 swapped, and margins ») et le
tableau de renumérotation. Les positions se prennent dans les deux scripts de placement.

**Carte porteuse**
- Renumérotation et schéma à jour.
- U3 : symbole et empreinte TO-220 vertical, **1 GND, 2 VOUT (3V3P), 3 VIN (+5V)**, perçage 1,2 mm.
- C5 au pas de 5,08 ; D1 en vraie DO-41 à x 2.1 ; J1 à x 17.56.
- J3 : PSS 254 coudée. La bibliothèque KiCad n'a pas de KK 254 coudé (`Molex_KK-254..._Horizontal` n'existe pas, et
  `PinHeader_1x04_Horizontal` n'a pas le bon contour) : empreinte à nous, pastilles 1,8 / perçage 1,0, contour d'après le
  script (jusqu'à 12,65 mm devant la rangée).

**Carte d'interconnexion** (100 x 70 mm)
- ADS1115 avec fente pour l'entretoise, TB1 à TB10 en JST XH, C17 / C18.
- J9 : PSS coudée (même empreinte que J3). J10 / J11 : `Molex_KK-254_AE-6410-04A_1x04_P2.54mm_Vertical` en vérifiant contour
  et perçage.
- J12 en 3 x 10 avec R49 à R62, R65 à R67, C15, C16 ; JP1.
- Q1 à Q5 : TO-92_Inline_Wide, C B E.

**Les deux cartes**
- Classes de nets : +5V 0,6 mm, 3V3P 0,4 mm (dans le DSN aussi).
- Condensateurs polarisés marqués, sérigraphie 0,8 mm sur la face du dessus, sous les composants ; propose où mettre les noms
  qui ne tiennent pas.
- Pièges connus : relancer `place_interconnect.py` efface les retouches manuelles de sérigraphie ; `import_routing.py` a des
  correctifs à coordonnées fixes à revoir ; `import_ses` du MCP réécrit la carte depuis une ancienne copie ; Freerouting 2.1.0
  se lance à la main (`~/.kicad-mcp/freerouting.jar`).
- Routage, ERC, DRC, puis **vérification broche par broche des nets** des composants dont l'ordre compte : U3, Q1 à Q5, J3,
  J4 / J5, J9 à J12, diodes, tantales, C1, C17.
- Vérifie les distances minimales de la spec et les perçages par rapport aux scripts.

**Sorties**
- `images/carrier_1to1.pdf` (et l'équivalent pour l'interconnexion) pour que je pose les pièces sur papier.
- `fabrication/pcbway/` : Gerbers, perçages, zips et `commande.md` à jour (les valeurs lues dans les fichiers KiCad).
- Reporte tout changement de placement dans la spec, les scripts et les images.
- Commit local. Présente le résultat, ce qui reste ouvert et la liste « à vérifier sur les pièces ». Ne commande rien chez
  PCBWay.
