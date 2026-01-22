# -*- coding: utf-8 -*-
from odoo import models, fields


class IsoCorrectiveAction(models.Model):
    _name = 'iso.corrective_action'
    _description = 'Ação Corretiva ou Preventiva ISO'

    nonconformity_id = fields.Many2one('iso.nonconformity', string='Não Conformidade', required=True, ondelete='cascade')
    
    action_type = fields.Selection([
        ('correction', 'Ação de Correção'),
        ('corrective', 'Ação Corretiva'),
        ('preventive', 'Ação Preventiva'),
    ], string='Tipo de Ação', default='corrective', required=True)
    
    description = fields.Text(string='Descrição da Ação', required=True)
    responsible_id = fields.Many2one('res.users', string='Responsável pela Ação', required=True)
    due_date = fields.Date(string='Prazo')
    
    status = fields.Selection([
        ('todo', 'A Fazer'),
        ('in_progress', 'Em Andamento'),
        ('done', 'Concluída'),
        ('cancel', 'Cancelada'),
    ], string='Status', default='todo')