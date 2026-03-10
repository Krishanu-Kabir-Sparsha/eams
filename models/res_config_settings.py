# -*- coding: utf-8 -*-

from odoo import models, fields, api, _

class ResConfigSettings(models.TransientModel):
    _inherit = 'res.config.settings'

    eams_sla_default_days = fields.Integer(string='Default SLA Days', default=5, config_parameter='eams.sla_default_days')
    eams_auto_notify = fields.Boolean(string='Enable Auto Notifications', default=True, config_parameter='eams.auto_notify')
    eams_document_expiry_days = fields.Integer(string='Document Expiry (Days)', default=365, config_parameter='eams.document_expiry_days')

    # Add more config fields as needed for EAMS
