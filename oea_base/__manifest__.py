{
    'name': 'OEA BASE',
    'version': '1.0.0',
    'category': 'OEA',
    'author': 'Medoo',
    'summary': 'Módulo que dará suporte para atividades OEA',
    'description': 'Módulo Base para Certificação OEA',
    'company': 'C R & F Consultoria',
    'maintainer': 'Medoo',
    'depends':['base', 'mail', 'hr'],
    'category': 'OEA',
    'license': 'LGPL-3',
    'website': 'https://www.medoo.com.br',
    'data':[
        'security/ir.model.access.csv',
        'views/oea_base_views.xml',
        'views/oea_requirement_views.xml',
        'views/oea_audit_checklist_views.xml',
    ],
    'assets': {
        'web.assets_backend': [
            'oea_base/static/src/css/oea_form_centered.css',
        ],
    },
    'installable': True,
    'application': True,
}