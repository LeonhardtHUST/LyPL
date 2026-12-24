from fontTools.ttLib import TTFont
from fontTools.fontBuilder import FontBuilder
from fontTools.pens.cu2quPen import Cu2QuPen
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.pens.transformPen import TransformPen
from pathlib import Path
def build(text, style, outfile):
    weight='Bold' if 'Bold' in style else 'Regular'
    orig=TTFont('/usr/share/fonts/opentype/noto/NotoSerifCJK-'+weight+'.ttc',fontNumber=2)
    cmap=orig.getBestCmap(); chars={ord(c):cmap[ord(c)] for c in text if ord(c) in cmap}
    names=['.notdef']+sorted(set(chars.values())-{'.notdef'})
    gs=orig.getGlyphSet(); metrics=orig['hmtx'].metrics
    glyphs={}
    for name in names:
        dest=TTGlyphPen(None); conv=Cu2QuPen(dest,1.0,reverse_direction=True)
        pen=TransformPen(conv,(1,0,.16,1,0,0)) if 'Italic' in style else conv
        gs[name].draw(pen);glyphs[name]=dest.glyph()
    fb=FontBuilder(orig['head'].unitsPerEm,isTTF=True)
    fb.setupGlyphOrder(names);fb.setupCharacterMap(chars)
    fb.setupGlyf(glyphs);fb.setupHorizontalMetrics({n:metrics[n] for n in names})
    h=orig['hhea'];fb.setupHorizontalHeader(ascent=h.ascent,descent=h.descent,lineGap=h.lineGap)
    fb.setupNameTable({'copyright':orig['name'].getDebugName(0),'licenseDescription':orig['name'].getDebugName(13),'licenseInfoURL':orig['name'].getDebugName(14),'familyName':'NoANT CJK','styleName':style,'uniqueFontIdentifier':'NoANT-CJK-'+style,'fullName':'NoANT CJK '+style,'psName':'NoANT-CJK-'+style.replace(' ','')})
    fb.setupOS2(sTypoAscender=orig['OS/2'].sTypoAscender,sTypoDescender=orig['OS/2'].sTypoDescender,usWinAscent=orig['OS/2'].usWinAscent,usWinDescent=orig['OS/2'].usWinDescent,usWeightClass=700 if weight=='Bold' else 400)
    fb.setupPost(italicAngle=-9 if 'Italic' in style else 0)
    fb.font.recalcTimestamp=False
    fb.font['head'].created=fb.font['head'].modified=3660681600
    fb.save(outfile)
if __name__=='__main__':
    import sys
    p=Path(sys.argv[1]);text=p.read_text()
    for st in ['Regular','Bold','Italic','BoldItalic']:build(text,st,str(p.parent/f'CJK-{st}.ttf'))
