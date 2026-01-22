# -*- coding: utf-8 -*-

from odoo import models, fields, api
from odoo.exceptions import UserError

# NOVO MODELO PARA OS TIPOS DE HARDWARE
class AtivoHardwareTipo(models.Model):
    _name = 'ativo.hardware.tipo'
    _description = 'Tipo de Ativo de Hardware'
    #_inherit = ['mail.thread','mail.activity.mixin']
    
    name = fields.Char('Nome do Tipo', required=True)
    description = fields.Text('Descrição')
    

# NOVO MODELO PARA OS TIPOS DE LICENÇA
class AtivoLicencaTipo(models.Model):
    _name = 'ativo.licenca.tipo'
    _description = 'Tipo de Licença de Software'

    name = fields.Char('Nome do Tipo', required=True)

class AtivoHardware(models.Model):
    _name = 'ativo.hardware'
    _description = 'Ativo de Hardware de TI'
    _inherit = ['mail.thread', 'mail.activity.mixin']

    # CAMPO NOVO APONTANDO PARA O MODELO DE TIPO
    tipo_id = fields.Many2one('ativo.hardware.tipo', string='Tipo de Ativo', tracking=True)
    tipo_id_name = fields.Char(string='Nome do Tipo de Ativo', related='tipo_id.name', store=False)
    show_mobile_fields = fields.Boolean(string="Mostrar Campos Móveis", compute='_compute_show_mobile_fields', store=True)
    name = fields.Char('Nome do Ativo', required=True, tracking=True)
    modelo_ativo = fields.Text('Marca/Modelo', tracking=True)
    foto_ativo_1920 = fields.Image("Foto", max_width=1920, max_height=1920)
    foto_ativo_128 = fields.Image("Foto Miniatura", related="foto_ativo_1920", max_width=128, max_height=128, store=True)
    numero_serie = fields.Char('Número de Série', tracking=True)
    mac_number = fields.Char('Endereço Mac', tracking=True)
    imei_number = fields.Char('Número do IMEI', tracking=True)
    usuario_id = fields.Many2one('res.partner', string='Usuário Responsável', tracking=True)
    department_id = fields.Many2one('hr.department', string='Departamento', tracking=True)
    responsavel_entrega_id = fields.Many2one('hr.employee', string='Responsável pela Entrega', tracking=True)
    data_compra = fields.Date('Data da Compra')
    sistema_operacional = fields.Char('Sistema Operacional', tracking=True)
    licenca_so = fields.Char('Chave do SO')
    licencas_ids = fields.Many2many(
        'ativo.licenca', 
        'ativo_hardware_licenca_rel', 
        'hardware_id', 
        'licenca_id', 
        string='Licenças de Software Instaladas'
    )
    notes = fields.Text('Notas Internas')

    company_id = fields.Many2one(
        'res.company', 
        string='Empresa', 
        required=True, 
        readonly=True, 
        default=lambda self: self.env.company
    )
    state = fields.Selection([
        ('em_estoque', 'Em Estoque'),
        ('em_uso', 'Em Uso'),
        ('em_reparo', 'Em Reparo'),
        ('aposentado', 'Aposentado'),
    ], string='Status', default='em_estoque', tracking=True)

    # FUNÇÕES MELHORADAS PARA OS BOTÕES DE WORKFLOW
    def set_em_uso(self):
        """Coloca o ativo em uso"""
        for record in self:
            if record.state != 'em_estoque':
                raise UserError('Só é possível colocar em uso ativos que estão em estoque!')
            record.write({'state': 'em_uso'})
            # Log da atividade
            record.message_post(body=f"Ativo colocado em uso.")

    def set_em_reparo(self):
        """Envia o ativo para reparo"""
        for record in self:
            if record.state != 'em_uso':
                raise UserError('Só é possível enviar para reparo ativos que estão em uso!')
            record.write({'state': 'em_reparo'})
            record.message_post(body=f"Ativo enviado para reparo.")

    def set_em_estoque(self):
        """Retorna o ativo para estoque"""
        for record in self:
            if record.state not in ['em_reparo', 'aposentado']:
                raise UserError('Só é possível devolver ao estoque ativos que estão em reparo!')
            record.write({'state': 'em_estoque'})
            record.message_post(body=f"Ativo devolvido ao estoque.")

    def set_aposentado(self):
        """Aposenta o ativo"""
        for record in self:
            if record.state == 'aposentado':
                raise UserError('Este ativo já está aposentado!')
            record.write({'state': 'aposentado'})
            record.message_post(body=f"Ativo aposentado.")

    @api.depends('tipo_id')
    def _compute_show_mobile_fields(self):
        """
        Calcula se os campos de IMEI/MAC devem ser mostrados.
        Esta função é chamada automaticamente sempre que 'tipo_id' é alterado.
        """
        # Lista dos nomes dos tipos que ativam a visibilidade
        # Certifique-se que estes nomes correspondem EXATAMENTE aos que você cadastrou
        tipos_com_imei_mac = ['Celular', 'Tablet', 'Coletor de Dados', 'Notebook', 'PC']
        for record in self:
            if record.tipo_id and record.tipo_id.name in tipos_com_imei_mac:
                record.show_mobile_fields = True
            else:
                record.show_mobile_fields = False


    @api.constrains('state', 'usuario_id')
    def _check_user_required_for_em_uso(self):
        """Validação: usuário obrigatório quando em uso"""
        for record in self:
            if record.state == 'em_uso' and not record.usuario_id:
                raise UserError('É obrigatório informar o usuário responsável quando o ativo está em uso!')

    @api.model_create_multi
    def create(self, vals_list):
        """Override do create para logging, agora em modo batch."""
        # 1. Primeiro, criamos os registros chamando o método original com a lista.
        #    Isso retorna uma lista de todos os registros recém-criados.
        records = super(AtivoHardware, self).create(vals_list)

        # 2. Depois, iteramos sobre os registros para postar a mensagem em cada um.
        for record in records:
            # Usar .get() é uma prática mais segura para dicionários.
            status_legivel = dict(record._fields['state'].selection).get(record.state, record.state)
            record.message_post(body=f"Ativo criado com status: {status_legivel}")
        
        # 3. Retornamos a lista de registros criados.
        return records

    def write(self, vals):
        """Override do write para logging de mudanças de status"""
        old_states = {record.id: record.state for record in self}
        result = super(AtivoHardware, self).write(vals)
        
        if 'state' in vals:
            for record in self:
                old_state = old_states.get(record.id)
                if old_state != record.state:
                    old_state_name = dict(record._fields['state'].selection)[old_state] if old_state else 'N/A'
                    new_state_name = dict(record._fields['state'].selection)[record.state]
                    record.message_post(
                        body=f"Status alterado de '{old_state_name}' para '{new_state_name}'"
                    )
        return result

class AtivoLicenca(models.Model):
    _name = 'ativo.licenca'
    _description = 'Licença de Software'
    _inherit = ['mail.thread', 'mail.activity.mixin']

    # CAMPO NOVO APONTANDO PARA O TIPO DE LICENÇA
    tipo_id = fields.Many2one('ativo.licenca.tipo', string='Tipo de Licença', tracking=True)

    # CAMPO NOVO FAZENDO A RELAÇÃO INVERSA PARA O HARDWARE
    hardware_ids = fields.Many2many(
        'ativo.hardware',
        'ativo_hardware_licenca_rel',
        'licenca_id',
        'hardware_id',
        string='Instalado Em'
    )

    name = fields.Char('Nome da Licença/Software', required=True, tracking=True)
    licenca_key = fields.Char('Chave da Licença', tracking=True)
    data_expiracao = fields.Date('Data de Expiração', tracking=True)
    total_ativacoes = fields.Integer('Total de Ativações Permitidas', default=1)
    
    # Campo computado para saber quantas ativações foram usadas
    ativacoes_usadas = fields.Integer('Ativações Usadas', compute='_compute_ativacoes_usadas', store=True)
    ativacoes_disponiveis = fields.Integer('Ativações Disponíveis', compute='_compute_ativacoes_usadas', store=True)

    @api.depends('hardware_ids', 'total_ativacoes')
    def _compute_ativacoes_usadas(self):
        for record in self:
            record.ativacoes_usadas = len(record.hardware_ids)
            record.ativacoes_disponiveis = record.total_ativacoes - record.ativacoes_usadas

    @api.constrains('hardware_ids', 'total_ativacoes')
    def _check_max_ativacoes(self):
        for record in self:
            if len(record.hardware_ids) > record.total_ativacoes:
                raise UserError(f'Esta licença permite apenas {record.total_ativacoes} ativações, mas está sendo usada em {len(record.hardware_ids)} equipamentos!')