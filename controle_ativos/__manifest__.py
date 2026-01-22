# -*- coding: utf-8 -*-
{
    'name': "Controle ativos",

    'summary': "Módulo responsável pela gestão dos Ativos ",

    'description': """
    Este módulo tem como função, suportar equipe na gestão de ativos da empresa seguindo normas e práticas OEA
    """,
    'author': "Medoo",
    'website': "https://www.yourcompany.com",
    'license': 'LGPL-3',
    # Categories can be used to filter modules in modules listing
    # Check https://github.com/odoo/odoo/blob/15.0/odoo/addons/base/data/ir_module_category_data.xml
    # for the full list
    'category': 'OEA',
    'version': '1.0',

    # any module necessary for this one to work correctly
    'depends': ['base', 'mail', 'hr'],

    # always loaded
    'data': [
        'security/ir.model.access.csv',
        'views/ativo_views.xml',
        'reports/ativo_report_templates.xml',
        #'views/templates.xml',
    ],
    # only loaded in demonstration mode
    'demo': [
        'demo/demo.xml',
    ],
}

