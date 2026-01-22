# -*- coding: utf-8 -*-
from odoo import models, fields, api, _


class IsoNonconformity(models.Model):
    _name = 'iso.nonconformity'
    _description = 'Registro de Não Conformidade'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _order = 'detection_date desc'

    name = fields.Char(
        string='Referência',
        required=True,
        copy=False,
        readonly=True,
        default=lambda self: _('Novo')
    )
    description = fields.Text(string='Descrição da Não Conformidade', required=True, tracking=True)
    detection_date = fields.Date(string='Data da Detecção', required=True, default=fields.Date.context_today, tracking=True)
    source = fields.Selection([
        ('audit_internal', 'Auditoria Interna'),
        ('audit_external', 'Auditoria Externa'),
        ('customer_complaint', 'Reclamação de Cliente'),
        ('process_monitoring', 'Monitoramento de Processo'),
        ('other', 'Outro'),
    ], string='Origem', required=True, tracking=True)
    
    requirement_ids = fields.Many2many(
        'iso.requirement',
        string='Requisitos Afetados',
        help="Selecione um ou mais requisitos do Dicionário que foram violados."
    )
    
    responsible_id = fields.Many2one('res.users', string='Responsável pelo Tratamento', tracking=True, default=lambda self: self.env.user)
    
    state = fields.Selection([
        ('draft', 'Rascunho'),
        ('in_analysis', 'Em Análise'),
        ('action_plan', 'Plano de Ação Definido'),
        ('in_progress', 'Em Execução'),
        ('done', 'Concluída'),
        ('cancel', 'Cancelada'),
    ], string='Estado', default='draft', tracking=True)

    corrective_action_ids = fields.One2many('iso.corrective_action', 'nonconformity_id', string='Ações Corretivas')
    
    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if vals.get('name', _('Novo')) == _('Novo'):
                vals['name'] = self.env['ir.sequence'].next_by_code('iso.nonconformity.sequence') or _('Novo')
        return super(IsoNonconformity, self).create(vals_list)

    def action_confirm(self):
        self.write({'state': 'in_analysis'})

    def action_plan(self):
        self.write({'state': 'action_plan'})

    def action_progress(self):
        self.write({'state': 'in_progress'})
        
    def action_done(self):
        self.write({'state': 'done'})
        
    def action_cancel(self):
        self.write({'state': 'cancel'})