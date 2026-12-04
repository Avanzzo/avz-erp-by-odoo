from odoo import api, fields, models


class VoigtJobCompetencyTemplate(models.Model):
    _name = 'voigt.job.competency.template'
    _description = 'Modelo de competência por perfil Voigt'
    _order = 'profile, category, sequence, id'

    name = fields.Char(string='Nome', required=True, translate=True)
    sequence = fields.Integer(default=10)
    profile = fields.Selection([
        ('administrative', 'Administrativo'), ('production_rebarbacao', 'Auxiliar de Produção - Rebarbação'),
        ('production_moldagem', 'Auxiliar de Produção - Moldagem'),
        ('mechanic', 'Mecânico de Manutenção'), ('other', 'Outro'),
    ], required=True, index=True)
    category = fields.Selection([
        ('technical', 'Conhecimento técnico'), ('experience', 'Experiência'),
        ('behavioral', 'Habilidade ou atitude'), ('safety', 'Segurança'), ('education', 'Escolaridade'),
    ], string='Categoria', required=True, default='technical')
    description = fields.Text(translate=True)
    expected_level = fields.Char(string='Nível esperado', translate=True)
    source_reference = fields.Char(string='Documento de referência', required=True)
    active = fields.Boolean(default=True)


class VoigtJobCompetency(models.Model):
    _name = 'voigt.job.competency'
    _description = 'Competência da vaga Voigt'
    _order = 'sequence, category, id'

    job_id = fields.Many2one('hr.job', required=True, ondelete='cascade', index=True)
    company_id = fields.Many2one(related='job_id.company_id', store=True, index=True, readonly=True)
    sequence = fields.Integer(default=10)
    category = fields.Selection([
        ('technical', 'Conhecimento técnico'), ('experience', 'Experiência'),
        ('behavioral', 'Habilidade ou atitude'), ('safety', 'Segurança'), ('education', 'Escolaridade'),
    ], string='Categoria', required=True, default='technical')
    name = fields.Char(string='Nome', required=True, translate=True)
    description = fields.Text(translate=True)
    expected_level = fields.Char(string='Nível esperado', translate=True)
    source_reference = fields.Char(string='Documento de referência', required=True)


class HrJob(models.Model):
    _inherit = 'hr.job'

    voigt_competency_ids = fields.One2many(
        'voigt.job.competency', 'job_id', string='Matriz de Competências', copy=True,
    )

    def _load_voigt_competency_template(self):
        for job in self:
            if job.voigt_competency_ids or not job.voigt_profile or job.voigt_profile == 'other':
                continue
            templates = self.env['voigt.job.competency.template'].search([
                ('profile', '=', job.voigt_profile), ('active', '=', True),
            ], order='sequence, id')
            if templates:
                self.env['voigt.job.competency'].create([
                    {
                        'job_id': job.id,
                        'sequence': template.sequence,
                        'category': template.category,
                        'name': template.name,
                        'description': template.description,
                        'expected_level': template.expected_level,
                        'source_reference': template.source_reference,
                    }
                    for template in templates
                ])

    def write(self, vals):
        result = super().write(vals)
        if 'voigt_profile' in vals:
            self._load_voigt_competency_template()
        return result

    @api.model_create_multi
    def create(self, vals_list):
        jobs = super().create(vals_list)
        jobs._load_voigt_competency_template()
        return jobs
