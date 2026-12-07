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

As travas disponíveis cobrem entrevista RH, entrevista técnica, duas entrevistas da diretoria por avaliadores diferentes, avaliação organizacional, aptidão ocupacional, checklist admissional e aprovação final da RQ 077 com checklist e aptidão. Cada trava é verificada ao sair da fase configurada; se o usuário pular fases, as travas intermediárias também são verificadas. As validações ficam no servidor, não somente na interface Kanban.

### 3.5 Aptidão ocupacional e proteção de dados

Foi criado o grupo `Voigt Occupational Health` e um modelo separado (`voigt.occupational.assessment`) para registrar a solicitação e a conclusão. A equipe de saúde não recebe ACL de leitura de `hr.applicant`: vê somente nome, vaga e dados de auditoria expostos no modelo restrito de aptidão. O recrutamento acessa o resultado agregado no candidato como `Não solicitado`, `Pendente`, `Apto` ou `Inapto`; não há campos para diagnóstico ou prontuário. O resultado é gravado por ações autorizadas e mantém responsável/data. As etapas de admissão/proposta exigem `Apto`. A interface orienta expressamente a não incluir informação clínica.

As descrições antigas incluem idade, estado civil, filhos, moradia, barba e uso de óculos. Esses dados não foram adicionados como filtros nem como campos de avaliação. Restrições ocupacionais e adequações devem ser definidas por RH e profissionais de Segurança/Saúde do Trabalho para cada posto, com análise de acessibilidade e da legislação aplicável.

### 3.6 Integração RQ 006 e critérios de função

O botão **Aceitar proposta e contratar** usa a criação nativa do Odoo para gerar e vincular o empregado e então conduz a candidatura à única etapa **Integração / acompanhamento (RQ 006)** marcada como **Hired Stage**. Nessa etapa o addon cria o registro `voigt.onboarding` ligado ao `employee_id`; a criação direta de RQ 006 sem empregado é bloqueada. O empregado passa a ser o registro mantido no app Funcionários durante o treinamento. Contrato, remuneração e folha dependem dos apps e configurações correspondentes; este addon não calcula salário nem executa folha. A recusa segue um fluxo separado: motivo formal, banco de talentos, candidatura recusada/arquivada e nenhum empregado/RQ 006.

Para Rebarbação/Moldagem, a liberação prática requer área compatível com o perfil, treinamento da tarefa do posto e conferência de EPIs. Para Mecânico, exige registro do treinamento aplicável aos equipamentos/rotinas da função. Os treinamentos administrativos, de Qualidade, Segurança, operação, informação documentada e responsável operacional são requisitos gerais para liberar o item PRÁTICO.

O módulo gera as 9 linhas de habilidades e 10 de atitudes do RQ 006 com escala 0, 1, 3 ou 5. **Efetivar** e **Acompanhar/adequar** exigem todas as linhas avaliadas e gravam responsável e horário. Para não efetivar, **Solicitar desligamento (RQ 078)** abre solicitação com justificativa e dados de aviso/data. Ela exige aprovações distintas de diretoria e RH/DP; depois de aprovada, **Registrar no Odoo** abre a tela nativa de fim de colaboração, preenchida com motivo, data e justificativa. A integração só recebe estado **Encerrado** depois que o registro nativo de desligamento for aplicado. Esse caminho não substitui análises, cálculos, comunicações ou obrigações legais do RH/DP.

**Divergência documental:** PO 017 Rev. B orienta avaliar após uma semana completa; RQ 006 Rev. A indica prazo de 15 a 30 dias. Como os documentos disponíveis não resolvem qual revisão prevalece, o sistema usa 15 dias por ser o valor inicial mais próximo indicado pelo formulário RQ 006 e permite ajuste pelo responsável. RH/Qualidade deve confirmar e atualizar esse padrão antes do piloto.

### 3.7 Matriz de competências por posição

Foram adicionados `voigt.job.competency.template` (modelo reutilizável por perfil) e `voigt.job.competency` (linhas próprias da posição). Cada linha armazena categoria, descrição, nível esperado e documento de origem. A matriz fica no formulário da vaga e aparece em aba somente leitura na candidatura. O recrutador consulta as expectativas do cargo; RH/Voigt Manager edita modelos e exceções por vaga. Não foi encontrado um arquivo vigente identificado como **TAB 01/Matriz de Competências**. Por isso, os registros iniciais resumem somente conteúdo explícito das descrições e fichas citadas na seção 2, usam referências rastreáveis e precisam ser revisados antes de virarem critérios seletivos formais.

Na instalação e na migração `20.0.1.1.4`, o addon semeia posições existentes de forma conservadora. Identifica Auxiliar de Produção apenas quando o departamento indica Moldagem ou Rebarbação/Acabamento e identifica Mecânico de Manutenção pelo nome compatível. Vagas com matriz existente nunca recebem duplicatas nem sobrescrita. Quando o perfil é alterado em uma vaga vazia, as linhas ativas do modelo são copiadas. Alterar um modelo não altera posições já instanciadas. Casos ambíguos, por exemplo Auxiliar de Produção na Macharia, exigem confirmação manual do RH.

Na aba **Processo Voigt** da candidatura, os grupos seguem prioridade de uso: **Avaliações do processo seletivo**, **Checklist de admissão**, **Aptidão ocupacional** e **Integração**. A lista de avaliações usa um grupo de coluna única para ocupar toda a largura disponível; as seis colunas de dados têm a mesma largura mínima em pixels e o Odoo distribui o espaço do navegador entre elas. Tipo de avaliação, avaliador, revisão e resultado usam a classe nativa de texto de lista para quebrar conteúdo em linhas, reduzindo truncamentos e rolagem horizontal. A relação usa `nolabel="1"`, pois o título do grupo já identifica o conteúdo. Para abrir um registro, a lista usa o controle nativo de abertura de formulário do Odoo. Esse controle salva a candidatura e as linhas editadas antes de abrir a avaliação, preservando as validações e evitando uma ação de servidor sobre uma linha ainda não gravada. A lista continua editável e a largura, quebra de texto e ordem das seções são verificadas na arquitetura resolvida por teste. A revisão `20.0.1.1.11` abre um assistente de justificativa condicional e restringe a pontuação numérica às avaliações QAE. Entrevistas usam parecer e critérios, evitando sugerir um cálculo que não se aplica. A versão `20.0.1.1.12` acrescenta no cabeçalho da candidatura os resultados calculados e somente leitura das avaliações RH e técnica; as propriedades dinâmicas antigas com esses rótulos são ocultadas sem afetar as demais propriedades. Essa versão também posiciona **Detalhes** depois de **Matriz de Competências** e antes de **Nota**. A revisão `20.0.1.1.10` corrige também o nome do registro da avaliação: como o modelo não tinha um campo de identificação, o cabeçalho mostrava `voigt.applicant.assessment,<id>`. A implementação de `_compute_display_name` exibe agora `Tipo da avaliação - Nome da candidatura`, atualizando o título quando o tipo ou nome da candidatura mudar. Essa é a extensão prevista pelo ORM para personalizar o nome exibido do registro. Consulte [arquitetura de views do Odoo 20](https://www.odoo.com/documentation/20.0/developer/reference/user_interface/view_architectures.html), [API ORM do Odoo 20](https://www.odoo.com/documentation/20.0/pt_BR/developer/reference/backend/orm.html) e [Calendário do Odoo](https://www.odoo.com/documentation/20.0/applications/productivity/calendar.html).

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

Os testes usam `BaseCommon` do Odoo, ficam importados em `tests/__init__.py` e são executáveis pela infraestrutura `TransactionCase` do Odoo. Foram exercitados:

- criação e aprovação em duas etapas da solicitação, mudança que exige aprovação nova e bloqueio de alteração direta do estado;
- campos obrigatórios da substituição, aceitação dos valores iniciais `draft` e campos de aprovação vazios enviados pelo formulário;
- fluxo ponta a ponta executado pelo perfil Administrator: requisição com cargo selecionado e duas aprovações próprias, vaga ligada à RQ, candidatura, gates RH/técnico/admissão/proposta, checklist, aptidão, estágio contratado, integração RQ 006, liberação PRÁTICO e avaliação final;
- exceção de administrador para aprovação condicional própria e resultado ocupacional;
- travas de etapa por avaliação e aptidão, criação automática do checklist e bloqueio de escrita direta no resultado ocupacional;
- cálculo do corte QAE 01, atualização da nota e liberação condicional;
- critérios técnicos gerados para Mecânico;
- recusa de liberação PRÁTICO sem os treinamentos e requisitos do posto;
- checklist de habilidades/atitudes RQ 006 e conclusão da decisão final.
- matriz de competências: inferência segura de perfil em cargos legados, execução da semeadura, cópia idempotente do template, manutenção de alterações locais e ACL diferenciando leitura do recrutador e CRUD do Voigt Manager;
- ordem e visibilidade das abas Processo Voigt/Matriz de Competências, incluindo a visualização do recrutador e a ficha detalhada somente leitura.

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

**Resultado final da validação anterior:** 16 testes do módulo; `0 failed, 0 error`. **Revalidação de 01/12/2026:** 29 testes para a versão com RQ 077 e formulário da vaga; `0 failed, 0 error`. Na versão `20.0.1.1.4`, o upgrade carregou modelos, templates, ACLs, menus e views e executou a migração da matriz. Na revisão `20.0.1.1.5`, o banco descartável `voigt_hr_recruitment_test2` reportou `34 tests`, `0 failed`, `0 error`. Na revisão `20.0.1.1.6`, a suíte foi executada novamente no mesmo banco: `34 post-tests`, `0 failed`, `0 error`. A revisão `20.0.1.1.7` adicionou a abertura do formulário completo da avaliação na linha. A revisão `20.0.1.1.8` integrou o agendamento ao Calendário; a suíte registrou `35 post-tests`, `0 failed`, `0 error`. Na revisão `20.0.1.1.9`, os grupos da candidatura foram ordenados por prioridade, a relação de avaliações ganhou largura total e o controle de abrir foi substituído por um botão compacto. **A versão `20.0.1.1.10`** personaliza o título do registro de avaliação e testa seu valor e atualização quando mudam tipo ou candidatura. A versão `20.0.1.1.11` abre um assistente transient para registrar motivo e acompanhamento da aprovação condicional, com ACL para Voigt Manager, e exibe pontuação somente nos QAE. A versão `20.0.1.1.12` calcula os resultados resumidos de RH/técnica a partir da avaliação mais recente, oculta propriedades dinâmicas antigas com esses rótulos e move a aba **Detalhes** para depois de **Matriz de Competências** e antes de **Nota**. A versão `20.0.1.1.13` expande a lista de avaliações à largura disponível, distribui igualmente a largura mínima das colunas de dados e ativa a quebra de linha dos textos longos. A versão `20.0.1.1.14` empilha os resultados de entrevista RH e técnica na mesma coluna do cabeçalho e posiciona o título **Avaliações do processo seletivo** acima da tabela. A versão `20.0.1.1.15` aplica ao **Checklist de admissão** o mesmo padrão visual da lista de avaliações. A versão `20.0.1.1.16` corrige os gates para validar os requisitos da etapa que está sendo concluída antes de avançar, verificando também etapas protegidas intermediárias que tenham sido puladas. A versão atual `20.0.1.1.17` traduz as novas mensagens dos gates no catálogo pt_BR e salva a etapa assim que o usuário a seleciona no status da candidatura, executando a validação sem um segundo clique em **Salvar**. A suíte completa foi executada em `voigt_hr_recruitment_test2`: `47 post-tests`, `0 failed`, `0 error` (49 testes reportados nas estatísticas do módulo, incluindo testes de instalação). Os testes cobrem justificativa condicional, permissões, auditoria da aprovação, campos QAE, resumos e disposição em coluna dos resultados de entrevista, ocultação das propriedades dinâmicas, ordem de abas e seções, título acima da lista, largura e quebra das tabelas de avaliações e checklist, preservação das ações, permissões e ordenação de documentos, botão de abrir, agendamento/sincronização de evento, gates de RH/técnica/admissão ao sair das respectivas etapas, etapas intermediárias puladas, retorno para etapa anterior, widget de troca imediata de etapa e tradução da mensagem pt_BR, matriz e vagas existentes. O comando usou o PostgreSQL local em `127.0.0.1:15432` e porta HTTP temporária `8071`; a base espelhada `odoo` não foi atualizada nem usada nos testes.

Na versão `20.0.1.1.22`, foram adicionados testes do aceite transacional (empregado, etapa hired de integração e criação única do RQ 006), recusa com motivo e preservação do talento no banco selecionado, bloqueio de criação nativa de empregado fora do aceite, bloqueio de entrada manual na integração e visibilidade dos dois botões de decisão na etapa correta. A execução completa do runner `Voigt Odoo Local (Testes voigt_hr_recruitment)` concluiu com **59 post-tests, 0 falhas e 0 erros** em banco temporário `voigt_ide_tests`; o banco persistente `odoo` não foi utilizado na execução.

Na versão `20.0.1.1.23`, o gate **Exige decisão válida de aderência à matriz** exige a propriedade dinâmica de seleção configurada na empresa quando a candidatura sai de **Novo / triagem** (inclusive ao pular essa etapa). A migração atribui o gate ao estágio com esse nome quando ele ainda não tem controle Voigt. **Atende aos requisitos avaliados** libera o avanço; **Exceção em análise** exige texto na aba **Nota**; **Pendente** e **Não atende aos requisitos avaliados** impedem a passagem e exibem uma ação de encerramento. O assistente registra motivo e banco de talentos escolhido, arquiva a candidatura e preserva o perfil no banco. O campo é identificado pelo rótulo e suas opções pelo texto, sem depender dos IDs gerados pelo Odoo. Foram adicionados testes para decisão ausente, aprovação, exceção com/sem nota, Pendente/Não atende e a inclusão no banco. A suíte completa foi executada pelo runner local em banco temporário `voigt_ide_tests`: **64 post-tests, 0 falhas e 0 erros**. A base persistente `odoo` não foi usada.

Na versão `20.0.1.1.24`, quando a vaga não possui linhas em **Matriz de Competências**, o campo de aderência recebe automaticamente a opção **Atende aos requisitos avaliados** ao selecionar/salvar a vaga. Candidaturas existentes sem decisão também recebem o valor na migração; valores explícitos já registrados são mantidos. O resumo calculado reflete o mesmo padrão para vagas sem matriz e a triagem pode prosseguir, deixando as competências para as etapas seguintes. Foram adicionados testes para preenchimento no formulário, na criação, para candidaturas antigas ao tentar avançar e para preservação de uma decisão explícita. A suíte executada pelo runner local em `voigt_ide_tests` concluiu com **68 post-tests, 0 falhas e 0 erros**; o upgrade da base local `odoo` também carregou a migração `20.0.1.1.24` sem erro.

Na versão `20.0.1.1.25`, **Aderência à Matriz de Competências** passa a ser exibida como um campo de seleção próprio no cabeçalho da candidatura. O valor continua gravado na propriedade dinâmica da empresa para manter compatibilidade com os gates e os registros existentes; essa propriedade é ocultada do editor genérico para evitar dois controles com o mesmo significado. A migração preserva os valores já gravados. O controle deixa explícito que há uma decisão selecionável e usa os rótulos configurados nas opções. Foram adicionados testes da arquitetura e do rótulo do campo visível, da gravação pelas quatro opções com chaves internas opacas, e da preservação de outras propriedades. Na revisão manual, o seletor foi aberto duas vezes na mesma candidatura, continuou visível depois de alternar entre as abas **Matriz de Competências** e **Processo Voigt**, e persistiu a decisão após recarga. O runner local `Voigt Odoo Local (Testes voigt_hr_recruitment)` concluiu com **71 post-tests, 0 falhas e 0 erros** no banco temporário `voigt_ide_tests`; o banco persistente `odoo` não foi usado nos testes.

Na versão `20.0.1.1.26`, os cabeçalhos das colunas da matriz de competências usam rótulos explícitos em português (`Categoria`, `Nome`, `Nível esperado` e `Documento de referência`), evitando que dependam de uma tradução genérica do Odoo. A validação automatizada verifica os dois modelos de competência, usados na matriz da vaga e nos modelos de perfil. A suíte completa concluiu com **72 post-tests, 0 falhas e 0 erros** no banco temporário `voigt_ide_tests`; a instância persistente `odoo` foi atualizada com sucesso para a revisão `.26`. A conferência manual na candidatura fictícia confirmou os rótulos do cabeçalho, a ausência de `Category` em inglês e o seletor de aderência abrindo novamente após alternar entre abas. O resultado salvo não foi alterado durante essa conferência.

Na versão `20.0.1.1.27`, uma tentativa de avançar com a aderência vazia não deixa mais o statusbar mostrando a etapa de destino que o servidor rejeitou. O seletor de aderência usa um botão de abertura explícito, então as opções aparecem no primeiro clique mesmo quando o campo está vazio após o aviso de validação. A correção restaura apenas a etapa rejeitada no formulário, preservando os demais campos editados. Foram executados **73 testes de backend, sem falhas ou erros**, e **2 testes de interface HOOT, com 5 asserções aprovadas**. Na conferência ponta a ponta da candidatura fictícia 660, tentar ir de **Novo / triagem** para **Entrevista RH** com o campo vazio exibiu o bloqueio; após fechar o aviso, a etapa continuou em **Novo / triagem** e o primeiro clique em **Selecione uma decisão** abriu as quatro opções. A escolha **Atende aos requisitos avaliados** foi salva sem avançar a etapa.

Na versão `20.0.1.1.28`, o grupo **Resultados das entrevistas** reúne, nesta ordem, **Aderência à Matriz de Competências**, **Entrevista RH**, **Entrevista técnica**, **Resultado QAE (RQ 079 / RQ 081)** e **Conferência documental (RQ 052)**. Cada controle ocupa a largura disponível no formulário, mantendo os rótulos alinhados à esquerda e eliminando a distribuição anterior em colunas que deixava um grande espaço vazio. O resultado QAE é calculado pela avaliação QAE 01/02 mais recente; fica vazio até existir uma avaliação e, depois, acompanha seu estado. O resultado documental é calculado a partir dos itens obrigatórios do checklist: **Não iniciada**, **Pendente**, **Parcial** ou **Concluída**. Esses dois resumos são somente leitura e acompanham as ações existentes nas avaliações e no checklist. As propriedades dinâmicas antigas com esses rótulos ficam ocultas sem apagar seus dados; o upgrade aplica a ocultação também às empresas já existentes. Foram acrescentados testes para ordem, somente leitura, atualização do resumo QAE, estados do checklist e ocultação das propriedades duplicadas. A suíte completa executada pelo runner local concluiu com **75 post-tests, 0 falhas e 0 erros**. O upgrade `.28` foi aplicado à instância local e a candidatura fictícia 660 foi conferida no navegador: os cinco campos apareceram na ordem definida; QAE estava vazio sem avaliação e o resumo documental mostrava **Não iniciada**. A inspeção dos controles confirmou que QAE e conferência documental são renderizados como somente leitura e ocupam toda a largura do campo.

Na versão `20.0.1.1.29`, a tentativa inicial de posicionar o chatter abaixo do formulário não resolveu o layout em monitores largos: a classe nativa `o_xxl_form_view` continuava organizando formulário e chatter lado a lado. A versão `20.0.1.1.30` corrige esse caso: somente nos formulários dos modelos do processo Voigt, a composição XXL volta a ser vertical, a folha do formulário e o chatter usam a largura disponível e o histórico fica depois de todos os campos e abas. A regra nativa global do Odoo e os demais modelos permanecem intactos. A estrutura da view não é movida, preservando o visualizador de CV/anexos. Os botões **Enviar mensagem**, **Notas internas** e **Atividade**, a escrita de mensagens e notas, o envio de anexos e o agendamento de atividades mantêm o comportamento padrão. Foram adicionados testes para os modelos Voigt, para modelos fora do processo e para a classe que desativa a composição horizontal XXL. A suíte completa concluiu com **76 post-tests, 0 falhas e 0 erros**. Na validação visual em monitor de 2.480 px, a folha iniciou em `x=0`, ocupou 2.480 px e o chatter começou abaixo da folha também em `x=0`, ocupando 2.480 px.

Na versão `20.0.1.1.31`, quando uma tentativa de mudar de etapa é rejeitada por um gate, o widget restaura a etapa anterior e grava essa reversão automaticamente depois que o aviso é fechado. Isso limpa o estado de alteração pendente causado pela seleção otimista da etapa e evita pedir ao usuário outro clique no ícone de nuvem ou no controle de descarte. As demais edições do formulário enviadas junto com a tentativa permanecem na candidatura e são salvas com a etapa anterior. Se a gravação automática da reversão falhar por uma segunda validação ou por indisponibilidade, o erro original do gate continua sendo exibido e o Odoo mantém o indicador de alteração pendente para permitir nova tentativa. Foram adicionados testes para a restauração limpa e para a falha da gravação de recuperação sem ocultar a causa original. A suíte local concluiu com **76 testes do addon e 6 testes web, 0 falhas e 0 erros**.

Na versão `20.0.1.1.32`, uma avaliação criada pela lista inline recebe um tipo inicial no cliente conforme o gate da etapa atual: RH, técnica, diretoria ou organizacional; nas demais etapas, usa RH como sugestão inicial. O servidor também infere o tipo para criações sem valor enviadas por outras interfaces; no formulário completo o usuário pode corrigir o tipo, se necessário. Foram adicionados testes para o preenchimento sugerido por etapa. A suíte dessa revisão concluiu com **77 testes do addon e 6 testes web, 0 falhas e 0 erros**; a revisão `.32` foi carregada na base local `odoo`.

Na versão `20.0.1.1.33`, o controle **Visualização** da linha usa a abertura nativa de formulário do Odoo (`open_form_view`). Ao clicar, o cliente primeiro salva a candidatura e a avaliação inline; só depois abre a avaliação persistida. Isso elimina o aviso **Salve suas alterações primeiro** que ocorria porque o botão personalizado chamava diretamente uma ação de servidor enquanto o formulário ainda estava alterado. Em caso de erro real de validação no salvamento, o Odoo mantém o formulário aberto para correção. O teste de arquitetura confirma o controle nativo e a ausência da antiga ação de servidor na linha. A suíte local concluiu com **77 testes do addon e 6 testes web, 0 falhas e 0 erros**; a versão `.33` foi atualizada na base local `odoo`.

Na versão `20.0.1.1.34`, a lista de avaliações recebe uma classe visual própria para delimitar o estilo de suas ações. A suíte local concluiu com **77 testes do addon e 6 testes web, 0 falhas e 0 erros**; a versão `.34` foi atualizada na base local `odoo`.

Na versão `20.0.1.1.35`, o espaço de **Visualização** e da lixeira é reservado nos cabeçalhos reais usados pelo cálculo automático de largura do Odoo, além das células de cada linha. A tentativa anterior alterava as células, mas o Odoo fixava a grade pelas larguras dos cabeçalhos, que continuavam com 54 px e 12 px; por isso as ações ainda se sobrepunham. O novo ajuste força uma largura mínima de 7,5 rem para **Visualização** e 2,75 rem para a lixeira, somente nessa lista. Um teste web monta uma lista com as duas ações, mede as larguras renderizadas e confirma que a célula de abertura termina antes da lixeira. A suíte local concluiu com **77 testes do addon e web, 0 falhas e 0 erros**; a versão `.35` foi atualizada na base local `odoo`.

Na versão `20.0.1.1.36`, o campo padrão **Recrutador** fica oculto apenas no formulário da candidatura usado pelo processo Voigt, evitando duplicidade com **Entrevistadores**, que continua disponível para indicar as pessoas envolvidas na seleção. O campo e seus dados continuam no modelo e nas demais telas do Odoo; a alteração afeta somente sua exibição na seção principal do candidato. Um teste verifica que o campo está oculto e que **Entrevistadores** permanece no formulário. A suíte local concluiu com **78 post-tests, 0 falhas e 0 erros**; a versão `.36` foi atualizada na base local `odoo`.

Os avisos de `pdfminer.six` e `markdown2` ausentes vêm do ambiente de desenvolvimento e não impediram a instalação nem os testes do addon. A versão `20.0.1.1.25` também foi conferida manualmente no navegador local com uma candidatura fictícia; o resultado dessa validação está registrado no histórico desta revisão.

## 5.1 Internacionalização e idioma pt_BR

O screenshot apresentado mostrou cabeçalhos nativos das solicitações (“Name”, “Job Title”, “Department”, “Employment Type”, “Requester” e “State”) em inglês. O problema é resolvido pela camada de tradução padrão do Odoo: os rótulos originais dos campos e as mensagens continuam no idioma-fonte do código, e os correspondentes em português do Brasil são fornecidos em `i18n/pt_BR.po`. O arquivo `i18n/voigt_hr_recruitment.pot` foi exportado pelo comando oficial `odoo-bin i18n export` da base Odoo 20 local, cobrindo os termos extraídos de modelos, dados e views.

Para a tradução ser exibida, o idioma Português (Brasil) precisa estar instalado e selecionado na preferência de idioma do usuário que acessa o Odoo. As traduções de módulo são carregadas na instalação/atualização quando o idioma está instalado; por isso o guia inclui instalação do idioma, definição da preferência individual e upgrade do addon. A internacionalização não altera o idioma dos usuários nem força o idioma de toda a base.

Validação feita: ativação de `pt_BR` na base descartável `voigt_hr_recruitment_test2`, carregamento do arquivo pelo comando `i18n loadlang` e inspeção de metadados `fields_get` no ORM com contexto `lang=pt_BR`. Os seis campos visíveis no screenshot foram retornados como `Nome`, `Cargo solicitado`, `Departamento`, `Tipo de contratação`, `Solicitante` e `Estado`. Também foram conferidos `Perfil do processo Voigt` no `hr.job`, `Aptidão ocupacional Voigt` no `hr.applicant`, nome, resumo e descrição do módulo em **Apps**. Nesta alteração, o novo campo relacional e suas mensagens foram extraídos novamente com `odoo-bin i18n export`; as mensagens novas foram traduzidas em `pt_BR.po`. O `.po` inclui mensagens de modelo, campos, menus e ações; entradas que já são originalmente portuguesas mantêm o texto fonte e podem ter `msgstr` vazio, comportamento normal de gettext/Odoo. A instalação/atualização do módulo também atualiza as traduções dos idiomas instalados conforme a documentação.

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

Na tela **Apps**, a atualização usa o menu de ações do módulo e **Upgrade**. A desinstalação pode apagar registros do addon e módulos dependentes; faça snapshot e revise os efeitos antes de desinstalar. A versão `20.0.1.1.3` preenche propriedades RQ 077 em vagas já relacionadas; `20.0.1.1.4` cria a matriz e semeia vagas existentes quando o perfil é confiável; `20.0.1.1.5` reorganiza a seção Avaliações no formulário da candidatura; `20.0.1.1.6` documenta e testa a aprovação explícita da avaliação RH; `20.0.1.1.7` acrescenta a abertura do formulário da avaliação pela linha; `20.0.1.1.8` agenda entrevistas no Calendário e sincroniza reagendamentos; `20.0.1.1.9` prioriza o checklist após avaliações e substitui a legenda de abertura longa pelo botão **Abrir**; `20.0.1.1.10` mostra um título amigável para o registro de avaliação no cabeçalho; `20.0.1.1.11` coleta o motivo da aprovação condicional em um assistente; `20.0.1.1.12` sincroniza os resultados de RH/técnica para campos calculados somente leitura e reorganiza as abas; `20.0.1.1.13` amplia a lista de avaliações e melhora a leitura de suas colunas; `20.0.1.1.14` organiza os resultados de entrevista em uma coluna e coloca o título da lista acima; `20.0.1.1.15` aplica largura total e quebra de texto ao checklist de admissão sem alterar suas regras de operação; `20.0.1.1.16` corrige o momento de execução dos gates e impede que um avanço pule requisitos de etapas intermediárias. A migração da versão `20.0.1.1.12` oculta somente as propriedades dinâmicas com os rótulos **Entrevista RH** e **Entrevista técnica** para evitar duplicidade; não remove seus dados nem altera as demais propriedades. Como qualquer atualização, valide as migrações em cópia/snapshot antes de mudança de produção.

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
| Exige checklist admissional concluído | Todos os documentos obrigatórios estão `Verificado` ou `Dispensado` com justificativa. Configure em **Admissão/documentos**. |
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
| 7 | Admissão / documentos | Receber, verificar ou dispensar formalmente cada documento obrigatório | `Exige checklist admissional concluído` |
| 8 | Conferência admissional (RQ 052) | Conferir pacote admissional e aprovação da RQ 077 antes da formalização | `Exige RQ 077 aprovada, checklist e aptidão ocupacional` |
| 9 | Proposta e contrato de experiência (decisão da proposta) | Formalizar e apresentar a proposta/contrato pelos procedimentos de RH/DP; registrar a resposta do candidato | Gate `Etapa de decisão da proposta Voigt`; **Aceitar proposta e contratar** cria o empregado e encaminha à integração; **Recusar proposta e enviar ao banco de talentos** exige motivo e banco, encerra a candidatura e preserva o perfil |
| 10 | Integração / acompanhamento (RQ 006) — etapa contratada | Acompanhar treinamentos, avaliação PRÁTICO e período de experiência no cadastro do empregado | Esta é a única etapa **Hired Stage/Etapa contratada** da vaga; o sistema só a alcança após aceite e criação do empregado. As ações de efetivação/adequação seguem o RQ 006 |
| 11 | Desligamento RQ 078, quando necessário (processo próprio, fora das etapas de recrutamento) | Na integração do empregado, registrar motivo e justificativa, obter aprovações de diretoria e RH/DP e aplicar o fim de colaboração no Odoo | A solicitação é acompanhada em **Processo Voigt > Desligamentos RQ 078**; a integração só fica **Encerrada** quando o Odoo aplica o desligamento nativo |

A etapa antes chamada **Contratado** foi consolidada com **Integração / acompanhamento (RQ 006)**: existe uma única etapa final de contratação, e ela é a única marcada como **Hired Stage**. A etapa de proposta fica pendente até a resposta. O aceite cria empregado e integração; a recusa exige motivo e banco de talentos e encerra a candidatura. Os nomes da tabela orientam a configuração e podem ser adaptados aos nomes locais, mantendo a ordem e o gate na etapa cuja atividade precisa estar concluída. A configuração do addon disponibiliza os controles, mas não cria automaticamente colunas em uma base existente. A sequência foi comparada aos arquivos **PO 017 - Admissão, Demissão e Treinamento - Rev B (28/10/2020)**, **RQ 052 - Documentos para Admissão - Rev B (29/10/2020)**, **RQ 077 - Solicitação de Admissão - Rev A (29/10/2020)**, **RQ 078 - Solicitação de Demissão - Rev A (29/10/2020)** e **RQ 006 - Treinamento Introdutório - Rev A (07/07/2020)** na pasta `SGQ/0-Em análise`; como são arquivos marcados “Em análise” e datados de 2020, RH/DP deve confirmar sua vigência antes de tratar a sequência como procedimento oficial. O PO 017 também cita psicólogo e exame, mas esses pontos devem ser validados com as áreas responsáveis antes de criar etapas obrigatórias.
- No gate da diretoria, registre duas avaliações **Entrevista diretoria** aprovadas por usuários diferentes (Diretor Industrial e Gerente Administrativo, conforme o PO 017). Para a fase organizacional, registre **Avaliação organizacional** como apta/liberada condicionalmente; para exame, registre o resultado ocupacional **Apto** pelo grupo autorizado. Agende avaliações com data e hora no Calendário quando aplicável.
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

> **Antes de conferir vagas criadas antes desta versão:** atualize o addon **Voigt Recruitment Process** em **Aplicativos > localizar o addon > menu de ações > Atualizar**. A versão `20.0.1.1.22` acrescenta decisão de proposta (aceite com criação nativa de empregado e integração; recusa com motivo e inclusão no banco de talentos), consolida a etapa **Contratado** na etapa de integração como a única **Hired Stage** e inclui a permissão do assistente de recusa. A versão `20.0.1.1.21` cria RQ 006 somente depois de existir empregado vinculado, acrescenta a solicitação de desligamento RQ 078 ligada ao fluxo nativo de fim de colaboração do Odoo e disponibiliza gates para entrevistas da diretoria, avaliação organizacional e aptidão ocupacional. Consulte o histórico anterior no controle de versão do repositório. Depois do upgrade, recarregue as telas.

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
3. Preencha **Candidato** com `Camila Andrade - Candidata Fictícia Voigt` e **E-mail** com `camila.andrade.treinamento@example.invalid` apenas para demonstração. No formulário Voigt, **Recrutador** fica oculto para evitar duplicidade; use **Entrevistadores** para selecionar as pessoas que participarão da seleção, quando aplicável. O campo e seus dados continuam existindo no Odoo, mas não são necessários neste roteiro. O e-mail `.invalid` é fictício e não deve receber mensagens. Deixe telefone, LinkedIn e currículo vazios para o exercício. Na operação real, registre somente dados recebidos diretamente do candidato e permitidos pela política da empresa.
4. Confira **Cargo/Vaga**, **Empresa** e **Departamento**. Empresa/departamento podem ser preenchidos a partir da vaga; corrija somente se a RQ aprovada e a posição confirmarem outro valor. Mantenha a etapa inicial padrão **Novo** (ou o estágio inicial já configurado pela empresa) e clique em **Salvar**. Não avance a candidatura antes de executar as avaliações e completar os gates correspondentes.
5. Abra a candidatura recém-criada, confira seu nome e cargo e abra a aba **Processo Voigt**. O addon gera para cada nova candidatura os itens ativos do checklist que sejam globais (`all`) ou correspondam ao perfil da vaga: neste exemplo, **CPF**, **Documento oficial de identificação** e **Comprovante de endereço** são obrigatórios; comprovante de escolaridade é opcional. A qualificação técnica adicional aplica-se ao perfil Mecânico.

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

O mesmo grupo apresenta, após as duas entrevistas, **Resultado QAE (RQ 079 / RQ 081)** e **Conferência documental (RQ 052)**, ambos somente leitura e ocupando a largura disponível no formulário. O resumo QAE fica vazio até haver avaliação e então acompanha a avaliação QAE 01 ou QAE 02 mais recente, mostrando seu estado (**Pendente**, **Apto**, **Inapto** ou **Condicional em análise**). Registre ou altere esse resultado abrindo a avaliação QAE correspondente e usando suas ações; não edite o resumo no cabeçalho. A conferência documental resume somente os itens obrigatórios do checklist RQ 052: **Não iniciada** quando nenhum foi solicitado, **Pendente** enquanto os solicitados aguardam conferência, **Parcial** quando algum já foi recebido/conferido mas ainda há pendências, e **Concluída** quando todos foram verificados ou formalmente dispensados. Para avançar, continue registrando recebimento, verificação ou dispensa na tabela **Checklist adicional**; o resumo não substitui nem altera as validações dessa etapa.

**Ordem das abas e histórico da candidatura:** para Voigt Manager, **Processo Voigt** e **Matriz de Competências** aparecem primeiro, seguidas por **Detalhes**, **Nota** e **Habilidades**. Para usuários sem acesso ao Processo Voigt, a aba confidencial fica oculta; a sequência visível começa por **Matriz de Competências**, depois **Detalhes** e **Nota**. Assim, a informação do processo e a referência do cargo ficam antes das abas gerais. Na versão `20.0.1.1.30`, mensagens, notas internas, atividades e histórico de alterações ficam abaixo do formulário nas telas do processo Voigt, inclusive em monitores largos. A folha do formulário (campos e abas) ocupa a largura disponível na parte superior; role a página para encontrar o chatter, também em largura integral, abaixo dela. Os botões nativos **Enviar mensagem**, **Notas internas** e **Atividade** continuam disponíveis ali; use **Enviar mensagem** para comunicação, **Notas internas** para observações visíveis somente à equipe e **Atividade** para criar um lembrete ou tarefa. Se houver um CV anexado, o Odoo conserva o visualizador nativo e o chatter continua depois do formulário. Nos outros modelos do Odoo, o layout não é alterado.

O **Voigt Recruitment Manager** pode definir o perfil e editar linhas no formulário da vaga, além de manter os modelos. Recrutadores comuns podem consultar o perfil e a matriz da própria empresa e da candidatura, sem permissão para alterar o perfil ou critérios. A matriz por vaga é copiada do modelo quando um perfil é aplicado a uma posição sem linhas; edições existentes nunca são substituídas automaticamente. O administrador pode criar, editar e excluir linhas; para rastreabilidade, registre a revisão e a fonte em cada linha e siga o controle documental de RH.

- Se a aba **Processo Voigt** não aparecer, confira que o usuário conectado tem **Voigt Recruitment Manager**; a aba é restrita por grupo.

**Ordem visual da aba Processo Voigt:** os blocos continuam em **Avaliações do processo seletivo**, **Checklist de admissão**, **Aptidão ocupacional** e **Integração**. A integração não pode ser criada manualmente na candidatura; o botão de aceite cria o empregado pelo fluxo nativo e move a candidatura à etapa de integração **Hired Stage**, acionando o RQ 006. Depois disso, o cadastro do empregado é a referência para o treinamento. As listas de avaliação, checklist, aptidão e integração ocupam a largura disponível e preservam suas ações e regras próprias. Para recrutadores sem acesso ao Processo Voigt, a matriz de competências continua em sua aba própria conforme o item 10.7.1.

**Título do formulário de avaliação:** ao clicar em **Abrir**, o cabeçalho mostra o tipo da avaliação e o nome da candidatura (por exemplo, **Entrevista RH - Camila Andrade - Candidata Fictícia Voigt**). Se o formulário ainda mostrar `voigt.applicant.assessment,<número>`, atualize o addon para a versão `20.0.1.1.10` e recarregue a página. O nome é calculado a partir dos dados vinculados, não é um campo que o usuário precise preencher.

### 10.8 Passo 5 - registrar e aprovar avaliações

As avaliações também aparecem no primeiro bloco da aba **Processo Voigt**, facilitando o início da triagem. Abra ou crie a avaliação correspondente antes de mover a candidatura para a próxima etapa; o posicionamento visual não remove os gates nem altera a ordem lógica do processo.

> **Importante: preencher a linha não aprova a avaliação.** A avaliação é um registro independente ligado à candidatura. Para entrevistas, o resultado começa como **Pendente** e precisa ser gravado pela ação **Marcar apto** (ou **Marcar inapto**) no formulário da avaliação. O campo de resultado é protegido contra edição direta. Só depois de o formulário mostrar **Apto** a candidatura pode entrar em uma etapa que exija aprovação de RH.

**Avaliação de RH**

- **Breadcrumb:** `Recrutamento > Candidaturas > abrir Camila Andrade - Candidata Fictícia Voigt > Processo Voigt > Avaliações`
- Clique **Adicionar uma linha**. O tipo sugerido acompanha a etapa da candidatura: **Entrevista RH** na triagem, **Entrevista técnica** na etapa técnica, **Entrevista diretoria** na etapa de diretoria e **Avaliação organizacional** na etapa correspondente. Nas demais etapas, a sugestão inicial é **Entrevista RH**; confira ou altere o tipo antes de concluir o formulário. Preencha na linha, se desejar, **Avaliador**, **Data e hora da avaliação** e **Revisão** (ex.: `PO 017 Rev. B - roteiro de treinamento`). O parecer não é um campo da linha inline; informe-o depois no formulário completo, na aba **Parecer**. Para abrir o formulário completo imediatamente, clique em **Visualização** no fim da linha: o controle nativo primeiro grava a candidatura e a avaliação, depois abre o registro. Não é necessário clicar antes no ícone de nuvem. Se o salvamento encontrar um campo inválido, o formulário continua aberto para que você corrija o dado indicado. Escolha o horário local da entrevista; o seletor padrão do Odoo tem precisão de minutos e grava os segundos como `00`. Ao gravar um horário, o addon cria automaticamente uma reunião de uma hora no Calendário, atribuída ao avaliador, com lembrete Odoo de 15 minutos. O evento fica confidencial e o candidato não é incluído como convidado.
- Para abrir o formulário completo, clique em **Visualização** no fim da linha. A coluna reserva espaço próprio, separado do ícone de lixeira. O controle nativo salva alterações pendentes antes de abrir o formulário. **Não clique duas vezes no campo Tipo de avaliação**: esse campo é editável na lista e o duplo clique abre sua lista de opções, como na captura. No formulário, confira se **Candidata** é Camila e **Tipo de avaliação** é **Entrevista RH**. Na aba **Parecer**, registre o comentário e salve; em seguida, clique **Marcar apto**. Aguarde o retorno do Odoo e confirme que o status no cabeçalho passou para **Apto**; feche o formulário da avaliação.
- Na tela da avaliação, o botão **Abrir no Calendário** abre o evento relacionado. Também é possível localizar o compromisso em **Calendário > Reuniões** ou na agenda semanal/mensal do app Calendário. Para reagendar, altere o início no campo **Data e hora da avaliação** ou mova o evento no Calendário; as duas telas são sincronizadas. O evento tem uma hora por padrão. No evento, o avaliador pode ajustar a duração e os participantes internos. O lembrete é uma notificação Odoo 15 minutos antes, sujeito às preferências de notificação do usuário e aos serviços agendados da instância. A pessoa candidata não é convidada automaticamente.
- De volta à candidatura, confirme que a linha ainda aparece como **Entrevista RH / Apto**. Salve a candidatura novamente se o ícone de nuvem indicar alterações pendentes. Atualize o formulário se houver dúvida e confirme que **Apto** continua visível após a atualização.
- Mova a candidatura para a etapa **Entrevista RH** para iniciar essa fase. A entrada é permitida; o gate configurado nela será verificado quando a candidatura sair para a próxima etapa. Registre e aprove a entrevista de RH antes de avançar.
- Depois de aprovar RH, mova para **Entrevista técnica / liderança**. A entrada nessa fase é permitida sem avaliação técnica aprovada; registre e aprove a avaliação técnica enquanto a candidatura estiver nela. A aprovação técnica é exigida ao sair dessa etapa.
- Teste de controle: deixe uma avaliação RH como **Pendente** e tente sair da etapa **Entrevista RH**. O movimento deve ser bloqueado. Ao aprovar a avaliação, tente novamente.

**Se aparecer o aviso de que a avaliação RH deve ser aprovada antes de sair da etapa**

1. Feche o aviso e não tente contornar o bloqueio alterando o resultado por edição direta.
2. Confira o nome no cabeçalho da candidatura e o registro de avaliação aberto. O gate pesquisa uma avaliação vinculada ao mesmo registro de candidatura; avaliações de uma candidatura antiga/duplicada não contam.
3. Clique em **Abrir** no fim da linha, sem clicar duas vezes no campo **Tipo de avaliação**. Confirme **Tipo de avaliação = Entrevista RH** e status **Apto**. Confirme também que **Data e hora da avaliação** continua preenchida e, quando houver agendamento, que o botão **Abrir no Calendário** está disponível. **QAE 01**, **QAE 02** ou **Entrevista técnica** não substituem a avaliação de RH.
4. Atualize a página e verifique se o resultado continua **Apto**. Se voltar para **Pendente**, reabra a avaliação e use **Marcar apto**, aguardando a confirmação antes de fechar.
5. Confira a etapa em que a candidatura está antes de avançar. O gate de RH deve estar configurado na etapa **Entrevista RH**, pois ele valida a saída dessa fase. Se o erro persistir com a avaliação aprovada e vinculada à mesma candidatura, peça ao administrador que confira o gate da etapa atual e a sequência dos estágios; não desative o gate.

O texto do erro identifica a validação do estágio que está sendo concluído: o servidor não encontrou uma avaliação RH aprovada/condicional para essa candidatura. Um resultado exibido antes de salvar/atualizar pode ser apenas uma edição local ou pertencer a outra candidatura. Se os passos acima não resolverem, anote o nome e ID da candidatura, nome/ID da avaliação, tipo, status e etapa de destino para que o administrador possa verificar os vínculos, sem compartilhar dados pessoais do candidato fora dos canais autorizados.

**Avaliação técnica**

- Com a candidatura na etapa **Entrevista técnica / liderança**, adicione a avaliação **Entrevista técnica**, com avaliador, data e revisão/roteiro aplicável. Ao salvar, devem aparecer critérios técnicos do perfil Rebarbação. Registre o resultado observado e uma evidência curta de treinamento para cada critério; depois, no cabeçalho do formulário da avaliação, clique **Marcar apto** e confirme o status antes de avançar.
- Tente avançar para a próxima etapa somente depois de aprovar a avaliação técnica. Se ela estiver pendente ou inapta, o sistema mantém a candidatura na etapa técnica.

**QAE opcional**

- Só crie uma avaliação **QAE 01 / RQ 079** ou **QAE 02 / RQ 081** quando esse questionário for aplicável à pessoa e à revisão oficial vigente. Preencha a pontuação total observada, o máximo `100`, o corte da revisão confirmada (o template documentado usa `60`) e clique **Calcular resultado**. O sistema calcula a comparação numérica; não corrige questionário nem escolhe qual versão aplicar.
- **A pontuação numérica é exclusiva do QAE 01/02.** Em entrevistas RH, técnica, diretoria, organizacional ou experiência, use os critérios da vaga e o Parecer para registrar evidências e comentários. Não preencha nota numérica nessas entrevistas. Se um valor de pontuação for alterado, o resultado volta para **Pendente** e exige nova decisão; use **Marcar apto**, **Marcar inapto** ou a aprovação condicional justificada.
- Para **Aprovação condicional**, clique no botão de mesmo nome. O Odoo abre uma janela com a candidatura e o tipo de avaliação já identificados. No campo **Motivo da aprovação condicional**, descreva a exceção aprovada e o acompanhamento necessário; confirme em **Aprovar condicionalmente**. Use **Cancelar** para desistir sem alterar o resultado. Após confirmar, o status passa para **Liberado condicional** e o sistema registra justificativa, aprovador e data/hora. O motivo fica disponível na aba **Parecer** e torna-se somente leitura depois da decisão. Administrator pode aprovar a própria avaliação no tutorial; para os demais usuários, avaliador e aprovador devem ser pessoas diferentes.

> **Se aparecer o aviso “É necessário informar o motivo da aprovação condicional” e nenhuma janela abrir:** a versão anterior exigia preencher manualmente o motivo na aba **Parecer** antes de usar o botão. Atualize o addon para `20.0.1.1.11`, recarregue o formulário da avaliação e tente novamente; a nova versão abre o assistente para informar e confirmar a justificativa no próprio fluxo.

### 10.9 Passo 6 - completar RQ 052 e registrar aptidão

**Checklist**

- **Breadcrumb:** `Recrutamento > Candidaturas > abrir Camila Andrade - Candidata Fictícia Voigt > Processo Voigt > Checklist de admissão`
- Para **CPF**, **Documento oficial de identificação** e **Comprovante de endereço**, primeiro confirme que o campo **Estado** está como **Solicitado**. Se estiver **Não solicitado**, altere para **Solicitado**. Depois, na linha do documento, clique **Registrar recebimento**; o estado muda para **Recebido**. Em seguida, clique **Verificar** na mesma linha. Repita para cada item obrigatório e confira **Verificado por** e **Verificado em** preenchidos. O botão **Registrar recebimento** só aparece para documentos solicitados; **Verificar** só aparece depois do recebimento. Não precisa anexar evidências reais para este exercício.
- Se a alteração do estado estiver em edição, salve-a antes de clicar em **Registrar recebimento**. A linha da captura ainda mostra **Solicitado**, portanto o recebimento não foi registrado. O gate está correto em bloquear a saída: **Solicitado** e **Recebido** indicam pendência; apenas **Verificado** ou **Dispensado** com motivo conclui o item obrigatório. Faça todo esse trabalho diretamente na tabela **Checklist adicional** da aba **Processo Voigt**; não é necessário abrir outra tela.
- Se um documento obrigatório realmente não se aplicar, somente um Voigt Manager deve usar **Dispensar** após informar motivo. Não dispense itens apenas para passar no tutorial.

**Aptidão ocupacional**

- No bloco **Aptidão ocupacional**, confira o resumo do estado. O título **Avaliações ocupacionais** aparece acima de uma tabela que ocupa a largura disponível. A tabela lista data da solicitação, estado, responsável pelo resultado e data do registro.
- Se ainda não houver solicitação pendente, clique **Solicitar avaliação**. O botão fica acima da tabela e cria uma nova linha com estado **Pendente**; depois disso, ele fica oculto enquanto houver uma solicitação pendente. Não use **Adicionar uma linha** para criar solicitações: use sempre o botão, que aplica as permissões e a auditoria do processo.
- Se o botão não estiver visível, confira a tabela: uma solicitação pode já estar **Pendente**. Abra essa avaliação pelo menu **Recrutamento > Processo Voigt > Avaliações de aptidão** e registre o resultado por uma ação autorizada. Se não houver linha pendente nem botão, peça ao Voigt Manager para verificar seu grupo de acesso.
- **Breadcrumb:** `Recrutamento > Processo Voigt > Avaliações de aptidão > abrir avaliação pendente > Registrar apto`
- Com Administrator de sistema, clique **Registrar apto** para validar o caminho de demonstração. O status muda para **Apto**, com usuário e horário. Um profissional de Saúde Ocupacional usa o mesmo fluxo com seu grupo próprio na operação real.
- Não inclua exame, diagnóstico, laudo ou informação clínica em nenhum campo, nome do registro ou chatter.
- Retorne à candidatura e entre em **Admissão/documentos** mesmo que ainda haja documentos pendentes. Essa é a fase para solicitar/registrar a documentação e a aptidão; o gate não deve impedir sua entrada. Conclua o checklist obrigatório e obtenha o resultado ocupacional Apto.
- Saia de **Admissão/documentos** para **Conferência admissional (RQ 052)**. Se ainda faltar documento obrigatório ou aptidão Apto, essa saída será bloqueada. Após a conferência, avance para **Proposta**; o gate de saída da etapa de conferência verifica também se a RQ 077 associada à vaga está aprovada.

### 10.10 Passo 7 - registrar a decisão da proposta e iniciar a Integração RQ 006

- **Breadcrumb:** `Recrutamento > Candidaturas > abrir candidatura > Proposta e contrato de experiência`
- A etapa **Proposta e contrato de experiência** é a decisão final da oferta. Configure nela o controle **Etapa de decisão da proposta Voigt**. Não marque esta etapa como **Hired Stage**: enquanto a oferta estiver pendente, a pessoa ainda não aceitou.
- Depois de concluir as conferências da etapa anterior e apresentar a proposta conforme o procedimento vigente, escolha um dos botões no cabeçalho da candidatura.
- Para aceite, clique **Aceitar proposta e contratar**. O Odoo cria o registro nativo de empregado, vincula-o à candidatura, marca a etapa seguinte como contratação concluída e cria uma única Integração RQ 006. A ação é transacional: se a criação do empregado ou da integração falhar, a operação é revertida e a candidatura não avança.
- Para recusa, clique **Recusar proposta e enviar ao banco de talentos**. Na janela, selecione o motivo formal e o banco de talentos ativo da empresa; confirme. O Odoo encerra/arquiva a candidatura como recusada e preserva um perfil sem vínculo com a vaga no banco selecionado. Não é criado empregado nem RQ 006.
- Não use **Criar empregado** nesta etapa. O botão nativo fica oculto, e o servidor impede a criação fora da ação de aceite. Os botões comuns de recusa/arquivamento e inclusão manual no banco também ficam ocultos para evitar fechar a candidatura sem registrar motivo e destino.
- Configure a etapa existente **Contratado** como **Integração / acompanhamento (RQ 006)**, selecione **Exige aceite da proposta e empregado criado** e marque-a como **Hired Stage/Etapa contratada**. Não mantenha duas etapas finais separadas. Vincule a etapa às vagas Voigt no campo de vagas específicas. Ela fica depois da proposta e só recebe candidaturas pelo aceite; uma coluna vazia pode continuar visível no quadro do Recrutamento, pois o estágio é uma configuração de pipeline, não uma seção condicional por candidato. Odoo aplica a marcação de contratado por estágio, por isso a oferta pendente não deve ser marcada como hired.
- A integração é criada automaticamente e aparece em **Processo Voigt > Integração** e no menu **Processo Voigt > Integração RQ 006**. Não crie uma linha manual.
- Antes do início das atividades, RH/DP deve concluir o registro e o contrato no app Funcionários/Contratos, conforme a configuração da empresa. O RQ 006 organiza treinamento e acompanhamento; não substitui cadastro trabalhista, contrato ou folha.
- **Breadcrumb:** `Recrutamento > Processo Voigt > Integração RQ 006 > abrir a integração do candidato`
- Confira **Data de admissão**, perfil e datas padrão de avaliação (15 e 30 dias depois). Datas são editáveis; PO 017 e RQ 006 divergem sobre o primeiro prazo e a empresa deve decidir qual vale para produção.
- Na candidatura, **Integração** aparece em tabela de largura total. Ela é criada automaticamente pelo aceite da proposta, após o vínculo com o empregado e a entrada na única etapa hired de Integração. Se o registro não aparecer, confira se a candidatura está aceita, se o empregado foi criado e se a etapa de Integração está marcada como **Hired Stage**.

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
- **Integração não criada:** confirme que a proposta foi aceita pelo botão **Aceitar proposta e contratar**, que o empregado está vinculado e que a etapa **Integração / acompanhamento (RQ 006)** está marcada como **Hired Stage**. Mover a candidatura manualmente não substitui o aceite.
- **Solicitação RQ 078 não pode ser registrada:** confira as duas aprovações por pessoas diferentes, motivo nativo de desligamento selecionado e os grupos Voigt Recruitment Manager e Funcionários / Usuário (`hr.group_hr_user`) para quem abrir a saída nativa. A janela nativa também exige empregado elegível conforme o estado de contrato; RH/DP deve regularizar o cadastro antes de aplicar o fim da colaboração.
- **Não vê o menu Avaliações de aptidão:** entre como Administrator de sistema (base.group_system) ou atribua o grupo **Voigt Occupational Health** ao usuário de saúde designado.
- **A aba Matriz de Competências não aparece:** confirme que o usuário tem **Recrutamento / User** e que a candidatura está associada a uma vaga. Se a lista abrir vazia, peça ao Voigt Manager para validar o perfil e cadastrar/ajustar as competências no formulário da vaga.
- **Matriz de vaga antiga continua com dados anteriores:** isso é intencional; o upgrade semeia somente vagas vazias. Compare a fonte e a revisão, depois atualize explicitamente as linhas com o RH, sem reaplicar o modelo sobre uma matriz já utilizada.

## 11. Referências operacionais e pontos de conferência

Antes de cada implantação/uso real, conferir: versão Odoo 20.0; dependência `hr_recruitment`; versão vigente da PO/RQs e TAB 01; disponibilidade de perfis e templates atuais; grupos de usuário; etapa `Hired Stage`; gates da etapa; ligação da vaga à RQ; e backup do banco. Em dúvidas, prevalece a política corporativa aprovada, não a configuração inicial dos templates.

Este guia descreve o comportamento da versão implementada. A instalação foi exercitada na instância local e banco de teste do repositório, não em Odoo.sh ou produção. O relatório e o código permanecem sem commit, para revisão do solicitante.

## 12. Pontos para validação antes do piloto

1. Confirmar com RH/DP e Qualidade se PO 017 Rev. B, RQ 006/052/077/078/079/081 e RQ 077 Rev. A continuam vigentes; os formulários SGQ foram localizados em `0-Em análise`. Resolver também a divergência do prazo de avaliação inicial.
2. Obter a TAB 01 vigente e mapear requisitos/evidências por cargo. Não foi localizado um arquivo vigente com esse nome no conjunto analisado. As matrizes iniciais de Auxiliar de Produção e Mecânico são resumidas a partir das descrições de vaga e das fichas de habilidades/atitudes identificadas, e precisam de revisão de RH/gestores antes de uso seletivo real.
3. RH/DP deve revisar e completar o checklist RQ 052; os templates iniciais são intencionalmente mínimos.
4. Segurança/medicina do trabalho deve validar quem recebe o grupo de aptidão, os dados mínimos expostos nesse modelo restrito e a conclusão ocupacional necessária.
5. Definir a ordem dos estágios com RH, adicionar ou mapear as fases de diretoria, avaliação organizacional e aptidão ocupacional e associar as travas por vaga; a instalação não cria nem renomeia estágios.
6. RH/DP deve confirmar os campos, níveis de aprovação, motivos e prazos da RQ 078. Configure motivos nativos do Odoo compatíveis com a política interna e teste o fluxo com empregado fictício.
7. Validar os critérios do Mecânico e os perfis de Rebarbação/Moldagem com os gestores das áreas. Nenhuma regra clínica, física ou de aparência foi automatizada.
8. Fazer UAT com usuários reais, matriz de acesso aprovada, política de retenção e base sintética. Os testes locais não são aceite operacional nem confirmação de conformidade legal.
9. Revisar os modelos da matriz por perfil e as linhas de cada vaga: o addon identifica automaticamente apenas Auxiliar de Produção nos departamentos Moldagem, Rebarbação/Acabamento e Mecânico de Manutenção com nome compatível. Casos ambíguos, como Auxiliar de Produção na Macharia, não recebem um perfil inferido automaticamente; confirmá-los manualmente com a liderança.

O addon permanece sem commit, conforme solicitado.
