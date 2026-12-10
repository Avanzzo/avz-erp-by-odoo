# Recrutamento Voigt

## Guia de uso para RH

**Público:** Administração de RH

**Sistema:** Odoo 20 - Voigt Recruitment Process
**Idioma da interface usada nas capturas:** português do Brasil

Este tutorial mostra como registrar uma **Solicitação de admissão (RQ 077)** e acompanhar uma **Candidatura** até a decisão da proposta e a integração RQ 006. As etapas e controles do processo já estão preparados pela equipe de TI. Se um avanço for bloqueado, complete a informação ou avaliação indicada pelo sistema e tente novamente.

> Os nomes e os resultados deste exercício são fictícios. Use-os apenas em banco de treinamento. Não anexe documentos pessoais reais nem registre diagnósticos ou informações clínicas. Confirme com RH/DP os procedimentos e documentos vigentes antes de usar o fluxo em uma contratação real.

## Roteiro em uma página

1. Criar a solicitação de admissão e enviá-la para aprovação.
2. Obter a aprovação do setor e, depois, da diretoria.
3. Usar uma vaga vinculada à solicitação aprovada para cadastrar a candidatura.
4. Registrar triagem, entrevistas, aptidão ocupacional e checklist admissional.
5. Aceitar ou recusar a proposta pela seção **Decisão da proposta**.
6. Após o aceite, acompanhar a integração RQ 006.

## Dados fictícios do exercício

### Solicitação de admissão

| Campo do formulário | Exemplo para treinamento |
|---|---|
| Empresa | METALURGICA VOIGT LTDA |
| Departamento | MACHARIA |
| Cargo solicitado | AUX. DE PRODUÇÃO - Rebarbação (se já houver vaga disponível para seleção). Se não houver, crie a vaga de treinamento indicada na observação abaixo. |
| Quantidade | 1 |
| Tipo de contratação | Efetivo |
| Motivo | Aumento do quadro |
| Justificativa | `Exercício fictício para demonstrar o fluxo de admissão; não corresponde a uma necessidade real de contratação.` |
| Jornada de trabalho | `Exemplo fictício. Confirmar a jornada aprovada com RH antes de qualquer uso real.` |
| Referência salarial | `Exemplo sem valor salarial real. Consultar a faixa aprovada por RH.` |
| Cargo da solicitação anterior | Deixe em branco, exceto se a solicitação estiver substituindo uma requisição anterior. |

O campo **Cargo solicitado** seleciona uma vaga existente que ainda não esteja vinculada a outra solicitação. Se não houver uma vaga compatível disponível no banco de treinamento, use **Criar e editar…** no próprio campo e cadastre uma vaga de teste, por exemplo, `AUX. DE PRODUÇÃO - Rebarbação - Treinamento`. Informe empresa, departamento e perfil Voigt adequados e mantenha a vaga sem publicação. Não reutilize uma vaga que já esteja ligada a outra RQ 077. A configuração de etapas e controles da vaga não faz parte deste tutorial.

### Candidatura

| Campo | Exemplo fictício |
|---|---|
| Candidato | Camila Andrade - Candidata Fictícia Voigt |
| E-mail | `camila.andrade.treinamento@example.invalid` |
| Telefone e LinkedIn | Deixe em branco neste exercício. |
| Empresa / departamento | METALURGICA VOIGT LTDA / MACHARIA |
| Cargo | AUX. DE PRODUÇÃO - Rebarbação |
| Entrevistador | Administrator (na base de treinamento). Em uso real, indique os entrevistadores responsáveis. |
| Aderência à Matriz de Competências | Atende aos requisitos avaliados |

O endereço `example.invalid` é intencional e não recebe mensagens. A vaga da candidatura deve ser a vaga aprovada e vinculada à RQ 077. No banco usado para estas capturas, Camila já existe como exemplo de treinamento e está contratada; consulte-a para comparar os resultados, mas crie uma nova candidatura quando praticar um processo do início.

### Resultados de treinamento usados na sequência

São valores demonstrativos para que seja possível acompanhar as telas. Na operação real, registre somente resultados confirmados pelos responsáveis.

| Atividade | Resultado de demonstração |
|---|---|
| Triagem | Atende aos requisitos avaliados |
| Entrevista RH | Apto |
| Entrevista técnica/liderança | Apto |
| Entrevistas da diretoria | Duas avaliações Apto, por avaliadores distintos |
| Avaliação organizacional | Apto |
| Aptidão ocupacional | Apto, informada pelo grupo autorizado |
| Checklist RQ 052 | Itens obrigatórios solicitados, recebidos e verificados no exercício, sem anexos pessoais |
| Proposta | Aceitar proposta e contratar |
| Admissão no exemplo de RQ 006 | 15/12/2026, apenas para o exercício |

## 1. Criar uma Solicitação de admissão (RQ 077)

1. No aplicativo **Recrutamento**, abra **Processo Voigt > Solicitações de admissão** e clique em **Novo**. A lista mostra o número gerado pelo sistema, o cargo, o departamento, o tipo de contratação, o solicitante e o estado.

   ![Lista de solicitações de admissão](../../output/playwright/voigt-novo-03-solicitacoes.png)

   *Figura 1 - Lista de solicitações de admissão na instância local de treinamento. A numeração RQ 077 é gerada pelo Odoo.*

2. Preencha **Empresa** e **Departamento**. O departamento limita as vagas que podem ser escolhidas.
3. Em **Cargo solicitado**, selecione uma vaga ainda não associada a outra RQ 077. O formulário inclui a vaga na aba **Vagas**.
4. Complete **Quantidade**, **Tipo de contratação**, **Motivo**, **Justificativa**, **Jornada de trabalho** e **Referência salarial** com os dados fictícios da tabela. O **Solicitante** é preenchido pelo sistema. Se o motivo for **Substituição**, informe também quem ou qual posição está sendo substituída.
5. Salve a solicitação. Confira os dados e a vaga associada antes de enviar para aprovação.

   ![Formulário de uma nova solicitação](../../output/playwright/voigt-novo-04-solicitacao-nova.png)

   *Figura 2 - Formulário de criação. Os dados de exemplo estão na tabela deste guia; este formulário foi descartado após a captura.*

6. Clique em **Enviar para aprovação**. A solicitação passa para **Aguardando aprovação do setor**.
7. A pessoa autorizada pelo setor abre o registro e usa **Aprovar setor**. Em seguida, uma pessoa autorizada da diretoria usa **Aprovar diretoria**. Para manter a trilha de aprovação, use os aprovadores previstos pela política interna.
8. Se a solicitação for rejeitada, informe a justificativa solicitada. Corrija e envie uma nova solicitação se a necessidade continuar. Alterações importantes em uma solicitação aprovada podem exigir nova aprovação.
9. Depois da aprovação, consulte a aba **Vagas** para confirmar qual posição ficou vinculada. Use essa vaga aprovada ao cadastrar a candidatura.

## 2. Cadastrar uma candidatura

1. Abra **Recrutamento > Candidaturas** e clique em **Novo**. Também é possível iniciar pela vaga aprovada e usar a ação de adicionar candidatura.
2. Preencha **Candidato** e **E-mail**. Deixe telefone e LinkedIn em branco para este exercício.
3. Em **Cargo**, selecione a vaga vinculada à RQ 077 aprovada. O **Departamento** é apresentado de acordo com a vaga. Adicione as pessoas que participarão das entrevistas em **Entrevistadores**.
4. Salve a candidatura e confira nome, departamento e cargo. O processo começa em **Novo / triagem**.

   ![Exemplo preenchido do formulário de candidatura](../../output/playwright/voigt-novo-07-candidatura-nova.png)

   *Figura 3 - Campos de identificação da candidatura preenchidos com dados fictícios; o registro de demonstração não foi salvo.*

Antes de criar uma candidatura, pesquise o nome e a vaga. Se a pessoa já tiver uma candidatura para esse mesmo processo, continue no registro ativo. Para outra vaga ou nova seleção, crie outra candidatura e preserve o histórico anterior.

## 3. Fazer a triagem e registrar avaliações

### Triagem

Na candidatura, abra a aba **Matriz de Competências** para consultar os critérios do cargo. No campo **Aderência à Matriz de Competências**, escolha a conclusão da triagem. Para este exercício, use **Atende aos requisitos avaliados**. Se escolher **Exceção em análise**, registre a justificativa na aba **Nota**. Se o resultado estiver pendente ou for **Não atende aos requisitos avaliados**, não prossiga como se a triagem estivesse aprovada; use a ação de encerramento e encaminhamento ao banco de talentos quando aplicável.

### Entrevistas e avaliações

1. Na aba **Processo Voigt**, em **Avaliações do processo seletivo**, clique em **Adicionar uma linha**.
2. Selecione o tipo de avaliação, indique o avaliador e informe revisão e data/hora quando forem aplicáveis. Uma entrevista com data cria um compromisso no Calendário para o avaliador; o candidato não recebe convite automaticamente.
3. Na linha criada, clique em **Visualização** para abrir a ficha completa. Registre evidências e parecer. Para entrevistas, não use pontuação numérica; pontuação é própria dos questionários QAE.
4. Conclua a avaliação com **Marcar apto** ou **Marcar inapto**. Um resultado apto pode tentar avançar a candidatura automaticamente, respeitando as avaliações e confirmações ainda pendentes.
5. Siga a ordem do processo configurado: entrevista RH, entrevista técnica/liderança, entrevistas da diretoria e avaliação organizacional. Para usuários regulares, as entrevistas da diretoria exigem dois avaliadores distintos.
6. QAE 01 (RQ 079) ou QAE 02 (RQ 081) é opcional e depende da escolaridade e do procedimento aplicável. Se for necessário, use o questionário vigente, informe nota, máximo e corte configurados e clique em **Calcular resultado**.

   ![Resumo da candidatura e avaliações](../../output/playwright/voigt-novo-05-candidatura-resumo.png)

   *Figura 4 - Candidatura fictícia Camila Andrade no banco de treinamento, com resumo de triagem, avaliações e status de contratação.*

## 4. Registrar aptidão ocupacional e checklist RQ 052

### Aptidão ocupacional

Na seção **Aptidão ocupacional Voigt** da candidatura, solicite a avaliação conforme o procedimento interno. O grupo autorizado registra somente o resultado agregado, por exemplo **Apto**. Não registre diagnóstico, exame, laudo ou outro dado clínico no processo seletivo. A aptidão pode permitir a continuidade do fluxo; se continuar bloqueado, verifique o checklist e os demais resultados pendentes.

### Checklist de admissão

1. Na aba **Processo Voigt**, localize **Checklist de admissão** e revise os itens aplicáveis ao perfil da vaga.
2. Primeiro, deixe cada item obrigatório como **Solicitado**. Depois, use **Registrar recebimento** e, em seguida, **Verificar** na mesma linha. A ação de recebimento só aparece após a solicitação; a verificação só fica disponível depois que o item é recebido.
3. No treinamento, simule o estado dos itens sem anexar documentos pessoais. Em uso real, valide os documentos pelo processo aprovado de RH/DP e respeite as permissões de acesso.
4. O indicador **Checklist Voigt concluído** é atualizado pelo sistema. A candidatura só segue quando os requisitos obrigatórios daquela etapa estiverem atendidos. Se um item realmente não se aplicar, a pessoa com perfil autorizado pode usar **Dispensar** e registrar a justificativa; não dispense apenas para avançar o exercício.

O sistema mostra os resultados resumidos no cabeçalho da candidatura, incluindo **Conferência documental (RQ 052)** e, quando utilizado, **Resultado QAE (RQ 079 / RQ 081)**. Confira esses resumos antes de avançar.

## 5. Registrar a decisão da proposta

Quando todas as avaliações e conferências exigidas forem concluídas, a candidatura chega a **Proposta e contrato de experiência**. Abra a seção **Processo Voigt > Decisão da proposta**.

- **Aceitar proposta e contratar**: confirma a contratação, cria o empregado pelo fluxo nativo do Odoo, move a candidatura para a etapa global **Integração / acompanhamento (RQ 006)** e cria a integração vinculada. Confira os dados antes de confirmar.
- **Recusar proposta e enviar ao banco de talentos**: informe o motivo e o banco de talentos ativo. A candidatura é encerrada. Para uma seleção futura, crie uma nova candidatura; não reabra nem reutilize a candidatura recusada.

Não altere manualmente a etapa para concluir a contratação. Use uma das ações em **Decisão da proposta**, pois é essa decisão que cria o empregado e a integração ou encerra a seleção.

## 6. Acompanhar a integração RQ 006

Após aceitar a proposta, abra a candidatura e clique em **Abrir integração RQ 006** na seção **Integração**. Também é possível acessar a lista **Processo Voigt > Integração RQ 006**.

1. Confira candidato, empregado, data de admissão e perfil da vaga.
2. Registre os treinamentos de RH, Qualidade, Segurança e operação, além dos requisitos específicos do posto. Indique o instrutor operacional, o **Líder ou Anjo da Guarda** e o **Responsável pelo acompanhamento** conforme a organização do trabalho.
3. Confira **Data da avaliação** e **Data de acompanhamento da experiência**. As datas podem criar eventos no Calendário para a pessoa responsável, com lembrete interno. Use **Abrir no Calendário** para consultar ou ajustar a agenda.
4. A data de admissão de `15/12/2026` nesta demonstração é fictícia. O sistema pode sugerir avaliação em D+15 e acompanhamento em D+30; RH/DP deve confirmar e ajustar as datas conforme a orientação aprovada.
5. Complete as nove habilidades e dez atitudes do RQ 006 conforme o procedimento da empresa. Use **Aprovar liberação PRÁTICO** quando as condições de treinamento estiverem atendidas. Depois, registre a avaliação final com **Efetivar** ou, se ainda houver acompanhamento necessário, **Acompanhar / adequar**. Todas as linhas precisam de resultado para concluir essa avaliação.

   ![Integração RQ 006 da candidatura de treinamento](../../output/playwright/voigt-novo-06-integracao-rq006.png)

   *Figura 5 - Formulário de integração RQ 006 associado à candidata fictícia. A tela mostra treinamentos, requisitos do perfil e acompanhamento.*

## Quando o fluxo não avança

- Leia a mensagem exibida na candidatura e identifique qual resultado ou registro ainda falta.
- Confirme que a triagem tem decisão válida, que as avaliações aplicáveis estão concluídas, que a aptidão ocupacional foi registrada pelo grupo autorizado e que o checklist obrigatório está completo.
- Após concluir uma avaliação ou item documental, aguarde o salvamento e confira a etapa atual antes de repetir ações.
- Se não tiver acesso ao botão ou à seção necessária, solicite o perfil de acesso adequado à administração do sistema; não tente contornar controles do processo.

## Referências e base das telas

- [Relatório de implementação Voigt HR Recruitment](relatorio_implementacao_voigt_hr_recruitment.md) - regras funcionais e comportamento do módulo.
- [PR #1 - fluxo Voigt ponta a ponta](https://github.com/Kezpo-Solutions-Br/voigt-erp-by-odoo/pull/1) - implementação mesclada, incluindo aprovação RQ 077, avaliações, checklist, decisão da proposta e integração RQ 006.
- As figuras deste guia foram capturadas em 10/12/2026 na instância local de treinamento com Qure e Playwright. A candidata Camila é um registro fictício já existente no banco de treinamento; os formulários de exemplo não foram salvos.
