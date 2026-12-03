from odoo import api, fields, models
from odoo.exceptions import UserError, ValidationError


class HrApplicant(models.Model):
    _inherit = 'hr.applicant'

    voigt_assessment_ids = fields.One2many('voigt.applicant.assessment', 'applicant_id', string='Avaliações Voigt')
    voigt_hr_interview_result = fields.Selection(
        selection=[
            ('pending', 'Pendente'), ('approved', 'Apto'), ('rejected', 'Inapto'),
            ('conditional', 'Liberado condicional'),
        ], string='Entrevista RH', compute='_compute_voigt_interview_results',
        compute_sudo=True, readonly=True,
    )
    voigt_technical_interview_result = fields.Selection(
        selection=[
            ('pending', 'Pendente'), ('approved', 'Apto'), ('rejected', 'Inapto'),
            ('conditional', 'Liberado condicional'),
        ], string='Entrevista técnica', compute='_compute_voigt_interview_results',
        compute_sudo=True, readonly=True,
    )
    voigt_document_ids = fields.One2many('voigt.applicant.document', 'applicant_id', string='Checklist admissional')
    voigt_onboarding_ids = fields.One2many('voigt.onboarding', 'applicant_id', string='Integração')
    voigt_competency_ids = fields.One2many(
        related='job_id.voigt_competency_ids', string='Matriz de Competências da vaga', readonly=True,
    )
    voigt_checklist_complete = fields.Boolean(compute='_compute_voigt_checklist_complete')
    voigt_occupational_assessment_ids = fields.One2many(
        'voigt.occupational.assessment', 'applicant_id', string='Avaliações ocupacionais',
    )
    voigt_occupational_fitness = fields.Selection([
        ('not_requested', 'Não solicitado'), ('pending', 'Pendente'),
        ('fit', 'Apto'), ('unfit', 'Inapto'),
    ], compute='_compute_voigt_occupational_fitness', groups='voigt_hr_recruitment.group_voigt_recruitment_manager')

    @api.depends(
        'voigt_assessment_ids.assessment_type', 'voigt_assessment_ids.result',
        'voigt_assessment_ids.assessment_date', 'voigt_assessment_ids.assessment_datetime',
    )
    def _compute_voigt_interview_results(self):
        assessments = self.env['voigt.applicant.assessment'].sudo().search_fetch(
            [
                ('applicant_id', 'in', self.ids),
                ('assessment_type', 'in', ['hr', 'technical']),
            ],
            ['applicant_id', 'assessment_type', 'result', 'assessment_date', 'assessment_datetime'],
            order='assessment_date desc, id desc',
        )
        latest_by_applicant_and_type = {}
        for assessment in assessments:
            key = (assessment.applicant_id.id, assessment.assessment_type)
            latest_by_applicant_and_type.setdefault(key, assessment.result)
        for applicant in self:
            applicant.voigt_hr_interview_result = latest_by_applicant_and_type.get(
                (applicant.id, 'hr'), False,
            )
            applicant.voigt_technical_interview_result = latest_by_applicant_and_type.get(
                (applicant.id, 'technical'), False,
            )

    @api.depends('voigt_occupational_assessment_ids.status')
    def _compute_voigt_occupational_fitness(self):
        assessments = self.env['voigt.occupational.assessment'].sudo().search_fetch(
            [('applicant_id', 'in', self.ids)], ['applicant_id', 'status'], order='id desc',
        )
        status_by_applicant = {}
        for assessment in assessments:
            status_by_applicant.setdefault(assessment.applicant_id.id, assessment.status)
        for applicant in self:
            applicant.voigt_occupational_fitness = status_by_applicant.get(applicant.id, 'not_requested')

    @api.depends('voigt_document_ids.state', 'voigt_document_ids.required')
    def _compute_voigt_checklist_complete(self):
        documents = self.env['voigt.applicant.document'].sudo().search_fetch(
            [('applicant_id', 'in', self.ids), ('required', '=', True)], ['applicant_id', 'state']
        )
        documents_by_applicant = {}
        for document in documents:
            documents_by_applicant.setdefault(document.applicant_id.id, []).append(document.state)
        for applicant in self:
            states = documents_by_applicant.get(applicant.id, [])
            applicant.voigt_checklist_complete = bool(states) and all(
                state in ('verified', 'waived') for state in states
            )

    @api.model_create_multi
    def create(self, vals_list):
        if any('voigt_occupational_fitness' in vals for vals in vals_list):
            raise ValidationError(self.env._('Occupational fitness is computed from its restricted assessment record.'))
        applicants = super().create(vals_list)
        for applicant in applicants:
            templates = self.env['voigt.applicant.document.template'].sudo().search([
                ('active', '=', True), ('profile', 'in', ['all', applicant.job_id.voigt_profile]),
            ])
            self.env['voigt.applicant.document'].sudo().create([
                {
                    'applicant_id': applicant.id, 'name': template.name,
                    'sequence': template.sequence, 'required': template.required,
                }
                for template in templates
            ])
        applicants._create_voigt_onboarding_for_hired()
        return applicants

    def write(self, vals):
        if 'voigt_occupational_fitness' in vals:
            raise UserError(self.env._('Occupational fitness is computed from its restricted assessment record.'))
        if 'stage_id' in vals:
            target_stage = self.env['hr.recruitment.stage'].browse(vals['stage_id'])
            for applicant in self:
                for stage in applicant._voigt_gates_crossed_before(target_stage):
                    applicant._check_voigt_stage_gate(stage.voigt_gate)
        result = super().write(vals)
        if 'stage_id' in vals:
            self._create_voigt_onboarding_for_hired()
        return result

    def _voigt_gates_crossed_before(self, target_stage):
        self.ensure_one()
        current_stage = self.stage_id
        if not current_stage:
            return self.env['hr.recruitment.stage']
        current_order = (current_stage.sequence, current_stage.id)
        target_order = (target_stage.sequence, target_stage.id)
        if target_order <= current_order:
            return self.env['hr.recruitment.stage']
        stages = self.env['hr.recruitment.stage'].search([
            ('sequence', '>=', current_stage.sequence),
            ('sequence', '<=', target_stage.sequence),
            ('voigt_gate', '!=', 'none'),
        ], order='sequence, id')
        return stages.filtered(lambda stage: (
            current_order <= (stage.sequence, stage.id) < target_order
            and (not stage.job_ids or self.job_id in stage.job_ids)
        ))

    def _check_voigt_stage_gate(self, gate):
        self.ensure_one()
        if gate == 'screening' and not self.voigt_assessment_ids.filtered(
            lambda item: item.assessment_type == 'hr' and item.result in ('approved', 'conditional')
        ):
            raise UserError(self.env._(
                'Complete and approve the RH screening assessment before leaving this stage.'
            ))
        if gate == 'technical' and not self.voigt_assessment_ids.filtered(
            lambda item: item.assessment_type == 'technical' and item.result in ('approved', 'conditional')
        ):
            raise UserError(self.env._(
                'Complete and approve the technical assessment before leaving this stage.'
            ))
        if gate == 'director':
            director_assessments = self.voigt_assessment_ids.filtered(
                lambda item: item.assessment_type == 'director' and item.result in ('approved', 'conditional')
            )
            if len(director_assessments.mapped('assessor_id')) < 2:
                raise UserError(self.env._(
                    'Registre e aprove as entrevistas da diretoria por dois avaliadores diferentes antes de avançar.'
                ))
        if gate == 'psychological' and not self.voigt_assessment_ids.filtered(
            lambda item: item.assessment_type == 'psychological' and item.result in ('approved', 'conditional')
        ):
            raise UserError(self.env._(
                'Registre e aprove a avaliação organizacional antes de avançar.'
            ))
        if gate == 'medical' and self.sudo().voigt_occupational_fitness != 'fit':
            raise UserError(self.env._(
                'Registre o resultado Apto da avaliação ocupacional antes de avançar.'
            ))
        if gate == 'admission' and not self.voigt_checklist_complete:
            raise UserError(self.env._(
                'Verify or formally waive all required admission checklist items before leaving this stage.'
            ))
        occupational_fitness = self.sudo().voigt_occupational_fitness
        if gate == 'offer' and occupational_fitness != 'fit':
            raise UserError(self.env._(
                'The authorized occupational fitness result must be Apto before leaving this stage.'
            ))
        if gate == 'offer':
            if not self.voigt_checklist_complete:
                raise UserError(self.env._(
                    'Complete the required admission checklist before leaving this stage.'
                ))
            if not self.job_id.voigt_request_id or self.job_id.voigt_request_id.state != 'approved':
                raise UserError(self.env._(
                    'The linked RQ 077 request must be approved before leaving this stage.'
                ))

    def _create_voigt_onboarding_for_hired(self):
        # Odoo closes the recruitment application when it reaches a Hired Stage;
        # the employee is created separately with the native Create Employee action.
        # RQ 006 is an employee onboarding record and must not precede that link.
        hired_applicants = self.filtered(
            lambda applicant: applicant.stage_id.hired_stage and applicant.employee_id
        )
        if not hired_applicants:
            return
        existing_applicant_ids = self.env['voigt.onboarding'].sudo().search_fetch(
            [('applicant_id', 'in', hired_applicants.ids)], ['applicant_id']
        ).mapped('applicant_id').ids
        applicants_to_initialize = hired_applicants.filtered(lambda applicant: applicant.id not in existing_applicant_ids)
        if applicants_to_initialize:
            self.env['voigt.onboarding'].sudo().create([
                {'applicant_id': applicant.id, 'admission_date': fields.Date.context_today(self)}
                for applicant in applicants_to_initialize
            ])

    def create_employee_from_applicant(self):
        action = super().create_employee_from_applicant()
        self._create_voigt_onboarding_for_hired()
        return action

    def action_request_occupational_fitness(self):
        if not self.env.user.has_group('voigt_hr_recruitment.group_voigt_recruitment_manager'):
            raise UserError(self.env._('Only Voigt recruitment managers can request occupational assessment.'))
        for applicant in self:
            self.env['voigt.occupational.assessment'].create({
                'applicant_id': applicant.id,
            })
