# -*- coding: utf-8 -*-

from odoo import models, fields, api, _
from odoo.exceptions import UserError, ValidationError
from datetime import datetime, timedelta
import logging

_logger = logging.getLogger(__name__)


class EmployeeApplication(models.Model):
    _name = 'eams.employee.application'
    _description = 'Employee Application'
    _inherit = ['mail.thread', 'mail.activity.mixin', 'portal.mixin']
    _order = 'create_date desc, id desc'
    _rec_name = 'application_number'

    # Basic Information
    application_number = fields.Char(string='Application No.', required=True, copy=False, 
                                      readonly=True, default=lambda self: _('New'))
    application_type_id = fields.Many2one('eams.application.type', string='Application Type', 
                                          required=True, tracking=True,
                                          states={'draft': [('readonly', False)]}, readonly=True)
    
    # Employee Information
    employee_id = fields.Many2one('hr.employee', string='Employee', required=True, 
                                  default=lambda self: self.env.user.employee_id,
                                  tracking=True, states={'draft': [('readonly', False)]}, readonly=True)
    user_id = fields.Many2one('res.users', related='employee_id.user_id', store=True, string='User')
    department_id = fields.Many2one('hr.department', related='employee_id.department_id', 
                                     store=True, string='Department')
    job_id = fields.Many2one('hr.job', related='employee_id.job_id', store=True, string='Job Position')
    
    # Request Details
    subject = fields.Char(string='Subject', required=True, tracking=True,
                          states={'draft': [('readonly', False)]}, readonly=True)
    description = fields.Text(string='Description/Reason', tracking=True,
                               states={'draft': [('readonly', False)]}, readonly=True)
    request_date = fields.Date(string='Request Date', default=fields.Date.context_today, 
                                required=True, tracking=True)
    
    # Optional Fields (based on application type)
    start_date = fields.Date(string='Start Date', states={'draft': [('readonly', False)]}, readonly=True)
    end_date = fields.Date(string='End Date', states={'draft': [('readonly', False)]}, readonly=True)
    amount = fields.Float(string='Amount', digits='Product Price', 
                          states={'draft': [('readonly', False)]}, readonly=True)
    
    # Classification
    priority = fields.Selection([
        ('0', 'Normal'),
        ('1', 'Urgent')
    ], string='Priority', default='0', tracking=True)
    is_confidential = fields.Boolean(string='Confidential', tracking=True)
    
    # Workflow State
    state = fields.Selection([
        ('draft', 'Draft'),
        ('submitted', 'Submitted'),
        ('under_review', 'Under Review'),
        ('recommended', 'Recommended'),
        ('approved', 'Approved'),
        ('rejected', 'Rejected'),
        ('issued', 'Issued'),
        ('closed', 'Closed'),
        ('cancelled', 'Cancelled')
    ], string='Status', default='draft', required=True, tracking=True, copy=False)
    
    # Approval Lines
    approval_line_ids = fields.One2many('eams.application.approval.line', 'application_id', 
                                         string='Approval Lines')
    current_approver_ids = fields.Many2many('res.users', compute='_compute_current_approvers', 
                                             string='Current Approvers', store=True)
    
    # Payment Information
    is_paid_request = fields.Boolean(related='application_type_id.is_paid', string='Is Paid', store=True)
    fee_amount = fields.Float(related='application_type_id.fee_amount', string='Fee', store=True)
    payment_id = fields.Many2one('eams.application.payment', string='Payment')
    payment_state = fields.Selection([
        ('pending', 'Pending'),
        ('paid', 'Paid'),
        ('waived', 'Waived')
    ], string='Payment Status', default='pending', tracking=True)
    
    # Documents
    document_ids = fields.One2many('eams.application.document', 'application_id', string='Documents')
    document_count = fields.Integer(string='Documents', compute='_compute_document_count')
    attachment_ids = fields.Many2many('ir.attachment', string='Attachments')
    
    # SLA Tracking
    sla_deadline = fields.Date(string='SLA Deadline', compute='_compute_sla_deadline', store=True)
    is_sla_breached = fields.Boolean(string='SLA Breached', compute='_compute_sla_status', store=True)
    days_pending = fields.Integer(string='Days Pending', compute='_compute_days_pending')
    
    # Remarks
    internal_remarks = fields.Text(string='Internal Remarks')
    rejection_reason = fields.Text(string='Rejection Reason', tracking=True)
    
    # Audit
    audit_log_ids = fields.One2many('eams.application.audit.log', 'application_id', string='Audit Logs')
    
    # Computed Fields
    can_submit = fields.Boolean(compute='_compute_can_submit')
    can_cancel = fields.Boolean(compute='_compute_can_cancel')
    can_approve = fields.Boolean(compute='_compute_can_approve')
    
    _sql_constraints = [
        ('application_number_unique', 'UNIQUE(application_number)', 
         'Application number must be unique!'),
    ]
    
    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if vals.get('application_number', _('New')) == _('New'):
                vals['application_number'] = self.env['ir.sequence'].next_by_code(
                    'eams.employee.application') or _('New')
        applications = super().create(vals_list)
        for application in applications:
            application._create_audit_log('create', 'Application created')
        return applications
    
    def write(self, vals):
        result = super().write(vals)
        if 'state' in vals:
            for record in self:
                record._create_audit_log('state_change', f'State changed to {record.state}')
        return result
    
    @api.depends('request_date', 'application_type_id.sla_days')
    def _compute_sla_deadline(self):
        for record in self:
            if record.request_date and record.application_type_id.sla_days:
                record.sla_deadline = record.request_date + timedelta(days=record.application_type_id.sla_days)
            else:
                record.sla_deadline = False
    
    @api.depends('sla_deadline', 'state')
    def _compute_sla_status(self):
        today = fields.Date.context_today(self)
        for record in self:
            if record.sla_deadline and record.state not in ['approved', 'issued', 'closed', 'rejected', 'cancelled']:
                record.is_sla_breached = today > record.sla_deadline
            else:
                record.is_sla_breached = False
    
    @api.depends('create_date')
    def _compute_days_pending(self):
        today = datetime.now()
        for record in self:
            if record.create_date and record.state not in ['approved', 'issued', 'closed', 'rejected', 'cancelled']:
                delta = today - record.create_date
                record.days_pending = delta.days
            else:
                record.days_pending = 0
    
    @api.depends('approval_line_ids', 'approval_line_ids.state')
    def _compute_current_approvers(self):
        for record in self:
            pending_lines = record.approval_line_ids.filtered(lambda l: l.state == 'pending')
            record.current_approver_ids = pending_lines.mapped('approver_id')
    
    def _compute_document_count(self):
        for record in self:
            record.document_count = len(record.document_ids)
    
    @api.depends('state', 'employee_id')
    def _compute_can_submit(self):
        for record in self:
            record.can_submit = (record.state == 'draft' and 
                                record.employee_id.user_id == self.env.user)
    
    @api.depends('state', 'employee_id')
    def _compute_can_cancel(self):
        for record in self:
            record.can_cancel = (record.state in ['draft', 'submitted', 'under_review'] and 
                                record.employee_id.user_id == self.env.user)
    
    @api.depends('current_approver_ids')
    def _compute_can_approve(self):
        for record in self:
            record.can_approve = self.env.user in record.current_approver_ids
    
    @api.constrains('start_date', 'end_date')
    def _check_dates(self):
        for record in self:
            if record.start_date and record.end_date and record.start_date > record.end_date:
                raise ValidationError(_('End date cannot be before start date'))
    
    # ===========================
    # WORKFLOW ACTIONS
    # ===========================
    
    def action_submit(self):
        self.ensure_one()
        if self.state != 'draft':
            raise UserError(_('Only draft applications can be submitted'))
        
        # Validate required fields
        self._validate_required_fields()
        
        # Create approval lines
        self._create_approval_lines()
        
        # Update state
        self.write({
            'state': 'submitted',
            'request_date': fields.Date.context_today(self)
        })
        
        # Create activity for first approver
        self._create_approval_activity()
        
        # Send notification
        self._send_notification('submitted')
        
        return True
    
    def action_review(self):
        self.ensure_one()
        self._check_approval_rights()
        
        if self.state != 'submitted':
            raise UserError(_('Only submitted applications can be reviewed'))
        
        self.write({'state': 'under_review'})
        self._update_current_approval_line('in_progress')
        self._send_notification('under_review')
        
        return True
    
    def action_recommend(self):
        self.ensure_one()
        self._check_approval_rights()
        
        self._update_current_approval_line('recommended')
        
        # Check if all approvals are done
        if self._all_approvals_completed():
            self.write({'state': 'approved'})
            self._send_notification('approved')
            self._generate_document()
        else:
            self.write({'state': 'recommended'})
            self._create_approval_activity()
            self._send_notification('recommended')
        
        return True
    
    def action_approve(self):
        self.ensure_one()
        self._check_approval_rights()
        
        # Check payment requirement
        if self.is_paid_request and self.application_type_id.payment_required:
            if self.payment_state != 'paid':
                raise UserError(_('Payment must be completed before approval'))
        
        self._update_current_approval_line('approved')
        
        # Check if all approvals are done
        if self._all_approvals_completed():
            self.write({'state': 'approved'})
            self._send_notification('approved')
            self._generate_document()
        else:
            self._create_approval_activity()
            self._send_notification('in_progress')
        
        return True
    
    def action_reject(self):
        self.ensure_one()
        self._check_approval_rights()
        
        return {
            'name': _('Reject Application'),
            'type': 'ir.actions.act_window',
            'res_model': 'eams.rejection.wizard',
            'view_mode': 'form',
            'target': 'new',
            'context': {'default_application_id': self.id}
        }
    
    def reject_application(self, reason):
        self.ensure_one()
        self._update_current_approval_line('rejected', reason)
        self.write({
            'state': 'rejected',
            'rejection_reason': reason
        })
        self._send_notification('rejected')
        
    def action_issue(self):
        self.ensure_one()
        if self.state != 'approved':
            raise UserError(_('Only approved applications can be issued'))
        
        if not self.document_ids:
            raise UserError(_('No documents available to issue'))
        
        self.write({'state': 'issued'})
        self._send_notification('issued')
        
        return True
    
    def action_cancel(self):
        self.ensure_one()
        if self.state not in ['draft', 'submitted', 'under_review']:
            raise UserError(_('Cannot cancel application in current state'))
        
        self.write({'state': 'cancelled'})
        self._send_notification('cancelled')
        
        return True
    
    def action_close(self):
        self.ensure_one()
        if self.state != 'issued':
            raise UserError(_('Only issued applications can be closed'))
        
        self.write({'state': 'closed'})
        
        return True
    
    # ===========================
    # HELPER METHODS
    # ===========================
    
    def _validate_required_fields(self):
        self.ensure_one()
        app_type = self.application_type_id
        
        if app_type.require_start_date and not self.start_date:
            raise ValidationError(_('Start Date is required for this application type'))
        if app_type.require_end_date and not self.end_date:
            raise ValidationError(_('End Date is required for this application type'))
        if app_type.require_amount and not self.amount:
            raise ValidationError(_('Amount is required for this application type'))
        if app_type.require_reason and not self.description:
            raise ValidationError(_('Description/Reason is required for this application type'))
    
    def _create_approval_lines(self):
        self.ensure_one()
        app_type = self.application_type_id
        sequence = 10
        
        ApprovalLine = self.env['eams.application.approval.line']
        
        # Line Manager
        if app_type.require_manager_approval and self.employee_id.parent_id:
            ApprovalLine.create({
                'application_id': self.id,
                'approver_id': self.employee_id.parent_id.user_id.id,
                'role': 'manager',
                'sequence': sequence,
                'state': 'pending'
            })
            sequence += 10
        
        # Department Head
        if app_type.require_dept_head_approval and self.department_id.manager_id:
            ApprovalLine.create({
                'application_id': self.id,
                'approver_id': self.department_id.manager_id.user_id.id,
                'role': 'dept_head',
                'sequence': sequence,
                'state': 'pending'
            })
            sequence += 10
        
        # HR
        if app_type.require_hr_approval:
            hr_users = self.env.ref('eams.group_eams_hr').users
            if hr_users:
                ApprovalLine.create({
                    'application_id': self.id,
                    'approver_id': hr_users[0].id,
                    'role': 'hr',
                    'sequence': sequence,
                    'state': 'pending'
                })
            sequence += 10
        
        # Legal/Admin
        if app_type.require_legal_approval:
            legal_users = self.env.ref('eams.group_eams_legal').users
            if legal_users:
                ApprovalLine.create({
                    'application_id': self.id,
                    'approver_id': legal_users[0].id,
                    'role': 'legal',
                    'sequence': sequence,
                    'state': 'pending'
                })
            sequence += 10
        
        # Accounts
        if app_type.require_accounts_approval:
            accounts_users = self.env.ref('eams.group_eams_accounts').users
            if accounts_users:
                ApprovalLine.create({
                    'application_id': self.id,
                    'approver_id': accounts_users[0].id,
                    'role': 'accounts',
                    'sequence': sequence,
                    'state': 'pending'
                })
    
    def _check_approval_rights(self):
        self.ensure_one()
        if self.env.user not in self.current_approver_ids and not self.env.user.has_group('eams.group_eams_admin'):
            raise UserError(_('You are not authorized to approve this application'))
    
    def _update_current_approval_line(self, state, remarks=None):
        self.ensure_one()
        current_line = self.approval_line_ids.filtered(
            lambda l: l.state == 'pending' and l.approver_id == self.env.user
        )
        if current_line:
            current_line[0].write({
                'state': state,
                'action_date': fields.Datetime.now(),
                'remarks': remarks or ''
            })
    
    def _all_approvals_completed(self):
        self.ensure_one()
        return all(line.state in ['approved', 'recommended'] for line in self.approval_line_ids)
    
    def _create_approval_activity(self):
        self.ensure_one()
        for approver in self.current_approver_ids:
            self.activity_schedule(
                'eams.mail_activity_application_approval',
                user_id=approver.id,
                summary=_('Application Approval Required: %s') % self.application_number,
                note=_('Please review and approve the application: %s') % self.subject
            )
    
    def _generate_document(self):
        self.ensure_one()
        if self.application_type_id.document_template_id:
            # Auto-generate document using template
            self.env['eams.application.document'].create({
                'application_id': self.id,
                'name': f'{self.application_type_id.name} - {self.employee_id.name}',
                'document_type': 'generated',
                'template_id': self.application_type_id.document_template_id.id,
            })
    
    def _send_notification(self, event):
        self.ensure_one()
        template_ref = f'eams.mail_template_application_{event}'
        try:
            template = self.env.ref(template_ref)
            template.send_mail(self.id, force_send=True)
        except Exception as e:
            _logger.warning(f'Email template {template_ref} not found: {e}')
    
    def _create_audit_log(self, action_type, description):
        self.ensure_one()
        self.env['eams.application.audit.log'].create({
            'application_id': self.id,
            'action_type': action_type,
            'description': description,
            'user_id': self.env.user.id,
            'action_date': fields.Datetime.now()
        })
    
    # ===========================
    # SMART BUTTONS
    # ===========================
    
    def action_view_documents(self):
        self.ensure_one()
        return {
            'name': _('Documents'),
            'type': 'ir.actions.act_window',
            'res_model': 'eams.application.document',
            'view_mode': 'tree,form',
            'domain': [('application_id', '=', self.id)],
            'context': {'default_application_id': self.id}
        }
    
    def action_view_audit_log(self):
        self.ensure_one()
        return {
            'name': _('Audit Trail'),
            'type': 'ir.actions.act_window',
            'res_model': 'eams.application.audit.log',
            'view_mode': 'tree',
            'domain': [('application_id', '=', self.id)],
        }
    
    # Portal methods
    def _compute_access_url(self):
        super()._compute_access_url()
        for application in self:
            application.access_url = f'/my/applications/{application.id}'