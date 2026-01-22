# -*- coding: utf-8 -*-
import urllib.parse
from odoo import models, fields, api, _ # Importar _ para internacionalização
import logging

_logger = logging.getLogger(__name__) # Esta linha define _logger

class MarcacaoRegistro(models.Model):
    _name = 'marcacao.registro'
    _description = 'Registro de Marcação de Veículos'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _order = 'data_chegada desc, name desc' # Ordenar por data de chegada mais recente

    name = fields.Char(string='Número da Marcação', required=True, copy=False, readonly=True, index=True, default=lambda self: self.env['ir.sequence'].next_by_code('marcacao.registro') or _('Novo'))
    data_chegada = fields.Datetime(string='Data e Hora de Chegada', required=True, default=fields.Datetime.now, tracking=True)
    data_entrada = fields.Datetime(string='Data e Hora de Entrada', tracking=True)
    data_saida = fields.Datetime(string='Data e Hora de Saída', tracking=True)

    # Campos de Motorista e Veículo
    motorista_id = fields.Many2one(
        'res.partner', 
        string='Motorista', 
        required=True, 
        domain="[('is_driver', '=', True)]", # Será adicionado via tag "Motorista"
        help="Motorista responsável pela marcação."
    )
    veiculo_cavalo_id = fields.Many2one(
        'marcacao.veiculo', 
        string='Cavalo Mecânico', 
        domain="[('tipo_componente', '=', 'cavalo')]", 
        help="Placa do cavalo mecânico."
    )
    veiculo_implemento_id = fields.Many2one(
        'marcacao.veiculo', 
        string='Implemento (Carreta/Reboque)', 
        domain="[('tipo_componente', '=', 'implemento')]", 
        help="Placa do implemento (carreta, reboque)."
    )
    transportadora_id = fields.Many2one(
        'res.partner',
        string='Transportadora',
        related='veiculo_cavalo_id.transportadora_id', # Puxa da transportadora do cavalo
        store=True, # Armazena para facilitar buscas e relatórios
        readonly=True
    )

    total_eixos = fields.Integer(
        string='Total de Eixos (Pedágio)',
        compute='_compute_total_eixos',
        store=True,
        help="Soma dos eixos do Cavalo Mecânico e do Implemento para cálculo de pedágio."
    )

    # Campos relacionados ao implemento para exibição fácil
    carroceria_id = fields.Many2one(related='veiculo_implemento_id.carroceria_id', string='Tipo de Carroceria', readonly=True)
    eixos_qty = fields.Integer(related='veiculo_implemento_id.eixos_qty', string='Qtd. Eixos', readonly=True)
    capacidade_pbr1 = fields.Integer(related='veiculo_implemento_id.capacidade_pbr1', string='Capacidade (Paletes PBR1)', readonly=True)
    amarracao_id = fields.Many2one(related='veiculo_implemento_id.amarracao_id', string='Amarração Padrão', readonly=True)
    aperto_id = fields.Many2one(related='veiculo_implemento_id.aperto_id', string='Aperto Padrão', readonly=True)
    lacres_padrao_qty = fields.Integer(related='veiculo_implemento_id.lacres_padrao_qty', string='Qtd. Lacres Padrão', readonly=True)

    # Localização do Veículo
    location_id = fields.Many2one(
        'stock.location',
        string='Local Atual do Veículo',
        help="Local onde o caminhão está esperando ou operando (Pátio, Doca, Bolsão)."
    )

    # Tipos de Operação
    tipo_operacao_principal = fields.Selection([
        ('in', 'Inbound'),
        ('out', 'Outbound'),
        ('inout', 'In/Out (Descarrega e Carrega)'),
        ('otc', 'OTC (Outros Processos de Carga)')
    ], string='Tipo de Operação', required=True, default='in', tracking=True)

    tipo_operacao_inbound = fields.Selection([
        ('devolucao_cliente', 'Devolução de Cliente'),
        ('transferencia', 'Transferência'),
        ('recebimento', 'Recebimento de Fornecedor'),
        ('baldeio', 'Baldeio'),
        ('outra_in', 'Outra Entrada'),
    ], string='Detalhe Inbound')

    tipo_operacao_outbound = fields.Selection([
        ('venda', 'Venda'),
        ('devolucao_forn', 'Devolução para Fornecedor'),
        ('retorno_fabrica', 'Retorno para Fábrica'),
        ('retorno_intercompany', 'Retorno Intercompany'),
        ('outra_out', 'Outra Saída'),
    ], string='Detalhe Outbound')

    # Troca de NF
    requer_troca_nf = fields.Boolean(string='Requer Troca de NF?')
    troca_nf_inicio = fields.Datetime(string='Início Troca NF')
    troca_nf_fim = fields.Datetime(string='Fim Troca NF')

    # Prioridades (principalmente para Outbound)
    prioridade_outbound = fields.Selection([
        ('top18', 'TOP 18'),
        ('diamante', 'Diamante'),
        ('agenda', 'Agenda Normal'),
        ('perca_agenda', 'Perca de Agenda'),
    ], string='Prioridade Outbound', help="Prioridade de carregamento para operações de saída.")

    canal_venda = fields.Selection([
        ('y01', 'Y01 (Distribuidor)'),
        ('y02', 'Y02 (Key Account)'),
        ('y04', 'Y04 (Venda Direta)'),
        ('y055', 'Y055 (Exportação)'),
        ('outros', 'Outros'),
    ], string='Canal de Vendas')

    # Lacre
    requer_lacre = fields.Boolean(
        string='Requer Lacre?', 
        compute='_compute_requer_lacre', 
        store=True, 
        readonly=False, # Permite alteração manual, se necessário
        help="Indica se a operação de saída requer lacre. Calculado com base na prioridade ou marcado manualmente."
    )
    tipo_frete = fields.Selection([
        ('cif', 'CIF (Custo, Seguro e Frete)'),
        ('fob', 'FOB (Frete por Conta do Destinatário)'),
        ('t2', 'T2 (Condiciona Envio e Retorno)'),
    ], string='Tipo de Frete', default='cif')

    qr_code_image = fields.Binary(
        string="QR Code",
        compute='_compute_qr_code_image',
        store=True, # Armazenar para não gerar toda hora
        attachment=True, # Para Odoo gerenciar o armazenamento do arquivo
        help="Imagem do QR Code gerada automaticamente para esta marcação."
    )


    state = fields.Selection([
        ('marcado', 'Marcado'),
        ('patio', 'Pátio'),
        ('operando', 'Operando'),
        ('finalizado', 'Finalizado'),
        ('cancelado', 'Cancelado'),
    ], string='Status', default='marcado', tracking=True, group_expand='_group_expand_states')

    qr_code_url = fields.Char(
        string="QR Code URL",
        compute='_compute_qr_code_url',
        help="URL dinâmica para a geração do QR Code."
    )

    @api.depends('veiculo_cavalo_id.eixos_qty', 'veiculo_implemento_id.eixos_qty')
    def _compute_total_eixos(self):
        for record in self:
            eixos_cavalo = record.veiculo_cavalo_id.eixos_qty if record.veiculo_cavalo_id else 0
            eixos_implemento = record.veiculo_implemento_id.eixos_qty if record.veiculo_implemento_id else 0
            record.total_eixos = eixos_cavalo + eixos_implemento

    # Funções para campos computados e onchange
    @api.depends('prioridade_outbound')
    def _compute_requer_lacre(self):
        for record in self:
            record.requer_lacre = record.prioridade_outbound in ('top18', 'diamante')

    @api.depends('name') # Depende do número da marcação
    def _compute_qr_code_image(self):
        for record in self:
            if record.name:
                try:
                    qr = qrcode.QRCode(
                        version=1,
                        error_correction=qrcode.constants.ERROR_CORRECT_L,
                        box_size=10,
                        border=4,
                    )
                    qr.add_data(record.name)
                    qr.make(fit=True)
                    img = qr.make_image(fill_color="black", back_color="white")
                    
                    # Salvar a imagem em um buffer de memória e codificar em base64
                    buffered = io.BytesIO()
                    img.save(buffered, format="PNG")
                    record.qr_code_image = base64.b64encode(buffered.getvalue())
                except Exception as e:
                    record.qr_code_image = False
                    _logger.error(f"Erro ao gerar QR Code para marcação {record.name}: {e}")
            else:
                record.qr_code_image = False

    @api.onchange('tipo_operacao_principal')
    def _onchange_tipo_operacao_principal(self):
        # Limpa os detalhes se o tipo principal mudar
        if self.tipo_operacao_principal not in ('in', 'inout'):
            self.tipo_operacao_inbound = False
        if self.tipo_operacao_principal not in ('out', 'inout'):
            self.tipo_operacao_outbound = False

        # Limpa prioridade e canal de venda se não for outbound
        if self.tipo_operacao_principal != 'out':
            self.prioridade_outbound = False
            self.canal_venda = False

    # Função para expandir todos os estados na barra de status
    def _group_expand_states(self, states, domain, order):
        return [key for key, val in type(self).state.selection]

    # Ação para mudar status para Pátio
    def action_go_to_patio(self):
        self.ensure_one()
        self.write({'state': 'patio', 'data_entrada': fields.Datetime.now()})

    # Ação para mudar status para Operando
    def action_start_operation(self):
        self.ensure_one()
        self.write({'state': 'operando'})

    # Ação para mudar status para Finalizado
    def action_finish_operation(self):
        self.ensure_one()
        self.write({'state': 'finalizado', 'data_saida': fields.Datetime.now()})

    # Ação para mudar status para Cancelado
    def action_cancel(self):
        self.ensure_one()
        self.write({'state': 'cancelado'})

    # Ação para resetar para rascunho (se necessário, para correção)
    def action_set_to_marcado(self):
        self.ensure_one()
        self.write({'state': 'marcado'})