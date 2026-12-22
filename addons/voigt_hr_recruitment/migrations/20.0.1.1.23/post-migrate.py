def migrate(cr, version):
    """Atualiza os dados do módulo durante a migração da versão 20.0.1.1.23."""
    from odoo import SUPERUSER_ID, api

    env = api.Environment(cr, SUPERUSER_ID, {})
    initial_stages = env['hr.recruitment.stage'].search([
        ('name', '=', 'Novo / triagem'),
        ('voigt_gate', '=', 'none'),
    ])
    initial_stages.write({'voigt_gate': 'matrix'})
