from odoo import Command, fields, models


class CalendarEvent(models.Model):
    """Representa CalendarEvent e centraliza suas regras de negócio no Odoo."""
    _inherit = 'calendar.event'

    voigt_assessment_id = fields.Many2one(
        'voigt.applicant.assessment', string='Voigt Assessment',
        ondelete='cascade', index=True, copy=False,
    )
    voigt_onboarding_id = fields.Many2one(
        'voigt.onboarding', string='Integração Voigt',
        ondelete='cascade', index=True, copy=False,
    )
    voigt_onboarding_event_type = fields.Selection([
        ('evaluation', 'Avaliação RQ 006'),
        ('probation_followup', 'Acompanhamento da experiência'),
    ], string='Tipo de evento RQ 006', copy=False, index=True)

    _voigt_assessment_unique_event = models.Constraint(
        'UNIQUE(voigt_assessment_id)',
        'Each Voigt assessment can only have one calendar event.',
    )
    _voigt_onboarding_unique_event = models.Constraint(
        'UNIQUE(voigt_onboarding_id, voigt_onboarding_event_type)',
        'Each RQ 006 follow-up date can only have one calendar event.',
    )

    def write(self, vals):
        """Atualiza registros e preserva as regras de negócio e os vínculos do processo."""
        result = super().write(vals)
        if self.env.context.get('skip_voigt_calendar_sync'):
            return result

        for event in self.filtered('voigt_assessment_id'):
            assessment_values = {}
            if 'start' in vals:
                assessment_values['assessment_datetime'] = event.start
            if 'user_id' in vals and event.user_id:
                assessment_values['assessor_id'] = event.user_id.id
                event.with_context(skip_voigt_calendar_sync=True).write({
                    'partner_ids': [Command.set(event.user_id.partner_id.ids)],
                })
            if assessment_values:
                event.voigt_assessment_id.sudo().with_context(
                    skip_voigt_calendar_sync=True,
                ).write(assessment_values)
        for event in self.filtered('voigt_onboarding_id'):
            onboarding_values = {}
            if {'start', 'start_date', 'allday'}.intersection(vals):
                date_value = event.start_date if event.allday else fields.Datetime.context_timestamp(
                    event, event.start,
                ).date()
                date_field = (
                    'evaluation_date' if event.voigt_onboarding_event_type == 'evaluation'
                    else 'probation_followup_date'
                )
                onboarding_values[date_field] = date_value
            if 'user_id' in vals and event.user_id:
                onboarding_values['followup_user_id'] = event.user_id.id
                event.with_context(skip_voigt_onboarding_calendar_sync=True).write({
                    'partner_ids': [Command.set(event.user_id.partner_id.ids)],
                })
            if onboarding_values:
                event.voigt_onboarding_id.sudo().write(onboarding_values)
        return result

    def unlink(self):
        """Remove registros respeitando as restrições aplicáveis ao processo."""
        assessments = self.filtered('voigt_assessment_id').mapped('voigt_assessment_id')
        onboarding_events = [
            (event.voigt_onboarding_id, event.voigt_onboarding_event_type)
            for event in self.filtered('voigt_onboarding_id')
        ]
        result = super().unlink()
        if assessments and not self.env.context.get('skip_voigt_calendar_sync'):
            assessments.sudo().with_context(skip_voigt_calendar_sync=True).write({
                'assessment_datetime': False,
            })
        if not self.env.context.get('skip_voigt_onboarding_calendar_sync'):
            for onboarding, event_type in onboarding_events:
                date_field = (
                    'evaluation_date' if event_type == 'evaluation'
                    else 'probation_followup_date'
                )
                onboarding.sudo().with_context(
                    skip_voigt_onboarding_calendar_sync=True,
                ).write({date_field: False})
        return result
