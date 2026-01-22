from odoo import models, fields, api
import logging
from odoo.exceptions import ValidationError

_logger = logging.getLogger(__name__)

class OeaPopDocument(models.Model):
    """
    Modelo para Procedimento Operacional Padrão (POP) com geração customizada de número sequencial.
    """
    _name = 'oea.pop.document'
    _description = 'POP - Procedimento Operacional Padrão'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _order = 'number desc'
    
    number = fields.Char(string='Número do POP', readonly=True, copy=False)
    name = fields.Char(string='Título do POP', required=False)
    description = fields.Text(string='Descrição')
    #requirement = fields.Char(string='Requisito OEA Atendido')
    requisito_oea_id = fields.Many2one('oea.requirement', string='Requisito OEA', ondelete='set null')
    version = fields.Char(string='Versão')
    create_date_custom = fields.Date(string='Data de Criação do POP')
    company_id = fields.Many2one('res.company', string='Empresa', required=True, default=lambda self: self.env.company)
    # Novo campo área substituindo department_id
    area = fields.Selection([
        ('ADM', 'Administrativo'),
        ('STI', 'Tecnologia da Informação'),
        ('OPE', 'Operacional'),
        ('SEG', 'Segurança'),
        ('RH', 'Recursos Humanos'),
    ], string='Área', required=True, default='ADM')
    
    # Manter department_id como opcional para referência, se necessário
    department_id = fields.Many2one('hr.department', string='Departamento')
    state = fields.Selection([
        ('draft', 'Rascunho'),
        ('in_progress', 'Em Andamento'),
        ('approved', 'Aprovado'),
    ], string='Status', default='draft', tracking=True)
    
    elaborator_id = fields.Many2one('hr.employee', string='Elaborador')
    homologator_id = fields.Many2one('hr.employee', string='Homologador')
    approver_id = fields.Many2one('hr.employee', string='Aprovador')
    attachment_id = fields.Binary(string='Anexo do POP', attachment=True)
    filename = fields.Char(string='Nome do Arquivo')
    instructed_employee_ids = fields.Many2many(
        'hr.employee',
        'oea_pop_employee_rel',
        'pop_id',
        'employee_id',
        string='Funcionários Instruídos'
    )
    
    _sql_constraints = [
        ('name_not_null', 'CHECK(name IS NOT NULL AND TRIM(name) != \'\')', 'O título do POP não pode ser vazio!'),
    ]

    @api.constrains('name')
    def _check_name_not_empty(self):
        for rec in self:
            if not rec.name or not rec.name.strip():
                raise ValidationError('O título do POP não pode ser vazio!')

    def _get_next_sequence(self, company_code, area_code):
        """Gera a próxima sequência manualmente"""
        # Busca o último POP criado com o mesmo padrão de empresa e área
        pattern = f"POP_{company_code}_{area_code}_"
        
        last_pop = self.search([
            ('number', 'like', pattern)
        ], order='number desc', limit=1)
        
        if last_pop and last_pop.number:
            # Extrai o número da sequência do último POP
            try:
                # Pega a parte após o último underscore
                last_sequence = last_pop.number.split('_')[-1]
                last_num = int(last_sequence)
                next_num = last_num + 1
                return str(next_num).zfill(4)
            except (ValueError, IndexError):
                # Se houver erro na conversão, começa do 0001
                return '0001'
        else:
            # Se não encontrou nenhum POP anterior, começa do 0001
            return '0001'

    @api.model
    def create(self, vals):
        # Busca empresa
        company = self.env['res.company'].browse(vals.get('company_id')) if vals.get('company_id') else self.env.company
        
        # Pega área selecionada
        area_code = vals.get('area', 'ADM')
        
        # Código da empresa com fallback
        company_code = company.code if company and company.code else 'XXX'
        
        if not company or not company.code:
            _logger.warning(f"Empresa sem código definido ao criar POP. Usando 'XXX'. Empresa: {company.name if company else 'None'} (ID: {company.id if company else 'None'})")
        
        # Gera número sequencial manual
        seq_num = self._get_next_sequence(company_code, area_code)
        
        # Gera o número do POP
        number = f"POP_{company_code}_{area_code}_{seq_num}"
        
        _logger.info(f"Gerando POP: Empresa={company.name if company else 'None'}, Código={company_code}, Área={area_code}, Seq={seq_num}, Número={number}")
        
        vals['number'] = number
        if not vals.get('create_date_custom'):
            vals['create_date_custom'] = fields.Date.context_today(self)
        return super(OeaPopDocument, self).create(vals)

# Extensão para adicionar código da empresa (mantém como estava)
class ResCompany(models.Model):
    _inherit = 'res.company'
    
    code = fields.Char(string='Código da Empresa')

# Não precisa mais da extensão do HrDepartment para código
# class HrDepartment(models.Model):
#     _inherit = 'hr.department'
#     
#     code = fields.Char(string='Código do Departamento')