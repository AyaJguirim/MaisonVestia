"""Données créées à l'installation du module (ce que le XML gère mal).

- stock par variante ;
- comptes portail des clients de test ;
- commandes à différents statuts et un panier abandonné.

Chaque bloc est isolé dans un savepoint : si une étape échoue
(par exemple pas de journal de banque pour le paiement), elle est
journalisée et l'installation du module continue.
"""
import logging

from odoo import Command

_logger = logging.getLogger(__name__)

MODULE = "maisonvestia_demo"

# Stock par variante : (produit, taille, couleur) -> quantité.
# Toute variante non listée reçoit DEFAULT_QTY, sauf les produits en rupture.
DEFAULT_QTY = 10
STOCK_OVERRIDES = {
    ("product_black_dress", "size_s", "color_black"): 0,   # rupture : le chatbot propose une autre taille
    ("product_black_dress", "size_m", "color_black"): 5,   # cas du scénario type
    ("product_black_dress", "size_l", "color_black"): 3,
}
OUT_OF_STOCK_PRODUCTS = {"product_crew_sweater"}           # rupture totale

TEST_USERS = [
    # (partenaire, login, mot de passe de TEST uniquement)
    ("partner_client1", "client1@example.com", "client123"),
    ("partner_client2", "client2@example.com", "client123"),
    ("partner_client3", "client3@example.com", "client123"),
]


def _ref(env, xmlid):
    return env.ref(f"{MODULE}.{xmlid}")


def _variant(env, tmpl_xmlid, *value_xmlids):
    """Retourne la variante d'un produit qui porte exactement ces valeurs."""
    tmpl = _ref(env, tmpl_xmlid)
    wanted = {_ref(env, x).id for x in value_xmlids}
    for variant in tmpl.product_variant_ids:
        values = variant.product_template_attribute_value_ids.product_attribute_value_id
        if set(values.ids) == wanted:
            return variant
    raise ValueError(f"Variante introuvable : {tmpl_xmlid} {value_xmlids}")


def _set_stock(env):
    warehouse = env["stock.warehouse"].search(
        [("company_id", "=", env.company.id)], limit=1
    )
    location = warehouse.lot_stock_id
    Quant = env["stock.quant"].with_context(inventory_mode=True)

    # quantités par défaut / ruptures
    templates = [
        "product_black_dress", "product_summer_dress", "product_slim_jeans",
        "product_linen_shirt", "product_crew_sweater", "product_chino",
        "product_leather_bag", "product_wool_scarf",
    ]
    quantities = {}
    for tmpl_xmlid in templates:
        qty = 0 if tmpl_xmlid in OUT_OF_STOCK_PRODUCTS else DEFAULT_QTY
        for variant in _ref(env, tmpl_xmlid).product_variant_ids:
            quantities[variant] = qty
    # cas particuliers
    for (tmpl_xmlid, *values), qty in STOCK_OVERRIDES.items():
        quantities[_variant(env, tmpl_xmlid, *values)] = qty

    for variant, qty in quantities.items():
        if qty <= 0:
            continue
        quant = Quant.create({
            "product_id": variant.id,
            "location_id": location.id,
            "inventory_quantity": qty,
        })
        quant.action_apply_inventory()


def _create_users(env):
    Users = env["res.users"].with_context(no_reset_password=True)
    portal = env.ref("base.group_portal")
    # Odoo 19 a renommé groups_id en group_ids
    groups_field = "group_ids" if "group_ids" in Users._fields else "groups_id"
    for partner_xmlid, login, password in TEST_USERS:
        if Users.search([("login", "=", login)], limit=1):
            continue
        partner = _ref(env, partner_xmlid)
        Users.create({
            "name": partner.name,
            "login": login,
            "password": password,
            "partner_id": partner.id,
            groups_field: [Command.set([portal.id])],
        })


def _new_order(env, partner_xmlid, lines, website=None):
    vals = {
        "partner_id": _ref(env, partner_xmlid).id,
        "order_line": [
            Command.create({"product_id": product.id, "product_uom_qty": qty})
            for product, qty in lines
        ],
    }
    if website:
        vals["website_id"] = website.id
    return env["sale.order"].create(vals)


def _deliver(order):
    for picking in order.picking_ids.filtered(lambda p: p.state not in ("done", "cancel")):
        for move in picking.move_ids:
            move.quantity = move.product_uom_qty
        picking.move_ids.picked = True
        picking.with_context(skip_backorder=True, skip_sms=True).button_validate()


def _pay(env, invoice):
    env["account.payment.register"].with_context(
        active_model="account.move", active_ids=invoice.ids
    ).create({})._create_payments()


def _step(env, label, func):
    try:
        with env.cr.savepoint():
            func()
        _logger.info("maisonvestia_demo : %s OK", label)
    except Exception:
        _logger.warning("maisonvestia_demo : échec de l'étape « %s »", label, exc_info=True)


def post_init_hook(env):
    _step(env, "stock par variante", lambda: _set_stock(env))
    _step(env, "comptes portail", lambda: _create_users(env))

    # 1) Devis en brouillon (client 1)
    _step(env, "devis brouillon", lambda: _new_order(env, "partner_client1", [
        (_variant(env, "product_summer_dress", "size_m", "color_white"), 1),
    ]))

    # 2) Commande confirmée, non livrée (client 2)
    def confirmed():
        order = _new_order(env, "partner_client2", [
            (_variant(env, "product_linen_shirt", "size_l", "color_white"), 2),
        ])
        order.action_confirm()
    _step(env, "commande confirmée", confirmed)

    # 3) Commande livrée, facturée et payée (client 3) : sert au test des points de fidélité
    def paid():
        order = _new_order(env, "partner_client3", [
            (_variant(env, "product_slim_jeans", "size_s", "color_navy"), 1),
            (_variant(env, "product_leather_bag", "color_black"), 1),
        ])
        order.action_confirm()
        _deliver(order)
        invoice = order._create_invoices()
        invoice.action_post()
        _pay(env, invoice)
    _step(env, "commande livrée, facturée et payée", paid)

    # 4) Panier abandonné sur le site (client 1), vieilli de 5 heures pour la relance
    def abandoned():
        website = env["website"].search([], limit=1)
        order = _new_order(env, "partner_client1", [
            (_variant(env, "product_chino", "size_l", "color_beige"), 1),
        ], website=website)
        order.flush_recordset()
        env.cr.execute(
            """UPDATE sale_order
                  SET create_date = now() - interval '5 hours',
                      write_date  = now() - interval '5 hours',
                      date_order  = now() - interval '5 hours'
                WHERE id = %s""",
            (order.id,),
        )
        order.invalidate_recordset()
    _step(env, "panier abandonné", abandoned)
