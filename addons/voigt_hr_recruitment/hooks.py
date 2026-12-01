import unicodedata

from odoo import SUPERUSER_ID, api


def _normalize(value):
    decomposed = unicodedata.normalize('NFKD', value or '')
    return ''.join(character for character in decomposed if not unicodedata.combining(character)).upper()


def infer_job_profile(job):
    title = _normalize(job.name)
    department = _normalize(job.department_id.name)
    if title in ('MECANICO DE MANUTENCAO', 'MECANICO MANUTENCAO') and 'ELETRICA' not in title:
        return 'mechanic'
    if title in ('AUXILIAR DE PRODUCAO', 'AUX. DE PRODUCAO', 'AUX PRODUCAO'):
        if 'MOLDAGEM' in department:
            return 'production_moldagem'
        if 'REBARBACAO' in department or department == 'ACABAMENTO':
            return 'production_rebarbacao'
    return False


def seed_existing_job_competencies(env):
    jobs = env['hr.job'].with_context(active_test=False).search([])
    for job in jobs:
        profile = infer_job_profile(job)
        if profile and job.voigt_profile != profile:
            job.write({'voigt_profile': profile})
        job._load_voigt_competency_template()


def post_init_hook(env):
    seed_existing_job_competencies(env)
