from odoo import fields, models


class HrRecruitmentStage(models.Model):
    _inherit = 'hr.recruitment.stage'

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
