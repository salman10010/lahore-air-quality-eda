"""Export cleaned, model-grid data for the browser edition (no server needed)."""
import sys,json
from pathlib import Path
root=Path(__file__).resolve().parents[1];sys.path.insert(0,str(root))
from filters import load_data,defaults,metric_columns,label,SEASONS,AQI_BANDS
import pandas as pd
x,_=load_data(root/'data'); cols=['time']+metric_columns(x); output=root/'docs';output.mkdir(exist_ok=True)
for year in [2024,2025]:
 d=x.loc[x.time.dt.year.eq(year),cols].copy();d['time']=d.time.dt.strftime('%Y-%m-%dT%H:%M:%S');d.to_csv(output/f'data-{year}.csv',index=False)
config={'defaults':defaults(x),'seasons':['All seasons']+SEASONS,'bands':AQI_BANDS,'metrics':[{'id':m,'label':label(m)} for m in metric_columns(x)],'total':len(x),'columns':cols}
(output/'config.json').write_text(json.dumps(config,ensure_ascii=False,indent=2))
print('Exported',len(x),'hourly observations with',len(cols),'source columns into the browser edition.')
