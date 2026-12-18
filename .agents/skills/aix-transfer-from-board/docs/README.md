# Transfer From Board - Documentação

Skill para automatizar a transferência de blocos de quadros Slice para arquivos Markdown locais.

## Arquivos

### `transfer_from_board.py` (Principal)
Script Python que automatiza todo o processo:
- Extrai blocos de quadros Slice
- Cria arquivos Markdown com formatação padrão
- Valida os arquivos criados
- Remove blocos da origem (após validação)
- Abre os arquivos no VS Code

**Uso:**
```bash
python3.11 scripts/transfer_from_board.py
```

Por padrão, o script lê `configs/transfer-from-board.config.json` na raiz do projeto e processa os quadros habilitados em `boards`. Para indicar outro arquivo JSON:
```bash
python3.11 scripts/transfer_from_board.py /caminho/para/outro-arquivo.json
```

### `run_transfer_from_board.sh`
Wrapper bash para executar o script principal.

**Uso:**
```bash
./scripts/run_transfer_from_board.sh
```

### Scripts auxiliares

#### `extract_source_blocks.py`
Extrai blocos dos quadros habilitados em `configs/transfer-from-board.config.json`, na raiz do projeto, e lista como JSON. Usa o estado de sessão em `/configs`.

**Uso:**
```bash
python3.11 extract_source_blocks.py
```

#### `remove_source_blocks.py`
Ferramenta de diagnóstico legada que remove o primeiro bloco sem validar uma cópia. Não a utilize para transferências; use o fluxo principal.

#### `inspect_source_board.py`
Inspeciona a estrutura DOM de um quadro para fins de debug. Informe a URL do quadro como argumento; a sessão é carregada de `/configs`.

**Uso:**
```bash
python3.11 scripts/inspect_source_board.py 'URL_DO_QUADRO'
```

## Formato dos arquivos criados

Na ausência de `filename:`, cada bloco transferido cria um arquivo com o padrão:

```
tmd_trfNNNN_transfered.md
```

Onde `NNNN` é um número sequencial único.

Diretivas opcionais devem aparecer no início do bloco, uma por linha, em qualquer ordem. Pode haver uma linha em branco entre elas. Uma linha contendo apenas `---`, imediatamente após a última diretiva, encerra as diretivas:

```text
folder: /PromptStore/data_output/f1

filename: notas.md
---
Texto preservado
```

`folder` seleciona uma subpasta dentro da `data_output` do projeto, criada se necessário; sem ela, usa-se a raiz de `data_output`. `filename` fornece o nome exato, sem alteração ou extensão acrescentada; deve ser apenas um nome de arquivo. Com `---`, o arquivo contém exatamente o texto a partir da linha seguinte, sem cabeçalho, `tags:` ou rodapé. Sem `---`, permanece o comportamento anterior: apenas diretivas consecutivas no início são removidas e todo o restante é conteúdo. Sem diretivas iniciais, `---` é conteúdo comum. Se o nome indicado já existir, acrescenta-se `.new`; se esse também existir, a execução falha sem sobrescrever. Diretivas vazias, repetidas ou com caminhos fora da `data_output` causam erro.

Após a renomeação do projeto, atualize diretivas antigas `Transfer/data_output` para `PromptStore/data_output`; o prefixo relativo antigo é rejeitado para evitar uma subpasta incorreta.

**Estrutura interna para blocos sem diretivas:**
```
******************************
/caminho/absoluto/data_output/tmd_trfNNNN_transfered.md
******************************
tags: 
******************************

[conteúdo do bloco aqui]

******************************
******************************
```

## Requisitos

- Python 3.11+
- Playwright (`pip install playwright`)
- Chromium (instalado automaticamente com `playwright install chromium`)
- VS Code (para abrir arquivos)

## Configuração

### Preparação

Execute na raiz do projeto:

```bash
python3.11 .agents/skills/aix-transfer-from-board/scripts/setup.py
```

O mesmo setup está disponível na skill `aix-transfer-to-board`. Ele prepara as duas skills, criando apenas as pastas e a configuração ausentes e preservando arquivos existentes. A configuração inicial tem `boards` vazio: informe nomes e URLs reais e habilite ao menos um quadro antes de transferir. O setup informa as etapas manuais pendentes; não cria um estado de sessão vazio, não faz login e não aceita termos. Configurações existentes inválidas devem ser corrigidas manualmente.

Após a preparação, devem existir:

```text
configs/
data_output/
```

`configs/` guarda os arquivos locais `transfer-from-board.config.json` e `transfer-from-board.slice-state.json`; `data_output/` recebe as cópias. O script principal verifica essas pastas antes de iniciar e não cria uma pasta ausente.

A configuração ativa deve estar em `configs/transfer-from-board.config.json` e o estado privado em `configs/transfer-from-board.slice-state.json`. O JSON em `templates/configs/` é apenas exemplo anonimizado, nunca uma fonte de dados.

O arquivo de configuração deve ser JSON válido e conter ao menos um quadro habilitado em `boards`. Se estiver ausente, inválido ou não tiver quadros habilitados, interrompa a transferência e informe o problema.

### Variáveis de ambiente

O destino é sempre a pasta existente `data_output/` da raiz do projeto ou suas subpastas. A chave `output.library_path` mantém o nome anterior por compatibilidade e, quando presente, deve apontar para a raiz de `data_output`; caminhos relativos são resolvidos a partir da raiz do projeto, e qualquer outro destino é rejeitado.

### Arquivo de configuração JSON

Edite `/configs/transfer-from-board.config.json` na raiz do projeto para adicionar, remover ou desabilitar quadros. Cada item de `boards` contém `name`, `url` e `enabled`. A skill e o script usam esse arquivo por padrão; não é necessário enviar as URLs no chat. O diretório `/configs` é local e seu conteúdo está ignorado pelo `.gitignore`. O arquivo `templates/configs/transfer-from-board.config.json` dentro da skill é somente um exemplo anonimizado e nunca é lido pelo script.

O contador é calculado pelo maior `NNNN` já usado em arquivos `tmd_trfNNNN_*.md` em `data_output` e suas subpastas, independentemente do sufixo. Cada bloco recebe um arquivo próprio; sem `filename:`, é usado o padrão `tmd_trfNNNN_transfered.md`. O bloco de origem só é removido após a validação da cópia.

### Sessão do Slice

O script principal carrega `/configs/transfer-from-board.slice-state.json` da raiz do projeto em cada sessão usada para extração ou remoção. O arquivo pode conter dados de autenticação: o `.gitignore` da raiz exclui todo o conteúdo de `/configs`; mantenha também suas permissões restritas a `600` e não o compartilhe.

Se o arquivo não existir, a sessão expirar ou o Slice exigir novo aceite, execute na raiz do projeto o comando abaixo, substituindo a URL por um quadro habilitado em `configs/transfer-from-board.config.json`. Leia e aceite os termos no navegador aberto, se concordar, e feche o navegador para salvar o estado. O comando inicia uma nova sessão e substitui o estado anterior.

```bash
(umask 077; python3.11 -m playwright codegen --save-storage=configs/transfer-from-board.slice-state.json 'URL_DO_QUADRO')
```

O script não aceita novos termos automaticamente. Se uma execução anterior já criou arquivos, reconcilie-os com os cartões existentes antes de tentar novamente.

## Fluxo de execução

1. **Detecção de contador**: Lê a pasta `data_output/` e encontra o próximo número sequencial
2. **Extração**: Para cada quadro, extrai todos os blocos com conteúdo, independentemente do tamanho
3. **Criação**: Salva cada bloco em um arquivo Markdown independente
4. **Validação**: Lê cada arquivo e compara todo o conteúdo com o bloco original; valida todos os quadros antes de qualquer remoção
5. **Abertura**: Abre todos os arquivos criados no VS Code
6. **Remoção**: Confere que o quadro não mudou, remove os blocos validados e verifica após recarregar
7. **Relatório**: Exibe resumo de sucesso/falhas

## Comportamento de erro

- **Extração, gravação ou validação falha**: Nenhum bloco é removido; os arquivos já criados são preservados
- **Remoção falha**: O arquivo permanece, mas um aviso é exibido
- **Campos desabilitados**: Nenhum bloco do quadro é removido. Caso haja termos de uso, solicite autorização para aceitá-los e prossiga pela sessão interativa.

## Notas técnicas

### Comunicação com Slice

O script usa Playwright (browser automation) para:
- Navegar até o quadro
- Extrair conteúdo das textareas
- Limpar conteúdo usando `Ctrl+A`, `Backspace` e perda de foco

A navegação aguarda `DOMContentLoaded` e depois verifica os elementos da página. Não aguarda `networkidle`, pois o Slice pode manter requisições ativas continuamente.

### Validação

A validação compara o caminho e o arquivo inteiro com o conteúdo esperado, sem ignorar diferenças. Com diretivas e delimitador, compara o texto após `---`; sem delimitador, compara o texto após as diretivas consecutivas. Sem diretivas, inclui o cabeçalho e o rodapé. A identificação para remoção usa o texto original completo.

### Contadores sequenciais

O sistema mantém contadores únicos por execução:
- Busca o maior número existente em `data_output/`
- Incrementa sequencialmente para cada novo arquivo
- Nunca sobrescreve arquivos existentes

## Troubleshooting

### "No textareas found"
O quadro pode estar vazio ou ter uma estrutura diferente. Verifique manualmente no Slice.

### Validação falha
Pode indicar problema na extração ou formatação. Verifique o arquivo criado e o bloco original.

### Remoção não persiste
O Slice pode ter sincronização em nuvem que reverte alterações. Verifique se a sessão está válida.

## Histórico de mudanças

- **v1.0**: Script principal com extração, validação e remoção automatizadas
