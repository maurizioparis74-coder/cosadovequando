"""
Prepara le mappe dei territori per il reel «L'evento della settimana».
Confini amministrativi: ISTAT (CC-BY 4.0), tramite openpolis/geojson-italy.
Uso (una volta per territorio, il risultato si salva in social/mappe/):
  python social/mappe_build.py trentino 22
  python social/mappe_build.py treviso 26
Il file JSON contiene il confine della provincia e dei comuni come percorsi SVG
in un piano di 1000 unità di larghezza, già proiettati e semplificati.
"""
import json, math, os, sys, urllib.request
from shapely.geometry import shape, mapping
from shapely.ops import unary_union

BASE = 'https://raw.githubusercontent.com/openpolis/geojson-italy/master/geojson/'
QUI = os.path.dirname(os.path.abspath(__file__))


def scarica(nome):
    with urllib.request.urlopen(BASE + nome, timeout=120) as r:
        return json.loads(r.read().decode('utf-8'))


def costruisci(territorio, codice):
    mun = scarica(f'limits_P_{codice}_municipalities.geojson')
    geos = [(f['properties']['name'], shape(f['geometry'])) for f in mun['features']]
    prov = unary_union([g for _, g in geos])
    minx, miny, maxx, maxy = prov.bounds
    lat0 = (miny + maxy) / 2
    kx = math.cos(math.radians(lat0))
    larg = (maxx - minx) * kx
    k = 1000 / larg
    alt = (maxy - miny) * k

    def pt(x, y):
        return round((x - minx) * kx * k, 1), round((maxy - y) * k, 1)

    def percorso(g, tol):
        g = g.simplify(tol, preserve_topology=True)
        polys = [g] if g.geom_type == 'Polygon' else list(g.geoms)
        out = []
        for p in polys:
            if p.area < (tol * 4) ** 2:
                continue
            for ring in [p.exterior] + list(p.interiors):
                cs = [pt(x, y) for x, y in ring.coords]
                out.append('M' + 'L'.join(f'{a},{b}' for a, b in cs) + 'Z')
        return ''.join(out)

    comuni = []
    for nome, g in geos:
        c = g.representative_point()
        comuni.append({'n': nome, 'd': percorso(g, 0.0012), 'c': list(pt(c.x, c.y)),
                       'b': [round(v, 1) for v in (*pt(g.bounds[0], g.bounds[3]), *pt(g.bounds[2], g.bounds[1]))]})
    dati = {'territorio': territorio, 'w': 1000, 'h': round(alt, 1), 'prov': percorso(prov, 0.002),
            'proiezione': {'minx': minx, 'maxy': maxy, 'kx': kx, 'k': k},
            'fonte': 'Confini ISTAT (CC-BY 4.0) via openpolis/geojson-italy', 'comuni': comuni}
    os.makedirs(os.path.join(QUI, 'mappe'), exist_ok=True)
    out = os.path.join(QUI, 'mappe', f'{territorio}.json')
    json.dump(dati, open(out, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    print(out, len(comuni), 'comuni', os.path.getsize(out) // 1024, 'KB')


if __name__ == '__main__':
    costruisci(sys.argv[1], int(sys.argv[2]))
