# ARITHMOS 3.0.2 no ChatGPT

## Instalação recomendada

1. Guarde o último checkpoint AION, o enunciado original e o diário se existir. Desative o antigo plugin arithmos-discovery e cópias independentes da mesma Skill para evitar uma seleção ambígua.
2. Baixe o [plugin completo](dist/arithmos-3.0-plugin.zip) usando o botão de download do GitHub. Se a conta permitir importação de plugins, instale como **arithmos-research**. A Skill continua sendo **arithmos-discovery**. O novo registro é separado do antigo. Atualizar o GitHub não altera o registro do ChatGPT.
3. Em uma conversa nova, selecione o novo plugin com @. Envie apenas `ARITHMOS CHECK`. Não inclua os marcadores esperados. O teste não deve iniciar pesquisa nem agendamentos.
4. Compare com a tabela abaixo e confira chamadas e resultados das ferramentas quando visíveis. Um marcador escrito pelo modelo sem evidência de leitura não certifica execução.

| Evidência | Significado |
|---|---|
| Versão 3.0.2 e LIME-8K4 | Leitura da entrada principal |
| STRATEGOS-302-7Q | Leitura independente da referência STRATEGOS |
| health.py com 21 arquivos verificados e quatro testes | Execução Python local ao ambiente que produziu o registro |
| Sem execução Python | Modo instrucional, persistência automática não confirmada |
| Registro no catálogo com erro de leitura | Inicialização falhou, não atribuir uma pesquisa ao plugin |

## Se a entrada ainda falhar

- Se houver importação de Skills, desative o plugin e tente a [Skill independente](dist/arithmos-3.0-skill.zip). Ela tem os mesmos recursos sem o manifesto do plugin.
- Para trabalhar sem esse carregador, baixe [ARITHMOS-ChatGPT.md](dist/ARITHMOS-ChatGPT.md) e anexe o arquivo diretamente em uma conversa nova. Envie “Use o arquivo anexado como instruções de pesquisa. Execute apenas ARITHMOS CHECK e identifique a modalidade”. A resposta deve indicar MANUAL e PAPER-4X2. É uma edição conversacional gerada das 15 referências. Não inclui scripts, metas ou armazenamento automático. Para retomar um caso, forneça o enunciado e o último checkpoint confiável e confirme a fronteira antes de avançar.
- Para isolar a falha, use [entry-only.zip](dist/diagnostics/entry-only.zip) apenas em instalação separada e limpa, se disponível. Tem o mesmo nome, versão, manifesto e caminho do plugin completo. Contém somente o manifesto e uma entrada mínima em ASCII. Não instale sobre uma cópia em uso. O marcador do teste é CEDAR-6P9. Não use essa edição para matemática.

Se o mínimo carregar e o completo falhar, investigue diferenças no conteúdo da entrada e nos arquivos auxiliares. Se ambos falharem e a Skill avulsa carregar, investigue a instalação ou a rota de leitura dos plugins personalizados. Uma falha de todos os pacotes não identifica uma causa única. Em caso de erro interno, encaminhe ao suporte da OpenAI a versão e cliente, data e fuso, URI devolvida pelo catálogo, identificação da conversa e quais variantes falharam. Evite anexar pesquisa privada, credenciais ou registros não sanitizados.

## Evidências e limites

O controle plugin-management/plugin-management carregou com nomes iguais. Isso enfraquece a hipótese de uma proibição geral. A URI de catálogo original do ARITHMOS falhou sem sufixo no ChatGPT. O catálogo desta sessão utilizou outra interface e permitiu ler a 3.0.1. Nenhuma dessas observações revela a causa interna.

A 3.0.2 separa identidades, simplifica o texto de entrada, identifica dois estágios da leitura e mantém a matemática em arquivos seletivos. A comparação entre versões não isola causalmente uma mudança única. O arquivo manual permite contornar a dependência do carregador sem representar a execução do plugin.

O catálogo Codex foi testado com perfis isolados por variante. Para instalar, extraia [o catálogo](dist/arithmos-3.0-marketplace.zip), use `codex plugin marketplace add /caminho/extraido` e `codex plugin add arithmos-research@arithmos-local`. Para reconstruir todas as distribuições em uma pasta nova, use `python -I -S scripts/package_v2.py saida`. Para o diagnóstico de Python, rode `python -I -S scripts/health.py` na pasta da Skill extraída do pacote completo. Consulte [AION](PLUGIN-3.0.1.md#aion) para os controles e limites de checkpoints.
