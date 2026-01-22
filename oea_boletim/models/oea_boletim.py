# -*- coding: utf-8 -*-
from odoo import models, fields, api, _
from odoo.exceptions import UserError

class OeaBoletim(models.Model):
    _name = 'oea.boletim'
    _description = 'Boletim de Ocorrência OEA'
    _inherit = ['mail.thread', 'mail.activity.mixin'] # Para chatter e atividades
    _order = 'data_abertura desc, name desc'

    name = fields.Char(
        string='Número do Boletim',
        required=True,
        copy=False,
        readonly=True,
        index=True,
        default=lambda self: _('Novo')
    )
    data_abertura = fields.Datetime(
        string='Data de Abertura',
        required=True,
        default=fields.Datetime.now,
        tracking=True
    )
    tipo_ocorrencia = fields.Selection([
        ('avaria', 'Avaria'),
        ('avaria_interna', 'Avaria Interna'),
        ('sinistro', 'Sinistro'),
        ('acidente', 'Acidente'),
        ('oea_requisito', 'Não Conformidade OEA'),
        ('outro', 'Outro')
    ], string='Tipo de Ocorrência', required=True, tracking=True)
    numero_nf = fields.Char(string='Número da NF', tracking=True)
    numero_dt_rg = fields.Char(string='Número DT/RG', tracking=True)
    tipo_veiculo = fields.Selection([
        ('carreta', 'Carreta'),
        ('rodotrem', 'Rodotrem'),
        ('truck', 'Truck'),
        ('vuck', 'VUC (Veículo Urbano de Carga)'),
        ('outro', 'Outro')
    ], string='Tipo de Veículo', tracking=True)
    placa_cavalo = fields.Char(string='Placa Cavalo', tracking=True)
    placa_carreta = fields.Char(string='Placa Carreta', tracking=True)
    motorista_nome_texto_legado = fields.Char(
        string='Nome do Motorista (texto antigo)',
        tracking=True,
    )
    motorista_id = fields.Many2one(
       'res.partner',
        string='Motorista',
        tracking=True,
        domain="[('is_company', '=', False), ('category_id', 'ilike', 'Motorista')]" # Se quiser filtrar apenas motoristas
    )
    transportadora_id = fields.Many2one(
        'res.partner',
        string='Transportadora',
        tracking=True,
        domain="[('is_company', '=', True), ('category_id', 'ilike', 'Transportadora')]" # Filtra apenas empresas
    )
    operador_interno_id = fields.Many2one(
        'hr.employee',
        string='Operador Interno', # Ou 'Colaborador Responsável', etc.
        tracking=True,
        domain="[('company_id', '=', company_id)]" # Filtra pela empresa do boletim
    )

    produto_id = fields.Many2one(
        'product.product',
        string='Produto Avariado Principal',
        tracking=True
        # domain="[('type', '=', 'product')]" # Se quiser filtrar apenas estocáveis
    )
    quantidade_paletes_avariados = fields.Integer(
        string='Quantidade de Paletes Avariados',
        tracking=True
    )
    descricao_avaria = fields.Text(string='Descrição da Ocorrência/Avaria', required=True, tracking=True)
    avaria_transporte = fields.Boolean(string='Avaria ocorreu no transporte?', tracking=True)

    foto_avaria1 = fields.Image(string='Foto da Avaria 1', max_width=1024, max_height=1024)
    foto_avaria2 = fields.Image(string='Foto da Avaria 2', max_width=1024, max_height=1024)
    foto_avaria3 = fields.Image(string='Foto da Avaria 3', max_width=1024, max_height=1024)

    conferente_id = fields.Many2one(
        'hr.employee',
        string='Conferente',
        tracking=True,
        domain="[]" # Adicionar um domain se quiser filtrar por departamento, etc.
    )
    responsavel_turno_id = fields.Many2one(
        'hr.employee',
        string='Responsável pelo Turno',
        tracking=True,
        domain="[]" # Adicionar um domain
    )
    boletim_assinado = fields.Binary(string='Boletim Assinado (Arquivo)', attachment=True, store=True)
    boletim_assinado_filename = fields.Char(string="Boletim Assinado") 


    registrado_por_id = fields.Many2one(
        'res.users',
        string='Registrado por',
        default=lambda self: self.env.user,
        readonly=True,
        tracking=True
    )
    company_id = fields.Many2one(
        'res.company',
        string='Empresa',
        default=lambda self: self.env.company,
        readonly=True
    )
    state = fields.Selection([
        ('draft', 'Rascunho'),
        ('confirmed', 'Confirmado'),
        ('rework', 'Em Retrabalho'), # Adicionado para clareza
        ('done', 'Finalizado'),
        ('cancel', 'Cancelado') # Opcional
    ], string='Estado', default='draft', tracking=True, copy=False)

    # Relacionamento com Retrabalho
    retrabalho_ids = fields.One2many(
        'oea.boletim.retrabalho',
        'boletim_id',
        string='Retrabalhos'
    )
    houve_retrabalho_geral = fields.Boolean(string="Houve Retrabalho?", compute="_compute_houve_retrabalho_geral", store=True)

    @api.depends('retrabalho_ids', 'retrabalho_ids.houve_retrabalho')
    def _compute_houve_retrabalho_geral(self):
        for rec in self:
            rec.houve_retrabalho_geral = any(r.houve_retrabalho for r in rec.retrabalho_ids)


    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if vals.get('name', _('Novo')) == _('Novo'):
                vals['name'] = self.env['ir.sequence'].next_by_code('oea.boletim.sequence') or _('Novo')
        return super(OeaBoletim, self).create(vals_list)

    def action_confirm(self):
        self.write({'state': 'confirmed'})

    def action_start_rework(self):
        # Poderia criar um registro de retrabalho automaticamente aqui se desejado
        # ou apenas mudar o estado para indicar que o retrabalho pode começar.
        # Vamos assumir que o retrabalho é adicionado manualmente.
        if not self.retrabalho_ids:
             raise UserError(_("Adicione pelo menos um item de retrabalho antes de iniciar esta etapa."))
        self.write({'state': 'rework'})

    def action_done(self):
        # Validações antes de finalizar, se necessário
        # Ex: if not self.boletim_assinado:
        # raise UserError(_("É necessário anexar o boletim assinado para finalizar."))
        self.write({'state': 'done'})

    def action_cancel(self):
        self.write({'state': 'cancel'})

    def action_draft(self):
        self.write({'state': 'draft'})

    # Se quiser que "Houve Retrabalho" no boletim principal seja um campo computado
    # baseado nos itens de retrabalho:
    # _compute_houve_retrabalho_principal - já implementado como _compute_houve_retrabalho_geral