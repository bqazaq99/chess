from .data import ROOT,OUT

def export():
    page = (ROOT/'src/dashboard.html').read_text(encoding='utf-8')
    data = (OUT/'results.json').read_text(encoding='utf-8')
    (ROOT/'START.html').write_text(page.replace('__DATA__',data),encoding='utf-8')

if __name__=='__main__':
    export()
