from odoo import fields, models
from odoo.exceptions import AccessError


class HrJob(models.Model):
    """Representa Job e centraliza suas regras de negócio no Odoo."""
    _inherit = 'hr.job'

    voigt_profile = fields.Selection([
        ('administrative', 'Administrativo'), ('production_rebarbacao', 'Auxiliar de Produção - Rebarbação'),
        ('production_moldagem', 'Auxiliar de Produção - Moldagem'),
        ('mechanic', 'Mecânico de Manutenção'), ('other', 'Outro'),
    ], string='Perfil do processo Voigt', default='other', tracking=True)
    voigt_request_id = fields.Many2one('voigt.recruitment.request', string='Solicitação RQ 077', check_company=True, tracking=True)
    voigt_request_state = fields.Selection(related='voigt_request_id.state', string='Status da RQ 077', readonly=True)
    voigt_request_reason = fields.Selection(related='voigt_request_id.reason', string='Motivo da abertura', readonly=True)
    voigt_request_employment_type = fields.Selection(
        related='voigt_request_id.employment_type', string='Tipo de contratação da RQ 077', readonly=True,
    )
    voigt_request_quantity = fields.Integer(related='voigt_request_id.quantity', string='Quantidade solicitada', readonly=True)
    voigt_request_salary_reference = fields.Char(
        related='voigt_request_id.salary_reference', string='Referência salarial da RQ 077', readonly=True,
    )
    voigt_request_work_schedule = fields.Text(
        related='voigt_request_id.work_schedule', string='Jornada da RQ 077', readonly=True,
    )
    voigt_request_justification = fields.Text(
        related='voigt_request_id.justification', string='Justificativa da RQ 077', readonly=True,
    )

    def write(self, vals):
        """Atualiza registros e preserva as regras de negócio e os vínculos do processo."""
        if 'voigt_profile' in vals and not self.env.user.has_group(
            'voigt_hr_recruitment.group_voigt_recruitment_manager'
        ):
            raise AccessError(self.env._('Somente gerentes de recrutamento Voigt podem alterar o perfil da posição.'))
        return super().write(vals)
