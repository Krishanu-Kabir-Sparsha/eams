# -*- coding: utf-8 -*-

from odoo import models, fields, api, _
from odoo.exceptions import ValidationError


class RejectionWizard(models.TransientModel):
    _name = 'eams.rejection.wizard'
    _description = 'Application Rejection Wizard'

    application_id = fields.Many2one('eams.employee.application', string='Application', required=True)
    reason = fields.Text(string='Rejection Reason', required=True)

    def action_reject(self):
        self.ensure_one()
        if not self.reason:
            raise ValidationError(_('Please provide a reason for rejection'))
        
        self.application_id.reject_application(self.reason)
        return {'type': 'ir.actions.act_window_close'}