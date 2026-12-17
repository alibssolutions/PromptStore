---
name: aix-request
description: Manage plans and requests through Plan, Write, and Exec modes, following this skill's self-contained tracking rules. Use when invoked as /aix-request or asked to manage or execute tracked work.
argument-hint: "Plan | Write <PLAN file or number> | Exec <REQ list>"
---

# Request history

Use this skill when invoked as `/aix-request`. The selected mode controls whether the task is planning, writing request records, or implementing requests. Do not implement request work in `Plan` or `Write` mode.

## Invocation modes

Select the mode explicitly from the command after `/aix-request`. Do not infer a different mode from context.
Do not execute this command without arguments. If no mode is provided, ask the user to provide `Plan`, `Write <PLAN file or number>`, or `Exec <REQ list>` before taking any action.

## Prerequisite validation and authorization

Before reading or changing plans, requests, or counters for a valid invocation, identify the project root (the user's project/workspace root, not this skill directory) and validate the prerequisites documented in this skill's [docs/README.md](./docs/README.md):

- `configs/` and `configs/request-counters.json`
- `REQs/PLANS`, `REQs/TODO`, `REQs/DOING`, and `REQs/DONE`

Check that each required directory exists and is a directory, and that the counter file exists, is readable JSON, and contains valid non-negative integer values for all required counters. Do not silently create missing directories, files, or repair invalid data.

If any prerequisite is missing or invalid, stop before doing the requested work. Tell the user exactly which paths need creation or repair and ask for explicit authorization to create or repair only those paths. If authorization is declined or not given, leave the project unchanged. After authorization, create only the approved directories and/or initialize or repair the counter file using the template structure; first reconcile existing records so no identifier is skipped, reused, or duplicated. If safe reconciliation is not possible, ask how to proceed instead of guessing.

The template `templates/configs/request-counters.json` is reference material, not a live counter. Never read or modify it as the project's active source of truth.

### `Plan`

- Use the information discussed in the chat to create one PLAN document, following this skill's naming, counter, structure, and status rules.
- Only write the plan. Do not create FTR, FIX, or SEC request records and do not implement any work.
- If essential scope is unclear, ask before writing the plan.

### `Write <PLAN file or number>`

- Read the specified PLAN and create the FTR, FIX, and/or SEC request records needed to cover its planned work.
- A PLAN may produce multiple requests. Use only types that fit the plan; do not create a request for work that the plan does not call for.
- Only write request records. Do not implement their scope.
- Accept a PLAN filename such as `PLAN-0000001-request-workflow.md` or its shorthand, such as `Write Plan 1`. If the PLAN cannot be identified unambiguously, ask before writing requests.

### `Exec <REQ list>`

- Implement only the requests explicitly identified in the command. Do not expand their scope or implement unrelated requests.
- Accept one or more full request IDs or filenames separated by commas or whitespace, for example `Exec REQ-FTR-0000000001.md, REQ-FIX-0000000002.md`. The shorthand `Exec FTR 1` means the FTR request numbered `0000000001`.
- For multiple shorthand IDs, use explicit type-number pairs, for example `Exec FTR 1, FIX 2`. If an ID, type, or number cannot be resolved unambiguously, ask before implementing anything.
- Read each request and its acceptance details before implementation. Follow the repository's established implementation patterns, change only its scope, and run relevant validation. Do not mark the request complete unless its full scope is implemented and validation results are recorded.
- Process the identified requests one at a time. Record progress, validation results, and remaining work in each request's `Dados de Processamento`.

If the mode is missing or unrecognized, or a required PLAN/REQ identifier is missing, do not create records or implement work; ask which mode or item the user intends.

## Self-contained rules and adaptation

- This skill contains the complete default workflow. Do not consult other external rule documents to apply it.
- The default conventions below are the baseline for this project. In another project, use different conventions only when the user explicitly supplies them or asks you to consult that project's instructions. Apply such overrides consistently; if they conflict or leave a required decision unclear, ask before changing records.
- Each project has its own `configs/request-counters.json`, relative to the project root. This is the live source of truth for the next available identifiers and must be read and updated when using the default numbering convention.
- `templates/configs/request-counters.json` inside this skill is an example of the expected structure only. Do not treat it as a project's active counter file or copy it into a project automatically. If the project's file is missing or invalid, ask before creating or repairing it.
- If the user explicitly asks not to read or change a required live source of truth, do not guess or fabricate its value. Explain the limitation and ask how to proceed.

## Default conventions

### Types, identifiers, and counter

- Request types are `FTR` (Feature), `SEC` (Security), and `FIX` (correction/hotfix). Plans use the separate type `PLAN`.
- Request filenames use `REQ-{TYPE}-{10-digit-number}.md`, for example `REQ-FTR-0000000001.md`.
- Plan filenames use `PLAN-{7-digit-number}-{short-lowercase-hyphenated-description}.md`, for example `PLAN-0000001-request-workflow.md`.
- `configs/request-counters.json` is the authoritative source for the next available number. It contains `next_ftr`, `next_sec`, `next_fix`, and `next_plan`, each holding the next number for that type. The template in this skill documents the structure; it is not the active counter.
- Before changing a tracking artifact, read and parse the project's `configs/request-counters.json`, then validate its relevant counter against existing records. When creating a new numbered item, use exactly the next number and increment that counter immediately before creating the file. Never skip or invent a number or reuse an identifier.
- When editing, renaming, or moving an existing item, preserve its identifier and do not increment the counter; counters allocate new identifiers, not workflow changes.
- Only one agent may allocate or change a counter at a time. If concurrent work could cause a race, coordinate or stop before changing the counter.

### Locations and status

- New requests go in `REQs/TODO`; in-progress requests go in `REQs/DOING`; completed requests go in `REQs/DONE`.
- Plans go in `REQs/PLANS`.
- Request statuses are `TODO`, `DOING`, and `DONE`. The status in the record must match its location: `TODO` with `REQs/TODO`, `DOING` with `REQs/DOING`, and `DONE` with `REQs/DONE`.
- `CANCELED` and `BLOCKED` are manual statuses reserved for Admin/DEV. Do not assign them automatically or infer them from a request's circumstances. Apply them only when explicitly directed by Admin/DEV. Their folder handling is not defined here, so do not move a record based on either status without direction.
- A plan's initial status must accurately describe its execution state. Keep its structure consistent with the request structure.

### Request structure

Every request must include:

```markdown
# REQ-{TYPE}-{10-digit-number}

Tipo: Feature | Security | Fix
Status: TODO | DOING | DONE | CANCELED | BLOCKED
Data de Criação: YYYY-MM-DD

## Descrição
<Objetivo claro da tarefa>

## Escopo
- <O que será feito>

## Fora de Escopo
- <O que não será feito>

## Dados de Processamento
- <Retorno, resultados, itens concluídos e pendentes, perguntas e respostas relevantes, observações e conclusões>
```

Use the matching type and status, not the alternatives literally. The description must state the objective clearly; the scope must identify what will be done; and “Fora de Escopo” must rule out likely misunderstandings. Make the record self-explanatory enough for another agent to continue without guessing.

`CANCELED` and `BLOCKED` may appear as statuses in existing records, but they are manual Admin/DEV actions. Do not set or change either status as part of normal request processing.

Plans use the same content sections, with a plan heading and without a request type:

```markdown
# PLAN-{7-digit-number}-{short-lowercase-hyphenated-description}

Status: TODO | DOING | DONE | CANCELED | BLOCKED
Data de Criação: YYYY-MM-DD

## Descrição
<Objetivo do plano>

## Escopo
- <O que será planejado>

## Fora de Escopo
- <O que não será planejado>

## Dados de Processamento
- <Resultados, itens concluídos e pendentes, observações e conclusões>
```

For plans, `CANCELED` and `BLOCKED` are likewise manual Admin/DEV actions; do not assign them automatically.

## Procedure

Before creating, moving, renaming, changing the status of, editing, or executing any request, task, or plan:

1. Determine the item type and requested change. Follow the default conventions in this skill unless the user supplied explicit overrides.
2. Read and parse the project's `configs/request-counters.json`; select `next_ftr`, `next_sec`, `next_fix`, or `next_plan` according to the item type. Check the counter and existing records for duplicates or inconsistencies. For an existing item, verify and preserve its identifier; for a new item, use the exact next number. Do not infer or guess a number.
3. Confirm the destination and required status before editing. Set `CANCELED` or `BLOCKED` only when explicitly directed by Admin/DEV; do not infer a folder transition for either status.
4. For a new numbered item only, update the corresponding counter immediately before creating the file. Do not create an item without updating its counter.
5. Make the smallest requested change. Preserve the existing identifier and relevant history when editing; do not silently overwrite a record.
6. Record execution details in `Dados de Processamento`. For partial work, state what is complete and what remains. When resuming, continue from pending work and record the new progress.
7. Validate the final state using the checklist below. Correct inconsistencies before reporting completion.

In `Exec` mode, set the request to `DOING` and move it to `REQs/DOING` before implementation. After implementation, set it to `DONE`, move it to `REQs/DONE`, and record the result only when the full scope is complete. If only part is complete, leave it `DOING` in `REQs/DOING` and record completed and pending work. Do not set `CANCELED` or `BLOCKED` unless explicitly directed by Admin/DEV.

If a file operation fails after the counter was changed, do not leave a silent inconsistency or allocate that number to another item. Reconcile the counter and record state without skipping or duplicating a number; if safe reconciliation is unclear, stop and report the issue.

## Completion rules

- For incomplete work that is still in progress, set `Status: DOING` and keep the request in `REQs/DOING`.
- For fully completed work, set `Status: DONE`, move the request to `REQs/DONE`, and record the final result in `Dados de Processamento`.
- Never leave a completed request in `REQs/TODO` or a request whose status disagrees with its folder.
- A partial execution must not be reported as complete.

## Final checklist

Before finishing, verify:

- For a new item, the correct type-specific number was read from `configs/request-counters.json`, used once, and its counter was incremented. For an existing item, its identifier was preserved and the counter was not consumed again.
- No number was guessed, skipped, or duplicated.
- The filename and destination follow the conventions above.
- The request has all required fields and a clear description, scope, and out-of-scope section.
- For `TODO`, `DOING`, or `DONE`, the internal status matches the destination and actual completion state. Any `CANCELED` or `BLOCKED` status was explicitly directed by Admin/DEV, and no folder transition was inferred.
- `Dados de Processamento` records the outcome, progress, and pending work as applicable.
- Any plan uses the `PLAN` counter, naming convention, destination, and consistent structure.

If any check fails, fix the inconsistency before reporting success. Summarize what was created or changed and clearly identify anything unresolved.
