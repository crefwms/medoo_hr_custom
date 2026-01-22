# -*- coding: utf-8 -*-

from odoo import models, fields, api

class Viagem(models.Model):
    _name = 'meu_diario.viagem'
    _description = 'Registro de Viagem do Maluco'
    _inherit = ['mail.thread', 'mail.activity.mixin'] # CORRIGIDO: Removido 'mail.followers'

    name = fields.Char(string='Nome da Viagem', required=True)
    local = fields.Char(string='Local da Viagem', help="Cidade ou país visitado.")
    data_inicio = fields.Date(string='Data de Início')
    capa = fields.Binary(string='Capa da Viagem', help="Imagem representativa da viagem.")
    data_fim = fields.Date(string='Data de Fim')
    descricao = fields.Text(string='Descrição da Viagem')
    notas_pessoais = fields.Html(string='Notas Pessoais', sanitize_attributes=False)
    situacao = fields.Selection([
        ('planejada', 'Planejada'),
        ('em_andamento', 'Em Andamento'),
        ('concluida', 'Concluída'),
        ('cancelada', 'Cancelada'),
    ], string='Situação', default='planejada', required=True)

    lembranca_ids = fields.One2many(
        'meu_diario.lembranca', 'viagem_id', string="Lembranças"
    )

    def action_marcar_concluida(self):
        for record in self:
            if record.situacao != 'concluida':
                record.situacao = 'concluida'
                record.message_post(body="Viagem marcada como concluída!")