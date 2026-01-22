# models/warehouse_occupancy_detail.py
from odoo import models, fields, api

class WarehouseOccupancyDetail(models.Model):
    _name = 'warehouse.occupancy.detail'
    _description = 'Detalhe da Ocupação do Armazém por Produto'
    _auto = False
    _rec_name = 'product_id'

    id = fields.Integer(string='ID', readonly=True)
    location_id = fields.Many2one('stock.location', string='Endereço', readonly=True)
    product_id = fields.Many2one('product.product', string='Produto', readonly=True)
    pallet_qty = fields.Integer(string='Qtd. Paletes', readonly=True)
    production_date = fields.Date(string='Data de Produção', readonly=True)
    commercialization_deadline = fields.Date(string='Data Limite Comercialização', readonly=True)
    shelf_life_percentage = fields.Float(string='Vida Útil Restante (%)', readonly=True)
    lock_status = fields.Selection(
        [('livre', 'LIVRE'), ('bloqueado', 'BLOQUEADO')],
        string='Status Bloqueio', readonly=True
    )

    def init(self):
        self._cr.execute("DROP VIEW IF EXISTS %s" % self._table)
        self._cr.execute("""
            CREATE OR REPLACE VIEW %s AS (
                SELECT
                    ROW_NUMBER() OVER () as id,
                    sl.product_id,
                    loc.id as location_id,
                    sl.pallet_qty,
                    sl.production_date,
                    sl.x_commercialization_deadline as commercialization_deadline,
                    sl.x_shelf_life_percentage as shelf_life_percentage,
                    sl.lock_status
                FROM
                    custom_inventory_count_snapshot_line sl
                    -- CORREÇÃO AQUI: Usando sl.location_id = loc.id em vez de sl.location_name = loc.name
                    JOIN
                        stock_location loc ON sl.location_id = loc.id
                WHERE
                    loc.usage = 'internal' AND loc.active = true AND
                    sl.product_id != (SELECT id FROM product_product WHERE default_code = 'vazio' LIMIT 1)
                )
            """ % self._table)