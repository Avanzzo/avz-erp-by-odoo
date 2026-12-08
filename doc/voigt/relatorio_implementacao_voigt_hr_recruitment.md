# Relatório de implementação - `voigt_hr_recruitment`

**Data:** 3 de dezembro de 2026
**Idioma:** português do Brasil  
**Repositório/versão:** checkout local Odoo 20.0, `version_info = (20, 0, 0, FINAL, 0, '')`  
**Addon:** `addons/voigt_hr_recruitment`

## 1. Objetivo e resultado

Foi implementado um addon isolado para acrescentar ao Recrutamento do Odoo os controles documentados para o processo admissional da Voigt. A extensão usa os modelos nativos `hr.job`, `hr.applicant` e `hr.recruitment.stage`; os arquivos do core não foram alterados.

O addon cobre requisição RQ 077 e aprovações, etapas bloqueáveis, avaliações e rubricas por perfil, checklist de admissão, registro mínimo de aptidão ocupacional, integração RQ 006, avaliação de habilidades/atitudes e liberação PRÁTICO. O resultado é uma base funcional e testada em um banco local descartável; ainda requer validação de RH, DP, Segurança/medicina do trabalho e Qualidade antes de ser adotado em processo real.

## 2. Fontes consideradas

Foram extraídos os conteúdos das fontes SGQ e dos documentos de posições existentes em `ArtefatosVoigt/0-PROCESSO_ADMISSIONAL`, além do relatório técnico existente em `doc/voigt/relatorio_recrutamento_voigt_odoo.md`.

- **PO 017 - Admissão, Demissão e Treinamento, Rev. B, 28/10/2020:** sequência RQ 077, triagem, entrevistas, exame ocupacional, RQ 052, socialização, RQ 006, acompanhamento e contratação.
- **RQ 077 - Solicitação de Admissão, Rev. A, 29/10/2020:** cargo, tipo, motivo, justificativa, substituição, horário, referência salarial, responsável do setor e diretor.
- **RQ 052 - Documentos para Admissão, Rev. B, 29/10/2020:** checklist de documentação e verificação pelo RH/DP.
- **RQ 079 - QAE 01, Rev. B:** questionário para escolaridade fundamental incompleta, total de 100 pontos, aprovação a partir de 60 e liberação condicional com justificativa e aprovação autorizada.
- **RQ 081 - QAE 02, Rev. B:** questionário para escolaridade fundamental completa, total de 100 pontos, corte de 60 e regra de liberação condicional equivalente.
- **RQ 006 - Treinamento Introdutório, Rev. A, 07/07/2020:** treinamento de RH, Qualidade, Segurança e operação; líder/Anjo da Guarda; 9 habilidades, 10 atitudes; escala 0/1/3/5; item PRÁTICO.
- **Vaga Auxiliar de Produção - atualizada em 08/01/2026:** diferenças entre Rebarbação e Moldagem, tarefas e equipamentos de cada setor, segurança e treinamento do posto.
- **Vaga Mecânico de Manutenção e roteiro de entrevista:** perfil generalista e critérios técnicos de manutenção, como solda, caldeiraria, desenho, lixadeira, hidráulica, elétrica, rolamentos, torno, fresa, medição, ponte rolante e manutenção predial.
- **Vaga auxiliar de produção REV 07-2026 - Moldagem:** atividades do setor, ferramentas, experiência desejável e requisitos de segurança.
- **Vaga mecânico de manutenção 10-2026:** requisitos técnicos recomendados, escala 0 a 3, manutenção industrial e habilidades comportamentais.
- **Cargo aux. de prod. Habilidades e Atitudes.pdf (2023)** e **Habilidades e Atitudes.pdf (2023, Mecânico):** competências comportamentais e habilidades/atitudes associadas a cada ocupação.

Os formulários SGQ analisados estão em `SGQ/0-Em análise` e datam de 2020; portanto, não foram tratados como prova de vigência. A pasta também contém cópias antigas, revisões marcadas como obsoletas, formulários preenchidos com dados de funcionários e perguntas antigas de entrevista. Os dados individuais não foram importados e campos potencialmente discriminatórios foram excluídos dos critérios digitais. RH/DP e Qualidade devem confirmar as revisões vigentes antes de usar este mapeamento em produção.

### 2.1 Glossário de siglas e termos do processo Voigt

O glossário reúne as siglas encontradas nas fontes do item 2 e nos formulários de admissão e treinamento consultados. A explicação descreve como cada termo aparece neste processo; ela não valida a vigência dos formulários nem substitui a confirmação de RH/DP e Qualidade. Quando o documento não escreve a sigla por extenso, isso é indicado para evitar uma expansão presumida.

| Sigla ou termo | Significado | Como aparece no processo Voigt |
|---|---|---|
| **ASO** | Atestado de Saúde Ocupacional. | O recibo da pasta menciona a entrega de uma via do ASO; o RQ 077 também o cita no fluxo de recrutamento. No módulo, registra-se somente a aptidão para a função, sem diagnóstico ou dado clínico. [Portal do Servidor](https://www.gov.br/servidor/pt-br/acesso-a-informacao/faq/sou-gov.br/minha-saude-exames-medicos-periodicos/atestado-de-saude-ocupacional-aso). |
| **CAPET** | Controle de Aprovação e Protocolo de Entrega e Treinamento. | Expansão registrada no próprio RQ 003, que controla aprovação, protocolo e entrega de informação documentada/treinamento do SGQ. |
| **CPF** | Cadastro de Pessoas Físicas. | O RQ 052 legado relaciona CPF entre os documentos admissionais. A definição do cadastro é da Receita Federal. [Receita Federal](https://www.gov.br/receitafederal/pt-br/assuntos/orientacao-tributaria/cadastros/cpf/assuntos-relacionados/perguntas-e-respostas). |
| **CTPS** | Carteira de Trabalho e Previdência Social. | O PO 017 a cita como exemplo de documento para comprovar experiência. A sigla também aparece no fluxo legado de admissão. |
| **DP** | Departamento Pessoal. | Área mencionada junto ao RH nos formulários de admissão e treinamento, responsável por atividades de registro funcional e documentação. |
| **D.R.H.** | Sigla usada como identificação de área no RQ 078; o formulário não escreve seu significado por extenso. | Aparece no formulário de solicitação de demissão. Confirmar a denominação organizacional atual com RH antes de padronizá-la. |
| **EPC** | Equipamento de Proteção Coletiva. | O RQ 006 apresenta “EPI / EPC” como tema introdutório de Segurança do Trabalho; refere-se a proteção aplicada ao ambiente ou ao grupo de pessoas. |
| **EPI** | Equipamento de Proteção Individual. | O RQ 006 inclui conceitos, equipamentos existentes, utilização e higienização; no fluxo, a conferência de EPI integra a liberação prática quando aplicável à função. [NR-06 do Ministério do Trabalho e Emprego](https://www.gov.br/trabalho-e-emprego/pt-br/acesso-a-informacao/participacao-social/conselhos-e-orgaos-colegiados/comissao-tripartite-partitaria-permanente/normas-regulamentadora/normas-regulamentadoras-vigentes/nr-06-atualizada-2025-ii.pdf). |
| **ISO 9001** | Norma internacional de requisitos para sistemas de gestão da qualidade. “ISO” é o nome curto da International Organization for Standardization, inspirado na palavra grega *isos*; não é uma sigla. | O RQ 006 lista ISO 9001 no conteúdo de integração sobre Qualidade. A citação do formulário não identifica a edição da norma. [ISO](https://www.iso.org/about). |
| **LNT** | Levantamento de Necessidades de Treinamento(s). | O RQ 005 usa esse título para registrar treinamentos necessários, área solicitante, previsão, duração, participantes e aprovação. |
| **MF** | Abreviação que acompanha “CPF” na expressão “CPF / MF” do RQ 052 legado; o formulário não a expande. | Mantida aqui apenas para ajudar a ler a nomenclatura histórica do documento; não é um campo nem uma regra do módulo. |
| **NR / NR-06, NR-09 e NR-10** | Norma(s) Regulamentadora(s) de Segurança e Saúde no Trabalho; os números identificam normas específicas. | O RQ 006 de 2020 cita NR-06, NR-09 e NR-10 como conteúdo de integração. A numeração e o conteúdo podem ser atualizados; a referência antiga não deve ser usada como orientação normativa vigente. [Lista oficial de NRs](https://www.gov.br/trabalho-e-emprego/pt-br/assuntos/inspecao-do-trabalho/seguranca-e-saude-no-trabalho/ctpp-nrs/normas-regulamentadoras-nrs). |
| **PAT** | Programa Anual de Treinamento. | O RQ 009 usa essa expansão no próprio título; o RQ 005 também distingue necessidade anual (PAT) de treinamento específico ou de rotina. |
| **PCMSO** | Programa de Controle Médico de Saúde Ocupacional. | O PO 017 determina que avaliações ocupacionais sigam o PCMSO da empresa e/ou a legislação vigente. A sigla é expandida na [NR-7 do Ministério do Trabalho e Emprego](https://www.gov.br/trabalho-e-emprego/pt-br/acesso-a-informacao/participacao-social/conselhos-e-orgaos-colegiados/comissao-tripartite-partitaria-permanente/normas-regulamentadora/normas-regulamentadoras-vigentes/nr-07-atualizada-2022.pdf). |
| **PIS** | Programa de Integração Social. | O RQ 052 legado lista a inscrição no PIS entre os documentos admissionais. [Lei Complementar nº 7/1970](https://legislacao.presidencia.gov.br/atos/?ano=1970&ato=d39UTV610MjRVT4bd&numero=7&tipo=LCP). |
| **PO 017** | Procedimento Operacional nº 017 — Admissão, Demissão e Treinamento. | Documento que descreve a sequência do processo seletivo, integração, treinamento, efetivação e desligamento. |
| **PA 01** | Código interno usado no PO 017 para a área/processo de Recursos Humanos; a fonte não expande “PA”. | Consulte a finalidade inferida na seção [Códigos documentais](#22-códigos-documentais-voigt). |
| **PG 01** | Código interno do processo/função de gestão citado no PO 017; a fonte não expande “PG”. | Consulte a finalidade inferida na seção [Códigos documentais](#22-códigos-documentais-voigt). |
| **QAE** | Questionário de Adequação / Confirmação de Escolaridade. | Expansão escrita no cabeçalho dos RQ 079 e RQ 081. O QAE 01 corresponde à escolaridade fundamental incompleta; o QAE 02, à fundamental completa, conforme os formulários Rev. B. |
| **RQ** | Prefixo de identificação dos formulários/registros da documentação Voigt; as fontes consultadas não expandem a sigla. | A finalidade inferida de cada código RQ está descrita na seção [Códigos documentais](#22-códigos-documentais-voigt). |
| **RG** | Registro Geral, denominação presente no RQ 052 legado para documento de identidade. | O formulário também menciona habilitação como alternativa. Como a nomenclatura documental pode mudar, RH/DP deve definir quais documentos são aceitos atualmente. |
| **RH** | Recursos Humanos. | Área que participa da seleção, integração e administração do processo; a expansão aparece diretamente no RQ 006. |
| **RT** | Registro de Treinamento. | O PO 017 usa RT como forma abreviada do RQ 004, cujo título é “Registro de Treinamento”. |
| **SGQ** | Sistema de Gestão da Qualidade. | O RQ 006 escreve essa expansão (com erro de digitação no original) e associa o sistema a procedimentos e informação documentada. |
| **SINE** | Sistema Nacional de Emprego. | O PO 017 o lista como uma das fontes de recrutamento. [Serviço oficial do Ministério do Trabalho e Emprego](https://www.gov.br/pt-br/servicos/buscar-emprego-no-sistema-nacional-de-emprego-sine). |
| **SUS** | Sistema Único de Saúde. | O RQ 052 legado lista o cartão SUS entre documentos; esse item histórico não foi importado como requisito do módulo. |
| **SOLS** | Sigla citada ao lado de “Programa 5S” no RQ 006, sem expansão no formulário. | Não foi possível confirmar o significado a partir das fontes analisadas; validar com Qualidade antes de explicar ou reutilizar o termo em treinamento. |
| **5S** | Referência a um programa de organização e melhoria do ambiente de trabalho, não uma sigla alfabética. | O RQ 006 o apresenta no conteúdo de integração de Qualidade, junto de SOLS. Confirmar com Qualidade o nome e o escopo adotados atualmente. |
| **OK / NOK** | Marcações de resultado “OK” e “NOK” usadas no RQ 004 para registrar se o treinamento foi eficaz. | O formulário não expande as abreviações; no contexto da pergunta “Treinamento eficaz?”, indicam respostas positiva e negativa. |
| **TAB 01** | Código da Matriz de Competências. | Consulte a finalidade inferida na seção [Códigos documentais](#22-códigos-documentais-voigt). |
| **MP / MRQ / PT / ET** | Códigos/abreviações de tipos de documento do SGQ; o PO 017 não os expande. | São citados como exemplos de documentação de treinamento. A expansão de cada código deve ser confirmada com Qualidade antes de incluí-la em procedimentos atuais. |
| **PRÁTICO** | Nome de uma etapa/avaliação prática, não uma sigla. | No RQ 006, é o item de liberação prática após treinamento e avaliação das habilidades e atitudes exigidas para o posto. |

**Nota sobre fontes:** as expansões específicas de QAE, LNT, PAT, SGQ e os conteúdos associados a RQ foram lidos nos próprios formulários listados acima. As referências externas servem apenas para conferir expansões de termos públicos; não atualizam nem validam os formulários Voigt de 2020. O RQ 052 contém uma lista histórica de documentos pessoais, que não deve ser interpretada como checklist atual sem validação formal.

### 2.2 Códigos documentais Voigt

Esta tabela descreve os códigos que aparecem nos documentos-fonte do processo admissional e nos formulários SGQ inventariados na pasta. “Finalidade inferida” resume o que o título e o procedimento indicam; não significa que a revisão esteja vigente. Quando o documento só informa o código ou o nome do arquivo, isso está registrado para separar evidência de inferência.

| Código | Documento ou significado identificado | Finalidade no processo e base da identificação |
|---|---|---|
| **PO 017** | Procedimento Operacional — Admissão, Demissão e Treinamento. | Descreve as etapas de recrutamento e seleção, solicitação de admissão, integração, treinamento, efetivação, mudança de função, gestão de treinamentos e desligamento. Título e conteúdo confirmados no procedimento Rev. B. |
| **RQ 003** | CAPET — Controle de Aprovação e Protocolo de Entrega e Treinamento. | Controla aprovação e protocolo de entrega de documentos/informações do SGQ e treinamentos associados. Expansão e finalidade aparecem no formulário e no PO 017. |
| **RQ 004** | Registro de Treinamento (RT). | Registra tema/atividade, objetivo, carga horária, instrutor, participantes e verificação de eficácia. O PO 017 indica seu uso também para registrar eficácia do treinamento, em geral avaliada pelo menos 30 dias depois. |
| **RQ 005** | Levantamento de Necessidades de Treinamento (LNT). | Reúne necessidades anuais, específicas ou de rotina, previsão, duração, participantes, custos estimados e aprovações. Serve de entrada para preparar o PAT. |
| **RQ 006** | Treinamento Introdutório. | Registra a integração administrativa e operacional, informações de RH, Qualidade e Segurança, treinamento no posto (“on the job”), acompanhamento do Anjo da Guarda/Parceiro de Trabalho, habilidades e atitudes e liberação do item PRÁTICO. O PO 017 também o prevê para mudança de função. |
| **RQ 009** | PAT — Programa Anual de Treinamento. | O PO 017 descreve que PA 01 prepara o programa a partir dos levantamentos RQ 005, submete-o à análise/aprovação da Direção e acompanha alterações e execução. A expansão consta no nome do arquivo e no procedimento. |
| **RQ 013** | Cadastro de Fornecedores. | Código listado no inventário `SGQ/0-Em análise`; pelo título, serve ao cadastro de fornecedores. Não integra o fluxo de candidatura/admissão descrito no PO 017 e não foi usado como regra do módulo. |
| **RQ 052** | Documentos para Admissão. | Formulário legado de controle da documentação admissional. O PO 017 o relaciona à solicitação e conferência de documentos. A lista antiga não deve ser tomada como checklist atual sem validação de RH/DP e Qualidade. |
| **RQ 077** | Solicitação de Admissão. | Formaliza a necessidade de mão de obra e a abertura da vaga; registra cargo, modalidade, motivo, justificativa, horário, referência salarial e aprovações do setor e da Direção. |
| **RQ 078** | Solicitação de Demissão. | Formaliza o desligamento, motivo, aviso prévio, datas, aprovações e, no documento legado, questionário de desligamento. É parte do processo mais amplo do PO 017, mas não do fluxo de seleção de uma candidatura. |
| **RQ 079** | Questionário QAE 01 — escolaridade fundamental incompleta. | Avalia adequação/confirmação de escolaridade para o nível indicado no formulário; o mapeamento do relatório registra total de 100 pontos, corte 60 e possibilidade de decisão condicional, sujeitos à validação da revisão vigente. |
| **RQ 080** | Gestão de Treinamentos. | Planilha de acompanhamento de treinamentos por colaborador, incluindo status e total de horas. O PO 017 a cita para acompanhar registros e gestão dos treinamentos. |
| **RQ 081** | Questionário QAE 02 — escolaridade fundamental completa. | Segundo questionário de adequação/confirmação de escolaridade, para o nível indicado no nome do formulário; o relatório registra 100 pontos, corte 60 e regra condicional equivalente ao RQ 079, sujeitos à validação da revisão vigente. |
| **PA 01** | Código interno associado a Recursos Humanos no PO 017. | Atribui à área atividades de seleção, convocação, encaminhamento ao exame ocupacional, controle de documentos e administração dos treinamentos. O documento não expande as letras “PA”; não se presume que signifique um nome formal específico. |
| **PG 01** | Código interno associado ao Sistema de Gestão no PO 017. | Aparece como responsável por informações/treinamentos de Qualidade. O procedimento não expande “PG” nem define formalmente a estrutura do código. |
| **TAB 01** | Matriz de Competências. | Define requisitos da função e orienta triagem, seleção, verificação de documentos e avaliação de habilidades e atitudes. A relação “TAB 01 — Matriz de Competências” aparece expressamente no PO 017. |
| **MP / MRQ / PT / ET** | Abreviações de tipos de documento do SGQ, sem expansão encontrada no PO 017. | O procedimento as cita como exemplos de documentos usados em treinamentos/documentação do SGQ. Não foi possível inferir com segurança o nome completo de cada tipo; confirmar com Qualidade antes de expandir. |

Os códigos **RQ 003, RQ 004, RQ 005, RQ 006, RQ 009, RQ 052, RQ 077–RQ 081 e PO 017** são os relacionados diretamente ao processo seletivo, admissional e de treinamento. **RQ 013** aparece na mesma pasta SGQ, mas trata de fornecedores. A numeração não indica, por si só, ordem de execução. Os documentos SGQ consultados estão em `0-Em análise` e incluem revisões de 2020; o catálogo explica o conteúdo encontrado, não confirma a validade atual nem constitui orientação jurídica.

## 3. Decisões de projeto

### 3.1 Módulo independente e extensível

O módulo depende somente de `hr_recruitment`, que já depende de `hr`. As regras ficam em modelos próprios e extensões pequenas (`_inherit`), carregadas pelo manifesto e separadas em `models/`, `views/`, `data/`, `security/` e `tests/`. Isso mantém o core inalterado e permite atualizar/configurar o addon sem copiar a implementação nativa.

Os modelos de templates para documentos e critérios permitem alterar checklists e rubricas por dados Odoo sem codificar uma nova regra para cada vaga. As etapas continuam sendo registros padrão de recrutamento, configurados por um administrador. O addon fornece travas selecionáveis por etapa e não cria nem renomeia registros Kanban; a ordem e o mapeamento abaixo precisam ser conferidos com RH.

### 3.2 Requisição e aprovação RQ 077

`voigt.recruitment.request` armazena os dados essenciais da solicitação, número sequencial, empresa, departamento, cargo, motivo, modalidade, justificativa, quantidade, horário e referência salarial. As ações registram separadamente a aprovação do responsável pelo setor e da diretoria com usuário e horário. Usuários regulares não podem aprovar a própria solicitação nem repetir a aprovação nas duas etapas; quando o departamento possui gestor cadastrado, a aprovação do setor deve ser feita por esse gestor ou pelo grupo Voigt autorizado. Para habilitar o teste ponta a ponta com o usuário Administrator, `base.group_system` pode executar ambas as ações e aprovar o próprio registro; cada ação ainda grava usuário e horário. Essa exceção de administrador é ampla e não deve substituir a separação de funções no processo real.

O campo **Cargo solicitado** é uma relação com `hr.job`, filtrada por vaga ativa, departamento e empresa. A pessoa pode selecionar uma posição existente ou usar **Criar e editar…** para abrir o formulário nativo de cargo com empresa, departamento e RQ como valores padrão; a posição criada não é publicada automaticamente. Ao salvar a relação, o módulo sincroniza `hr.job.voigt_request_id`, usado pela validação da etapa de proposta. A validação do servidor impede cargos inativos, de outro departamento/empresa ou já ligados a outra RQ, e o envio para aprovação exige que um cargo esteja selecionado. Alterar a seleção em uma RQ aprovada reabre a requisição e limpa as aprovações anteriores.

Por compatibilidade, o campo textual `job_title` antigo foi preservado como instantâneo legado. Solicitações já existentes mantêm o texto sem migração destrutiva; seus rascunhos precisam selecionar uma vaga para o novo fluxo, e uma RQ aprovada que receba essa associação após o upgrade volta a Rascunho para passar novamente pelas aprovações. A criação da vaga permanece uma ação explícita do usuário para que RH confira os dados e não haja publicação automática.

### 3.3 Perfil de vaga e avaliação

`hr.job.voigt_profile` diferencia Administrativo, Produção - Rebarbação, Produção - Moldagem, Mecânico de Manutenção e Outro. Para avaliação técnica, critérios do perfil mecânico são gerados de templates com os tópicos observados no roteiro da função. Os critérios de produção distinguem Rebarbação e Moldagem. A experiência prévia com lixadeira está marcada como diferencial, não eliminatório, conforme a descrição da vaga.

As avaliações RH, técnica, diretoria, QAE 01/02, avaliação organizacional e experiência ficam em `voigt.applicant.assessment`. QAE 01 e QAE 02 recebem a revisão Rev. B e corte inicial 60/100. O total é registrado pelo avaliador: o addon não tenta corrigir automaticamente respostas abertas ou interpretar a qualidade de respostas discursivas. Recalcular uma nota após edição a devolve a pendente. A liberação condicional exige motivo e grupo Voigt autorizado; usuários regulares não podem aprovar a própria avaliação, enquanto administradores `base.group_system` podem fazê-lo para exercício de ponta a ponta.

### 3.4 Checklist e passagem de fase

O RQ 052 foi transformado em templates de checklist, associados automaticamente quando a candidatura é criada. O conjunto inicial limita-se a CPF, identificação, endereço, comprovação escolar quando necessária para a vaga e qualificação técnica como item opcional no perfil mecânico. Itens adicionais podem ser configurados pela área responsável.

Essa seleção conservadora evita pré-carregar solicitações antigas de dados de saúde, SUS, votação, raça/etnia, antecedentes e informações familiares sem comprovação da necessidade atual. O sistema registra estado, responsável e horário de verificação. Dispensar um item exige justificativa; itens verificados/dispensados não podem ser apagados. O grupo de recrutamento Voigt Manager tem acesso ao checklist e seus anexos.

As travas disponíveis cobrem entrevista RH, entrevista técnica, duas entrevistas da diretoria por avaliadores diferentes para usuários regulares, avaliação organizacional, aptidão ocupacional, checklist admissional e aprovação final da RQ 077 com checklist e aptidão. Um administrador do sistema (`base.group_system`) pode aprovar e avançar a entrevista da diretoria com um único avaliador, como exceção administrativa. Cada trava é verificada ao sair da fase configurada; se o usuário pular fases, as travas intermediárias também são verificadas. As validações ficam no servidor, não somente na interface Kanban.

### 3.5 Aptidão ocupacional e proteção de dados

Foi criado o grupo `Voigt Occupational Health` e um modelo separado (`voigt.occupational.assessment`) para registrar a solicitação e a conclusão. A equipe de saúde não recebe ACL de leitura de `hr.applicant`: vê somente nome, vaga e dados de auditoria expostos no modelo restrito de aptidão. O recrutamento acessa o resultado agregado no candidato como `Não solicitado`, `Pendente`, `Apto` ou `Inapto`; não há campos para diagnóstico ou prontuário. O resultado é gravado por ações autorizadas e mantém responsável/data. As etapas de admissão/proposta exigem `Apto`. A interface orienta expressamente a não incluir informação clínica.

As descrições antigas incluem idade, estado civil, filhos, moradia, barba e uso de óculos. Esses dados não foram adicionados como filtros nem como campos de avaliação. Restrições ocupacionais e adequações devem ser definidas por RH e profissionais de Segurança/Saúde do Trabalho para cada posto, com análise de acessibilidade e da legislação aplicável.

### 3.6 Integração RQ 006 e critérios de função

O botão **Aceitar proposta e contratar** usa a criação nativa do Odoo para gerar e vincular o empregado e conduz a candidatura a uma etapa **Integração / acompanhamento (RQ 006)** contratada. Se não houver uma etapa compatível para a vaga, o addon cria uma específica durante o aceite; se houver exatamente uma, reutiliza-a. Se houver duplicidade, interrompe a ação para revisão administrativa. Nessa etapa, o addon cria o registro `voigt.onboarding` ligado ao empregado; a criação direta de RQ 006 sem empregado é bloqueada. O empregado passa a ser o registro mantido no app Funcionários durante o treinamento. Contrato, remuneração e folha dependem dos apps e configurações correspondentes; este addon não calcula salário nem executa folha. A recusa segue um fluxo separado: motivo formal, banco de talentos, candidatura recusada/arquivada e nenhum empregado/RQ 006.

O formulário de integração usa o título **Integração RQ 006 - nome do candidato**. Esse rótulo é atualizado junto com o nome apresentado na candidatura e identifica o registro na barra superior e no breadcrumb; o nome técnico do modelo e o identificador numérico permanecem apenas como referências internas.

Para Rebarbação/Moldagem, a liberação prática requer área compatível com o perfil, treinamento da tarefa do posto e conferência de EPIs. Para Mecânico, exige registro do treinamento aplicável aos equipamentos/rotinas da função. Os treinamentos administrativos, de Qualidade, Segurança, operação, informação documentada e responsável operacional são requisitos gerais para liberar o item PRÁTICO.

O módulo gera as 9 linhas de habilidades e 10 de atitudes do RQ 006 com escala 0, 1, 3 ou 5. **Efetivar** e **Acompanhar/adequar** exigem todas as linhas avaliadas e gravam responsável e horário. Para não efetivar, **Solicitar desligamento (RQ 078)** abre solicitação com justificativa e dados de aviso/data. Ela exige aprovações distintas de diretoria e RH/DP; depois de aprovada, **Registrar no Odoo** abre a tela nativa de fim de colaboração, preenchida com motivo, data e justificativa. A integração só recebe estado **Encerrado** depois que o registro nativo de desligamento for aplicado. Esse caminho não substitui análises, cálculos, comunicações ou obrigações legais do RH/DP.

**Divergência documental:** PO 017 Rev. B orienta avaliar após uma semana completa; RQ 006 Rev. A indica prazo de 15 a 30 dias. Como os documentos disponíveis não resolvem qual revisão prevalece, o sistema usa 15 dias por ser o valor inicial mais próximo indicado pelo formulário RQ 006 e permite ajuste pelo responsável. A data de avaliação e o acompanhamento intermediário de 30 dias são sincronizados com eventos de dia inteiro no Calendário. Ambos recebem lembrete interno um dia antes, destinado ao **Responsável pelo acompanhamento** informado no RQ 006. Use **Abrir no Calendário** para consultar ou reagendar; ao editar a data no evento, o RQ 006 acompanha a mudança, e ao apagar uma data do RQ 006 o evento correspondente também é removido. A atualização `20.0.1.1.53` cria compromissos para integrações já existentes, atribuindo-os ao usuário associado ao recrutador da candidatura ou, se não houver, ao usuário que criou o registro. Esses avisos são controles operacionais internos; não representam prazos legais nem substituem a conferência do contrato de experiência e orientação de RH/DP. O art. 445, parágrafo único, da CLT define o limite máximo do contrato de experiência em 90 dias, mas não fixa essas datas de avaliação do RQ 006. RH/Qualidade deve confirmar o prazo aprovado antes do piloto ([texto oficial da CLT](https://www.planalto.gov.br/ccivil_03/decreto-lei/del5452compilado.htm#art445)).

### 3.7 Matriz de competências por posição

Foram adicionados `voigt.job.competency.template` (modelo reutilizável por perfil) e `voigt.job.competency` (linhas próprias da posição). Cada linha armazena categoria, descrição, nível esperado e documento de origem. A matriz fica no formulário da vaga e aparece em aba somente leitura na candidatura. O recrutador consulta as expectativas do cargo; RH/Voigt Manager edita modelos e exceções por vaga. Não foi encontrado um arquivo vigente identificado como **TAB 01/Matriz de Competências**. Por isso, os registros iniciais resumem somente conteúdo explícito das descrições e fichas citadas na seção 2, usam referências rastreáveis e precisam ser revisados antes de virarem critérios seletivos formais.

Na instalação e na migração `20.0.1.1.4`, o addon semeia posições existentes de forma conservadora. Identifica Auxiliar de Produção apenas quando o departamento indica Moldagem ou Rebarbação/Acabamento e identifica Mecânico de Manutenção pelo nome compatível. Vagas com matriz existente nunca recebem duplicatas nem sobrescrita. Quando o perfil é alterado em uma vaga vazia, as linhas ativas do modelo são copiadas. Alterar um modelo não altera posições já instanciadas. Casos ambíguos, por exemplo Auxiliar de Produção na Macharia, exigem confirmação manual do RH.

Na aba **Processo Voigt** da candidatura, os grupos seguem esta ordem operacional: **Avaliações do processo seletivo**, **Aptidão ocupacional**, **Checklist de admissão**, **Decisão da proposta** e **Integração**. A aptidão aparece logo após as entrevistas para acompanhar a etapa de exame antes da conferência documental. A lista de avaliações usa um grupo de coluna única para ocupar toda a largura disponível; as seis colunas de dados têm a mesma largura mínima em pixels e o Odoo distribui o espaço do navegador entre elas. Tipo de avaliação, avaliador, revisão e resultado usam a classe nativa de texto de lista para quebrar conteúdo em linhas, reduzindo truncamentos e rolagem horizontal. A relação usa `nolabel="1"`, pois o título do grupo já identifica o conteúdo. Para abrir um registro, a lista usa o controle nativo de abertura de formulário do Odoo. Esse controle salva a candidatura e as linhas editadas antes de abrir a avaliação, preservando as validações e evitando uma ação de servidor sobre uma linha ainda não gravada. A lista continua editável e a largura, quebra de texto e ordem das seções são verificadas na arquitetura resolvida por teste. A revisão `20.0.1.1.11` abre um assistente de justificativa condicional e restringe a pontuação numérica às avaliações QAE. Entrevistas usam parecer e critérios, evitando sugerir um cálculo que não se aplica. A versão `20.0.1.1.12` acrescenta no cabeçalho da candidatura os resultados calculados e somente leitura das avaliações RH e técnica; as propriedades dinâmicas antigas com esses rótulos são ocultadas sem afetar as demais propriedades. Essa versão também posiciona **Detalhes** depois de **Matriz de Competências** e antes de **Nota**. A revisão `20.0.1.1.10` corrige também o nome do registro da avaliação: como o modelo não tinha um campo de identificação, o cabeçalho mostrava `voigt.applicant.assessment,<id>`. A implementação de `_compute_display_name` exibe agora `Tipo da avaliação - Nome da candidatura`, atualizando o título quando o tipo ou nome da candidatura mudar. Essa é a extensão prevista pelo ORM para personalizar o nome exibido do registro. Consulte [arquitetura de views do Odoo 20](https://www.odoo.com/documentation/20.0/developer/reference/user_interface/view_architectures.html), [API ORM do Odoo 20](https://www.odoo.com/documentation/20.0/pt_BR/developer/reference/backend/orm.html) e [Calendário do Odoo](https://www.odoo.com/documentation/20.0/applications/productivity/calendar.html).

## 4. Arquivos principais

- `addons/voigt_hr_recruitment/README.md`: objetivo do addon, compatibilidade, instalação, configuração e tutorial operacional em português.
- `__manifest__.py`: dependência, versão, arquivos carregados e licença. Inclui descrição curta explícita para o Apps, evitando que o Odoo use o README Markdown como descrição reStructuredText do módulo.
- `models/voigt_recruitment_request.py`: RQ 077, seleção de cargo por departamento/empresa, atalho seguro para criar vaga, vínculo reverso com `hr.job`, etapas de aprovação, histórico e reabertura após alteração material.
- `models/voigt_applicant_assessment.py` e `models/voigt_applicant_assessment_criterion.py`: avaliações, QAE, decisões autorizadas e critérios por posição.
- `models/voigt_applicant_document.py` e `models/voigt_applicant_document_template.py`: checklist, evidências, verificação e dispensa com justificativa.
- `models/voigt_onboarding.py`, `models/voigt_onboarding_skill.py` e `models/voigt_onboarding_skill_template.py`: RQ 006, treinamento, critérios, liberação prática e decisão final.
- `models/hr_job.py`, `models/hr_recruitment_stage.py` e `models/hr_applicant.py`: extensões e travas de transição do recrutamento nativo.
- `models/voigt_job_competency.py`: modelos por perfil, linhas CRUD por vaga e cópia do modelo para posição vazia.
- `hooks.py` e `upgrades/20.0.1.1.4/post-migrate.py`: inferência conservadora e semeadura de posições existentes.
- `data/recruitment_data.xml` e `data/recruitment_templates.xml`: sequência RQ 077 e templates iniciais baseados nos documentos.
- `data/job_competency_templates.xml`: matrizes iniciais resumidas para Auxiliar de Produção e Mecânico.
- `i18n/voigt_hr_recruitment.pot` e `i18n/pt_BR.po`: catálogo extraído pelo exportador Odoo e traduções dos termos ingleses do addon para português do Brasil.
- `security/`: grupo funcional, permissão mínima por modelo e domínios por empresa.
- `views/`: formulários, listas e menus do processo, campos na vaga/candidato/etapa e templates editáveis.
- `tests/test_voigt_recruitment.py`: testes de regras de fluxo e validações.

## 5. Testes e execução local

### 5.1 Escopo da suíte automatizada

Os testes usam `BaseCommon` do Odoo, ficam importados em `tests/__init__.py` e são executáveis pela infraestrutura `TransactionCase` do Odoo. Foram exercitados:

- **Solicitação e vaga:** criação, aprovação em duas etapas, alteração que invalida aprovações anteriores, bloqueio de escrita direta de estado, seleção de vaga por empresa/departamento, campos obrigatórios de substituição e associação RQ 077–vaga.
- **Candidatura e travas de etapa:** fluxo ponta a ponta, decisões de aderência à matriz, avaliação RH/técnica/diretoria/organizacional, aptidão, requisitos das etapas intermediárias, preservação da etapa ao rejeitar uma transição e avanço automático quando os requisitos são concluídos.
- **Avaliações:** corte QAE, aprovação condicional e justificativa, inferência do tipo sugerido pela etapa, datas e sincronização com Calendário, abertura da ficha a partir da linha e títulos amigáveis.
- **Checklist e contratação:** criação dos itens por perfil, recebimento/verificação/dispensa, avanço depois do último item obrigatório, bloqueios de proposta, aceite transacional, recusa terminal e envio ao banco de talentos.
- **RQ 006 e RQ 078:** criação única de integração, vínculo com candidato/empregado, requisitos de treinamento e liberação PRÁTICO, avaliação final, aprovações de desligamento e eventos de acompanhamento.
- **Interface e acesso:** matrizes de competências, abas e campos visíveis por grupo, resumo dos resultados, ordem e largura das listas, controles de abertura/exclusão e regras de controle de acesso que distinguem recrutamento, Voigt Manager e Saúde Ocupacional.

### 5.2 Como executar na instância local

Para rodar os testes, use o runner da configuração `.idea/runConfigurations/Voigt_Odoo_IDE.xml` ou o CLI Odoo com a mesma configuração local. Nesta revisão, o runner interativo já estava ativo, então os testes foram executados por `odoo-bin` no banco descartável `voigt_hr_recruitment_test2`:

```bash
export LD_LIBRARY_PATH="$PWD/local-infra/.local/native/current/usr/lib/x86_64-linux-gnu:$PWD/local-infra/.local/native/current/usr/lib"
export PGHOST=127.0.0.1 PGPORT=15432 PGUSER=odoo \
  PGPASSFILE="$PWD/local-infra/.pgpass" \
  ODOO_RC="$PWD/local-infra/.local/ide-odoo.conf" PYTHONPATH="$PWD"
./.venv/bin/python odoo-bin -c "$ODOO_RC" -d voigt_hr_recruitment_test2 \
  --load-language=pt_BR --update=voigt_hr_recruitment \
  --test-enable --test-tags /voigt_hr_recruitment --stop-after-init --http-port=8071
```

### 5.3 Histórico de alterações e validações (changelog)

Este changelog resume a evolução registrada no relatório e no histórico Git do addon. Os identificadores entre parênteses são commits locais que ajudam a localizar as alterações. Os números de testes abaixo são resultados registrados nas respectivas revisões; não indicam uma nova execução nesta edição do relatório.

#### 24 de novembro a 1º de dezembro de 2026 — base do módulo e configuração de vagas

- **`20.0.1.0.0` — criação do addon e preparação do fluxo:** estrutura inicial de requisições, avaliações, gates, checklist, aptidão ocupacional, integração RQ 006, segurança e menus; traduções iniciais `pt_BR`; exceções de administrador para percorrer o fluxo de demonstração. Também foram documentados os caminhos de navegação, vínculo de RQ com vaga e criação/consulta de candidaturas (`30ae9e4e232`, `6abeb397849`, `664381b61e5`, `d8304f7928f`, `d259cacdd90`, `ee287bb4a8a`).
- **`20.0.1.1.0` a `20.0.1.1.4` — vínculo de RQ 077, vagas e competências:** o campo Cargo solicitado passou a selecionar uma vaga relacionada, filtrada por empresa e departamento; o formulário da vaga ganhou aba própria para dados Voigt; os campos nativos da vaga passaram a receber os dados da RQ; e foram introduzidas matrizes de competências por perfil/vaga, semeadura conservadora de vagas existentes e migração idempotente (`9798bab658b`, `51199a5fdb0`, `ff2cea3face`, `b7bc70cebf1`).
- **Validações iniciais registradas:** a primeira suíte reportou 16 testes sem falhas ou erros. Em 1º de dezembro, uma revalidação com RQ 077 e formulário da vaga reportou 29 testes sem falhas ou erros; a atualização `.1.4` carregou modelos, templates, permissões, menus e views e executou a migração da matriz.

#### 1º e 2 de dezembro de 2026 — avaliações, calendário e gates

- **`20.0.1.1.5` a `20.0.1.1.17` — consolidação do formulário da candidatura:** foram adicionados testes e ajustes das avaliações; abertura do formulário completo a partir da linha; criação e sincronização de reuniões no Calendário; nomes de registro amigáveis; assistente de aprovação condicional; resumos de RH e técnica; organização e dimensionamento das tabelas de avaliação e checklist; correção do momento de validação dos gates; traduções das mensagens; e salvamento imediato da etapa selecionada (`af8bf6cd4f5`, `cfd951f8ee9`, `6f04b52996b`, `a83dc051233`, `3c68b832de2`, `75ba545c8be`, `967beee039f`, `9c0f63e63dc`, `230d74d8560`, `847bc2d7d12`, `2bd7c3d5a3e`, `645c1b613a7`).
- **Resultados de testes registrados nessa fase:** `.1.5` e `.1.6` — 34 testes cada; `.1.8` — 35 testes; `.1.17` — 47 testes posteriores (49 no total das estatísticas, incluindo testes de instalação), sem falhas ou erros. A validação `.1.17` usou a base descartável `voigt_hr_recruitment_test2`, PostgreSQL local em `127.0.0.1:15432` e porta HTTP `8071`; a base persistente `odoo` não foi usada.
- **`20.0.1.1.18` a `20.0.1.1.22` — documentos, integração e decisões finais:** foram reorganizadas as telas de aptidão e integração; acrescentada a ação de registrar recebimento de documentos; criado o fluxo RQ 078 de desligamento com aprovações; e criada a decisão de proposta, com aceite transacional que cria o empregado e a integração ou recusa que encerra a candidatura e envia o perfil ao banco de talentos (`b2582571642`, `4aa370fba6e`, `429107a940a`, `ac43bdf6b3b`, `847ddac30de`). A versão `.1.22` registrou 59 testes posteriores, sem falhas ou erros, em banco temporário `voigt_ide_tests`.

#### 3 e 4 de dezembro de 2026 — aderência à matriz e resumo da candidatura

- **`20.0.1.1.23` a `20.0.1.1.28` — gate de triagem e resultados resumidos:** a triagem passou a exigir decisão de aderência à matriz; exceção exige justificativa e decisões pendentes ou negativas impedem o avanço. A ausência de linhas na matriz passou a preencher a decisão padrão “Atende aos requisitos avaliados”, preservando decisões explícitas. O seletor ganhou controle próprio e correção de restauração após uma tentativa de avanço bloqueada. Foram acrescentados os resumos de QAE e conferência documental, em ordem definida e somente leitura, e os rótulos da matriz foram fixados em português (`640e7d49078`, `387c2f04e66`, `62343b3a9cf`).
- **Resultados registrados:** `.1.23` — 64 testes; `.1.24` — 68; `.1.25` — 71; `.1.26` — 72; `.1.27` — 73 testes de backend e 2 testes HOOT, com 5 asserções aprovadas; `.1.28` — 75 testes posteriores. Os resultados reportados não tiveram falhas ou erros. Na validação manual `.1.25`, o seletor de aderência permaneceu acessível ao alternar entre abas e a escolha persistiu após recarga; na `.1.26`, os cabeçalhos da matriz foram conferidos em português; na `.1.28`, a candidatura fictícia 660 mostrou os cinco resumos na ordem definida.
- **`20.0.1.1.29` e `.1.30` — layout do mural de mensagens em telas largas:** a primeira tentativa não resolveu a composição horizontal do formulário; a `.1.30` posicionou o mural de mensagens (chatter) abaixo do formulário somente nas telas dos modelos Voigt, preservando o comportamento dos demais modelos e os controles nativos de mensagem, nota, anexo e atividade (`33f99027d6f`). A revisão registrou 76 testes posteriores sem falhas ou erros e conferência visual em monitor de 2.480 px.

#### 4 de dezembro de 2026 — recuperação de gates e usabilidade das avaliações

- **`20.0.1.1.31` a `.1.35` — persistência e apresentação das avaliações:** após uma trava rejeitar a troca de etapa, a interface passou a restaurar e salvar a etapa anterior automaticamente; a criação inline recebeu tipo sugerido pela trava atual; o botão **Visualização** passou a usar a abertura nativa, salvando antes a candidatura; e a lista reservou espaço no cabeçalho para que Visualização e lixeira não se sobreponham (`d5ecfcf5868`, `70724ae635f`, `44334213584`, `ff2628f46b3`, `4f1b405d3b7`). As validações registradas foram: `.1.31` — 76 testes do addon e 6 testes de interface web; `.1.32` a `.1.35` — 77 testes do addon e 6 testes de interface web, sem falhas ou erros.

#### 7 de dezembro de 2026 — campos da candidatura e avanço automático

- **`20.0.1.1.36` a `.1.39` — simplificação do cabeçalho:** os campos padrão Recrutador, Avaliação e Marcadores foram ocultados somente no formulário Voigt; Entrevistadores permaneceu disponível; Departamento foi exibido acima de Cargo; e a ordem dos resumos colocou Conferência documental antes do resultado QAE (`c18265a4059`, `eed6ac16afa`, `4bdd534712b`). As revisões `.1.36` e `.1.37` registraram 78 testes; `.1.38` e `.1.39`, 79, sem falhas ou erros.
- **`20.0.1.1.40` a `.1.44` — progressão após resultados e documentos:** marcar uma avaliação correspondente como Apto tenta avançar a candidatura, sem ignorar gates. Na diretoria, usuários regulares precisam de duas aprovações de pessoas distintas; administrador de sistema pode avançar com uma. Se a passagem for bloqueada, a avaliação volta a Pendente. A aptidão ocupacional Apto e as ações do checklist também tentam avançar nas etapas previstas; a conferência final continua exigindo RQ 077 aprovada, aptidão Apto e checklist completo. A documentação também esclareceu que o RQ 006 é criado quando o candidato é contratado (`f9ab1e03d31`, `959b444aed9`, `7eefb362625`, `63f40889417`). Resultados registrados: `.1.41` — 83; `.1.43` — 86; `.1.44` — 87 testes posteriores, sem falhas ou erros.

#### 8 de dezembro de 2026 — decisão da proposta e contratação

- **`20.0.1.1.45` a `.1.50` — seção dedicada e transições protegidas:** as ações de aceite/recusa foram movidas para **Decisão da proposta** e sua visibilidade passou a ser calculada no servidor; a etapa de proposta ficou imutável por alteração manual enquanto a decisão estiver pendente; a recusa passou a ser terminal; e o seletor do banco de talentos foi corrigido para filtrar os bancos elegíveis (`eb75e64c730`, `8c7fe304ca1`, `105f52ba3e1`). Os testes registrados foram `.1.45` — 87; `.1.46` — 88; `.1.48` — 88; `.1.50` — 89 testes posteriores, sem falhas ou erros. Na recusa, uma nova seleção exige uma nova candidatura.
- **`20.0.1.1.51` e `.1.52` — uma única etapa RQ 006:** o aceite deixou de criar uma etapa contratada por vaga. A `.1.52` consolidou as etapas de integração contratadas existentes e moveu para a etapa global compartilhada as candidaturas elegíveis, mantendo vínculo com empregado e integração. Novos aceites reutilizam essa etapa única (`2e70e170265`, `66d6b01c79c`).
- **`20.0.1.1.53` e `.1.54` — lembretes e identificação da integração:** a atualização cria eventos de Calendário para as datas de avaliação e acompanhamento já existentes, com lembrete interno um dia antes. Na migração, o responsável é escolhido entre o usuário interno do recrutador da candidatura, o criador da integração ou, como último recurso, o administrador. As datas e os eventos são sincronizados nos dois sentidos. Os formulários de integração passaram a exibir o título **Integração RQ 006 - nome do candidato** em vez da identificação técnica (`b3a5756b720`). O commit acrescentou testes para os eventos, sincronização e títulos; não há neste relatório contagem de execução dessa revisão.

**Observação sobre o ambiente de testes:** durante a execução histórica foram registrados avisos de dependências de desenvolvimento `pdfminer.six` e `markdown2` ausentes; eles não impediram a instalação ou os testes do addon. A conferência manual da versão `.1.25` no navegador usou uma candidatura fictícia. Esses registros descrevem o ambiente de validação e não são requisitos de execução do módulo.

### 5.4 Internacionalização e idioma pt_BR

O screenshot apresentado mostrou cabeçalhos nativos das solicitações (“Name”, “Job Title”, “Department”, “Employment Type”, “Requester” e “State”) em inglês. O problema é resolvido pela camada de tradução padrão do Odoo: os rótulos originais dos campos e as mensagens continuam no idioma-fonte do código, e os correspondentes em português do Brasil são fornecidos em `i18n/pt_BR.po`. O arquivo `i18n/voigt_hr_recruitment.pot` foi exportado pelo comando oficial `odoo-bin i18n export` da base Odoo 20 local, cobrindo os termos extraídos de modelos, dados e views.

Para a tradução ser exibida, o idioma Português (Brasil) precisa estar instalado e selecionado na preferência de idioma do usuário que acessa o Odoo. As traduções de módulo são carregadas na instalação/atualização quando o idioma está instalado; por isso o guia inclui instalação do idioma, definição da preferência individual e upgrade do addon. A internacionalização não altera o idioma dos usuários nem força o idioma de toda a base.

Validação feita: ativação de `pt_BR` na base descartável `voigt_hr_recruitment_test2`, carregamento do arquivo pelo comando `i18n loadlang` e inspeção de metadados `fields_get` no ORM com contexto `lang=pt_BR`. Os seis campos visíveis na captura de tela foram retornados como `Nome`, `Cargo solicitado`, `Departamento`, `Tipo de contratação`, `Solicitante` e `Estado`. Também foram conferidos `Perfil do processo Voigt` no `hr.job`, `Aptidão ocupacional Voigt` no `hr.applicant`, nome, resumo e descrição do módulo em **Apps**. Nesta alteração, o novo campo relacional e suas mensagens foram extraídos novamente com `odoo-bin i18n export`; as mensagens novas foram traduzidas em `pt_BR.po`. O `.po` inclui mensagens de modelo, campos, menus e ações; entradas que já são originalmente portuguesas mantêm o texto fonte e podem ter `msgstr` vazio, comportamento normal de gettext/Odoo. A instalação/atualização do módulo também atualiza as traduções dos idiomas instalados conforme a documentação.

Não foi possível usar um Web Inspector da integração IntelliJ disponível nesta sessão: a ferramenta IDE exposta não publicou comandos de navegador/inspeção. O runner local já estava ativo e o banco estava disponível; foi utilizado o ORM Odoo diretamente para confirmar a tradução dos rótulos reportados. A interface web ainda depende de selecionar um banco e autenticar um usuário cuja preferência seja pt_BR.

## 6. Referências usadas na implementação

As referências abaixo foram usadas para extrair o fluxo, definir os requisitos funcionais, entender a plataforma Odoo 20.0 e conferir as convenções de módulo, segurança, testes e implantação. Os documentos corporativos têm revisões e datas diferentes; sua citação registra o material analisado, não confirma vigência.

### 6.1 Fontes Voigt do processo admissional

As fontes estão na pasta [0-PROCESSO_ADMISSIONAL](https://drive.google.com/drive/folders/1KGn9FOOWFUX3dC_PkdashI38_bm5-3Hy) dentro de [ArtefatosVoigt](https://drive.google.com/drive/folders/1xG_JtIWF0sVT45TMwliULYxTrGiJBh_a). Para acesso direto no ambiente local, os nomes correspondem à pasta `/home/fernandoavanzo/Voigt/documents/ArtefatosVoigt/0-PROCESSO_ADMISSIONAL/`.

- **PO 017 - Admissão, Demissão e Treinamento - Voigt Rev. B, 28/10/2020**, em [`SGQ/0-Em análise/PO 017 - Admissão, Demissão e Treinamento - Voigt Rev B 28Out2020 OK.xls`](</home/fernandoavanzo/Voigt/documents/ArtefatosVoigt/0-PROCESSO_ADMISSIONAL/SGQ/0-Em análise/PO 017 - Admissão, Demissão e Treinamento - Voigt Rev B 28Out2020 OK.xls>): sequência do processo, papéis, registros de recrutamento, aptidão, socialização, acompanhamento e contratação.
- **RQ 077 - Solicitação de Admissão - Voigt Rev. A, 29/10/2020**, em [`SGQ/0-Em análise/RQ 077 - Solicitação de Admissão - Voigt - Rev A 29Out2020 OK.xlsx`](</home/fernandoavanzo/Voigt/documents/ArtefatosVoigt/0-PROCESSO_ADMISSIONAL/SGQ/0-Em análise/RQ 077 - Solicitação de Admissão - Voigt - Rev A 29Out2020 OK.xlsx>): abertura de vaga, justificativa, tipo, motivo, horário, referência salarial e aprovações.
- **RQ 052 - Documentos para Admissão - Voigt Rev. B, 29/10/2020**, em [`SGQ/0-Em análise/RQ 052 - Documentos para Admissão - Voigt Rev B 29Out2020.xlsx`](</home/fernandoavanzo/Voigt/documents/ArtefatosVoigt/0-PROCESSO_ADMISSIONAL/SGQ/0-Em análise/RQ 052 - Documentos para Admissão - Voigt Rev B 29Out2020.xlsx>): categorias de documentos e conferência admissional; os templates digitais iniciais foram reduzidos deliberadamente por minimização de dados.
- **RQ 079 - Questionário QAE 01 - Voigt Rev. B, 28/10/2020**, em [`SGQ/0-Em análise/RQ 079 - Questionário QAE 01 - Voigt Rev B 28Out2020 OK.xlsx`](</home/fernandoavanzo/Voigt/documents/ArtefatosVoigt/0-PROCESSO_ADMISSIONAL/SGQ/0-Em análise/RQ 079 - Questionário QAE 01 - Voigt Rev B 28Out2020 OK.xlsx>): pontuação, total, corte e resultado condicional considerados na implementação.
- **RQ 081 - Questionário QAE 02 - Voigt Rev. B, 29/10/2020**, em [`SGQ/0-Em análise/RQ 081 - Questionário QAE 02 - Voigt Rev B 29Out2020 OK.xls`](</home/fernandoavanzo/Voigt/documents/ArtefatosVoigt/0-PROCESSO_ADMISSIONAL/SGQ/0-Em análise/RQ 081 - Questionário QAE 02 - Voigt Rev B 29Out2020 OK.xls>): rubrica da segunda faixa de escolaridade e regra de resultado.
- **RQ 006 - Treinamento Introdutório - Voigt Rev. A, 07/07/2020**, em [`SGQ/0-Em análise/RQ 006 - Treinamento Introdutório - Voigt - Rev A 07Jul20 OK.xlsx`](</home/fernandoavanzo/Voigt/documents/ArtefatosVoigt/0-PROCESSO_ADMISSIONAL/SGQ/0-Em análise/RQ 006 - Treinamento Introdutório - Voigt - Rev A 07Jul20 OK.xlsx>): treinamentos, líder/Anjo da Guarda, 9 habilidades, 10 atitudes, escala 0/1/3/5 e item PRÁTICO.
- **08-01-26 Vaga auxiliar de produção - atualizado.docx**, em [`Processos Seletivos/Descrição da vaga/08-01-26 Vaga auxiliar de produção - atualizado.docx`](</home/fernandoavanzo/Voigt/documents/ArtefatosVoigt/0-PROCESSO_ADMISSIONAL/Processos Seletivos/Descrição da vaga/08-01-26 Vaga auxiliar de produção - atualizado.docx>): atividades de Rebarbação e Moldagem, condições do posto e experiência com lixadeira como diferencial, não pré-requisito eliminatório.
- **Vaga auxiliar de produção REV 07-2026 - Moldagem.docx**, em `Processos Seletivos/Grupo Guia RH/Auxiliar de produção/`: atividades da Moldagem, requisitos de experiência, jornada e EPI indicados nesse documento.
- **Vaga mecânico de manutenção 10-2026.docx**, em `Processos Seletivos/PG/Produção/Mecânico/2026/`: tarefas preventivas/corretivas, conhecimentos solicitados e escala de conhecimento de 0 a 3.
- **Cargo aux. de prod. Habilidades e Atitudes.pdf** e **Habilidades e Atitudes.pdf** (Mecânico), em `Processos Seletivos/PG/Produção/{Auxiliar de Produção,Mecânico}/2023/`: habilidades e atitudes usadas como referência comportamental inicial.
- **Perfil da vaga mecânico de manutenção.docx** em `Processos Seletivos/PG/Produção/Mecânico/`, **Vaga mecânico de manutenção 10-2026.docx** em `Processos Seletivos/PG/Produção/Mecânico/2026/` e **Roteiro entrevista para mecânico.docx** em `Processos Seletivos/Grupo Guia RH/Mecânico/`: tópicos de avaliação técnica geral de manutenção usados para criar critérios editáveis por perfil.
- **01-2022 Roteiro para entrevista REV.docx** em `Processos Seletivos/Seleção RH Interno/` e descrições **Rebarbação completo.docx** / **Moldagem completo.docx** em `Processos Seletivos/HR - produção/` e `Processos Seletivos/Imediatta/Produção/Moldagem/`: contexto para etapas e requisitos de entrevistas. Perguntas pessoais antigas não foram transplantadas ao addon.
- **Relatório de aderência e plano funcional anterior**, [relatorio_recrutamento_voigt_odoo.md](/home/fernandoavanzo/Projects/Kezpo/voigt-erp-by-odoo/doc/voigt/relatorio_recrutamento_voigt_odoo.md): análise do Odoo nativo, lacunas do fluxo Voigt, riscos de dados e proposta de addon. Foi usado como insumo, atualizado pelo código efetivamente entregue neste relatório.

A pasta contém também documentos históricos de funcionários, versões antigas/obsoletas, planilhas de controle, propostas de fornecedores e material de divulgação. Esses arquivos foram reconhecidos como contexto do acervo, mas dados pessoais e informações de candidatos/empregados não foram copiados ao código, templates, banco de teste ou relatório. A lista acima delimita os documentos de processo e perfil efetivamente usados como base das regras; não constitui inventário arquivístico integral da pasta.

### 6.2 Código do Odoo e documentação técnica oficial

- [Odoo 20 - documentação de Apps e módulos](https://www.odoo.com/documentation/20.0/applications/general/apps_modules.html): atualizar a lista de Apps, instalar, atualizar e desinstalar módulos; observado o filtro “Extra” para localizar módulos que não são Apps principais.
- [Odoo 20 - criação de módulos no Odoo.sh](https://www.odoo.com/documentation/20.0/administration/odoo_sh/create_module.html) e [implantação de módulos no Odoo.sh](https://www.odoo.com/documentation/20.0/developer/howtos/website_themes/going_live.html): estrutura e distribuição de addons customizados. O guia deste relatório também oferece alternativa self-hosted; este módulo Python não pode ser instalado diretamente no Odoo Online, que não aceita módulos customizados com Python ([limite documentado para Odoo.sh/Odoo Online](https://www.odoo.com/documentation/20.0/administration/odoo_sh/getting_started/create.html)).
- [Odoo 20 - manifesto de módulo](https://www.odoo.com/documentation/20.0/developer/reference/backend/module.html): metadados, dependências, arquivos declarados e licença.
- [Odoo 20 - arquiteturas de views](https://www.odoo.com/documentation/20.0/developer/reference/user_interface/view_architectures.html): composição de formulário com `notebook`/`page`, listas relacionais e grupos de exibição.
- [Odoo 20 - tutorial de criação de módulos e segurança](https://www.odoo.com/documentation/20.0/developer/tutorials/backend.html): estrutura declarativa, modelos, acesso e herança de views.
- [Odoo 20 - diretrizes de código](https://www.odoo.com/documentation/20.0/contributing/development/coding_guidelines.html): convenções para Python, arquivos de views, dados e estrutura de módulos.
- [Odoo 20 - tradução de módulos](https://www.odoo.com/documentation/20.0/developer/howtos/translations.html): exportação/importação de PO/POT, diretório `i18n/`, extração de rótulos em views/campos e carregamento automático ao instalar idioma e módulo. A recomendação orienta manter o POT do módulo e PO por idioma.
- [Odoo 20 - CLI de internacionalização](https://www.odoo.com/documentation/20.0/developer/reference/cli.html): opções `i18n export` para gerar o catálogo POT a partir do addon instalado.
- [Odoo 20 - tutorial de construção de módulos](https://www.odoo.com/documentation/20.0/developer/tutorials/backend.html): fluxo de desenvolvimento em inglês, exportação gettext POT e produção de traduções PO; menciona a plataforma de traduções Odoo como ambiente colaborativo para os arquivos de módulo.
- [Odoo 20 - ORM e herança](https://www.odoo.com/documentation/20.0/developer/reference/backend/orm.html): modelos/recordsets, extensão por `_inherit`, constraints, `Command`, operações em lote e cache.
- [Odoo 20 - segurança](https://www.odoo.com/documentation/20.0/developer/reference/backend/security.html) e [tutorial para restringir acesso a dados](https://www.odoo.com/documentation/20.0/developer/tutorials/restrict_data_access.html): grupos, ACLs, regras, acesso a campos e validação no servidor.
- [Odoo 20 - arquivos de dados XML](https://www.odoo.com/documentation/20.0/developer/reference/backend/data.html) e [views](https://www.odoo.com/documentation/20.0/developer/reference/user_interface/view_records.html): carga ordenada de dados, menus, ações e herança de views.
- [Odoo 20 pt_BR - adicionar candidatos](https://www.odoo.com/documentation/20.0/pt_BR/applications/hr/recruitment/add_applicants.html): criação manual de candidaturas a partir da vaga ou do formulário geral, preenchimento padrão do cargo/recrutador pela vaga e campos disponíveis no formulário.
- [Odoo 20 pt_BR - fluxo de recrutamento](https://www.odoo.com/documentation/20.0/pt_BR/applications/hr/recruitment/recruitment_flow.html): etapas do processo nativo e caminho da candidatura desde a entrada até a contratação.
- [Odoo 20 - testes unitários](https://www.odoo.com/documentation/20.0/developer/tutorials/unit_tests.html) e [referência do framework de testes](https://www.odoo.com/documentation/20.0/developer/reference/backend/testing.html): organização dos testes no addon, casos transacionais, tags e execução via CLI.
- Código local da série 20.0 usado para compatibilidade: `addons/hr_recruitment/models/hr_applicant.py`, `hr_job.py`, `hr_recruitment_stage.py`, `security/ir.access.csv`, `security/hr_recruitment_security.xml` e views do módulo nativo; também `odoo/release.py` e a configuração `.idea/runConfigurations/Voigt_Odoo_IDE.xml`. O addon declara somente `hr_recruitment` como dependência direta.

As páginas técnicas Odoo foram consultadas em 24/11/2026 e 01/12/2026. A documentação da série 20.0 foi priorizada porque o checkout do repositório identifica Odoo 20.0; em implantação, confirmar que a instância de destino também é 20.0 e consultar a documentação correspondente à sua edição/versão.

## 7. Padrões de projeto, práticas Odoo e justificativas

### 7.1 Fronteira do addon e princípio aberto/fechado

`voigt_hr_recruitment` é uma unidade instalável independente: depende de `hr_recruitment`, mantém os modelos Voigt no namespace `voigt.*` e estende modelos nativos com `_inherit`. Nenhum arquivo do core foi editado. A regra está separada por domínio (`recruitment_request`, `assessment`, `document`, `occupational_assessment`, `onboarding`) e por camada (modelos, segurança, dados, views e testes). Esse desenho concentra alterações no addon, facilita revisão/desinstalação em banco de teste e reduz conflitos em upgrades do core.

O princípio aberto/fechado foi aplicado onde os documentos permitem variação: templates de checklist, matriz de competências, critérios técnicos e habilidades/atitudes podem ser parametrizados pelo Odoo, e as etapas nativas recebem um campo de controle. Novos cargos podem selecionar perfil e adaptar a matriz por dados sem criar uma subclasse Python por cargo. As regras imutáveis de autorização e bloqueio permanecem no servidor. Não se afirma que toda regra esteja aberta a configuração: categorias de perfil e os gates fazem parte do contrato do addon e uma mudança estrutural neles requer alteração versionada e testes.

### 7.2 Convenções do framework Odoo

- O manifesto declara versão, licença, dependência e ordem explícita de carga, de modo que grupos/ACLs sejam carregados antes de views e estas encontrem modelos já registrados.
- Modelos persistentes herdam `mail.thread` quando trilha de alterações/decisões é útil; relações usam `ondelete`, `required`, `index`, `check_company`, constraints e índice único quando necessário para integridade.
- As extensões usam `@api.model_create_multi`, métodos do ORM, `Command` para linhas relacionadas e ações públicas explícitas em botões, sem SQL direto. Campos derivados usam `compute`/`related` e invalidação de cache quando a aptidão é atualizada por outro modelo.
- As views existentes são herdadas com `inherit_id`; formulários/listas e dados padrão são declarados por XML. A interface melhora operação, mas não é o controle de segurança nem o local único de uma regra.
- Os testes ficam em `tests/`, importados por `tests/__init__.py`, usam ambiente transacional Odoo e são selecionáveis por tag `/voigt_hr_recruitment`.

### 7.3 Integridade do fluxo e desenho de estados

Solicitação, avaliação, checklist, aptidão e integração têm estados explícitos. Transições que representam aprovação são métodos (`action_submit`, `action_approve_department`, `action_approve_director`, `action_evaluate`, `action_verify`, `action_waive`, `action_mark_fit`, `action_approve_practical` e decisões finais), com pré-condições, ator e data. Escrita direta de estado/auditoria protegidos é recusada; alterações materiais em uma solicitação aprovada invalidam aprovações anteriores. Isso protege importações e chamadas ORM, além da tela.

A geração do checklist ocorre na criação da candidatura. Na etapa de proposta, o botão de aceite usa a criação nativa de empregado e encaminha a candidatura para a etapa de integração contratada; o addon então cria o RQ 006 vinculado à candidatura e ao empregado. A recusa requer motivo e banco de talentos, encerra a candidatura e preserva o perfil sem vaga. O índice único no onboarding evita duplicação do registro por candidatura. Os requisitos de treinamento e de PRÁTICO são checados de novo no momento da ação de liberação, permitindo que o dado da UI não seja a única barreira.

### 7.4 Segurança, privacidade e multiempresa

ACLs, grupos e restrição por empresa foram declarados em `security/`. O grupo de recrutamento Voigt Manager herda o administrador nativo de recrutamento e o usuário de Funcionários para que o fluxo de aceite possa criar empregado sem elevação implícita; o grupo ocupacional tem leitura/edição no modelo de aptidão, sem ACL de criação nem de `hr.applicant`; o recrutamento autorizado cria solicitações e o resultado só é gravado por ações restritas. A pedido do usuário, a exceção de `base.group_system` também pode ler o resumo restrito e registrar aptidão, para que o perfil Administrator consiga executar o tutorial inteiro na base de teste. Administradores do sistema devem permanecer limitados a pessoas de confiança; para operação normal, mantenha a Saúde Ocupacional no grupo designado. Parecer psicológico e campos de gestão têm controle por grupos. A limitação de campo com `groups` é reforçada por ACLs/modelos e não depende de ocultação visual.

O campo de aptidão no candidato é calculado a partir de registros segregados; o modelo de saúde expõe os campos mínimos de nome, cargo e auditoria. Os templates de documentos excluem de início categorias antigas sensíveis ou sem justificativa atual. Isso segue minimização e privilégio mínimo como decisões de engenharia, sem substituir a validação jurídica, de RH, DP ou Saúde Ocupacional.

### 7.5 Testabilidade e verificabilidade

Os testes cobrem fluxos positivos e negativos: tentativas de escrita direta, aprovadores distintos, reabertura de solicitação após alteração material, nota/corte QAE, exigência de motivo condicional, bloqueio de gate, separação de acesso ocupacional, critérios gerados por perfil e pré-condições de treinamento/avaliação. O comando testado passa pelo runner da configuração da IDE e usa uma base local de teste. Os testes não substituem UAT, revisão de acessos, testes visuais de todas as views, validação de migração em cópia produtiva ou revisão do processo oficial.

## 8. Guia de instalação e atualização

### 8.1 Compatibilidade e preparação

Este addon é um módulo Python para **Odoo 20.0**. Instale `Recrutamento` (`hr_recruitment`); sua dependência direta carrega também os módulos necessários, incluindo RH. A implantação requer **Odoo.sh ou Odoo self-hosted/on-premise** com acesso aos arquivos e ao caminho de addons. Odoo Online não aceita addons customizados que contenham código Python. Não instale inicialmente em produção: use uma base de desenvolvimento/staging, backup testado e usuário administrador técnico.

### 8.2 Instalação na base local deste repositório

O caminho `addons/` do repositório já está no `addons_path` da configuração local `local-infra/.local/ide-odoo.conf`; a configuração da IDE usa `.idea/runConfigurations/Voigt_Odoo_IDE.xml`.

1. Inicie o PostgreSQL local utilizado pelo projeto e abra a configuração **Voigt Odoo Local (IDE Debug/Test)** no IDE. Para instalar em uma base de teste descartável nova, rode o runner com `--init`:

   ```bash
   set -a
   source local-infra/.local/ide-runner.env
   set +a
   PYTHONPATH="$PWD" ./.venv/bin/python local-infra/ide-runner/odoo_ide_runner.py \
     --http-interface=127.0.0.1 --http-port=8070 \
     -d voigt_hr_recruitment_install_test \
     --init=voigt_hr_recruitment --stop-after-init
   ```

   Use um nome de banco que possa ser descartado. O parâmetro `--init` instala módulo e dependências; não o aponte para uma base de produção.

2. Para atualização de uma base em que o addon já está instalado, troque `--init` por `--update=voigt_hr_recruitment`. Faça backup/snapshot antes de qualquer atualização de base com dados.
3. Para rodar os testes Odoo nessa base de teste, use:

   ```bash
   set -a
   source local-infra/.local/ide-runner.env
   set +a
   PYTHONPATH="$PWD" ./.venv/bin/python local-infra/ide-runner/odoo_ide_runner.py \
     --http-interface=127.0.0.1 --http-port=8070 \
     -d voigt_hr_recruitment_install_test \
     --update=voigt_hr_recruitment \
     --test-enable --test-tags /voigt_hr_recruitment --stop-after-init
   ```

4. Para abrir a interface na base de teste, inicie o runner sem `--stop-after-init` e selecione a mesma base explicitamente:

   ```bash
   set -a
   source local-infra/.local/ide-runner.env
   set +a
   PYTHONPATH="$PWD" ./.venv/bin/python local-infra/ide-runner/odoo_ide_runner.py \
     --http-interface=127.0.0.1 --http-port=8070 \
     -d voigt_hr_recruitment_install_test
   ```

   Acesse `http://127.0.0.1:8070`. Em produção/staging, o serviço Odoo é reiniciado pelo procedimento operacional da plataforma, não pelo runner de desenvolvimento.

### 8.3 Instalação self-hosted por linha de comando

1. Coloque `voigt_hr_recruitment/` em um diretório versionado de addons customizados (por exemplo, `/opt/odoo/custom-addons/voigt_hr_recruitment/`) e confira que a estrutura contém `__manifest__.py`, `__init__.py`, `models/`, `views/`, `data/`, `security/` e `tests/`.
2. Adicione o diretório raiz `/opt/odoo/custom-addons` ao `addons_path` da configuração da instância, mantenha o diretório padrão de addons e reinicie o serviço Odoo.
3. Na interface, habilite modo desenvolvedor, abra **Aplicativos > Atualizar lista de aplicativos > Atualizar**, remova o filtro **Aplicativos**/selecione **Extra**, busque **Voigt Recruitment Process** e clique em **Ativar**. A sequência da interface segue o procedimento oficial de instalação/atualização de módulos.
4. Alternativamente, em uma base de teste, use `odoo-bin -c <arquivo_conf> -d <base_teste> --init=voigt_hr_recruitment --stop-after-init`. Após colocar nova versão do código, atualize com `--update=voigt_hr_recruitment`; valide logs e testes antes de promover.

### 8.4 Odoo.sh e atualização pelo Apps

Inclua o diretório do addon em um repositório/branch conectado ao projeto Odoo.sh, publique primeiro em branch de desenvolvimento e instale pela interface **Apps** após atualizar a lista. Teste numa branch de staging antes da produção. Ao publicar alteração de módulo que exige atualização de dados/views, incremente a versão do manifesto conforme o processo da equipe e use o procedimento de upgrade da plataforma. Não foi executada implantação Odoo.sh nesta entrega.

Na tela **Apps**, a atualização usa o menu de ações do módulo e **Upgrade**. A desinstalação pode apagar registros do addon e módulos dependentes; faça snapshot e revise os efeitos antes de desinstalar. A versão `20.0.1.1.3` preenche propriedades RQ 077 em vagas já relacionadas; `20.0.1.1.4` cria a matriz e semeia vagas existentes quando o perfil é confiável; `20.0.1.1.5` reorganiza a seção Avaliações no formulário da candidatura; `20.0.1.1.6` documenta e testa a aprovação explícita da avaliação RH; `20.0.1.1.7` acrescenta a abertura do formulário da avaliação pela linha; `20.0.1.1.8` agenda entrevistas no Calendário e sincroniza reagendamentos; `20.0.1.1.9` prioriza o checklist após avaliações e substitui a legenda de abertura longa pelo botão **Abrir**; `20.0.1.1.10` mostra um título amigável para o registro de avaliação no cabeçalho; `20.0.1.1.11` coleta o motivo da aprovação condicional em um assistente; `20.0.1.1.12` sincroniza os resultados de RH/técnica para campos calculados somente leitura e reorganiza as abas; `20.0.1.1.13` amplia a lista de avaliações e melhora a leitura de suas colunas; `20.0.1.1.14` organiza os resultados de entrevista em uma coluna e coloca o título da lista acima; `20.0.1.1.15` aplica largura total e quebra de texto ao checklist de admissão sem alterar suas regras de operação; `20.0.1.1.16` corrige o momento de execução dos gates e impede que um avanço pule requisitos de etapas intermediárias; `20.0.1.1.40` avança automaticamente a candidatura após aprovação Apto na avaliação correspondente à etapa atual, sem ignorar gates. A migração da versão `20.0.1.1.12` oculta somente as propriedades dinâmicas com os rótulos **Entrevista RH** e **Entrevista técnica** para evitar duplicidade; não remove seus dados nem altera as demais propriedades. Como qualquer atualização, valide as migrações em cópia/snapshot antes de mudança de produção.

## 9. Tutorial de configuração inicial

### 9.1 Usuários e permissões

Abra **Definições > Usuários e Empresas > Usuários** (ou, na página inicial de Definições, **Usuários > Gerenciar usuários**) e atribua os grupos conforme responsabilidade e aprovação da matriz de acesso. Nesta instância o aplicativo se chama **Definições**; “Configurações” é o nome da área/página, não o nome do aplicativo no seletor.

- **RH/Recrutador**: `Recruitment / User` (`hr_recruitment.group_hr_recruitment_user`), para operar o recrutamento e acessar menus do processo Voigt.
- **Responsável Voigt**: `Voigt Recruitment Manager`, que herda o papel de gerente de recrutamento e recebe funções de aprovação, templates, checklist, integração e decisão.
- **Saúde Ocupacional**: `Voigt Occupational Health` e acesso somente ao modelo de aptidão. Não atribuir `hr.applicant` apenas para consultar aptidão; o teste confirmou que esse grupo isolado não pode consultar candidatos.
- **Psicólogo organizacional**: `Voigt Organizational Psychologist` para campos/resumos de avaliação psicológica. A matriz de acesso a candidatos e a forma de execução da entrevista devem ser aprovadas em UAT; este grupo não substitui o acesso nativo de recrutamento, e o escopo de acesso não deve ser ampliado sem revisão de privacidade.

O addon não atribui automaticamente grupos a usuários de produção. Contas técnicas/testes não devem ser replicadas com senhas ou dados pessoais reais.

### 9.2 Estágios e perfis de vaga

1. Abra **Recrutamento > Configuração > Estágios** e edite os estágios existentes; o addon não cria um Kanban predefinido. Se **Estágios** não aparecer, habilite o modo desenvolvedor conforme a seção 10.2; nesta instância o menu nativo fica oculto sem esse modo.
2. Use `Job Specific`/Vagas para associar a etapa às posições correspondentes. Marque `Controle de passagem Voigt` conforme a tabela do tutorial de processo abaixo. Uma etapa com controle `Sem bloqueio Voigt` conserva o comportamento padrão.
3. Configure ao menos as fases necessárias ao processo real: abertura/triagem, RH, técnica, avaliações/entrevistas, documentação/aptidão, proposta e contratação. Use estágios comuns ou específicos a vagas conforme a organização existente; não duplique estágios sem decisão do RH.
4. Abra **Recrutamento > Vagas de emprego**, selecione a vaga (ou clique **Novo**) e defina `Perfil do processo Voigt`: Administrativo, Produção - Rebarbação, Produção - Moldagem, Mecânico de Manutenção ou Outro. Nesta instância, a tela inicial do aplicativo já é a lista/painel de vagas; **Configuração > Vagas de emprego** é apenas um título de grupo do menu, não o caminho para criar vagas. O perfil dirige os critérios técnicos e as etapas de onboarding específicas.
5. Revise os modelos em **Processo Voigt > Modelos do checklist**, **Critérios por perfil** e **Habilidades e atitudes RQ 006**. Desative ou edite itens que não sejam exigidos pela matriz/documentação aprovada. Templates iniciais são dados carregados na instalação, não cópia completa do RQ 052/TAB 01.

### 9.3 Etapas Voigt e pré-condições

| Controle configurado no estágio | Pré-condição conferida antes de sair desse estágio |
|---|---|
| Sem bloqueio Voigt | Nenhuma regra adicional do addon. |
| Exige avaliação RH aprovada | Existe avaliação RH com resultado `Apto` ou `Liberado condicional`. Configure em **Entrevista RH**. |
| Exige entrevista técnica aprovada | Existe avaliação técnica com resultado `Apto` ou `Liberado condicional`. Configure em **Entrevista técnica / liderança**. |
| Exige entrevistas da diretoria aprovadas | Existem pelo menos duas avaliações de diretoria aprovadas por usuários diferentes. Configure na fase de entrevistas com Diretor Industrial e Gerente Administrativo. |
| Exige avaliação organizacional aprovada | Existe avaliação organizacional aprovada ou liberada condicionalmente. Configure depois das entrevistas da diretoria. |
| Exige aptidão ocupacional aprovada | A última aptidão ocupacional autorizada está como `Apto`. Configure na fase do exame. |
| Exige todos os itens obrigatórios do checklist solicitados | Nenhum documento obrigatório permanece `Não solicitado`. Configure em **Admissão/documentos**; ao solicitar o último item obrigatório, a candidatura avança para a próxima etapa, normalmente **Conferência admissional (RQ 052)**. |
| Exige RQ 077 aprovada, checklist e aptidão ocupacional | A RQ 077 vinculada à vaga está aprovada, o checklist obrigatório está completo e a aptidão está `Apto`. Configure na conferência final antes da proposta/contratação. |

O controle representa as pendências da fase atual, não os requisitos para entrar nela. Ao gravar `stage_id`, o servidor confere os gates da etapa atual e de cada etapa intermediária anterior ao destino, respeitando sequência e vagas específicas. O estágio de destino não é validado até a pessoa concluir suas atividades e sair dele. Na candidatura, selecionar uma etapa no status executa a gravação imediatamente; a interface Voigt salva a alteração no mesmo clique, e o servidor só confirma a mudança se todos os gates forem atendidos. Os demais campos editados no formulário também são enviados junto com esse salvamento; se houver erro de validação, nenhuma etapa é gravada e o Odoo informa o problema. Avanços que pulam uma fase protegida continuam sujeitos ao gate correspondente; retornos a estágios anteriores não são bloqueados por gates de avanço. O corte QAE não é gate independente: o resultado fica na avaliação e precisa ser concluído dentro da fase aplicável.

## 10. Tutorial passo a passo do fluxo seletivo e admissional

Este roteiro foi organizado na ordem em que os registros precisam existir. Faça primeiro a configuração (uma vez por base); depois use o caso fictício abaixo para percorrer o fluxo de ponta a ponta.

**Como ler os caminhos:** clique no ícone de nove pontos (seletor de aplicativos) para abrir cada aplicativo. Os nomes abaixo correspondem à interface pt_BR observada na base Voigt (Odoo 20). O nome **Definições** identifica o aplicativo; **Configurações gerais** é uma seção dentro dele. “Vagas de emprego” é a tela inicial do aplicativo Recrutamento. Alguns menus técnicos, como **Estágios**, só aparecem com modo desenvolvedor ativado. A documentação oficial do Odoo também descreve a tela inicial de Recrutamento como o painel de vagas e explica que estágios podem ser associados a vagas específicas; a interface local foi conferida para registrar os rótulos exatos desta base. ([documentação Odoo: Recrutamento](https://www.odoo.com/documentation/20.0/applications/hr/recruitment.html))

> **Dados de treinamento:** o nome do candidato e os dados operacionais abaixo são fictícios. Não use dados reais de candidatos em uma base de demonstração. A faixa salarial é uma referência textual, pois os documentos consultados não definem um valor fixo vigente.

### 10.1 Preparar usuários e permissões

Para o teste completo, use o usuário **Administrator** do Odoo, que pertence a `base.group_system`. O XML do addon já atribui esse usuário ao grupo **Voigt Recruitment Manager**. Administradores de sistema podem aprovar uma solicitação própria nas duas etapas, fazer aprovação condicional da própria avaliação e registrar o resultado ocupacional, além de abrir o menu de aptidão. O nome do aprovador e o horário continuam gravados em cada decisão.

Essa exceção é para administração/teste: um usuário com `base.group_system` exerce privilégios amplos sobre o Odoo. No processo real, use pessoas distintas como requisitante, aprovador do setor, diretoria e Saúde Ocupacional, conforme a matriz aprovada. Usuários comuns continuam bloqueados de aprovar a própria solicitação e de registrar aptidão sem o grupo ocupacional.

- **Breadcrumb:** `Seletor de aplicativos (nove pontos) > Definições > Usuários e Empresas > Usuários > Administrator`.
- Alternativa: na página inicial de **Definições**, seção **Usuários**, clique **Gerenciar usuários** e abra **Administrator**. A documentação oficial descreve esse atalho pela seção Usuários e pelo link Gerenciar usuários. ([documentação Odoo: Usuários](https://www.odoo.com/documentation/20.0/applications/general/odoo_basics/users.html))
- Confira os grupos **Configurações / Administração** e **Recrutamento / Manager** (o nome pode aparecer como **Voigt Recruitment Manager**). O addon carrega esse último para o usuário administrador padrão.
- Para um usuário operacional distinto, atribua somente os grupos exigidos pelo papel: **Recruitment / User**, **Voigt Recruitment Manager**, **Voigt Occupational Health** ou **Voigt Organizational Psychologist**. A pessoa que registrar a saída nativa RQ 078 também precisa do grupo **Funcionários / Usuário** (`hr.group_hr_user`), pois o Odoo protege dados do vínculo de emprego. Não atribua o grupo de saúde a recrutadores comuns.

### 10.2 Preparar departamento, cargo e etapas

**Departamento**

- **Breadcrumb:** `Seletor de aplicativos > Funcionários > Departamentos > Novo` (ou abra um departamento existente).
- Use um departamento existente da empresa, por exemplo **MACAHARIA** se esse for o departamento real exibido na base. Confirme que pertence à mesma empresa selecionada na solicitação. Se não existir, crie um departamento de teste vinculado à empresa Voigt. A aprovação do setor usa o gerente do departamento quando houver um gerente cadastrado.

**Cargo/vaga**

- **Breadcrumb:** `Seletor de aplicativos > Recrutamento > Vagas de emprego > Novo`.
- Ao abrir **Recrutamento**, esta instância mostra diretamente o painel/lista **Vagas de emprego**; use o botão **Novo** no alto à esquerda. A documentação oficial confirma que o painel principal de Recrutamento lista as posições. Não procure por **Cargos** em Configuração: esse não é o rótulo nem o caminho desta versão/interface.
- Na RQ 077, selecione a vaga existente compatível ou use o atalho **Criar e editar…** para criar a vaga com perfil **Auxiliar de Produção - Rebarbação**. Configure perfil, empresa e departamento antes de enviar a RQ para aprovação; a seção 10.4 mostra os cliques. Para demonstrar Moldagem, selecione/crie outra posição com o perfil correspondente; não misture os dois perfis.

**Estágios**

- **Breadcrumb:** `Seletor de aplicativos > Definições > Configurações gerais > Ferramentas de desenvolvimento > Ativar o modo de desenvolvedor`.
- Passo a passo: abra o seletor de aplicativos (nove pontos), entre em **Definições**, abra **Configurações gerais**, role até **Ferramentas de desenvolvimento** e clique **Ativar o modo de desenvolvedor**. Volte ao seletor, abra **Recrutamento > Configuração > Estágios**. Depois de concluir a configuração, abra o ícone de ferramentas do desenvolvedor (bug) e selecione **Sair do modo de depuração**, se não precisar mais dele.
- Por que este passo existe: na base examinada, **Estágios** é um menu técnico nativo que não fica visível no modo normal. O item **Vagas de emprego** mostrado como título no menu **Configuração** também não é um atalho para a lista de vagas.
- Edite os estágios existentes e use **Controle de passagem Voigt**. Associe as etapas às vagas Voigt pelo campo nativo de vagas específicas para não alterar pipelines de outras vagas; as etapas sem vaga específica podem aparecer em outros processos. O addon não cria nem renomeia estágios; não duplique um estágio equivalente.
- Na atualização, o estágio **Novo / triagem** existente recebe automaticamente **Exige decisão válida de aderência à matriz** se ainda estiver sem gate Voigt. Se a base usar outro nome ou esse estágio já tiver outro gate, escolha esse controle manualmente. Associe o estágio às vagas Voigt. A configuração valida a decisão ao sair da triagem e também quando o usuário tenta pular essa etapa protegida.
- Configure os estágios em sequência. Os gates são verificados ao sair do estágio protegido; portanto, cada etapa descreve o trabalho que deve ser concluído antes de avançar:

| Ordem | Estágio sugerido no Recrutamento | Atividade/documento Voigt | Controle ao sair do estágio |
|---|---|---|---|
| 1 | Novo / triagem | Receber candidatura, conferir a vaga RQ 077 aprovada e registrar aderência à matriz | Antes de qualquer avanço, exige decisão válida na propriedade Aderência à Matriz; exceção exige nota. Resultados Pendente/Não atende encerram via banco de talentos |
| 2 | Entrevista RH | Entrevista e registro do parecer no formulário de avaliação | `Exige avaliação RH aprovada` |
| 3 | Entrevista técnica / liderança | Avaliação técnica conforme perfil do cargo e roteiro vigente | `Exige entrevista técnica aprovada` |
| 4 | Entrevistas da diretoria | Pareceres das autoridades indicadas no PO 017 (Diretor Industrial e Gerente Administrativo) | `Exige entrevistas da diretoria aprovadas`; exige dois avaliadores diferentes |
| 5 | Avaliação organizacional | Avaliação psicológica/organizacional, se confirmada por RH e Saúde Ocupacional | `Exige avaliação organizacional aprovada` |
| 6 | Exame / aptidão ocupacional | Solicitação e registro restrito do resultado ocupacional | `Exige aptidão ocupacional aprovada`; o recrutamento vê apenas o resultado agregado |
| 7 | Admissão / documentos | Solicitar cada documento obrigatório; depois receber, verificar ou dispensar formalmente | `Exige todos os itens obrigatórios do checklist solicitados` |
| 8 | Conferência admissional (RQ 052) | Conferir pacote admissional e aprovação da RQ 077 antes da formalização | `Exige RQ 077 aprovada, checklist e aptidão ocupacional` |
| 9 | Proposta e contrato de experiência (decisão da proposta) | Formalizar e apresentar a proposta/contrato pelos procedimentos de RH/DP; registrar a resposta do candidato | Gate `Etapa de decisão da proposta Voigt`; **Aceitar proposta e contratar** cria o empregado e encaminha à integração; **Recusar proposta e enviar ao banco de talentos** exige motivo e banco, encerra a candidatura e preserva o perfil |
| 10 | Integração / acompanhamento (RQ 006) — etapa contratada | Acompanhar treinamentos, avaliação PRÁTICO e período de experiência no cadastro do empregado | Uma única etapa global compartilhada por todas as vagas. O aceite cria ou reutiliza essa etapa e vincula empregado e RQ 006 |
| 11 | Desligamento RQ 078, quando necessário (processo próprio, fora das etapas de recrutamento) | Na integração do empregado, registrar motivo e justificativa, obter aprovações de diretoria e RH/DP e aplicar o fim de colaboração no Odoo | A solicitação é acompanhada em **Processo Voigt > Desligamentos RQ 078**; a integração só fica **Encerrada** quando o Odoo aplica o desligamento nativo |

A etapa antes chamada **Contratado** foi consolidada com **Integração / acompanhamento (RQ 006)**. Há uma única etapa global compartilhada, em vez de uma coluna por vaga. A etapa de proposta fica pendente até a resposta. O aceite cria o empregado e a integração e encaminha a candidatura à etapa comum; a atualização do addon também reúne nela as candidaturas já contratadas que estavam em etapas Voigt separadas. A recusa exige motivo e banco de talentos e encerra a candidatura. Os nomes da tabela orientam o processo e podem ser adaptados aos nomes locais, mantendo a ordem e o gate na etapa cuja atividade precisa estar concluída. A configuração do addon disponibiliza os controles; somente a etapa RQ 006 pode ser criada automaticamente no aceite. A sequência foi comparada aos arquivos **PO 017 - Admissão, Demissão e Treinamento - Rev B (28/10/2020)**, **RQ 052 - Documentos para Admissão - Rev B (29/10/2020)**, **RQ 077 - Solicitação de Admissão - Rev A (29/10/2020)**, **RQ 078 - Solicitação de Demissão - Rev A (29/10/2020)** e **RQ 006 - Treinamento Introdutório - Rev A (07/07/2020)** na pasta `SGQ/0-Em análise`; como são arquivos marcados “Em análise” e datados de 2020, RH/DP deve confirmar sua vigência antes de tratar a sequência como procedimento oficial. O PO 017 também cita psicólogo e exame, mas esses pontos devem ser validados com as áreas responsáveis antes de criar etapas obrigatórias.
- No gate da diretoria, usuários regulares registram duas avaliações **Entrevista diretoria** aprovadas por pessoas diferentes (Diretor Industrial e Gerente Administrativo, conforme o PO 017). Um usuário `base.group_system` pode concluir a demonstração com uma única aprovação. Para a fase organizacional, registre **Avaliação organizacional** como apta/liberada condicionalmente; para exame, registre o resultado ocupacional **Apto** pelo grupo autorizado. Agende avaliações com data e hora no Calendário quando aplicável.
- O quadro visto na base local não separa visualmente diretoria, avaliação organizacional e exame ocupacional. Crie essas colunas se RH confirmar que correspondem à operação atual, ou mapeie os gates a colunas existentes sem perder a ordem e a saída controlada. Substitua o gate antigo `Exige documentos e aptidão ocupacional` pelo gate documental em **Admissão/documentos**; a aptidão é validada na fase própria e novamente na etapa final.
- Os nomes acima representam a ordem do procedimento consultado, não a confirmação de que esses formulários de 2020 continuam vigentes. Configure o campo no estágio que realmente corresponde à fase aprovada pela empresa. Ao avançar, o addon verifica a fase atual e qualquer etapa protegida intermediária pulada. Voltar para uma etapa anterior é permitido.
- Na candidatura, clique diretamente no nome da próxima etapa na barra superior. O Odoo salva e valida a mudança nesse clique; não é necessário clicar depois no ícone de nuvem. Se faltar requisito da etapa que está sendo concluída ou de uma etapa protegida intermediária, a candidatura permanece na etapa atual e o Odoo informa o que falta. Depois de fechar o aviso **Operação inválida**, aguarde um instante: o widget restaura e salva automaticamente a etapa anterior. O formulário deve ficar sem o indicador de alterações pendentes; não clique no ícone de nuvem nem no controle `X` para concluir essa recuperação. Se a tentativa tinha outros campos editados, eles são mantidos e gravados com a etapa anterior. Caso a recuperação não possa ser gravada, o indicador de alterações pendentes permanece para que o usuário possa tentar salvar novamente.

### 10.3 Conjunto de dados fictício para o tutorial

| Campo | Valor para digitar no ambiente de teste |
|---|---|
| Empresa | METALURGICA VOIGT LTDA (ou a empresa Voigt selecionada na base) |
| Departamento | MACAHARIA, se existir e for a área da vaga; caso contrário, o departamento de teste vinculado à empresa |
| Cargo solicitado | Auxiliar de Produção - Rebarbação (use a descrição que corresponde ao cargo real solicitado) |
| Quantidade | 1 |
| Tipo de contratação | Efetivo |
| Motivo | Aumento do quadro |
| Justificativa | `Caso fictício de treinamento: demonstrar o fluxo de requisição e admissão para a posição de Auxiliar de Produção - Rebarbação. Validar demanda e faixa com a liderança antes de qualquer uso real.` |
| Jornada | `Turno conforme escala aprovada do departamento (dado de demonstração)` |
| Referência salarial | `Faixa salarial vigente aprovada para a vaga (preencher após validação)` |
| Substituição | Deixar vazio, pois o motivo escolhido é aumento do quadro |
| Requisitante | Administrator (usuário conectado) |
| Candidato (nome para o exercício) | `Camila Andrade - Candidata Fictícia Voigt` |
| E-mail para o exercício | `camila.andrade.treinamento@example.invalid` (endereço de teste não roteável; não envie mensagens) |
| Telefone, CPF, endereço e currículo | Deixe vazios neste exercício; use somente dados reais fornecidos pelo candidato em processos autorizados. Não invente CPF nem use dados de uma pessoa real no banco de demonstração. |
| Recrutador da candidatura | Usuário responsável conectado; confirme que a vaga preencheu o valor padrão correto |
| Avaliação RH | Resultado Apto; parecer de treinamento sem dados pessoais |
| Avaliação técnica | Perfil Rebarbação; critérios do template aplicável, evidência fictícia e resultado Apto |
| QAE (se aplicável) | Use somente se a faixa escolaridade e revisão do questionário estiverem confirmadas; exemplo aritmético: 70/100, corte 60/100, revisão RQ 079 ou RQ 081 correspondente |
| Documentos | CPF, Documento oficial de identificação e Comprovante de endereço: Recebido e depois Verificado. São itens fictícios de checklist; não anexe documentos reais neste cenário. |
| Aptidão | Registrar resultado Apto somente como decisão de demonstração; nunca digitar diagnóstico, exame ou nota clínica |
| Treinamento RQ 006 | Treinamentos gerais e requisitos do posto marcados como concluídos apenas no cenário de simulação |

**Escolha da vaga para associar à RQ:** no painel da base espelhada podem existir vagas como **AUX. DE PRODUÇÃO** e **AUX. DE PRODUÇÃO** vinculadas a departamentos diferentes ou com configuração própria. O nome parecido sozinho não prova que a vaga serve para a requisição. Antes de seguir, compare cargo solicitado, empresa, departamento, perfil Voigt e situação/quantidade da vaga. Use uma vaga existente se esses dados forem compatíveis com a RQ aprovada; se nenhuma corresponder, siga o caminho de nova vaga em 10.6.2. No exemplo de MACAHARIA, a vaga **AUX. DE PRODUÇÃO** pode ser reaproveitada somente se RH confirmar que ela representa a posição de Rebarbação solicitada. Caso contrário, use o caminho de criação. Este tutorial usa uma vaga para a RQ fictícia; uma requisição aprovada pode estar vinculada a mais de uma posição, se o escopo aprovado assim exigir. Cada posição, porém, pode apontar para apenas uma RQ.

### 10.4 Passo 1 - criar e salvar a requisição RQ 077

- **Breadcrumb:** `Seletor de aplicativos > Recrutamento > Processo Voigt > Solicitações RQ 077 > Novo`. A página de destino pode ter o título **Solicitações de admissão**; é o mesmo menu de requisições RQ 077.
- Preencha **Empresa** e **Departamento** primeiro. O campo **Cargo solicitado** agora é uma lista de vagas ativas da empresa/departamento selecionados; não se digita o nome livremente. Para o exemplo, escolha **Auxiliar de Produção - Rebarbação** (ou o registro equivalente aprovado na sua base). Os campos de departamento e empresa filtram a lista, e mudar o departamento limpa uma seleção incompatível.
- Se o cargo desejado não estiver na lista, continue preenchendo os demais campos, salve a solicitação como **Rascunho** sem enviar para aprovação e depois volte ao campo **Cargo solicitado**. Na seta da lista, escolha **Criar e editar…**. O formulário de criação da vaga abre com empresa, departamento e solicitação preenchidos como padrão; informe o nome, confira a empresa/departamento e escolha **Perfil do processo Voigt**. Salve a vaga. O cargo novo será selecionado na RQ e vinculado a ela. A vaga não é publicada automaticamente; aguarde as aprovações antes de divulgar ou iniciar a seleção.
- Para usar uma vaga já existente, selecione-a no campo. O Odoo não permitirá selecionar vaga de outro departamento/empresa nem vaga já vinculada a outra RQ. Se uma vaga compatível não aparecer, confirme os filtros, os dados de empresa/departamento e se ela já está vinculada a outra solicitação antes de criar outra posição.
- Preencha os demais valores da tabela anterior: **Quantidade**, **Tipo de contratação**, **Motivo**, **Justificativa**, **Jornada de trabalho** e **Referência salarial**. Mantenha **Substituição** vazio para o motivo Aumento do quadro. **Solicitante** vem preenchido com o usuário conectado.
- Clique no ícone **Salvar** (nuvem/seta no formulário) ou use `Ctrl+S`. A solicitação deve ser gravada como **Rascunho** e a aba **Vagas** deve exibir a posição associada. A RQ exige cargo selecionado para ser enviada. Não tente preencher os campos de aprovação manualmente; eles são de auditoria e somente as ações devem gravá-los.
- Se estiver editando uma solicitação antiga, o valor de texto anterior pode aparecer em **Cargo da solicitação anterior**. Esse texto é preservado para consulta, mas não é a seleção relacional: escolha também uma vaga ativa em **Cargo solicitado**. Se a RQ antiga já estava aprovada, essa associação material a reabre em **Rascunho** e será preciso repetir as aprovações.
- Clique **Enviar para aprovação**. O status passa para **Aguardando aprovação do setor**. Se aparecer uma mensagem pedindo cargo, selecione uma vaga compatível ou use **Criar e editar…**, salve a RQ e tente novamente.

### 10.5 Passo 2 - aprovar setor e diretoria com Administrator

**Aprovar o setor**

- **Breadcrumb:** `Recrutamento > Processo Voigt > Solicitações RQ 077 > abrir RQ ... > Aprovar setor`
- Com **Administrator**, clique **Aprovar setor**. O status deve mudar para **Aguardando diretoria**; confira **Aprovador do setor** e **Aprovação do setor em** preenchidos.

**Aprovar diretoria**

- **Breadcrumb:** `Recrutamento > Processo Voigt > Solicitações RQ 077 > abrir a mesma RQ ... > Aprovar diretoria`
- Com o mesmo **Administrator**, clique **Aprovar diretoria**. O status esperado é **Aprovada**; confira usuário e data nos campos de aprovação. Esse caminho com um único administrador é aceito para percorrer o fluxo de teste. Em produção, use aprovadores distintos e o processo de autoridade da empresa.

Se o usuário não for administrador do sistema, ele não pode aprovar a própria requisição nem aprovar as duas etapas como a mesma pessoa. Associe um gestor ao departamento para a aprovação setorial ou use o fluxo de usuários designados.

### 10.6 Passo 3 - conferir a vaga depois das aprovações

A associação da vaga é feita no campo **Cargo solicitado** da RQ, antes do envio para aprovação. Depois que a diretoria aprovar, confira os dois lados do vínculo:

> **Antes de conferir vagas criadas antes desta versão:** atualize o addon **Voigt Recruitment Process** em **Aplicativos > localizar o addon > menu de ações > Atualizar**. A versão `20.0.1.1.52` consolida as antigas etapas RQ 006 específicas por vaga em uma etapa global compartilhada durante a atualização. A versão `20.0.1.1.22` acrescenta decisão de proposta (aceite com criação nativa de empregado e integração; recusa com motivo e inclusão no banco de talentos), consolida a etapa **Contratado** na etapa de integração como a única **Hired Stage** e inclui a permissão do assistente de recusa. A versão `20.0.1.1.21` cria RQ 006 somente depois de existir empregado vinculado, acrescenta a solicitação de desligamento RQ 078 ligada ao fluxo nativo de fim de colaboração do Odoo e disponibiliza gates para entrevistas da diretoria, avaliação organizacional e aptidão ocupacional. Consulte o histórico anterior no controle de versão do repositório. Depois do upgrade, recarregue as telas.

1. **Breadcrumb:** `Recrutamento > Processo Voigt > Solicitações RQ 077 > abrir a RQ aprovada > aba Vagas`.
2. Confirme que a vaga escolhida/criada aparece com nome e perfil esperados. A posição fica vinculada à solicitação pela relação criada no addon; não é necessário editar a vaga para repetir o vínculo.
3. Para conferir o perfil e a configuração da posição: `Recrutamento > Vagas de emprego > localizar a posição > Configurar`. A aba **Processo Voigt** agora aparece antes de **Detalhes**. Confira **Perfil da posição** e **Solicitação de admissão RQ 077**, incluindo número, status, motivo, tipo de contratação, quantidade, referência salarial, jornada e justificativa. O número, motivo e tipo de contratação também alimentam os três campos RQ 077 exibidos no formulário nativo da vaga; não os preencha manualmente. Empresa e departamento permanecem nos detalhes nativos. Não clique **Novo** se a vaga já foi selecionada na RQ.
4. A captura anterior da lista de vagas mostrava o filtro **MACAHARIA** e `1-2 / 2`; esses dois resultados não representam necessariamente todas as vagas. Use **Tudo** na seção Departamento ou a busca se precisar localizar uma vaga.
5. Se o perfil estiver incorreto, corrija-o no formulário da vaga e confirme com RH que continua compatível com a RQ antes de cadastrar candidatos. Trocar o cargo selecionado, a empresa ou o departamento na própria RQ aprovada a reabre para aprovação. Alterar o perfil diretamente na vaga não reabre a RQ automaticamente; trate essa edição como uma mudança controlada por RH e valide a aprovação antes de continuar.

O painel nativo também permite criar vaga pelo botão **Novo** ou editar uma existente por **Configurar** ([documentação oficial de Cargos](https://www.odoo.com/documentation/20.0/pt_BR/applications/hr/recruitment/new_job.html)). Neste tutorial, prefira o seletor na RQ: ele filtra as vagas do departamento e oferece **Criar e editar…** quando a posição ainda não existe.

#### Por que os dados Voigt estão em uma aba própria

Na view-base do Odoo, o campo `name` fica dentro do título visual da vaga. A extensão anterior inseria **Perfil do processo Voigt** e **Solicitação RQ 077** imediatamente depois desse campo; como o ponto de inserção ainda estava dentro do título, o Odoo tentava mostrar os valores ao lado do nome e truncava o conteúdo. A extensão agora adiciona a aba **Processo Voigt** antes da aba nativa **Detalhes** e organiza o perfil e o resumo da requisição em grupos com rótulos, usando os componentes nativos `notebook`, `page` e `group` da [arquitetura de views do Odoo 20](https://www.odoo.com/documentation/20.0/developer/reference/user_interface/view_architectures.html#notebook-page-add-tabbed-sections). Os três campos RQ 077 nativos (“Número da requisição”, “Motivo da abertura” e “Tipo de contratação”) são propriedades da vaga definidas para a empresa e não eram preenchidos pela relação com a RQ. O addon Voigt agora sincroniza esses valores em `hr.job.job_properties`, preservando outras propriedades e sem alterar a definição da empresa ou qualquer addon da plataforma. Na atualização, um script de migração preenche as propriedades de vagas que já estavam ligadas a RQs; nos vínculos e alterações futuros, o sincronismo ocorre no próprio fluxo. Isso mantém os campos nativos visíveis preenchidos e o resumo completo legível na aba Voigt. Os campos de resumo são relacionados e somente leitura; para editar a requisição, abra **Solicitação de admissão RQ 077**.

### 10.7 Passo 4 - criar candidatura e confirmar checklist inicial

- O trabalho cotidiano normalmente começa com o recrutador registrando a candidatura e escolhendo a vaga aprovada. O Odoo permite criar uma candidatura pela vaga ou pela lista geral; ao partir da vaga, o cargo e o recrutador podem vir preenchidos automaticamente ([documentação oficial: adicionar candidatos](https://www.odoo.com/documentation/20.0/pt_BR/applications/hr/recruitment/add_applicants.html)).

**Criar uma candidatura nova para a vaga deste processo**

1. **Breadcrumb recomendado:** `Seletor de aplicativos > Recrutamento > Vagas de emprego > abrir a vaga da RQ aprovada > Novo` (na tela da vaga, **Novo** cria candidatura para essa posição).
2. Se estiver na lista geral como na captura: `Seletor de aplicativos > Recrutamento > Candidaturas > Todas as candidaturas > Novo`. O menu **Candidaturas** abre opções como **Por vagas**, **Por grupos de talentos** e **Todas as candidaturas**. Nesta rota, escolha explicitamente no campo **Cargo/Vaga** a vaga associada à RQ que acabou de aprovar; não deixe o cargo vazio nem selecione uma posição apenas por ter nome parecido.
3. Preencha **Candidato** com `Camila Andrade - Candidata Fictícia Voigt` e **E-mail** com `camila.andrade.treinamento@example.invalid` apenas para demonstração. No formulário Voigt, **Recrutador**, **Avaliação** e **Marcadores** ficam ocultos para evitar duplicidades e manter o foco no fluxo. Use **Entrevistadores** para selecionar as pessoas que participarão da seleção, quando aplicável. Os três campos ocultos e seus dados continuam existindo no Odoo e podem ser usados por outras telas ou fluxos. O e-mail `.invalid` é fictício e não deve receber mensagens. Deixe telefone, LinkedIn e currículo vazios para o exercício. Na operação real, registre somente dados recebidos diretamente do candidato e permitidos pela política da empresa.
4. Confira **Departamento** e **Cargo/Vaga** na seção principal: **Departamento** aparece imediatamente acima de **Cargo** e é somente leitura, pois acompanha o departamento configurado na vaga. A mesma informação continua disponível em **Detalhes > Vaga de emprego**. Confira também **Empresa** na aba **Detalhes**; esses dados devem corresponder à RQ aprovada. Mantenha a etapa inicial padrão **Novo** (ou o estágio inicial já configurado pela empresa) e clique em **Salvar**. Não avance a candidatura antes de executar as avaliações e completar os gates correspondentes.
5. Abra a candidatura recém-criada e confirme nome, departamento e cargo no cabeçalho do formulário. Em seguida, abra a aba **Processo Voigt**. O addon gera para cada nova candidatura os itens ativos do checklist que sejam globais (`all`) ou correspondam ao perfil da vaga: neste exemplo, **CPF**, **Documento oficial de identificação** e **Comprovante de endereço** são obrigatórios; comprovante de escolaridade é opcional. A qualificação técnica adicional aplica-se ao perfil Mecânico.

**Quando o nome já aparece entre as candidaturas existentes (como as 628 linhas da captura)**

1. Na lista **Todas as candidaturas**, use a busca para procurar a pessoa antes de criar. Abra o registro e confira **Cargo/Vaga**, etapa e situação. A lista pode conter histórico de processos diferentes; o nome da pessoa, por si só, não indica que o registro pertence à vaga/RQ atual.
2. Se houver candidatura ativa para esta mesma vaga e este mesmo processo, abra-a e continue o registro existente. Não crie outra candidatura duplicada para a mesma pessoa, vaga e processo.
3. Se o registro encontrado for de uma vaga ou seleção antiga, não o mova para a nova vaga nem reutilize sua aba **Processo Voigt**: avaliações, documentos e histórico pertencem àquela candidatura. Após confirmar que a nova RQ/posição foi aprovada e que a pessoa pode participar deste processo, crie uma candidatura nova pelo passo anterior, selecione a vaga atual e use os dados atualizados que o próprio candidato fornecer. Assim, a nova candidatura terá sua própria etapa, checklist e avaliações; a antiga permanece como histórico.
4. Se houver mais de um registro ativo para a mesma pessoa e vaga, interrompa o cadastro e peça ao responsável de RH para identificar o registro correto. Não recuse, arquive, mescle nem apague duplicidades durante este tutorial.

O usuário com papel **Recrutamento / User** pode cadastrar candidaturas conforme seus acessos. A aba **Processo Voigt** é restrita ao grupo **Voigt Recruitment Manager**; portanto, no exercício ponta a ponta, use Administrator (configurado para o tutorial) ou peça a um Voigt Manager para executar os passos Voigt. A documentação oficial descreve o cadastro manual de candidatura na vaga e a lista de todas as candidaturas como caminhos nativos do Odoo ([Adicionar candidatos](https://www.odoo.com/documentation/20.0/pt_BR/applications/hr/recruitment/add_applicants.html), [lista de candidaturas recusadas/todas](https://www.odoo.com/documentation/20.0/applications/hr/recruitment/refuse_applicant.html)).

### 10.7.1 Consultar a matriz de competências vinculada à vaga

1. Ao abrir a candidatura, para o **Voigt Recruitment Manager**, a sequência começa por **Processo Voigt** e **Matriz de Competências**. Em seguida aparecem **Detalhes**, **Nota** e **Habilidades**. Para um recrutador do grupo **Recrutamento / User**, a aba confidencial Processo Voigt permanece oculta; **Matriz de Competências** é a primeira aba visível, seguida de **Detalhes** e **Nota**.
2. Abra **Matriz de Competências**. No topo, confira **Vaga desta candidatura**. A lista compacta mostra categoria, competência, nível esperado e documento de referência. Clique duas vezes em uma linha para abrir a ficha somente leitura com descrição completa e fonte. Confirme se o cargo corresponde à vaga aprovada na RQ 077.
3. Para Mecânico, use a escala que aparece no campo **Nível esperado** (`0` sem conhecimento, `1` teórico, `2` prática com orientação, `3` autonomia). Registre a resposta observada e evidências na avaliação técnica; esta aba é a referência do cargo e não substitui a avaliação nem calcula pontuação.
4. Se a matriz estiver vazia, confira se o cargo tem **Perfil do processo Voigt** e se há linhas no formulário da vaga em `Recrutamento > Vagas de emprego > localizar vaga > Configurar > Processo Voigt > Matriz de Competências da posição`. O addon preenche automaticamente **Aderência à Matriz de Competências** com **Atende aos requisitos avaliados** para essa candidatura, pois não há critérios prévios a comparar; as competências podem ser avaliadas nas etapas seguintes. O preenchimento acontece ao selecionar/salvar a vaga e também na atualização do módulo para candidaturas existentes sem decisão. Uma escolha já registrada nunca é substituída. Se a matriz deveria existir, peça ao Voigt Manager para conferir/cadastrar as linhas antes de usar a vaga. Não escolha um perfil só para fazer aparecer critérios: perfil errado pode gerar requisitos inadequados.
5. Se um requisito estiver desatualizado, o recrutador deve encaminhar a correção ao Voigt Manager/RH. O administrador pode manter modelos em `Recrutamento > Processo Voigt > Modelos da matriz de competências`; mudanças no modelo servem para novas vagas sem matriz, enquanto vagas já preenchidas mantêm suas linhas para não sobrescrever decisões locais.

Na aba **Matriz de Competências**, confira as colunas **Categoria**, **Nome**, **Nível esperado** e **Documento de referência**. Os quatro cabeçalhos devem aparecer em português; se a tela mostrar `Category` ou `Name`, atualize o addon para a versão `20.0.1.1.26` e recarregue a candidatura. Essas informações são referências da vaga; a avaliação do candidato deve ser registrada na avaliação correspondente.

### 10.7.2 Registrar a decisão de aderência antes de avançar

O campo **Aderência à Matriz de Competências** aparece uma única vez no cabeçalho da candidatura, acima das abas. No campo vazio, clique no botão **Selecione uma decisão**; o menu deve abrir no primeiro clique. Se o sistema bloquear uma tentativa de avanço, feche o aviso **Operação inválida** para voltar ao formulário. A etapa deve continuar mostrando a fase atual e, após a recuperação automática, o formulário não deve mais indicar alterações pendentes. Não clique na nuvem nem no `X` de descarte para corrigir o statusbar. Clique em **Selecione uma decisão**, escolha uma opção e avance novamente. Se o valor já estiver preenchido, clique no botão com o valor atual para abrir as opções. Selecione uma das quatro decisões: **Pendente**, **Atende aos requisitos avaliados**, **Não atende aos requisitos avaliados** ou **Exceção em análise**. A escolha aparece imediatamente no campo, mas só fica gravada quando o formulário é salvo. Se não for avançar logo após a escolha, use **Salvar** ou o ícone de nuvem do formulário. Ao selecionar uma etapa na barra de status, o widget Voigt envia as alterações do formulário no mesmo clique e o servidor valida antes de confirmar o avanço. Se um gate rejeitar a alteração, o widget restaura e grava a etapa anterior sem exigir uma ação adicional; os demais campos editados são preservados e salvos com essa etapa. Se essa gravação de recuperação falhar, o indicador de alteração pendente permanece e o aviso original do gate continua sendo a causa apresentada. A propriedade dinâmica usada internamente continua armazenando a decisão, mas fica oculta no editor genérico para não mostrar um segundo campo duplicado. Para conferir o seletor, abra o menu, feche com **Esc** sem selecionar e abra novamente; também é possível alternar para **Matriz de Competências** e retornar a **Processo Voigt** antes de reabrir. O valor atual deve continuar visível e as quatro opções devem reaparecer. Quando a vaga tem critérios na aba **Matriz de Competências**, avalie-os e os requisitos da RQ 077 e selecione a opção adequada. Quando a aba não tem nenhuma linha, o addon preenche automaticamente **Atende aos requisitos avaliados** para indicar que não há matriz prévia a avaliar; as competências do cargo podem ser verificadas nas etapas seguintes. O padrão é aplicado ao selecionar/salvar a vaga e na atualização para candidaturas existentes sem decisão; qualquer resultado já escolhido é preservado. Configure **Controle de passagem Voigt** como **Exige decisão válida de aderência à matriz** no estágio **Novo / triagem**. O addon valida ao sair desse estágio e também se uma mudança pular esse estágio protegido. Depois que a candidatura passou pela triagem, os gates próprios das etapas seguintes continuam sendo aplicados normalmente.

| Opção na tela | O que fazer | Resultado ao avançar |
|---|---|---|
| **Atende aos requisitos avaliados** | Selecione depois de concluir a comparação entre os critérios da vaga e as evidências do candidato. Se a matriz estiver vazia, o sistema preenche esta opção automaticamente. | Permite avançar, desde que os demais gates da etapa também estejam cumpridos. |
| **Exceção em análise** | Abra a aba **Nota** e escreva a justificativa, o requisito em exceção e o encaminhamento/acompanhamento. Depois retorne ao processo. | Permite avançar somente com a nota preenchida; sem texto, o sistema bloqueia e explica o que falta. |
| **Não atende aos requisitos avaliados** | Não tente avançar. Use o botão **Encerrar e enviar ao banco de talentos** no cabeçalho. | Abre uma janela para selecionar **Motivo do encerramento** e **Banco de talentos**. Ao confirmar, a candidatura é arquivada e o perfil é incluído no banco escolhido. |
| **Pendente** | Use enquanto a análise ainda não foi concluída. Para encerrar sem prosseguir, use **Encerrar e enviar ao banco de talentos** e registre motivo e banco. | Não permite avançar. O encerramento só acontece após confirmação do motivo e do banco no assistente. |

**Exercício guiado:** (1) abra a aba **Matriz de Competências** e confira se há critérios; (2) se houver, compare-os com as evidências do candidato; (3) tente avançar sem preencher a aderência e confirme o aviso; (4) feche o aviso, clique uma vez em **Selecione uma decisão** e confira se aparecem as quatro opções; (5) escolha uma decisão e avance pela barra de status para salvar e validar no mesmo clique; se não for avançar, salve pelo formulário; se a matriz não tiver linhas, confirme que o sistema preencheu **Atende aos requisitos avaliados**; (6) para simular uma exceção, selecione **Exceção em análise**, salve, abra **Nota**, digite uma justificativa de treinamento e tente avançar; (7) apague o conteúdo da nota e tente novamente para conferir o bloqueio; (8) para simular encerramento, selecione **Não atende aos requisitos avaliados**, salve e clique **Encerrar e enviar ao banco de talentos**, escolha um motivo de teste e um banco de talentos da mesma empresa e confirme. O caso fica inativo/arquivado, preservado no banco e não cria empregado nem integração RQ 006. Em um ambiente real, use o motivo aprovado por RH e o banco definido pela empresa.

**Comportamento esperado:** um único clique no botão do campo deve abrir as opções, inclusive depois de fechar o aviso de validação. Não é necessário clicar duas vezes nem alternar de aba. Se o primeiro clique não abrir o menu, atualize a candidatura uma vez; se persistir, registre a ocorrência com o Voigt Manager antes de continuar. Não avance a etapa sem conseguir conferir e registrar uma decisão.

O campo deve ser uma propriedade do tipo **Seleção** com o rótulo **Aderência à Matriz de Competências** e as quatro opções apresentadas acima. O módulo identifica o campo pelo rótulo e interpreta os rótulos das opções, portanto não altere esses textos sem atualizar/testar a regra. Se a propriedade não existir, tiver outro tipo ou não contiver uma opção reconhecida, o avanço é bloqueado para que o processo não continue sem uma decisão interpretável.

O PO 017 Rev. B e a RQ 077 Rev. A disponíveis em `SGQ/0-Em análise` registram a confirmação da Matriz de Competências e os campos **Atende a Matriz de Competência: Sim/Não** e **Aprovado com Restrições: Observações**. A correspondência entre **Exceção em análise** e **Aprovado com Restrições** é uma interpretação operacional para a interface e precisa ser validada por RH/DP antes do uso real. Os documentos encontrados são revisões de 2020 marcadas “Em análise”; eles não especificam a opção **Pendente**, o envio automático ao banco de talentos nem esta validação técnica.

**Resultados de entrevistas no cabeçalho da candidatura:** os campos **Entrevista RH** e **Entrevista técnica** são calculados pelo addon e somente leitura. Cada um mostra o resultado da avaliação mais recente daquele tipo: **Pendente**, **Apto**, **Inapto** ou **Liberado condicional**. Ao criar uma avaliação, o resumo passa a mostrar **Pendente**; ao usar uma ação de resultado, ele é atualizado automaticamente. Uma avaliação técnica não altera o resumo de RH, e vice-versa. Se existiam propriedades dinâmicas com esses rótulos, o upgrade as oculta para que o resumo calculado seja a única fonte visível; as demais propriedades da candidatura não são afetadas. Não tente digitar o resultado no cabeçalho: registre-o no formulário da avaliação pelos botões de decisão.

O mesmo grupo apresenta, após as duas entrevistas, **Conferência documental (RQ 052)** e, por último, **Resultado QAE (RQ 079 / RQ 081)**, ambos somente leitura e ocupando a largura disponível no formulário. O resumo documental fica antes do QAE para facilitar a conferência da documentação antes do resultado final da avaliação. O resumo QAE fica vazio até haver avaliação e então acompanha a avaliação QAE 01 ou QAE 02 mais recente, mostrando seu estado (**Pendente**, **Apto**, **Inapto** ou **Condicional em análise**). Registre ou altere esse resultado abrindo a avaliação QAE correspondente e usando suas ações; não edite o resumo no cabeçalho. A conferência documental resume somente os itens obrigatórios do checklist RQ 052: **Não iniciada** quando nenhum foi solicitado, **Pendente** enquanto os solicitados aguardam conferência, **Parcial** quando algum já foi recebido/conferido mas ainda há pendências, e **Concluída** quando todos foram verificados ou formalmente dispensados. Para avançar, continue registrando recebimento, verificação ou dispensa na tabela **Checklist adicional**; o resumo não substitui nem altera as validações dessa etapa.

**Ordem das abas e histórico da candidatura:** para Voigt Manager, **Processo Voigt** e **Matriz de Competências** aparecem primeiro, seguidas por **Detalhes**, **Nota** e **Habilidades**. Para usuários sem acesso ao Processo Voigt, a aba confidencial fica oculta; a sequência visível começa por **Matriz de Competências**, depois **Detalhes** e **Nota**. Assim, a informação do processo e a referência do cargo ficam antes das abas gerais. Na versão `20.0.1.1.30`, mensagens, notas internas, atividades e histórico de alterações ficam abaixo do formulário nas telas do processo Voigt, inclusive em monitores largos. A folha do formulário (campos e abas) ocupa a largura disponível na parte superior; role a página para encontrar o chatter, também em largura integral, abaixo dela. Os botões nativos **Enviar mensagem**, **Notas internas** e **Atividade** continuam disponíveis ali; use **Enviar mensagem** para comunicação, **Notas internas** para observações visíveis somente à equipe e **Atividade** para criar um lembrete ou tarefa. Se houver um CV anexado, o Odoo conserva o visualizador nativo e o chatter continua depois do formulário. Nos outros modelos do Odoo, o layout não é alterado.

O **Voigt Recruitment Manager** pode definir o perfil e editar linhas no formulário da vaga, além de manter os modelos. Recrutadores comuns podem consultar o perfil e a matriz da própria empresa e da candidatura, sem permissão para alterar o perfil ou critérios. A matriz por vaga é copiada do modelo quando um perfil é aplicado a uma posição sem linhas; edições existentes nunca são substituídas automaticamente. O administrador pode criar, editar e excluir linhas; para rastreabilidade, registre a revisão e a fonte em cada linha e siga o controle documental de RH.

- Se a aba **Processo Voigt** não aparecer, confira que o usuário conectado tem **Voigt Recruitment Manager**; a aba é restrita por grupo.

**Ordem visual da aba Processo Voigt:** os blocos aparecem em **Avaliações do processo seletivo**, **Aptidão ocupacional**, **Checklist de admissão**, **Decisão da proposta** e **Integração**. A aptidão fica imediatamente depois das avaliações para acompanhar a etapa de exame antes da conferência documental. A integração não pode ser criada manualmente na candidatura; o botão de aceite cria o empregado pelo fluxo nativo e move a candidatura à única etapa global de integração, acionando o RQ 006. A atualização também consolida as candidaturas já contratadas em antigas etapas específicas de vaga. Depois disso, o cadastro do empregado é a referência para o treinamento. As listas de avaliação, checklist, aptidão e integração ocupam a largura disponível e preservam suas ações e regras próprias. Para recrutadores sem acesso ao Processo Voigt, a matriz de competências continua em sua aba própria conforme o item 10.7.1.

**Título do formulário de avaliação:** ao clicar em **Abrir**, o cabeçalho mostra o tipo da avaliação e o nome da candidatura (por exemplo, **Entrevista RH - Camila Andrade - Candidata Fictícia Voigt**). Se o formulário ainda mostrar `voigt.applicant.assessment,<número>`, atualize o addon para a versão `20.0.1.1.10` e recarregue a página. O nome é calculado a partir dos dados vinculados, não é um campo que o usuário precise preencher.

### 10.8 Passo 5 - registrar e aprovar avaliações

As avaliações também aparecem no primeiro bloco da aba **Processo Voigt**, facilitando o início da triagem. Aprove a avaliação correspondente enquanto a candidatura estiver na etapa que possui seu gate; quando a aprovação é Apto, a candidatura avança automaticamente para a próxima etapa aplicável, desde que todos os gates atravessados sejam atendidos.

> **Importante: preencher a linha não aprova a avaliação.** A avaliação é um registro independente ligado à candidatura. Para entrevistas, o resultado começa como **Pendente** e precisa ser gravado pela ação **Marcar apto** (ou **Marcar inapto**) no formulário da avaliação. O campo de resultado é protegido contra edição direta. Ao marcar **Apto** na etapa correspondente, a candidatura tenta avançar automaticamente. Se uma trava intermediária ou outro requisito ainda estiver pendente, o Odoo mantém a candidatura na etapa atual e informa o motivo; conclua o requisito e use a mudança de etapa normal ou aprove novamente a avaliação para tentar o avanço.

**Avaliação de RH**

- **Breadcrumb:** `Recrutamento > Candidaturas > abrir Camila Andrade - Candidata Fictícia Voigt > Processo Voigt > Avaliações`
- Antes de registrar a decisão, confirme a **Aderência à Matriz de Competências** e coloque a candidatura na etapa **Entrevista RH** usando o statusbar. A entrada na fase é permitida depois que a validação da matriz estiver concluída; o gate RH controla a saída dessa fase.
- Clique **Adicionar uma linha**. O tipo sugerido acompanha a etapa da candidatura: **Entrevista RH** na triagem, **Entrevista técnica** na etapa técnica, **Entrevista diretoria** na etapa de diretoria e **Avaliação organizacional** na etapa correspondente. Nas demais etapas, a sugestão inicial é **Entrevista RH**; confira ou altere o tipo antes de concluir o formulário. Preencha na linha, se desejar, **Avaliador**, **Data e hora da avaliação** e **Revisão** (ex.: `PO 017 Rev. B - roteiro de treinamento`). O parecer não é um campo da linha inline; informe-o depois no formulário completo, na aba **Parecer**. Para abrir o formulário completo imediatamente, clique em **Visualização** no fim da linha: o controle nativo primeiro grava a candidatura e a avaliação, depois abre o registro. Não é necessário clicar antes no ícone de nuvem. Se o salvamento encontrar um campo inválido, o formulário continua aberto para que você corrija o dado indicado. Escolha o horário local da entrevista; o seletor padrão do Odoo tem precisão de minutos e grava os segundos como `00`. Ao gravar um horário, o addon cria automaticamente uma reunião de uma hora no Calendário, atribuída ao avaliador, com lembrete Odoo de 15 minutos. O evento fica confidencial e o candidato não é incluído como convidado.
- Para abrir o formulário completo, clique em **Visualização** no fim da linha. A coluna reserva espaço próprio, separado do ícone de lixeira. O controle nativo salva alterações pendentes antes de abrir o formulário. **Não clique duas vezes no campo Tipo de avaliação**: esse campo é editável na lista e o duplo clique abre sua lista de opções, como na captura. No formulário, confira se **Candidata** é Camila e **Tipo de avaliação** é **Entrevista RH**. Na aba **Parecer**, registre o comentário e salve; em seguida, clique **Marcar apto**. Aguarde o retorno do Odoo e confirme que o status no cabeçalho passou para **Apto**; feche o formulário da avaliação.
- Na tela da avaliação, o botão **Abrir no Calendário** abre o evento relacionado. Também é possível localizar o compromisso em **Calendário > Reuniões** ou na agenda semanal/mensal do app Calendário. Para reagendar, altere o início no campo **Data e hora da avaliação** ou mova o evento no Calendário; as duas telas são sincronizadas. O evento tem uma hora por padrão. No evento, o avaliador pode ajustar a duração e os participantes internos. O lembrete é uma notificação Odoo 15 minutos antes, sujeito às preferências de notificação do usuário e aos serviços agendados da instância. A pessoa candidata não é convidada automaticamente.
- De volta à candidatura, confirme que a linha ainda aparece como **Entrevista RH / Apto**. Salve a candidatura novamente se o ícone de nuvem indicar alterações pendentes. Atualize o formulário se houver dúvida e confirme que **Apto** continua visível após a atualização.
- Depois de confirmar **Entrevista RH / Apto** na linha, confira se a etapa mudou automaticamente para a próxima fase. Se não mudou, leia a notificação e conclua o requisito indicado; não arraste o cartão para ignorar o gate.
- Na etapa **Entrevista técnica / liderança**, registre a avaliação técnica e os critérios do perfil. Ao clicar **Marcar apto**, a candidatura avança automaticamente se todos os gates atravessados estiverem atendidos. As etapas posteriores continuam exigindo seus próprios requisitos.
- Na etapa de diretoria, para usuários regulares, registre as avaliações de duas pessoas diferentes. A primeira pode ficar **Apto** enquanto a candidatura aguarda a segunda; quando a segunda também for aprovada, o sistema tenta avançar. O usuário administrador do sistema pode concluir a demonstração com uma avaliação **Apto**. Se uma tentativa de avanço for rejeitada por outro gate, o resultado dessa avaliação retorna a **Pendente**; conclua o requisito informado e registre a aprovação novamente.
- Teste de controle: deixe a avaliação RH como **Pendente** e tente mudar a etapa manualmente. O gate deve bloquear a saída. Depois, marque Apto e confirme que a candidatura avança sem arrastar o cartão ou usar o statusbar.

**Se aparecer o aviso de que a avaliação RH deve ser aprovada antes de sair da etapa**

1. Feche o aviso e não tente contornar o bloqueio alterando o resultado por edição direta.
2. Confira o nome no cabeçalho da candidatura e o registro de avaliação aberto. O gate pesquisa uma avaliação vinculada ao mesmo registro de candidatura; avaliações de uma candidatura antiga/duplicada não contam.
3. Clique em **Abrir** no fim da linha, sem clicar duas vezes no campo **Tipo de avaliação**. Confirme **Tipo de avaliação = Entrevista RH** e status **Apto**. Confirme também que **Data e hora da avaliação** continua preenchida e, quando houver agendamento, que o botão **Abrir no Calendário** está disponível. **QAE 01**, **QAE 02** ou **Entrevista técnica** não substituem a avaliação de RH.
4. Atualize a página e verifique se o resultado continua **Apto**. Se voltar para **Pendente**, reabra a avaliação e use **Marcar apto**, aguardando a confirmação antes de fechar.
5. Confira a etapa em que a candidatura está antes de avançar. O gate de RH deve estar configurado na etapa **Entrevista RH**, pois ele valida a saída dessa fase. Se o erro persistir com a avaliação aprovada e vinculada à mesma candidatura, peça ao administrador que confira o gate da etapa atual e a sequência dos estágios; não desative o gate.

O texto do erro identifica a validação do estágio que está sendo concluído: o servidor não encontrou uma avaliação RH aprovada/condicional para essa candidatura. Um resultado exibido antes de salvar/atualizar pode ser apenas uma edição local ou pertencer a outra candidatura. Se os passos acima não resolverem, anote o nome e ID da candidatura, nome/ID da avaliação, tipo, status e etapa de destino para que o administrador possa verificar os vínculos, sem compartilhar dados pessoais do candidato fora dos canais autorizados.

**Avaliação técnica**

- Com a candidatura na etapa **Entrevista técnica / liderança**, adicione a avaliação **Entrevista técnica**, com avaliador, data e revisão/roteiro aplicável. Ao salvar, devem aparecer critérios técnicos do perfil Rebarbação. Registre o resultado observado e uma evidência curta de treinamento para cada critério; depois, no cabeçalho do formulário da avaliação, clique **Marcar apto**. Se os gates permitirem, a candidatura será movida para a etapa seguinte. Se permanecer na etapa técnica, leia a notificação: um gate cruzado ou requisito de negócio ainda precisa ser concluído.

**QAE opcional**

- Só crie uma avaliação **QAE 01 / RQ 079** ou **QAE 02 / RQ 081** quando esse questionário for aplicável à pessoa e à revisão oficial vigente. Preencha a pontuação total observada, o máximo `100`, o corte da revisão confirmada (o template documentado usa `60`) e clique **Calcular resultado**. O sistema calcula a comparação numérica; não corrige questionário nem escolhe qual versão aplicar.
- **A pontuação numérica é exclusiva do QAE 01/02.** Em entrevistas RH, técnica, diretoria, organizacional ou experiência, use os critérios da vaga e o Parecer para registrar evidências e comentários. Não preencha nota numérica nessas entrevistas. Se um valor de pontuação for alterado, o resultado volta para **Pendente** e exige nova decisão; use **Marcar apto**, **Marcar inapto** ou a aprovação condicional justificada.
- Para **Aprovação condicional**, clique no botão de mesmo nome. O Odoo abre uma janela com a candidatura e o tipo de avaliação já identificados. No campo **Motivo da aprovação condicional**, descreva a exceção aprovada e o acompanhamento necessário; confirme em **Aprovar condicionalmente**. Use **Cancelar** para desistir sem alterar o resultado. Após confirmar, o status passa para **Liberado condicional** e o sistema registra justificativa, aprovador e data/hora. O motivo fica disponível na aba **Parecer** e torna-se somente leitura depois da decisão. Administrator pode aprovar a própria avaliação no tutorial; para os demais usuários, avaliador e aprovador devem ser pessoas diferentes.

> **Se aparecer o aviso “É necessário informar o motivo da aprovação condicional” e nenhuma janela abrir:** a versão anterior exigia preencher manualmente o motivo na aba **Parecer** antes de usar o botão. Atualize o addon para `20.0.1.1.11`, recarregue o formulário da avaliação e tente novamente; a nova versão abre o assistente para informar e confirmar a justificativa no próprio fluxo.

### 10.9 Passo 6 - completar RQ 052 e registrar aptidão

**Checklist**

- **Breadcrumb:** `Recrutamento > Candidaturas > abrir Camila Andrade - Candidata Fictícia Voigt > Processo Voigt > Checklist de admissão`
- Na etapa **Admissão/documentos**, coloque cada item obrigatório em **Solicitado**. A etapa avança automaticamente para a próxima fase quando o último item obrigatório deixa **Não solicitado**; normalmente, o destino é **Conferência admissional (RQ 052)**. Itens opcionais não impedem esse avanço. Se a candidatura permanecer na etapa, confira se algum item obrigatório ainda está como **Não solicitado** e leia eventual aviso de gate.
- Depois da passagem para a conferência, para cada documento solicitado clique **Registrar recebimento**; o estado muda para **Recebido**. Em seguida, clique **Verificar** na mesma linha. Repita para cada item obrigatório e confira **Verificado por** e **Verificado em** preenchidos. Ao verificar o último item obrigatório, a candidatura avança automaticamente para a etapa seguinte se aptidão estiver **Apto**, a RQ 077 estiver aprovada e os demais gates forem atendidos. Até lá, ela permanece em **Conferência admissional (RQ 052)**. O botão **Registrar recebimento** só aparece para documentos solicitados; **Verificar** só aparece depois do recebimento. Não precisa anexar evidências reais para este exercício.
- **Solicitado** confirma que o documento foi pedido, mas não que foi recebido ou conferido. A saída da etapa **Conferência admissional (RQ 052)** continua bloqueada até todos os itens obrigatórios estarem **Verificados** ou formalmente **Dispensados** com justificativa; também exige aptidão ocupacional **Apto** e RQ 077 aprovada. Faça esse trabalho diretamente na tabela **Checklist adicional** da aba **Processo Voigt**; não é necessário abrir outra tela.
- Se um documento obrigatório realmente não se aplicar, somente um Voigt Manager deve usar **Dispensar** após informar motivo. Não dispense itens apenas para passar no tutorial.

**Aptidão ocupacional**

- No bloco **Aptidão ocupacional**, confira o resumo do estado. O título **Avaliações ocupacionais** aparece acima de uma tabela que ocupa a largura disponível. A tabela lista data da solicitação, estado, responsável pelo resultado e data do registro.
- Se ainda não houver solicitação pendente, clique **Solicitar avaliação**. O botão fica acima da tabela e cria uma nova linha com estado **Pendente**; depois disso, ele fica oculto enquanto houver uma solicitação pendente. Não use **Adicionar uma linha** para criar solicitações: use sempre o botão, que aplica as permissões e a auditoria do processo.
- Se o botão não estiver visível, confira a tabela: uma solicitação pode já estar **Pendente**. Abra essa avaliação pelo menu **Recrutamento > Processo Voigt > Avaliações de aptidão** e registre o resultado por uma ação autorizada. Se não houver linha pendente nem botão, peça ao Voigt Manager para verificar seu grupo de acesso.
- **Breadcrumb:** `Recrutamento > Processo Voigt > Avaliações de aptidão > abrir avaliação pendente > Registrar apto`
- Com Administrator de sistema, clique **Registrar apto** para validar o caminho de demonstração. O status muda para **Apto**, com usuário e horário. Quando a candidatura estiver na etapa **Exame / aptidão ocupacional**, ela avança automaticamente para a próxima etapa aplicável, normalmente **Admissão/documentos**. Um profissional de Saúde Ocupacional usa o mesmo fluxo com seu grupo próprio na operação real. O resultado **Inapto** fica registrado e não avança a candidatura.
- Não inclua exame, diagnóstico, laudo ou informação clínica em nenhum campo, nome do registro ou chatter.
- Se o resultado ocupacional for **Apto**, retorne à candidatura e confira a etapa atual. A fase seguinte é onde os itens obrigatórios do checklist devem ser solicitados. Solicite todos os itens; ao solicitar o último, o sistema tenta avançar automaticamente para **Conferência admissional (RQ 052)**. Se a transição não ocorrer, confira se todos os itens obrigatórios foram solicitados e se algum gate anterior ainda está pendente.
- Na **Conferência admissional (RQ 052)**, registre recebimento e verificação de cada documento. A verificação do último item obrigatório dispara a tentativa de avanço automático para **Proposta**. Essa passagem só acontece quando o checklist estiver completo, a aptidão estiver **Apto**, a RQ 077 associada à vaga estiver aprovada e os demais gates forem atendidos. Se algum requisito ainda estiver pendente, conclua-o e use a mudança de etapa normal quando estiver liberada.

### 10.10 Passo 7 - registrar a decisão da proposta e iniciar a Integração RQ 006

- **Breadcrumb:** `Recrutamento > Candidaturas > abrir candidatura > Proposta e contrato de experiência`
- A etapa **Proposta e contrato de experiência** é a decisão final da oferta. Configure nela o controle **Etapa de decisão da proposta Voigt**. Não marque esta etapa como **Hired Stage**: enquanto a oferta estiver pendente, a pessoa ainda não aceitou.
- Depois de concluir as conferências da etapa anterior e apresentar a proposta conforme o procedimento vigente, abra a aba **Processo Voigt** e use a seção **Decisão da proposta**, localizada entre **Checklist de admissão** e **Integração**. Essa seção e seus botões só aparecem quando a candidatura está ativa na etapa de proposta, ainda não foi decidida e não tem empregado vinculado. Fora dessa etapa, as ações não são exibidas.
- Se a seção não aparecer mesmo com o botão de etapa mostrando **Proposta e contrato de experiência**, confirme que o usuário pertence ao grupo Voigt Manager e que o gate da etapa está configurado como **Etapa de decisão da proposta Voigt**. Atualize o addon para a versão instalada mais recente em **Apps > Voigt Recruitment Process > Atualizar**, recarregue o formulário e abra novamente a aba **Processo Voigt**. Uma versão anterior tinha uma condição de visibilidade que lia um subcampo da etapa não disponível no navegador; reinstalar aquela versão repetia a mesma configuração.
- Para aceite, clique **Aceitar proposta e contratar**. O sistema cria ou reutiliza a única etapa global **Integração / acompanhamento (RQ 006)**, sem vínculo exclusivo com vaga ou empresa. O Odoo cria o registro nativo de empregado, vincula-o à candidatura, move-a para a etapa compartilhada e cria uma única Integração RQ 006. A ação é transacional: se qualquer parte falhar, a operação é revertida e a candidatura não avança.
- Para recusa, clique **Recusar proposta e enviar ao banco de talentos**. Na janela, selecione o motivo formal e o banco de talentos ativo da empresa; confirme. O Odoo encerra/arquiva a candidatura como recusada e preserva um perfil sem vínculo com a vaga no banco selecionado. Não é criado empregado nem RQ 006.
- Enquanto a proposta estiver pendente, o statusbar de etapas fica somente leitura. Não é possível mover a candidatura manualmente para uma fase anterior ou posterior. A etapa seguinte só é alcançada pelo aceite concluído, depois de criado o empregado. Se a criação do empregado ou da integração falhar, a operação é revertida e a candidatura permanece na proposta aguardando decisão.
- Depois da recusa, a candidatura fica arquivada e sua etapa é imutável. Não tente reativar nem reaproveitar esse registro. Se a pessoa participar de outro processo seletivo, crie uma nova candidatura e siga o fluxo desde o início.
- Não use **Criar empregado** nesta etapa. O botão nativo fica oculto, e o servidor impede a criação fora da ação de aceite. Os botões comuns de recusa/arquivamento e inclusão manual no banco também ficam ocultos para evitar fechar a candidatura sem registrar motivo e destino.
- No aceite, o sistema usa a etapa global **Integração / acompanhamento (RQ 006)**, compartilhada entre vagas. Se ela ainda não existir, será criada sem vínculo exclusivo com uma vaga. A versão `20.0.1.1.52` consolida durante a atualização as antigas etapas Voigt de integração e move as candidaturas contratadas para a coluna comum. Não configure uma etapa de integração para cada vaga.
- A integração é criada automaticamente e aparece em **Processo Voigt > Integração** e no menu **Processo Voigt > Integração RQ 006**. Não crie uma linha manual.
- Ao abrir o registro, confira o título **Integração RQ 006 - nome do candidato** no topo. Esse texto identifica a pessoa e o processo; `voigt.onboarding, número` é apenas a referência técnica do banco de dados e não deve ser usado como orientação para o usuário.
- Antes do início das atividades, RH/DP deve concluir o registro e o contrato no app Funcionários/Contratos, conforme a configuração da empresa. O RQ 006 organiza treinamento e acompanhamento; não substitui cadastro trabalhista, contrato ou folha.
- **Breadcrumb:** `Recrutamento > Processo Voigt > Integração RQ 006 > abrir a integração do candidato`
- Confira **Data de admissão**, perfil e datas padrão de avaliação (15 e 30 dias depois). Em **Acompanhamento**, selecione **Responsável pelo acompanhamento**. Ele receberá os dois eventos e seus lembretes internos no Calendário. As datas são editáveis; PO 017 e RQ 006 divergem sobre o primeiro prazo e a empresa deve decidir qual vale para produção.
- Clique **Abrir no Calendário** ao lado de cada data para conferir o evento de dia inteiro e o lembrete interno programado para um dia antes. Para reagendar, altere e salve o evento no Calendário; a data correspondente no RQ 006 é sincronizada. Se uma data deixar de se aplicar, limpe-a no RQ 006 para remover seu evento. O responsável precisa ter acesso ao Calendário. Notificações exibidas pelo navegador dependem das preferências do usuário e do próprio navegador.
- Na candidatura, **Integração** aparece em tabela de largura total. O aceite cria ou reutiliza a etapa global, cria o empregado e inicializa uma única integração RQ 006 vinculada aos dois. Se o registro não aparecer, confira se o aceite foi concluído e se a candidatura está vinculada ao empregado.

### 10.11 Passo 8 - concluir treinamentos, liberação PRÁTICO e avaliação

No exemplo de Rebarbação, o perfil deve exibir **Área de produção = Acabamento / Rebarbação**, preenchida pelo sistema. Não troque para Moldagem.

- Na integração, marque **Treinamento de RH**, **Treinamento da Qualidade**, **Treinamento de Segurança** e **Treinamento operacional** somente para simular que foram realizados. Selecione um **Líder ou Anjo da Guarda** existente; se a base de treinamento não tiver, crie previamente um empregado fictício em `Funcionários > Funcionários` sem dados pessoais reais.
- Marque **Fichas técnicas e especificações repassadas**, **Tarefa específica do setor repassada sob supervisão** e **EPIs do posto e treinamento de uso conferidos**. Esses campos espelham requisitos gerais do RQ 006 e específicos de produção identificados nos documentos de admissão e descrição da vaga.
- Clique **Aprovar liberação PRÁTICO**. A auditoria deve mostrar **Aprovado por** e **Aprovado em**. Para Mecânico, use o perfil Mecânico e marque **Equipamentos e rotinas de manutenção aplicáveis repassados**; os campos de produção não se aplicam.
- Na lista **Habilidades e atitudes RQ 006**, preencha as nove habilidades e dez atitudes. Para apenas demonstrar o salvamento, use nota fictícia `3 - Bom` em cada linha e registre notas de treinamento; não considere essa nota avaliação de pessoa real.
- Clique **Efetivar** para encerrar o exercício. Para acompanhamento, use **Acompanhar / adequar** e registre a próxima avaliação. Para demonstrar não efetivação, use outra candidatura fictícia e clique **Solicitar desligamento (RQ 078)**. Informe categoria, justificativa, aviso e datas; envie para aprovação. Uma pessoa diferente do solicitante aprova pela diretoria; outra pessoa aprova por RH/DP. Depois, clique **Registrar no Odoo**, confira motivo e datas na janela nativa **Fim da colaboração** e aplique ou agende a saída. A integração só passa a **Encerrado** quando o Odoo aplicar o desligamento. A ação exige as 19 linhas avaliadas.

### 10.12 Resultado esperado e solução de problemas

Ao final do caminho aprovado, deve existir RQ 077 **Aprovada**, vaga vinculada, candidatura aceita na etapa **Integração / acompanhamento (RQ 006)**, empregado Odoo vinculado, checklist obrigatório concluído, aptidão **Apto** e integração RQ 006 com PRÁTICO liberado e decisão auditada. Se a pessoa recusar a oferta, deve haver motivo de recusa, candidatura encerrada e perfil no banco de talentos, sem empregado/RQ 006. No caminho de desligamento durante a experiência, deve haver RQ 078 aprovada e registro nativo de fim de colaboração; a integração só fica **Encerrado** quando o Odoo aplicar a saída.

- **Erro ao salvar a nova requisição:** instale o upgrade de `voigt_hr_recruitment`, atualize a tela e tente de novo. Confirme que o formulário foi salvo e que a RQ 077 tem vaga vinculada; campos de aprovação são controlados pelos botões.
- **Aprovar setor/diretoria desabilitado ou erro de autop aprovação:** confira que a solicitação foi salva e enviada; o usuário de teste precisa ser membro de `base.group_system`. Para usuários regulares, use requisitante, gestor do setor e diretor diferentes.
- **A aba Processo Voigt ausente:** confirme o grupo **Voigt Recruitment Manager** e recarregue a candidatura.
- **Não consegue avançar:** confira o gate da etapa atual e os gates intermediários pulados. RH, técnica, duas avaliações de diretoria, avaliação organizacional e aptidão devem estar concluídas nas fases configuradas; documentos obrigatórios precisam estar verificados/dispensados; a RQ 077 deve estar aprovada antes da saída da conferência final. No checklist, **Solicitado** não significa recebido e **Recebido** não significa verificado: use **Registrar recebimento** e depois **Verificar**.
- **O aviso do gate aparece em inglês:** peça ao administrador para atualizar o addon para a versão instalada mais recente pela tela **Aplicativos**, confirmar que o idioma **Português (Brasil)** está instalado para o usuário e recarregar a candidatura. Essa atualização importa o catálogo pt_BR das mensagens dos gates.
- **A etapa não muda ao clicar:** a candidatura fica na fase anterior quando a validação do servidor encontra uma pendência. Leia o aviso, corrija o requisito na fase atual e clique novamente no nome da etapa de destino. A etapa é salva automaticamente quando a validação passa.
- **O kanban ainda mostra uma coluna de integração por vaga:** atualize o addon para `20.0.1.1.52` em **Aplicativos > Voigt Recruitment Process > Atualizar** e recarregue o quadro. A migração reúne as etapas RQ 006 contratadas e move as candidaturas existentes para a coluna comum.
- **Integração não criada:** confirme que a proposta foi aceita pelo botão **Aceitar proposta e contratar** e que o empregado está vinculado. A etapa e o registro RQ 006 são criados ou reutilizados pelo aceite; mover a candidatura manualmente não substitui essa ação.
- **Campo Banco de talentos fica em “Carregando…” ao recusar proposta:** atualize o addon para `20.0.1.1.51` em **Aplicativos > Voigt Recruitment Process > Atualizar**, recarregue a candidatura e abra novamente o assistente. A lista mostra somente bancos ativos globais ou vinculados à mesma empresa da candidatura.
- **Solicitação RQ 078 não pode ser registrada:** confira as duas aprovações por pessoas diferentes, motivo nativo de desligamento selecionado e os grupos Voigt Recruitment Manager e Funcionários / Usuário (`hr.group_hr_user`) para quem abrir a saída nativa. A janela nativa também exige empregado elegível conforme o estado de contrato; RH/DP deve regularizar o cadastro antes de aplicar o fim da colaboração.
- **Não vê o menu Avaliações de aptidão:** entre como Administrator de sistema (base.group_system) ou atribua o grupo **Voigt Occupational Health** ao usuário de saúde designado.
- **A aba Matriz de Competências não aparece:** confirme que o usuário tem **Recrutamento / User** e que a candidatura está associada a uma vaga. Se a lista abrir vazia, peça ao Voigt Manager para validar o perfil e cadastrar/ajustar as competências no formulário da vaga.
- **Matriz de vaga antiga continua com dados anteriores:** isso é intencional; o upgrade semeia somente vagas vazias. Compare a fonte e a revisão, depois atualize explicitamente as linhas com o RH, sem reaplicar o modelo sobre uma matriz já utilizada.

## 11. Referências operacionais e pontos de conferência

Antes de cada implantação/uso real, conferir: versão Odoo 20.0; dependência `hr_recruitment`; versão vigente da PO/RQs e TAB 01; disponibilidade de perfis e templates atuais; grupos de usuário; gates das etapas; ligação da vaga à RQ; e backup do banco. A etapa contratada RQ 006 é única e global. Atualize o addon para consolidar as antigas colunas antes de validar o kanban. Em dúvidas, prevalece a política corporativa aprovada, não a configuração inicial dos templates.

Este guia descreve o comportamento da versão implementada. A instalação foi exercitada na instância local e banco de teste do repositório, não em Odoo.sh ou produção. O relatório e o código permanecem sem commit, para revisão do solicitante.

## 12. Pontos para validação antes do piloto

1. Confirmar com RH/DP e Qualidade se PO 017 Rev. B, RQ 006/052/077/078/079/081 e RQ 077 Rev. A continuam vigentes; os formulários SGQ foram localizados em `0-Em análise`. Resolver também a divergência do prazo de avaliação inicial.
2. Obter a TAB 01 vigente e mapear requisitos/evidências por cargo. Não foi localizado um arquivo vigente com esse nome no conjunto analisado. As matrizes iniciais de Auxiliar de Produção e Mecânico são resumidas a partir das descrições de vaga e das fichas de habilidades/atitudes identificadas, e precisam de revisão de RH/gestores antes de uso seletivo real.
3. RH/DP deve revisar e completar o checklist RQ 052; os templates iniciais são intencionalmente mínimos.
4. Segurança/medicina do trabalho deve validar quem recebe o grupo de aptidão, os dados mínimos expostos nesse modelo restrito e a conclusão ocupacional necessária.
5. Definir a ordem dos estágios com RH, adicionar ou mapear as fases de diretoria, avaliação organizacional e aptidão ocupacional e associar as travas por vaga. A etapa global de integração RQ 006 é criada pelo fluxo de aceite se estiver ausente.
6. RH/DP deve confirmar os campos, níveis de aprovação, motivos e prazos da RQ 078. Configure motivos nativos do Odoo compatíveis com a política interna e teste o fluxo com empregado fictício.
7. Validar os critérios do Mecânico e os perfis de Rebarbação/Moldagem com os gestores das áreas. Nenhuma regra clínica, física ou de aparência foi automatizada.
8. Fazer UAT com usuários reais, matriz de acesso aprovada, política de retenção e base sintética. Os testes locais não são aceite operacional nem confirmação de conformidade legal.
9. Revisar os modelos da matriz por perfil e as linhas de cada vaga: o addon identifica automaticamente apenas Auxiliar de Produção nos departamentos Moldagem, Rebarbação/Acabamento e Mecânico de Manutenção com nome compatível. Casos ambíguos, como Auxiliar de Produção na Macharia, não recebem um perfil inferido automaticamente; confirmá-los manualmente com a liderança.

O addon permanece sem commit, conforme solicitado.
