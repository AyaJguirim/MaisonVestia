# Données de test MaisonVestia

Créées par le module `custom_addons/maisonvestia_demo`. Les identifiants
(partner_id, id des produits) changent d'un PC à l'autre : ne jamais les coder en dur.

## Comptes de test (portail)

| Client | Login | Mot de passe | Ville |
|---|---|---|---|
| Sami Ben Ali | client1@example.com | client123 | Sousse |
| Ines Trabelsi | client2@example.com | client123 | Monastir |
| Youssef Haddad | client3@example.com | client123 | Mahdia |

Mots de passe de test uniquement, pour une base locale. Pour recevoir réellement
les e-mails (relance, changement de niveau), remplacer l'e-mail du contact par
une adresse de test personnelle dans votre base.

## Catalogue

| Produit | Catégorie | Prix (TND) | Tailles | Couleurs | Stock |
|---|---|---|---|---|---|
| Robe noire | Femme | 129 | S, M, L | Noir | S : 0, **M : 5**, L : 3 |
| Robe d'été fleurie | Femme | 89 | S, M, L | Blanc, Bleu marine | 10 par variante |
| Jean slim | Femme | 99 | XS, S, M, L | Bleu marine | 10 par variante |
| Chemise en lin | Homme | 79 | M, L, XL | Blanc, Beige | 10 par variante |
| Pull col rond | Homme | 95 | M, L, XL | Noir, Beige | **0 partout (rupture)** |
| Pantalon chino | Homme | 85 | M, L, XL | Beige, Noir | 10 par variante |
| Sac en cuir | Accessoires | 149 | – | Noir, Beige | 10 par variante |
| Écharpe en laine | Accessoires | 45 | – | – | 10 |

Le stock indiqué est celui avant les commandes ci-dessous (la commande livrée
retire 1 jean slim S et 1 sac noir).

## Cas de test pour le chatbot (D)

- « Avez-vous la robe noire en taille M ? » → oui, 5 en stock, 129 TND.
- « Et en taille S ? » → rupture, proposer M ou L.
- « Le pull col rond en L ? » → rupture totale.

## Commandes

| Client | Statut | Contenu | Utilité |
|---|---|---|---|
| Sami Ben Ali | Devis (brouillon) | 1 robe d'été M blanc | statut « devis » |
| Ines Trabelsi | Confirmée, non livrée | 2 chemises en lin L blanc | suivi de commande (D) |
| Youssef Haddad | Livrée, facturée, payée | 1 jean slim S + 1 sac noir | points de fidélité (C) |
| Sami Ben Ali | Panier du site non confirmé, vieux de 5 h | 1 pantalon chino L beige | relance des paniers (E) |

Les références (S00001…) dépendent de l'ordre de création dans votre base :
les lire dans Ventes → Commandes.
