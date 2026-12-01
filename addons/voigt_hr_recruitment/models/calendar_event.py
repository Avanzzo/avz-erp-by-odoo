from odoo import Command, fields, models


class CalendarEvent(models.Model):
    _inherit = 'calendar.event'

    voigt_assessment_id = fields.Many2one(
        'voigt.applicant.assessment', string='Voigt Assessment',
        ondelete='cascade', index=True, copy=False,
    )

    _voigt_assessment_unique_event = models.Constraint(
        'UNIQUE(voigt_assessment_id)',
        'Each Voigt assessment can only have one calendar event.',
    )

    def write(self, vals):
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
        return result

    def unlink(self):
        assessments = self.filtered('voigt_assessment_id').mapped('voigt_assessment_id')
        result = super().unlink()
        if assessments and not self.env.context.get('skip_voigt_calendar_sync'):
            assessments.sudo().with_context(skip_voigt_calendar_sync=True).write({
                'assessment_datetime': False,
            })
        return result
