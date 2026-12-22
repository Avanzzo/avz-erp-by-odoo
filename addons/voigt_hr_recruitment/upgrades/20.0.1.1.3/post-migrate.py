from odoo import SUPERUSER_ID, api


def migrate(cr, version):
    """Atualiza os dados do módulo durante a migração da versão 20.0.1.1.3."""
    env = api.Environment(cr, SUPERUSER_ID, {})
    requests = env['voigt.recruitment.request'].search([('requested_job_id', '!=', False)])
    requests._link_requested_jobs()
    linked_jobs = env['hr.job'].search([('voigt_request_id', '!=', False)])
    for job in linked_jobs:
        job.voigt_request_id._sync_voigt_request_properties(job)
