import unicodedata

from odoo import api, fields, models
from odoo.exceptions import UserError, ValidationError
from odoo.tools import is_html_empty


class HrApplicant(models.Model):
    """Representa Applicant e centraliza suas regras de negócio no Odoo."""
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
    voigt_qae_result = fields.Selection(
        selection=[
            ('pending', 'Pendente'), ('approved', 'Apto'), ('rejected', 'Inapto'),
            ('conditional', 'Condicional em análise'),
        ], string='Resultado QAE (RQ 079 / RQ 081)', compute='_compute_voigt_qae_result',
        compute_sudo=True, readonly=True,
    )
    voigt_document_result = fields.Selection(
        selection=[
            ('not_started', 'Não iniciada'), ('pending', 'Pendente'),
            ('partial', 'Parcial'), ('completed', 'Concluída'),
        ], string='Conferência documental (RQ 052)', compute='_compute_voigt_document_result',
        readonly=True,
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
    voigt_offer_decision = fields.Selection([
        ('pending', 'Aguardando decisão'), ('accepted', 'Proposta aceita'), ('refused', 'Proposta recusada'),
    ], string='Decisão da proposta', default='pending', readonly=True, copy=False, tracking=True)
    voigt_offer_actions_visible = fields.Boolean(compute='_compute_voigt_offer_actions_visible')
    voigt_stage_transition_locked = fields.Boolean(compute='_compute_voigt_stage_transition_locked')
    voigt_matrix_adherence = fields.Selection([
        ('pending', 'Pendente'),
        ('meets', 'Atende aos requisitos avaliados'),
        ('does_not_meet', 'Não atende aos requisitos avaliados'),
        ('exception', 'Exceção em análise'),
    ], string='Aderência à Matriz de Competências', compute='_compute_voigt_matrix_adherence',
        inverse='_inverse_voigt_matrix_adherence', compute_sudo=True)

    @api.constrains('company_id', 'job_id')
    def _check_voigt_applicant_job_company(self):
        """Valida uma regra de negócio antes de permitir a continuidade da operação."""
        for applicant in self:
            if (
                applicant.job_id.company_id
                and applicant.company_id != applicant.job_id.company_id
            ):
                raise ValidationError(self.env._(
                    'A candidatura e a vaga devem pertencer à mesma empresa.'
                ))

    @api.depends('active', 'stage_id.voigt_gate', 'voigt_offer_decision', 'employee_id')
    def _compute_voigt_offer_actions_visible(self):
        """Calcula informações derivadas para apresentar a situação atual do processo."""
        for applicant in self:
            applicant.voigt_offer_actions_visible = bool(
                applicant.active
                and applicant.stage_id.voigt_gate == 'offer_decision'
                and applicant.voigt_offer_decision == 'pending'
                and not applicant.employee_id
            )

    @api.depends('stage_id.voigt_gate', 'voigt_offer_decision')
    def _compute_voigt_stage_transition_locked(self):
        """Calcula informações derivadas para apresentar a situação atual do processo."""
        for applicant in self:
            applicant.voigt_stage_transition_locked = bool(
                applicant.voigt_offer_decision == 'refused'
                or applicant.stage_id.voigt_gate == 'offer_decision'
            )

    @api.depends(
        'voigt_assessment_ids.assessment_type', 'voigt_assessment_ids.result',
        'voigt_assessment_ids.assessment_date', 'voigt_assessment_ids.assessment_datetime',
    )
    def _compute_voigt_interview_results(self):
        """Calcula informações derivadas para apresentar a situação atual do processo."""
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

    @api.depends(
        'voigt_assessment_ids.assessment_type', 'voigt_assessment_ids.result',
        'voigt_assessment_ids.assessment_date', 'voigt_assessment_ids.assessment_datetime',
    )
    def _compute_voigt_qae_result(self):
        """Calcula informações derivadas para apresentar a situação atual do processo."""
        assessments = self.env['voigt.applicant.assessment'].sudo().search_fetch(
            [
                ('applicant_id', 'in', self.ids),
                ('assessment_type', 'in', ['qae_01', 'qae_02']),
            ],
            ['applicant_id', 'result', 'assessment_date', 'assessment_datetime'],
            order='assessment_date desc, id desc',
        )
        latest_by_applicant = {}
        for assessment in assessments:
            latest_by_applicant.setdefault(assessment.applicant_id.id, assessment.result)
        for applicant in self:
            applicant.voigt_qae_result = latest_by_applicant.get(applicant.id, False)

    @api.depends('voigt_document_ids.state', 'voigt_document_ids.required')
    def _compute_voigt_document_result(self):
        """Calcula informações derivadas para apresentar a situação atual do processo."""
        for applicant in self:
            required_documents = applicant.voigt_document_ids.filtered('required')
            if not required_documents:
                applicant.voigt_document_result = False
                continue
            states = required_documents.mapped('state')
            if all(state in ('verified', 'waived') for state in states):
                result = 'completed'
            elif all(state == 'not_requested' for state in states):
                result = 'not_started'
            elif any(state in ('received', 'verified', 'waived') for state in states):
                result = 'partial'
            else:
                result = 'pending'
            applicant.voigt_document_result = result

    @api.model
    def _voigt_normalize_matrix_text(self, value):
        """Apoia internamente o fluxo de negócio e mantém os registros relacionados consistentes."""
        value = unicodedata.normalize('NFKD', value or '')
        return ''.join(char for char in value if not unicodedata.combining(char)).casefold().strip()

    def _voigt_matrix_property_definition(self):
        """Apoia internamente o fluxo de negócio e mantém os registros relacionados consistentes."""
        self.ensure_one()
        labels = {'aderencia a matriz de competencias', 'adesao a matriz de competencias'}
        return next((definition for definition in self.company_id.applicant_properties_definition
                     if self._voigt_normalize_matrix_text(definition.get('string')) in labels), False)

    def _voigt_has_competency_matrix(self):
        """Apoia internamente o fluxo de negócio e mantém os registros relacionados consistentes."""
        self.ensure_one()
        return bool(self.job_id and self.job_id.voigt_competency_ids)

    def _voigt_matrix_property_value(self):
        """Apoia internamente o fluxo de negócio e mantém os registros relacionados consistentes."""
        self.ensure_one()
        definition = self._voigt_matrix_property_definition()
        if not definition or definition.get('type') != 'selection':
            return False, False
        value = (self.applicant_properties or {}).get(definition['name'])
        option = next((item for item in (definition.get('selection') or []) if item[0] == value), False)
        return (value, option) if option else (value, False)

    def _voigt_ensure_empty_matrix_defaults(self):
        """Apoia internamente o fluxo de negócio e mantém os registros relacionados consistentes."""
        for applicant in self:
            if not applicant.job_id or applicant._voigt_has_competency_matrix():
                continue
            definition = applicant._voigt_matrix_property_definition()
            if not definition or definition.get('type') != 'selection':
                continue
            value = (applicant.applicant_properties or {}).get(definition['name'])
            if value:
                continue
            meets_option = next((
                item for item in (definition.get('selection') or [])
                if applicant._voigt_normalize_matrix_text(item[1]) == 'atende aos requisitos avaliados'
            ), False)
            if meets_option:
                applicant.with_context(voigt_skip_matrix_default=True).write({
                    'applicant_properties': {definition['name']: meets_option[0]},
                })

    @api.onchange('job_id')
    def _onchange_job_id_voigt_empty_matrix_default(self):
        """Apoia internamente o fluxo de negócio e mantém os registros relacionados consistentes."""
        for applicant in self:
            if not applicant.job_id or applicant._voigt_has_competency_matrix():
                continue
            definition = applicant._voigt_matrix_property_definition()
            if not definition or definition.get('type') != 'selection':
                continue
            properties = dict(applicant.applicant_properties or {})
            if properties.get(definition['name']):
                continue
            meets_option = next((
                item for item in (definition.get('selection') or [])
                if applicant._voigt_normalize_matrix_text(item[1]) == 'atende aos requisitos avaliados'
            ), False)
            if meets_option:
                properties[definition['name']] = meets_option[0]
                applicant.applicant_properties = properties

    def _voigt_matrix_adherence_decision(self):
        """Apoia internamente o fluxo de negócio e mantém os registros relacionados consistentes."""
        self.ensure_one()
        _value, option = self._voigt_matrix_property_value()
        if not option:
            return 'meets' if self.job_id and not self._voigt_has_competency_matrix() else False
        label = self._voigt_normalize_matrix_text(option[1])
        if label == 'pendente':
            return 'pending'
        if label == 'atende aos requisitos avaliados':
            return 'meets'
        if label == 'nao atende aos requisitos avaliados':
            return 'does_not_meet'
        if label == 'excecao em analise':
            return 'exception'
        return False

    @api.depends(
        'applicant_properties', 'company_id.applicant_properties_definition',
        'job_id.voigt_competency_ids',
    )
    def _compute_voigt_matrix_adherence(self):
        """Calcula informações derivadas para apresentar a situação atual do processo."""
        for applicant in self:
            applicant.voigt_matrix_adherence = applicant._voigt_matrix_adherence_decision()

    def _inverse_voigt_matrix_adherence(self):
        """Apoia internamente o fluxo de negócio e mantém os registros relacionados consistentes."""
        display_labels = {
            'pending': 'pendente',
            'meets': 'atende aos requisitos avaliados',
            'does_not_meet': 'nao atende aos requisitos avaliados',
            'exception': 'excecao em analise',
        }
        for applicant in self:
            definition = applicant._voigt_matrix_property_definition()
            if not definition or definition.get('type') != 'selection':
                raise UserError(applicant.env._(
                    'Configure a propriedade de seleção “Aderência à Matriz de Competências” para esta empresa.'
                ))
            label = display_labels.get(applicant.voigt_matrix_adherence)
            option = next((
                item for item in (definition.get('selection') or [])
                if applicant._voigt_normalize_matrix_text(item[1]) == label
            ), False)
            if not option:
                raise UserError(applicant.env._(
                    'A opção selecionada não está configurada na propriedade de aderência à matriz.'
                ))
            properties = dict(applicant.applicant_properties or {})
            properties[definition['name']] = option[0]
            applicant.applicant_properties = properties

    def _check_voigt_matrix_adherence(self):
        """Valida uma regra de negócio antes de permitir a continuidade da operação."""
        self.ensure_one()
        definition = self._voigt_matrix_property_definition()
        if not definition or definition.get('type') != 'selection':
            raise UserError(self.env._(
                'Configure a propriedade de seleção “Aderência à Matriz de Competências” para esta empresa.'
            ))
        decision = self._voigt_matrix_adherence_decision()
        if decision == 'meets':
            return
        if decision == 'exception':
            if is_html_empty(self.applicant_notes or ''):
                raise UserError(self.env._(
                    'Registre a justificativa da exceção na aba Nota antes de avançar.'
                ))
            return
        if decision in ('pending', 'does_not_meet'):
            raise UserError(self.env._(
                'A candidatura não pode avançar com este resultado. Use “Encerrar e enviar ao banco de talentos” para concluir o processo.'
            ))
        raise UserError(self.env._(
            'Preencha “Aderência à Matriz de Competências” antes de avançar a candidatura.'
        ))

    @api.depends('voigt_occupational_assessment_ids.status')
    def _compute_voigt_occupational_fitness(self):
        """Calcula informações derivadas para apresentar a situação atual do processo."""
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
        """Calcula informações derivadas para apresentar a situação atual do processo."""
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

    def _voigt_required_documents_requested(self):
        """Apoia internamente o fluxo de negócio e mantém os registros relacionados consistentes."""
        self.ensure_one()
        documents = self.env['voigt.applicant.document'].sudo().search_fetch(
            [('applicant_id', '=', self.id), ('required', '=', True)], ['state'],
        )
        return bool(documents) and all(document.state != 'not_requested' for document in documents)

    def _voigt_advance_to_next_stage(self, expected_gate):
        """Apoia internamente o fluxo de negócio e mantém os registros relacionados consistentes."""
        self.ensure_one()
        current_stage = self.stage_id
        if not current_stage or current_stage.voigt_gate != expected_gate:
            return False
        current_order = (current_stage.sequence, current_stage.id)
        next_stage = self.env['hr.recruitment.stage'].search([
            ('sequence', '>=', current_stage.sequence),
        ], order='sequence, id').filtered(lambda stage: (
            (stage.sequence, stage.id) > current_order
            and (not stage.job_ids or self.job_id in stage.job_ids)
        ))[:1]
        if not next_stage:
            return False
        try:
            with self.env.cr.savepoint():
                self.write({'stage_id': next_stage.id})
        except UserError as error:
            return error
        return True

    def _voigt_advance_after_checklist_request(self):
        """Apoia internamente o fluxo de negócio e mantém os registros relacionados consistentes."""
        self.ensure_one()
        if not self._voigt_required_documents_requested():
            return False
        return self._voigt_advance_to_next_stage('admission')

    def _voigt_advance_after_checklist_completion(self):
        """Apoia internamente o fluxo de negócio e mantém os registros relacionados consistentes."""
        self.ensure_one()
        if not self.voigt_checklist_complete:
            return False
        return self._voigt_advance_to_next_stage('offer')

    @api.model_create_multi
    def create(self, vals_list):
        """Cria registros do processo, valida os dados iniciais e executa os vínculos necessários."""
        if any('voigt_occupational_fitness' in vals for vals in vals_list):
            raise ValidationError(self.env._('Occupational fitness is computed from its restricted assessment record.'))
        if any(vals.get('voigt_offer_decision', 'pending') != 'pending' for vals in vals_list):
            raise ValidationError(self.env._('Proposta nova deve começar aguardando decisão.'))
        applicants = super().create(vals_list)
        applicants._voigt_ensure_empty_matrix_defaults()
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
        """Atualiza registros e preserva as regras de negócio e os vínculos do processo."""
        if 'voigt_occupational_fitness' in vals:
            raise UserError(self.env._('Occupational fitness is computed from its restricted assessment record.'))
        if 'voigt_offer_decision' in vals:
            raise UserError(self.env._('Registre o aceite ou a recusa usando as ações da proposta.'))
        if vals.get('active') and any(applicant.voigt_offer_decision == 'refused' for applicant in self):
            raise UserError(self.env._(
                'Esta candidatura foi encerrada após a recusa e não pode ser reaberta. '
                'Para entrevistar novamente, crie uma nova candidatura.'
            ))
        if 'stage_id' in vals:
            target_stage = self.env['hr.recruitment.stage'].browse(vals['stage_id'])
            for applicant in self:
                if applicant.voigt_offer_decision == 'refused' and target_stage != applicant.stage_id:
                    raise UserError(self.env._(
                        'Esta candidatura foi encerrada após a recusa e não pode mudar de etapa. '
                        'Para entrevistar novamente, crie uma nova candidatura.'
                    ))
                if applicant.stage_id.voigt_gate == 'offer_decision' and target_stage != applicant.stage_id:
                    if not (
                        applicant.voigt_offer_decision == 'accepted'
                        and applicant.employee_id
                        and target_stage.voigt_gate == 'integration'
                        and target_stage.hired_stage
                    ):
                        raise UserError(self.env._(
                            'Na etapa de proposta, use “Aceitar proposta e contratar” ou '
                            '“Recusar proposta e enviar ao banco de talentos”.'
                        ))
            if target_stage.voigt_gate == 'integration':
                for applicant in self:
                    decision = vals.get('voigt_offer_decision', applicant.voigt_offer_decision)
                    employee = vals.get('employee_id', applicant.employee_id.id)
                    if decision != 'accepted' or not employee:
                        raise UserError(self.env._(
                            'A integração RQ 006 só pode receber uma candidatura com proposta aceita e empregado criado.'
                        ))
            for applicant in self:
                if not self.env.context.get('voigt_skip_matrix_default'):
                    applicant._voigt_ensure_empty_matrix_defaults()
                for stage in applicant._voigt_gates_crossed_before(target_stage):
                    applicant._check_voigt_stage_gate(stage.voigt_gate)
        result = super().write(vals)
        if 'job_id' in vals and not self.env.context.get('voigt_skip_matrix_default'):
            self._voigt_ensure_empty_matrix_defaults()
        if 'stage_id' in vals:
            self._create_voigt_onboarding_for_hired()
            applicants_ready_for_document_stage = self.filtered(
                lambda applicant: applicant.stage_id.voigt_gate == 'admission'
            )
            for applicant in applicants_ready_for_document_stage:
                applicant._voigt_advance_after_checklist_request()
        return result

    def _voigt_gates_crossed_before(self, target_stage):
        """Apoia internamente o fluxo de negócio e mantém os registros relacionados consistentes."""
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
        """Valida uma regra de negócio antes de permitir a continuidade da operação."""
        self.ensure_one()
        if gate == 'matrix' and self.job_id.voigt_profile:
            self._check_voigt_matrix_adherence()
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
            is_system_admin = self.env.user.has_group('base.group_system')
            if not director_assessments or (
                not is_system_admin and len(director_assessments.mapped('assessor_id')) < 2
            ):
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
        if gate == 'admission' and not self._voigt_required_documents_requested():
            raise UserError(self.env._(
                'Solicite todos os itens obrigatórios do checklist admissional antes de sair desta etapa.'
            ))
        occupational_fitness = self.sudo().voigt_occupational_fitness
        if gate == 'offer' and occupational_fitness != 'fit':
            raise UserError(self.env._(
                'The authorized occupational fitness result must be Apto before leaving this stage.'
            ))
        if gate in ('offer', 'offer_decision'):
            if not self.voigt_checklist_complete:
                raise UserError(self.env._(
                    'Complete the required admission checklist before leaving this stage.'
                ))
            if not self.job_id.voigt_request_id or self.job_id.voigt_request_id.state != 'approved':
                raise UserError(self.env._(
                    'The linked RQ 077 request must be approved before leaving this stage.'
                ))
        if gate == 'offer_decision' and self.voigt_offer_decision != 'accepted':
            raise UserError(self.env._(
                'Registre o aceite da proposta antes de sair para a integração RQ 006.'
            ))
        if gate == 'integration' and (self.voigt_offer_decision != 'accepted' or not self.employee_id):
            raise UserError(self.env._(
                'Aceite a proposta e crie o empregado antes de iniciar a integração RQ 006.'
            ))

    def _create_voigt_onboarding_for_hired(self):
        """Apoia internamente o fluxo de negócio e mantém os registros relacionados consistentes."""
        hired_applicants = self.filtered(lambda applicant: (
            applicant.stage_id.hired_stage
            and applicant.stage_id.voigt_gate == 'integration'
            and applicant.voigt_offer_decision == 'accepted'
            and applicant.employee_id
        ))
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

    def action_open_voigt_onboarding(self):
        """Executa uma ação do processo de RH e aplica as validações e transições correspondentes."""
        self.ensure_one()
        self.check_access('read')
        if not (
            self.env.user.has_group('voigt_hr_recruitment.group_voigt_recruitment_manager')
            or self.env.user.has_group('base.group_system')
        ):
            raise UserError(self.env._('Somente gestores Voigt ou administradores do sistema podem abrir a integração RQ 006.'))
        onboarding = self.voigt_onboarding_ids[:1]
        if not onboarding:
            raise UserError(self.env._('Esta candidatura ainda não possui uma integração RQ 006.'))
        return {
            'type': 'ir.actions.act_window',
            'name': self.env._('Integração RQ 006'),
            'res_model': 'voigt.onboarding',
            'res_id': onboarding.id,
            'view_mode': 'form',
            'target': 'fullscreen',
        }

    def create_employee_from_applicant(self):
        """Executa uma operação do processo de RH conforme as regras de negócio do módulo."""
        self.ensure_one()
        if self.stage_id.voigt_gate == 'offer_decision' and self.voigt_offer_decision != 'accepted':
            raise UserError(self.env._('Use Aceitar proposta e contratar para criar o empregado nesta etapa.'))
        action = super().create_employee_from_applicant()
        self._create_voigt_onboarding_for_hired()
        return action

    def _voigt_get_or_create_hired_integration_stage(self):
        """Apoia internamente o fluxo de negócio e mantém os registros relacionados consistentes."""
        self.ensure_one()
        sequence = self.stage_id.sequence or 10
        return self.env['hr.recruitment.stage']._voigt_get_or_create_shared_hired_integration_stage(
            job=self.job_id, sequence=sequence,
        )

    def action_voigt_accept_offer(self):
        """Executa uma ação do processo de RH e aplica as validações e transições correspondentes."""
        self.ensure_one()
        if not self.env.user.has_group('voigt_hr_recruitment.group_voigt_recruitment_manager'):
            raise UserError(self.env._('Somente gestores de recrutamento Voigt podem registrar o aceite da proposta.'))
        if not self.active or self.stage_id.voigt_gate != 'offer_decision' or self.voigt_offer_decision != 'pending':
            raise UserError(self.env._('O aceite só pode ser registrado uma vez, na etapa de proposta pendente.'))
        if self.employee_id:
            raise UserError(self.env._('Esta candidatura já possui um empregado vinculado.'))
        self._check_voigt_stage_gate('offer')
        integration_stage = self._voigt_get_or_create_hired_integration_stage()
        super(HrApplicant, self).write({'voigt_offer_decision': 'accepted'})
        self.create_employee_from_applicant()
        self.invalidate_recordset(['employee_id'])
        if not self.employee_id:
            raise UserError(self.env._('O Odoo não criou o empregado; a candidatura permanece sem aceite concluído.'))
        self._check_voigt_stage_gate('integration')
        self.write({'stage_id': integration_stage.id})
        if not self.voigt_onboarding_ids:
            raise UserError(self.env._('Não foi possível criar a integração RQ 006 após criar o empregado.'))
        return {
            'type': 'ir.actions.client', 'tag': 'display_notification',
            'params': {
                'title': self.env._('Proposta aceita'),
                'message': self.env._('Empregado criado e candidatura movida para a integração RQ 006.'),
                'type': 'success', 'sticky': False,
                'next': {'type': 'ir.actions.client', 'tag': 'soft_reload'},
            },
        }

    def action_voigt_mark_offer_refused(self, refuse_reason_id, talent_pool_id):
        """Executa uma ação do processo de RH e aplica as validações e transições correspondentes."""
        self.ensure_one()
        if not self.env.user.has_group('voigt_hr_recruitment.group_voigt_recruitment_manager'):
            raise UserError(self.env._('Somente gestores de recrutamento Voigt podem recusar propostas.'))
        if not self.active or self.stage_id.voigt_gate != 'offer_decision' or self.voigt_offer_decision != 'pending':
            raise UserError(self.env._('A proposta já foi decidida ou a candidatura não está na etapa de proposta.'))
        if self.employee_id:
            raise UserError(self.env._('Não é possível recusar uma proposta após a criação do empregado.'))
        reason = self.env['hr.applicant.refuse.reason'].browse(refuse_reason_id).exists()
        pool = self.env['hr.talent.pool'].browse(talent_pool_id).exists()
        if not reason or not pool or not pool.active or (pool.company_id and pool.company_id != self.company_id):
            raise UserError(self.env._('Selecione um motivo de recusa e um banco de talentos ativo da mesma empresa.'))
        self.env['talent.pool.add.applicants'].sudo().create({
            'applicant_ids': [(4, self.id)], 'talent_pool_ids': [(4, pool.id)],
        })._add_applicants_to_pool()
        super(HrApplicant, self).write({
            'voigt_offer_decision': 'refused',
            'refuse_reason_id': reason.id,
            'refuse_date': fields.Datetime.now(),
        })
        self.action_archive()
        return {
            'type': 'ir.actions.client', 'tag': 'display_notification',
            'params': {
                'title': self.env._('Proposta recusada'),
                'message': self.env._('A candidatura foi encerrada e o perfil foi incluído no banco de talentos.'),
                'type': 'success', 'sticky': False,
                'next': {'type': 'ir.actions.client', 'tag': 'soft_reload'},
            },
        }

    def action_voigt_refuse_offer(self):
        """Executa uma ação do processo de RH e aplica as validações e transições correspondentes."""
        self.ensure_one()
        if not self.env.user.has_group('voigt_hr_recruitment.group_voigt_recruitment_manager'):
            raise UserError(self.env._('Somente gestores de recrutamento Voigt podem registrar a recusa da proposta.'))
        if not self.active or self.stage_id.voigt_gate != 'offer_decision' or self.voigt_offer_decision != 'pending':
            raise UserError(self.env._('A recusa só pode ser registrada na etapa de proposta pendente.'))
        if self.employee_id:
            raise UserError(self.env._('Esta candidatura já possui um empregado vinculado.'))
        return {
            'type': 'ir.actions.act_window', 'name': self.env._('Recusar proposta e adicionar ao banco de talentos'),
            'res_model': 'voigt.offer.refusal.wizard', 'view_mode': 'form', 'target': 'new',
            'context': {'default_applicant_id': self.id},
        }

    def action_voigt_close_for_matrix_outcome(self, refuse_reason_id, talent_pool_id):
        """Executa uma ação do processo de RH e aplica as validações e transições correspondentes."""
        self.ensure_one()
        if not self.env.user.has_group('voigt_hr_recruitment.group_voigt_recruitment_manager'):
            raise UserError(self.env._('Somente gestores de recrutamento Voigt podem encerrar esta candidatura.'))
        if (not self.active or not self.job_id.voigt_profile or self.employee_id
                or self._voigt_matrix_adherence_decision() not in ('pending', 'does_not_meet')):
            raise UserError(self.env._(
                'O encerramento pelo resultado da matriz só é permitido para candidaturas ativas com resultado Pendente ou Não atende.'
            ))
        reason = self.env['hr.applicant.refuse.reason'].browse(refuse_reason_id).exists()
        pool = self.env['hr.talent.pool'].browse(talent_pool_id).exists()
        if not reason or not pool or not pool.active or (pool.company_id and pool.company_id != self.company_id):
            raise UserError(self.env._('Selecione um motivo de encerramento e um banco de talentos ativo da mesma empresa.'))
        self.env['talent.pool.add.applicants'].sudo().create({
            'applicant_ids': [(4, self.id)], 'talent_pool_ids': [(4, pool.id)],
        })._add_applicants_to_pool()
        self.write({'refuse_reason_id': reason.id, 'refuse_date': fields.Datetime.now()})
        self.action_archive()
        return {
            'type': 'ir.actions.client', 'tag': 'display_notification',
            'params': {
                'title': self.env._('Candidatura encerrada'),
                'message': self.env._('A candidatura foi encerrada e o perfil foi incluído no banco de talentos.'),
                'type': 'success', 'sticky': False,
                'next': {'type': 'ir.actions.client', 'tag': 'soft_reload'},
            },
        }

    def action_voigt_open_matrix_outcome_closure(self):
        """Executa uma ação do processo de RH e aplica as validações e transições correspondentes."""
        self.ensure_one()
        if not self.env.user.has_group('voigt_hr_recruitment.group_voigt_recruitment_manager'):
            raise UserError(self.env._('Somente gestores de recrutamento Voigt podem encerrar esta candidatura.'))
        if (not self.active or not self.job_id.voigt_profile or self.employee_id
                or self._voigt_matrix_adherence_decision() not in ('pending', 'does_not_meet')):
            raise UserError(self.env._('Esta candidatura não está em uma situação de encerramento pela matriz.'))
        return {
            'type': 'ir.actions.act_window', 'name': self.env._('Encerrar candidatura e enviar ao banco de talentos'),
            'res_model': 'voigt.matrix.outcome.closure.wizard', 'view_mode': 'form', 'target': 'new',
            'context': {'default_applicant_id': self.id},
        }

    def action_request_occupational_fitness(self):
        """Executa uma ação do processo de RH e aplica as validações e transições correspondentes."""
        if not self.env.user.has_group('voigt_hr_recruitment.group_voigt_recruitment_manager'):
            raise UserError(self.env._('Only Voigt recruitment managers can request occupational assessment.'))
        for applicant in self:
            self.env['voigt.occupational.assessment'].create({
                'applicant_id': applicant.id,
            })
