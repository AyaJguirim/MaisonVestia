from odoo import fields, models


class LoyaltyTransaction(models.Model):
    _name = 'loyalty.transaction'
    _description = 'Transaction de fidélité'
    _order = 'date desc, id desc'

    account_id = fields.Many2one('loyalty.account', string='Compte', required=True, ondelete='cascade')
    points = fields.Integer(string='Points', required=True)
    type = fields.Selection(
        [('earn', 'Gain'), ('redeem', 'Utilisation'), ('cancel', 'Annulation')],
        string='Type', required=True, default='earn',
    )
    move_id = fields.Many2one('account.move', string='Facture')
    date = fields.Date(string='Date', default=fields.Date.context_today, required=True)