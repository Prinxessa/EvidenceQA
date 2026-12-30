import json
from pathlib import Path
p=Path('research/expanded')
summary=json.loads((p/'summary.json').read_text())
summary['resources']={}
for key,name in [('mini','MiniLM'),('roberta','RoBERTa')]:
    env=json.loads((p/(key+'-environment.json')).read_text())
    summary['resources'][name]=round(env['peak_rss']/(1048576 if env['system']=='Darwin' else 1024))
Path('Comparison.html').write_text(Path('comparison.template').read_text().replace('__SUMMARY__',json.dumps(summary)))
