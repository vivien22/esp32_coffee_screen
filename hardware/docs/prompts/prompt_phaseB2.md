# Cartes de la machine à café : phase B, suite — carte d'interconnexion et export PCBWay

Dépôt : `C:\Users\Vivien\Desktop\coffee\projets\esp32_coffee_screen`, branche `main`. Deux cartes reliées par une nappe de 20 fils :
la carte porteuse (XIAO ESP32-S3 Plus) et la carte d'interconnexion (100 x 70 mm, AW9523 + ADS1115).

**État au 2026-12-17 :** `main` = `origin/main` = `0613d01`. La carte porteuse est refaite dans KiCad et validée par moi (ERC 0,
DRC 0, 72 pastilles vérifiées). **Ta tâche : refaire la carte d'interconnexion dans KiCad de la même façon, puis l'export PCBWay
des deux cartes.** Tu ne commandes rien.

## Règles

- J'écris en français, réponds-moi en français. Les documents et les scripts du dépôt sont en anglais.
- Commence par `git fetch` et compare avec `origin/main` : j'ajoute parfois des notes ou des fiches techniques depuis le cloud.
  Signale tout écart avant de travailler.
- Commits locaux seulement. **Ne pousse que si j'écris « pousse ».**
- Avant chaque commit : `git status`, ne stage que tes fichiers ; garde les fins de ligne (l'index est en LF ; édite avec Python
  `newline=''` ou l'outil Edit, jamais `sed -i`).
- Les sources font foi dans cet ordre :
  1. `docs/decisions.md`, `tools/board_placement.py`, `tools/interconnect_placement.py` ;
  2. puis `docs/carrier_spec.md`, `docs/order_list.md`, `docs/enclosure_measurements.md`, `tools/board_schematic.py`,
     `tools/enclosure_overview.py`.
- Les positions viennent de `tools/interconnect_placement.py`. Si tu dois déplacer une pièce : reporte-le dans le script, la spec
  et les images, lance `python <script>.py --check` sur les deux scripts de placement, régénère les images et **regarde-les**.
  Python simple (Pillow), pas celui de PlatformIO.
- N'invente aucune cote ni aucun brochage : marque « non vérifié » ce que tu n'as pas lu dans une fiche technique.
- Ne commande rien, ne paie rien, ne saisis aucune donnée personnelle.
- Lis tes notes de mémoire `esp32-carrier-board`, `kicad-carrier` et `kicad-interconnect-setup` (le dépôt fait foi s'il les
  contredit).

## Leçon de la carte porteuse : vérifie chaque brochage à la source

Le brochage du MAX31865 de la spec (« ordre Adafruit », VIN, 3Vo, GND) était faux depuis le 2026-11-22 : l'ordre réel est VIN,
GND, 3V3 (photo page 6 de `docs/adafruit-max31865-rtd-pt100-amplifier.pdf` ; le texte sous la photo liste les broches dans un
autre ordre). Je l'ai trouvé, pas toi : ton script de vérification avait été écrit d'après la même spec.
**Pour chaque module et connecteur de l'interconnexion, compare le brochage de la spec à la source primaire, avant de construire :**
- **AW9523 (U4)** : fichiers Eagle Adafruit `docs/Adafruit_AW9523_PCB/` (ordre des deux rangées de 11, VIN, GND, SCL, SDA, INT,
  RST, P0_x, P1_x), schéma `docs/Adafruit_AW9523_revB_schematic.png`, fiche `docs/AW9523B_datasheet_Awinic_V1.1.1.pdf` ;
- **ADS1115 (U5)** : module Joy-it COM-KY053ADC. Pas de fiche dans `docs/` : cherche celle de Joy-it (ordre des 10 broches
  VDD, GND, SCL, SDA, ADDR, ALRT, A0 à A3, et position du trou) et dis-moi si tu ne la trouves pas ;
- **PN2222A** (C B E, décidé) ; **1N4148** (cathode) ; **JST XH**, **PSS 254** : sens de la broche 1 de l'empreinte ;
- **le module de niveau HC-SR04P** (`docs/SEN-US01_Manual_2024-04-15.pdf` pour l'ordre VCC, Trig, Echo, GND) et le **variateur
  DimmerLink** (`docs/DimmerLink-README_github.pdf`) pour J9.
Montre-moi le tableau « spec / source / accord » avant le placement. Ensuite, `verify_nets.py` de l'interconnexion doit décrire
la **fonction lue à la source** de chaque broche, pas seulement le net de la spec.

## Méthode (celle de la carte porteuse, à reprendre)

Tout est dans `fabrication/kicad/carrier/` et `fabrication/kicad/lib/` ; la section « KiCad step 2: carrier board » de
`docs/decisions.md` résume.
- `build_interconnect.py` (modèle : `build_carrier.py`) : une table pièces / nets d'après la spec, qui écrit le schéma **et** le PCB
  avec `lib/kigen.py` (placement par deux pastilles, rotation trouvée et vérifiée, sens des corps vérifié par la cour). Il remplace
  `place_interconnect.py` (qui efface les retouches de sérigraphie à chaque passage : ce problème disparaît).
- Empreintes communes : `lib/coffee.pretty`, générées par `lib/make_footprints.py` (PSS 254/4W pour J9, PSS 254/4G pour J10 / J11,
  tantale pour C13). Ajoute-y ce qui manque (trou carré à coins arrondis de U5, JP1 si besoin) **par ce générateur**. Le dossier
  `interconnect/` n'a pas de `fp-lib-table` : crée-le (bibliothèque `coffee` = `${KIPRJMOD}/../lib/coffee.pretty`).
- Classes de nets dans le `.kicad_pro` (`kigen.set_netclasses`) : +5V 0,6 mm, 3V3P 0,4 mm ; pcbnew les écrit alors dans le DSN.
- Routage : `route_interconnect.py` / `import_routing.py` sur le modèle de la porteuse (Freerouting 2.1.0 à la main,
  `~/.kicad-mcp/freerouting.jar`, Java 21 ; lecteur SES du dépôt, jamais `import_ses` du MCP ; `RemoveNative`, pas `Remove`).
  Freerouting ne donne pas le même résultat à chaque passage : relance jusqu'à un DRC propre.
- Contrôles : `kicad-cli sch erc`, `kicad-cli pcb drc --schematic-parity --severity-all`, `lib/check_board.py` (distances de la
  spec : pastilles 0,55 mm, bord 1,0 mm, têtes de vis et bases d'entretoise 0,75 mm ; perçages), `verify_nets.py`.
- Écris les scripts d'aide avec l'outil Write.

## Carte d'interconnexion (100 x 70 mm) : décidé, à ne pas rouvrir

- ADS1115 (U5) et ses diviseurs R33 à R36, C9 / C10 ; trou d'entretoise **carré 5,2 x 5,2 mm, coins arrondis de rayon 1,6**, jeu
  de ± 1 mm dans les deux sens, découpe Edge.Cuts non métallisée ; J10 à x 49.9, C13 à x 49.3, R65 à x 37.8.
- TB1 à TB10 en JST XH 2 broches : **TB1 et TB5 à TB8 coudés (S2B-XH-A)**, les autres droits ; C17 220 µF + C18 100 nF à TB1.
- J9 : PSS 254/4W coudée (même empreinte que J3 de la porteuse) ; J10 / J11 : PSS 254/4G droites, perçage 1,1, contour
  10,2 x 6 (l'empreinte `coffee:PSS254_4G_1x04_P2.54mm_Vertical` existe déjà ; compare-la au script).
- J12 en 3 x 10 avec R49 à R62, R65 à R67, C15, C16. **Mets en évidence que la rangée A3 est alimentée en +5 V** (par exemple
  « +5V » à côté et un trait entre les rangées A3 et A2, comme en orange dans le script).
- JP1 (SolderJumper_3_Open), R63 / R64, C14 ; R45 / R47 = 470 Ω ; C11 à gauche de TB6.
- Q1 à Q5 : `TO-92_Inline_Wide`, C B E depuis l'arrière.
- Sérigraphie de J11 : VCC, TRIG D0, ECHO D1, GND ; sous JP1 : « 5V: 1-2 + R64 / 3V3: 2-3, no R64 ».
- Polarisés (C13, C17) : + vers l'alimentation, carré + « + ».
- Sérigraphie 0,8 mm, trait 0,15 mm, face du dessus, noms des R / C **sous** les pièces (pastilles 1,5 mm pour les céramiques
  et tantales, comme sur la porteuse, pour que le nom tienne).
- **Pas de nom de carte. Le logo (`interconnect/coffee_logo.png`, `kigen.add_logo`) d'environ 15 mm, avec « Rev 1.0 » dessous**,
  comme sur la porteuse ; trouve-lui une place libre et montre-la-moi.
- **Noms des broches de J5** (ils ne tiennent pas autour du connecteur) : propose une solution, comme pour J4 de la porteuse (noms
  sur la languette arrière, une colonne par paire).
- Je commande les cartes avant de recevoir les composants : garde la marge des empreintes des scripts.

## Les deux cartes : sorties

- `images/interconnect_1to1.pdf` avec `lib/template_pdf.py` (`images/carrier_1to1.pdf` est déjà à jour), pour que je pose les
  pièces sur papier.
- `fabrication/pcbway/` : Gerbers, perçages, zips et `commande.md` des **deux** cartes, avec les valeurs lues dans les fichiers
  KiCad (dimensions, épaisseur, couches, plus petit trou, plus petite piste / isolation, nombre de trous). Les fichiers actuels
  sont faux (version du 2026-12-15). Ne passe aucune commande chez PCBWay.
- `pcb.png` de l'interconnexion ; README mis à jour (il dit encore que l'interconnexion est en retard).
- `docs/decisions.md` : coche ce qui est fait dans « To do in KiCad » et ajoute une section « KiCad step 2: interconnect board ».

## Points d'arrêt

1. **Après le tableau des brochages vérifiés à la source** (avant de construire) : montre-le-moi, avec les désaccords.
2. **Après la carte d'interconnexion** (schéma, placement, routage, DRC, nets vérifiés) : rendu, résultat du DRC, tableau des nets
   vérifiés, place du logo et des noms de J5. Attends ma validation.
3. **À la fin** (export PCBWay) : commit local, puis présente le résultat, ce qui reste ouvert et la liste « à vérifier sur les
   pièces » (section « To measure / check on the parts » de `docs/decisions.md`, plus : sérigraphie du MAX31865 reçu, largeur
   des pastilles du XIAO sur l'impression 1:1). Arrête-toi là.
