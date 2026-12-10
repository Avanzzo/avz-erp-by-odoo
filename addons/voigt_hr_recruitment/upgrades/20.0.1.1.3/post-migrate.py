from odoo import SUPERUSER_ID, api


def migrate(cr, version):
    """Backfill the existing company properties for positions already linked to an RQ 077."""
    env = api.Environment(cr, SUPERUSER_ID, {})
    requests = env['voigt.recruitment.request'].search([('requested_job_id', '!=', False)])
    requests._link_requested_jobs()
    linked_jobs = env['hr.job'].search([('voigt_request_id', '!=', False)])
    for job in linked_jobs:
        job.voigt_request_id._sync_voigt_request_properties(job)
