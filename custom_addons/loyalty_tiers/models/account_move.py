import logging

import requests

from odoo import fields, models

_logger = logging.getLogger(__name__)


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
            old_tier = account.tier_id.name or 'Bronze'
            Transaction.create({
                'account_id': account.id,
                'points': points,
                'type': 'earn',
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