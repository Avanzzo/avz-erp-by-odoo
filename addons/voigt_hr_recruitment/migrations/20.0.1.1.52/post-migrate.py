def migrate(cr, version):
    """Atualiza os dados do módulo durante a migração da versão 20.0.1.1.52."""
    from odoo import SUPERUSER_ID, api

    env = api.Environment(cr, SUPERUSER_ID, {})
    stages = env['hr.recruitment.stage'].search([
        ('voigt_gate', '=', 'integration'), ('hired_stage', '=', True),
    ])
    if stages:
        env['hr.recruitment.stage']._voigt_get_or_create_shared_hired_integration_stage()
