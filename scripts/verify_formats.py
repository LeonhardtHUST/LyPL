"""Check files, not writer success: parse back headings, prose, links, notes and notices."""
import copy, json, os, re, shutil, subprocess, zipfile
from pathlib import Path
from urllib.parse import unquote, urlsplit
from lxml import etree as ET, html
from build_formats import LANGS, ast, sha, PANDOC_VERSION

def same(a,b,label):
    if a!=b:
        if isinstance(a,str) and isinstance(b,str):
            i=next((i for i,(x,y) in enumerate(zip(a,b)) if x!=y),min(len(a),len(b)))
            raise ValueError(f'{label} at {i}: {a[max(0,i-15):i+65]!r} != {b[max(0,i-15):i+65]!r}')
        raise ValueError(f'{label}: {str(a)[:200]} != {str(b)[:200]}')
def norm(s):return ' '.join(s.split())
def project(x,fmt='',literal_links=False):
    """Project the source or a reader AST; only Unicode layout whitespace is canonicalised."""
    headings=[];links=[];notes=[];codes=[];stored_notes=[]
    def rec(o):
        if isinstance(o,list):return ''.join(rec(n) for n in o)
        k,v=o['t'],o.get('c')
        if k=='Str':return v
        if k in ('Space','SoftBreak','LineBreak'):return ' '
        if k=='Header':
            value=rec(v[-1]);headings.append([v[0],norm(value)]);return value+'\n'
        if k=='Note':
            stored_notes.append(v);return f'[{len(stored_notes)}]'
        if k=='Link':
            dest=v[2][0];label=rec(v[1]);links.append(dest)
            return label+(' <'+dest+'>' if literal_links else '')
        if k=='Code':return v[1]
        if k=='CodeBlock':codes.append(v[1]);return v[1]+'\n'
        if k=='LineBlock':return '\n'.join(rec(line) for line in v)+'\n'
        if k in ('Span','Div'):return rec(v[1])
        if k in ('Strong','Emph','Underline','Superscript','SmallCaps'):return rec(v)
        if k=='Quoted':
            q='‘’' if v[0]['t']=='SingleQuote' else '“”';return q[0]+rec(v[1])+q[1]
        if k in ('Para','Plain'):
            text=rec(v)
            if fmt=='rtf':text=re.sub(r'^•[\s]*','',text)
            return text+'\n'
        if k=='BlockQuote' and fmt=='rtf':return rec(v)
        if k=='BulletList':return ''.join(('- ' if fmt=='plain' else '')+rec(item) for item in v)
        if k=='HorizontalRule':return ''
        raise ValueError(f'Unexpected {fmt} AST element {k}')
    body=rec(x['blocks'])
    for i,blocks in enumerate(stored_notes,1):
        body+='\n'+f'[{i}] '+rec(blocks)
    return norm(body),headings,links,codes

def odt_body(path):
    with zipfile.ZipFile(path) as z:
        files=z.infolist()
        same((files[0].filename,files[0].compress_type),('mimetype',zipfile.ZIP_STORED),str(path)+' ODF mimetype position')
        same(z.read('mimetype'),b'application/vnd.oasis.opendocument.text',str(path)+' ODF media type')
        for n in ('content.xml','styles.xml','META-INF/manifest.xml'):ET.fromstring(z.read(n))
        root=ET.fromstring(z.read('content.xml'))
    ns={'t':'urn:oasis:names:tc:opendocument:xmlns:text:1.0'}
    def inner(node):
        value=node.text or ''
        for child in node:
            k=ET.QName(child).localname
            value+=('\n' if k=='line-break' else ' ' * int(child.get('{'+ns['t']+'}c','1')) if k=='s' else inner(child))
            value+=child.tail or ''
        return value
    return '\n'.join(inner(n) for n in root.xpath('//t:p | //t:h',namespaces=ns))
def check_html(path, expected):
    root=html.parse(str(path));body=root.xpath('//body')[0]
    titles=[(int(el.tag[1:]),norm(el.text_content())) for el in body.xpath('.//*[self::h1 or self::h2 or self::h3]')]
    same(titles,[tuple(h) for h in expected[1]],path.name+' headings')
    nums=body.xpath('.//a[@role="doc-noteref"]');notes=body.xpath('.//*[@role="doc-endnotes"]//li')
    same(len(nums),len(notes),path.name+' notes')
    for i,(a,n) in enumerate(zip(nums,notes),1):
        same((a.get('href'),a.text_content()),('#'+n.get('id'),str(i)),path.name+' note reference')
        back=n.xpath('.//a[@role="doc-backlink"]');same(len(back),1,path.name+' backlink');same(back[0].get('href'),'#'+a.get('id'),path.name+' backlink')
        back[0].drop_tree();a[:]=[];a.text=f'[{i}]';n.text=f'[{i}] '+(n.text or '')
    same([a.get('href') for a in body.xpath('.//a[@href and not(@role="doc-noteref")]')],expected[2],path.name+' URLs')
    same([el.text_content() for el in body.xpath('.//pre/code')],expected[3],path.name+' preformatted specimens')
    for el in body.xpath('.//br'):el.tail=' '+(el.tail or '')
    for el in body.xpath('.//p|.//li|.//h1|.//h2|.//h3|.//pre'):el.tail='\n'+(el.tail or '')
    same(norm(body.text_content()),expected[0],path.name+' visible content')
def check_texinfo(path,expected,tmp):
    # Independently decode the constrained Texinfo grammar; also compile with GNU makeinfo in CI.
    text=path.read_text();parts=text[text.index('@node Top\n'):].splitlines();hs=[];codes=[];links=[];notes=[];body=[]
    token=re.compile(r'@@|@\{|@\}|@\*|@(\w+)\{|[{}]|[^@{}]+')
    def read(s):
        pos=0
        def group(stop=False):
            nonlocal pos
            vals=[]
            while pos<len(s):
                m=token.match(s,pos)
                if not m:raise ValueError('Unexpected Texinfo escape: '+s[pos:pos+35])
                pos=m.end();v=m[0]
                if v=='}' and stop:return ''.join(vals)
                if v in ('{','}'):raise ValueError('Unbalanced Texinfo')
                if v in ('@@','@{','@}'):v=v[1]
                elif v=='@*':v=' '
                elif m[1]:
                    cmd=m[1]
                    if cmd=='footnote':
                        orig=len(notes);notes.append('');notes[orig]=group(True);v=f'[{orig+1}]'
                    elif cmd=='uref':
                        raw=group(True);href,sep,label=raw.partition(',');assert sep
                        links.append(href);v=label
                    elif cmd in ('strong','emph','code'):v=group(True)
                    elif cmd=='comma':same(group(True),'','Texinfo comma');v=','
                    else:raise ValueError(cmd)
                vals.append(v)
            if stop:raise ValueError('Unclosed Texinfo group')
            return ''.join(vals)
        return group()
    i=0
    while i<len(parts):
        line=parts[i];i+=1
        if line.startswith('@node ') or line in ('@itemize @bullet','@item','@end itemize','@bye'):continue
        m=re.match(r'^@(top|unnumbered|unnumberedsec) (.*)$',line)
        if m:
            s=read(m[2]);hs.append([{'top':1,'unnumbered':2,'unnumberedsec':3}[m[1]],norm(s)]);body.append(s);continue
        if line=='@example':
            part=[]
            while parts[i]!='@end example':part.append(read(parts[i]));i+=1
            i+=1;s='\n'.join(part);codes.append(s);body.append(s);continue
        body.append(read(line))
    for i,s in enumerate(notes,1):body.append(f'[{i}] '+s)
    same(norm('\n'.join(body)),expected[0],path.name+' text')
    same(hs,expected[1],path.name+' headings');same(codes,expected[3],path.name+' literal notices')
    same(sorted(links),sorted(expected[2]),path.name+' URLs')
    cmd=shutil.which('makeinfo') or shutil.which('texi2any')
    if cmd:subprocess.run([cmd,'--no-split','-o',str(tmp/(path.stem+'.info')),str(path)],check=True)
    elif os.getenv('CI')=='true':raise RuntimeError('GNU Texinfo compiler required in CI')
    return bool(cmd)
def verify(source,dist,tmp,docs):
    report={'pandoc':PANDOC_VERSION,'languages':{}}
    for lang in LANGS:
        stem='LyPL-NA-v1-'+lang;p=lambda ext:dist/(stem+'.'+ext);doc=docs[lang]
        base=project(doc);body,heads,links,codes=base
        same(p('md').read_bytes(),(source/(stem+'.md')).read_bytes(),p('md').name)
        plain=p('txt').read_text();same(norm(plain),project(doc,'plain',True)[0],p('txt').name+' text, URLs, note markers')
        for code in codes:
            if code not in re.sub(r'^    ','',plain,flags=re.M):raise ValueError('Plain text notice changed')
        texinfo_ok=check_texinfo(p('texi'),base,tmp)
        check_html(p('html'),base)
        for ext,fmt in [('tex','latex'),('rst','rst'),('db4.xml','docbook'),('db5.xml','docbook'),('odt','odt')]:
            q=p(ext)
            if fmt=='docbook':
                root=ET.parse(str(q));same(ET.QName(root.getroot()).localname,'article',q.name)
                if ext=='db4.xml' and 'DocBook XML V4.5' not in root.docinfo.public_id:raise ValueError(q.name+' DTD')
                if ext=='db5.xml':same((ET.QName(root.getroot()).namespace,root.getroot().get('version')),('http://docbook.org/ns/docbook','5.0'),q.name)
            parsed=ast(q,fmt)
            if fmt=='docbook':
                # Pandoc promotes H1 to the article title; after reading, unshift
                # the section levels and reinsert the independently parsed title.
                title=parsed['meta']['title']['c']
                for el in parsed['blocks']:
                    if el['t']=='Header':el['c'][0]+=1
                parsed['blocks'].insert(0,{'t':'Header','c':[1,['',[],[]],title]})
            a=project(parsed)
            same(a[0],body,q.name+' visible content');same(a[1],heads,q.name+' headings');same(a[2],links,q.name+' URLs')
            if fmt=='odt':
                odtext=odt_body(q)
                for code in codes:
                    if code not in odtext:raise ValueError(q.name+' literal notice changed')
            else:
                same([c for c in a[3] if c in codes],codes,q.name+' literal notices')
        # LibreOffice, independent of the Pandoc RTF writer, loads actual RTF fields and Unicode.
        q=p('rtf'); rt=tmp/stem;rt.mkdir();lo=shutil.which('soffice') or shutil.which('libreoffice')
        if not lo:raise RuntimeError('LibreOffice Writer is required for the RTF round trip')
        subprocess.run([lo,'-env:UserInstallation='+ (rt/'profile').as_uri(),'--headless','--convert-to','odt','--outdir',str(rt),str(q)],check=True,stdout=subprocess.DEVNULL)
        decoded=rt/(stem+'.odt');a=project(ast(decoded,'odt'),'rtf')
        same(a[0],body,q.name+' visible content');same(a[1],heads,q.name+' headings')
        # LO rebases relative links to the RTF directory when writing the temporary ODT.
        al=[x if urlsplit(x).scheme in ('http','https','mailto') else Path(unquote(urlsplit(x).path)).name for x in a[2]]
        same(al,links,q.name+' links')
        # Validate the actual relative destination, not just the rebased basename.
        rtf_fields=re.findall(r'HYPERLINK "([^"]+)"',q.read_text())
        same(sorted(rtf_fields),sorted(links),q.name+' raw hyperlink fields')
        rttext=odt_body(decoded)
        for code in codes:
            if code not in rttext:raise ValueError(q.name+' literal notice changed')
        report['languages'][lang]={'source':p('md').name,'source_sha256':sha(p('md')),'headings':len(heads),
                                   'hyperlink_targets':links,'verbatim_notice_blocks':len(codes),
                                   'gnu_texinfo_compiled':texinfo_ok,'rich_format_roundtrips':'passed','rtf_reader':'LibreOffice Writer'}
    return report
