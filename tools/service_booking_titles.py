"""Разовое заполнение поля «Название для онлайн-записи» (booking_title) у услуг Altegio.
Запрос: tools/booking_titles_request.json {"titles": {"<service_id>": "<название для клиентов>", ...}}
Меняется только booking_title. Для каждой услуги: читаем карточку, отправляем booking_title,
читаем снова и сверяем название, категорию, цены, длительность, активность и мастеров. При расхождении — стоп.
Отчёт: tools/booking_titles_report.json"""
import json, os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sync_altegio import call, unwrap, LOCATION, ROOT

REQ = ['title', 'category_id', 'price_min', 'price_max', 'duration', 'is_multi', 'tax_variant', 'vat_id',
       'is_need_limit_date', 'seance_search_start', 'seance_search_finish', 'step', 'seance_search_step']
CHECK = ['title', 'category_id', 'price_min', 'price_max', 'duration', 'active', 'comment']

def staff(s):
    return sorted((x.get('id'), x.get('seance_length')) for x in (s.get('staff') or []))

def get(sid, auth):
    s = unwrap(call('GET', f'/company/{LOCATION}/services/{sid}', auth))
    return s[0] if isinstance(s, list) else s

def main():
    req = json.load(open(os.path.join(ROOT, 'tools/booking_titles_request.json')))
    rep_f = os.path.join(ROOT, 'tools/booking_titles_report.json')
    rep = {'done': {}, 'errors': {}}
    partner, login, pw = (os.environ.get(k, '') for k in ('ALTEGIO_PARTNER_TOKEN', 'ALTEGIO_LOGIN', 'ALTEGIO_PASSWORD'))
    a = unwrap(call('POST', '/auth', f'Bearer {partner.strip()}', {'login': login.strip(), 'password': pw}))
    ut = a['user_token']
    # кто входит: имя и id пользователя Altegio (без токена и пароля), логин — замаскирован
    lg = login.strip(); rep['user'] = {'id': a.get('id'), 'name': a.get('name'), 'login': (lg[:3] + '***' + lg[-4:]) if len(lg) > 7 else '***'}
    auth = f'Bearer {partner.strip()}, User {ut}'
    if req.get('perms'):   # права этого пользователя, только пункты про услуги и настройки
        def walk(o, path=''):
            if isinstance(o, dict):
                for k, v in o.items(): yield from walk(v, f'{path}.{k}' if path else str(k))
            elif isinstance(o, list):
                for i, v in enumerate(o): yield from walk(v, f'{path}[{i}]')
            else: yield path, o
        try:
            pm = unwrap(call('GET', f'/locations/{LOCATION}/users/{a.get("id")}/permissions', auth))
            rep['perms'] = {k: v for k, v in walk(pm) if any(w in k.lower() for w in ('serv', 'setting', 'settings'))}
            rep['perms_total'] = sum(1 for _ in walk(pm))
        except Exception as e: rep['perms_error'] = str(e)[:300]
    if req.get('who_only'):
        json.dump(rep, open(rep_f, 'w'), ensure_ascii=False, indent=1); return
    if req.get('inspect'):   # полные карточки услуг (без клиентских данных) для сравнения
        rep['inspect'] = {}
        for sid in req['inspect']:
            try: rep['inspect'][sid] = get(sid, auth)
            except Exception as e: rep['inspect'][sid] = {'error': str(e)[:300]}
        json.dump(rep, open(rep_f, 'w'), ensure_ascii=False, indent=1); return
    def in_booking(ids):   # какие из услуг видит клиентская онлайн-запись
        d = unwrap(call('GET', f'/book_services/{LOCATION}', auth)) or {}
        have = {x.get('id') for x in (d.get('services') or [])}
        return [int(i) for i in ids if int(i) in have]
    if req.get('book_check'):   # только проверить, что видит онлайн-запись
        rep['book_after'] = in_booking(req.get('watch') or [])
        json.dump(rep, open(rep_f, 'w'), ensure_ascii=False, indent=1); return
    if req.get('put_test'):   # booking_title через PUT /services (как в настройках), со всеми мастерами; до/после — в отчёт
        ids = list(req['put_test'])
        rep['book_before'] = in_booking(req.get('watch') or ids)
        for sid in ids:
            new = req['put_test'][sid]
            try:
                s0 = get(sid, auth)
                body = dict(title=s0.get('title'), category_id=s0.get('category_id'), price_min=s0.get('price_min'),
                            price_max=s0.get('price_max'), duration=s0.get('duration'), comment=s0.get('comment') or '',
                            booking_title=new, active=1, weight=s0.get('weight'),
                            staff=[{'id': x.get('id'), 'seance_length': x.get('seance_length')} for x in (s0.get('staff') or [])])
                call('PUT', f'/services/{LOCATION}/{sid}', auth, body)
                time.sleep(0.5)
                s2 = get(sid, auth)
                diff = [k for k in CHECK if str(s0.get(k)) != str(s2.get(k))]
                if staff(s0) != staff(s2): diff.append('staff')
                rep.setdefault('put', {})[sid] = {'booking_title': s2.get('booking_title'), 'ok': (s2.get('booking_title') or '') == new,
                    'flags_before': [s0.get('active'), s0.get('is_online'), s0.get('service_type')],
                    'flags_after': [s2.get('active'), s2.get('is_online'), s2.get('service_type')], 'diff': diff}
                if diff or (s2.get('booking_title') or '') != new: break
            except Exception as e:
                rep.setdefault('put', {})[sid] = {'error': str(e)[:400]}; break
        time.sleep(2)
        rep['book_after'] = in_booking(req.get('watch') or ids)
        json.dump(rep, open(rep_f, 'w'), ensure_ascii=False, indent=1); return
    if req.get('online_fix'):   # вернуть онлайн-запись: тот же PATCH с active=1 и is_online=true, до/после — в отчёт
        for sid in req['online_fix']:
            try:
                s0 = get(sid, auth)
                body = {k: s0.get(k) for k in REQ}
                for k in ('tax_variant', 'vat_id', 'seance_search_start', 'seance_search_finish', 'step', 'seance_search_step'):
                    if body[k] is None: body[k] = 0
                for k in ('is_multi', 'is_need_limit_date'): body[k] = bool(body[k])
                body.update(booking_title=s0.get('booking_title') or '', comment=s0.get('comment') or '', active=1, is_online=True)
                call('PATCH', f'/company/{LOCATION}/services/{sid}', auth, body)
                time.sleep(0.4)
                s2 = get(sid, auth)
                diff = [k for k in CHECK if k != 'active' and str(s0.get(k)) != str(s2.get(k))]
                if staff(s0) != staff(s2): diff.append('staff')
                if (s2.get('booking_title') or '') != (s0.get('booking_title') or ''): diff.append('booking_title')
                rep.setdefault('online', {})[sid] = {'before': [s0.get('active'), s0.get('is_online')], 'after': [s2.get('active'), s2.get('is_online')], 'diff': diff}
                if diff: break
            except Exception as e:
                rep.setdefault('online', {})[sid] = {'error': str(e)[:300]}; break
        json.dump(rep, open(rep_f, 'w'), ensure_ascii=False, indent=1); return
    n = 0
    for sid, new in req['titles'].items():
        if req.get('limit') and n >= req['limit']: break
        n += 1
        try:
            s = get(sid, auth)
            if (s.get('booking_title') or '').strip() == new:
                rep['done'][sid] = {'title': s.get('title'), 'booking_title': new, 'note': 'уже было'}; continue
            body = {k: s.get(k) for k in REQ}   # обязательные поля — те же, что сейчас в карточке
            for k in ('tax_variant', 'vat_id', 'seance_search_start', 'seance_search_finish', 'step', 'seance_search_step'):
                if body[k] is None: body[k] = 0
            for k in ('is_multi', 'is_need_limit_date'): body[k] = bool(body[k])
            body['active'] = s.get('active'); body['comment'] = s.get('comment') or ''   # иначе Altegio сбрасывает их
            body['booking_title'] = new
            call('PATCH', f'/company/{LOCATION}/services/{sid}', auth, body)
            time.sleep(0.4)
            s2 = get(sid, auth)
            diff = [k for k in CHECK if k != 'active' and str(s.get(k)) != str(s2.get(k))]   # активность включаем обратно отдельно (Altegio её сбрасывает)
            if staff(s) != staff(s2): diff.append('staff')
            if (s2.get('booking_title') or '').strip() != new: diff.append('booking_title не сменился')
            if diff:
                rep['errors'][sid] = {'title': s.get('title'), 'diff': {k: [s.get(k), s2.get(k)] for k in diff if k in s},
                                      'booking_title': s2.get('booking_title'), 'note': ', '.join(diff)}
                print('СТОП: расхождение', sid, diff); break
            rep['done'][sid] = {'title': s2.get('title'), 'booking_title': new, 'old_booking_title': s.get('booking_title'), 'active_after': s2.get('active')}
            print('ok', sid, new)
        except Exception as e:
            rep['errors'][sid] = {'note': str(e)[:400]}
            print('ошибка', sid, e); break
    json.dump(rep, open(rep_f, 'w'), ensure_ascii=False, indent=1)

if __name__ == '__main__':
    main()
