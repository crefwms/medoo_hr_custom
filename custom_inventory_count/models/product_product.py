# models/product_product.py
from odoo import models, fields, api

class ProductProduct(models.Model):
    _inherit = 'product.template' # Usando o modelo correto como base

    units_per_pallet = fields.Integer(string='Unidades por Palete')
    veto_days = fields.Integer(string="Dias para Veto", store=True, default=37)
    sku = fields.Char(string='SKU', required=True, copy=False, index=True)
    x_stacking_height = fields.Integer(string="Empilhamento Máximo", default=1)
    x_shelf_life_days = fields.Integer(string="Prazo de Validade (dias)")

    x_pallet_type = fields.Selection(
        [
            ('pbr1', 'PBR1'),
            ('pbr2', 'PBR2')
        ],
        string="Tipo de Palete (da LdM)",
        compute='_compute_pallet_type',
        store=True,
        help="Calculado automaticamente com base no palete definido na Lista de Materiais."
    )

    x_pallet_factor = fields.Float(
        string="Fator Palete",
        compute='_compute_pallet_factor',
        store=True,
        digits=(12, 2)
    )

    @api.depends('x_pallet_type')
    def _compute_pallet_factor(self):
        for product_template in self:
            if product_template.x_pallet_type == 'pbr2':
                product_template.x_pallet_factor = 1.05 # Seu novo fator para PBR2
            else:
                # Padrão para PBR1 ou qualquer outro caso
                product_template.x_pallet_factor = 1.0

    @api.depends('bom_ids', 'bom_ids.bom_line_ids.product_id.default_code')
    def _compute_pallet_type(self):
        """
        Esta função busca a LdM ativa do produto, procura por um componente que seja
        um palete PBR1 ou PBR2 (baseado na referência interna) e define o tipo.
        """
        for product_template in self: # Renomeei a variável para clareza
            product_template.x_pallet_type = False
            bom = self.env['mrp.bom'].search([
                # CORREÇÃO AQUI: Usamos product_template.id diretamente
                ('product_tmpl_id', '=', product_template.id),
                ('active', '=', True)
            ], limit=1, order='sequence, id desc')

            if bom:
                for line in bom.bom_line_ids:
                    if line.product_id.default_code == '2482':
                        product_template.x_pallet_type = 'pbr1'
                        break
                    elif line.product_id.default_code == '163974':
                        product_template.x_pallet_type = 'pbr2'
                        break