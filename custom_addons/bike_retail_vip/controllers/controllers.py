# -*- coding: utf-8 -*-
# from odoo import http


# class BikeRetailVip(http.Controller):
#     @http.route('/bike_retail_vip/bike_retail_vip', auth='public')
#     def index(self, **kw):
#         return "Hello, world"

#     @http.route('/bike_retail_vip/bike_retail_vip/objects', auth='public')
#     def list(self, **kw):
#         return http.request.render('bike_retail_vip.listing', {
#             'root': '/bike_retail_vip/bike_retail_vip',
#             'objects': http.request.env['bike_retail_vip.bike_retail_vip'].search([]),
#         })

#     @http.route('/bike_retail_vip/bike_retail_vip/objects/<model("bike_retail_vip.bike_retail_vip"):obj>', auth='public')
#     def object(self, obj, **kw):
#         return http.request.render('bike_retail_vip.object', {
#             'object': obj
#         })

