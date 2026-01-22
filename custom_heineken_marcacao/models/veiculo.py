# -*- coding: utf-8 -*-

from odoo import models, fields, api

# 1. Modelo de Tipo de Carroceria
class MarcacaoTipoCarroceria(models.Model):
    _name = 'marcacao.carroceria.tipo'
    _description = 'Tipo de Carroceria do Veículo'
    _order = 'name'

    name = fields.Char(string='Tipo de Carroceria', required=True, translate=True)
    # Adicione um campo para descrever o tipo, se necessário
    description = fields.Text(string='Descrição')

# 2. Modelo de Tipo de Amarração
class MarcacaoTipoAmarracao(models.Model):
    _name = 'marcacao.amarracao.tipo'
    _description = 'Tipo de Amarração'
    _order = 'name'

    name = fields.Char(string='Tipo de Amarração', required=True, translate=True)
    description = fields.Text(string='Descrição')

# 3. Modelo de Tipo de Aperto
class MarcacaoTipoAperto(models.Model):
    _name = 'marcacao.aperto.tipo'
    _description = 'Tipo de Aperto da Amarração'
    _order = 'name'

    name = fields.Char(string='Tipo de Aperto', required=True, translate=True)
    description = fields.Text(string='Descrição')

class MarcacaoTipoVeiculoGeral(models.Model):
    _name = 'marcacao.tipo.veiculo.geral'
    _description = 'Tipo Geral de Veículo'
    _order = 'name'

    name = fields.Char(string='Tipo Geral', required=True, translate=True, help="Ex: VUC, Toco, Truck, Carreta, Rodo-trem")
    description = fields.Text(string='Descrição')

# 4. Modelo de Tipo de Implemento (combina os acima)
class MarcacaoTipoImplemento(models.Model):
    _name = 'marcacao.veiculo.tipo'
    _description = 'Configuração do Tipo de Implemento'
    _order = 'name'

    name = fields.Char(string='Descrição do Tipo de Implemento', required=True, help="Ex: Carreta Sider 3 Eixos, Baú 2 Eixos")

    carroceria_id = fields.Many2one(
        'marcacao.carroceria.tipo', 
        string='Tipo de Carroceria', 
        required=True
    )

    capacidade_pbr1 = fields.Integer(string='Capacidade (Paletes PBR1)', help="Quantos paletes PBR1 o implemento comporta.")

    amarracao_id = fields.Many2one(
        'marcacao.amarracao.tipo', 
        string='Tipo de Amarração Padrão', 
        help="Tipo de amarração comumente utilizada para este implemento."
    )
    aperto_id = fields.Many2one(
        'marcacao.aperto.tipo', 
        string='Tipo de Aperto Padrão', 
        help="Tipo de aperto da amarração comumente utilizada."
    )
    lacres_padrao_qty = fields.Integer(string='Qtd. Lacres Padrão', default=0)

# 5. Modelo de Veículo (Cavalo e Implemento)
class MarcacaoVeiculo(models.Model):
    _name = 'marcacao.veiculo'
    _description = 'Cadastro de Veículos (Cavalo ou Implemento)'
    _order = 'placa'
    _rec_name = 'placa'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    

    placa = fields.Char(
        string='Placa', 
        required=True, 
        umnique=True, 
        help="Placa do veículo ou implemento (Ex: ABC1234, ABC1B23)")

    eixos_qty = fields.Integer(
        string='Quantidade de Eixos', 
        required=True, 
        help="Quantidade total de eixos deste componente (cavalo ou implemento)."
    )

    tipo_componente = fields.Selection([
        ('cavalo', 'Cavalo Mecânico'),
        ('implemento', 'Implemento (Carreta/Reboque)'),
    ], string='Tipo de Componente', required=True, default='cavalo')

    tipo_veiculo_geral_id = fields.Many2one( # <-- ESTE É O CAMPO QUE ESTÁ FALTANDO OU COM ERRO
        'marcacao.tipo.veiculo.geral',
        string='Tipo Geral de Veículo',
        required=True, # Adicionei required=True, pois é uma informação importante
        help="Classificação geral do veículo (VUC, Toco, Truck, Carreta, Rodo-trem, etc.)"
    )

    transportadora_id = fields.Many2one(
        'res.partner', 
        string='Transportadora', 
        domain="[('is_company', '=', True)]", # Filtra apenas empresas
        help="Transportadora proprietária ou responsável pelo veículo."
    )

    tipo_implemento_id = fields.Many2one(
        'marcacao.veiculo.tipo', 
        string='Tipo de Implemento', 
        help="Configurações padrão para este implemento.",
    )
    # Campos computados para trazer as características do tipo_implemento, se aplicável
    carroceria_id = fields.Many2one(related='tipo_implemento_id.carroceria_id', string='Tipo de Carroceria', readonly=True)
    capacidade_pbr1 = fields.Integer(related='tipo_implemento_id.capacidade_pbr1', string='Capacidade PBR1', readonly=True)
    amarracao_id = fields.Many2one(related='tipo_implemento_id.amarracao_id', string='Amarração Padrão', readonly=True)
    aperto_id = fields.Many2one(related='tipo_implemento_id.aperto_id', string='Aperto Padrão', readonly=True)
    lacres_padrao_qty = fields.Integer(related='tipo_implemento_id.lacres_padrao_qty', string='Qtd. Lacres Padrão', readonly=True)

    _sql_constraints = [
        ('placa_unique', 'unique(placa)', 'A placa do veículo deve ser única!'),
    ]

    @api.onchange('tipo_componente')
    def _onchange_tipo_componente(self):
        if self.tipo_componente != 'implemento':
            self.tipo_implemento_id = False # Limpa o tipo de implemento se não for implemento