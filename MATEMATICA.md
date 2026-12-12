# Cálculo exato e investigação com POLYMATH

## Pesquisas reproduzíveis

```sh
arithmos project create k4 --file examples/trees.json
arithmos research start k4
arithmos project inspect k4
arithmos export k4 --file k4.zip
```

O campo `discovery.answer` contém uma cadeia decimal inteira ou uma fração irredutível. Para K4 a resposta é 16. A auditoria recalcula por outro algoritmo. O estado `EXACT_RESULT` registra o cálculo sobre os dados tipados. A interpretação do enunciado continua sujeita a revisão humana. Esses resultados não têm certificado Lean.

Para outros projetos, substitua o objeto `task` de `examples/trees.json` e atualize o enunciado e a fonte. Todos os parâmetros numéricos são inteiros.

| Exemplo de tarefa | Cálculo | Auditoria |
|---|---|---|
| `{"kind":"quadratic_norm","a":1,"b":1,"d":3,"power":3}` | Norma com sinal de (a+b√d) elevado à potência indicada, por multiplicação em ℤ[√d] | Multiplicatividade da norma |
| `{"kind":"integral","coefficients":[0,0,1],"lower":1,"upper":0}` | Integral definida de um polinômio em potências crescentes, por primitiva racional | Expansão em torno do limite inferior |
| `{"kind":"set_partitions","n":6,"k":3}` | Partições de n elementos distintos em k blocos não vazios sem ordem, por recorrência de Stirling | Inclusão-exclusão sobre sobrejeções |
| `{"kind":"spanning_trees","n":3,"edges":[[0,1],[1,2],[0,2]]}` | Árvores geradoras pela matriz laplaciana e eliminação de Bareiss | Enumeração de subconjuntos acíclicos |

Na norma, d é livre de quadrados e diferente de 0 e 1. A potência vai de 1 a 64. Coeficientes, radicando e limites da integral têm módulo máximo 1000. O grau máximo da integral é 20. Para partições, n e k vão de 0 a 150. Grafos simples permitem 1 a 9 vértices e até 15 arestas distintas com 0 ≤ u < v < n. Ver `src/arithmos/exact.py`.

## Diálogo experimental

Instale o extra `models` e forneça dois arquivos GGUF confiáveis de arquiteturas distintas.

```sh
arithmos method discuss --file examples/dialogue.json --weights modelo1.gguf modelo2.gguf --output debate.json
```

Cada modelo gera até três expressões intermediárias. A segunda proposta vê a primeira para explorar outra abordagem. Cada agente critica a proposta do colega e o autor pode revisá-la uma vez. São seis chamadas locais de até 128 tokens de saída. A crítica é texto sem autoridade matemática. O verificador aceita apenas expressões polinomiais restritas nas variáveis x,y,z,w de grau até seis. A igualdade em uma grade completa de interpolação verifica cada elo. Um contraexemplo a um elo pode invalidar somente o caminho. O objetivo original é verificado separadamente.

As propostas e revisões ficam em `routes`. As reescritas algébricas automáticas ficam em `symbolic_routes`. No exemplo do quadrado da soma, SmolLM2 360M e Qwen2.5 0.5B produziram zero cadeias válidas em quatro tentativas. A expansão de potências e a reassociação deram quatro cadeias verificadas separadamente. Esse teste mostra que o filtro rejeita sugestões ruins. A qualidade de pesquisa dos modelos permanece em aberto.

## Avaliação reservada

Instale o extra `symbolic` ou indique um Python com SymPy 1.13.3 em `--sympy-python`. A CLI Codex precisa de sessão válida. O comando com `--model` envia os enunciados gerados e, na condição assistida, a resposta calculada ao serviço. Pode consumir até 40 chamadas para o lote reservado.

```sh
arithmos holdout run --file benchmarks/protocols/reserved.json --model gpt-5.4 --output comparacao.json
```

O lote tem cinco instâncias por família e foi gerado depois de fixar os algoritmos. O manifesto identifica os arquivos de cálculo e avaliação, a semente e os hashes das entradas. Os hashes permitem detectar mudanças acidentais. A semente é pública, portanto as instâncias podem ser reconstruídas. Para uma avaliação externa, o avaliador deve gerar e manter em sigilo seu próprio lote após congelar a versão.

```sh
arithmos holdout seal --limit 5 --output lote.json
arithmos holdout run --file lote.json --model gpt-5.4 --output resultados.json
```

Cada bloco contém quatro tarefas. Sem modelo, somente SymPy é executado. Reserve um lote separado para cada piloto. A novidade é das instâncias geradas, sem garantia sobre os dados de treinamento dos modelos. As famílias já são conhecidas pelos solucionadores.

Cada condição recebe uma tentativa de até 45 segundos por instância, incluindo inicialização e cálculo assistido. Os dois modos Codex usam o mesmo modelo, esforço baixo e ordem alternada. O avaliador rejeita eventos de ferramentas e desclassifica respostas acima de 16.384 tokens de entrada e saída combinados, medidos após a chamada. Isso não limita a cobrança. SymPy executa em processo separado. O limite comum é tempo de parede. Não há equivalência garantida de hardware ou custo financeiro.

O gabarito vem dos algoritmos de auditoria. A comparação exige a representação canônica exata. Exceder tempo ou tokens conta como falha. Bloqueios de infraestrutura e omissões excluem a instância do conjunto pareado. Verifique sempre `paired_cases` e as linhas individuais. O teste mede resposta final com e sem acesso ao cálculo especializado. Não mede originalidade, demonstração de conjecturas abertas ou generalização para famílias inéditas.

No piloto separado de 12 casos, SymPy e o cálculo direto do ARITHMOS concordaram com o gabarito em todos. Os 20 casos reservados não participaram desse piloto. A sessão da CLI Codex falhou ao renovar a autenticação antes do ensaio. Nenhuma vantagem entre os modos Codex foi medida.
