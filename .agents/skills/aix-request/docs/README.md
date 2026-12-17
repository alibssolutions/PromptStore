# aix-request

Skill para planejar, registrar e executar solicitações de trabalho nos modos `Plan`, `Write` e `Exec`. As regras operacionais completas estão em [SKILL.md](../SKILL.md); este README documenta a estrutura e os pré-requisitos do projeto que usa a skill.

## Pré-requisitos do projeto

Antes de executar uma solicitação válida, a skill verifica no **projeto em uso** (não dentro desta pasta da skill) a existência e o tipo de:

```text
configs/
configs/request-counters.json
REQs/
REQs/PLANS/
REQs/TODO/
REQs/DOING/
REQs/DONE/
```

`configs/request-counters.json` deve ser legível, conter JSON válido e incluir os inteiros não negativos `next_ftr`, `next_sec`, `next_fix` e `next_plan`. O arquivo é a fonte de verdade dos próximos identificadores. O modelo em `templates/configs/request-counters.json` serve apenas como referência de formato; não é um contador ativo.

## Se algum pré-requisito estiver ausente ou inválido

A skill interrompe a operação antes de ler ou modificar itens de trabalho e informa os caminhos exatos que precisam ser criados ou reparados. Ela pede autorização explícita antes de criar diretórios ou inicializar/reparar o contador. Sem autorização, não altera o projeto.

Após a autorização, somente os caminhos aprovados podem ser criados. Antes de inicializar ou reparar o contador, a skill reconcilia os registros existentes para não pular, reutilizar ou duplicar identificadores. Se não for possível determinar valores seguros, ela pede orientação em vez de adivinhar.

## Uso

Consulte [SKILL.md](../SKILL.md) para os argumentos obrigatórios, formatos de PLAN/REQ, convenções de numeração, estados e procedimentos de validação.
