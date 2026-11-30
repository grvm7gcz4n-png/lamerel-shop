"""Ежедневная проверка новинок из Altegio: что пришло без ручного названия.
Печатает JSON: товары брендов без записи в catalog_src (P/FACE), прочие товары без строки в other_catalog.txt,
и состояние последней синхронизации. Ничего не меняет."""
import json, os, sys, datetime
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import catalog_src
P = catalog_src.P; FACE = getattr(catalog_src, 'FACE', {}); FACE_BRANDS = getattr(catalog_src, 'FACE_BRANDS', set())
live = json.load(open(os.path.join(ROOT, 'tools/altegio_live.json')))
status = json.load(open(os.path.join(ROOT, 'tools/sync_status.json')))
known = {str(k) for k in P} | {str(k) for k in FACE}
omap = {ln.split('|')[0].strip() for ln in open(os.path.join(ROOT, 'tools/other_catalog.txt')) if ln.strip() and not ln.startswith('#')}
brand_new = []
for sid, g in live['goods'].items():
    if sid in known or not g.get('price'): continue   # без цены на сайт не попадает
    if g['brand'] in FACE_BRANDS and g['stock'] <= 0: continue   # уход за лицом показываем только в наличии
    brand_new.append(dict(id=sid, brand=g['brand'], title=g['title'], price=g['price'], stock=g['stock'], barcode=g.get('barcode', '')))
other_new = [dict(id=sid, title=g['title'], price=g['price'], stock=g['stock'], barcode=g.get('barcode', ''))
             for sid, g in (live.get('other') or {}).items() if sid not in omap and sid not in {'24567897','21963206','24618829'} and g.get('stock', 0) > 0 and g.get('price')]
upd = datetime.datetime.fromisoformat(live['updated'])
age_h = round((datetime.datetime.now(datetime.timezone.utc) - upd).total_seconds() / 3600, 1)
print(json.dumps(dict(live_updated=live['updated'], live_age_hours=age_h, last_sync_ok=status.get('ok'),
                      last_sync_steps=status.get('steps', [])[-3:], brand_without_name=brand_new, other_without_name=other_new),
                 ensure_ascii=False, indent=1))
