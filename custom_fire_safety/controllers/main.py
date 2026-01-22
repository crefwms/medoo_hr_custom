# -*- coding: utf-8 -*-
from odoo import http
from odoo.http import request, content_disposition

class ZplDownloadController(http.Controller):

    @http.route('/zpl/download/<string:model>/<int:record_id>', type='http', auth='user')
    def download_zpl_file(self, model, record_id, **kw):
        """
        Este endpoint busca um registro, gera seu ZPL e o serve como um arquivo para download.
        """
        try:
            # Busca o registro no banco de dados com segurança
            record = request.env[model].browse(record_id)
            record.ensure_one() # Garante que encontramos exatamente um registro

            # Chama o método que já criamos para gerar o código ZPL
            zpl_code = record.get_zpl_label()

            # Prepara o nome do arquivo
            file_name = f"{record.name.replace(' ', '_')}.txt"

            # Retorna o arquivo para o navegador
            return request.make_response(
                zpl_code,
                headers=[
                    ('Content-Type', 'text/plain'),
                    ('Content-Disposition', content_disposition(file_name))
                ]
            )
        except Exception as e:
            # Em caso de erro (ex: registro não encontrado), retorna um erro 404
            return request.not_found(str(e))