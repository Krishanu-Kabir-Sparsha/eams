# -*- coding: utf-8 -*-
from odoo import http
from odoo.http import request
from odoo.addons.portal.controllers.portal import CustomerPortal, pager as portal_pager

class EAMSPortal(CustomerPortal):
    def _prepare_home_portal_values(self, counters):
        values = super()._prepare_home_portal_values(counters)
        values['application_count'] = request.env['eams.employee.application'].search_count([('user_id', '=', request.env.user.id)])
        return values

    @http.route(['/my/applications', '/my/applications/page/<int:page>'], type='http', auth='user', website=True)
    def portal_my_applications(self, page=1, **kw):
        Application = request.env['eams.employee.application']
        domain = [('user_id', '=', request.env.user.id)]
        applications_count = Application.search_count(domain)
        pager = portal_pager(
            url='/my/applications',
            total=applications_count,
            page=page,
            step=10
        )
        applications = Application.search(domain, limit=10, offset=pager['offset'])
        values = {
            'applications': applications,
            'pager': pager,
            'page_name': 'applications',
        }
        return request.render('eams.portal_my_applications', values)
