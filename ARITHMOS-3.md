# ARITHMOS 3.0 • Descoberta e convergência

## Começar pelo problema

No ChatGPT, use a [Skill portátil](dist/arithmos-3.0-skill.zip) na área de Skills se a conta aceitar esse formato. Se necessário extraia a pasta. Sem instalação, forneça SKILL.md e somente as referências relevantes. O [plugin](dist/arithmos-3.0-plugin.zip) depende de suporte do ambiente a plugins com Skills. Diga “Investigue este enunciado sem alterar os quantificadores” ou “Compare estas oportunidades e selecione uma com evidência concreta de redução”. Para continuar com a mesma questão use **Arithmos Persistence**. Start, Pause, Resume, Status e Stop permanecem disponíveis conforme o [guia AION](ARITHMOS-2.md#aion).

No Codex, extraia o [catálogo](dist/arithmos-3.0-marketplace.zip) e execute `codex plugin marketplace add /caminho/extraido` e `codex plugin add arithmos-discovery@arithmos-local`. Outra opção é `python scripts/install_skill.py` na raiz do repositório. Não sobreponha uma instalação anterior sem preservá-la. Para gerar os três ZIPs a partir da Skill canônica use `python scripts/package_v2.py` (nome histórico).

Deep Research designa a metodologia compartilhada de investigação. O modelo ativo conduz as derivações, com revisão sequencial identificada quando não há agentes independentes. Sem Python, use o grafo curto em texto, preserve argumentos e fontes no arquivo ou conversa e marque revisões sem verificação automática. Reabrir outro turno, agendar tarefas e recuperar arquivos dependem do ambiente. O protocolo não habilita ferramentas por conta própria.

## Exemplo local

Com Python 3.11 ou posterior, em uma cópia limpa, use nomes de saída novos.

```sh
python -m pip install .
arithmos3 start examples/v3-positive.json --output inicio.json
arithmos3 solve inicio.json --output candidato.json
arithmos3 audit candidato.json --original examples/v3-positive.json --output auditado.json
arithmos3 status auditado.json --original examples/v3-positive.json
```

Os aliases arithmos e arithmos2 continuam válidos. A questão sintética testa 1 − 4x + 4x² + 0x³ no intervalo unitário. O zero final força uma representação de grau três. A divisão em 1/2 separa dois intervalos com coeficientes de Bernstein não negativos. A auditoria expande os certificados na base de potências, verifica cobertura sem lacunas e reconstrói a conclusão. Para refutações confere o ponto racional e o valor negativo exato. O argumento matemático pode estar auditado enquanto a certificação Lean continua pendente. Este novo domínio requer formalização manual. Os demais mantêm a autorização central de final e os fluxos antigos exigem --legacy.

## Por que a arquitetura mudou

- O HERMES 2.0 tinha uma fronteira conjuntiva. O grafo opcional admite várias condições suficientes e ramos compartilhados. O modo direto continua disponível. O pacote mantém o envelope anterior para leitura de projetos existentes. Remetente e receptor precisam da versão 3 para processar os novos eventos.
- KAIROS usa a triagem do HEURESIS e a evidência do EPISTEME. A seleção é solicitada explicitamente. Um alvo escolhido pelo usuário permanece fixo. A busca autônoma preserva o alvo produtivo e permite substituir o caso em revisão por outro com evidências. Arquive o pacote anterior e conserve o orçamento global ao trocar de caso.
- POLEMOS reúne a construção regressiva do THEORIA, a análise de representações, a invenção do GENESIS e a crítica do ELEGCHOS. O torneio compara ataques preliminares já realizados. Uma prova direta dispensa comparação. O novo algoritmo exato alterna teste de extremos, sinais, quadrado completo e subdivisão conforme a estrutura. Outros domínios dependem de derivações do modelo ou de ferramentas anteriores.
- APORIA compara o trabalho residual antes e depois. AION recupera o foco crítico e encaminha para síntese, revisão ou nova estratégia. A assessoria em linguagem natural fica nas 15 referências já existentes. Evitou-se criar agentes separados para seleção, torneio, progresso e convergência.

## Grafo, provas e memória

Use `arithmos3 accept pacote.json --events eventos.json` com deltas ligados ao hash do pai, ou hermes.advance em Python. O [contrato portátil](skills/arithmos-discovery/references/hermes.md) define campos e estados. [Testes executáveis](tests/integration/test_v3.py) mostram construção, mudança de rota, retração e recuperação. Cada rota exige piloto, ganho, risco, custo e implicação de retorno. Os filhos de uma rota são conjuntivos. Outra rota para o mesmo objetivo é alternativa. Um nó pode ter prova própria ou depender de uma rota indicada por via. Revogar uma premissa reabre transitivamente as provas dependentes. Um argumento independente completo pode contornar todo o grafo exploratório.

O planejador compara recursivamente o peso pendente, o custo dos pilotos e o número de nós. Conta uma dependência compartilhada uma vez. É uma escolha local com memoização, sem garantia de ótimo global quando há compartilhamento entre subgrafos. O risco declarado orienta revisão qualitativa. A maior obrigação pronta recebe prioridade. Uma regressão ou fronteira sem ganho recorrente exige revisar o método. Excluir uma rota não exclui automaticamente seus fatos.

O status informa a fração inteira inferior de 100 vezes o peso demonstrado dividido pelo peso total da rota. Pesos relativos exigem justificativa explícita, incluindo o trabalho de síntese do alvo. Sem rota definida ou com obrigações antigas abertas, a estimativa é indeterminada. Os pesos são avaliações humanas ou do modelo. A cobertura pode cair e não estima prazo ou probabilidade. O estado experimental, condicional ou externo isolado não recebe crédito. Demonstrações em prosa dependem de revisão real. O software detecta ciclos, duplicatas normalizadas, hipóteses declaradas divergentes e incompatibilidades explícitas. Não decide equivalência semântica nem valida toda implicação em linguagem natural.

Use context para recuperar a fronteira e localizadores. O pacote mantém os argumentos integrais. Um contexto muito pequeno para dados obrigatórios exige ampliar o limite. O grafo aceita até 192 nós e o envelope HERMES até 256 KiB. Em casos grandes, arquive material externo com identificadores verificáveis antes de expandir. O checkpoint AION é atômico e pressupõe um escritor. Para histórico incremental passe `journal=diretorio_privado` a cada chamada de aion.run. Guarde o pacote inicial confiável e o valor de data.journal. `aion.replay(inicial, original, diretorio_privado, head)` reproduz os eventos matemáticos. O arquivo AION preserva os controles de execução e gastos. Não reautorize recursos ao reconstituir a prova. Os hashes detectam alterações em relação à referência confiável, sem autenticar autoria.

## Bibliografia e seleção

Use `arithmos3 rank lote.json` para comparar e `arithmos3 select lote.json` para selecionar. Para reavaliar, forneça o pacote atual em --original ao comando select. Cada item inclui original, paper e evidence conforme [HEURESIS](skills/arithmos-discovery/references/heuresis.md). O piloto pode usar recurrence ou task. A triagem verifica as categorias bibliográficas fornecidas e prioriza soluções candidatas, reduções e reaproveitamento familiar. Não presume que uma referência fornecida esteja correta. Preserve a distinção entre estado aberto relatado, incerteza e resultado externo conhecido.

Use `arithmos3 consult inicio.json --events consulta.json --archive pasta_existente --output fontes.json` com por exemplo `{"stage":"initial","query":"termos específicos"}`. O comando usa rede. O modo research exige reason com trigger obstacle, dependency ou solution e detail justificando a consulta. Final exige auditoria ou revisão assistida. O estado registra as pesquisas e permite reutilizá-las sem polling. --archive preserva resultados completos pelo hash. Uma verificação bibliográfica final continua exigindo leitura das fontes e comparação de versões. Nenhuma busca automática atribui originalidade.

## Evidência e limites

No teste sintético de todos os 3.125 vetores de cinco coeficientes em {-2,-1,0,1,2}, com profundidade 3, houve 243 provas por sinais, 917 por Bernstein, 1.964 testemunhas negativas e um caso inconclusivo. Cada saída conclusiva passou por positivity.check. A base aceita coeficientes inteiros em ordem crescente, até grau 24 e profundidade 9. A busca é incompleta, especialmente em zeros interiores não diádicos. Nenhuma amostragem autoriza prova. Nenhum desses resultados compara modelos ou demonstra descoberta inédita. A avaliação independente exige problemas reservados, orçamentos equivalentes e revisão externa conforme o [protocolo comparativo](benchmarks/protocols/discovery-2.md).
