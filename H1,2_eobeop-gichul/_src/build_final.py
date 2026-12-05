# 한쪽 2문제 최종 레이아웃 빌드 (cwd = _src 사본 디렉터리, build_all3.py 필요)
import build_all3 as B, json
B.COMBOS[:]=[('10.5',l) for l in ('2.8','2.6','2.4','2.2','2.0','1.9')]+[('10',l) for l in ('2.4','2.2','2.0','1.9')]+[('9.5',l) for l in ('2.2','2.0','1.9','1.8','1.7','1.6','1.5','1.4','1.3')]
B.RW,B.LW='50mm','120mm'
B.EXTRA+='.pass{font-size:var(--pf,9.5pt)!important}.tr{font-size:6pt!important;line-height:1.7!important}.voc{font-size:6.5pt!important;line-height:1.45!important;column-count:2;column-gap:2mm}.vw{break-inside:avoid}.pg{padding:10mm 20mm 9mm!important}.row{border-bottom:none!important}.rcol{border-left:.6px solid #b4b9c4!important}'
# 사용: build 함수 호출부는 build_all3.py 하단 참고 (final_g1.json/final_g2.json -> out/p1.pdf, out/p2.pdf)
