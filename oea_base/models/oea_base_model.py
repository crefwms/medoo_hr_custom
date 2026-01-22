from odoo import models, fields, api

class OeaBase(models.Model):
    _name = 'oea_base'
    _description = 'Modelo Base OEA'  # Descrição do modelo
    
    # Adicione aqui os campos do seu modelo, por exemplo:
    # name = fields.Char(string='Nome')