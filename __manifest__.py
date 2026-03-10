# -*- coding: utf-8 -*-
{
    'name': 'Employee Application Management System (EAMS)',
    'version': '18.0.1.0.0',
    'category': 'Human Resources',
    'summary': 'Employee request and approval system for documents, certificates, and official content',
    'description': """
        Employee Application Management System (EAMS)
        ==============================================
        
        A comprehensive employee self-service application system that enables:
        
        * Digital submission of document/certificate requests
        * Multi-level configurable approval workflows
        * Paid and non-paid request handling
        * Automated document generation
        * Role-based access control
        * Full audit trail and compliance reporting
        * Employee self-service portal
        * SLA management and notifications
        
        Key Features:
        -------------
        - Configurable application types
        - Sequential and parallel approval routing
        - Payment integration (CE-compatible)
        - QWeb-based document generation
        - Comprehensive activity and notification system
        - Department and role-based workflows
        - Complete audit logging
        - Mobile-responsive interface
    """,
    'author': 'Your Company',
    'website': 'https://www.yourcompany.com',
    'license': 'AGPL-3',
    'depends': [
        'base',
        'hr',
        'mail',
        'portal',
        'web',
    ],
    'data': [
        # Security
        'security/eams_security.xml',
        'security/ir.model.access.csv',
        
        # Data
        'data/application_type_data.xml',
        'data/mail_template_data.xml',
        'data/sequence_data.xml',
        
        # Views - Configuration
        'views/application_type_views.xml',
        'views/workflow_config_views.xml',
        
        # Views - Core
        'views/employee_application_views.xml',
        'views/application_approval_views.xml',
        'views/application_document_views.xml',
        
        # Views - Dashboards
        'views/employee_dashboard_views.xml',
        'views/authority_dashboard_views.xml',
        
        # Reports
        'reports/application_report_template.xml',
        'reports/audit_report_views.xml',
        
        # Portal
        'views/portal_templates.xml',
        
        # Menu
        'views/menu_views.xml',
    ],
    'assets': {
        'web.assets_backend': [
            'eams/static/src/css/eams.css',
            'eams/static/src/js/eams_dashboard.js',
        ],
        'web.assets_frontend': [
            'eams/static/src/css/portal.css',
        ],
    },
    'demo': [
        'demo/demo_data.xml',
    ],
    'images': ['static/description/banner.png'],
    'installable': True,
    'application': True,
    'auto_install': False,
    'post_init_hook': 'post_init_hook',
}