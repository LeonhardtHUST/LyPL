from pathlib import Path
from xml.sax.saxutils import escape
import json,subprocess,sys,re,textwrap,os
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.enums import TA_LEFT
from reportlab.platypus import SimpleDocTemplate,Paragraph,Spacer,Preformatted,KeepTogether,HRFlowable,PageBreak
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from cjk import build
root=Path(os.environ['NOANT_SOURCE_ROOT']); outroot=Path(os.environ['NOANT_OUTPUT_ROOT']); audit=Path(os.environ['NOANT_RENDER_QA']); fonts=Path('/usr/share/fonts/truetype/noto')
for st in ['Regular','Bold','Italic','BoldItalic']:pdfmetrics.registerFont(TTFont('Serif'+st,str(fonts/f'NotoSerif-{st}.ttf')))
pdfmetrics.registerFontFamily('SerifRegular',normal='SerifRegular',bold='SerifBold',italic='SerifItalic',boldItalic='SerifBoldItalic')
pdfmetrics.registerFont(TTFont('Mono',str(fonts/'NotoSansMono-Regular.ttf')))
pdfmetrics.registerFont(TTFont('Sans',str(fonts/'NotoSans-Regular.ttf')))
for lang in sys.argv[1:] or ['en-GB','zh-Hans']:
    src=root/f'LyPL-NA-v1-{lang}.md'; text=src.read_text(); zh=lang=='zh-Hans'; ast=json.loads(subprocess.check_output(['pandoc','--from=markdown-smart-fancy_lists','--to=json',str(src)])); base='SerifRegular'
    if zh:
        for st in ['Regular','Bold','Italic','BoldItalic']:
            p=audit/f'CJK-{st}.ttf';build(text+'0123456789.[]()–—·•¹²³ 声明条文参考资料',st,str(p));pdfmetrics.registerFont(TTFont('CJK'+st,str(p)))
        pdfmetrics.registerFontFamily('CJKRegular',normal='CJKRegular',bold='CJKBold',italic='CJKItalic',boldItalic='CJKBoldItalic');base='CJKRegular'
    def style(name,size,leading,space=6,**kwargs):return ParagraphStyle(name,fontName=base,fontSize=size,leading=leading,spaceAfter=space,splitLongWords=1,wordWrap='CJK' if zh else None,allowWidows=0,allowOrphans=0,**kwargs)
    body=style('body',10.7 if zh else 11,15.8 if zh else 14.6,7)
    hs={1:style('h1',20,28,12,keepWithNext=1),2:style('h2',14.5,20,8,spaceBefore=17,keepWithNext=1),3:style('h3',11.5,16,6,spaceBefore=12,keepWithNext=1)}
    foot=style('foot',9,12,4)
    notes=[]; story=[]; logical=[]; group_start=[None]
    def inline(xs):
        out=''
        for o in xs:
            t=o['t'];c=o.get('c')
            if t=='Str':out+=escape(c)
            elif t in ['Space','SoftBreak']:out+=' '
            elif t=='LineBreak':out+='<br/>'
            elif t=='Strong':out+='<b>'+inline(c)+'</b>'
            elif t=='Emph':out+='<i>'+inline(c)+'</i>'
            elif t=='Code':out+='<font name="Mono" size="9">'+escape(c[1])+'</font>'
            elif t=='Link':
                url=c[2][0];out+='<link href="'+escape(url,{'"':'&quot;'})+'">'+inline(c[1])+'</link>'
            elif t=='Note':
                notes.append(c);out+=f'<super>{len(notes)}</super>'
            elif t=='Quoted':
                q=('‘','’') if c[0]['t']=='SingleQuote' else ('“','”');out+=q[0]+inline(c[1])+q[1]
            elif t=='Span':out+=inline(c[1])
            elif t=='RawInline':out+=escape(c[1])
            else:raise ValueError((t,c))
        return out
    def blocks(bs,st=body,prefix=''):
        for b in bs:
            t=b['t'];c=b.get('c')
            if t in ('Para','Plain'):
                s=prefix+inline(c);prefix='';story.append(Paragraph(s,st));logical.append(s)
            elif t=='Header':
                s=inline(c[2]); group_start[0]=len(story) if c[0]==3 and re.match(r'^A[.]3(?:\s|$)',s) else None
                if c[0]==2 and (re.match(r'^Appendix [ABC]\b',s) or re.match(r'^附录\s*[ABC]\b',s)):story.append(PageBreak())
                story.append(Paragraph('<b>'+s+'</b>',hs[c[0]]));logical.append(s)
            elif t in ['BulletList','OrderedList']:
                items=c if t=='BulletList' else c[1];start=1 if t=='BulletList' else c[0][0]
                for i,it in enumerate(items):
                    marker='•' if t=='BulletList' else str(start+i)+'.';lst=ParagraphStyle('list',parent=st,leftIndent=13,firstLineIndent=-13,spaceAfter=4)
                    blocks(it,lst,marker+' ')
            elif t=='CodeBlock':
                code=c[1];sty=ParagraphStyle('code',fontName='Mono',fontSize=8.6,leading=11.3,spaceAfter=10,spaceBefore=4,leftIndent=8,rightIndent=8)
                code_display='\n'.join('\n'.join(textwrap.wrap(line,width=77,break_long_words=False,break_on_hyphens=False,replace_whitespace=False)) if line else '' for line in code.splitlines())
                assert max(pdfmetrics.stringWidth(line,'Mono',sty.fontSize) for line in code_display.splitlines())<A4[0]-46*72/25.4-28, 'code overflow'
                pre=Preformatted(code_display,sty)
                if group_start[0] is not None:
                    # Keep A.3's heading, introductory prose and specimen on one page.
                    cut=group_start[0];story[cut:]=[KeepTogether(story[cut:]+[pre])];group_start[0]=None
                else:story.append(KeepTogether([pre]))
                logical.append(code)
            elif t=='HorizontalRule':story.append(HRFlowable(width='100%',color=colors.HexColor('#aaaaaa'),thickness=.5,spaceAfter=10,spaceBefore=6))
            else:raise ValueError((t,c))
    if 'rc.' in text.splitlines()[0] or '1.0' not in text.splitlines()[0]:raise ValueError(f'Unexpected source title: {src}')
    blocks(ast['blocks'])
    if notes:
        story.append(Spacer(1,10));story.append(HRFlowable(width='100%',thickness=.5,color=colors.grey,spaceAfter=7))
        for i,nt in enumerate(notes,1):blocks(nt,foot,str(i)+'. ')
    out=outroot/f'LyPL-NA-v1-{lang}.pdf'
    def footer(canvas,doc):
        canvas.saveState();canvas.setFont('Sans',8);canvas.setFillColor(colors.HexColor('#666666'));canvas.drawString(doc.leftMargin,37,'LyPL-NA  /  v1');canvas.drawRightString(A4[0]-doc.rightMargin,37,str(doc.page));canvas.restoreState()
    doc=SimpleDocTemplate(str(out),pagesize=A4,leftMargin=23*72/25.4,rightMargin=23*72/25.4,topMargin=20*72/25.4,bottomMargin=(16 if zh else 20)*72/25.4,title=text.splitlines()[0].removeprefix('# '),author='',lang=lang,invariant=1);doc.build(story,onFirstPage=footer,onLaterPages=footer)
    (audit/f'{lang}-logical.json').write_text(json.dumps(logical,ensure_ascii=False))
    print(out)
