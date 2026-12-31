"""Synthetic industry adoption trend demo; run from repository root."""
import csv, json
from pathlib import Path
from statistics import mean

ROOT = Path(__file__).resolve().parents[1]

def read_rows(path=ROOT/'data/adoption_demo.csv'):
    with open(path, newline='', encoding='utf-8') as f:
        return [dict(industry=r['industry'],year=int(r['year']),actual_pct=float(r['actual_pct']),planned_pct=float(r['planned_pct'])) for r in csv.DictReader(f)]

def ols(points):
    if len(points)<2: raise ValueError('At least two observations required')
    x,y=zip(*points); mx,my=mean(x),mean(y)
    denom=sum((i-mx)**2 for i in x)
    if not denom: raise ValueError('Years must vary')
    slope=sum((i-mx)*(j-my) for i,j in points)/denom
    return my-slope*mx,slope

def predict(model,year):
    a,b=model
    return min(100,max(0,a+b*year))

def summarize(rows):
    result={}
    for name in sorted({r['industry'] for r in rows}):
        series=sorted((r for r in rows if r['industry']==name),key=lambda r:r['year'])
        points=[(r['year'],r['actual_pct']) for r in series]
        train,holdout=points[:-1],points[-1]
        fit=ols(points); earlier=ols(train)
        year,value=holdout
        result[name]={'history':series,'slope_pp':round(fit[1],2),
            'forecast': [{'year':year+i,'value':round(predict(fit,year+i),1)} for i in (1,2,3)],
            'holdout_actual':value,'holdout_prediction':round(predict(earlier,year),1),
            'trend_error':round(abs(predict(earlier,year)-value),2),
            'baseline_error':round(abs(train[-1][1]-value),2)}
    return result

if __name__=='__main__':
    result=summarize(read_rows())
    out=ROOT/'outputs/summary.json'; out.parent.mkdir(exist_ok=True)
    out.write_text(json.dumps(result,indent=2))
    for name,s in result.items():
        print(f"{name:25} slope {s['slope_pp']:5.2f} pp/year | holdout error {s['trend_error']:4.2f} pp | baseline {s['baseline_error']:4.2f} pp")
