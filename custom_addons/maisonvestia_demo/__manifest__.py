{
    "name": "MaisonVestia - Données de démo",
    "version": "19.0.1.0.0",
    "summary": "Catalogue, stock par variante, clients et commandes de test pour MaisonVestia",
    "description": """
Données de démonstration reproductibles du projet MaisonVestia :
- attributs Taille (XS à XL) et Couleur ;
- catégories e-commerce Femme, Homme, Accessoires ;
- 8 produits publiés avec variantes et stock par variante
  (robe noire taille M en stock, pull col rond en rupture) ;
- 3 clients avec compte portail ;
- commandes à différents statuts (devis, confirmée, livrée et payée)
  et un panier abandonné sur le site.
""",
    "author": "Groupe MaisonVestia (Membre B)",
    "category": "Website/Website",
    "license": "LGPL-3",
    "depends": ["website_sale", "website_sale_stock", "sale_management", "stock", "account"],
    "data": [
        "data/product_attribute_data.xml",
        "data/product_public_category_data.xml",
        "data/product_template_data.xml",
        "data/res_partner_data.xml",
    ],
    "post_init_hook": "post_init_hook",
    "installable": True,
    "application": False,
}
