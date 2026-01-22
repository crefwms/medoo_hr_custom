# -*- coding: utf-8 -*-
{
    'name': 'Boletim de Ocorrências',
    'version': '18.0',
    'summary': 'Gestão de Boletins de Ocorrência para conformidade OEA.',
    'description': """
        Este módulo permite o registro e acompanhamento de boletins de ocorrência
        relacionados a avarias, sinistros, acidentes e outros eventos relevantes
        para a certificação OEA no Centro de Distribuição.
    """,
    'category': 'OEA',
    'author': 'Medoo',
    'company': 'C R & F Serviços',
    'maintainer': 'Medoo',
    'website': '', # Pode adicionar um site se tiver
        "images": [
        "static/description/ico_medoo_1.jpg",
    ],
    'depends': [
        'base',
        'mail', # Para o chatter e histórico de alterações
        'stock', # Para buscar produtos
        'hr',    # Para buscar funcionários
    ],
    'data': [
        'security/ir.model.access.csv',
        'data/oea_boletim_sequence.xml',
        'views/oea_boletim_views.xml',
        'views/oea_boletim_retrabalho_views.xml', # Se for ter uma view separada, senão incorporar no boletim
        'views/oea_boletim_menus.xml',
        #'report/oea_baseboard_report.xml', #atualizando, pois ainda não está pronta
        'report/oea_boletim_report.xml',
        'report/oea_boletim_templates.xml',
    ],
    'installable': True,
    'application': True,
    'auto_install': False,
    'license': 'LGPL-3', # Ou outra licença que preferir
}