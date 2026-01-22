# medoo_hr_custom/models/hr_applicant.py

from odoo import fields, models

class HrApplicant(models.Model):
    _inherit = 'hr.applicant'

    # CAMPOS ADICIONADOS PARA O REQUISITO 6.2 (Verificação de Antecedentes Criminais)
    x_criminal_check_date = fields.Date(string="Data Consulta Jurídica")
    x_criminal_check_result = fields.Selection([
        ('ok', 'Aprovado'),
        ('pending', 'Pendente'),
        ('issues', 'Com Observações'),
        ('rejected', 'Reprovado')
    ], string="Resultado Consulta Jurídica")
    x_criminal_check_notes = fields.Text(string="Notas Consulta Jurídica")
    x_other_pre_recruitment_checks = fields.Text(string="Outras Consultas Pré-Recrutamento")


    # CAMPOS ADICIONADOS PARA O REQUISITO 6.3 (Verificação de Referências, Redes Sociais, Empregos Anteriores)
    # Campos para Verificação de Referências
    x_reference_check_date = fields.Date(string="Data Verificação Referências")
    x_reference_check_status = fields.Selection([
        ('pending', 'Pendente'),
        ('completed', 'Concluída'),
        ('no_info', 'Informação Não Fornecida'),
        ('issues', 'Com Observações')
    ], string="Status Verificação Referências", default='pending')
    x_reference_check_notes = fields.Text(string="Notas Verificação Referências")

    # Campo para Investigação de Redes Sociais
    x_social_media_check_date = fields.Date(string="Data Verificação Redes Sociais")
    x_social_media_check_status = fields.Selection([
        ('not_applicable', 'Não Aplicável'),
        ('pending', 'Pendente'),
        ('completed', 'Concluída'),
        ('issues', 'Com Observações')
    ], string="Status Verificação Redes Sociais", default='not_applicable')
    x_social_media_check_notes = fields.Text(string="Notas Verificação Redes Sociais")

    # Campos para registro de histórico de emprego (além do currículo)
    x_previous_employment_check_date = fields.Date(string="Data Verif. Empregos Anteriores")
    x_previous_employment_check_status = fields.Selection([
        ('pending', 'Pendente'),
        ('completed', 'Concluída'),
        ('no_info', 'Informação Não Fornecida'),
        ('issues', 'Com Observações')
    ], string="Status Verif. Empregos Anteriores", default='pending')
    x_previous_employment_check_notes = fields.Text(string="Notas Verif. Empregos Anteriores")