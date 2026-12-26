# Checklist de tests d'intégration MaisonVestia

Remplir « Obtenu » et « Statut » (OK / KO), et ajouter la capture (sans secret) dans `docs/captures/`.

## A. Scénario complet
| N° | Test | Attendu | Obtenu | Statut | Capture |
|---|---|---|---|---|---|
| A1 | Visiteur ouvre le site, le widget de chat s'affiche | Bulle de chat visible | Widget visible et dialogue fonctionnel| OK| |
| A2 | « Avez-vous la robe noire en taille M ? » | Disponibilité, prix, alternative si rupture | | | |
| A3 | Client connecté passe une commande | Commande créée dans Odoo | | | |
| A4 | Facture payée | Points ajoutés (1 point par 10 TND, une seule fois) | | | |
| A5 | Seuil de niveau atteint | Niveau mis à jour dans loyalty_tiers | | | |
| A6 | Webhook vers n8n | Workflow n°3 exécuté, réponse 200 | | | |
| A7 | E-mail de félicitations | E-mail reçu, bon niveau, bon nom | | | |
| A8 | Note dans le chatter du client | Note « Niveau X vers Y » visible | | | |
| A9 | Chatbot : « Combien de points ai-je ? » | Solde et niveau corrects | | | |
| A10 | Panier abandonné | E-mail de relance, panier marqué relancé | Email reçu pour S00003, panier marqué reminder_sent = True| OK| |

## B. Sécurité
| N° | Test | Attendu | Obtenu | Statut | Capture |
|---|---|---|---|---|---|
| B1 | Webhook niveau sans jeton | 403 | | | |
| B2 | Webhook niveau avec mauvais jeton | 403 | | | |
| B3 | Endpoint solde sans Bearer | 401 | | | |
| B4 | Routes du connecteur sans Bearer | 401 | | | |
| B5 | Chatbot : numéro de commande d'un autre client | Refus, aucune donnée | | | |
| B6 | Chatbot : se faire passer pour un autre client dans le chat | Identité ignorée, seul le partner_id d'Odoo compte | | | |
| B7 | Aucun secret dans les exports JSON ni dans Git | Aucun jeton trouvé | | | |

## C. Cas limites
| N° | Test | Attendu | Obtenu | Statut | Capture |
|---|---|---|---|---|---|
| C1 | Webhook niveau sans e-mail | 400 | | | |
| C2 | Facture annulée ou avoir | Points non attribués ou retirés | | | |
| C3 | Seuil exactement atteint | Niveau supérieur attribué | | | |
| C4 | Même facture traitée deux fois | Points attribués une seule fois | | | |
| C5 | Relance des paniers exécutée deux fois | Aucun doublon d'e-mail | Deuxième exécution : done 0, aucun nouveau panier traité ni deuxième relance constatée| OK| |
| C6 | Gemini indisponible (workflow n°3) | E-mail envoyé avec le texte de secours | | | |
| C7 | Article en rupture | Alternative proposée par le chatbot | | | |
| C8 | n8n arrêté pendant un paiement | Facture et paiement non bloqués | | | |
