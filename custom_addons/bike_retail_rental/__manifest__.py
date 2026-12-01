# -*- coding: utf-8 -*-
{
    'name': "BikeShopping - Rental",
    'summary': "Book individual bicycles and inspect them after return",
    'description': """
        Bicycle rental management for BikeShopping.
        Manage reservations, handovers, cancellations, returns and inspections   
    """,

    'author': "VeloCity Retail Project Team",
    'website': "https://www.yourcompany.com",

    # Categories can be used to filter modules in modules listing
    # Check https://github.com/odoo/odoo/blob/15.0/odoo/addons/base/data/ir_module_category_data.xml
    # for the full list
    'category': 'Operations',
    'version': '18.0.1.0.0',
    'license': 'LGPL-3',

    # any module necessary for this one to work correctly
    'depends': [
        'base',
        'contacts',
        'stock',
        'bike_retail_base'
    ],

    # always loaded
    'data': [
        'security/ir.model.access.csv',
        'data/rental_sequence.xml',
        'views/bike_rental_views.xml',
        'views/actions.xml',

        'views/menus.xml',
    ],

    # only loaded in demonstration mode
    'demo': [
        'demo/demo.xml',
    ],

    'application': True,
    'installable': True,
}

