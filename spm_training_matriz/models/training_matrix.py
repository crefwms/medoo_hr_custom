# models/training_matrix.py
from odoo import models, fields, api

class TrainingMatrix(models.Model):
    _name = "spm.training.matrix"
    _description = "Matriz de Treinamento (Planejamento)"
    _rec_name = 'name'

    course_id = fields.Many2one("spm.training.course", string="Curso", required=True, ondelete='restrict')
    
    # GARANTA QUE ESTE CAMPO ESTEJA NO PLURAL: job_ids
    job_ids = fields.Many2many('hr.job', string="Cargos")
    
    frequency = fields.Selection([
        ("anual", "Anual"),
        ("semestral", "Semestral"),
        ("trimestral", "Trimestral"),
        ("única", "Treinamento Único"),
    ], string="Frequência", required=True)

    name = fields.Char(string="Descrição", compute='_compute_name', store=True)

    @api.depends('job_ids', 'course_id')
    def _compute_name(self):
        for rec in self:
            jobs = ', '.join(rec.job_ids.mapped('name')) if rec.job_ids else 'Geral'
            course = rec.course_id.name if rec.course_id else ''
            rec.name = f"{course} – ({jobs})"