"""Запуск Streamlit из корня проекта в отдельном окружении."""
import os
import subprocess
import sys
import venv
import webbrowser
from pathlib import Path

root = Path(__file__).resolve().parent
os.chdir(root)
python = root/'.venv'/('Scripts/python.exe' if os.name=='nt' else 'bin/python')

def run(*args):
    subprocess.run([str(python),*args],check=True)

if __name__=='__main__':
    try:
        if sys.version_info[:2] not in [(3,11),(3,12)]:
            raise RuntimeError('Для приложения нужен Python 3.11 или 3.12.')
        if not python.exists():
            venv.create(str(root/'.venv'),with_pip=True)
        installed=root/'.venv'/'.installed'
        requirements=Path('requirements.txt').read_bytes()
        if not installed.exists() or installed.read_bytes()!=requirements:
            run('-m','pip','install','-r','requirements.txt')
            installed.write_bytes(requirements)
        if not Path('results/results.json').is_file():
            run('-m','src.train')
        run('-m','streamlit','run','app.py','--browser.gatherUsageStats=false')
    except (OSError,RuntimeError,subprocess.CalledProcessError) as error:
        print(error,'Открываю автономную страницу.')
        webbrowser.open((root/'START.html').as_uri())
