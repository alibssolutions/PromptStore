# Transfer From Board - Índice Rápido

## 🚀 Início Rápido

**Para usar a skill, execute:**
```bash
python3.11 scripts/transfer_from_board.py
```

O script lê `configs/transfer-from-board.config.json` na raiz do projeto por padrão. Assim, ao invocar a skill, não é necessário passar as URLs no chat. `templates/configs/transfer-from-board.config.json` é somente um exemplo anonimizado, nunca uma fonte de dados.

## 📁 Estrutura de Arquivos

| Arquivo | Tamanho | Descrição | Executável |
|---------|---------|-----------|-----------|
| **transfer_from_board.py** | 13 KB | Script principal - Automação completa | ✅ |
| run_transfer_from_board.sh | 406 B | Wrapper bash | ✅ |
| SKILL.md | 3.8 KB | Documentação da skill | ❌ |
| README.md | 4.1 KB | Guia técnico e configuração | ❌ |
| IMPLEMENTACAO.md | 4.4 KB | Detalhes de implementação | ❌ |
| extract_source_blocks.py | 3.6 KB | Extração isolada (auxiliar) | ✅ |
| remove_source_blocks.py | 4.5 KB | Remoção isolada (auxiliar) | ✅ |
| inspect_source_board.py | 3.9 KB | Debug/inspeção DOM (auxiliar) | ✅ |

## 📚 Documentação

1. **[README.md](README.md)** ⭐ Leia primeiro
   - Guia técnico completo
   - Requisitos e instalação
   - Configuração
   - Troubleshooting

2. **[SKILL.md](SKILL.md)** ⭐ Instruções de uso
   - Como usar a skill
   - Procedimento automatizado
   - Procedimento manual (fallback)

3. **[IMPLEMENTACAO.md](IMPLEMENTACAO.md)** Para developers
   - Detalhes técnicos
   - Arquitetura
   - Melhorias possíveis

## 🎯 Funcionalidades Principais

- ✅ Extração automática de blocos Slice
- ✅ Criação de arquivos Markdown formatados
- ✅ Validação programática
- ✅ Remoção automática (após validação)
- ✅ Abertura em VS Code
- ✅ Contadores sequenciais únicos
- ✅ Relatórios detalhados

## 🔧 Uso

### Uso Básico
```bash
python3.11 scripts/transfer_from_board.py
```

### Com Configuração JSON
```bash
python3.11 scripts/transfer_from_board.py /caminho/para/outro-arquivo.json
```

### Via Wrapper
```bash
./scripts/run_transfer_from_board.sh
```

## 📊 Exemplo de Configuração JSON

```json
{
  "boards": [
    {
      "name": "ExampleBoard",
      "url": "https://example.invalid/#/board/REPLACE_WITH_BOARD_ID",
      "enabled": false
    }
  ]
}
```

## 🐛 Scripts Auxiliares

### extract_source_blocks.py
Extrai blocos dos quadros habilitados em `configs/transfer-from-board.config.json`, sem remover:
```bash
python3.11 scripts/extract_source_blocks.py
```

### remove_source_blocks.py
Ferramenta legada de diagnóstico que remove conteúdo sem validar a cópia. Não use em transferências.

### inspect_source_board.py
Inspeciona estrutura DOM para debug:
```bash
python3.11 scripts/inspect_source_board.py 'URL_DO_QUADRO'
```

## ⚡ Performance

| Operação | Tempo |
|----------|-------|
| 1 bloco | ~2-3 minutos |
| 5 blocos | ~10-15 minutos |
| 10 blocos | ~20-30 minutos |

(Manual levaria 100-150 minutos para 10 blocos)

## 🛠️ Requisitos

- Python 3.11+
- Playwright 1.65.3
- Chromium
- VS Code

## 📞 Troubleshooting

Veja a seção "Troubleshooting" em [README.md](README.md)

## 🔗 Links Rápidos

- [Documentação Técnica](README.md)
- [Como Usar](SKILL.md)
- [Detalhes de Implementação](IMPLEMENTACAO.md)

---

**Última atualização:** Dezembro 2026
**Status:** ✅ Pronto para uso
