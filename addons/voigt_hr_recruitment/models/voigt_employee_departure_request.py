from odoo import api, fields, models
from odoo.exceptions import UserError, ValidationError


class VoigtEmployeeDepartureRequest(models.Model):
    """Representa solicitação de desligamento e centraliza suas regras de negócio no Odoo."""
    _name = 'voigt.employee.departure.request'
    _description = 'Voigt Employee Departure Request (RQ 078)'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _order = 'id desc'

    name = fields.Char(
        string='Solicitação', default='Nova solicitação', readonly=True, copy=False, tracking=True,
    )
    onboarding_id = fields.Many2one(
        'voigt.onboarding', string='Integração RQ 006', ondelete='restrict', tracking=True,
    )
    applicant_id = fields.Many2one(
        'hr.applicant', string='Candidato', required=True, ondelete='restrict', tracking=True,
    )
    employee_id = fields.Many2one(
        'hr.employee', string='Funcionário', required=True, ondelete='restrict', tracking=True,
    )
    departure_type = fields.Selection([
        ('resignation', 'Pedido de demissão'), ('dismissal_cause', 'Dispensa por justa causa'),
        ('dismissal_no_cause', 'Dispensa sem justa causa'), ('experience', 'Término/dispensa no contrato de experiência'),
    ], string='Tipo de desligamento', required=True, tracking=True)
    justification = fields.Text(string='Justificativa', required=True, tracking=True)
    notice_type = fields.Selection([
        ('worked', 'Aviso trabalhado'), ('indemnified', 'Aviso indenizado'), ('not_applicable', 'Não aplicável'),
    ], string='Tipo de aviso prévio', tracking=True)
    notice_date = fields.Date(string='Data do aviso prévio', tracking=True)
    dismissal_date = fields.Date(
        string='Data do desligamento', required=True,
        default=fields.Date.context_today, tracking=True,
    )
    departure_reason_id = fields.Many2one(
        'hr.departure.reason', string='Motivo do desligamento', tracking=True,
    )
    requester_id = fields.Many2one(
        'res.users', string='Solicitante', required=True,
        default=lambda self: self.env.user, readonly=True, tracking=True,
    )
    director_approver_id = fields.Many2one(
        'res.users', string='Aprovador da diretoria', readonly=True, tracking=True,
    )
    director_approved_at = fields.Datetime(
        string='Aprovação da diretoria em', readonly=True, tracking=True,
    )
    hr_approver_id = fields.Many2one(
        'res.users', string='Aprovador de RH/DP', readonly=True, tracking=True,
    )
    hr_approved_at = fields.Datetime(
        string='Aprovação de RH/DP em', readonly=True, tracking=True,
    )
    departure_record_id = fields.Many2one(
        'hr.employee.departure', string='Registro do desligamento no Odoo',
        readonly=True, tracking=True,
    )
    state = fields.Selection([
        ('draft', 'Rascunho'), ('to_director', 'Aguardando diretoria'),
        ('to_hr', 'Aguardando RH/DP'), ('approved', 'Aprovada'),
        ('planned', 'Desligamento agendado'), ('completed', 'Desligamento aplicado'),
    ], string='Estado', default='draft', required=True, tracking=True)

    @api.model_create_multi
    def create(self, vals_list):
        """Cria registros do processo, valida os dados iniciais e executa os vínculos necessários."""
        default_onboarding_id = self.default_get(['onboarding_id']).get('onboarding_id')
        onboarding_ids = {
            vals.get('onboarding_id', default_onboarding_id)
            for vals in vals_list
        } - {False}
        if onboarding_ids:
            existing_requests = self.search([('onboarding_id', 'in', list(onboarding_ids))])
            used_onboarding_ids = set(existing_requests.mapped('onboarding_id').ids)
            for vals in vals_list:
                onboarding_id = vals.get('onboarding_id', default_onboarding_id)
                if onboarding_id and onboarding_id in used_onboarding_ids:
                    raise ValidationError(self.env._(
                        'Já existe uma solicitação RQ 078 para esta integração RQ 006. '
                        'Abra a solicitação existente pela seção da integração.'
                    ))
                if onboarding_id:
                    used_onboarding_ids.add(onboarding_id)
        for vals in vals_list:
            if vals.get('state', 'draft') != 'draft' or any(vals.get(key) for key in (
                'director_approver_id', 'director_approved_at', 'hr_approver_id', 'hr_approved_at',
                'departure_record_id',
            )):
                raise ValidationError(self.env._('A solicitação RQ 078 deve iniciar em rascunho e sem aprovações.'))
            if vals.get('name', 'Nova solicitação') in ('New', 'Nova solicitação'):
                vals['name'] = (
                    self.env['ir.sequence'].next_by_code('voigt.employee.departure.request')
                    or 'Nova solicitação'
                )
            onboarding = self.env['voigt.onboarding'].browse(vals.get('onboarding_id'))
            if onboarding and (onboarding.employee_id.id != vals.get('employee_id') or onboarding.applicant_id.id != vals.get('applicant_id')):
                raise ValidationError(self.env._('Empregado e candidatura devem corresponder à integração RQ 006.'))
        requests = super().create(vals_list)
        self.env['voigt.onboarding'].browse(list(onboarding_ids)).invalidate_recordset(
            ['departure_request_ids'],
        )
        return requests

    def write(self, vals):
        """Atualiza registros e preserva as regras de negócio e os vínculos do processo."""
        protected = {'state', 'director_approver_id', 'director_approved_at', 'hr_approver_id', 'hr_approved_at', 'departure_record_id'}
        if protected.intersection(vals):
            raise UserError(self.env._('Use as ações da solicitação para registrar aprovações e desligamento.'))
        return super().write(vals)

    def action_open_form(self):
        """Executa uma ação do processo de RH e aplica as validações e transições correspondentes."""
        self.ensure_one()
        self._check_manager()
        self.check_access('read')
        return {
            'type': 'ir.actions.act_window',
            'name': self.env._('Solicitação de desligamento RQ 078'),
            'res_model': self._name,
            'res_id': self.id,
            'view_mode': 'form',
            'target': 'current',
        }

    def action_submit(self):
        """Executa uma ação do processo de RH e aplica as validações e transições correspondentes."""
        self._check_manager()
        for request in self:
            if request.state != 'draft':
                raise UserError(self.env._('Somente solicitações RQ 078 em rascunho podem ser enviadas.'))
            if not (request.justification or '').strip():
                raise UserError(self.env._('Informe a justificativa do desligamento.'))
            super(VoigtEmployeeDepartureRequest, request).write({'state': 'to_director'})
        return {'type': 'ir.actions.client', 'tag': 'soft_reload'}

    def action_approve_director(self):
        """Executa uma ação do processo de RH e aplica as validações e transições correspondentes."""
        self._check_manager()
        is_system_admin = self.env.user.has_group('base.group_system')
        for request in self:
            if request.state != 'to_director':
                raise UserError(self.env._('A solicitação não está aguardando aprovação da diretoria.'))
            if request.requester_id == self.env.user and not is_system_admin:
                raise UserError(self.env._('A aprovação da diretoria deve ser feita por outra pessoa.'))
            super(VoigtEmployeeDepartureRequest, request).write({
                'state': 'to_hr', 'director_approver_id': self.env.user.id,
                'director_approved_at': fields.Datetime.now(),
            })
        return {'type': 'ir.actions.client', 'tag': 'soft_reload'}

    def action_approve_hr(self):
        """Executa uma ação do processo de RH e aplica as validações e transições correspondentes."""
        self._check_manager()
        is_system_admin = self.env.user.has_group('base.group_system')
        for request in self:
            if request.state != 'to_hr':
                raise UserError(self.env._('A solicitação não está aguardando aprovação de RH/DP.'))
            if not is_system_admin and self.env.user in (request.requester_id | request.director_approver_id):
                raise UserError(self.env._('A aprovação de RH/DP deve ser feita por pessoa diferente das aprovações anteriores.'))
            if not request.departure_reason_id:
                raise UserError(self.env._('Selecione o motivo correspondente no Odoo antes de aprovar.'))
            super(VoigtEmployeeDepartureRequest, request).write({
                'state': 'approved', 'hr_approver_id': self.env.user.id,
                'hr_approved_at': fields.Datetime.now(),
            })
        return {'type': 'ir.actions.client', 'tag': 'soft_reload'}

    def action_open_odoo_departure(self):
        """Executa uma ação do processo de RH e aplica as validações e transições correspondentes."""
        self.ensure_one()
        self._check_manager()
        if self.state != 'approved':
            raise UserError(self.env._('A RQ 078 precisa das aprovações da diretoria e de RH/DP antes do desligamento.'))
        if not self.env.user.has_group('hr.group_hr_user'):
            raise UserError(self.env._('Para registrar o fim da colaboração, o usuário também precisa do grupo Funcionários / Usuário.'))
        if not self.employee_id.is_in_contract:
            self._action_archive_employee_without_contract()
            return {
                'type': 'ir.actions.client',
                'tag': 'display_notification',
                'params': {
                    'title': self.env._('Colaborador arquivado'),
                    'message': self.env._(
                        'O colaborador não possui contrato ativo. O registro foi arquivado e a RQ 078 foi concluída.'
                    ),
                    'type': 'success',
                    'sticky': False,
                    'next': {'type': 'ir.actions.client', 'tag': 'soft_reload'},
                },
            }
        action = self.employee_id.action_new_departure()
        if action.get('res_model') != 'hr.employee.departure':
            return action
        action['context'] = {
            **action.get('context', {}), 'default_voigt_request_id': self.id,
            'default_departure_reason_id': self.departure_reason_id.id,
            'default_dismissal_date': self.dismissal_date,
            'default_departure_description': self.justification,
        }
        return action

    def _action_archive_employee_without_contract(self):
        """Apoia internamente o fluxo de negócio e mantém os registros relacionados consistentes."""
        self.ensure_one()
        employee = self.employee_id
        employee.action_archive()
        super(VoigtEmployeeDepartureRequest, self).write({'state': 'completed'})
        self.message_post(body=self.env._(
            'Colaborador sem contrato ativo. Registro do funcionário arquivado no Odoo e RQ 078 concluída.'
        ))
        if self.onboarding_id:
            self.onboarding_id.action_mark_ended_after_departure()

    def _check_manager(self):
        """Valida uma regra de negócio antes de permitir a continuidade da operação."""
        if not (
            self.env.user.has_group('voigt_hr_recruitment.group_voigt_recruitment_manager')
            or self.env.user.has_group('base.group_system')
        ):
            raise UserError(self.env._('Somente gestores Voigt ou administradores do sistema podem operar a RQ 078.'))


class HrEmployeeDeparture(models.Model):
    """Representa EmployeeDeparture e centraliza suas regras de negócio no Odoo."""
    _inherit = 'hr.employee.departure'

    voigt_request_id = fields.Many2one(
        'voigt.employee.departure.request', ondelete='restrict', readonly=True,
        default=lambda self: self.env.context.get('default_voigt_request_id'),
    )

    @api.model_create_multi
    def create(self, vals_list):
        """Cria registros do processo, valida os dados iniciais e executa os vínculos necessários."""
        departures = super().create(vals_list)
        for departure in departures.filtered('voigt_request_id'):
            request = departure.voigt_request_id
            if request.state != 'approved' or request.employee_id != departure.employee_id:
                raise ValidationError(self.env._('Vincule somente uma RQ 078 aprovada ao empregado correspondente.'))
            super(VoigtEmployeeDepartureRequest, request).write({
                'departure_record_id': departure.id, 'state': 'planned',
            })
        return departures

    def action_register(self):
        """Executa uma ação do processo de RH e aplica as validações e transições correspondentes."""
        result = super().action_register()
        requests = self.mapped('voigt_request_id').filtered(lambda request: request.state == 'planned')
        for request in requests:
            if request.departure_record_id.apply_date:
                super(VoigtEmployeeDepartureRequest, request).write({'state': 'completed'})
                if request.onboarding_id:
                    request.onboarding_id.action_mark_ended_after_departure()
        return result
