# -*- coding: utf-8 -*-
from odoo import models, fields, api, _
from datetime import date

class IsoAuditPlan(models.Model):
    _name = 'iso.audit.plan'
    _description = 'Plano Anual de Auditoria Sassmaq'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _order = 'year desc'

    name = fields.Char(
        string='Nome do Plano',
        compute='_compute_name',
        store=True,
        readonly=True
    )
    year = fields.Integer(
        string='Ano',
        required=True,
        default=lambda self: date.today().year
    )
    state = fields.Selection([
        ('draft', 'Rascunho'),
        ('approved', 'Aprovado'),
        ('done', 'Realizado'),
    ], string='Estado', default='draft', tracking=True)
    
    company_id = fields.Many2one(
        'res.company', 
        string='Empresa', 
        default=lambda self: self.env.company
    )
    
    audit_ids = fields.One2many('iso.audit', 'plan_id', string='Auditorias do Plano')

    @api.depends('year')
    def _compute_name(self):
        for plan in self:
            if plan.year:
                plan.name = _('Plano de Auditoria - %s') % plan.year
            else:
                plan.name = _('Novo Plano de Auditoria')

    # ===== MÉTODOS DE AÇÃO QUE ESTAVAM FALTANDO =====
    def action_approve(self):
        self.write({'state': 'approved'})

    def action_done(self):
        self.write({'state': 'done'})