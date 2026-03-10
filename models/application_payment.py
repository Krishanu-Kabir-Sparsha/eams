# -*- coding: utf-8 -*-

from odoo import models, fields, api, _
from odoo.exceptions import ValidationError


class ApplicationPayment(models.Model):
    _name = 'eams.application.payment'
    _description = 'Application Payment'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _order = 'payment_date desc'

    name = fields.Char(string='Payment Reference', required=True, copy=False,
                       default=lambda self: _('New'))
    application_id = fields.Many2one('eams.employee.application', string='Application', 
                                      required=True, ondelete='cascade')
    
    # Payment Details
    amount = fields.Float(string='Amount', required=True, digits='Product Price', tracking=True)
    currency_id = fields.Many2one('res.currency', string='Currency', 
                                   required=True, default=lambda self: self.env.company.currency_id)
    
    # Payment Method
    payment_method = fields.Selection([
        ('cash', 'Cash'),
        ('bank_transfer', 'Bank Transfer'),
        ('cheque', 'Cheque'),
        ('online', 'Online Payment'),
        ('deduction', 'Salary Deduction'),
        ('waived', 'Waived')
    ], string='Payment Method', required=True, default='cash', tracking=True)
    
    # Payment Status
    state = fields.Selection([
        ('draft', 'Draft'),
        ('pending', 'Pending'),
        ('paid', 'Paid'),
        ('waived', 'Waived'),
        ('cancelled', 'Cancelled')
    ], string='Status', default='draft', required=True, tracking=True)
    
    # Payment Information
    payment_date = fields.Date(string='Payment Date', tracking=True)
    payment_reference = fields.Char(string='Reference No.', tracking=True)
    bank_name = fields.Char(string='Bank Name')
    cheque_number = fields.Char(string='Cheque Number')
    transaction_id = fields.Char(string='Transaction ID')
    
    # Waiver Details
    waiver_reason = fields.Text(string='Waiver Reason')
    waived_by = fields.Many2one('res.users', string='Waived By')
    waiver_date = fields.Date(string='Waiver Date')
    
    # Related Information
    employee_id = fields.Many2one(related='application_id.employee_id', 
                                   string='Employee', store=True)
    application_number = fields.Char(related='application_id.application_number', 
                                      string='Application No.', store=True)
    
    # Accounting (CE-safe, optional)
    journal_id = fields.Many2one('account.journal', string='Payment Journal')
    move_id = fields.Many2one('account.move', string='Journal Entry', readonly=True)
    
    # Notes
    notes = fields.Text(string='Notes')
    
    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if vals.get('name', _('New')) == _('New'):
                vals['name'] = self.env['ir.sequence'].next_by_code(
                    'eams.application.payment') or _('New')
        return super().create(vals_list)
    
    def action_confirm_payment(self):
        """Confirm payment received"""
        self.ensure_one()
        
        if self.state != 'pending':
            raise ValidationError(_('Only pending payments can be confirmed'))
        
        self.write({
            'state': 'paid',
            'payment_date': fields.Date.context_today(self)
        })
        
        # Update application payment status
        if self.application_id:
            self.application_id.write({'payment_state': 'paid'})
        
        # Create accounting entry if journal configured
        if self.journal_id:
            self._create_accounting_entry()
        
        return True
    
    def action_waive_payment(self):
        """Waive payment"""
        self.ensure_one()
        
        return {
            'name': _('Waive Payment'),
            'type': 'ir.actions.act_window',
            'res_model': 'eams.payment.waiver.wizard',
            'view_mode': 'form',
            'target': 'new',
            'context': {'default_payment_id': self.id}
        }
    
    def waive_payment(self, reason):
        """Mark payment as waived"""
        self.ensure_one()
        
        self.write({
            'state': 'waived',
            'waiver_reason': reason,
            'waived_by': self.env.user.id,
            'waiver_date': fields.Date.context_today(self)
        })
        
        # Update application payment status
        if self.application_id:
            self.application_id.write({'payment_state': 'waived'})
        
        return True
    
    def action_cancel(self):
        """Cancel payment"""
        self.ensure_one()
        
        if self.state == 'paid':
            raise ValidationError(_('Cannot cancel a paid payment'))
        
        self.write({'state': 'cancelled'})
        
        return True
    
    def _create_accounting_entry(self):
        """Create accounting entry (CE-safe)"""
        self.ensure_one()
        
        # This is optional and only works if account module is installed
        if not self.env['ir.module.module'].search([('name', '=', 'account'), ('state', '=', 'installed')]):
            return
        
        # Create simple journal entry
        # Implementation depends on company's chart of accounts
        # This is a placeholder for actual accounting integration
        pass