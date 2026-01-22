# models/employee_training_line.py
from odoo import models, fields, api
from datetime import date

class EmployeeTrainingLine(models.Model):
    _name = 'spm.employee.training.line'
    _description = 'Histórico de Treinamento do Funcionário'
    _order = 'date_done desc'

    employee_id = fields.Many2one('hr.employee', string='Funcionário', required=True, ondelete='cascade')
    course_id = fields.Many2one('spm.training.course', string='Curso', required=True, readonly=True)
    date_done = fields.Date(string='Data de Conclusão', required=True, readonly=True)
    next_due_date = fields.Date(string='Próxima Revalidação', readonly=True)
    
    training_record_id = fields.Many2one('spm.training.record', string='Evento de Treinamento', ondelete='set null', readonly=True)

    # NOVO CAMPO CALCULADO
    days_to_due = fields.Integer(string="Dias para Vencer", compute='_compute_days_to_due', store=True)

    def name_get(self):
        result = []
        for line in self:
            name = f"{line.employee_id.name} - {line.course_id.name}"
            result.append((line.id, name))
        return result
    
    # NOVA FUNÇÃO DE CÁLCULO
    @api.depends('next_due_date')
    def _compute_days_to_due(self):
        today = date.today()
        for line in self:
            if line.next_due_date:
                line.days_to_due = (line.next_due_date - today).days
            else:
                # Se não há data de revalidação (treinamento único), dias para vencer é 0.
                line.days_to_due = 0