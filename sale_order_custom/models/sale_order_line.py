# -*- coding: utf-8 -*-

from odoo import models, fields, api
from odoo.exceptions import ValidationError


class SaleOrderLineCustom(models.Model):
    _name = 'sale.order.line.custom'
    _description = 'Línea de Pedido de Venta'

    order_id = fields.Many2one(
        'sale.order.custom',
        string='Pedido',
        required=True,
        ondelete='cascade'
    )
    product_id = fields.Many2one(
        'product.product',
        string='Producto',
        required=True,
        domain=[('sale_ok', '=', True)]
    )
    description = fields.Text(
        string='Descripción'
    )
    quantity = fields.Float(
        string='Cantidad',
        required=True,
        default=1.0
    )
    unit_price = fields.Float(
        string='Precio Unitario',
        required=True,
        default=0.0
    )
    apply_iva = fields.Boolean(
        string='Aplicar IVA 15%',
        default=False
    )
    line_total = fields.Float(
        string='Total',
        compute='_compute_line_total',
        store=True
    )

    @api.depends('quantity', 'unit_price', 'apply_iva')
    def _compute_line_total(self):
        for line in self:
            subtotal = line.quantity * line.unit_price
            if line.apply_iva:
                line.line_total = subtotal * 1.15
            else:
                line.line_total = subtotal

    @api.constrains('quantity')
    def _check_quantity(self):
        for line in self:
            if line.quantity <= 0:
                raise ValidationError('La cantidad debe ser mayor que cero.')

    @api.constrains('unit_price')
    def _check_unit_price(self):
        for line in self:
            if line.unit_price < 0:
                raise ValidationError('El precio unitario debe ser mayor o igual a cero.')

    @api.constrains('line_total')
    def _check_line_total(self):
        for line in self:
            if line.line_total < 0:
                raise ValidationError('El total de la línea no puede ser negativo.')

    @api.onchange('product_id')
    def _onchange_product_id(self):
        """Cargar automáticamente la descripción y precio del producto"""
        if self.product_id:
            self.description = self.product_id.name
            self.unit_price = self.product_id.list_price
