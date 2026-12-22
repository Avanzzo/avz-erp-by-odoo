from odoo.exceptions import AccessError, UserError, ValidationError
from odoo.addons.base.tests.common import BaseCommon
from odoo import fields, models
from lxml import etree
from unittest.mock import patch


class TestVoigtRecruitment(BaseCommon):
    """Agrupa cenários automatizados que verificam as regras do processo de recrutamento e integração."""
    _test_user_groups = (
        'hr_recruitment.group_hr_recruitment_manager',
        'voigt_hr_recruitment.group_voigt_recruitment_manager',
        'voigt_hr_recruitment.group_voigt_occupational_health',
    )

    @classmethod
    def setUpClass(cls):
        """Prepara os usuários, registros e parâmetros compartilhados pelos cenários automatizados."""
        super().setUpClass()
        pt_br = cls.env['res.lang'].with_context(active_test=False).search([('code', '=', 'pt_BR')], limit=1)
        if pt_br and not pt_br.active:
            pt_br.action_unarchive()
        elif pt_br:
            cls.env['ir.module.module'].search([('state', '=', 'installed')])._update_translations(['pt_BR'])
        cls.company = cls.env.company
        cls.request_property_ids = {
            'number': 'f5fd9becf525f637',
            'employment': 'f26cb19cbb64cdb4',
            'reason': '0fc66153579e60a8',
            'unrelated': 'voigt_test_unrelated',
        }
        cls.company.write({'job_properties_definition': [
            {'name': cls.request_property_ids['number'], 'type': 'char', 'string': 'RQ 077 - Número da requisição'},
            {
                'name': cls.request_property_ids['employment'], 'type': 'selection',
                'string': 'RQ 077 - Tipo de contratação',
                'selection': [['efetivo', 'Efetivo'], ['temporario', 'Temporário'], ['estagio', 'Estágio']],
            },
            {
                'name': cls.request_property_ids['reason'], 'type': 'selection',
                'string': 'RQ 077 - Motivo da abertura',
                'selection': [['aumento', 'Aumento do quadro'], ['substituicao', 'Substituição'], ['outros', 'Outros']],
            },
            {'name': cls.request_property_ids['unrelated'], 'type': 'char', 'string': 'Propriedade preservada - teste'},
        ]})
        cls.department = cls.env['hr.department'].create({
            'name': 'Voigt Test Department', 'company_id': cls.company.id,
        })
        cls.job = cls.env['hr.job'].create({
            'name': 'Auxiliar de Produção - Teste', 'company_id': cls.company.id,
            'department_id': cls.department.id, 'voigt_profile': 'production_rebarbacao',
        })
        cls.screening_stage = cls.env['hr.recruitment.stage'].create({
            'name': 'Triagem RH - Teste', 'sequence': 50, 'voigt_gate': 'screening',
        })

    def test_request_requires_replacement_target_and_positive_quantity(self):
        """Verifica o comportamento do processo de RH descrito pelo cenário automatizado."""
        with self.assertRaises(ValidationError):
            self.env['voigt.recruitment.request'].create({
                'department_id': self.department.id, 'job_title': 'Operador',
                'employment_type': 'permanent', 'reason': 'replacement',
                'justification': 'Reposição aprovada', 'work_schedule': 'Turno diurno',
                'salary_reference': 'Faixa vigente', 'replacement_for': False,
            })

    def test_applicant_job_company_mismatch_is_rejected(self):
        """Verifica o comportamento do processo de RH descrito pelo cenário automatizado."""
        other_company = self.env['res.company'].sudo().create({'name': 'Empresa de vaga - teste'})
        other_job = self.env['hr.job'].sudo().with_context(allowed_company_ids=[self.company.id, other_company.id]).create({
            'name': 'Vaga de outra empresa - teste', 'company_id': other_company.id,
        })

        with self.assertRaisesRegex(ValidationError, 'candidatura e a vaga devem pertencer à mesma empresa'):
            self.env['hr.applicant'].with_context(
                allowed_company_ids=[self.company.id, other_company.id],
            ).create({
                'partner_name': 'Candidatura com empresa divergente',
                'company_id': self.company.id,
                'job_id': other_job.id,
            })

    def test_legacy_applicant_with_inactive_job_company_is_filtered_from_search(self):
        """Verifica o comportamento do processo de RH descrito pelo cenário automatizado."""
        other_company = self.env['res.company'].sudo().create({'name': 'Empresa da vaga legada - teste'})
        other_job = self.env['hr.job'].sudo().with_context(allowed_company_ids=[self.company.id, other_company.id]).create({
            'name': 'Vaga legada de outra empresa - teste', 'company_id': other_company.id,
        })
        applicant = self.env['hr.applicant'].with_context(
            allowed_company_ids=[self.company.id, other_company.id],
        ).create({
            'partner_name': 'Candidatura legada divergente', 'job_id': other_job.id,
        })
        self.assertEqual(applicant.company_id, other_company)

        # Simula dado anterior à validação: a candidatura pertence à empresa
        # atual, mas aponta para uma vaga de outra empresa.
        applicant.flush_recordset(['company_id'])
        self.env.cr.execute(
            'UPDATE hr_applicant SET company_id = %s WHERE id = %s',
            [self.company.id, applicant.id],
        )
        applicant.invalidate_recordset(['company_id'])

        recruiter = self.env['res.users'].sudo().create({
            'name': 'Recrutador empresa única', 'login': 'voigt-company-single-recruiter',
            'company_id': self.company.id, 'company_ids': [(6, 0, [self.company.id])],
            'group_ids': [(6, 0, [self.env.ref('hr_recruitment.group_hr_recruitment_user').id])],
        })
        restricted_applicant_model = self.env['hr.applicant'].with_user(recruiter).with_context(
            allowed_company_ids=[self.company.id],
        )
        self.assertFalse(restricted_applicant_model.search([('id', '=', applicant.id)]))
        self.assertFalse(restricted_applicant_model.search_read(
            [('id', '=', applicant.id)], ['partner_name', 'job_id'],
        ))
        with self.assertRaises(AccessError):
            other_job.with_user(recruiter).read(['name'])

        multi_company_recruiter = self.env['res.users'].sudo().create({
            'name': 'Recrutador duas empresas', 'login': 'voigt-company-multi-recruiter',
            'company_id': self.company.id,
            'company_ids': [(6, 0, [self.company.id, other_company.id])],
            'group_ids': [(6, 0, [self.env.ref('hr_recruitment.group_hr_recruitment_user').id])],
        })
        readable_applicant_model = self.env['hr.applicant'].with_user(multi_company_recruiter).with_context(
            allowed_company_ids=[self.company.id, other_company.id],
        )
        self.assertTrue(readable_applicant_model.search([('id', '=', applicant.id)]))

    def test_inline_assessment_without_type_defaults_from_candidate_stage_and_can_open(self):
        """Verifica o comportamento do processo de RH descrito pelo cenário automatizado."""
        applicant = self.env['hr.applicant'].create({
            'partner_name': 'Candidata - avaliação inline', 'job_id': self.job.id,
            'stage_id': self.screening_stage.id,
        })

        assessment = self.env['voigt.applicant.assessment'].create({
            'applicant_id': applicant.id,
        })

        self.assertEqual(assessment.assessment_type, 'hr')
        self.assertEqual(assessment.applicant_id, applicant)
        self.assertTrue(assessment.exists())

        technical_stage = self.env['hr.recruitment.stage'].create({
            'name': 'Entrevista técnica - Teste', 'sequence': 60,
            'voigt_gate': 'technical',
        })
        technical_applicant = self.env['hr.applicant'].create({
            'partner_name': 'Candidato - avaliação técnica inline', 'job_id': self.job.id,
            'stage_id': technical_stage.id,
        })
        technical_assessment = self.env['voigt.applicant.assessment'].create({
            'applicant_id': technical_applicant.id,
        })
        self.assertEqual(technical_assessment.assessment_type, 'technical')

    def test_candidate_interview_summaries_follow_latest_assessments_and_are_readonly(self):
        """Verifica o comportamento do processo de RH descrito pelo cenário automatizado."""
        administrator = self.env.ref('base.user_admin')
        applicant = self.env['hr.applicant'].create({
            'partner_name': 'Candidata - resumo das entrevistas', 'job_id': self.job.id,
        })
        hr_assessment = self.env['voigt.applicant.assessment'].create({
            'applicant_id': applicant.id, 'assessment_type': 'hr', 'assessor_id': administrator.id,
        })
        hr_assessment.action_mark_approved()
        technical_assessment = self.env['voigt.applicant.assessment'].create({
            'applicant_id': applicant.id, 'assessment_type': 'technical', 'assessor_id': administrator.id,
        })
        technical_assessment.action_mark_rejected()

        self.assertEqual(applicant.voigt_hr_interview_result, 'approved')
        self.assertEqual(applicant.voigt_technical_interview_result, 'rejected')

        newer_hr_assessment = self.env['voigt.applicant.assessment'].create({
            'applicant_id': applicant.id, 'assessment_type': 'hr', 'assessor_id': administrator.id,
            'assessment_date': fields.Date.add(fields.Date.context_today(self), days=1),
        })
        self.assertEqual(applicant.voigt_hr_interview_result, 'pending')
        newer_hr_assessment.action_approve_conditionally()
        wizard = self.env['voigt.assessment.conditional.approval.wizard'].create({
            'assessment_id': newer_hr_assessment.id,
            'reason': 'Aprovação condicionada ao envio de documento complementar.',
        })
        wizard.action_confirm()
        self.assertEqual(applicant.voigt_hr_interview_result, 'conditional')

        view = self.env['hr.applicant'].get_view(
            view_id=self.env.ref('hr_recruitment.hr_applicant_view_form').id,
            view_type='form',
        )
        root = etree.fromstring(view['arch'].encode())
        for field_name in ('voigt_hr_interview_result', 'voigt_technical_interview_result'):
            field_node = root.xpath(f"//field[@name='{field_name}']")
            self.assertEqual(len(field_node), 1)
            self.assertEqual(field_node[0].get('readonly'), '1')

    def test_candidate_header_hides_standard_fields_but_keeps_interviewers(self):
        """Verifica o comportamento do processo de RH descrito pelo cenário automatizado."""
        view = self.env['hr.applicant'].get_view(
            view_id=self.env.ref('hr_recruitment.hr_applicant_view_form').id,
            view_type='form',
        )
        root = etree.fromstring(view['arch'].encode())
        recruiter = root.xpath("//sheet/group[1]/group[2]/field[@name='recruiter_id']")
        priority = root.xpath("//sheet/group[1]/group[2]/field[@name='priority']")
        tags = root.xpath("//sheet/group[1]/group[2]/field[@name='categ_ids']")
        interviewers = root.xpath("//sheet/group[1]/group[2]/field[@name='interviewer_ids']")

        for field_nodes in (recruiter, priority, tags):
            self.assertEqual(len(field_nodes), 1)
            self.assertEqual(field_nodes[0].get('invisible'), '1')
        self.assertEqual(len(interviewers), 1)
        self.assertEqual(interviewers[0].get('invisible'), 'is_pool_applicant')

    def test_candidate_header_shows_readonly_department_before_job(self):
        """Verifica o comportamento do processo de RH descrito pelo cenário automatizado."""
        view = self.env['hr.applicant'].get_view(
            view_id=self.env.ref('hr_recruitment.hr_applicant_view_form').id,
            view_type='form',
        )
        root = etree.fromstring(view['arch'].encode())
        header_group = root.xpath('//sheet/group[1]/group[2]')[0]
        department = header_group.xpath('./field[@name="department_id"]')
        job = header_group.xpath('./field[@name="job_id"]')

        self.assertEqual(len(department), 1)
        self.assertEqual(department[0].get('string'), 'Departamento')
        self.assertEqual(department[0].get('readonly'), '1')
        self.assertEqual(len(job), 1)
        self.assertLess(header_group.index(department[0]), header_group.index(job[0]))
        self.assertEqual(
            len(root.xpath('//page[@name="application_details"]//field[@name="department_id"]')),
            1,
            'O campo original de departamento em Detalhes deve continuar disponível.',
        )

    def test_interview_result_fields_are_stacked_in_one_column(self):
        """Verifica o comportamento do processo de RH descrito pelo cenário automatizado."""
        view = self.env['hr.applicant'].get_view(
            view_id=self.env.ref('hr_recruitment.hr_applicant_view_form').id,
            view_type='form',
        )
        root = etree.fromstring(view['arch'].encode())
        summary_group = root.xpath("//group[@name='voigt_interview_results']")[0]
        self.assertEqual(summary_group.get('col'), '2')
        self.assertEqual(
            summary_group.xpath('./field/@name'),
            [
                'voigt_matrix_adherence', 'voigt_hr_interview_result',
                'voigt_technical_interview_result', 'voigt_document_result',
                'voigt_qae_result',
            ],
        )
        for field_name in (
            'voigt_hr_interview_result', 'voigt_technical_interview_result',
            'voigt_qae_result', 'voigt_document_result',
        ):
            self.assertEqual(
                summary_group.xpath(f"./field[@name='{field_name}']/@readonly"), ['1'],
            )
        self.assertFalse(summary_group.xpath("./field[@name='voigt_matrix_adherence'][@readonly='1']"))

    def test_applicant_chatter_keeps_native_attachment_preview_structure(self):
        """Verifica o comportamento do processo de RH descrito pelo cenário automatizado."""
        view = self.env['hr.applicant'].get_view(
            view_id=self.env.ref('hr_recruitment.hr_applicant_view_form').id,
            view_type='form',
        )
        root = etree.fromstring(view['arch'].encode())
        sheet = root.xpath('//sheet')[0]
        chatter = root.xpath('//chatter')
        notebook = sheet.xpath('./notebook')
        attachment_preview = root.xpath("//div[contains(concat(' ', normalize-space(@class), ' '), ' o_attachment_preview ')]")

        self.assertEqual(len(chatter), 1)
        self.assertEqual(len(notebook), 1)
        self.assertEqual(len(attachment_preview), 1)
        self.assertIs(chatter[0].getparent(), root)
        self.assertEqual(chatter[0].getprevious(), attachment_preview[0])

    def test_qae_summary_follows_assessments_and_is_readonly(self):
        """Verifica o comportamento do processo de RH descrito pelo cenário automatizado."""
        administrator = self.env.ref('base.user_admin')
        applicant = self.env['hr.applicant'].create({
            'partner_name': 'Candidata - resumo QAE', 'job_id': self.job.id,
        })
        self.assertFalse(applicant.voigt_qae_result)

        qae = self.env['voigt.applicant.assessment'].create({
            'applicant_id': applicant.id, 'assessment_type': 'qae_01',
            'assessor_id': administrator.id,
            'score': 80,
        })
        self.assertEqual(applicant.voigt_qae_result, 'pending')
        qae.action_evaluate()
        self.assertEqual(applicant.voigt_qae_result, 'approved')

        newer_qae = self.env['voigt.applicant.assessment'].create({
            'applicant_id': applicant.id, 'assessment_type': 'qae_02',
            'assessor_id': administrator.id,
            'assessment_date': fields.Date.add(fields.Date.context_today(self), days=1),
            'score': 40,
        })
        self.assertEqual(applicant.voigt_qae_result, 'pending')
        newer_qae.action_evaluate()
        self.assertEqual(applicant.voigt_qae_result, 'rejected')

    def test_admission_document_summary_follows_required_checklist_state(self):
        """Verifica o comportamento do processo de RH descrito pelo cenário automatizado."""
        administrator = self.env.ref('base.user_admin')
        applicant = self.env['hr.applicant'].create({
            'partner_name': 'Candidata - resumo documental', 'job_id': self.job.id,
        })
        required_documents = applicant.voigt_document_ids.filtered('required')
        self.assertTrue(required_documents)
        self.assertEqual(applicant.voigt_document_result, 'not_started')

        required_documents.write({'state': 'requested'})
        self.assertEqual(applicant.voigt_document_result, 'pending')
        required_documents[0].with_user(administrator).action_mark_received()
        self.assertEqual(applicant.voigt_document_result, 'partial')
        required_documents[0].with_user(administrator).action_verify()
        self.assertEqual(applicant.voigt_document_result, 'partial')

        remaining_documents = required_documents[1:]
        remaining_documents.write({'state': 'requested'})
        remaining_documents.with_user(administrator).action_mark_received()
        remaining_documents.with_user(administrator).action_verify()
        self.assertEqual(applicant.voigt_document_result, 'completed')

    def test_managed_interview_result_properties_are_hidden_but_other_properties_remain(self):
        """Verifica o comportamento do processo de RH descrito pelo cenário automatizado."""
        definitions = [
            {'name': 'test_hr_interview_result', 'string': 'Entrevista RH', 'type': 'char'},
            {'name': 'test_technical_interview_result', 'string': 'Entrevista técnica', 'type': 'char'},
            {'name': 'test_matrix_adherence', 'string': 'Adesão à Matriz de Competências', 'type': 'char'},
            {'name': 'test_qae_result', 'string': 'Resultado QAE (RQ 079 / RQ 081)', 'type': 'selection'},
            {'name': 'test_document_result', 'string': 'Conferência documental (RQ 052)', 'type': 'selection'},
        ]
        self.company.sudo().write({'applicant_properties_definition': definitions})
        definitions_by_name = {
            definition['name']: definition
            for definition in self.company.sudo().applicant_properties_definition
        }
        self.assertTrue(definitions_by_name['test_hr_interview_result']['hidden'])
        self.assertTrue(definitions_by_name['test_technical_interview_result']['hidden'])
        self.assertTrue(definitions_by_name['test_qae_result']['hidden'])
        self.assertTrue(definitions_by_name['test_document_result']['hidden'])
        self.assertFalse(definitions_by_name['test_matrix_adherence'].get('hidden', False))

    def _configure_matrix_adherence(self):
        """Apoia internamente o fluxo de negócio e mantém os registros relacionados consistentes."""
        property_name = 'voigt_test_matrix_adherence'
        self.company.sudo().write({'applicant_properties_definition': [
            {
                'name': property_name, 'string': 'Aderência à Matriz de Competências', 'type': 'selection',
                'selection': [
                    ['pending', 'Pendente'],
                    ['meets', 'Atende aos requisitos avaliados'],
                    ['does_not_meet', 'Não atende aos requisitos avaliados'],
                    ['exception', 'Exceção em análise'],
                ],
            },
        ]})
        current_stage = self.env['hr.recruitment.stage'].create({
            'name': 'Triagem com matriz - teste', 'sequence': 100, 'voigt_gate': 'matrix',
        })
        next_stage = self.env['hr.recruitment.stage'].create({
            'name': 'Entrevista após matriz - teste', 'sequence': 110,
        })
        return property_name, current_stage, next_stage

    def _create_matrix_applicant(self, property_name, current_stage, decision=False, notes=False):
        """Apoia internamente o fluxo de negócio e mantém os registros relacionados consistentes."""
        vals = {
            'partner_name': 'Candidato teste de aderência à matriz', 'job_id': self.job.id,
            'stage_id': current_stage.id,
        }
        if notes:
            vals['applicant_notes'] = notes
        applicant = self.env['hr.applicant'].create(vals)
        if decision:
            applicant.write({'applicant_properties': {property_name: decision}})
        return applicant

    def test_matrix_adherence_blocks_forward_movement_when_unfilled(self):
        """Verifica o comportamento do processo de RH descrito pelo cenário automatizado."""
        property_name, current_stage, next_stage = self._configure_matrix_adherence()
        applicant = self._create_matrix_applicant(property_name, current_stage)
        with self.assertRaisesRegex(UserError, 'Preencha “Aderência à Matriz de Competências”'):
            applicant.write({'stage_id': next_stage.id})
        self.assertEqual(applicant.stage_id, current_stage)

    def test_matrix_adherence_can_be_corrected_after_blocked_stage_attempt(self):
        """Verifica o comportamento do processo de RH descrito pelo cenário automatizado."""
        property_name, current_stage, next_stage = self._configure_matrix_adherence()
        applicant = self._create_matrix_applicant(property_name, current_stage)

        with self.assertRaisesRegex(UserError, 'Preencha “Aderência à Matriz de Competências”'):
            applicant.write({'stage_id': next_stage.id})

        self.assertEqual(applicant.stage_id, current_stage)
        self.assertFalse(applicant.applicant_properties.get(property_name))
        applicant.write({'voigt_matrix_adherence': 'meets'})
        self.assertEqual(applicant.voigt_matrix_adherence, 'meets')
        applicant.write({'stage_id': next_stage.id})
        self.assertEqual(applicant.stage_id, next_stage)

    def test_matrix_adherence_allows_qualified_decision(self):
        """Verifica o comportamento do processo de RH descrito pelo cenário automatizado."""
        property_name, current_stage, next_stage = self._configure_matrix_adherence()
        applicant = self._create_matrix_applicant(property_name, current_stage, 'meets')
        applicant.write({'stage_id': next_stage.id})
        self.assertEqual(applicant.stage_id, next_stage)

    def test_matrix_exception_requires_note_and_allows_advance_with_justification(self):
        """Verifica o comportamento do processo de RH descrito pelo cenário automatizado."""
        property_name, current_stage, next_stage = self._configure_matrix_adherence()
        applicant = self._create_matrix_applicant(property_name, current_stage, 'exception')
        with self.assertRaisesRegex(UserError, 'justificativa da exceção na aba Nota'):
            applicant.write({'stage_id': next_stage.id})
        applicant.write({'applicant_notes': '<p>Exceção justificada para o teste.</p>'})
        applicant.write({'stage_id': next_stage.id})
        self.assertEqual(applicant.stage_id, next_stage)

    def test_pending_or_non_qualifying_matrix_outcome_closes_and_saves_talent_to_pool(self):
        """Verifica o comportamento do processo de RH descrito pelo cenário automatizado."""
        property_name, current_stage, next_stage = self._configure_matrix_adherence()
        pool = self.env['hr.talent.pool'].sudo().create({
            'name': 'Banco de talentos - matriz teste', 'company_id': self.company.id,
        })
        reason = self.env['hr.applicant.refuse.reason'].sudo().create({
            'name': 'Encerramento por resultado da matriz - teste',
        })
        for decision in ('pending', 'does_not_meet'):
            with self.subTest(decision=decision):
                applicant = self._create_matrix_applicant(property_name, current_stage, decision)
                with self.assertRaisesRegex(UserError, 'Encerrar e enviar ao banco de talentos'):
                    applicant.write({'stage_id': next_stage.id})
                self.assertTrue(applicant.active)
                action = applicant.action_voigt_open_matrix_outcome_closure()
                self.assertEqual(action['res_model'], 'voigt.matrix.outcome.closure.wizard')
                wizard = self.env['voigt.matrix.outcome.closure.wizard'].create({
                    'applicant_id': applicant.id, 'refuse_reason_id': reason.id, 'talent_pool_id': pool.id,
                })
                wizard.action_confirm()
                self.assertFalse(applicant.active)
                self.assertEqual(applicant.refuse_reason_id, reason)
                self.assertTrue(applicant.pool_applicant_id.is_pool_applicant)
                self.assertIn(pool, applicant.pool_applicant_id.talent_pool_ids)

    def test_matrix_adherence_property_uses_company_label_and_selection_options(self):
        """Verifica o comportamento do processo de RH descrito pelo cenário automatizado."""
        property_name, current_stage, _next_stage = self._configure_matrix_adherence()
        applicant = self._create_matrix_applicant(property_name, current_stage, 'meets')
        self.assertEqual(applicant.voigt_matrix_adherence, 'meets')

    def test_matrix_adherence_form_control_is_visible_and_writes_company_property(self):
        """Verifica o comportamento do processo de RH descrito pelo cenário automatizado."""
        property_name, current_stage, _next_stage = self._configure_matrix_adherence()
        view = self.env['hr.applicant'].get_view(
            view_id=self.env.ref('hr_recruitment.hr_applicant_view_form').id,
            view_type='form',
        )
        root = etree.fromstring(view['arch'].encode())
        group = root.xpath("//group[@name='voigt_interview_results']")
        self.assertEqual(len(group), 1)
        field_node = group[0].xpath("./field[@name='voigt_matrix_adherence']")
        self.assertEqual(len(field_node), 1)
        self.assertEqual(field_node[0].get('widget'), 'voigt_matrix_adherence')
        self.assertEqual(len(root.xpath("//field[@name='voigt_matrix_adherence']")), 1)
        self.assertNotEqual(field_node[0].get('readonly'), '1')
        field_metadata = self.env['hr.applicant'].fields_get(['voigt_matrix_adherence'])['voigt_matrix_adherence']
        self.assertEqual(field_metadata['string'], 'Aderência à Matriz de Competências')
        self.assertEqual(field_metadata['selection'], (
            ('pending', 'Pendente'),
            ('meets', 'Atende aos requisitos avaliados'),
            ('does_not_meet', 'Não atende aos requisitos avaliados'),
            ('exception', 'Exceção em análise'),
        ))

        applicant = self._create_matrix_applicant(property_name, current_stage)
        applicant.voigt_matrix_adherence = 'exception'
        self.assertEqual(applicant.applicant_properties[property_name], 'exception')
        self.assertEqual(applicant.voigt_matrix_adherence, 'exception')

    def test_selection_matrix_property_is_hidden_from_generic_properties_widget(self):
        """Verifica o comportamento do processo de RH descrito pelo cenário automatizado."""
        property_name, current_stage, _next_stage = self._configure_matrix_adherence()
        definitions = {item['name']: item for item in self.company.sudo().applicant_properties_definition}
        self.assertTrue(definitions[property_name]['hidden'])
        applicant = self._create_matrix_applicant(property_name, current_stage)
        applicant.voigt_matrix_adherence = 'does_not_meet'
        self.assertEqual(applicant._voigt_matrix_property_value()[1][1], 'Não atende aos requisitos avaliados')

    def test_matrix_adherence_reopens_and_roundtrips_opaque_options_without_losing_other_properties(self):
        """Verifica o comportamento do processo de RH descrito pelo cenário automatizado."""
        property_name = 'voigt_matrix_adherence_opaque'
        unrelated_name = 'voigt_matrix_unrelated'
        option_keys = {
            'pending': 'choice_101',
            'meets': 'choice_205',
            'does_not_meet': 'choice_309',
            'exception': 'choice_407',
        }
        labels = {
            'pending': 'Pendente',
            'meets': 'Atende aos requisitos avaliados',
            'does_not_meet': 'Não atende aos requisitos avaliados',
            'exception': 'Exceção em análise',
        }
        self.company.sudo().write({'applicant_properties_definition': [
            {
                'name': property_name, 'string': 'Aderência à Matriz de Competências', 'type': 'selection',
                'selection': [[key, labels[value]] for value, key in option_keys.items()],
            },
            {'name': unrelated_name, 'string': 'Outra propriedade de teste', 'type': 'char'},
        ]})
        stage = self.env['hr.recruitment.stage'].create({
            'name': 'Triagem - opções opacas', 'sequence': 100, 'voigt_gate': 'matrix',
        })
        applicant = self._create_matrix_applicant(property_name, stage)
        applicant.write({'applicant_properties': {unrelated_name: 'Valor preservado'}})

        for decision, option_key in option_keys.items():
            with self.subTest(decision=decision):
                applicant.write({'voigt_matrix_adherence': decision})
                applicant.invalidate_recordset(['applicant_properties', 'voigt_matrix_adherence'])
                self.assertEqual(applicant.applicant_properties[property_name], option_key)
                self.assertEqual(applicant.applicant_properties[unrelated_name], 'Valor preservado')
                self.assertEqual(applicant.voigt_matrix_adherence, decision)
                self.assertEqual(applicant._voigt_matrix_property_value()[1][1], labels[decision])

    def _create_job_without_competency_matrix(self):
        """Apoia internamente o fluxo de negócio e mantém os registros relacionados consistentes."""
        return self.env['hr.job'].create({
            'name': 'Cargo sem matriz - teste', 'company_id': self.company.id,
            'department_id': self.department.id, 'voigt_profile': 'other',
        })

    def test_empty_job_matrix_defaults_adherence_to_meets_on_applicant_creation(self):
        """Verifica o comportamento do processo de RH descrito pelo cenário automatizado."""
        property_name, current_stage, next_stage = self._configure_matrix_adherence()
        job = self._create_job_without_competency_matrix()
        applicant = self.env['hr.applicant'].create({
            'partner_name': 'Candidata sem matriz - padrão automático',
            'job_id': job.id, 'stage_id': current_stage.id,
        })

        self.assertFalse(applicant.voigt_competency_ids)
        self.assertEqual(applicant.applicant_properties.get(property_name), 'meets')
        self.assertEqual(applicant.voigt_matrix_adherence, 'meets')
        applicant.write({'stage_id': next_stage.id})
        self.assertEqual(applicant.stage_id, next_stage)

    def test_empty_job_matrix_defaults_adherence_in_candidate_form_onchange(self):
        """Verifica o comportamento do processo de RH descrito pelo cenário automatizado."""
        property_name, _current_stage, _next_stage = self._configure_matrix_adherence()
        job = self._create_job_without_competency_matrix()
        applicant = self.env['hr.applicant'].new({
            'partner_name': 'Candidata do formulário sem matriz - teste',
            'company_id': self.company.id,
        })

        applicant.job_id = job
        applicant._onchange_job_id_voigt_empty_matrix_default()

        self.assertFalse(applicant.voigt_competency_ids)
        self.assertEqual(applicant.applicant_properties.get(property_name), 'meets')

    def test_empty_job_matrix_defaults_existing_blank_adherence_before_stage_gate(self):
        """Verifica o comportamento do processo de RH descrito pelo cenário automatizado."""
        property_name, current_stage, next_stage = self._configure_matrix_adherence()
        job = self._create_job_without_competency_matrix()
        applicant = self.env['hr.applicant'].create({
            'partner_name': 'Candidata legada sem decisão - teste',
            'job_id': job.id, 'stage_id': current_stage.id,
        })
        # Simula candidatura criada antes da regra de preenchimento automático.
        applicant.with_context(voigt_skip_matrix_default=True).write({
            'applicant_properties': {property_name: False},
        })

        applicant.write({'stage_id': next_stage.id})

        self.assertEqual(applicant.applicant_properties.get(property_name), 'meets')
        self.assertEqual(applicant.stage_id, next_stage)

    def test_empty_job_matrix_does_not_overwrite_an_explicit_pending_decision(self):
        """Verifica o comportamento do processo de RH descrito pelo cenário automatizado."""
        property_name, current_stage, next_stage = self._configure_matrix_adherence()
        job = self._create_job_without_competency_matrix()
        applicant = self.env['hr.applicant'].create({
            'partner_name': 'Candidata com decisão explícita - teste',
            'job_id': job.id, 'stage_id': current_stage.id,
        })
        applicant.write({'applicant_properties': {property_name: 'pending'}})

        with self.assertRaisesRegex(UserError, 'Encerrar e enviar ao banco de talentos'):
            applicant.write({'stage_id': next_stage.id})
        self.assertEqual(applicant.applicant_properties.get(property_name), 'pending')
        self.assertEqual(applicant.stage_id, current_stage)

    def test_request_submission_starts_approval_flow(self):
        """Verifica o comportamento do processo de RH descrito pelo cenário automatizado."""
        request = self.env['voigt.recruitment.request'].create({
            'department_id': self.department.id, 'requested_job_id': self.job.id,
            'employment_type': 'permanent', 'reason': 'headcount',
            'justification': 'Aumento aprovado no orçamento', 'work_schedule': 'Turno diurno',
            'salary_reference': 'Faixa vigente',
        })
        request.action_submit()
        self.assertEqual(request.state, 'to_approve')
        with self.assertRaises(UserError):
            request.write({'state': 'approved'})

    def test_request_form_can_create_explicit_draft_with_empty_approval_fields(self):
        """Verifica o comportamento do processo de RH descrito pelo cenário automatizado."""
        request = self.env['voigt.recruitment.request'].create({
            'department_id': self.department.id, 'job_title': 'Auxiliar de Produção',
            'employment_type': 'permanent', 'reason': 'headcount',
            'justification': 'Reposição planejada da capacidade do setor.',
            'work_schedule': 'Turno conforme escala do setor', 'salary_reference': 'Faixa aprovada',
            'quantity': 1, 'requester_id': self.env.user.id, 'state': 'draft',
            'department_approver_id': False, 'department_approved_at': False,
            'director_approver_id': False, 'director_approved_at': False,
        })
        self.assertEqual(request.state, 'draft')
        self.assertFalse(request.department_approver_id)
        self.assertFalse(request.director_approver_id)

    def test_request_requires_a_selected_job_before_submission(self):
        """Verifica o comportamento do processo de RH descrito pelo cenário automatizado."""
        request = self.env['voigt.recruitment.request'].create({
            'department_id': self.department.id,
            'employment_type': 'permanent', 'reason': 'headcount',
            'justification': 'Solicitação criada sem cargo para validar a mensagem.',
            'work_schedule': 'Turno diurno', 'salary_reference': 'Faixa vigente',
        })
        with self.assertRaises(UserError):
            request.action_submit()

    def test_request_can_select_existing_department_job_and_links_rq(self):
        """Verifica o comportamento do processo de RH descrito pelo cenário automatizado."""
        request = self.env['voigt.recruitment.request'].create({
            'department_id': self.department.id, 'requested_job_id': self.job.id,
            'employment_type': 'permanent', 'reason': 'headcount',
            'justification': 'Solicitação fictícia vinculada a uma posição existente.',
            'work_schedule': 'Turno diurno', 'salary_reference': 'Faixa vigente',
        })
        self.assertEqual(request.job_title, self.job.name)
        self.assertEqual(self.job.voigt_request_id, request)
        self.assertIn(self.job, request.job_ids)

    def test_request_populates_configured_hr_job_rq_properties_and_keeps_them_updated(self):
        """Verifica o comportamento do processo de RH descrito pelo cenário automatizado."""
        request = self.env['voigt.recruitment.request'].create({
            'department_id': self.department.id, 'requested_job_id': self.job.id,
            'employment_type': 'permanent', 'reason': 'headcount',
            'justification': 'RQ de teste para validar a sincronização das propriedades da vaga.',
            'work_schedule': 'Turno diurno', 'salary_reference': 'Faixa vigente',
        })
        properties = self.job.job_properties
        self.assertEqual(properties[self.request_property_ids['number']], request.name)
        self.assertEqual(properties[self.request_property_ids['employment']], 'efetivo')
        self.assertEqual(properties[self.request_property_ids['reason']], 'aumento')

        request.write({
            'employment_type': 'temporary', 'reason': 'replacement', 'replacement_for': 'Operador - teste',
        })

        properties = self.job.job_properties
        self.assertEqual(properties[self.request_property_ids['number']], request.name)
        self.assertEqual(properties[self.request_property_ids['employment']], 'temporario')
        self.assertEqual(properties[self.request_property_ids['reason']], 'substituicao')

    def test_linking_existing_request_backfills_legacy_job_properties(self):
        """Verifica o comportamento do processo de RH descrito pelo cenário automatizado."""
        request = self.env['voigt.recruitment.request'].create({
            'department_id': self.department.id,
            'employment_type': 'intern', 'reason': 'other',
            'justification': 'RQ existente para validar o preenchimento retroativo dos campos.',
            'work_schedule': 'Jornada de estágio', 'salary_reference': 'Bolsa vigente',
        })
        self.job.write({'voigt_request_id': request.id})
        self.job.write({'job_properties': False})

        request._sync_voigt_request_properties(self.job)

        properties = self.job.job_properties
        self.assertEqual(properties[self.request_property_ids['number']], request.name)
        self.assertEqual(properties[self.request_property_ids['employment']], 'estagio')
        self.assertEqual(properties[self.request_property_ids['reason']], 'outros')

    def test_changing_rq_job_clears_only_its_managed_properties(self):
        """Verifica o comportamento do processo de RH descrito pelo cenário automatizado."""
        request = self.env['voigt.recruitment.request'].create({
            'department_id': self.department.id, 'requested_job_id': self.job.id,
            'employment_type': 'permanent', 'reason': 'headcount',
            'justification': 'RQ de teste para validar a limpeza das propriedades ao trocar a vaga.',
            'work_schedule': 'Turno diurno', 'salary_reference': 'Faixa vigente',
        })
        self.job.write({'job_properties': {
            **self.job.job_properties, self.request_property_ids['unrelated']: 'manter este valor',
        }})
        alternate_job = self.env['hr.job'].create({
            'name': 'Vaga alternativa propriedades - teste', 'company_id': self.company.id,
            'department_id': self.department.id,
        })

        request.write({'requested_job_id': alternate_job.id})

        self.assertEqual(self.job.job_properties, {self.request_property_ids['unrelated']: 'manter este valor'})
        self.assertEqual(alternate_job.job_properties[self.request_property_ids['number']], request.name)

    def test_a_job_cannot_be_linked_to_two_requests(self):
        """Verifica o comportamento do processo de RH descrito pelo cenário automatizado."""
        request_values = {
            'department_id': self.department.id,
            'requested_job_id': self.job.id,
            'employment_type': 'permanent', 'reason': 'headcount',
            'justification': 'Solicitação fictícia para testar exclusividade do vínculo.',
            'work_schedule': 'Turno diurno', 'salary_reference': 'Faixa vigente',
        }
        self.env['voigt.recruitment.request'].create(request_values)
        with self.assertRaises(ValidationError):
            self.env['voigt.recruitment.request'].create(request_values)

    def test_request_create_and_edit_job_context_links_new_position(self):
        """Verifica o comportamento do processo de RH descrito pelo cenário automatizado."""
        request = self.env['voigt.recruitment.request'].create({
            'department_id': self.department.id,
            'employment_type': 'permanent', 'reason': 'headcount',
            'justification': 'Solicitação fictícia para testar o atalho de criação.',
            'work_schedule': 'Turno diurno', 'salary_reference': 'Faixa vigente',
        })
        new_job = self.env['hr.job'].with_context(
            default_department_id=self.department.id,
            default_company_id=self.company.id,
            default_voigt_request_id=request.id,
        ).create({'name': 'Operador novo - teste', 'department_id': self.department.id,
                  'company_id': self.company.id})
        request.write({'requested_job_id': new_job.id})
        self.assertEqual(request.job_title, new_job.name)
        self.assertEqual(new_job.voigt_request_id, request)
        self.assertIn(new_job, request.job_ids)

    def test_request_form_filters_jobs_and_offers_create_and_edit_defaults(self):
        """Verifica o comportamento do processo de RH descrito pelo cenário automatizado."""
        view = self.env['voigt.recruitment.request'].get_view(
            view_id=self.env.ref('voigt_hr_recruitment.voigt_recruitment_request_view_form').id,
            view_type='form',
        )
        root = etree.fromstring(view['arch'].encode())
        job_field = root.xpath("//field[@name='requested_job_id']")[0]
        self.assertIn("'department_id'", job_field.get('domain'))
        self.assertIn("'company_id'", job_field.get('domain'))
        self.assertIn("'default_department_id'", job_field.get('context'))
        self.assertIn("'default_voigt_request_id'", job_field.get('context'))
        self.assertIn('no_quick_create', job_field.get('options'))

    def test_job_form_shows_voigt_context_in_a_dedicated_readable_tab(self):
        """Verifica o comportamento do processo de RH descrito pelo cenário automatizado."""
        view = self.env['hr.job'].get_view(
            view_id=self.env.ref('hr.view_hr_job_form').id,
            view_type='form',
        )
        root = etree.fromstring(view['arch'].encode())
        voigt_page = root.xpath("//page[@name='voigt_process_page']")
        self.assertEqual(len(voigt_page), 1)
        self.assertEqual(voigt_page[0].get('string'), 'Processo Voigt')
        page_names = root.xpath("//notebook/page/@name")
        self.assertLess(page_names.index('voigt_process_page'), page_names.index('recruitment_page'))
        self.assertEqual(
            voigt_page[0].xpath(".//field/@name")[:9],
            [
                'voigt_profile', 'voigt_request_id', 'voigt_request_state',
                'voigt_request_reason', 'voigt_request_employment_type',
                'voigt_request_quantity', 'voigt_request_salary_reference',
                'voigt_request_work_schedule', 'voigt_request_justification',
            ],
        )
        self.assertIn('voigt_competency_ids', voigt_page[0].xpath(".//field/@name"))
        self.assertFalse(root.xpath("//div[contains(@class, 'oe_title')]//field[@name='voigt_profile']"))
        self.assertFalse(root.xpath("//div[contains(@class, 'oe_title')]//field[@name='voigt_request_id']"))

    def test_request_rejects_job_from_another_department(self):
        """Verifica o comportamento do processo de RH descrito pelo cenário automatizado."""
        other_department = self.env['hr.department'].sudo().create({
            'name': 'Outro departamento Voigt - teste', 'company_id': self.company.id,
        })
        other_job = self.env['hr.job'].sudo().create({
            'name': 'Cargo de outro departamento - teste',
            'company_id': self.company.id, 'department_id': other_department.id,
        })
        with self.assertRaises(ValidationError):
            self.env['voigt.recruitment.request'].create({
                'department_id': self.department.id, 'requested_job_id': other_job.id,
                'employment_type': 'permanent', 'reason': 'headcount',
                'justification': 'Solicitação incompatível criada para testar a regra.',
                'work_schedule': 'Turno diurno', 'salary_reference': 'Faixa vigente',
            })

    def test_changing_approved_request_job_reopens_approvals_and_moves_link(self):
        """Verifica o comportamento do processo de RH descrito pelo cenário automatizado."""
        administrator = self.env.ref('base.user_admin')
        request = self.env['voigt.recruitment.request'].with_user(administrator).create({
            'department_id': self.department.id, 'requested_job_id': self.job.id,
            'employment_type': 'permanent', 'reason': 'headcount',
            'justification': 'Solicitação fictícia para testar troca de cargo.',
            'work_schedule': 'Turno diurno', 'salary_reference': 'Faixa vigente',
        })
        request.with_user(administrator).action_submit()
        request.with_user(administrator).action_approve_department()
        request.with_user(administrator).action_approve_director()
        alternative_job = self.env['hr.job'].with_user(administrator).create({
            'name': 'Auxiliar alternativo - teste', 'company_id': self.company.id,
            'department_id': self.department.id,
        })

        request.with_user(administrator).write({'requested_job_id': alternative_job.id})

        self.assertEqual(request.state, 'draft')
        self.assertFalse(request.department_approver_id)
        self.assertFalse(self.job.voigt_request_id)
        self.assertEqual(alternative_job.voigt_request_id, request)
        self.assertEqual(request.job_title, alternative_job.name)

    def test_system_administrator_can_complete_test_approvals_for_own_request(self):
        """Verifica o comportamento do processo de RH descrito pelo cenário automatizado."""
        administrator = self.env.ref('base.user_admin')
        self.assertTrue(administrator.has_group('base.group_system'))
        request = self.env['voigt.recruitment.request'].with_user(administrator).create({
            'department_id': self.department.id, 'requested_job_id': self.job.id,
            'employment_type': 'permanent', 'reason': 'headcount',
            'justification': 'Aumento de capacidade previsto para o setor.',
            'work_schedule': 'Turno conforme escala do setor', 'salary_reference': 'Faixa aprovada',
            'quantity': 1, 'requester_id': administrator.id, 'state': 'draft',
            'department_approver_id': False, 'department_approved_at': False,
            'director_approver_id': False, 'director_approved_at': False,
        })
        request.with_user(administrator).action_submit()
        request.with_user(administrator).action_approve_department()
        request.with_user(administrator).action_approve_director()
        self.assertEqual(request.state, 'approved')
        self.assertEqual(request.department_approver_id, administrator)
        self.assertEqual(request.director_approver_id, administrator)

    def test_regular_requester_still_cannot_approve_own_request(self):
        """Verifica o comportamento do processo de RH descrito pelo cenário automatizado."""
        requester = self.env['res.users'].sudo().create({
            'name': 'Requisitante comum de teste', 'login': 'voigt-requester-test',
            'group_ids': [(6, 0, [
                self.env.ref('base.group_user').id,
                self.env.ref('hr_recruitment.group_hr_recruitment_user').id,
            ])],
            'company_id': self.company.id, 'company_ids': [(6, 0, [self.company.id])],
        })
        request = self.env['voigt.recruitment.request'].sudo().create({
            'company_id': self.company.id, 'department_id': self.department.id,
            'requested_job_id': self.job.id, 'employment_type': 'permanent', 'reason': 'headcount',
            'justification': 'Solicitação fictícia de teste.', 'work_schedule': 'Turno de teste',
            'salary_reference': 'Faixa de teste', 'requester_id': requester.id,
        })
        request.with_user(requester).action_submit()
        with self.assertRaises(UserError):
            request.with_user(requester).action_approve_department()

    def test_system_administrator_can_complete_occupational_result_for_testing(self):
        """Verifica o comportamento do processo de RH descrito pelo cenário automatizado."""
        administrator = self.env.ref('base.user_admin')
        applicant = self.env['hr.applicant'].sudo().create({
            'partner_name': 'Candidato fictício para teste', 'job_id': self.job.id,
        })
        assessment = self.env['voigt.occupational.assessment'].sudo().create({
            'applicant_id': applicant.id,
        })
        assessment.with_user(administrator).action_mark_fit()
        self.assertEqual(assessment.status, 'fit')
        self.assertEqual(assessment.result_by_id, administrator)

    def test_system_administrator_can_grant_conditional_approval_to_own_assessment(self):
        """Verifica o comportamento do processo de RH descrito pelo cenário automatizado."""
        administrator = self.env.ref('base.user_admin')
        applicant = self.env['hr.applicant'].sudo().create({
            'partner_name': 'Candidato fictício para teste', 'job_id': self.job.id,
        })
        assessment = self.env['voigt.applicant.assessment'].sudo().create({
            'applicant_id': applicant.id, 'assessment_type': 'qae_01',
            'assessor_id': administrator.id,
        })
        action = assessment.with_user(administrator).action_approve_conditionally()
        self.assertEqual(action['res_model'], 'voigt.assessment.conditional.approval.wizard')
        self.assertEqual(action['target'], 'new')
        wizard = self.env['voigt.assessment.conditional.approval.wizard'].with_user(administrator).create({
            'assessment_id': assessment.id,
            'reason': 'Exceção de demonstração do fluxo administrativo.',
        })
        self.assertEqual(wizard.action_confirm()['type'], 'ir.actions.act_window_close')
        self.assertEqual(assessment.result, 'conditional')
        self.assertEqual(assessment.conditional_approver_id, administrator)
        self.assertTrue(assessment.conditional_approved_at)
        self.assertEqual(assessment.conditional_reason, 'Exceção de demonstração do fluxo administrativo.')

    def test_administrator_can_complete_tutorial_flow_end_to_end(self):
        """Verifica o comportamento do processo de RH descrito pelo cenário automatizado."""
        administrator = self.env.ref('base.user_admin')
        job = self.env['hr.job'].with_user(administrator).create({
            'name': 'Auxiliar de Produção - Rebarbação (Treinamento)',
            'company_id': self.company.id, 'department_id': self.department.id,
            'voigt_profile': 'production_rebarbacao',
        })
        request = self.env['voigt.recruitment.request'].with_user(administrator).create({
            'company_id': self.company.id, 'department_id': self.department.id,
            'requested_job_id': job.id, 'quantity': 1,
            'employment_type': 'permanent', 'reason': 'headcount',
            'justification': 'Caso fictício para validar o tutorial do addon.',
            'work_schedule': 'Turno de teste', 'salary_reference': 'Faixa de demonstração',
            'requester_id': administrator.id, 'state': 'draft',
            'department_approver_id': False, 'department_approved_at': False,
            'director_approver_id': False, 'director_approved_at': False,
        })
        request.with_user(administrator).action_submit()
        request.with_user(administrator).action_approve_department()
        request.with_user(administrator).action_approve_director()

        applicant = self.env['hr.applicant'].with_user(administrator).create({
            'partner_name': 'Candidato Fictício Voigt - Treinamento', 'job_id': job.id,
            'company_id': self.company.id,
        })

        hr_stage = self.env['hr.recruitment.stage'].with_user(administrator).create({
            'name': 'Entrevista RH - Tutorial', 'sequence': 10, 'voigt_gate': 'screening',
        })
        technical_stage = self.env['hr.recruitment.stage'].with_user(administrator).create({
            'name': 'Entrevista técnica - Tutorial', 'sequence': 20, 'voigt_gate': 'technical',
        })
        admission_stage = self.env['hr.recruitment.stage'].with_user(administrator).create({
            'name': 'Admissão - Tutorial', 'sequence': 30, 'voigt_gate': 'admission',
        })
        conference_stage = self.env['hr.recruitment.stage'].with_user(administrator).create({
            'name': 'Conferência RQ 052 - Tutorial', 'sequence': 40, 'voigt_gate': 'offer',
        })
        offer_stage = self.env['hr.recruitment.stage'].with_user(administrator).create({
            'name': 'Proposta e contrato de experiência - Tutorial', 'sequence': 50,
            'voigt_gate': 'offer_decision',
        })
        applicant.with_user(administrator).write({'stage_id': hr_stage.id})
        hr_assessment = self.env['voigt.applicant.assessment'].with_user(administrator).create({
            'applicant_id': applicant.id, 'assessment_type': 'hr', 'assessor_id': administrator.id,
        })
        hr_assessment.with_user(administrator).action_mark_approved()
        technical_assessment = self.env['voigt.applicant.assessment'].with_user(administrator).create({
            'applicant_id': applicant.id, 'assessment_type': 'technical', 'assessor_id': administrator.id,
        })
        technical_assessment.with_user(administrator).action_mark_approved()

        # The admission stage is where documents/fitness are completed; entering it is not gated.
        self.assertEqual(applicant.stage_id, admission_stage)
        required_documents = applicant.voigt_document_ids.filtered(lambda item: item.required)
        required_documents.with_user(administrator).write({'state': 'received'})
        required_documents.with_user(administrator).action_verify()
        applicant.with_user(administrator).action_request_occupational_fitness()
        occupational_assessment = applicant.voigt_occupational_assessment_ids
        occupational_assessment.with_user(administrator).action_mark_fit()
        applicant.with_user(administrator).write({'stage_id': conference_stage.id})
        applicant.with_user(administrator).write({'stage_id': offer_stage.id})
        onboarding = self.env['voigt.onboarding'].with_user(administrator).search(
            [('applicant_id', '=', applicant.id)], limit=1,
        )
        self.assertFalse(onboarding, 'RQ 006 must wait until Odoo has an employee record.')
        result = applicant.with_user(administrator).action_voigt_accept_offer()
        self.assertEqual(result['params']['next']['tag'], 'soft_reload')
        onboarding = self.env['voigt.onboarding'].with_user(administrator).search(
            [('applicant_id', '=', applicant.id)], limit=1,
        )
        self.assertTrue(onboarding)
        self.assertEqual(onboarding.employee_id, applicant.employee_id)
        hired_stage = applicant.stage_id
        self.assertEqual(hired_stage.voigt_gate, 'integration')
        self.assertTrue(hired_stage.hired_stage)
        self.assertFalse(hired_stage.job_ids, 'The RQ 006 stage must be shared across vacancies.')
        self.assertFalse(hired_stage.company_id, 'The shared stage must be available across companies.')
        self.assertEqual(hired_stage.name, 'Integração / acompanhamento (RQ 006)')
        self.assertEqual(applicant.voigt_offer_decision, 'accepted')
        self.assertEqual(applicant.application_status, 'hired')
        trainer = self.env['hr.employee'].sudo().create({
            'name': 'Líder Fictício de Treinamento', 'company_id': self.company.id,
        })
        onboarding.with_user(administrator).write({
            'hr_training_done': True, 'quality_training_done': True, 'safety_training_done': True,
            'operational_training_done': True, 'operational_trainer_id': trainer.id,
            'technical_documents_done': True, 'production_task_trained': True,
            'ppe_issue_verified': True,
        })
        onboarding.with_user(administrator).action_approve_practical()
        onboarding.skill_ids.with_user(administrator).write({'rating': '3'})
        onboarding.with_user(administrator).action_confirm_effective()

        self.assertTrue(onboarding.practical_done)
        self.assertEqual(onboarding.final_evaluation, 'confirmed')
        self.assertEqual(applicant.stage_id, hired_stage)

    def test_offer_acceptance_reuses_the_unique_hired_integration_stage(self):
        """Verifica o comportamento do processo de RH descrito pelo cenário automatizado."""
        applicant = self.env['hr.applicant'].create({
            'partner_name': 'Candidata - etapa RQ 006 reutilizada', 'job_id': self.job.id,
            'stage_id': self.env['hr.recruitment.stage'].create({
                'name': 'Proposta - reutilização RQ 006', 'sequence': 70,
                'voigt_gate': 'offer_decision',
            }).id,
        })
        configured_stage = self.env['hr.recruitment.stage'].create({
            'name': 'Integração RQ 006 - existente', 'sequence': 80,
            'job_ids': [(6, 0, [self.job.id])], 'voigt_gate': 'integration', 'hired_stage': True,
        })

        result = applicant._voigt_get_or_create_hired_integration_stage()

        self.assertEqual(result, configured_stage)
        self.assertFalse(configured_stage.job_ids)
        self.assertFalse(configured_stage.company_id)
        self.assertEqual(configured_stage.name, 'Integração / acompanhamento (RQ 006)')
        job_b = self.env['hr.job'].create({
            'name': 'Outra vaga com etapa RQ 006 compartilhada', 'company_id': self.company.id,
            'department_id': self.department.id,
        })
        another_applicant = self.env['hr.applicant'].create({
            'partner_name': 'Candidata - segunda vaga RQ 006', 'job_id': job_b.id,
            'stage_id': applicant.stage_id.id,
        })
        self.assertEqual(another_applicant._voigt_get_or_create_hired_integration_stage(), configured_stage)
        self.assertEqual(self.env['hr.recruitment.stage'].search_count([
            ('voigt_gate', '=', 'integration'), ('hired_stage', '=', True),
        ]), 1)

    def test_offer_acceptance_consolidates_legacy_hired_integration_stages(self):
        """Verifica o comportamento do processo de RH descrito pelo cenário automatizado."""
        applicant = self.env['hr.applicant'].create({
            'partner_name': 'Candidata - etapas RQ 006 duplicadas', 'job_id': self.job.id,
            'stage_id': self.env['hr.recruitment.stage'].create({
                'name': 'Proposta - duplicidade RQ 006', 'sequence': 70,
                'voigt_gate': 'offer_decision',
            }).id,
        })
        duplicate_stages = self.env['hr.recruitment.stage']
        for index in range(2):
            duplicate_stages |= self.env['hr.recruitment.stage'].create({
                'name': 'Integração RQ 006 duplicada %s' % index, 'sequence': 80 + index,
                'job_ids': [(6, 0, [self.job.id])], 'voigt_gate': 'integration', 'hired_stage': True,
            })

        shared_stage = applicant._voigt_get_or_create_hired_integration_stage()

        self.assertEqual(shared_stage, duplicate_stages[0])
        self.assertFalse((duplicate_stages - shared_stage).exists())
        self.assertFalse(shared_stage.job_ids)
        self.assertEqual(self.env['hr.recruitment.stage'].search_count([
            ('voigt_gate', '=', 'integration'), ('hired_stage', '=', True),
        ]), 1)

    def test_shared_integration_stage_moves_existing_hired_applicants(self):
        """Verifica o comportamento do processo de RH descrito pelo cenário automatizado."""
        job_b = self.env['hr.job'].create({
            'name': 'Vaga B para integração compartilhada', 'company_id': self.company.id,
            'department_id': self.department.id,
        })
        hired_stages = self.env['hr.recruitment.stage'].create([
            {
                'name': 'Integração antiga A', 'sequence': 80,
                'job_ids': [(6, 0, [self.job.id])], 'voigt_gate': 'integration', 'hired_stage': True,
            },
            {
                'name': 'Integração antiga B', 'sequence': 90,
                'job_ids': [(6, 0, [job_b.id])], 'voigt_gate': 'integration', 'hired_stage': True,
            },
        ])
        applicants = self.env['hr.applicant'].create([
            {'partner_name': 'Contratada A existente', 'job_id': self.job.id},
            {'partner_name': 'Contratada B existente', 'job_id': job_b.id},
        ])
        employees = self.env['hr.employee'].create([
            {'name': 'Contratada A existente', 'company_id': self.company.id},
            {'name': 'Contratada B existente', 'company_id': self.company.id},
        ])
        # Constrói o estado histórico diretamente porque a gravação normal
        # impede contratar sem passar pela decisão da proposta.
        for index, applicant in enumerate(applicants):
            models.Model.write(applicant, {
                'stage_id': hired_stages[index].id,
                'employee_id': employees[index].id,
                'voigt_offer_decision': 'accepted',
            })
        self.env['voigt.onboarding'].create([
            {'applicant_id': applicant.id, 'admission_date': fields.Date.today()}
            for applicant in applicants
        ])

        shared_stage = self.env['hr.recruitment.stage']._voigt_get_or_create_shared_hired_integration_stage()

        self.assertEqual(applicants.mapped('stage_id'), shared_stage)
        self.assertEqual(applicants.mapped('employee_id'), employees)
        self.assertEqual(self.env['voigt.onboarding'].search_count([('applicant_id', 'in', applicants.ids)]), 2)
        self.assertFalse(shared_stage.job_ids)
        self.assertEqual(self.env['hr.recruitment.stage'].search_count([
            ('voigt_gate', '=', 'integration'), ('hired_stage', '=', True),
        ]), 1)

    def test_shared_integration_stage_keeps_global_stage_when_legacy_duplicates_exist(self):
        """Verifica o comportamento do processo de RH descrito pelo cenário automatizado."""
        global_stage = self.env['hr.recruitment.stage'].create({
            'name': 'Etapa global RQ 006', 'sequence': 80,
            'voigt_gate': 'integration', 'hired_stage': True,
        })
        legacy_stage = self.env['hr.recruitment.stage'].create({
            'name': 'Etapa antiga por vaga', 'sequence': 90,
            'job_ids': [(6, 0, [self.job.id])], 'voigt_gate': 'integration', 'hired_stage': True,
        })
        applicant = self.env['hr.applicant'].create({
            'partner_name': 'Contratada em etapa legada', 'job_id': self.job.id,
        })
        employee = self.env['hr.employee'].create({
            'name': 'Empregada etapa legada', 'company_id': self.company.id,
        })
        models.Model.write(applicant, {
            'stage_id': legacy_stage.id, 'employee_id': employee.id, 'voigt_offer_decision': 'accepted',
        })
        onboarding = self.env['voigt.onboarding'].create({
            'applicant_id': applicant.id, 'admission_date': fields.Date.today(),
        })

        result = self.env['hr.recruitment.stage']._voigt_get_or_create_shared_hired_integration_stage()

        self.assertEqual(result, global_stage)
        self.assertEqual(applicant.stage_id, global_stage)
        self.assertEqual(applicant.employee_id, employee)
        self.assertEqual(onboarding.applicant_id, applicant)
        self.assertFalse(legacy_stage.exists())

    def test_shared_integration_stage_refuses_unqualified_legacy_applicant_without_mutation(self):
        """Verifica o comportamento do processo de RH descrito pelo cenário automatizado."""
        global_stage = self.env['hr.recruitment.stage'].create({
            'name': 'Etapa global RQ 006', 'sequence': 80,
            'voigt_gate': 'integration', 'hired_stage': True,
        })
        legacy_stage = self.env['hr.recruitment.stage'].create({
            'name': 'Etapa antiga por vaga', 'sequence': 90,
            'job_ids': [(6, 0, [self.job.id])], 'voigt_gate': 'integration', 'hired_stage': True,
        })
        applicant = self.env['hr.applicant'].create({
            'partner_name': 'Candidatura legada sem aceite', 'job_id': self.job.id,
        })
        models.Model.write(applicant, {'stage_id': legacy_stage.id})

        with self.assertRaises(UserError):
            self.env['hr.recruitment.stage']._voigt_get_or_create_shared_hired_integration_stage()

        self.assertEqual(applicant.stage_id, legacy_stage)
        self.assertTrue(global_stage.exists())
        self.assertTrue(legacy_stage.exists())
        self.assertEqual(legacy_stage.name, 'Etapa antiga por vaga')

    def test_request_requires_two_distinct_approvers_and_reopens_when_changed(self):
        """Verifica o comportamento do processo de RH descrito pelo cenário automatizado."""
        group_ids = [
            self.env.ref('base.group_user').id,
            self.env.ref('voigt_hr_recruitment.group_voigt_recruitment_manager').id,
        ]
        department_user = self.env['res.users'].sudo().create({
            'name': 'Aprovador setor teste', 'login': 'voigt-dept-approver',
            'group_ids': [(6, 0, group_ids)], 'company_id': self.company.id,
            'company_ids': [(6, 0, [self.company.id])],
        })
        director_user = self.env['res.users'].sudo().create({
            'name': 'Aprovador diretoria teste', 'login': 'voigt-director-approver',
            'group_ids': [(6, 0, group_ids)], 'company_id': self.company.id,
            'company_ids': [(6, 0, [self.company.id])],
        })
        department_employee = self.env['hr.employee'].sudo().create({
            'name': 'Responsável do setor', 'user_id': department_user.id,
            'company_id': self.company.id,
        })
        self.department.sudo().write({'manager_id': department_employee.id})
        request = self.env['voigt.recruitment.request'].create({
            'department_id': self.department.id, 'requested_job_id': self.job.id,
            'employment_type': 'permanent', 'reason': 'headcount',
            'justification': 'Vaga aprovada no planejamento', 'work_schedule': 'Horário do setor',
            'salary_reference': 'Faixa vigente',
        })
        request.action_submit()
        self.env.invalidate_all()
        request.with_user(department_user).action_approve_department()
        self.env.invalidate_all()
        request.with_user(director_user).action_approve_director()
        self.assertEqual(request.state, 'approved')
        request.write({'salary_reference': 'Nova faixa aprovada'})
        self.assertEqual(request.state, 'draft')
        self.assertFalse(request.department_approver_id)

    def test_stage_gate_blocks_unassessed_candidate(self):
        """Verifica o comportamento do processo de RH descrito pelo cenário automatizado."""
        applicant = self.env['hr.applicant'].create({
            'partner_name': 'Candidato de teste', 'job_id': self.job.id,
        })
        next_stage = self.env['hr.recruitment.stage'].create({
            'name': 'Entrevista técnica - Teste', 'sequence': self.screening_stage.sequence + 1,
        })
        # The screening gate belongs to the RH stage, so it must not block entering it.
        applicant.write({'stage_id': self.screening_stage.id})
        self.assertEqual(applicant.stage_id, self.screening_stage)
        with self.assertRaises(UserError):
            applicant.write({'stage_id': next_stage.id})
        self.assertEqual(applicant.stage_id, self.screening_stage)

    def test_screening_gate_requires_saved_approved_hr_assessment(self):
        """Verifica o comportamento do processo de RH descrito pelo cenário automatizado."""
        applicant = self.env['hr.applicant'].create({
            'partner_name': 'Candidata com avaliação RH pendente', 'job_id': self.job.id,
        })
        assessment = self.env['voigt.applicant.assessment'].create({
            'applicant_id': applicant.id,
            'assessment_type': 'hr',
            'assessor_id': self.env.user.id,
        })

        next_stage = self.env['hr.recruitment.stage'].create({
            'name': 'Entrevista técnica - Teste de triagem',
            'sequence': self.screening_stage.sequence + 1,
        })
        applicant.write({'stage_id': self.screening_stage.id})

        self.assertEqual(assessment.result, 'pending')
        with self.assertRaises(UserError):
            applicant.write({'stage_id': next_stage.id})
        self.assertEqual(applicant.stage_id, self.screening_stage)

        # The decision field is protected: use the form's "Marcar apto" action.
        with self.assertRaises(UserError):
            assessment.write({'result': 'approved'})
        assessment.action_mark_approved()
        self.assertEqual(assessment.result, 'approved')
        self.assertEqual(applicant.stage_id, next_stage)

        applicant.write({'stage_id': next_stage.id})
        self.assertEqual(applicant.stage_id, next_stage)

    def test_technical_gate_is_checked_when_leaving_technical_stage(self):
        """Verifica o comportamento do processo de RH descrito pelo cenário automatizado."""
        prior_stage = self.env['hr.recruitment.stage'].create({
            'name': 'Preparação técnica - Teste', 'sequence': self.screening_stage.sequence + 1,
        })
        technical_stage = self.env['hr.recruitment.stage'].create({
            'name': 'Entrevista técnica - Gate de saída', 'sequence': prior_stage.sequence + 1,
            'voigt_gate': 'technical',
        })
        next_stage = self.env['hr.recruitment.stage'].create({
            'name': 'Após entrevista técnica - Teste', 'sequence': technical_stage.sequence + 1,
        })
        applicant = self.env['hr.applicant'].create({
            'partner_name': 'Candidato da entrevista técnica', 'job_id': self.job.id,
            'stage_id': prior_stage.id,
        })

        # A pessoa pode entrar na fase técnica antes de concluí-la.
        applicant.write({'stage_id': technical_stage.id})
        with self.assertRaises(UserError):
            applicant.write({'stage_id': next_stage.id})
        self.assertEqual(applicant.stage_id, technical_stage)

        assessment = self.env['voigt.applicant.assessment'].create({
            'applicant_id': applicant.id, 'assessment_type': 'technical', 'assessor_id': self.env.user.id,
        })
        assessment.action_mark_approved()
        self.assertEqual(applicant.stage_id, next_stage)
        applicant.write({'stage_id': next_stage.id})
        self.assertEqual(applicant.stage_id, next_stage)

    def test_occupational_fit_advances_from_medical_stage(self):
        """Verifica o comportamento do processo de RH descrito pelo cenário automatizado."""
        medical_stage = self.env['hr.recruitment.stage'].create({
            'name': 'Exame ocupacional - avanço automático', 'sequence': 300, 'voigt_gate': 'medical',
        })
        admission_stage = self.env['hr.recruitment.stage'].create({
            'name': 'Admissão/documentos - avanço automático', 'sequence': 301, 'voigt_gate': 'admission',
        })
        applicant = self.env['hr.applicant'].create({
            'partner_name': 'Candidata - aptidão automática', 'job_id': self.job.id,
            'stage_id': medical_stage.id,
        })
        applicant.action_request_occupational_fitness()
        occupational_assessment = applicant.voigt_occupational_assessment_ids

        occupational_assessment.action_mark_fit()

        self.assertEqual(occupational_assessment.status, 'fit')
        self.assertEqual(applicant.stage_id, admission_stage)

    def test_unfit_occupational_result_does_not_advance_candidate(self):
        """Verifica o comportamento do processo de RH descrito pelo cenário automatizado."""
        medical_stage = self.env['hr.recruitment.stage'].create({
            'name': 'Exame ocupacional inapto - teste', 'sequence': 310, 'voigt_gate': 'medical',
        })
        next_stage = self.env['hr.recruitment.stage'].create({
            'name': 'Após exame inapto - teste', 'sequence': 311,
        })
        applicant = self.env['hr.applicant'].create({
            'partner_name': 'Candidata inapta - sem avanço', 'job_id': self.job.id,
            'stage_id': medical_stage.id,
        })
        applicant.action_request_occupational_fitness()
        occupational_assessment = applicant.voigt_occupational_assessment_ids

        occupational_assessment.action_mark_unfit()

        self.assertEqual(occupational_assessment.status, 'unfit')
        self.assertEqual(applicant.stage_id, medical_stage)
        with self.assertRaises(UserError):
            applicant.write({'stage_id': next_stage.id})

    def test_requesting_all_required_documents_advances_to_conference(self):
        """Verifica o comportamento do processo de RH descrito pelo cenário automatizado."""
        admission_stage = self.env['hr.recruitment.stage'].create({
            'name': 'Admissão/documentos - solicitação automática', 'sequence': 320,
            'voigt_gate': 'admission',
        })
        conference_stage = self.env['hr.recruitment.stage'].create({
            'name': 'Conferência admissional - solicitação automática', 'sequence': 321,
            'voigt_gate': 'offer',
        })
        offer_stage = self.env['hr.recruitment.stage'].create({
            'name': 'Proposta - após conferência automática', 'sequence': 322,
            'voigt_gate': 'offer_decision',
        })
        before_admission = self.env['hr.recruitment.stage'].create({
            'name': 'Antes da admissão/documentos - solicitação automática', 'sequence': 319,
        })
        applicant = self.env['hr.applicant'].create({
            'partner_name': 'Candidata - checklist automático', 'job_id': self.job.id,
            'stage_id': before_admission.id,
        })
        applicant.write({'stage_id': admission_stage.id})
        required_documents = applicant.voigt_document_ids.filtered('required')
        optional_document = applicant.voigt_document_ids.filtered(lambda item: not item.required)[:1]
        if not optional_document:
            optional_document = self.env['voigt.applicant.document'].create({
                'applicant_id': applicant.id, 'name': 'Documento opcional de teste', 'required': False,
            })

        required_documents[0].write({'state': 'requested'})
        self.assertEqual(applicant.stage_id, admission_stage)
        required_documents[1:].write({'state': 'requested'})

        self.assertEqual(applicant.stage_id, conference_stage)
        self.assertEqual(optional_document.state, 'not_requested')
        self.assertFalse(applicant.voigt_checklist_complete)
        with self.assertRaises(UserError):
            applicant.write({'stage_id': offer_stage.id})
        self.assertEqual(applicant.stage_id, conference_stage)

    def test_verifying_last_required_document_advances_from_conference(self):
        """Verifica o comportamento do processo de RH descrito pelo cenário automatizado."""
        medical_stage = self.env['hr.recruitment.stage'].create({
            'name': 'Exame ocupacional - conferência automática', 'sequence': 330, 'voigt_gate': 'medical',
        })
        admission_stage = self.env['hr.recruitment.stage'].create({
            'name': 'Admissão - conferência automática', 'sequence': 331, 'voigt_gate': 'admission',
        })
        conference_stage = self.env['hr.recruitment.stage'].create({
            'name': 'Conferência RQ 052 - avanço automático', 'sequence': 332, 'voigt_gate': 'offer',
        })
        offer_stage = self.env['hr.recruitment.stage'].create({
            'name': 'Proposta - após conferência automática', 'sequence': 333, 'voigt_gate': 'offer_decision',
        })
        administrator = self.env.ref('base.user_admin')
        request = self.env['voigt.recruitment.request'].with_user(administrator).create({
            'company_id': self.company.id, 'department_id': self.department.id,
            'requested_job_id': self.job.id, 'quantity': 1, 'employment_type': 'permanent',
            'reason': 'headcount', 'justification': 'Vaga fictícia para teste de avanço após conferência.',
            'work_schedule': 'Turno de teste', 'salary_reference': 'Referência fictícia',
        })
        request.with_user(administrator).action_submit()
        request.with_user(administrator).action_approve_department()
        request.with_user(administrator).action_approve_director()
        applicant = self.env['hr.applicant'].create({
            'partner_name': 'Candidata - conferência automática', 'job_id': self.job.id,
            'stage_id': medical_stage.id,
        })
        applicant.action_request_occupational_fitness()
        applicant.voigt_occupational_assessment_ids.action_mark_fit()
        self.assertEqual(applicant.stage_id, admission_stage)

        required_documents = applicant.voigt_document_ids.filtered('required')
        required_documents.write({'state': 'requested'})
        self.assertEqual(applicant.stage_id, conference_stage)
        required_documents.action_mark_received()
        required_documents[:-1].action_verify()
        self.assertEqual(applicant.stage_id, conference_stage)
        self.assertFalse(applicant.voigt_checklist_complete)

        required_documents[-1:].action_verify()

        self.assertTrue(applicant.voigt_checklist_complete)
        self.assertEqual(applicant.stage_id, offer_stage)

    def test_approved_assessment_auto_advances_and_respects_director_gate(self):
        """Verifica o comportamento do processo de RH descrito pelo cenário automatizado."""
        director_stage = self.env['hr.recruitment.stage'].create({
            'name': 'Entrevista diretoria - avanço automático',
            'sequence': self.screening_stage.sequence + 1, 'voigt_gate': 'director',
        })
        next_stage = self.env['hr.recruitment.stage'].create({
            'name': 'Após diretoria - avanço automático', 'sequence': director_stage.sequence + 1,
        })
        applicant = self.env['hr.applicant'].create({
            'partner_name': 'Candidata - avanço automático com gate', 'job_id': self.job.id,
            'stage_id': director_stage.id,
        })
        first = self.env['voigt.applicant.assessment'].create({
            'applicant_id': applicant.id, 'assessment_type': 'director', 'assessor_id': self.env.user.id,
        })

        result = first.action_mark_approved()

        self.assertEqual(first.result, 'approved')
        self.assertEqual(applicant.stage_id, director_stage)
        self.assertIsNone(result, 'The first regular approval is stored while waiting for a distinct reviewer.')

        second_user = self.env['res.users'].sudo().create({
            'name': 'Segundo avaliador Voigt', 'login': 'voigt-second-director-assessor',
            'group_ids': [(6, 0, [
                self.env.ref('base.group_user').id,
                self.env.ref('voigt_hr_recruitment.group_voigt_recruitment_manager').id,
            ])],
            'company_id': self.company.id, 'company_ids': [(6, 0, [self.company.id])],
        })
        second = self.env['voigt.applicant.assessment'].create({
            'applicant_id': applicant.id, 'assessment_type': 'director', 'assessor_id': second_user.id,
        })
        second.with_user(second_user).action_mark_approved()

        self.assertEqual(second.result, 'approved')
        self.assertEqual(applicant.stage_id, next_stage)

    def test_system_administrator_can_advance_after_one_director_approval(self):
        """Verifica o comportamento do processo de RH descrito pelo cenário automatizado."""
        administrator = self.env.ref('base.user_admin')
        director_stage = self.env['hr.recruitment.stage'].create({
            'name': 'Entrevista diretoria - administrador',
            'sequence': self.screening_stage.sequence + 1, 'voigt_gate': 'director',
        })
        next_stage = self.env['hr.recruitment.stage'].create({
            'name': 'Após diretoria - administrador', 'sequence': director_stage.sequence + 1,
        })
        applicant = self.env['hr.applicant'].with_user(administrator).create({
            'partner_name': 'Candidata - aprovação administrativa', 'job_id': self.job.id,
            'stage_id': director_stage.id,
        })
        assessment = self.env['voigt.applicant.assessment'].with_user(administrator).create({
            'applicant_id': applicant.id, 'assessment_type': 'director', 'assessor_id': administrator.id,
        })

        assessment.with_user(administrator).action_mark_approved()

        self.assertEqual(assessment.result, 'approved')
        self.assertEqual(applicant.stage_id, next_stage)

    def test_failed_auto_advance_resets_approval_to_pending(self):
        """Verifica o comportamento do processo de RH descrito pelo cenário automatizado."""
        technical_stage = self.env['hr.recruitment.stage'].create({
            'name': 'Entrevista técnica - falha de avanço',
            'sequence': self.screening_stage.sequence + 1, 'voigt_gate': 'technical',
        })
        self.env['hr.recruitment.stage'].create({
            'name': 'Após técnica - falha de avanço', 'sequence': technical_stage.sequence + 1,
        })
        applicant = self.env['hr.applicant'].create({
            'partner_name': 'Candidata - retorno a pendente', 'job_id': self.job.id,
            'stage_id': technical_stage.id,
        })
        assessment = self.env['voigt.applicant.assessment'].create({
            'applicant_id': applicant.id, 'assessment_type': 'technical', 'assessor_id': self.env.user.id,
        })

        with patch.object(
            type(applicant), '_check_voigt_stage_gate', side_effect=UserError('Bloqueio de teste'),
        ):
            result = assessment.action_mark_approved()

        self.assertEqual(assessment.result, 'pending')
        self.assertEqual(applicant.stage_id, technical_stage)
        self.assertEqual(result['tag'], 'display_notification')
        self.assertEqual(result['params']['next']['tag'], 'soft_reload')
        self.assertIn('Bloqueio de teste', result['params']['message'])
        self.assertIn('Pendente', result['params']['message'])

    def test_approved_rh_and_technical_assessments_advance_sequentially(self):
        """Verifica o comportamento do processo de RH descrito pelo cenário automatizado."""
        technical_stage = self.env['hr.recruitment.stage'].create({
            'name': 'Entrevista técnica - avanço automático',
            'sequence': self.screening_stage.sequence + 1, 'voigt_gate': 'technical',
        })
        after_technical_stage = self.env['hr.recruitment.stage'].create({
            'name': 'Após entrevista técnica - avanço automático',
            'sequence': technical_stage.sequence + 1,
        })
        applicant = self.env['hr.applicant'].create({
            'partner_name': 'Candidata - avanço RH e técnico', 'job_id': self.job.id,
            'stage_id': self.screening_stage.id,
        })
        hr_assessment = self.env['voigt.applicant.assessment'].create({
            'applicant_id': applicant.id, 'assessment_type': 'hr', 'assessor_id': self.env.user.id,
        })

        hr_assessment.action_mark_approved()

        self.assertEqual(hr_assessment.result, 'approved')
        self.assertEqual(applicant.stage_id, technical_stage)
        technical_assessment = self.env['voigt.applicant.assessment'].create({
            'applicant_id': applicant.id, 'assessment_type': 'technical', 'assessor_id': self.env.user.id,
        })
        technical_assessment.action_mark_approved()

        self.assertEqual(technical_assessment.result, 'approved')
        self.assertEqual(applicant.stage_id, after_technical_stage)

    def test_forward_move_checks_gates_on_intermediate_stages(self):
        """Verifica o comportamento do processo de RH descrito pelo cenário automatizado."""
        before_rh = self.env['hr.recruitment.stage'].create({
            'name': 'Antes da triagem - Teste', 'sequence': 40,
        })
        after_rh = self.env['hr.recruitment.stage'].create({
            'name': 'Após triagem - Teste', 'sequence': 60,
        })
        applicant = self.env['hr.applicant'].create({
            'partner_name': 'Candidato que pula etapa', 'job_id': self.job.id,
        })
        applicant.write({'stage_id': before_rh.id})
        with self.assertRaises(UserError):
            applicant.write({'stage_id': after_rh.id})
        self.assertEqual(applicant.stage_id, before_rh)
        assessment = self.env['voigt.applicant.assessment'].create({
            'applicant_id': applicant.id, 'assessment_type': 'hr', 'assessor_id': self.env.user.id,
        })
        assessment.action_mark_approved()
        applicant.write({'stage_id': after_rh.id})
        self.assertEqual(applicant.stage_id, after_rh)

    def test_backward_stage_move_does_not_run_forward_gates(self):
        """Verifica o comportamento do processo de RH descrito pelo cenário automatizado."""
        earlier_stage = self.env['hr.recruitment.stage'].create({
            'name': 'Retorno para etapa anterior - Teste', 'sequence': 40,
        })
        applicant = self.env['hr.applicant'].create({
            'partner_name': 'Candidato em retorno', 'job_id': self.job.id,
            'stage_id': self.screening_stage.id,
        })
        applicant.write({'stage_id': earlier_stage.id})
        self.assertEqual(applicant.stage_id, earlier_stage)

    def test_assessment_form_exposes_the_explicit_approval_action(self):
        """Verifica o comportamento do processo de RH descrito pelo cenário automatizado."""
        view = self.env.ref('voigt_hr_recruitment.voigt_applicant_assessment_view_form').sudo()
        root = etree.fromstring(view.arch_db.encode())
        button = root.xpath("//button[@name='action_mark_approved']")
        self.assertEqual(len(button), 1)
        self.assertEqual(button[0].get('string'), 'Marcar apto')
        self.assertTrue(root.xpath("//field[@name='assessment_datetime']"))
        calendar_button = root.xpath("//button[@name='action_open_calendar_event']")
        self.assertEqual(len(calendar_button), 1)
        self.assertEqual(calendar_button[0].get('string'), 'Open in Calendar')
        field_label = self.env['voigt.applicant.assessment'].with_context(lang='pt_BR').fields_get(
            ['assessment_datetime'],
        )['assessment_datetime']['string']
        self.assertEqual(field_label, 'Data e hora da avaliação')
        scoring_group = root.xpath("//group[@name='qae_scoring']")
        self.assertEqual(len(scoring_group), 1)
        self.assertEqual(
            scoring_group[0].get('invisible'),
            "assessment_type not in ('qae_01', 'qae_02')",
        )

    def test_assessment_row_uses_native_open_form_view(self):
        """Verifica o comportamento do processo de RH descrito pelo cenário automatizado."""
        view = self.env['hr.applicant'].get_view(
            view_id=self.env.ref('hr_recruitment.hr_applicant_view_form').id,
            view_type='form',
        )
        root = etree.fromstring(view['arch'].encode())
        list_view = root.xpath(
            "//page[@name='voigt_recruitment']//field[@name='voigt_assessment_ids']/list"
        )[0]
        self.assertEqual(list_view.get('open_form_view'), '1')
        self.assertIn('o_voigt_assessment_list', list_view.get('class').split())
        self.assertFalse(list_view.xpath('./button[@name="action_open_form"]'))

    def test_assessment_header_uses_type_and_candidate_name(self):
        """Verifica o comportamento do processo de RH descrito pelo cenário automatizado."""
        applicant = self.env['hr.applicant'].create({
            'partner_name': 'Candidata para nome amigável', 'job_id': self.job.id,
        })
        assessment = self.env['voigt.applicant.assessment'].create({
            'applicant_id': applicant.id,
            'assessment_type': 'hr',
            'assessor_id': self.env.user.id,
        })
        self.assertEqual(
            assessment.display_name,
            'Entrevista RH - Candidata para nome amigável',
        )

        assessment.write({'assessment_type': 'technical'})
        self.assertEqual(
            assessment.display_name,
            'Entrevista técnica - Candidata para nome amigável',
        )
        applicant.write({'partner_name': 'Candidata renomeada'})
        self.assertEqual(
            assessment.display_name,
            'Entrevista técnica - Candidata renomeada',
        )

    def test_assessment_datetime_creates_and_synchronizes_calendar_meeting(self):
        """Verifica o comportamento do processo de RH descrito pelo cenário automatizado."""
        start = '2026-12-15 14:30:00'
        assessment = self.env['voigt.applicant.assessment'].create({
            'applicant_id': self.env['hr.applicant'].create({
                'partner_name': 'Candidata com entrevista agendada', 'job_id': self.job.id,
            }).id,
            'assessment_type': 'hr',
            'assessor_id': self.env.user.id,
            'assessment_datetime': start,
        })

        event = assessment.calendar_event_id
        self.assertTrue(event)
        self.assertEqual(event.start, assessment.assessment_datetime)
        self.assertEqual(fields.Datetime.to_string(event.stop), '2026-12-15 15:30:00')
        self.assertEqual(event.applicant_id, assessment.applicant_id)
        self.assertEqual(event.voigt_assessment_id, assessment)
        self.assertEqual(event.user_id, assessment.assessor_id)
        self.assertIn(self.env.user.partner_id, event.partner_ids)
        self.assertEqual(event.privacy, 'confidential')
        self.assertIn(self.env.ref('calendar.alarm_notif_1'), event.alarm_ids)
        self.assertEqual(assessment.action_open_calendar_event()['res_id'], event.id)

        rescheduled_start = '2026-12-16 15:45:00'
        assessment.write({'assessment_datetime': rescheduled_start})
        self.assertEqual(event.start, assessment.assessment_datetime)

        calendar_rescheduled_start = '2026-12-17 16:15:00'
        event.write({'start': calendar_rescheduled_start})
        self.assertEqual(assessment.assessment_datetime, event.start)

        event.unlink()
        self.assertFalse(assessment.assessment_datetime)
        self.assertFalse(assessment.calendar_event_id)

    def test_qae_cutoff_calculates_result(self):
        """Verifica o comportamento do processo de RH descrito pelo cenário automatizado."""
        applicant = self.env['hr.applicant'].create({
            'partner_name': 'Candidata QAE', 'job_id': self.job.id,
        })
        assessment = self.env['voigt.applicant.assessment'].create({
            'applicant_id': applicant.id, 'assessment_type': 'qae_01',
            'assessor_id': self.env.user.id, 'revision': 'RQ 079 Rev. B',
            'score': 59, 'maximum_score': 100, 'cutoff_score': 60,
        })
        assessment.action_evaluate()
        self.assertEqual(assessment.result, 'rejected')
        with self.assertRaises(UserError):
            assessment.write({'result': 'approved'})
        assessment.score = 60
        assessment.action_evaluate()
        self.assertEqual(assessment.result, 'approved')
        assessment.score = 59
        self.assertEqual(assessment.result, 'pending')

    def test_conditional_approval_requires_reason(self):
        """Verifica o comportamento do processo de RH descrito pelo cenário automatizado."""
        applicant = self.env['hr.applicant'].create({'partner_name': 'Candidato QAE', 'job_id': self.job.id})
        assessor = self.env['res.users'].sudo().create({
            'name': 'Avaliador teste', 'login': 'voigt-assessor-test',
            'group_ids': [(6, 0, [self.env.ref('hr_recruitment.group_hr_recruitment_user').id])],
        })
        assessment = self.env['voigt.applicant.assessment'].create({
            'applicant_id': applicant.id, 'assessment_type': 'qae_01', 'assessor_id': assessor.id,
            'score': 55, 'maximum_score': 100, 'cutoff_score': 60,
        })
        action = assessment.action_approve_conditionally()
        self.assertEqual(action['context']['default_assessment_id'], assessment.id)
        empty_wizard = self.env['voigt.assessment.conditional.approval.wizard'].new({
            'assessment_id': assessment.id,
        })
        with self.assertRaises(UserError):
            empty_wizard.action_confirm()
        wizard = self.env['voigt.assessment.conditional.approval.wizard'].create({
            'assessment_id': assessment.id,
            'reason': 'Exceção aprovada pela área responsável.',
        })
        wizard.action_confirm()
        self.assertEqual(assessment.result, 'conditional')
        self.assertEqual(assessment.conditional_approver_id, self.env.user)

    def test_conditional_approval_wizard_explains_and_requires_reason(self):
        """Verifica o comportamento do processo de RH descrito pelo cenário automatizado."""
        view = self.env.ref(
            'voigt_hr_recruitment.voigt_assessment_conditional_approval_wizard_form',
        ).sudo()
        root = etree.fromstring(view.arch_db.encode())
        reason_field = root.xpath("//field[@name='reason']")
        self.assertEqual(len(reason_field), 1)
        reason_metadata = self.env['voigt.assessment.conditional.approval.wizard'].fields_get(
            ['reason'],
        )['reason']
        self.assertTrue(reason_metadata['required'])
        self.assertEqual(reason_field[0].get('placeholder'), 'Explain the exception and any required follow-up.')
        self.assertEqual(len(root.xpath("//button[@name='action_confirm']")), 1)

    def test_admission_and_offer_gates_check_their_own_requirements(self):
        """Verifica o comportamento do processo de RH descrito pelo cenário automatizado."""
        before_admission = self.env['hr.recruitment.stage'].create({
            'name': 'Entrevista técnica - Antes da admissão', 'sequence': 59,
        })
        admission_stage = self.env['hr.recruitment.stage'].create({
            'name': 'Admissão - Teste', 'sequence': 60, 'voigt_gate': 'admission',
        })
        conference_stage = self.env['hr.recruitment.stage'].create({
            'name': 'Conferência RQ 052 - Teste', 'sequence': 61, 'voigt_gate': 'offer',
        })
        offer_stage = self.env['hr.recruitment.stage'].create({
            'name': 'Proposta - Teste', 'sequence': 62, 'voigt_gate': 'offer_decision',
        })
        administrator = self.env.ref('base.user_admin')
        request = self.env['voigt.recruitment.request'].with_user(administrator).create({
            'company_id': self.company.id, 'department_id': self.department.id,
            'requested_job_id': self.job.id, 'quantity': 1, 'employment_type': 'permanent',
            'reason': 'headcount', 'justification': 'Vaga fictícia para teste de gate.',
            'work_schedule': 'Turno de teste', 'salary_reference': 'Referência fictícia',
        })
        request.with_user(administrator).action_submit()
        request.with_user(administrator).action_approve_department()
        request.with_user(administrator).action_approve_director()
        applicant = self.env['hr.applicant'].create({
            'partner_name': 'Candidato aptidão', 'job_id': self.job.id,
            'stage_id': before_admission.id,
        })
        applicant.write({'stage_id': admission_stage.id})
        self.assertEqual(applicant.stage_id, admission_stage)
        with self.assertRaises(UserError):
            applicant.write({'stage_id': conference_stage.id})
        required_documents = applicant.voigt_document_ids.filtered(lambda document: document.required)
        required_documents.write({'state': 'requested'})
        self.assertEqual(applicant.stage_id, conference_stage)
        required_documents.action_mark_received()
        self.assertTrue(all(document.state == 'received' for document in required_documents))
        self.assertFalse(applicant.voigt_checklist_complete)
        with self.assertRaises(UserError):
            applicant.write({'stage_id': offer_stage.id})
        with self.assertRaises(UserError):
            required_documents[0].write({'state': 'verified'})
        required_documents.action_verify()
        self.assertTrue(applicant.voigt_checklist_complete)
        applicant.action_request_occupational_fitness()
        assessment = applicant.voigt_occupational_assessment_ids[-1]
        health_user = self.env['res.users'].sudo().create({
            'name': 'Saúde Ocupacional', 'login': 'voigt-occupational-health',
            'group_ids': [(6, 0, [
                self.env.ref('base.group_user').id,
                self.env.ref('voigt_hr_recruitment.group_voigt_occupational_health').id,
            ])],
            'company_id': self.company.id, 'company_ids': [(6, 0, [self.company.id])],
        })
        self.env.invalidate_all()
        with self.assertRaises(AccessError):
            self.env['hr.applicant'].with_user(health_user).search_count([])
        health_assessment = assessment.with_user(health_user)
        self.assertEqual(health_assessment.candidate_name, applicant.partner_name)
        health_assessment.action_mark_fit()
        self.env.invalidate_all()
        self.assertEqual(assessment.status, 'fit')
        self.assertEqual(assessment.result_by_id, health_user)
        self.assertEqual(applicant.voigt_occupational_fitness, 'fit')
        applicant.write({'stage_id': offer_stage.id})
        self.assertEqual(applicant.stage_id, offer_stage)

    def test_checklist_receipt_action_only_accepts_requested_items(self):
        """Verifica o comportamento do processo de RH descrito pelo cenário automatizado."""
        applicant = self.env['hr.applicant'].create({
            'partner_name': 'Candidato - recebimento de documento', 'job_id': self.job.id,
        })
        document = applicant.voigt_document_ids.filtered(lambda item: item.required)[:1]
        self.assertTrue(document)
        with self.assertRaises(UserError):
            document.action_mark_received()

        document.write({'state': 'requested'})
        document.action_mark_received()
        self.assertEqual(document.state, 'received')
        self.assertFalse(applicant.voigt_checklist_complete)
        with self.assertRaises(UserError):
            document.action_mark_received()

    def test_onboarding_practical_release_requires_all_training(self):
        """Verifica o comportamento do processo de RH descrito pelo cenário automatizado."""
        applicant = self.env['hr.applicant'].create({'partner_name': 'Candidato integração', 'job_id': self.job.id})
        self.env['hr.employee'].sudo().create({
            'name': applicant.partner_name, 'applicant_ids': [(4, applicant.id)],
        })
        onboarding = self.env['voigt.onboarding'].create({
            'applicant_id': applicant.id, 'admission_date': '2026-11-24',
        })
        with self.assertRaises(UserError):
            onboarding.action_approve_practical()
        with self.assertRaises(UserError):
            onboarding.action_confirm_effective()

    def test_mechanic_assessment_uses_position_specific_criteria(self):
        """Verifica o comportamento do processo de RH descrito pelo cenário automatizado."""
        job = self.env['hr.job'].create({
            'name': 'Mecânico de Manutenção - Teste', 'company_id': self.company.id,
            'department_id': self.department.id, 'voigt_profile': 'mechanic',
        })
        applicant = self.env['hr.applicant'].create({'partner_name': 'Candidato mecânico', 'job_id': job.id})
        assessment = self.env['voigt.applicant.assessment'].create({
            'applicant_id': applicant.id, 'assessment_type': 'technical', 'assessor_id': self.env.user.id,
        })
        self.assertGreaterEqual(len(assessment.criterion_ids), 8)
        self.assertIn('Soldagem', assessment.criterion_ids[0].name)

    def test_production_practical_release_requires_position_training(self):
        """Verifica o comportamento do processo de RH descrito pelo cenário automatizado."""
        applicant = self.env['hr.applicant'].create({'partner_name': 'Candidata produção', 'job_id': self.job.id})
        self.env['hr.employee'].sudo().create({
            'name': applicant.partner_name, 'applicant_ids': [(4, applicant.id)],
        })
        onboarding = self.env['voigt.onboarding'].create({
            'applicant_id': applicant.id, 'admission_date': '2026-11-24',
            'hr_training_done': True, 'quality_training_done': True, 'safety_training_done': True,
            'operational_training_done': True, 'technical_documents_done': True,
            'operational_trainer_id': self.env['hr.employee'].sudo().create({'name': 'Líder teste'}).id,
            'production_area': 'rebarbacao',
        })
        with self.assertRaises(UserError):
            onboarding.action_approve_practical()
        onboarding.write({'production_task_trained': True, 'ppe_issue_verified': True})
        onboarding.action_approve_practical()
        self.assertTrue(onboarding.practical_done)
        self.assertEqual(onboarding.evaluation_date.isoformat(), '2026-12-09')
        self.assertEqual(len(onboarding.skill_ids), 19)
        with self.assertRaises(UserError):
            onboarding.action_confirm_effective()
        onboarding.skill_ids.write({'rating': '3'})
        onboarding.action_confirm_effective()
        self.assertEqual(onboarding.final_evaluation, 'confirmed')
        self.assertEqual(onboarding.final_evaluation_by_id, self.env.user)

    def test_rq006_requires_employee_and_failed_probation_starts_rq078(self):
        """Verifica o comportamento do processo de RH descrito pelo cenário automatizado."""
        applicant = self.env['hr.applicant'].create({
            'partner_name': 'Candidato sem empregado', 'job_id': self.job.id,
        })
        with self.assertRaises(ValidationError):
            self.env['voigt.onboarding'].create({
                'applicant_id': applicant.id, 'admission_date': '2026-12-01',
            })
        employee = self.env['hr.employee'].sudo().create({
            'name': applicant.partner_name, 'applicant_ids': [(4, applicant.id)],
        })
        onboarding = self.env['voigt.onboarding'].create({
            'applicant_id': applicant.id, 'admission_date': '2026-12-01',
        })
        self.assertEqual(onboarding.employee_id, employee)
        action = onboarding.action_end_probation()
        self.assertEqual(action['res_model'], 'voigt.employee.departure.request')
        self.assertEqual(action['context']['default_onboarding_id'], onboarding.id)
        self.assertEqual(onboarding.final_evaluation, 'pending')
        request = self.env['voigt.employee.departure.request'].create({
            'applicant_id': applicant.id, 'employee_id': employee.id, 'onboarding_id': onboarding.id,
            'departure_type': 'experience', 'justification': 'Não aprovado na avaliação do período.',
            'notice_type': 'not_applicable', 'dismissal_date': '2026-12-15',
        })
        request.action_submit()
        self.assertEqual(request.state, 'to_director')
        with self.assertRaises(UserError):
            request.action_open_odoo_departure()

    def test_rq078_is_unique_per_onboarding_and_reuses_existing_request(self):
        """Verifica o comportamento do processo de RH descrito pelo cenário automatizado."""
        applicant = self.env['hr.applicant'].create({
            'partner_name': 'Candidata - solicitação RQ 078 única', 'job_id': self.job.id,
        })
        employee = self.env['hr.employee'].sudo().create({
            'name': applicant.partner_name, 'applicant_ids': [(4, applicant.id)],
        })
        onboarding = self.env['voigt.onboarding'].create({
            'applicant_id': applicant.id, 'admission_date': '2026-12-01',
        })
        request = self.env['voigt.employee.departure.request'].create({
            'applicant_id': applicant.id,
            'employee_id': employee.id,
            'onboarding_id': onboarding.id,
            'departure_type': 'experience',
            'justification': 'Registro fictício para validar a solicitação única.',
            'dismissal_date': '2026-12-15',
        })

        self.assertEqual(onboarding.departure_request_ids, request)
        action = onboarding.action_end_probation()
        self.assertEqual(action['res_id'], request.id)
        self.assertEqual(action['target'], 'current')
        with self.assertRaises(ValidationError):
            self.env['voigt.employee.departure.request'].create({
                'applicant_id': applicant.id,
                'employee_id': employee.id,
                'onboarding_id': onboarding.id,
                'departure_type': 'experience',
                'justification': 'Uma segunda solicitação não deve ser criada.',
                'dismissal_date': '2026-12-16',
            })
        self.assertEqual(onboarding.departure_request_ids, request)

    def test_rq006_followup_dates_create_calendar_events_and_sync_both_ways(self):
        """Verifica o comportamento do processo de RH descrito pelo cenário automatizado."""
        applicant = self.env['hr.applicant'].create({
            'partner_name': 'Candidata com agenda RQ 006', 'job_id': self.job.id,
        })
        self.env['hr.employee'].sudo().create({
            'name': applicant.partner_name, 'applicant_ids': [(4, applicant.id)],
        })
        onboarding = self.env['voigt.onboarding'].create({
            'applicant_id': applicant.id, 'admission_date': '2026-12-08',
        })

        evaluation_event = onboarding.evaluation_event_id
        followup_event = onboarding.probation_followup_event_id
        self.assertTrue(evaluation_event and followup_event)
        self.assertEqual(onboarding.evaluation_date.isoformat(), '2026-12-23')
        self.assertEqual(onboarding.probation_followup_date.isoformat(), '2027-01-07')
        self.assertEqual(evaluation_event.start_date, onboarding.evaluation_date)
        self.assertEqual(evaluation_event.stop_date, onboarding.evaluation_date)
        self.assertTrue(evaluation_event.allday)
        self.assertEqual(evaluation_event.user_id, onboarding.followup_user_id)
        self.assertIn(onboarding.followup_user_id.partner_id, evaluation_event.partner_ids)
        self.assertIn(self.env.ref('calendar.alarm_notif_5'), evaluation_event.alarm_ids)
        self.assertEqual(evaluation_event.voigt_onboarding_id, onboarding)
        self.assertEqual(evaluation_event.voigt_onboarding_event_type, 'evaluation')
        self.assertEqual(followup_event.start_date, onboarding.probation_followup_date)
        onboarding._sync_calendar_events()
        self.assertEqual(len(onboarding.calendar_event_ids), 2, 'Repeated synchronization must not duplicate reminders.')
        self.assertEqual(
            onboarding.action_open_evaluation_event()['res_id'], evaluation_event.id,
        )
        self.assertEqual(
            onboarding.action_open_probation_followup_event()['res_id'], followup_event.id,
        )

        onboarding.write({'evaluation_date': '2026-12-24'})
        self.assertEqual(evaluation_event.start_date.isoformat(), '2026-12-24')
        evaluation_event.write({'start_date': '2026-12-26', 'stop_date': '2026-12-26'})
        self.assertEqual(onboarding.evaluation_date.isoformat(), '2026-12-26')

        other_user = self.env['res.users'].sudo().create({
            'name': 'Responsável RQ 006', 'login': 'rq006-followup-responsible',
            'email': 'rq006-followup@example.invalid',
        })
        onboarding.write({'followup_user_id': other_user.id})
        self.assertEqual(evaluation_event.user_id, other_user)
        self.assertEqual(followup_event.user_id, other_user)
        self.assertIn(other_user.partner_id, evaluation_event.partner_ids)

        evaluation_event.write({'user_id': self.env.user.id})
        self.assertEqual(onboarding.followup_user_id, self.env.user)
        self.assertEqual(followup_event.user_id, self.env.user)

        onboarding.write({'probation_followup_date': False})
        self.assertFalse(followup_event.exists())
        evaluation_event.unlink()
        self.assertFalse(onboarding.evaluation_date)

    def test_rq006_followup_fields_expose_calendar_actions(self):
        """Verifica o comportamento do processo de RH descrito pelo cenário automatizado."""
        view = self.env.ref('voigt_hr_recruitment.voigt_onboarding_view_form').sudo()
        root = etree.fromstring(view.arch.encode())
        group = root.xpath("//group[@string='Acompanhamento']")[0]
        self.assertEqual(
            group.xpath('./div/button/@name'),
            ['action_open_evaluation_event', 'action_open_probation_followup_event'],
        )
        self.assertIn('followup_user_id', group.xpath('./field/@name'))

    def test_rq006_onboarding_form_title_uses_candidate_friendly_label(self):
        """Verifica o comportamento do processo de RH descrito pelo cenário automatizado."""
        applicant = self.env['hr.applicant'].create({
            'partner_name': 'Candidata com nome amigável', 'job_id': self.job.id,
        })
        self.env['hr.employee'].sudo().create({
            'name': applicant.partner_name, 'applicant_ids': [(4, applicant.id)],
        })
        onboarding = self.env['voigt.onboarding'].create({
            'applicant_id': applicant.id, 'admission_date': '2026-12-08',
        })

        self.assertEqual(
            onboarding.display_name,
            'Integração RQ 006 - Candidata com nome amigável',
        )
        applicant.write({'partner_name': 'Candidata com nome atualizado'})
        self.assertEqual(
            onboarding.display_name,
            'Integração RQ 006 - Candidata com nome atualizado',
        )

    def test_rq006_upgrade_migration_backfills_reminders_without_duplicates(self):
        """Verifica o comportamento do processo de RH descrito pelo cenário automatizado."""
        recruiter_user = self.env['res.users'].sudo().create({
            'name': 'Recrutador RQ 006 legado', 'login': 'rq006-legacy-recruiter',
            'email': 'rq006-legacy-recruiter@example.invalid',
        })
        recruiter = self.env['hr.employee'].sudo().create({
            'name': recruiter_user.name, 'user_id': recruiter_user.id,
        })
        applicant = self.env['hr.applicant'].create({
            'partner_name': 'Candidata RQ 006 legado', 'job_id': self.job.id,
            'recruiter_id': recruiter.id,
        })
        self.env['hr.employee'].sudo().create({
            'name': applicant.partner_name, 'applicant_ids': [(4, applicant.id)],
        })
        onboarding = self.env['voigt.onboarding'].create({
            'applicant_id': applicant.id, 'admission_date': '2026-12-08',
        })
        onboarding.calendar_event_ids.with_context(
            skip_voigt_onboarding_calendar_sync=True,
        ).unlink()
        onboarding.write({'followup_user_id': self.env.user.id})

        self.env['voigt.onboarding']._migrate_followup_calendar_events()

        self.assertEqual(onboarding.followup_user_id, recruiter_user)
        self.assertEqual(len(onboarding.calendar_event_ids), 2)
        self.assertEqual(
            set(onboarding.calendar_event_ids.mapped('user_id').ids), {recruiter_user.id},
        )
        self.env['voigt.onboarding']._migrate_followup_calendar_events()
        self.assertEqual(len(onboarding.calendar_event_ids), 2)

    def test_refusing_offer_closes_application_and_preserves_talent_in_selected_pool(self):
        """Verifica o comportamento do processo de RH descrito pelo cenário automatizado."""
        proposal_stage = self.env['hr.recruitment.stage'].create({
            'name': 'Proposta Voigt - Recusa teste', 'sequence': 70, 'voigt_gate': 'offer_decision',
        })
        applicant = self.env['hr.applicant'].create({
            'partner_name': 'Candidata que recusou - teste', 'job_id': self.job.id,
            'stage_id': proposal_stage.id,
        })
        pool = self.env['hr.talent.pool'].sudo().create({
            'name': 'Banco de talentos - Recusa de oferta teste', 'company_id': self.company.id,
        })
        reason = self.env['hr.applicant.refuse.reason'].sudo().create({
            'name': 'Candidato recusou a proposta - teste',
        })

        action = applicant.action_voigt_refuse_offer()
        self.assertEqual(action['res_model'], 'voigt.offer.refusal.wizard')
        wizard = self.env['voigt.offer.refusal.wizard'].create({
            'applicant_id': applicant.id, 'refuse_reason_id': reason.id, 'talent_pool_id': pool.id,
        })
        wizard.action_confirm()

        self.assertFalse(applicant.active)
        self.assertEqual(applicant.application_status, 'refused')
        self.assertEqual(applicant.voigt_offer_decision, 'refused')
        self.assertTrue(applicant.voigt_stage_transition_locked)
        self.assertEqual(applicant.refuse_reason_id, reason)
        self.assertFalse(applicant.employee_id)
        self.assertFalse(applicant.voigt_onboarding_ids)
        talent = applicant.pool_applicant_id
        self.assertTrue(talent.is_pool_applicant)
        self.assertFalse(talent.job_id)
        self.assertIn(pool, talent.talent_pool_ids)
        for stage in (self.screening_stage, self.env['hr.recruitment.stage'].create({
            'name': 'Etapa posterior à recusa - teste', 'sequence': 71,
        })):
            with self.assertRaisesRegex(UserError, 'não pode mudar de etapa'):
                applicant.write({'stage_id': stage.id})
        with self.assertRaisesRegex(UserError, 'não pode ser reaberta'):
            applicant.write({'active': True})

    def test_proposal_stage_can_only_be_left_by_acceptance_action(self):
        """Verifica o comportamento do processo de RH descrito pelo cenário automatizado."""
        proposal_stage = self.env['hr.recruitment.stage'].create({
            'name': 'Proposta - trava de transição', 'sequence': 900, 'voigt_gate': 'offer_decision',
        })
        next_stage = self.env['hr.recruitment.stage'].create({
            'name': 'Etapa posterior à proposta - teste', 'sequence': 910,
        })
        applicant = self.env['hr.applicant'].create({
            'partner_name': 'Candidata - trava da proposta', 'job_id': self.job.id,
            'stage_id': proposal_stage.id,
        })
        self.assertTrue(applicant.voigt_stage_transition_locked)
        with self.assertRaisesRegex(UserError, 'use “Aceitar proposta e contratar”'):
            applicant.write({'stage_id': self.screening_stage.id})
        with self.assertRaisesRegex(UserError, 'use “Aceitar proposta e contratar”'):
            applicant.write({'stage_id': next_stage.id})
        self.assertEqual(applicant.stage_id, proposal_stage)
        self.assertEqual(applicant.voigt_offer_decision, 'pending')
        self.assertFalse(applicant.employee_id)

    def test_proposal_stage_statusbar_is_readonly_until_a_decision(self):
        """Verifica o comportamento do processo de RH descrito pelo cenário automatizado."""
        view = self.env['hr.applicant'].get_view(
            view_id=self.env.ref('hr_recruitment.hr_applicant_view_form').id,
            view_type='form',
        )
        root = etree.fromstring(view['arch'].encode())
        stage = root.xpath("//header/field[@name='stage_id']")[0]
        lock = root.xpath("//header/field[@name='voigt_stage_transition_locked']")[0]
        self.assertEqual(stage.get('readonly'), 'voigt_stage_transition_locked')
        self.assertEqual(lock.get('invisible'), '1')

    def test_offer_refusal_wizard_limits_talent_pools_to_active_compatible_companies(self):
        """Verifica o comportamento do processo de RH descrito pelo cenário automatizado."""
        applicant = self.env['hr.applicant'].create({
            'partner_name': 'Candidata - domínio do banco teste', 'job_id': self.job.id,
        })
        reason = self.env['hr.applicant.refuse.reason'].sudo().create({'name': 'Recusa - domínio teste'})
        pool = self.env['hr.talent.pool'].sudo().create({
            'name': 'Banco de talentos - domínio teste', 'company_id': applicant.company_id.id,
        })
        wizard = self.env['voigt.offer.refusal.wizard'].create({
            'applicant_id': applicant.id, 'refuse_reason_id': reason.id, 'talent_pool_id': pool.id,
        })
        self.assertEqual(wizard.company_id, applicant.company_id)
        view = self.env['voigt.offer.refusal.wizard'].get_view(
            view_id=self.env.ref('voigt_hr_recruitment.voigt_offer_refusal_wizard_form').id,
            view_type='form',
        )
        root = etree.fromstring(view['arch'].encode())
        domain = root.xpath("//field[@name='talent_pool_id']")[0].get('domain')
        self.assertIn("('active', '=', True)", domain)
        self.assertIn("('company_id', '=', False)", domain)
        self.assertIn("('company_id', '=', company_id)", domain)
        self.assertEqual(root.xpath("//field[@name='company_id']/@invisible"), ['1'])

    def test_integration_stage_requires_acceptance_and_employee_and_is_hired_stage(self):
        """Verifica o comportamento do processo de RH descrito pelo cenário automatizado."""
        integration_stage = self.env['hr.recruitment.stage'].create({
            'name': 'Integração RQ 006 - gate teste', 'sequence': 80,
            'voigt_gate': 'integration', 'hired_stage': True,
        })
        proposal_stage = self.env['hr.recruitment.stage'].create({
            'name': 'Proposta RQ 006 - gate teste', 'sequence': 70, 'voigt_gate': 'offer_decision',
        })
        applicant = self.env['hr.applicant'].create({
            'partner_name': 'Candidato antes da integração', 'job_id': self.job.id,
            'stage_id': proposal_stage.id,
        })
        with self.assertRaises(UserError):
            applicant.write({'stage_id': integration_stage.id})
        with self.assertRaises(UserError):
            applicant._check_voigt_stage_gate('integration')
        with self.assertRaises(UserError):
            applicant.create_employee_from_applicant()
        self.assertTrue(integration_stage.hired_stage)
        self.assertFalse(applicant.employee_id)
        self.assertFalse(applicant.voigt_onboarding_ids)

    def test_offer_stage_exposes_only_the_audited_decision_actions(self):
        """Verifica o comportamento do processo de RH descrito pelo cenário automatizado."""
        view = self.env['hr.applicant'].get_view(
            view_id=self.env.ref('hr_recruitment.hr_applicant_view_form').id,
            view_type='form',
        )
        root = etree.fromstring(view['arch'].encode())
        page = root.xpath("//page[@name='voigt_recruitment']")[0]
        self.assertFalse(root.xpath("//header/button[@name='action_voigt_accept_offer']"))
        self.assertFalse(root.xpath("//header/button[@name='action_voigt_refuse_offer']"))
        proposal_title = page.xpath('./separator[@string="Decisão da proposta"]')[0]
        proposal_group = page.xpath('./group[./button[@name="action_voigt_accept_offer"]]')[0]
        visibility_field = page.xpath('./field[@name="voigt_offer_actions_visible"]')[0]
        accept = proposal_group.xpath('./button[@name="action_voigt_accept_offer"]')[0]
        refuse = proposal_group.xpath('./button[@name="action_voigt_refuse_offer"]')[0]
        self.assertEqual(visibility_field.get('invisible'), '1')
        self.assertEqual(proposal_title.get('invisible'), 'not voigt_offer_actions_visible')
        self.assertEqual(proposal_group.get('invisible'), 'not voigt_offer_actions_visible')
        checklist = page.xpath('./field[@name="voigt_document_ids"]')[0]
        integration_title = page.xpath('./separator[@string="Integração"]')[0]
        self.assertLess(page.index(checklist), page.index(proposal_title))
        self.assertLess(page.index(proposal_title), page.index(proposal_group))
        self.assertLess(page.index(proposal_group), page.index(integration_title))
        self.assertEqual(accept.get('string'), 'Aceitar proposta e contratar')
        self.assertEqual(refuse.get('string'), 'Recusar proposta e enviar ao banco de talentos')
        source_view = self.env.ref('voigt_hr_recruitment.hr_applicant_view_form_inherit_voigt').sudo()
        source_root = etree.fromstring(source_view.arch_db.encode())
        source_accept = source_root.xpath("//button[@name='action_voigt_accept_offer']")[0]
        source_refuse = source_root.xpath("//button[@name='action_voigt_refuse_offer']")[0]
        self.assertIn('group_voigt_recruitment_manager', source_accept.get('groups'))
        self.assertIn('group_voigt_recruitment_manager', source_refuse.get('groups'))
        create_employee = root.xpath("//header/button[@name='create_employee_from_applicant']")[0]
        self.assertIn("stage_id.voigt_gate == 'offer_decision'", create_employee.get('invisible'))

    def test_offer_action_visibility_tracks_stage_and_candidate_state(self):
        """Verifica o comportamento do processo de RH descrito pelo cenário automatizado."""
        proposal_stage = self.env['hr.recruitment.stage'].create({
            'name': 'Proposta - visibilidade de ações', 'sequence': 900,
            'voigt_gate': 'offer_decision',
        })
        proposal_applicant = self.env['hr.applicant'].create({
            'partner_name': 'Candidata - ações de proposta visíveis', 'job_id': self.job.id,
            'stage_id': proposal_stage.id,
        })
        other_stage_applicant = self.env['hr.applicant'].create({
            'partner_name': 'Candidata - fora da proposta', 'job_id': self.job.id,
            'stage_id': self.screening_stage.id,
        })
        self.assertTrue(proposal_applicant.voigt_offer_actions_visible)
        self.assertFalse(other_stage_applicant.voigt_offer_actions_visible)

        archived_applicant = self.env['hr.applicant'].create({
            'partner_name': 'Candidata - proposta arquivada', 'job_id': self.job.id,
            'stage_id': proposal_stage.id,
        })
        archived_applicant.action_archive()
        self.assertFalse(archived_applicant.voigt_offer_actions_visible)

        employee = self.env['hr.employee'].sudo().create({
            'name': proposal_applicant.partner_name,
            'applicant_ids': [(4, proposal_applicant.id)],
        })
        self.assertEqual(proposal_applicant.employee_id, employee)
        self.assertFalse(proposal_applicant.voigt_offer_actions_visible)

    def test_rq078_requires_distinct_approvals_and_prefills_native_departure(self):
        """Verifica o comportamento do processo de RH descrito pelo cenário automatizado."""
        applicant = self.env['hr.applicant'].create({
            'partner_name': 'Candidato para desligamento RQ 078', 'job_id': self.job.id,
        })
        employee = self.env['hr.employee'].sudo().create({
            'name': applicant.partner_name, 'applicant_ids': [(4, applicant.id)],
        })
        onboarding = self.env['voigt.onboarding'].create({
            'applicant_id': applicant.id, 'admission_date': '2026-12-01',
        })
        manager_group = self.env.ref('voigt_hr_recruitment.group_voigt_recruitment_manager')
        base_group = self.env.ref('base.group_user')
        director = self.env['res.users'].sudo().create({
            'name': 'Aprovador diretoria RQ 078', 'login': 'voigt-rq078-director',
            'group_ids': [(6, 0, [base_group.id, manager_group.id])],
            'company_id': self.company.id, 'company_ids': [(6, 0, [self.company.id])],
        })
        hr_approver = self.env['res.users'].sudo().create({
            'name': 'Aprovador RH RQ 078', 'login': 'voigt-rq078-hr',
            'group_ids': [(6, 0, [base_group.id, manager_group.id])],
            'company_id': self.company.id, 'company_ids': [(6, 0, [self.company.id])],
        })
        reason = self.env['hr.departure.reason'].sudo().create({'name': 'Término do período de experiência - teste'})
        request = self.env['voigt.employee.departure.request'].create({
            'applicant_id': applicant.id, 'employee_id': employee.id, 'onboarding_id': onboarding.id,
            'departure_type': 'experience', 'justification': 'Não atingiu os requisitos do período de experiência.',
            'notice_type': 'not_applicable', 'dismissal_date': '2026-12-15',
        })
        self.assertEqual(request.action_submit()['tag'], 'soft_reload')
        self.assertEqual(request.state, 'to_director')
        self.assertEqual(request.with_user(director).action_approve_director()['tag'], 'soft_reload')
        self.assertEqual(request.director_approver_id, director)
        with self.assertRaises(UserError):
            request.with_user(director).action_approve_hr()
        with self.assertRaises(UserError):
            request.with_user(hr_approver).action_approve_hr()
        request.write({'departure_reason_id': reason.id})
        self.assertEqual(request.with_user(hr_approver).action_approve_hr()['tag'], 'soft_reload')
        self.assertEqual(request.state, 'approved')
        self.assertEqual(request.hr_approver_id, hr_approver)
        self.env.user.write({'group_ids': [(4, self.env.ref('hr.group_hr_user').id)]})
        today = fields.Date.context_today(self)
        employee.version_id.sudo().write({
            'contract_date_start': today,
            'contract_date_end': fields.Date.add(today, days=30),
        })
        with patch.object(type(employee), 'action_new_departure', return_value={
            'type': 'ir.actions.act_window', 'res_model': 'hr.employee.departure', 'context': {},
        }):
            action = request.action_open_odoo_departure()
        self.assertEqual(action['res_model'], 'hr.employee.departure')
        self.assertEqual(action['context']['default_voigt_request_id'], request.id)
        self.assertEqual(action['context']['default_departure_reason_id'], reason.id)
        self.assertEqual(action['context']['default_dismissal_date'], fields.Date.from_string('2026-12-15'))
        self.assertEqual(onboarding.final_evaluation, 'pending')

    def _create_approved_rq078(self, with_contract=False):
        """Apoia internamente o fluxo de negócio e mantém os registros relacionados consistentes."""
        applicant = self.env['hr.applicant'].create({
            'partner_name': 'Candidato - conclusão RQ 078', 'job_id': self.job.id,
        })
        employee = self.env['hr.employee'].sudo().create({
            'name': applicant.partner_name, 'applicant_ids': [(4, applicant.id)],
        })
        if with_contract:
            today = fields.Date.context_today(self)
            employee.version_id.sudo().write({
                'contract_date_start': fields.Date.add(today, days=-30),
                'contract_date_end': fields.Date.add(today, days=30),
            })
        onboarding = self.env['voigt.onboarding'].create({
            'applicant_id': applicant.id, 'admission_date': fields.Date.context_today(self),
        })
        reason = self.env['hr.departure.reason'].sudo().create({
            'name': 'Encerramento de colaboração - teste',
        })
        request = self.env['voigt.employee.departure.request'].create({
            'applicant_id': applicant.id,
            'employee_id': employee.id,
            'onboarding_id': onboarding.id,
            'departure_type': 'experience',
            'justification': 'Encerramento de experiência para teste automatizado.',
            'dismissal_date': fields.Date.context_today(self),
            'departure_reason_id': reason.id,
        })
        request.action_submit()
        administrator = self.env.ref('base.user_admin')
        request.with_user(administrator).action_approve_director()
        request.with_user(administrator).action_approve_hr()
        return applicant, employee, onboarding, request, reason, administrator

    def test_rq078_archives_employee_without_contract_and_completes_request(self):
        """Verifica o comportamento do processo de RH descrito pelo cenário automatizado."""
        applicant, employee, onboarding, request, _reason, administrator = self._create_approved_rq078()
        administrator.sudo().write({'group_ids': [(4, self.env.ref('hr.group_hr_user').id)]})
        self.assertFalse(employee.with_user(administrator).is_in_contract)
        result = request.with_user(administrator).action_open_odoo_departure()

        self.assertEqual(result['tag'], 'display_notification')
        self.assertFalse(employee.active)
        self.assertFalse(request.departure_record_id)
        self.assertEqual(request.state, 'completed')
        self.assertEqual(onboarding.final_evaluation, 'ended')
        self.assertEqual(onboarding.final_evaluation_by_id, administrator)
        self.assertTrue(any(
            'Colaborador sem contrato ativo' in (message.body or '')
            for message in request.message_ids
        ))
        self.assertTrue(applicant.active)

    def test_rq078_native_departure_completes_request_after_application(self):
        """Verifica o comportamento do processo de RH descrito pelo cenário automatizado."""
        _applicant, employee, onboarding, request, reason, administrator = self._create_approved_rq078(
            with_contract=True,
        )
        administrator.sudo().write({'group_ids': [(4, self.env.ref('hr.group_hr_user').id)]})
        self.assertTrue(employee.with_user(administrator).is_in_contract)
        action = request.with_user(administrator).action_open_odoo_departure()
        self.assertEqual(action['res_model'], 'hr.employee.departure')

        departure = self.env['hr.employee.departure'].with_user(administrator).with_context(
            default_voigt_request_id=request.id,
        ).create({
            'employee_id': employee.id,
            'departure_reason_id': reason.id,
            'dismissal_date': fields.Date.add(fields.Date.context_today(self), days=-1),
        })
        self.assertEqual(request.state, 'planned')
        self.assertEqual(request.departure_record_id, departure)

        departure.with_user(administrator).action_register()

        self.assertFalse(employee.active)
        self.assertEqual(request.state, 'completed')
        self.assertEqual(onboarding.final_evaluation, 'ended')

    def test_rq078_system_administrator_can_approve_own_request_at_both_steps(self):
        """Verifica o comportamento do processo de RH descrito pelo cenário automatizado."""
        administrator = self.env.ref('base.user_admin')
        self.assertTrue(administrator.has_group('base.group_system'))
        self.env['voigt.employee.departure.request'].with_user(administrator).check_access('create')
        applicant = self.env['hr.applicant'].with_user(administrator).create({
            'partner_name': 'Candidato fictício para aprovação administrativa RQ 078',
            'job_id': self.job.id,
        })
        employee = self.env['hr.employee'].sudo().create({
            'name': applicant.partner_name,
            'applicant_ids': [(4, applicant.id)],
        })
        onboarding_model = self.env['voigt.onboarding'].with_user(administrator)
        onboarding_model.check_access('create')
        onboarding = onboarding_model.create({
            'applicant_id': applicant.id,
            'admission_date': '2026-12-01',
        })
        self.assertEqual(
            onboarding.action_end_probation()['res_model'],
            'voigt.employee.departure.request',
        )
        reason = self.env['hr.departure.reason'].sudo().create({
            'name': 'Término de experiência - aprovação administrativa de teste',
        })
        request = self.env['voigt.employee.departure.request'].with_user(administrator).create({
            'applicant_id': applicant.id,
            'employee_id': employee.id,
            'onboarding_id': onboarding.id,
            'departure_type': 'experience',
            'justification': 'Registro fictício para validar as permissões administrativas.',
            'notice_type': 'not_applicable',
            'departure_reason_id': reason.id,
        })

        self.assertEqual(request.requester_id, administrator)
        self.assertEqual(request.action_submit()['tag'], 'soft_reload')
        self.assertEqual(request.state, 'to_director')
        self.assertEqual(request.action_approve_director()['tag'], 'soft_reload')
        self.assertEqual(request.state, 'to_hr')
        self.assertEqual(request.director_approver_id, administrator)
        self.assertEqual(request.action_approve_hr()['tag'], 'soft_reload')
        self.assertEqual(request.state, 'approved')
        self.assertEqual(request.hr_approver_id, administrator)

    def test_rq078_form_shows_next_step_and_admin_actions(self):
        """Verifica o comportamento do processo de RH descrito pelo cenário automatizado."""
        form_view = etree.fromstring(self.env.ref(
            'voigt_hr_recruitment.voigt_employee_departure_request_view_form',
        ).sudo().arch_db)
        buttons = {button.get('name'): button for button in form_view.xpath('.//header/button')}
        self.assertEqual(
            buttons['action_submit'].get('string'), 'Enviar para aprovação da diretoria',
        )
        self.assertIn('base.group_system', buttons['action_submit'].get('groups'))
        self.assertIn('base.group_system', buttons['action_approve_director'].get('groups'))
        self.assertIn('base.group_system', buttons['action_approve_hr'].get('groups'))
        state_guidance = {
            element.get('invisible'): ''.join(element.itertext()).strip()
            for element in form_view.xpath('.//div[contains(@class, "alert")]')
        }
        self.assertIn("state != 'draft'", state_guidance)
        self.assertIn('Enviar para aprovação da diretoria', state_guidance["state != 'draft'"])
        self.assertIn("state != 'to_director'", state_guidance)
        self.assertIn("state != 'to_hr'", state_guidance)

    def test_rq078_form_field_labels_are_translated_to_brazilian_portuguese(self):
        """Verifica o comportamento do processo de RH descrito pelo cenário automatizado."""
        labels = self.env['voigt.employee.departure.request'].with_context(
            lang='pt_BR',
        ).fields_get(attributes=['string'])

        expected_labels = {
            'name': 'Solicitação',
            'applicant_id': 'Candidato',
            'employee_id': 'Funcionário',
            'onboarding_id': 'Integração RQ 006',
            'departure_type': 'Tipo de desligamento',
            'justification': 'Justificativa',
            'notice_type': 'Tipo de aviso prévio',
            'notice_date': 'Data do aviso prévio',
            'dismissal_date': 'Data do desligamento',
            'departure_reason_id': 'Motivo do desligamento',
            'requester_id': 'Solicitante',
            'director_approver_id': 'Aprovador da diretoria',
            'director_approved_at': 'Aprovação da diretoria em',
            'hr_approver_id': 'Aprovador de RH/DP',
            'hr_approved_at': 'Aprovação de RH/DP em',
            'departure_record_id': 'Registro do desligamento no Odoo',
            'state': 'Estado',
        }
        self.assertEqual(
            {name: labels[name]['string'] for name in expected_labels},
            expected_labels,
        )
        self.assertEqual(
            self.env['voigt.employee.departure.request'].with_context(
                lang='pt_BR',
            ).default_get(['name'])['name'],
            'Nova solicitação',
        )
        form_view = etree.fromstring(self.env.ref(
            'voigt_hr_recruitment.voigt_employee_departure_request_view_form',
        ).sudo().arch_db)
        form_labels = {
            field.get('name'): field.get('string')
            for field in form_view.xpath('.//field[@name]')
            if field.get('string')
        }
        self.assertEqual(form_labels['applicant_id'], 'Candidato')
        self.assertEqual(form_labels['onboarding_id'], 'Integração RQ 006')
        self.assertEqual(form_labels['director_approver_id'], 'Aprovador da diretoria')

        list_view = etree.fromstring(self.env.ref(
            'voigt_hr_recruitment.voigt_employee_departure_request_view_list',
        ).sudo().arch_db)
        list_labels = {
            field.get('name'): field.get('string')
            for field in list_view.xpath('.//field[@name]')
        }
        self.assertEqual(list_labels, {
            'name': 'Solicitação',
            'employee_id': 'Funcionário',
            'departure_type': 'Tipo de desligamento',
            'dismissal_date': 'Data do desligamento',
            'state': 'Estado',
        })

    def test_stage_gates_include_each_recruitment_approval_checkpoint(self):
        """Verifica o comportamento do processo de RH descrito pelo cenário automatizado."""
        gate_labels = dict(self.env['hr.recruitment.stage']._fields['voigt_gate'].selection)
        self.assertIn('director', gate_labels)
        self.assertIn('psychological', gate_labels)
        self.assertIn('medical', gate_labels)
        self.assertEqual(gate_labels['admission'], 'Exige todos os itens obrigatórios do checklist solicitados')
        applicant = self.env['hr.applicant'].create({
            'partner_name': 'Candidata para conferir fases', 'job_id': self.job.id,
        })
        with self.assertRaises(UserError):
            applicant._check_voigt_stage_gate('director')

    def test_profile_selection_seeds_editable_position_matrix_once(self):
        """Verifica o comportamento do processo de RH descrito pelo cenário automatizado."""
        job = self.env['hr.job'].create({
            'name': 'Mecânico de Manutenção - Matriz teste', 'company_id': self.company.id,
            'department_id': self.department.id,
        })
        self.assertFalse(job.voigt_competency_ids)
        job.write({'voigt_profile': 'mechanic'})
        names = job.voigt_competency_ids.mapped('name')
        self.assertGreaterEqual(len(names), 8)
        self.assertTrue(any('Diagnóstico' in name for name in names))
        self.assertTrue(all(line.source_reference for line in job.voigt_competency_ids))

        job.write({'voigt_profile': 'mechanic'})
        self.assertEqual(len(job.voigt_competency_ids), len(names))

        job.voigt_competency_ids[0].write({'expected_level': 'Nível validado pelo RH'})
        self.assertEqual(job.voigt_competency_ids[0].expected_level, 'Nível validado pelo RH')

    def test_matrix_profile_template_is_manageable_and_readable_by_recruiters(self):
        """Verifica o comportamento do processo de RH descrito pelo cenário automatizado."""
        template = self.env['voigt.job.competency.template'].search([
            ('profile', '=', 'production_moldagem'), ('active', '=', True),
        ], limit=1)
        self.assertTrue(template)
        template.write({'expected_level': 'Nível inicial revisável'})
        self.assertEqual(template.expected_level, 'Nível inicial revisável')
        recruiter = self.env['res.users'].sudo().create({
            'name': 'Recrutador de matriz', 'login': 'voigt-matrix-recruiter',
            'company_id': self.company.id, 'company_ids': [(6, 0, [self.company.id])],
            'group_ids': [(6, 0, [self.env.ref('hr_recruitment.group_hr_recruitment_user').id])],
        })
        readable_template = template.with_user(recruiter)
        self.assertEqual(readable_template.profile, 'production_moldagem')
        with self.assertRaises(AccessError):
            readable_template.write({'expected_level': 'Alteração não autorizada'})
        job = self.env['hr.job'].create({
            'name': 'Auxiliar de Produção - Moldagem teste', 'company_id': self.company.id,
            'department_id': self.department.id, 'voigt_profile': 'production_moldagem',
        })
        self.assertTrue(job.voigt_competency_ids)
        recruiter_job = job.with_user(recruiter)
        self.assertTrue(recruiter_job.voigt_competency_ids)
        with self.assertRaises(AccessError):
            recruiter_job.voigt_competency_ids[0].write({'name': 'Alteração não autorizada'})
        self.assertEqual(recruiter_job.voigt_profile, 'production_moldagem')
        with self.assertRaises(AccessError):
            recruiter_job.write({'voigt_profile': 'production_rebarbacao'})

    def test_candidate_form_places_voigt_process_first_and_matrix_visible_to_recruiters(self):
        """Verifica o comportamento do processo de RH descrito pelo cenário automatizado."""
        recruiter = self.env['res.users'].sudo().create({
            'name': 'Recrutador visibilidade de matriz', 'login': 'voigt-matrix-view-user',
            'company_id': self.company.id, 'company_ids': [(6, 0, [self.company.id])],
            'group_ids': [(6, 0, [self.env.ref('hr_recruitment.group_hr_recruitment_user').id])],
        })
        view = self.env['hr.applicant'].get_view(
            view_id=self.env.ref('hr_recruitment.hr_applicant_view_form').id,
            view_type='form',
        )
        root = etree.fromstring(view['arch'].encode())
        stage_field = root.xpath("//header/field[@name='stage_id']")
        self.assertEqual(len(stage_field), 1)
        self.assertEqual(stage_field[0].get('widget'), 'voigt_applicant_stage_statusbar')
        pages = root.xpath('//notebook/page')
        self.assertEqual(pages[0].get('name'), 'voigt_recruitment')
        self.assertEqual(pages[1].get('name'), 'voigt_competency_matrix')
        self.assertEqual(pages[2].get('name'), 'application_details')
        self.assertEqual(pages[3].get('name'), 'application_note')
        matrix_page = pages[1]
        matrix = matrix_page.xpath(".//field[@name='voigt_competency_ids']")
        self.assertEqual(len(matrix), 1)
        self.assertEqual(matrix[0].get('readonly'), '1')
        self.assertTrue(matrix[0].xpath('./form//field[@name="description"]'))
        self.assertIsNotNone(matrix_page)
        self.assertIn('Matriz de Competências', matrix_page.get('string'))

        recruiter_view = self.env['hr.applicant'].with_user(recruiter).get_view(
            view_id=self.env.ref('hr_recruitment.hr_applicant_view_form').id,
            view_type='form',
        )
        recruiter_root = etree.fromstring(recruiter_view['arch'].encode())
        self.assertFalse(recruiter_root.xpath("//page[@name='voigt_recruitment']"))
        self.assertTrue(recruiter_root.xpath("//page[@name='voigt_competency_matrix']"))
        self.assertTrue(recruiter_root.xpath("//page[@name='voigt_competency_matrix']//field[@name='job_id']"))
        recruiter_page_names = [page.get('name') for page in recruiter_root.xpath('//notebook/page')]
        self.assertLess(recruiter_page_names.index('application_details'), recruiter_page_names.index('application_note'))

    def test_competency_matrix_column_labels_are_clear_in_portuguese(self):
        """Verifica o comportamento do processo de RH descrito pelo cenário automatizado."""
        expected_labels = {
            'category': 'Categoria',
            'name': 'Nome',
            'expected_level': 'Nível esperado',
            'source_reference': 'Documento de referência',
        }
        for model_name in ('voigt.job.competency', 'voigt.job.competency.template'):
            metadata = self.env[model_name].fields_get(list(expected_labels))
            with self.subTest(model=model_name):
                for field_name, expected_label in expected_labels.items():
                    self.assertEqual(metadata[field_name]['string'], expected_label)

    def test_stage_gate_error_is_translated_to_brazilian_portuguese(self):
        """Verifica o comportamento do processo de RH descrito pelo cenário automatizado."""
        admission_stage = self.env['hr.recruitment.stage'].create({
            'name': 'Admissão - Mensagem traduzida', 'sequence': self.screening_stage.sequence + 1,
            'voigt_gate': 'admission',
        })
        next_stage = self.env['hr.recruitment.stage'].create({
            'name': 'Conferência - Mensagem traduzida', 'sequence': admission_stage.sequence + 1,
        })
        applicant = self.env['hr.applicant'].create({
            'partner_name': 'Candidato com checklist pendente', 'job_id': self.job.id,
            'stage_id': admission_stage.id,
        })

        with self.assertRaisesRegex(
            UserError,
            'Solicite todos os itens obrigatórios do checklist admissional antes de sair desta etapa\\.',
        ):
            applicant.with_context(lang='pt_BR').write({'stage_id': next_stage.id})

    def test_voigt_process_tab_starts_with_assessments(self):
        """Verifica o comportamento do processo de RH descrito pelo cenário automatizado."""
        view = self.env['hr.applicant'].get_view(
            view_id=self.env.ref('hr_recruitment.hr_applicant_view_form').id,
            view_type='form',
        )
        root = etree.fromstring(view['arch'].encode())
        page = root.xpath("//page[@name='voigt_recruitment']")[0]
        title = page.xpath('./separator[@string="Avaliações do processo seletivo"]')
        self.assertEqual(len(title), 1)
        assessment_field = page.xpath('./field[@name="voigt_assessment_ids"]')
        self.assertEqual(len(assessment_field), 1)
        self.assertLess(page.index(title[0]), page.index(assessment_field[0]))
        field_context = assessment_field[0].get('context')
        self.assertIn('default_assessment_type', field_context)
        self.assertIn("stage_id.voigt_gate == 'technical'", field_context)
        self.assertIn("'psychological'", field_context)
        assessment_list = assessment_field[0].xpath('./list')[0]
        self.assertEqual(assessment_list.get('editable'), 'bottom')
        self.assertEqual(assessment_field[0].get('nolabel'), '1')
        self.assertEqual(assessment_list.get('open_form_view'), '1')
        self.assertFalse(assessment_list.xpath('./button[@name="action_open_form"]'))
        self.assertEqual(
            [section.get('string') for section in page.xpath('./separator')],
            [
                'Avaliações do processo seletivo', 'Aptidão ocupacional', 'Avaliações ocupacionais',
                'Checklist de admissão', 'Checklist adicional', 'Decisão da proposta', 'Integração',
            ],
        )
        self.assertEqual(
            [section.get('string') for section in page.xpath('./group') if section.get('string')],
            [],
        )
        self.assertEqual(page.xpath('./separator[last()]/@string'), ['Integração'])

    def test_candidate_onboarding_shortcut_is_opened_in_fullscreen(self):
        """Verifica o comportamento do processo de RH descrito pelo cenário automatizado."""
        view = self.env['hr.applicant'].get_view(
            view_id=self.env.ref('hr_recruitment.hr_applicant_view_form').id,
            view_type='form',
        )
        root = etree.fromstring(view['arch'].encode())
        page = root.xpath("//page[@name='voigt_recruitment']")[0]
        title = page.xpath('./separator[@string="Integração"]')[0]
        shortcut_group = page.xpath('./group[./button[@name="action_open_voigt_onboarding"]]')[0]
        self.assertLess(page.index(title), page.index(shortcut_group))
        integration_id_field = page.xpath('./field[@name="voigt_onboarding_ids"]')[0]
        self.assertEqual(integration_id_field.get('invisible'), '1')
        integration_button = page.xpath('./group/button[@name="action_open_voigt_onboarding"]')[0]
        self.assertEqual(integration_button.get('string'), 'Abrir integração RQ 006')
        self.assertEqual(integration_button.get('invisible'), 'not voigt_onboarding_ids')
        source_view = self.env.ref(
            'voigt_hr_recruitment.hr_applicant_view_form_inherit_voigt',
        ).sudo()
        source_root = etree.fromstring(source_view.arch_db.encode())
        source_button = source_root.xpath('//button[@name="action_open_voigt_onboarding"]')[0]
        self.assertIn('base.group_system', source_button.get('groups'))
        self.assertIn('group_voigt_recruitment_manager', source_button.get('groups'))

        applicant = self.env['hr.applicant'].create({
            'partner_name': 'Candidato integração em tela cheia', 'job_id': self.job.id,
        })
        employee = self.env['hr.employee'].sudo().create({
            'name': applicant.partner_name, 'applicant_ids': [(4, applicant.id)],
        })
        onboarding = self.env['voigt.onboarding'].create({
            'applicant_id': applicant.id, 'admission_date': '2026-12-01',
        })
        self.assertEqual(onboarding.employee_id, employee)
        action = applicant.action_open_voigt_onboarding()
        self.assertEqual(action['res_model'], 'voigt.onboarding')
        self.assertEqual(action['res_id'], onboarding.id)
        self.assertEqual(action['view_mode'], 'form')
        self.assertEqual(action['target'], 'fullscreen')

    def test_onboarding_form_lists_related_rq078_below_rq006_skills(self):
        """Verifica o comportamento do processo de RH descrito pelo cenário automatizado."""
        view = self.env.ref('voigt_hr_recruitment.voigt_onboarding_view_form').sudo()
        root = etree.fromstring(view.arch_db.encode())
        sheet = root.xpath('./sheet')[0]
        skills_group = sheet.xpath('./group[@string="Habilidades e atitudes RQ 006"]')[0]
        departure_group = sheet.xpath('./group[@string="Solicitação de desligamento RQ 078"]')[0]
        self.assertLess(sheet.index(skills_group), sheet.index(departure_group))
        self.assertEqual(departure_group.get('colspan'), '2')
        self.assertEqual(departure_group.get('col'), '1')
        departure_field = departure_group.xpath('./field[@name="departure_request_ids"]')[0]
        self.assertEqual(departure_field.get('readonly'), '1')
        self.assertEqual(departure_field.get('colspan'), '2')
        request_list = departure_field.xpath('./list')[0]
        self.assertEqual(request_list.get('create'), '0')
        self.assertEqual(request_list.get('delete'), '0')
        self.assertEqual(request_list.get('open_form_view'), '1')
        open_request_button = request_list.xpath('./button[@name="action_open_form"]')[0]
        self.assertEqual(open_request_button.get('string'), 'Abrir solicitação')
        self.assertEqual(
            request_list.xpath('./field/@name'),
            ['name', 'departure_type', 'dismissal_date', 'state', 'departure_reason_id'],
        )
        onboarding_action = self.env.ref('voigt_hr_recruitment.voigt_onboarding_action').sudo()
        self.assertEqual(onboarding_action.target, 'fullscreen')

    def test_onboarding_related_rq078_action_opens_request_form(self):
        """Verifica o comportamento do processo de RH descrito pelo cenário automatizado."""
        applicant = self.env['hr.applicant'].create({
            'partner_name': 'Candidata fictícia - atalho RQ 078', 'job_id': self.job.id,
        })
        employee = self.env['hr.employee'].sudo().create({
            'name': applicant.partner_name, 'applicant_ids': [(4, applicant.id)],
        })
        onboarding = self.env['voigt.onboarding'].create({
            'applicant_id': applicant.id, 'admission_date': '2026-12-01',
        })
        request = self.env['voigt.employee.departure.request'].create({
            'onboarding_id': onboarding.id,
            'applicant_id': applicant.id,
            'employee_id': employee.id,
            'departure_type': 'experience',
            'justification': 'Registro fictício para validar navegação.',
        })

        action = request.action_open_form()

        self.assertEqual(action['res_model'], 'voigt.employee.departure.request')
        self.assertEqual(action['res_id'], request.id)
        self.assertEqual(action['view_mode'], 'form')
        self.assertEqual(action['target'], 'current')

    def test_occupational_assessment_table_uses_full_width_and_preserves_request_action(self):
        """Verifica o comportamento do processo de RH descrito pelo cenário automatizado."""
        view = self.env['hr.applicant'].get_view(
            view_id=self.env.ref('hr_recruitment.hr_applicant_view_form').id,
            view_type='form',
        )
        root = etree.fromstring(view['arch'].encode())
        page = root.xpath("//page[@name='voigt_recruitment']")[0]
        aptitude_title = page.xpath('./separator[@string="Aptidão ocupacional"]')[0]
        fitness_group = page.xpath('./group[./field[@name="voigt_occupational_fitness"]]')[0]
        table_title = page.xpath('./separator[@string="Avaliações ocupacionais"]')[0]
        table_group = page.xpath('./group[./field[@name="voigt_occupational_assessment_ids"]]')[0]
        self.assertLess(page.index(aptitude_title), page.index(fitness_group))
        self.assertLess(page.index(fitness_group), page.index(table_title))
        self.assertLess(page.index(table_title), page.index(table_group))
        self.assertEqual(table_group.get('col'), '1')

        assessment_field = table_group.xpath('./field[@name="voigt_occupational_assessment_ids"]')[0]
        self.assertEqual(assessment_field.get('nolabel'), '1')
        assessment_list = assessment_field.xpath('./list')[0]
        self.assertIsNone(assessment_list.get('editable'))
        for field_name in ('requested_at', 'status', 'result_by_id', 'result_at'):
            field_node = assessment_list.xpath(f'./field[@name="{field_name}"]')[0]
            self.assertEqual(field_node.get('width'), '[150px]')
        for field_name in ('status', 'result_by_id'):
            field_node = assessment_list.xpath(f'./field[@name="{field_name}"]')[0]
            self.assertIn('o_list_text', field_node.get('class').split())

        request_button = fitness_group.xpath('./button[@name="action_request_occupational_fitness"]')[0]
        self.assertEqual(request_button.get('type'), 'object')
        self.assertEqual(request_button.get('string'), 'Solicitar avaliação')
        self.assertEqual(request_button.get('invisible'), "voigt_occupational_fitness == 'pending'")

    def test_admission_checklist_table_uses_full_width_wrapping_and_keeps_actions(self):
        """Verifica o comportamento do processo de RH descrito pelo cenário automatizado."""
        view = self.env['hr.applicant'].get_view(
            view_id=self.env.ref('hr_recruitment.hr_applicant_view_form').id,
            view_type='form',
        )
        root = etree.fromstring(view['arch'].encode())
        page = root.xpath("//page[@name='voigt_recruitment']")[0]
        checklist_title = page.xpath('./separator[@string="Checklist adicional"]')[0]
        checklist_field = page.xpath('./field[@name="voigt_document_ids"]')[0]
        self.assertLess(page.index(checklist_title), page.index(checklist_field))
        self.assertEqual(checklist_field.get('nolabel'), '1')
        checklist = checklist_field.xpath('./list')[0]
        self.assertEqual(checklist.get('editable'), 'bottom')
        self.assertEqual(checklist.xpath('./field[@name="sequence"]/@widget'), ['handle'])
        for field_name in ('name', 'required', 'state', 'verified_by_id', 'verified_at', 'waiver_reason'):
            field = checklist.xpath(f'./field[@name="{field_name}"]')[0]
            self.assertEqual(field.get('width'), '[150px]')
        for field_name in ('name', 'state', 'verified_by_id', 'waiver_reason'):
            field = checklist.xpath(f'./field[@name="{field_name}"]')[0]
            self.assertIn('o_list_text', field.get('class').split())
        verify_button = checklist.xpath('./button[@name="action_verify"]')[0]
        self.assertEqual(verify_button.get('invisible'), "state != 'received'")
        receive_button = checklist.xpath('./button[@name="action_mark_received"]')[0]
        self.assertEqual(receive_button.get('string'), 'Registrar recebimento')
        self.assertEqual(receive_button.get('invisible'), "state != 'requested'")
        waive_button = checklist.xpath('./button[@name="action_waive"]')[0]
        self.assertEqual(waive_button.get('invisible'), "state == 'waived'")
        source_view = etree.fromstring(
            self.env.ref('voigt_hr_recruitment.hr_applicant_view_form_inherit_voigt').arch_db.encode()
        )
        source_waive_button = source_view.xpath("//button[@name='action_waive']")[0]
        self.assertEqual(
            source_waive_button.get('groups'),
            'voigt_hr_recruitment.group_voigt_recruitment_manager',
        )

    def test_assessment_list_uses_available_width_equal_columns_and_wrapping(self):
        """Verifica o comportamento do processo de RH descrito pelo cenário automatizado."""
        view = self.env['hr.applicant'].get_view(
            view_id=self.env.ref('hr_recruitment.hr_applicant_view_form').id,
            view_type='form',
        )
        root = etree.fromstring(view['arch'].encode())
        list_view = root.xpath(
            "//page[@name='voigt_recruitment']//field[@name='voigt_assessment_ids']/list"
        )[0]
        self.assertIn('o_voigt_assessment_list', list_view.get('class').split())
        self.assertEqual(list_view.getparent().get('nolabel'), '1')
        equal_width = '[150px]'
        for field_name in (
            'assessment_type', 'assessor_id', 'assessment_datetime', 'revision', 'score', 'result',
        ):
            field_node = list_view.xpath(f'./field[@name="{field_name}"]')[0]
            self.assertEqual(field_node.get('width'), equal_width)
        for field_name in ('assessment_type', 'assessor_id', 'revision', 'result'):
            field_node = list_view.xpath(f'./field[@name="{field_name}"]')[0]
            self.assertIn('o_list_text', field_node.get('class').split())
        self.assertEqual(list_view.get('open_form_view'), '1')

    def test_existing_position_migration_inference_is_conservative(self):
        """Verifica o comportamento do processo de RH descrito pelo cenário automatizado."""
        from odoo.addons.voigt_hr_recruitment.hooks import infer_job_profile, seed_existing_job_competencies

        rebarbacao = self.env['hr.job'].new({
            'name': 'AUXILIAR DE PRODUÇÃO',
            'department_id': self.env['hr.department'].new({'name': 'REBARBAÇÃO'}),
        })
        moldagem = self.env['hr.job'].new({
            'name': 'AUX. DE PRODUÇÃO',
            'department_id': self.env['hr.department'].new({'name': 'MOLDAGEM'}),
        })
        ambiguous = self.env['hr.job'].new({
            'name': 'AUXILIAR DE PRODUÇÃO',
            'department_id': self.env['hr.department'].new({'name': 'MACHARIA'}),
        })
        electrical = self.env['hr.job'].new({
            'name': 'MECÂNICO DE MANUT. E ELÉTRICA',
            'department_id': self.department,
        })
        self.assertEqual(infer_job_profile(rebarbacao), 'production_rebarbacao')
        self.assertEqual(infer_job_profile(moldagem), 'production_moldagem')
        self.assertFalse(infer_job_profile(ambiguous))
        self.assertFalse(infer_job_profile(electrical))

        moldagem_department = self.env['hr.department'].sudo().create({
            'name': 'MOLDAGEM - legado', 'company_id': self.company.id,
        })
        existing_moldagem_job = self.env['hr.job'].sudo().create({
            'name': 'AUXILIAR DE PRODUÇÃO', 'company_id': self.company.id,
            'department_id': moldagem_department.id,
        })
        seed_existing_job_competencies(self.env)
        self.assertEqual(existing_moldagem_job.voigt_profile, 'production_moldagem')
        self.assertTrue(existing_moldagem_job.voigt_competency_ids)
