"""Pixel metrics for comparing M2 candidate masks against binary references.

Reference masks must be human-reviewed, single-channel PNGs with values 0/255
and the same dimensions as their source images. The script never creates labels.
"""
from __future__ import annotations
import argparse, csv
from pathlib import Path
import cv2
import numpy as np

def binary_metrics(prediction: np.ndarray, reference: np.ndarray) -> dict[str, float | int]:
    if prediction.shape != reference.shape:
        raise ValueError(f"Dimensões incompatíveis: previsão {prediction.shape}, referência {reference.shape}.")
    if not set(np.unique(prediction).tolist()).issubset({0,255}) or not set(np.unique(reference).tolist()).issubset({0,255}):
        raise ValueError("Previsão e referência devem conter somente 0 e 255.")
    pred, ref = prediction == 255, reference == 255
    tp=int(np.count_nonzero(pred & ref)); fp=int(np.count_nonzero(pred & ~ref)); fn=int(np.count_nonzero(~pred & ref))
    union=tp+fp+fn; iou=tp/union if union else 1.0
    denom=2*tp+fp+fn; dice=2*tp/denom if denom else 1.0
    pd=tp+fp; rd=tp+fn
    precision=tp/pd if pd else (1.0 if not rd else 0.0)
    recall=tp/rd if rd else (1.0 if not pd else 0.0)
    f1=2*precision*recall/(precision+recall) if precision+recall else 0.0
    return {"tp_px":tp,"fp_px":fp,"fn_px":fn,"iou":iou,"dice":dice,"precision":precision,"recall":recall,"f1":f1}

def load_binary_mask(path: Path) -> np.ndarray:
    mask=cv2.imread(str(path),cv2.IMREAD_GRAYSCALE)
    if mask is None: raise ValueError(f"Máscara ausente ou ilegível: {path}")
    values=set(np.unique(mask).tolist())
    if not values.issubset({0,255}): raise ValueError(f"Máscara não binária (valores {sorted(values)}): {path}")
    return mask

def evaluate(input_dir: Path, reference_dir: Path, predictions_dir: Path) -> list[dict]:
    images=sorted(p for p in input_dir.iterdir() if p.is_file() and p.suffix.lower() in {".png",".jpg",".jpeg"})
    if not images: raise ValueError(f"Nenhuma imagem de entrada encontrada em {input_dir}")
    missing=[f"{p.stem}.png" for p in images if not (reference_dir/f"{p.stem}.png").is_file()]
    if missing: raise ValueError("Máscaras de referência faltantes: "+", ".join(missing)+". Adicione anotações binárias revisadas pela equipe; este avaliador não gera rótulos.")
    rows=[]
    for image in images:
        reference=load_binary_mask(reference_dir/f"{image.stem}.png")
        for config in ("A","B"):
            prediction=load_binary_mask(predictions_dir/f"{image.stem}_mask_{config}.png")
            if prediction.shape != reference.shape: raise ValueError(f"Dimensões incompatíveis em {image.name}/{config}.")
            rows.append({"image_id":image.name,"configuration":config,"reference_mask":f"{image.stem}.png",**binary_metrics(prediction,reference)})
    return rows

def main() -> int:
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input",type=Path,default=Path("images/input"))
    parser.add_argument("--references",type=Path,default=Path("images/reference_masks"))
    parser.add_argument("--predictions",type=Path,default=Path("images/results_m2"))
    parser.add_argument("--output",type=Path,default=Path("results/m3/mask_metrics.csv"))
    args=parser.parse_args()
    try: rows=evaluate(args.input,args.references,args.predictions)
    except (OSError,ValueError) as exc: parser.error(str(exc))
    args.output.parent.mkdir(parents=True,exist_ok=True)
    fields=["image_id","configuration","reference_mask","tp_px","fp_px","fn_px","iou","dice","precision","recall","f1"]
    with args.output.open("w",newline="",encoding="utf-8-sig") as handle:
        writer=csv.DictWriter(handle,fieldnames=fields); writer.writeheader(); writer.writerows(rows)
    print(f"Métricas gravadas em {args.output} ({len(rows)} linhas).")
    return 0
if __name__ == "__main__": raise SystemExit(main())
