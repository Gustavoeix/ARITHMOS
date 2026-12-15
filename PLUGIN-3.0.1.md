# ARITHMOS 3.0.1 • Instalação e diagnóstico

## Diagnóstico da falha

Comparei os commits 3e6728c (2.0) e c0e8e0a (3.0). Ambos usam plugin.json na raiz e skills/arithmos-discovery/SKILL.md. O namespace, a capitalização e a disposição são idênticos. A entrada cresceu de 3.560 para 4.063 bytes e entrou positivity.py. Não encontrei evidência de limite excedido. A correção 3.0.1 reduz a entrada para 3.207 bytes e mantém os 15 protocolos. Não há tags Git publicadas identificando outras versões de teste.

Nesta sessão, o catálogo em nuvem da 3.0.0 retornou um main_resource no formato `skill://Plugin_<id>/arithmos-discovery/SKILL.md`. A leitura dessa entrada e dos outros 19 arquivos da Skill coincidiu com o código local. A troca isolada para `skill.md` falhou. O endereço relatado usava outro esquema e namespace. Não há esse endereço codificado no pacote. A falha de resolução de caixa foi reproduzida neste leitor, mas não o erro interno da sessão ChatGPT de origem. A origem do endereço, a versão em cache e o tratamento de aliases pelo serviço remoto permanecem desconhecidos. Não crie cópias com capitalizações diferentes. Use a referência exata do catálogo.

## Atualizar e validar

1. Guarde o arquivo AION, o enunciado original confiável e, se usado, o diário de deltas. Não apague o histórico ao reinstalar. Desative cópias duplicadas da Skill para isolar a instalação testada.
2. Use o ZIP gerado em dist/arithmos-3.0-plugin.zip para uma interface com importação de plugins. O arquivo deve conter plugin.json na raiz. Atualize a versão na origem da instalação e reinstale se a interface continuar usando a cópia antiga. Um commit no Git não atualiza a instalação. Se a conta aceitar apenas Skills, use dist/arithmos-3.0-skill.zip e identifique explicitamente essa modalidade. A disponibilidade de importação e publicação depende da conta e da administração do espaço.
3. Para Codex, extraia dist/arithmos-3.0-marketplace.zip. Use `codex plugin marketplace add /caminho/extraido`, depois `codex plugin add arithmos-discovery@arithmos-local` num perfil limpo. Para Skill local, use `python scripts/install_skill.py --repo DIRETORIO`. A árvore de desenvolvimento não é o pacote final. O empacotador junta arquivos de skills/ e src/arithmos/.
4. Abra outra conversa, digite @, selecione o plugin e envie apenas **ARITHMOS CHECK**. Não inclua os valores esperados no pedido. Exija a leitura real do arquivo principal e de STRATEGOS. A versão esperada é 3.0.1 e o marcador secundário é `STRATEGOS-301-CAP`. Verifique o registro de ferramentas se disponível. Texto gerado sozinho não comprova leitura. Se a entrada falhar, suspenda a investigação e registre o erro, data, versão, conta ou espaço, cliente e identificador de suporte sem divulgar provas privadas. Um arquivo que não foi carregado não consegue emitir seu próprio diagnóstico.
5. Se o ambiente executar Python com os arquivos extraídos, peça a execução de scripts/health.py. Na pasta da Skill confiável use `python -I -S scripts/health.py`. O JSON deve indicar 21 arquivos verificados, 15 protocolos e quatro verificações executadas. O diagnóstico usa um caso temporário e não ativa metas. Para consultar um caso existente sem avançá-lo use `python -I -S scripts/health.py caso.json original.json`. Casos com auditoria determinística concluída exigem a instalação Python completa para reconstrução. O manifesto de hashes verifica integridade relativa, não autentica o fornecedor. Só execute pacotes de origem confiável.
6. Se houver apenas leitura, reporte **modo instrucional**. Se um arquivo necessário falhar, identifique o componente indisponível antes de prosseguir. Não substitua a execução por uma automação silenciosa. Não confunda uma tarefa agendada com AION ativo.

## AION

Use ARITHMOS PERSISTENCE START com um objetivo atual e um teto, por exemplo dois checkpoints. Na interface instalada, use `arithmos aion "ARITHMOS PERSISTENCE START" caso.json original.json --packet inicio.json --checkpoints 2`. O arquivo inicio.json vem de `arithmos start original.json --output inicio.json`. No Python o parâmetro é `checkpoints=2`. A CLI controla estado. O trabalho é fornecido por aion.run e seu callback ou pelo modelo em execução.

Um checkpoint de pesquisa equivale a uma transição matemática aceita e salva, inclusive auditoria. O início, gravações de controle e consultas não contam. ACTIVE e STATUS consultam intenção e saldo sem avançar nem reativar. PAUSE suspende. RESUME continua do mesmo ponto. STOP encerra. Ao atingir o teto o estado é stopped, ou solved quando a última ação conclui a auditoria reconstruída. Os limites de ações, prazo e tokens continuam separados. Pacotes anteriores sem teto continuam válidos. Repetir START não redefine gastos. Um estado active salvo não demonstra atividade em segundo plano.

Para validação entre turnos, persista uma redução de um caso sintético, consulte o contador, pause e confirme que ACTIVE mostra paused. Retome com o mesmo enunciado, confira o hash do pai e aceite uma segunda alteração. Verifique a parada no teto de dois e a preservação das dependências. Não aceite uma alegação de persistência automática sem evidência do agendador ou da meta vinculada e uma alteração posterior observável.

## Escopo da execução

| Componente | Evidência e limite |
|---|---|
| HERMES, grafo, busca regressiva, torneio, convergência, estagnação | Eventos, rotas, pontuação residual, invalidação e testes locais. O modelo formula e julga as implicações em prosa. |
| AION | Checkpoint real em diretório temporário, recuperação, pausa e limites. Goals e continuação entre turnos exigem suporte do host. |
| KAIROS e HEURESIS | Classificação e seleção locais. Consulta bibliográfica seletiva exige fontes e acesso à rede. Não existe monitoramento contínuo autônomo. |
| POLEMOS e positividade | Certificados racionais executáveis. As estratégias gerais e Deep Research são protocolos do modelo. |
| POLYMATH | Protocolo sequencial na Skill. A biblioteca Python completa expõe cooperação e avaliação. Não há evidência de agentes independentes ativos. |
| AXIOMA | Barreiras e testes da instalação completa. Lean e Mathlib não são incluídos no plugin. |
| Demais componentes | 15 referências legíveis. Os 20 subpacotes de arithmos.modules pertencem à biblioteca instalada. Importação e exportações verificadas, sem alegar execução de cada função ou serviço externo. |

## Reprodução

A partir de uma cópia versionada, rode `python -I -S scripts/package_v2.py` e `python -m unittest discover -s tests -v` com o pacote instalado. O construtor confere a identidade, o subconjunto YAML da entrada, os links, os ciclos e os conteúdos dos ZIPs. O teste isolado usa somente a biblioteca padrão. Na auditoria desta versão também validei YAML e o esquema JSON oficial com PyYAML e jsonschema fora do runtime. O teste no Codex usou um perfil vazio e skills/list com forceReload. Consulte [empacotamento](https://developers.openai.com/plugins/build/plugins), [Skills](https://developers.openai.com/plugins/build/skills) e [teste no ChatGPT](https://developers.openai.com/plugins/deploy/connect-chatgpt).
