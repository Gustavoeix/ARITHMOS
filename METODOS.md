# Composição de métodos e provas verificáveis

## Verificar um termo

Aponte ARITHMOS_LEAN24 para o executável do Lean 4.24.0. No ambiente local desta sessão, use

    export ARITHMOS_LEAN24=/workspace/work/lean-4.24.0-linux/bin/lean
    /workspace/work/localai/bin/arithmos kernel verify --file examples/kernel.json
    /workspace/work/localai/bin/arithmos kernel replay --file evidence/composition/kernel.json

O arquivo contém um enunciado goal e um termo proof. O exemplo prova ∀ n : Nat, n + 0 = n por igualdade definicional. A interface aceita expressões do núcleo, sem exigir que o enunciado pertença a um dos domínios da pesquisa.

| Forma JSON | Interpretação |
|---|---|
| `["sort",0]` | Prop |
| `["sort",1]` | Type |
| `["const","Eq",1]` | Igualdade com universo explícito |
| `["nat",7]` | Literal natural |
| `["var","n"]` | Variável já ligada |
| `["app",f,x,y]` | Aplicação, inclusive argumentos implícitos |
| `["pi","n",A,B]` | Produto dependente |
| `["lam","n",A,b]` | Abstração |

O programa transforma esses dados em expressões Lean, exige uma proposição e registra uma declaração de teorema para o núcleo conferir. Repete a compilação em dois diretórios temporários. Verifica os axiomas transitivos e permite apenas propext, Classical.choice e Quot.sound. O recibo informa as dependências observadas. O comando kernel source imprime a fonte gerada.

O ambiente formal é o de import Lean. Identificadores simples ASCII, níveis concretos de 0 a 8, profundidade de 64 e até 32 mil caracteres por documento limitam o que pode ser representado. O verificador não interpreta texto informal, táticas fornecidas pelo usuário ou módulos arbitrários. As duas execuções usam o mesmo núcleo. Um recibo descreve uma execução e não tem assinatura digital.

## Sintetizar uma composição

    arithmos method synthesize --file examples/composition.json --output pesquisa.json
    arithmos method replay --file pesquisa.json
    arithmos method synthesize --file examples/bounds.json

Um átomo é um nome. O par [A,B] representa A → B. O campo givens associa nomes a tipos de componentes e target declara a meta. A busca introduz hipóteses locais e tenta aplicar funções, com retrocesso e detecção de ciclos. Pode construir programas de ordem superior. Cada entrada pode apresentar regras novas. O limite de passos vai de 1 a 10.000, com profundidade de busca inferior a 24. UNRESOLVED deixa o problema em aberto.

Sem especialização, o teorema é condicional às premissas. O objeto specialization fornece parâmetros, proposições concretas, implementações de todas as premissas e a conclusão desejada. O núcleo verifica a aplicação da composição a esses termos. Em examples/bounds.json, a conclusão é ∀ n m : Nat, n ≤ m → n ≤ m + 3. Os métodos somam um e depois dois, ou dois e depois um. Esses exemplos demonstram síntese em uma linguagem delimitada. Eles não demonstram prioridade científica.

## Dois modelos locais

No ambiente desta sessão, os modelos e o ambiente Python opcional estão fora do repositório. Com o diretório atual na raiz do projeto, execute

    /workspace/work/localai/bin/arithmos method cooperate --file examples/bounds.json \
      --weights /workspace/work/models/qwen2.5-0.5b-instruct-q4_k_m.gguf \
      /workspace/work/models/SmolLM2-360M-Instruct-Q4_K_M.gguf
    arithmos method replay --file evidence/composition/bounds.json

Em outra máquina use Python 3.12, instale o pacote com a opção models e forneça dois arquivos GGUF confiáveis. A execução local foi testada em Linux com llama-cpp-python 0.3.7 compilado com GCC. Use dois arquivos de arquiteturas diferentes. O programa não baixa pesos ao executar.

| Pesos usados | SHA-256 conferido |
|---|---|
| [Qwen2.5 0.5B Instruct](https://huggingface.co/Qwen/Qwen2.5-0.5B-Instruct-GGUF/tree/9217f5db79a29953eb74d5343926648285ec7e67) | 74a4da8c9fdbcd15bd1f6d01d621410d31c6fc00986f5eb687824e7b93d7a9db |
| [SmolLM2 360M Instruct](https://huggingface.co/bartowski/SmolLM2-360M-Instruct-GGUF/tree/7be6f65f1db715fe5dc5a4634c0d459b4eed42ec) | 2fa3f013dcdd7b99f9b237717fa0b12d75bbb89984cc1274be1471a465bac9c2 |

Os dois processos iniciais recebem o mesmo problema separadamente. Um modelo escolhe passos adiante em uma cadeia de funções e o outro prioriza regras de trás para frente. As respostas são letras restritas às opções. A busca simbólica constrói os termos e pode retroceder. Se os programas coincidirem e houver outra rota, uma nova chamada solicita uma alternativa. Cada candidato aceito passa pelo Lean. A revisão dos modelos é consultiva. A seleção usa tamanho e passos entre provas válidas.

Os registros em evidence/composition incluem as escolhas, contagens de tokens, versões, hashes e termos. O replay verifica as provas sem carregar os pesos. Não autentica os metadados dos modelos. As execuções não medem capacidade matemática geral, originalidade ou vantagem sobre um modelo isolado.
