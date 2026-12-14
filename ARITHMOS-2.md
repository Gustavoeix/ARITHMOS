# ARITHMOS 2.0 • Primeira entrega de infraestrutura

O comando `arithmos2` inicia uma investigação pela pergunta matemática. O comando `arithmos` continua disponível para fluxos da versão 1.1, inclusive os que formalizam cedo. Não o use como orquestrador do fluxo novo. A base preservada é o commit `4e0c161`. A versão 2.0 fica na branch dedicada arithmos-2.0.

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

O núcleo não treina modelos nem inicia campanhas. Para atualizar contratos, altere apenas `skills/arithmos-discovery/`. A versão portátil do HERMES vem de `src/arithmos/hermes.py`. Os dois ZIPs e o catálogo são derivados dessas fontes por `python scripts/package_v2.py`.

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

O [contrato HERMES](skills/arithmos-discovery/references/hermes.md) contém o formato dos eventos. Não edite o estado diretamente. Use reduce apenas para uma obrigação cuja suficiência esteja explicada. establish exige uma folha e referências a todas as filhas estabelecidas. As afirmações recebidas permanecem provisórias. Duas ações sem fechamento acionam APORIA. Para retomar, use pivot com método diferente e descreva a mudança. O sistema bloqueia a repetição pelo identificador do método e pelo hash do argumento normalizado. Avaliar a diferença conceitual entre duas paráfrases continua sendo uma tarefa matemática.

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
