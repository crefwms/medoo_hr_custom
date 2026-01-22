# -*- coding: utf-8 -*-

from odoo import models, fields

class Lembranca(models.Model):
    _name = 'meu_diario.lembranca'
    _description = 'Lembrança de Viagem do Maluco'

    name = fields.Char(string='Nome da Lembrança', required=True)
    descricao = fields.Text(string='Descrição')
    foto = fields.Binary(string='Foto') # Para armazenar a imagem
    is_favorita = fields.Boolean(string='Lembrança Favorita', default=False)

    # Campo Many2one para ligar a lembrança à sua viagem
    viagem_id = fields.Many2one('meu_diario.viagem', string="Viagem", required=True, ondelete='cascade')