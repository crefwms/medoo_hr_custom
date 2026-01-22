# -*- coding: utf-8 -*-
from odoo import models, fields, api
import qrcode
import base64
import io

class SafetyPoint(models.Model):
    _name = 'safety.point'
    _description = 'Ponto de Segurança (Local Fixo)'
    _inherit = ['mail.thread', 'mail.activity.mixin']

    # ... (todos os campos do SafetyPoint permanecem os mesmos) ...
    name = fields.Char(string="Código do Ponto", required=True, copy=False)
    company_id = fields.Many2one('res.company', string='Empresa', default=lambda self: self.env.company)
    location_description = fields.Text(string="Descrição da Localização")
    required_equipment_type = fields.Selection([
        ('pqs_bc', 'Pó Químico BC'), ('pqs_abc', 'Pó Químico ABC'), ('co2', 'Dióxido de Carbono (CO2)'),
        ('ap', 'Água Pressurizada (AP)'), ('em', 'Espuma Mecânica (EM)'), ('hydrant', 'Hidrante'),
        ('fpa', 'Acionamento de Incêndio'),
    ], string="Tipo de Equipamento Requerido")
    equipment_ids = fields.One2many('fire.safety.equipment', 'point_id', string="Equipamentos Instalados")
    qr_code = fields.Binary(string="QR Code do Ponto", compute='_compute_qr_code', store=True)
    state = fields.Selection([
        ('operational', 'Operacional'), ('mismatched', 'Tipo Incorreto'), ('non_compliant', 'Não Conforme'), ('empty', 'Vazio'),
    ], string="Status do Ponto", compute='_compute_point_status', store=True)
    current_equipment_name = fields.Char(string="Equipamento Atual", compute='_compute_point_status', store=True)

    @api.depends('equipment_ids.state', 'equipment_ids.equipment_type', 'equipment_ids.inspection_ids')
    def _compute_point_status(self):
        for point in self:
            operational_equipment = point.equipment_ids.filtered(lambda e: e.state == 'operational')
            if operational_equipment:
                equipment = operational_equipment[0]
                point.current_equipment_name = equipment.name
                if point.required_equipment_type and equipment.equipment_type != point.required_equipment_type:
                    point.state = 'mismatched'
                    continue
                latest_inspection = self.env['equipment.inspection'].search([('equipment_id', '=', equipment.id)], order='inspection_date desc, id desc', limit=1)
                if latest_inspection and latest_inspection.state == 'nok':
                    point.state = 'non_compliant'
                else:
                    point.state = 'operational'
            else:
                point.state = 'empty'
                point.current_equipment_name = "Nenhum"

    @api.depends('name')
    def _compute_qr_code(self):
        base_url = self.env['ir.config_parameter'].sudo().get_param('web.base.url')
        for point in self:
            if point.id:
                qr_url = f"{base_url}/web#id={point.id}&model={self._name}&view_type=form"
                qr = qrcode.QRCode(version=1, error_correction=qrcode.constants.ERROR_CORRECT_L, box_size=10, border=4)
                qr.add_data(qr_url)
                qr.make(fit=True)
                img = qr.make_image(fill_color="black", back_color="white")
                temp = io.BytesIO()
                img.save(temp, format="PNG")
                point.qr_code = base64.b64encode(temp.getvalue())
            else:
                point.qr_code = False
    
    def get_display_name_for_selection(self, field_name):
        return dict(self._fields[field_name].selection).get(self[field_name])

    # --- MÉTODO ZPL ATUALIZADO PARA ETIQUETA 100x50mm ---
    def get_zpl_label(self):
        self.ensure_one()
        base_url = self.env['ir.config_parameter'].sudo().get_param('web.base.url')
        qr_data = f"{base_url}/web#id={self.id}&model={self._name}&view_type=form"
        # Ajustamos as coordenadas (FO) e o tamanho do QR Code (BQN)
        zpl_code = f"""
^XA
^PW800 
^LL400

^FO40,30^A0N,35,35^FDPONTO DE SEGURANCA^FS
^FO40,80^A0N,60,60^FD{self.name}^FS
^FO40,160^A0N,28,28^FD{self.location_description or ''}^FS
^FO40,220^A0N,28,28^FDRequisito: {self.get_display_name_for_selection('required_equipment_type') or 'N/A'}^FS

^FO480,40^BQN,2,7^FDQA,{qr_data}^FS

^XZ
"""
        return zpl_code

    def action_open_zpl_wizard(self):
        self.ensure_one()
        return {
            'type': 'ir.actions.act_url',
            'url': f'/zpl/download/{self._name}/{self.id}',
            'target': 'self',
        }


class FireSafetyEquipment(models.Model):
    _name = 'fire.safety.equipment'
    _description = 'Equipamento de Segurança (Ativo Móvel)'
    _inherit = ['mail.thread', 'mail.activity.mixin']

    # ... (todos os campos do FireSafetyEquipment permanecem os mesmos) ...
    name = fields.Char(string="Identificador do Ativo", required=True, copy=False)
    serial_number = fields.Char(string="Número de Série")
    point_id = fields.Many2one('safety.point', string="Ponto de Segurança Instalado", tracking=True)
    company_id = fields.Many2one('res.company', string='Empresa', default=lambda self: self.env.company)
    equipment_type = fields.Selection([
        ('pqs_bc', 'Pó Químico BC'), ('pqs_abc', 'Pó Químico ABC'), ('co2', 'Dióxido de Carbono (CO2)'),
        ('ap', 'Água Pressurizada (AP)'), ('em', 'Espuma Mecânica (EM)'), ('hydrant', 'Hidrante'),
        ('fpa', 'Acionamento de Incêndio'),
    ], string="Tipo do Equipamento")
    state = fields.Selection([('operational', 'Operacional'), ('maintenance', 'Em Manutenção'), ('disposed', 'Baixado')], string="Estado", default='operational', tracking=True)
    last_inspection_date = fields.Date(string="Última Inspeção")
    next_charge_date = fields.Date(string="Vencimento da Carga")
    next_hydro_test_date = fields.Date(string="Vencimento Teste Hidrostático")
    inspection_ids = fields.One2many('equipment.inspection', 'equipment_id', string="Histórico de Inspeções")
    qr_code = fields.Binary(string="QR Code do Equipamento", compute='_compute_qr_code', store=True)

    # ... (métodos action_perform_inspection, _compute_qr_code, action_dispose_equipment, etc. permanecem os mesmos) ...
    def action_perform_inspection(self):
        self.ensure_one()
        return {'type': 'ir.actions.act_window', 'name': 'Registrar Nova Inspeção', 'res_model': 'equipment.inspection', 'view_mode': 'form', 'target': 'new', 'context': {'default_equipment_id': self.id, 'default_inspector_id': self.env.user.id,}}
    @api.depends('name', 'serial_number')
    def _compute_qr_code(self):
        base_url = self.env['ir.config_parameter'].sudo().get_param('web.base.url')
        for equip in self:
            if equip.id:
                qr_url = f"{base_url}/web#id={equip.id}&model={self._name}&view_type=form"
                qr = qrcode.QRCode(version=1, error_correction=qrcode.constants.ERROR_CORRECT_L, box_size=10, border=4)
                qr.add_data(qr_url)
                qr.make(fit=True)
                img = qr.make_image(fill_color="black", back_color="white")
                temp = io.BytesIO()
                img.save(temp, format="PNG")
                equip.qr_code = base64.b64encode(temp.getvalue())
            else:
                equip.qr_code = False
    def action_dispose_equipment(self):
        return self.write({'state': 'disposed', 'point_id': False})
    def action_collect_equipment(self):
        return {'type': 'ir.actions.act_window', 'name': 'Registrar Recolhimento', 'res_model': 'equipment.movement', 'view_mode': 'form', 'target': 'new', 'context': {'default_equipment_id': self.id, 'default_movement_type': 'collect',}}
    def action_return_equipment(self):
        return {'type': 'ir.actions.act_window', 'name': 'Registrar Devolução', 'res_model': 'equipment.movement', 'view_mode': 'form', 'target': 'new', 'context': {'default_equipment_id': self.id, 'default_movement_type': 'return',}}

    def get_display_name_for_selection(self, field_name):
        return dict(self._fields[field_name].selection).get(self[field_name])
        
    # --- MÉTODO ZPL ATUALIZADO PARA ETIQUETA 100x50mm ---
    def get_zpl_label(self):
        self.ensure_one()
        base_url = self.env['ir.config_parameter'].sudo().get_param('web.base.url')
        qr_data = f"{base_url}/web#id={self.id}&model={self._name}&view_type=form"
        zpl_code = f"""
^XA
^PW800
^LL400

^FO40,30^A0N,35,35^FDATIVO:^FS
^FO40,80^A0N,60,60^FD{self.name}^FS
^FO40,160^A0N,28,28^FDN/S: {self.serial_number or 'N/A'}^FS
^FO40,220^A0N,28,28^FDLocal: {self.point_id.name or 'N/A'}^FS

^FO480,40^BQN,2,7^FDQA,{qr_data}^FS

^XZ
"""
        return zpl_code

    def action_open_zpl_wizard(self):
        self.ensure_one()
        return {
            'type': 'ir.actions.act_url',
            'url': f'/zpl/download/{self._name}/{self.id}',
            'target': 'self',
        }
