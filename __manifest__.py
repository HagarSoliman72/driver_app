{
    "name": "Driver App",
    "author": "Hagar Soliman",
    "category": "tool",
    "version": "17.0.0.1.0",
    'license': 'LGPL-3',
    "description": "",
    "depends": [
        "base",
        "fleet",
        "stock",
        'portal',
        'website',
        'hr_expense',
        'sale',
    ],
    "data": [
        'security/ir_rule.xml',
        'security/ir.model.access.csv',
        'data/mail_template.xml',
        'views/base_menu.xml',
        'views/portal_templates.xml',
        'views/fleet_portal.xml',
        'views/drivers_view.xml',
        'views/res_partner_inherit.xml',
    ],

    'assets': {
        'web.assets_backend': [
            'driver_app/views/driver_chatter.xml',
        ],
    },

    "application": True,
}
