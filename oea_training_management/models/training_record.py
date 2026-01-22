# models/training_record.py
from odoo.exceptions import UserError
from odoo import models, fields, api
from dateutil.relativedelta import relativedelta
from datetime import date

class TrainingRecord(models.Model):
    _name = 'spm.training.record'
    _description = 'Evento de Treinamento (Registro de Grupo)'
    _order = 'date_start desc'
    _rec_name = 'name'

    name = fields.Char(string="Nome do Evento", compute='_compute_name', store=True)
    attendee_ids = fields.Many2many('hr.employee', string='Participantes', required=True)
    course_id = fields.Many2one('spm.training.course', string='Curso', required=True, ondelete='restrict')
    matrix_id = fields.Many2one('spm.training.matrix', string='Referência da Matriz', ondelete='set null', help="Planejamento que originou este treinamento.")
    state = fields.Selection([('scheduled', 'Agendado'), ('done', 'Realizado'), ('cancelled', 'Cancelado')], string="Status", default='scheduled', required=True, index=True)
    instructor_id = fields.Many2one('hr.employee', string="Instrutor Interno", help="Funcionário que ministrou o treinamento.")
    date_start = fields.Datetime(string='Data de Início', default=fields.Datetime.now)
    date_done = fields.Datetime(string='Data de Conclusão', required=True, default=fields.Datetime.now)
    duration = fields.Float(string="Duração (horas)")
    content_delivered = fields.Text(string="Conteúdo Programático Aplicado")
    attendance_list_attachment = fields.Binary(string="Anexo: Lista de Presença")
    online_screenshot_attachment = fields.Binary(string="Anexo: Print da Tela (Online)")
    certificate_attachment = fields.Binary(string="Anexo: Certificado Genérico")
    photo_attachment_ids = fields.Many2many('ir.attachment', string="Anexos: Fotos")
    next_due_date = fields.Date(string='Próxima Revalidação', compute='_compute_next_due_date', store=True)
    days_to_due = fields.Integer(string='Dias para Revalidação', compute='_compute_days_to_due', store=True)
    history_generated = fields.Boolean(string="Histórico Gerado", readonly=True, copy=False)
    notes = fields.Text(string="Observações")

    @api.depends('course_id', 'date_done')
    def _compute_name(self):
        for rec in self:
            if rec.course_id and rec.date_done:
                rec.name = f"{rec.course_id.name} - {rec.date_done.strftime('%d/%m/%Y')}"
            else:
                rec.name = "Novo Evento de Treinamento"

    @api.depends('date_done', 'matrix_id.frequency')
    def _compute_next_due_date(self):
        for rec in self:
            if rec.matrix_id and rec.date_done:
                freq = rec.matrix_id.frequency
                delta = {'anual': 12, 'semestral': 6, 'trimestral': 3}.get(freq)
                if delta:
                    rec.next_due_date = rec.date_done.date() + relativedelta(months=+delta)
                else:
                    rec.next_due_date = False
            else:
                rec.next_due_date = False

    @api.depends('next_due_date')
    def _compute_days_to_due(self):
        today = date.today()
        for rec in self:
            if rec.next_due_date:
                rec.days_to_due = (rec.next_due_date - today).days
            else:
                rec.days_to_due = 0

    def generate_history_lines(self):
        HistoryLine = self.env['spm.employee.training.line']
        for record in self.filtered(lambda r: r.state == 'done' and not r.history_generated):
            vals_list = []
            for employee in record.attendee_ids:
                vals_list.append({
                    'employee_id': employee.id,
                    'course_id': record.course_id.id,
                    'date_done': record.date_done.date(),
                    'next_due_date': record.next_due_date,
                    'training_record_id': record.id,
                })
            if vals_list:
                HistoryLine.create(vals_list)
            record.history_generated = True

    @api.model_create_multi
    def create(self, vals_list):
        records = super(TrainingRecord, self).create(vals_list)
        records_to_process = records.filtered(lambda r: r.state == 'done')
        if records_to_process:
            records_to_process.generate_history_lines()
        return records

    def write(self, vals):
        res = super(TrainingRecord, self).write(vals)
        if 'state' in vals and vals['state'] == 'done':
            self.generate_history_lines()
        return res

    def action_print_certificates(self):
        """ Esta função encontra a ação do relatório de certificado e a executa. """
        # CORREÇÃO AQUI: Trocamos o nome do módulo antigo pelo novo
        return self.env.ref('oea_training_management.action_report_training_certificate').report_action(self)

    def action_print_attendance_list(self):
        """ Esta função encontra a ação do relatório de lista de presença e a executa. """
        # CORREÇÃO AQUI: Trocamos o nome do módulo antigo pelo novo
        return self.env.ref('oea_training_management.action_report_training_attendance').report_action(self)

    def action_mark_as_done(self):
        """ Este método muda o status para 'Realizado' e dispara a criação do histórico. """
        if any(rec.state != 'scheduled' for rec in self):
            raise UserError("Apenas eventos com o status 'Agendado' podem ser marcados como 'Realizado'.")
        for record in self:
            record.state = 'done'
        return True