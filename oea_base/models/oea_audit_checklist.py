from odoo import models, fields

class OeaAuditChecklist(models.Model):
    _name = 'oea.audit_checklist'
    _description = 'Checklist de Auditoria OEA'
    _order = 'check_date desc'

    requirement_id = fields.Many2one('oea.requirement', string='Requisito OEA', required=True, ondelete='cascade')
    check_date = fields.Date(string='Data da Verificação', required=True)
    auditor_id = fields.Many2one('res.users', string='Auditor Responsável')
    compliant = fields.Selection([
        ('sim', 'Sim'),
        ('nao', 'Não'),
        ('parcial', 'Parcial')
    ], string='Atende ao Requisito?', required=True)
    evidence = fields.Text(string='Evidência Observada')
    attachment = fields.Binary(string='Anexo (opcional)')
    attachment_filename = fields.Char(string='Nome do Arquivo')
