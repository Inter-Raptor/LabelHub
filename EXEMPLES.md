# Actions Home Assistant et Node-RED

Dans Outils de développement → Actions → Mode YAML, coller un seul bloc. Un appel de file réussi confirme l'enregistrement de la demande. Contrôler ensuite le panneau File. Si plusieurs CT221B sont configurées, ajouter printer avec l'identifiant de l'entrée d'intégration. Le sélecteur de l'action print_label permet de le retrouver en passant du mode visuel au YAML.

## Texte direct, sans file

```yaml
action: clabel_ble.print_label
data:
  text: "Bonjour"
  prefer_ble: true
```

Utiliser prefer_ble seulement si le contrôleur BlueZ l’accepte. La préférence temporaire est restaurée dans la mesure du possible. Si Home Assistant s’arrête brutalement, la préférence peut rester sur LE. Cette action historique ne dépend pas du panneau.

## Suggestion à approuver sur le dashboard

```yaml
action: clabel_ble.suggest_label
data:
  title: "Atelier"
  text: "Réassort de composants"
  ttl: 120
```

Pour lancer sans validation, remplacer suggest_label par queue_label. Pour utiliser le texte TSPL simple, ajouter native: true. Les champs ttl et due sont respectivement un délai en minutes après la date programmée et un horodatage Unix en secondes. Le nombre de copies va de 1 à 20.

## Ajouter deux sachets

Renseigner l’adresse Home Assistant sous Réglages pour les QR lancés par des automatisations. Le champ location désigne le nom exact de l’emplacement. On peut le remplacer par place avec un identifiant.

```yaml
action: clabel_ble.add_product
data:
  name: Poulet
  location: Congélateur
  category: Congélation
  freeze: today
  qty: 1
  unit: sachet
  weight: 850 g
  portions_count: 2
  print_label: false
```

Chaque fiche obtient un identifiant différent. Passer print_label à true pour demander leurs étiquettes. Si une demande combinée échoue lors de sa préparation, les fiches ne sont pas créées. Une erreur Bluetooth après mise en file ne supprime pas la fiche.

## Réduire une quantité

```yaml
action: clabel_ble.consume
data:
  id: "identifiant_sur_la_fiche"
  amount: 1
```

- restock utilise id et amount pour augmenter la quantité.
- move_product prend id et place.
- remove_product met à zéro la quantité de id.
- print_product prend id. print_location utilise l’identifiant du lieu comme id.
- print_stock accepte un id de lieu facultatif. En son absence, il prépare le stock actif complet, sept lignes par étiquette.

## Message à la maison

```yaml
action: clabel_ble.send_message
data:
  to: Foyer
  text: "Pensez au sac de sport"
  print_label: false
```

## Modèle du studio

```yaml
action: clabel_ble.print_template
data:
  template: Composant
  variables:
    reference: "ESP32-C3"
    valeur: "3,3 V"
    tiroir: "A-12"
  copies: 1
```

Pour une valeur dynamique, placer le modèle Jinja dans le champ YAML de l’automatisation Home Assistant. Les expressions des éléments du studio sont de simples noms entre doubles accolades.

## Node-RED

Avec les nœuds Home Assistant, choisir un nœud Action, sélectionner le serveur et l’action clabel_ble.queue_label. Pour un texte venant de msg.payload, configurer Data en JSONata avec cette expression.

```jsonata
{"text": $string(payload), "title": "Node-RED", "native": true, "copies": 1}
```

Le mode natif est limité à une ligne de 48 caractères simples. Pour une suggestion, utiliser clabel_ble.suggest_label. Les événements clabel_ble_job indiquent le résultat d’un transfert avec id, printer et status. labelhub_change fournit action et id pour les modifications du stock, des messages et de l’entretien. clabel_ble_updated expose les résultats des actions de service du panneau, notamment ids pour les portions. Aucun message n'est envoyé automatiquement à Puiko.
