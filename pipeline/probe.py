import collections, re, sys
import build_pages as B, gametext as G
if __name__=='__main__':
  for lang in ['en','zht','ja','ko']:
    tx,tip,tal=B.ctx(lang)
    ok=0; bad=collections.Counter(); ex={}
    for cid,c in B.cards.items():
        if not re.match(r'c_\d+_',cid): continue
        try: G.render(c,tx,B.se,B.cs,tip,tal,B.parent_of.get(cid)); ok+=1
        except G.Unresolved as e:
            k=str(e).split(':')[0][:40]; bad[k]+=1; ex.setdefault(k,(cid,str(e)[:220]))
    print(lang, ok, sum(bad.values()))
    if lang=='en':
        for k,v in bad.most_common(30): print('  ',v,k,ex[k])
