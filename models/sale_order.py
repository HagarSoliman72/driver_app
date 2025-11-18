from odoo import models, fields, api

class SaleOrder(models.Model):
    _inherit = 'sale.order'

    partner_shipping_id = fields.Many2one(
        'res.partner',
        string="Delivery Address",
        domain="[('google_address', 'not in', [False, ''])]",
    )

    # @api.onchange('partner_id')
    # def _onchange_partner_id_clear_shipping(self):
    #     """Clear default shipping partner that Odoo auto-fills."""
    #     # Odoo automatically sets partner_shipping_id through computed logic.
    #     # We just clear it afterward to force manual selection.
    #     if self.partner_shipping_id:
    #         self.partner_shipping_id = False
