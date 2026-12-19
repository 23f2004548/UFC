"""Walk-forward logistic regression. Use only results from earlier dates."""
import json
from itertools import groupby
from collections import defaultdict
from pathlib import Path
from math import exp, log
from history import archive


def run(events):
    weights = [0., 0., 0.]
    records = defaultdict(lambda: [0, 0, 0])
    hits = baseline = total = loss = 0
    examples = []
    def features(uid):
        n, wins, finish = records[uid]
        return [log(1+n), (wins+2)/(n+4), (finish+1)/(n+4)]
    def vector(a, b):
        return [x-y for x,y in zip(features(a),features(b))]
    def probability(x):
        return 1/(1+exp(-sum(a*b for a,b in zip(weights,x))))
    for day, cards in groupby(sorted(events,key=lambda e:e['day']),key=lambda e:e['day']):
        batch = []
        for card in cards:
            for bout in card['fights']:
                if 'W' not in bout['outcomes']:
                    continue
                a,b = bout['ids']
                x = vector(a,b)
                p = probability(x)
                y = int(bout['outcomes'][0]=='W')
                if day >= '2023-01-01' and min(records[a][0],records[b][0]) >= 3 and p != .5:
                    total += 1
                    hits += (p>.5)==y
                    baseline += .5 if x[1]==0 else int((x[1]>0)==y)
                    loss += (p-y)**2
                    examples.append(dict(id=bout['id'], day=day, pick=a if p>.5 else b,
                                         actual=a if y else b, confidence=round(max(p,1-p)*100,1)))
                batch.append((x,p,y,a,b,bout['method'] in ('KO/TKO','Submission')))
        for x,p,y,a,b,finish in batch:
            for i,v in enumerate(x):
                weights[i] += .04*(y-p)*v
            for uid,won in [(a,y),(b,1-y)]:
                row = records[uid]
                row[0]+=1
                row[1]+=won
                row[2]+=won*finish
    return dict(total=total,hits=hits,baseline=baseline,brier=round(loss/total,4) if total else None,
                examples=examples[-30:][::-1], through=day)


if __name__ == '__main__':
    result = run(archive()['events'].values())
    print({k:v for k,v in result.items() if k!='examples'})
    Path(__file__).resolve().parents[1].joinpath('frontend/app/backtest.json').write_text(json.dumps(result,indent=2)+'\n')
