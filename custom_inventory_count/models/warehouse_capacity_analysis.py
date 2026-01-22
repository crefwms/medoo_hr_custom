# models/warehouse_capacity_analysis.py
from odoo import models, fields, api

class WarehouseCapacityAnalysis(models.Model):
    _name = 'warehouse.capacity.analysis'
    _description = 'Análise de Capacidade e Ocupação do Armazém'
    _auto = False
    _rec_name = 'location_id'

    # Mantendo todos os seus campos, pois todos são importantes
    location_id = fields.Many2one('stock.location', string='Endereço', readonly=True)
    parent_location_id = fields.Many2one('stock.location', string='Galpão / Área', readonly=True)
    base_capacity = fields.Integer(string='Capacidade Física', related='location_id.x_base_pallet_capacity', readonly=True)
    pallets_occupied = fields.Integer(string='Paletes Ocupados', readonly=True)
    standard_capacity = fields.Integer(string='Capacidade Padrão (Contratual)', readonly=True)
    standard_occupancy_rate = fields.Float(string='Ocupação Padrão (%)', readonly=True, group_operator="avg")
    avg_stacking_height = fields.Float(string='Empilhamento Médio (Real)', readonly=True, group_operator="avg", digits=(12, 2))
    effective_capacity = fields.Integer(string='Capacidade Efetiva (Real)', readonly=True)
    effective_occupancy_rate = fields.Integer(string='Ocupação Efetiva (%)', readonly=True, group_operator="avg")
    oldest_production_date = fields.Date(string='Lote Mais Antigo', readonly=True)
    newest_production_date = fields.Date(string='Lote Mais Novo', readonly=True)
    distinct_production_count = fields.Integer(string='Nº de Lotes/Datas', readonly=True)
    pallet_types = fields.Char(string="Tipo de Plt", readonly=True)

    def init(self):
        # Verificar se a tabela dependente existe
        self._cr.execute("""
            SELECT EXISTS (
                SELECT FROM information_schema.tables 
                WHERE table_schema = 'public' 
                AND table_name = 'custom_inventory_count_snapshot_line'
            );
        """)
        
        if not self._cr.fetchone()[0]:
            # Tabela ainda não existe, não criar a view ainda
            return
    
        warehouse = self.env['stock.warehouse'].search([], limit=1)
        standard_stacking_factor = warehouse.x_standard_stacking_factor if warehouse else 2.39

        self._cr.execute("DROP VIEW IF EXISTS %s" % self._table)

        # CONSULTA SQL FINAL E COMPLETA
        query = """
            CREATE OR REPLACE VIEW %s AS (
                WITH occupancy_data AS (
                    SELECT
                        sl.location_id,
                        SUM(sl.pallet_qty) as pallets_occupied,
                        -- Agrega os tipos de palete em um texto (ex: 'pbr1, pbr2')
                            STRING_AGG(DISTINCT pt.x_pallet_type, ', ') as pallet_types,
                            MIN(sl.production_date) as oldest_production_date,
                            MAX(sl.production_date) as newest_production_date,
                            COUNT(DISTINCT sl.production_date) as distinct_production_count,
                            CASE WHEN SUM(sl.pallet_qty) > 0 THEN
                                SUM(sl.pallet_qty * COALESCE(pt.x_stacking_height, 1))::decimal / SUM(sl.pallet_qty)
                            ELSE 1.0 END as avg_stacking_height
                        FROM
                            custom_inventory_count_snapshot_line sl
                        JOIN product_product pp ON (sl.product_id = pp.id)
                        JOIN product_template pt ON (pp.product_tmpl_id = pt.id)
                        GROUP BY
                            sl.location_id
                    )
                    SELECT
                        loc.id as id,
                        loc.id as location_id,
                        loc.location_id as parent_location_id,
                        COALESCE(occ.pallets_occupied, 0) as pallets_occupied,
                        occ.pallet_types,
                        (loc.x_base_pallet_capacity * %s) as standard_capacity,
                        CASE
                            WHEN (loc.x_base_pallet_capacity * %s) > 0
                        THEN (COALESCE(occ.pallets_occupied, 0.0) / (loc.x_base_pallet_capacity * %s)) * 100.0
                        ELSE 0.0
                    END as standard_occupancy_rate,
                    COALESCE(occ.avg_stacking_height, 1.0) as avg_stacking_height,
                    (loc.x_base_pallet_capacity * COALESCE(occ.avg_stacking_height, 1.0)) as effective_capacity,
                    CASE
                        WHEN (loc.x_base_pallet_capacity * COALESCE(occ.avg_stacking_height, 1.0)) > 0
                        THEN (COALESCE(occ.pallets_occupied, 0.0) / (loc.x_base_pallet_capacity * COALESCE(occ.avg_stacking_height, 1.0))) * 100.0
                        ELSE 0.0
                    END as effective_occupancy_rate,
                    occ.oldest_production_date,
                    occ.newest_production_date,
                    COALESCE(occ.distinct_production_count, 0) as distinct_production_count
                FROM
                    stock_location loc
                    LEFT JOIN occupancy_data occ ON loc.id = occ.location_id
                    WHERE
                        loc.usage = 'internal' AND loc.active = true
            )
        """
        self._cr.execute(query % (self._table, standard_stacking_factor, standard_stacking_factor, standard_stacking_factor))