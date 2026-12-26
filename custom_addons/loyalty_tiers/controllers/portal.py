from odoo import http
from odoo.http import request


class LoyaltyPortal(http.Controller):

    @http.route('/my/points', type='http', auth='user', website=True)
    def my_points(self):
        partner = request.env.user.partner_id.commercial_partner_id
        account = request.env['loyalty.account'].sudo().search(
            [('partner_id', '=', partner.id)], limit=1)
        return request.render('loyalty_tiers.portal_my_points', {
            'account': account,
            'labels': {'earn': 'Gain', 'redeem': 'Utilisation', 'cancel': 'Annulation'},
        })