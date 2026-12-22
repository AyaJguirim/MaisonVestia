import hmac
import json
import logging

from odoo import http
from odoo.http import request
from odoo.tools import plaintext2html

_logger = logging.getLogger(__name__)


class MaisonVestiaRelay(http.Controller):

    def _json(self, payload, status=200):
        return request.make_response(
            json.dumps(payload),
            headers=[('Content-Type', 'application/json')],
            status=status,
        )

    def _authorized(self, env):
        header = request.httprequest.headers.get('Authorization', '')
        expected = (env['ir.config_parameter'].get_param('maisonvestia.api_token') or '').strip()
        if not expected or not header.startswith('Bearer '):
            return False
        return hmac.compare_digest(header[7:].strip(), expected)

    def _body(self):
        try:
            data = json.loads(request.httprequest.get_data() or b'{}')
        except ValueError:
            return {}
        return data if isinstance(data, dict) else {}

    @staticmethod
    def _valid_id(value):
        return isinstance(value, int) and not isinstance(value, bool)

    @http.route('/maisonvestia/api/chatter_note', type='http', auth='public',
                methods=['POST'], csrf=False)
    def chatter_note(self, **kwargs):
        env = request.env(su=True)
        if not self._authorized(env):
            return self._json({'status': 'error', 'message': 'non autorise'}, 401)
        data = self._body()
        partner_id, body = data.get('partner_id'), data.get('body')
        if not self._valid_id(partner_id) or not isinstance(body, str) or not body.strip():
            return self._json({'status': 'error', 'message': 'donnees invalides'}, 400)
        partner = env['res.partner'].browse(partner_id).exists()
        if not partner:
            return self._json({'status': 'error', 'message': 'client introuvable'}, 404)
        partner.message_post(
            body=plaintext2html(body),
            message_type='comment',
            subtype_xmlid='mail.mt_note',
        )
        return self._json({'status': 'ok'})

    @http.route('/maisonvestia/api/human_activity', type='http', auth='public',
                methods=['POST'], csrf=False)
    def human_activity(self, **kwargs):
        env = request.env(su=True)
        if not self._authorized(env):
            return self._json({'status': 'error', 'message': 'non autorise'}, 401)
        data = self._body()
        partner_id = data.get('partner_id')
        summary = data.get('summary')
        note = data.get('note') or ''
        if (not self._valid_id(partner_id) or not isinstance(summary, str)
                or not summary.strip() or not isinstance(note, str)):
            return self._json({'status': 'error', 'message': 'donnees invalides'}, 400)
        partner = env['res.partner'].browse(partner_id).exists()
        if not partner:
            return self._json({'status': 'error', 'message': 'client introuvable'}, 404)
        activity = partner.activity_schedule(
            'mail.mail_activity_data_todo',
            summary=summary.strip(),
            note=plaintext2html(note) if note else '',
            user_id=env.ref('base.user_admin').id,
        )
        return self._json({'status': 'ok', 'activity_id': activity.id})