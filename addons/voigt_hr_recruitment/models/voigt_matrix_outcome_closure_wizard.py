from odoo import fields, models


class VoigtMatrixOutcomeClosureWizard(models.TransientModel):
    """Representa assistente de encerramento por resultado da matriz e centraliza suas regras de negócio no Odoo."""
    _name = 'voigt.matrix.outcome.closure.wizard'
    _description = 'Encerramento de candidatura por resultado da matriz Voigt'

    applicant_id = fields.Many2one('hr.applicant', required=True, readonly=True)
    refuse_reason_id = fields.Many2one('hr.applicant.refuse.reason', required=True, string='Motivo do encerramento')
    talent_pool_id = fields.Many2one('hr.talent.pool', required=True, string='Banco de talentos')

    def action_confirm(self):
        """Executa uma ação do processo de RH e aplica as validações e transições correspondentes."""
        self.ensure_one()
        return self.applicant_id.action_voigt_close_for_matrix_outcome(
            self.refuse_reason_id.id, self.talent_pool_id.id,
        )
