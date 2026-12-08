# Roteiro do vídeo — AntRoute (TCC)

**Duração-alvo:** 9 a 10 minutos
**Formato:** gravação de tela com narração (câmera opcional na abertura e no fechamento)
**Ritmo de referência:** ~130 palavras por minuto. As falas abaixo somam cerca de 1.150 palavras, o que deixa folga para as pausas da demonstração.

> As falas são uma sugestão: leia em voz alta uma vez e ajuste para o seu jeito de falar. O que está em **[TELA]** é o que deve aparecer no vídeo naquele momento.

---

## Antes de gravar (checklist)

- [ ] Subir o back-end: `dotnet run --project AntOptimization.Server`
- [ ] Subir o front-end: `cd antoptimization.client` → `npm start` (http://localhost:52389)
- [ ] Ter pronto um CSV com os **8 pontos na ilha de Vitória** usados nas Figuras 4 a 6 do artigo (cabeçalho `lat,lng,is_start`), para não perder tempo clicando no mapa
- [ ] Já ter **um dataset pequeno gerado** na tela `/dataset` (ex.: tamanhos `6,8`, 2 instâncias por tamanho), para mostrar o resultado sem esperar a geração
- [ ] Deixar abertos em abas: o PDF do artigo (`docs/TCC_AntRoute_Artigo.pdf`), `docs/tools/fig_arquitetura.png`, `fig_convergencia.png` e `fig_beta_rho.png`
- [ ] Testar o OSRM antes (ele é público e às vezes fica lento); se falhar, use o modo **Haversine** e diga isso no vídeo
- [ ] Fechar notificações, aumentar o zoom do navegador para ~110% e fechar tudo o que pesa na máquina

---

## 1. Abertura — 0:00 a 0:40

**[TELA]** Você na câmera, ou a capa do artigo (título e nome).

> Olá, nós somos André Luiz Quintela Santos e Guilherme Ambrozio Bicaris, e este é o nosso Trabalho de Conclusão de Curso: *Otimização do caixeiro-viajante por colônia de formigas sobre malha viária real*. Nos próximos minutos vamos mostrar a aplicação que desenvolvemos, chamada **AntRoute**, explicar como ela funciona por dentro e apresentar os principais resultados dos experimentos.

---

## 2. O problema e a motivação — 0:40 a 1:40

**[TELA]** Mapa vazio da aplicação, ou um slide simples com o enunciado do problema.

> O problema central é o do **caixeiro-viajante**: dado um conjunto de locais, qual é a ordem de visita que percorre a menor distância? Ele é simples de enunciar, mas o número de rotas possíveis cresce de forma fatorial. Com 15 pontos já são mais de um trilhão de ordens, então para instâncias maiores a busca exata deixa de ser viável.
>
> Por isso se usam **metaheurísticas**, e o foco deste trabalho é a **Otimização por Colônia de Formigas**, a ACO. Ela imita o comportamento das formigas reais: cada formiga constrói uma rota, deixa feromônio no caminho, e os caminhos mais curtos acumulam mais feromônio e passam a atrair mais formigas.
>
> Dois pontos diferenciam o trabalho. Primeiro, as distâncias não são em linha reta: vêm da **malha viária real**, pelo serviço OSRM, o que torna a matriz **assimétrica** (ir de A para B pode custar diferente de B para A). Segundo, além de comparar algoritmos, o trabalho investiga **como escolher os hiperparâmetros da ACO**.

---

## 3. Arquitetura e tecnologias — 1:40 a 2:30

**[TELA]** `docs/tools/fig_arquitetura.png` (Figura 1 do artigo).

> A aplicação segue a **Clean Architecture**. No centro está o **Domínio**, que contém os algoritmos e não depende de nada externo. Acima dele, a camada de **Serviços** orquestra os algoritmos; a **Infraestrutura** cuida da integração com o OSRM e do banco SQLite; e a camada de **IoC** faz a injeção de dependências.
>
> O back-end é em **.NET 10 com ASP.NET Core**, e o front-end em **Angular 18**, com mapas Leaflet e OpenStreetMap. Foram implementados quatro algoritmos: a **ACO**, o **Vizinho Mais Próximo**, o **2-Opt** e um **Algoritmo Genético**, além de dois métodos **exatos**, força bruta e Held-Karp, usados como referência. O projeto tem testes automatizados nos dois lados e é publicado no Azure por um pipeline do GitHub Actions.

---

## 4. Demonstração: otimizando uma rota — 2:30 a 4:30

**[TELA]** Tela do mapa (`/`).

**Passo 1 — adicionar os pontos.** Mostre rapidamente a busca de endereço e um clique no mapa; depois importe o CSV.

> Os pontos podem ser adicionados pesquisando um endereço, clicando direto no mapa ou importando um arquivo CSV. Vamos importar oito pontos na ilha de Vitória. O primeiro ponto é a partida fixa da rota.

**Passo 2 — painel de parâmetros.** Abra o painel "Parâmetros da ACO".

> Aqui ficam os hiperparâmetros da ACO. No modo **Automático**, a aplicação escolhe a configuração pelo tamanho da instância: até 15 pontos usa a configuração **ajustada** pelos nossos experimentos, e acima disso usa a da **literatura**. Vamos explicar o motivo dessa regra mais adiante. Também é possível escolher manualmente.

**Passo 3 — otimizar.** Clique em **Otimizar rota**.

> Ao otimizar, o back-end busca no OSRM a matriz de distâncias reais entre todos os pares de pontos e executa a ACO. O resultado aparece em poucos milissegundos: a rota segue as ruas, e ao lado está a ordem de visita e a distância total, de cerca de 23,5 quilômetros.

**Passo 4 — modo visual.** Ative **Modo visual** e otimize de novo. Deixe rodar uns 10 segundos sem falar por cima demais.

> O **modo visual** mostra o algoritmo trabalhando. A cada iteração, o servidor envia um evento por *Server-Sent Events*: as linhas finas são as rotas das formigas, e a linha destacada é a melhor rota encontrada até ali. Dá para ver as formigas explorando no começo e convergindo para o mesmo caminho conforme o feromônio se concentra.

---

## 5. Demonstração: comparação entre algoritmos — 4:30 a 5:20

**[TELA]** Clique em **Comparar Algoritmos** (dashboard).

> Na tela de comparação, os quatro algoritmos resolvem a **mesma** matriz de distâncias. Os gráficos mostram a distância e o tempo de cada um, e a coluna de **gap** indica quanto cada algoritmo ficou acima do melhor resultado. Neste exemplo, a ACO, o 2-Opt e o Genético encontram a mesma rota, e o Vizinho Mais Próximo, que é guloso, fica cerca de 5,6% acima. Cada rota pode ser vista no mapa com a cor do seu algoritmo.

---

## 6. Demonstração: módulo de geração de dataset — 5:20 a 6:30

**[TELA]** Tela `/dataset`. Mostre a seleção de região (dois cliques no mapa), os campos do formulário e a estimativa. **Não espere** a geração terminar: abra o dataset que você já gerou antes.

> A terceira parte da aplicação é o **módulo de geração de dataset**, que é a base experimental do trabalho. Selecionamos uma região no mapa, definimos os tamanhos de instância, quantas instâncias de cada tamanho, e a aplicação estima o custo antes de começar.
>
> Para cada instância, ela sorteia pontos na região, monta a matriz de distâncias, extrai 23 características da instância, calcula o **ótimo exato** com Held-Karp e depois executa a ACO em uma grade de **324 combinações de hiperparâmetros**, com repetições. Tudo é derivado de uma semente mestra, então qualquer geração pode ser reproduzida exatamente.
>
> Aqui está um dataset já gerado: o ranking das configurações, o gap de cada execução em relação ao ótimo, e a exportação em CSV para análise.

---

## 7. Resultados — 6:30 a 8:50

### 7.1 Comparação entre algoritmos — 6:30 a 7:20

**[TELA]** Tabela 1 no PDF do artigo; depois `fig_convergencia.png` (Figura 7).

> No experimento de comparação, rodamos 40 instâncias na Grande Vitória, com 10, 15, 30 e 50 pontos, e 10 repetições dos métodos estocásticos: 1.280 execuções no total.
>
> A **ACO venceu nos quatro tamanhos**, com gap entre 0,03% e 3,3%. O **2-Opt** ficou logo atrás, entre 0,4% e 5,7%, com tempo praticamente nulo. O **Vizinho Mais Próximo** ficou de 8% a 12% acima. Já o **Algoritmo Genético** degradou bastante com o tamanho: de 0,6% com 10 pontos para mais de 41% com 50 pontos.

### 7.2 Sensibilidade aos hiperparâmetros — 7:20 a 8:00

**[TELA]** `fig_beta_rho.png` (Figura 8, mapa de calor β × ρ).

> No dataset de sensibilidade foram 330 instâncias, de 5 a 15 pontos, e **320.760 execuções**, todas comparadas com o ótimo exato. A escolha dos hiperparâmetros importa muito: a melhor configuração teve gap médio de 0,57%, e a pior, de 7%. A configuração clássica da literatura ficou só na posição 139 de 324.

### 7.3 Recomendação de hiperparâmetros — 8:00 a 8:50

**[TELA]** Tabela 4 no PDF (políticas de escolha).

> A pergunta final foi: um modelo de aprendizado de máquina, que olha as características de cada instância, consegue recomendar hiperparâmetros melhores do que uma configuração fixa? Treinamos uma floresta aleatória com validação agrupada por instância.
>
> O resultado foi **negativo**, e isso também é um achado: a recomendação por instância teve gap de 0,582%, contra 0,579% de uma única configuração global, sem diferença estatística (p = 0,98). As duas reduzem o erro da configuração padrão em cerca de 45%. O modelo ordena bem as configurações, mas o que ele aprende é o componente geral, que uma configuração fixa bem escolhida já captura.
>
> E essa configuração ajustada **não deve ser extrapolada**: ela ganha até 15 pontos, mas com 30 e 50 pontos fica pior que a da literatura. É por isso que a aplicação troca de configuração automaticamente acima de 15 pontos.

---

## 8. Encerramento — 8:50 a 9:30

**[TELA]** Volta para o mapa com a rota otimizada, ou você na câmera.

> Em resumo, o trabalho entregou uma aplicação web que resolve o caixeiro-viajante sobre ruas reais, permite visualizar a colônia de formigas em ação e comparar algoritmos; um conjunto de dados reproduzível com mais de 320 mil execuções; e uma resposta experimental sobre o ajuste de hiperparâmetros, mostrando que, nesta faixa de instâncias, uma configuração global bem escolhida é tão boa quanto a recomendação por instância.
>
> Como trabalhos futuros, ficam ampliar o dataset para instâncias maiores, buscar características que distingam instâncias do mesmo tamanho, testar as variantes ACS e MAX–MIN combinadas com a busca local 2-Opt e estender a aplicação ao roteamento de veículos. Obrigado pela atenção.

---

## Dicas de gravação

- **Grave por blocos** (uma seção por vez) e junte depois: fica mais fácil refazer só o trecho que saiu errado.
- Na demonstração, **narre o que está acontecendo enquanto acontece**; não leia o roteiro olhando para outro lugar.
- Se o vídeo passar de 10 minutos, corte nesta ordem: o detalhe de tecnologias na seção 3, a seção 7.2 (deixe só o número "0,57% contra 7%") e a busca de endereço na seção 4.
- Números que vale ter decorados: **320.760 execuções**, **324 configurações**, **ACO vence nos 4 tamanhos**, **0,582% × 0,579% (p = 0,98)**.
