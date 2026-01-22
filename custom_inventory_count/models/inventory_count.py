# models/inventory_count.py
from odoo import models, fields, api
from odoo.exceptions import ValidationError
import logging
import base64
import csv
import io

_logger = logging.getLogger(__name__)

class InventoryCountSession(models.Model):
    _name = 'inventory.count.session'
    _description = 'Sessão de Contagem de Inventário'
    _order = 'date desc, name'

    batch_id = fields.Many2one('inventory.batch', string='Lote de Inventário', ondelete='cascade')
    name = fields.Char(string='Nome da Contagem', required=True)
    date = fields.Date(string='Data da Contagem', default=fields.Date.context_today, index=True)
    date_start = fields.Datetime(string="Início da Sessão", readonly=True)
    date_end = fields.Datetime(string="Fim da Sessão", readonly=True)
    state = fields.Selection([
        ('draft', 'Rascunho'),
        ('in_progress', 'Em Progresso'),
        ('done', 'Concluído')
    ], string='Status', default='draft', required=True, index=True)
    count_type = fields.Selection([
        ('daily', 'Contagem Diária'),
        ('full', 'Inventário Completo')
    ], string='Tipo de Contagem', required=True, default='daily')
    count_line_ids = fields.One2many('inventory.count.line', 'session_id', string='Itens a Contar')

    def action_open_import_wizard(self):
        self.ensure_one()
        return {
            'type': 'ir.actions.act_window',
            'name': 'Importar Itens para Contagem',
            'res_model': 'import.count.lines.wizard',
            'view_mode': 'form',
            'target': 'new',
            'context': {'default_session_id': self.id}
        }

    def action_open_lines_for_conferente(self):
        self.ensure_one()
        action = self.env['ir.actions.act_window']._for_xml_id('custom_inventory_count.action_inventory_count_line_conferente')
        action['context'] = {'default_session_id': self.id}
        action['domain'] = [('session_id', '=', self.id)]
        return action

    def action_start(self):
        self.write({'state': 'in_progress', 'date_start': fields.Datetime.now()})
        return True

    def action_done(self):
        for session in self:
            unjustified_lines = session.count_line_ids.filtered(lambda line: line.has_divergence and not line.justification)
            if unjustified_lines:
                raise ValidationError('Não é possível finalizar a contagem. Existem divergências sem justificativa.')
            session.write({'state': 'done', 'date_end': fields.Datetime.now()})
        return True
        
    def action_reset_to_draft(self):
        self.write({'state': 'draft', 'date_start': False, 'date_end': False})
        return True

    def action_export_session_lines_csv(self):
        self.ensure_one()
        output = io.StringIO()
        writer = csv.writer(output, delimiter=';')
        headers = ['Endereço', 'Código Produto', 'Descrição', 'Paletes Esperados', 'Fração Esperada', 'Total Esperado (Unid)', 'Paletes Contados', 'Fração Contada', 'Total Contado (Unid)', 'Divergência (Unid)', 'Justificativa']
        writer.writerow(headers)
        for line in self.count_line_ids:
            row_data = [
                line.location_id.display_name,
                line.product_id.default_code or '',
                line.product_id.name,
                line.expected_pallet_qty,
                line.expected_fraction_qty,
                line.expected_total_units,
                line.total_counted_pallet_qty,
                line.total_counted_fraction_qty,
                line.total_counted_units,
                line.total_counted_units - line.expected_total_units,
                line.justification or '',
            ]
            writer.writerow(row_data)
        csv_data = output.getvalue().encode('utf-8')
        attachment = self.env['ir.attachment'].create({
            'name': f'contagem_detalhada_{self.name.replace(" ", "_")}.csv',
            'datas': base64.b64encode(csv_data),
            'mimetype': 'text/csv'
        })
        return {
            'type': 'ir.actions.act_url',
            'url': f'/web/content/{attachment.id}?download=true',
            'target': 'self'
        }


class InventoryCountLine(models.Model):
    _name = 'inventory.count.line'
    _description = 'Item a ser Contado no Inventário'

    session_id = fields.Many2one('inventory.count.session', string='Sessão de Contagem', required=True, ondelete='cascade')
    location_id = fields.Many2one('stock.location', string='Endereço Físico', required=True)
    product_id = fields.Many2one('product.product', string='Produto', required=True)
    product_image = fields.Image(string="Foto do Produto", related='product_id.image_1920', readonly=True)
    expected_pallet_qty = fields.Integer(string='Paletes Esperados (Sistema)', default=0)
    expected_fraction_qty = fields.Integer(string='Fração Esperada (Sistema)', default=0)
    expected_total_units = fields.Integer(string='Total Esperado (Unidades)', compute='_compute_expected_total_units', store=True)
    justification = fields.Text(string='Justificativa da Divergência')
    checker_line_ids = fields.One2many('inventory.count.checker.line', 'count_line_id', string='Contagens dos Conferentes')
    my_checker_line_ids = fields.One2many('inventory.count.checker.line', 'count_line_id', string='Minhas Contagens Registradas',
                                          domain=lambda self: [('checker_id', '=', self.env.user.id)])
    notes = fields.Text(string='Observações Gerais')
    total_counted_pallet_qty = fields.Integer(string='Paletes Contados (Final)', compute='_compute_final_counted_qty', store=True)
    total_counted_fraction_qty = fields.Integer(string='Fração Contada (Final)', compute='_compute_final_counted_qty', store=True)
    total_counted_units = fields.Integer(string='Total Contado (Unidades)', compute='_compute_final_counted_qty', store=True)
    has_divergence = fields.Boolean(string='Divergência vs. Sistema', compute='_compute_has_divergence', store=True)
    c1_total_units = fields.Integer(string='Total Contagem 1', compute='_compute_checker_totals', store=True)
    c2_total_units = fields.Integer(string='Total Contagem 2', compute='_compute_checker_totals', store=True)
    has_checkers_divergence = fields.Boolean(string='Divergência (Conferentes)', compute='_compute_checker_totals', store=True)
    has_bom = fields.Boolean(compute='_compute_has_bom', string='Tem LdM')
    counted_by_me = fields.Boolean(string="Status", compute='_compute_counted_by_me', store=False)

    @api.depends('checker_line_ids.checker_id')
    def _compute_counted_by_me(self):
        current_user_id = self.env.user.id
        for line in self:
            my_checks = line.checker_line_ids.filtered(lambda check: check.checker_id.id == current_user_id)
            line.counted_by_me = bool(my_checks)

    def _compute_has_bom(self):
        for line in self:
            bom_id = self.env['mrp.bom'].search([('product_tmpl_id', '=', line.product_id.product_tmpl_id.id), ('active', '=', True)], limit=1)
            line.has_bom = bool(bom_id)

    @api.depends('checker_line_ids.pallet_qty', 'checker_line_ids.fraction_qty')
    def _compute_final_counted_qty(self):
        # ESTA É A FUNÇÃO CORRIGIDA
        for line in self:
            # Filtramos para pegar apenas as linhas que já existem no banco de dados (ignorando as com NewId)
            saved_checks = line.checker_line_ids.filtered(lambda r: isinstance(r.id, int))

            if not saved_checks:
                line.total_counted_pallet_qty = 0
                line.total_counted_fraction_qty = 0
                line.total_counted_units = 0
                continue
            
            # Agora podemos ordenar com segurança as linhas salvas para pegar a mais recente
            latest_check = saved_checks.sorted('id', reverse=True)[0]
            
            units_per_pallet = line.product_id.units_per_pallet or 1
            line.total_counted_pallet_qty = latest_check.pallet_qty
            line.total_counted_fraction_qty = latest_check.fraction_qty
            total_pallets_in_units = latest_check.pallet_qty * units_per_pallet
            line.total_counted_units = total_pallets_in_units + latest_check.fraction_qty

    @api.depends('checker_line_ids')
    def _compute_checker_totals(self):
        for line in self:
            latest_checks_by_checker = {}
            for check_line in line.checker_line_ids.sorted('id'):
                latest_checks_by_checker[check_line.checker_id.id] = check_line
            
            final_checks = list(latest_checks_by_checker.values())
            c1_total, c2_total = 0, 0
            units_per_pallet = line.product_id.units_per_pallet or 1
            
            if len(final_checks) > 0:
                check1 = final_checks[0]
                c1_total = (check1.pallet_qty * units_per_pallet) + check1.fraction_qty
            if len(final_checks) > 1:
                check2 = final_checks[1]
                c2_total = (check2.pallet_qty * units_per_pallet) + check2.fraction_qty
                
            line.c1_total_units = c1_total
            line.c2_total_units = c2_total
            line.has_checkers_divergence = len(final_checks) > 1 and c1_total != c2_total

    @api.depends('expected_total_units', 'total_counted_units', 'location_id')
    def _compute_has_divergence(self):
        rpm_location = self.env.ref('custom_inventory_count.location_rpm_consolidado', raise_if_not_found=False)
        for line in self:
            if rpm_location and line.location_id.id == rpm_location.id:
                line.has_divergence = False
                continue
            line.has_divergence = line.expected_total_units != line.total_counted_units

    @api.depends('expected_pallet_qty', 'expected_fraction_qty', 'product_id.units_per_pallet')
    def _compute_expected_total_units(self):
        for line in self:
            units_per_pallet = line.product_id.units_per_pallet or 1
            pallets_in_units = line.expected_pallet_qty * units_per_pallet
            line.expected_total_units = pallets_in_units + line.expected_fraction_qty
    
    def action_open_add_item_wizard(self):
        self.ensure_one()
        return {
            'type': 'ir.actions.act_window',
            'name': 'Adicionar Item Encontrado',
            'res_model': 'add.found.item.wizard',
            'view_mode': 'form',
            'target': 'new',
            'context': {'default_count_line_id': self.id}
        }

    def action_save_and_next(self):
        self.ensure_one()
        all_lines = self.search([('session_id', '=', self.session_id.id)], order='id asc')
        line_ids = all_lines.ids
        current_index = line_ids.index(self.id)
        if current_index < len(line_ids) - 1:
            next_line_id = line_ids[current_index + 1]
            return {
                'type': 'ir.actions.act_window',
                'res_model': self._name,
                'res_id': next_line_id,
                'view_mode': 'form',
                'view_id': self.env.ref('custom_inventory_count.inventory_count_line_conferente_form').id,
                'target': 'current'
            }
        else:
            return self.session_id.action_open_lines_for_conferente()