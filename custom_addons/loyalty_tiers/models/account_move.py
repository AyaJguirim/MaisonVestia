from odoo import models


class AccountMove(models.Model):
    _inherit = 'account.move'

    def _invoice_paid_hook(self):
        res = super()._invoice_paid_hook()
        self._add_loyalty_points()
        return res

    def _add_loyalty_points(self):
        Account = self.env['loyalty.account'].sudo()
        Transaction = self.env['loyalty.transaction'].sudo()
        for move in self.filtered(lambda m: m.move_type == 'out_invoice'):
            points = int(move.amount_total_signed // 10)
            if points <= 0:
                continue
            # Une seule attribution par facture
            if Transaction.search_count([('move_id', '=', move.id), ('type', '=', 'earn')]):
                continue
            partner = move.partner_id.commercial_partner_id
            account = Account.search([('partner_id', '=', partner.id)], limit=1)
            if not account:
                account = Account.create({'partner_id': partner.id})
            Transaction.create({
                'account_id': account.id,
                'points': points,
                'type': 'earn',
                'move_id': move.id,
            })