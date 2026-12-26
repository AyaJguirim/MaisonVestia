from odoo import fields, models


class LoyaltyTier(models.Model):
    _name = 'loyalty.tier'
    _description = 'Niveau de fidélité'
    _order = 'min_points'

    name = fields.Char(string='Niveau', required=True)
    min_points = fields.Integer(string='Seuil de points', required=True)
    discount = fields.Float(string='Remise (%)')

    _name_uniq = models.Constraint(
        'UNIQUE(name)',
        'Ce niveau existe déjà.',
    )