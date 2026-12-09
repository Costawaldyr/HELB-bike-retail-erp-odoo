# -*- coding: utf-8 -*-
{
    'name': 'BikeShopping',
    'summary': 'Core inventory configuration for BikeShopping',
    'description': """
        Core module for the BikeShopping ERP project.

        Foundation module for the Bike Retail ERP project.

        Manages individual bicycles, serial numbers,
        bicycle categories and their operational status.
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
        'sale_management',
        'sale_stock',
        'point_of_sale',
    ],

    # always loaded
    'data': [
        # 'security/ir.model.access.csv',
        'security/category.xml',
        'security/groups.xml',
        'views/stock_lot_views.xml',
        
    ],

    # only loaded in demonstration mode
    'demo': [
        'demo/demo.xml',
    ],

    'assets': {
        'point_of_sale._assets_pos': [
            'bike_retail_base/static/src/js/payment_check.js',
        ],
    },

    'installable': True,
    'application': True,
}

