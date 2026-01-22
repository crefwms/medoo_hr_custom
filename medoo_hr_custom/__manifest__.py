{
    'name': "Medoo HR Customizations",
    'summary': "Módulos de customização de RH atendendo a certificação OEA",
    'description': """
        Customizações específicas para o módulo de Recursos Humanos do Odoo 18
        para atender aos requisitos da Certificação OEA.
    """,
    'author': "Medoo",
    'company':"CR & F",
    'maintainer': "Medoo",
    'website': "http://appcontrol.medoo.com.br",
    'category': 'Human Resources',
    'version': '18.1.0.0.0',
    'depends': ['hr', 'hr_recruitment'],
    'data': [
        'security/ir.model.access.csv',
        'views/hr_job_views.xml',
        'views/hr_employee_views.xml',
        'views/hr_applicant_views.xml',
        'views/res_partner_views.xml',
        'views/medoo_oea_complaint_views.xml',
        'views/hr_integration_views.xml',
    ],

    'license': 'LGPL-3',
    'installable': True,
    'application': False,
    'auto_install': False,
}