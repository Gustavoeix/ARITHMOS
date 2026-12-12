# ARITHMOS · Expedição de Erdős–Straus

A conjectura pergunta se, para todo inteiro n ≥ 2, existem inteiros positivos x, y e z tais que

    4/n = 1/x + 1/y + 1/z.

O experimento local verificou todos os inteiros de 2 até 1.000.000 e produziu fórmulas para famílias infinitas. **A conjectura geral continua em aberto.** Não reivindicamos prioridade científica nem um novo recorde de cálculo.

## Como reproduzir

Depois da instalação do pacote, use um banco local novo e nomes de saída livres. Defina ARITHMOS_LEAN24 com o caminho absoluto do executável Lean 4.24.0. No diretório do projeto, execute

    export ARITHMOS_DB=research/projects/egyptian.sqlite
    arithmos expedition create estudo
    arithmos expedition run estudo --limit 28
    arithmos expedition status estudo
    arithmos expedition run estudo
    arithmos expedition audit estudo
    arithmos expedition verify estudo
    arithmos expedition formalize estudo --file research/artifacts/Cover.lean
    arithmos expedition export estudo --file research/exports/study.json

A busca grava uma revisão por classe no SQLite. Repita run para continuar após uma interrupção. O limite conta classes processadas nessa chamada. DONE indica o término do plano finito. O estado da conjectura permanece separado. A opção inspect mostra a fila, as decisões, os hashes das propostas e os certificados. A opção audit reproduz a busca. A verificação Lean é uma etapa explícita.

    arithmos expedition survey estudo --limit 100000 --file research/exports/survey.json
    arithmos expedition frontier estudo --limit 1000000 --file research/exports/prime.json
    arithmos expedition certify estudo --file research/exports/prime.json
    arithmos expedition witness estudo --index 564001 --file research/exports/prime.json
    arithmos expedition lift estudo --index 94441 --file research/artifacts/Lift.lean

Survey e frontier são operações em primeiro plano. Cada chamada aceita um limite de 2 a 1.000.000. O primeiro modo amplia as classes diretamente. O segundo prioriza primos e usa o fechamento por multiplicação. Para limitar o custo, certify aceita até 256 famílias adicionais e refaz as provas em lotes de até oito. O limite de tempo de cada invocação do compilador é 20 segundos. A repetição exige a mesma versão de ferramenta registrada para comparar recibos. Nenhuma dessas ações inicia um serviço ou chama um modelo externo.

## Métodos e cooperação

POLYMATH distribui cada classe n = m k + r, k natural, entre dois algoritmos locais sequenciais. Ambos escolhem x = (n+d)/4 e escrevem N = n x. A fração restante é d/N.

* A primeira busca divide d/N segundo uma razão entre dois inteiros de 1 a 8.
* A segunda explora (d y − N)(d z − N) = N² e procura fatores pequenos ou múltiplos de n e de x.
* A revisão compara os coeficientes da identidade e usa aritmética racional separada. Entre as propostas aceitas, a coordenação prefere menos coeficientes e depois menor soma dos coeficientes.
* Quando ambas falham, a busca subdivide somente as classes pendentes pelos módulos 4, 12, 24, 120, 840 e 9.240. Esses módulos foram escolhidos no desenvolvimento. Os agentes são rotinas determinísticas e compartilham a representação do problema. Não houve sessões independentes de modelos.

Após 94 decisões, 16 fórmulas vieram da primeira busca e 31 da segunda. Houve 11 subdivisões e 36 classes sem solução geral nessa etapa. As 47 fórmulas cobrem 9.204 classes de resíduos módulo 9.240. Em 16 decisões as duas rotas deram propostas válidas. A concordância entre elas não é usada como prova.

Para converter exemplos em fórmulas, lift procura e com y = (N+e)/d e z = N y/e. Testa um fator constante ou um quociente de x ou n. Ao substituir uma progressão que preserva as divisibilidades, o programa testa os polinômios resultantes. Para n = 94.441 encontrou a progressão 1.188k + 589. Veja [a prova](evidence/egyptian/Lift.lean). O método tem limites de busca e não garante encontrar todas as decomposições.

## O que foi verificado

| Experimento | Famílias adicionais | Resultado |
|---|---:|---|
| [Base](evidence/egyptian/study.json) | 0 | 47 famílias e 36 resíduos pendentes |
| [Busca direta](evidence/egyptian/survey.json) | 179 | 99.999 inteiros entre 2 e 100.000 |
| [Redução aos primos](evidence/egyptian/prime.json) | 184 | 999.999 inteiros entre 2 e 1.000.000 |

As duas extensões são alternativas e podem se sobrepor. Na segunda, 1.396 primos ficaram fora das fórmulas iniciais. O programa escolheu, para cada menor primo pendente, uma progressão que cobre o maior número de primos restantes entre as candidatas geradas. Para n = 564.001 = 751², multiplicar uma solução de 751 por 751 produz os denominadores 141.188, 212.064.376 e 212.064.376.

O [teorema de cobertura](evidence/egyptian/Cover.lean) prova a identidade com denominadores positivos ou a pertinência a uma lista explícita de exceções. O Lean 4.24.0 verificou também cada lote de fórmulas adicionais. Os [recibos da busca direta](evidence/egyptian/certification.json) e [dos primos](evidence/egyptian/prime-certification.json) registram hashes, versão e axiomas. As duas compilações usam o mesmo núcleo. O [lema de redução](lean/Arithmos/UnitFractions.lean) usa Lean 4.12.0 e é compilado com lake build em lean. Ele prova que a decomposição se preserva por multiplicação e que basta resolver o caso primo.

A contagem dos inteiros cobertos é computacional. O verificador Python isolado usa a positividade dos coeficientes e dez avaliações exatas. O polinômio residual tem grau no máximo sete, portanto oito raízes distintas bastam. O programa externo com SymPy cancela as frações simbolicamente e percorre o intervalo, usando fatoração para os 490 valores que exigiram multiplicação. Não houve revisão humana externa nem comparação de desempenho entre modelos.

    arithmos expedition replay evidence/egyptian/study.json
    python -I src/arithmos/modules/polymath/checker.py evidence/egyptian/study.json evidence/egyptian/prime.json
    python -I benchmarks/runners/egyptian_independent.py
    python -I benchmarks/runners/egyptian_independent.py --prime

Os dois últimos comandos precisam de um interpretador com SymPy. Os relatórios foram gerados com a versão 1.13.3 e estão em [sympy.json](evidence/egyptian/sympy.json) e [sympy-prime.json](evidence/egyptian/sympy-prime.json). As rotinas de busca e a verificação pelo Lean não dependem do SymPy.
