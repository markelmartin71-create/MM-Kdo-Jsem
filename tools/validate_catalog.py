import json,re,unicodedata,collections
from pathlib import Path
root=Path(__file__).resolve().parents[1]
caps=json.loads((root/'tools/catalog_targets.json').read_text())
data=json.loads((root/'people.json').read_text())
norm=lambda s: ''.join(c for c in unicodedata.normalize('NFKD',s.casefold()) if not unicodedata.combining(c)).strip()
counts=collections.Counter()
names=set()
for p in data:
    assert p['category'] in caps,p
    assert all(p.get(k) for k in ('name','image','source','credit')),p
    assert not re.fullmatch(r'Q\d+',p['name']),p
    assert p['image'].startswith('https://') and p['source'].startswith('https://commons.wikimedia.org/'),p
    assert norm(p['name']) not in names,p
    names.add(norm(p['name'])
    )
    counts[p['category']]+=1
    if p['category']=='Film':
        assert 1950<=p['year']<=2100 and p.get('photoNote') and p.get('hint'),p
assert all(0<counts[c]<=cap for c,cap in caps.items()),counts
page=(root/'index.html').read_text()
assert all(f'<option>{c}</option>' in page for c in caps)
assert '<option>Sport</option>' not in page
Path('/tmp/mm-game.js').write_text(page.split('<script>',1)[1].split('</script>',1)[0])
print('Validated',len(data),'questions:',dict(counts))
