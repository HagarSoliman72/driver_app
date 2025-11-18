import random
from odoo import models, fields, api, _
from odoo.exceptions import UserError


class Drivers(models.Model):
    _name = 'drivers'
    _inherit = ['mail.thread', 'mail.activity.mixin']

    _rec_name = 'ref'
    customer_id = fields.Many2one("res.partner", string="Customer")
    vehicle_number = fields.Char(string="License Plate")
    driver_id = fields.Many2one('res.partner', string="Driver")
    picking_id = fields.Many2one('stock.picking', string="reference")

    ref = fields.Char(related="picking_id.name", store=True, readonly=True)
    delivery_address = fields.Char(string='Delivery Address', translate=True)
    no_address = fields.Boolean()
    delivery_direction = fields.Selection([
        ('riyadh_north', 'Riyadh North - شمال الرياض'),
        ('riyadh_south', 'Riyadh South - جنوب الرياض'),
        ('riyadh_east', 'Riyadh East - شرق الرياض'),
        ('riyadh_west', 'Riyadh West - غرب الرياض'),
        ('riyadh_center', 'Riyadh Center - وسط الرياض'),
        ('riyadh_other', 'Riyadh Other - اماكن اخري الرياض'),
        ('riyadh_out', 'Out Riyadh - خارج الرياض'),
    ], string='Delivery Direction')
    date_of_order = fields.Date(string='Date Of Order')
    product_loading = fields.Boolean(string='Load Products')
    product_delivery = fields.Boolean(string='Deliver Products')
    product_loading_time = fields.Datetime(string="Product Loading Time", readonly=True)
    product_delivery_time = fields.Datetime(string="Product Delivery Time", readonly=True)

    user_id = fields.Many2one(
        'res.users',
        string="Responsible",
        default=lambda self: self.env.user
    )
    attachment_ids = fields.Many2many(
        "ir.attachment",
        "driver_attachment_rel",
        "driver_id",
        "attachment_id",
        string="Attachments"
    )

    google_map_url = fields.Char(
        string="Google Map",
        compute="_compute_google_map_url"
    )

    @api.model
    def _get_driver_domain(self):
        """Restrict access to only see own driver record"""
        if self.env.user.has_group('your_module.group_driver'):
            return [('user_id', '=', self.env.user.id)]
        return []

    def write(self, vals):
        # Add timestamp logic BEFORE calling super()
        for rec in self:
            # Check if product_loading changed from False to True
            if 'product_loading' in vals and vals['product_loading']:
                if not rec.product_loading:  # Was False before
                    vals['product_loading_time'] = fields.Datetime.now()

            # Check if product_delivery changed from False to True
            if 'product_delivery' in vals and vals['product_delivery']:
                if not rec.product_delivery:  # Was False before
                    vals['product_delivery_time'] = fields.Datetime.now()

        # Call super to save the changes
        res = super().write(vals)

        # Send notification email if product_loading is checked
        if "product_loading" in vals:
            for rec in self:
                if vals.get("product_loading"):
                    template = self.env.ref(
                        "driver_app.mail_template_driver_notify",
                        raise_if_not_found=False
                    )
                    if template:
                        template.send_mail(rec.id, force_send=True)

        return res

    verification_code = fields.Char(string="Verification Code")
    verification_code_input = fields.Char(string="Entered Verification Code")
    is_verified = fields.Boolean(string="Is Verified", default=False, readonly=True)

    @api.onchange('product_loading')
    def _onchange_product_loading(self):

        if self.product_loading and self.customer_id.email:
            code = str(random.randint(100000, 999999))
            self.verification_code = code
            self.is_verified = False

            mail_values = {
                'subject': "رمز التحقق لطلبك",
                'body_html': f"<p> Your verification code is: <b>{code}</b></p>",
                'email_to': self.customer_id.email,
                'author_id': self.env.user.partner_id.id,
            }
            self.env['mail.mail'].create(mail_values).send()
        elif self.product_loading and not self.customer_id.email:
            raise UserError(_("⚠️ No customer email found to send the verification code."))

    # @api.constrains('product_delivery', 'verification_code_input')
    # def _check_verification_code(self):
    #
    #     for record in self:
    #         if record.product_delivery:
    #             if not record.verification_code_input:
    #                 raise UserError(_("⚠️ You must enter the verification code before saving"))
    #             if record.verification_code_input != record.verification_code:
    #                 raise UserError(_("❌ Incorrect verification code."))
    #             else:
    #                 record.is_verified = True

    def action_confirm(self):

        for record in self:
            if record.product_delivery and not record.is_verified:
                raise UserError(_("⚠️ You must enter the correct verification code before confirming the order"))
        return super().action_confirm()

    # def _compute_google_map_url(self):
    #     for rec in self:
    #         if not rec.delivery_address:
    #             rec.no_address = True
    #         if rec.delivery_address:
    #             query = rec.delivery_address.replace(" ", "+")
    #             rec.google_map_url = f"https://www.google.com/maps/search/?api=1&query={query}"
    #         else:
    #             rec.google_map_url = False
    #             # rec.no_address = True

    @api.depends('customer_id.google_address')
    def _compute_google_map_url(self):
        for rec in self:
            # ✅ Take the google address directly from the linked partner
            rec.google_map_url = rec.customer_id.google_address or False

    def action_open_map(self):
        """Open delivery address in Google Maps"""
        for rec in self:
            if rec.google_map_url:
                return {
                    'type': 'ir.actions.act_url',
                    'url': rec.google_map_url,
                    'target': 'new',  # open in new tab
                }



