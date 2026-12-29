"""Search the per-day title lists of the Internet Archive copies of Wikimedia Commons (art_commons_titles.py) for signpost-like titles. argv: folder"""
import gzip,glob,re,sys,os,collections
os.chdir(sys.argv[1]); P=re.compile(r'(?i)sign[ _-]?posts?\b|finger[ _-]?posts?\b|guide[ _-]?post|way[ _-]?mark|wegweiser|wegzeichen|poteau|direction[ _-]?(sign|post)|wooden[ _-]?(sign|cross|post|pole)|holzkreuz|holzschild|holzpfahl|drogowskaz|rozcestn|указател|деревянн\w*[ _]крест|поклонн\w*[ _]крест|krzyż.*drewn|drewnian\w*[ _]krzyż|croix.*bois|old[ _-]?sign\b|blank[ _-]?sign|indicateur|wegkreuz|vägvisare|orthodox[ _]?cross|grave[ _]?cross|patriarchal|signpost|wegwijzer|handwijzer|señal.*madera|cruz.*madera|croce.*legno|bare[ _]?post|crossed[ _](planks|boards|beams)')
def one(f):
    try: t=gzip.open(f,'rt',errors='replace').read().split('\n')[1:]
    except Exception: return 0,[]
    t=[l.split('|',1)[0] for l in t if l]; return len(t),[(f[4:14],x) for x in t if P.search(x)]
if __name__=='__main__':
    from multiprocessing import Pool
    with Pool(4) as p: R=p.map(one,sorted(glob.glob('csv/*.gz')),chunksize=20)
    H=[h for _,x in R for h in x]; print(sum(n for n,_ in R),'titles,',len(H),'hits'); open('hits.txt','w').write('\n'.join('\t'.join(h) for h in H))
