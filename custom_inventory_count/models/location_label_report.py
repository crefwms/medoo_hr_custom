# -*- coding: utf-8 -*-
from odoo import models, api
from itertools import groupby
from operator import itemgetter

class LocationLabelReport(models.AbstractModel):
    _name = 'report.custom_inventory_count.report_location_label_template'
    _description = 'Report Helper for Location Labels'

    @api.model
    def _get_report_values(self, docids, data=None):
        docs = self.env['snapshot.line'].browse(docids)
        lines_data = []
        for doc in docs:
            reason_display = dict(doc._fields['reason'].selection).get(doc.reason, '')
            lines_data.append({
                'location_id': doc.location_id.id,
                'location_name': doc.location_id.name,
                'product_display_name': doc.product_id.display_name,
                'product_sku': doc.product_id.default_code, # <-- ADICIONADO DE VOLTA
                'production_date': doc.production_date,
                'unit_qty': doc.total_quantity,
                'pallet_qty': doc.pallet_qty,
                'rnc': doc.rnc_number or '',
                'reason': reason_display,
                'lock_status': doc.lock_status,
            })

        # Agruparemos pelo nome de exibição para manter a consistência com o que é mostrado
        lines_data.sort(key=itemgetter('location_id', 'product_display_name'))
        labels_data = []
        for (location_id, product_display_name), group in groupby(lines_data, key=itemgetter('location_id', 'product_display_name')):
            group_lines = list(group)
            first_line = group_lines[0]
            
            total_pallets = sum(line['pallet_qty'] for line in group_lines)
            total_units = sum(line['unit_qty'] for line in group_lines)
            final_status = 'bloqueado' if any(line['lock_status'] == 'bloqueado' for line in group_lines) else 'livre'
            
            labels_data.append({
                'location_name': first_line['location_name'],
                'product_display_name': first_line['product_display_name'],
                'product_sku': first_line['product_sku'], # <-- ADICIONADO DE VOLTA
                'total_pallets': total_pallets,
                'total_units': total_units,
                'rnc': first_line['rnc'],
                'reason': first_line['reason'],
                'status': final_status,
                'production_lines': [{'date': l['production_date'], 'qty': l['unit_qty']} for l in group_lines]
            })

        return {
            'doc_ids': docids,
            'docs': docs,
            'labels': labels_data,
        }