# -*- coding: utf-8 -*-
from odoo import models, fields, api

class OeaBoletimRetrabalho(models.Model):
    _name = 'oea.boletim.retrabalho'
    _description = 'Detalhes do Retrabalho do Boletim de Ocorrência'

    boletim_id = fields.Many2one(
        'oea.boletim',
        string='Boletim de Ocorrência',
        required=True,
        ondelete='cascade' # Se o boletim for deletado, o retrabalho também será
    )
    # Para facilitar, podemos copiar alguns campos do boletim aqui se necessário para o retrabalho
    # ou referenciá-los via related field:
    # produto_id = fields.Many2one(related='boletim_id.produto_id', string="Produto", readonly=True)

    etiqueta_palete = fields.Char(string='Etiqueta do Palete') # NOVO CAMPO
    tipo_ocorrencia_boletim = fields.Selection(
        related='boletim_id.tipo_ocorrencia', # Pega o valor do campo 'tipo_ocorrencia' do 'boletim_id'
        string='Ocorrência',
        store=True,  # Importante para poder filtrar e agrupar na lista
        readonly=True # Este campo é apenas para exibição, não deve ser editado aqui
    )
    prazo_conclusao = fields.Date(string='Prazo para Conclusão')
    houve_retrabalho = fields.Boolean(string='Houve Retrabalho?', default=False) # Para indicar se esta linha de retrabalho foi realmente executada
    laudo_tecnico = fields.Text(string='Laudo Técnico do Retrabalho')
    plano_acao = fields.Text(string='Plano de Ação')
    foto_retrabalho = fields.Image(string='Foto do Retrabalho', max_width=1024, max_height=1024)
    quantidade_pack_por_palete = fields.Integer(string='Qtd Pck Ret.')

    # Detalhes do item de retrabalho (se um boletim pode ter múltiplos itens/produtos retrabalhados)
    # Se for uma troca de produto, pode ser interessante ter:
    produto_original_id = fields.Many2one('product.product', string="Produto Original Avariado")
    produto_substituto_id = fields.Many2one('product.product', string="Produto Substituto (se troca)")
    quantidade_trocada = fields.Float(string="Qtd Pck Avariado")
    unidade_medida_id = fields.Many2one(related='produto_original_id.uom_id', string="Unidade Medida")


    causa_identificada = fields.Text(string='Causa Raiz')
    acoes_executadas = fields.Text(string='Ações Corretivas/Preventivas')
    responsavel_acao_id = fields.Many2one(
        'hr.employee',
        string='Responsável pela Ação de Retrabalho'
    )
    # Poderia ter um estado próprio para o item de retrabalho também
    # state = fields.Selection([('pendente', 'Pendente'), ('concluido', 'Concluído')], default='pendente')

    # Para rastrear de qual palete avariado este retrabalho se refere,
    # se for uma relação mais granular. Por simplicidade inicial, mantemos no geral.