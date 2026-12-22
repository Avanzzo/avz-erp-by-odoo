def migrate(cr, version):
    """Atualiza os dados do módulo durante a migração da versão 20.0.1.1.25."""
    from odoo import SUPERUSER_ID, api

    env = api.Environment(cr, SUPERUSER_ID, {})
    env['res.company'].search([])._voigt_hide_existing_managed_applicant_properties()
