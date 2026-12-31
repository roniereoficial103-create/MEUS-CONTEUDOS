from pathlib import Path
import json, hashlib, zipfile

root = Path(__file__).resolve().parent
manifest = json.loads((root / 'manifesto.json').read_text(encoding='utf-8'))
output = root / manifest['file']
tmp = output.with_suffix('.zip.tmp')
if output.exists():
    if hashlib.sha256(output.read_bytes()).hexdigest() == manifest['sha256']:
        print('ZIP já verificado:', output)
        raise SystemExit(0)
    raise SystemExit('Um ZIP diferente já existe. Não será sobrescrito.')
if tmp.exists():
    raise SystemExit('Arquivo temporário existente; preserve-o antes de executar novamente.')
with tmp.open('xb') as out:
    for part in manifest['parts']:
        data = (root / part['file']).read_bytes()
        if len(data) != part['size'] or hashlib.sha1(b'blob ' + str(len(data)).encode() + b'\\0' + data).hexdigest() != part['git_blob_sha']:
            raise SystemExit('Parte inválida: ' + part['file'])
        out.write(data)
if tmp.stat().st_size != manifest['size'] or hashlib.sha256(tmp.read_bytes()).hexdigest() != manifest['sha256']:
    raise SystemExit('O SHA-256 ou o tamanho não confere.')
with zipfile.ZipFile(tmp) as z:
    if z.testzip() is not None or 'project.godot' not in z.namelist():
        raise SystemExit('Projeto Godot ZIP inválido.')
tmp.rename(output)
print('ZIP reconstruído e verificado:', output)
