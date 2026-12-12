# Busca matemática em grafos de demonstração

## Da conjectura aos lemas

Considere a transformação F(x,y) = (y,1−x−y) nos inteiros, a partir de (0,0). Queremos demonstrar que x²=x em todos os instantes naturais. A igualdade isolada não basta como hipótese indutiva. Por exemplo, (0,2) satisfaz x²=x, mas sua imagem não satisfaz. Também não é um ponto da órbita. Essa distinção importa para evitar falsas refutações.

```sh
arithmos orbit search --file examples/triangle.json --output grafo.json
arithmos orbit replay --file grafo.json
arithmos orbit source --file grafo.json --output Triangulo.lean
arithmos orbit verify --file grafo.json --output recibo.json
```

O grafo parte de p₀ = x²−x. Ao substituir F, o sistema encontra p₁ = y²−y. A próxima substituição produz o termo que faltava, p₂ = 2xy. A busca termina com três identidades exatas.

- p₀ ∘ F = p₁
- p₁ ∘ F = p₀ + p₁ + p₂
- p₂ ∘ F = −2p₁ − p₂

Todos os polinômios se anulam em (0,0). Se os três se anulam no instante n, as identidades demonstram o mesmo para n+1. A indução simultânea explica por que podemos usar p₁ para provar p₀ no passo seguinte sem supor a própria conclusão.

O campo `nodes` registra os predicados, as construções, as estratégias, os teoremas e eventuais contraexemplos. Em cada nó, `requires` aponta para as justificativas. `origin` identifica a pergunta que motivou um lema. A ordem topológica está em `order`. Os predicados p0, p1, … enunciam igualdades. Somente os nós all0, all1, … as afirmam para todo n. Os nós step registram os multiplicadores e o escopo das hipóteses indutivas.

## Descoberta e crítica

**GENESIS** procura leis P ∘ F = ±P por álgebra linear racional. Quando o sinal é negativo, P² é uma construção auxiliar conservada. Uma segunda busca interpola relações que se anulam nos pontos observados. As observações apenas propõem relações. O algoritmo também gera lemas a partir dos restos da divisão polinomial de cada obrigação pelas relações disponíveis.

**THEORETICA** reconhece o teorema de preservação do conjunto de zeros pela identidade P ∘ F = C P. A função C pode variar. Para verificar cada passo, recalcula a igualdade em uma grade completa de tamanho determinado pelo grau do resíduo. Em cada variável, um polinômio de grau até d com d+1 raízes distintas é nulo. A aplicação sucessiva desse argumento valida a identidade nas duas variáveis.

**POLYMATH** testa a conjectura na órbita real e procura no conjunto de leis verificadas uma que resolva a obrigação atual. Se necessário, cria outra obrigação e repete a busca. A reexecução reconstrói o grafo a partir do problema tipado e compara inclusive a fonte Lean. Alterações de premissas, de certificados e de texto da prova invalidam o relatório. A colaboração neste fluxo é algorítmica e dispensa modelos externos.

## Exemplos para explorar

| Arquivo em examples/ | Investigação |
|---|---|
| triangle.json | Fechamento por três predicados |
| cassini.json | Para F(x,y)=(y,x+y), descobre que (y²−xy−x²)²=1 a partir de (0,1) |
| parabola.json | Para F(x,y)=(x²+1,(y+1)²), descobre que x²−y é multiplicado por x²+y+2. Usa o conjunto de zeros para provar x⁴=y² |
| cubes-orbit.json | Acumula 3x²+3x+1 ao avançar x de uma unidade e descobre y=x³ |
| cubic-curve.json | Avança y de duas unidades e usa a lei transportada x=y³ para provar x²=xy³ |

Para testar a transferência, execute os dois problemas na ordem abaixo.

```sh
arithmos orbit search --file examples/cubes-orbit.json --output soma.json
arithmos orbit search --file examples/cubic-curve.json --reuse soma.json --output curva.json
arithmos orbit verify --file curva.json
```

O sistema reexecuta a estratégia anterior, tenta permutações e trocas de sinal nas coordenadas e testa a lei na nova transformação. Veja `nodes.memory.substitution`. Se a lei falhar, a estratégia anterior ainda pode priorizar um grau e um sinal. Cada nova aplicação exige comprovação. O campo `area` serve apenas como metadado. O histórico aceita até oito transferências encadeadas.

## Formato e limites

- `transition` usa o tipo map do ARITHMOS, com primeiro e segundo polinômios inteiros de grau até três. Para uma soma, use a segunda coordenada como acumulador. Deixe `source` vazio.
- `initial` contém dois inteiros entre −1000 e 1000. O domínio é a órbita dessa condição inicial. O índice começa em zero.
- `goal` é uma lista de termos de um polinômio a igualar a zero. Cada termo tem coeficiente c e expoentes x e y. Exemplo para x²−x em JSON, `[{"c":1,"x":2},{"c":-1,"x":1}]`. Omita o objetivo para descobrir uma lei. Para testar uma refutação, substitua o objetivo de triangle.json por `[{"c":1,"x":1}]`. A primeira falha ocorre no índice 2.
- A busca de leis usa grau até quatro. A interpolação propõe até uma relação por grau. O teste de refutação examina até 13 estados. A decomposição usa no máximo dez predicados, restos de grau até oito e limites de tamanho nos inteiros. A divisão usa uma ordem fixa e pode perder demonstrações existentes.
- `REFUTED` fornece índice, ponto e resíduo. `UNRESOLVED` indica que a busca não fechou. `PROVED_BY_INDUCTION` registra a verificação algébrica. A certificação Lean exige executar verify. O recibo cobre o enunciado formal gerado. A correspondência com a intenção expressa em linguagem natural continua sob revisão humana.

## Lean e Mathlib

Defina `ARITHMOS_LEAN24` com o caminho do Lean 4.24.0. O modo padrão prova as igualdades algébricas com grind. Para usar ring1, em uma instalação confiável da Mathlib v4.24.0 compile `lake build Mathlib.Tactic.Ring.Basic` e defina `ARITHMOS_MATHLIB_PATH` com o valor de `lake env printenv LEAN_PATH` nessa instalação, usando caminhos absolutos.

```sh
arithmos orbit source --file grafo.json --mathlib --output TrianguloMathlib.lean
arithmos orbit verify --file grafo.json --mathlib --output recibo-mathlib.json
```

A verificação regenera a prova e a compila duas vezes em diretórios temporários. O recibo inclui o hash do código, a versão do Lean e os axiomas de result. Os dois modos usam o mesmo núcleo Lean. A busca de teoremas se limita às leis locais e transferidas. Não há busca semântica sobre toda a Mathlib nem detecção de hipóteses implícitas em texto livre.

## Conferência reproduzível

Execute `python benchmarks/runners/orbits.py` com o pacote instalado. A semente 7691 gera 400 recorrências afins. Em 200 casos o sistema procura uma lei sem objetivo informado. Nos outros 200 ele testa x²=y. A execução de referência encontrou 117 provas por indução algébrica, 200 refutações e 83 buscas inconclusivas. O programa reconstrói os grafos e confere diretamente até 100 estados por caso resolvido, interrompendo na primeira falha. Essa verificação finita ajuda a detectar erros. O argumento para todos os índices vem da indução. O lote não compara modelos e não usa os problemas reservados.
