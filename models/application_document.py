# -*- coding: utf-8 -*-

from odoo import models, fields, api, _
from odoo.exceptions import UserError
import base64


class ApplicationDocument(models.Model):
    _name = 'eams.application.document'
    _description = 'Application Document'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _order = 'create_date desc'

    name = fields.Char(string='Document Name', required=True, tracking=True)
    application_id = fields.Many2one('eams.employee.application', string='Application', 
                                      required=True, ondelete='cascade')
    
    # Document Type
    document_type = fields.Selection([
        ('generated', 'Auto-Generated'),
        ('uploaded', 'Manually Uploaded'),
        ('scanned', 'Scanned Copy')
    ], string='Type', default='uploaded', required=True)
    
    # Template (for auto-generated)
    template_id = fields.Many2one('eams.document.template', string='Template')
    
    # File Storage
    document_data = fields.Binary(string='Document', attachment=True)
    document_filename = fields.Char(string='Filename')
    document_url = fields.Char(string='Document URL', compute='_compute_document_url')
    
    # Metadata
    version = fields.Integer(string='Version', default=1)
    is_active_version = fields.Boolean(string='Active Version', default=True)
    issued_date = fields.Date(string='Issued Date')
    issued_by = fields.Many2one('res.users', string='Issued By')
    
    # Security
    is_confidential = fields.Boolean(related='application_id.is_confidential', 
                                      string='Confidential', store=True)
    
    # Access Control
    employee_can_view = fields.Boolean(string='Employee Can View', default=True)
    employee_can_download = fields.Boolean(string='Employee Can Download', default=True)
    
    # Related Information
    application_number = fields.Char(related='application_id.application_number', 
                                      string='Application No.', store=True)
    employee_id = fields.Many2one(related='application_id.employee_id', 
                                   string='Employee', store=True)
    
    @api.depends('document_data', 'document_filename')
    def _compute_document_url(self):
        base_url = self.env['ir.config_parameter'].sudo().get_param('web.base.url')
        for record in self:
            if record.id:
                record.document_url = f'{base_url}/web/content/eams.application.document/{record.id}/document_data/{record.document_filename}'
            else:
                record.document_url = False
    
    @api.model_create_multi
    def create(self, vals_list):
        documents = super().create(vals_list)
        for doc in documents:
            if doc.document_type == 'generated' and doc.template_id:
                doc._generate_document_from_template()
        return documents
    
    def _generate_document_from_template(self):
        """Generate document from QWeb template"""
        self.ensure_one()
        
        if not self.template_id:
            raise UserError(_('No template specified for document generation'))
        
        # Generate PDF using report
        if self.template_id.report_id:
            pdf_content = self.template_id.report_id._render_qweb_pdf(
                self.template_id.report_id.id, 
                [self.application_id.id]
            )[0]
            
            self.write({
                'document_data': base64.b64encode(pdf_content),
                'document_filename': f'{self.application_id.application_number}_{self.name}.pdf',
                'issued_date': fields.Date.context_today(self),
                'issued_by': self.env.user.id
            })
    
    def action_regenerate(self):
        """Regenerate document from template"""
        self.ensure_one()
        if self.document_type != 'generated':
            raise UserError(_('Only auto-generated documents can be regenerated'))
        
        self._generate_document_from_template()
        return True
    
    def action_download(self):
        """Download document"""
        self.ensure_one()
        return {
            'type': 'ir.actions.act_url',
            'url': self.document_url,
            'target': 'new',
        }
    
    def action_create_new_version(self):
        """Create new version of document"""
        self.ensure_one()
        
        # Deactivate current version
        self.write({'is_active_version': False})
        
        # Create new version
        new_version = self.copy({
            'version': self.version + 1,
            'is_active_version': True
        })
        
        return {
            'type': 'ir.actions.act_window',
            'res_model': 'eams.application.document',
            'res_id': new_version.id,
            'view_mode': 'form',
            'target': 'current',
        }