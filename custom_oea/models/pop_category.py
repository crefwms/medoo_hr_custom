# -*- coding: utf-8 -*-
from odoo import models, fields

class PopCategory(models.Model):
    _name = 'pop.category'
    _description = 'Categoria de Documentos POP'
    _order = 'name'

    name = fields.Char(string='Nome da Categoria', required=True)
    code = fields.Char(string='Sigla', required=True, size=5)

    _sql_constraints = [
        ('code_uniq', 'unique(code)', 'A sigla da categoria deve ser única!'),
    ]

# A herança do res.company deve estar em um arquivo separado ou aqui embaixo,
# mas garanta que o código principal do PopCategory esteja limpo como acima.
class ResCompany(models.Model):
    _inherit = 'res.company'
    
    code = fields.Char(string='Sigla da Empresa', size=3, help="Sigla de 3 letras para a empresa, usada em códigos de documentos.")