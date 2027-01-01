# Guide de configuration Odoo : MaisonVestia

Configuration des modules natifs d'Odoo 19 et chargement des données de démo.
À suivre après l'installation de la stack Docker décrite dans le README.

Auteur : Membre B (Gafsi Montaha).

## 1. Création de la base

Sur http://localhost:8069 :

| Champ | Valeur |
|---|---|
| Master Password | valeur de `admin_passwd` dans `config/odoo.conf` |
| Database Name | `maisonvestia` (exactement ce nom) |
| Langue | Français |
| Pays | Tunisie |
| Demo data | décochée |

Cliquer une seule fois sur **Create database** et attendre 1 à 2 minutes sans recharger.
Si Odoo répond « database 'maisonvestia' already exists », la base a bien été créée :
cliquer sur son nom et se connecter.

## 2. Applications à installer

Menu **Applications**, dans cet ordre :

1. **Site Web** : à l'assistant, choisir « une boutique en ligne », activité
   « Magasin de vêtements », objectif « vendre plus », aucune page ou fonctionnalité en plus.
2. **eCommerce**
3. **Ventes**
4. **Facturation**
5. **Inventaire**

Vérifier ensuite (filtre « Applications » retiré) que **Discussion** est installée :
elle est nécessaire au chatter utilisé par n8n.

Toutes ces applications sont disponibles en édition Community.

## 3. Comptabilité tunisienne (à faire AVANT toute facture)

**Facturation → Configuration → Paramètres** :

1. **Localisation fiscale → Pack** : choisir **Tunisie** s'il est proposé.
   Par défaut Odoo peut installer le « Plan comptable général » avec une taxe
   **15% (US)**, incompatible avec un pays fiscal tunisien. Les factures sont alors
   refusées avec l'erreur : *This entry contains taxes that are not compatible
   with your fiscal position*.
2. Si le pack Tunisie n'existe pas : **Facturation → Configuration → Taxes → Nouveau**,
   créer « TVA 19% » (Ventes, pourcentage, 19, onglet Options avancées : Pays = Tunisie),
   puis « TVA 19% achats » (Achats).
3. **Taxes par défaut** : taxe de vente et taxe d'achat = TVA 19 %.
4. **Pays d'imposition** : Tunisie. Devise : TND.

La localisation ne peut plus être changée une fois une facture validée.

## 4. Société

**Paramètres → Utilisateurs & Sociétés → Sociétés** :
nom **MaisonVestia**, logo (`docs/logo_maisonvestia.png`), adresse à Sousse,
téléphone, e-mail. Ces informations apparaissent sur le site et les factures.

## 5. Ventes et variantes

**Ventes → Configuration → Paramètres → Produits** : cocher **Variantes**.

## 6. Données de démo (module `maisonvestia_demo`)

1. `docker compose restart odoo`
2. Activer le mode développeur : http://localhost:8069/odoo?debug=1
3. **Applications → Mettre à jour la liste des applications**
4. Retirer le filtre « Applications », chercher `maisonvestia_demo`, **Installer**
   (une seule fois par base).
5. Contrôle : `docker compose logs odoo | grep maisonvestia_demo` doit afficher
   six lignes terminées par `OK`.

Le module crée les attributs Taille (XS à XL) et Couleur, les catégories Femme,
Homme et Accessoires, 8 produits publiés avec leur stock par variante, 3 clients
avec compte portail et des commandes de statuts différents.
Le détail des données et des comptes de test est dans `docs/donnees_test.md`.

Les produits du module refusent la vente en rupture (« Continuer à vendre » décoché)
et affichent la quantité disponible.

## 7. Paiement

**Site Web → Configuration → Fournisseurs de paiement** : ouvrir **Démo**,
état **Mode test**, **Publier**, enregistrer.

## 8. Livraison

**Inventaire → Configuration → Modes de livraison → Nouveau** :

| Champ | Valeur |
|---|---|
| Nom | Livraison standard |
| Fournisseur | Prix fixe |
| Prix fixe | 7 DT |
| Gratuit si le montant de la commande est supérieur à | 200 DT |
| Pays (onglet Disponibilité) | Tunisie |

Enregistrer puis **Publier**. Mettre la TVA 19 % sur le produit « Livraison standard ».

Le mode de livraison n'apparaît qu'à l'étape Adresse du paiement, et seulement si
l'adresse du client est en Tunisie.

## 9. Site web

1. **Site Web → Configuration → Paramètres → Langues** : langue par défaut **Français**
   (chaque langue a ses propres textes dans l'éditeur).
2. Sur le site, **Modifier** :
   - en-tête : logo MaisonVestia, téléphone réel à la place de « +1 555-555-5556 » ;
   - accueil : bannière « Nouvelle collection d'hiver » avec un bouton
     « Découvrir la boutique » vers `/shop`, puis un bloc Produits ;
   - pied de page : texte « À propos », e-mail, téléphone, « © 2026 MaisonVestia ».
3. **Enregistrer**.

La personnalisation du site est stockée dans la base et n'est pas partagée par Git :
elle doit être refaite sur le PC de démonstration.

## 10. Test de bout en bout de la boutique

Dans une fenêtre privée, se connecter avec `client1@example.com` / `client123` :
robe noire taille M → panier → Payer → la livraison standard à 7 DT apparaît →
Payer avec Démo → confirmation de commande. La robe noire en taille S doit être
impossible à ajouter (rupture).

## 11. Problèmes rencontrés et solutions

| Symptôme | Cause | Solution |
|---|---|---|
| `WARN ... variable is not set` au `docker compose up` | fichier `.env` absent | `cp .env.example .env`, puis, si rien n'a encore été créé, `docker compose down -v` et `docker compose up -d` |
| Docker Desktop plante (`SIGBUS: bus error`) pendant le téléchargement | disque presque plein ou WSL instable | libérer de l'espace (15 Go), `wsl --shutdown` dans PowerShell, relancer Docker Desktop |
| `database 'maisonvestia' already exists` | formulaire envoyé deux fois | ouvrir la base existante |
| Facture refusée : *taxes not compatible with your fiscal position* | taxes 15% (US) du plan comptable général | section 3 |
| Pas de mode de livraison au paiement | adresse du client hors Tunisie | corriger l'adresse ou tester avec un client de démo |
| Un article en rupture peut être ajouté au panier | « Continuer à vendre » coché sur le produit | décocher dans la fiche produit, onglet Ventes |
