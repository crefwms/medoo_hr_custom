# -*- coding: utf-8 -*-
{
    'name': 'Verificador de Shelf Life',
    'version': '18.0.1.0.0',
    'summary': 'Ferramenta para consultar a validade de estoque para clientes.',
    'author': 'Medoo',
    'category': 'Inventory/Inventory',
    'depends': [
        'stock',
        'product',
        'custom_inventory_count', # Dependência do seu módulo original
    ],
    'data': [
        'security/security.xml',
        'security/ir.model.access.csv',
        'data/ir_sequence_data.xml',
        'views/shelf_life_views.xml',
        'report/shelf_life_report_actions.xml',
        'report/shelf_life_report_templates.xml',
    ],
    'installable': True,
    'application': True,
    'license': 'LGPL-3',
}