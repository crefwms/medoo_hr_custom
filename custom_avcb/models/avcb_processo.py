# -*- coding: utf-8 -*-
from odoo import models, fields, api
from datetime import date

class AvcbProcesso(models.Model):
    _name = 'avcb.processo'
    _description = 'Processo de Gestão do AVCB'
    _inherit = ['mail.thread', 'mail.activity.mixin'] 

    name = fields.Char(string="Processo", compute='_compute_name', store=True, readonly=True)
    
    company_id = fields.Many2one('res.company', string='Empresa', default=lambda self: self.env.company)
    data_emissao = fields.Date(string="Data de Emissão do AVCB")
    data_validade = fields.Date(string="Data de Validade do AVCB", tracking=True)
    
    dias_para_vencer = fields.Integer(string="Dias para Vencer", compute='_compute_dias_para_vencer')
    
    state = fields.Selection([
        ('draft', 'Rascunho'),
        ('active', 'Ativo'),
        ('renewing', 'Em Renovação'),
        ('expired', 'Expirado'),
    ], string='Status', default='draft', tracking=True)

    # --- CAMPOS CALCULADOS (Já tínhamos estes) ---
    equipment_count = fields.Integer(string="Total de Equipamentos", compute='_compute_safety_stats')
    point_count = fields.Integer(string="Total de Pontos", compute='_compute_safety_stats')
    unprotected_points_count = fields.Integer(string="Pontos Descobertos", compute='_compute_safety_stats')
    
    def _compute_safety_stats(self):
        for processo in self:
            processo.equipment_count = self.env['fire.safety.equipment'].search_count([('company_id', '=', processo.company_id.id)])
            processo.point_count = self.env['safety.point'].search_count([('company_id', '=', processo.company_id.id)])
            processo.unprotected_points_count = self.env['safety.point'].search_count([
                ('company_id', '=', processo.company_id.id),
                '|', ('state', '=', 'empty'), ('state', '!=', 'operational')
            ])
    
    @api.depends('company_id.name', 'data_validade')
    def _compute_name(self):
        for processo in self:
            if processo.data_validade and processo.company_id:
                processo.name = f"AVCB {processo.company_id.name} - Val. {processo.data_validade.strftime('%Y-%m-%d')}"
            else:
                processo.name = "Novo Processo AVCB"

    @api.depends('data_validade')
    def _compute_dias_para_vencer(self):
        for processo in self:
            if processo.data_validade:
                hoje = fields.Date.today()
                delta = processo.data_validade - hoje
                processo.dias_para_vencer = delta.days if delta.days > 0 else 0
            else:
                processo.dias_para_vencer = 0

    # --- MÉTODOS DE AÇÃO (A GRANDE NOVIDADE!) ---
    # Estes são os métodos que os nossos futuros botões irão chamar.

    def action_activate(self):
        """Muda o estado do processo para 'Ativo'."""
        self.write({'state': 'active'})

    def action_set_renewing(self):
        """Muda o estado do processo para 'Em Renovação'."""
        self.write({'state': 'renewing'})

    def action_set_expired(self):
        """Muda o estado do processo para 'Expirado'."""
        self.write({'state': 'expired'})
    
    def action_reset_to_draft(self):
        """Reseta o estado do processo de volta para 'Rascunho'."""
        self.write({'state': 'draft'})

