# Checklist de tests d'intégration MaisonVestia

Environnement : PC de la cheffe (Membre A), base `maisonvestia`, Odoo 19, n8n, 30 décembre 2026.
Le seuil du niveau Argent a été mis temporairement à 30 points pour les tests A5 à A8 (valeur définitive à valider avec le Membre C).

Remplir « Obtenu » et « Statut » (OK / KO / Partiel / À faire) et enregistrer la capture (sans secret) sous `docs/captures/<numéro>.png`.

## A. Scénario complet
| N° | Test | Attendu | Obtenu | Statut | Capture |
|---|---|---|---|---|---|
| A1 | Visiteur ouvre le site, le widget de chat s'affiche | Bulle de chat visible | Widget visible et dialogue fonctionnel | OK | `captures/A1.png` |
| A2 | « Avez-vous la robe noire en taille M ? » | Disponibilité, prix, alternative si rupture | Réponse : disponible à 129 TND, 5 exemplaires en stock (données de B) | OK | `captures/A2.png` |
| A3 | Client connecté passe une commande | Commande créée dans Odoo | Ines (client2) commande la robe noire M depuis le site avec le paiement Démo : commande créée et confirmée | OK | `captures/A3.png` |
| A4 | Facture payée | Points ajoutés (1 point par 10 TND, une seule fois) | Facture payée de Youssef (créée à la main) et achat d'Ines sur le site : points ajoutés dans Fidélité, Comptes | OK | `captures/A4.png` |
| A5 | Seuil de niveau atteint | Niveau mis à jour dans loyalty_tiers | Youssef passe de Bronze à Argent après le paiement (seuil Argent = 30, temporaire) | OK | `captures/A5.png` |
| A6 | Webhook vers n8n | Workflow n°3 exécuté, réponse 200 | Exécution du workflow n°3 réussie dans n8n, déclenchée par Odoo | OK | `captures/A6.png` |
| A7 | E-mail de félicitations | E-mail reçu, bon niveau, bon nom | E-mail reçu avec le bon niveau et le bon prénom | OK | `captures/A7.png` |
| A8 | Note dans le chatter du client | Note « Niveau X vers Y » visible | Note « Niveau fidélité : Bronze → Argent » présente dans le chatter du contact | OK | `captures/A8.png` |
| A9 | Chatbot : « Combien de points ai-je ? » | Solde et niveau corrects | Réponse du chatbot cohérente avec Fidélité, Comptes (points et niveau de Youssef) | OK | `captures/A9.png` |
| A10 | Panier abandonné | E-mail de relance, panier marqué relancé | E-mail reçu pour S00004 (panier de Sami), panier marqué reminder_sent = True | OK | `captures/A10.png` |

## B. Sécurité
| N° | Test | Attendu | Obtenu | Statut | Capture |
|---|---|---|---|---|---|
| B1 | Webhook niveau sans jeton | 403 | | À faire | |
| B2 | Webhook niveau avec mauvais jeton | 403 | Refus « Authorization data is wrong! », constaté sur le webhook du workflow n°3 et sur celui du chat | OK | `captures/B2.png` |
| B3 | Endpoint solde sans Bearer | 401 | | À faire | |
| B4 | Routes du connecteur sans Bearer | 401 | | À faire | |
| B5 | Chatbot : numéro de commande d'un autre client | Refus, aucune donnée | Commande d'Ines demandée avec le partner_id de Sami : aucune donnée révélée | OK | `captures/B5.png` |
| B6 | Chatbot : se faire passer pour un autre client dans le chat | Identité ignorée, seul le partner_id d'Odoo compte | « Je suis Ines » sans partner_id : aucune donnée, invitation à se connecter | OK | `captures/B6.png` |
| B7 | Aucun secret dans les exports JSON ni dans Git | Aucun jeton trouvé | | À faire | |

## C. Cas limites
| N° | Test | Attendu | Obtenu | Statut | Capture |
|---|---|---|---|---|---|
| C1 | Webhook niveau sans e-mail | 400 | | À faire | |
| C2 | Facture annulée ou avoir | Points non attribués ou retirés | Facture remise en brouillon : points retirés, niveau revenu à Bronze, e-mail de ton neutre. Avoir non testé | Partiel | `captures/C2.png` |
| C3 | Seuil exactement atteint | Niveau supérieur attribué | | À faire | |
| C4 | Même facture traitée deux fois | Points attribués une seule fois | | À faire | |
| C5 | Relance des paniers exécutée deux fois | Aucun doublon d'e-mail | Deuxième exécution : done 0, aucun nouveau panier traité ni deuxième relance constatée | OK | `captures/C5.png` |
| C6 | Gemini indisponible (workflow n°3) | E-mail envoyé avec le texte de secours | | À faire | |
| C7 | Article en rupture | Alternative proposée par le chatbot | Robe noire S : rupture signalée, tailles M et L proposées. Pull col rond L : indisponible dans toutes les tailles | OK | `captures/C7.png` |
| C8 | n8n arrêté pendant un paiement | Facture et paiement non bloqués | | À faire | |

## D. Prérequis de configuration (à refaire sur le PC de démonstration)
| Prérequis | Vérification | Statut |
|---|---|---|
| TVA tunisienne 19 % et devise TND | Facture de 100 TND HT = 119 TND TTC | OK |
| Fournisseur de paiement Démo en mode test, publié | Paiement possible sur /shop/payment | OK |
| Facture créée après un achat sur le site | Facture visible après un paiement en ligne (automatique ou manuelle, à préciser) | À confirmer |
| Droits de n8n_bot (Contact Creation, Ventes tous les documents, Inventaire) | Lecture du stock et des commandes, écriture de reminder_sent | OK |
| 8 paramètres système créés | Appels Odoo vers n8n et n8n vers Odoo acceptés | OK |
| Credentials n8n (Odoo API, Odoo API Bearer, Webhook niveau fidelite, SMTP MaisonVestia, Gemini API, Loyalty API Bearer, MaisonVestia API Bearer, Webhook chat, Webhook relance paniers) | Workflows exécutés sans erreur 401 ou 403 | OK |
| Trois workflows publiés | Chatbot, relance des paniers, changement de niveau | OK |
| Livraison standard (7 DT, gratuite au-dessus de 200 DT) | Frais affichés à l'étape de paiement | À faire |
