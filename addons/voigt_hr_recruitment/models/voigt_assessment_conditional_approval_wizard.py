from odoo import fields, models
from odoo.exceptions import UserError


class VoigtAssessmentConditionalApprovalWizard(models.TransientModel):
    """Representa assistente de aprovação condicional da avaliação e centraliza suas regras de negócio no Odoo."""
    _name = 'voigt.assessment.conditional.approval.wizard'
    _description = 'Voigt Assessment Conditional Approval Wizard'

    assessment_id = fields.Many2one(
        'voigt.applicant.assessment', string='Assessment', required=True, readonly=True,
    )
    applicant_id = fields.Many2one(
        related='assessment_id.applicant_id', string='Applicant', readonly=True,
    )
    assessment_type = fields.Selection(
        related='assessment_id.assessment_type', string='Assessment Type', readonly=True,
    )
    reason = fields.Text(string='Reason for Conditional Approval', required=True)

    def action_confirm(self):
        """Executa uma ação do processo de RH e aplica as validações e transições correspondentes."""
        self.ensure_one()
        is_system_admin = self.env.user.has_group('base.group_system')
        is_voigt_manager = self.env.user.has_group(
            'voigt_hr_recruitment.group_voigt_recruitment_manager',
        )
        if not (is_voigt_manager or is_system_admin):
            raise UserError(self.env._('Only Voigt recruitment managers can grant conditional approval.'))
        if not self.reason or not self.reason.strip():
            raise UserError(self.env._('A reason is required for conditional approval.'))
        self.assessment_id._apply_conditional_approval(self.reason)
        return {'type': 'ir.actions.act_window_close'}
