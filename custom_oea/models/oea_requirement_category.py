# -*- coding: utf-8 -*-
from odoo import models, fields

class OEARequirementCategory(models.Model):
    _name = 'oea.requirement.category'
    _description = 'Categoria de Requisitos OEA'
    _order = 'name'

    name = fields.Char(string='Nome da Categoria', required=True)
    description = fields.Text(string='Descrição')
    parent_id = fields.Many2one('oea.requirement.category', string='Categoria Pai', ondelete='cascade')