{
    'name': 'Fidélité MaisonVestia',
    'version': '19.0.1.0.0',
    'summary': 'Points et niveaux de fidélité',
    'author': 'MaisonVestia',
    'license': 'LGPL-3',
    'depends': ['account', 'portal', 'mail'],
    'data': [
        'security/security.xml',
        'security/ir.model.access.csv',
        'data/loyalty_tier_data.xml',
        'views/loyalty_views.xml',
        'views/portal_templates.xml',
        'views/account_move_views.xml',
    ],
    'application': True,
    'installable': True,
}