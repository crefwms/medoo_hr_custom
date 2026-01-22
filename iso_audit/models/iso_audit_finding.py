# -*- coding: utf-8 -*-
from odoo import models, fields, _

class IsoAuditFinding(models.Model):
    _name = 'iso.audit.finding'
    _description = 'Constatação da Auditoria'

    audit_id = fields.Many2one(
        'iso.audit',
        string='Auditoria',
        required=True,
        ondelete='cascade'
    )
    
    requirement_id = fields.Many2one(
        'iso.requirement',
        string='Requisito Auditado',
        required=True
    )
    
    finding_type = fields.Selection([
        ('conformity', 'Conformidade'),
        ('non_conformity', 'Não Conformidade'),
        ('opportunity', 'Oportunidade de Melhoria'),
    ], string='Tipo de Constatação', default='conformity', required=True)
    
    description = fields.Text(
        string='Descrição e Evidências',
        required=True
    )

    # Este campo fará a ligação com a Não Conformidade criada.
    nonconformity_id = fields.Many2one('iso.nonconformity', string='Não Conformidade Gerada', readonly=True)

    def action_create_non_conformity(self):
        """
        Cria um registro de Não Conformidade a partir de uma constatação de auditoria.
        """
        self.ensure_one()

        # Verifica se uma NC já não foi criada para esta constatação
        if self.nonconformity_id:
            # Se já existe, apenas abre a NC existente
            return {
                'type': 'ir.actions.act_window',
                'res_model': 'iso.nonconformity',
                'view_mode': 'form',
                'res_id': self.nonconformity_id.id,
                'target': 'current',
            }

        # Prepara os dados para a nova NC
        nc_vals = {
            'source': 'audit_internal', # Ou 'audit_external', dependendo do tipo de auditoria
            'description': self.description,
            'requirement_ids': [(6, 0, self.requirement_id.ids)], # Sintaxe para Many2many
        }

        # Cria a nova Não Conformidade
        new_nc = self.env['iso.nonconformity'].create(nc_vals)

        # Grava a referência da NC criada de volta na constatação
        self.nonconformity_id = new_nc.id

        # Retorna uma ação para abrir o formulário da nova NC
        return {
            'type': 'ir.actions.act_window',
            'name': _('Não Conformidade'),
            'res_model': 'iso.nonconformity',
            'view_mode': 'form',
            'res_id': new_nc.id,
            'target': 'new', # Abre em um pop-up
        }
