# Guia do usuário — Recrutamento Voigt no Odoo

Este guia ensina a configurar e operar o módulo **Voigt Recruitment Process** na versão estável atual do projeto (`20.0.1.1.55`, Odoo 20). Ele foi escrito para pessoas que estão começando a usar o Odoo. Os caminhos usam os nomes observados na interface em português do Brasil; permissões podem ocultar menus e botões.

O guia tem duas partes independentes:

1. **Configuração do módulo** — tarefa inicial do administrador/Voigt Manager.
2. **Rotina diária** — trabalho de recrutadores e responsáveis Voigt com candidaturas.

> **Antes de usar em produção:** peça a RH, DP, Saúde Ocupacional e Qualidade que confirmem a vigência das revisões PO 017, RQ 006, RQ 052, RQ 077, RQ 079/RQ 081 e RQ 078, além da matriz de competências e prazos internos. Os modelos que acompanham o addon são uma configuração inicial, não substituem documentos corporativos aprovados. Não registre diagnósticos ou dados clínicos no módulo.

## Como navegar

- O **seletor de aplicativos** é o ícone de nove pontos no canto superior esquerdo.
- **Breadcrumb** é o caminho mostrado no topo da tela. Use-o para voltar ao registro anterior.
- O ícone de nuvem ou o atalho `Ctrl+S` salva o formulário. Na troca de etapa da candidatura, a validação e o salvamento acontecem no mesmo clique.
- Quando uma regra bloquear uma ação, leia a mensagem, corrija o requisito indicado e repita a ação. Não tente contornar o gate alterando dados técnicos.

## Exemplo fictício usado no tutorial

As telas ilustrativas mostram a candidata fictícia **Camila Andrade - Candidata Fictícia Voigt**. Use os mesmos dados para acompanhar a sequência em um banco de treinamento. O domínio `.invalid` é intencional e não entrega e-mails. Não substitua estes exemplos por dados reais de candidatos em ambientes de teste.

| Campo | Dado para o exercício |
|---|---|
| Candidata | Camila Andrade - Candidata Fictícia Voigt |
| E-mail | `camila.andrade.treinamento@example.invalid` |
| Telefone e LinkedIn | Deixe em branco neste exercício. |
| Empresa | METALURGICA VOIGT LTDA (se existir no banco de treinamento). |
| Departamento | MACHARIA (conforme as telas usadas como exemplo). |
| Vaga/cargo | AUX. DE PRODUÇÃO - Rebarbação. |
| Perfil do processo Voigt | Auxiliar de Produção - Rebarbação. |

### Solicitação RQ 077 demonstrativa

Use estes valores ao praticar a configuração da vaga. O Odoo gera o número da solicitação; não digite nem reutilize um número de RQ manualmente.

| Campo | Dado de demonstração |
|---|---|
| Empresa e departamento | METALURGICA VOIGT LTDA / MACHARIA. |
| Cargo solicitado | AUX. DE PRODUÇÃO - Rebarbação. |
| Tipo de contratação / motivo / quantidade | Efetivo / Aumento do quadro / 1. |
| Justificativa | `Exercício de treinamento para demonstrar o fluxo Voigt; não representa uma solicitação real de contratação.` |
| Jornada / referência salarial | `Demonstração: confirmar jornada aprovada com RH antes de qualquer uso real. / Demonstração sem valor salarial real; não usar em produção.` |
| Aprovações | Uma conta autorizada do setor e outra conta autorizada da diretoria. |

Salve a solicitação, envie para aprovação e aguarde os dois aprovadores. Para usuários regulares, use pessoas diferentes para as aprovações. Depois da aprovação, use a vaga vinculada para criar a candidatura de Camila.

### Resultados simulados da candidatura

Este roteiro serve para entender o que cada gate espera. Lance apenas os resultados permitidos e aplicáveis ao processo aprovado. **QAE 01/02 é opcional neste exemplo** e só deve ser usado quando for necessário para a escolaridade da pessoa.

| Momento do fluxo | Resultado de demonstração | Próxima ação |
|---|---|---|
| Triagem | Aderência à Matriz: **Atende aos requisitos avaliados**. | Siga para a avaliação RH. |
| Entrevista RH | **Apto**. | O sistema tenta avançar, respeitando os gates. |
| Entrevista técnica/liderança | **Apto**. | O sistema tenta avançar, respeitando os gates. |
| Entrevistas da diretoria | Duas avaliações **Apto** feitas por avaliadores distintos. | Usuários regulares precisam das duas aprovações. |
| Avaliação organizacional | **Apto**. | Conclua a avaliação prevista na etapa configurada. |
| Aptidão ocupacional | **Apto**, registrado pelo grupo autorizado. | O sistema pode avançar da etapa de exame. Não registre dados clínicos. |
| Checklist RQ 052 | Para o exercício, marque os itens obrigatórios como solicitados, recebidos e verificados. Não anexe documentos pessoais reais. | A candidatura tenta avançar após o último item obrigatório ser concluído, desde que os outros gates também estejam atendidos. |
| Decisão da proposta | Clique **Aceitar proposta e contratar**. | A ação cria o empregado e a integração RQ 006. A recusa encerraria esta candidatura; um novo processo exige nova candidatura. |
| Integração RQ 006 | Use uma data de admissão de teste e atribua um responsável. | O sistema sugere avaliação em D+15 e acompanhamento em D+30. Ajuste as datas conforme a orientação aprovada de RH/DP. |

`D` representa a data de admissão usada no exercício. As datas são lembretes operacionais, não prazos legais. As etapas e os resultados acima não substituem as revisões vigentes da Voigt.

# Parte 1 — Configuração do módulo

## 1. Instalar pelo Odoo

O código do addon precisa estar no diretório de addons da instalação e esse diretório precisa constar em `addons_path`. Essa preparação é feita pela equipe que administra o servidor. Depois de reiniciar o Odoo:

1. No seletor de aplicativos, abra **Aplicativos**.
2. Se necessário, ative o modo desenvolvedor em **Definições > Configurações gerais > Ferramentas de desenvolvimento > Ativar o modo de desenvolvedor**.
3. Em **Aplicativos**, abra o menu de ações e escolha **Atualizar lista de aplicativos**. Confirme **Atualizar**.
4. Remova o filtro **Aplicativos** ou selecione o filtro **Extra**. Pesquise **Voigt Recruitment Process**.
5. Abra o cartão do módulo e clique **Ativar/Instalar**. Aguarde a conclusão e atualize a página.
6. Confirme que o app **Recrutamento** mostra o menu **Processo Voigt**.

O addon depende dos módulos nativos `hr_recruitment` e `calendar`. Se o módulo não aparecer após atualizar a lista, peça ao administrador do Odoo para conferir o caminho de addons, os logs e se o servidor foi reiniciado. O addon é um módulo Python customizado; não é instalável diretamente no Odoo Online.

![Aplicativo Recrutamento e painel de vagas](../../output/playwright/voigt-01-vagas.png)

*Figura 1 — Painel nativo de vagas. O ponto de partida para configurar cargos e acompanhar o quadro de recrutamento.*

## 2. Preparar usuários e permissões

Abra **Definições > Usuários e Empresas > Usuários**, selecione cada usuário e ajuste **Direitos de acesso** conforme as responsabilidades aprovadas:

| Perfil | Acesso necessário | Uso |
|---|---|---|
| Recrutador | `Recrutamento / Usuário` | Criar e acompanhar candidaturas nas telas nativas. |
| Responsável pelo processo Voigt | `Voigt Recruitment Manager` | Configurar RQ 077, gates, avaliações, checklist, decisão da proposta e integração. Esse grupo inclui permissões de gerente de recrutamento. |
| Saúde Ocupacional | `Voigt Occupational Health` | Registrar somente o resultado agregado de aptidão. Não conceda acesso ao cadastro completo de candidatos para esse fim. |
| Psicólogo organizacional | `Voigt Organizational Psychologist` | Registrar os campos permitidos para avaliação organizacional, conforme matriz de acesso aprovada. |

O grupo `base.group_system` é administração ampla do Odoo. Use-o para configuração técnica e testes controlados; em produção, mantenha requisitante, aprovadores e avaliadores separados conforme a matriz de autoridade. Usuários regulares não podem aprovar a própria RQ 077. Entrevistas da diretoria exigem dois avaliadores diferentes para usuários regulares; o administrador de sistema é uma exceção de teste.

## 3. Configurar as etapas do recrutamento e gates

As etapas continuam sendo registros nativos do Odoo. O addon adiciona a cada etapa o campo **Controle de passagem Voigt**; ele verifica os requisitos ao sair da etapa, inclusive quando uma ação tenta pular uma etapa protegida.

1. Ative o modo desenvolvedor, se ainda não estiver ativo.
2. Abra **Recrutamento > Configuração > Estágios**.
3. Edite as etapas existentes; não crie etapas duplicadas se já houver uma equivalente.
4. Em **Vagas específicas** (ou campo equivalente de vagas da etapa), associe as vagas Voigt que devem usar aquela etapa. Uma etapa sem vagas específicas pode ser compartilhada por todos os processos; mantenha a etapa RQ 006 global e única.
5. Selecione o **Controle de passagem Voigt** conforme a tabela. Salve cada etapa.
6. Confira a sequência no Kanban de vagas e faça uma transição de teste antes de liberar a configuração.

![Menu Processo Voigt](../../output/playwright/voigt-02-menu.png)

*Figura 2 — Menu do módulo. As solicitações RQ 077 e as integrações RQ 006 ficam agrupadas em Processo Voigt.*

| Ordem | Nome recomendado | Controle de passagem Voigt | Requisito para sair da etapa |
|---:|---|---|---|
| 1 | Novo / triagem | Exige decisão válida de aderência à matriz | Decisão de aderência válida; exceção exige justificativa na aba Nota. “Pendente” e “Não atende” não avançam. |
| 2 | Entrevista RH | Exige avaliação RH aprovada | Avaliação RH apta ou liberada condicionalmente. |
| 3 | Entrevista técnica / liderança | Exige entrevista técnica aprovada | Avaliação técnica apta ou liberada condicionalmente. |
| 4 | Entrevistas da diretoria | Exige entrevistas da diretoria aprovadas | Duas avaliações aprovadas por pessoas diferentes (usuários regulares). |
| 5 | Avaliação organizacional | Exige avaliação organizacional aprovada | Avaliação organizacional apta ou liberada condicionalmente. |
| 6 | Exame / aptidão ocupacional | Exige aptidão ocupacional aprovada | Resultado ocupacional Apto. |
| 7 | Admissão/documentos | Exige todos os itens obrigatórios do checklist solicitados | Nenhum item obrigatório pode permanecer Não solicitado. |
| 8 | Conferência admissional (RQ 052) | Exige RQ 077 aprovada, checklist e aptidão ocupacional | RQ 077 aprovada, checklist obrigatório verificado ou dispensado com motivo e aptidão Apto. |
| 9 | Proposta e contrato de experiência | Etapa de decisão da proposta Voigt | A etapa é exclusiva: somente aceitar e contratar ou recusar e enviar ao banco de talentos pode encerrá-la. |
| 10 | Integração / acompanhamento (RQ 006) | Exige aceite da proposta e empregado criado | Uma única etapa global, marcada como **Etapa contratada/Hired Stage**. É criada ou reutilizada no aceite. |

Para as etapas sem regra adicional, use **Sem bloqueio Voigt**. A regra pertence à etapa que a pessoa está concluindo. A etapa de proposta não deve ser marcada como contratada. Voltar para etapas anteriores permanece permitido antes da decisão final; proposta pendente e candidatura recusada têm bloqueios próprios.

![Gate de uma etapa](../../output/playwright/voigt-05-estagio-gate.png)

*Figura 3 — Exemplo de etapa com gate. Configure o controle no registro da etapa, não na candidatura.*

## 4. Configurar posições e templates

### 4.1 Perfil de vaga

Abra **Recrutamento > Vagas de emprego**, selecione uma vaga e clique **Configurar**. Na aba **Processo Voigt**, escolha o perfil adequado: Administrativo, Auxiliar de Produção - Rebarbação, Auxiliar de Produção - Moldagem, Mecânico de Manutenção ou Outro. Confira a empresa e o departamento na aba **Detalhes**. O perfil orienta critérios técnicos e itens de integração.

Revise os registros em **Recrutamento > Processo Voigt > Modelos do checklist**, **Critérios por perfil**, **Modelos da matriz de competências** e **Habilidades e atitudes RQ 006**. Ajuste-os às revisões aprovadas antes de iniciar seleções. O modelo da matriz é copiado para uma vaga quando ela ainda não tem linhas; alterações no modelo não sobrescrevem matrizes existentes.

### 4.2 Solicitação RQ 077 e vínculo com vaga

Para praticar, use os dados da **Solicitação RQ 077 demonstrativa** acima. Eles são fictícios, inclusive a justificativa, a jornada e a referência salarial.

1. Abra **Recrutamento > Processo Voigt > Solicitações RQ 077** e clique **Novo**.
2. Preencha primeiro **Empresa** e **Departamento**. Em **Cargo solicitado**, escolha uma vaga ativa compatível com ambos. O campo filtra vagas da empresa/departamento e não permite vincular uma vaga já associada a outra RQ.
3. Se a posição ainda não existir, preencha os dados da RQ e salve como **Rascunho**. No campo **Cargo solicitado**, abra a lista e escolha **Criar e editar…**. No formulário da vaga, confira nome, empresa e departamento, selecione **Perfil do processo Voigt** e salve. A posição não é publicada automaticamente.
4. Complete **Quantidade**, **Tipo de contratação**, **Motivo**, **Justificativa**, **Jornada de trabalho**, **Referência salarial** e, se for substituição, o campo correspondente. O solicitante é preenchido pelo usuário conectado.
5. Salve e confirme a vaga na aba **Vagas** da RQ. Clique **Enviar para aprovação**.
6. A pessoa responsável pelo setor usa **Aprovar setor**. Depois, um aprovador autorizado diferente usa **Aprovar diretoria**. Para rejeitar, informe o motivo e use **Rejeitar**.
7. Após a aprovação, confira a aba **Vagas** da RQ e abra a vaga. Na aba **Processo Voigt**, confirme o número e o estado da RQ, perfil, motivo, tipo, quantidade, salário de referência, jornada e justificativa.

![Lista de solicitações RQ 077](../../output/playwright/voigt-03-rq077-lista.png)

*Figura 4 — Lista de solicitações RQ 077; abra uma linha para consultar ou acompanhar a aprovação.*

![RQ 077 vinculada à vaga](../../output/playwright/voigt-04-rq077-form.png)

*Figura 5 — Exemplo de RQ aprovada com posição associada. Os dados exibidos são de treinamento da instância local.*

Uma RQ aprovada que tenha empresa, departamento ou cargo alterados volta para rascunho e exige novas aprovações. Uma RQ pode atender mais de uma posição, se isso corresponder à aprovação; cada posição só pode estar ligada a uma RQ.

# Parte 2 — Rotina diária de recrutamento

## 5. Criar ou localizar uma candidatura

Para seguir o exemplo ilustrado, use a candidata Camila e a vaga de Rebarbação da seção **Exemplo fictício usado no tutorial**.

Antes de criar, pesquise a pessoa em **Recrutamento > Candidaturas**. Se já existir candidatura ativa para a mesma vaga e processo, continue nela. Uma candidatura antiga de outra vaga é histórico independente: não a mova nem reaproveite suas avaliações. Para um novo processo, crie outra candidatura.

1. Caminho recomendado: **Recrutamento > Vagas de emprego > abrir a vaga aprovada > Novo**. Também é possível usar **Recrutamento > Candidaturas > Todas as candidaturas > Novo** e selecionar a vaga manualmente.
2. Informe o nome e os dados recebidos do candidato, selecione a vaga aprovada e confira **Departamento** acima de **Cargo**. Use **Entrevistadores** para indicar as pessoas envolvidas. Os campos nativos **Recrutador**, **Avaliação** e **Marcadores** permanecem no Odoo, mas são ocultados no formulário Voigt para evitar informações redundantes.
3. Salve a candidatura. Abra-a e confira a posição, departamento, empresa e etapa inicial. A candidatura deve estar associada a uma vaga vinculada à RQ 077 aprovada.
4. Na aba **Processo Voigt**, confirme os itens iniciais do checklist. Os templates ativos aplicáveis ao perfil são criados automaticamente.

**Empresas no seletor:** a lista **Todas as candidaturas** considera as empresas ativas no seletor da barra superior. Se estiver procurando uma vaga da GIMETAL, confirme que GIMETAL está selecionada e que o usuário tem acesso a essa empresa. A lista não combina automaticamente empresas que estão autorizadas, mas desmarcadas.

Para conferir a seleção, clique no nome da empresa no canto superior direito. Marque cada empresa autorizada que precisa aparecer na pesquisa e depois abra novamente **Candidaturas > Todas as candidaturas**. Na imagem, somente **METALURGICA VOIGT LTDA** está ativa; a GIMETAL aparece desmarcada.

![Seletor de empresas ativas na lista de candidaturas](../../output/playwright/voigt-11-seletor-empresas.png)

*Figura 10 — Seletor multempresa. As empresas marcadas definem o contexto da lista; uma empresa autorizada, mas desmarcada, não entra na pesquisa.*

O aplicativo também valida que uma candidatura e sua vaga específica pertençam à mesma empresa. Se encontrar uma candidatura antiga vinculada a uma vaga de outra empresa, ela não será exibida quando a empresa da vaga não estiver ativa, para evitar erro na lista e preservar o isolamento dos dados. Peça ao administrador de RH para corrigir a empresa da candidatura ou da vaga conforme o processo aprovado; não amplie permissões para contornar a divergência.

![Formulário da candidatura](../../output/playwright/voigt-07-candidatura-processo.png)

*Figura 6 — Cabeçalho da candidatura com departamento, cargo, entrevistadores e resumo dos resultados.*

## 6. Registrar a aderência e conduzir as avaliações

### 6.1 Triagem e matriz

Na aba **Matriz de Competências**, consulte as competências e os níveis esperados para a vaga. A aba é referência; evidências e parecer ficam nas avaliações. Na candidatura, escolha **Aderência à Matriz de Competências**:

- **Atende aos requisitos avaliados**: a comparação foi concluída e os requisitos foram atendidos.
- **Exceção em análise**: registre justificativa na aba **Nota**.
- **Pendente**: ainda não conclua a triagem; não avance.
- **Não atende aos requisitos avaliados**: encerre e envie ao banco de talentos pela ação indicada.

Se a vaga não tiver linhas na matriz, o sistema preenche **Atende aos requisitos avaliados** por padrão; ainda é possível avaliar competências nas etapas seguintes. A seleção da próxima etapa salva e valida no mesmo clique. Se uma regra bloquear a passagem, a candidatura permanece na etapa atual e o Odoo informa o requisito faltante.

### 6.2 Avaliações e calendário

Na aba **Processo Voigt**, em **Avaliações do processo seletivo**, use **Adicionar uma linha** e escolha o tipo de avaliação. Preencha avaliador, revisão e data/hora aplicáveis. A data de uma entrevista cria um compromisso no Calendário para o avaliador. O candidato não é convidado automaticamente.

![Avaliações na candidatura](../../output/playwright/voigt-08-candidatura-avaliacoes.png)

*Figura 7 — Resultado das avaliações, aptidão e acesso ao registro de cada avaliação.*

Clique em **Visualização** na linha para abrir o formulário da avaliação. A candidatura é salva antes da abertura. Registre parecer e critérios; para RH, técnica e demais entrevistas, não use pontuação numérica. Os campos de pontuação são próprios de QAE.

- Em **QAE 01 (RQ 079)** ou **QAE 02 (RQ 081)**, use apenas o questionário aplicável e sua revisão vigente. Informe a nota total, máximo e corte configurados; clique **Calcular resultado**.
- Nas entrevistas, registre evidências nos critérios e no campo **Parecer**. Use **Marcar apto** ou **Marcar inapto**; a aprovação condicional solicita justificativa.
- Na etapa correspondente, o resultado **Apto** tenta avançar automaticamente. Os gates atuais e intermediários continuam valendo. Se houver pendência, leia a mensagem e conclua o requisito.
- Entrevistas de diretoria para usuários regulares exigem dois avaliadores diferentes. Uma primeira aprovação pode permanecer aguardando a segunda. O administrador do sistema é a exceção prevista para demonstrações.

## 7. Aptidão ocupacional e documentos RQ 052

### 7.1 Aptidão

Na seção **Aptidão ocupacional**, clique **Solicitar avaliação**. O usuário autorizado de Saúde Ocupacional registra **Apto** ou **Inapto** em **Recrutamento > Processo Voigt > Avaliações de aptidão**. O recrutamento vê somente o resultado agregado e os dados de auditoria. Não registre diagnóstico, laudo ou informação clínica. **Apto** tenta avançar automaticamente quando a candidatura está na etapa de exame; **Inapto** não avança.

### 7.2 Checklist de admissão

Na etapa **Admissão/documentos**, altere todos os itens obrigatórios para **Solicitado**. Ao solicitar o último item obrigatório, a candidatura tenta avançar para **Conferência admissional (RQ 052)**.

Na conferência, para cada item:

1. Clique **Registrar recebimento** quando o documento for recebido.
2. Clique **Verificar** após a conferência.
3. Confirme **Verificado por** e **Verificado em**.

O último item obrigatório verificado ou dispensado com justificativa tenta avançar para a etapa seguinte. O avanço depende também de RQ 077 aprovada e aptidão Apto. **Solicitado** não significa recebido; **Recebido** não significa verificado. Dispense somente quando o item não se aplicar e informe o motivo.

![Checklist de admissão](../../output/playwright/voigt-09-process-checklist.png)

*Figura 8 — Checklist adicional com estado e trilha de verificação.*

## 8. Decisão da proposta: contratar ou recusar

Quando a candidatura estiver em **Proposta e contrato de experiência**, abra **Processo Voigt > Decisão da proposta**. Essa seção só aparece enquanto a candidatura estiver ativa, a decisão pendente e sem empregado vinculado. A etapa não pode ser alterada manualmente.

- **Aceitar proposta e contratar**: cria o empregado pelo fluxo nativo, avança a candidatura para a única etapa global **Integração / acompanhamento (RQ 006)** e cria a integração vinculada. A operação ocorre em conjunto; se uma etapa falhar, a transação é revertida.
- **Recusar proposta e enviar ao banco de talentos**: informe motivo e banco de talentos ativo. A candidatura é encerrada/arquivada e o perfil fica disponível no banco, sem criar empregado ou RQ 006. Não reative nem reutilize essa candidatura; em novo processo seletivo, crie outra.

Não use a ação nativa **Criar empregado** nem mova manualmente a etapa. A etapa de proposta não é a etapa contratada. Após o aceite, todas as candidaturas contratadas compartilham a mesma coluna RQ 006 no Kanban.

## 9. Acompanhar integração RQ 006 e Calendário

Após o aceite, abra a candidatura e, na seção **Integração**, clique **Abrir integração RQ 006**. O formulário ocupa a tela inteira para facilitar a leitura e edição. Também é possível abrir a integração em **Recrutamento > Processo Voigt > Integração RQ 006**. O cabeçalho mostra **Integração RQ 006 - nome do candidato**; `voigt.onboarding, número` é identificador interno e não faz parte do fluxo do usuário.

1. Confira o empregado, a data de admissão e o perfil da vaga.
2. Registre os treinamentos de RH, Qualidade, Segurança e operação, além dos requisitos específicos do posto.
3. Indique líder/Anjo da Guarda e responsável pelo acompanhamento.
4. Confira **Data da avaliação** e **Data de acompanhamento da experiência**. Cada data mantém um evento de dia inteiro no Calendário, atribuído ao responsável, com lembrete interno um dia antes.
5. Use **Abrir no Calendário** para consultar ou reagendar. Salvar uma alteração no evento sincroniza a data da integração; limpar a data na integração remove o evento vinculado.
6. Quando as condições do perfil forem cumpridas, use **Aprovar liberação PRÁTICO**. Preencha as 9 habilidades e 10 atitudes do RQ 006 e registre cada resultado conforme a escala configurada. Use **Efetivar** ou **Acompanhar / adequar** para registrar a conclusão e auditoria.

Logo abaixo de **Habilidades e atitudes RQ 006**, a seção **Solicitação de desligamento RQ 078** mostra no máximo um pedido para aquela integração. Se já houver um pedido, a ação **Solicitar desligamento (RQ 078)** abre o registro existente em vez de iniciar outro. O sistema também bloqueia a criação de uma segunda solicitação vinculada à mesma integração. A lista ocupa toda a largura do formulário; clique em **Abrir solicitação** para consultar ou atualizar o pedido. Registros antigos que já eram duplicados continuam preservados para auditoria e podem ser consultados no menu **Processo Voigt > Desligamentos RQ 078**, mas somente o mais recente aparece na integração. Para um novo processo seletivo, crie uma nova candidatura e integração.

![Integração RQ 006](../../output/playwright/voigt-10-integracao-form.png)

*Figura 9 — Formulário de integração com ações de treinamento e acompanhamento.*

As datas iniciais servem como lembretes operacionais e devem ser confirmadas por RH/DP conforme o procedimento e o contrato aplicáveis. Notificações de calendário dependem das preferências do usuário e do navegador. Não trate estes eventos como definição de prazo legal.

## 10. Encerramento e consulta

Para encerramento por recusa de proposta, use a ação dedicada da seção **Decisão da proposta**. Para desligamento durante a integração, siga este roteiro:

1. Abra a candidatura e, na seção **Integração**, clique em **Abrir integração RQ 006** para acessar o registro em tela cheia.
2. Gestores Voigt e administradores do sistema podem abrir o RQ 006 e iniciar **Solicitar desligamento (RQ 078)**. Confira **Candidato**, **Funcionário** e **Integração RQ 006**; selecione **Tipo de desligamento** e, quando aplicável, **Tipo de aviso prévio** e **Data do aviso prévio**.
3. Informe a **Justificativa**, a **Data do desligamento** e selecione o **Motivo do desligamento** cadastrado no Odoo. Confira também os campos obrigatórios. Clique em **Enviar para aprovação da diretoria**; o sistema salva o registro e o formulário é atualizado para **Aguardando diretoria**.
4. Uma pessoa autorizada aprova a solicitação pela diretoria. Depois da aprovação, o estado muda para **Aguardando RH/DP** e o botão **Aprovar por RH/DP** fica disponível. Para usuários operacionais, cada aprovação deve ser feita por uma pessoa diferente do solicitante e das aprovações anteriores. Usuários administradores do sistema podem aprovar a própria solicitação nas duas etapas.
5. Depois das duas aprovações, clique em **Registrar no Odoo**. Se o funcionário tiver contrato ativo, confira os dados na tela nativa de fim da colaboração e aplique ou agende o desligamento conforme a orientação de RH/DP. Se não houver contrato ativo, o sistema arquiva o registro do funcionário, inclui uma nota explicativa no chatter da RQ 078 e conclui a solicitação automaticamente.

A barra de status e o aviso exibido no formulário indicam a etapa atual e a próxima ação. A solicitação mostra também os campos de auditoria **Aprovador da diretoria**, **Aprovação da diretoria em**, **Aprovador de RH/DP**, **Aprovação de RH/DP em** e **Registro do desligamento no Odoo**. Nos dois caminhos, a RQ 078 passa para **Desligamento aplicado** e a integração para **Encerrado**. Quando há contrato, isso ocorre depois que o Odoo aplica o desligamento nativo. Sem contrato ativo, a conclusão é registrada após arquivar o funcionário, com a justificativa anotada no chatter da RQ 078. Não use esses caminhos como substitutos de análises ou obrigações de RH/DP.

Para consultar histórico, abra a candidatura e veja a aba **Processo Voigt**, os registros de avaliação, o checklist e a integração relacionada. A trilha de auditoria informa quem tomou decisões e quando. Mantenha cada nova seleção em uma candidatura própria e preserve o histórico anterior.

## Referências

- [Relatório de implementação Voigt HR Recruitment](relatorio_implementacao_voigt_hr_recruitment.md) — regras funcionais e decisões técnicas que fundamentam este guia.
- [Odoo 20 — Apps e módulos](https://www.odoo.com/documentation/20.0/applications/general/apps_modules.html).
- [Odoo 20 — Recrutamento](https://www.odoo.com/documentation/20.0/applications/hr/recruitment.html).
- [Odoo 20 — Fluxo de recrutamento (pt_BR)](https://www.odoo.com/documentation/20.0/pt_BR/applications/hr/recruitment/recruitment_flow.html).
- [Odoo 20 — Adicionar candidatos (pt_BR)](https://www.odoo.com/documentation/20.0/pt_BR/applications/hr/recruitment/add_applicants.html).
- [Odoo 20 — Criar vagas (pt_BR)](https://www.odoo.com/documentation/20.0/pt_BR/applications/hr/recruitment/new_job.html).

**Telas ilustrativas:** capturadas na instância local de treinamento pela sessão de navegador Qure/Playwright. Nomes e registros visíveis são dados de demonstração; sua base pode ter aparência ou registros diferentes conforme permissões, tradução e configuração.
