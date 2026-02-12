# -*- coding: utf-8 -*-

from odoo import models, fields, api


class AccountMoveInherit(models.Model):
    _inherit = 'account.move'

    sale_order_custom_id = fields.Many2one(
        'sale.order.custom',
        string='Pedido de Venta',
        domain=[('state', '=', 'facturado')],
        help='Pedido de venta relacionado con esta factura'
    )

    @api.onchange('sale_order_custom_id')
    def _onchange_sale_order_custom_id(self):
        """Cargar automáticamente cliente y líneas del pedido"""
        if self.sale_order_custom_id and self.move_type in ['out_invoice', 'out_refund']:
            # Cargar el cliente
            self.partner_id = self.sale_order_custom_id.partner_id

            # Limpiar líneas existentes (excepto las de impuestos)
            self.invoice_line_ids = [(5, 0, 0)]

            # Buscar el impuesto IVA 15%
            iva_tax = self.env['account.tax'].search([
                ('type_tax_use', '=', 'sale'),
                ('amount', '=', 15),
                ('amount_type', '=', 'percent')
            ], limit=1)

            # Crear líneas de factura basadas en el pedido
            invoice_lines = []
            for line in self.sale_order_custom_id.order_line_ids:
                invoice_line_vals = {
                    'product_id': line.product_id.id,
                    'name': line.description or line.product_id.name,
                    'quantity': line.quantity,
                    'price_unit': line.unit_price,
                    'account_id': line.product_id.categ_id.property_account_income_categ_id.id or 
                                  self.env['ir.property']._get('property_account_income_categ_id', 'product.category').id,
                }
                
                # Si la línea tiene IVA, agregar el impuesto
                if line.apply_iva and iva_tax:
                    invoice_line_vals['tax_ids'] = [(6, 0, [iva_tax.id])]
                
                invoice_lines.append((0, 0, invoice_line_vals))

            self.invoice_line_ids = invoice_lines
