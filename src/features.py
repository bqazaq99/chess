"""Здесь только информация, доступная до начала партии."""
NAMES = ['Рейтинг белых','Рейтинг чёрных','Разница рейтингов',
         'Минуты','Добавка за ход','Рейтинговая игра']

def features(white,black,minutes,seconds,rated):
    return [white,black,white-black,minutes,seconds,int(rated)]

def from_row(r):
    return features(r['white_rating'],r['black_rating'],r['minutes'],r['seconds'],r['rated']=='true')

def rule(x):
    return int(x[0]>=x[1])  # При равенстве выбираю белых.
