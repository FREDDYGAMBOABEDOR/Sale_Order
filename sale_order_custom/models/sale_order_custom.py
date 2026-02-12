# -*- coding: utf-8 -*-

from odoo import models, fields, api
from odoo.exceptions import ValidationError


class SaleOrderCustom(models.Model):
    _name = 'sale.order.custom'
    _description = 'Pedido de Venta Personalizado'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _order = 'date_order desc, id desc'

    name = fields.Char(
        string='Número de Pedido',
        required=True,
        copy=False,
        readonly=True,
        default='Nuevo'
    )
    partner_id = fields.Many2one(
        'res.partner',
        string='Cliente',
        required=True,
        domain=[('customer_rank', '>', 0)],
        states={'facturado': [('readonly', True)], 'anulado': [('readonly', True)]}
    )
    date_order = fields.Date(
        string='Fecha del Pedido',
        required=True,
        default=fields.Date.context_today,
        states={'facturado': [('readonly', True)], 'anulado': [('readonly', True)]}
    )
    comments = fields.Text(
        string='Comentarios',
        states={'facturado': [('readonly', True)], 'anulado': [('readonly', True)]}
    )
    order_line_ids = fields.One2many(
        'sale.order.line.custom',
        'order_id',
        string='Líneas de Pedido',
        states={'facturado': [('readonly', True)], 'anulado': [('readonly', True)]}
    )
    amount_total = fields.Float(
        string='Total del Pedido',
        compute='_compute_amount_total',
        store=True
    )
    state = fields.Selection([
        ('preliminar', 'Preliminar'),
        ('aprobado', 'Aprobado'),
        ('facturado', 'Facturado'),
        ('anulado', 'Anulado'),
    ], string='Estado', default='preliminar', required=True, tracking=True)

    @api.model
    def create(self, vals):
        if vals.get('name', 'Nuevo') == 'Nuevo':
            vals['name'] = self.env['ir.sequence'].next_by_code('sale.order.custom') or 'Nuevo'
        return super(SaleOrderCustom, self).create(vals)

    @api.depends('order_line_ids.line_total')
    def _compute_amount_total(self):
        for order in self:
            order.amount_total = sum(order.order_line_ids.mapped('line_total'))

    @api.constrains('amount_total')
    def _check_amount_total(self):
        for order in self:
            if order.amount_total < 0:
                raise ValidationError('El total del pedido no puede ser negativo.')

    @api.constrains('order_line_ids')
    def _check_order_lines(self):
        for order in self:
            if order.state in ['aprobado', 'facturado'] and not order.order_line_ids:
                raise ValidationError('No se puede aprobar o facturar un pedido sin líneas de detalle.')

    def action_approve(self):
        """Aprobar el pedido"""
        for order in self:
            if not order.order_line_ids:
                raise ValidationError('No se puede aprobar un pedido sin líneas de detalle.')
            # Cambiar a Aprobado primero
            order.state = 'aprobado'
            # Si tiene líneas, cambiar automáticamente a Facturado
            if order.order_line_ids:
                order.state = 'facturado'

    def action_set_to_preliminary(self):
        """Reiniciar el pedido a Preliminar"""
        for order in self:
            order.state = 'preliminar'

    def action_cancel(self):
        """Anular el pedido"""
        for order in self:
            order.state = 'anulado'
