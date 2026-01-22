from odoo import models, fields, api

class LogisticsOperation(models.Model):
    _name = 'logistics.operation'
    _description = 'Operação Logística do Centro de Distribuição'

    name = fields.Char(string='Referência', required=True, copy=False, readonly=True, default='Novo')
    partner_id = fields.Many2one('res.partner', string='Transportadora', required=True)
    vehicle_plate = fields.Char(string='Placa do Veículo', required=True)
    driver_name = fields.Char(string='Nome do Motorista')

    scheduled_datetime = fields.Datetime(string='Data/Hora Agendada', required=True)
    arrival_datetime = fields.Datetime(string='Data/Hora de Chegada', readonly=True)
    departure_datetime = fields.Datetime(string='Data/Hora de Saída', readonly=True)

    operation_type = fields.Selection([
        ('loading', 'Carga'),
        ('unloading', 'Descarga'),
        ('return', 'Devolução')
    ], string='Tipo de Operação', required=True)

    # Poderíamos ter um modelo para as docas também: fields.Many2one('logistics.dock', string='Doca')
    dock_number = fields.Char(string='Número da Doca')

    state = fields.Selection([
        ('scheduled', 'Agendado'),
        ('in_progress', 'Em Progresso'),
        ('done', 'Concluído'),
        ('cancelled', 'Cancelado')
    ], string='Status', default='scheduled', tracking=True)

    # Campo para gerar uma sequência única para a referência (ex: OPE/0001)
    @api.model
    def create(self, vals):
        if vals.get('name', 'Novo') == 'Novo':
            vals['name'] = self.env['ir.sequence'].next_by_code('logistics.operation.sequence') or 'Novo'
        result = super(LogisticsOperation, self).create(vals)
        return result

    # MÉTODOS DOS BOTÕES
    def action_start_progress(self):
        for rec in self:
            # Define o status como 'Em Progresso'
            # e registra a data/hora de chegada como o momento atual
            rec.state = 'in_progress'
            rec.arrival_datetime = fields.Datetime.now()

    def action_done(self):
        for rec in self:
            # Define o status como 'Concluído'
            # e registra a data/hora de saída como o momento atual
            rec.state = 'done'
            rec.departure_datetime = fields.Datetime.now()

    def action_cancel(self):
        for rec in self:
            # Define o status como 'Cancelado'
            rec.state = 'cancelled'