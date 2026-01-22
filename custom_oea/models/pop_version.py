# -*- coding: utf-8 -*-
from odoo import models, fields, api

class PopVersion(models.Model):
    _name = 'pop.version'
    _rec_name = 'name'
    _description = 'Versão de um Documento POP'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _order = 'name desc'

    # O campo 'name' agora é um Char normal, não mais computado.
    name = fields.Char(string="Nome de Exibição", readonly=True, store=True)

    document_id = fields.Many2one('pop.document', string='Documento', required=True, ondelete='cascade')
    version_number = fields.Char(string='Nº da Versão', required=True, default='1.0')
    
    state = fields.Selection([
        ('draft', 'Rascunho'),
        ('in_review', 'Em Revisão'),
        ('approved', 'Aprovado'),
        ('obsolete', 'Obsoleto')
    ], string='Status', default='draft', required=True, tracking=True)
    
    effective_date = fields.Date(string='Data de Vigência')
    change_summary = fields.Text(string='Resumo das Alterações')
    author_id = fields.Many2one('res.users', string='Autor', default=lambda self: self.env.user)
    homologator_id = fields.Many2one('res.users', string='Homologador')
    approver_id = fields.Many2one('res.users', string='Aprovador')
    author_name = fields.Char(related='author_id.name')
    homologator_name = fields.Char(related='homologator_id.name')
    approver_name = fields.Char(related='approver_id.name')
    
    content_html = fields.Html(string='Conteúdo do POP (Editor)')
    attachment_file = fields.Binary(string='Anexar Arquivo (PDF, Word, etc.)')
    attachment_filename = fields.Char(string='Nome do Arquivo Anexado')
    
    oea_requirement_ids = fields.Many2many(
        'oea.requirement', 'oea_requirement_pop_version_rel',
        'pop_version_id', 'requirement_id', string='Requisitos OEA Atendidos'
    )

    # REMOVEMOS A FUNÇÃO _compute_display_name

    # ---- NOVA LÓGICA DE CRIAÇÃO ----
    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            # Pegamos os dados para montar o nome
            doc_id = vals.get('document_id')
            version_num = vals.get('version_number', 's/v')
            if doc_id:
                doc_code = self.env['pop.document'].browse(doc_id).code or 'S/DOC'
                vals['name'] = f"{doc_code} - v{version_num}"
        return super(PopVersion, self).create(vals_list)

    # ---- NOVA LÓGICA DE EDIÇÃO ----
    def write(self, vals):
        res = super(PopVersion, self).write(vals)
        # Se o número da versão ou o documento pai mudarem, recalculamos o nome
        if 'version_number' in vals or 'document_id' in vals:
            for rec in self:
                doc_code = rec.document_id.code if rec.document_id else 'S/DOC'
                version_num = rec.version_number if rec.version_number else 's/v'
                rec.name = f"{doc_code} - v{version_num}"
        return res

    def action_approve(self):
        for rec in self:
            rec.state = 'approved'
            if rec.document_id:
                rec.document_id.active_version_id = rec.id

    def action_make_obsolete(self):
        for rec in self:
            rec.state = 'obsolete'