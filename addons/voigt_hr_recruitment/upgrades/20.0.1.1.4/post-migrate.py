from odoo import SUPERUSER_ID, api
from odoo.addons.voigt_hr_recruitment.hooks import seed_existing_job_competencies


def migrate(cr, version):
    """Atualiza os dados do módulo durante a migração da versão 20.0.1.1.4."""
    env = api.Environment(cr, SUPERUSER_ID, {})
    seed_existing_job_competencies(env)
