"""Independent source/PDF text, links, locale, geometry and montage checks."""
import hashlib, html, json, os, re, subprocess
from pathlib import Path
from collections import Counter
import fitz
from PIL import Image,ImageDraw
root=Path(os.environ["NOANT_SOURCE_ROOT"]);out=Path(os.environ["NOANT_OUTPUT_ROOT"]);qa=Path(os.environ["NOANT_RENDER_QA"])
def norm(s): return ''.join(s.split()).replace('\u00ad','')
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def source_semantics(ast):
    # Independent of the renderer and its logical stream: missing or repeated source
    # paragraphs, misordered notes/citations and unsupported constructs fail closed.
    notes=[]; links=[]; headers=[]
    def inline(nodes):
        result=[]
        for o in nodes:
            t=o['t'];c=o.get('c')
            if t=='Str':s=c
            elif t in ('Space','SoftBreak','LineBreak'):s=' '
            elif t in ('Strong','Emph'):s=inline(c)
            elif t in ('Code','RawInline'):s=c[1]
            elif t=='Span':s=inline(c[1])
            elif t=='Link':
                links.append(c[2][0]);s=inline(c[1])
            elif t=='Quoted':
                q=('‘','’') if c[0]['t']=='SingleQuote' else ('“','”');s=q[0]+inline(c[1])+q[1]
            elif t=='Note':
                notes.append(c);s=str(len(notes))
            else:raise ValueError(t)
            result.append(s)
        return ''.join(result)
    def blocks(nodes):
        seq=[]
        for o in nodes:
            t=o['t'];c=o.get('c')
            if t in ('Para','Plain'):seq.append(inline(c))
            elif t=='Header':
                s=inline(c[2]);headers.append((c[0],s));seq.append(s)
            elif t=='HorizontalRule':pass
            elif t=='CodeBlock':seq.append(c[1])
            elif t in ('BulletList','OrderedList'):
                items,start=(c,0) if t=='BulletList' else (c[1],c[0][0])
                for i,group in enumerate(items):seq.append(('• ' if t=='BulletList' else str(start+i)+'. ')+blocks(group))
            else:raise ValueError(t)
        return '\n'.join(seq)
    text=blocks(ast['blocks'])
    for index,note in enumerate(notes,1):text+='\n'+str(index)+'. '+blocks(note)
    return text,links,headers
rec={}
for lang in ('en-GB','zh-Hans'):
    src=root/f'LyPL-NA-v1-{lang}.md';pdf=out/f'LyPL-NA-v1-{lang}.pdf'
    ast=json.loads(subprocess.check_output(['pandoc','--from=markdown-smart-fancy_lists','--to=json',str(src)]))
    expected,links,headers=source_semantics(ast)
    raw=subprocess.check_output(['pdftotext','-enc','UTF-8','-raw',str(pdf),'-'],text=True)
    page_texts=raw.split('\f')
    if not page_texts[-1].strip():page_texts.pop()
    bodies=[]
    with fitz.open(pdf) as doc:
        assert len(doc)==len(page_texts)>0
        assert doc.xref_get_key(doc.pdf_catalog(),'Lang')==('string',lang)
        assert doc.metadata['title']==src.read_text().splitlines()[0].removeprefix('# ')
        actual_links=set();fonts=set();span_count=0; glyph_count=0
        for pi,page in enumerate(doc):
            footer=re.compile(r'^LyPL-NA[ \t]*/[ \t]*v1[ \t\r\n]+'+str(pi+1)+r'[ \t\r]*$',re.M)
            b,n=footer.subn('',page_texts[pi]);assert n==1 and len(norm(b))>0,(lang,pi+1,'footer/body')
            bodies.append(b)
            assert abs(page.rect.width-595.276)<.1 and abs(page.rect.height-841.89)<.1,(lang,pi+1,'not A4')
            actual_links.update(a.get('uri') or a.get('file') for a in page.get_links())
            for block in page.get_text('dict')['blocks']:
                for line in block.get('lines',[]):
                    for span in line['spans']:
                        span_count+=1;fonts.add(span['font'])
                        x0,y0,x1,y1=span['bbox'];assert x0>=45 and x1<=550 and y0>=25 and y1<=825,(lang,pi+1,span)
            for trace in page.get_texttrace():
                for cp,gid,*_ in trace['chars']:
                    assert gid!=0 or chr(cp).isspace(),(lang,pi+1,'missing glyph',hex(cp),trace['font'])
                    glyph_count+=1
        a,b=norm(expected), norm('\n'.join(bodies))
        if a!=b:
            i=next((i for i,(x,y) in enumerate(zip(a,b)) if x!=y),min(len(a),len(b)))
            raise ValueError(f'{lang}: content at {i}: source {a[max(0,i-30):i+75]!r}; PDF {b[max(0,i-30):i+75]!r}; lengths {len(a)}/{len(b)}')
        assert '\ufffd' not in raw
        a3=next(s for level,s in headers if level==3 and re.match(r'^A[.]3(?:\s|$)',s))
        a3_pages=[i+1 for i,t in enumerate(bodies) if norm(a3) in norm(t)]
        end_pages=[i+1 for i,t in enumerate(bodies) if 'LyPL-NA-1.0-AGENT-POLICY:END' in norm(t)]
        assert len(a3_pages)==1 and a3_pages==end_pages,(lang,'A.3 must stay with specimen',a3_pages,end_pages)
        external=set(links)
        assert actual_links==external,(lang,'link-targets differ',actual_links^external)
        assert any('Bold' in f for f in fonts) and any('Mono' in f for f in fonts),(lang,'missing styled fonts',fonts)
        assert all(('Noto' in f or 'NoANT' in f) for f in fonts),(lang,'unexpected font',fonts)
        for i in range(0,len(doc),8):
            pages=[]
            for j in range(i,min(i+8,len(doc))):
                pix=doc[j].get_pixmap(matrix=fitz.Matrix(.55,.55),alpha=False)
                pages.append(Image.frombytes('RGB',(pix.width,pix.height),pix.samples))
            w,h=pages[0].size;im=Image.new('RGB',(4*(w+8),2*(h+22)),'#ddd');dr=ImageDraw.Draw(im)
            for j,pageim in enumerate(pages):
                x=(j%4)*(w+8);y=(j//4)*(h+22);im.paste(pageim,(x,y+18));dr.text((x+3,y+2),f'{lang} {i+j+1}',fill='#111')
            im.save(qa/f'{lang}-{i+1}-final.png')
        rec[lang]={'source':src.name,'source_bytes':src.stat().st_size,'source_sha256':digest(src),'pdf':pdf.name,'pdf_bytes':pdf.stat().st_size,'pdf_sha256':digest(pdf),'pages':len(doc),'pdf_lang':lang,'title':doc.metadata['title'],'fonts':sorted(fonts),'headings':len(headers),'a3_complete_on_page':a3_pages[0],'body_characters_excluding_layout_space':len(a),'text_matches_independent_ast':True,'a4_and_span_bounds_ok':True,'glyph_count_checked':glyph_count,'linked_targets':sorted(actual_links),'spans':span_count,'montages':(len(doc)+7)//8}
        print(f'{lang}: {len(doc)} pages, {len(a)} content characters; {rec[lang]["pdf_sha256"]}',flush=True)
(qa/'render-verification.json').write_text(json.dumps(rec,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
