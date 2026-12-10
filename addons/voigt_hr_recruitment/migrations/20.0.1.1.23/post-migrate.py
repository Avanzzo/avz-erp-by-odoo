def migrate(cr, version):
    from odoo import SUPERUSER_ID, api

    env = api.Environment(cr, SUPERUSER_ID, {})
    initial_stages = env['hr.recruitment.stage'].search([
        ('name', '=', 'Novo / triagem'),
        ('voigt_gate', '=', 'none'),
    ])
    initial_stages.write({'voigt_gate': 'matrix'})
