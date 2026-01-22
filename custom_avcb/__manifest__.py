# -*- coding: utf-8 -*-
{
    'name': 'Gestão de Conformidade AVCB (Base)',

    'summary': """
        Módulo central (Hub) para orquestrar a gestão de processos e documentos
        relacionados ao AVCB (Auto de Vistoria do Corpo de Bombeiros).""",

    'description': """
        Esta aplicação serve como o cérebro da plataforma de segurança,
        permitindo o gerenciamento de:
        - Processos de renovação do AVCB
        - Repositório central de Laudos e ARTs
        - Painel de controle com o status de conformidade dos sistemas.
    """,

    'author': "Medoo",
    #'website': "https://medoo.com.br",

    'category': 'Safety/Compliance',
    'version': '18.0.1.1.0', 
    'license': 'LGPL-3',

    'depends': [
        'base',
        'mail',
    ],

    'data': [
         'security/ir.model.access.csv',
         'views/avcb_views.xml',
        # 'views/avcb_processo_views.xml',
        # 'views/avcb_menus.xml',
    ],
    
    'installable': True,
    'application': True,
    'auto_install': False,
}