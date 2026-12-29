import json
from math import exp
from .data import OUT

def results():
    return json.loads((OUT/'results.json').read_text(encoding='utf-8'))

def probability(x,params):
    """Вероятность победы белых при условии, что ничьей нет."""
    if params['kind']=='logit':
        z = params['bias']
        for value,mean,scale,weight in zip(x,params['mean'],params['scale'],params['coef']):
            z += (value-mean)/scale*weight
        return 1/(1+exp(-z))
    i = 0
    while True:
        feature,threshold,left,right,p = params['nodes'][i]
        if left<0:
            return p
        i = left if x[feature]<=threshold else right
