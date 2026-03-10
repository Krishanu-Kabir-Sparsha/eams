# -*- coding: utf-8 -*-

from odoo import models, fields, api, _
from odoo.exceptions import ValidationError


class ApplicationType(models.Model):
    _name = 'eams.application.type'
    _description = 'Application Request Type'
    _order = 'sequence, name'

    name = fields.Char(string='Application Type', required=True, translate=True)
    code = fields.Char(string='Code', required=True, copy=False)
    sequence = fields.Integer(string='Sequence', default=10)
    active = fields.Boolean(string='Active', default=True)
    
    # Configuration
    description = fields.Text(string='Description', translate=True)
    category = fields.Selection([
        ('certificate', 'Certificate'),
        ('letter', 'Letter'),
        ('legal', 'Legal Document'),
        ('approval', 'Approval'),
        ('id_access', 'ID/Access'),
        ('other', 'Other')
    ], string='Category', default='other', required=True)
    
    # Payment Configuration
    is_paid = fields.Boolean(string='Paid Request', default=False)
    fee_amount = fields.Float(string='Fee Amount', digits='Product Price')
    fee_currency_id = fields.Many2one('res.currency', string='Currency', 
                                       default=lambda self: self.env.company.currency_id)
    payment_required = fields.Boolean(string='Payment Required Before Approval', default=True,
                                       help='If checked, approval cannot proceed until payment is completed')
    
    # Workflow Configuration
    require_manager_approval = fields.Boolean(string='Require Line Manager', default=True)
    require_hr_approval = fields.Boolean(string='Require HR Approval', default=True)
    require_dept_head_approval = fields.Boolean(string='Require Department Head', default=False)
    require_legal_approval = fields.Boolean(string='Require Legal/Admin', default=False)
    require_accounts_approval = fields.Boolean(string='Require Accounts', default=False)
    
    # SLA Configuration
    sla_days = fields.Integer(string='SLA (Days)', default=5,
                               help='Service Level Agreement in working days')
    priority = fields.Selection([
        ('0', 'Normal'),
        ('1', 'Urgent')
    ], string='Default Priority', default='0')
    
    # Document Template
    document_template_id = fields.Many2one('eams.document.template', string='Document Template',
                                            help='QWeb template for auto-generating documents')
    
    # Fields Configuration
    require_start_date = fields.Boolean(string='Require Start Date')
    require_end_date = fields.Boolean(string='Require End Date')
    require_amount = fields.Boolean(string='Require Amount')
    require_reason = fields.Boolean(string='Require Reason', default=True)
    allow_attachments = fields.Boolean(string='Allow Attachments', default=True)
    
    # Security
    is_confidential = fields.Boolean(string='Confidential by Default', default=False)
    
    # Statistics
    application_count = fields.Integer(string='Applications', compute='_compute_application_count')
    
    _sql_constraints = [
        ('code_unique', 'UNIQUE(code)', 'Application type code must be unique!'),
    ]
    
    @api.depends('code')
    def _compute_application_count(self):
        for record in self:
            record.application_count = self.env['eams.employee.application'].search_count([
                ('application_type_id', '=', record.id)
            ])
    
    @api.constrains('sla_days')
    def _check_sla_days(self):
        for record in self:
            if record.sla_days < 0:
                raise ValidationError(_('SLA days cannot be negative'))
    
    def action_view_applications(self):
        self.ensure_one()
        return {
            'name': _('Applications: %s') % self.name,
            'type': 'ir.actions.act_window',
            'res_model': 'eams.employee.application',
            'view_mode': 'tree,form,kanban',
            'domain': [('application_type_id', '=', self.id)],
            'context': {'default_application_type_id': self.id}
        }


class DocumentTemplate(models.Model):
    _name = 'eams.document.template'
    _description = 'Document Template'
    
    name = fields.Char(string='Template Name', required=True)
    code = fields.Char(string='Code', required=True)
    active = fields.Boolean(string='Active', default=True)
    template_content = fields.Html(string='Template Content', 
                                     help='QWeb template content for document generation')
    report_id = fields.Many2one('ir.actions.report', string='Report Action')
    
    _sql_constraints = [
        ('code_unique', 'UNIQUE(code)', 'Template code must be unique!'),
    ]