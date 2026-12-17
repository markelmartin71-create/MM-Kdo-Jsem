import json, urllib.request, urllib.parse, time
from pathlib import Path
UA='MM-Kdo-Jsem/1.0 (https://github.com/markelmartin71-create/MM-Kdo-Jsem)'
def get(url,params):
    req=urllib.request.Request(url+'?'+urllib.parse.urlencode(params),headers={'User-Agent':UA})
    for i in range(3):
        try:
            with urllib.request.urlopen(req,timeout=90) as r: return json.load(r)
        except Exception:
            if i==2: raise
            time.sleep(5*(i+1))
groups=[('Hudba CZ/SK','Q177220',True,450),('Hudba svět','Q177220',False,550),('Film','Q33999',True,200),('Film','Q33999',False,500),('Sport','Q2066131',False,550),('DJ','Q130857',False,350),('Ostatní','Q82955',False,180)]
out={}
for category,occupation,local,limit in groups:
    region='FILTER EXISTS { ?person wdt:P27 ?country . VALUES ?country { wd:Q213 wd:Q214 wd:Q33946 } }' if local else 'FILTER NOT EXISTS { ?person wdt:P27 ?country . VALUES ?country { wd:Q213 wd:Q214 wd:Q33946 } }'
    query='SELECT ?person ?personLabel ?photo ?links WHERE { ?person wdt:P31 wd:Q5; wdt:P106 wd:'+occupation+'; wdt:P18 ?photo; wikibase:sitelinks ?links. '+region+' SERVICE wikibase:label { bd:serviceParam wikibase:language "cs,en". } } ORDER BY DESC(?links) LIMIT '+str(limit)
    try: rows=get('https://query.wikidata.org/sparql',{'query':query,'format':'json'})['results']['bindings']
    except Exception as e:
        print(category,e); continue
    for start in range(0,len(rows),20):
        batch=rows[start:start+20]
        titles=['File:'+urllib.parse.unquote(x['photo']['value'].split('/')[-1]) for x in batch]
        try: data=get('https://commons.wikimedia.org/w/api.php',{'action':'query','format':'json','titles':'|'.join(titles),'prop':'imageinfo','iiprop':'url|extmetadata','iiurlwidth':600,'redirects':1})
        except Exception as e:
            print(e); continue
        pages={p['title'].replace('_',' '):p for p in data['query']['pages'].values()}
        for row,title in zip(batch,titles):
            page=pages.get(title.replace('_',' '),{})
            info=page.get('imageinfo',[{}])[0]
            m=info.get('extmetadata',{})
            val=lambda k:m.get(k,{}).get('value','')
            license=val('LicenseShortName')
            if not (license in ('Public domain','CC0','CC BY 4.0','CC BY 3.0','CC BY 2.0','CC BY-SA 4.0','CC BY-SA 3.0','CC BY-SA 2.0')): continue
            if 'AI-generated' in val('Categories') or 'AI generated' in val('Categories'): continue
            if not info.get('thumburl'): continue
            import re,html
            artist=html.unescape(re.sub('<[^>]+>','',val('Artist')))
            key=row['person']['value']
            out[key]={'name':row['personLabel']['value'],'category':category,'hint':category,'image':info['thumburl'],'source':info['descriptionurl'],'credit':artist+' — '+license+' — '+val('LicenseUrl')}
        time.sleep(1)
if not out: raise SystemExit('No licensed candidates; existing catalog unchanged')
Path('catalog-candidates.json').write_text(json.dumps(list(out.values()),ensure_ascii=False,indent=2))
print('Candidates requiring human photo review:',len(out))
