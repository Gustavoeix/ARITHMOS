# ARITHMOS 1.1 • Laboratório de pesquisa

## Resultado reproduzível

O laboratório partiu de transformações afins de duas variáveis. Para cada uma, procurou uma expressão polinomial P que preservasse o valor ou invertesse o sinal. Para isso montou um sistema de equações nos coeficientes de P e o resolveu com frações exatas. Em seguida, conferiu a diferença por avaliação em uma grade de tamanho determinado pelo grau. Esse segundo teste é suficiente porque um polinômio de grau no máximo d em cada variável, nulo em um produto de d+1 valores distintos por eixo, é identicamente nulo. O Lean checou a identidade gerada de forma independente da rotina de eliminação.

Em oito casos iniciais o programa extraiu os termos quadráticos, normalizou o coeficiente de x² e ajustou os demais em função de um parâmetro z. Reservou o último exemplo de cada grupo para testar o ajuste. Depois criou dois novos projetos com z livre e enviou os resultados ao Lean.

Para s igual a 1 ou −1, defina

    Q(x,y) = x² − zxy + sy²
    F(x,y) = (zx − sy, x)

As duas provas estabelecem Q(F(x,y)) = s Q(x,y) para todos os inteiros x,y,z. Assim, quando s = 1, Q se conserva. Quando s = −1, o sinal alterna e o valor absoluto se conserva. A afirmação segue também por expansão direta. Esses resultados correspondem a formas quadráticas clássicas. A prioridade científica permanece sem avaliação conclusiva.

O sistema também encontrou P(x,y) = x³ − y para a transformação (x+1, y+3x²+3x+1). Em outro ensaio construiu P(x) = x²(x−1)² e verificou P(x+1)−P(x) = 4x³. O arquivo sum.lean demonstra por indução a fórmula da soma das quintas potências, com denominadores eliminados. Nenhum desses ensaios dependeu de um segundo modelo de linguagem.

## Como executar

Na máquina de desenvolvimento já configurada, abra o terminal no repositório e use

    cd /workspace/arithmos
    export PATH=/workspace/work/clean/bin:/workspace/work/lean-4.12.0-linux/bin:$PATH
    export ARITHMOS_LEAN24=/workspace/work/lean-4.24.0-linux/bin/lean
    export ARITHMOS_DB=estudo.sqlite
    arithmos doctor
    arithmos lab create estudo --generate 8 --generalize --profile HIGH --budget 500
    arithmos lab run estudo --limit 2 --duration 10m
    arithmos lab run estudo --duration 10m
    arithmos lab status estudo
    arithmos report estudo-law-plus
    arithmos publish prepare estudo-law-plus --file resultado.zip

Em outra máquina, instale o pacote conforme README.md e obtenha os binários oficiais do Lean 4.12.0 e 4.24.0 em https://github.com/leanprover/lean4/releases. O primeiro continua no PATH e o segundo é selecionado pela variável ARITHMOS_LEAN24. Não são necessários Mathlib nem serviços externos para os ensaios acima. O pacote não inclui os compiladores. Use um nome novo para cada banco e cada exportação. O aplicativo não substitui os arquivos existentes.

Pela Skill, peça **$arithmos Gere oito recorrências e tente generalizar seus invariantes. Use 500 casos, dez minutos e verificação formal.** O roteiro da Skill está em skills/arithmos/references/laboratory.md.

Para estudar outra transformação, adapte examples/pell.json, examples/shear.json ou examples/telescope.json. Para uma igualdade algébrica, use examples/identity.json. Cada monômio no mapa tem coeficiente inteiro c e expoentes x,y. Os componentes da transformação têm grau total até 3. A fonte R e a função auxiliar P têm grau até 4. A equação procurada é P(F) = sP + D R, com D inteiro positivo. A tarefa identity admite até quatro variáveis inteiras, grau até 6 e uma gramática aritmética restrita. Não recebe comandos de programação. Um resultado parcial não prova uma identidade. Um contraexemplo refuta a igualdade universal.

    arithmos project create produto --file examples/identity.json --budget 625 --profile HIGH
    arithmos lab create outra --members produto --budget 625
    arithmos lab run outra --duration 5m
    arithmos report produto

O laboratório usa o agendador persistente. O limite de tempo é conferido entre etapas. Os comandos lab pause, lab run e lab stop controlam a execução. Se o verificador estiver ausente, o laboratório mantém a evidência aritmética e registra o bloqueio. Corrija o ambiente e use lab retry seguido de lab run. O estado DONE de uma fila indica término do processamento. Confira o resultado de cada projeto. O gerador aceita até 40 casos iniciais por laboratório, com até duas generalizações e até 40 projetos fornecidos. A busca termina ao atingir a cota, o prazo ou a conclusão. A geração não cobre todos os ramos da matemática.

## Aperfeiçoamento estratégico

Execute arithmos evolution evaluate no banco do primeiro ensaio. O sistema exige entre 6 e 64 mapas afins distintos com recibos e os submete novamente ao Lean. A única escolha aprendida é qual sinal testar primeiro por classe de determinante. São comparados os resultados da política atual e da candidata, tanto no treinamento quanto em oito mapas separados. A política candidata precisa preservar os certificados, evitar regressões individuais e reduzir o total de tentativas em ambos os grupos. O hash da avaliação inclui os resultados e as versões de quatro arquivos do motor.

Use arithmos evolution status para examinar as versões. Após revisão, o comando arithmos evolution promote --version DIGEST repete a avaliação e só aceita o identificador correspondente. Use arithmos evolution rollback --version baseline-v1 para retornar à política inicial. Somente novos projetos recebem a preferência. Os trabalhos existentes conservam a política anterior. O sistema não reescreve código, axiomas, limites nem critérios de aceitação.

A pasta evidence/autonomy contém o banco do ensaio, as decisões, os recibos, as provas, o painel e sete pacotes independentes com PDFs. A avaliação foi feita antes da inclusão dos exemplos adicionais. Para reproduzir o identificador da proposta, use um banco novo com o conjunto original. No ensaio, 28 tentativas caíram para 24 nas oito transformações de treinamento, e ocorreu o mesmo na validação. O segundo laboratório repetiu os oito casos com 24 tentativas. Não houve medição de ganho geral de tempo ou de tokens.

## Limites

A verificação formal certifica os enunciados gerados. A tradução do texto livre, o mérito científico e a originalidade requerem revisão. O Lean 4.24 usa uma política explícita para propext, Classical.choice e Quot.sound. O Lean 4.12 mantém a política anterior. Cada recibo vem de duas execuções do mesmo kernel. A máquina de pesquisa não executa provas arbitrárias enviadas pelo usuário. Falhas de compilação ou esgotamento de recursos podem deixar um resultado sem certificado. Nunca houve publicação externa.
