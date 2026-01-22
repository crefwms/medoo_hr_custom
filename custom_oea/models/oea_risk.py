# -*- coding: utf-8 -*-
from odoo import models, fields, api

class OEARisk(models.Model):
    _name = 'oea.risk'
    _description = 'Gestão de Risco OEA'
    _inherit = ['mail.thread', 'mail.activity.mixin']

    name = fields.Char(string='Título do Risco', required=True)
    description = fields.Html(string='Descrição Detalhada do Risco')

    requirement_ids = fields.Many2many('oea.requirement', string='Requisitos Afetados')

    probability = fields.Selection([
        ('low', 'Baixa'),
        ('medium', 'Média'),
        ('high', 'Alta')
    ], string='Probabilidade', default='low', tracking=True)

    impact = fields.Selection([
        ('low', 'Baixo'),
        ('medium', 'Médio'),
        ('high', 'Alto')
    ], string='Impacto', default='low', tracking=True)

    risk_level = fields.Selection([
        ('low', 'Baixo'),
        ('moderate', 'Moderado'),
        ('high', 'Alto'),
        ('critical', 'Crítico')
    ], string='Nível de Risco', compute='_compute_risk_level', store=True)

    treatment_plan = fields.Html(string='Plano de Tratamento e Mitigação')

    status = fields.Selection([
        ('identified', 'Identificado'),
        ('in_treatment', 'Em Tratamento'),
        ('mitigated', 'Mitigado'),
        ('accepted', 'Aceito')
    ], string='Status', default='identified', tracking=True)

    responsible_user_id = fields.Many2one('res.users', string='Responsável pelo Risco', tracking=True)

    @api.depends('probability', 'impact')
    def _compute_risk_level(self):
        for risk in self:
            # Lógica simples para calcular o nível de risco
            p = risk.probability
            i = risk.impact
            if p == 'high' and i == 'high':
                risk.risk_level = 'critical'
            elif p == 'high' or i == 'high':
                risk.risk_level = 'high'
            elif p == 'medium' and i == 'medium':
                risk.risk_level = 'high'
            elif p == 'medium' or i == 'medium':
                risk.risk_level = 'moderate'
            else:
                risk.risk_level = 'low'
    
    def action_start_treatment(self):
        for rec in self:
            rec.status = 'in_treatment'

    def action_mark_as_mitigated(self):
        for rec in self:
            rec.status = 'mitigated'
            
    def action_mark_as_accepted(self):
        for rec in self:
            rec.status = 'accepted'