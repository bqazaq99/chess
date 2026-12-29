import streamlit as st
from src.predict import probability,results
from src.features import features,rule
from src.data import OUT

st.set_page_config(page_title='Прогноз партии',page_icon='♟')
d = results()
st.title('Кто победит в шахматной партии?')
st.caption('Уалиев Сержан · Lichess · Прогноз до первого хода')
st.write('Расчёт для партий с победителем. Вероятность ничьей я не оцениваю.')
left,right = st.columns(2)
white = left.number_input('Рейтинг белых',700,2800,1650)
black = right.number_input('Рейтинг чёрных',700,2800,1550)
minutes = left.number_input('Время на игрока, мин',0,180,10)
seconds = right.number_input('Добавка за ход, с',0,180,0)
rated = st.checkbox('Рейтинговая партия',value=True)
if minutes+seconds==0:
    st.error('Укажите время на партию или добавку.')
    st.stop()
x = features(white,black,minutes,seconds,rated)
p = probability(x,d['params'])
a,b=st.columns(2)
a.metric('Белые',f'{p:.1%}')
b.metric('Чёрные',f'{1-p:.1%}')
st.progress(p)
st.write('Прогноз модели — **'+('белые' if p>0.5 else 'чёрные')+'**.')
st.write('Прогноз по рейтингу — **'+('белые' if rule(x) else 'чёрные')+'**.')
st.caption('Оценки модели не проходили отдельную калибровку. При равенстве рейтингов простое правило выбирает белых.')
st.subheader('Проверка на отложенных партиях')
f=d['final']
st.table([{'Метод':name,'Верных ответов':f[k]['correct'],'Accuracy':f"{f[k]['acc']:.2%}"}
          for k,name in [('rule','Правило рейтинга'),('model',d['best'])]])
lo,hi=f['interval']
st.write(f'95% интервал разницы точностей от {100*lo:.2f} до {100*hi:.2f} п. п.')
if lo<=0<=hi:
    st.write('Интервал включает ноль. Устойчивого преимущества у модели я не обнаружил.')
st.subheader('Результаты в группах')
labels={'level':'Средний рейтинг','gap':'Разница рейтингов','clock':'Контроль времени','mode':'Тип партии'}
k=st.selectbox('Выберите признак',list(labels),format_func=labels.get)
st.table([{'Группа':r['group'],'Партий без равных рейтингов':r['unequal'],'Победы фаворита':f"{r['fav']:.1%}"}
          for r in d['segments'][k]])
st.caption('Для сравнения групп я использовал только обучающую выборку.')
with st.expander('Графики'):
    for image in sorted((OUT/'figures').glob('*.png')):
        st.image(str(image))
