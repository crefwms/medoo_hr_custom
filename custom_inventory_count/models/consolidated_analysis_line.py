# models/consolidated_analysis_line.py
from odoo import models, fields, api

class ConsolidatedAnalysisLine(models.Model):
    _name = 'consolidated.analysis.line'
    _description = 'Linha de Análise Consolidada por Produto'
    _rec_name = 'product_id'

    product_id = fields.Many2one('product.product', string='Produto', readonly=True)
    batch_id = fields.Many2one('inventory.batch', string='Lote de Inventário', readonly=True)
    
    total_expected_qty = fields.Integer(string='Total Esperado (Unidades)', readonly=True)
    total_counted_qty = fields.Integer(string='Total Contado (Unidades)', readonly=True)
    difference_qty = fields.Integer(string='Diferença (Contado vs. Esperado)', readonly=True)

    qty_sap = fields.Integer(string='Qtd. Cliente (SAP)')
    
    difference_vs_sap = fields.Integer(
        string='Diferença Final (vs. SAP)',
        compute='_compute_difference_vs_sap',
        store=True,
        readonly=True
    )

    @api.depends('total_counted_qty', 'qty_sap')
    def _compute_difference_vs_sap(self):
        for line in self:
            line.difference_vs_sap = line.total_counted_qty - line.qty_sap
    
    def action_open_sap_reconciliation_wizard(self):
        batch_id = self[0].batch_id.id if self else False
        return {
            'type': 'ir.actions.act_window',
            'name': 'Importar Relatório SAP',
            'res_model': 'import.sap.reconciliation.wizard',
            'view_mode': 'form',
            'target': 'new',
            'context': {'default_batch_id': batch_id}
        }