from odoo import models, fields, api
import pyodbc
from datetime import datetime

class LogisticaKPI(models.Model):
    _name = 'beeloo.logistica.kpi'
    _description = 'KPIs de Logística (TRT)'
    _order = 'data_entrada desc'

    # Campos para armazenar os dados do SQL Server
    id_externo = fields.Integer(string="ID Original", help="ID na tabela portaria do SQL Server")
    transportadora = fields.Char(string="Transportadora")
    placa = fields.Char(string="Placa Cavalo")
    
    # Datas Cruciais
    data_entrada = fields.Datetime(string="Chegada (Portaria)")
    inicio_operacao = fields.Datetime(string="Início Carregamento")
    fim_operacao = fields.Datetime(string="Fim Carregamento")
    data_saida = fields.Datetime(string="Saída")

    # Campos Calculados (KPIs)
    trt_horas = fields.Float(string="TRT Total (Horas)", compute="_compute_tempos", store=True)
    tempo_operacao_min = fields.Float(string="Tempo Operação (Min)", compute="_compute_tempos", store=True)

    @api.depends('data_entrada', 'data_saida', 'inicio_operacao', 'fim_operacao')
    def _compute_tempos(self):
        for rec in self:
            # 1. Calculo do TRT (Tempo total no pátio)
            if rec.data_entrada and rec.data_saida:
                delta = rec.data_saida - rec.data_entrada
                rec.trt_horas = delta.total_seconds() / 3600
            else:
                rec.trt_horas = 0.0

            # 2. Calculo da Operação (Eficiência da Empilhadeira)
            if rec.inicio_operacao and rec.fim_operacao:
                delta_op = rec.fim_operacao - rec.inicio_operacao
                rec.tempo_operacao_min = delta_op.total_seconds() / 60
            else:
                rec.tempo_operacao_min = 0.0

    # --- A MÁGICA: Conectar e Importar ---
    def action_sync_sql(self):
        # Configurações do seu Banco Legado
        server = '101.44.201.92'
        database = 'provisorio'
        username = 'provisorio1'
        password = 'Cassiano@1921'
        driver = '{ODBC Driver 18 for SQL Server}'
        
        conn_str = f'DRIVER={driver};SERVER={server};DATABASE={database};UID={username};PWD={password};TrustServerCertificate=yes;'
        
        try:
            conn = pyodbc.connect(conn_str)
            cursor = conn.cursor()
            
            # Query pegando as colunas que mapeamos (ajuste conforme necessidade)
            # Pegando apenas os últimos 100 registros para teste rápido
            query = """
                SELECT TOP 100 
                    cad_portaria, 
                    dt_transportador_nome, 
                    dt_transportador_cavalo, 
                    data_portaria, 
                    inicio_carregamento, 
                    termino_carregamento, 
                    saida_portaria
                FROM portaria
                WHERE data_portaria IS NOT NULL
                ORDER BY cad_portaria DESC
            """
            cursor.execute(query)
            resultados = cursor.fetchall()

            for row in resultados:
                # Verifica se já importamos esse registro para não duplicar
                existe = self.search([('id_externo', '=', row[0])])
                
                vals = {
                    'id_externo': row[0],
                    'transportadora': row[1] or 'Indefinido',
                    'placa': row[2],
                    'data_entrada': row[3],
                    'inicio_operacao': row[4],
                    'fim_operacao': row[5],
                    'data_saida': row[6],
                }

                if not existe:
                    self.create(vals)
                else:
                    existe.write(vals) # Atualiza caso tenha mudado algo lá

            conn.close()
            
            # Retorna uma notificação visual no Odoo
            return {
                'type': 'ir.actions.client',
                'tag': 'display_notification',
                'params': {
                    'title': 'Sucesso',
                    'message': 'Dados importados do SQL Server com sucesso!',
                    'type': 'success',
                    'sticky': False,
                }
            }

        except Exception as e:
            raise models.ValidationError(f"Erro na conexão SQL: {e}")