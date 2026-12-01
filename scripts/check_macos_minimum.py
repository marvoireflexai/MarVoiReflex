"""Audit declared minimum OS of bundled Mach-O binaries; not a runtime OS 14 test."""
from pathlib import Path
import json,plistlib,sys
from macholib.MachO import MachO
from macholib.mach_o import LC_BUILD_VERSION,LC_VERSION_MIN_MACOSX
MAGICS={bytes.fromhex(v) for v in ('feedface','feedfacf','cefaedfe','cffaedfe','cafebabe','bebafeca','cafebabf','bfbafeca')}
def version(v):return (v>>16,(v>>8)&255,v&255)
def check(app):
    app=Path(app);rows=[];errors=[]
    for p in sorted(app.rglob('*')):
        if p.is_symlink() or not p.is_file():continue
        with p.open('rb') as f:magic=f.read(4)
        if magic not in MAGICS:continue
        try:
            for h in MachO(str(p)).headers:
                values=[]
                for lc,cmd,data in h.commands:
                    if lc.cmd==LC_BUILD_VERSION:
                        if int(cmd.platform)!=1:errors.append(str(p.relative_to(app))+': non-macOS Mach-O platform')
                        values.append(version(int(cmd.minos)))
                    elif lc.cmd==LC_VERSION_MIN_MACOSX:values.append(version(int(cmd.version)))
                if values:
                    minimum=max(values)
                    rows.append({'path':str(p.relative_to(app)),'minimum':'.'.join(map(str,minimum))})
                    if minimum>(14,0,0):errors.append(str(p.relative_to(app))+': minimum '+'.'.join(map(str,minimum)))
                else:errors.append(str(p.relative_to(app))+': no minimum OS load command')
        except Exception as exc:errors.append(str(p.relative_to(app))+': '+type(exc).__name__)
    info=plistlib.loads((app/'Contents/Info.plist').read_bytes())
    minimum=info.get('LSMinimumSystemVersion')
    report={'target':'14.0','bundle_minimum':minimum,'mach_o_slices':len(rows),'maximum_declared_minimum':max((r['minimum'] for r in rows),key=lambda s:tuple(map(int,s.split('.'))),default=None),'incompatible':errors,'passed':bool(rows) and not errors and minimum=='14.0','runtime_14_tested':False}
    print(json.dumps(report,indent=2),flush=True)
    if not report['passed']:raise RuntimeError('macOS 14 binary compatibility audit failed')
    return report
if __name__=='__main__':check(sys.argv[1])
