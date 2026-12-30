# MaisonVestia

Plateforme e-commerce intelligente (boutique de vêtements) : Odoo 19 + n8n + Google Gemini.
Projet final, Gestion de la technologie de l'information, ISG Sousse, 3ème LIG, 2026/2027.

## Équipe
Jguirim Aya (cheffe), Jmaguer Islem, Sfexi Maram, Houas Yassine, Gafsi Montaha.

## Fonctionnalités
- **Boutique en ligne** Odoo (catalogue, variantes taille et couleur, panier, paiement, livraison, facturation).
- **Chatbot IA** (Gemini) intégré au site : stock, suivi de commande, points de fidélité, escalade vers un conseiller.
- **Programme de fidélité** (Bronze, Argent, Or) avec e-mail automatique à chaque changement de niveau.
- **Relance automatique des paniers abandonnés**, déclenchée depuis Odoo.

## Architecture
| Composant | Rôle | Accès |
|---|---|---|
| Odoo 19 (`odoo:19.0`) | Boutique, stock, ventes, facturation, modules custom | http://localhost:8069 |
| PostgreSQL 16 | Base de données d'Odoo | non exposé |
| n8n (`n8nio/n8n`) | Workflows et agent IA | http://localhost:5678 |

Entre conteneurs : Odoo joint n8n par `http://n8n:5678`, n8n joint Odoo par `http://odoo:8069`.

## Contenu du dépôt
- `docker-compose.yml`, `config/odoo.conf`, `.env.example`
- `custom_addons/loyalty_tiers` : programme de fidélité
- `custom_addons/maisonvestia_connector` : widget de chat, routes pour n8n, relance planifiée des paniers
- `custom_addons/maisonvestia_demo` : catalogue, clients et commandes de démonstration
- `workflows/` : `chatbot_agent.json`, `relance_paniers.json`, `niveau_fidelite.json`
- `docs/` : cahier des charges, données de test, checklist de tests d'intégration
- `assets/images/` : logo et images des produits

## Option rapide : restaurer la base de démonstration
1. `git clone https://github.com/AyaJguirim/MaisonVestia.git`, puis `cd MaisonVestia`
2. `cp .env.example .env`, puis `docker compose up -d`
3. Télécharger `maisonvestia_demo.zip` dans l'onglet **Releases** du dépôt.
4. Ouvrir http://localhost:8069/web/database/manager, **Restore** : master password = valeur de `admin_passwd` dans `config/odoo.conf`, archive téléchargée, nom `maisonvestia`, choisir « Cette base a été copiée ».
5. Se connecter : `admin` / `MaisonVestia2026!`
6. Dans **Paramètres, Technique, Paramètres système**, relever les 6 jetons (section 7 ci-dessous), puis créer les credentials et importer les workflows dans n8n (section 8). Créer une **nouvelle clé API** pour `n8n_bot` (Administrateur : Action, Changer le mot de passe, connexion avec ce compte, Mon profil, Sécurité du compte, Nouvelle clé API).

La base restaurée contient déjà la TVA tunisienne, le paiement Démo, la livraison, le design du site et les 3 modules.

## Installation de zéro (environ 45 minutes)

### 1. Lancement
Prérequis : Docker Desktop, Git. Arrêter tout Odoo ou n8n installé localement (ports 8069 et 5678).
```bash
git clone https://github.com/AyaJguirim/MaisonVestia.git
cd MaisonVestia
cp .env.example .env
docker compose up -d
docker compose ps
```
Ne pas modifier `POSTGRES_PASSWORD` ni `N8N_ENCRYPTION_KEY` après le premier lancement.

### 2. Base Odoo
Sur http://localhost:8069 : Master Password = `admin_passwd` de `config/odoo.conf`, base `maisonvestia`, données de démo décochées, langue Français, pays Tunisie.

### 3. Comptabilité
Activer le mode développeur (`?debug=1`). Installer Facturation, puis régler la TVA tunisienne **avant toute facture** : Facturation, Configuration, Paramètres, Localisation fiscale, pack Tunisie ; sinon créer une taxe « TVA 19% » (Pays = Tunisie) par défaut. Devise de la société : TND.

### 4. Modules (dans cet ordre)
Apps, Mettre à jour la liste des applications, retirer le filtre « Apps », puis installer :
1. **Fidélité MaisonVestia** (`loyalty_tiers`)
2. **MaisonVestia Connector** (`maisonvestia_connector`)
3. **maisonvestia_demo** (installe Site Web, eCommerce, Ventes, Inventaire)

Contrôle : `docker compose logs odoo | grep maisonvestia_demo` affiche 6 lignes terminées par `OK`.

### 5. Boutique
- Paiement : Facturation, Configuration, Fournisseurs de paiement, **Démo** en mode test, publié.
- Ventes, Configuration, Paramètres, Paiement en ligne : activer **Facture automatique**.
- Livraison standard : prix fixe 7 DT, gratuite au-dessus de 200 DT, Tunisie, publiée sur le site.
- Site Web, Configuration, Paramètres, Boutique : délai d'abandon des paniers à **1 heure**.
- Images : importer celles de `assets/images/` sur les fiches produits, et le logo dans les paramètres de la société.

### 6. Compte technique n8n_bot
Utilisateur interne `n8n_bot@maisonvestia.local`, rôle Utilisateur (pas Administrateur), avec : Contact = *Contact Creation*, Ventes = *Utilisateur : tous les documents*, Inventaire = *Utilisateur*. Lui définir un mot de passe, se connecter avec ce compte (fenêtre privée), puis Mon profil, Sécurité du compte, Nouvelle clé API (à copier immédiatement).

### 7. Paramètres système
Paramètres, Technique, Paramètres système (jetons aléatoires, par exemple `openssl rand -hex 24`) :
| Clé | Valeur |
|---|---|
| `loyalty_tiers.n8n_webhook_url` | `http://n8n:5678/webhook/niveau-fidelite` |
| `loyalty_tiers.n8n_webhook_token` | jeton A |
| `loyalty_tiers.api_token` | jeton B |
| `maisonvestia.api_token` | jeton C |
| `maisonvestia.n8n_chat_url` | `http://n8n:5678/webhook/chat` |
| `maisonvestia.n8n_chat_token` | jeton D |
| `maisonvestia.n8n_cart_url` | `http://n8n:5678/webhook/relance-paniers` |
| `maisonvestia.n8n_cart_token` | jeton E |

### 8. n8n : credentials et workflows
Créer le compte propriétaire sur http://localhost:5678, puis ces credentials (noms exacts) :
| Nom | Type | Contenu |
|---|---|---|
| Odoo API | Odoo API | URL `http://odoo:8069`, base `maisonvestia`, `n8n_bot@maisonvestia.local`, clé API |
| Odoo API Bearer | Header Auth | `Authorization` = `bearer <clé API>` |
| Webhook niveau fidelite | Header Auth | `Authorization` = `Bearer <jeton A>` |
| Loyalty API Bearer | Header Auth | `Authorization` = `Bearer <jeton B>` |
| MaisonVestia API Bearer | Header Auth | `Authorization` = `Bearer <jeton C>` |
| Webhook chat | Header Auth | `X-MaisonVestia-Chat-Token` = `<jeton D>` (sans Bearer) |
| Webhook relance paniers | Header Auth | `Authorization` = `Bearer <jeton E>` |
| SMTP MaisonVestia | SMTP | Gmail, mot de passe d'application, `smtp.gmail.com`, 465, SSL |
| Gemini API | Google Gemini (PaLM) API | clé créée sur https://aistudio.google.com/apikey |

Importer chaque fichier de `workflows/` (menu ⋯, Import from File), **rattacher les credentials à chaque nœud** (un nœud sans credential renvoie une erreur 401), enregistrer, puis **Publish**. Renseigner une adresse d'expéditeur dans les nœuds d'envoi d'e-mail.

## Scénario de démonstration
1. **Chatbot** : sur `/shop`, la bulle de chat : « Avez-vous la robe noire en taille M ? » (5 en stock, 129 TND). En client connecté (`client2@example.com` / `client123`) : « Où en est ma commande S00002 ? ». Connecté ou non, la commande d'un autre client n'est jamais révélée.
2. **Fidélité** : créer un client sur le site, commander 2 robes noires (307,02 TND TTC), payer : 30 points, niveau Argent, e-mail de félicitations et note dans le chatter du contact.
3. **Relance** : Paramètres, Technique, Actions planifiées, « relance des paniers abandonnés », Exécuter manuellement : e-mail de relance reçu et `reminder_sent` à vrai. Une deuxième exécution n'envoie rien. Pour rejouer, vieillir le panier :
```bash
docker compose exec db psql -U odoo -d maisonvestia -c "UPDATE sale_order SET create_date = now() - interval '5 hours', write_date = now() - interval '5 hours', date_order = now() - interval '5 hours', reminder_sent = false WHERE id = <id du panier>;"
```
(Pour recevoir les e-mails, mettre une adresse valide sur le contact du client.)

## Comptes et données de test
Voir `docs/donnees_test.md` (clients `client1` à `client3@example.com`, mot de passe `client123`) et `docs/checklist_tests_integration.md` (résultats des tests).

## Dépannage
| Symptôme | Cause et solution |
|---|---|
| Boutons « Request Access » dans Apps | Session ouverte avec `n8n_bot` : se reconnecter en administrateur |
| Facture refusée (taxes incompatibles) | Taxe US installée : régler la TVA tunisienne (étape 3) |
| « Aucun mode de paiement disponible » | Activer le fournisseur Démo (étape 5) |
| `Authorization data is wrong!` | Jeton différent entre Odoo et n8n, ou espace en trop |
| Réponse 401 d'un nœud n8n vers Odoo | Credential non rattaché au nœud, ou clé API incorrecte |
| Panier non relancé | Le panier doit contenir un article, appartenir à un client connecté et dépasser le délai d'abandon |
| `Mismatching encryption keys` (n8n) | `N8N_ENCRYPTION_KEY` modifiée : remettre la valeur d'origine |
| Port 8069 ou 5678 déjà utilisé | Arrêter l'Odoo ou le n8n installé en local |

## Conventions Git
Branches `feature/<prénom>-<sujet>`, une PR par fonctionnalité, aucun secret dans le dépôt.
