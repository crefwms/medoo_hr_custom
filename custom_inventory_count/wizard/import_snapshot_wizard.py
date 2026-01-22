# wizard/import_snapshot_wizard.py
# -*- coding: utf-8 -*-
import base64
import pandas as pd
from io import BytesIO
from odoo import models, fields, api, _
from odoo.exceptions import UserError
import logging

_logger = logging.getLogger(__name__)

class ImportSnapshotWizard(models.TransientModel):
    _name = 'custom_inventory_count.import_snapshot_wizard'
    _description = 'Wizard para Importar Posição de Estoque da Planilha'

    file_data = fields.Binary(
        string='Arquivo da Planilha (.xlsx)', 
        required=True
    )

    clear_existing_data = fields.Boolean(
        string='Limpar dados existentes antes de importar?',
        default=True,
        help="Se marcado, todos os registros de posição de estoque atuais serão apagados antes da nova importação."
    )

    def action_import_snapshot(self):
        """
        Função principal que será executada quando o botão 'Importar' for clicado.
        Agora lê as colunas 'Área' e 'Endereço' da planilha.
        """
        _logger.info("Iniciando a importação da Posição de Estoque...")
        if not self.file_data:
            raise UserError(_("Nenhum arquivo selecionado. Por favor, carregue uma planilha."))

        try:
            # dtype=str garante que colunas como Endereço não sejam lidas como números
            df = pd.read_excel(BytesIO(base64.b64decode(self.file_data)), dtype=str)
        except Exception as e:
            raise UserError(_("Ocorreu um erro ao ler o arquivo. Verifique se é uma planilha Excel válida. Erro: %s") % e)

        if self.clear_existing_data:
            self.env['custom_inventory_count.snapshot_line'].search([]).unlink()
            _logger.info("Dados de snapshot existentes foram apagados.")

        expected_columns = [
            'Área', 'Endereço', 'SKU', 'Lote', 'Qtd. Paletes', 'Qtd. Fração',
            'Data Produção', 'Status Qualidade', 'Motivo', 'Status Bloqueio',
            'Nº RNC', 'Observações', 'Envio HNK'
        ]
        if not all(col in df.columns for col in expected_columns):
            raise UserError(_(f"A planilha deve conter as seguintes colunas: {', '.join(expected_columns)}"))

        snapshot_line_model = self.env['custom_inventory_count.snapshot_line']
        product_model = self.env['product.product']
        location_model = self.env['stock.location']

        unfound_locations = []

        for index, row in df.iterrows():
            # Pula a linha se o SKU estiver vazio
            if not pd.notna(row['SKU']) or not str(row['SKU']).strip():
                continue

            product = product_model.search([('sku', '=', str(row['SKU']).strip())], limit=1)
            if not product:
                continue # Pula se não encontrar o produto

            # LÓGICA DE BUSCA DE ENDEREÇO BASEADA NA SUA IDEIA
            area_name = str(row.get('Área', '')).strip()
            street_name = str(row.get('Endereço', '')).strip()

            if not area_name or not street_name:
                continue # Pula se área ou endereço estiverem vazios

            full_location_name = f"{area_name}/{street_name}"

            location = location_model.search([('name', '=', full_location_name)], limit=1)

            if not location:
                if full_location_name not in unfound_locations:
                    unfound_locations.append(full_location_name)
                continue

            vals = {
                'product_id': product.id,
                'location_id': location.id,
                'lot_name': row.get('Lote'),
                'pallet_qty': row.get('Qtd. Paletes'),
                'fraction_qty': row.get('Qtd. Fração'),
                'production_date': pd.to_datetime(row.get('Data Produção')) if pd.notna(row.get('Data Produção')) else None,
                'quality_status': self._map_quality_status(row.get('Status Qualidade')),
                'reason': self._map_reason(row.get('Motivo')),
                'lock_status': 'bloqueado' if str(row.get('Status Bloqueio', '')).strip().upper() == 'BLOQUEADO' else 'livre',
                'rnc_number': row.get('Nº RNC'),
                'notes': row.get('Observações'),
                'hnk_shipping_date': pd.to_datetime(row.get('Envio HNK')) if pd.notna(row.get('Envio HNK')) else None,
            }

            snapshot_line_model.create(vals)

        _logger.info(f"Importação processada. {len(unfound_locations)} endereços não encontrados.")

        if unfound_locations:
            error_message = _("Importação concluída, mas os seguintes endereços não foram encontrados e suas linhas foram ignoradas:\n\n")
            error_message += "\n".join(f"- {loc}" for loc in unfound_locations[:10])
            if len(unfound_locations) > 10:
                error_message += _("\n\n... e mais %s outros.") % (len(unfound_locations) - 10)

            return {
                'type': 'ir.actions.client',
                'tag': 'display_notification',
                'params': {
                    'title': _('Importação Concluída com Avisos'),
                    'message': error_message,
                    'type': 'warning',
                    'sticky': True,
                }
            }

        return {
            'type': 'ir.actions.client',
            'tag': 'display_notification',
            'params': {
                'title': _('Importação Concluída'),
                'message': _('Todos os dados da posição de estoque foram importados com sucesso.'),
                'type': 'success',
                'sticky': False,
            }
        }

    def _map_quality_status(self, status_from_sheet):
        if not pd.notna(status_from_sheet): return False
        status_from_sheet = str(status_from_sheet)
        mapping = {
            'descarte': 'descarte',
            'estoque': 'estoque',
            'restrição': 'restricao',
            'restricao': 'restricao',
            'bloqueado': 'bloqueado_cq',
        }
        return mapping.get(status_from_sheet.lower().strip(), False)

    def _map_reason(self, reason_from_sheet):
        if not pd.notna(reason_from_sheet): return False
        reason_from_sheet = str(reason_from_sheet)
        mapping = {
            'scrap': 'scrap',
            'veto': 'veto',
            'cq': 'cq',
            'filial': 'filial',
        }
        return mapping.get(reason_from_sheet.lower().strip(), False)