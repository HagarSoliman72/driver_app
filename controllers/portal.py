from odoo import http, _
from odoo.http import request
from odoo.addons.portal.controllers.portal import CustomerPortal
from odoo.exceptions import AccessError, MissingError
import base64
import logging

_logger = logging.getLogger(__name__)

class DriverPortal(CustomerPortal):

    def _prepare_home_portal_values(self, counters):
        values = super()._prepare_home_portal_values(counters)
        return values

    # --------------------------
    # Driver Routes
    # --------------------------
    @http.route('/my/drivers', type='http', auth="user", website=True)
    def portal_my_drivers(self, page=1, date_begin=None, date_end=None, sortby=None, **kw):
        values = self._prepare_portal_layout_values()

        drivers = request.env['drivers'].sudo().search([
            ('driver_id', '=', request.env.user.partner_id.id)
        ])

        values.update({
            'drivers': drivers,
            'default_url': '/my/drivers',
            'page_name': 'driver_list_view'
        })
        return request.render("driver_app.portal_my_drivers", values)

    @http.route(['/my/drivers/<int:driver_id>'], type='http', auth="user", website=True)
    def portal_driver_detail(self, driver_id, access_token=None, **kw):
        try:
            driver_sudo = request.env['drivers'].sudo().browse(driver_id)
            if not driver_sudo.exists():
                raise MissingError("The requested driver record was not found.")
        except (AccessError, MissingError):
            return request.redirect('/my')

        values = {
            'driver': driver_sudo,
            'page_name': 'driver',
        }
        return request.render("driver_app.portal_driver_detail", values)



    @http.route(['/my/driver/update/<int:driver_id>'], type='http', auth="user", methods=['POST'], website=True,
                csrf=True)
    def driver_update(self, driver_id, **post):
        import logging
        _logger = logging.getLogger(__name__)

        driver = request.env['drivers'].sudo().browse(driver_id)

        if driver.exists():
            # Update checkboxes
            driver.write({
                'product_loading': post.get('product_loading') == 'on',
                'product_delivery': post.get('product_delivery') == 'on',
            })

            # Handle file upload
            files = request.httprequest.files
            attachment_file = files.get('attachment')

            if attachment_file and attachment_file.filename:

                # Read file content
                file_content = attachment_file.read()

                # Remove old attachments
                if driver.attachment_ids:
                    driver.attachment_ids.unlink()

                # Create new attachment
                try:
                    attachment = request.env['ir.attachment'].sudo().create({
                        'name': attachment_file.filename,
                        'datas': base64.b64encode(file_content),
                        'mimetype': attachment_file.content_type,
                        'res_model': 'drivers',
                        'res_id': driver_id,
                    })

                    # Link to driver
                    driver.write({
                        'attachment_ids': [(6, 0, [attachment.id])]
                    })

                except Exception as e:
                    _logger.error("Error creating attachment: %s" % str(e))
            else:
                _logger.info("No file uploaded")

        return request.redirect('/my/drivers/%s' % driver_id)
        # DELETE ROUTE

    @http.route(['/my/driver/delete_attachment/<int:driver_id>'], type='http', auth="user", methods=['GET'],
                website=True)
    def driver_delete_attachment(self, driver_id, **kw):
        driver = request.env['drivers'].sudo().browse(driver_id)

        if driver.exists() and driver.attachment_ids:
            driver.attachment_ids.unlink()

        return request.redirect('/my/drivers/%s' % driver_id)

    @http.route(['/my/driver/download_attachment/<int:attachment_id>'], type='http', auth="user")
    def driver_download_attachment(self, attachment_id, **kw):
        attachment = request.env['ir.attachment'].sudo().browse(attachment_id)

        if attachment.exists() and attachment.datas:
            return request.make_response(
                base64.b64decode(attachment.datas),
                headers=[
                    ('Content-Type', attachment.mimetype or 'application/octet-stream'),
                    ('Content-Disposition', f'attachment; filename="{attachment.name}"')
                ]
            )
        return request.not_found()