from odoo import models, fields, api
import base64
import qrcode
from barcode import Code128
from barcode.writer import ImageWriter
import io
from datetime import timedelta
from odoo.exceptions import ValidationError
import logging

_logger = logging.getLogger(__name__)

class ProductLabel(models.Model):
    _name = 'heineken.product.label'
    _description = 'Heineken Product Label'

    brewery = fields.Many2one('res.partner', string='Cervejaria', domain=[('is_company', '=', True)])
    production_line = fields.Char(string='Linha de Produção', size=2)
    product_id = fields.Many2one('product.product', string='Material', required=True)
    product_description = fields.Char(string='Descrição do Produto', related='product_id.name')
    shelf_life = fields.Integer(string='Prazo de Validade (Dias)', related='product_id.x_shelf_life_days')
    production_date = fields.Date(string='Data de Produção')
    production_time = fields.Char(string='Hora de Produção', size=4)
    production_second = fields.Char(string='Segundo de Produção', size=4)
    expiry_date = fields.Date(string='Data de Validade')
    label_number = fields.Char(string='Número da Etiqueta', size=4, default=lambda self: self.env['ir.sequence'].next_by_code('heineken.label.number') or '0000')
    label_code = fields.Char(string='Código da Etiqueta', compute='_compute_label_code', store=True)
    
    # Mudança importante: retirar attachment=True para garantir que fique no banco
    qrcode_image = fields.Binary(string="QR Code", attachment=True)
    barcode_image = fields.Binary(string="Barcode", attachment=True)
    lot_number = fields.Char(string='Número do Lote', compute='_compute_lot_number', store=True)

    # =========================================================
    # NOVOS CAMPOS - Aba de Controle de Destino
    # =========================================================
    document_number = fields.Char(string="Número do Documento")
    observation = fields.Text(string="Observações")
    destination = fields.Selection([
        ('avaria', 'Avaria'),
        ('scrap', 'Scrap'),
        ('amostra', 'Amostra'),
    ], string="Destino da Etiqueta", default=False)

    @api.depends('brewery', 'production_line', 'product_id', 'production_date', 'label_number', 'production_time', 'production_second')
    def _compute_label_code(self):
        for record in self:
            if all([record.brewery, record.production_line, record.product_id, record.production_date, record.label_number, record.production_time, record.production_second]):
                brewery_code = record.brewery.ref or ''
                record.label_code = (
                    f"{brewery_code}"
                    f"{record.production_line.zfill(2)}"
                    f"{record.product_id.default_code.zfill(10)}"
                    f"{record.brewery.id}"
                    f"{record.production_date.strftime('%W%y')}"
                    f"{record.label_number.zfill(4)}"
                    f"{record.production_date.strftime('%d%m%y')}"
                    f"{record.production_time.zfill(4)}"
                    f"{record.production_second.zfill(4)}"
                )
                # Gerar imagens após computar o label_code
                record._generate_images()
            else:
                record.label_code = False
                record.barcode_image = False
                record.qrcode_image = False

    @api.depends('product_id', 'production_date')
    def _compute_lot_number(self):
        for record in self:
            if record.product_id and record.production_date:
                record.lot_number = (
                    f"{record.product_id.default_code[-4:]}"
                    f"{record.brewery.id}"
                    f"{record.production_date.strftime('%W%y')}"
                )
            else:
                record.lot_number = False

    def _generate_images(self):
        """Gera QR Code e Código de Barras"""
        if not self.label_code:
            return
            
        try:
            # Gerar QR Code com melhor qualidade
            qr = qrcode.QRCode(
                version=1,
                error_correction=qrcode.constants.ERROR_CORRECT_H,
                box_size=10,
                border=2,
            )
            qr.add_data(self.label_code)
            qr.make(fit=True)
            
            qr_img_buffer = io.BytesIO()
            qr_image = qr.make_image(fill_color="black", back_color="white")
            qr_image.save(qr_img_buffer, format='PNG')
            qr_img_buffer.seek(0)
            self.qrcode_image = base64.b64encode(qr_img_buffer.getvalue())

            # Gerar Código de Barras
            barcode_buffer = io.BytesIO()
            barcode = Code128(self.label_code, writer=ImageWriter())
            barcode.write(barcode_buffer, options={
                'module_width': 0.3,
                'module_height': 10.0,
                'quiet_zone': 2.0,
                'font_size': 8,
                'text_distance': 3.0,
            })
            barcode_buffer.seek(0)
            self.barcode_image = base64.b64encode(barcode_buffer.getvalue())

            _logger.info(f"Imagens geradas com sucesso para label_code: {self.label_code}")
        except Exception as e:
            _logger.error(f"Erro ao gerar imagens: {str(e)}")
            raise ValidationError(f"Erro ao gerar imagens: {str(e)}")

    @api.onchange('production_date')
    def _onchange_production_date(self):
        if self.production_date and self.shelf_life:
            self.expiry_date = self.production_date + timedelta(days=self.shelf_life)

    @api.onchange('expiry_date')
    def _onchange_expiry_date(self):
        if self.expiry_date and self.shelf_life:
            self.production_date = self.expiry_date - timedelta(days=self.shelf_life)

    @api.constrains('production_line', 'production_time', 'production_second', 'label_number')
    def _check_formats(self):
        for record in self:
            if record.production_line and not record.production_line.isdigit():
                raise ValidationError("Linha de produção deve conter apenas números.")
            if record.production_time and not (record.production_time.isdigit() and len(record.production_time) == 4):
                raise ValidationError("Hora de produção deve ter 4 dígitos (ex.: 1430).")
            if record.production_second and not (record.production_second.isdigit() and len(record.production_second) == 4):
                raise ValidationError("Segundo de produção deve ter 4 dígitos (ex.: 1430).")
            if record.label_number and not (record.label_number.isdigit() and len(record.label_number) == 2):
                raise ValidationError("Número da etiqueta deve ter 2 dígitos.")

    def action_print_label(self):
        """Gera PDF com mesmo layout do ZPL (sem QWeb report)"""
        self.ensure_one()

        # Dados
        brewery = self.brewery.ref or 'JA'
        sku = self.product_id.default_code or '903478'
        product_name = (self.product_description or 'Cerveja Heineken 330')[:30]
        prod_date = self.production_date.strftime('%d/%m/%y') if self.production_date else ''
        exp_date = self.expiry_date.strftime('%d/%m/%y') if self.expiry_date else ''

        # HTML (igual ao ZPL)
        html = f"""
        <html>
        <head>
            <style>
                @page {{ size: 100mm 50mm; margin: 0; }}
                body {{ margin: 8mm; font-family: Arial; font-size: 10pt; }}
                .qr {{ width: 50mm; height: 50mm; }}
            </style>
        </head>
        <body>
            <div><strong>Cervejaria:</strong> {brewery}</div>
            <div><strong>SKU:</strong> {sku} - {product_name}</div>
            <div><strong>Prod.:</strong> {prod_date}</div>
            <div><strong>Venc.:</strong> {exp_date}</div>
            <div style="margin-top: 8px;">
                <img src="data:image/png;base64,{self.qrcode_image.decode() if self.qrcode_image else ''}" class="qr"/>
            </div>
        </body>
        </html>
        """

        # Gera PDF
        pdf_content = self.env['ir.actions.report']._run_wkhtmltopdf(
            [html],
            landscape=False,
            specific_paperformat_args={'data_report_margin_top': 8, 'data_report_margin_left': 8}
        )

        # Cria anexo
        filename = f"Etiqueta_PDF_{self.label_number or 'temp'}.pdf"
        attachment = self.env['ir.attachment'].create({
            'name': filename,
            'type': 'binary',
            'datas': base64.b64encode(pdf_content),
            'res_model': self._name,
            'res_id': self.id,
            'public': True,
        })

        # Download
        return {
            'type': 'ir.actions.act_url',
            'url': f'/web/content/?model=ir.attachment&id={attachment.id}&filename_field=name&field=datas&download=true',
            'target': 'self',
        }

    @api.model
    def _cleanup_old_labels(self):
        self.search([('create_date', '<', fields.Datetime.now() - timedelta(days=30))]).unlink()
        
    
    def generate_zpl_qr_label(self):
        """Gera ZPL com QR Code alinhado à esquerda (100x50mm)"""
        self.ensure_one()
        if not self.label_code:
            raise ValidationError("Gere o código da etiqueta primeiro!")

        width = 800
        height = 400

        brewery = self.brewery.ref or 'JA'
        sku = self.product_id.default_code or '903478'
        product_name = (self.product_description or 'Cerveja Heineken 330')[:30]
        prod_date = self.production_date.strftime('%d/%m/%y') if self.production_date else ''
        exp_date = self.expiry_date.strftime('%d/%m/%y') if self.expiry_date else ''

        zpl = (
            f"^XA"
            f"^PW{width}"
            f"^LL{height}"
            f"^MNN"
            f"^LH0,0"
            f"^FO20,20^A0N,28,28^FDCervejaria: {brewery}^FS"
            f"^FO20,65^A0N,24,24^FDSKU: {sku} - {product_name}^FS"
            f"^FO20,100^A0N,24,24^FDProd.: {prod_date}^FS"
            f"^FO20,135^A0N,24,24^FDVenc.: {exp_date}^FS"
            f"^FO20,170^BQN,2,6^FDLA,{self.label_code}^FS"
            f"^XZ"
        )
        return zpl

    def action_print_zpl_qr(self):
        """Imprime ZPL com QR Code (sem report_action)"""
        self.ensure_one()
        zpl_content = self.generate_zpl_qr_label()

        filename = f"Etiqueta_QR_{self.label_number or 'temp'}.zpl"

        attachment = self.env['ir.attachment'].create({
            'name': filename,
            'type': 'binary',
            'datas': base64.b64encode(zpl_content.encode('utf-8')),
            'res_model': self._name,
            'res_id': self.id,
            'public': True,
        })

        return {
            'type': 'ir.actions.act_url',
            'url': f'/web/content/?model=ir.attachment&id={attachment.id}&filename_field=name&field=datas&download=true',
            'target': 'self',
        }

    
    
    def action_download_zpl(self):
        """Gera e baixa o ZPL como arquivo .txt"""
        self.ensure_one()
        zpl_content = self.generate_zpl_label()

        # Nome do arquivo
        filename = f"Etiqueta_{self.label_number or 'temp'}.zpl"

        # Cria anexo
        attachment = self.env['ir.attachment'].create({
            'name': filename,
            'type': 'binary',
            'datas': base64.b64encode(zpl_content.encode('utf-8')),
            'res_model': self._name,
            'res_id': self.id,
            'public': True,
        })

        # Retorna ação de download
        return {
            'type': 'ir.actions.act_url',
            'url': f'/web/content/?model=ir.attachment&id={attachment.id}&filename_field=name&field=datas&download=true',
            'target': 'self',
        }