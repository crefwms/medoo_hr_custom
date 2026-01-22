# wizard/add_found_item_wizard.py
from odoo import models, fields, api

class AddFoundItemWizard(models.TransientModel):
    _name = 'add.found.item.wizard'
    _description = 'Assistente para Adicionar Item Encontrado na Contagem'

    # Campo para guardar o contexto de qual linha de contagem originou a ação
    count_line_id = fields.Many2one('inventory.count.line', string="Linha de Contagem Original")

    # Campos que o conferente irá preencher no pop-up
    product_id = fields.Many2one('product.product', string='Produto Encontrado', required=True)
    pallet_qty = fields.Integer(string='Paletes Contados')
    fraction_qty = fields.Integer(string='Fração Contada')
    
    def action_add_item(self):
        self.ensure_one()
        new_line = self.env['inventory.count.line'].create({
            'session_id': self.count_line_id.session_id.id,
            'location_id': self.count_line_id.location_id.id, # <-- USANDO O ID DO LOCAL
            'product_id': self.product_id.id,
            'expected_pallet_qty': 0,
            'expected_fraction_qty': 0,
        })
        
        # 1. Cria a nova linha de contagem para o produto encontrado
        new_line = self.env['inventory.count.line'].create({
            'session_id': self.count_line_id.session_id.id,
            'location_id': self.count_line_id.location_id.id,
            'product_id': self.product_id.id,
            'expected_pallet_qty': 0, # Não era esperado, então a quantidade é 0
            'expected_fraction_qty': 0,
        })
        
        # 2. Registra a contagem do conferente para esta nova linha
        self.env['inventory.count.checker.line'].create({
            'count_line_id': new_line.id,
            'checker_id': self.env.user.id, # Pega o usuário logado
            'pallet_qty': self.pallet_qty,
            'fraction_qty': self.fraction_qty,
        })

        return {'type': 'ir.actions.act_window_close'}