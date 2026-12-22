{
    'name': 'MaisonVestia Connector',
    'version': '19.0.1.0.0',
    'summary': 'Widget de chat et relance des paniers abandonnés (liaison avec n8n)',
    'category': 'Website',
    'author': 'MaisonVestia',
    'license': 'LGPL-3',
    'depends': ['base', 'mail', 'sale', 'website_sale'],
    'data': [
    'data/ir_cron_data.xml',
    'views/chat_widget_templates.xml',
    ],
    'assets': {
    'web.assets_frontend': [
        'maisonvestia_connector/static/src/js/chat_widget.js',
        'maisonvestia_connector/static/src/css/chat_widget.css',
    ],
    },
    'installable': True,
    'application': False,
}