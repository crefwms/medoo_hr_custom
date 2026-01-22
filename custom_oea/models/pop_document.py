# -*- coding: utf-8 -*-
from odoo import models, fields, api
import logging

_logger = logging.getLogger(__name__)

class PopDocument(models.Model):
    _name = 'pop.document'
    _description = 'Documento POP (Mestre)'
    _order = 'code'

    name = fields.Char(string='Título do Documento', required=True)
    # Usando sua lógica de "Novo" como default e readonly
    document_type_id = fields.Many2one('pop.document.type', string='Tipo de Documento', help="Tipo de documento controlado, como POP, POL, DOC, OEA.")
    code = fields.Char(string='Código', required=True, readonly=True, default='Novo')
    category_id = fields.Many2one('pop.category', string='Categoria', required=True)

    active_version_id = fields.Many2one(
        'pop.version',
        string='Versão Ativa',
    )
    version_history_ids = fields.One2many(
        'pop.version',
        'document_id',
        string='Histórico de Versões'
    )

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if vals.get('code', 'Novo') == 'Novo':
                # Busca a categoria selecionada
                category = self.env['pop.category'].browse(vals.get('category_id'))
                # Busca a sigla da empresa
                company_code = self.env.company.code.upper() if self.env.company.code else 'SC'
                
                # --- ESTA É A PARTE NOVA E CRUCIAL QUE PRECISA SER ATUALIZADA ---
                
                # 1. Busca o ID do "Tipo de Documento" que veio do formulário
                doc_type_id = vals.get('document_type_id')
                
                # 2. Com o ID, busca o registro do tipo e pega a sua sigla ('code')
                doc_type_code = self.env['pop.document.type'].browse(doc_type_id).code if doc_type_id else 'DOC'
                
                # 3. Monta o prefixo DINÂMICO, usando a sigla encontrada
                prefix = f"{doc_type_code.upper()}_{category.code}_{company_code}_" # Ajustei a ordem para ficar como você queria
                
                # Gera o código completo usando a sequência
                sequence = self.env['ir.sequence'].next_by_code('pop.document.sequence') or '0000'
                vals['code'] = prefix + sequence

                _logger.info(f"Gerando Documento: Código={vals['code']}")
        
        return super(PopDocument, self).create(vals_list)