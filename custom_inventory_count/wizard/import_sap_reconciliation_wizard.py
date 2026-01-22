# wizard/import_sap_reconciliation_wizard.py
import base64
import csv
from io import StringIO
from odoo import models, fields, api
from odoo.exceptions import UserError
import logging

_logger = logging.getLogger(__name__)

class ImportSapReconciliationWizard(models.TransientModel):
    _name = 'import.sap.reconciliation.wizard'
    _description = 'Assistente para Importar Relatório de Conciliação SAP'

    file = fields.Binary(string='Arquivo SAP (CSV)', required=True)
    filename = fields.Char(string='Nome do Arquivo')
    batch_id = fields.Many2one('inventory.batch', string='Lote de Inventário')

    def action_import_and_reconcile(self):
        self.ensure_one()
        if not self.file:
            raise UserError('Por favor, selecione um arquivo para importar.')

        # Decodifica e lê o arquivo CSV
        decoded_file = base64.b64decode(self.file).decode('utf-8')
        file_input = StringIO(decoded_file)
        reader = csv.DictReader(file_input, delimiter=';')

        analysis_lines = self.env['consolidated.analysis.line'].search([
            ('batch_id', '=', self.batch_id.id)
        ])
        analysis_map = {line.product_id.default_code: line for line in analysis_lines}
        
        # Pega a referência aos modelos que vamos usar
        product_obj = self.env['product.product']
        analysis_line_obj = self.env['consolidated.analysis.line']

        for row in reader:
            product_code = row.get('codigo')
            sap_qty_str = row.get('quantidade', '0')
            sap_qty = int(sap_qty_str) if sap_qty_str.isdigit() else 0

            # Se o produto do SAP já está na nossa análise, ATUALIZA
            if product_code in analysis_map:
                analysis_map[product_code].write({'qty_sap': sap_qty})
            # --- INÍCIO DA NOVA LÓGICA ---
            # Se não está, CRIA uma nova linha de análise para o "produto surpresa"
            else:
                product = product_obj.search([('default_code', '=', product_code)], limit=1)
                if product: # Só cria se o produto existir no Odoo
                    analysis_line_obj.create({
                        'batch_id': self.batch_id.id,
                        'product_id': product.id,
                        'total_expected_qty': 0, # Não era esperado pelo nosso WMS
                        'total_counted_qty': 0,    # Não foi contado fisicamente
                        'difference_qty': 0,
                        'qty_sap': sap_qty,        # Mas existe no SAP
                    })
            # --- FIM DA NOVA LÓGICA ---
        
        # A ORDEM FINAL: Recarrega a tela para mostrar os dados atualizados
        return {
            'type': 'ir.actions.client',
            'tag': 'reload',
        }