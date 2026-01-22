from odoo import fields, models, api

class HrEmployee(models.Model):
    _inherit = 'hr.employee' # Estende o modelo hr.employee existente

    x_last_oea_check_date = fields.Date(string="Data Última Verificação OEA",
                                        help="Data da última verificação de segurança OEA para este funcionário.")
    x_next_oea_check_date = fields.Date(string="Próxima Verificação OEA (Sugestão)",
                                        help="Data sugerida para a próxima verificação de segurança OEA.")
    x_oea_check_status = fields.Selection([
        ('pending', 'Pendente'),
        ('completed', 'Concluída'),
        ('issues', 'Com Observações'),
    ], string="Status Verificação OEA", default='pending',
    help="Status da última verificação de segurança OEA.")
    x_oea_check_notes = fields.Text(string="Observações da Verificação OEA",
                                    help="Detalhes e resultados da verificação de segurança OEA.")
    
    # Campos para Identificação e Crachá
    x_badge_number = fields.Char(string="Número do Crachá",
                                  help="Número de identificação do crachá do funcionário.")
    x_badge_issue_date = fields.Date(string="Data de Emissão do Crachá")
    x_badge_return_date = fields.Date(string="Data de Devolução do Crachá",
                                      help="Data em que o crachá foi devolvido no desligamento.")
    x_access_control_id = fields.Char(string="ID Controle de Acesso",
                                     help="Identificador do funcionário no sistema de controle de acesso físico (ex: biometria).")

    # Campo para Termo de Entrega/Devolução
    x_delivery_term_attachment_id = fields.Many2one('ir.attachment',
                                                    string="Termo de Entrega de Bens",
                                                    help="Anexe o termo de entrega de crachá, uniformes, equipamentos, etc.")
    x_delivery_term_signed_date = fields.Date(string="Data Assinatura Termo de Entrega")

    x_delivery_term_notes = fields.Text(string="Notas de Entrega/Devolução de Bens",
                                    help="Detalhes sobre a entrega/devolução de bens e referência ao anexo.")

    # NOVOS CAMPOS PARA RASTREAR REVOGAÇÃO DE ACESSOS (6.6)
    x_access_revoked_physical = fields.Boolean(string="Acesso Físico Revogado", default=False)
    x_access_revoked_physical_date = fields.Date(string="Data Revogação Acesso Físico")
    x_access_revoked_logical = fields.Boolean(string="Acesso Lógico Revogado", default=False)
    x_access_revoked_logical_date = fields.Date(string="Data Revogação Acesso Lógico")
    x_access_revoked_notes = fields.Text(string="Notas de Revogação de Acesso")
    
    
    x_integration_ids = fields.One2many('hr.integration', 'employee_id', string="Integrações Realizadas")

    x_security_check_history_ids = fields.One2many(
        'hr.employee.security.check', 'employee_id',
        string="Histórico de Verificações de Segurança OEA",
    )

    # NOVOS CAMPOS PARA CÓDIGO DE CONDUTA (6.7)
    #x_code_of_conduct_ack = fields.Boolean(string="Ciência do Código de Conduta",
    #                                     help="Funcionário declarou ter lido e compreendido o Código de Conduta.",
    #                                     default=False)
    #x_code_of_conduct_ack_date = fields.Date(string="Data Ciência Código de Conduta")
    #x_code_of_conduct_ack_attachment_id = fields.Many2one('ir.attachment',
    #                                                       string="Termo de Ciência do Cód. de Conduta",
    #                                                       help="Anexe o termo de ciência assinado do Código de Conduta.")


    #_code_of_conduct_version = fields.Char(string="Versão Cód. Conduta",
    #                                         help="Versão do Código de Conduta ao qual o funcionário deu ciência.")                                                       
    #x_code_of_conduct_version = fields.Char(string="Versão Cód. Conduta",
    #                                         help="Versão do Código de Conduta ao qual o funcionário deu ciência.")

    # Campo computado para verificar se o funcionário está em um cargo sensível
    # Isso facilita o uso em attrs
    x_is_in_sensitive_position = fields.Boolean(
        string="Em Cargo Sensível OEA",
        compute='_compute_is_in_sensitive_position',
        store=True,
        help="Indica se o funcionário ocupa um cargo marcado como sensível para OEA."
    )

    @api.depends('job_id.x_is_sensitive_position')
    def _compute_is_in_sensitive_position(self):
        for employee in self:
            employee.x_is_in_sensitive_position = employee.job_id.x_is_sensitive_position