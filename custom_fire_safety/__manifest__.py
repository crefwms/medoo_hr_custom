# -*- coding: utf-8 -*-
{
    'name': 'Segurança: Extintores e Hidrantes',

    'summary': """
        Módulo Spoke para gestão completa de equipamentos de combate a incêndio,
        incluindo Pontos de Segurança e ciclo de vida dos ativos.""",

    'description': """
        Gerencia Pontos de Segurança (locais), Equipamentos (extintores, hidrantes),
        inspeções, movimentações e gera QR Codes para operações de campo.
        Este módulo se integra ao Hub de Gestão AVCB.
    """,

    'author': "Medoo",
    #'website': "https://www.suaempresa.com.br",

    'category': 'Safety/Compliance',
    'version': '18.0.1.1.0',
    'license': 'LGPL-3',

    # A dependência que cria a ligação Hub-Spoke!
    'depends': ['base','custom_avcb', 'mail','board'],

    'data': [
         'security/ir.model.access.csv',
         'report/label_reports.xml',
         'views/safety_views.xml',
         'views/safety_menus.xml',
        #'views/safety_point_views.xml', # Faremos depois
        # 'views/fire_safety_equipment_views.xml', # Faremos depois
        
    ],

    'installable': True,
    'application': False, # Este não é um App principal, é um componente
}