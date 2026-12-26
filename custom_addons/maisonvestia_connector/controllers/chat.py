
import json
import logging
import uuid

import requests

from odoo import http
from odoo.http import request

_logger = logging.getLogger(__name__)


class MaisonVestiaChat(http.Controller):

    @http.route(
        '/maisonvestia/api/chat',
        type='http',
        auth='public',
        methods=['POST'],
        csrf=False,
    )
    def chat(self, **kwargs):
        try:
            data = json.loads(request.httprequest.get_data() or b'{}')
        except (ValueError, TypeError):
            return self._json({'error': 'JSON invalide'}, 400)

        if not isinstance(data, dict):
            return self._json({'error': 'Requête invalide'}, 400)

        message = data.get('message')
        session_id = data.get('session_id')

        if not isinstance(message, str) or not message.strip():
            return self._json({'error': 'Message vide'}, 400)

        if len(message) > 2000:
            return self._json({'error': 'Message trop long'}, 400)

        if not isinstance(session_id, str) or not session_id.strip():
            return self._json({'error': 'Session invalide'}, 400)

        env = request.env(su=True)
        params = env['ir.config_parameter']

        webhook_url = params.get_param('maisonvestia.n8n_chat_url')
        webhook_token = params.get_param('maisonvestia.n8n_chat_token')

        if not webhook_url or not webhook_token:
            return self._json({'error': 'Configuration chatbot manquante'}, 500)

        partner_id = request.env.user.partner_id.id
        if request.env.user._is_public():
            partner_id = None

        payload = {
            'message': message.strip(),
            'session_id': session_id.strip(),
        }

        if partner_id:
            payload['partner_id'] = partner_id

        try:
            response = requests.post(
                webhook_url,
                json=payload,
                headers={
                    'X-MaisonVestia-Chat-Token': webhook_token.strip(),
                    'Content-Type': 'application/json',
                },
                timeout=30,
            )
            response.raise_for_status()
            result = response.json()

            reply = result.get('reply') if isinstance(result, dict) else None

            if not isinstance(reply, str) or not reply.strip():
                return self._json({'error': 'Réponse chatbot invalide'}, 502)

            return self._json({'reply': reply.strip()})

        except requests.RequestException:
            _logger.exception('Erreur de communication avec le chatbot n8n')
            return self._json({'error': 'Service chatbot indisponible'}, 502)
        except ValueError:
            _logger.exception('Réponse JSON invalide du chatbot n8n')
            return self._json({'error': 'Réponse chatbot invalide'}, 502)

    def _json(self, payload, status=200):
        return request.make_response(
            json.dumps(payload),
            headers=[('Content-Type', 'application/json')],
            status=status,
        )
