import logging

import requests

from odoo import api, fields, models

_logger = logging.getLogger(__name__)


class SaleOrder(models.Model):
    _inherit = 'sale.order'

    reminder_sent = fields.Boolean(
        string='Relance envoyée',
        default=False,
        copy=False,
        index=True,
    )

    @api.model
    def _cron_trigger_cart_reminders(self):
        """Appelle le webhook n8n de relance des paniers. Ne lève jamais d'exception."""
        params = self.env['ir.config_parameter'].sudo()
        url = (params.get_param('maisonvestia.n8n_cart_url') or '').strip()
        token = (params.get_param('maisonvestia.n8n_cart_token') or '').strip()
        if not url or not token:
            _logger.warning('MaisonVestia: webhook de relance non configure')
            return
        try:
            response = requests.post(
                url,
                json={},
                headers={'Authorization': 'Bearer %s' % token},
                timeout=10,
            )
            if not response.ok:
                _logger.warning(
                    'MaisonVestia: webhook de relance, statut %s', response.status_code
                )
        except Exception as exc:
            _logger.warning(
                'MaisonVestia: webhook de relance en echec (%s)', type(exc).__name__
            )