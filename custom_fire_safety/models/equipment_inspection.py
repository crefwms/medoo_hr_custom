# -*- coding: utf-8 -*-
from odoo import models, fields

class EquipmentInspection(models.Model):
    _name = 'equipment.inspection'
    _description = 'Registro de Inspeção de Equipamento'
    _order = 'inspection_date desc' # Sempre mostrar as mais recentes primeiro

    equipment_id = fields.Many2one('fire.safety.equipment', string='Equipamento', required=True, ondelete='cascade')
    inspection_date = fields.Date(string='Data da Inspeção', default=fields.Date.context_today, required=True)
    inspector_id = fields.Many2one('res.users', string='Inspetor', default=lambda self: self.env.user)

    state = fields.Selection([
        ('ok', 'Conforme'),
        ('nok', 'Não Conforme'),
    ], string='Resultado', default='ok', required=True)

    notes = fields.Text(string='Observações')