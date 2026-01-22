# wizard/import_count_lines_wizard.py
import base64
import csv
from io import StringIO
from odoo import models, fields, api
from odoo.exceptions import UserError
import logging

_logger = logging.getLogger(__name__)

class ImportCountLinesWizard(models.TransientModel):
    _name = 'import.count.lines.wizard'
    _description = 'Assistente para Importar Linhas de Contagem'

    file = fields.Binary(string='Arquivo CSV', required=True)
    filename = fields.Char(string='Nome do Arquivo')
    session_id = fields.Many2one('inventory.count.session')

    def action_import_file(self):
        self.ensure_one()
        _logger.info("--- WIZARD DE IMPORTAÇÃO (v.Engenheiro): INICIADO ---")
        if not self.file:
            raise UserError('Por favor, selecione um arquivo para importar.')

        lines_to_create = []
        product_obj = self.env['product.product']
        location_obj = self.env['stock.location']

        try:
            # ... (código de leitura do arquivo, sem alterações) ...
            decoded_file = base64.b64decode(self.file).decode('utf-8')
            file_input = StringIO(decoded_file)
            dialect = csv.Sniffer().sniff(file_input.read(1024))
            file_input.seek(0)
            reader = csv.DictReader(file_input, dialect=dialect)
        except Exception as e:
            raise UserError(f"Não foi possível ler o arquivo. Erro: {e}")

        for row in reader:
            cleaned_row = {key.strip().lower(): value.strip() for key, value in row.items()}
            
            location_name = cleaned_row.get('endereco')
            product_code = cleaned_row.get('codigoproduto')
            expected_pallets_str = cleaned_row.get('qtdpaletesesperada') or cleaned_row.get('qtdesperada', '0')

            if not location_name or not product_code:
                continue

            # --- A NOVA LÓGICA DE ENGENHARIA ---
            # 1. Tenta encontrar o local
            location = location_obj.search([('name', '=', location_name.strip())], limit=1)
            # 2. Se não encontrar, CRIA O NOVO LOCAL!
            if not location:
                _logger.info(f"Endereço '{location_name}' não encontrado. CRIANDO NOVO LOCAL...")
                location = location_obj.create({
                    'name': location_name.strip(),
                    'usage': 'internal', # Define que é um local de estoque interno
                })
            # --- FIM DA NOVA LÓGICA ---
            
            product = product_obj.search([('default_code', '=', product_code.strip())], limit=1)
            if not product:
                _logger.warning(f"AVISO: Produto '{product_code}' não encontrado. Pulando linha.")
                continue
            
            pallets = int(expected_pallets_str) if expected_pallets_str.isdigit() else 0

            lines_to_create.append({
                'session_id': self.session_id.id,
                'location_id': location.id,
                'product_id': product.id,
                'expected_pallet_qty': pallets,
                'expected_fraction_qty': 0,
            })
        
        _logger.info(f"Processo finalizado. {len(lines_to_create)} linhas serão criadas.")
        if lines_to_create:
            self.env['inventory.count.line'].create(lines_to_create)
        
        return {'type': 'ir.actions.act_window_close'}
