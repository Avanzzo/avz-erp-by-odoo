def migrate(cr, version):
    from odoo import SUPERUSER_ID, api

    env = api.Environment(cr, SUPERUSER_ID, {})
    jobs_without_matrix = env['hr.job'].search([
        ('voigt_profile', '!=', False),
        ('voigt_competency_ids', '=', False),
    ])
    applicants = env['hr.applicant'].search([
        ('active', '=', True),
        ('job_id', 'in', jobs_without_matrix.ids),
    ])
    applicants._voigt_ensure_empty_matrix_defaults()
