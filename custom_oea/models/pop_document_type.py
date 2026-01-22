# -*- coding: utf-8 -*-
from odoo import models, fields

class PopDocumentType(models.Model):
    _name = 'pop.document.type'
    _description = 'Tipo de Documento Controlado'
    _order = 'name'

    name = fields.Char(string='Nome do Tipo', required=True)
    code = fields.Char(string='Sigla', required=True, size=5, help="Ex: POP, POL, DOC, OEA")

    _sql_constraints = [
        ('code_uniq', 'unique(code)', 'A sigla do tipo de documento deve ser única!'),
    ]