# Dados externos: Facade390

Para avaliação com referência anotada, foi usado o conjunto Facade390, publicado em [KG-TSI-Civil/CrackSAM](https://github.com/KG-TSI-Civil/CrackSAM), que fornece o [download do Facade390](https://drive.google.com/file/d/1P1b15kRQpVcT7cNDzZB_1vFTrN0WKPB_/view) e informa licença **CC BY 4.0** para Road420 e Facade390. Consulte [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) e preserve a atribuição da fonte. A consolidação [OpenCrack](https://github.com/fadeevla/OpenCrack) lista Facade390 com 364 imagens após deduplicação e observa que o lançamento não tem publicação associada; por isso, este trabalho referencia diretamente a fonte/distribuidor.

O arquivo original tem SHA-256 `44604A46956F923BF73B32910A650E247201011BE7161DA97B7893E2BD047EE1`. O ZIP de 107 MB não foi versionado neste repositório; baixe pelo link acima e confira o hash antes de extrair. Ele contém `images/`, `images_HR/` e `masks/`, com 390 arquivos em cada diretório. A avaliação usou `images/` e `masks/`, pares de 448×448 px com o mesmo nome. `images_HR/` não foi usado por não corresponder à resolução das máscaras.

## Citação e alterações

Ge, K., Wang, C., Guo, Y. T., Tang, Y. S., Hu, Z. Z., & Chen, H. B. (2024). *Fine-tuning vision foundation model for crack segmentation in civil infrastructures*. Construction and Building Materials, 431, 136573. [https://doi.org/10.1016/j.conbuildmat.2024.136573](https://doi.org/10.1016/j.conbuildmat.2024.136573).

As máscaras JPEG foram convertidas em rótulos binários somente em memória pelo corte `>127` (rachadura=255, fundo=0), para neutralizar artefatos de compressão. Resultados e exemplos pertencem a este experimento; as anotações originais são atribuídas ao dataset.

## Reproduzir

Baixe o Facade390, confira o SHA-256, extraia em `data/external/Facade390` e execute:

```bash
python src/evaluate_external_facade.py --images data/external/Facade390/images --masks data/external/Facade390/masks
```

O avaliador também aceita extração local fora do repositório. Não é necessário instalar modelos de aprendizado profundo.
