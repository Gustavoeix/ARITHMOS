# Seleção de oportunidades e comparação reservada

## Leitura metodológica

A [vitrine LuminaBench](https://github.com/LuminaBench/solved-conjectures) reúne textos matemáticos, formalizações e conferências numéricas. É um conjunto selecionado de sucessos. Não oferece um denominador de tentativas fracassadas para estimar a probabilidade de resolver outro problema. As observações seguintes tratam da estrutura de trabalho e não atribuem resultados da coleção ao ARITHMOS.

- As entradas sobre coeficientes dos polinômios autônomos de Orozco López compartilham fonte e recorrências. Isso motiva agrupar questões do mesmo artigo, reutilizando notação e resultados somente após verificar a substituição.
- A correção de índice na terceira subdiagonal exige distinguir a formulação publicada da versão corrigida. Registre duas origens se necessário. Não aceite uma prova da segunda como solução da primeira.
- Exemplos sobre sequências complementares e grafos ilustram duas formas de refutação. A falha de uma afirmação eventual pode exigir uma família ilimitada. Uma afirmação universal sobre estruturas finitas pode admitir um testemunho único. A auditoria deve conferir os quantificadores antes de escolher o experimento.
- Separar argumento, teste numérico e prova formal possibilita localizar discrepâncias. Um cálculo corroborante não concede autoria nem substitui uma demonstração.

## HEURESIS e EPISTEME

O comando `arithmos2 scan fontes.json --output pistas.json` lê uma lista com até dez entradas. Aceita uma chave query para consulta explícita a arXiv, Crossref e OEIS, ou source e url para uma página HTTPS. As origens diretas são arxiv, crossref, oeis, jis e erdos. Somente hosts previstos são aceitos e redirecionamentos são bloqueados. O cache local heuresis.sqlite dura 24 horas, com intervalo mínimo de três segundos por fonte. Para Left to Solve, PDF ou outra publicação, forneça também excerpt com o trecho e identifique a versão na referência. Trechos locais não geram tráfego.

Exemplo sintético sem rede para fontes.json

```json
[{"source":"fixture","url":"https://example.org/test","excerpt":"Open problem 1. Synthetic placeholder for a parser test."}]
```

scan separa trechos de definições, conjecturas e afirmações vizinhas, com posições no texto normalizado e indicação de truncamento. Confirme manualmente fórmulas, limites e tabelas no documento original. `arithmos follow consulta.json` consulta arXiv e Crossref uma vez por fonte a partir de title e até dois aliases. Confira versões posteriores, campos de atualização, retratações e equivalências. Metadados não decidem se uma citação resolve o problema. A consulta externa é opcional e a classificação é local.

Exemplo sintético para `arithmos rank candidatos.json`

```json
[{"paper":"fixture","original":"For n >= 0, u(n+2) = (1)u(n+1) + (-2)u(n), u(0) = 1, u(1) = 2. For every n >= 0, u(n) != 18.","recurrence":{"a":1,"b":-2,"first":1,"second":2,"avoid":18},"evidence":[]}]
```

O enunciado deve coincidir com recurrence_text. O teste verifica os primeiros termos e condições de crescimento que excluem o alvo. Depois detecta ciclos do par de estados nos módulos 2, 3, 5, 7 e 11, trata todo o pré-período e intersecta as classes sobreviventes até período conjunto 4096. Testa valores exatos nos índices sobreviventes de baixo custo. A restrição aos índices restantes é uma redução necessária com condição suficiente explícita para fechar a prova. Reaproveita os ciclos para diferentes alvos da mesma recorrência. A razão de classes restantes mede cobertura e não probabilidade de êxito.

Alternativas de entrada

- samples contém de 8 a 80 termos. O ajuste racional de ordem dois reserva os três últimos para tentativa de refutação. Um ajuste empírico só pode ir para explore.
- task com identidade ou órbita no pacote Python permite procurar uma violação ou lei de preservação direta. No script portátil, use os testes de recorrência ou uma análise convencional.
- argument com reduction, lifting, attack e remaining contém trabalho do modelo para escrutínio em audit. Um plano ou uma lista de palavras-chave não gera recomendação.

Cada item de evidence exige kind, url, finding, date em AAAA-MM-DD e verdict. Exige-se primary com open e solutions, equivalence, corrections, related com clear, até 90 dias e pelo menos dois hosts distintos. Use unknown para dúvida e conflict ou solved para exclusão. Hosts diferentes não garantem fontes independentes. O avaliador deve conferir os documentos. REPORTED_OPEN descreve os pareceres recebidos em determinada data e não uma prova de ineditismo.

O orçamento padrão é de até nove pilotos e três itens por fila. verify exige reconhecimento documental adicional. deepen recebe somente reduções exatas com REPORTED_OPEN e inclui um objeto problem utilizável por HERMES. Respostas candidatas completas vão para audit. Identificadores repetidos ou conflitantes exigem reconciliação. O modelo deve avaliar se a redução realmente facilita a parte restante antes de aprofundar.

## Protocolo reservado sem chamadas automáticas

Congele a versão 1.1 em 4e0c161 e registre o commit 2.0, o modelo, ferramentas, esforço, limite de tempo e tokens antes de abrir os enunciados. Um curador independente deve manter os problemas inéditos em arquivos privados .txt e os gabaritos em separado. Não reutilize os exemplos, a coleção LuminaBench ou problemas já investigados. Agrupe famílias relacionadas ao separar desenvolvimento e teste. Inclua afirmações falsas e verdadeiras com obrigações predeterminadas.

```sh
python benchmarks/runners/v2.py register /caminho/privado --model MODELO --seconds 300 --tokens 16000 > registro.json
python benchmarks/runners/v2.py score registro.json --records julgamentos.json
```

O primeiro comando registra hashes dos enunciados e alterna as seis ordens possíveis. Não lê gabaritos. O segundo recebe avaliações externas, sem executar modelos. Uma única tentativa por condição, em sessão nova, com o mesmo enunciado, modelo, tempo total e ferramentas comuns. Cada versão pode usar seus próprios protocolos dentro do orçamento, incluindo preparação, buscas e auditoria. Proíba compartilhamento entre condições. Guarde os resultados anonimizados antes da correção e os registros de recursos. Não iniciar chamadas sem autorização separada.

Cada linha da lista julgamentos.json contém case (hash), arm (model, arithmos-1.1 ou arithmos-2.0), position começando em zero, model, budget_seconds, budget_tokens, elapsed em segundos, tokens medidos ou null, claimed booleano, review textual, verdict (valid, invalid, partial ou none), rigor, discharged e obligations. Um revisor cego contabiliza somente obrigações suficientes previamente definidas e justificadas. Use rigor 0 para ausência de argumento, 1 para indício, 2 para avanço justificado com lacuna e 3 para solução integral. Uma solução válida exige todas as obrigações e rigor 3.

O avaliador rejeita trios incompletos, repetidos ou com orçamentos e denominadores divergentes. Excesso de tempo ou tokens observados zera o avanço pontuado. Relata soluções, cobertura média, rigor médio, alegações inválidas e soluções por mil tokens medidos. Consumo desconhecido inviabiliza a comparação de eficiência. O programa não controla a plataforma, não confirma a qualidade dos julgamentos e não substitui revisão independente. Nenhum resultado comparativo foi produzido nesta entrega.
