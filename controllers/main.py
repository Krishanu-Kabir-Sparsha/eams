# -*- coding: utf-8 -*-
from odoo import http
from odoo.http import request

class EAMSMainController(http.Controller):
    @http.route('/eams/dashboard', type='http', auth='user', website=True)
    def eams_dashboard(self, **kw):
        # Example: Render a dashboard page (extend as needed)
        values = {
            'application_count': request.env['eams.employee.application'].search_count([]),
            'pending_count': request.env['eams.employee.application'].search_count([('state', '=', 'submitted')]),
        }
        return request.render('eams.dashboard_template', values)
