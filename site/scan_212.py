# Les 3 vrais scans (pipeline 2.1.2 via le simulateur local, port 8765) des photos du site, dans une langue.
#   python3 scan_212.py en      → resultats_212/en/{menu,ticket,panneau,produit,appareil}.json (déjà faits : sautés)
#   python3 scan_212.py en menu → seulement celui-là
import json, sys, urllib.request, urllib.parse, pathlib

ICI = pathlib.Path(__file__).resolve().parent
langue = sys.argv[1] if len(sys.argv) > 1 else 'en'
sortie = ICI / 'resultats_212' / langue
sortie.mkdir(parents=True, exist_ok=True)

for nom in sys.argv[2:] or ['menu', 'ticket', 'panneau', 'produit', 'appareil']:
    if (sortie / f'{nom}.json').exists():
        print(nom, 'déjà fait'); continue
    r = urllib.request.Request('http://127.0.0.1:8765/envoi', data=(ICI / 'img' / f'{nom}.jpg').read_bytes(), method='POST')
    p = json.load(urllib.request.urlopen(r))['p']
    fin = None
    with urllib.request.urlopen(f'http://127.0.0.1:8765/scan?p={urllib.parse.quote(p)}&lang={langue}', timeout=180) as rep:
        ev = ''
        for l in rep:
            l = l.decode().strip()
            if l.startswith('event:'):
                ev = l[7:]
            elif l.startswith('data:'):
                d = json.loads(l[6:])
                if ev in ('type', 'bascule', 'filet', 'erreur', 'fini'):
                    print(nom, ev, {k: v for k, v in d.items() if k not in ('obj', 'texte')})
                if ev == 'fini':
                    fin = d
    if fin:
        (sortie / f'{nom}.json').write_text(json.dumps(fin, ensure_ascii=False, indent=1))
