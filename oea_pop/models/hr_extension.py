from odoo import models, fields

class ResCompany(models.Model):
    _inherit = 'res.company'

    code = fields.Char(string='Código da Empresa')

class HrDepartment(models.Model):
    _inherit = 'hr.department'

    code = fields.Char(string='Código do Departamento')
