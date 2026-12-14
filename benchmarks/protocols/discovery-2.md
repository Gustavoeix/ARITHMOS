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

A extração por termos-chave produz pistas incertas. Retorne ao documento primário, verifique a formulação e registre a justificativa de tratabilidade. A CLI não decide autonomamente se um resultado da literatura resolve outro. O modelo ativo ou um avaliador prepara o lote de candidatos. O comando `arithmos2 rank candidatos.json` não usa rede.

```json
[{
  "paper":"synthetic-source-v1",
  "original":"Synthetic example for checking the ranking interface.",
  "signals":["recurrence","universal"],
  "plan":{"method":"compare first differences","obstacle":"boundary terms","test":"derive a lifting identity"},
  "evidence":[]
}]
```

Cada registro em evidence inclui kind, url, finding, date em AAAA-MM-DD e verdict. As cinco categorias são primary, solutions, equivalence, corrections e related. Para REPORTED_OPEN exige-se fonte primária com veredito open, demais categorias com clear, pelo menos dois URLs distintos e registros recentes em até 90 dias. O avaliador deve confirmar independência real das fontes. Use unknown para lacunas e solved ou conflict para exclusão. Um problema não verificado vai para verify. Somente problemas com plano e cobertura documental podem aparecer em deepen. Isso documenta a situação relatada pelas fontes até uma data. Não estabelece ausência de solução em toda a literatura.

O ranking usa até quatro pontos de sinais estruturais, quatro pela presença de método, obstáculo e teste, e até dois por irmãos no mesmo artigo. Esses pesos são escolhas de engenharia sem calibração probabilística. A relevância e a substância do plano requerem leitura crítica. A triagem examina por padrão os três melhores planos elegíveis. Os sinais suportados são recurrence, identity, universal, finite, parametric, theorem e sparse-literature.

## Protocolo reservado sem chamadas automáticas

Congele a versão 1.1 em 4e0c161 e registre o commit 2.0, o modelo, ferramentas, esforço, limite de tempo e tokens antes de abrir os enunciados. Um curador independente deve manter os problemas inéditos em arquivos privados .txt e os gabaritos em separado. Não reutilize os exemplos, a coleção LuminaBench ou problemas já investigados. Agrupe famílias relacionadas ao separar desenvolvimento e teste. Inclua afirmações falsas e verdadeiras com obrigações predeterminadas.

```sh
python benchmarks/runners/v2.py register /caminho/privado --model MODELO --seconds 300 --tokens 16000 > registro.json
python benchmarks/runners/v2.py score registro.json --records julgamentos.json
```

O primeiro comando registra hashes dos enunciados e alterna as seis ordens possíveis. Não lê gabaritos. O segundo recebe avaliações externas, sem executar modelos. Uma única tentativa por condição, em sessão nova, com o mesmo enunciado, modelo, tempo total e ferramentas comuns. Cada versão pode usar seus próprios protocolos dentro do orçamento, incluindo preparação, buscas e auditoria. Proíba compartilhamento entre condições. Guarde os resultados anonimizados antes da correção e os registros de recursos. Não iniciar chamadas sem autorização separada.

Cada linha da lista julgamentos.json contém case (hash), arm (model, arithmos-1.1 ou arithmos-2.0), position começando em zero, model, budget_seconds, budget_tokens, elapsed em segundos, tokens medidos ou null, claimed booleano, review textual, verdict (valid, invalid, partial ou none), rigor, discharged e obligations. Um revisor cego contabiliza somente obrigações suficientes previamente definidas e justificadas. Use rigor 0 para ausência de argumento, 1 para indício, 2 para avanço justificado com lacuna e 3 para solução integral. Uma solução válida exige todas as obrigações e rigor 3.

O avaliador rejeita trios incompletos, repetidos ou com orçamentos e denominadores divergentes. Excesso de tempo ou tokens observados zera o avanço pontuado. Relata soluções, cobertura média, rigor médio, alegações inválidas e soluções por mil tokens medidos. Consumo desconhecido inviabiliza a comparação de eficiência. O programa não controla a plataforma, não confirma a qualidade dos julgamentos e não substitui revisão independente. Nenhum resultado comparativo foi produzido nesta entrega.
