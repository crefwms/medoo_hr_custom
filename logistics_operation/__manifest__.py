# -*- coding: utf-8 -*-
{
    'name': "Módulo de Marcação Logística",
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
    'version': '18.0.1.1.0',
    'depends': [
        'base',      
        'contacts',
        'stock',
        'mail',
        'hr',
    ],
    'data': [
        'security/ir.model.access.csv',
        'data/sequence.xml',
        'views/logistics_operation_views.xml',
    ],
    'installable': True,
    'application': True,
    'auto_install': False,
    'license': 'LGPL-3',
}