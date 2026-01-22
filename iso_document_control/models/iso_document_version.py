# -*- coding: utf-8 -*-
from odoo import models, fields

class IsoDocumentVersion(models.Model):
    _name = 'iso.document.version'
    _description = 'Histórico de Versão de Documento'
    _order = 'document_id, version desc'

    document_id = fields.Many2one(
        'iso.document', 
        string='Documento Principal', 
        required=True, 
        ondelete='cascade'
    )
    version = fields.Float(string='Versão', required=True, digits=(16, 2))
    
    # Campos relacionados para fácil visualização do histórico
    name = fields.Char(related='document_id.name', string='Título do Documento', readonly=True)
    code = fields.Char(related='document_id.code', string='Código', readonly=True)

    # Dados do momento em que esta versão se tornou obsoleta
    change_date = fields.Date(string='Data da Mudança', readonly=True)
    change_user_id = fields.Many2one('res.users', string='Alterado Por', readonly=True)
    change_reason = fields.Text(string='Motivo da Alteração', readonly=True)

    # Cópia do anexo no momento em que foi arquivado
    attachment_data = fields.Binary(string='Arquivo da Versão', readonly=True)
    attachment_name = fields.Char(string='Nome do Arquivo', readonly=True)