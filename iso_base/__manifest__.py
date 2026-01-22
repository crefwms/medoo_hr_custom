# -*- coding: utf-8 -*-
{
    'name': 'Gestão ISO - Base (Hub)',
    'version': '18.0.1.0.0',
    'summary': 'Módulo base para o Sistema de Gestão Integrado de Normas ISO.',
    'description': """
        Este é o módulo Hub (base) que fornece as fundações para todo o sistema de gestão de certificações ISO.
        Ele inclui o cadastro de Normas, Requisitos e outros modelos centrais que serão utilizados pelos demais módulos do sistema (Não Conformidades, Auditorias, etc.).
    """,
    'category': 'Qualidade/Compliance',
    'author': 'Medoo',
    #'website': 'www.medoo.com.br', # Opcional
    'depends': [
        'base',
        'mail', # Dependência para o chatter e funcionalidades de mensagem
    ],
    'data': [
        'security/ir.model.access.csv',
        'views/iso_standard_views.xml',
        'views/iso_requirement_views.xml',
        'views/iso_menus.xml',
    ],
    'installable': True,
    'application': True, # Torna este módulo um aplicativo principal no menu do Odoo
    'auto_install': False,
    'license': 'LGPL-3',
}