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

O script usa os quadros habilitados e a sessão da skill `aix-transfer-from-board`. Se a sessão estiver ausente, expirada ou apresentar termos, não os aceite automaticamente: solicite ao usuário que configure a sessão conforme a documentação da skill existente.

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
