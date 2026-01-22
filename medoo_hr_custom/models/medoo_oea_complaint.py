# medoo_hr_custom/models/medoo_oea_complaint.py

from odoo import fields, models, api

class MedooOEAComplaint(models.Model):
    _name = 'medoo.oea.complaint'
    _description = 'Denúncia OEA (Canal de Ética)'
    _order = 'create_date desc'
    _inherit = ['mail.thread', 'mail.activity.mixin'] # Adiciona chatter e atividades

    name = fields.Char(string="Título da Denúncia", required=True)
    description = fields.Text(string="Descrição Detalhada da Denúncia", required=True)
    anonymous_source = fields.Boolean(string="Fonte Anônima", default=True,
                                      help="Marque se a denúncia foi recebida de forma anônima.")
    received_date = fields.Date(string="Data de Recebimento", default=fields.Date.context_today, required=True)
    responsible_user_id = fields.Many2one('res.users', string="Responsável pela Investigação")
    status = fields.Selection([
        ('new', 'Nova'),
        ('in_investigation', 'Em Investigação'),
        ('action_taken', 'Ação Tomada'),
        ('closed', 'Encerrada'),
        ('no_action', 'Encerrada (Sem Ação)')
    ], string="Status", default='new', tracking=True) # tracking=True para monitorar mudanças no chatter
    resolution_date = fields.Date(string="Data de Resolução")
    actions_taken = fields.Text(string="Ações Tomadas / Resultados da Investigação")
    # Pode adicionar um campo para anexos, mas o chatter já permite anexos.
    # attachment_ids = fields.Many2many('ir.attachment', string="Anexos da Denúncia")

    # Campo para referenciar o usuário que registrou (internamente)
    recorded_by_user_id = fields.Many2one('res.users', string="Registrado Por", default=lambda self: self.env.user, readonly=True)

    @api.onchange('status')
    def _onchange_status(self):
        # self é o 'record' (ou records) atual
        if self.status in ['closed', 'no_action'] and not self.resolution_date:
            self.resolution_date = fields.Date.context_today(self)