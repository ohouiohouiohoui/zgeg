"""python3 -m generator.mrpack [--lock | --ajout]  ->  dist/Archipel-<v>.mrpack
--ajout : ne fige que les mods de modpack.json encore absents, sans toucher aux versions déjà testées.
--complet : ajoute dist/complet/, trois packs (solo, joueur 1, joueur 2) qui contiennent déjà tous les mods (non publiés : Essential interdit la redistribution).
--lock : interroge Modrinth et fige versions + empreintes dans mods.lock.json."""
import hashlib, json, sys, urllib.parse, urllib.request
from . import arbre, build

ROOT = build.ROOT
API = 'https://api.modrinth.com/v2/'


def get(path, **q):
    url = path if path.startswith('http') else API + path + ('?' + urllib.parse.urlencode(q) if q else '')
    with urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': 'modpack-builder'}), timeout=60) as r:
        return r.read()


def lock(ajout=False):
    old = json.loads((ROOT / 'mods.lock.json').read_text()) if ajout else {'mods': []}
    cfg = json.loads((ROOT / 'modpack.json').read_text()); mods = old['mods']; known = {m['slug'] for m in mods}; todo, seen = [(s, None) for s in cfg['required'] if s not in known], set()
    while todo:
        slug, vid = todo.pop(0)
        proj = json.loads(get(f'project/{slug}'))
        if proj['id'] in seen: continue
        seen.add(proj['id'])
        if proj['slug'] in known: continue
        vs = [json.loads(get(f'version/{vid}'))] if vid else json.loads(get(f'project/{slug}/version', loaders=json.dumps([cfg['loader']]), game_versions=json.dumps([cfg['minecraft']])))
        if not vs: print('!! aucune version compatible :', slug); continue
        v = next((v for v in vs if v['version_type'] == 'release'), vs[0]); f = next((f for f in v['files'] if f['primary']), v['files'][0])
        mods.append({'slug': proj['slug'], 'titre': proj['title'], 'version': v['version_number'], 'env': {'client': proj['client_side'], 'server': proj['server_side']},
                     'file': f['filename'], 'url': f['url'], 'size': f['size'], 'hashes': {k: f['hashes'][k] for k in ('sha1', 'sha512')}})
        print(f"{proj['slug']:28} {v['version_number']}")
        todo += [(d['project_id'], d.get('version_id')) for d in v['dependencies'] if d['dependency_type'] == 'required' and d['project_id']]
    if ajout: nf = old['neoforge']
    else:
        meta = get('https://maven.neoforged.net/api/maven/versions/releases/net/neoforged/neoforge')
        nf = [v for v in json.loads(meta)['versions'] if v.startswith(cfg['loader_version_prefix']) and '-' not in v]
        nf = max(nf, key=lambda v: int(v.split('.')[2])); print('neoforge', nf)
    (ROOT / 'mods.lock.json').write_text(json.dumps({'neoforge': nf, 'mods': mods}, indent=1, ensure_ascii=False))


def quetes(): return {'overrides/' + k: v for k, v in arbre.fichiers()[0].items()}


def ftb():
    """FTB Quests n'est pas sur Modrinth et sa licence interdit la redistribution : seulement dans les packs complets, jamais publié."""
    d = ROOT / 'dist/complet/ftb'; d.mkdir(parents=True, exist_ok=True); out = {}
    for nom, (v, sha) in json.loads((ROOT / 'ftb.lock.json').read_text()).items():
        f = d / f'{nom}-{v}.jar'
        if not f.exists(): f.write_bytes(get(f'https://maven.ftb.dev/releases/dev/ftb/mods/{nom}/{v}/{f.name}'))
        if hashlib.sha512(f.read_bytes()).hexdigest() != sha: raise SystemExit(f'empreinte fausse : {f}')
        out['overrides/mods/' + f.name] = f.read_bytes()
    return out


def complet(index, jar):
    """Tous les mods sont dedans. Un écran par joueur, ou la moitié gauche et la moitié droite s'il n'y en a qu'un."""
    cache = ROOT / 'dist/complet/mods'; cache.mkdir(parents=True, exist_ok=True); files = {f'overrides/mods/{jar}': (ROOT / 'dist' / jar).read_bytes(), **quetes(), **ftb()}
    for f in index['files']:
        c = cache / f['path'].split('/')[-1]
        if not c.exists(): c.write_bytes(get(f['downloads'][0]))
        if hashlib.sha512(c.read_bytes()).hexdigest() != f['hashes']['sha512']: raise SystemExit(f'empreinte fausse : {c}')
        files['overrides/' + f['path']] = c.read_bytes()
    for nom, titre, plus in [('solo', 'Archipel', {}), *((f'joueur-{i}', f'Archipel (joueur {i})', {'overrides/config/archipel-ecran.txt': place}) for i, place in ((1, b'ECRAN_1'), (2, b'ECRAN_2')))]:
        build.zip_to(ROOT / f'dist/complet/Archipel-{build.VERSION}-{nom}.mrpack', {**files, **plus, 'modrinth.index.json': json.dumps({**index, 'name': titre, 'files': []}, indent=1, ensure_ascii=False).encode()})


def main():
    if '--lock' in sys.argv or '--ajout' in sys.argv: lock('--ajout' in sys.argv)
    p, _ = build.main()
    lk = json.loads((ROOT / 'mods.lock.json').read_text()); env = lambda v: 'unsupported' if v == 'unsupported' else 'required'
    # côté client, tout est requis : en solo, le jeu héberge lui-même le serveur (certains mods se disent « serveur seulement »)
    index = {'formatVersion': 1, 'game': 'minecraft', 'versionId': build.VERSION, 'name': 'Archipel', 'summary': 'Create, une île, et une ville à faire traverser les âges.',
             'files': [{'path': 'mods/' + m['file'], 'hashes': m['hashes'], 'env': {'client': 'required', 'server': env(m['env']['server'])}, 'downloads': [m['url']], 'fileSize': m['size']} for m in lk['mods']],
             'dependencies': {'minecraft': json.loads((ROOT / 'modpack.json').read_text())['minecraft'], 'neoforge': lk['neoforge']}}
    jar = f'archipel-{build.VERSION}.jar'
    build.zip_to(ROOT / f'dist/Archipel-{build.VERSION}.mrpack', {'modrinth.index.json': json.dumps(index, indent=1, ensure_ascii=False).encode(), f'overrides/mods/{jar}': (ROOT / 'dist' / jar).read_bytes(), **quetes()})
    (ROOT / 'dist/Archipel.mrpack').write_bytes((ROOT / f'dist/Archipel-{build.VERSION}.mrpack').read_bytes())   # nom fixe : le lien de partage suit la dernière version
    if '--complet' in sys.argv: complet(index, jar)
    print('dist/Archipel-%s.mrpack' % build.VERSION, len(lk['mods']), 'mods')


if __name__ == '__main__':
    main()
