def migrate(cr, version):
    from odoo import SUPERUSER_ID, api

    env = api.Environment(cr, SUPERUSER_ID, {})
    env['res.company'].search([])._voigt_hide_existing_managed_applicant_properties()
