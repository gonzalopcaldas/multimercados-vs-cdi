# Diário de metodologia: multimercados vs CDI

21 de dez. de 2026 · Gonzalo Pereira Caldas

Este diário é um registro de trabalho, escrito ao longo da pesquisa. Ele conserva resultados intermediários e pendências já resolvidas, para que cada decisão possa ser acompanhada. Os resultados finais são os do relatório.

## Fontes de dados e datas de download

Todos os dados vêm de fontes oficiais. Os arquivos da CVM são atualizados com frequência, então cada número abaixo vale para a data de download indicada.

| Arquivo | Fonte | Para quê | Baixado em |
| --- | --- | --- | --- |
| registro\_fundo\_classe.zip (registro\_classe.csv) | [CVM, Cadastro de Fundos](https://dados.cvm.gov.br/dataset/fi-cad) | Classificação, situação, público-alvo, exclusividade | 11/12/2026 (Excel) e 21/12/2026 (Python) |
| inf\_diario\_fi\_202311, 202411, 202511 e 202611 | [CVM, Informe Diário](https://dados.cvm.gov.br/dados/FI/DOC/INF_DIARIO/DADOS/) | Cota, patrimônio e número de cotistas | 12/12/2026 (Excel); 202611 de novo em 21/12/2026 (Python) |
| Série 12, Taxa de juros CDI (% ao dia) | [Banco Central, SGS](https://www3.bcb.gov.br/sgspub/) | Taxa diária do CDI para capitalizar | 12/12/2026 |

A série 12 já é a taxa diária efetiva, então não precisa converter de taxa anual.

## Datas de referência e regra do CDI

As cotas são as do último dia útil de cada novembro. O CDI entra da data inicial (inclusive) até o dia útil anterior à data final, porque a taxa com data D remunera de D até o dia útil seguinte, e a cota de D já inclui o rendimento da noite anterior.

| Horizonte | Cota inicial | Cota final | CDI: primeira taxa | CDI: última taxa |
| --- | --- | --- | --- | --- |
| 12 meses | 28/11/2025 | 30/11/2026 | 28/11/2025 | 27/11/2026 |
| 24 meses | 29/11/2024 | 30/11/2026 | 29/11/2024 | 27/11/2026 |
| 36 meses | 30/11/2023 | 30/11/2026 | 30/11/2023 | 27/11/2026 |

Fórmulas usadas:

```math
R_{fundo} = \frac{Cota_{final}}{Cota_{inicial}} - 1
```

```math
CDI_{acum} = \prod_{t} \left(1 + \frac{taxa_t}{100}\right) - 1
```

A série baixada cobre 752 dias úteis, de 30/11/2023 a 27/11/2026.

## Decisões de amostra e motivos

A unidade de análise é a classe de cotas (CNPJ da classe), conforme a Resolução CVM 175.

| Decisão | Motivo | Decidido em |
| --- | --- | --- |
| Só classes com Classificacao = Multimercado e Situacao = Em Funcionamento Normal | Definição do objeto da pesquisa | 12/12/2026 |
| Excluir fundos exclusivos (Exclusivo = S) | Têm um único cotista, como fundos de família, e não são opção para o investidor comum | 13/12/2026 |
| Amostra principal: Público Geral + Qualificado | Pergunta voltada à pessoa física; inclui os multimercados conhecidos vendidos a investidor qualificado | 13/12/2026 |
| Teste de robustez: repetir o resultado separado por público-alvo | Ver se o percentual de fundos que batem o CDI muda entre os grupos | 13/12/2026 |
| Excluir nomes com MASTER | Masters só recebem dinheiro de outros fundos: evita contar o mesmo patrimônio e a mesma estratégia duas vezes, e o retorno do master vem antes das taxas cobradas no FIC | 13/12/2026 |
| Excluir classes com menos de 50 cotistas | Pega veículos internos de qualquer nome (centralizadores, masters sem o nome). Corte arbitrário, a testar com 20 e 100 | 13/12/2026 |
| Ranking pelo VL\_PATRIM\_LIQ do Informe Diário em 30/11/2026 | Mesma data para todos; o patrimônio do cadastro foi informado em datas diferentes | 12/12/2026 |
| Piloto: os 20 maiores da amostra | Testar o método antes de escalar | 13/12/2026 |

Frase para a metodologia: “Fundos master foram excluídos para evitar dupla contagem de patrimônio e de estratégias, mantendo os veículos efetivamente acessados pelos investidores.” Limitação a registrar: o filtro de MASTER é pelo nome, e o de 50 cotistas é um corte arbitrário.

## Funil de seleção: Excel e Python

O Python refaz o mesmo funil do Excel. As pequenas diferenças vêm de a CVM ter atualizado os arquivos entre os dois downloads.

| Etapa | Excel (arquivos de 11 e 12/12/2026) | Python (arquivos de 21/12/2026) |
| --- | --- | --- |
| Cadastro: multimercados em funcionamento | 13.607 (57 sem patrimônio informado, todos fundos novos) | 13.602 |
| Informe Diário: linhas em 30/11/2026 | 25.630 | 25.661 |
| Multimercados com cota em 30/11/2026 | 13.531 | 13.534 |
| Não exclusivos, Público Geral ou Qualificado | 3.151 | não calculado separadamente |
| Sem MASTER no nome e com 50 cotistas ou mais | **1.271** | 1.265 |
| Piloto | 20 maiores por patrimônio | os mesmos 20 fundos, na mesma ordem |

## Problemas nos dados e correções

| Problema | Como apareceu | Correção |
| --- | --- | --- |
| Patrimônio 100 vezes maior | Um fundo aparecia com R$ 24 trilhões: o Excel em português leu o ponto decimal da CVM como separador de milhar | Converter com localidade Inglês (Estados Unidos) antes de qualquer outra conversão; no Python, ler como texto e converter com astype(float) |
| Zeros do CNPJ sumindo | 00332266000131 virou 332266000131 | Tratar CNPJ como texto |
| CNPJ em formatos diferentes | Cadastro só com números; Informe Diário com pontos, barra e hífen | Coluna nova só com os dígitos (Text.Select no Power Query, \\D no Python) |
| Conversão automática de tipos | O Excel criava sozinho a etapa Tipo Alterado e estragava as cotas | Importar com Não detectar tipos e converter cada coluna à mão |
| Masters entre os maiores | 8 dos 20 maiores tinham MASTER no nome, mesmo cadastrados como Qualificado | Filtro de nome |
| Veículos internos sem MASTER no nome | Itaú GDP Centralizador (8 cotistas) e Itaú Active Fix Dual (2 cotistas) | Filtro de 50 cotistas ou mais |
| Arquivos atualizados pela CVM | Mesmo arquivo baixado em 12/12 e 21/12 deu números diferentes | Registrar a data de cada download |
| Feriados | 02/11 e 20/11/2026 têm só 14 e 5 linhas | Usar sempre dias úteis como data de referência |

Casos de fronteira mantidos no piloto: Bradesco Plus (68 cotistas), Itaú Verso JM (63) e PIMCO Income (54). O Itaú Dual Private Markets parecia um master pelo nome, mas tem 27.588 cotistas e ficou.

## Resultados do piloto

No piloto de 20 fundos (Excel, 13/12/2026), **20% bateram o CDI em 12 meses, 45% em 24 meses e 60% em 36 meses**. Todos os 20 tinham cota nas quatro datas. Por causa do viés de sobrevivência, esse resultado só valida o método e não responde à pergunta da pesquisa.

| Horizonte | CDI acumulado | Fundos acima do CDI |
| --- | --- | --- |
| 12 meses | 14,15% | 4 de 20 (20%) |
| 24 meses | 30,12% | 9 de 20 (45%) |
| 36 meses | 44,22% | 12 de 20 (60%) |

CDI de cada ano, deduzido dos acumulados: 10,8% (dez/23 a nov/24), 13,6% (dez/24 a nov/25) e 14,15% (dez/25 a nov/26).

| Fundo | CNPJ da classe | Retorno 12m | Retorno 24m | Retorno 36m |
| --- | --- | --- | --- | --- |
| Itaú Dual Private Markets | 34803938000161 | 13,76% | 30,41% | 47,51% |
| Itaú Sinfonia | 42717960000117 | 13,41% | 28,90% | 45,85% |
| BB Multimercado LP Juros e Moedas | 06015368000100 | 14,92% | 26,64% | 37,33% |
| Capstone Macro A FIC | 36248791000110 | 7,11% | 25,40% | 41,08% |
| AZ Quest Low Vol | 10320188000109 | 14,41% | 30,66% | 45,75% |
| Itaú Global Dinâmico Baixa Vol | 03618256000155 | 13,01% | 30,85% | 47,09% |
| Bradesco Plus | 01606552000100 | 14,04% | 30,20% | 44,52% |
| Itaú Precision Advanced Private Markets | 32292528000178 | 14,85% | 32,06% | 49,82% |
| Itaú Global Dinâmico | 21407385000186 | 12,03% | 30,65% | 46,54% |
| Itaú Multi Hedge Fund 30 | 07967589000140 | 6,75% | 23,63% | 36,79% |
| Itaú Kinea Apolo | 35364125000185 | 12,51% | 28,17% | 42,55% |
| Caixa Indexa Bolsa Americana | 30036235000102 | 16,78% | 41,67% | 95,36% |
| Itaú Active Fix ESG | 41734846000132 | 13,25% | 28,68% | 43,92% |
| PIMCO Income | 23720107000100 | 8,15% | 27,47% | 44,72% |
| Kapitalo Zeta Merídia FIC | 42831231000197 | 2,31% | 13,74% | 29,09% |
| Absolute Vertex II FIC | 23565803000199 | 5,63% | 15,84% | 31,17% |
| BB Multimercado Ouro | 35690218000108 | −9,69% | 46,42% | 87,77% |
| Itaú Seleção Multifundos | 05523348000187 | 10,36% | 24,73% | 36,99% |
| XP Crédito Estruturado 120 | 22003930000131 | 11,80% | 29,29% | 48,89% |
| Itaú Global Dinâmico Plus | 26269983000150 | 11,24% | 30,64% | 46,90% |

Observações: o BB Ouro acompanha o ouro e mostra como o horizonte muda a conclusão. Caixa Indexa Bolsa Americana e BTG S&P 500 BRL são fundos de índice classificados como multimercado.

### 100 maiores da amostra (Python, 21/12/2026)

Mesmos critérios do piloto, com os 100 maiores por patrimônio em 30/11/2026. Fundos sem cota na data inicial ficam fora só daquele horizonte.

| Horizonte | Fundos elegíveis | Fora por não existirem na data inicial | Acima do CDI |
| --- | --- | --- | --- |
| 12 meses | 99 | 1 | 21 (21,2%) |
| 24 meses | 96 | 4 | 38 (39,6%) |
| 36 meses | 90 | 10 | 48 (53,3%) |

Os 10 fora dos 36 meses têm início entre dez/2023 e jan/2026 no cadastro, ou seja, são CNPJs novos. Limitações: o BB Espelho Multimercado Artesanal é um fundo espelho de uma estratégia mais antiga, e fundos migrados para um CNPJ novo perdem o histórico nestes dados. O viés de sobrevivência continua: a seleção é pelo tamanho no fim do período.

### Amostra completa (Python, 21/12/2026)

Decisão: usar todos os fundos da amostra filtrada, e não um corte arbitrário (como 1000), para ter um critério a menos para justificar.

**O que são os 1.264 fundos.** São todas as classes multimercado que um investidor comum podia comprar em 30/11/2026, ou seja, o universo que passou por todos os filtros da amostra. Funil no Python:

| Etapa | Classes |
| --- | --- |
| Multimercado em funcionamento normal no cadastro da CVM | 13.602 |
| Com cota no Informe Diário de 30/11/2026 | 13.534 |
| Sem exclusivos, só Público Geral e Qualificado, sem MASTER no nome e com pelo menos 50 cotistas | 1.265 |
| Removida a linha duplicada (uma classe com duas subclasses) | **1.264** |

**Por que esses filtros.** Eles tiram o que não é “produto de prateleira”: fundos exclusivos (de um investidor só, como veículos de família), fundos para investidor profissional, masters (que só recebem dinheiro de outros fundos, e contá-los duplicaria a mesma carteira) e fundos com menos de 50 cotistas (quase sem investidores; o corte de 50 é arbitrário e será testado com 20 e 100).

**Por que todos, e não os N maiores.** Um corte por tamanho (100, 1000) seria uma escolha nossa, sem justificativa natural. Usar o universo inteiro responde à pergunta da pesquisa para todos os multimercados acessíveis, e não só para os maiores. O corte por tamanho também muda o resultado: entre os 100 maiores, a proporção que bate o CDI foi de 21% / 40% / 53%, contra 18% / 24% / 31% no universo. Decisão tomada em 21/12/2026.

- 1.265 linhas após os filtros, com 1 CNPJ repetido: PRE RECOVERY CBD I (67258159000181), que tem duas subclasses (B2HQI1781801959 e 2ZPDJ1781802022) com a mesma cota (0,004819) e os mesmos 1.353 cotistas. Como a unidade é a classe, ficou uma linha (`drop_duplicates`). Amostra final: **1.264 classes**. Esse fundo não tem retorno de 12m, ou seja, é novo.
- Checagem de extremos: retorno acima de +100% ou abaixo de −50% em qualquer horizonte. Foram 36 suspeitos.
  - 23 foram considerados plausíveis porque fundos parecidos dão números parecidos: 7 de ouro (cerca de −9% / +51% / +103%), 7 de cripto (−36% a −46% em 12m) e 9 de ações e tecnologia (SPX Hornet ×4, Gama Schroder Gaia Contour ×2, Schroder CT Tech, BTG Nomura Tech, SPX Falcon).
  - 13 ficaram em dúvida por não terem comparáveis: Kinea Private Equity III, Empirica Lotus e Empirica Lotus IPCA, K2, Exploritas América Latina, ESH Theta 18, Chess Alpha, Versa Tracker, Speed, Quasar Direct Lending II, Skopos Capablanca Macro, Andbank Block3 (cripto com +21% em 12m enquanto as outras de cripto caíram cerca de 40%) e ERC Tesouro Americano (−71% em 24m).
  - Princípio adotado: retorno extremo não é motivo para excluir um fundo. Só sai o que for comprovadamente erro de dado.

| Horizonte | Elegíveis | Acima do CDI | Sem os 13 em dúvida |
| --- | --- | --- | --- |
| 12 meses | 1.222 | 17,8% | 17,6% (1.209 fundos) |
| 24 meses | 1.154 | 23,8% | 24,0% (1.141 fundos) |
| 36 meses | 1.087 | 30,6% | 30,8% (1.075 fundos) |

Teste de sensibilidade: tirar os 13 fundos em dúvida muda o resultado em no máximo 0,2 ponto percentual. Eles ficam na amostra, com a dúvida registrada; checar a cota diária deles fica como pendência opcional.

Observação, sem conclusão causal: na amostra completa, a proporção que bate o CDI é bem menor que entre os 100 maiores (21% / 40% / 53%). Uma explicação possível é que a seleção pelo patrimônio no fim do período favorece quem foi bem, porque fundos que rendem mais atraem dinheiro e crescem. Isso ainda precisa ser testado.

### Estatísticas complementares (1.264 fundos, 21/12/2026)

Calculadas com `describe()` sobre os retornos. Fundos sem cota na data inicial ficam fora daquele horizonte.

| Medida | 12m | 24m | 36m |
| --- | --- | --- | --- |
| Fundos | 1.222 | 1.154 | 1.087 |
| Média | 7,72% | 23,82% | 38,48% |
| Mediana | 9,82% | 25,50% | 37,82% |
| Desvio-padrão | 11,87% | 18,05% | 23,90% |
| 1º quartil (25%) | 5,89% | 20,49% | 30,48% |
| 3º quartil (75%) | 13,04% | 29,84% | 46,37% |
| Mínimo | −57,55% | −72,00% | −88,13% |
| Máximo | 93,42% | 177,56% | 309,42% |
| CDI acumulado | 14,15% | 30,12% | 44,22% |
| Excesso mediano (R − CDI) | −4,34 p.p. | −4,62 p.p. | −6,40 p.p. |
| Excesso relativo mediano ((1+R)/(1+CDI) − 1) | −3,79% | −3,55% | −4,44% |
| % do CDI mediano (R / CDI) | 69% | 85% | 86% |

As três últimas linhas usam a mediana do retorno. Como as três fórmulas só crescem quando R cresce, a mediana do indicador é o indicador aplicado à mediana. As duas últimas foram calculadas à mão a partir da tabela.

Leitura: o fundo mediano ficou abaixo do CDI nos três horizontes. Em 36 meses, o fundo mediano rendeu cerca de 11,3% ao ano, contra 13,0% ao ano do CDI, ou seja, perto de 1,7 p.p. a menos por ano. Em 12m e 24m a média é menor que a mediana, porque poucos fundos com perdas grandes puxam a média para baixo. Em 36m a média fica um pouco acima da mediana, porque ganhos extremos (até +309%) puxam para cima. Por isso a mediana é a medida mais representativa do fundo típico.

Resumo média x mediana (excesso médio = média − CDI, calculado à mão):

|  | 12m | 24m | 36m |
| --- | --- | --- | --- |
| Média dos fundos | 7,72% | 23,82% | 38,48% |
| Mediana dos fundos | 9,82% | 25,50% | 37,82% |
| CDI | 14,15% | 30,12% | 44,22% |
| Excesso médio | −6,4 p.p. | −6,3 p.p. | −5,7 p.p. |
| Excesso mediano | −4,3 p.p. | −4,6 p.p. | −6,4 p.p. |

Pela média ou pela mediana, os fundos ficaram abaixo do CDI nos três horizontes; muda só o tamanho da diferença.

### Viés de sobrevivência (21/12/2026)

Objetivo: escolher o universo no início (30/11/2023) e acompanhar todos os fundos, inclusive os que fecharam.

- O cadastro atual de classes (registro\_classe.csv, baixado em 21/12/2026) tem por situação: Em Funcionamento Normal 33.990, Fase Pré-Operacional 2.360, Em Liquidação 864 e Cancelado 42. Só 42 canceladas é pouco demais para três anos, o que indica que o arquivo não guarda o histórico dos fundos fechados, provavelmente porque quem fechou antes da migração para a RCVM 175 nunca virou “classe”. Próximo passo: testar o cadastro antigo (cad\_fi.csv).

Cadastro antigo da CVM (cad\_fi.csv, https://dados.cvm.gov.br/dados/FI/CAD/DADOS/cad_fi.csv, baixado em 21/12/2026): 46.799 fundos e 41 colunas. Tem as colunas necessárias para repetir os filtros (CLASSE, FUNDO\_EXCLUSIVO, PUBLICO\_ALVO, DENOM\_SOCIAL) e a data de cancelamento (DT\_CANCEL).

| Situação | Fundos |
| --- | --- |
| Cancelada | 46.597 |
| Liquidação | 101 |
| Fase pré-operacional | 59 |
| Em funcionamento normal | 21 |
| Incorporação | 10 |
| Em análise | 6 |
| Em situação especial | 5 |

Cancelamentos por ano (todos os tipos de fundo, não só multimercado): 2019: 1.372; 2020: 1.368; 2021: 1.875; 2022: 2.636; 2023: 3.146; 2024: 3.967; 2025: 1.344; 2026: 91. Último: 01/12/2026.

Leitura: os dois cadastros parecem se completar, com os fechados no antigo e os ativos no novo. Ponto a verificar: há poucos cancelamentos em 2026 (91 no antigo, e só 42 classes canceladas no novo), então classes que fecharam depois da migração podem faltar nos dois. Teste: cruzar os fundos com cota em 30/11/2023 com os dois cadastros e contar quem não aparece em nenhum.

Resultado do cruzamento (25.626 fundos com cota em 30/11/2023, de todos os tipos):

| Onde aparece | Fundos | % |
| --- | --- | --- |
| Só no cadastro novo | 16.401 | 64,0% |
| Só no cadastro antigo | 4.239 | 16,5% |
| Nos dois | 1.573 | 6,1% |
| Em nenhum | 3.413 | 13,3% |

Os 3.413 não têm classificação em nenhum dos dois cadastros, então ainda não sabemos quantos são multimercado. Ignorá-los traria o viés de sobrevivência de volta. Próximo passo: procurar esses fundos no registro\_fundo.csv e no histórico do cadastro da CVM (cad\_fi\_hist.zip).

Busca pelos 3.413 (21/12/2026): todos os 3.413 estão no registro\_fundo.csv, e 67 deles ainda tinham cota em 30/11/2026. O histórico do cadastro (https://dados.cvm.gov.br/dados/FI/CAD/DADOS/cad_fi_hist.zip) está disponível, com 19 arquivos, entre eles classe, exclusivo, público-alvo, nome e situação. A verificar: se os outros 3.346 fecharam ou se parte continua com o CNPJ de uma classe nova, e se o histórico traz a classificação de todos.

Verificação feita (21/12/2026): os 3.413 CNPJs correspondem a 3.457 registros no registro\_fundo.csv, sendo 3.456 cancelados e 1 em liquidação. Nenhum tem classe no cadastro novo, então não há sinal de simples troca de CNPJ. Limitação: cancelado não quer dizer necessariamente prejuízo, porque o fundo pode ter sido incorporado por outro. Pendência: explicar os 67 que constam como cancelados e ainda tinham cota em 30/11/2026.

O cad\_fi\_hist\_classe.csv cobre 25.613 dos 25.626 fundos de 30/11/2023, incluindo todos os 3.413 (faltam 13).

**Decisão:** classificar o universo de 2023 pelo histórico do cadastro, usando a classificação vigente em 30/11/2023 (DT\_INI\_CLASSE até essa data, e DT\_FIM\_CLASSE vazia ou a partir dela). Motivo: é uma fonte única para fundos vivos e fechados, e evita usar informação posterior à data de escolha.

Classificação vigente em 30/11/2023 dos 25.626 fundos com cota: Multimercado 16.562; Renda Fixa 4.587; Ações 4.297; FMP-FGTS 98; Cambial 68; sem classificação 14 (13 fora do histórico e 1 sem classificação vigente ou preenchida na data).

**Funil do universo de 30/11/2023** (mesmos filtros de 2026, com os dados vigentes na data):

| Etapa | Fundos |
| --- | --- |
| Com cota em 30/11/2023 | 25.626 |
| Multimercado | 16.562 |
| Não exclusivos | 12.346 |
| Público Geral + Qualificado | 4.290 |
| Sem MASTER no nome | 3.977 |
| 50 cotistas ou mais | **1.778** |

Nenhum CNPJ repetido. Entre os 16.562 multimercados, público-alvo: Profissional 12.210, Qualificado 2.159, Público Geral 2.142, vazio 51. Exclusivo: N 12.346, S 4.213, vazio 3. Os vazios (no máximo 0,3%) saem nos filtros; é uma limitação pequena.

**Primeiro resultado em 36 meses (30/11/2023 a 30/11/2026)**

| Medida | Valor |
| --- | --- |
| Universo de 30/11/2023 | 1.778 |
| Com cota em 30/11/2026 | 1.292 (72,7%) |
| Sem cota em 30/11/2026 | 486 (27,3%) |
| Bateram o CDI | 343 |
| Proporção entre os sobreviventes | 26,5% |
| Proporção sobre todos, com os 486 contados como “não bateu” | 19,3% |
| Comparação: amostra escolhida em 2026 | 30,6% |

Os 19,3% são o piso. O teto, se todos os 486 tivessem batido o CDI, seria 46,6% (829 de 1.778). Para sair do intervalo é preciso saber quanto cada um rendeu até a última cota.

Método proposto: para os 486, comparar o retorno até a última cota com o CDI do mesmo período, e informar também o piso de 19,3%.

Pendência: 20 fundos do universo têm mais de uma subclasse em 2026, e o código usa a cota da primeira. Impacto máximo de 1,1 p.p. sobre os 1.778.

Teste das subclasses (21/12/2026): sem os 20 fundos, a proporção é 26,3% entre os sobreviventes (335 de 1.272) e 19,1% sobre todos (335 de 1.758), contra 26,5% e 19,3% com eles. A diferença é de cerca de 0,2 p.p., então os 20 ficam na amostra.

Cotas dos 486 (21/12/2026): baixados os 36 arquivos mensais do Informe Diário, de 12/2023 a 11/2026, e os 486 fundos foram encontrados. As linhas caem de 9.670 em 12/2023 para 74 em 11/2026, à medida que os fundos somem. Regra: última cota de cada fundo é a última com cota e patrimônio maiores que zero, para descartar registros zerados do encerramento. O CDI de cada fundo vai de 30/11/2023 até o dia útil anterior a essa última cota.

**Resultado preliminar com os 486 comparados até a última cota (21/12/2026)**

Ano da última cota: 2023: 13; 2024: 128; 2025: 212; 2026: 133.

| Grupo | Fundos | Bateram o CDI | % |
| --- | --- | --- | --- |
| Sobreviventes (36 meses) | 1.292 | 343 | 26,5% |
| Sumidos (até a última cota) | 486 | 167 | 34,4% |
| Total | 1.778 | 510 | 28,7% |

Retorno dos sumidos até a última cota: mediana 14,17%, média 17,39%, mínimo −98,22%, máximo +1.731,11%. Mediana do CDI nos mesmos períodos: 18,64%.

Ainda não é definitivo: o máximo de +1.731% indica possível distorção da cota nos últimos dias antes do encerramento. Teste a fazer: repetir a conta com a cota de 10 registros antes da última. Os sumidos também têm prazos diferentes entre si, então os 34,4% não são diretamente comparáveis aos 26,5%.

Teste do encerramento (21/12/2026): com a cota de 10 registros antes da última, 161 dos 486 sumidos batem o CDI (33,1%), contra 167 (34,4%) com a última cota. O total passa de 28,7% para 28,3%. Só 21 fundos têm salto acima de 5% nesse trecho. O caso extremo é o CNPJ 47372540000160, que vai de +4% para +1.731%. Conclusão: a proporção é robusta, mas a média dos sumidos não é confiável, por isso usar a mediana.

Pendências encontradas no teste: (1) parte dos fundos está sem nome no histórico, e o filtro de MASTER deixa passar quem não tem nome, então pode haver masters entre os 1.778; (2) há 725 registros com data repetida para o mesmo CNPJ, provavelmente por subclasses.

Pendência 1 resolvida (21/12/2026): 299 dos 1.778 estavam sem nome no histórico. Todos foram completados com o registro\_fundo.csv, e nenhum tem MASTER no nome. O universo continua com **1.778 fundos** e o resultado não muda.

Pendência 2 em aberto: as 725 datas repetidas estão em 110 fundos, cerca de 7 por fundo. É pouco para serem subclasses, que repetiriam todos os dias. Falta verificar se as cotas repetidas são iguais e se caem no último dia do fundo.

Pendência 2 resolvida (21/12/2026): são 724 datas repetidas, 232 delas com cotas diferentes, mas só 3 fundos têm repetição no último dia, que é o usado na conta. Impacto máximo de 0,2 p.p. A origem das repetições não foi identificada.

**Resultado final do viés de sobrevivência em 36 meses**

| Conta | Bateram o CDI |
| --- | --- |
| Fundos escolhidos em 30/11/2026 (com viés) | 30,6% (333 de 1.087) |
| Fundos escolhidos em 30/11/2023, sumidos comparados até a última cota | **28,7%** (510 de 1.778) |
| O mesmo, com a cota de 10 registros antes do fim | 28,3% (504 de 1.778) |
| Piso: sumidos contados como “não bateu” | 19,3% (343 de 1.778) |

Leitura: a diferença entre a conta com viés e a corrigida é de cerca de 2 p.p. A hipótese de que os sumidos seriam os piores não se confirmou nesta medida: 34,4% deles batiam o CDI até a última cota, contra 26,5% dos sobreviventes. Os prazos são diferentes, então isso não prova que os sumidos eram melhores. Os 28,7% misturam prazos: 36 meses para os sobreviventes e menos para os sumidos.

Falta: repetir para 12 e 24 meses, com universos escolhidos em 28/11/2025 e 29/11/2024.

**Cobertura do histórico do cadastro em 2024 e 2025 (21/12/2026)**

| Classe vigente | 29/11/2024 | 28/11/2025 |
| --- | --- | --- |
| Multimercado | 15.066 | 12.774 |
| Renda Fixa | 5.618 | 5.468 |
| Ações | 4.626 | 4.063 |
| FMP-FGTS | 98 | 95 |
| Cambial | 68 | 64 |
| Sem classificação no histórico | 246 | 2.768 |
| Total de linhas | 25.722 | 25.232 |
| Dos sem classificação, achados no cadastro novo | 203 | 2.515 |
| Sem classificação em nenhum dos dois | 43 (0,2%) | 253 (1,0%) |

**Decisão:** em 2024 e 2025, usar primeiro o histórico vigente na data e completar os vazios com o cadastro novo. Limitação: o cadastro novo traz a informação de 21/12/2026, e não a da data de escolha. Os sem classificação ficam de fora.

**Funil dos universos de 2024 e 2025** (mesmos filtros; 2023 ao lado para comparar)

| Etapa | 30/11/2023 | 29/11/2024 | 28/11/2025 |
| --- | --- | --- | --- |
| Classes com cota, sem CNPJ repetido | 25.626 | 25.512 | 25.051 |
| Multimercado | 16.562 | 14.986 | 13.724 |
| Não exclusivos | 12.346 | 9.588 | 7.280 |
| Público Geral + Qualificado | 4.290 | 4.046 | 3.527 |
| Sem MASTER no nome | 3.977 | 3.683 | 3.230 |
| 50 cotistas ou mais | **1.778** | **1.673** | **1.426** |

Checagem do histórico em 2025: dos 1.426 fundos, 1.280 estão no cadastro novo, e o público-alvo é igual em 1.249 deles (97,6%). O histórico é confiável para esse filtro.

**Resultado final do viés de sobrevivência nos três horizontes (21/12/2026)**

| Medida | 12m | 24m | 36m |
| --- | --- | --- | --- |
| Data de escolha | 28/11/2025 | 29/11/2024 | 30/11/2023 |
| Fundos no universo | 1.426 | 1.673 | 1.778 |
| Sumidos até 30/11/2026 | 117 (8,2%) | 354 (21,2%) | 486 (27,3%) |
| Sobreviventes que bateram o CDI | 230 de 1.309 (17,6%) | 301 de 1.319 (22,8%) | 343 de 1.292 (26,5%) |
| Sumidos que batiam até a última cota | 20 (17,1%) | 117 (33,1%) | 167 (34,4%) |
| **Proporção corrigida** | **17,5%** (250) | **25,0%** (418) | **28,7%** (510) |
| Com a cota de 10 registros antes do fim | 18,0% | 25,5% | 28,3% |
| Piso (sumidos como “não bateu”) | 16,1% | 18,0% | 19,3% |
| Conta com viés (fundos de 2026) | 17,8% | 23,8% | 30,6% |

Conferência: o CDI calculado pela função foi 14,15% em 12m e 30,12% em 24m, iguais aos anteriores. Todos os sumidos (117 e 354) tiveram cota encontrada.

Leitura: a correção muda o resultado em no máximo 2 p.p. e sem direção única: cai em 12m e 36m e sobe em 24m. As duas contas também usam conjuntos de fundos diferentes, então a diferença não é só efeito dos fundos que fecharam. Nos três horizontes, menos de um terço dos fundos bateu o CDI. Os três períodos terminam na mesma data e se sobrepõem, então não são três evidências independentes.

### Testes de robustez (21/12/2026)

Feitos sobre os universos corrigidos pelo viés de sobrevivência. Proporção que bateu o CDI, com o número de fundos entre parênteses:

| Grupo | 12m | 24m | 36m |
| --- | --- | --- | --- |
| Base (50+ cotistas, Geral + Qualificado) | 17,5% (1.426) | 25,0% (1.673) | 28,7% (1.778) |
| 100+ cotistas | 16,1% (1.144) | 25,2% (1.317) | 29,0% (1.448) |
| Só Público Geral | 16,1% (869) | 18,7% (995) | 21,5% (1.058) |
| Só Qualificado | 19,7% (557) | 34,2% (678) | 39,3% (720) |

Leitura: subir o corte para 100 cotistas muda no máximo 1,4 p.p., então o resultado não depende desse corte. Já o público-alvo faz diferença: em 24 e 36 meses, a proporção no Qualificado é quase o dobro da do Público Geral. Em 12 meses a diferença é pequena (3,6 p.p.). Em todos os grupos, a maioria perdeu do CDI.

O motivo da diferença não foi testado. Hipóteses a investigar: tipo de ativo permitido (crédito, exterior), taxas e perfil de risco. Não é prova de que ser qualificado cause retorno maior.

**Corte de 20 cotistas (21/12/2026).** Entram 370, 405 e 433 fundos com 20 a 49 cotistas em 12, 24 e 36 meses. Destes, 305 CNPJs diferentes sumiram, e todos tiveram a cota encontrada.

| Grupo | 12m | 24m | 36m |
| --- | --- | --- | --- |
| Só fundos de 20 a 49 cotistas | 19,2% (370) | 27,9% (405) | 30,3% (433) |
| **20+ cotistas, total** | 17,9% (1.796) | 25,6% (2.078) | 29,0% (2.211) |
| 20+ cotistas, Público Geral | 16,8% (1.039) | 19,3% (1.172) | 21,6% (1.248) |
| 20+ cotistas, Qualificado | 19,3% (757) | 33,7% (906) | 38,5% (963) |

**Conclusão da robustez:** trocar o corte de 50 por 20 ou por 100 cotistas muda o resultado em no máximo 1,4 p.p. O corte de 50 fica como principal. A diferença entre Público Geral e Qualificado em 24 e 36 meses também se mantém com o corte de 20.

**Conferência independente (21/12/2026).** Os arquivos resultados.csv (6.085 linhas) e cdi.csv (752 dias úteis) foram exportados do Colab, e todos os retornos, CDIs e comparações foram recalculados fora dele. Nenhuma divergência: 250 de 1.426, 418 de 1.673 e 510 de 1.778. A conferência cobre as contas, e não o download nem os filtros.

### Ambientes de juros (21 a 23/12/2026)

Critério das fases: a direção das mudanças da própria taxa CDI (SGS 12), anualizada por (1 + taxa diária)^252 − 1. Cada fase começa no dia em que a taxa nova passa a valer.

| Fase | Cota inicial | Cota final | Dias úteis | CDI anualizado, do início ao fim | CDI da fase |
| --- | --- | --- | --- | --- | --- |
| 1. Queda | 30/11/2023 | 09/05/2024 | 109 | 12,15% a 10,65% | 4,72% |
| 2. Parado no menor nível | 09/05/2024 | 19/09/2024 | 94 | 10,40% | 3,76% |
| 3. Alta | 19/09/2024 | 20/06/2025 | 186 | 10,65% a 14,65% | 9,20% |
| 4. Parado no maior nível | 20/06/2025 | 19/03/2026 | 189 | 14,90% | 10,98% |
| 5. Queda | 19/03/2026 | 30/11/2026 | 174 | 14,65% a 13,65% | 9,53% |

As cinco fases multiplicadas dão 44,22%, igual ao CDI de 36 meses.

**Decisão proposta:** acompanhar em todas as fases os mesmos 1.778 fundos de 30/11/2023, para que a entrada de fundos novos não altere a comparação. Quem some no meio de uma fase é medido até a última cota.

Limitações: são só cinco fases, com durações diferentes, e o menor nível (10,40%) é baixo apenas em relação a este período. Uma associação entre fase e resultado não prova que os juros sejam a causa.

**Hipótese da autoria, antes de discutirmos o resultado (23/12/2026):** os fundos foram melhor quando os juros estavam baixos, ou seja, em queda. Ela se divide em duas perguntas: nível baixo (fase 2) e direção de queda (fases 1 e 5).

Obtenção das cotas nas viradas de fase (23/12/2026): o site da CVM recusou o download pelo Colab (erro 403). Os arquivos de 05/2024, 09/2024, 06/2025 e 03/2026 foram baixados pelo navegador e enviados ao Colab.

**Resultado por fase de juros (23/12/2026)**

| Fase | CDI anualizado médio | Fundos | Bateram o CDI | Público Geral | Qualificado | Excesso mediano |
| --- | --- | --- | --- | --- | --- | --- |
| 1. Queda | 11,2% | 1.778 | 32,5% | 23,0% | 46,4% | −1,31 p.p. |
| 2. Parado no menor nível | 10,4% | 1.737 | **55,2%** | 45,9% | 69,0% | +0,30 p.p. |
| 3. Alta | 12,7% | 1.695 | 37,3% | 31,7% | 45,5% | −0,76 p.p. |
| 4. Parado no maior nível | 14,9% | 1.532 | 31,7% | 29,2% | 35,4% | −1,54 p.p. |
| 5. Queda | 14,1% | 1.389 | 27,2% | 24,1% | 32,3% | −1,98 p.p. |

O excesso mediano é o da fase inteira, não anualizado.

Leitura: a hipótese se confirmou em parte. Quanto ao nível, a fase de juros mais baixos foi a melhor, e a única em que mais da metade dos fundos bateu o CDI. Quanto à direção, as duas fases de queda ficaram abaixo da fase de alta. O Qualificado superou o Público Geral nas cinco fases.

Cuidados: são só cinco fases, então a relação é uma associação, e não prova de causa. A fase 2 também é a mais curta (94 dias úteis), e em prazos curtos os custos e a diferença para o CDI têm menos tempo para se acumular. Bolsa, câmbio e outros fatores não foram controlados. A relação com o nível também não é perfeita: a fase 3 tem juros maiores que a 1 e resultado melhor.

**Correção de 23/12/2026: cotas zeradas.** Na conferência do fases.csv apareceram fundos com retorno de −100%. Causa: a célula que buscou as cotas nas viradas de fase não descartava cota igual a zero, que alguns fundos informam no encerramento. São 21 cotas zeradas nas quatro viradas. Agora elas são tratadas como vazias, e o fundo é medido até a última cota válida. As proporções mudaram no máximo 0,1 p.p. (antes: 32,4 / 55,1 / 37,2 / 31,6 / 27,2). A tabela acima já está corrigida.

Pendência: Gávea Macro PVT (25422714000119) e Gávea Macro Seleção (25682163000122) têm cota zero em 30/11/2026 e hoje contam como “não bateu” nos três horizontes e na fase 5. Falta achar a última cota válida deles. Se os dois tivessem batido o CDI, os resultados principais passariam de 17,5 / 25,0 / 28,7 para 17,7 / 25,1 / 28,8. No teste com corte de 20 cotistas, o UBS Consenso Access (21024134000112) tem cota inicial zero em 24 meses e contou como “bateu”; o efeito é de 1 fundo em 2.078.

Alguns fundos ficam fora de uma fase por não terem cota na virada nem última cota dentro dela: 2, 6, 12 e 7 fundos nas fases 2 a 5.

### Gráficos (23/12/2026)

1. Percentual que bateu o CDI em 12, 24 e 36 meses: 17,5% / 25,0% / 28,7%, universos corrigidos.
2. Percentual que bateu o CDI em cada fase de juros, com os mesmos 1.778 fundos.
3. Distribuição dos retornos em 36 meses, com a linha do CDI (44,2%). Só os 1.290 fundos com cota válida nas duas datas, porque quem fechou tem prazo menor. 21 fundos estão fora da faixa de −40% a 120% e não aparecem.
4. Média e mediana contra o CDI, só fundos com cota válida no início e no fim (tabela abaixo).
5. Distribuição do excesso em 36 meses: 1.776 fundos, incluindo os que fecharam, cada um comparado ao CDI do próprio período. Mediana de −6,2 p.p. 50 fundos estão além de ±60 pontos e não aparecem.

| Prazo | Fundos | Média | Mediana | CDI |
| --- | --- | --- | --- | --- |
| 12m | 1.307 | 7,58% | 9,63% | 14,15% |
| 24m | 1.317 | 23,02% | 25,25% | 30,12% |
| 36m | 1.290 | 36,45% | 36,83% | 44,22% |

Esses valores diferem um pouco das estatísticas complementares, que usam a amostra escolhida em 2026. Aqui os fundos foram escolhidos no início de cada período. Os dois Gávea com cota zero ficam fora dos gráficos 3, 4 e 5.

**Pendência dos fundos Gávea resolvida (23/12/2026).** A última cota acima de zero dos dois é de 12/11/2026: 22,433801 (PVT) e 22,589633 (Seleção), já com patrimônio zerado nesse dia.

| Horizonte | PVT | Seleção | CDI até 12/11/2026 |
| --- | --- | --- | --- |
| 12m | 8,54% | 8,78% | 13,52% |
| 24m | 13,18% | 13,67% | 29,39% |
| 36m | 22,44% | 23,11% | 43,42% |

Nenhum dos dois bateu o CDI, então os resultados de 17,5% / 25,0% / 28,7% não mudam. Na fase 5, o Seleção ficou praticamente empatado com o CDI (9,03% contra 8,92%). Contá-lo como vencedor mudaria a fase de 27,2% para 27,3%; ele foi mantido como “não bateu”.

Notebook recebido em 23/12/2026. Os resultados das três células de envio de arquivos foram apagados da cópia para o GitHub, porque guardavam os arquivos inteiros (239 MB). O código e os gráficos não foram alterados. O [relatório](../relatorio/relatorio.pdf) foi iniciado na mesma data.

**Teste das hipóteses sobre Qualificado e Público Geral (23/12/2026).** Feito pelo Claude com o arquivo resultados.csv, fora do notebook, na amostra principal (50 cotistas ou mais). O tipo do fundo foi identificado pelo nome: “crédito privado” (e as abreviações “cred priv” e “CP”) e “exterior” (e “IE”). Cada linha mostra a proporção que bateu o CDI.

| Grupo | 12 meses | 24 meses | 36 meses |
| --- | --- | --- | --- |
| Qualificado, crédito privado | 17,9% de 117 | 45,3% de 214 | 62,8% de 234 |
| Público Geral, crédito privado | 8,1% de 74 | 10,2% de 98 | 40,4% de 99 |
| Qualificado, demais | 20,2% de 440 | 29,1% de 464 | 28,0% de 486 |
| Público Geral, demais | 16,9% de 795 | 19,6% de 897 | 19,5% de 959 |
| Qualificado, exterior | 12,3% de 57 | 14,3% de 112 | 41,6% de 137 |
| Qualificado, sem exterior | 20,6% de 500 | 38,2% de 566 | 38,8% de 583 |

Decisão: o relatório apresenta três hipóteses (crédito privado, taxas e liberdade para investir), sem escolher uma. A das taxas não foi testada por falta de dados.

**Teste dos maiores fundos (23/12/2026).** Também feito pelo Claude com o resultados.csv, na amostra principal. Entre os 100 fundos com maior patrimônio líquido na data inicial, bateram o CDI 20 em 12 meses, 23 em 24 meses e 23 em 36 meses. O resultado entrou na conclusão do relatório.

**Revisão formal do relatório (29/12/2026).** O texto do relatório foi reescrito em linguagem formal, a pedido da autoria, sem alteração de resultados. Os cinco gráficos foram refeitos pelo Claude com o mesmo código e os mesmos dados, mudando somente títulos, legendas e notas. A cópia do notebook para o GitHub recebeu esses novos textos e imagens. A seção 4 passou a explicar que o corte de 50 cotistas serve principalmente para excluir os masters sem “MASTER” no nome. A seção 8 passou a informar quantos fundos havia em cada ponta das fases: 1.778 na primeira e 1.389 na última.

**Revisão crítica do relatório (29/12/2026).** O Claude revisou o texto como especialista em economia, e um agente corrigiu os 19 pontos de redação e conceito. Por decisão da autoria, nenhum dado, tabela ou gráfico foi alterado. Principais correções:

- A taxa livre de risco foi redefinida, com a inclusão do prêmio de risco.
- O texto passou a dizer que superar o CDI não prova que o risco foi compensado.
- O argumento sobre o nível do CDI foi reformulado, porque parte da carteira dos fundos também pode render perto do CDI.
- Foram definidos os investidores profissional e qualificado, conforme a Resolução CVM nº 30.
- Novas limitações: ausência de ajuste pelo risco, possível contagem repetida de carteiras, CDI como referência única, amortizações e falta de testes estatísticos.
- Foi criada a seção Referências, com a norma da CVM e cinco estudos.

**Fundos com retorno suspeito: decisão da autoria em 29/12/2026.** Os fundos BB Multiestratégia LP Funci e BTG Pactual Tactical Bonds Pre foram mantidos na amostra, sem alteração dos resultados, e o caso foi declarado nas limitações do relatório. A causa não foi confirmada.

**Segunda revisão crítica (29/12/2026).** A autoria decidiu manter a pesquisa como está, sem novas análises, e declarar no texto o que foi e o que não foi feito. A seção 10 do relatório recebeu uma tabela com essa distinção. Em seguida, um agente levantou 26 novas críticas e outro ajustou o texto: 22 foram aplicadas e 4, aplicadas em parte. Nenhum resultado foi alterado. Principais ajustes:

- O teste dos fundos com “exterior” no nome passou a ser descrito como não conclusivo, porque a relação se inverte em 36 meses.
- O resultado misto do crédito privado em 24 meses foi declarado.
- A duração menor da fase de juros estáveis no menor nível foi apresentada como explicação alternativa para o resultado dessa fase.
- A análise dos 100 maiores fundos passou da conclusão para a seção 7.
- A seção Reprodutibilidade passou a declarar o que foi feito no Colab e o que foi feito com o Claude.
- As Referências passaram a incluir a Resolução CVM nº 175 e as bases de dados da CVM e do Banco Central.

## Hipóteses, validações externas e pendências

**Hipóteses para a tendência do piloto (20% → 45% → 60%), a testar, não conclusões:**

1. Viés de sobrevivência: os maiores fundos de hoje cresceram em parte porque foram bem, e os que foram mal encolheram ou fecharam.
2. Nível dos juros: o período de 12 meses teve o CDI mais alto (14,15% contra 10,8% no primeiro ano).
3. Conjuntura: nos 12 meses até 30/11/2026 nenhum indicador acompanhado bateu o CDI (14,09%), com IMA Geral em 13,15%, Ibovespa em 12,12%, ouro em −14,18% e IHFA em 5,96% no ano ([Elos Ayta, via O Tempo](https://www.otempo.com.br/economia/2026/12/1/investimentos-bolsa-rouba-a-cena-em-novembro-mas-cdi-segue-soberano-no-ano-confira-ranking)). As hipóteses 2 e 3 se misturam e só se separam com mais períodos.

**Validações externas:**

- CDI de 12 meses: 14,15% no cálculo próprio contra 14,09% na Elos Ayta. A diferença é de cerca de um dia de CDI, provavelmente por janela de datas diferente.
- Os retornos e as 60 comparações com o CDI do piloto foram conferidos linha por linha.

**Pendências:**

- [ ] Conferir o CDI acumulado na Calculadora do Cidadão do Banco Central (não realizado)
- [x] Reproduzir o piloto em Python (feito em 21/12/2026, mesmos resultados do Excel)
- [x] Ampliar para os 100 maiores e tratar o viés de sobrevivência com o histórico de fundos encerrados (feito em 21/12/2026)
- [x] Teste de robustez: por público-alvo e com cortes de 20 e 100 cotistas (feito em 21/12/2026)

## Registro cronológico do início do projeto (12 a 21/12/2026)

| Data | O que foi feito | Números registrados |
| --- | --- | --- |
| 12/12/2026 | Plano da pesquisa em 4 passos; download do cadastro, do Informe Diário e do CDI | Série do CDI com 752 dias úteis (30/11/2023 a 27/11/2026) |
| 12/12/2026 | Importação do cadastro no Excel e correções de patrimônio e CNPJ | 26.305 classes em funcionamento (todas as classificações); 13.607 multimercados; 57 sem patrimônio informado, todos fundos novos |
| 13/12/2026 | Informe Diário de 30/11/2026 cruzado com o cadastro e filtrado | 25.630 linhas; 13.531 multimercados; 3.151 após exclusivos e público; 1.271 após MASTER e 50 cotistas |
| 13/12/2026 | Cotas das outras datas via PROCX | 25.232 linhas no Informe Diário em 28/11/2025; os 20 fundos do piloto encontrados nas quatro datas |
| 13/12/2026 | Retornos, CDI e comparação | CDI 14,15%, 30,12% e 44,22%; fundos acima do CDI: 20%, 45% e 60% |
| 21/12/2026 | Início do Python (Google Colab), refazendo o piloto | Informe Diário 202611 com 486.901 linhas no mês e 25.661 em 30/11/2026; cadastro com 13.602 multimercados; 13.534 multimercados com cota e 1.265 na amostra final; mesmos 20 fundos do Excel. Linhas no Informe Diário: 25.232 em 28/11/2025, 25.722 em 29/11/2024 e 25.626 em 30/11/2023; nenhum dos 20 fundos sem cota; CDI pela API do Banco Central (752 dias úteis); piloto reproduzido em Python: 20%, 45% e 60% |
