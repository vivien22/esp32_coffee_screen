# Cartes de la machine à café : phase C — après l'export PCBWay

Dépôt : `C:\Users\Vivien\Desktop\coffee\projets\esp32_coffee_screen`, branche `main`. Deux cartes reliées par une nappe de 20 fils :
la carte porteuse (XIAO ESP32-S3 Plus, 58 x 82 mm) et la carte d'interconnexion (100 x 70 mm, AW9523 + ADS1115).

## État au 2026-12-17

- **Commit local `067fbbb`** « KiCad step 2: interconnect board rebuilt, PCBWay export of both boards », **non poussé**
  (`main` a 1 commit d'avance sur `origin/main` = `101cdab`). Pousse-le seulement si j'écris « pousse ».
- Les deux cartes sont refaites dans KiCad 10 par script et validées par moi :
  - porteuse : `fabrication/kicad/carrier/` (ERC 0, DRC 0, 72 pastilles vérifiées) ;
  - interconnexion : `fabrication/kicad/interconnect/` (ERC 0, DRC 0, parité 0, `verify_nets.py` 135 pastilles OK,
    `lib/check_board.py` OK). Pistes de signal 0,25 mm, écart 0,25 mm. Zone sans via sous la légende de JP1.
- `images/carrier_1to1.pdf` et `images/interconnect_1to1.pdf` : tirages 1:1 (impression à 100 %).
- `fabrication/pcbway/` : Gerbers, perçages, zips et `commande.md` des deux cartes, **tous écrits par
  `fabrication/pcbway/export_pcbway.py`**, qui lit les valeurs dans les fichiers KiCad et les fichiers de perçage. Ne retouche
  jamais `commande.md` à la main : relance le script après toute modification d'une carte.
- `docs/decisions.md` : « To do in KiCad » est marqué fait, avec les sections « KiCad step 2: carrier board » et
  « KiCad step 2: interconnect board » et la liste « To measure / check on the parts ».
- Rien n'a été commandé.

## Règles (inchangées)

- J'écris en français, réponds-moi en français. Les documents et les scripts du dépôt sont en anglais.
- Commence par `git fetch` et compare avec `origin/main` : j'ajoute parfois des notes ou des fiches depuis le cloud. Signale
  tout écart avant de travailler.
- Commits locaux seulement. **Ne pousse que si j'écris « pousse ».** Ne passe aucune commande chez PCBWay ni ailleurs, ne paie
  rien, ne saisis aucune donnée personnelle.
- Avant chaque commit : `git status`, stage uniquement tes fichiers. Ne stage pas `fabrication/kicad/lib/__pycache__/` ni les
  fichiers d'autres sessions. Co-Authored-By selon les consignes.
- Fins de ligne : l'index est en LF (autocrlf=true, la copie de travail peut être en CRLF, par exemple le README). Édite avec
  l'outil Edit ou avec Python en `newline=''` en gardant les fins de ligne du fichier. Jamais `sed -i`.
- N'invente aucune cote ni aucun brochage : marque « non vérifié » ce que tu n'as pas lu dans une fiche.
- Les sources font foi dans cet ordre : `docs/decisions.md`, `tools/board_placement.py`, `tools/interconnect_placement.py` ;
  puis `docs/carrier_spec.md`, `docs/order_list.md`, etc. Un déplacement de pièce se reporte dans le script de placement, la spec
  et les images ; lance `--check` sur les deux scripts de placement, régénère les images et **regarde-les**.
- Le dépôt a un graphify : `graphify query "..."` avant de grep, si tu cherches du code.
- Lis tes notes de mémoire `esp32-carrier-board`, `kicad-carrier` et `kicad-interconnect-setup` (le dépôt fait foi s'il les
  contredit).

## Outils

- Python KiCad : `"C:/Program Files/KiCad/10.0/bin/python.exe"` ; kicad-cli : `"C:/Program Files/KiCad/10.0/bin/kicad-cli.exe"`.
- Python simple (Pillow) pour les images, pas celui de PlatformIO.
- Chaîne de l'interconnexion : `build_interconnect.py` (efface les pistes) → `route_interconnect.py` (Freerouting 2.1.0,
  `-mp 30 -mt 1`, option `--passes N` ; `--reroute NET` existe mais a empiré le résultat le 2026-12-17) → `import_routing.py`
  (pistes, plans GND, vias de couture, rendus PNG). Freerouting change à chaque passage : il a fallu jusqu'à 5 passages pour un DRC
  propre. Relance jusqu'à 0 violation et 0 non connecté.
- Contrôles : `kicad-cli pcb drc --schematic-parity --severity-all`, `kicad-cli sch erc`, `verify_nets.py`,
  `lib/check_board.py <carte.kicad_pcb> 50 50` pour l'interconnexion (les arguments x,y,r des têtes de vis sont facultatifs ; ceux
  de la porteuse ne sont pas notés : cherche-les dans `decisions.md` ou demande-moi).
- Export : `fabrication/pcbway/export_pcbway.py` (environ 1 min : il relance le DRC avec un écart croissant pour mesurer le plus
  petit écart cuivre-cuivre).

## Points ouverts (à traiter seulement si je le demande)

1. **Règles PCBWay non vérifiées** : piste et écart de 0,25 mm (interconnexion), vias 0,6 / 0,3 mm (anneau de 0,15 mm). Je peux te
   demander de lire la page des capacités de PCBWay et de comparer. Repli possible : vias 0,7 / 0,35 mm, qui demande un reroutage
   et un DRC.
2. **Visionneuse Gerber de PCBWay** : je regarde moi-même les deux zips (contour fermé, découpe H5 présente, sérigraphie lisible).
3. **Remarques de commande** : trous de fixation non métallisés, découpe intérieure H5 sur l'interconnexion.
4. **X23 / X24** (carte porteuse, voir `decisions.md`) : restent ouverts.
5. Les retours éventuels de mes essais sur papier (tirages 1:1) ou des pièces reçues : corrige la carte concernée par ses scripts,
   puis reroute, vérifie (ERC, DRC, verify_nets, check_board), relance `export_pcbway.py` et mets à jour `decisions.md`.

## À vérifier sur les pièces (liste « To measure / check on the parts » de `docs/decisions.md`, plus)

- Tirages I2C de l'ADS1115 : lire les 4 résistances CMS du module reçu, mesurer SDA / SCL vers 3V3P nappe branchée.
- R33 à R36 à mesurer ; polarité de C6 / C7 / C13 (tantales) par rapport à la pastille GND.
- Brochage du LD1117V33 et des PN2222A au multimètre (mode diode).
- JP1 avant toute mise sous tension : 2-3 sans R64 (HC-SR04P en 3,3 V, choisi) ou 1-2 avec R64 (HC-SR04 en 5 V) ; jamais les trois
  pastilles pontées.
- Largeur des pastilles du XIAO sur le tirage 1:1 ; sérigraphie du MAX31865 reçu (VIN, GND, 3V3) ; noms de J5 à valider.

## Première étape

Fais `git fetch`, compare avec `origin/main` et donne-moi l'état (commit `067fbbb` toujours local ? écarts ?). Puis attends mes
instructions. Ne pousse rien sans « pousse ».
