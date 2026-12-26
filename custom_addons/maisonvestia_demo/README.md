# maisonvestia_demo

Données de démo reproductibles du projet MaisonVestia (Membre B).

## Installation

1. Le dossier doit être dans `custom_addons/maisonvestia_demo/`.
2. `docker compose restart odoo`
3. Dans Odoo, active le mode développeur (Paramètres → Activer le mode développeur).
4. Applications → **Mettre à jour la liste des applications**.
5. Enlève le filtre « Applications », cherche `maisonvestia_demo`, puis **Installer**.

Prérequis : Site Web, eCommerce, Ventes, Inventaire et Facturation installés
(le module les installe s'ils manquent).

En cas de problème : `docker compose logs -f odoo` et chercher `maisonvestia_demo`.
Chaque étape du hook est journalisée (`OK` ou `échec`).

## Contenu

Voir `docs/donnees_test.md` à la racine du dépôt.
