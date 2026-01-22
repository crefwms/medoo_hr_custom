# models/inventory_count_checker_line.py
from odoo import models, fields

class InventoryCountCheckerLine(models.Model):
    _name = 'inventory.count.checker.line'
    _description = 'Linha de Contagem por Conferente'

    count_line_id = fields.Many2one(
        'inventory.count.line', 
        string='Linha de Inventário', 
        ondelete='cascade', 
        required=True
    )
    
    checker_id = fields.Many2one(
        'res.users', 
        string='Conferente', 
        default=lambda self: self.env.user,
        required=True
    )

    lot_id = fields.Many2one(
        'stock.lot', 
        string="Lote/Nº de Série"
    )
    
    pallet_qty = fields.Integer(string='Paletes')
    fraction_qty = fields.Integer(string='Fração')