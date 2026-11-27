# -*- coding: utf-8 -*-
"""Compilador auxiliar para ModeusChat (Java ME CLDC 1.0 / MIDP 2.0).

No incluye el SDK de Java ME. Requiere un JDK y un Java ME SDK/WTK compatible.
Configura J2ME_HOME para indicar la carpeta del SDK.
"""
import os, sys, shutil, subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent
BUILD = ROOT / 'build'
CLASSES = BUILD / 'classes'
PRE = BUILD / 'preverified'
DIST = ROOT / 'dist'


def find_file(base, names):
    base = Path(base)
    for name in names:
        hits = list(base.rglob(name))
        if hits:
            return hits[0]
    return None


def run(cmd, cwd=None):
    print('\n>', ' '.join(str(x) for x in cmd))
    subprocess.check_call([str(x) for x in cmd], cwd=str(cwd or ROOT))


def main():
    sdk = os.environ.get('J2ME_HOME', '').strip()
    if not sdk:
        print('FALTA CONFIGURAR J2ME_HOME.')
        print('Este script organiza y compila el proyecto, pero Python por si solo no compila Java ME.')
        print('Necesitas un JDK + Java ME SDK/WTK con javac, preverifier, midpapi.jar y cldcapi.jar.')
        print('En Android puedes editar el proyecto; para compilar, usa un entorno remoto con ese SDK')
        print('o configura un SDK compatible y define J2ME_HOME.')
        return 2
    sdk = Path(sdk).expanduser().resolve()
    if not sdk.exists():
        print('No existe J2ME_HOME:', sdk)
        return 2

    javac = shutil.which('javac')
    jar = shutil.which('jar')
    preverify = shutil.which('preverify') or shutil.which('preverifier')
    if not preverify:
        p = find_file(sdk, ['preverify', 'preverify.exe', 'preverifier'])
        preverify = str(p) if p else None
    midp = find_file(sdk, ['midpapi.jar'])
    cldc = find_file(sdk, ['cldcapi.jar'])
    if not javac or not jar or not preverify or not midp or not cldc:
        print('SDK incompleto. Se necesitan javac, jar, preverify, midpapi.jar y cldcapi.jar.')
        print('javac:', javac, '| jar:', jar, '| preverify:', preverify)
        print('midpapi.jar:', midp, '| cldcapi.jar:', cldc)
        return 2

    for d in (CLASSES, PRE, DIST):
        if d.exists(): shutil.rmtree(d)
        d.mkdir(parents=True)
    sources = sorted((ROOT / 'src').glob('*.java'))
    if not sources:
        print('No hay archivos .java en src/.')
        return 2

    cp = os.pathsep.join([str(midp), str(cldc)])
    run([javac, '-source', '1.3', '-target', '1.1', '-bootclasspath', cp,
         '-classpath', cp, '-d', CLASSES] + sources)
    run([preverify, '-classpath', cp, '-d', PRE, CLASSES])

    manifest = DIST / 'MANIFEST.MF'
    manifest.write_text(
        'Manifest-Version: 1.0\r\n'
        'MIDlet-Name: ModeusChat\r\n'
        'MIDlet-Version: 1.0.0\r\n'
        'MIDlet-Vendor: ModeusChat\r\n'
        'MIDlet-1: ModeusChat,,ModeusChat\r\n'
        'MicroEdition-Profile: MIDP-2.0\r\n'
        'MicroEdition-Configuration: CLDC-1.0\r\n\r\n', encoding='utf-8')
    jarfile = DIST / 'ModeusChat.jar'
    run([jar, 'cfm', jarfile, manifest, '-C', PRE, '.'])
    for asset in ('fondo.png', 'modeus.png'):
        f = ROOT / 'res' / asset
        if f.exists():
            run([jar, 'uf', jarfile, '-C', ROOT / 'res', asset])
    size = jarfile.stat().st_size
    (DIST / 'ModeusChat.jad').write_text(
        'MIDlet-Name: ModeusChat\nMIDlet-Version: 1.0.0\n'
        'MIDlet-Vendor: ModeusChat\nMIDlet-1: ModeusChat,,ModeusChat\n'
        'MicroEdition-Profile: MIDP-2.0\nMicroEdition-Configuration: CLDC-1.0\n'
        'MIDlet-Jar-URL: ModeusChat.jar\nMIDlet-Jar-Size: %d\n' % size,
        encoding='utf-8')
    print('\nLISTO:')
    print(' JAR:', jarfile)
    print(' JAD:', DIST / 'ModeusChat.jad')
    return 0

if __name__ == '__main__':
    sys.exit(main())
