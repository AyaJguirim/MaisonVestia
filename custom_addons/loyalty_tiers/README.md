# Module Fidélité MaisonVestia (loyalty_tiers)

## Règles
- 1 point par 10 TND à la facture payée, une seule fois par facture.
- Niveaux : Bronze (0), Argent (100), Or (500). Utiliser ses points ne fait pas baisser le niveau.
- Remise : 10 points = 1 TND, bouton « Utiliser mes points » sur la facture en brouillon.
- Un avoir ou une remise en brouillon corrige les points.

## Paramètres système
- loyalty_tiers.n8n_webhook_url : http://n8n:5678/webhook/niveau-fidelite
- loyalty_tiers.n8n_webhook_token : jeton du webhook (jamais dans Git)
- loyalty_tiers.api_token : jeton de l'endpoint solde (jamais dans Git)

## Accès
- Menu « Fidélité » (responsable), page client /my/points.
- GET /loyalty_tiers/api/balance?partner_id=<id> avec Authorization: Bearer <jeton>.
  Réponse : partner_id, points, tier. Erreurs : 401, 404.

## Tests réalisés
- 990 TND : 99 points, Bronze.
- puis 10 TND : 100 points, Argent, e-mail reçu.
- Facture de 10 TND remise en brouillon : 99 points, Bronze.
- Avoir total d'une facture de 1200 TND : 0 point, Bronze.
- 120 points utilisés sur 50 TND : total 38 TND, puis 3 points gagnés.
- Endpoint : 200 avec jeton, 401 sans jeton.

## Limites
- La remise en % des niveaux est enregistrée mais pas appliquée automatiquement.
- L'utilisation des points se fait sur la facture, pas dans le panier du site.