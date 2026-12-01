from odoo import SUPERUSER_ID, api
from odoo.addons.voigt_hr_recruitment.hooks import seed_existing_job_competencies


def migrate(cr, version):
    """Seed matrices on confidently identified legacy jobs, preserving user-created rows."""
    env = api.Environment(cr, SUPERUSER_ID, {})
    seed_existing_job_competencies(env)
