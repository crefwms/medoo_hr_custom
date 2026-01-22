{
    'name': 'Heineken Label Generator',
    'version': '1.0',
    'depends': ['base', 'product', 'stock', 'custom_inventory_count', 'mrp'],
    'data': [
        'security/heineken_security.xml',
        'security/ir.model.access.csv',
        'data/heineken_sequence.xml',
        'views/product_label_views.xml',
    ],
    'installable': True,
    'application': True,
    'license': 'LGPL-3',
}