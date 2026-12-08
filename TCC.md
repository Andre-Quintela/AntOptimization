# TCC — Acompanhamento

Registro do que já foi feito no documento do TCC, das decisões tomadas e do que ainda falta.

## Documento

- **Arquivo:** [docs/TCC_AntRoute_Artigo.docx](docs/TCC_AntRoute_Artigo.docx)
- **Formato:** artigo científico FAESA (ABNT NBR 6022)
- **Tamanho atual:** 30 páginas, das quais **25 vêm até as Referências — dentro do teto da FAESA (15 a 25)**. Os três apêndices vêm depois das Referências e, pela regra, não contam.
- **Título proposto:** *Otimização do caixeiro-viajante por colônia de formigas sobre malha viária real: aplicação web, comparação entre algoritmos e recomendação de hiperparâmetros*
  - Alterado em 10/11/2026. O anterior (*Otimização de rotas por colônia de formigas: desenvolvimento de uma aplicação web para o problema do caixeiro-viajante e comparação com outras heurísticas*) não mencionava hiperparâmetros nem a malha viária real, e chamava o Algoritmo Genético de heurística. **Ainda precisa do aval do orientador.**
- **Materiais de referência:** [TCC Examples/](TCC%20Examples/) (esquema de formatação, Guia FAESA 2024 e o TCC de exemplo de 2022)

## Como regenerar o documento

Os scripts estão em [docs/tools/](docs/tools/):

| Arquivo | Função |
|---|---|
| [build_tcc.js](docs/tools/build_tcc.js) | Gera o `.docx` com docx-js. **Todo o texto do artigo está aqui.** |
| [figs.py](docs/tools/figs.py) | Desenha os diagramas com Pillow: `fig_arquitetura.png`, `fig_aco.png` e `fig_dataset.png` |
| [fig_sens.py](docs/tools/fig_sens.py) | Gera `fig_beta_rho.png` (Figura 8, mapa de calor β × ρ) a partir de `datasets/vitoria-es/runs.csv`. Sem o CSV, apenas avisa e mantém a figura existente |
| [fig_conv.py](docs/tools/fig_conv.py) | Gera `fig_convergencia.png` (Figura 7) a partir de `datasets/comparacao/convergence.csv` |

As Figuras 4, 5 e 6 são capturas de tela manuais (`fig_tela_mapa.png`, `fig_tela_visual.png`,
`fig_tela_comparacao.png`), feitas com a aplicação rodando localmente e os 8 pontos de Vitória
importados por CSV. Para refazê-las: subir `dotnet run --project AntOptimization.Server` e
`npm start`, importar o CSV, otimizar, capturar; a Figura 5 precisa ser capturada ~1 s após iniciar
o modo visual.
| [gerar.ps1](docs/tools/gerar.ps1) | Executa tudo: instala o `docx` se necessário, gera as figuras e o `.docx` e, com `-Pdf`, exporta o PDF pelo Word |
| [render.py](docs/tools/render.py) | Converte o PDF em PNGs, uma imagem por página, para conferência visual (requer `pip install pymupdf`) |

```powershell
cd docs\tools
.\gerar.ps1          # figuras + docs\TCC_AntRoute_Artigo.docx
.\gerar.ps1 -Pdf     # também gera docs\TCC_AntRoute_Artigo.pdf (precisa do Word instalado)
node build_tcc.js C:\caminho\teste.docx   # gera em outro lugar, sem sobrescrever
```

Requisitos: Node.js, Python com Pillow e, para o PDF, o Microsoft Word.

> ⚠️ **Atenção:** o `gerar.ps1` **sobrescreve** `docs/TCC_AntRoute_Artigo.docx`. Escolha um dos dois fluxos de trabalho:
> - **Editar o `build_tcc.js`** e regenerar o documento. É o melhor fluxo para mudanças grandes de estrutura e garante que a formatação continue padronizada.
> - **Editar direto no Word.** Depois que você fizer isso, **não regenere** o documento, ou as alterações serão perdidas. Se precisar regenerar mesmo assim, gere em outro caminho, como mostra o último comando acima.
>
> Para escrever no `build_tcc.js`: `**negrito**`, `~itálico~` e `[[MARCADOR]]`, que sai destacado em amarelo. As funções `P`, `H1`, `H2`, `Eq`, `Figure`, `FigurePlaceholder` e `Grid` (quadros e tabelas) numeram figuras, quadros, tabelas e equações automaticamente.

## Decisões tomadas

| Decisão | Escolha | Motivo |
|---|---|---|
| Norma de formatação | **Guia FAESA 2024** | Os dois guias divergem. O Guia 2024 é o mais recente. |
| Foco do artigo | ACO + comparação dos 4 algoritmos + módulo de dataset | O dataset é a contribuição acadêmica e a base para os trabalhos futuros (ML). |
| Resultados | Sensibilidade concluída; comparação pendente | O experimento de sensibilidade (330 instâncias, 320.760 execuções) foi executado em 09/11/2026. A comparação entre os quatro algoritmos ainda não. |
| Autores e orientador | Marcadores para preencher | — |

Regras do Guia 2024 que o documento segue:

- **Página e fonte:** Arial 12, cor preta, A4.
- **Margens:** superior e esquerda de 3 cm, inferior e direita de 2 cm.
- **Texto:** espaçamento simples, justificado, sem recuo e com uma linha em branco entre os parágrafos.
- **Títulos do artigo:** em português, 14 pt, negrito e maiúsculas; em inglês, igual, mas também em itálico.
- **Autores:** dados (curso, instituição e e-mail) em nota de rodapé de 10 pt, com uma linha "Orcid:" abaixo de cada nome.
- **Seções:** numeradas (`1 INTRODUÇÃO`, `2.1 SUBSEÇÃO`). Cada seção principal começa em página nova. REFERÊNCIAS e APÊNDICE ficam centralizados e sem número.
- **Ilustrações:** título acima em 11 pt, com o formato "Figura N – …"; fonte abaixo em 10 pt. Tabelas sem linhas verticais (padrão IBGE). Quadros fechados.
- **Paginação:** Arial 10, no canto superior direito.
- **Resumo:** de 100 a 250 palavras, sem primeira pessoa. Abstract todo em itálico.

## Estrutura do artigo

1. **Introdução:** contexto, perguntas de pesquisa, objetivo geral, cinco objetivos específicos, justificativa e organização do texto.
2. **Revisão da literatura:**
   - Problema do caixeiro-viajante (caminho aberto, matriz assimétrica)
   - Métodos exatos (força bruta e Held-Karp)
   - Vizinho Mais Próximo e 2-Opt
   - Algoritmo Genético
   - Colônia de formigas (Ant System, com as equações)
   - Ajuste de hiperparâmetros e meta-aprendizado
   - Roteamento com OSRM e distância de Haversine
3. **Metodologia:**
   - Tipo de pesquisa
   - Arquitetura (Figura 1)
   - Matriz de distâncias
   - Algoritmos (Figura 2, Quadro 2)
   - Interface
   - Módulo de dataset (Figura 3, Quadros 3 e 4)
   - Protocolo experimental
   - Testes e CI/CD
4. **Resultados e discussão:** telas da aplicação, comparação entre algoritmos (Tabela 1), convergência, sensibilidade a hiperparâmetros (Tabela 2) e limitações.
5. **Considerações finais:** retomada dos objetivos e trabalhos futuros.

Depois vêm as **Referências** (27 obras) e o **Apêndice A** (endpoints da API).

A Metodologia descreve o que está **implementado no código**:

- **ACO:** Ant System clássico.
  - Feromônio inicial τ₀ = 1, heurística η = 1/d e escolha por roleta.
  - Evaporação global seguida de depósito Q/L (Q = 1) por todas as formigas.
  - Sem elitismo.
- **2-Opt:** parte da rota do Vizinho Mais Próximo e usa *first improvement*, com ganho **exato** (a inversão do segmento também troca o sentido das arestas internas, que mudam de custo em matriz assimétrica) e distância final recalculada a partir da rota.
- **Algoritmo Genético:** seleção por torneio (k = 5), cruzamento OX e mutação por troca (*swap*). Não tem elitismo nem semente fixa.
- **Métodos exatos:** força bruta até 10 pontos e Held-Karp até 15, com limite de 60 s.
- **Dataset:**
  - 23 características por instância.
  - Grade de 324 configurações: α {0,5; 1; 2} × β {1; 2; 5} × m {10; 20; 40} × ρ {0,1; 0,3; 0,5; 0,7} × iterações {50; 100; 200}.
  - Sementes geradas com FNV-1a.
  - Uma tarefa cobre **vários tamanhos de instância** (lista de `pointCounts` × instâncias por tamanho).
  - Invariante verificado antes de salvar: NN e 2-Opt nunca podem ficar abaixo do ótimo exato; se ficarem, a instância falha.

> Se algum desses comportamentos mudar no código, atualize a seção 3 do artigo.

## Pendências

No Word, os trechos pendentes estão **destacados em amarelo**.

### Coerência do texto
- [x] **Introdução alinhada ao resultado (10/11/2026).** A hipótese passou a ser declarada
      explicitamente após o teorema de Wolpert e Macready; a terceira questão de pesquisa pergunta
      se a recomendação por instância melhora o desempenho (antes perguntava só como gerar os
      dados); o objetivo geral e um sexto objetivo específico incluem treinar e avaliar o modelo;
      o parágrafo de relevância deixou de tratar o modelo como trabalho futuro. A seção 4.6 ganhou
      a confrontação com o No Free Lunch e as Considerações Finais respondem à hipótese como
      hipótese. Custo: ~1 página.
- [x] **Título reescrito (10/11/2026)** para incluir malha viária real e recomendação de
      hiperparâmetros e para trocar "outras heurísticas" por "algoritmos" (o AG é metaheurística).
      Versão em inglês atualizada junto. Falta só o aval do orientador.

### Identificação
- [ ] Nomes completos dos autores e do orientador e Orcid de cada um
- [ ] Curso, e-mails e titulação do orientador (nas notas de rodapé)
- [ ] Confirmar o título com o orientador

### Experimentos (seção 3.7)
- [x] **Sensibilidade aos hiperparâmetros — executado em 09/11/2026.** 6 tarefas, 3 escalas da Grande
      Vitória (ES), n de 5 a 15, 330 instâncias, OSRM, grade de 324 configurações × 3 repetições =
      **320.760 execuções**, todas com ótimo exato. Dados em [datasets/vitoria-es/](datasets/vitoria-es/).
- [x] Hardware informado no texto: AMD Ryzen 5 5500 (6C/12T), 16 GB, Windows 11 Pro, .NET 10, Release.
- [x] **Comparação entre algoritmos — reexecutado em 09/11/2026 com a ACO ajustada.** 10 instâncias
      para cada tamanho de 10, 15, 30 e 50 pontos na Grande Vitória, OSRM, 10 repetições dos métodos
      estocásticos = 40 instâncias e **1.280 execuções**. Semente mestra 20251109. Dados em
      [datasets/comparacao/](datasets/comparacao/).
  - Resultado: a ACO padrão vence nos quatro tamanhos (gap de 0,03% a 3,29%) e tem a menor distância
    média em 23 das 40 instâncias; o 2-Opt fica em 0,40%–5,68% a um custo desprezível; o Vizinho
    Mais Próximo em 8,26%–12,24%; o AG degrada de 0,64% (n=10) a 41,46% (n=50).
  - A **ACO ajustada** ganha até 15 pontos (0,00% e 0,74%) e perde acima disso (6,29% e 13,49%).
  - Em 30 e 50 pontos o gap é relativo ao melhor dos **cinco**, por estarem acima do limite do
    solver exato (15 pontos) — está dito na nota da Tabela 1. Incluir a ACO ajustada mudou essa
    referência, então os gaps desses dois tamanhos foram recalculados.

### Resultados (seção 4)
- [x] Figura 4: tela do mapa com a rota otimizada (8 pontos em Vitória, 23,53 km)
- [x] Figura 5: modo visual em uma iteração intermediária (iteração 155/200) — **recapturada**
      depois que o padrão da aplicação mudou
- [x] Figura 6: dashboard de comparação para o mesmo exemplo — **recapturada** pelo mesmo motivo
- [x] Figura 7: convergência da ACO por tamanho de instância — `fig_conv.py`, a partir do
      `convergence.csv` do benchmark
- [x] Figura 8: mapa de calor do gap médio por β × ρ — `fig_sens.py`, a partir do `runs.csv`
- [x] Tabela 1 (comparação entre algoritmos), Tabela 2 (gap por número de pontos) e Tabela 3
      (as 10 melhores configurações)
- [x] Seções 4.2, 4.3, 4.4, **4.5 (nova — recomendação de hiperparâmetros)** e 4.6 escritas com os
      números reais; Tabela 4 (políticas de escolha) acrescentada
- [x] Parágrafo de 4.1 preenchido com o exemplo das capturas (ilha de Vitória, 8 pontos, 23,53 km,
      24 ms; na comparação, ACO/2-Opt/AG empatam e o Vizinho Mais Próximo fica 5,61% acima)

### Resumo, conclusão e revisão final
- [x] Resumo e Abstract reescritos (247 palavras cada — o limite FAESA é 250, não há folga)
- [x] Conclusões sobre a comparação e sobre a sensibilidade nas Considerações Finais
- [x] **Referências conferidas uma a uma (10/11/2026)**, contra registros das editoras, DOI, dblp
      e catálogos de bibliotecas. 24 das 27 estavam corretas. Correções aplicadas:
  - **Davis (1985)**: local das atas do IJCAI-85 era San Francisco → **Los Altos** (a Morgan
    Kaufmann só se mudou para San Francisco depois; a referência de Birattari, de 2002, está certa
    com San Francisco).
  - **Smith-Miles (2008)**: acrescentado `art. 6` — a ACM Computing Surveys numera artigos, e a
    paginação real é 6:1-6:25.
  - **WHATWG**: data de acesso preenchida (10 nov. 2026). Conferido que o padrão foi atualizado em
    9/11/2026, então o ano 2026 está certo.
  - **MAX–MIN**: travessão (U+2013) no corpo do texto, como no título publicado; antes estava hífen.
  - Caso curioso: o índice oficial do IJCAI diz que Davis vai até a página 163, mas o PDF
    digitalizado tem três páginas e a última traz "164 L. Davis". O índice é que está errado; nossa
    paginação 162-164 está certa.
- [ ] Opcional: refazer as equações no editor de equações do Word
- [ ] Revisão final do orientador

### ✅ Orçamento de páginas — resolvido (10/11/2026)

**25 páginas até as Referências**, exatamente no teto. O esquema de formatação da FAESA diz:
*"O artigo deverá conter no Mínimo 15 e no Máximo 25 páginas até referências."*

Como se chegou lá, de 30 para 25:

| Corte | Ganho |
|---|---|
| **Tabela 1 compactada**: 20 linhas → 5, com os tamanhos em colunas e "gap / tempo" por célula. Sem perda de informação: a nota dá as distâncias de referência e a distância de cada algoritmo é recuperável pela Equação 7 | ~1 pág. |
| **Quadros de referência movidos para apêndices** (Tecnologias → Apêndice A; Características → Apêndice B; Endpoints → Apêndice C). O apêndice vem depois das Referências e não conta | ~1 pág. |
| **Fluxogramas das Figuras 2 e 3 reorganizados em duas colunas**: de 12,3 cm e 13,7 cm de altura para 3,9 cm e 3,5 cm, com a fonte aumentada na mesma proporção da tela para manter o tamanho impresso | ~1 pág. |
| **Tabela 3**: 10 melhores configurações → 5, mais a padrão e a pior (que antes só apareciam no texto) | ~0,3 pág. |
| **Compressão de prosa** em 2.1–2.5, 3.4–3.7, 4.1–4.6 e nas Considerações Finais: ~3.800 caracteres, sem remover argumento, número ou citação | ~1,4 pág. |
| **Figuras de 470 para 420 px** de largura | ~0,3 pág. |

**Não serviu como corte:** o Apêndice A original (endpoints) já vinha depois das Referências, então
removê-lo não economizaria nada do que precisava ser economizado.

**Regra verificada e descartada:** o guia da FAESA diz que "os títulos das seções primárias devem
começar na parte superior da página". No TCC de exemplo aprovado isso **não** é seguido
(METODOLOGIA na linha 16 de 29 da página 3; CONCLUSÃO na linha 14 de 20 da página 21) — a regra vem
da norma de monografias e não é aplicada ao formato artigo. Mantido o fluxo contínuo; aplicá-la
acrescentaria 2 a 3 páginas.

**Se precisar cortar mais** em alguma revisão futura: a seção 2 ainda é a parte menos original, a
Figura 5 (modo visual) é a que menos comunica — as linhas das formigas são tênues no tamanho
impresso — e a seção 4.3 pode perder o parágrafo sobre as instâncias do experimento de
sensibilidade.

## Experimento de comparação

Executor: **[AntOptimization.Benchmark](AntOptimization.Benchmark/)** (console, versionado).

```bash
dotnet run -c Release --project AntOptimization.Benchmark -- --out datasets/comparacao
```

Roda os cinco procedimentos — ACO padrão, **ACO ajustada**, Vizinho Mais Próximo, 2-Opt e
Algoritmo Genético — sobre as mesmas instâncias e a mesma matriz, mede o tempo de parede e
grava `runs.csv`, `instances.csv`, `summary.csv`, `convergence.csv` e `metadata.json` em
`datasets/comparacao/` (também fora do versionamento). Pontos, sementes do ACO e do AG derivam todos
da semente mestra, então uma nova execução reproduz os mesmos números — para isso o
`GeneticAlgorithmEngine` passou a aceitar **semente opcional** (sem semente na aplicação interativa,
com semente nos experimentos).

## Conjunto de dados gerado

[datasets/vitoria-es/](datasets/vitoria-es/) — **não versionado** (265 MB, `/datasets/` está no
`.gitignore`), mas reproduzível pelas sementes mestras registradas no `metadata.json`.

| Arquivo | Conteúdo |
|---|---|
| `runs.csv` | 320.760 linhas, 51 colunas — tabela principal de treino |
| `instances.csv` | 330 instâncias, com coordenadas, matriz e tour ótimo |
| `configs_summary.csv` | 106.920 linhas por (instância, configuração) |
| `metadata.json` | região, sementes e grade de cada uma das 6 tarefas |
| `README.md` | esquema, receita de treino e vieses conhecidos |

Validação: 330/330 instâncias concluídas, nenhuma execução com falha e nenhum valor de NN, 2-Opt ou
ACO abaixo do ótimo exato.

Números que entraram no artigo: gap médio 1,456%, mediana 0%, p90 4,596%, máximo 55,277%; 67,6% das
execuções atingem o ótimo; taxa de acerto cai de 99,9% (n=5) para 20,9% (n=15); melhor configuração
0,566% contra 7,053% da pior; a configuração padrão da aplicação é a 139ª de 324.

> ⚠️ **Cuidado ao usar o conjunto para classificação.** Os empates no gap mínimo são maciços (mediana
> de 324 configurações empatadas em n=5 e 13 em n=15; só 16 das 330 instâncias têm vencedora única).
> O `argmin` por instância escolhe pela ordem das linhas, não pelo mérito. A formulação correta é
> regredir o `gap_percent` a partir de features + hiperparâmetros.

## Modelo de recomendação de hiperparâmetros (seção 4.5)

Script: **[docs/tools/train_model.py](docs/tools/train_model.py)** (precisa de `pandas` e
`scikit-learn`). Lê `datasets/vitoria-es/runs.csv`, agrega as 3 repetições por
(instância, configuração) e grava em `datasets/modelo/`: `aggregated.csv` (cache),
`metrics.json`, `recommendations.csv` e `per_size.csv`.

**Resultado, em uma linha: a recomendação por instância NÃO supera uma única configuração global.**

| Política | Gap | Margem recuperada | Tempo |
|---|---|---|---|
| Configuração padrão (α=1, β=2, m=20, ρ=0,5, 100 it.) | 1,045% | — | 7,6 ms |
| Recomendação por instância (floresta aleatória) | 0,582% | 80,2% | 32,9 ms |
| Configuração global (α=0,5, β=2, m=40, ρ=0,3, 200 it.) | **0,579%** | **80,8%** | 33,9 ms |
| Oráculo | 0,468% | 100% | — |

Diferem em 32 de 330 instâncias (18 a favor do modelo, 14 contra), Wilcoxon **p = 0,98**.

Por que: o Spearman dentro da instância é +0,54 (+0,67 em n ≥ 10), ou seja, o modelo **ordena** bem
— mas o sinal é o componente *geral*, que a configuração global já codifica. Centrar o alvo na média
da instância piora (74,7% → 69,7%), o que confirma o diagnóstico. Além disso, n = 5 a 7 (90
instâncias) têm gap zero em todas as configurações: não há margem.

**Armadilhas que já foram corrigidas aqui — não refazer:**
- Não alimentar o modelo com `optimal_distance_m`, `nearest_neighbor_gap_percent` nem
  `two_opt_gap_percent`: vazam o ótimo, que não existe na hora da predição.
- A melhor configuração global tem de ser escolhida **só com o treino** de cada partição.
- Restringir as candidatas às k melhores parecia ganhar com k = 3; o ganho sumiu na validação
  aninhada. Era seleção de hiperparâmetro sobre o teste.
- Não medir tempo de execução com outra coisa rodando: a primeira medição do benchmark saiu com o
  dobro do tempo porque o treino do modelo ocupava as 12 threads.

### A configuração ajustada não extrapola

| n | ACO padrão | ACO ajustada |
|---|---|---|
| 10 | 0,03% | **0,00%** |
| 15 | 2,22% | **0,74%** |
| 30 | **3,29%** | 6,29% |
| 50 | **2,69%** | 13,49% |

Por isso `ACOParameters.ForInstanceSize(n)` usa a ajustada só até 15 pontos (`TunedMaxPoints`). O
limiar é a borda da faixa medida, não um cruzamento estimado — não há tamanhos entre 15 e 30 no
experimento.

### Na aplicação
- `GET /api/routes/aco-presets` devolve as duas configurações com a procedência de cada uma.
- `OptimizationRequest.AcoParameters` (opcional) sobrepõe a escolha automática; o controlador valida.
- Painel "Parâmetros da ACO" na tela do mapa: Automático / Ajustada / Literatura / Manual, com aviso
  quando a ajustada é usada acima de 15 pontos.

## Histórico

| Data | O que foi feito |
|---|---|
| 28/10/2026 | Leitura dos guias FAESA e do TCC de exemplo. Primeira versão completa do artigo gerada em `docs/`, com os três diagramas (arquitetura, fluxo do ACO e pipeline do dataset). Resultados ficaram pendentes. |
| 28/10/2026 | Scripts geradores salvos em `docs/tools/` (`build_tcc.js`, `figs.py`, `gerar.ps1` e `render.py`) e testados a partir do repositório. |
| 09/11/2026 | Módulo de dataset passou a aceitar **vários tamanhos de instância por tarefa**. Corrigido o cálculo do ganho do 2-Opt em matrizes assimétricas (que havia corrompido uma primeira geração) e acrescentado o invariante NN/2-Opt ≥ ótimo. Conjunto de dados de Vitória gerado e validado. |
| 09/11/2026 | Artigo atualizado: seções 3.4, 3.6, 3.7 e 3.8 revisadas; seções 4.3, 4.4 e 4.5 escritas com os dados reais; Tabelas 2 e 3 e Figura 8 preenchidas; Resumo, Abstract e Considerações Finais parcialmente completados. |
| 09/11/2026 | Criado o `AntOptimization.Benchmark` e executado o experimento de comparação (40 instâncias, 880 execuções). Tabela 1, seções 4.2 e 4.3, Figura 7, Resumo, Abstract e conclusões completados. `GeneticAlgorithmEngine` ganhou semente opcional (107 testes). |
| 09/11/2026 | Capturas de tela das Figuras 4, 5 e 6 e parágrafo de 4.1. Restam a identificação dos autores, a conferência das referências e o corte de uma página. |
| 09/11/2026 | Treinado o modelo substituto de recomendação de hiperparâmetros (`docs/tools/train_model.py`). **Resultado negativo para a predição por instância**, que empata com uma única configuração global (p = 0,98). Nova seção 4.5, Tabela 4, Resumo, Abstract, limitações e conclusões reescritos. Benchmark ganhou a ACO ajustada (1.280 execuções) e revelou que a configuração ajustada **não extrapola** acima de 15 pontos. Aplicação passou a escolher a configuração pelo tamanho da instância, com endpoint de presets e painel de parâmetros na tela do mapa. Figuras 5 e 6 recapturadas. 128 testes no back-end e 185 no front-end. |
| 10/11/2026 | Introdução alinhada ao resultado: hipótese declarada, terceira questão de pesquisa reformulada, objetivo geral e sexto objetivo específico incluindo o modelo, parágrafo de relevância corrigido. Seção 4.6 confronta o resultado com o No Free Lunch; Considerações Finais respondem à hipótese. Documento foi a 30 páginas antes das Referências. |
| 10/11/2026 | Título reescrito (inclui malha viária real e recomendação de hiperparâmetros; "outras heurísticas" → "algoritmos"). Orçamento de páginas resolvido: de 30 para **25 até as Referências**, por compactação da Tabela 1 e da Tabela 3, migração de dois quadros de referência para apêndices, reorganização dos fluxogramas em duas colunas e compressão de prosa. Corrigida a seção 4.1, que dizia "parâmetros padrão" quando a aplicação usa a configuração ajustada em 8 pontos. |
| 10/11/2026 | Referências conferidas uma a uma contra as fontes. Três correções: local do Davis (1985) para Los Altos, número de artigo em Smith-Miles (2008) e data de acesso da WHATWG. Travessão do MAX–MIN uniformizado. |
