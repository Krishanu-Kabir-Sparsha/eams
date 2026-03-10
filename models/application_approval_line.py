# -*- coding: utf-8 -*-

from odoo import models, fields, api, _


class ApplicationApprovalLine(models.Model):
    _name = 'eams.application.approval.line'
    _description = 'Application Approval Line'
    _order = 'sequence, id'

    application_id = fields.Many2one('eams.employee.application', string='Application', 
                                      required=True, ondelete='cascade')
    sequence = fields.Integer(string='Sequence', default=10)
    
    # Approver Information
    approver_id = fields.Many2one('res.users', string='Approver', required=True)
    role = fields.Selection([
        ('manager', 'Line Manager'),
        ('dept_head', 'Department Head'),
        ('hr', 'HR Officer'),
        ('legal', 'Legal/Admin'),
        ('accounts', 'Accounts'),
        ('other', 'Other')
    ], string='Role', required=True)
    
    # Approval State
    state = fields.Selection([
        ('pending', 'Pending'),
        ('in_progress', 'In Progress'),
        ('recommended', 'Recommended'),
        ('approved', 'Approved'),
        ('rejected', 'Rejected')
    ], string='Status', default='pending', required=True)
    
    # Action Details
    action_date = fields.Datetime(string='Action Date')
    remarks = fields.Text(string='Remarks')
    
    # Display Information
    approver_name = fields.Char(related='approver_id.name', string='Approver Name', store=True)
    application_number = fields.Char(related='application_id.application_number', 
                                      string='Application No.', store=True)
    
    def name_get(self):
        result = []
        for record in self:
            name = f'{record.application_id.application_number} - {record.approver_id.name} ({dict(self._fields["role"].selection).get(record.role)})'
            result.append((record.id, name))
        return result