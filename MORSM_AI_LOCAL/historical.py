"""Read-only parser of the historical Colab Markdown reports (historico/). Used ONLY for side-by-side
descriptive comparison; historical values never enter local estimates or fits."""
import re
from pathlib import Path
import pandas as pd

def _cells(line):
    return [c.strip().replace('\\|','|') for c in re.split(r'(?<!\\)\|',line.strip())[1:-1]]

def tables(path):
    lines=Path(path).read_text(encoding='utf-8').splitlines();out=[];i=0
    while i<len(lines)-1:
        if lines[i].startswith('|') and re.fullmatch(r'\|(\s*-{3,}\s*\|)+',lines[i+1].strip()):
            hdr=_cells(lines[i]);rows=[];i+=2
            while i<len(lines) and lines[i].startswith('|'):
                r=_cells(lines[i]);i+=1
                if len(r)==len(hdr):rows.append(r)
            out.append(pd.DataFrame(rows,columns=hdr))
        else:i+=1
    return out

def table_with(path,cols,nrows=None):
    """First table containing all `cols` (and exactly nrows rows if given)."""
    for t in tables(path):
        if set(cols)<=set(t.columns) and (nrows is None or len(t)==nrows):return t.copy()
    raise KeyError(f'No historical table with columns {cols}')

def num(s):
    return pd.to_numeric(s.replace({'ND':None,'':None}),errors='coerce')
