# -*- coding: utf-8 -*-
# from odoo import http


# class ControleAtivos(http.Controller):
#     @http.route('/controle_ativos/controle_ativos', auth='public')
#     def index(self, **kw):
#         return "Hello, world"

#     @http.route('/controle_ativos/controle_ativos/objects', auth='public')
#     def list(self, **kw):
#         return http.request.render('controle_ativos.listing', {
#             'root': '/controle_ativos/controle_ativos',
#             'objects': http.request.env['controle_ativos.controle_ativos'].search([]),
#         })

#     @http.route('/controle_ativos/controle_ativos/objects/<model("controle_ativos.controle_ativos"):obj>', auth='public')
#     def object(self, obj, **kw):
#         return http.request.render('controle_ativos.object', {
#             'object': obj
#         })

