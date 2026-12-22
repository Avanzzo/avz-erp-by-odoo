from odoo import api, fields, models
from odoo.exceptions import UserError


class HrRecruitmentStage(models.Model):
    """Representa RecruitmentStage e centraliza suas regras de negócio no Odoo."""
    _inherit = 'hr.recruitment.stage'

    @api.model
    def _voigt_get_or_create_shared_hired_integration_stage(self, job=None, sequence=None):
        """Apoia internamente o fluxo de negócio e mantém os registros relacionados consistentes."""
        stages = self.sudo().search([
            ('voigt_gate', '=', 'integration'), ('hired_stage', '=', True),
        ], order='sequence, id')
        if not stages:
            if not job:
                return self.browse()
            return self.sudo().create({
                'name': self.env._('Integração / acompanhamento (RQ 006)'),
                'sequence': sequence or 10,
                'company_id': False,
                'voigt_gate': 'integration',
                'hired_stage': True,
            })

        canonical = stages.filtered(lambda stage: not stage.job_ids and not stage.company_id)[:1] or stages[:1]
        duplicates = stages - canonical
        applicants = self.env['hr.applicant'].sudo().search([('stage_id', 'in', duplicates.ids)])
        invalid_applicants = applicants.filtered(
            lambda applicant: applicant.voigt_offer_decision != 'accepted' or not applicant.employee_id
        )
        if invalid_applicants:
            raise UserError(self.env._(
                'Não foi possível unificar as etapas RQ 006 porque há candidaturas sem proposta aceita '
                'ou sem empregado vinculado. Peça ao administrador para revisar essas candidaturas.'
            ))

        proposal_stages = self.sudo().search([('voigt_gate', '=', 'offer_decision')])
        shared_sequence = max(proposal_stages.mapped('sequence') or [sequence or 10]) + 10
        canonical.sudo().write({
            'name': self.env._('Integração / acompanhamento (RQ 006)'),
            'sequence': shared_sequence,
            'company_id': False,
            'job_ids': [(5, 0, 0)],
        })

        if duplicates:
            if applicants:
                applicants.write({'stage_id': canonical.id})
            duplicates.unlink()
        return canonical

    voigt_gate = fields.Selection([
        ('none', 'Sem bloqueio Voigt'),
        ('matrix', 'Exige decisão válida de aderência à matriz'),
        ('screening', 'Exige avaliação RH aprovada'),
        ('technical', 'Exige entrevista técnica aprovada'),
        ('director', 'Exige entrevistas da diretoria aprovadas'),
        ('psychological', 'Exige avaliação organizacional aprovada'),
        ('medical', 'Exige aptidão ocupacional aprovada'),
        ('admission', 'Exige todos os itens obrigatórios do checklist solicitados'),
        ('offer', 'Exige RQ 077 aprovada, checklist e aptidão ocupacional'),
        ('offer_decision', 'Etapa de decisão da proposta Voigt'),
        ('integration', 'Exige aceite da proposta e empregado criado'),
    ], default='none', string='Controle de passagem Voigt')
