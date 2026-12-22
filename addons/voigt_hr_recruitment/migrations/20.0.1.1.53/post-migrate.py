def migrate(cr, version):
    """Atualiza os dados do módulo durante a migração da versão 20.0.1.1.53."""
    from odoo import SUPERUSER_ID, api

    env = api.Environment(cr, SUPERUSER_ID, {})
    env['voigt.onboarding']._migrate_followup_calendar_events()
