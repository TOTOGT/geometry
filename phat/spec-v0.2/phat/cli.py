import argparse, json, os, sys
from . import ckfu, emit, metrics, bench
from .errors import PhatError

def main(argv=None):
    ap = argparse.ArgumentParser(prog='phat'); sp = ap.add_subparsers(dest='cmd', required=True)
    for n in ('check', 'expand', 'encode', 'lean'):
        p = sp.add_parser(n); p.add_argument('files', nargs='+')
        if n == 'lean': p.add_argument('--out', default='out'); p.add_argument('--prelude', default=None)
    sp.add_parser('metrics'); sp.add_parser('bench'); pi = sp.add_parser('inventory'); pi.add_argument('files', nargs='+')
    a = ap.parse_args(argv)
    try:
        if a.cmd == 'check':
            c = ckfu.load(a.files); print(f"OK: {len(c.objects)} objects, {len(c.relations)} relations, {len(c.reg.symbols)} symbols")
        elif a.cmd == 'expand': print(ckfu.expand(ckfu.load(a.files)))
        elif a.cmd == 'encode': print(ckfu.encode(ckfu.load(a.files)))
        elif a.cmd == 'lean':
            c = ckfu.load(a.files); pre = __import__('pathlib').Path(a.prelude or os.path.join(metrics.ROOT, 'lean', 'Prelude.lean')).read_text(encoding='utf8')
            os.makedirs(a.out, exist_ok=True)
            open(os.path.join(a.out, 'positive.lean'), 'w', encoding='utf8').write(emit.emit_positive(c, pre))
            meta = []
            for name, src, exp in emit.negatives(pre):
                open(os.path.join(a.out, name + '.lean'), 'w', encoding='utf8').write(src); meta.append({'file': name + '.lean', 'expect': exp})
            meta.append({'file': 'positive.lean', 'expect': 'pass'})
            json.dump(meta, open(os.path.join(a.out, 'manifest.json'), 'w'), indent=1); print(f"wrote {a.out}/ ({len(meta)} files)")
        elif a.cmd == 'inventory':
            c = ckfu.load(a.files); pre = __import__('pathlib').Path(a.prelude or os.path.join(metrics.ROOT, 'lean', 'Prelude.lean')).read_text(encoding='utf8')
            print(json.dumps(emit.inventory(c, pre), indent=1, ensure_ascii=False))
        elif a.cmd == 'metrics': print(json.dumps(metrics.measure(), indent=1, ensure_ascii=False))
        elif a.cmd == 'bench': print(json.dumps(bench.bench(), indent=1))
    except PhatError as e:
        print(e, file=sys.stderr); return 1
    return 0

if __name__ == '__main__': sys.exit(main())
