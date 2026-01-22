# -*- coding: utf-8 -*-
from odoo import models, fields

class OEAAuditFinding(models.Model):
    _name = 'oea.audit.finding'
    _description = 'Achado de Auditoria OEA'
    _inherit = ['mail.thread', 'mail.activity.mixin']

    name = fields.Char(string='Título do Achado', required=True)
    audit_id = fields.Many2one('oea.audit', string='Auditoria', ondelete='cascade', required=True)
    
    description = fields.Html(string='Descrição Detalhada do Achado')

    finding_type = fields.Selection([
        ('conformity', 'Conformidade'),
        ('non_conformity', 'Não Conformidade'),
        ('improvement', 'Oportunidade de Melhoria')
    ], string='Tipo de Achado', required=True)

    requirement_id = fields.Many2one('oea.requirement', string='Requisito Relacionado')
    
    # A grande conexão com o Plano de Ação!
    action_plan_id = fields.Many2one('oea.action.plan', string='Plano de Ação Corretiva')