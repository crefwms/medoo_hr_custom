# -*- coding: utf-8 -*-
{
    'name': 'Gestão ISO - Controle de Documentos',
    'version': '18.0.1.0.0',
    'summary': 'Gestão do ciclo de vida de documentos controlados (POP, IT, Políticas).',
    'description': """
        Pilar 2 do Sistema de Gestão Integrado.
        Este módulo permite a criação, revisão, aprovação, distribuição
        e arquivamento de documentos controlados, com versionamento
        e rastreabilidade completa.
    """,
    'category': 'Qualidade/Compliance',
    #'website': 'medoo.com.br,
    'author': 'Medoo',
    'company': 'CR & F Consultoria',
    'maintainer': 'Medoo',
    'maintainer_email': 'cassiano@cref.com.br',
    'depends': [
        'mail',
        'iso_base', # Nossa fundação!
    ],
    'data': [
        'security/ir.model.access.csv',
        'data/iso_document_sequence.xml',
        'views/iso_document_views.xml',
        'views/iso_document_version_views.xml',
        'views/iso_document_menus.xml',
    ],
    'installable': True,
    'application': False,
    'license': 'LGPL-3',
}