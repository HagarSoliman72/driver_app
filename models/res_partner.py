from odoo import models, fields


class ResPartner(models.Model):
    _inherit = 'res.partner'

    google_address = fields.Char(string='Google Address', required=1)