# -*- coding: utf-8 -*-
{
    'name': 'Contagem de Inventário Customizada',
    'version': '18.0.1.8.0',
    'summary': 'Módulo para realizar contagens de inventário de forma desconectada e comparar com o estoque esperado.',
    'author': 'Medoo',
    'category': 'Inventory/Inventory',
    'license': 'LGPL-3',
    'depends': ['base','stock','mrp','mail','product'],
    'data': [
    # 1º - Segurança (sempre primeiro)
    'security/inventory_security.xml',
    'security/ir.model.access.csv',


    # 2º - Dados Iniciais
    'data/stock_location_data.xml',

    # 3º - Relatórios
    'report/inventory_batch_report.xml',
    'report/paperformat.xml',
    'report/location_label_reports.xml',

    # 4º - Visões Base (criam as telas principais e as ações)
    'views/stock_location_views.xml',
    'views/product_views.xml',
    'views/stock_warehouse_views.xml',
    'views/warehouse_capacity_views.xml',
    'views/global_kpi_dashboard_views.xml',
    'views/inventory_batch_views.xml',

    # 5º - Telas Finais e Menus (usam as ações criadas acima)
    # Este arquivo CRIA o menu pai 'menu_inventory_count_root'
    'views/inventory_count_views.xml',
    # Estes arquivos USAM o menu pai, então devem vir DEPOIS
    'views/consolidated_analysis_views.xml',
    'views/conferente_views.xml',
    'views/snapshot_line_views.xml',

    # 6º - Wizards (geralmente por último)
    'views/import_count_lines_wizard_views.xml',
    'views/add_item_wizard_views.xml',
    'views/import_snapshot_wizard_views.xml',
],
    'installable': True,
    'application': True,
    'auto_install': False,
}