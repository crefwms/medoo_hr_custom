# -*- coding: utf-8 -*-

from odoo import models, fields, api

class PartnerCategory(models.Model):
    _inherit = 'res.partner.category'

    is_driver = fields.Boolean(string='É uma tag de Motorista?', help="Marque se esta tag identifica um contato como motorista.")

class Partner(models.Model):
    _inherit = 'res.partner'

    is_driver = fields.Boolean(
        string='É Motorista?',
        compute='_compute_is_driver',
        store=True, # Armazenar para permitir buscas eficientes
        help="Indica se este parceiro está associado a uma tag de motorista."
    )

    @api.depends('category_id.is_driver')
    def _compute_is_driver(self):
        for partner in self:
            partner.is_driver = any(cat.is_driver for cat in partner.category_id)