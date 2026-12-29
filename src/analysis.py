from collections import defaultdict, Counter
from scipy.stats import binomtest
from .data import date

def segments(games):
    groups = defaultdict(lambda: defaultdict(list))
    for r in games:
        w,b = r['white_rating'],r['black_rating']
        diff = abs(w-b)
        mean = (w+b)/2
        # Условный запас времени на 40 ходов одного игрока.
        seconds = r['minutes']*60 + r['seconds']*40
        gap = '0–49' if diff<50 else '50–149' if diff<150 else '150–299' if diff<300 else '300+'
        level = 'до 1400' if mean<1400 else '1400–1799' if mean<1800 else 'от 1800'
        clock = 'до 10 мин' if seconds<600 else '10–29 мин' if seconds<1800 else 'от 30 мин'
        mode = 'Рейтинговая' if r['rated']=='true' else 'Обычная'
        for name,key in [('gap',gap),('level',level),('clock',clock),('mode',mode)]:
            groups[name][key].append(r)
    result = {}
    for name,values in groups.items():
        result[name] = []
        for key,rows in values.items():
            diff = [r for r in rows if r['white_rating']!=r['black_rating']]
            wins = sum((r['white_rating']>r['black_rating'])==(r['winner']=='white') for r in diff)
            result[name].append(dict(group=key,n=len(rows),unequal=len(diff),fav=wins/len(diff),
                white=sum(r['winner']=='white' for r in rows)/len(rows)))
    return result

def cohorts(games):
    months = defaultdict(set)
    for r in games:
        month = date(r['created_at'])[:7]
        months[r['white_id']].add(month)
        months[r['black_id']].add(month)
    result = defaultdict(list)
    for seen in months.values():
        start = min(seen)
        year,month = map(int,start.split('-'))
        following = f'{year+month//12}-{month%12+1:02d}'
        if following < date(games[-1]['created_at'])[:7]:
            result[start].append(following in seen)
    return [dict(month=m,n=len(v),back=sum(v),share=sum(v)/len(v)) for m,v in sorted(result.items())]

def hypothesis(games,favorite):
    used = set()
    wins = 0
    n = 0
    for r in games:
        gap = r['white_rating']-r['black_rating']
        if favorite and gap==0:
            continue
        if r['white_id'] in used or r['black_id'] in used:
            continue
        used.update([r['white_id'],r['black_id']])
        side = 'black' if favorite and gap<0 else 'white'
        wins += r['winner']==side
        n += 1
    p = binomtest(wins,n,0.5,alternative='greater').pvalue
    ci = binomtest(wins,n).proportion_ci(confidence_level=0.95,method='wilson')
    return dict(n=n,wins=wins,share=wins/n,effect=wins/n-0.5,
                low=ci.low-0.5,high=ci.high-0.5,p=p)

def analyze(games):
    tests = [hypothesis(games,True),hypothesis(games,False)]
    small,big = sorted(tests,key=lambda r:r['p'])
    small['holm'] = min(1,small['p']*2)
    big['holm'] = max(small['holm'],big['p'])
    return dict(tests=tests,segments=segments(games),cohorts=cohorts(games),
                outcomes=dict(Counter(r['winner'] for r in games)))
