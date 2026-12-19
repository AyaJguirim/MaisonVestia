# MaisonVestia

Plateforme e-commerce intelligente (boutique de vêtements) : Odoo 19 + n8n + Google Gemini.
Projet final, Gestion de la technologie de l'information, ISG Sousse, 3ème LIG, 2026/2027.

## Équipe
Jguirim Aya (cheffe), Jmaguer Islem, Sfexi Maram, Houas Yassine, Gafsi Montaha.

## Architecture
| Composant | Rôle | Accès navigateur |
|---|---|---|
| Odoo 19 (`odoo:19.0`) | Boutique, stock, ventes, facturation, modules custom | http://localhost:8069 |
| PostgreSQL 16 | Base de données d'Odoo | non exposé |
| n8n (`n8nio/n8n`) | Workflows d'automatisation et agent IA | http://localhost:5678 |

Entre conteneurs : Odoo joint n8n par `http://n8n:5678`, n8n joint Odoo par `http://odoo:8069`.

## Structure du dépôt
- `docker-compose.yml` : les trois services
- `config/odoo.conf` : configuration Odoo
- `custom_addons/` : modules développés (`loyalty_tiers`, `maisonvestia_connector`)
- `workflows/` : exports JSON des workflows n8n
- `docs/` : cahier des charges

## 1. Prérequis
Docker Desktop, Git, VS Code. Arrêter tout Odoo ou n8n installé localement (ports 8069 et 5678).

## 2. Lancement
```bash
git clone https://github.com/AyaJguirim/MaisonVestia.git
cd MaisonVestia
cp .env.example .env
docker compose up -d
docker compose ps
```
Ne pas modifier `POSTGRES_PASSWORD` ni `N8N_ENCRYPTION_KEY` après le premier lancement.

## 3. Créer la base Odoo
Sur http://localhost:8069 : Master Password = valeur de `admin_passwd` dans `config/odoo.conf`, nom de base `maisonvestia`, données de démo décochées, langue Français, pays Tunisie.

## 4. Installer les modules
Activer le mode développeur, puis dans Apps : Website, eCommerce, Inventory, Sales, Invoicing, puis les modules custom (`loyalty_tiers`, `maisonvestia_connector`) après « Mettre à jour la liste des applications ».

## 5. Compte technique Odoo
Créer l'utilisateur interne `n8n_bot@maisonvestia.local` (rôle Utilisateur, pas Administrateur) avec le droit « Contact Creation », lui définir un mot de passe, se connecter avec ce compte et générer une clé API (Mon profil, Sécurité du compte, Nouvelle clé API). Ne jamais publier cette clé.

## 6. Paramètres système Odoo
Paramètres, Technique, Paramètres système :
| Clé | Valeur |
|---|---|
| `loyalty_tiers.n8n_webhook_url` | `http://n8n:5678/webhook/niveau-fidelite` |
| `loyalty_tiers.n8n_webhook_token` | jeton du webhook (fourni par la cheffe d'équipe) |
| `loyalty_tiers.api_token` | jeton de l'endpoint de fidélité |
| `maisonvestia.api_token` | jeton des routes du connecteur |
| `maisonvestia.n8n_chat_url` | `http://n8n:5678/webhook/chat` |
| `maisonvestia.n8n_chat_token` | jeton du webhook de chat |

## 7. Credentials n8n
Créer le compte propriétaire n8n, puis ces credentials (noms exacts) :
| Nom | Type | Contenu |
|---|---|---|
| Odoo API | Odoo API | URL `http://odoo:8069`, base `maisonvestia`, `n8n_bot@maisonvestia.local`, clé API |
| Odoo API Bearer | Header Auth | `Authorization: bearer <clé API Odoo>` |
| Webhook niveau fidelite | Header Auth | `Authorization: Bearer <jeton webhook>` |
| SMTP MaisonVestia | SMTP | Gmail avec mot de passe d'application, `smtp.gmail.com`, port 465, SSL |

## 8. Importer et publier les workflows
Dans n8n : Workflows, menu ⋯, Import from File, puis choisir un fichier de `workflows/`. Rattacher les credentials ci-dessus aux nœuds, enregistrer, puis cliquer sur Publish.
| Workflow | Fichier |
|---|---|
| Chatbot IA | `workflows/chatbot_agent.json` |
| Paniers abandonnés | `workflows/relance_paniers.json` |
| Changement de niveau de fidélité | `workflows/niveau_fidelite.json` |

## 9. Tester le workflow de changement de niveau
```bash
curl -X POST http://localhost:5678/webhook/niveau-fidelite \
  -H "Authorization: Bearer <jeton>" -H "Content-Type: application/json" \
  -d '{"partner_id":3,"name":"Test","email":"test@example.com","old_tier":"Bronze","new_tier":"Argent","points":120,"date":"2026-12-19"}'
```
Résultat attendu : `{"status":"ok"}`, un e-mail reçu et une note dans le chatter du contact.

## 10. Comptes et données de test
À compléter par l'équipe (clients à plusieurs niveaux, produits en stock et en rupture, commandes de statuts variés).

## Conventions Git
Branches `feature/<prénom>-<sujet>`, une PR par fonctionnalité, 1 approbation obligatoire, aucun secret dans le dépôt.
