# -*- coding: utf-8 -*-
from odoo import models, fields

class IsoStandard(models.Model):
    _name = 'iso.standard'
    _description = 'Norma de Certificação'
    _inherit = ['mail.thread', 'mail.activity.mixin'] # Adiciona o chatter na base do formulário

    name = fields.Char(
        string='Nome da Norma',
        required=True,
        tracking=True,
        help="Ex: Qualidade, Meio Ambiente, Saúde e Segurança Ocupacional"
    )
    code = fields.Char(
        string='Código/Referência',
        required=True,
        tracking=True,
        help="Ex: ISO 9001:2015, ISO 14001:2015, Sassmaq"
    )
    description = fields.Text(
        string='Descrição',
        tracking=True
    )
    active = fields.Boolean(
        string='Ativa',
        default=True,
        tracking=True,
        help="Marque se esta norma está ativa no sistema de gestão."
    )