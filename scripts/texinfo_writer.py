"""Small UTF-8 Texinfo writer: stable nodes, literal clause labels, exact Unicode."""
def write_texinfo(ast, stem, lang):
    def esc(s):
        return s.replace('@', '@@').replace('{','@{').replace('}','@}')
    def inline(nodes):
        out = []
        for node in nodes:
            k, v = node['t'], node.get('c')
            if k == 'Str': s = esc(v)
            elif k in ('Space','SoftBreak'): s = ' '
            elif k == 'LineBreak': s = '@*\n'
            elif k in ('Strong','Emph'): s = '@'+{'Strong':'strong','Emph':'emph'}[k]+'{'+inline(v)+'}'
            elif k == 'Code': s = '@code{'+esc(v[1])+'}'
            elif k == 'Link':
                url = esc(v[2][0]).replace(',', '@comma{}')
                label = inline(v[1]).replace(',', '@comma{}')
                s = '@uref{'+url+','+label+'}'
            elif k == 'Note':
                if len(v)!=1 or v[0]['t']!='Para': raise ValueError('unexpected note')
                s='@footnote{'+inline(v[0]['c'])+'}'
            else: raise ValueError(k)
            out.append(s)
        return ''.join(out)
    index = 0
    def blocks(nodes):
        nonlocal index
        out=[]
        for node in nodes:
            k,v=node['t'],node['c']
            if k=='Header':
                level,_,xs=v
                index+=1
                cmd={1:'top',2:'unnumbered',3:'unnumberedsec'}[level]
                out.append('@node '+('Top' if index==1 else f'Section-{index}')+'\n@'+cmd+' '+inline(xs))
            elif k in ('Para','Plain'): out.append(inline(v))
            elif k=='CodeBlock': out.append('@example\n'+esc(v[1])+'\n@end example')
            elif k=='BulletList':
                out.append('@itemize @bullet\n'+'\n'.join('@item\n'+blocks(item) for item in v)+'\n@end itemize')
            else: raise ValueError(k)
        return '\n\n'.join(out)
    title=inline(ast['blocks'][0]['c'][2])
    header=['\\input texinfo', '@documentencoding UTF-8', '@documentlanguage '+('en' if lang=='en-GB' else 'zh'),
            '@setfilename '+stem+'.info','@settitle '+title,'@paragraphindent 0','']
    return '\n'.join(header)+'\n'+blocks(ast['blocks'])+'\n\n@bye\n'
