import unicodedata

from odoo import api, models


class ResCompany(models.Model):
    _inherit = 'res.company'

    _VOIGT_INTERVIEW_RESULT_PROPERTY_LABELS = {
        'entrevista rh', 'entrevista técnica', 'entrevista tecnica',
    }
    _VOIGT_MATRIX_ADHERENCE_PROPERTY_LABELS = {
        'aderencia a matriz de competencias', 'adesao a matriz de competencias',
    }
    _VOIGT_COMPUTED_APPLICANT_RESULT_PROPERTY_LABELS = {
        'resultado qae (rq 079 / rq 081)',
        'conferencia documental (rq 052)',
    }

    @api.model
    def _voigt_normalize_property_label(self, value):
        value = unicodedata.normalize('NFKD', value or '')
        return ''.join(char for char in value if not unicodedata.combining(char)).casefold().strip()

    @api.model
    def _voigt_hide_managed_applicant_properties(self, definitions):
        changed = False
        result = []
        for definition in definitions or []:
            item = dict(definition)
            label = self._voigt_normalize_property_label(item.get('string'))
            if label in self._VOIGT_INTERVIEW_RESULT_PROPERTY_LABELS and not item.get('hidden'):
                item['hidden'] = True
                changed = True
            if (label in self._VOIGT_MATRIX_ADHERENCE_PROPERTY_LABELS
                    and item.get('type') == 'selection' and not item.get('hidden')):
                # The addon renders this property through a labeled Selection field so
                # users get a clear, consistently interactive control in the form.
                item['hidden'] = True
                changed = True
            if (label in self._VOIGT_COMPUTED_APPLICANT_RESULT_PROPERTY_LABELS
                    and not item.get('hidden')):
                # These summaries are now read-only fields computed from their
                # assessment/checklist records; keep old property data intact.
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
