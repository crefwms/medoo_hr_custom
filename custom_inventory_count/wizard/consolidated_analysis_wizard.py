# wizard/consolidated_analysis_wizard.py
from odoo import models, fields, api

class ConsolidatedAnalysisWizard(models.TransientModel):
    _name = 'consolidated.analysis.wizard'
    _description = 'Assistente para Gerar Análise Consolidada'

    # O assistente agora pede um LOTE, não mais uma sessão
    batch_id = fields.Many2one(
        'inventory.batch', 
        string='Lote de Inventário', 
        required=True,
        domain="[('state', '=', 'done')]" # Sugestão: talvez analisar apenas lotes concluídos
    )

    def action_generate_analysis(self):
        """Gera a análise consolidada para um LOTE inteiro."""
        self.ensure_one()
        
        # Apaga análises antigas para este lote
        self.env['consolidated.analysis.line'].search([('batch_id', '=', self.batch_id.id)]).unlink()

        # A busca agora é em todas as linhas de todas as sessões dentro do lote
        read_group_results = self.env['inventory.count.line'].read_group(
            [('session_id.batch_id', '=', self.batch_id.id)],
            fields=['expected_total_units', 'total_counted_units'],
            groupby=['product_id']
        )

        analysis_lines_to_create = []
        for result in read_group_results:
            expected = result['expected_total_units']
            counted = result['total_counted_units']
            analysis_lines_to_create.append({
                'product_id': result['product_id'][0],
                'batch_id': self.batch_id.id,
                'total_expected_qty': expected,
                'total_counted_qty': counted,
                'difference_qty': counted - expected,
                'qty_sap': 0, # Inicia com 0, será preenchido depois
            })

        if analysis_lines_to_create:
            self.env['consolidated.analysis.line'].create(analysis_lines_to_create)

        # Retorna a ação para abrir a lista de resultados
        return {
            'name': f'Análise Consolidada para {self.batch_id.name}',
            'type': 'ir.actions.act_window',
            'res_model': 'consolidated.analysis.line',
            'view_mode': 'list,form',
            'domain': [('batch_id', '=', self.batch_id.id)],
        }