from datetime import timedelta

from odoo import Command, api, fields, models
from odoo.exceptions import UserError, ValidationError


class VoigtOnboarding(models.Model):
    """Representa processo de integração do colaborador e centraliza suas regras de negócio no Odoo."""
    _name = 'voigt.onboarding'
    _description = 'Voigt Onboarding (RQ 006)'
    _rec_name = 'name'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _order = 'id desc'

    name = fields.Char(
        string='Integração', compute='_compute_name', store=True, readonly=True,
    )
    applicant_id = fields.Many2one('hr.applicant', required=True, ondelete='restrict', index=True)
    employee_id = fields.Many2one(related='applicant_id.employee_id', readonly=True, store=True)
    admission_date = fields.Date(required=True, tracking=True)
    profile = fields.Selection(related='applicant_id.job_id.voigt_profile', store=True, readonly=True)
    hr_training_done = fields.Boolean(tracking=True)
    quality_training_done = fields.Boolean(tracking=True)
    safety_training_done = fields.Boolean(tracking=True)
    operational_training_done = fields.Boolean(tracking=True)
    operational_trainer_id = fields.Many2one('hr.employee', tracking=True, help='Líder ou Anjo da Guarda responsável pelo treinamento no posto.')
    technical_documents_done = fields.Boolean(tracking=True, help='Fichas técnicas e especificações repassadas ao colaborador.')
    production_area = fields.Selection([
        ('rebarbacao', 'Acabamento / Rebarbação'), ('moldagem', 'Moldagem'),
    ], tracking=True)
    production_task_trained = fields.Boolean(tracking=True, help='Tarefa específica do setor repassada sob supervisão.')
    ppe_issue_verified = fields.Boolean(tracking=True, help='EPIs do posto e treinamento de uso conferidos.')
    mechanic_equipment_training = fields.Boolean(tracking=True, help='Equipamentos e rotinas de manutenção aplicáveis repassados.')
    practical_done = fields.Boolean(tracking=True, help='Item PRÁTICO do RQ 006 concluído.')
    practical_approved_by_id = fields.Many2one('res.users', readonly=True, tracking=True)
    practical_approved_at = fields.Datetime(readonly=True, tracking=True)
    evaluation_date = fields.Date(help='Avaliação de habilidades e atitudes, prevista entre 15 e 30 dias.')
    probation_followup_date = fields.Date(help='Avaliação intermediária de 30 ou 45 dias, quando necessária.')
    followup_user_id = fields.Many2one(
        'res.users', string='Responsável pelo acompanhamento', required=True,
        default=lambda self: self.env.user, domain=[('active', '=', True), ('share', '=', False)],
        help='Usuário responsável por receber os lembretes das datas RQ 006 no Calendário.',
    )
    calendar_event_ids = fields.One2many(
        'calendar.event', 'voigt_onboarding_id', string='Eventos de acompanhamento', readonly=True,
    )
    evaluation_event_id = fields.Many2one(
        'calendar.event', compute='_compute_calendar_events', string='Evento da avaliação',
    )
    probation_followup_event_id = fields.Many2one(
        'calendar.event', compute='_compute_calendar_events', string='Evento do acompanhamento',
    )
    final_evaluation = fields.Selection([
        ('pending', 'Pendente'), ('confirmed', 'Efetivado'),
        ('extended', 'Adequação / acompanhamento'), ('ended', 'Encerrado'),
    ], default='pending', required=True, tracking=True)
    evaluation_notes = fields.Text(tracking=True)
    skill_ids = fields.One2many('voigt.onboarding.skill', 'onboarding_id', string='Avaliação RQ 006')
    departure_request_ids = fields.One2many(
        'voigt.employee.departure.request', 'onboarding_id',
        string='Solicitação de desligamento RQ 078', compute='_compute_departure_request_ids',
        readonly=True,
    )
    final_evaluation_by_id = fields.Many2one('res.users', readonly=True, tracking=True)
    final_evaluation_at = fields.Datetime(readonly=True, tracking=True)

    @api.depends('applicant_id.display_name')
    def _compute_name(self):
        """Calcula informações derivadas para apresentar a situação atual do processo."""
        for onboarding in self:
            candidate_name = onboarding.applicant_id.display_name or ''
            onboarding.name = self.env._(
                'Integração RQ 006 - %(candidate)s', candidate=candidate_name,
            )

    @api.depends('applicant_id')
    def _compute_departure_request_ids(self):
        """Calcula informações derivadas para apresentar a situação atual do processo."""
        for onboarding in self:
            onboarding.departure_request_ids = self.env['voigt.employee.departure.request']
        requests = self.env['voigt.employee.departure.request'].search(
            [('onboarding_id', 'in', self.ids)], order='id desc',
        )
        latest_by_onboarding = {}
        for request in requests:
            latest_by_onboarding.setdefault(request.onboarding_id.id, request)
        for onboarding in self:
            onboarding.departure_request_ids = latest_by_onboarding.get(
                onboarding.id, self.env['voigt.employee.departure.request'],
            )

    @api.model_create_multi
    def create(self, vals_list):
        """Cria registros do processo, valida os dados iniciais e executa os vínculos necessários."""
        for vals in vals_list:
            protected_fields = {
                'practical_done', 'practical_approved_by_id', 'practical_approved_at',
                'final_evaluation', 'final_evaluation_by_id', 'final_evaluation_at',
            }
            if protected_fields.intersection(vals):
                raise ValidationError(self.env._('New onboarding records must start without practical or final approvals.'))
            admission_date = fields.Date.to_date(vals.get('admission_date'))
            applicant = self.env['hr.applicant'].browse(vals.get('applicant_id'))
            if applicant and not applicant.employee_id:
                raise ValidationError(self.env._(
                    'Create the employee record from the hired application before opening RQ 006 onboarding.'
                ))
            if applicant.job_id.voigt_profile == 'production_rebarbacao':
                vals.setdefault('production_area', 'rebarbacao')
            elif applicant.job_id.voigt_profile == 'production_moldagem':
                vals.setdefault('production_area', 'moldagem')
            if admission_date and not vals.get('evaluation_date'):
                vals['evaluation_date'] = admission_date + timedelta(days=15)
            if admission_date and not vals.get('probation_followup_date'):
                vals['probation_followup_date'] = admission_date + timedelta(days=30)
        onboardings = super().create(vals_list)
        templates = self.env['voigt.onboarding.skill.template'].search([('active', '=', True)])
        for onboarding in onboardings:
            onboarding.skill_ids = [Command.create({
                'sequence': template.sequence, 'kind': template.kind, 'name': template.name,
            }) for template in templates]
        onboardings._sync_calendar_events()
        return onboardings

    def write(self, vals):
        """Atualiza registros e preserva as regras de negócio e os vínculos do processo."""
        protected_fields = {
            'practical_done', 'practical_approved_by_id', 'practical_approved_at',
            'final_evaluation', 'final_evaluation_by_id', 'final_evaluation_at',
        }
        if protected_fields.intersection(vals):
            raise UserError(self.env._('Use the practical release action to record PRÁTICO approval.'))
        result = super().write(vals)
        if not self.env.context.get('skip_voigt_onboarding_calendar_sync') and {
            'evaluation_date', 'probation_followup_date', 'followup_user_id', 'applicant_id',
        }.intersection(vals):
            self._sync_calendar_events()
        return result

    @api.depends('calendar_event_ids', 'calendar_event_ids.voigt_onboarding_event_type')
    def _compute_calendar_events(self):
        """Calcula informações derivadas para apresentar a situação atual do processo."""
        for onboarding in self:
            onboarding.evaluation_event_id = onboarding.calendar_event_ids.filtered(
                lambda event: event.voigt_onboarding_event_type == 'evaluation'
            )[:1]
            onboarding.probation_followup_event_id = onboarding.calendar_event_ids.filtered(
                lambda event: event.voigt_onboarding_event_type == 'probation_followup'
            )[:1]

    def _sync_calendar_events(self):
        """Apoia internamente o fluxo de negócio e mantém os registros relacionados consistentes."""
        Event = self.env['calendar.event']
        alarm = self.env.ref('calendar.alarm_notif_5')
        for onboarding in self:
            candidate_name = onboarding.employee_id.name or onboarding.applicant_id.display_name
            for event_type, date_field, event_label in (
                ('evaluation', 'evaluation_date', 'Avaliação RQ 006'),
                ('probation_followup', 'probation_followup_date', 'Acompanhamento da experiência'),
            ):
                event = onboarding.calendar_event_ids.filtered(
                    lambda item: item.voigt_onboarding_event_type == event_type
                )[:1]
                date_value = onboarding[date_field]
                if not date_value:
                    if event:
                        event.with_context(skip_voigt_onboarding_calendar_sync=True).unlink()
                    continue
                event_values = {
                    'name': f'{event_label} - {candidate_name}',
                    'allday': True,
                    'start_date': date_value,
                    'stop_date': date_value,
                    'user_id': onboarding.followup_user_id.id,
                    'partner_ids': [Command.set(onboarding.followup_user_id.partner_id.ids)],
                    'applicant_id': onboarding.applicant_id.id,
                    'voigt_onboarding_id': onboarding.id,
                    'voigt_onboarding_event_type': event_type,
                    'privacy': 'confidential',
                    'show_as': 'busy',
                    'alarm_ids': [Command.set(alarm.ids)],
                    'description': self.env._(
                        'Lembrete interno do RQ 006. Confirme a data aplicável no contrato e com RH/DP.'
                    ),
                }
                if event:
                    event.with_context(skip_voigt_onboarding_calendar_sync=True).write(event_values)
                else:
                    Event.with_context(skip_voigt_onboarding_calendar_sync=True).create(event_values)

    @api.model
    def _migrate_followup_calendar_events(self):
        """Apoia internamente o fluxo de negócio e mantém os registros relacionados consistentes."""
        onboardings = self.search([])
        administrator = self.env.ref('base.user_admin')
        for onboarding in onboardings:
            responsible = onboarding.applicant_id.recruiter_id.user_id or onboarding.create_uid
            if not responsible.active or responsible.share:
                responsible = onboarding.create_uid
            if not responsible.active or responsible.share:
                responsible = administrator
            if onboarding.followup_user_id != responsible:
                onboarding.write({'followup_user_id': responsible.id})
        onboardings._sync_calendar_events()

    def _action_open_followup_event(self, event_type):
        """Apoia internamente o fluxo de negócio e mantém os registros relacionados consistentes."""
        self.ensure_one()
        event = self.calendar_event_ids.filtered(
            lambda item: item.voigt_onboarding_event_type == event_type
        )[:1]
        if not event:
            raise UserError(self.env._('Defina a data para criar o evento no Calendário.'))
        return {
            'type': 'ir.actions.act_window', 'name': event.name,
            'res_model': 'calendar.event', 'res_id': event.id,
            'view_mode': 'form', 'target': 'current',
        }

    def action_open_evaluation_event(self):
        """Executa uma ação do processo de RH e aplica as validações e transições correspondentes."""
        return self._action_open_followup_event('evaluation')

    def action_open_probation_followup_event(self):
        """Executa uma ação do processo de RH e aplica as validações e transições correspondentes."""
        return self._action_open_followup_event('probation_followup')

    _applicant_unique = models.UniqueIndex('(applicant_id)')

    @api.constrains('profile', 'production_area')
    def _check_production_area(self):
        """Valida uma regra de negócio antes de permitir a continuidade da operação."""
        area_by_profile = {
            'production_rebarbacao': 'rebarbacao', 'production_moldagem': 'moldagem',
        }
        for onboarding in self:
            expected_area = area_by_profile.get(onboarding.profile)
            if expected_area and onboarding.production_area and onboarding.production_area != expected_area:
                raise ValidationError(self.env._('The production area must match the position profile.'))

    @api.constrains('followup_user_id')
    def _check_followup_user(self):
        """Valida uma regra de negócio antes de permitir a continuidade da operação."""
        for onboarding in self:
            if onboarding.followup_user_id and (
                not onboarding.followup_user_id.active or onboarding.followup_user_id.share
            ):
                raise ValidationError(self.env._(
                    'The RQ 006 follow-up responsible must be an active internal user.'
                ))

    def action_approve_practical(self):
        """Executa uma ação do processo de RH e aplica as validações e transições correspondentes."""
        if not self.env.user.has_group('voigt_hr_recruitment.group_voigt_recruitment_manager'):
            raise UserError(self.env._('Only Voigt recruitment managers can approve practical release.'))
        for onboarding in self:
            if not onboarding.hr_training_done or not onboarding.quality_training_done or not onboarding.safety_training_done:
                raise UserError(self.env._('Complete RH, Quality and Safety training before approving practical release.'))
            if not onboarding.operational_training_done or not onboarding.technical_documents_done:
                raise UserError(self.env._('Complete operational training and document handover before practical release.'))
            if not onboarding.operational_trainer_id:
                raise UserError(self.env._('Assign a leader or Guardian Angel before practical release.'))
            if onboarding.profile in ('production_rebarbacao', 'production_moldagem') and (
                not onboarding.production_area or not onboarding.production_task_trained or not onboarding.ppe_issue_verified
            ):
                raise UserError(self.env._('Complete position-specific task training and PPE verification before practical release.'))
            if onboarding.profile == 'mechanic' and not onboarding.mechanic_equipment_training:
                raise UserError(self.env._('Complete maintenance equipment training before practical release.'))
            super(VoigtOnboarding, onboarding).write({
                'practical_done': True, 'practical_approved_by_id': self.env.user.id,
                'practical_approved_at': fields.Datetime.now(),
            })

    def action_confirm_effective(self):
        """Executa uma ação do processo de RH e aplica as validações e transições correspondentes."""
        self._action_finalize_evaluation('confirmed')

    def action_extend_probation(self):
        """Executa uma ação do processo de RH e aplica as validações e transições correspondentes."""
        self._action_finalize_evaluation('extended')

    def action_end_probation(self):
        """Executa uma ação do processo de RH e aplica as validações e transições correspondentes."""
        self.ensure_one()
        if not self.employee_id:
            raise UserError(self.env._('Crie o registro de funcionário antes de iniciar a integração RQ 006.'))
        if not (
            self.env.user.has_group('voigt_hr_recruitment.group_voigt_recruitment_manager')
            or self.env.user.has_group('base.group_system')
        ):
            raise UserError(self.env._('Somente gestores Voigt ou administradores do sistema podem solicitar o desligamento no período de experiência.'))
        existing_request = self.env['voigt.employee.departure.request'].search(
            [('onboarding_id', '=', self.id)], order='id desc', limit=1,
        )
        if existing_request:
            return existing_request.action_open_form()
        return {
            'type': 'ir.actions.act_window', 'name': self.env._('Solicitação de desligamento RQ 078'),
            'res_model': 'voigt.employee.departure.request', 'view_mode': 'form', 'target': 'new',
            'context': {
                'default_onboarding_id': self.id, 'default_employee_id': self.employee_id.id,
                'default_applicant_id': self.applicant_id.id,
            },
        }

    def action_mark_ended_after_departure(self):
        """Executa uma ação do processo de RH e aplica as validações e transições correspondentes."""
        self.ensure_one()
        departure = self.env['voigt.employee.departure.request'].search([
            ('onboarding_id', '=', self.id), ('state', '=', 'completed'),
        ], limit=1)
        if not departure:
            raise UserError(self.env._('Aplique o desligamento aprovado pela RQ 078 antes de encerrar a integração.'))
        super(VoigtOnboarding, self).write({
            'final_evaluation': 'ended', 'final_evaluation_by_id': self.env.user.id,
            'final_evaluation_at': fields.Datetime.now(),
        })

    def _action_finalize_evaluation(self, result):
        """Apoia internamente o fluxo de negócio e mantém os registros relacionados consistentes."""
        if not self.env.user.has_group('voigt_hr_recruitment.group_voigt_recruitment_manager'):
            raise UserError(self.env._('Only Voigt recruitment managers can record the final evaluation.'))
        for onboarding in self:
            if not onboarding.skill_ids or any(skill.rating is False for skill in onboarding.skill_ids):
                raise UserError(self.env._('Rate every RQ 006 skill and attitude before the final decision.'))
            super(VoigtOnboarding, onboarding).write({
                'final_evaluation': result, 'final_evaluation_by_id': self.env.user.id,
                'final_evaluation_at': fields.Datetime.now(),
            })
