from odoo import fields, models

class ResPartner(models.Model):
    _inherit = 'res.partner'

    x_oea_partner = fields.Boolean(string="Parceiro OEA",
                                   help="Marque se este parceiro comercial faz parte da sua cadeia de suprimentos OEA.")
    x_oea_hr_oriented = fields.Boolean(string="Orientado sobre RH OEA",
                                       help="Indica se o parceiro foi orientado sobre os critérios de RH da Certificação OEA (Verificação de Antecedentes).",
                                       default=False)
    x_oea_hr_orientation_date = fields.Date(string="Data da Orientação RH OEA")
    x_oea_hr_conformity_status = fields.Selection([
        ('not_applicable', 'Não Aplicável'),
        ('not_oriented', 'Não Orientado'),
        ('oriented_pending', 'Orientado - Em Avaliação'),
        ('conform', 'Conforme'),
        ('non_conform', 'Não Conforme')
    ], string="Status Conformidade RH OEA", default='not_oriented',
    help="Status da conformidade do parceiro com os critérios de RH OEA.")
    x_oea_hr_last_review_date = fields.Date(string="Última Revisão RH OEA")
    x_oea_hr_notes = fields.Text(string="Notas RH OEA")