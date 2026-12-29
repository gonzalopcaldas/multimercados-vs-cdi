# Desempenho dos fundos multimercado brasileiros em relação ao CDI

**Autoria:** Gonzalo Pereira Caldas

Esta pesquisa mede a proporção de fundos multimercado brasileiros cuja rentabilidade superou o CDI acumulado em horizontes de 12, 24 e 36 meses, todos encerrados em 30/11/2026. A amostra foi definida na data inicial de cada horizonte e inclui os fundos que encerraram suas atividades ao longo do período, de modo a reduzir o viés de sobrevivência.

| Horizonte | Fundos na data inicial | CDI acumulado | Superaram o CDI |
| --- | --- | --- | --- |
| 12 meses | 1.426 | 14,15% | **17,5%** |
| 24 meses | 1.673 | 30,12% | **25,0%** |
| 36 meses | 1.778 | 44,22% | **28,7%** |

![Proporção de fundos que superaram o CDI em cada horizonte](graficos/grafico1.png)

A comparação considera apenas os retornos, sem ajuste pelo risco assumido. A seção 10 do relatório distingue o que foi e o que não foi feito.

## Conteúdo

- [`relatorio/relatorio.pdf`](relatorio/relatorio.pdf): texto completo da pesquisa, com método, resultados, limitações e referências.
- [Página online](https://gonzalopcaldas.github.io/multimercados-vs-cdi/): resumo dos resultados com gráficos interativos (arquivo `index.html`).
- [`notebook/multimercados_vs_cdi.ipynb`](notebook/multimercados_vs_cdi.ipynb): código em Python, executado no Google Colab.
- [`codigo/multimercados_vs_cdi.py`](codigo/multimercados_vs_cdi.py): cópia do código do notebook em um arquivo Python comum, sem os resultados.
- [`docs/diario-de-metodologia.md`](docs/diario-de-metodologia.md): registro cronológico das decisões, das datas de obtenção dos dados e das correções, incluindo resultados intermediários.
- [`graficos/`](graficos): os cinco gráficos do relatório.
- [`dados/`](dados): bases geradas pelo notebook.
  - `resultados.csv`: uma linha por fundo e horizonte. Inclui fundos com 20 cotistas ou mais; a amostra principal corresponde a `NR_COTST` igual ou superior a 50.
  - `fases.csv`: uma linha por fundo e fase dos juros. O arquivo é anterior à correção das cotas iguais a zero (realizada na última execução da etapa 5 do notebook). As proporções calculadas diretamente a partir dele diferem em menos de 0,2 ponto percentual das apresentadas no relatório, que já incluem a correção.
  - `cdi.csv`: taxa diária do CDI, da série 12 do Banco Central.

## Fontes

- Comissão de Valores Mobiliários (CVM): [Informe Diário](https://dados.cvm.gov.br/dataset/fi-doc-inf_diario) e [Informação Cadastral](https://dados.cvm.gov.br/dataset/fi-cad).
- Banco Central do Brasil: Sistema Gerenciador de Séries Temporais, série 12.

A CVM atualiza os seus arquivos com frequência. Uma nova execução do notebook pode, portanto, produzir números ligeiramente diferentes.

## Uso de inteligência artificial

Os cálculos principais foram realizados em Python, no Google Colab. Os testes com base na denominação dos fundos, a análise dos 100 fundos de maior patrimônio, a versão final dos gráficos e a página foram elaborados com o assistente de inteligência artificial Claude, também utilizado como apoio na programação, na redação e na revisão do texto.

Esta pesquisa não constitui recomendação de investimento.
