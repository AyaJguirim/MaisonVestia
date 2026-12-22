from odoo import http
from odoo.http import request
from odoo.tools import consteq


class LoyaltyApi(http.Controller):

    @http.route('/loyalty_tiers/api/balance', type='http', auth='public',
                methods=['GET'], csrf=False)
    def balance(self, partner_id=None, **kwargs):
        expected = request.env['ir.config_parameter'].sudo().get_param('loyalty_tiers.api_token')
        header = request.httprequest.headers.get('Authorization', '')
        scheme, _, token = header.partition(' ')
        if not expected or scheme.lower() != 'bearer' or not consteq(token.encode(), expected.encode()):
            return request.make_json_response({'error': 'unauthorized'}, status=401)

        account = None
        if partner_id and partner_id.isdecimal():
            partner = request.env['res.partner'].sudo().browse(int(partner_id)).exists()
            if partner:
                account = request.env['loyalty.account'].sudo().search(
                    [('partner_id', '=', partner.commercial_partner_id.id)], limit=1)
        if not account:
            return request.make_json_response({'error': 'account not found'}, status=404)

        return request.make_json_response({
            'partner_id': int(partner_id),
            'points': account.points,
            'tier': account.tier_id.name,
        })