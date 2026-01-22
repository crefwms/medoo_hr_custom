# models/stock_location.py
from odoo import models, fields

class StockLocation(models.Model):
    _inherit = 'stock.location'

    x_base_pallet_capacity = fields.Integer(string="Capacidade (Posições Palete)")

    x_storage_type = fields.Selection([
        ('internal', 'Interno'),
        ('external', 'Externo')
    ], string="Tipo de Armazenagem", help="Classifica o endereço como área interna/coberta ou externa.")