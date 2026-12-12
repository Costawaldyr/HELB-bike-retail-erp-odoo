# -*- coding: utf-8 -*-
{
    'name': "BikeShopping - Rental Statistics",
    'summary': "Occupancy rate of the rental bicycle fleet",
    'description': """
        Shows, for each rental bicycle, how many days it was rented
        during the last 30 days and the matching occupancy rate.
    """,
    'author': "VeloCity Retail Project Team",
    'category': 'Operations',
    'version': '18.0.1.0.0',
    'license': 'LGPL-3',
    'depends': [
        'bike_retail_rental',
    ],
    'data': [
        'views/fleet_occupancy_views.xml',
    ],
    'installable': True,
}
