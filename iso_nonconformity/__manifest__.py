# -*- coding: utf-8 -*-
{
    'name': 'Gestão ISO - Não Conformidades',
    'version': '18.0.1.0.0',
    'summary': 'Módulo para gestão de Não Conformidades e Ações Corretivas (CAPA).',
    'description': """
        Este módulo permite o registro, tratamento e acompanhamento de Não Conformidades
        detectadas no Sistema de Gestão. Ele se integra ao módulo Base para vincular
        cada NC a requisitos específicos das normas ISO.
    """,
    'category': 'Qualidade/Compliance',
    'author': 'Seu Nome ou Nome da Empresa',
    'depends': [
        'mail',
        'iso_base'
    ],
    'data': [
        'security/security.xml',
        'data/iso_nonconformity_sequence.xml',
        'views/iso_nonconformity_views.xml',
        #'static/src/css/ultrawide_fix.css',
        'views/iso_corrective_action_views.xml',
        'views/iso_nonconformity_menus.xml',
    ],
    'installable': True,
    'application': False,
    'auto_install': False,
    'license': 'LGPL-3',
}