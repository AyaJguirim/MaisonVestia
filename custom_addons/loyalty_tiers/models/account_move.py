import logging

import requests

from odoo import fields, models

_logger = logging.getLogger(__name__)


class AccountMove(models.Model):
    _inherit = 'account.move'

    def _invoice_paid_hook(self):
        res = super()._invoice_paid_hook()
        self._sync_loyalty_points(allow_gain=True)
        return res

    def _post(self, soft=True):
        posted = super()._post(soft)
        refunds = posted.filtered(lambda m: m.move_type == 'out_refund')
        refunds.reversed_entry_id._sync_loyalty_points()
        return posted

    def button_draft(self):
        res = super().button_draft()
        self._sync_loyalty_points()
        self.reversed_entry_id._sync_loyalty_points()
        return res

    def _sync_loyalty_points(self, allow_gain=False):
        Account = self.env['loyalty.account'].sudo()
        Transaction = self.env['loyalty.transaction'].sudo()
        for move in self.filtered(lambda m: m.move_type == 'out_invoice'):
            lines = Transaction.search([('move_id', '=', move.id), ('type', '!=', 'redeem')])
            current = sum(lines.mapped('points'))
            target = 0
            if move.state == 'posted':
                refunds = move.reversal_move_ids.filtered(
                    lambda r: r.state == 'posted' and r.move_type == 'out_refund')
                net = move.amount_total_signed + sum(refunds.mapped('amount_total_signed'))
                target = max(int(net // 10), 0)
            delta = target - current
            # Un gain n'est accordé qu'au paiement
            if delta == 0 or (delta > 0 and not allow_gain):
                continue
            account = lines.account_id[:1]
            if not account:
                partner = move.partner_id.commercial_partner_id
                account = Account.search([('partner_id', '=', partner.id)], limit=1)
                if not account:
                    account = Account.create({'partner_id': partner.id})
            old_tier = account.tier_id.name or 'Bronze'
            Transaction.create({
                'account_id': account.id,
                'points': delta,
                'type': 'earn' if delta > 0 else 'cancel',
                'move_id': move.id,
            })
            new_tier = account.tier_id.name
            if new_tier != old_tier:
                self._notify_tier_change(account, old_tier, new_tier)

    def _notify_tier_change(self, account, old_tier, new_tier):
        params = self.env['ir.config_parameter'].sudo()
        url = params.get_param('loyalty_tiers.n8n_webhook_url')
        token = params.get_param('loyalty_tiers.n8n_webhook_token')
        partner = account.partner_id
        if not url or not token or not partner.email:
            _logger.warning("Loyalty webhook skipped: missing URL, token or email")
            return
        payload = {
            'partner_id': partner.id,
            'name': partner.name,
            'email': partner.email,
            'old_tier': old_tier,
            'new_tier': new_tier,
            'points': account.points,
            'date': fields.Date.to_string(fields.Date.context_today(self)),
        }

        # Envoi après validation en base : un échec de n8n ne bloque pas le paiement
        def send():
            try:
                response = requests.post(
                    url, json=payload, timeout=10,
                    headers={'Authorization': f'Bearer {token}'})
                response.raise_for_status()
            except requests.RequestException:
                _logger.exception("Loyalty webhook failed")

        self.env.cr.postcommit.add(send)