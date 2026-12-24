# Liste de courses en quincaillerie : cartes porteuse et d'interconnexion

Écrite le 2026-12-24, à partir des fichiers du dépôt. Tout ce qui est mécanique ou consommable et qui n'est **pas** dans les commandes Reichelt, Funduino et PCBWay. Liste personnelle, en français seulement : il n'y a pas de version anglaise.

**Certitude de chaque ligne**
- **certain** : écrit dans un fichier du dépôt, indiqué entre parenthèses.
- **déduit** : pas écrit tel quel, la raison est donnée.
- **à confirmer** : à mesurer d'abord, la mesure est indiquée.

Fichiers cités : *spec* = `carrier_spec.md` ; *commande* = `order_list.md` ; *déc* = `decisions.md` ; *plan nu* = `bare_board_test_plan.fr.md` ; *plan* = `test_plan.fr.md`.

## 1. À mesurer avant d'aller au magasin

| Quoi | Étape du *plan nu* | Ce que cela décide |
|---|---|---|
| Profondeur et diamètre du trou des plots du boîtier (3 à 3.5 mm, un peu moins de 2 mm) | B2.5 | longueur des vis V1 et V2 |
| Épaisseur réelle des cartes (1.6 mm) | B1.9 | longueur de toutes les vis |
| Épaisseur de l'adaptateur FPC (1.5 mm environ) et diamètre de son trou | B2.8 | longueur de la vis V2 |
| Diamètre du trou du MAX31865 (2.5 mm d'après le fichier d'Adafruit) | B2.9 | V4 : M2.5 ou M2 |
| Place de la carte d'interconnexion : surface, chaleur, distance au 230 V | B2.11 | mousse adhésive, gaine |
| Longueur des fils : alimentation 5 V – TB1, puis chaque interrupteur, le variateur, l'encodeur, le capteur de niveau | B2.11 (5 V seulement ; les autres au mètre ruban, le même jour, **machine débranchée**) | mètres de fil |
| Couleurs et longueur du fil 0.25 mm² que vous avez déjà | – | fil à acheter ou non |
| Largeur des cosses des interrupteurs et section des fils de la machine (**machine débranchée**) | – | cosses utilisables ou non |

**Ne peut être mesuré qu'à l'arrivée des composants :** la hauteur des supports une fois emboîtés. Elle fixe la longueur des trois entretoises. Deux solutions : attendre, ou acheter maintenant les deux longueurs indiquées, ce qui coûte peu.

## 2. Visserie

| Repère | Quoi | Quantité (dont réserve) | Où | Certitude |
|---|---|---|---|---|
| V1 | Vis autotaraudeuse pour plastique, **M2.5 (ou 2.5 mm) x 5 mm**, tête cylindrique bombée : diamètre 4.5 mm au plus, hauteur moins de 3 mm | 4 (dont 2) | porteuse, trous H1 (6.5, 9) et H3 (51.5, 59), dans les plots. H3 se visse **avant** de poser le MAX31865 | Nombre et diamètre : certain (*spec*). Longueur : déduit, carte 1.6 + trou 3.5 = 5.1 mm au plus. **La *spec* et la *commande* disent 6 à 8 mm : trop long.** À confirmer par B2.5 |
| V1 bis | Si le 5 mm est introuvable : la même en **6 mm**, avec 2 rondelles R2 sous chaque tête | 4 (dont 2) | les mêmes trous | déduit : 6 − 1.6 − 1.0 = 3.4 mm dans le plot |
| V2 | Vis autotaraudeuse pour plastique, **M2.5 x 18 mm**, tête comme V1 | 2 (dont 1) | porteuse, H2 (6.5, 59). De haut en bas : tête, rondelle R2, adaptateur FPC 1.5, entretoise E1, carte 1.6, plot | 16 et 18 mm : certain (*spec*, *commande*). Choix du 18 : déduit, 18 − 0.5 − 1.5 − 11 − 1.6 = 3.4 mm dans le plot. À confirmer par B2.5 et B2.8 |
| V2 bis | La même en **16 mm** | 2 (dont 1) | le même trou, seulement si l'entretoise finale est de 10 mm ou moins | certain (*commande*). Avec 11 mm, elle ne prend que 1.9 mm |
| V3 | Vis à métaux **M2.5 x 6 mm**, tête cylindrique | 4 (dont 2) | interconnexion, ADS1115 : une sous la carte, une sur le module, dans l'entretoise E2 | Nombre et diamètre : certain (*spec*). Longueur : déduit, 6 − 1.6 − 2 rondelles = 3.4 mm dans le filet |
| V4 | Vis **nylon M2.5 x 6 mm** | 4 (dont 2) | porteuse, MAX31865 : une sous la carte en H4 (32.54, 64.7), une sur le module, dans l'entretoise E3 | Nombre et M2.5 : certain (*spec*). Longueur et nylon pour les vis : déduit. **À confirmer par B2.9 :** trou de 2.5 mm, une M2.5 peut ne pas passer |
| R1 | Rondelle **M2.5, diamètre extérieur 6 mm**, 0.5 mm d'épaisseur | 4 (dont 2) | ADS1115 : une sous la tête de V3 côté carte, une sous l'entretoise E2. Sans elles, la vis et l'entretoise tombent dans la découpe de 5.2 x 5.2 mm | certain (*spec*, *déc*) |
| R2 | Rondelle **M2.5, diamètre extérieur 5 mm au plus**, 0.5 mm, en nylon de préférence | 10 | 1 ou 2 sous la tête de V2 ; 1 sous l'entretoise E3 ; 4 si vous prenez V1 bis ; le reste en réserve | déduit, pour régler les hauteurs au demi-millimètre. 5 mm au plus : D1 est à 0.8 mm de la tête dessinée en H1 |

Une vis à métaux M2.5 ordinaire peut remplacer V1 et V2 : elle taille son filet dans le plastique, mais ne supporte que quelques montages (*commande*).

Rien à prévoir pour les quatre coins de l'interconnexion : ses entretoises adhésives AHS 4,8 sont commandées. Le support de l'écran n'a ni vis ni insert.

## 3. Entretoises

| Repère | Quoi | Quantité (dont réserve) | Où | Certitude |
|---|---|---|---|---|
| E1 | Entretoise **lisse** (sans filet) nylon pour M2.5, diamètre extérieur 6 mm au plus, longueurs **10 et 11 mm** | 1 de chaque ; une de 12 mm si le magasin en a | porteuse, H2, entre la carte et l'adaptateur FPC | certain (*spec*, *commande*). 11 mm est la plus probable : support 8.5 + plastique de la barrette 2.5. À confirmer sur l'empilage monté |
| E2 | Entretoise hexagonale **M2.5 femelle-femelle, 10 mm**, 5 mm sur plats | 2 (dont 1) | interconnexion, sous l'ADS1115, au-dessus de la découpe (43.8, 25.5) | certain (*spec*), avec R1 dessous = 10.5 mm. Matière non précisée : le nylon évite tout contact (déduit). À confirmer sur l'empilage monté |
| E3 | Entretoise **nylon M2.5 femelle-femelle, 10 mm** (11 mm si elle existe) | 2 (dont 1) | porteuse, sous le trou avant gauche du MAX31865, sur H4 | Nylon, « environ 11 mm » : certain (*spec*). 10 mm + une rondelle R2 : déduit, support 8 + barrette 2.5 = 10.5 mm (*déc*). À confirmer sur l'empilage monté |

Un petit coffret d'entretoises et de vis nylon M2.5 couvre E2, E3, V3 et V4, mais pas E1, qui doit être lisse.

## 4. Câblage

**Déjà commandé ou en votre possession, à ne pas racheter :** fil 0.14 mm² rouge et noir (10 m de chaque), coffret de cosses 2.8 / 4.8 / 6.3 mm, contacts et boîtiers JST XH et PSK, 2 fixations adhésives de câble, nappe 20 fils, fil 0.25 mm², câbles JST XH 3 broches déjà sertis, pince à sertir, antenne.

| Quoi | Quantité | Où | Certitude |
|---|---|---|---|
| Fil souple **0.14 à 0.25 mm²**, dans d'autres couleurs que rouge et noir (4 couleurs suffisent) | conducteurs à couvrir : 8 pour TB5 à TB8, 4 pour le variateur (J9), 4 pour l'encodeur (J3), 4 pour le niveau (J11). Mètres = somme des longueurs mesurées x conducteurs, + 20 % | interrupteurs, variateur, encodeur, niveau | Section : certain (contacts PSK : AWG30 à 24, *commande*). Autres couleurs : déduit, pour réserver le rouge et le noir au 5 V et aux SSR. **À confirmer :** le fil 0.25 mm² que vous avez suffit peut-être |
| Fil souple **0.34 mm² (AWG22)**, rouge et noir | 2 x la longueur mesurée en B2.11, + 20 % | alimentation 5 V vers TB1 | déduit : le fil commandé est donné pour 0.8 A, « thin for the 5 V supply » (*commande*). 0.34 mm² est le maximum des contacts XH (*spec*, X26). **À confirmer :** longueur, et diamètre de l'isolant contre le contact XH |
| Cosses **6.35 mm femelles isolées** pour fil fin | 0 pour l'instant | interrupteurs, 2 par contact | **À confirmer** à l'arrivée du coffret Funduino : sa plage de fils n'a pas été lue. Les cosses rouges courantes prennent 0.5 à 1.5 mm², trop grand pour ce fil, sauf à replier le bout dénudé (*commande*) |
| **Fil secteur 230 V** | **0 : n'achetez rien** | – | **À confirmer.** Aucune section n'est écrite dans le dépôt. Relevez celle des fils d'origine et leur tenue en température, puis faites-la valider par une personne qualifiée |
| Colliers de câblage, 2.5 mm de large environ, 100 mm | 1 sachet | tenir la paire 5 V, la nappe et les fils des capteurs loin du 230 V et de la chaudière | déduit : la séparation est exigée (*spec*, *déc*), le moyen n'est pas écrit |

## 5. Isolants

| Quoi | Quantité | Où | Certitude |
|---|---|---|---|
| Gaine isolante pour la paire torsadée rouge et noir | la longueur qui passe près des bornes du variateur, + 20 % | paire 5 V | Gaine demandée : certain (*déc*, « sleeved near the dimmer's terminals »). **À confirmer :** diamètre sur la paire torsadée, tenue en température à l'endroit choisi, tension d'isolement marquée |
| Gaine thermorétractable, petit assortiment fin | 1 | soudures sur fils, câble USB coupé du *plan* 0.2 | déduit : aucune dans les commandes |
| Ruban Kapton (polyimide) | 0, ou 1 petit rouleau | seulement si U3 doit être couché sur R17 à R21 : sa languette est au 3.3 V | certain, mais sous condition (*déc*) |
| Mousse double face | 0, ou 1 petit rouleau | dos de l'interconnexion, seulement si les quatre bases de 7.1 mm ne tiennent pas | certain, mais sous condition (*spec*, X12). **À confirmer :** la surface et sa température |

## 6. Consommables

| Quoi | Quantité | Où | Certitude |
|---|---|---|---|
| **Soudure pour électronique**, fil fin (0.5 à 0.8 mm), âme décapante « no clean » ou RMA | 1 petite bobine | les deux cartes | déduit : dans aucune commande. **Pas de soudure de plomberie** |
| **Flux pour électronique, non corrosif** (« no clean » ou RMA), stylo ou seringue | 1 | surtout les 23 demi-trous du XIAO | déduit : la graisse à souder commandée est corrosive (H314) et doit rester **loin des cartes** (*commande*) |
| Alcool isopropylique | 1 flacon | pastilles avant mesure (*plan nu*), surface sous les entretoises adhésives | Surface propre et sans graisse : certain (*spec*, X12). Produit : déduit |
| Tresse à dessouder, 2 à 3 mm environ | 1 | borniers du MAX31865 à retirer, erreurs | déduit : les borniers sont remplacés par un JST XH (*spec*) |
| Colle, une goutte par tige | 1 tube si vous n'en avez pas | support de l'écran, 4 tiges | certain (`hardware/display_mount/README.md`) ; fondre le bout des tiges au fer évite la colle. Type de colle : non précisé |
| Étiquettes ou ruban à marquer, feutre fin permanent | 1 de chaque | les dix fiches XH 2 broches sont identiques ; numéros des cartes (B1.1) | certain (*spec*, X26) |
| Pile de 1.5 V | 1 | tests du *plan*, étape 0.5 | certain (*plan*) |

## 7. Outillage

À acheter seulement si vous ne l'avez pas.

| Quoi | Pour | Certitude |
|---|---|---|
| Pied à coulisse, réglet, loupe, lampe | réception des cartes, B0.3 | certain (*plan nu*) |
| 2 aiguilles à coudre fines, pinces crocodile, grippe-fils | pastilles de U1, *plan nu* B0.2 et annexe | certain (*plan nu*) |
| Panne de fer fine | demi-trous du XIAO | certain (*spec*) |
| Pompe à dessouder | borniers du MAX31865, avec la tresse | déduit |
| Foret de 6.5 mm | trou de l'antenne SMA dans le boîtier | Diamètre : certain (*spec*). Contrôlez-le sur votre connecteur. Place du trou : pas encore choisie |
| Petite scie ou limes fines | ouvertures du boîtier (nappe, USB-C, avant) | déduit. **Ne découpez rien** avant d'avoir les fiches emboîtées (*spec*, X24) |
| Tournevis à la taille des vis M2.5 | toute la visserie | déduit |

## 8. Pas de la quincaillerie, mais manquant

- **Aucun composant électronique manquant trouvé** en comparant les commandes à la nomenclature des deux cartes. Deux réserves sont justes : 2 résistances de 1 kΩ (24 commandées, 22 posées avec R9) et aucune embase JST XH 3 broches de réserve (6 pour 6).
- Pour les tests du *plan* 0.2 et 0.4 : un câble USB à couper et, si possible, un fusible de 500 mA (1 A avec le Wi-Fi) avec son porte-fusible.
- Capteur de niveau : les vis de ses deux supports ne sont décrites nulle part. **À confirmer** avec les supports en main.
- Fixation de l'alimentation, des SSR et du variateur dans la machine : rien n'est écrit dans le dépôt, donc rien n'est compté ici.

## 9. Résumé à emporter

Quantités avec réserve. Les lignes marquées ? dépendent d'une mesure de la partie 1.

- [ ] 4 vis autotaraudeuses M2.5 x 5 mm (sinon 6 mm) ?
- [ ] 2 vis autotaraudeuses M2.5 x 18 mm et 2 de 16 mm ?
- [ ] 4 vis métal M2.5 x 6 mm
- [ ] 4 vis nylon M2.5 x 6 mm ?
- [ ] 4 rondelles M2.5, extérieur 6 mm
- [ ] 10 rondelles M2.5, extérieur 5 mm au plus, 0.5 mm
- [ ] 1 entretoise lisse M2.5 de 10 mm, 1 de 11 mm ?
- [ ] 2 entretoises hexagonales M2.5 femelle-femelle de 10 mm
- [ ] 2 entretoises nylon M2.5 femelle-femelle de 10 mm
- [ ] Fil de couleur 0.14 à 0.25 mm² : ____ m ?
- [ ] Fil 0.34 mm² rouge et noir : ____ m de chaque ?
- [ ] Gaine pour la paire 5 V : ____ m ?
- [ ] Colliers de câblage, gaine thermorétractable
- [ ] Soudure pour électronique, flux non corrosif, tresse à dessouder
- [ ] Alcool isopropylique, étiquettes, feutre fin, colle, pile 1.5 V
- [ ] **Pas** de fil secteur, **pas** de soudure ni de flux de plomberie
