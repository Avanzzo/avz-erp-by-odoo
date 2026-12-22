from datetime import timedelta

from odoo import Command, api, fields, models
from odoo.exceptions import UserError, ValidationError


class VoigtApplicantAssessment(models.Model):
    """Representa avaliação do candidato e centraliza suas regras de negócio no Odoo."""
    _name = 'voigt.applicant.assessment'
    _description = 'Voigt Applicant Assessment'
    _inherit = ['mail.thread']
    _order = 'assessment_date desc, id desc'

    @api.depends('applicant_id', 'applicant_id.display_name', 'assessment_type')
    def _compute_display_name(self):
        """Calcula informações derivadas para apresentar a situação atual do processo."""
        for assessment in self:
            assessment_label = dict(
                assessment._fields['assessment_type'].selection,
            ).get(assessment.assessment_type)
            applicant_label = assessment.applicant_id.display_name
            assessment.display_name = ' - '.join(
                label for label in (assessment_label, applicant_label) if label
            )

    applicant_id = fields.Many2one('hr.applicant', required=True, ondelete='cascade', index=True)
    assessment_type = fields.Selection([
        ('hr', 'Entrevista RH'), ('technical', 'Entrevista técnica'),
        ('director', 'Entrevista diretoria'), ('qae_01', 'QAE 01 / RQ 079'),
        ('qae_02', 'QAE 02 / RQ 081'), ('psychological', 'Avaliação organizacional'),
        ('probation', 'Avaliação de experiência'),
    ], required=True, tracking=True)
    assessor_id = fields.Many2one('res.users', required=True, default=lambda self: self.env.user, tracking=True)
    assessment_date = fields.Date(default=fields.Date.context_today, required=True, tracking=True)
    assessment_datetime = fields.Datetime(string='Assessment Date and Time', tracking=True)
    calendar_event_ids = fields.One2many(
        'calendar.event', 'voigt_assessment_id', string='Calendar Events', readonly=True,
    )
    calendar_event_id = fields.Many2one(
        'calendar.event', compute='_compute_calendar_event_id', string='Calendar Event',
    )
    revision = fields.Char(help='Revisão do formulário ou rubrica aplicada.')
    score = fields.Float(tracking=True, help='Pontuação total, quando aplicável.')
    maximum_score = fields.Float(default=100.0)
    cutoff_score = fields.Float(default=60.0, help='Corte da revisão aplicada; QAE 01 Rev. B usa 60/100.')
    result = fields.Selection([
        ('pending', 'Pendente'), ('approved', 'Apto'), ('rejected', 'Inapto'),
        ('conditional', 'Liberado condicional'),
    ], default='pending', required=True, tracking=True)
    comments = fields.Text(
        tracking=True, groups='voigt_hr_recruitment.group_voigt_recruitment_manager',
        help='Parecer de recrutamento. Não registrar informações clínicas ou diagnósticos.',
    )
    psychological_summary = fields.Text(
        groups='voigt_hr_recruitment.group_voigt_psychologist',
        help='Registrar somente parecer ocupacional resumido; não registrar diagnóstico ou notas clínicas.',
    )
    conditional_reason = fields.Text(
        string='Reason for Conditional Approval', tracking=True,
        groups='voigt_hr_recruitment.group_voigt_recruitment_manager',
    )
    conditional_approver_id = fields.Many2one('res.users', readonly=True, tracking=True)
    conditional_approved_at = fields.Datetime(readonly=True, tracking=True)
    criterion_ids = fields.One2many('voigt.applicant.assessment.criterion', 'assessment_id', string='Critérios da vaga')

    @api.depends('calendar_event_ids')
    def _compute_calendar_event_id(self):
        """Calcula informações derivadas para apresentar a situação atual do processo."""
        for assessment in self:
            assessment.calendar_event_id = assessment.calendar_event_ids[:1]

    def _get_local_assessment_date(self, value):
        """Apoia internamente o fluxo de negócio e mantém os registros relacionados consistentes."""
        local_datetime = fields.Datetime.context_timestamp(self, fields.Datetime.to_datetime(value))
        return local_datetime.date()

    @api.model_create_multi
    def create(self, vals_list):
        """Cria registros do processo, valida os dados iniciais e executa os vínculos necessários."""
        assessment_type_by_gate = {
            'screening': 'hr',
            'technical': 'technical',
            'director': 'director',
            'psychological': 'psychological',
        }
        for vals in vals_list:
            if not vals.get('assessment_type') and vals.get('applicant_id'):
                applicant = self.env['hr.applicant'].browse(vals['applicant_id'])
                vals['assessment_type'] = assessment_type_by_gate.get(
                    applicant.stage_id.voigt_gate, 'hr',
                )
            if vals.get('result', 'pending') != 'pending':
                raise ValidationError(self.env._('Assessments must start as pending. Use an assessment action to record a decision.'))
            if vals.get('assessment_datetime'):
                vals['assessment_date'] = self._get_local_assessment_date(vals['assessment_datetime'])
            assessment_type = vals.get('assessment_type')
            if assessment_type == 'qae_01':
                vals.setdefault('revision', 'RQ 079 Rev. B')
            elif assessment_type == 'qae_02':
                vals.setdefault('revision', 'RQ 081 Rev. B')
        assessments = super().create(vals_list)
        for assessment in assessments.filtered(lambda item: item.assessment_type == 'technical'):
            templates = self.env['voigt.assessment.criterion.template'].search([
                ('profile', '=', assessment.applicant_id.job_id.voigt_profile),
                ('assessment_type', '=', 'technical'), ('active', '=', True),
            ])
            if templates:
                assessment.criterion_ids = [Command.create({'name': template.name}) for template in templates]
        assessments._sync_calendar_event()
        return assessments

    def write(self, vals):
        """Atualiza registros e preserva as regras de negócio e os vínculos do processo."""
        protected_fields = {'result', 'conditional_approver_id', 'conditional_approved_at'}
        if protected_fields.intersection(vals):
            raise UserError(self.env._('Use an assessment action to record a decision.'))
        if {'score', 'maximum_score', 'cutoff_score'}.intersection(vals):
            vals = dict(vals, result='pending', conditional_approver_id=False, conditional_approved_at=False)
        else:
            vals = dict(vals)
        if vals.get('assessment_datetime'):
            vals['assessment_date'] = self._get_local_assessment_date(vals['assessment_datetime'])
        result = super().write(vals)
        if not self.env.context.get('skip_voigt_calendar_sync') and {
            'assessment_datetime', 'assessor_id', 'assessment_type', 'applicant_id',
        }.intersection(vals):
            self._sync_calendar_event()
        return result

    def _sync_calendar_event(self):
        """Apoia internamente o fluxo de negócio e mantém os registros relacionados consistentes."""
        Event = self.env['calendar.event']
        for assessment in self:
            event = assessment.calendar_event_id
            if not assessment.assessment_datetime:
                if event:
                    event.with_context(skip_voigt_calendar_sync=True).unlink()
                continue

            type_label = dict(assessment._fields['assessment_type'].selection).get(assessment.assessment_type)
            candidate = assessment.applicant_id.partner_name or assessment.applicant_id.name
            start = fields.Datetime.to_datetime(assessment.assessment_datetime)
            duration = event.duration if event else 1.0
            event_values = {
                'name': f'{type_label} - {candidate}',
                'start': assessment.assessment_datetime,
                'stop': fields.Datetime.to_string(start + timedelta(hours=duration)),
                'duration': duration,
                'user_id': assessment.assessor_id.id,
                'partner_ids': [Command.set(assessment.assessor_id.partner_id.ids)],
                'applicant_id': assessment.applicant_id.id,
                'voigt_assessment_id': assessment.id,
                'privacy': 'confidential',
                'show_as': 'busy',
                'alarm_ids': [Command.set([self.env.ref('calendar.alarm_notif_1').id])],
            }
            if event:
                event.with_context(skip_voigt_calendar_sync=True).write(event_values)
            else:
                Event.with_context(skip_voigt_calendar_sync=True).create(event_values)

    def action_open_calendar_event(self):
        """Executa uma ação do processo de RH e aplica as validações e transições correspondentes."""
        self.ensure_one()
        if not self.calendar_event_id:
            raise UserError(self.env._('Set the assessment date and time to create its calendar event.'))
        return {
            'type': 'ir.actions.act_window',
            'name': self.env._('Assessment appointment'),
            'res_model': 'calendar.event',
            'res_id': self.calendar_event_id.id,
            'view_mode': 'form',
            'target': 'current',
        }

    @api.constrains('score', 'maximum_score', 'cutoff_score', 'assessment_type')
    def _check_score(self):
        """Valida uma regra de negócio antes de permitir a continuidade da operação."""
        for assessment in self:
            if assessment.score < 0 or assessment.maximum_score <= 0 or assessment.score > assessment.maximum_score:
                raise ValidationError(self.env._('Assessment score must be between zero and the maximum score.'))
            if not 0 <= assessment.cutoff_score <= assessment.maximum_score:
                raise ValidationError(self.env._('The cutoff must be between zero and the maximum score.'))

    def action_evaluate(self):
        """Executa uma ação do processo de RH e aplica as validações e transições correspondentes."""
        for assessment in self:
            assessment._check_assessor()
            if assessment.assessment_type not in ('qae_01', 'qae_02'):
                raise UserError(self.env._('Scored evaluation is only available for QAE assessments.'))
            result = 'approved' if assessment.score >= assessment.cutoff_score else 'rejected'
            super(VoigtApplicantAssessment, assessment).write({'result': result})

    def action_mark_approved(self):
        """Executa uma ação do processo de RH e aplica as validações e transições correspondentes."""
        blocked_messages = []
        for assessment in self:
            assessment._check_assessor()
            if assessment.assessment_type in ('qae_01', 'qae_02'):
                raise UserError(self.env._('Use the score calculation for QAE assessments.'))
            super(VoigtApplicantAssessment, assessment).write({'result': 'approved'})
            message = assessment._advance_applicant_after_approval()
            if message:
                blocked_messages.append(message)
        if blocked_messages:
            return {
                'type': 'ir.actions.client',
                'tag': 'display_notification',
                'params': {
                    'title': self.env._('Aprovação cancelada; etapa não avançada'),
                    'message': '\n'.join(blocked_messages),
                    'type': 'warning',
                    'sticky': True,
                    'next': {'type': 'ir.actions.client', 'tag': 'soft_reload'},
                },
            }

    def _advance_applicant_after_approval(self):
        """Apoia internamente o fluxo de negócio e mantém os registros relacionados consistentes."""
        self.ensure_one()
        gate_by_assessment = {
            'hr': 'screening',
            'technical': 'technical',
            'director': 'director',
            'psychological': 'psychological',
        }
        expected_gate = gate_by_assessment.get(self.assessment_type)
        applicant = self.applicant_id
        current_stage = applicant.stage_id
        if not expected_gate or not current_stage or current_stage.voigt_gate != expected_gate:
            return False

        if expected_gate == 'director' and not self.env.user.has_group('base.group_system'):
            director_approvals = applicant.voigt_assessment_ids.filtered(
                lambda item: item.assessment_type == 'director'
                and item.result in ('approved', 'conditional')
            )
            if len(director_approvals.mapped('assessor_id')) < 2:
                return False

        current_order = (current_stage.sequence, current_stage.id)
        next_stage = self.env['hr.recruitment.stage'].search([
            ('sequence', '>=', current_stage.sequence),
        ], order='sequence, id').filtered(lambda stage: (
            (stage.sequence, stage.id) > current_order
            and (not stage.job_ids or applicant.job_id in stage.job_ids)
        ))[:1]
        if not next_stage:
            return False

        try:
            with self.env.cr.savepoint():
                applicant.write({'stage_id': next_stage.id})
        except UserError as error:
            super(VoigtApplicantAssessment, self).write({'result': 'pending'})
            return self.env._(
                '%(reason)s O resultado da avaliação voltou para Pendente.', reason=str(error),
            )
        return False

    def action_mark_rejected(self):
        """Executa uma ação do processo de RH e aplica as validações e transições correspondentes."""
        for assessment in self:
            assessment._check_assessor()
            if assessment.assessment_type in ('qae_01', 'qae_02'):
                raise UserError(self.env._('Use the score calculation for QAE assessments.'))
            super(VoigtApplicantAssessment, assessment).write({'result': 'rejected'})

    def action_approve_conditionally(self):
        """Executa uma ação do processo de RH e aplica as validações e transições correspondentes."""
        is_system_admin = self.env.user.has_group('base.group_system')
        if not self.env.user.has_group('voigt_hr_recruitment.group_voigt_recruitment_manager') and not is_system_admin:
            raise UserError(self.env._('Only Voigt recruitment managers can grant conditional approval.'))
        self.ensure_one()
        if self.assessor_id == self.env.user and not is_system_admin:
            raise UserError(self.env._('The assessor cannot approve their own conditional assessment.'))
        return {
            'type': 'ir.actions.act_window',
            'name': self.env._('Conditional Approval'),
            'res_model': 'voigt.assessment.conditional.approval.wizard',
            'view_mode': 'form',
            'target': 'new',
            'context': {'default_assessment_id': self.id},
        }

    def _apply_conditional_approval(self, reason):
        """Apoia internamente o fluxo de negócio e mantém os registros relacionados consistentes."""
        is_system_admin = self.env.user.has_group('base.group_system')
        if not self.env.user.has_group('voigt_hr_recruitment.group_voigt_recruitment_manager') and not is_system_admin:
            raise UserError(self.env._('Only Voigt recruitment managers can grant conditional approval.'))
        for assessment in self:
            if not reason or not reason.strip():
                raise UserError(self.env._('A reason is required for conditional approval.'))
            if assessment.assessor_id == self.env.user and not is_system_admin:
                raise UserError(self.env._('The assessor cannot approve their own conditional assessment.'))
            super(VoigtApplicantAssessment, assessment).write({
                'conditional_reason': reason.strip(),
                'result': 'conditional',
                'conditional_approver_id': self.env.user.id,
                'conditional_approved_at': fields.Datetime.now(),
            })

    def _check_assessor(self):
        """Valida uma regra de negócio antes de permitir a continuidade da operação."""
        self.ensure_one()
        if self.assessor_id != self.env.user and not self.env.user.has_group(
            'voigt_hr_recruitment.group_voigt_recruitment_manager'
        ):
            raise UserError(self.env._('Only the assigned assessor or a Voigt recruitment manager can record this decision.'))
