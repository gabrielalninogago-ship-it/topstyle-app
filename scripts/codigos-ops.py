"""Carga los códigos de Operaciones en public/data/catalogo.json.

Uso:
  python3 scripts/codigos-ops.py exportar   -> escribe scripts/codigos-ops.csv
  python3 scripts/codigos-ops.py importar   -> lee el CSV y actualiza el catálogo

El CSV tiene una fila por producto de la app. Completar las columnas
codigoOps, nombreOps y presentacion con lo que dice el catálogo de Operaciones.
Celda vacía = se deja como está (no borra nada).
"""
import csv, json, sys, pathlib

RAIZ = pathlib.Path(__file__).resolve().parent.parent
CAT = RAIZ / 'public' / 'data' / 'catalogo.json'
CSV = RAIZ / 'scripts' / 'codigos-ops.csv'
CAMPOS = ['id', 'nombre_app', 'codigoOps', 'nombreOps', 'presentacion']

def cargar():
    return json.loads(CAT.read_text(encoding='utf-8'))

def exportar():
    d = cargar()
    with CSV.open('w', newline='', encoding='utf-8-sig') as f:
        w = csv.writer(f)
        w.writerow(CAMPOS)
        for p in d['productos']:
            w.writerow([p['id'], p['nombre'], p.get('codigoOps') or '', p.get('nombreOps') or '', p.get('presentacion') or ''])
    print(f'OK: {CSV} ({len(d["productos"])} filas)')

def importar():
    d = cargar()
    por_id = {p['id']: p for p in d['productos']}
    cambios, desconocidos = 0, []
    with CSV.open(encoding='utf-8-sig') as f:
        for fila in csv.DictReader(f):
            p = por_id.get(fila['id'].strip())
            if not p:
                desconocidos.append(fila['id'])
                continue
            for campo in ('codigoOps', 'nombreOps', 'presentacion'):
                v = (fila.get(campo) or '').strip()
                if v and p.get(campo) != v:
                    p[campo] = v
                    cambios += 1
    # Control: dos productos distintos no pueden salir con el mismo renglón en el
    # WhatsApp (pasó con White Power Plex = "Polvo decolorante", 2026-12-01).
    vistos = {}
    for p in d['productos']:
        if p.get('nombreOps') and not p.get('codigoOps'):
            clave = (p['nombreOps'].lower(), (p.get('presentacion') or '').lower())
            if clave in vistos:
                sys.exit(f'ERROR: {p["id"]} y {vistos[clave]} saldrían iguales en el pedido. '
                         'Cargá el codigoOps o dejá nombreOps vacío. No se guardó nada.')
            vistos[clave] = p['id']
    CAT.write_text(json.dumps(d, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    faltan = sum(1 for p in d['productos'] if not p.get('codigoOps'))
    print(f'OK: {cambios} cambios. Productos sin codigoOps: {faltan}.')
    if desconocidos:
        print('IDs del CSV que no existen en el catálogo:', ', '.join(desconocidos))

if __name__ == '__main__':
    {'exportar': exportar, 'importar': importar}.get(sys.argv[1] if len(sys.argv) > 1 else '', lambda: print(__doc__))()
