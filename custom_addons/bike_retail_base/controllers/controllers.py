# -*- coding: utf-8 -*-
# from odoo import http


# class BikeRetailBase(http.Controller):
#     @http.route('/bike_retail_base/bike_retail_base', auth='public')
#     def index(self, **kw):
#         return "Hello, world"

#     @http.route('/bike_retail_base/bike_retail_base/objects', auth='public')
#     def list(self, **kw):
#         return http.request.render('bike_retail_base.listing', {
#             'root': '/bike_retail_base/bike_retail_base',
#             'objects': http.request.env['bike_retail_base.bike_retail_base'].search([]),
#         })

#     @http.route('/bike_retail_base/bike_retail_base/objects/<model("bike_retail_base.bike_retail_base"):obj>', auth='public')
#     def object(self, obj, **kw):
#         return http.request.render('bike_retail_base.object', {
#             'object': obj
#         })

