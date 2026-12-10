from odoo import fields, models


class VoigtOfferRefusalWizard(models.TransientModel):
    _name = 'voigt.offer.refusal.wizard'
    _description = 'Recusa de proposta Voigt e inclusão no banco de talentos'

    applicant_id = fields.Many2one('hr.applicant', required=True, readonly=True)
    company_id = fields.Many2one(related='applicant_id.company_id')
    refuse_reason_id = fields.Many2one('hr.applicant.refuse.reason', required=True, string='Motivo da recusa')
    talent_pool_id = fields.Many2one('hr.talent.pool', required=True, string='Banco de talentos')

    def action_confirm(self):
        self.ensure_one()
        return self.applicant_id.action_voigt_mark_offer_refused(
            self.refuse_reason_id.id, self.talent_pool_id.id,
        )
