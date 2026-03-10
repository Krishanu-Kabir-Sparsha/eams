/** @odoo-module **/

import { Component } from "@odoo/owl";
import { registry } from "@web/core/registry";

/**
 * EAMS Dashboard Component (Odoo 18 OWL)
 * Placeholder for future dashboard analytics.
 */
class EAMSDashboard extends Component {
    static template = "eams.EAMSDashboardWidget";
    static props = ["*"];

    setup() {
        // Custom dashboard logic here
    }
}

registry.category("actions").add("eams_dashboard_widget", EAMSDashboard);
