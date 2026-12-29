"""Запуск из корня проекта: python -m src.train"""
import csv
import json
import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.tree import DecisionTreeClassifier
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import accuracy_score,confusion_matrix
from sklearn.inspection import permutation_importance
from .data import load,split,date,OUT
from .analysis import analyze
from .features import from_row,rule,NAMES

def arrays(games):
    X = np.array([from_row(r) for r in games])
    y = np.array([int(r['winner']=='white') for r in games])
    return X,y

def models():
    return {
        'Логистическая регрессия':make_pipeline(StandardScaler(),LogisticRegression(max_iter=500)),
        'Дерево решений':make_pipeline(DecisionTreeClassifier(max_depth=4,min_samples_leaf=50,random_state=42))
    }

def validation(train):
    scores = {'Правило рейтинга':[]}
    for name in models():
        scores[name] = []
    for start,end in [(0.4,0.6),(0.6,0.8),(0.8,1)]:
        past,future = split(train,start,end)
        X,y = arrays(past)
        Xv,yv = arrays(future)
        scores['Правило рейтинга'].append(accuracy_score(yv,[rule(row) for row in Xv]))
        for name,pipe in models().items():
            pipe.fit(X,y)
            scores[name].append(accuracy_score(yv,pipe.predict(Xv)))
    best = max(models(),key=lambda name:np.mean(scores[name]))
    return scores,best

def evaluate(pipe,test):
    X,y = arrays(test)
    pred = pipe.predict(X)
    base = np.array([rule(row) for row in X])
    result = {}
    for name,p in [('model',pred),('rule',base)]:
        result[name] = dict(correct=int(sum(y==p)),acc=accuracy_score(y,p),
                            matrix=confusion_matrix(y,p,labels=[1,0]).tolist())
    # Использую одинаковые дни для обеих моделей, сохраняя партии внутри дня.
    days = np.array([date(r['created_at']) for r in test])
    delta = (y==pred).astype(int)-(y==base).astype(int)
    totals = np.array([[delta[days==day].sum(),sum(days==day)] for day in np.unique(days)])
    rng = np.random.default_rng(42)
    sample = rng.integers(0,len(totals),size=(5000,len(totals)))
    sums = totals[sample].sum(axis=1)
    result['interval'] = np.percentile(sums[:,0]/sums[:,1],[2.5,97.5]).tolist()
    result['blocks'] = []
    for block in np.array_split(np.unique(days),4):
        mask = np.isin(days,block)
        result['blocks'].append(dict(start=str(block[0]),end=str(block[-1]),n=int(mask.sum()),
            model=accuracy_score(y[mask],pred[mask]),rule=accuracy_score(y[mask],base[mask])))
    imp = permutation_importance(pipe,X,y,n_repeats=10,random_state=42,scoring='accuracy')
    result['importance'] = dict(zip(NAMES,imp.importances_mean.tolist()))
    result['errors'] = []
    for lower,upper in [(0,50),(50,150),(150,300),(300,10000)]:
        mask = (abs(X[:,2])>=lower)&(abs(X[:,2])<upper)
        result['errors'].append(dict(min_gap=lower,n=int(mask.sum()),wrong=int(sum(y[mask]!=pred[mask]))))
    return result

def parameters(pipe):
    # Сохраняю только числа. Приложение не загружает исполняемые файлы модели.
    if isinstance(pipe[-1],LogisticRegression):
        return dict(kind='logit',mean=pipe[0].mean_.tolist(),scale=pipe[0].scale_.tolist(),
                    coef=pipe[-1].coef_[0].tolist(),bias=float(pipe[-1].intercept_[0]))
    t = pipe[-1].tree_
    return dict(kind='tree',nodes=[[int(t.feature[i]),float(t.threshold[i]),int(t.children_left[i]),
                int(t.children_right[i]),float(t.value[i,0,1]/t.value[i,0].sum())] for i in range(t.node_count)])

def table(name,rows):
    with (OUT/(name+'.csv')).open('w',encoding='utf-8-sig',newline='') as f:
        w = csv.DictWriter(f,fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)

def main():
    OUT.mkdir(exist_ok=True)
    games,audit = load()
    train,test = split(games)
    d = analyze(train)
    cv,best = validation(train)
    pipe = models()[best].fit(*arrays(train))
    d.update(audit=audit,cv=cv,best=best,train=len(train),test=len(test),
             end_train=date(train[-1]['created_at']),start_test=date(test[0]['created_at']),
             buffer=len(games)-len(train)-len(test),final=evaluate(pipe,test),params=parameters(pipe))
    for key in ['cohorts','tests']:
        table(key,d[key])
    for key,rows in d['segments'].items():
        table(key,rows)
    table('accuracy',[dict(method=k,block1=a,block2=b,block3=c,mean=np.mean([a,b,c]))
                      for k,(a,b,c) in cv.items()])
    for key in ['errors','blocks']:
        table(key,d['final'][key])
    (OUT/'results.json').write_text(json.dumps(d,ensure_ascii=False,indent=2,allow_nan=False),encoding='utf8')
    print('Выбранная модель:',best)
    print('Accuracy на тесте:',d['final']['model']['acc'])
    print('Accuracy правила:',d['final']['rule']['acc'])

if __name__=='__main__':
    main()
