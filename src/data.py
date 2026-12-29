import csv
from datetime import datetime, timezone
from pathlib import Path
from collections import Counter
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'results'
DAY = 86400000

def date(ms):
    return datetime.fromtimestamp(ms / 1000, timezone.utc).date().isoformat()

def check(condition, message):
    if not condition:
        raise ValueError(message)

def load():
    with (ROOT/'data/games.csv').open(encoding='utf-8-sig', newline='') as f:
        rows = list(csv.DictReader(f))
    info = {'rows':len(rows), 'columns':len(rows[0])}
    info['missing'] = sum(any(not x.strip() for x in r.values()) for r in rows)
    info['full_duplicates'] = len(rows)-len(set(tuple(r.values()) for r in rows))
    check(info['missing']==0, 'Проверьте пропуски')
    unique = {}
    different_dates = set()
    for r in rows:
        for key in ['white_rating','black_rating','turns']:
            r[key] = int(r[key])
        for key in ['created_at','last_move_at']:
            r[key] = int(float(r[key]))
        r['rated'] = r['rated'].lower()
        r['minutes'],r['seconds'] = map(int,r['increment_code'].split('+'))
        check(r['rated'] in ('true','false'), 'Неизвестный формат партии')
        check(r['winner'] in ('white','black','draw'), 'Неизвестный результат')
        check(0 < r['created_at'] <= r['last_move_at'], 'Проверьте время')
        check(min(r['white_rating'],r['black_rating'])>0,'Некорректный рейтинг')
        check(min(r['minutes'],r['seconds'])>=0, 'Некорректный контроль времени')
        old = unique.get(r['id'])
        if old:
            for k in ['winner','white_id','black_id','white_rating','black_rating','rated','increment_code']:
                check(old[k]==r[k], 'Конфликт повторных записей: '+k)
            if old['created_at'] != r['created_at']:
                different_dates.add(r['id'])
            # В части записей время округлено до 10 000 000 миллисекунд.
            if old['created_at'] % 10000000 or r['created_at'] % 10000000 == 0:
                continue
        unique[r['id']] = r
    info['outliers'] = {}
    for k in ['white_rating','black_rating','minutes','seconds']:
        x = np.array([r[k] for r in rows])
        q1,q3 = np.percentile(x,[25,75])
        limit = 1.5*(q3-q1)
        info['outliers'][k] = int(((x<q1-limit)|(x>q3+limit)).sum())
    info['duplicates'] = len(rows)-len(unique)
    info['dates'] = len(different_dates)
    decisive = [r for r in unique.values() if r['winner']!='draw']
    info['draws'] = len(unique)-len(decisive)
    games = [r for r in decisive if r['white_id']!=r['black_id']]
    info['same_id'] = len(decisive)-len(games)
    games.sort(key=lambda r:r['created_at'])
    info['n'] = len(games)
    info['start'],info['end'] = date(games[0]['created_at']),date(games[-1]['created_at'])
    info['outcomes'] = dict(Counter(r['winner'] for r in games))
    check(len(games)>=5000 and len(info['outcomes'])==2, 'Проверьте состав выборки')
    return games,info

def split(games,start=0.8,stop=1):
    # Разделяю целые дни. Между обучением и проверкой оставляю сутки.
    first = games[int(len(games)*start)]['created_at']//DAY
    last = games[int(len(games)*stop)]['created_at']//DAY if stop<1 else float('inf')
    train = [r for r in games if r['last_move_at']//DAY < first-1]
    test = [r for r in games if first<=r['created_at']//DAY<last]
    check(train and test, 'Пустой временной блок')
    return train,test

if __name__=='__main__':
    print(load()[1])
