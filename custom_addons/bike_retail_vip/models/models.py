# -*- coding: utf-8 -*-

# from odoo import models, fields, api


# class bike_retail_vip(models.Model):
#     _name = 'bike_retail_vip.bike_retail_vip'
#     _description = 'bike_retail_vip.bike_retail_vip'

#     name = fields.Char()
#     value = fields.Integer()
#     value2 = fields.Float(compute="_value_pc", store=True)
#     description = fields.Text()
#
#     @api.depends('value')
#     def _value_pc(self):
#         for record in self:
#             record.value2 = float(record.value) / 100

