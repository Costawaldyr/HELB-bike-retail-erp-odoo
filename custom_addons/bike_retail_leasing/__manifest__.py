# -*- coding: utf-8 -*-
{
    'name': "BikeShopping - B2B Leasing",
    'summary': "Bicycle leasing contracts with a purchase option for companies",
    'description': """
        A company leases a numbered bicycle for a number of months.
        Each month is invoiced from the contract. At the end, the company
        can buy the bicycle for its residual value (purchase option).
    """,
    'author': "VeloCity Retail Project Team",
    'category': 'Sales',
    'version': '18.0.1.1.0',
    'license': 'LGPL-3',
    'depends': [
        'bike_retail_base',
        'sale_management',
        'account',
    ],
    'data': [
        'security/ir.model.access.csv',
        'data/leasing_data.xml',
        'views/leasing_contract_views.xml',
    ],
    'installable': True,
}
