# Estrutura da Skill: Transfer-Board-Blocks

## 📁 Organização de Pastas

```
aix-transfer-from-board/
├── SKILL.md                    # Documentação oficial da skill (na raiz)
├── README_ESTRUTURA.md         # Este arquivo
│
├── docs/                       # Documentação completa
│   ├── README.md               # Guia técnico e configuração
│   ├── IMPLEMENTACAO.md        # Detalhes de implementação
│   └── INDEX.md                # Índice rápido de referência
│
├── scripts/                    # Código-fonte e automação
│   ├── transfer_from_board.py  # Script principal (orquestrador)
│   ├── extract_source_blocks.py       # Extração isolada de blocos
│   ├── remove_source_blocks.py        # Remoção isolada de blocos
│   ├── inspect_source_board.py        # Inspeção e debug de boards
│   └── run_transfer_from_board.sh                  # Wrapper bash para executar
│
└── templates/
    └── configs/
        └── transfer-from-board.config.json    # Exemplo anonimizado; não é usado
```

A configuração ativa e o estado de sessão ficam em `configs/` na raiz do projeto. Todo o conteúdo dessa pasta é local e está ignorado pelo `.gitignore`.

## 🚀 Como Usar

### Método 1: Executar o script diretamente

```bash
python3.11 scripts/transfer_from_board.py
```

### Método 2: Usar o wrapper bash

```bash
./scripts/run_transfer_from_board.sh
```

### Método 3: Com arquivo de configuração

```bash
python3.11 scripts/transfer_from_board.py /caminho/para/outro-arquivo.json
```

Sem argumento, o script lê `configs/transfer-from-board.config.json` na raiz do projeto. O exemplo em `templates/configs/` é apenas para consulta.

## 📚 Documentação

- **SKILL.md**: Manual de uso da skill (procedimento manual + automático)
- **docs/README.md**: Guia técnico completo com todas as opções
- **docs/IMPLEMENTACAO.md**: Detalhes arquiteturais e decisões técnicas
- **docs/INDEX.md**: Índice rápido e comandos de referência

## ⚙️ Configuração

Ver `configs/transfer-from-board.config.json` na raiz do projeto para os quadros configurados:

- Múltiplos quadros Slice
- Ativação/desativação individual por meio de `enabled`
- `output.library_path`, quando informado, deve apontar para `data_output/` na raiz do projeto

## 🔧 Arquivos de Scripts

| Arquivo | Propósito | Uso |
|---------|-----------|-----|
| `transfer_from_board.py` | Orquestrador principal | `python3.11 scripts/transfer_from_board.py` |
| `extract_source_blocks.py` | Extração isolada | Lê os quadros habilitados na configuração ativa |
| `remove_source_blocks.py` | Ferramenta legada | Não usar para transferências |
| `inspect_source_board.py` | Debug e inspeção | `python3.11 scripts/inspect_source_board.py <board-url>` |
| `run_transfer_from_board.sh` | Wrapper bash | `./scripts/run_transfer_from_board.sh` |

## 📝 Notas Técnicas

- O script principal foi movido para `scripts/` e ajustado para localizar `data_output/` corretamente
- O script localiza a raiz do projeto a partir da pasta da skill
- A pasta `templates/configs/` contém apenas exemplos anonimizados
- Mantém apenas `SKILL.md` na raiz conforme solicitado

## 🔄 Próximas Fases

Veja `docs/IMPLEMENTACAO.md` para plano de evolução:

- **Phase 2**: Interface gráfica VS Code, Webhooks
- **Phase 3**: API REST, sincronização bidirecional
- **Phase 4**: Análise de conteúdo, integrações externas
