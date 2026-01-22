# models/snapshot_line.py
from odoo import models, fields, api
from datetime import timedelta

class StockSnapshotLine(models.Model):
    _name = 'snapshot.line'
    _description = 'Linha de Posição de Estoque (Snapshot da Planilha)'
    _order = 'location_id, product_id'

    # Campos de Identificação
    product_id = fields.Many2one(
        'product.product', string='Produto', required=True
    )

    product_category_id = fields.Many2one(
        'product.category',
        string='Tipo do Produto',
        related='product_id.categ_id',
        store=True,
        readonly=True
    )

    x_pallet_type = fields.Selection(
        string="Tipo de Palete",
        related='product_id.x_pallet_type',
        store=True, # Essencial para poder usar no agrupamento
        readonly=True
    )

    product_image = fields.Image(
        string="Foto do Produto",
        related='product_id.image_1920',
        readonly=True
    )
    location_id = fields.Many2one('stock.location', string='Endereço/Rua')
    parent_location_id = fields.Many2one(
        'stock.location', 
        string='Galpão/Área',
        related='location_id.location_id',
        store=True
    )
    lot_name = fields.Char(string='Lote/Série')
    
    # --- Campos de Quantidade ---
    pallet_qty = fields.Integer(string='Qtd. Paletes')
    fraction_qty = fields.Integer(string='Qtd. Fração')
    total_quantity = fields.Integer(
        string='Total (Unidades)', compute='_compute_total_quantity', store=True
    )
    
    # --- Campos de Data ---
    production_date = fields.Date(string='Data de Produção')
    quality_analysis_deadline = fields.Date(
        string='Data Veto', compute='_compute_quality_analysis_deadline', store=True
    )
    hnk_shipping_date = fields.Date(string='Envio HNK')
    x_commercialization_deadline = fields.Date(string="Data Limite para Comercialização")

    # --- Campos de Status e Classificação ---
    quality_status = fields.Selection(
        [
            ('descarte', 'DESCARTE'),
            ('estoque', 'ESTOQUE'),
            ('restricao', 'RESTRIÇÃO'),
            ('bloqueado_cq', 'BLOQUEADO')
        ],
        string='Status de Qualidade'
    )
    reason = fields.Selection(
        [
            ('scrap', 'SCRAP'),
            ('veto', 'VETO'),
            ('cq', 'CQ'),
            ('filial', 'FILIAL')
        ],
        string='Motivo'
    )
    lock_status = fields.Selection(
        [
            ('livre', 'LIVRE'),
            ('bloqueado', 'BLOQUEADO')
        ],
        string='Status Bloqueio'
    )
    rnc_number = fields.Char(string='Nº RNC')
    notes = fields.Text(string='Observações')
    import_date = fields.Datetime(string='Data da Importação', default=fields.Datetime.now)
    
    # --- Campos Calculados para Lógica de Cores ---
    x_shelf_life_percentage = fields.Integer(
        string="Vida Útil Restante (%)",
        compute='_compute_shelf_life_percentage',
        store=True,
    )
    x_decoration_state = fields.Selection([
        ('empty', 'Vazio'),
        ('blocked', 'Bloqueado'),
        ('danger', 'Vencimento Crítico'),
        ('warning', 'Vencimento Próximo'),
        ('success', 'Validade Boa'),
        ('info', 'Validade Longa'),
        ('none', 'Normal')
    ], string="Estado para Decoração", compute='_compute_decoration_state', store=True)

    # --- Funções de Cálculo ---
    @api.depends('pallet_qty', 'fraction_qty', 'product_id.units_per_pallet')
    def _compute_total_quantity(self):
        for line in self:
            units_per_pallet = line.product_id.units_per_pallet or 1
            total = (line.pallet_qty * units_per_pallet) + line.fraction_qty
            line.total_quantity = total

    @api.depends('production_date', 'product_id.veto_days')
    def _compute_quality_analysis_deadline(self):
        for line in self:
            if line.production_date and line.product_id:
                veto_days = line.product_id.veto_days
                line.quality_analysis_deadline = line.production_date + timedelta(days=veto_days)
            else:
                line.quality_analysis_deadline = False
                
    @api.depends('x_commercialization_deadline', 'product_id.x_shelf_life_days')
    def _compute_shelf_life_percentage(self):
        today = fields.Date.today()
        for line in self:
            if not line.x_commercialization_deadline or not line.product_id.x_shelf_life_days or line.product_id.x_shelf_life_days <= 0:
                line.x_shelf_life_percentage = 0
                continue
            
            remaining_days = (line.x_commercialization_deadline - today).days
            if remaining_days < 0:
                line.x_shelf_life_percentage = 0
                continue
            
            # MUDANÇA AQUI: Calculamos o valor de 0 a 100 e o guardamos como inteiro
            percentage = (remaining_days / line.product_id.x_shelf_life_days) * 100.0
            line.x_shelf_life_percentage = int(min(percentage, 100.0))

    @api.depends('product_id.default_code', 'lock_status', 'x_shelf_life_percentage')
    def _compute_decoration_state(self):
        for line in self:
            if line.product_id and line.product_id.default_code == 'vazio':
                line.x_decoration_state = 'empty'
            elif line.lock_status == 'bloqueado':
                line.x_decoration_state = 'blocked'
            elif line.x_shelf_life_percentage < 0.25:
                line.x_decoration_state = 'danger'
            elif line.x_shelf_life_percentage < 0.50:
                line.x_decoration_state = 'warning'
            elif line.x_shelf_life_percentage <= 0.75:
                line.x_decoration_state = 'success'
            else:
                line.x_decoration_state = 'info'

    # --- Função Onchange ---
    @api.onchange('production_date', 'product_id')
    def _onchange_production_date_set_deadline(self):
        if self.production_date and self.product_id and self.product_id.x_shelf_life_days > 0:
            shelf_life = self.product_id.x_shelf_life_days
            self.x_commercialization_deadline = self.production_date + timedelta(days=shelf_life)
        else:
            self.x_commercialization_deadline = False