from odoo import fields, models

class HrEmployeeSecurityCheck(models.Model):
    _name = 'hr.employee.security.check'
    _description = 'Histórico de Verificações de Segurança OEA do Funcionário'
    _order = 'check_date desc' # Ordena pelo mais recente

    employee_id = fields.Many2one('hr.employee', string="Funcionário", required=True, ondelete='cascade')
    check_date = fields.Date(string="Data da Verificação", required=True)
    check_type = fields.Selection([
        ('criminal', 'Atestado de Antecedentes Criminais'),
        ('reference', 'Verificação de Referências'),
        ('social_media', 'Verificação de Redes Sociais'),
        ('performance_review', 'Avaliação de Desempenho (Segurança)'), # Adicionado para cobrir avaliações específicas
        ('other', 'Outra Verificação')
    ], string="Tipo de Verificação", required=True)
    check_result = fields.Selection([
        ('ok', 'Aprovado'),
        ('pending', 'Pendente'), # Para agendamentos futuros
        ('issues', 'Com Observações'),
        ('not_applicable', 'Não Aplicável') # Para casos onde a verificação não se aplica
    ], string="Resultado", default='pending', required=True)
    notes = fields.Text(string="Observações e Ações Tomadas")
    responsible_user_id = fields.Many2one('res.users', string="Responsável", default=lambda self: self.env.user)
    attachment_ids = fields.Many2many('ir.attachment', string="Documentos Anexos",
                                      help="Anexe relatórios, atestados, etc.")