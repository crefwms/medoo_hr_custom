# models/training_course.py
from odoo import models, fields

class TrainingCourse(models.Model):
    _name = 'spm.training.course'
    _description = 'Catálogo de Cursos de Treinamento'
    
    name = fields.Char(string="Nome do Curso", required=True)
    active = fields.Boolean(string="Ativo", default=True)
    
    # NOVO E MELHORADO: Tipos de treinamento mais abrangentes e estratégicos.
    course_type = fields.Selection([
        ('logistica', 'Segurança da Cadeia Logística'),
        ('operacional', 'Segurança Física e Operacional'),
        ('compliance', 'Conformidade e Legal'),
        ('ti', 'SGSI/TI'),
        ('riscos', 'Gestão de Riscos'),
        ('rh', 'Integração e Recursos Humanos'),
    ], string="Categoria do Treinamento", required=True)

    # Conteúdo padrão que pode ser usado como template nos registros.
    default_content = fields.Text(string="Conteúdo Programático Padrão")

    # Para sugerir quais cargos devem realizar este treinamento.
    target_job_ids = fields.Many2many('hr.job', string="Cargos-Alvo Recomendados")