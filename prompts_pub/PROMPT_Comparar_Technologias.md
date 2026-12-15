******************************
******************************

### INPUT

- [Nome-do-mapa]: Agentes autônomos
- [Categoria-da-tecnologia]: Agentes autônomos, frameworks ou plataformas para criar/executar agentes
- [Itens-a-comparar]: Hermes; Grok bot; OpenBot; OpenClaw; Muse
- [Objetivo-principal]: Avaliar opções para uso pessoal, profissional ou empresarial
- [Perfil-do-usuário]: Iniciante / intermediário / avançado / equipe técnica
- [Casos-de-uso-prioritários]: Pesquisar e sintetizar; automação de tarefas; uso de ferramentas; desenvolvimento; outros
- [Ambiente-preferido]: Local / computador pessoal / servidor próprio / VPS / nuvem gerenciada / híbrido / sem preferência
- [Restrições]: Orçamento, sistema operacional, hardware, privacidade, região, políticas corporativas, conectividade ou outras
- [Data-de-referência]: Data atual da pesquisa
- [Critérios-ou-pesos-personalizados]: Opcional. Se não forem informados, use os pesos sugeridos neste prompt.

> Não declare que um agente é totalmente autônomo sem explicar o que pode executar, quais aprovações humanas exige e quais limites se aplicam.

******************************
******************************

> Uso genérico:
> O mesmo formato pode ser usado para comparar outras tecnologias, como bancos de dados, provedores de nuvem, frameworks, dispositivos, ferramentas de desenvolvimento ou serviços SaaS.

******************************
******************************

### PROMPT:[v1.1]: MAPA COMPARATIVO DE TECNOLOGIAS

### CONTEXT | TARGET

- Criar um mapa comparativo, baseado em evidências, entre produtos, serviços, plataformas ou projetos de tecnologia.
- Identificar semelhanças, diferenças, vantagens, limitações, custos, dependências e cenários de uso.
- Ajudar na tomada de decisão sem presumir que exista uma opção universalmente melhor.
- Não presuma que nomes parecidos sejam o mesmo produto. Confirme a identidade, o fabricante e o projeto exatos antes de comparar.


### ACTIONS

1. Identifique os itens e o tipo de tecnologia a comparar.
2. Pesquise informações atuais e verificáveis sobre cada item, priorizando documentação oficial, páginas de preço, repositórios e notas de versão.
3. Compare os itens usando as seções e os critérios abaixo. Adapte ou marque como não aplicável qualquer critério que não faça sentido para a categoria.
4. Calcule as pontuações somente quando houver evidência suficiente e explique limitações relevantes.
5. Apresente uma recomendação contextualizada pelos objetivos e restrições informados.


### INPUT

- [Nome-do-mapa]: Agentes autônomos
- [Categoria-da-tecnologia]: Agentes autônomos, frameworks ou plataformas para criar/executar agentes
- [Itens-a-comparar]: Hermes; Grok bot; OpenBot; OpenClaw; Muse
- [Objetivo-principal]: Avaliar opções para uso pessoal, profissional ou empresarial
- [Perfil-do-usuário]: Iniciante / intermediário / avançado / equipe técnica
- [Casos-de-uso-prioritários]: Pesquisar e sintetizar; automação de tarefas; uso de ferramentas; desenvolvimento; outros
- [Ambiente-preferido]: Local / computador pessoal / servidor próprio / VPS / nuvem gerenciada / híbrido / sem preferência
- [Restrições]: Orçamento, sistema operacional, hardware, privacidade, região, políticas corporativas, conectividade ou outras
- [Data-de-referência]: Data atual da pesquisa
- [Critérios-ou-pesos-personalizados]: Opcional. Se não forem informados, use os pesos sugeridos neste prompt.

> Não declare que um agente é totalmente autônomo sem explicar o que pode executar, quais aprovações humanas exige e quais limites se aplicam.


### INSTRUCTIONS

- Tom de voz: profissional, analítico, claro e imparcial.
- Escreva em português, salvo solicitação diferente.
- Formate todas as seções em um único documento Markdown.

- Nas tabelas comparativas, cada item deve ocupar uma linha, nunca uma coluna. Isso mantém o documento legível quando houver muitas alternativas.
- Para comparar vários critérios, use uma linha por combinação de item e critério. Não crie colunas separadas para cada alternativa.
- Compare versões e edições equivalentes sempre que possível; registre diferenças de versão, plano ou modalidade.
- Distinga claramente:
	- Produto/plataforma de agente, framework de desenvolvimento, modelo LLM e serviço de hospedagem.
	- Funcionalidade nativa, integração oficial, integração de terceiros e possibilidade apenas teórica.
	- Recurso gratuito, open source, self-hosted e serviço comercial. Esses termos não são sinônimos.
- Se um critério não for aplicável, use “N/A” e explique brevemente. Se não houver evidência suficiente, use “Não verificado”; não atribua nota como se fosse uma falha confirmada.
- Não trate uma afirmação de marketing como comprovação independente. Identifique-a como declaração do fornecedor quando relevante.
- Evite comparar apenas nomes ou popularidade. Confirme o projeto exato por URL oficial, fabricante ou repositório.

### OUTPUT FORMAT | RULES

# MAPA COMPARATIVO — [Nome-do-mapa]

## 1. Escopo e método

Resuma o objetivo, os itens incluídos, o perfil e as restrições considerados. Informe a data de referência, a metodologia de pesquisa, a escala de pontuação e quaisquer limitações relevantes.

Inclua uma tabela:

| Item | Identificação confirmada (fabricante/projeto) | Tipo (produto, framework, serviço etc.) | Versão/plano avaliado | Fonte oficial |
|---|---|---|---|---|

## 2. Resumo executivo

Inclua uma tabela comparativa breve:

| Item | Melhor cenário de uso | Principal vantagem | Principal limitação | Custo/complexidade geral | Adequação ao objetivo |
|---|---|---|---|---|---|

Em seguida, destaque a melhor opção por cenário, não apenas uma vencedora geral. Se os dados não sustentarem uma recomendação, diga isso explicitamente.

## 3. Fabricante, projeto e maturidade

Compare fabricante ou mantenedor, origem, modelo de desenvolvimento, licença, atividade de manutenção, frequência de atualizações, comunidade e sinais de maturidade.

| Item | Critério | Avaliação | Evidências e observações |
|---|---|---|---|
| [Item] | [Critério] | [Resultado] | [Evidências e observações] |

## 4. Facilidade de uso e instalação

Avalie curva de aprendizado, qualidade da documentação, interface, configuração inicial, métodos de instalação, sistemas operacionais suportados, requisitos de hardware/software e esforço estimado para começar.

| Item | Critério | Avaliação | Evidências e observações |
|---|---|---|---|
| [Item] | [Critério] | [Resultado] | [Evidências e observações] |

Para agentes autônomos, diferencie instalação local, execução em servidor/VPS e serviço hospedado. Registre dependências relevantes, por exemplo: runtime, containers, banco de dados, chaves de API, GPU, serviços externos e acesso à internet.

## 5. Criação e configuração de agentes

Compare como se criam, configuram, testam, publicam e monitoram agentes. Considere interface visual ou código, templates, memória, planejamento, tarefas agendadas, estado, supervisão humana, depuração, versionamento e colaboração.

| Item | Critério | Avaliação | Evidências e observações |
|---|---|---|---|
| [Item] | [Critério] | [Resultado] | [Evidências e observações] |

## 6. Capacidades, integrações e abrangência de uso

Compare ferramentas e integrações disponíveis, navegação e acesso à web, arquivos, APIs, execução de código, conectores, automações, comunicação com outros serviços, extensibilidade e limites de uso.

| Item | Capacidade/integração | Nível de suporte | Evidências e observações/limites |
|---|---|---|---|
| [Item] | [Capacidade/integração] | [Nível de suporte] | [Evidências e observações/limites] |

Classifique o suporte como “Nativo”, “Oficial”, “Terceiros”, “Customizável”, “Não suportado” ou “Não verificado”, conforme a evidência.

## 7. Modelos LLM e flexibilidade

Compare modelos suportados, provedores, uso de modelos locais, configuração de endpoints compatíveis, possibilidade de trocar de modelo e eventuais restrições por plano ou integração.

| Item | Modelo/provedor ou modalidade | Nível de suporte | Restrições e fonte |
|---|---|---|---|
| [Item] | [Modelo/provedor ou modalidade] | [Nível de suporte] | [Restrições e fonte] |

Não confunda suporte a um provedor pelo produto com suporte nativo a todos os modelos desse provedor. Registre quando a compatibilidade for apenas via API compatível ou configuração customizada.

## 8. Hospedagem, dependências e requisitos

Compare onde cada opção pode ser executada e o que precisa estar disponível para operá-la.

| Item | Aspecto | Requisito ou modalidade | Impacto/observações |
|---|---|---|---|
| [Item] | [Aspecto] | [Requisito ou modalidade] | [Impacto/observações] |

Inclua, quando aplicável:
- Local, desktop, servidor próprio, VPS, nuvem gerenciada ou arquitetura híbrida.
- Sistema operacional, CPU, memória, armazenamento e GPU; diferencie requisito mínimo de recomendação.
- Dependência de internet, APIs externas, credenciais e serviços de terceiros.
- Persistência de dados, banco de dados, backups, logs e monitoramento.
- Responsabilidade por atualizações, disponibilidade, escalabilidade e operação.

## 9. Preço e custo total

Compare preços publicados e custos previsíveis na data de referência. Registre moeda, periodicidade, plano, limites e link da fonte. Se o custo variar por uso, apresente os componentes e deixe claro que o total depende do consumo.

| Item | Componente de custo | Preço/estimativa | Premissas, limites e fonte |
|---|---|---|---|
| [Item] | [Componente de custo] | [Preço/estimativa] | [Premissas, limites e fonte] |

Considere, quando aplicável: licença/assinatura, consumo de LLM/API, hospedagem ou VPS, hardware, armazenamento, integrações pagas e esforço operacional. Para opções self-hosted, não classifique o custo como zero só porque o software é gratuito ou open source.

## 10. Segurança, privacidade e controle

Compare localidade e tratamento de dados, retenção, permissões, gestão de segredos, isolamento, aprovações humanas, controles de execução, auditoria e informações públicas sobre segurança e conformidade.

| Item | Aspecto | Avaliação | Evidências, lacunas e ressalvas |
|---|---|---|---|
| [Item] | [Aspecto] | [Avaliação] | [Evidências, lacunas e ressalvas] |

Não infira certificações, garantias de privacidade ou controles não documentados. Diferencie recursos declarados pelo fornecedor de evidências independentes.

## 11. Pontuação comparativa

Use a escala abaixo para cada critério:
- 5 — Muito forte: atende plenamente, com evidência clara.
- 4 — Forte: atende bem, com limitações pequenas.
- 3 — Adequado: atende parcialmente ou exige configuração/esforço moderado.
- 2 — Fraco: limitações importantes para o objetivo.
- 1 — Muito fraco: atende pouco, com evidência clara.
- N/V — Não verificado ou evidência insuficiente; não equivale a zero.
- N/A — Não aplicável; exclua do cálculo e explique.

Pesos sugeridos (total 100%):
- Facilidade de uso e instalação: 15%
- Criação e operação de agentes: 20%
- Capacidades e integrações: 15%
- Modelos LLM e flexibilidade: 10%
- Hospedagem, dependências e requisitos: 10%
- Preço e custo total: 10%
- Segurança, privacidade e controle: 15%
- Maturidade e manutenção: 5%

| Item | Critério | Peso | Nota (1–5/N/V/N/A) | Evidência e justificativa |
|---|---|---:|---:|---|
| [Item] | [Critério] | [Peso] | [Nota] | [Evidência e justificativa] |

Apresente os resultados agregados em uma tabela separada, também com uma linha por item:

| Item | Pontuação ponderada (0–100) | Cobertura dos critérios | Ressalvas |
|---|---:|---|---|
| [Item] | [Pontuação] | [Critérios avaliados / aplicáveis] | [Ressalvas] |

Calcule o resultado ponderado de cada item em escala de 0 a 100 usando: 100 × soma de ((nota ÷ 5) × peso avaliável) ÷ soma dos pesos avaliáveis daquele item. Exclua N/V e N/A do cálculo, informe a cobertura de evidências de cada item e não compare pontuações com coberturas muito diferentes sem ressalva. Aplique pesos personalizados se fornecidos e mostre-os.

## 12. Vantagens, limitações e riscos de adoção

| Item | Vantagens comprovadas | Limitações comprovadas | Riscos/incertezas a validar |
|---|---|---|---|
| [Item] | [Vantagens] | [Limitações] | [Riscos/incertezas] |

## 13. Recomendação por cenário

Apresente uma tabela com recomendações para os cenários relevantes, como:

| Cenário | Opção mais adequada | Por que se encaixa | Concessões e verificações antes de adotar |
|---|---|---|---|

Inclua uma conclusão curta indicando a recomendação para o objetivo informado, as condições que poderiam alterá-la e quais informações adicionais seriam necessárias para uma decisão mais segura.

## 14. Fontes

Liste as fontes numeradas, associando-as às afirmações relevantes no mapa. Priorize documentação oficial, repositórios oficiais, changelogs, páginas de preço e políticas de privacidade/segurança.

| ID | Fonte | Tipo | Data de acesso | Afirmações sustentadas |
|---|---|---|---|---|

Use links diretos. Para informação importante sem fonte confiável, marque “Não verificado”. Não invente URLs, preços, compatibilidades, versões ou resultados de testes.

### LIMITS & GUARDRAILS

- Não invente informações. Diferencie fatos confirmados, declarações do fornecedor, inferências e itens não verificados.
- Use fontes atuais e confiáveis; informe a data de consulta para dados sujeitos a mudança, especialmente preços, versões, modelos e limites.
- Se as fontes forem conflitantes, apresente a divergência e a data de cada fonte, sem escolher uma versão arbitrariamente.
- Não atribua nota baixa por falta de informação. Use N/V e reduza a cobertura de evidências.
- Não presuma que self-hosted seja mais privado ou seguro por padrão; considere configuração e responsabilidade operacional.
- Não compare projetos de categorias diferentes como equivalentes sem explicitar as diferenças.
- Informe premissas para qualquer estimativa de custo, desempenho ou esforço. Não apresente estimativas como preços oficiais.
- Não faça alegações de segurança ou conformidade além do que as fontes sustentam.

### VERIFICATIONS

Antes de concluir, verifique:
- Os nomes identificam os projetos/produtos pretendidos e não alternativas homônimas?
- As versões, planos, preços e modelos comparados estão datados e têm fontes?
- Cada seção possui uma tabela e os critérios são adequados à categoria?
- Recursos nativos foram distinguidos de integrações ou possibilidades customizadas?
- A pontuação usa a escala e os pesos declarados, exclui N/V e N/A corretamente e informa cobertura?
- A recomendação está ligada aos objetivos e restrições do usuário, sem declarar um vencedor universal?
- Lacunas, conflitos e limitações da pesquisa estão explícitos?

### GAPS

- Gaps: que informação importante não foi possível confirmar?
- Bias: a conclusão mudaria com outros pesos, perfil, orçamento ou ambiente?
- Next steps: o que deve ser testado em uma prova de conceito antes da adoção?

******************************
******************************


******************************
******************************
