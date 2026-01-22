# -*- coding: utf-8 -*-
from odoo import models, fields, api, _

class IsoDocument(models.Model):
    _name = 'iso.document'
    _description = 'Documento Controlado do Sistema de Gestão'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _order = 'code'

    name = fields.Char(string='Título do Documento', required=True, tracking=True)
    code = fields.Char(string='Código', required=True, copy=False, readonly=True, default=lambda self: _('Novo'))
    
    document_type = fields.Selection([
        ('procedure', 'Procedimento Operacional Padrão (POP)'),
        ('instruction', 'Instrução de Trabalho (IT)'),
        ('policy', 'Política'),
        ('form', 'Formulário'),
        ('manual', 'Manual'),
        ('other', 'Outro'),
    ], string='Tipo de Documento', required=True, tracking=True)
    
    state = fields.Selection([
        ('draft', 'Rascunho'),
        ('in_review', 'Em Revisão'),
        ('approved', 'Aprovado'),
        ('obsolete', 'Obsoleto'),
    ], string='Estado', default='draft', tracking=True)
    
    version = fields.Float(string='Versão', default=1.0, digits=(16, 2), tracking=True)
    active = fields.Boolean(default=True)

    requirement_ids = fields.Many2many('iso.requirement', string='Requisitos Vinculados')
    
    author_id = fields.Many2one('res.users', string='Autor', default=lambda self: self.env.user, tracking=True)
    approver_id = fields.Many2one('res.users', string='Aprovador', tracking=True)
    approval_date = fields.Date(string='Data de Aprovação', readonly=True, tracking=True)
    next_review_date = fields.Date(string='Próxima Revisão', tracking=True)

    attachment_data = fields.Binary(string='Arquivo', required=True)
    attachment_name = fields.Char(string='Nome do Arquivo')

    # A linha abaixo estava causando o erro de indentação
    version_history_ids = fields.One2many('iso.document.version', 'document_id', string='Histórico de Versões')

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if vals.get('code', _('Novo')) == _('Novo'):
                vals['code'] = self.env['ir.sequence'].next_by_code('iso.document.sequence') or _('Novo')
        return super().create(vals_list)

    def action_submit_for_review(self):
        """Muda o estado para 'Em Revisão'."""
        self.write({'state': 'in_review'})

    def action_approve(self):
        """
        Aprova o documento.
        Futuramente, aqui entrará a lógica de criar um registro de versão histórica.
        """
        self.write({
            'state': 'approved',
            'approver_id': self.env.user.id,
            'approval_date': fields.Date.context_today(self),
        })

    def action_send_back_to_draft(self):
        """Retorna o documento para o estado de Rascunho."""
        self.write({'state': 'draft'})

    def action_make_obsolete(self):
        """Torna o documento obsoleto."""
        self.write({'state': 'obsolete'})

    def action_create_new_version(self):
        """Cria uma nova versão de um documento aprovado."""
        self.ensure_one() # Garante que a operação é feita em um único documento por vez
        
        # 1. Cria o registro no Arquivo Histórico com os dados da versão atual (antiga)
        self.env['iso.document.version'].create({
            'document_id': self.id,
            'version': self.version,
            'change_date': fields.Date.context_today(self),
            'change_user_id': self.env.user.id,
            'change_reason': 'Criação de nova versão.', # Um motivo padrão
            'attachment_data': self.attachment_data,
            'attachment_name': self.attachment_name,
        })
        
        # 2. Atualiza o documento principal para a nova versão
        self.write({
            'state': 'draft',           # Retorna ao estado de Rascunho para edição
            'version': self.version + 1.0, # Incrementa o número da versão
            'approver_id': False,       # Limpa o aprovador anterior
            'approval_date': False,     # Limpa a data de aprovação anterior
        })
        
        return {
            'type': 'ir.actions.act_window',
            'res_model': 'iso.document',
            'view_mode': 'form',
            'res_id': self.id,
            'target': 'current',
        }