# -*- coding: utf-8 -*-
from odoo import models, fields, api, _

class IsoAudit(models.Model):
    _name = 'iso.audit'
    _description = 'Auditoria do Sistema de Gestão Sassmaq'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _order = 'planned_start_date desc'

    name = fields.Char(string='Título da Auditoria', required=True, tracking=True)
    
    plan_id = fields.Many2one(
        'iso.audit.plan', 
        string='Plano Anual', 
        ondelete='cascade',
        help="Plano ao qual esta auditoria pertence."
    )
    
    state = fields.Selection([
        ('planned', 'Planejada'),
        ('in_progress', 'Em Andamento'),
        ('done', 'Realizada'),
        ('cancelled', 'Cancelada'),
    ], string='Estado', default='planned', tracking=True)
    
    scope = fields.Text(string='Escopo da Auditoria', required=True)
    
    auditor_ids = fields.Many2many(
        'res.users', 
        string='Equipe Auditora'
    )
    
    planned_start_date = fields.Date(string='Data Planejada (Início)')
    planned_end_date = fields.Date(string='Data Planejada (Fim)')
    
    actual_start_date = fields.Date(string='Data Real (Início)')
    actual_end_date = fields.Date(string='Data Real (Fim)')

    # aqui listaremos todas as constatações desta auditoria.
    finding_ids = fields.One2many('iso.audit.finding', 'audit_id', string='Constatações')

    def action_start(self):
        self.write({'state': 'in_progress', 'actual_start_date': fields.Date.context_today(self)})

    def action_finish(self):
        self.write({'state': 'done', 'actual_end_date': fields.Date.context_today(self)})
