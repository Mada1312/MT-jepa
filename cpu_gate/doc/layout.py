"""Check print bounds and write a small QA contact sheet, outside delivered results."""
from pathlib import Path
import fitz
from PIL import Image
import sys
pdf=fitz.open('output/JEPA-GLN-V3-CPU-Report-AR.pdf')
assert len(pdf)==7,len(pdf)
sheet=Image.new('RGB',(4*304,2*432),'#d7e1e4')
for i,page in enumerate(pdf):
    blocks=page.get_text('blocks')
    last=max(b[3] for b in blocks if b[1]<page.rect.height-54)
    print('sheet',i+1,'content bottom',round(last,1),'height',round(page.rect.height,1))
    assert last < page.rect.height-33
    px=page.get_pixmap(matrix=fitz.Matrix(.50,.50),alpha=False)
    sheet.paste(Image.frombytes('RGB',(px.width,px.height),px.samples),(i%4*304,i//4*432))
sheet.save('bin/layout.png')
