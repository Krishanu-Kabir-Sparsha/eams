# -*- coding: utf-8 -*-

from odoo import models, fields, api, _


class ApplicationAuditLog(models.Model):
    _name = 'eams.application.audit.log'
    _description = 'Application Audit Log'
    _order = 'action_date desc'
    _rec_name = 'description'

    application_id = fields.Many2one('eams.employee.application', string='Application', 
                                      required=True, ondelete='cascade', index=True)
    
    # Action Details
    action_type = fields.Selection([
        ('create', 'Created'),
        ('submit', 'Submitted'),
        ('review', 'Reviewed'),
        ('recommend', 'Recommended'),
        ('approve', 'Approved'),
        ('reject', 'Rejected'),
        ('issue', 'Issued'),
        ('cancel', 'Cancelled'),
        ('close', 'Closed'),
        ('state_change', 'State Changed'),
        ('document_upload', 'Document Uploaded'),
        ('payment', 'Payment Updated'),
        ('other', 'Other')
    ], string='Action Type', required=True, index=True)
    
    description = fields.Text(string='Description', required=True)
    user_id = fields.Many2one('res.users', string='User', required=True, 
                               default=lambda self: self.env.user)
    action_date = fields.Datetime(string='Action Date', required=True, 
                                    default=fields.Datetime.now)
    
    # Additional Context
    old_value = fields.Char(string='Old Value')
    new_value = fields.Char(string='New Value')
    ip_address = fields.Char(string='IP Address')
    
    # Related Information
    application_number = fields.Char(related='application_id.application_number', 
                                      string='Application No.', store=True)
    user_name = fields.Char(related='user_id.name', string='User Name', store=True)
    
    @api.model
    def create_log(self, application_id, action_type, description, old_value=None, new_value=None):
        """Helper method to create audit log"""
        return self.create({
            'application_id': application_id,
            'action_type': action_type,
            'description': description,
            'old_value': old_value,
            'new_value': new_value,
        })
    
    def name_get(self):
        result = []
        for record in self:
            name = f'[{record.action_date}] {record.description}'
            result.append((record.id, name))
        return result