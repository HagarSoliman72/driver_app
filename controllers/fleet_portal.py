from odoo import http
from odoo.http import request
from odoo.addons.portal.controllers.portal import CustomerPortal, pager as portal_pager


class DriverPortal(CustomerPortal):

    def _prepare_home_portal_values(self, counters):
        values = super()._prepare_home_portal_values(counters)

        if values is None:
            values = {}

        partner = request.env.user.partner_id

        if 'fleet_count' in counters:
            try:
                fleet_count = request.env['fleet.vehicle'].search_count([
                    ('driver_id', '=', partner.id),
                ])
                values['fleet_count'] = fleet_count
            except Exception as e:
                values['fleet_count'] = 0

        return values

    @http.route()
    def home(self, **kw):
        values = self._prepare_home_portal_values(['fleet_count'])
        return request.render("portal.portal_my_home", values)

    @http.route(['/my/fleet', '/my/fleet/page/<int:page>'], type='http', auth="user", website=True)
    def portal_my_fleet(self, page=1, sortby=None, **kw):
        values = self._prepare_portal_layout_values()
        FleetVehicle = request.env['fleet.vehicle']

        domain = [('driver_id', '=', request.env.user.partner_id.id)]

        searchbar_sortings = {
            'name': {'label': 'Name', 'order': 'name'},
            'model': {'label': 'Model', 'order': 'model_id'},
        }

        if not sortby:
            sortby = 'name'
        order = searchbar_sortings[sortby]['order']

        fleet_count = FleetVehicle.search_count(domain)

        pager = portal_pager(
            url="/my/fleet",
            url_args={'sortby': sortby},
            total=fleet_count,
            page=page,
            step=10
        )

        vehicles = FleetVehicle.search(domain, order=order, limit=10, offset=pager['offset'])

        values.update({
            'vehicles': vehicles,
            'page_name': 'fleet',
            'pager': pager,
            'default_url': '/my/fleet',
            'searchbar_sortings': searchbar_sortings,
            'sortby': sortby,
        })

        return request.render("driver_app.portal_my_fleet", values)

    @http.route(['/my/fleet/<int:vehicle_id>'], type='http', auth="user", website=True)
    def portal_fleet_detail(self, vehicle_id, access_token=None, **kw):
        """
        عرض تفاصيل المركبة والخدمات والعقود - للقراءة فقط
        """
        try:
            vehicle_sudo = self._document_check_access('fleet.vehicle', vehicle_id, access_token)
        except Exception:
            return request.redirect('/my')

        # جلب الخدمات والعقود للعرض فقط
        services = request.env['fleet.vehicle.log.services'].sudo().search([
            ('vehicle_id', '=', vehicle_id)
        ], order='date desc', limit=50)

        contracts = request.env['fleet.vehicle.log.contract'].sudo().search([
            ('vehicle_id', '=', vehicle_id)
        ], order='start_date desc')

        values = {
            'vehicle': vehicle_sudo,
            'services': services,
            'contracts': contracts,
            'page_name': 'fleet',
        }
        return request.render("driver_app.portal_fleet_detail", values)