import hashlib

from odoo import api, fields, models
from odoo.exceptions import UserError, ValidationError


def _job_property_id(key):
    """Match the stable property IDs configured for Voigt recruitment on the company."""
    return hashlib.sha256(f'voigt-recruitment:{key}'.encode('utf-8')).hexdigest()[:16]


class VoigtRecruitmentRequest(models.Model):
    """Representa solicitação de abertura de vaga e centraliza suas regras de negócio no Odoo."""
    _name = 'voigt.recruitment.request'
    _description = 'Voigt Recruitment Request (RQ 077)'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _order = 'id desc'

    name = fields.Char(default='New', readonly=True, copy=False, tracking=True)
    company_id = fields.Many2one('res.company', required=True, default=lambda self: self.env.company, tracking=True)
    department_id = fields.Many2one('hr.department', required=True, check_company=True, tracking=True)
    requested_job_id = fields.Many2one(
        'hr.job', string='Cargo solicitado', check_company=True, tracking=True, ondelete='restrict',
    )
    # Keep the text column as a snapshot for requests created before the job relation was introduced.
    job_title = fields.Char(tracking=True)
    employment_type = fields.Selection([
        ('permanent', 'Efetivo'), ('temporary', 'Temporário'), ('intern', 'Estagiário'),
    ], required=True, tracking=True)
    reason = fields.Selection([
        ('headcount', 'Aumento do quadro'), ('replacement', 'Substituição'), ('other', 'Outros'),
    ], required=True, tracking=True)
    justification = fields.Text(required=True, tracking=True)
    replacement_for = fields.Char(tracking=True)
    work_schedule = fields.Text(required=True, tracking=True)
    salary_reference = fields.Char(required=True, tracking=True)
    quantity = fields.Integer(required=True, default=1, tracking=True)
    requester_id = fields.Many2one('res.users', required=True, default=lambda self: self.env.user, tracking=True)
    department_approver_id = fields.Many2one('res.users', tracking=True, readonly=True)
    department_approved_at = fields.Datetime(readonly=True, tracking=True)
    director_approver_id = fields.Many2one('res.users', tracking=True, readonly=True)
    director_approved_at = fields.Datetime(readonly=True, tracking=True)
    approval_comment = fields.Text(tracking=True)
    state = fields.Selection([
        ('draft', 'Rascunho'), ('to_approve', 'Aguardando aprovação do setor'),
        ('to_director', 'Aguardando diretoria'), ('approved', 'Aprovada'),
        ('rejected', 'Rejeitada'), ('cancelled', 'Cancelada'), ('filled', 'Preenchida'),
    ], default='draft', required=True, tracking=True, index=True)
    job_ids = fields.One2many('hr.job', 'voigt_request_id', string='Vagas')

    @api.model_create_multi
    def create(self, vals_list):
        """Cria registros do processo, valida os dados iniciais e executa os vínculos necessários."""
        vals_list = [vals.copy() for vals in vals_list]
        approval_fields = {
            'department_approver_id', 'department_approved_at',
            'director_approver_id', 'director_approved_at',
        }
        for vals in vals_list:
            if vals.get('state', 'draft') != 'draft' or any(vals.get(field) for field in approval_fields):
                raise ValidationError(self.env._('New requests must start in draft without approval records.'))
            if vals.get('requested_job_id'):
                vals['job_title'] = self.env['hr.job'].browse(vals['requested_job_id']).name
            if vals.get('name', 'New') == 'New':
                vals['name'] = self.env['ir.sequence'].next_by_code('voigt.recruitment.request') or 'New'
        requests = super().create(vals_list)
        requests._link_requested_jobs()
        return requests

    def write(self, vals):
        """Atualiza registros e preserva as regras de negócio e os vínculos do processo."""
        vals = vals.copy()
        protected_values = {
            'state', 'department_approver_id', 'department_approved_at',
            'director_approver_id', 'director_approved_at',
        }
        if protected_values.intersection(vals):
            raise UserError(self.env._('Use the request approval actions to change approval status.'))
        material_fields = {
            'company_id', 'department_id', 'requested_job_id', 'job_title', 'employment_type', 'reason',
            'justification', 'replacement_for', 'work_schedule', 'salary_reference', 'quantity',
        }
        if material_fields.intersection(vals):
            approved_requests = self.filtered(lambda request: request.state == 'approved')
            if approved_requests:
                super(VoigtRecruitmentRequest, approved_requests).write({
                    'state': 'draft', 'department_approver_id': False, 'department_approved_at': False,
                    'director_approver_id': False, 'director_approved_at': False,
                })
        previous_jobs = self.mapped('requested_job_id') if 'requested_job_id' in vals else self.env['hr.job']
        if vals.get('requested_job_id'):
            vals['job_title'] = self.env['hr.job'].browse(vals['requested_job_id']).name
        result = super().write(vals)
        if 'requested_job_id' in vals:
            for request in self:
                old_jobs = previous_jobs.filtered(
                    lambda job: job.voigt_request_id == request and job != request.requested_job_id
                )
                request._clear_voigt_request_properties(old_jobs.sudo())
                old_jobs.sudo().write({'voigt_request_id': False})
        if {'requested_job_id', 'name', 'reason', 'employment_type', 'company_id'}.intersection(vals):
            self._link_requested_jobs()
        return result

    def _link_requested_jobs(self):
        """Apoia internamente o fluxo de negócio e mantém os registros relacionados consistentes."""
        for request in self.filtered('requested_job_id'):
            job = request.requested_job_id.sudo()
            job.write({'voigt_request_id': request.id})
            request._sync_voigt_request_properties(job)

    def _voigt_job_property_values(self):
        """Apoia internamente o fluxo de negócio e mantém os registros relacionados consistentes."""
        self.ensure_one()
        employment_values = {
            'permanent': 'efetivo', 'temporary': 'temporario', 'intern': 'estagio',
        }
        reason_values = {
            'headcount': 'aumento', 'replacement': 'substituicao', 'other': 'outros',
        }
        return {
            _job_property_id('req_number'): self.name,
            _job_property_id('job_type'): employment_values.get(self.employment_type),
            _job_property_id('opening_reason'): reason_values.get(self.reason),
        }

    def _sync_voigt_request_properties(self, job):
        """Apoia internamente o fluxo de negócio e mantém os registros relacionados consistentes."""
        self.ensure_one()
        if 'job_properties' not in job._fields or not job.company_id:
            return
        definitions = job.company_id.job_properties_definition or []
        defined_names = {definition.get('name') for definition in definitions}
        values = {
            key: value for key, value in self._voigt_job_property_values().items()
            if key in defined_names
        }
        if not values:
            return
        current_values = job.job_properties or {}
        updated_values = {**current_values, **values}
        if updated_values != current_values:
            job.write({'job_properties': updated_values})

    def _clear_voigt_request_properties(self, jobs):
        """Apoia internamente o fluxo de negócio e mantém os registros relacionados consistentes."""
        if 'job_properties' not in jobs._fields:
            return
        managed_keys = {
            _job_property_id('req_number'),
            _job_property_id('job_type'),
            _job_property_id('opening_reason'),
        }
        for job in jobs:
            current_values = job.job_properties or {}
            updated_values = {key: value for key, value in current_values.items() if key not in managed_keys}
            if updated_values != current_values:
                job.write({'job_properties': updated_values})

    @api.onchange('department_id', 'company_id')
    def _onchange_job_scope(self):
        """Apoia internamente o fluxo de negócio e mantém os registros relacionados consistentes."""
        for request in self:
            job = request.requested_job_id
            if job and (
                job.department_id != request.department_id
                or (job.company_id and job.company_id != request.company_id)
            ):
                request.requested_job_id = False
                return {
                    'warning': {
                        'title': self.env._('Cargo solicitado removido'),
                        'message': self.env._(
                            'Selecione novamente um cargo pertencente à empresa e ao departamento escolhidos.'
                        ),
                    }
                }

    @api.constrains('quantity', 'reason', 'replacement_for', 'requested_job_id', 'department_id', 'company_id')
    def _check_request_values(self):
        """Valida uma regra de negócio antes de permitir a continuidade da operação."""
        for request in self:
            if request.quantity < 1:
                raise ValidationError(self.env._('The requested quantity must be at least one.'))
            if request.reason == 'replacement' and not request.replacement_for:
                raise ValidationError(self.env._('Specify the position or employee being replaced.'))
            job = request.requested_job_id
            if job:
                if not job.active:
                    raise ValidationError(self.env._('The requested job must be active.'))
                if job.department_id != request.department_id:
                    raise ValidationError(self.env._('The requested job must belong to the selected department.'))
                if job.company_id and job.company_id != request.company_id:
                    raise ValidationError(self.env._('The requested job must belong to the selected company.'))
                if job.voigt_request_id and job.voigt_request_id != request:
                    raise ValidationError(self.env._('The requested job is already linked to another RQ 077 request.'))

    def action_submit(self):
        """Executa uma ação do processo de RH e aplica as validações e transições correspondentes."""
        for request in self:
            if request.state != 'draft':
                raise UserError(self.env._('Only draft requests can be submitted.'))
            if not request.requested_job_id:
                raise UserError(self.env._('Select or create a job position before submitting this request.'))
            super(VoigtRecruitmentRequest, request).write({'state': 'to_approve'})

    def action_approve_department(self):
        """Executa uma ação do processo de RH e aplica as validações e transições correspondentes."""
        is_system_admin = self.env.user.has_group('base.group_system')
        for request in self:
            if request.state != 'to_approve':
                raise UserError(self.env._('This request is not awaiting department approval.'))
            if request.requester_id == self.env.user and not is_system_admin:
                raise UserError(self.env._('The requester cannot approve their own request.'))
            department_manager = request.department_id.manager_id.user_id
            if department_manager and department_manager != self.env.user and not self.env.user.has_group(
                'voigt_hr_recruitment.group_voigt_recruitment_manager'
            ):
                raise UserError(self.env._('Department approval must be performed by the department manager.'))
            super(VoigtRecruitmentRequest, request).write({
                'state': 'to_director', 'department_approver_id': self.env.user.id,
                'department_approved_at': fields.Datetime.now(),
            })

    def action_approve_director(self):
        """Executa uma ação do processo de RH e aplica as validações e transições correspondentes."""
        is_system_admin = self.env.user.has_group('base.group_system')
        for request in self:
            if request.state != 'to_director':
                raise UserError(self.env._('This request is not awaiting director approval.'))
            if not is_system_admin and (
                request.requester_id == self.env.user or request.department_approver_id == self.env.user
            ):
                raise UserError(self.env._('Director approval must be performed by a different user.'))
            super(VoigtRecruitmentRequest, request).write({
                'state': 'approved', 'director_approver_id': self.env.user.id,
                'director_approved_at': fields.Datetime.now(),
            })

    def action_reject(self):
        """Executa uma ação do processo de RH e aplica as validações e transições correspondentes."""
        for request in self:
            if request.state not in ('to_approve', 'to_director'):
                raise UserError(self.env._('Only requests awaiting approval can be rejected.'))
            if not request.approval_comment:
                raise UserError(self.env._('Enter a reason for rejecting the request.'))
            super(VoigtRecruitmentRequest, request).write({'state': 'rejected'})

    def action_reset_to_draft(self):
        """Executa uma ação do processo de RH e aplica as validações e transições correspondentes."""
        if not self.env.user.has_group('voigt_hr_recruitment.group_voigt_recruitment_manager'):
            raise UserError(self.env._('Only Voigt recruitment managers can reopen requests.'))
        for request in self:
            if request.state != 'rejected':
                raise UserError(self.env._('Only rejected requests can be reopened.'))
            super(VoigtRecruitmentRequest, request).write({
                'state': 'draft', 'department_approver_id': False, 'department_approved_at': False,
                'director_approver_id': False, 'director_approved_at': False,
            })
    """Apoia internamente o fluxo de negócio e mantém os registros relacionados consistentes."""
