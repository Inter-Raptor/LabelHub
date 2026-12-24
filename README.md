# LabelHub · CLABEL BLE

**Imprimez depuis Home Assistant, directement en Bluetooth.** Créez une étiquette pour un plat, collez-la sur la boîte et scannez son QR pour retirer une portion du stock.

[![Validation HACS et Hassfest](https://github.com/Inter-Raptor/LabelHub/actions/workflows/validate.yml/badge.svg)](https://github.com/Inter-Raptor/LabelHub/actions/workflows/validate.yml)
[Guide des 19 cartes](CARTES.md) · [Exemples YAML et Node-RED](EXEMPLES.md) · [Vidéo MP4 de 12 secondes](https://raw.githubusercontent.com/Inter-Raptor/LabelHub/main/docs/LabelHub.mp4)

![Démonstration de LabelHub, de la fiche de stock au sudoku](docs/labelhub.gif)

*Démonstration 0.4.0 bêta · CT221B · Interface de démonstration avec données fictives et Bluetooth simulé. Les QR de démonstration pointent vers une instance locale de test.*

## Version 0.7.0 · reprendre les impressions

Après la copie de `custom_components/clabel_ble`, redémarrer Home Assistant une fois et actualiser la page. Pour le premier passage à cette version, la file d’une imprimante ayant des demandes déjà dues et encore valides est mise en pause. Les travaux futurs ne déclenchent pas cette protection. La pause est conservée au redémarrage.

1. Ouvrir **File** avec un compte administrateur. **Mettre en pause** laisse finir le transfert en cours. Les envois directs, dont le bouton de test, restent indépendants.
2. Allumer l’imprimante et vérifier les aperçus. En pause, choisir **Imprimer seulement celle-ci** sur une demande disponible. Le reste de la file reste suspendu. Une demande en échec avant envoi peut aussi être testée tant qu’elle reste valide.
3. Annuler les doublons éventuels. **Reprendre la file** libère toutes les demandes en attente arrivées à échéance. Les suggestions et les états « Échec avant envoi » ou « À vérifier » ne sont pas relancés en bloc.
4. Dans **File → Connexion**, cocher **Réessayer les échecs avant envoi jusqu’à expiration** pour attendre le réveil de l’imprimante. Lorsque le signal est absent, LabelHub attend une annonce récente. En cas d’échec de connexion, le délai est commun à toute la file de cette imprimante. **Réessayer maintenant** permet de raccourcir ce délai. La reprise reste tributaire d’une connexion BLE fonctionnelle.
5. Si un transfert a pu commencer avant une interruption ou un redémarrage, la file se suspend. Vérifier le papier, puis annuler la demande si elle est sortie ou la relancer manuellement. Aucun renvoi automatique de cette demande.

### Choisir le Bluetooth local ou un relais Wi-Fi

Le mode automatique laisse Home Assistant choisir son adaptateur. Le mode local limite les connexions aux adaptateurs du serveur. Choisir un proxy précis impose ce relais, même si le Pi reçoit un signal plus fort. Aucun basculement silencieux en cas de panne. Changer de connexion suspend la file. Le réglage BlueZ concerne les adaptateurs locaux. Le choix manuel utilise deux méthodes internes de habluetooth, susceptibles d’évoluer. En cas d’incompatibilité, revenir au mode automatique.

Pour un ESP32-C3 Super Mini de 4 Mo dédié, utiliser [la configuration ESPHome](esphome/labelhub-c3.yaml). Elle a été compilée avec ESPHome 2026.12.2 et des identifiants fictifs. Aucun essai radio sur le matériel réel.

1. Créer un nouvel appareil dans ESPHome Device Builder. Conserver les valeurs générées pour le chiffrement de l’API et la mise à jour OTA dans les secrets locaux `labelhub_api_key` et `labelhub_ota_password`. Le fichier utilise aussi `wifi_ssid` et `wifi_password`. Ne publier aucun secret.
2. Copier le YAML dans le nouvel appareil, valider, compiler puis installer en USB. Utiliser un réseau 2,4 GHz accessible depuis Home Assistant. Le relais utilise un seul emplacement de connexion active, partagé avec les autres appareils BLE.
3. Ajouter le C3 à l’intégration ESPHome. Après sa détection, ouvrir **File → Connexion** et choisir **Proxy · LabelHub C3**. Garder la même imprimante. Tester une seule étiquette avant de reprendre. Le relais ne commande pas l’alimentation.

## Défis 0.6.0 · à la demande et hors ligne

![Cartes 9 × 9 sur étiquettes 50 × 30 mm et imprimante simulée](docs/mots9.png)

- **Mots croisés 9 × 9** avec cinq mots horizontaux et deux verticaux. Les numéros 6 et 7 correspondent aux deux définitions sous la grille.
- **Mots mêlés 9 × 9** avec six mots. Une réponse comme `SABLE E1-I1` indique les deux extrémités du mot sur le papier.
- **Imprimer ce défi** ajoute une copie de la grille visible. **Imprimer un autre défi** ajoute une nouvelle variante du jeu sélectionné et l’affiche immédiatement. Le bouton **Défi du jour** revient à la grille du jour sans imprimer. La file mémorise le numéro des variantes. Le générateur écarte la grille de la date choisie et les 128 dernières variantes par format, ou les 16 dernières pour la logique. Des mots individuels peuvent revenir.
- **Solution en texte** est le choix initial pour les impressions manuelles et les nouveaux programmes. Scannez le QR avec un lecteur acceptant le texte brut, même sans réseau. Les sudokus donnent une ligne par rangée, les mots croisés une réponse par numéro, les labyrinthes les déplacements D, G, H et B. Le lien reste disponible pour la correction illustrée. Les programmes déjà enregistrés conservent leur mode lien tant que vous ne les modifiez pas.

## Formats classiques et imprimante

![Les deux jeux de lettres et la fiche imprimante en simulation](docs/mots.png)

- **Mots croisés**. Quatre mots de cinq lettres sur une grille de 5 × 5. Les définitions 1 à 3 se lisent horizontalement, la quatrième verticalement.
- **Mots mêlés**. Quatre mots à retrouver dans un carré de 7 × 7. Les lettres vont vers la droite, le bas et les diagonales descendantes. La correction donne les coordonnées de chaque mot.
- **Imprimante**. Retrouvez le dernier signal Bluetooth, le rouleau configuré, le compteur d’envois, l’estimation des étiquettes restantes si elle est renseignée et les demandes à vérifier. Les données de la capture sont simulées.
- **Rouleaux**. Réglages → Rouleaux → Nouveau format propose cinq exemples de dimensions. Vérifiez la taille, le support et l’écart entre les étiquettes avant d’enregistrer le réglage pour votre imprimante.

### Papier pour la CT221B

Le [manuel CT221B, p. 39](https://imagepc.ctaiot.com/global_ctaiot/v2/pdf2/CT221B%20User%20Manual.pdf) annonce une largeur de 25 à 54 mm et une résolution de 203 dpi. LabelHub limite ses graphiques à 50 mm de large. Privilégier des étiquettes thermiques directes prédécoupées avec espace entre les étiquettes. La commande GAP de LabelHub vise ce type de rouleau. Le micrologiciel peut aussi gérer des repères noirs, mais LabelHub ne propose pas de mode dédié à ces repères. La [fiche de dépannage du modèle, question 6](https://m.media-amazon.com/images/I/91zb380rC-L.pdf) exclut le papier continu. Les anciens profils continus sont conservés pour ne pas modifier vos réglages. Pour les courses, utilisez plusieurs étiquettes ou un format plus long.

## Installation avec HACS

1. Dans HACS, ouvrir le menu ⋮ puis **Dépôts personnalisés**.
2. Ajouter `https://github.com/Inter-Raptor/LabelHub` dans la catégorie **Intégration**.
3. Rechercher **CLABEL BLE**, télécharger et redémarrer Home Assistant.
4. Dans **Paramètres → Appareils et services**, ajouter **CLABEL BLE · LabelHub** ou conserver l’entrée existante. Ouvrir LabelHub dans la barre latérale.
5. Pour découvrir le panneau sans matériel, choisir **Sans imprimante**. Pour imprimer, utiliser une CT221B réveillée et un adaptateur Bluetooth accessible à Home Assistant.

Le dépôt est proposé en installation personnalisée. Son ajout au catalogue HACS par défaut reste à faire.

## Ajouter une imprimante

Allumer la CT221B, la rapprocher de l’adaptateur Bluetooth et fermer les autres applications qui lui sont connectées. Dans **Paramètres → Appareils et services**, confirmer la découverte ou choisir **Ajouter une intégration → CLABEL BLE · LabelHub** puis sélectionner l’imprimante annoncée. Recommencer pour chaque imprimante. La configuration ne lance aucune impression.

Chaque CT221B ajoutée regroupe huit entités sur sa fiche Home Assistant.

- Un bouton pour imprimer « Hello World » sur demande.
- Un indicateur de détection récente et six capteurs pour le signal, la dernière détection, le dernier envoi, le compteur d’envois, l’estimation du rouleau et la file.
- La détection repose sur les annonces Bluetooth. Elle ne confirme ni la sortie du papier ni le niveau de batterie.

Pour les étiquettes d’autres appareils, la carte Appareils utilise ceux qui figurent déjà dans Home Assistant. Associer les équipements Zigbee via ZHA ou Zigbee2MQTT avant d’imprimer leur fiche QR.

## À découvrir

| [Accueil personnalisable](docs/accueil.png) | [Étiquette de stock avec QR](docs/etiquette.png) |
| --- | --- |
| ![Accueil bleu marine](docs/accueil.png) | ![Étiquette de lasagnes](docs/etiquette.png) |
| [Défi du jour et correction](docs/sudoku.png) | [Cartes indépendantes](docs/cartes.png) |
| ![Sudoku 6 × 6](docs/sudoku.png) | ![Cartes de stock, message et sudoku](docs/cartes.png) |

LabelHub rassemble les stocks, les petits mots du foyer, les courses et la création d’étiquettes dans un seul panneau. Chaque utilisateur choisit ses pages et ses raccourcis. Plusieurs cartes Lovelace peuvent accéder à la même base. Le serveur Home Assistant conserve les données et pilote les imprimantes localement.

## Interface bleu marine · 0.4.0

La nouvelle présentation s’applique au panneau et aux cartes. Les raccourcis, les favoris et le mode compact restent personnalisables. Pour masquer le résumé de l’imprimante sur la page d’accueil, décocher « Accueil · imprimante et file » dans Réglages puis enregistrer son affichage. Le voyant bleu indique une annonce Bluetooth récente. Le voyant orange indique une absence de signal récent ou d’imprimante configurée. Les aperçus et les dessins restent sur fond blanc.

## Avant de commencer

Le mode texte de la version précédente a imprimé sur une CT221B. Cette version conserve cette action. Un utilisateur a confirmé l’impression de jeux avec des QR lisibles sur sa CT221B. Les nouveaux jeux de lettres ont été testés sur des images simulées. Deux variantes de micrologiciel peuvent se comporter différemment. Tester une seule étiquette avant une série. Cette intégration indépendante ne constitue pas un produit officiel CLABEL.

## Installer ou mettre à jour depuis un ZIP

1. Faire une sauvegarde de Home Assistant. Conserver la version précédente hors de custom_components pour un éventuel retour en arrière.
2. Décompresser le ZIP. Copier le dossier clabel_ble entier de custom_components dans /config/custom_components/. Remplacer l'ancien dossier du même nom. Le fichier /config/custom_components/clabel_ble/manifest.json doit exister. Copier également les sous-dossiers fonts, brand, translations et www.
3. Redémarrer Home Assistant, laisser les dépendances Python s’installer puis actualiser le navigateur avec Ctrl + F5. Une connexion Internet peut être nécessaire au premier démarrage pour les dépendances.
4. Si la CT221B était déjà configurée, garder son entrée. Sinon, aller dans Paramètres → Appareils et services → Ajouter une intégration → CLABEL BLE. Allumer l’imprimante et fermer l’appli du téléphone ou du PC. On peut aussi sélectionner « Sans imprimante » pour ouvrir le panneau et ajouter une CT221B plus tard.
5. Ouvrir LabelHub dans la barre latérale avec un compte administrateur. Sous Réglages, vérifier le rouleau, les droits et l’adresse des QR. Pour une CT221B qui fonctionnait avec prefer_ble, ouvrir les réglages de cette imprimante et activer la préférence BLE locale. Elle est optionnelle et dépend de BlueZ.
6. Essayer d’abord le bouton Imprimer Hello World, puis Étiquette → Texte simple. Ensuite créer un produit fictif, ouvrir sa fiche et utiliser Étiquette QR. Comparer le résultat à l’aperçu. Vérifier la lisibilité et les marges, puis scanner le QR depuis un téléphone connecté à Home Assistant.

Aucune impression n’est lancée pendant l’ajout de l’intégration. Les demandes déjà enregistrées en attente peuvent être traitées après un redémarrage. Pour revenir à la version précédente, arrêter la file, remettre l’ancien dossier et redémarrer. Les données de LabelHub restent dans le stockage de Home Assistant.

## Défi du jour

1. Dans LabelHub → Réglages, vérifier que le rouleau de l’imprimante mesure 50 × 30 mm. Les défis acceptent les étiquettes rectangulaires de 50 mm de large et 30 à 160 mm de haut avec un espace entre les étiquettes. Le dessin occupe 50 × 30 mm.
2. Ouvrir Défi du jour. Choisir le sudoku 6 × 6, réveiller l’imprimante puis toucher « Imprimer ce défi ». Le 9 × 9 a de petites cases. En mode lien, le QR ouvre la correction avec le compte Home Assistant du téléphone. Le bouton « Voir la solution » fonctionne également sans impression. Le lien contient la date, le jeu et, pour les variantes, leur numéro. Conserver la même adresse Home Assistant pour les anciens QR.
3. Dans « Rendez-vous du foyer », un administrateur choisit le mode, les jours, l’heure locale de Home Assistant, le jeu et l’imprimante. Enregistrer le programme. Par défaut tout envoi programmé est désactivé. Pour une imprimante qui s’endort, choisir la préparation dans la file et valider à la main après réveil. L’intégration ne réveille pas une imprimante éteinte. La file doit être activée pour le mode avec validation.
4. Le jeu en alternance suit un cycle calendaire de huit jours avec une question, deux sudokus, deux grilles de mots mêlés, un labyrinthe et deux grilles de mots croisés. Les questions de logique et de calcul utilisent 13 familles avec des nombres variables. La génération est locale et déterministe. Une même date et un même jeu redonnent le même défi avec cette version.

Un seul programme est partagé par le foyer. Aucun rattrapage à l’enregistrement. Si Home Assistant redémarre dans les 15 minutes suivant l’heure choisie, il peut encore créer le défi du jour. Au-delà, il attend le prochain créneau. Changer ou couper le programme annule le défi automatique encore en attente, sans interrompre une transmission en cours. Les impressions manuelles sont indépendantes. Masquer un onglet personnel laisse le programme actif. Pour l’arrêter, sélectionner Désactivé puis enregistrer, ou couper le module pour le foyer.

Carte facultative pour un tableau de bord

```yaml
type: custom:labelhub-card
module: daily
title: Défi du jour
```

## Personnalisation

Le menu initial se limite aux stocks, messages, étiquettes, courses, file et défi du jour. Le bouton Personnaliser donne accès aux autres modules. Les profils Stock et Messages appliquent immédiatement une disposition. Tout afficher rétablit les raccourcis des fonctions autorisées. Les flèches changent l’ordre des onglets et des tuiles. Après les modifications manuelles, enregistrer l’affichage.

Dans « Mes pages », créer par exemple Cuisine, sélectionner un lieu et cocher Stocks, Messages et Courses. Créer une autre page Atelier et sélectionner Électronique. Choisir ensuite la page de démarrage. Le profil de chaque compte est partagé par ses appareils. Les pages personnelles peuvent aussi être ouvertes quand le module est masqué dans le menu. Le réglage du foyer reste prioritaire.

Le panneau est réservé par défaut aux administrateurs. Le partage est collectif et donne accès aux données et à l’impression à tous les utilisateurs Home Assistant authentifiés. La case « Pour » est une indication lisible par le foyer. Les messages, images, fichiers, historiques et QR Wi-Fi ne sont pas confidentiels entre membres. Un message programmé peut être visible dans l’aperçu de la file. Le masquage d’un onglet est un choix de présentation. Les actions Home Assistant et les entités suivent aussi les permissions Home Assistant. Ne pas activer le partage sur une instance comprenant des comptes non fiables.

## Cartes indépendantes

La version 0.7.0 propose 19 cartes spécialisées avec éditeur visuel. Voir [le guide des cartes et les exemples YAML](CARTES.md). Les exemples suivants décrivent la carte générique conservée pour les anciens tableaux de bord.

Ajouter une carte manuelle par usage. Le module JavaScript est enregistré par l’intégration.

```yaml
type: custom:labelhub-card
module: stock
title: Congélateur
# place: "identifiant affiché dans Emplacements"
```

```yaml
type: custom:labelhub-card
module: messages
title: Petits mots
```

Noms disponibles : home, stock, messages, shopping, print, devices, studio, qr, queue, history, daily, settings. Chaque carte ouvre son module, même si celui-ci est masqué dans le menu personnel. Si une carte est inconnue après une mise à jour, vider le cache du navigateur puis vérifier les journaux de clabel_ble.

## Fonctionnement quotidien

- **Stock**. Créer un lieu comme « Congélateur / Tiroir 1 ». Choisir Congélation pour préremplir la date du jour. La DLC d’origine, la DDM et la date cible sont saisies séparément. Le programme ne calcule pas la durée de conservation. Pour 5 sachets, saisir 1 en quantité et 5 fiches. Pour un tiroir de résistances, faire une seule fiche et saisir la quantité réelle. Le QR reste identique lors des mouvements. Le retrait, la consommation et le déplacement demandent confirmation. Une fiche à zéro reste dans Épuisés. L’annulation revient au dernier état des champs, hors photo.
- **QR**. Choisir une adresse Home Assistant pérenne, accessible par le téléphone, sans jeton ni paramètres. Une modification ultérieure ne redirige pas les anciens QR. Un QR produit contient l’URL et une référence, sans clé d’accès. La connexion à HA reste nécessaire. Ouvrir le lien avec l’appareil photo ou charger une photo via Scanner. Le décodage QR local utilise jsQR en complément du navigateur. Les codes commerciaux nécessitent BarcodeDetector ou la saisie manuelle. L’application retrouve les fiches locales par code. Aucun catalogue externe.
- **Messages**. Publier ou programmer un mot, une photo ou un dessin. Le lecteur confirme lui-même la lecture. La suppression d’un message ne supprime pas sa demande d’impression. Annuler celle-ci dans File. Les actions Node-RED et les événements permettent un raccordement à Puiko.
- **Courses**. Utiliser une entité todo de Home Assistant. Cocher uniquement ce qu’il faut imprimer. La sélection ne valide pas les courses. Sur CT221B, utilisez des étiquettes prédécoupées.
- **Appareils**. Choisir un appareil proposé par le registre du navigateur. Le QR ouvre le passeport avec ses entités accessibles, son lien HA et son historique d’entretien. Les appareils visibles varient selon les droits.
- **Studio**. Ouvrir un modèle ou partir de zéro, ajouter un élément, déplacer et redimensionner avec la poignée. Les coordonnées sont en millimètres, la taille typographique maximale en points imprimante. Pour les variables, utiliser {{produit}}, {{date}}, {{heure}} ou {{sensor.mon_capteur}}. Le navigateur propose la valeur de l’état accessible pour une entité. Les actions serveur prennent leurs valeurs dans variables. Ces champs n’exécutent aucun script. Exporter le modèle avant de le remplacer. Les formats ronds peuvent rogner les coins.
- **Polices**. Trois familles Liberation, avec variantes gras et italique. Pour ajouter une police personnelle, déposer un fichier TTF ou OTF de confiance dans /config/labelhub_fonts/ puis redémarrer. Le fichier local fournit son propre style. Installer séparément les polices si le modèle change de serveur.
- **Rouleaux**. Réglages → Nouveau format. Largeur logicielle de 20 à 50 mm, hauteur de 10 à 160 mm, grille de 8 points par millimètre. Vérifier les limites du matériel. Le rouleau par défaut fait 50 × 30 mm et suppose 2 mm d’écart, à ajuster. Les commandes SIZE et GAP peuvent modifier le réglage de l’imprimante. Sélectionner le profil approprié avant de changer de support.
- **Veille**. La détection repose sur les annonces de moins de 60 secondes. Elle ne prouve ni l’alimentation ni l’absence de papier. Les notifications persistantes sont optionnelles et le délai d’absence configurable. Le signal est celui de la dernière annonce. Le maintien éveillé et le réveil matériel ne sont pas implémentés.
- **File**. Le serveur sérialise par imprimante. Une suggestion attend validation. La relance automatique des erreurs de connexion avant tout envoi est désactivée initialement. Si activée, elle attend successivement 30, 60, 120 puis 240 secondes entre les essais, sauf retour du signal ou reprise manuelle, jusqu’à expiration (24 heures par défaut). Le traitement programmé passe toutes les 30 secondes. Une interruption en cours d’envoi demande une vérification manuelle et ne provoque pas de nouvelle impression automatique. La mention « Envoyé » indique un transfert BLE terminé, sans confirmation mécanique. Le compteur concerne la file LabelHub, hors impressions directes et application constructeur. Un lot bloqué par un module désactivé pourra repartir lors de sa réactivation. Annuler les demandes inutiles avant de le masquer.
- **Données**. Les données sont locales dans le Store clabel_ble.labelhub. Ne pas éditer directement ce fichier. Prévoir des sauvegardes complètes. L’export JSON du stock inclut lieux et fiches. Le CSV à séparateur point-virgule permet de réimporter des champs courants et ajoute les lignes sans dédoublonnage. Tester sur une ligne. Les noms ou identifiants de lieux doivent correspondre. L’historique vise un usage familial (500 mouvements, 100 messages, 60 travaux terminés après traitement). Les photos multiplient le volume des sauvegardes.

## Actions et publication

Voir [EXEMPLES.md](EXEMPLES.md) pour le YAML, les événements et les exemples Node-RED.

## Vérification et crédits

Tests Python dans un environnement de développement Home Assistant Core avec Bluetooth, USB, qrcode, python-barcode, Pillow et zxing-cpp (décodage de test). Lancer python -m unittest discover -s tests -v à la racine. Les tests simulent la radio. Bibliothèques tierces embarquées : polices Liberation (SIL Open Font License, voir fonts/LICENSE.txt) et jsQR (Apache 2.0, voir www/jsqr-LICENSE.txt). Les sources du projet sont incluses.

Le code original de LabelHub est distribué sous [licence MIT](LICENSE) © 2026 Inter-Raptor. Les polices Liberation et jsQR conservent leurs licences respectives.
