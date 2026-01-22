# models/global_kpi_dashboard.py
from odoo import models, fields

class GlobalKpiDashboard(models.TransientModel):
    _name = 'global.kpi.dashboard'
    _description = 'Dashboard de KPIs Globais do Armazém'

    # --- KPIs Internos ---
    standard_capacity_internal = fields.Float(string="Capacidade Contratual (Interno)", compute='_compute_all_kpis', digits=(12, 2))
    total_physical_pallets_internal = fields.Integer(string="Ocupação Real (Interno)", compute='_compute_all_kpis')
    variance_vs_standard_internal = fields.Float(string="Variação (Interno)", compute='_compute_all_kpis', digits=(12, 2))
    avg_stacking_internal = fields.Float(string="Empilhamento Médio (Interno)", compute='_compute_all_kpis', digits=(12, 2))

    # --- KPIs Externos ---
    standard_capacity_external = fields.Float(string="Capacidade Contratual (Externo)", compute='_compute_all_kpis', digits=(12, 2))
    total_physical_pallets_external = fields.Integer(string="Ocupação Real (Externo)", compute='_compute_all_kpis')
    variance_vs_standard_external = fields.Float(string="Variação (Externo)", compute='_compute_all_kpis', digits=(12, 2))
    avg_stacking_external = fields.Float(string="Empilhamento Médio (Externo)", compute='_compute_all_kpis', digits=(12, 2))

    # --- KPIs Totais ---
    standard_capacity_total = fields.Float(string="Capacidade Contratual (Total)", compute='_compute_all_kpis', digits=(12, 2))
    total_physical_pallets_total = fields.Integer(string="Ocupação Real (Total)", compute='_compute_all_kpis')
    variance_vs_standard_total = fields.Float(string="Variação (Total)", compute='_compute_all_kpis', digits=(12, 2))
    avg_stacking_total = fields.Float(string="Empilhamento Médio (Total)", compute='_compute_all_kpis', digits=(12, 2))

    def _compute_all_kpis(self):
        self.ensure_one()

        # 1. Busca a configuração do armazém
        warehouse = self.env['stock.warehouse'].search([], limit=1)
        factor = warehouse.x_standard_stacking_factor if warehouse else 2.39
        contract_internal = warehouse.x_contracted_footprint_internal if warehouse else 0
        contract_external = warehouse.x_contracted_footprint_external if warehouse else 0

        # 2. Calcula as Metas Contratuais
        meta_internal = contract_internal * factor
        meta_external = contract_external * factor
        meta_total = meta_internal + meta_external

        # 3. Separa os NOMES dos endereços por tipo
        locations = self.env['stock.location'].search([('usage', '=', 'internal')])
        internal_location_names = locations.filtered(lambda l: l.x_storage_type == 'internal').mapped('name')
        external_location_names = locations.filtered(lambda l: l.x_storage_type == 'external').mapped('name')

        # 4. Calcula a Ocupação Real e Empilhamento por tipo
        snapshot_model = self.env['snapshot.line']
        internal_lines = snapshot_model.search([('location_id.name', 'in', internal_location_names)])
        external_lines = snapshot_model.search([('location_id.name', 'in', external_location_names)])

        pallets_internal = sum(internal_lines.mapped('pallet_qty'))
        pallets_external = sum(external_lines.mapped('pallet_qty'))
        pallets_total = pallets_internal + pallets_external

        total_weighted_stack_internal = sum(line.pallet_qty * (line.product_id.x_stacking_height or 1) for line in internal_lines)
        total_weighted_stack_external = sum(line.pallet_qty * (line.product_id.x_stacking_height or 1) for line in external_lines)

        avg_stack_internal = (total_weighted_stack_internal / pallets_internal) if pallets_internal > 0 else 0.0
        avg_stack_external = (total_weighted_stack_external / pallets_external) if pallets_external > 0 else 0.0
        avg_stack_total = ((total_weighted_stack_internal + total_weighted_stack_external) / pallets_total) if pallets_total > 0 else 0.0

        # 5. Atribui todos os valores aos campos CORRETOS
        self.standard_capacity_internal = meta_internal
        self.total_physical_pallets_internal = pallets_internal
        self.variance_vs_standard_internal = pallets_internal - meta_internal
        self.avg_stacking_internal = avg_stack_internal

        self.standard_capacity_external = meta_external
        self.total_physical_pallets_external = pallets_external
        self.variance_vs_standard_external = pallets_external - meta_external
        self.avg_stacking_external = avg_stack_external

        self.standard_capacity_total = meta_total
        self.total_physical_pallets_total = pallets_total
        self.variance_vs_standard_total = pallets_total - meta_total
        self.avg_stacking_total = avg_stack_total