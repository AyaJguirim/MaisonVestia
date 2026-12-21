from odoo import fields, models


class SaleOrder(models.Model):
    _inherit = 'sale.order'

    reminder_sent = fields.Boolean(
        string='Relance envoyée',
        default=False,
        copy=False,
        index=True,
    )