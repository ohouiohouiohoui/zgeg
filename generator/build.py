"""python3 -m generator.build  ->  dist/archipel-<v>.jar et images des âges."""
import pathlib, sys, zipfile
from . import pack, preview, city

ROOT = pathlib.Path(__file__).resolve().parent.parent
VERSION = '1.0.0'


def zip_to(path, files):
    path.parent.mkdir(exist_ok=True, parents=True)
    with zipfile.ZipFile(path, 'w', zipfile.ZIP_DEFLATED) as z:
        for n in sorted(files, key=lambda n: (n != 'META-INF/MANIFEST.MF', n)):
            z.writestr(zipfile.ZipInfo(n, (2020, 1, 1, 0, 0, 0)), files[n], zipfile.ZIP_DEFLATED)


def main():
    p, states, stats = pack.build(VERSION)
    zip_to(ROOT / f'dist/archipel-{VERSION}.jar', p.files)
    if '--images' in sys.argv:
        for a in range(9):
            im = preview.render(states[5 * a], ROOT / f'docs/age{a}.png', s=5, top=78, bounds=(-70, 66, -66, 66))
    print(len(p.files), 'fichiers ; blocs changés par étape :', min(stats[1:]), 'à', max(stats))
    return p, states


if __name__ == '__main__':
    main()
