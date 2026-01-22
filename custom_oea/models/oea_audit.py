# -*- coding: utf-8 -*-
from odoo import models, fields

class OEA_Audit(models.Model):
    _name = 'oea.audit'
    _description = 'Auditoria OEA'
    _inherit = ['mail.thread', 'mail.activity.mixin']

    name = fields.Char(string='Título da Auditoria', required=True)
    audit_type = fields.Selection([
        ('internal', 'Interna'),
        ('external', 'Externa (RFB / Outros)')
    ], string='Tipo de Auditoria', default='internal', required=True)
    
    state = fields.Selection([
        ('draft', 'Planejamento'),
        ('in_progress', 'Em Andamento'),
        ('done', 'Concluída'),
        ('cancelled', 'Cancelada')
    ], string='Status', default='draft', tracking=True)

    start_date = fields.Date(string='Data de Início')
    end_date = fields.Date(string='Data de Fim')

    lead_auditor_id = fields.Many2one('res.users', string='Auditor Líder')
    auditor_ids = fields.Many2many('res.users', string='Equipe de Auditores')

    scope = fields.Html(string='Escopo e Objetivos da Auditoria')
    
    requirement_ids = fields.Many2many('oea.requirement', string='Requisitos no Escopo')

    finding_ids = fields.One2many('oea.audit.finding', 'audit_id', string='Achados da Auditoria')

    def action_start(self):
        self.state = 'in_progress'

    def action_done(self):
        self.state = 'done'

    def action_cancel(self):
        self.state = 'cancelled'