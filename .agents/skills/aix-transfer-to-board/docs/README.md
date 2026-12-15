# Transfer to board

```bash
python3.11 .agents/skills/aix-transfer-to-board/scripts/transfer_to_board.py /caminho/da/pasta
```

A skill copia recursivamente os arquivos comuns, inclusive ocultos, sem seguir links simbólicos e sem alterar os originais. Binários, texto não UTF-8, caracteres NUL e quebras CR/CRLF são rejeitados antes de qualquer envio, pois o editor não garante sua preservação. Subpastas vazias não são representadas.

Cada cartão contém `folder`, relativo à pasta informada, e `filename`, seguidos de `---` e do conteúdo exato. O destino no retorno é `data_output/<caminho-relativo>`. Nomes ou pastas que não possam ser reconstruídos exatamente pela skill de retorno são rejeitados.

São usados os quadros habilitados em `configs/transfer-from-board.config.json` e a sessão protegida `configs/transfer-from-board.slice-state.json`, ambos na raiz do projeto. Todo o conteúdo dessa pasta é ignorado pelo Git. Consulte a documentação da skill de retorno para configurar ou renovar a sessão; nunca compartilhe o arquivo de sessão.

O processo verifica todos os quadros, reaproveita cartões de mesmo caminho e conteúdo, rejeita conflitos e duplicatas, distribui novos cartões e valida cada um após recarregar. Não modifica cartões existentes nem remove arquivos locais. Se houver erro, confira as mensagens de progresso e reconcilie um envio incerto antes de executar novamente.

Execute os testes automatizados:

```bash
python3.11 -m unittest discover -s .agents/skills/aix-transfer-to-board/tests -v
```
