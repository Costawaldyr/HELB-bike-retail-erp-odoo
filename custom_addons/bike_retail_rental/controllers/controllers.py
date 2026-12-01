# -*- coding: utf-8 -*-
# from odoo import http


# class BikeRetailRental(http.Controller):
#     @http.route('/bike_retail_rental/bike_retail_rental', auth='public')
#     def index(self, **kw):
#         return "Hello, world"

#     @http.route('/bike_retail_rental/bike_retail_rental/objects', auth='public')
#     def list(self, **kw):
#         return http.request.render('bike_retail_rental.listing', {
#             'root': '/bike_retail_rental/bike_retail_rental',
#             'objects': http.request.env['bike_retail_rental.bike_retail_rental'].search([]),
#         })

#     @http.route('/bike_retail_rental/bike_retail_rental/objects/<model("bike_retail_rental.bike_retail_rental"):obj>', auth='public')
#     def object(self, obj, **kw):
#         return http.request.render('bike_retail_rental.object', {
#             'object': obj
#         })

