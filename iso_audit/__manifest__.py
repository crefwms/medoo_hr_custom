# -*- coding: utf-8 -*-
{
    'name': 'Gestão ISO - Auditorias',
    'version': '1.0',
    'summary': 'Planejamento, execução e registro de auditorias internas e externas.',
    'description': """
        Pilar 3 do Sistema de Gestão Integrado.
        Este módulo permite o gerenciamento completo do processo de auditoria,
        desde o planejamento anual até o registro de constatações e a
        criação de não conformidades.
    """,
    'category': 'Qualidade/Compliance',
    'website': 'https://medoo.com.br',
    'author': 'Medoo',
    'company': 'CR & F Consultoria',
    'maintainer': 'Medoo',
    #'maintainer_email': 'cassiano@cref.com.br',
    'depends': [
        'mail',
        'iso_base',
        'iso_nonconformity', # Dependência crucial para a integração!
    ],
    'data': [
        'security/ir.model.access.csv',
        'views/iso_audit_plan_views.xml',
        'views/iso_audit_views.xml',
        'views/iso_audit_menus.xml',
    ],
    'installable': True,
    'application': False,
    'license': 'LGPL-3',
}