# Arquitetura

O diagrama abaixo usa Mermaid, que o GitHub desenha automaticamente.

```mermaid
flowchart LR
    equipe["Equipe edita no GitHub"] --> repo[("Repositório")]
    repo -->|pull request| plan["Actions: fmt, validate, plan"]
    repo -->|merge na main e aprovação| apply["Actions: terraform apply"]
    repo -->|push em app| app["Actions: testes, deploy hook e health check"]
    manual["Manual: destroy"] --> destroy["Actions: terraform destroy"]

    plan -->|state| gitlab[("State remoto GitLab")]
    apply -->|state| gitlab
    destroy -->|state| gitlab

    plan -->|API da Aiven| pg[("PostgreSQL na Aiven")]
    apply -->|API da Aiven| pg
    destroy -->|API da Aiven| pg

    app -->|deploy hook e healthz| render["Render: aplicação Flask"]
    usuario["Usuário"] --> render
    render -->|AIVEN_DB_URL| pg
```
## Caminho dos segredos

| Segredo | Onde fica | Quem usa |
|---|---|---|
| `AIVEN_API_TOKEN`, `AIVEN_PROJECT` | Secrets do GitHub | Workflows do Terraform |
| `TF_STATE_ADDRESS`, `TF_STATE_USERNAME`, `TF_STATE_PASSWORD` (token do GitLab) | Secrets do GitHub | Workflows do Terraform |
| `RENDER_DEPLOY_HOOK_URL`, `APP_HEALTHCHECK_URL` | Secrets do GitHub | Workflow do app |
| `AIVEN_DB_URL` | Variável de ambiente no Render | Aplicação |

Valores não sensíveis ficam em **Variables** do GitHub: `PG_PLAN`, `CLOUD_NAME` e `SERVICE_NAME`. Nenhum segredo fica no código nem nos arquivos `.tf`.

## O que a equipe mudou em relação ao modelo

- **Tema da aplicação:** controle de equipamentos (nome, categoria e status), com a tabela `equipamentos` no lugar de `itens`.
- **Banco:** serviço PostgreSQL gratuito na Aiven (plano `free-1-1gb`, nuvem `do-sfo`), com o database `appdb`.
- **Validação do status:** a aplicação só aceita `disponível`, `emprestado` ou `manutenção`.
- **Testes:** atualizados para os novos campos, incluindo um teste de status inválido.

## Decisões relacionadas

A justificativa da escolha do banco está no [ADR-001](adr-001.md).
