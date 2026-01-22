# -*- coding: utf-8 -*-
from odoo import models, fields, api
from odoo.exceptions import UserError
from datetime import date, timedelta

class ResPartner(models.Model):
    _inherit = 'res.partner'
    x_channel_type = fields.Selection([('cda', 'CDA'),('revenda', 'Revenda'),('transferencia', 'Transferência'),('as_atacado', 'AS Atacado'),('as_varejo', 'AS Varejo'),('multimarcas', 'Multimarcas'),('outros', 'Outros'),('auto', 'Auto Serviço'),('distribuicao', 'Distribuidor'),('fabrica', 'Fábrica'),], string="Canal do Cliente")
    x_policy_type = fields.Selection([('percentage', 'Percentual de Vida Consumida'),('fixed_days', 'Dias Restantes Mínimos (Fixos)'),], string="Tipo de Política Shelf Life", default='percentage')
    x_shelf_life_percent = fields.Float(string='% Máximo de Vida Consumida')
    x_fixed_days_value = fields.Integer(string="Dias Restantes Mínimos")
    def name_get(self):
        result = []
        for partner in self:
            name = partner.name
            if partner.ref:
                name = f"[{partner.ref}] {name}"
            result.append((partner.id, name))
        return result

class ProductCategory(models.Model):
    _inherit = 'product.category'
    x_shelf_life_total_days = fields.Integer(string='Vida Útil Total (Dias)')

class ShelfLifeFlow(models.Model):
    _name = 'shelf.life.flow'
    _description = 'Controle de Flow de Shelf Life'
    _order = 'create_date desc'
    name = fields.Char(string="Chamado", readonly=True, required=True, copy=False, default='Novo')
    partner_id = fields.Many2one('res.partner', string='Cliente', required=True)
    product_id = fields.Many2one('product.product', string='Produto', required=True)
    snapshot_line_id = fields.Many2one('snapshot.line', string="Linha de Estoque")
    dt_number = fields.Char(string="Número da DT")
    offered_date = fields.Date(string="Data Oferecida (Produção do Lote)", readonly=True)
    required_date = fields.Date(string="Data Necessária (Limite Aceitável)", compute='_compute_required_date', store=True)
    status = fields.Selection([('draft', 'Rascunho'),('sent', 'Pendente HNK'),('approved', 'Aprovado'),('rejected', 'Rejeitado'),], string='Status', default='draft', required=True)
    notes = fields.Text(string="Observações")
    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if vals.get('name', 'Novo') == 'Novo':
                vals['name'] = self.env['ir.sequence'].next_by_code('shelf.life.flow') or 'Novo'
        return super().create(vals_list)
    @api.depends('partner_id', 'product_id')
    def _compute_required_date(self):
        today = fields.Date.today()
        for flow in self:
            if not flow.partner_id or not flow.product_id:
                flow.required_date = False
                continue
            # Lógica centralizada para cálculo
            max_age_days = self.env['shelf.life.query.wizard']._get_max_age_days_for_line(flow.product_id, flow.partner_id)
            if max_age_days is not None:
                flow.required_date = today - timedelta(days=int(max_age_days))
            else:
                flow.required_date = False

class ShelfLifeQueryWizard(models.TransientModel):
    _name = 'shelf.life.query.wizard'
    _description = 'Assistente de Consulta de Shelf Life'

    partner_id = fields.Many2one('res.partner', string='Cliente', required=True)
    product_id = fields.Many2one('product.product', string='Produto (Opcional)')
    dt_number = fields.Char(string="Número da DT")
    partner_ref = fields.Char(related='partner_id.ref', string="Matrícula SAP", readonly=True)
    
    # Campos computados para garantir que existem antes de serem acessados
    partner_policy_type = fields.Selection(
        [('percentage', 'Percentual de Vida Consumida'), ('fixed_days', 'Dias Restantes Mínimos (Fixos)')],
        string="Tipo de Política Shelf Life", compute='_compute_partner_policy', store=True
    )
    partner_shelf_life_percent = fields.Float(
        string="Política (% Máximo Consumida)", compute='_compute_partner_policy', store=True
    )
    partner_fixed_days_value = fields.Integer(
        string="Política (Dias Restantes Mínimos)", compute='_compute_partner_policy', store=True
    )

    # --- CAMPO ESQUECIDO NA ÚLTIMA CORREÇÃO - REINSERIDO AQUI ---
    result_line_ids = fields.One2many('shelf.life.query.wizard.line', 'wizard_id', string='Posições Encontradas')
    # -----------------------------------------------------------

    @api.depends('partner_id.x_policy_type', 'partner_id.x_shelf_life_percent', 'partner_id.x_fixed_days_value')
    def _compute_partner_policy(self):
        for rec in self:
            if rec.partner_id:
                rec.partner_policy_type = rec.partner_id.x_policy_type
                rec.partner_shelf_life_percent = rec.partner_id.x_shelf_life_percent
                rec.partner_fixed_days_value = rec.partner_id.x_fixed_days_value
            else:
                rec.partner_policy_type = 'percentage' # Default
                rec.partner_shelf_life_percent = 0.0
                rec.partner_fixed_days_value = 0

    @api.model
    def _get_max_age_days_for_line(self, product, partner):
        total_life = product.product_tmpl_id.x_shelf_life_days
        channel = partner.x_channel_type
        if not total_life > 0:
            return None
        # REGRA 1: Heineken
        if channel in ('cda', 'revenda') and total_life == 60:
            return total_life - 30.0 # 30 dias restantes = 30 dias de idade máxima
        if channel == 'cda' and total_life > 60:
            return total_life - 60.0 # 60 dias restantes = idade máxima variável
        
        # REGRA 2: Dias Fixos
        if partner.x_policy_type == 'fixed_days' and partner.x_fixed_days_value > 0:
            return total_life - partner.x_fixed_days_value # Ex: 270 - 60 = 210 dias de idade máxima

        # REGRA 3: Percentual
        if partner.x_policy_type == 'percentage':
            policy_fraction = partner.x_shelf_life_percent / 100.0
            return total_life * policy_fraction
        return None

    def action_search_shelf_life(self):
        # ... (a lógica desta função não precisa mudar, pois agora chama _get_max_age_days_for_line)
        self.ensure_one()
        self.result_line_ids.unlink()
        domain = [('total_quantity', '>', 0)]
        if self.product_id:
            domain.append(('product_id', '=', self.product_id.id))
        all_lines = self.env['snapshot.line'].search(domain)
        today = date.today()
        lines_to_create = []
        for line in all_lines:
            max_age_days = self._get_max_age_days_for_line(line.product_id, self.partner_id)
            status = 'reprovado'
            shelf_life_percentage = 0
            if line.production_date:
                total_shelf_life = line.product_id.product_tmpl_id.x_shelf_life_days
                if total_shelf_life > 0:
                    lot_age_days = (today - line.production_date).daysFAta
                    remaining_days = total_shelf_life - lot_age_days
                    if remaining_days > 0:
                        shelf_life_percentage = (remaining_days / total_shelf_life) * 100
                    if max_age_days is not None and lot_age_days <= max_age_days:
                        status = 'aprovado'
            existing_flow = self.env['shelf.life.flow'].search([('snapshot_line_id', '=', line.id),('status', 'in', ['draft', 'sent', 'approved'])], limit=1)
            lines_to_create.append({'snapshot_line_id': line.id,'status': status,'wizard_id': self.id,'flow_id': existing_flow.id,'shelf_life_percentage': shelf_life_percentage,})
        self.env['shelf.life.query.wizard.line'].create(lines_to_create)
        return {'type': 'ir.actions.act_window','name': 'Resultado da Consulta de Shelf Life','res_model': self._name,'res_id': self.id,'view_mode': 'form','target': 'new',}

class ShelfLifeQueryWizardLine(models.TransientModel):
    # ... (esta classe não muda)
    _name = 'shelf.life.query.wizard.line'
    _description = 'Linha de Resultado do Assistente de Shelf Life'
    wizard_id = fields.Many2one('shelf.life.query.wizard')
    snapshot_line_id = fields.Many2one('snapshot.line', readonly=True)
    location_id = fields.Many2one('stock.location', string='Endereço', compute='_compute_line_data')
    product_id = fields.Many2one('product.product', string='Produto', compute='_compute_line_data')
    total_quantity = fields.Float(string='Total (Unidades)', compute='_compute_line_data')
    production_date = fields.Date(string='Data de Produção', compute='_compute_line_data')
    status = fields.Selection([('aprovado', 'Aprovado'),('reprovado', 'Reprovado')], string='Status')
    flow_id = fields.Many2one('shelf.life.flow', string="Flow")
    flow_status = fields.Selection(related='flow_id.status', string="Status do Flow")
    shelf_life_percentage = fields.Float(string='Vida Útil Restante (%)')
    @api.depends('snapshot_line_id')
    def _compute_line_data(self):
        for line in self:
            if line.snapshot_line_id:
                line.location_id = line.snapshot_line_id.location_id
                line.product_id = line.snapshot_line_id.product_id
                line.total_quantity = line.snapshot_line_id.total_quantity
                line.production_date = line.snapshot_line_id.production_date
            else:
                line.location_id = False
                line.product_id = False
                line.total_quantity = 0.0
                line.production_date = False
    def action_print_line_report(self):
        return self.env.ref('shelf_life_checker.action_report_shelf_life_line').report_action(self)
    def action_open_flow(self):
        self.ensure_one()
        flow = self.env['shelf.life.flow'].create({'partner_id': self.wizard_id.partner_id.id,'product_id': self.product_id.id,'snapshot_line_id': self.snapshot_line_id.id,'offered_date': self.production_date,})
        return {'type': 'ir.actions.act_window','name': 'Abrir Flow','res_model': 'shelf.life.flow','res_id': flow.id,'view_mode': 'form','target': 'new',}