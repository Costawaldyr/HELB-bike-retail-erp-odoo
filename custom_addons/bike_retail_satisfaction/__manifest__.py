# -*- coding: utf-8 -*-
{
    'name': "BikeShopping - Customer Satisfaction",
    'summary': "Satisfaction surveys after a sale and after a repair",
    'description': """
        Creates a personal satisfaction survey invitation for the customer
        when a sale order is confirmed and when a repair is finished.
        The link is posted in the document's chatter.
    """,
    'author': "VeloCity Retail Project Team",
    'category': 'Marketing',
    'version': '18.0.1.0.0',
    'license': 'LGPL-3',
    'depends': [
        'survey',
        'sale_management',
        'repair',
    ],
    'data': [
        'data/survey_data.xml',
    ],
    'installable': True,
}
