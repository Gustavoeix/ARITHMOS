# ARITHMOS 001 · OEIS A220849

Certificação da [prova de AnctyEnly453](https://github.com/lefttosolve2/open-math-agents/pull/280411), com a ideia da projeção por postos creditada a mariebks. O checkpoint 037 ficou bloqueado na importação de Mathlib. Este diretório contém o script original daquele checkpoint, sem dados privados de pesquisa. O SHA-256 do script é `f45787e4c95408ead1099bfcd211b126a6ae37d29ed1cc5193c8a39359dc9325`.

## Execução manual

1. Revise o workflow e o script. Para habilitar o evento [workflow_dispatch](https://docs.github.com/actions/managing-workflow-runs-and-deployments/managing-workflow-runs/manually-running-a-workflow), integre os arquivos a `main`. O GitHub exige que o workflow exista na branch padrão.
2. Em **Settings → Actions → General**, habilite Actions e permita as ações oficiais checkout, cache e upload-artifact. São necessários runners Linux hospedados pelo GitHub. Nenhum segredo, PAT ou permissão de escrita é necessário para o job.
3. Com acesso de escrita ao repositório, abra **Actions → Certify OEIS A220849 → Run workflow**. Selecione a revisão confiável integrada em `main` ou a branch de certificação enquanto ela existir. Também é possível usar o GitHub CLI.

```bash
gh workflow run certify-a220849.yml --repo Gustavoeix/ARITHMOS --ref main
gh run list --repo Gustavoeix/ARITHMOS --workflow certify-a220849.yml --limit 5
```

## Escopo e evidência

A execução ocorre fora do projeto Lean principal em uma VM descartável Ubuntu 24.04 x64. O job exige 20 GiB livres antes da instalação e pode remover SDKs não utilizados da VM. O limite de 310 minutos para o script reserva tempo para o envio dos logs. O cache contém apenas os arquivos comprimidos de dependências Mathlib, separados por revisão e hash do script. Um cache frio depende do acesso ao serviço oficial do Mathlib. Se o download falhar, o Lake tenta compilar pelas fontes. O job pode esgotar o tempo nesse caso. Use somente referências e caches confiáveis.

| Componente | Revisão |
| --- | --- |
| open-math-agents | `bb906384fbdcbde843bc289d7c7e5e78751826a8` |
| formal-conjectures | `9097e2f90e66d2f6244209cb1c07f7120d17ec53` |
| Mathlib | `0df444a360eaa60ab8c11dca51a86af692955474` |
| Lean 4.33.1 | `819816b2e0a3bf405af45ae5c7af2491d8f5bee6` |

Baixe **Artifacts → a220849-…** na página da execução. Os logs de preparação e console ficam em `evidence`. A pasta `run-*` inclui os registros produzidos até o ponto de falha. Verifique `sha256sum -c SHA256SUMS` nessa pasta quando o manifesto existir. O encerramento forçado do runner pode impedir a geração ou o envio de arquivos.

Exija o sucesso do job, os quatro veredictos `accepted` de `tools/check.sh` inalterado, o alvo expandido em `AuditRoot.lean`, `root.log`, os cinco relatórios de `axioms.json` e `status.json` com `VERIFIED`. Somente `propext`, `Classical.choice` e `Quot.sound` são admitidos. As cópias adicionais para composição separam símbolos A22 e OMA.solution homônimos. Os arquivos submetidos ao checker permanecem originais. Não atribua VERIFIED a execução interrompida, faltante ou com falha.
