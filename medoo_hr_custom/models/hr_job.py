from odoo import fields, models, api

class HrJob(models.Model):
    _inherit = 'hr.job' # Estende o modelo hr.job existente

    #x_is_sensitive_position = fields.Boolean(string="Cargo Sensível OEA",
    #                                         help="Marque se este cargo é considerado sensível para a Certificação OEA.")
    x_is_sensitive_position = fields.Boolean(
        string="Cargo Sensível OEA",
        help="Marque se este cargo é considerado sensível para a Certificação OEA. (Calculado Automaticamente)",
        compute='_compute_sensitivity_level', # COMPUTADO
        store=True # ARMAZENADO NO BANCO DE DADOS
    )

    
    x_sensitive_description = fields.Char(string="Motivo Sensibilidade",
                                          help="Descreva o motivo pelo qual este cargo é sensível (ex: lida com carga, lacres).")
    
    # NOVOS CAMPOS PARA VALORAÇÃO DA MATRIZ
    x_area_atuacao = fields.Selection([
        ('aduana', 'Aduana (50)'),
        ('fiscal', 'Fiscal (40)'),
        ('ti', 'TI (40)'),
        ('logistica', 'Logística (30)'),
        ('financeira', 'Financeira (20)'),
        ('rh', 'RH (20)'),
        ('patrimonial', 'Patrimonial (20)'),
        ('comercial', 'Comercial (10)'),
        ('qualidade', 'Qualidade (10)'),
        ('gerencia_diretoria', 'Gerência/Diretoria (50)'),
        ('outros', 'Outros (0)'),
    ], string="Área de Atuação", default='outros', required=True) # Adicionado required=True para garantir preenchimento

    x_acesso_carga = fields.Selection([
        ('total', 'Total (40)'),
        ('parcial', 'Parcial (20)'),
        ('minima', 'Mínima (10)'),
        ('sem_acesso', 'Sem Acesso (0)'),
    ], string="Acesso à Carga", default='sem_acesso', required=True)

    x_acesso_documentacao = fields.Selection([
        ('total', 'Total (30)'),
        ('parcial', 'Parcial (20)'),
        ('minima', 'Mínima (10)'),
        ('sem_acesso', 'Sem Acesso (0)'),
    ], string="Acesso à Documentação", default='sem_acesso', required=True)

    x_acesso_ti_sistemas = fields.Selection([
        ('total', 'Total (30)'),
        ('parcial', 'Parcial (20)'),
        ('minima', 'Mínima (10)'),
        ('sem_acesso', 'Sem Acesso (0)'),
    ], string="Acesso à TI (Sistemas Críticos)", default='sem_acesso', required=True)

    x_acesso_area_restrita = fields.Selection([
        ('total', 'Total (30)'),
        ('parcial', 'Parcial (20)'),
        ('minima', 'Mínima (10)'),
        ('sem_acesso', 'Sem Acesso (0)'),
    ], string="Acesso à Área Restrita", default='sem_acesso', required=True)

    x_total_pontos_sensibilidade = fields.Integer(
        string="Total de Pontos de Sensibilidade",
        compute='_compute_sensitivity_level', # COMPUTADO
        store=True # ARMAZENADO NO BANCO DE DADOS
    )
    x_classificacao_final_sensibilidade = fields.Selection([
        ('critico', 'Crítico'),
        ('alto', 'Alto'),
        ('moderado', 'Moderado'),
        ('baixo', 'Baixo'),
    ],
        string="Classificação Final Sensibilidade",
        compute='_compute_sensitivity_level', # COMPUTADO
        store=True # ARMAZENADO NO BANCO DE DADOS
    )

    @api.depends('x_area_atuacao', 'x_acesso_carga', 'x_acesso_documentacao', 'x_acesso_ti_sistemas', 'x_acesso_area_restrita')
    def _compute_sensitivity_level(self):
        valoration_map = { # Mapeamento dos valores da sua planilha
            'x_area_atuacao': {
                'aduana': 50, 'fiscal': 40, 'ti': 40, 'logistica': 30, 'financeira': 20,
                'rh': 20, 'patrimonial': 20, 'comercial': 10, 'qualidade': 10,
                'gerencia_diretoria': 50, 'outros': 0,
            },
            'x_acesso_carga': {
                'total': 40, 'parcial': 20, 'minima':10, 'sem_acesso': 0,
            },
            'x_acesso_documentacao': {
                'total': 30, 'parcial': 20, 'minima':10, 'sem_acesso': 0,
            },
            'x_acesso_ti_sistemas': {
                'total': 30, 'parcial': 20,'minima':10,  'sem_acesso': 0,
            },
            'x_acesso_area_restrita': {
                'total': 30, 'parcial': 20,'minima':10, 'sem_acesso': 0,
            },
        }

        for job in self:
            total_points = 0
            for field_name in valoration_map:
                selection_value = getattr(job, field_name)
                # Use .get(selection_value, 0) para evitar KeyError se o valor não estiver no mapa (caso padrão)
                total_points += valoration_map[field_name].get(selection_value, 0)

            job.x_total_pontos_sensibilidade = total_points

            if total_points >= 100:
                job.x_classificacao_final_sensibilidade = 'critico'
                job.x_is_sensitive_position = True
            elif total_points >= 60:
                job.x_classificacao_final_sensibilidade = 'alto'
                job.x_is_sensitive_position = True
            elif total_points >= 40:
                job.x_classificacao_final_sensibilidade = 'moderado'
                job.x_is_sensitive_position = True    
            else: # total_points < 40
                job.x_classificacao_final_sensibilidade = 'baixo'
                job.x_is_sensitive_position = False # Agora é desmarcado automaticamente