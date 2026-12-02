from odoo import api, models


class ResCompany(models.Model):
    _inherit = 'res.company'

    _VOIGT_INTERVIEW_RESULT_PROPERTY_LABELS = {
        'entrevista rh', 'entrevista técnica', 'entrevista tecnica',
    }

    @api.model
    def _voigt_hide_managed_applicant_properties(self, definitions):
        changed = False
        result = []
        for definition in definitions or []:
            item = dict(definition)
            label = (item.get('string') or '').strip().casefold()
            if label in self._VOIGT_INTERVIEW_RESULT_PROPERTY_LABELS and not item.get('hidden'):
                item['hidden'] = True
                changed = True
            result.append(item)
        return result, changed

    @api.model_create_multi
    def create(self, vals_list):
        prepared_vals_list = []
        for original_vals in vals_list:
            vals = original_vals.copy()
            if 'applicant_properties_definition' in vals:
                vals['applicant_properties_definition'], _changed = self._voigt_hide_managed_applicant_properties(
                    vals['applicant_properties_definition'],
                )
            prepared_vals_list.append(vals)
        return super().create(prepared_vals_list)

    def write(self, vals):
        if 'applicant_properties_definition' in vals:
            vals = vals.copy()
            vals['applicant_properties_definition'], _changed = self._voigt_hide_managed_applicant_properties(
                vals['applicant_properties_definition'],
            )
        return super().write(vals)

    def _voigt_hide_existing_managed_applicant_properties(self):
        for company in self:
            definitions, changed = self._voigt_hide_managed_applicant_properties(
                company.applicant_properties_definition,
            )
            if changed:
                company.write({'applicant_properties_definition': definitions})
