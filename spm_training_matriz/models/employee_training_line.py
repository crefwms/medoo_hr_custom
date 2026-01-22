# CRIE ESTE NOVO ARQUIVO: models/employee_training_line.py
from odoo import models, fields

class EmployeeTrainingLine(models.Model):
    _name = 'spm.employee.training.line'
    _description = 'Histórico de Treinamento do Funcionário'
    _order = 'date_done desc'

    employee_id = fields.Many2one('hr.employee', string='Funcionário', required=True, ondelete='cascade')
    course_id = fields.Many2one('spm.training.course', string='Curso', required=True, readonly=True)
    date_done = fields.Date(string='Data de Conclusão', required=True, readonly=True)
    next_due_date = fields.Date(string='Próxima Revalidação', readonly=True)
    
    # Link para o evento de treinamento que originou este registro
    training_record_id = fields.Many2one('spm.training.record', string='Evento de Treinamento', ondelete='set null', readonly=True)

    def name_get(self):
        result = []
        for line in self:
            name = f"{line.employee_id.name} - {line.course_id.name}"
            result.append((line.id, name))
        return result