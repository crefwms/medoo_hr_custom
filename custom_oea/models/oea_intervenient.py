# -*- coding: utf-8 -*-
from odoo import models, fields

class OEAIntervenient(models.Model):
    _name = 'oea.intervenient'
    _description = 'Interveniente OEA'
    _order = 'name'

    name = fields.Char(string='Nome do Interveniente', required=True)