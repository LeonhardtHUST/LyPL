#!/usr/bin/env python3
"""From the repository root: python scripts/build_formats.py. No network or Git writes."""
import argparse, hashlib, json, os, re, shutil, subprocess, sys, tempfile
from pathlib import Path
from xml.sax.saxutils import escape
from zipfile import ZipFile, ZipInfo, ZIP_STORED, ZIP_DEFLATED
from texinfo_writer import write_texinfo

ROOT=Path(__file__).resolve().parent.parent
LANGS=('en-GB','zh-Hans')
READER='markdown-smart-fancy_lists'
EXTS=('md','txt','texi','tex','html','odt','db4.xml','db5.xml','rst','rtf','pdf')
PANDOC_VERSION='pandoc 3.1.11.1'
def sha(path): return hashlib.sha256(path.read_bytes()).hexdigest()
def ast(path, fmt=READER):
    return json.loads(subprocess.check_output(['pandoc','--from',fmt,'--to','json',str(path)]))
def convert(document, output, writer, *args):
    subprocess.run(['pandoc','--from','json','--to',writer,'--wrap=none','--no-highlight',*args,'-o',str(output)],
                   input=json.dumps(document,ensure_ascii=False).encode(),check=True)
def visible_links(obj):
    if isinstance(obj,dict):
        if obj.get('t')=='Link':
            return obj['c'][1]+[{'t':'Space'},{'t':'Str','c':'<'+obj['c'][2][0]+'>'}]
        return {k:visible_links(v) for k,v in obj.items()}
    if isinstance(obj,list):
        return [item for v in obj for item in (visible_links(v) if isinstance(v,dict) and v.get('t')=='Link' else [visible_links(v)])]
    return obj
def fix_odt(path,title):
    # Correct ODF packaging: mimetype MUST be first and stored; deterministic entry timestamps.
    with ZipFile(path) as src:
        entries={n:src.read(n) for n in src.namelist()}
    entries['meta.xml']=entries['meta.xml'].replace(b'<dc:title></dc:title>',('<dc:title>'+escape(title)+'</dc:title>').encode())
    with ZipFile(path,'w') as dst:
        for n in ['mimetype',*sorted(set(entries)-{'mimetype'})]:
            item=ZipInfo(n,(2000,1,1,0,0,0));item.compress_type=ZIP_STORED if n=='mimetype' else ZIP_DEFLATED
            dst.writestr(item,entries[n])
def build():
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--source',type=Path,default=ROOT/'sources')
    ap.add_argument('--out',type=Path,default=ROOT/'dist');ap.add_argument('--qa',type=Path,default=ROOT/'format-qa')
    args=ap.parse_args();source=args.source.resolve();out=args.out.resolve();qa=args.qa.resolve()
    if not __debug__: raise SystemExit('Do not disable verification with python -O')
    if subprocess.check_output(['pandoc','--version'],text=True).splitlines()[0]!=PANDOC_VERSION: raise SystemExit('Need '+PANDOC_VERSION)
    if out==qa or out==source:raise ValueError('Separate output, source and QA folders required')
    os.environ['SOURCE_DATE_EPOCH']='946684800'; os.environ['TZ']='UTC'
    out.parent.mkdir(parents=True,exist_ok=True);qa.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(prefix='lypl-formats-',dir=out.parent) as tmp:
        folder=Path(tmp);stage=folder/'dist';stage.mkdir();work=folder/'work';work.mkdir()
        docs={}
        for lang in LANGS:
            stem='LyPL-NA-v1-'+lang
            target=lambda ext:stage/(stem+'.'+ext)
            src=source/(stem+'.md');doc=ast(src);docs[lang]=doc;title=src.read_text().splitlines()[0].removeprefix('# ')
            shutil.copyfile(src,target('md'))
            convert(visible_links(doc),target('txt'),'plain','--wrap=auto','--columns=76')
            target('texi').write_text(write_texinfo(doc,stem,lang))
            convert(doc,target('html'),'html5','--standalone','-M','lang='+lang,'-M','pagetitle='+title)
            opts=['--standalone','-V','mainfont=Noto Serif','-V','monofont=Noto Sans Mono','-V','papersize=a4','--include-in-header',str(ROOT/'scripts/latex-header.tex'),'-V','geometry:margin=25mm']
            if lang=='zh-Hans':opts+=['-V','CJKmainfont=Noto Serif CJK SC','-V','CJKoptions=AutoFakeSlant']
            convert(doc,target('tex'),'latex-smart',*opts)
            for fmt,ext in [('docbook4','db4.xml'),('docbook5','db5.xml')]:
                convert(doc,target(ext),fmt,'--shift-heading-level-by=-1','--standalone','-M','lang='+lang)
                s=target(ext).read_text()
                if fmt=='docbook4':s=s.replace('<article>','<article lang="'+lang+'">',1)
                target(ext).write_text(s)
            convert(doc,target('odt'),'odt','--standalone','-M','lang='+lang);fix_odt(target('odt'),title)
            convert(doc,target('rst'),'rst')
            # RST recognises (a), (i), etc. as automatically renumbered list markers.
            # Escape them at paragraph starts so legal cross-reference labels stay literal.
            p=target('rst');p.write_text(re.sub(r'^(\([a-z]+\))(?=\s)',r'\\\1',p.read_text(),flags=re.M))
            convert(doc,target('rtf'),'rtf','--standalone')
        env={**os.environ,'PYTHONDONTWRITEBYTECODE':'1','NOANT_SOURCE_ROOT':str(source),'NOANT_OUTPUT_ROOT':str(stage),'NOANT_RENDER_QA':str(work)}
        for name in ('render.py','verify.py'):
            subprocess.run([sys.executable,str(ROOT/'scripts/pdf'/name)],env=env,check=True)
        from verify_formats import verify
        report=verify(source,stage,work,docs)
        report['pdf']=json.loads((work/'render-verification.json').read_text())
        report['files']={p.name:{'bytes':p.stat().st_size,'sha256':sha(p)} for p in sorted(stage.iterdir())}
        (stage/'verification.json').write_text(json.dumps(report,ensure_ascii=False,indent=2,sort_keys=True)+'\n')
        (stage/'SHA256SUMS').write_text(''.join(sha(p)+'  '+p.name+'\n' for p in sorted(stage.iterdir())))
        subprocess.run(['sha256sum','-c','SHA256SUMS'],cwd=stage,check=True)
        names={f'LyPL-NA-v1-{l}.{e}' for l in LANGS for e in EXTS}|{'SHA256SUMS','verification.json'}
        if set(p.name for p in stage.iterdir())!=names:raise RuntimeError('unexpected staging inventory')
        out.mkdir(parents=True,exist_ok=True)
        if set(p.name for p in out.iterdir())-names:raise RuntimeError('unexpected files in output; use a clean destination')
        for p in stage.iterdir():os.replace(p,out/p.name)
        for p in work.glob('*-final.png'):shutil.copyfile(p,qa/p.name)
    print('Verified 22 licence files in',out)
if __name__=='__main__':build()
