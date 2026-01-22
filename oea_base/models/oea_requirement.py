from odoo import models, fields, api

class OeaRequirement(models.Model):
    _name = 'oea.requirement'
    _description = 'Requisitos OEA'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _order = 'name'

    item = fields.Integer(string='Capítulo', required=True, help='Número do Capítulo do Requisito OEA')
    name = fields.Char(string='Item', required=True, help='Número do Item do Requisito OEA')
    title = fields.Char(string='Título', required=True, help='Título do Requisito OEA')
    requirements = fields.Text(string='Requisitos', required=True)
    description = fields.Text(string='Guia Implementação')
    responsavel_id = fields.Many2one('res.users', string='Responsável pelo requisito', tracking=True)
    data_ultima_analise = fields.Date(string='Data da Última Análise', tracking=True)
    category = fields.Selection([
        ('geral', 'Critério Geral'),
        ('seguranca', 'Critério OEA-Segurança'),
        ('conformidade', 'Critério OEA-Conformidade')
    ], string='Categoria', required=True)
    obligatory = fields.Boolean(string='Obrigatório?', default=True)
    intervenients = fields.Char(string='Intervenientes')
    checklist_ids = fields.One2many('oea.audit_checklist', 'requirement_id', string='Checklists de Auditoria')
    status = fields.Selection([
        ('draft', 'Rascunho'),
        ('in_progress', 'Em Processo'),
        ('on_hold', 'Parado'),
        ('approved', 'Aprovado'),
    ], string='Status da Certificação', default='draft')

    # Campo computado para contar POPs - SEM relacionamento One2many
    pop_count = fields.Integer(
        string='Qtd. de POPs', 
        compute='_compute_pop_count'
    )

    def _compute_pop_count(self):
        """Computa a quantidade de POPs vinculados a este requisito"""
        for record in self:
            # Verifica se o modelo existe antes de tentar usar
            if 'oea.pop.document' in self.env:
                pop_count = self.env['oea.pop.document'].search_count([
                    ('requisito_oea_id', '=', record.id)
                ])
                record.pop_count = pop_count
            else:
                record.pop_count = 0

    def action_view_pops(self):
        """Ação para visualizar POPs relacionados"""
        # Verifica se o modelo existe
        if 'oea.pop.document' not in self.env:
            return {
                'type': 'ir.actions.client',
                'tag': 'display_notification',
                'params': {
                    'title': 'Aviso',
                    'message': 'Módulo OEA POP não está instalado.',
                    'type': 'warning',
                }
            }

        return {
            'name': f'POPs - {self.name}',
            'type': 'ir.actions.act_window',
            'res_model': 'oea.pop.document',
            'view_mode': 'list,form',
            'domain': [('requisito_oea_id', '=', self.id)],
            'context': {'default_requisito_oea_id': self.id},
        }