---
name: aix-transfer-from-board
description: Copia blocos de informação de um quadro Slice para arquivos Markdown em data_output, verifica a cópia e remove somente os blocos copiados do quadro.
argument-hint: SEM PARÂMETROS
---

# Transferir blocos do quadro

Use esta skill quando for solicitado transferir blocos de um quadro Slice para arquivos locais, validá-los e apagá-los do quadro.

## Como usar

Ao invocar esta skill sem fornecer URLs, leia `configs/transfer-from-board.config.json` na raiz do projeto. Processe todos os itens de `boards` cujo campo `enabled` seja `true`, usando os campos `name` e `url`. Não peça os links novamente. Se o arquivo estiver ausente, inválido ou não contiver quadros habilitados, informe o problema e não inicie a transferência.

`templates/configs/transfer-from-board.config.json` dentro desta skill é apenas um exemplo anonimizado para consulta; nunca o use como fonte de dados. A configuração ativa fica em `/configs` na raiz do projeto.

## Pré-requisitos e autorização para criar pastas

Antes de iniciar uma transferência, identifique a raiz do projeto e valide que estas pastas existem e são diretórios:

- `/configs` — contém a configuração ativa e o estado privado da sessão Slice.
- `/data_output` — destino das cópias transferidas.

Verifique também que `/configs/transfer-from-board.config.json` é legível e válido e que `/configs/transfer-from-board.slice-state.json` existe. Não crie pastas ou arquivos silenciosamente, nem use `templates/configs/` como configuração ativa.

Se uma pasta obrigatória estiver ausente ou não for um diretório, interrompa antes de acessar o Slice ou criar arquivos. Informe os caminhos exatos e peça autorização explícita ao usuário para criar somente as pastas ausentes. Sem autorização, não altere o projeto. Após a autorização, crie apenas os caminhos aprovados e valide-os novamente.

Se a configuração ativa estiver ausente ou inválida, não a substitua automaticamente pelo exemplo anonimizado: informe o problema e peça autorização antes de criar ou reparar o arquivo. Se o estado de sessão estiver ausente, peça que o usuário configure a sessão manualmente conforme [docs/README.md](./docs/README.md); nunca crie nem aceite termos do Slice automaticamente.

O script também carrega essa configuração por padrão:

```bash
python3.11 scripts/transfer_from_board.py
```

Ou use o wrapper:

```bash
./scripts/run_transfer_from_board.sh
```

Também é possível indicar outro arquivo JSON como primeiro argumento do script. URLs fornecidas explicitamente na conversa podem substituir a lista configurada somente para aquela solicitação.

## Sessão do Slice

O script principal reutiliza `configs/transfer-from-board.slice-state.json` na raiz do projeto nas etapas de extração e remoção. O arquivo contém dados sensíveis de sessão: mantenha-o privado e fora do Git. O `.gitignore` da raiz ignora todo o conteúdo de `/configs`.

Se o arquivo estiver ausente, a sessão expirar ou o Slice apresentar termos novamente, não aceite termos automaticamente. Peça ao usuário que revise e aceite os termos na sessão de configuração descrita em [docs/README.md](./docs/README.md); depois reutilize o estado salvo. Não reinicie uma transferência parcial sem reconciliar as cópias existentes.

## Destino e formato dos arquivos

Salve exclusivamente na pasta `./data_output` da raiz do projeto ou em suas subpastas. Se `output.library_path` estiver presente em `configs/transfer-from-board.config.json`, ele deve apontar para a `data_output` da raiz; caminhos relativos são resolvidos a partir da raiz do projeto. Não crie uma pasta `data_output` ausente sem autorização.

No início do bloco, as diretivas opcionais `folder:` e `filename:` devem ocupar cada uma sua própria linha, em qualquer ordem. Pode haver uma linha em branco entre elas. Uma linha contendo apenas `---`, imediatamente após a última diretiva, encerra as diretivas; o conteúdo começa na linha seguinte:

```text
folder: /PromptStore/data_output/f1

filename: meu arquivo.md
---
Conteúdo do bloco
```

- Com `---`, descarte as linhas das diretivas, a linha em branco entre elas e o delimitador; preserve integralmente o conteúdo após o delimitador. Sem `---`, mantenha o comportamento anterior: apenas diretivas consecutivas no início são reconhecidas e todo o restante é conteúdo.
- `folder` determina o destino dentro da `data_output` do projeto; crie as subpastas necessárias. `/PromptStore/data_output/f1`, `/data_output/f1`, `data_output/f1` e `f1` referem-se à subpasta `data_output/f1`. Caminhos antigos iniciados por `Transfer/data_output` devem ser atualizados para `PromptStore/data_output`. Rejeite caminhos fora de `data_output`, inclusive através de links simbólicos.
- `filename` determina o nome exato, sem acrescentar extensão nem alterar o valor. Após os dois-pontos, um espaço opcional é separador; quaisquer outros espaços fazem parte do valor. Deve ser apenas um nome, sem separadores de caminho. Se esse arquivo já existir, acrescente `.new` ao final; se o arquivo `.new` também existir, interrompa sem sobrescrever.
- Quando ausente, `folder` usa a `data_output` da raiz; quando ausente, `filename` usa `tmd_trfNNNN_transfered.md`. Valores vazios ou diretivas repetidas são erros.
- Preserve integralmente o conteúdo, inclusive linhas em branco e espaços. Uma linha fora do início do bloco não é diretiva. Sem diretivas iniciais, `---` é conteúdo comum.
- Se houver `folder:` ou `filename:`, salve somente o conteúdo restante, sem cabeçalho, `tags:` ou rodapé. Sem diretivas, mantenha o cabeçalho e o rodapé padrão.

Antes de criar arquivos, examine todos os nomes `tmd_trfNNNN_*.md` já existentes em `data_output/` e suas subpastas, independentemente do sufixo. Comece pelo maior número encontrado mais um; use um número novo para cada bloco e nunca sobrescreva arquivos. Crie exatamente um arquivo por bloco.

## Procedimento automatizado

Execute as etapas de extração, criação e validação em **todos os quadros** antes de remover qualquer cartão:

1. **Extração**: abre cada quadro e identifica todos os cartões com conteúdo em todos os painéis. Inclua textos de qualquer tamanho, inclusive de um único caractere; não use filtro de comprimento mínimo. Ignore apenas editores vazios ou com espaços em branco.
2. **Criação**: cria em `./data_output` ou em uma subpasta o arquivo determinado pelas diretivas, ou pelo nome sequencial padrão, aplicando o formato correspondente à presença ou ausência de diretivas.
3. **Validação**: lê cada arquivo de volta e confere caminho, nome, contador quando aplicável e conteúdo completo, incluindo cabeçalho e rodapé somente quando aplicáveis. Confira a correspondência um-para-um e valide **todos os arquivos de todos os quadros** antes de remover qualquer bloco. Se a extração, gravação ou validação de qualquer bloco falhar, não remova nenhum bloco.
4. **Remoção**: antes de remover, confira se o conteúdo do quadro ainda corresponde aos blocos copiados e identifique cada cartão individualmente. Se o quadro mudou ou não for possível confirmar a correspondência, não remova conteúdo desse quadro.
5. **Verificação**: confirma que todos os blocos copiados foram removidos e que os demais conteúdos do quadro permanecem intactos.
6. **Abertura**: abre todos os arquivos gerados na janela atual do VS Code.

Para mais informações, consulte [docs/README.md](./docs/README.md).

## Procedimento manual (se necessário)

Se você preferir executar os passos manualmente:

1. Abra todos os quadros fornecidos e identifique cada bloco de informação em todos os painéis. Inclua cartões com texto de qualquer tamanho, sem mínimo de caracteres; diferencie-os dos editores vazios.
2. Liste os arquivos em `data_output/` e suas subpastas e determine o próximo contador sequencial pelo maior número já usado no padrão `tmd_trfNNNN_*.md`, sem restringir o sufixo. Não sobrescreva arquivos existentes.
3. Para cada bloco, identifique as diretivas iniciais e crie um arquivo independente no destino indicado, conforme as regras acima. Com delimitador, preserve integralmente o texto após `---`; sem ele, retire apenas as linhas de diretivas consecutivas e preserve todo o restante.
4. Se houver diretivas iniciais, salve somente o conteúdo restante, sem acrescentar cabeçalho, `tags:` ou rodapé. Caso contrário, no início do arquivo use o caminho absoluto real, mantendo o formato:

   ```text
   ******************************
   /caminho/absoluto/data_output/tmd_trfNNNN_transfered.md
   ******************************
   tags: 
   ******************************
   ```

5. Apenas para blocos sem diretivas, depois do cabeçalho deixe uma linha em branco, insira o conteúdo do bloco e finalize com uma linha em branco seguida de:

   ```text
   ******************************
   ******************************
   ```

6. Leia de volta cada arquivo criado e compare o conteúdo com o corpo correspondente, conforme as regras do delimitador ou do formato anterior. Confirme caminho, nome, contador, cabeçalho e rodapé quando aplicáveis, além do corpo e da correspondência um-para-um. **Não remova nada de nenhum quadro antes de validar todas as cópias de todos os quadros.** Se alguma cópia falhar, preserve os quadros e informe o problema.
7. Remova somente os blocos cuja cópia foi validada. No quadro Slice, clique dentro do campo de texto do cartão, use `Ctrl+A` para selecionar o conteúdo daquele campo e pressione `Backspace`. Clique fora do cartão para confirmar a alteração. Esse método removeu o cartão com conteúdo no quadro de referência; a tecla `Delete` no marcador e o menu do painel não removeram o cartão.
8. Confirme no quadro que o texto/cartão removido não aparece mais e que os outros blocos e a estrutura dos painéis continuam intactos. Ao clicar fora, o Slice pode abrir um editor vazio para uma nova nota; isso não significa que o cartão anterior permaneceu. Confira o conteúdo visível e os valores dos campos, não apenas a existência de um `textarea` vazio.
9. Abra todos os arquivos criados na janela atual do VS Code, por exemplo com `code --reuse-window "/caminho/absoluto/data_output/tmd_trfNNNN_transfered.md"`.

## Cuidados

- Faça uma correspondência um-para-um entre os cartões e os arquivos; não agrupe blocos distintos num único arquivo.
- Se o cartão não puder ser identificado ou editado com segurança, não apague conteúdo por tentativa. Preserve a cópia local e informe o bloqueio.
- Se houver falha ao extrair, gravar ou verificar qualquer bloco, não remova nenhum bloco.
- Se os campos estiverem desabilitados ou o Slice exigir aceite de termos, não contorne a restrição; solicite autorização antes de aceitar os termos e prossiga manualmente em uma sessão habilitada.
- Se a execução parar após criar arquivos, confira as cópias existentes e os cartões correspondentes antes de retomar; não execute novamente a extração às cegas e não crie duplicatas.
- Não use `scripts/remove_source_blocks.py` para transferências: ele não valida as cópias.
- Não apague cartões ou altere conteúdo que não tenha sido copiado e validado.
