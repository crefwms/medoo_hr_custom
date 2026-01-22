# models/inventory_batch.py
from odoo import models, fields, api
from odoo.exceptions import UserError
import logging
import io
import base64
import xlsxwriter

_logger = logging.getLogger(__name__)

class InventoryBatch(models.Model):
    _name = 'inventory.batch'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _description = 'Lote de Inventário (Agrupador de Sessões)'

    name = fields.Char(string='Nome do Lote', required=True, copy=False)
    date = fields.Date(string='Data do Lote', default=fields.Date.context_today)
    date_start = fields.Datetime(string="Início do Lote", readonly=True)
    date_end = fields.Datetime(string="Fim do Lote", readonly=True)
    session_ids = fields.One2many('inventory.count.session', 'batch_id', string='Sessões de Contagem')
    analysis_line_ids = fields.One2many('consolidated.analysis.line', 'batch_id', string="Linhas da Análise")
    state = fields.Selection([
        ('draft', 'Rascunho'),
        ('in_progress', 'Em Progresso'),
        ('done', 'Concluído'),
    ], string='Status', default='draft', tracking=True)
    total_location_count = fields.Integer(string="Total de Endereços", compute='_compute_batch_totals')
    total_counted_qty = fields.Integer(string="Total de Itens Contados", compute='_compute_batch_totals')

    @api.depends('session_ids.count_line_ids.total_counted_units')
    def _compute_batch_totals(self):
        for batch in self:
            all_lines = batch.session_ids.mapped('count_line_ids')
            batch.total_location_count = len(all_lines.mapped('location_id'))
            batch.total_counted_qty = sum(all_lines.mapped('total_counted_units'))

    def action_start(self):
        self.write({'state': 'in_progress', 'date_start': fields.Datetime.now()})

    def action_done(self):
        self.write({'state': 'done', 'date_end': fields.Datetime.now()})

    def action_reset_to_draft(self):
        self.write({'state': 'draft', 'date_start': False, 'date_end': False})

    def action_process_and_apply(self):
        self.ensure_one()
        _logger.info(f"--- INICIANDO PROCESSAMENTO COMPLETO PARA O LOTE: {self.name} ---")
        self._action_consolidate_boms()
        self._action_apply_inventory()
        _logger.info("--- PROCESSAMENTO COMPLETO FINALIZADO ---")
        wizard = self.env['consolidated.analysis.wizard'].create({'batch_id': self.id})
        return wizard.action_generate_analysis()

    def _action_consolidate_boms(self):
        _logger.info(f"Sub-processo: Consolidando LdM para o lote: {self.name}")
        rpm_location = self.env.ref('custom_inventory_count.location_rpm_consolidado')
        self.env['inventory.count.line'].search([('session_id.batch_id', '=', self.id), ('location_id', '=', rpm_location.id)]).unlink()
        count_lines = self.env['inventory.count.line'].search([('session_id.batch_id', '=', self.id)])
        rpm_updates = {}
        for line in count_lines.filtered(lambda l: l.has_bom and l.total_counted_units > 0):
            bom = self.env['mrp.bom'].search([('product_tmpl_id', '=', line.product_id.product_tmpl_id.id), ('active', '=', True)], limit=1)
            if not bom or bom.product_qty == 0: continue
            factor = line.total_counted_units / bom.product_qty
            for bom_line in bom.bom_line_ids:
                component_product = bom_line.product_id
                if not component_product: continue
                qty_per_bom = bom_line.product_qty
                component_qty = qty_per_bom * factor
                if component_product in rpm_updates:
                    rpm_updates[component_product] += component_qty
                else:
                    rpm_updates[component_product] = component_qty
        for component, total_qty in rpm_updates.items():
            if component and total_qty > 0:
                self.env['inventory.count.line'].create({
                    'session_id': self.session_ids and self.session_ids[0].id or False,
                    'location_id': rpm_location.id,
                    'product_id': component.id,
                    'expected_pallet_qty': 0, 'expected_fraction_qty': 0,
                    'checker_line_ids': [(0, 0, {'checker_id': self.env.user.id, 'pallet_qty': 0, 'fraction_qty': int(round(total_qty))})],
                })
        _logger.info("Sub-processo de consolidação de LdM finalizado.")

    def _action_apply_inventory(self):
        _logger.info(f"Sub-processo: Aplicando ajuste de estoque para o Lote {self.name}")
        rpm_location = self.env.ref('custom_inventory_count.location_rpm_consolidado')
        count_lines = self.env['inventory.count.line'].search([('session_id.batch_id', '=', self.id), ('location_id', '!=', rpm_location.id)])
        final_counts = {}
        for line in count_lines:
            for check in line.checker_line_ids:
                key = (line.product_id, line.location_id, check.lot_id)
                units_per_pallet = line.product_id.units_per_pallet or 1
                total_units = (check.pallet_qty * units_per_pallet) + check.fraction_qty
                final_counts[key] = total_units
        StockQuant = self.env['stock.quant']
        for (product, location, lot), quantity in final_counts.items():
            StockQuant.with_context(inventory_mode=True)._update_available_quantity(product, location, quantity, lot_id=lot)
        self.message_post(body=f"Ajuste de inventário aplicado. {len(final_counts)} saldos de estoque foram atualizados.")
        _logger.info("Sub-processo de ajuste de estoque finalizado.")

    def action_open_sap_wizard(self):
        self.ensure_one()
        return {'type': 'ir.actions.act_window', 'name': 'Conciliar com Relatório SAP', 'res_model': 'import.sap.reconciliation.wizard', 'view_mode': 'form', 'target': 'new', 'context': {'default_batch_id': self.id}}
    
    def action_export_batch_xlsx(self):
        self.ensure_one()
        output = io.BytesIO()
        workbook = xlsxwriter.Workbook(output, {'in_memory': True})
        worksheet = workbook.add_worksheet(f'Inventário {self.name}')
        header_format = workbook.add_format({'bold': True, 'align': 'center', 'valign': 'vcenter'})
        headers = ['Sessão (Galpão)', 'Endereço', 'Código Produto', 'Descrição', 'Paletes Esperados', 'Fração Esperada', 'Total Esperado (Unid)', 'Paletes Contados', 'Fração Contada', 'Total Contado (Unid)', 'Divergência (Unid)', 'Justificativa']
        for i, header in enumerate(headers):
            worksheet.write(0, i, header, header_format)
        count_lines = self.env['inventory.count.line'].search([('session_id.batch_id', '=', self.id)], order='session_id, location_id')
        row_num = 1
        for line in count_lines:
            worksheet.write(row_num, 0, line.session_id.name)
            worksheet.write(row_num, 1, line.location_id.display_name)
            worksheet.write(row_num, 2, line.product_id.default_code or '')
            worksheet.write(row_num, 3, line.product_id.name)
            worksheet.write(row_num, 4, line.expected_pallet_qty)
            worksheet.write(row_num, 5, line.expected_fraction_qty)
            worksheet.write(row_num, 6, line.expected_total_units)
            worksheet.write(row_num, 7, line.total_counted_pallet_qty)
            worksheet.write(row_num, 8, line.total_counted_fraction_qty)
            worksheet.write(row_num, 9, line.total_counted_units)
            worksheet.write(row_num, 10, line.total_counted_units - line.expected_total_units)
            worksheet.write(row_num, 11, line.justification or '')
            row_num += 1
        workbook.close()
        output.seek(0)
        attachment_data = {'name': f'Lote_{self.name.replace(" ", "_")}.xlsx', 'datas': base64.b64encode(output.read()), 'mimetype': 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'}
        attachment = self.env['ir.attachment'].create(attachment_data)
        return {'type': 'ir.actions.act_url', 'url': f'/web/content/{attachment.id}?download=true', 'target': 'self'}

    def action_view_locations(self):
        self.ensure_one()
        all_lines = self.session_ids.mapped('count_line_ids')
        location_ids = all_lines.mapped('location_id').ids
        return {'name': 'Endereços Contados', 'type': 'ir.actions.act_window', 'res_model': 'stock.location', 'view_mode': 'list,form', 'domain': [('id', 'in', location_ids)]}

    def action_view_counted_lines(self):
        self.ensure_one()
        return {'name': 'Itens Contados', 'type': 'ir.actions.act_window', 'res_model': 'inventory.count.line', 'view_mode': 'list,form', 'domain': [('session_id.batch_id', '=', self.id)], 'view_ids': [(5, 0, 0), (0, 0, {'view_mode': 'list', 'view_id': self.env.ref('custom_inventory_count.inventory_count_line_list').id}), (0, 0, {'view_mode': 'form', 'view_id': self.env.ref('custom_inventory_count.inventory_count_line_form').id})]}
