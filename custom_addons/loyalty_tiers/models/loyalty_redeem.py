from odoo import Command, fields, models
from odoo.exceptions import UserError

POINTS_PER_TND = 10


class AccountMoveLine(models.Model):
    _inherit = 'account.move.line'

    is_loyalty_discount = fields.Boolean(string='Remise fidélité')


class AccountMove(models.Model):
    _inherit = 'account.move'

    def _loyalty_account(self):
        partner = self.partner_id.commercial_partner_id
        return self.env['loyalty.account'].sudo().search(
            [('partner_id', '=', partner.id)], limit=1)

    def action_use_loyalty_points(self):
        self.ensure_one()
        if self.state != 'draft' or self.move_type != 'out_invoice':
            raise UserError("Seulement sur une facture client en brouillon.")
        if self.invoice_line_ids.filtered('is_loyalty_discount'):
            raise UserError("La remise fidélité est déjà appliquée.")
        balance = self._loyalty_account().points
        points = min(balance, int(self.amount_total * POINTS_PER_TND + 1e-6))
        if points <= 0:
            raise UserError("Aucun point utilisable.")
        self.write({'invoice_line_ids': [Command.create({
            'name': f"Remise fidélité ({points} points)",
            'quantity': 1,
            'price_unit': -points / POINTS_PER_TND,
            'tax_ids': [Command.clear()],
            'is_loyalty_discount': True,
        })]})

    def _sync_redeemed_points(self):
        Transaction = self.env['loyalty.transaction'].sudo()
        for move in self.filtered(lambda m: m.move_type == 'out_invoice'):
            done = -sum(Transaction.search(
                [('move_id', '=', move.id), ('type', '=', 'redeem')]).mapped('points'))
            target = 0
            if move.state == 'posted':
                refunds = move.reversal_move_ids.filtered(
                    lambda r: r.state == 'posted' and r.move_type == 'out_refund')
                fully_refunded = refunds and (
                    move.amount_total_signed + sum(refunds.mapped('amount_total_signed')) <= 0)
                if not fully_refunded:
                    discount = -sum(move.invoice_line_ids.filtered(
                        'is_loyalty_discount').mapped('price_total'))
                    target = int(round(discount * POINTS_PER_TND))
            delta = target - done
            if not delta:
                continue
            account = move._loyalty_account()
            if delta > account.points:
                raise UserError("Solde de points insuffisant.")
            Transaction.create({
                'account_id': account.id,
                'points': -delta,
                'type': 'redeem',
                'move_id': move.id,
            })

    def _post(self, soft=True):
        posted = super()._post(soft)
        posted._sync_redeemed_points()
        posted.filtered(
            lambda m: m.move_type == 'out_refund').reversed_entry_id._sync_redeemed_points()
        return posted

    def button_draft(self):
        res = super().button_draft()
        self._sync_redeemed_points()
        self.reversed_entry_id._sync_redeemed_points()
        return res