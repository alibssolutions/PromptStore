# Transfer to board

## Pré-requisitos

Antes de enviar arquivos, devem existir:

```text
<pasta de origem informada>/
configs/
configs/transfer-from-board.config.json
configs/transfer-from-board.slice-state.json
data_output/
```

A origem precisa ser uma pasta real existente, não um link simbólico. `configs/` contém os quadros habilitados e o estado privado de sessão; `data_output/` é usado para validar que os caminhos dos cartões enviados podem ser reconstruídos pela skill de retorno. O `.gitignore` da raiz deve ignorar todo o conteúdo de `configs/`.

O script valida as pastas do projeto e a pasta de origem antes de ler os arquivos ou abrir o navegador, e não cria diretórios ausentes. Se faltar uma pasta obrigatória do projeto, a skill deve parar e pedir autorização explícita para criar somente o caminho ausente. Se a pasta de origem não existir, peça ao usuário para corrigir o caminho ou autorizar sua criação; uma pasta criada estará vazia e não haverá arquivos para enviar.

A configuração ativa precisa ser JSON válido com ao menos um quadro habilitado. Se ela estiver ausente ou inválida, peça autorização antes de criar ou reparar o arquivo e obtenha os dados reais dos quadros. O exemplo em `aix-transfer-from-board/templates/configs/` é apenas ilustrativo e não pode ser usado como configuração ativa. Se o estado da sessão estiver ausente, solicite configuração manual; nunca gere sessão nem aceite termos automaticamente.

## Uso

```bash
python3.11 .agents/skills/aix-transfer-to-board/scripts/transfer_to_board.py "/caminho/da/pasta"
```

Consulte [SKILL.md](../SKILL.md) para as instruções operacionais da skill.

A skill copia recursivamente os arquivos comuns, inclusive ocultos, sem seguir links simbólicos e sem alterar os originais. Binários, texto não UTF-8, caracteres NUL e quebras CR/CRLF são rejeitados antes de qualquer envio, pois o editor não garante sua preservação. Subpastas vazias não são representadas.

Cada cartão contém `folder`, relativo à pasta informada, e `filename`, seguidos de `---` e do conteúdo exato. O destino no retorno é `data_output/<caminho-relativo>`. Nomes ou pastas que não possam ser reconstruídos exatamente pela skill de retorno são rejeitados.

São usados os quadros habilitados em `configs/transfer-from-board.config.json` e a sessão protegida `configs/transfer-from-board.slice-state.json`, ambos na raiz do projeto. Todo o conteúdo dessa pasta é ignorado pelo Git. Consulte a documentação da skill de retorno para configurar ou renovar a sessão; nunca compartilhe o arquivo de sessão.

O processo verifica todos os quadros, reaproveita cartões de mesmo caminho e conteúdo, rejeita conflitos e duplicatas, distribui novos cartões e valida cada um após recarregar. Não modifica cartões existentes nem remove arquivos locais. Se houver erro, confira as mensagens de progresso e reconcilie um envio incerto antes de executar novamente.

Execute os testes automatizados:

```bash
python3.11 -m unittest discover -s .agents/skills/aix-transfer-to-board/tests -v
```
