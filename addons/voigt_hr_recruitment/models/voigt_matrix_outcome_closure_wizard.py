from odoo import fields, models


class VoigtMatrixOutcomeClosureWizard(models.TransientModel):
    _name = 'voigt.matrix.outcome.closure.wizard'
    _description = 'Encerramento de candidatura por resultado da matriz Voigt'

    applicant_id = fields.Many2one('hr.applicant', required=True, readonly=True)
    refuse_reason_id = fields.Many2one('hr.applicant.refuse.reason', required=True, string='Motivo do encerramento')
    talent_pool_id = fields.Many2one('hr.talent.pool', required=True, string='Banco de talentos')

    def action_confirm(self):
        self.ensure_one()
        return self.applicant_id.action_voigt_close_for_matrix_outcome(
            self.refuse_reason_id.id, self.talent_pool_id.id,
        )
