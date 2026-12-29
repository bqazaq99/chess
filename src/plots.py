from PIL import Image, ImageDraw, ImageFont
from .data import OUT
from .predict import results

def font(size):
    for filename in ['times.ttf','DejaVuSerif.ttf','/System/Library/Fonts/Supplemental/Times New Roman.ttf']:
        try:
            return ImageFont.truetype(filename,size)
        except OSError:
            continue
    raise OSError('Нужен Times New Roman или DejaVu Serif')

def chart(index,title,items,limit=100):
    height = 190+len(items)*93
    im = Image.new('L',(1900,height),255)
    pen = ImageDraw.Draw(im)
    f = font(46)
    pen.text((950,10),title,font=font(52),fill=0,anchor='mt')
    for i in range(6):
        x=520+226*i
        pen.line((x,91,x,height-76),fill=170,width=2)
        pen.text((x,height-62),str(limit*i//5)+'%',font=f,fill=0,anchor='mt')
    for i,(label,value) in enumerate(items):
        y=149+i*93
        end=520+1130*value*100/limit
        pen.text((490,y),label,font=f,fill=0,anchor='rm')
        pen.rectangle((520,y-23,end,y+23),fill=145,outline=0,width=3)
        pen.text((end+17,y),f'{value:.1%}'.replace('.',','),font=f,fill=0,anchor='lm')
    im.save(OUT/'figures'/f'{index}.png')

if __name__=='__main__':
    (OUT/'figures').mkdir(exist_ok=True)
    d=results()
    chart(1,'Результаты партий',[(label,d['outcomes'][key]/d['train'])
          for label,key in [('Белые','white'),('Чёрные','black')]])
    groups=d['segments']
    gap=sorted(groups['gap'],key=lambda r:int(r['group'].split('–')[0].strip('+')))
    chart(2,'Победы фаворита и разница рейтингов',[(k,r['fav']) for k,r in
          zip(['1–49','50–149','150–299','300 и более'],gap)])
    clock=groups['clock']
    chart(3,'Победы фаворита при разных контролях времени',
          [(r['group'],r['fav']) for r in sorted(clock,key=lambda r:['до 10 мин','10–29 мин','от 30 мин'].index(r['group']))])
    chart(4,'Игроки, встретившиеся в следующем месяце',[(r['month'],r['share']) for r in d['cohorts'][-4:]],10)
