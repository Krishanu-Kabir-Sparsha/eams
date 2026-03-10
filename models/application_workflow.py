# -*- coding: utf-8 -*-
# EAMS Application Workflow Model (for future extensibility)
from odoo import models, fields, api, _

class ApplicationWorkflow(models.Model):
    _name = 'eams.application.workflow'
    _description = 'Application Workflow (Configurable)'
    _order = 'name'

    name = fields.Char(string='Workflow Name', required=True)
    active = fields.Boolean(string='Active', default=True)
    description = fields.Text(string='Description')
    application_type_ids = fields.Many2many('eams.application.type', string='Application Types')
    approval_steps = fields.Text(string='Approval Steps (JSON)', help='For future dynamic workflow engine')
    # For future: add fields for dynamic routing, conditions, etc.
