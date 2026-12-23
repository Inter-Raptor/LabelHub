# Créer son tableau de bord LabelHub

Depuis le tableau de bord Home Assistant, passer en mode modification, ajouter une carte et chercher **LabelHub**. Choisir la carte dédiée, puis choisir son titre, son format, sa finition et son thème. Enregistrer et répéter pour les autres cartes. Chaque exemplaire garde ses propres réglages. La flèche en haut à droite ouvre la page complète à l’intérieur de la carte. La flèche de retour rétablit la vue rapide.

Pour créer une carte en YAML, ouvrir LabelHub → Réglages → Cartes Lovelace, ou utiliser un exemple ci-dessous dans une carte manuelle. L’ancienne carte custom:labelhub-card fonctionne toujours avec son champ module. Les cartes dédiées portent directement le nom de leur fonction.

## Les 19 cartes

| Type après custom:labelhub- | Fonction |
| --- | --- |
| home | Raccourcis vers les modules visibles du compte |
| stock | Ajout, scan, retrait d’une unité après confirmation, raccourci vers la fiche |
| messages | Publication, lecture, réponse et impression |
| love | Carte Entre nous avec trois raccourcis pour composer un petit mot. Le texte reste modifiable avant l’envoi |
| crossword | Mots croisés 5 × 5 ou 9 × 9, définitions et correction |
| wordsearch | Mots mêlés et emplacements des quatre ou six mots |
| printer | Fiche de l’imprimante sélectionnée, signal Bluetooth et file |
| daily | Défi en alternance, choix de la date, correction et impression |
| sudoku | Sudoku 6 × 6 par défaut, choix du 9 × 9 |
| logic | Question de logique et explication |
| maze | Labyrinthe et trajet de la solution |
| print | Texte libre avec aperçu graphique ou envoi simple |
| shopping | Liste de tâches Home Assistant, ajout et sélection des lignes à imprimer |
| devices | Recherche des appareils et accès à leur fiche |
| qr | Texte ou lien et légende pour un QR |
| studio | Raccourcis vers les modèles à remplir |
| queue | État Bluetooth, file en cours et validation des suggestions |
| history | Dernières impressions et mouvements du stock |
| settings | Accès aux réglages et état de l’imprimante |

Les messages et les petits mots utilisent la même boîte partagée. Le destinataire est une indication. Les utilisateurs autorisés du foyer peuvent consulter et imprimer ces messages. Seuls les comptes de confiance doivent avoir accès à LabelHub. Les programmes de jeux sont communs au foyer. Ajouter une carte ne programme aucune impression.

## Présentation

- **format** accepte compact, normal, wide (large), tall (haut) et strip (bandeau). Les contenus se replient selon la place disponible. Le bandeau passe sur une ligne sur grand écran. Le format haut donne plus de place aux listes et à la saisie.
- **theme** accepte marine, black, rose, forest, plum, paper et ha. Ce dernier reprend les couleurs du thème Home Assistant. Le papier et les dessins restent blancs.
- **look** accepte soft (arrondi), line (minimal) et frame (encadré).
- **title** définit le titre. Pour stock et messages, **limit** règle le nombre de lignes visibles de 1 à 20.
- **printer** sélectionne l’identifiant de l’entrée de l’imprimante. Utiliser l’éditeur pour le sélectionner. En son absence, la préférence du compte s’applique si disponible.
- Pour chaque stock, choisir l’emplacement dans l’éditeur. Le paramètre **place** attend un identifiant interne. Le filtre ne limite pas les droits de l’utilisateur.
- **game** accepte mix, q, s, g, m, c, w, x, f pour l’alternance, la logique, les sudokus 6 × 6 et 9 × 9, le labyrinthe, les mots croisés 5 × 5, les mots mêlés 7 × 7, les mots croisés 9 × 9 (x) et les mots mêlés 9 × 9 (f). **recipient** préremplit le destinataire des messages. **todo** préremplit une liste de tâches. **text** préremplit un QR ou un texte libre.

Les sections de Home Assistant contrôlent la largeur réellement disponible. Redimensionner la carte ou la section si nécessaire. Une carte haute peut s’allonger selon le nombre d’éléments. Les cartes intégrées ne modifient pas le thème général de Home Assistant.

## Exemples prêts à coller

Une carte par bloc YAML. Choisir ensuite le lieu et la personne dans l’éditeur.

```yaml
type: custom:labelhub-stock
title: Mes réserves
format: tall
limit: 6
theme: marine
look: soft
```

```yaml
type: custom:labelhub-love
recipient: Mon amour
format: normal
theme: rose
look: soft
limit: 1
```

```yaml
type: custom:labelhub-sudoku
format: wide
theme: plum
look: frame
game: s
```

```yaml
type: custom:labelhub-queue
format: strip
theme: black
look: line
```

```yaml
type: custom:labelhub-shopping
format: compact
theme: forest
```

Si le navigateur affiche une carte inconnue, vérifier que l’intégration est chargée, redémarrer Home Assistant après la copie et vider le cache du navigateur. Tester un module en mode manuel avant de programmer une impression.

## Jeux de lettres et suivi de la CT221B

```yaml
type: custom:labelhub-crossword
format: compact
theme: marine
```

```yaml
type: custom:labelhub-wordsearch
format: compact
theme: forest
```

```yaml
type: custom:labelhub-printer
format: normal
theme: black
```

Les jeux de lettres utilisent le module Défi du jour. La fiche de la CT221B utilise le module File. Le compteur concerne les travaux de la file et ne couvre pas les envois directs par bouton ou par l’action clabel_ble.print_label. Le niveau de batterie et la sortie effective du papier ne sont pas mesurés.
