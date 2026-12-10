# Processo de Recrutamento Voigt

Addon customizado para Odoo 20.0 que complementa o aplicativo **Recrutamento** com controles do processo admissional da Voigt.

## Objetivos

O módulo mantém o fluxo Kanban e os cadastros nativos do Odoo e adiciona:

- requisição de vaga baseada no RQ 077, com aprovações distintas do setor e diretoria;
- perfis de vaga Voigt e critérios de avaliação por perfil;
- matriz CRUD de competências por vaga, com modelos por perfil, leitura na candidatura e origem documental em cada critério;
- avaliações de RH, técnica, diretoria, QAE 01/02, organizacional e experiência, com agendamento integrado ao Calendário do Odoo;
- resultados resumidos e somente leitura das avaliações de RH e técnica na candidatura, sincronizados com a avaliação mais recente de cada tipo;
- títulos de avaliação legíveis no cabeçalho, com o tipo de avaliação e o nome da candidatura;
- cálculo de resultado QAE com nota e corte configuráveis; aprovação condicional com justificativa e aprovador diferente do avaliador;
- avanço automático da candidatura após aprovação **Apto** na avaliação da etapa atual, preservando a validação de todos os gates atravessados; a diretoria exige dois avaliadores distintos para usuários regulares, com exceção de `base.group_system`;
- checklist de admissão baseado no RQ 052, com verificação auditável e dispensa justificada;
- registro restrito de aptidão ocupacional e bloqueio de etapas sem resultado apto;
- integração RQ 006 com treinamentos, responsável operacional, habilidades/atitudes e liberação PRÁTICO;
- controles de passagem configuráveis em estágios nativos de recrutamento.

O addon estende `hr.job`, `hr.applicant` e `hr.recruitment.stage` sem alterar o código do Odoo. Os templates iniciais são uma base configurável e não substituem a validação de RH, DP, Qualidade ou Saúde Ocupacional sobre as revisões vigentes dos documentos Voigt.

Na candidatura, os campos **Entrevista RH** e **Entrevista técnica** mostram o resultado da avaliação mais recente de cada tipo: Pendente, Apto, Inapto ou Liberado condicional. São campos calculados e não podem ser preenchidos manualmente. Se a empresa tinha propriedades dinâmicas com esses mesmos rótulos, a atualização do addon as oculta para evitar duplicidade; as demais propriedades da candidatura permanecem disponíveis. A ordem das abas da candidatura é **Processo Voigt**, **Matriz de Competências**, **Detalhes**, **Nota** e **Habilidades**.

A lista **Avaliações do processo seletivo** ocupa a largura disponível na aba **Processo Voigt**. As seis colunas de dados usam a mesma largura mínima para distribuir o espaço de forma uniforme; tipo, avaliador, revisão e resultado permitem quebra de linha. A largura do botão **Abrir** permanece compacta. O título da lista fica acima da tabela, e os resumos de entrevista RH e técnica aparecem empilhados em uma única coluna no cabeçalho da candidatura. O **Checklist de admissão** segue a mesma apresentação: título acima da lista, largura disponível, colunas equilibradas e quebra de texto, mantendo a reordenação, a verificação de documentos e a dispensa restrita ao grupo responsável. **Aptidão ocupacional** usa o mesmo padrão: título e resumo antes da ação, seguido do subtítulo **Avaliações ocupacionais** e da tabela em largura total, com colunas equilibradas e quebra de texto. O botão **Solicitar avaliação** continua criando a solicitação pendente pelas regras de acesso existentes. A tabela **Integração** também ocupa toda a largura, com título acima, colunas equilibradas e quebra de texto; a integração é criada automaticamente pelo aceite da proposta, quando o empregado já foi criado e a candidatura entra no estágio de Integração **Hired Stage**.

## Compatibilidade

- Odoo **20.0**.
- Dependências diretas: `hr_recruitment` e `calendar` (Recrutamento utiliza o Calendário nativo para entrevistas e compromissos).
- Implantação em Odoo.sh ou Odoo self-hosted/on-premise. Addons com código Python não podem ser instalados diretamente no Odoo Online.
- Licença declarada no manifesto: LGPL-3.

## Instalação

### Repositório local

O diretório `addons/` deste repositório já está incluído no caminho de addons da configuração local. Para instalar em uma base descartável nova pelo runner usado no IDE:

```bash
set -a
source local-infra/.local/ide-runner.env
set +a
PYTHONPATH="$PWD" ./.venv/bin/python local-infra/ide-runner/odoo_ide_runner.py \
  --http-interface=127.0.0.1 --http-port=8070 \
  -d voigt_hr_recruitment_install_test \
  --init=voigt_hr_recruitment --stop-after-init
```

Para iniciar a interface na mesma base, execute o runner sem `--stop-after-init`:

```bash
set -a
source local-infra/.local/ide-runner.env
set +a
PYTHONPATH="$PWD" ./.venv/bin/python local-infra/ide-runner/odoo_ide_runner.py \
  --http-interface=127.0.0.1 --http-port=8070 \
  -d voigt_hr_recruitment_install_test
```

Acesse `http://127.0.0.1:8070`. Inicie primeiro o PostgreSQL local do projeto. Use um nome de banco que possa ser descartado; não execute a instalação ou testes em base produtiva.

### Odoo self-hosted/on-premise

1. Copie/versione a pasta `voigt_hr_recruitment/` em um diretório raiz de addons customizados, por exemplo `/opt/odoo/custom-addons/voigt_hr_recruitment/`.
2. Adicione `/opt/odoo/custom-addons` à opção `addons_path` da configuração do Odoo, mantendo também os diretórios padrão de addons, e reinicie o serviço.
3. Em uma base de desenvolvimento/staging, instale pelo comando abaixo (ajuste configuração, caminho do executável e nome da base):

   ```bash
   ./odoo-bin -c /etc/odoo.conf -d voigt_recruitment_test \
     --init=voigt_hr_recruitment --stop-after-init
   ```

4. Ou instale pela interface: habilite modo desenvolvedor, acesse **Aplicativos > Atualizar lista de aplicativos > Atualizar**, remova o filtro **Aplicativos**/selecione **Extra**, pesquise **Voigt Recruitment Process** e clique em **Ativar**.

### Odoo.sh

Inclua o addon em um repositório/branch conectado ao projeto Odoo.sh. Publique primeiro em uma branch de desenvolvimento, atualize a lista de Apps e instale em base de teste. Promova para staging e valide o processo antes de produção. Odoo.sh detecta addons incluídos no repositório. Não foi realizada implantação Odoo.sh nesta entrega.

### Atualização

Faça backup/snapshot antes de atualizar qualquer base com dados. Com o código já presente no `addons_path`, atualize a base de teste com:

A versão `20.0.1.1.53` inclui a migração dos lembretes das integrações RQ 006 existentes. Ela preserva as datas, cria os eventos correspondentes e escolhe como responsável o usuário interno do recrutador, o criador da integração ou o administrador, nessa ordem. A versão `20.0.1.1.54` apresenta cada formulário com o título **Integração RQ 006 - nome do candidato**, substituindo a referência técnica automática pelo nome que ajuda a pessoa usuária a reconhecer o registro. A versão `20.0.1.1.55` bloqueia a gravação de candidatura vinculada a vaga de outra empresa e impede que uma candidatura legada com empresa divergente faça a lista geral tentar ler uma vaga fora das empresas ativas.

```bash
./odoo-bin -c /etc/odoo.conf -d voigt_recruitment_test \
  --update=voigt_hr_recruitment --stop-after-init
```

No ambiente local, use o runner e o arquivo `ide-runner.env` como nos exemplos anteriores. Pela interface, abra o menu do addon em **Aplicativos** e selecione **Upgrade**. Faça upgrade e eventual desinstalação somente após validar os efeitos na cópia; a remoção de um módulo pode apagar registros relacionados.

### Idioma e traduções

Os termos do addon seguem o fluxo padrão de internacionalização do Odoo: o template `i18n/voigt_hr_recruitment.pot` é exportado do módulo e `i18n/pt_BR.po` fornece as traduções para português do Brasil. O Odoo carrega as traduções do módulo ao instalá-lo/atualizá-lo quando o idioma está instalado. Portanto, para exibir os rótulos traduzidos:

1. Instale **Português (Brasil)** em **Definições > Traduções > Idiomas** (o nome pode variar conforme edição e idioma ativo).
2. Em **Definições > Usuários e Empresas > Usuários**, abra cada usuário que operará o recrutamento e configure **Idioma = Português (BR)**. Também é possível usar **Definições > Usuários > Gerenciar usuários** na página inicial. O idioma escolhido por cada usuário determina os rótulos apresentados a ele.
3. Atualize o módulo (`--update=voigt_hr_recruitment` pela linha de comando ou **Aplicativos > Upgrade**) e atualize a página. Em geral, o idioma ativo e o idioma do usuário precisam estar configurados; selecionar pt_BR apenas como idioma da base não troca automaticamente a preferência individual.

Para atualizar traduções após mudar modelos, views ou textos Python, reexporte o `.pot` com a versão de Odoo usada no projeto, revise/complemente o `.po` e atualize o módulo numa base de teste. No Odoo 20, o comando de exportação pode ser executado assim (ajuste configuração e base):

```bash
./odoo-bin i18n export -c /etc/odoo.conf -d voigt_recruitment_test \
  --languages=pot --output=addons/voigt_hr_recruitment/i18n/voigt_hr_recruitment.pot \
  voigt_hr_recruitment
```

Não sobrescreva traduções revisadas sem comparar o novo template. A interface de exportação/importação do Odoo e a plataforma de tradução de módulos descritas na documentação oficial podem ser usadas para colaborar na revisão; mantenha o `.po` pt_BR versionado junto ao addon para que instalações reproduzíveis recebam as mesmas traduções.

## Configuração inicial

### Usuários e grupos

Em **Definições > Usuários e Empresas > Usuários** (ou **Definições > Usuários > Gerenciar usuários**), atribua os grupos conforme a matriz aprovada pela Voigt:

| Grupo | Uso |
|---|---|
| `Recruitment / User` (`hr_recruitment.group_hr_recruitment_user`) | Acesso padrão ao recrutamento e ao menu de solicitações RQ 077. A aba Voigt no cadastro do candidato está restrita ao Voigt Recruitment Manager nesta versão. |
| `Voigt Recruitment Manager` | Aprovações Voigt, templates, operações de checklist, integração e decisões PRÁTICO/finais. Herda o gerente de recrutamento do Odoo. |
| `Voigt Occupational Health` | Leitura/edição do modelo restrito de aptidão; não dá acesso a `hr.applicant` nem permite criar solicitação de exame. O recrutamento autorizado cria a solicitação. |
| `Voigt Organizational Psychologist` | Acesso a campos e avaliações organizacionais conforme a matriz de acesso. Acesso a candidatos e o fluxo operacional precisam ser validados em UAT. |

Para o tutorial ponta a ponta, o Administrator (grupo `base.group_system`) recebe exceções de aprovação própria e de acesso à aptidão ocupacional. Esse é um perfil privilegiado de administração/teste. No fluxo operacional, mantenha requisitante, aprovador do setor e diretoria distintos e use o grupo **Voigt Occupational Health** para o responsável de Saúde Ocupacional. Não conceda administração do sistema a recrutadores para contornar permissões.

### Estágios do recrutamento

O addon não cria nem renomeia os estágios nativos. Na base Voigt, abra **Recrutamento > Configuração > Estágios**, edite os estágios existentes, associe vagas no campo nativo de vagas específicas e escolha o campo **Controle de passagem Voigt**. Se **Estágios** não estiver visível, ative o modo desenvolvedor em **Definições > Configurações gerais > Ferramentas de desenvolvimento > Ativar o modo de desenvolvedor** e volte ao menu Recrutamento. O nome **Vagas de emprego** na tela inicial do Recrutamento é onde se criam/abrem vagas; o texto homônimo que aparece como título de grupo no menu Configuração não é um atalho.

| Controle | Regra antes de entrar na etapa |
|---|---|
| Sem bloqueio Voigt | Nenhuma validação extra do addon. |
| Exige avaliação RH aprovada | Precisa existir avaliação RH com resultado Apto ou Liberado condicional. |
| Exige entrevista técnica aprovada | Precisa existir avaliação técnica com resultado Apto ou Liberado condicional. |
| Exige documentos e aptidão ocupacional | Todos os itens obrigatórios precisam estar verificados/dispensados, e a aptidão atual precisa ser Apto. |
| Exige aprovação RQ 077, documentos e aptidão | Exige RQ 077 aprovada vinculada à vaga, checklist obrigatório completo e aptidão Apto. |

As validações são feitas no servidor ao gravar a etapa. A equipe de RH deve mapear seus estágios reais para essas travas e testar as transições. Não aplique um gate a uma etapa usada por vagas que não adotam essa regra sem validar o efeito.

### Perfis e templates

Na vaga, selecione **Perfil do processo Voigt**:

- Administrativo;
- Auxiliar de Produção - Rebarbação;
- Auxiliar de Produção - Moldagem;
- Mecânico de Manutenção;
- Outro.

Revise os menus **Processo Voigt > Modelos do checklist**, **Critérios por perfil** e **Habilidades e atitudes RQ 006**. Os registros carregados inicialmente são exemplos baseados nos documentos consultados. Ajuste-os às revisões aprovadas antes de uso real. Critérios técnicos do Mecânico e de Produção são gerados a partir do perfil da vaga.

## Guia de uso do processo

### 1. Abrir e aprovar uma solicitação RQ 077

1. Acesse **Recrutamento > Processo Voigt > Solicitações RQ 077** e crie uma solicitação.
2. Informe empresa e departamento; em **Cargo solicitado**, selecione uma posição ativa daquele departamento. O campo filtra as vagas existentes por empresa e departamento. Se o cargo ainda não existir, preencha os demais dados, salve a RQ como rascunho e use **Criar e editar…** no campo para cadastrar uma posição com a empresa/departamento já sugeridos. Defina também quantidade, tipo (efetivo, temporário ou estagiário), motivo, justificativa, jornada e referência salarial. Se o motivo for substituição, informe quem/cargo será substituído.
3. Confira a aba **Vagas** da solicitação: a posição selecionada fica ligada à RQ. Clique **Enviar para aprovação** somente depois de selecionar/criar o cargo. O aprovador do setor usa **Aprovar setor**; o solicitante não pode aprovar a própria solicitação. Com gestor do departamento configurado, ele deve aprovar, salvo autorização do grupo Voigt Manager.
4. Um segundo usuário, diferente do solicitante e do aprovador do setor, usa **Aprovar diretoria**. Para rejeitar, preencha o motivo e use **Rejeitar**.

O atalho **Criar e editar…** cria a posição sem publicá-la. A seleção na RQ registra o vínculo e habilita a conferência do processo; divulgue/inicie a seleção apenas depois da aprovação. Alterações materiais, inclusive trocar o cargo, em uma solicitação já aprovada retornam a solicitação para rascunho e limpam as aprovações anteriores. Registros antigos conservam o nome textual do cargo e devem receber uma vaga correspondente no novo campo antes de serem enviados novamente.

### 2. Criar a vaga e associar candidatos

Depois da aprovação, confira a aba **Vagas** da RQ e abra a posição em **Recrutamento > Vagas de emprego > Configurar**. A aba **Processo Voigt** vem primeiro. Use-a para ler o perfil e o resumo da RQ vinculada (número, status, motivo, contratação, quantidade, salário, jornada e justificativa). Os campos nativos **RQ 077 - Número da requisição**, **RQ 077 - Motivo da abertura** e **RQ 077 - Tipo de contratação** também são preenchidos automaticamente pelo addon ao vincular a vaga; não é preciso digitá-los. O resumo da aba é somente leitura. O addon sincroniza valores sem alterar a definição de propriedades da empresa nem arquivos de outros módulos; a atualização preenche também posições já vinculadas a uma RQ. Empresa e departamento seguem nos detalhes nativos. O campo de vínculo guarda uma RQ por posição e não ajusta automaticamente a quantidade de vagas. Não duplique vagas nem substitua vínculos sem validação de RH. O tutorial do relatório detalha a seleção/criação de vaga na seção 10.4 e a conferência na 10.6.

### Matriz de competências por vaga

Em **Recrutamento > Vagas de emprego > Configurar > Processo Voigt**, o grupo **Voigt Recruitment Manager** define o perfil e mantém as competências próprias daquela posição. A lista inclui categoria, descrição, nível esperado e fonte; pode ser criada/alterada conforme revisão do cargo. O recrutador comum consulta o perfil e a mesma matriz em modo somente leitura na candidatura, pela aba **Matriz de Competências**. Essa aba não grava a avaliação: resultados e evidências devem ser registrados na avaliação técnica.

Modelos iniciais ficam em **Recrutamento > Processo Voigt > Modelos da matriz de competências** e podem ser editados por perfil. Ao selecionar um perfil em uma vaga que ainda não tenha competências, o addon copia o modelo correspondente. Modelos atualizados não sobrescrevem linhas já existentes. Na instalação/atualização, posições existentes recebem dados somente quando o perfil é identificado ou inferido com segurança: Auxiliar de Produção em Moldagem ou Rebarbação/Acabamento e cargos com nome compatível de Mecânico de Manutenção. Posições ambíguas ficam para classificação manual pelo RH.

Na candidatura, a aba **Processo Voigt** organiza os blocos nesta ordem: **Avaliações do processo seletivo**, **Aptidão ocupacional**, **Checklist de admissão**, **Decisão da proposta** e **Integração**. A aptidão fica logo após as avaliações e antes da conferência documental, acompanhando a ordem das etapas do processo. As listas ficam em largura total, com título acima, colunas equilibradas e quebra de texto. O botão curto **Abrir** (ícone de abrir registro) acessa o formulário completo sem a legenda longa que quebrava em duas linhas. No checklist, solicitar o último item obrigatório avança a candidatura da etapa **Admissão/documentos** para a próxima etapa. Na etapa **Conferência admissional (RQ 052)**, verificar ou dispensar o último item obrigatório tenta avançar automaticamente para a próxima etapa, desde que aptidão **Apto**, RQ 077 aprovada e demais gates estejam atendidos. **Registrar recebimento** muda um documento solicitado para recebido e **Verificar** conclui a conferência do item; a dispensa exige justificativa. A seção **Decisão da proposta** aparece apenas na etapa de proposta com candidatura ativa e decisão pendente. Em **Aptidão ocupacional**, o resultado **Apto** avança a candidatura da etapa de exame para a próxima fase, respeitando os gates; **Inapto** não avança. O botão **Solicitar avaliação** conserva sua ação e regra de visibilidade. A tabela de **Integração** mantém **Adicionar uma linha** e a criação automática ao contratar a candidatura. As regras e permissões existentes permanecem aplicadas.

As matrizes iniciais foram derivadas de documentos da pasta `0-PROCESSO_ADMISSIONAL`, incluindo as descrições de vaga de Auxiliar de Produção (08/01/2026 e REV 07/2026 - Moldagem), Mecânico de Manutenção (10/2026) e fichas de habilidades e atitudes de 2023. O arquivo TAB 01 vigente não foi localizado. Portanto, essas linhas são referências de partida, precisam de validação de RH/gestores e não devem ser tratadas como critérios eliminatórios até aprovação formal.

Se a base já usava uma versão anterior do addon, um administrador deve atualizar **Voigt Recruitment Process** em **Aplicativos > localizar o addon > menu de ações > Atualizar**. O upgrade executa o preenchimento inicial das três propriedades nas vagas que já tinham vínculo com RQ 077; recarregue o formulário depois da atualização.

Cadastre cada candidatura usando o fluxo nativo e associe-a à vaga. O addon cria automaticamente os itens ativos do checklist que sejam globais (`all`) ou do perfil da vaga. O usuário ainda deve registrar avaliações e evidências; o addon não importa currículos ou preenche pareceres.

Antes de cadastrar, pesquise o nome na lista de candidaturas. Se já existir candidatura ativa para a mesma vaga/processo, continue nela. Se houver apenas registros históricos de outra vaga ou seleção, crie uma nova candidatura para a vaga atualmente aprovada e preserve os registros antigos: cada candidatura tem seu próprio estágio, checklist e avaliações. A aba **Processo Voigt** exige o grupo **Voigt Recruitment Manager**; recrutadores com acesso padrão podem cadastrar a candidatura e encaminhá-la ao responsável Voigt. O relatório de implementação, seção 10.7, contém um exemplo fictício e o procedimento passo a passo para os dois casos.

### 3. Registrar avaliações e resultados

Com usuário Voigt Manager, abra a aba **Processo Voigt** do candidato e adicione avaliações em **Avaliações**. Selecione RH, técnica, diretoria, QAE 01, QAE 02, organizacional ou experiência e confirme avaliador, data e revisão.

- **QAE 01/02:** informe a nota total obtida na aplicação da rubrica aprovada, máximo (padrão 100) e corte (padrão 60). Clique **Calcular resultado**. A nota igual/acima do corte resulta em Apto; abaixo, Inapto. O addon não corrige respostas. Os campos de pontuação aparecem somente para QAE.
- **Entrevista/avaliação não QAE:** informe data e hora no campo **Data e hora da avaliação**. O addon cria uma reunião de uma hora no Calendário, atribuída ao avaliador, com lembrete Odoo padrão de 15 minutos. O seletor padrão trabalha com precisão de minutos e armazena os segundos como `00`. Use **Abrir no Calendário** para conferir ou reagendar; mudanças feitas no evento atualizam a avaliação. O candidato não é convidado automaticamente. Depois, o avaliador indicado ou Voigt Manager usa **Marcar apto** ou **Marcar inapto**. Ao marcar Apto na etapa correspondente, a candidatura avança automaticamente para a próxima etapa aplicável. O mesmo fluxo normal de mudança de etapa executa os gates; se outro requisito impedir a saída, a decisão Apto é mantida e uma notificação explica o bloqueio. Uma avaliação técnica cria linhas de critério do perfil para preencher evidências e notas. A pontuação não é aplicada às entrevistas; alterar campos de pontuação reinicia o resultado como **Pendente**.
- **Aprovação condicional:** clique **Aprovar condicionalmente** para abrir o assistente, confira a candidatura/tipo de avaliação, informe o motivo e o acompanhamento necessário e confirme. A justificativa, o aprovador e a data/hora ficam registrados. O aprovador não pode ser o avaliador, exceto Administrator no tutorial de teste.

Se uma transição automática for bloqueada por um gate, a etapa não muda, o Odoo retorna a avaliação daquela tentativa para **Pendente**, atualiza a tela e mostra o requisito que falta. Para entrevistas da diretoria, uma primeira aprovação regular pode permanecer **Apto** enquanto aguarda a segunda pessoa; a segunda aprovação distinta tenta avançar a candidatura. Usuários com `base.group_system` podem concluir a etapa com uma única aprovação.

Para mover o candidato a estágio com gate RH/técnico, o resultado correspondente deve ser Apto ou Liberado condicional. A aprovação Apto na etapa correspondente aciona o avanço automático; a aprovação condicional continua registrada e os gates são verificados quando a candidatura for movida. O addon não envia mensagem de seleção ao candidato; o evento de Calendário fica vinculado à candidatura e os lembretes seguem as configurações padrão do Odoo.

### 4. Completar documentos e aptidão

1. Com usuário Voigt Manager, no **Checklist de admissão**, altere o item para Solicitado e depois Recebido conforme o processo. Com o documento recebido, clique **Verificar** para registrar usuário e horário.
2. Itens opcionais não bloqueiam a etapa. Itens obrigatórios devem estar Verificados ou Dispensados. A dispensa exige motivo e papel Voigt Manager.
3. Voigt Manager solicita aptidão ocupacional no bloco correspondente do candidato. A equipe autorizada abre **Processo Voigt > Avaliações de aptidão** e usa **Registrar apto** ou **Registrar inapto**.
4. O módulo guarda somente a conclusão e metadados de auditoria no modelo restrito. Não registre diagnóstico, exame, prontuário ou detalhe clínico em campos ou chatter.

Os gates de admissão e proposta exigem resultado ocupacional Apto. O grupo de saúde não tem permissão de leitura do candidato; não conceda essa permissão para facilitar o fluxo sem aprovação formal da matriz de acesso.

### 5. Proposta, contratação e RQ 006

Antes de uma etapa de proposta, confira que a vaga da candidatura está ligada à RQ 077 aprovada e finalize checklist obrigatório e aptidão. O addon não gera proposta, contrato ou datas contratuais de 45+45 dias.

A etapa **Proposta e contrato de experiência** permanece pendente até a resposta do candidato e não é marcada como **Hired Stage**. Na aba **Processo Voigt**, a seção **Decisão da proposta** aparece somente nessa etapa, enquanto a candidatura estiver ativa, a decisão pendente e não houver empregado vinculado. A visibilidade é calculada pelo servidor a partir do gate da etapa e do estado da candidatura. O botão **Aceitar proposta e contratar** cria e vincula o empregado pelo fluxo nativo, avança à única etapa **Integração / acompanhamento (RQ 006)** marcada como **Hired Stage** e cria uma integração RQ 006. A criação e o avanço ocorrem na mesma transação. O botão **Recusar proposta e enviar ao banco de talentos** exige motivo e banco ativo, encerra a candidatura como recusada e cria/vincula o perfil de talento sem vaga; não cria empregado nem integração. Fora da etapa de proposta, as ações não são exibidas.

A etapa **Integração / acompanhamento (RQ 006)** é global, sem vínculo exclusivo com vaga ou empresa, para que todas as candidaturas contratadas apareçam na mesma coluna do Kanban. Ao aceitar a proposta, o sistema cria essa etapa quando ela ainda não existe ou reutiliza a existente. Na atualização para a versão `20.0.1.1.52`, as etapas Voigt de integração contratada criadas por vaga são consolidadas em uma única etapa; candidaturas contratadas são movidas para ela e mantêm seus vínculos com empregado e integração. Se houver candidatura sem proposta aceita ou empregado em uma etapa duplicada, a consolidação é bloqueada para revisão administrativa.

Na atualização, o estágio existente com nome **Novo / triagem** recebe o gate **Exige decisão válida de aderência à matriz** quando ainda está sem um gate Voigt. Se esse estágio tiver outro nome ou já possuir outro controle, configure o gate manualmente. Ao sair desse estágio (inclusive quando for pulado), o sistema valida a propriedade de seleção da empresa **Aderência à Matriz de Competências**. Quando a vaga não tem linhas na matriz, a propriedade é preenchida automaticamente com **Atende aos requisitos avaliados**, pois não há critérios prévios a comparar; as competências podem ser verificadas nas etapas seguintes. Isso ocorre ao selecionar/salvar a vaga para uma candidatura e na atualização para candidaturas existentes sem decisão. Decisões já preenchidas são preservadas. Com matriz cadastrada, somente **Atende aos requisitos avaliados** permite avançar sem justificativa; **Exceção em análise** exige texto na aba **Nota**. **Pendente** e **Não atende aos requisitos avaliados** bloqueiam o avanço e exibem a ação **Encerrar e enviar ao banco de talentos**. Essa ação abre um assistente que solicita motivo e banco ativo da empresa; ao confirmar, arquiva a candidatura e preserva o perfil no banco selecionado. O resultado é lido da propriedade dinâmica pelo rótulo e pelas opções configuradas, sem depender de identificadores gerados pelo Odoo.

Um usuário Voigt Manager abre **Recrutamento > Processo Voigt > Integração RQ 006** e:

1. confirma admissão e responsável operacional (líder/Anjo da Guarda);
2. registra conclusão dos treinamentos de RH, Qualidade, Segurança, operação e entrega de documentos técnicos;
3. preenche requisitos do perfil: tarefa e EPIs em Rebarbação/Moldagem; treinamento de equipamentos/rotinas no perfil Mecânico;
4. confere as datas de avaliação, que por padrão são 15 dias e 30 dias após admissão, define **Responsável pelo acompanhamento** e ajusta as datas conforme procedimento vigente;
5. avalia as nove habilidades e dez atitudes com escala 0, 1, 3 ou 5, registrando notas e evidências;
6. usa **Aprovar liberação PRÁTICO** somente após realizar os treinamentos gerais e específicos exigidos;
7. após completar todas as 19 notas, registra **Efetivar**, **Acompanhar / adequar** ou **Encerrar**.

Cada data gera um evento de dia inteiro no **Calendário** do Odoo, atribuído ao responsável pelo acompanhamento e com lembrete interno um dia antes. **Abrir no Calendário** permite conferir ou reagendar o compromisso; alterações feitas no evento atualizam a data no RQ 006. Ao limpar uma data, o evento correspondente é removido. O responsável precisa ser um usuário interno ativo, com acesso ao Calendário. A exibição de notificações do Odoo no navegador depende das preferências de notificação do usuário e do navegador. A atualização `20.0.1.1.53` cria eventos também para registros RQ 006 existentes e atribui-os ao usuário vinculado ao recrutador da candidatura ou, se ele não estiver configurado, ao usuário que criou a integração (com fallback para o administrador se necessário).

**Importante:** PO 017 Rev. B e RQ 006 Rev. A divergem quanto ao primeiro prazo de avaliação (uma semana completa versus 15–30 dias). As datas padrão são lembretes internos configuráveis, não prazos legais definidos pelo addon. RH/DP e Qualidade devem validar os prazos aplicáveis, o contrato assinado e eventuais instrumentos coletivos antes de usar a agenda em produção.

## Limites e cuidados

- O módulo não cria automaticamente estágios, vagas, propostas, contratos ou e-mails. Avaliações com data e hora e as duas datas RQ 006 criam eventos no Calendário do Odoo, com lembretes internos atribuídos aos responsáveis.
- QAE registra a pontuação total inserida pelo avaliador; não interpreta respostas.
- Templates/checklists iniciais são intencionalmente mínimos e precisam de revisão por RH/DP e SGQ.
- Não são critérios automáticos: idade, estado civil, filhos, moradia, aparência ou condição clínica. Experiência com lixadeira para Rebarbação é diferencial, não eliminatório.
- Teste permissões, gates e atualização em staging com dados sintéticos. O relatório completo de implementação e decisões está em [`doc/voigt/relatorio_implementacao_voigt_hr_recruitment.md`](../../doc/voigt/relatorio_implementacao_voigt_hr_recruitment.md).

## Tutorial guiado com dados fictícios

O tutorial detalhado com caminhos de menu (breadcrumbs), dados de exemplo, estágios, campos e resultado esperado está em [`doc/voigt/relatorio_implementacao_voigt_hr_recruitment.md`](../../doc/voigt/relatorio_implementacao_voigt_hr_recruitment.md), seção **10. Tutorial passo a passo do fluxo seletivo e admissional**. Use uma base de teste e a candidatura fictícia indicada ali; não use dados reais nem execute o exemplo em produção.

### Navegação observada na instância Voigt

Os rótulos da interface podem diferir de tutoriais genéricos conforme versão, idioma e modo desenvolvedor. Nesta base Odoo 20 em pt_BR:

- O aplicativo **Definições** contém **Usuários e Empresas > Usuários**; a página inicial também oferece **Usuários > Gerenciar usuários**.
- O aplicativo **Funcionários** exibe **Departamentos** diretamente na barra superior, sem passar por **Configuração**.
- O aplicativo **Recrutamento** abre no painel **Vagas de emprego**; use **Novo** para criar uma vaga. **Cargos** não é o nome deste menu.
- **Recrutamento > Configuração > Estágios** requer modo desenvolvedor nesta instância. Para habilitá-lo: **Definições > Configurações gerais > Ferramentas de desenvolvimento > Ativar o modo de desenvolvedor**. Ao terminar, pode desativá-lo pelo menu de ferramentas do desenvolvedor.
- Para a lista geral de candidatos: **Recrutamento > Candidaturas > Todas as candidaturas**.

Esses caminhos foram conferidos na interface local. A documentação oficial confirma que o painel principal de Recrutamento lista as vagas e que as etapas podem ser editadas e limitadas a vagas específicas: [Recrutamento no Odoo 20](https://www.odoo.com/documentation/20.0/applications/hr/recruitment.html). Para usuários, consulte [Usuários no Odoo 20](https://www.odoo.com/documentation/20.0/applications/general/odoo_basics/users.html).

## Testes do addon

Para executar os testes Odoo na base descartável local:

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

O teste deve ser executado em banco de desenvolvimento, nunca em produção. A suíte Odoo cobre regras de negócio, permissões, integração, abas/views e cópia conservadora das matrizes por perfil. O relatório de implementação registra a última execução validada.

## Referências Odoo

- [Instalar e atualizar Apps/módulos](https://www.odoo.com/documentation/20.0/applications/general/apps_modules.html)
- [Criar módulos no Odoo.sh](https://www.odoo.com/documentation/20.0/administration/odoo_sh/create_module.html)
- [Manifesto de módulo](https://www.odoo.com/documentation/20.0/developer/reference/backend/module.html)
- [Segurança do backend](https://www.odoo.com/documentation/20.0/developer/reference/backend/security.html)
- [ORM](https://www.odoo.com/documentation/20.0/developer/reference/backend/orm.html)
- [Testes unitários Odoo](https://www.odoo.com/documentation/20.0/developer/tutorials/unit_tests.html)
- [Tradução de módulos Odoo](https://www.odoo.com/documentation/20.0/developer/howtos/translations.html)
- [Tutorial de construção de módulos e fluxo POT/PO](https://www.odoo.com/documentation/20.0/developer/tutorials/backend.html)
- [Diretrizes de código Odoo, incluindo uso de `self.env._()`](https://www.odoo.com/documentation/20.0/contributing/development/coding_guidelines.html)


Os gates do campo **Controle de passagem Voigt** representam os requisitos para concluir a fase atual. Eles são conferidos ao sair do estágio configurado e também ao pular uma fase protegida na sequência; retornar para uma fase anterior continua permitido. No estágio **Novo / triagem**, configure **Exige decisão válida de aderência à matriz**. Configure também entrevista RH, entrevista técnica, admissão/documentos e conferência RQ 052 nas etapas em que essas atividades ocorrem.

Na candidatura, selecionar uma etapa na barra de status executa a validação e salva a mudança em uma ação. Se houver pendências, o servidor rejeita a gravação e mantém a candidatura na etapa atual. As mensagens dos gates têm traduções pt_BR correspondentes no `.pot` e no `.po` do addon.

### Decisão da proposta e entrada em integração

Configure o estágio **Proposta e contrato de experiência** com o controle **Etapa de decisão da proposta Voigt** e deixe desmarcada a opção **Etapa contratada**. O grupo **Voigt Recruitment Manager** herda o acesso de usuário de Funcionários necessário para criar o empregado pelo aceite nativo. A etapa global **Integração / acompanhamento (RQ 006)** é marcada como **Etapa contratada** e recebe o gate **Exige aceite da proposta e empregado criado**. Não configure uma cópia por vaga. A etapa é criada automaticamente no primeiro aceite, se não existir. A atualização para `20.0.1.1.52` consolida as etapas antigas de integração Voigt por vaga. Ações nativas de criar empregado, recusar/arquivar ou adicionar diretamente ao banco ficam impedidas/ocultas na etapa de decisão, para preservar a auditoria do caminho Voigt.

O aceite é autorizado somente a Voigt Managers e valida a candidatura, requisitos de admissão e RQ 077 aprovada. A ação então reutiliza ou cria a etapa global compartilhada e cria empregado e integração na mesma transação. A recusa abre uma janela para motivo e banco de talentos. Os artefatos corporativos RQ 052, RQ 077 e RQ 078, bem como PO 017 e RQ 006 disponíveis em `0-PROCESSO_ADMISSIONAL/SGQ/0-Em análise`, são revisões de 2020; RH/DP deve confirmar a vigência e os passos de contratação antes do uso em produção.
