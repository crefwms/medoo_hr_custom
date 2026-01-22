from odoo import fields, models

class HrIntegration(models.Model):
    _name = 'hr.integration'
    _description = 'Registro de Integração OEA'
    _inherit = ['mail.thread', 'mail.activity.mixin']

    employee_id = fields.Many2one('hr.employee', string="Colaborador", required=True, ondelete='cascade')
    type = fields.Selection([
        ('corp', 'Integração Corporativa (RH)'),
        ('ope', 'Integração Operacional (Gestor)')
    ], string="Tipo", required=True, default='corp')
    
    date_completed = fields.Date(string="Data de Conclusão", default=fields.Date.context_today, tracking=True)
    
    # Requisito 6.7 OEA - Código de Conduta
    x_code_of_conduct_signed = fields.Boolean(string="Código de Conduta Assinado", tracking=True)
    x_code_version = fields.Char(string="Versão do Código", default="2025.1")
    
    # Canal de Denúncia (Item 7.2.1)
    x_whistleblowing_oriented = fields.Boolean(string="Orientado sobre Canal de Denúncia", tracking=True)
    
    # Documentação (Evidência para Auditoria)
    x_signed_term_pdf = fields.Binary(string="Termo Assinado (PDF)")
    x_signed_term_filename = fields.Char(string="Nome do Arquivo")