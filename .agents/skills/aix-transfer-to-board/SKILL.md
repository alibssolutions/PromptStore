---
name: aix-transfer-to-board
description: Copia arquivos UTF-8 de uma pasta para cartões dos quadros Slice configurados, preservando a estrutura para transferência de volta.
argument-hint: "/Pasta-Origem (ex: ./data_input/)"
---

# Transferir arquivos para quadros

Ao invocar `/aix-transfer-to-board`, receba uma pasta de origem como parâmetro. Se ela não for informada, peça-a ao usuário antes de iniciar. Execute:

```bash
python3.11 .agents/skills/aix-transfer-to-board/scripts/transfer_to_board.py "PASTA"
```

Antes de executar, valide os pré-requisitos documentados no [README.md](./docs/README.md): a pasta de origem informada deve existir; `configs/` e `data_output/` devem existir na raiz do projeto; `configs/transfer-from-board.config.json` deve estar presente e válido; e `configs/transfer-from-board.slice-state.json` deve existir. O script também valida esses caminhos e para antes de acessar o Slice quando algum estiver ausente ou inválido.

Se uma pasta obrigatória do projeto estiver ausente ou não for um diretório, interrompa e peça autorização explícita para criar somente os caminhos indicados. Não execute o script nem crie pastas silenciosamente. Se a pasta de origem estiver ausente, peça ao usuário que confirme o caminho ou autorize sua criação; uma pasta de origem recém-criada estará vazia e não terá arquivos para enviar. Se a configuração estiver ausente ou inválida, peça autorização antes de criar ou reparar o arquivo e obtenha os dados reais dos quadros; não use o exemplo anonimizado como configuração ativa. Se o estado de sessão estiver ausente, solicite que o usuário configure a sessão manualmente conforme a documentação da skill de retorno. Nunca aceite termos automaticamente.

O script usa os quadros habilitados e a sessão da skill `aix-transfer-from-board`.

Todos os arquivos comuns da pasta e das subpastas, inclusive ocultos, são incluídos; links simbólicos não são seguidos. Por isso, a pasta pode conter segredos: não acrescente exclusões silenciosas. A origem não é alterada. Subpastas vazias não geram cartões.

Antes de enviar qualquer cartão, o script valida todos os arquivos. São aceitos apenas arquivos UTF-8 que possam ser representados sem alteração no editor, sem caracteres NUL ou quebras CR/CRLF. Caminhos que a skill de retorno não consegue reconstruir exatamente também interrompem a execução. Arquivos vazios são aceitos.

Cada arquivo gera um cartão com este formato, com o caminho da pasta relativo à origem (`.` para a raiz):

```text
folder: subpasta
filename: arquivo.md
---
conteúdo exato do arquivo
```

O conteúdo e os nomes não são normalizados. A transferência de volta pela `aix-transfer-from-board` grava os arquivos em `data_output`, preservando a estrutura relativa, e aplica suas regras de colisão.

O script consulta todos os quadros antes de escrever. Um cartão existente com o mesmo caminho e conteúdo é reutilizado; conteúdo diferente ou múltiplos cartões para o mesmo caminho interrompem a operação. Cartões existentes não são editados ou removidos. Os novos cartões são distribuídos entre os quadros habilitados conforme o espaço disponível e validados após recarregar a página. O processo para se não houver espaço seguro, se um quadro mudar ou se não for possível verificar o resultado. Ele relata cada arquivo confirmado e identifica qualquer envio incerto; reconcilie o quadro antes de repetir. Arquivos grandes não são divididos.

Não execute testes reais em quadros sem autorização. Nos testes autorizados, crie somente cartões identificáveis e remova somente os cartões de teste, verificando a limpeza e a preservação dos demais.
