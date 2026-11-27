"""Avaliação pixel a pixel do pipeline M2 no benchmark externo Facade390."""
from __future__ import annotations
import argparse, csv
from pathlib import Path
import cv2
import numpy as np
from evaluate_masks import binary_metrics

CONFIGS = {
 "canny_50_150": ("canny",0,9,0,0.0),
 "A_t12_k9_area12": ("blackhat",12,9,12,0.0),
 "B_t24_k9_area12": ("blackhat",24,9,12,0.0),
 "B_t24_k7_area12": ("blackhat",24,7,12,0.0),
 "B_t24_k11_area12": ("blackhat",24,11,12,0.0),
 "B_t24_k9_no_area_filter": ("blackhat",24,9,1,0.0),
 "B_t24_k9_aspect3": ("blackhat",24,9,12,3.0),
}

def predict(image, cfg):
    method, threshold, size, min_area, min_aspect = cfg
    gray=cv2.cvtColor(image,cv2.COLOR_BGR2GRAY)
    blur=cv2.GaussianBlur(gray,(5,5),0)
    if method=="canny":
        edges=cv2.Canny(blur,50,150)
        n,_=cv2.connectedComponents(edges,connectivity=8)
        return edges,max(0,n-1)
    kernel=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(size,size))
    blackhat=cv2.morphologyEx(blur,cv2.MORPH_BLACKHAT,kernel)
    _,binary=cv2.threshold(blackhat,threshold,255,cv2.THRESH_BINARY)
    close=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(3,3))
    closed=cv2.morphologyEx(binary,cv2.MORPH_CLOSE,close,iterations=1)
    count,labels,stats,_=cv2.connectedComponentsWithStats(closed,connectivity=8)
    out=np.zeros_like(closed); kept=0
    for i in range(1,count):
        x,y,w,h,area=stats[i]
        aspect=max(w,h)/max(1,min(w,h))
        if area>=min_area and aspect>=min_aspect:
            out[labels==i]=255; kept+=1
    return out,kept

def evaluate(images_dir,masks_dir,out_dir):
    paths=sorted(images_dir.glob("*.jpg"))
    if not paths: raise ValueError(f"Nenhuma imagem JPG em {images_dir}")
    missing=[p.name for p in paths if not (masks_dir/p.name).is_file()]
    if missing: raise ValueError("Máscaras ausentes: "+", ".join(missing[:10]))
    rows=[]; sums={}
    for path in paths:
        image=cv2.imread(str(path),cv2.IMREAD_COLOR)
        mask=cv2.imread(str(masks_dir/path.name),cv2.IMREAD_GRAYSCALE)
        if image is None or mask is None: raise ValueError(f"Par ilegível: {path.name}")
        if image.shape[:2]!=mask.shape: raise ValueError(f"Dimensões incompatíveis: {path.name}")
        _,ref=cv2.threshold(mask,127,255,cv2.THRESH_BINARY)
        for name,cfg in CONFIGS.items():
            pred,ncomp=predict(image,cfg); m=binary_metrics(pred,ref)
            row={"image_id":path.name,"configuration":name,"reference_positive_pixels":int(np.count_nonzero(ref)),"predicted_positive_pixels":int(np.count_nonzero(pred)),"component_count":ncomp,**m}
            rows.append(row)
            a=sums.setdefault(name,{k:0 for k in ("tp_px","fp_px","fn_px","component_count","reference_positive_pixels","predicted_positive_pixels")})
            for k in a: a[k]+=int(row[k])
    aggregates=[]
    for name,a in sums.items():
        tp,fp,fn=a["tp_px"],a["fp_px"],a["fn_px"]; subset=[r for r in rows if r["configuration"]==name]
        aggregates.append({"configuration":name,"images":len(subset),**a,
          "micro_iou":tp/(tp+fp+fn) if tp+fp+fn else 1.0,
          "micro_dice":2*tp/(2*tp+fp+fn) if 2*tp+fp+fn else 1.0,
          "micro_precision":tp/(tp+fp) if tp+fp else 1.0,
          "micro_recall":tp/(tp+fn) if tp+fn else 1.0,
          "macro_iou":float(np.mean([r["iou"] for r in subset])),
          "macro_dice":float(np.mean([r["dice"] for r in subset])),
          "macro_precision":float(np.mean([r["precision"] for r in subset])),
          "macro_recall":float(np.mean([r["recall"] for r in subset]))})
    out_dir.mkdir(parents=True,exist_ok=True)
    for name,data in [("per_image_metrics.csv",rows),("aggregate_metrics.csv",aggregates)]:
        with (out_dir/name).open("w",newline="",encoding="utf-8-sig") as f:
            w=csv.DictWriter(f,fieldnames=list(data[0])); w.writeheader(); w.writerows(data)
    return rows,aggregates

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--images",type=Path,required=True); p.add_argument("--masks",type=Path,required=True)
    p.add_argument("--output",type=Path,default=Path("results/m3/facade390")); a=p.parse_args()
    try: rows,agg=evaluate(a.images,a.masks,a.output)
    except (OSError,ValueError) as e: p.error(str(e))
    print(f"Avaliados {len(rows)//len(CONFIGS)} pares, {len(rows)} medições; resultados em {a.output}")
if __name__=="__main__": main()
