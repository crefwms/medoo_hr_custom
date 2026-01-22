{
    'name': "Meu Diário de Viagem do Maluco",
    'version': '1.0',
    'category': 'Productivity/Travel',
    'summary': 'Um módulo simples para registrar viagens e lembranças.',
    'description': """
        Este módulo permite ao Maluco registrar suas viagens, locais visitados,
        e gerenciar suas lembranças de forma organizada.
    """,
    'author': "O Maluco Programador",
    'company': "Maluco Tech",
    'website': "https://www.linkedin.com/in/ccavalciuk/", # Opcional, mas bom para praticar
    'depends': ['base', 'mail'], # O 'base' é essencial; 'mail' para notificações futuras.
    'data': [
        # Aqui listaremos os arquivos XML e CSV que serão carregados pelo módulo
         'security/ir.model.access.csv',
         'views/viagem_views.xml',
        # 'data/viagem_data.xml',        # Será adicionado mais adiante
    ],
    'installable': True,
    'application': True,
    'auto_install': False,
    'license': 'LGPL-3', # Ou 'OEEL-1' se for Odoo Enterprise Edition License (mas estamos no Community)
}