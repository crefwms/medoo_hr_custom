# -*- coding: utf-8 -*-
from odoo import models, fields, api

class EquipmentMovement(models.Model):
    _name = 'equipment.movement'
    _description = 'Registro de Movimentação de Equipamento'
    _order = 'movement_date desc'

    equipment_id = fields.Many2one('fire.safety.equipment', string='Equipamento', required=True, ondelete='cascade')
    movement_date = fields.Date(string='Data da Movimentação', default=fields.Date.context_today, required=True)
    responsible_id = fields.Many2one('res.users', string='Responsável', default=lambda self: self.env.user)

    movement_type = fields.Selection([
        ('collect', 'Recolhimento'),
        ('return', 'Devolução'),
        ('dispose', 'Baixa Definitiva'),
    ], string="Tipo de Movimentação", required=True)

    reason = fields.Char(string="Motivo") # Ex: "Recarga Anual", "Reparo no Bico"
    destination = fields.Char(string="Local de Destino") # Ex: "Oficina ABC Extintores"

    # Adicione este método na classe EquipmentMovement
    @api.model_create_multi
    def create(self, vals_list):
        # Primeiro, criamos os registros de movimento normalmente
        movements = super().create(vals_list)
        # Agora, para cada movimento criado, executamos nossa lógica
        for movement in movements:
            equipment = movement.equipment_id
            if movement.movement_type == 'collect':
                # Se for um recolhimento:
                # 1. Muda o estado do equipamento para 'Em Manutenção'
                # 2. Desvincula o equipamento do Ponto de Segurança
                equipment.write({
                    'state': 'maintenance',
                    'point_id': False
                })
            elif movement.movement_type == 'return':
                # Se for uma devolução:
                # 1. Muda o estado do equipamento de volta para 'Operacional'
                # (A recolocação no ponto será um passo manual/futuro por enquanto)
                equipment.write({
                    'state': 'operational'
                })
        return movements