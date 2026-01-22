# -*- coding: utf-8 -*-
from odoo import models, fields, api

class OEAActionPlan(models.Model):
    _name = 'oea.action.plan'
    _description = 'Plano de Ação OEA'
    _inherit = ['mail.thread', 'mail.activity.mixin'] # Para adicionar chatter e atividades
    _order = 'due_date asc'

    name = fields.Char(string='Título da Ação', required=True)
    
    requirement_id = fields.Many2one(
        'oea.requirement', 
        string='Requisito de Origem',
        required=True,
    #    domain="[('status', '=', 'non_conforming')]", # Sugere apenas requisitos não conformes
        ondelete='cascade'
    )

    description = fields.Html(string='Descrição da Ação / Causa Raiz')

    responsible_user_id = fields.Many2one(
        'res.users', 
        string='Responsável pela Ação',
        default=lambda self: self.env.user,
        tracking=True # Rastreia mudanças no chatter
    )

    due_date = fields.Date(string='Prazo', required=True, tracking=True)

    status = fields.Selection([
        ('to_do', 'A Fazer'),
        ('in_progress', 'Em Andamento'),
        ('done', 'Concluído'),
        ('cancelled', 'Cancelado'),
    ], string='Status', default='to_do', tracking=True)

    # Quando a ação for concluída, pergunta se quer mudar o status do requisito
    def action_mark_as_done(self):
        self.status = 'done'
        # Futuramente, podemos adicionar um wizard aqui para alterar o requisito pai
    
    def action_mark_as_in_progress(self):
        self.status = 'in_progress'