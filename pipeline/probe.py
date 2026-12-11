import collections, re, sys
import tables as T, gametext as G
cards=T.rows('card(*)@card.db'); se={**T.rows('card(*)@skill_eff.db'), **T.rows('cs(*)@skill_eff.db')}; cs=T.rows('cs(*)@cs.db'); tt=T.rows('cs(*)@tooltip.db')
parent={r['change_link_card_id']:cards.get(r['link_card_id']) for r in T.rows('card(*)@card_r_spark.db').values()}
def ctx(lang):
    tx=T.text(lang)
    def tip(i):
        r=tt.get(i)
        return (tx.get(r['title']) if r else None) or tx.get(f'tooltip@box_tooltip_title@{i.lower()}') or tx.get(f'tooltip@title@{i.lower()}')
    def tal(t): return tx.get('tooltip@title@'+t.lower()) or tx.get(t.lower())
    return tx,tip,tal
def run(cid,lang='en'):
    tx,tip,tal=ctx(lang); return G.render(cards[cid],tx,se,cs,tip,tal,parent.get(cid))
if __name__=='__main__':
  for lang in ['en','zht','ja','ko']:
    tx,tip,tal=ctx(lang)
    ok=0; bad=collections.Counter(); ex={}
    for cid,c in cards.items():
        if not re.match(r'c_\d+_',cid): continue
        try: G.render(c,tx,se,cs,tip,tal,parent.get(cid)); ok+=1
        except G.Unresolved as e:
            k=str(e).split(':')[0][:40]; bad[k]+=1; ex.setdefault(k,(cid,str(e)[:220]))
    print(lang, ok, sum(bad.values()))
    if lang=='en':
        for k,v in bad.most_common(30): print('  ',v,k,ex[k])
