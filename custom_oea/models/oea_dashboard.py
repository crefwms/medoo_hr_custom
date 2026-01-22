# -*- coding: utf-8 -*-
from odoo import models, fields, api
import json

class OEADashboard(models.Model):
    _name = 'oea.dashboard'
    _description = 'Painel de Controle OEA'

    # Este campo não será armazenado, apenas um placeholder para a view
    name = fields.Char(default='Painel de Controle OEA')

    # Campos para armazenar os dados calculados em formato JSON
    requirement_stats_json = fields.Text(compute='_compute_stats')
    risk_stats_json = fields.Text(compute='_compute_stats')
    action_plan_stats_json = fields.Text(compute='_compute_stats')

    # Uma única função para calcular todas as estatísticas de uma vez
    @api.depends('name')
    def _compute_stats(self):
        # Estatísticas de Requisitos
        req_data = self.env['oea.requirement'].read_group(
            domain=[],
            fields=['status'],
            groupby=['status']
        )
        req_stats = {item['status']: item['status_count'] for item in req_data}

        # Estatísticas de Riscos
        risk_data = self.env['oea.risk'].read_group(
            domain=[],
            fields=['risk_level'],
            groupby=['risk_level']
        )
        risk_stats = {item['risk_level']: item['risk_level_count'] for item in risk_data}

        # Estatísticas de Planos de Ação
        ap_data = self.env['oea.action.plan'].read_group(
            domain=[],
            fields=['status'],
            groupby=['status']
        )
        ap_stats = {item['status']: item['status_count'] for item in ap_data}

        # Atribui os dados JSON para cada registro (normalmente haverá apenas 1)
        for record in self:
            record.requirement_stats_json = json.dumps(req_stats)
            record.risk_stats_json = json.dumps(risk_stats)
            record.action_plan_stats_json = json.dumps(ap_stats)