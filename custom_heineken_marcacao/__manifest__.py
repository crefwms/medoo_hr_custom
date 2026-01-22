# -*- coding: utf-8 -*-
{
    'name': "Heineken - Módulo de Marcação Logística",
    'summary': """
        Módulo para controle de marcações de veículos na portaria para operações de inbound e outbound.
    """,
    'description': """
        Este módulo gerencia o processo de marcação de veículos, cadastro de motoristas e veículos,
        tipos de operação, troca de NF e status de rastreabilidade para otimizar o fluxo logístico
        da Heineken.
    """,
    'author': "Medoo",
    #'website': "http://www.suaempresa.com.br",
    'category': 'Operations/Logistics',
    'version': '1.0',
    'depends': [
        'base',      
        'contacts',
        'stock',
        'mail',
        # 'hr',
    ],
    'data': [
        'security/ir.model.access.csv',
        'data/marcacao_sequence.xml',
        'data/res_partner_data.xml',
        'reports/marcacao_report.xml',
        'views/marcacao_views.xml',
        'views/marcacao_menus.xml',
        
    ],
    'installable': True,
    'application': True,
    'auto_install': False,
    'license': 'LGPL-3',
}