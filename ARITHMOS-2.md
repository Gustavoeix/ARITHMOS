# ARITHMOS 2.0 • Primeira entrega de infraestrutura

A interface principal é a [Skill de pesquisa para ChatGPT](skills/arithmos-discovery/SKILL.md). Comece com o enunciado literal ou o último pacote. O modelo escolhe uma perspectiva, deriva um resultado que ataca o obstáculo, pede uma crítica específica e devolve o argumento matemático. Nenhum backend é necessário para escrever a prova convencional. A disponibilidade de pesquisa, execução de código e agentes separados varia por ambiente.

`arithmos` e `arithmos2` são aliases do mesmo comando. Ambos oferecem `--legacy` exclusivamente para compatibilidade explícita com 1.1. Por exemplo, `arithmos --legacy project list`. Esse modo restaura os comportamentos antigos, inclusive verificações antecipadas. Não use esse modo durante descoberta. O instalador padrão distribui arithmos-discovery e os três scripts portáteis. A Skill antiga só é instalada por `python scripts/install_skill.py --legacy`.

O bloqueio em Python é local ao contexto de execução. A função authorize revalida enunciado e auditoria antes de abrir o escopo de final. Geradores e compiladores consultam a mesma permissão. A saída do escopo restaura o bloqueio, inclusive em exceções. O contexto explícito `arithmos.process.compatibility()` existe para integração antiga. É uma barreira de fluxo, não um isolamento contra programas Python hostis.

## Instalação e primeiro teste

Use Python 3.11 ou superior, de preferência em um ambiente virtual. Na raiz do projeto execute os comandos abaixo. Os nomes de saída precisam estar livres para evitar sobrescrita.

```sh
python -m pip install .
arithmos2 start examples/v2-synthetic.json --total 24 --per-method 6 --output origem.json
arithmos2 route origem.json
arithmos2 context origem.json --query "mixed terms"
arithmos2 solve origem.json --output candidato.json
arithmos2 audit candidato.json --original examples/v2-synthetic.json --output revisado.json
arithmos2 final revisado.json --original examples/v2-synthetic.json --output resultado.json
```

O exemplo é uma identidade sintética. Apenas o último comando precisa de Lean 4.24.0 e, por padrão, Mathlib v4.24.0. Configure `ARITHMOS_LEAN24` com o executável e `ARITHMOS_MATHLIB_PATH` com os caminhos absolutos de `lake env printenv LEAN_PATH` numa instalação confiável após `lake build Mathlib.Tactic.Ring.Basic`. A opção explícita `--lean-only` usa grind sem Mathlib. Confira `state.phase` e o recibo, pois uma falha de compilação devolve o caso à teoria com a mensagem de erro. Indisponibilidade de ferramentas também exige revisão, sem implicar que o argumento seja falso.

## Decisões de arquitetura

A inspeção do 1.1 encontrou componentes reutilizáveis e três custos evitáveis.

| Estrutura anterior | Decisão do 2.0 |
|---|---|
| ledger, claims e mapas de dependências | Manter o arquivo histórico existente. Transferir somente estado matemático atual e deltas em HERMES. |
| context.compile_packet e replay recursivo de relatórios de órbitas | Consultar por relevância e fechar dependências dentro do limite. Nenhum histórico aninhado no fluxo novo. |
| GENESIS, THEORETICA e POLYMATH | Reutilizar divisão, substituição, validação em grade e indução simultânea. Tentar primeiro a implicação direta. Invocar busca de auxiliares apenas se necessário. |
| Geração de Lean junto da descoberta | Manter a compatibilidade antiga e acrescentar theory_only. O caminho novo gera código somente após reauditoria final. |
| APIs distintas para provas, modelos e formalização | O núcleo usa Python padrão e importações sob demanda. O roteamento orienta um papel por vez. Os 15 contratos não são 15 processos residentes. |
| Orçamentos de laboratório, campanhas e contagem de casos | Preservar as unidades antigas nos fluxos antigos. Na sessão nova limitar ações por caso e por método. Não somar ações a tokens. |

O núcleo não treina modelos nem inicia campanhas. Para atualizar contratos, altere apenas `skills/arithmos-discovery/`. Os scripts portáteis vêm de `src/arithmos/aion.py`, `src/arithmos/hermes.py` e `src/arithmos/heuresis.py`. Os dois ZIPs e o catálogo são derivados dessas fontes por `python scripts/package_v2.py`.

## Distribuição

- `dist/arithmos-2.0-plugin.zip` contém o manifesto portátil plugin.json na raiz e a Skill em skills/arithmos-discovery. Não contém MCP, chaves, pesos nem históricos.
- `dist/arithmos-2.0-skill.zip` contém a pasta da Skill independente. Quando a conta permitir, use a área de Skills do ChatGPT e a opção de upload do computador. Se o produto não aceitar ZIP, extraia a pasta e use o formato solicitado pela interface. Sem instalação, forneça SKILL.md e apenas o contrato relevante à conversa.
- `dist/arithmos-2.0-marketplace.zip` contém um catálogo de repositório local. Extraia preservando a pasta oculta .agents e registre a raiz extraída com os comandos abaixo em uma instalação compatível. O registro e a instalação já foram testados em um CODEX_HOME isolado. A disponibilidade na interface do ChatGPT varia com produto, plano e permissões. Nada foi publicado no diretório público.

```sh
codex plugin marketplace add /caminho/absoluto/do/catalogo-extraido
codex plugin add arithmos-discovery@arithmos-local
```

No ChatGPT convencional, o próprio modelo pode seguir o protocolo sem executar Python, chamar Codex ou usar APIs. Não há seleção forçada de modelo. Nenhuma execução com GPT-6.2 High foi realizada. Quando a interface não oferece ferramentas, o modelo devolve um argumento e o delta. O usuário pode transferir os arquivos entre ambientes. O modo sequencial é o padrão. A função Python `route(packet, obstacle, native=callback)` aceita um adaptador autorizado pelo ambiente. Ela entrega uma tarefa e trata a resposta como proposta. O teste usou um adaptador local de teste. A função não provisiona agentes reais nem limita a cobrança do provedor.

Documentação oficial consultada em [Package your plugin](https://developers.openai.com/plugins/build/plugins), [Skills in ChatGPT](https://help.openai.com/en/articles/20001066-skills-in-chatgpt) e [esquema Agent Plugins 1.0](https://agent-plugins.org/schemas/1.0.0/plugin.schema.json).

## HERMES • Codex → ChatGPT → Codex

1. Guarde localmente o JSON original e o envelope produzido por start. Use `original`, `obstacle` e `sufficient` para o enunciado literal, a dificuldade e um resultado que bastaria. Use as listas `references` e `assumptions` para fontes identificáveis e hipóteses. Para teoria em texto livre omita task. Atribua uma nova origem a qualquer correção de enunciado.
2. Envie o envelope à Skill. Peça que leia a fronteira, selecione o papel pertinente e devolva um delta HERMES com a demonstração convencional, dependências ou uma objeção específica. Não entregue dados privados desnecessários. Um retorno sem Python pode conter apenas um evento. O parent é o sha256 exato do envelope recebido.
3. Reaplique o delta sobre sua cópia confiável. O comando accept só incorpora eventos válidos. Nunca substitua a origem por um relatório que voltou do outro ambiente. SHA-256 detecta alterações sem autenticar o remetente.
4. Revise o argumento. Um evento challenge com parent e argument reabre um candidato contestado. A auditoria automática suporta os tipos documentados abaixo e reconstrói uma solução independente. Ela não certifica uma narrativa recebida que apenas acerte a conclusão. Outros textos permanecem provisórios para revisão matemática manual.

```sh
arithmos2 accept origem.json --events retorno.json --output retomada.json
arithmos2 route retomada.json
arithmos2 audit retomada.json --original examples/v2-synthetic.json --output auditado.json
arithmos2 final auditado.json --original examples/v2-synthetic.json --output certificado.json
```

### APORIA e a fronteira

No [contrato HERMES](skills/arithmos-discovery/references/hermes.md) cada evento identifica parent, action, focus, argument e method. A raiz é target. Uma redução cria uma folha com name e sufficient. Forneça reason para explicar que operação ficou possível. Uma equivalência acrescenta reverse. Uma simplificação registra measure com name, before e after para a mesma grandeza inteira decrescente. A eliminação parcial indica family e remaining. A exclusão estrutural identifica toda a família inválida naquele foco, com o argumento que prova a insuficiência.

O APORIA distingue mudança de frente de repetição do mesmo mecanismo no mesmo ponto. Condições necessárias, tentativas falhas e reduções sem ganho justificado não bastam. Se o bloqueio se repetir com a mesma fronteira e método, a revisão exige pivot, nova abordagem e change. Uma exclusão estrutural força revisão imediata. O separador linear gerado para uma família telescópica limitada é conferido matematicamente. Os eventos narrativos registram avaliações provisórias. O código verifica estrutura, dependências e medidas, sem decidir validade semântica de uma paráfrase. Não há alegação de solução por contagem de etapas.

### Revisão assistida para enunciados arbitrários

Preserve a origem e o candidato na máquina receptora. A resposta de revisão fica em arquivo separado. Para uma prova ou refutação sem backend, execute

```sh
arithmos review candidato.json --original problema.json --review parecer.json --output revisao.json
arithmos handoff revisao.json --original problema.json --review parecer.json --output encaminhamento.json
```

O formato mínimo de parecer para um candidato sem dependências é

```json
{"parent":"HASH_DO_CANDIDATO","reviewer":"modelo ativo em passagem sequencial","fidelity":"Conferência de quantificadores e domínio","attack":"Descrever o caso adversarial","resolution":"Registrar a derivação que responde ao ataque","dependencies":{},"gaps":[],"translation":"Definições e correspondência propostas"}
```

Substitua os textos ilustrativos por análise efetiva. Em dependencies, cubra cada ID de fato, `assumption:0`, `reference:0` e os demais índices. Uma lista gaps não vazia reabre a investigação. Sem lacunas declaradas, a revisão fica em ASSISTED_REVIEW. O encaminhamento confere novamente a ligação ao candidato e exige o parecer externo. Entrega MANUAL_FORMALIZATION_PENDING com enunciado, hipóteses, texto, dependências e plano de tradução. Não executa texto recebido, não produz Lean e nunca concede VERIFIED. A formalização de uma prova arbitrária continua exigindo trabalho assistido e conferência externa. A autoria do parecer não é autenticada pelo hash.

## Alcance da automação

- `identity` aceita a gramática inteira limitada do 1.1. A busca compara formas normais esparsas. Divergência orienta a procura do testemunho. A auditoria confere a grade de interpolação completa. O original precisa corresponder literalmente a `Identity.text()`.
- `orbit` recebe `{"kind":"orbit","data":...}` com objetivo explícito, transformação e ponto inicial conforme [INVESTIGACAO.md](INVESTIGACAO.md). Para o campo original concatene `"For every n >= 0, the specified orbit satisfies goal = 0. "` e `arithmos.hermes.encode(data)`. Tenta provar P(F)=C·P com base nula antes da busca recursiva. A refutação recompõe o ponto indicado a partir da origem. A geração final usa um índice concreto ou a indução completa.
- Hipóteses adicionais fora do esquema bloqueiam a promoção automática. Não há tradução geral de linguagem natural para Lean. A condição de novidade exige revisão da literatura.
- Consulte `route --query` com opportunity, source, reduction, construction, argument, experiment, join, transfer, recall, budget, compare ou plan. Fases de revisão têm prioridade. O protocolo selecionado consta em references/ dentro da Skill. Os papéis são instruções operacionais para o modelo ativo. A busca simbólica local executa algoritmos especializados sem modelo.
- context seleciona fatos por termos relevantes e recência, com o fecho de dependências. Nunca corta o enunciado. O padrão é 3500 caracteres. A estimativa por quatro caracteres é grosseira. measured_tokens agrega somente contagens fornecidas explicitamente em observed_tokens. unobserved_actions marca lacunas. Esses valores dependem do emissor. Limites de ações não controlam tokens internos, hardware ou custos externos. Nova ramificação de um checkpoint cria outro orçamento local, sem contador global.

## THEORIA e GENESIS • Construções orientadas por obstruções

O tipo `recurrence_sum` pede uma fórmula de extremos para uma soma ponderada. Use `examples/v2-recurrence.json` no lugar do exemplo inicial em todos os comandos. Os campos a, b, c e weight representam coeficientes inteiros em potências crescentes de n, até grau cinco. O campo power vale 1 ou 2. O campo degree limita os graus dos coeficientes auxiliares entre 0 e 8. Use `SumTask.model_validate(task).text()` de `arithmos.modules.genesis.telescoping` para fixar o enunciado antes da investigação.

Escreva x=u(n), y=u(n+1) e z=a(n)y+b(n)x+c(n). Para somar w(n)xᵖ o THEORIA procura reduzir a meta à identidade local

    F(n+1,y,z) − F(n,x,y) = D w(n) xᵖ.

O GENESIS começa sem termos. Constrói a matriz das diferenças de monômios em n, x e y. Para p=1 usa x,y,1. Para p=2 acrescenta x²,xy,y². Quando uma combinação falha, a eliminação racional fornece uma linha que anula todas as colunas escolhidas e detecta o alvo. O próximo termo precisa afetar essa linha. O campo trace guarda a obstrução e a escolha. Se nenhuma coluna disponível a afeta, a linha exclui a família limitada. A fronteira permanece aberta. Uma relação válida apenas nos estados alcançáveis ainda pode existir.

No sucesso, D é o denominador comum positivo. Uma conferência separada avalia a identidade nos pontos inteiros não negativos x+y ≤ p e nas abscissas 0 até o limite de grau do resíduo em n. Os pontos triangulares determinam um polinômio de grau total até p nas duas variáveis de estado. A soma das diferenças cancela todos os termos internos. A formalização final prova a igualdade multiplicada por D para quaisquer dois valores iniciais inteiros, inclusive no índice zero.

Por exemplo, para u(n+2)=u(n+1)+u(n)+1 e peso 1, a busca quadrática encontra F(n,x,y)=−x²+xy−x−y+n. A substituição dá F(n+1,y,x+y+1)−F(n,x,y)=x². O termo misto e a correção em n são escolhidos pelo cálculo. Isso demonstra síntese de uma fórmula dentro de um espaço prescrito. A originalidade bibliográfica da fórmula não foi investigada.

Para reproduzir a conferência independente, instale o extra symbolic e execute `python benchmarks/runners/telescoping.py`. Em 60 casos sintéticos com semente 71, a comparação de postos em SymPy concordou nas 20 construções e nas 40 exclusões limitadas. O teste também compara os valores com somas diretas para n de 0 a 20. Não é uma comparação de modelos.

## AION

Com a Skill ativa, forneça a questão ou abra a investigação atual e diga **Arithmos Persistence**. O modelo deve iniciar o trabalho no mesmo turno. Para definir limites, por exemplo, diga “Arithmos Persistence Start, com até 12 ações e 30 minutos”. Use **Arithmos Persistence Status**, **Arithmos Persistence Pause**, **Arithmos Persistence Resume** ou **Arithmos Persistence Stop**. Pause preserva a execução e Stop a encerra. Iniciar outra execução a partir dos resultados exige uma nova ativação. Não é preciso terminal no ChatGPT.

A Skill instrui o modelo a avançar depois de resultados parciais, mudar de método quando necessário e auditar a solução. O modelo interpreta comandos e conduz o trabalho matemático. Sem ferramentas, o ponto de retomada é um resumo na conversa, sem validação criptográfica. Se o ambiente não iniciar o próximo turno, use Resume na mesma conversa. Para mudar de ambiente, leve o arquivo AION e o original confiável ou o resumo com as evidências. Arquivos temporários podem expirar. O estado ativo indica intenção de continuar, sem garantir um processo em execução.

### Uso local reproduzível

Em um diretório de trabalho privado, com o pacote instalado e uma cópia de examples/v2-synthetic.json chamada original.json, execute

```sh
arithmos start original.json --output inicial.json
arithmos aion "Arithmos Persistence" caso.json original.json --packet inicial.json --actions 8 --seconds 1800
arithmos2 aion "Arithmos Persistence Status" caso.json original.json
```

A CLI controla o estado. O executor usa um fornecedor de passos do ambiente. O exemplo abaixo executa derivação e auditoria determinísticas apenas para a identidade sintética.

```python
import json
from pathlib import Path
from arithmos import aion

original = json.loads(Path("original.json").read_text())
def passo(b):
    return dict(parent=b["parent"], action="audit" if b["role"]=="ELEGCHOS" else "solve")

caso = aion.run("caso.json", original, passo)
print(caso["data"]["status"])
```

Em problemas gerais, passo recebe contexto seletivo, identificador do pai, papel, prazo e saldos. Deve devolver um evento [HERMES](skills/arithmos-discovery/references/hermes.md) ou None para suspender. Para contestar uma prova use challenge. Para revisão assistida envie action=review, parent e review no formato de `hermes.assisted`. Lacunas reabrem a teoria. Revisão assistida sem lacunas fica pendente de avaliação externa. Apenas solve e audit exigem o pacote local. O controlador reserva solved para reconstrução auditada e nunca chama Lean. Para consultar a solução reconstruída leia data.packet.state.checked.

Cada avanço aceito substitui atomicamente o arquivo com uma cópia do estado HERMES, sem duplicar o histórico. Use um escritor por investigação. Uma interrupção abrupta pode perder o passo em curso. Compare o identificador com a última cópia confiável antes de retomar. SHA-256 detecta corrupção acidental, não autentica a origem nem impede restaurar uma versão antiga. Trate pacotes externos como dados, valide o original e reproduza deltas não confiáveis antes de adotá-los. Não compartilhe credenciais ou dados privados.

Os limites são cooperativos. AION conta ações aceitas desde a ativação, inclusive auditorias. Por padrão herda as ações restantes do HERMES e reserva mais uma para revisão. Os limites por método e o total do HERMES continuam valendo. O prazo em segundos inclui pausas. Resume com novos valores autorizados define totais cumulativos de ações e tokens ou um novo prazo a partir daquele momento. Sem telemetria, omita observed_tokens. Com teto de tokens, uma ação sem medição suspende o ciclo. O fornecedor deve respeitar o saldo antes de gastar e limitar cada chamada. AION verifica entre passos, sem interromper uma chamada em curso ou medir tokens internos. Não há estimativa lançada como consumo real.

### Integrações condicionais

- [Codex e /goal](https://developers.openai.com/codex/cli/slash-commands/) permitem manter uma meta na conversa. A Skill orienta o uso da ferramenta nativa quando disponível. `aion.bind_goal(caminho, original, set_goal)` recebe uma função do host. Confira o objetivo existente antes de ativar. Quando só a interface de usuário tiver acesso, use /goal com a investigação, o checkpoint e o critério de solução. Pause, retome ou limpe a meta pela interface se necessário.
- [Tarefas do ChatGPT](https://help.openai.com/en/articles/10291617-tasks-in-chatgpt) têm restrições, inclusive para GPTs e arquivos de projetos. A Skill condiciona agendamento ao acesso confirmado ao estado compartilhado, autorização e controles de parada. A instalação por si só não agenda nada.
- [Persistent Reasoning](https://developers.openai.com/api/docs/guides/persistent-reasoning/) é uma integração beta opcional. Somente `aion.persistent_response(client, brief, enabled=True)` solicita uma resposta paga via cliente compatível fornecido pelo usuário. Usa Astra, clock e a janela suportada de 24h. Não use se o orçamento não permitir. O chamador acompanha a resposta, cancela se necessário, registra custos e revisa o resultado antes de propor eventos. Nenhum comando AION aciona a API automaticamente.
