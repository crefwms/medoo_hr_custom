# -*- coding: utf-8 -*-
from odoo import models, fields, api

class IsoRequirement(models.Model):
    _name = 'iso.requirement'
    _description = 'Dicionário de Requisitos da Norma'
    _rec_name = 'clause'  # Exibe a cláusula como nome principal no formulário
    _order = 'standard_id, complete_name'

    name = fields.Char(
        string='Título do Requisito/Seção',
        required=True,
        help="Título ou nome do requisito, seção ou subseção da norma."
    )
    complete_name = fields.Char(
        string='Nome Completo',
        compute='_compute_complete_name',
        store=True,
        recursive=True
    )
    standard_id = fields.Many2one(
        'iso.standard',
        string='Norma',
        required=True,
        ondelete='cascade'
    )

    standard_code = fields.Char(
        related='standard_id.code',
        string='Certificação',
        store=True # Importante para permitir buscas e filtros no futuro
    )

    clause = fields.Char(
        string='Cláusula',
        help="Ex: 4, 4.1, 8.5.3"
    )
    description = fields.Html(
        string='Descrição do Requisito',
        help="Descrição detalhada do requisito, seção ou subseção da norma, use imagens, textos, listas, etc."
    )
    # A MÁGICA DA HIERARQUIA (SEÇÕES E SUBSEÇÕES)
    parent_id = fields.Many2one(
        'iso.requirement',
        string='Requisito Pai',
        ondelete='cascade',
        index=True
    )
    child_ids = fields.One2many(
        'iso.requirement',
        'parent_id',
        string='Sub-requisitos'
    )
    
    @api.depends('name', 'parent_id.complete_name')
    def _compute_complete_name(self):
        for req in self:
            if req.parent_id:
                req.complete_name = '%s / %s' % (req.parent_id.complete_name, req.name)
            else:
                req.complete_name = req.name

    # MÉTODO ESPECIAL PARA EXIBIÇÃO
    def name_get(self):
        """
        Este método customiza como um registro de requisito é exibido
        em campos Many2one (como o 'Requisito Pai').
        """
        result = []
        for req in self:
            # Se o requisito tiver uma cláusula, mostra [cláusula] Título
            if req.clause:
                name = f'[{req.clause}] {req.name}'
            # Senão, mostra apenas o Título
            else:
                name = req.name
            result.append((req.id, name))
        return result