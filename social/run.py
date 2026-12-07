"""
Legge la coda di pubblicazione dallo script del calendario, genera le grafiche e i reel mancanti
in media/ e avvisa lo script quando i file sono pronti (dopo il push su GitHub Pages).

Variabili d'ambiente (segreti di GitHub):
  CODA_URL   indirizzo /exec della distribuzione pubblica dello script
  CODA_KEY   parola d'ordine condivisa con lo script (proprietà CODA_KEY)
Uso: python social/run.py genera   → crea i file, stampa gli ID creati in social/ultimi.json
     python social/run.py conferma → comunica allo script gli ID creati (dopo il push)
"""
import json, os, sys, urllib.parse, urllib.request

R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MEDIA = os.path.join(R, 'media')
ULTIMI = os.path.join(R, 'social', 'ultimi.json')


def chiama(**param):
    import re
    u, k = os.environ['CODA_URL'].strip(), os.environ['CODA_KEY'].strip()
    if not u.startswith('https://script.google.com/macros/s/'):
        raise SystemExit(f'CODA_URL non sembra l\'indirizzo dello script (lunghezza {len(u)}, inizia con https: {u.startswith("https")})')
    if not re.fullmatch(r'[0-9a-f]{32}', k):
        raise SystemExit(f'CODA_KEY non ha il formato atteso (lunghezza {len(k)})')
    param['app'] = 'coda'
    param['k'] = os.environ['CODA_KEY'].strip()
    url = os.environ['CODA_URL'].strip() + '?' + urllib.parse.urlencode(param)
    with urllib.request.urlopen(url, timeout=60) as r:
        return json.loads(r.read().decode('utf-8'))


def genera():
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import render
    dati = chiama(azione='elenco')
    if not dati.get('ok'):
        raise SystemExit('Errore dallo script: ' + str(dati))
    fatti = []
    for voce in dati.get('voci', []):
        try:
            render.genera(voce, MEDIA)
            fatti.append(voce['id'])
            print('creato', voce['id'], voce['formato'])
        except Exception as err:  # una voce sbagliata non blocca le altre
            print('ERRORE', voce.get('id'), err)
    json.dump(fatti, open(ULTIMI, 'w'))
    print(len(fatti), 'file creati')


def controlla():
    dati = chiama(azione='elenco')
    if not dati.get('ok'):
        print('Risposta dello script:', dati.get('errore'))
        import re
        k = os.environ['CODA_KEY'].strip()
        print('Formato CODA_KEY atteso (32 caratteri esadecimali):', bool(re.fullmatch(r'[0-9a-f]{32}', k)), '- lunghezza', len(k))
    n = len(dati.get('voci', [])) if dati.get('ok') else 0
    print('Uscite da generare:', n)
    with open(os.environ.get('GITHUB_OUTPUT', '/dev/null'), 'a') as f:
        f.write(f'lavoro={"si" if n else "no"}\n')


def conferma():
    fatti = json.load(open(ULTIMI)) if os.path.exists(ULTIMI) else []
    if fatti:
        print(chiama(azione='fatto', ids=','.join(fatti)))


if __name__ == '__main__':
    {'controlla': controlla, 'genera': genera, 'conferma': conferma}[sys.argv[1]]()
