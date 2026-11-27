# Detecção de Rachaduras em Paredes — M3-A

Projeto Aplicado Longitudinal da disciplina de Processamento de Imagens. Grupo 15 — UNIVALI.

## Integrantes

- Gustavo Koerich Cardoso
- Iago Fermiano Orsi
- Igor Orsi Dalagnello

## Problema e escopo

O projeto investiga técnicas de processamento digital de imagens para localizar e destacar possíveis rachaduras em paredes. Na M1 foi desenvolvido um baseline Canny; na M2, um pipeline de realce morfológico, segmentação, filtragem e componentes conectados. O resultado é uma máscara candidata para inspeção visual, não um diagnóstico de segurança estrutural.

## Estado M3-A

- Reprodução dos resultados descritivos da M2 nas cinco imagens originais.
- Avaliação exploratória no conjunto externo Facade390: 390 pares imagem/máscara.
- Métricas pixel a pixel (IoU, Dice, precisão, revocação e F1) e ablações de limiar, kernel, área e razão de aspecto.
- Protocolo e resultados agregados publicados em `results/m3/`.
- Ferramenta de avaliação de máscaras de referência em `src/evaluate_masks.py`.

**Limitações importantes:** as cinco imagens originais não têm máscaras de referência e a origem/licença delas ainda precisa ser confirmada. Os números Facade390 são avaliação externa exploratória e não substituem métricas nas cinco fotos do projeto. O Facade390 não contém imagens inteiras sem rachaduras, portanto não permite estimar taxa de falso alarme por imagem sem rachadura. As contribuições individuais estão pendentes de confirmação pelos integrantes. Esta branch documenta a entrega técnica M3-A; vídeo e slides da M3-B não estão incluídos.

## Pipeline

Imagem → escala de cinza → filtro Gaussiano → black-hat morfológico → limiarização → fechamento morfológico → componentes conectados → filtragem por área → máscara final e características. Canny é executado separadamente como baseline.

## Instalação e execução M2

Requisitos: Python 3.10+, OpenCV e NumPy.

```bash
pip install -r requirements.txt
python src/main.py
```

Para escolher diretórios:

```bash
python src/main.py --input images/input --output images/results_m2
```

## Resultados M2 nas cinco imagens

A comparação entre os limiares A=12 e B=24 reduziu os pixels candidatos em 87,49% (204.555 para 25.591) e os componentes em 90,69% (5.381 para 501). Estes são descritores das saídas, não medidas de acurácia, pois não existem máscaras de referência para as cinco imagens. Dados por imagem: [descriptive_comparison.csv](results/m3/descriptive_comparison.csv). Resumo: [descriptive_summary.json](results/m3/descriptive_summary.json).

## Avaliação externa Facade390

Resultado agregado da configuração B (black-hat, limiar 24, kernel 9, área mínima 12): micro-IoU 0,1911; micro-Dice 0,3209; precisão 0,3163; revocação 0,3257. A baseline Canny teve micro-IoU 0,0905. São resultados específicos deste conjunto e protocolo, não desempenho esperado em qualquer parede.

- [Métricas agregadas](results/m3/facade390/aggregate_metrics.csv)
- [Protocolo](results/m3/facade390/protocol.json)
- [Atribuição e licença](docs/attribution_facade390.md)

O arquivo Facade390.zip (107 MB) não foi incluído no GitHub. Obtenha-o pelo link e confira o SHA-256 descritos em [docs/attribution_facade390.md](docs/attribution_facade390.md) antes de extrair. O hash é `44604A46956F923BF73B32910A650E247201011BE7161DA97B7893E2BD047EE1`.

## Documentação

- [Proposta M1](docs/proposta.md)
- [Revisão M1 e plano M2](docs/revisao_m1_plano_m2.md)
- [Dataset e protocolo](docs/dataset.md)
- [Relatório M2](docs/relatorio_m2.md)
- [Atribuição Facade390](docs/attribution_facade390.md)
- [Contribuições M3-A (pendentes de confirmação)](docs/contribuicoes_m3.csv)

## Uso de IA

ChatGPT foi usado como apoio à implementação do avaliador, execução dos experimentos e redação da documentação. Os integrantes devem revisar e compreender o código, validar os resultados e registrar as contribuições efetivamente realizadas.

## Referências

- OpenCV Documentation: https://docs.opencv.org/
- Gonzalez e Woods — Digital Image Processing.
- Bradski e Kaehler — Learning OpenCV.
- [KG-TSI-Civil/CrackSAM — Facade390](https://github.com/KG-TSI-Civil/CrackSAM)

Vídeo M2: https://youtu.be/BmqG4DorHOQ
