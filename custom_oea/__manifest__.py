# -*- coding: utf-8 -*-
{
    'name': 'Gestão de Certificação OEA',
    'version': '18.0.1.0.0',
    'summary': 'Módulo para implementação e controle da Certificação OEA.',
    'description': """
        Centraliza e gerencia todos os requisitos, planos de ação,
        riscos e auditorias relacionados à Certificação de Operador
        Econômico Autorizado (OEA).
    """,
    'author': 'Medoo',
    'maintainer': 'Medoo',
    'company': 'CR & F',
    #'website': 'https://www.seusite.com',
    'category': 'Certificações',
    'license': 'LGPL-3',
    'depends': ['base', 'mail'],
    'data': [
        # Ordem de carregamento: segurança, depois dados, depois visões
        'security/ir.model.access.csv',
        'data/ir_sequence.xml',
        'data/oea_dashboard_data.xml',
        'report/pop_report_templates.xml',
        'views/pop_document_views.xml',
        'views/pop_category_views.xml',
        'views/pop_document_type_views.xml',
        'views/oea_requirement_views.xml',
        'views/oea_action_plan_views.xml',
        'views/oea_risk_views.xml',
        'views/oea_risk_views.xml',
        'views/oea_audit_views.xml',
        'views/oea_dashboard_views.xml',
        # 'views/oea_menus.xml',# Deixaremos comentado por enquanto
    ],
    'assets': {
        'web.assets_backend': [
        ],
    },
    'installable': True,
    'application': True,
    'auto_install': False,
}