from odoo import api, fields, models


class LoyaltyAccount(models.Model):
    _name = 'loyalty.account'
    _description = 'Compte de fidélité'
    _rec_name = 'partner_id'

    partner_id = fields.Many2one('res.partner', string='Client', required=True, ondelete='cascade')
    transaction_ids = fields.One2many('loyalty.transaction', 'account_id', string='Historique')
    points = fields.Integer(string='Solde', compute='_compute_points', store=True)
    tier_id = fields.Many2one('loyalty.tier', string='Niveau', compute='_compute_points', store=True)

    _partner_uniq = models.Constraint(
        'UNIQUE(partner_id)',
        'Ce client a déjà un compte de fidélité.',
    )

    @api.depends('transaction_ids.points', 'transaction_ids.type')
    def _compute_points(self):
        tiers = self.env['loyalty.tier'].search([], order='min_points desc')
        for account in self:
            lines = account.transaction_ids
            account.points = sum(lines.mapped('points'))
            earned = sum(lines.filtered(lambda t: t.type != 'redeem').mapped('points'))
            account.tier_id = tiers.filtered(lambda t: t.min_points <= earned)[:1]