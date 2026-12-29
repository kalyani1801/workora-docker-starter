#!/usr/bin/env python3
"""Workora Cloud Computing, Task 4: check your Dockerfile, .dockerignore and README.

Run it in the folder that holds your Dockerfile (your copy of the starter app):

    python check_dockerfile.py        on Windows
    python3 check_dockerfile.py       on Mac and Linux

It only reads files. It does not need Docker, runs nothing and changes nothing.
FIX means the image will not build or run as it should, or something private could leak.
TIP means it works, but a cloud engineer would do it differently. GOOD means well done.
"""
import json
import re
import sys
from pathlib import Path

HERE = Path.cwd()
SECRET = re.compile(r'(PASSWORD|PASSWD|SECRET|TOKEN|API_KEY|ACCESS_KEY|PRIVATE_KEY)', re.I)
IGNORE_WANTED = [('.venv', 'your virtual environment: large, and made for your computer only'),
                 ('__pycache__', 'Python\'s cache files'),
                 ('.git', 'the history of your repository'),
                 ('.env', 'local settings, which may hold passwords')]

results = []


def say(kind: str, text: str):
    results.append(kind)
    print(f'  {kind:<4}  {text}')


def instructions(text: str) -> list:
    """The Dockerfile as (INSTRUCTION, arguments, line number), with continued lines joined."""
    out, buf, start = [], '', 0
    for no, raw in enumerate(text.splitlines(), 1):
        line = raw.strip()
        if not buf and (not line or line.startswith('#')):
            continue
        if not buf:
            start = no
        if line.endswith('\\'):
            buf += line[:-1] + ' '
            continue
        buf += line
        word, _, rest = buf.partition(' ')
        out.append((word.upper(), rest.strip(), start))
        buf = ''
    return out


def find_file(name: str):
    """The file, or None. A near miss (other capitals, or .txt added) is a FIX, and gives False."""
    path = HERE / name
    if path.is_file():
        return path
    for other in HERE.iterdir():
        if other.name.lower() in (name.lower(), name.lower() + '.txt') and other.is_file():
            hint = '.'
            if other.name.lower().endswith('.txt'):
                hint = ' (Notepad added .txt: in File Explorer, turn on File name extensions).'
            say('FIX', f'Found "{other.name}" but Docker looks for "{name}" exactly. '
                       f'Rename it{hint}')
            return False
    return None


def check_from(steps: list):
    first = next((s for s in steps if s[0] != 'ARG'), steps[0])
    if first[0] != 'FROM':
        say('FIX', f'Line {first[2]}: a Dockerfile must start with FROM '
                   '(only ARG may come before it).')
    for word, args, no in steps:
        if word == 'FROM':
            image = args.split()[0] if args else ''
            name, _, tag = image.partition(':')
            if not tag or tag == 'latest':
                say('TIP', f'Line {no}: FROM {image} has no fixed version. Pin one, such as '
                           'python:3.13-slim, so that the image builds the same way next month.')
            else:
                say('GOOD', f'Line {no}: FROM {image} names a version.')
            if name.endswith('python') and tag and 'slim' not in tag and 'alpine' not in tag:
                slim = f'{name}:{tag.split("-")[0]}-slim'
                say('TIP', f'Line {no}: the full Python image is much bigger than the slim one. '
                           f'Try {slim} and compare the sizes with docker image ls.')
        if word in ('ENV', 'ARG') and SECRET.search(args):
            say('FIX', f'Line {no}: {word} {args[:40]} looks like a password or key. Anyone who '
                       'has the image can read it. Pass settings when the container starts, '
                       'never in the Dockerfile.')
        if word == 'ADD' and not re.search(r'https?://|\.tar', args):
            say('TIP', f'Line {no}: use COPY for files from your folder. ADD has extra '
                       'behaviour that you do not need here.')


def check_install(steps: list):
    copies = [(i, s) for i, s in enumerate(steps) if s[0] == 'COPY']
    pips = [(i, s) for i, s in enumerate(steps)
            if s[0] == 'RUN' and 'pip' in s[1] and 'install' in s[1]]
    req_copy = next((i for i, s in copies if 'requirements' in s[1]), None)
    all_copy = next((i for i, s in copies if re.match(r'^(--\S+\s+)*\.\s', s[1] + ' ')), None)
    if not pips:
        say('FIX', 'No RUN pip install line: Flask will be missing, and the app will stop '
                   'with ModuleNotFoundError.')
    else:
        pip_i, pip_step = pips[0]
        line = pip_step[2]
        if '-r' not in pip_step[1] and 'requirements' not in pip_step[1]:
            say('TIP', f'Line {line}: install from the file, pip install -r requirements.txt, '
                       'so that the image gets the versions on your list.')
        if '--no-cache-dir' in pip_step[1]:
            say('GOOD', f'Line {line}: --no-cache-dir keeps pip\'s download cache out of '
                        'the image.')
        else:
            say('TIP', f'Line {line}: add --no-cache-dir to pip install, so that its cache '
                       'of downloads is not saved into the image.')
        if req_copy is not None and req_copy < pip_i and (all_copy is None or all_copy > pip_i):
            say('GOOD', 'requirements.txt is copied and installed before the rest of the code, '
                        'so a change to app.py does not install Flask again.')
        elif all_copy is not None and all_copy < pip_i:
            say('TIP', 'COPY . . comes before pip install, so every change to app.py installs '
                       'Flask again. Copy requirements.txt first, install, then copy the rest.')
    if all_copy is None and not any('app.py' in s[1] for _, s in copies):
        say('FIX', 'No COPY line brings app.py into the image.')


def check_run(steps: list):
    runs = [s for s in steps if s[0] in ('CMD', 'ENTRYPOINT')]
    if not runs:
        say('FIX', 'No CMD line: the container would not know what to start. Add, for example, '
                   'CMD ["python", "app.py"]')
    else:
        word, args, no = runs[-1]
        try:
            ok = isinstance(json.loads(args), list)
        except ValueError:
            ok = False
        if ok:
            say('GOOD', f'Line {no}: {word} uses the exec form (a JSON list), so the app gets '
                        'stop signals directly.')
        else:
            say('TIP', f'Line {no}: write {word} in the exec form, with double quotes, such as '
                       'CMD ["python", "app.py"]. The shell form starts a shell first.')

    port = None
    for word, args, no in steps:
        if word == 'ENV':
            m = re.search(r'\bPORT[= ]\s*"?(\d+)', args)
            if m:
                port = m.group(1)
    exposed = [s for s in steps if s[0] == 'EXPOSE']
    want = port or '8000'
    if not exposed:
        say('TIP', f'Add EXPOSE {want}: it does not open the port, but it tells readers which '
                   'port the app listens on.')
    elif want not in exposed[0][1].split('/')[0].split():
        say('TIP', f'Line {exposed[0][2]}: EXPOSE {exposed[0][1]}, but the app listens on {want} '
                   '(PORT, or 8000 when PORT is not set). Make them match.')
    else:
        say('GOOD', f'Line {exposed[0][2]}: EXPOSE {want} matches the port the app listens on.')

    users = [s for s in steps if s[0] == 'USER']
    if users and users[-1][1].split(':')[0] not in ('root', '0'):
        say('GOOD', f'Line {users[-1][2]}: the app runs as {users[-1][1]}, not as root.')
    else:
        say('TIP', 'Level up: create a user and switch to it with USER, so that the app does not '
                   'run as root inside the container (see the guide).')


def check_dockerfile(path: Path):
    steps = instructions(path.read_text(encoding='utf-8', errors='replace'))
    if not steps:
        say('FIX', 'The Dockerfile is empty.')
        return
    check_from(steps)
    if 'WORKDIR' in [s[0] for s in steps]:
        say('GOOD', 'WORKDIR sets the folder that the app lives in.')
    else:
        say('TIP', 'Add WORKDIR /app before the COPY lines, so that your files do not land in '
                   'the top folder of the image.')
    check_install(steps)
    check_run(steps)
    if len(steps) > 15:
        say('TIP', f'{len(steps)} instructions: this app needs about 8 to 12. Shorter is easier '
                   'to explain.')


def check_ignore():
    path = find_file('.dockerignore')
    if path is False:
        return
    if path is None:
        say('FIX', 'No .dockerignore file. Without it, docker build sends your whole folder, '
                   '.venv and all, and COPY . . puts it in the image.')
        return
    text = path.read_text(encoding='utf-8', errors='replace')
    lines = [ln.strip().rstrip('/') for ln in text.splitlines()
             if ln.strip() and not ln.strip().startswith('#')]
    for entry, why in IGNORE_WANTED:
        if any(ln.lstrip('*/').startswith(entry) for ln in lines):
            say('GOOD', f'.dockerignore leaves out {entry}.')
        else:
            say('TIP', f'Add {entry} to .dockerignore: {why}.')


def check_readme():
    readme = next((p for p in (HERE / 'README.md', HERE / 'readme.md') if p.is_file()), None)
    if readme is None:
        say('FIX', 'No README.md here. Your README explains every line of the Dockerfile.')
        return
    text = readme.read_text(encoding='utf-8', errors='replace')
    missing = [w for w in ('FROM', 'WORKDIR', 'COPY', 'RUN', 'EXPOSE', 'CMD') if w not in text]
    if missing:
        say('TIP', 'README.md does not mention ' + ', '.join(missing) + '. Explain every line '
                   'of the Dockerfile.')
    else:
        say('GOOD', 'README.md mentions every main instruction.')
    if 'docker run' not in text:
        say('TIP', 'Add the docker build and docker run commands to README.md, so that anyone '
                   'can try your image.')


def main():
    print(f'Checking the files in {HERE}\n')
    if not (HERE / 'app.py').is_file():
        print('  Note  There is no app.py here. Run this in your copy of the starter app,')
        print('        next to the Dockerfile.')
    dockerfile = find_file('Dockerfile')
    if dockerfile is None:
        say('FIX', 'No Dockerfile in this folder. Create a file called Dockerfile, '
                   'with no extension.')
    elif dockerfile:
        check_dockerfile(dockerfile)
    check_ignore()
    check_readme()
    fixes, tips = results.count('FIX'), results.count('TIP')
    print(f'\n{fixes} to fix, {tips} tips, {results.count("GOOD")} good.')
    if not fixes:
        print('Nothing blocks the build. Run docker build again after every change.')
    return 1 if fixes else 0


if __name__ == '__main__':
    sys.exit(main())
