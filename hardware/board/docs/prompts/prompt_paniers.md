# Mise à jour des paniers de composants (Reichelt et Funduino)

## Contexte

Carte de machine à café, deux PCB (porteuse et interconnexion) dont la commande PCBWay est prête : n'y touche pas.
Il reste à mettre à jour les paniers de composants sur Reichelt (boutique française, reichelt.com/fr) et Funduino
(funduino.com/fr), pour qu'ils correspondent à la liste du dépôt.

Dépôt : `C:\Users\Vivien\Desktop\coffee\projets\esp32_coffee_screen`, branche `main`.

## À lire d'abord

1. `git fetch`, puis compare avec `origin/main` et signale tout écart (j'ajoute parfois des notes depuis le cloud).
2. `docs/order_list.md` : **seul le tableau du haut et la liste Funduino qui le suit font foi**. Tout ce qui est marqué
   « HISTORY » est périmé, ne commande rien à partir de ces listes.
3. `docs/review_2026-12-16.md` si une quantité te semble étrange.

## Ce que je veux

- Ouvre les paniers avec mon navigateur (Claude in Chrome). Si un panier existe déjà, **compare-le d'abord** avec la liste
  et montre-moi les écarts (manquant, en trop, quantité fausse) avant de modifier. Ne supprime rien sans me le dire.
- Mets les paniers à jour : références et quantités de la liste.
- Vérifie pour chaque article le **prix et le stock** dans le panier (ceux de la liste datent du 2026-12-16 et 17). Pour un
  article indisponible, propose un remplacement vérifié sur sa fiche, sans l'ajouter avant mon accord.
- Le 470 Ω se trouve en cherchant « METALL 470 » (vu sur reichelt.de, pas par la recherche de la boutique française).
- Funduino : les pages répondaient « 429 » le 16. Vérifie aussi la plage de fil des cosses à sertir, non lue.

## Questions à me poser avant d'ajouter

1. **Fil** : la liste contient deux torons de 0,14 mm² (noir et rouge, art. 10298 et 10297) ajoutés par moi. Les contacts
   prévus visaient du 0,25 mm² (AWG24), et l'AWG22 avait été choisi pour les SSR et les interrupteurs. On m'a conseillé le
   0,25 mm² : propose-moi l'article Reichelt correspondant et demande-moi lequel garder.
2. **Mes ajouts non vérifiés** (attaches de câble art. 114109 et 114110, graisse à souder art. 335219) : lis leurs fiches,
   donne prix et stock, et demande-moi si je les garde.
3. **XIAO ESP32-S3 Plus et Adafruit AW9523** : ils ne sont pas dans ces paniers. Demande-moi si je les ai déjà.

La visserie et les entretoises M2,5 viennent du magasin de bricolage : hors paniers.

## Règles

- Réponds-moi en français. Les documents du dépôt sont en anglais.
- **Ne passe aucune commande, ne paie rien, ne valide aucune étape de paiement et ne saisis aucune donnée personnelle.**
  Si un site demande une connexion, arrête-toi et demande-moi de me connecter.
- Une fois les paniers à jour, reporte les prix, stocks et changements dans le tableau du haut de `docs/order_list.md` et
  corrige le total. Garde les fins de ligne du fichier, jamais `sed -i`.
- Commit local seulement, en n'ajoutant que tes fichiers (pas `fabrication/kicad/lib/__pycache__/`). **Ne pousse que si
  j'écris « pousse ».** Un commit local sur `docs/decisions.md` peut déjà être en attente : laisse-le tel quel.

## Fin attendue

Un récapitulatif par boutique : nombre d'articles, total hors port, port, articles remplacés ou manquants, et ce qu'il me
reste à décider.
