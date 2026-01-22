# -*- coding: utf-8 -*-
from odoo import models, fields

class OEARequirement(models.Model):
    _name = 'oea.requirement'
    _description = 'Requisitos da Certificação OEA'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _order = 'item_number'

    name = fields.Char(string='Título Resumido', required=True, help="Um título curto para o requisito. Ex: Inscrição CNPJ")
    item_number = fields.Char(string='Item', help="Ex: 1.1, 1.2, 9.16")
    
    requirement_text = fields.Html(string='Texto do Requisito')
    implementation_guide = fields.Html(string='Guia de Implementação')

    qualifier = fields.Selection([
        ('obrigatorio', 'Obrigatório'),
        ('recomendavel', 'Recomendável'),
    ], string='Qualificador', default='obrigatorio', required=True)

    category_id = fields.Many2one('oea.requirement.category', string='Critério / Categoria')
    
    intervenient_ids = fields.Many2many(
        'oea.intervenient', 
        string='Intervenientes Aplicáveis'
    )
    
    status = fields.Selection([
        ('not_evaluated', 'Não Avaliado'),
        ('in_progress', 'Em Andamento'),
        ('conforming', 'Conforme'),
        ('non_conforming', 'Não Conforme'),
    ], string='Status Interno', default='not_evaluated', tracking=True)

    responsible_user_id = fields.Many2one('res.users', string='Responsável Interno', tracking=True)
    
    pop_version_ids = fields.Many2many(
        'pop.version',
        'oea_requirement_pop_version_rel',
        'requirement_id',
        'pop_version_id',
        string='POPs de Evidência'
    )

    # No final da classe OEARequirement
    def create_action_plan(self):
        self.ensure_one()
        return {
            'type': 'ir.actions.act_window',
            'name': 'Novo Plano de Ação',
            'res_model': 'oea.action.plan',
            'view_mode': 'form',
            'target': 'new', # Abre em uma janela pop-up
            'context': {
                'default_requirement_id': self.id,
            }
        }
    
    # No final da classe OEARequirement, antes do botão que já criamos
    def action_start_evaluation(self):
        self.status = 'in_progress'

    def action_mark_conforming(self):
        self.status = 'conforming'

    def action_mark_non_conforming(self):
        self.status = 'non_conforming'