# -*- coding: utf-8 -*-

from odoo import models, fields, api, _
from odoo.exceptions import ValidationError


class PaymentWaiverWizard(models.TransientModel):
    _name = 'eams.payment.waiver.wizard'
    _description = 'Payment Waiver Wizard'

    payment_id = fields.Many2one('eams.application.payment', string='Payment', required=True)
    reason = fields.Text(string='Waiver Reason', required=True)

    def action_waive(self):
        self.ensure_one()
        if not self.reason:
            raise ValidationError(_('Please provide a reason for waiving payment'))
        
        self.payment_id.waive_payment(self.reason)
        return {'type': 'ir.actions.act_window_close'}