"""v836 (anh Việt 16/12/2026): GitHub Actions tự đọc site, thay trình duyệt trên máy anh.

Chạy bằng workflow `kiem-site.yml` (chỉ bấm tay hoặc phiên Claude gọi
`gh workflow run kiem-site.yml`). CHỈ ĐỌC, không ghi gì lên site:

1. ping: `/api/method/ping` trả 200 chưa (chờ tối đa CHO_PHUT phút, dùng sau deploy
   khi site còn trả 503 "Updating").
2. APPVER trên `/assets/vagabond/js/app_bep.js` (trang công khai), so với số mong đợi.
3. Tóm tắt đã làm sạch `vagabond.giam_sat_may.bao_cao` bằng khoá API của tài khoản
   máy (vai "VGB - Giám sát máy"): nhóm Error Log, Patch Log, tác vụ nền hỏng.

Repo công khai nên log job ai cũng đọc. Tệp này chỉ in đúng các ô đã làm sạch mà
máy chủ trả về, lọc thêm một lần nữa (che số dài, thư điện tử), và KHÔNG BAO GIỜ
in thân trả lời lỗi của máy chủ hay khoá.

Mã trả về: 0 đạt; 1 site không lên, APPVER lệch, khoá sai; 2 thiếu khoá (chỉ chạy
được bước 1 và 2).
"""
import datetime as dt
import json
import os
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

DUONG_PING = '/api/method/ping'
DUONG_JS = '/assets/vagabond/js/app_bep.js'
DUONG_BAO_CAO = '/api/method/vagabond.giam_sat_may.bao_cao'
DAU_JSON = 'KET_QUA_JSON '
TRAN_JS = 40 * 1024 * 1024
# Lớn hơn mọi trần danh sách của máy chủ (60 nhóm, 200 bản vá) để không cắt lần hai.
TRAN_DS = 500
_APPVER = re.compile(r"var APPVER\s*=\s*'(\d+)'")
_SO_DAI = re.compile(r'\d{5,}')
_THU = re.compile(r'[^\s@]+@[^\s@]+')
_MOC = re.compile(r'^\d{4}-\d{2}-\d{2}([ T]\d{2}:\d{2}(:\d{2})?)?$')


def sach(x):
    """Lưới cuối cho mọi chuỗi in ra log. THUẦN."""
    s = str(x if x is not None else '')
    s = _THU.sub('[thu]', s)
    s = _SO_DAI.sub('[so]', s)
    return s[:80]


def sach_sau(x):
    """Làm sạch đệ quy dict/list trả về từ máy chủ. Khoá dict cũng lọc. THUẦN."""
    if isinstance(x, dict):
        return {sach(k): sach_sau(v) for k, v in x.items()}
    if isinstance(x, list):
        return [sach_sau(v) for v in x[:TRAN_DS]]
    if isinstance(x, bool) or x is None:
        return x
    if isinstance(x, (int, float)):
        return x
    return sach(x)


def doc_appver(js):
    m = _APPVER.search(js or '')
    return m.group(1) if m else ''


def kiem_moc(tu_luc):
    """Mốc phải dạng YYYY-MM-DD HH:MM để không chèn được gì vào URL. THUẦN."""
    s = (tu_luc or '').strip()
    if s and not _MOC.match(s):
        raise ValueError('Mốc giờ phải dạng YYYY-MM-DD HH:MM (giờ Việt Nam)')
    return s


def _mo(url, khoa='', timeout=30):
    dau = {'User-Agent': 'Vagabond-KiemSite', 'Accept': 'application/json'}
    if khoa:
        dau['Authorization'] = 'token ' + khoa
    return urllib.request.urlopen(urllib.request.Request(url, headers=dau), timeout=timeout)


def cho_ping(site, cho_phut, mo=_mo, ngu=time.sleep, dong_ho=time.monotonic):
    """Chờ ping 200. Trả (đạt, câu). Không ném."""
    het = dong_ho() + max(0, cho_phut) * 60
    lan = 0
    while True:
        lan += 1
        try:
            with mo(site + DUONG_PING) as r:
                if r.status == 200:
                    return True, 'ping 200 sau %d lần thử' % lan
                cau = 'ping trả HTTP %s' % r.status
        except urllib.error.HTTPError as e:
            cau = 'ping trả HTTP %s' % e.code
        except Exception as e:
            cau = 'không kết nối được site (%s)' % type(e).__name__
        if dong_ho() >= het:
            return False, cau
        ngu(20)


def doc_js(site, mo=_mo):
    try:
        # Codex #805: APPVER nằm sâu trong bundle (hơn 1,6 MB), phải đọc hết tệp (trần 40 MB).
        with mo(site + DUONG_JS + '?t=%d' % int(time.time())) as r:
            av = doc_appver(r.read(TRAN_JS).decode('utf-8', 'replace'))
        return av, ('' if av else 'không thấy APPVER trong app_bep.js')
    except urllib.error.HTTPError as e:
        return '', 'app_bep.js trả HTTP %s' % e.code
    except Exception as e:
        return '', 'không đọc được app_bep.js (%s)' % type(e).__name__


def doc_bao_cao(site, khoa, tu_luc, mo=_mo):
    """Gọi cửa đọc tóm tắt. Trả (dict đã làm sạch, câu lỗi). Không in thân lỗi."""
    url = site + DUONG_BAO_CAO
    if tu_luc:
        url += '?' + urllib.parse.urlencode({'tu_luc': tu_luc})
    try:
        with mo(url, khoa) as r:
            j = json.loads(r.read().decode('utf-8', 'replace'))
    except urllib.error.HTTPError as e:
        goi_y = {401: 'khoá API sai hoặc đã bị thu hồi', 403: 'tài khoản máy chưa có vai VGB - Giám sát máy',
                 404: 'site chưa có bản v836 (chưa deploy)', 417: 'mốc giờ không hợp lệ'}.get(e.code, '')
        return None, ('cửa đọc trả HTTP %s %s' % (e.code, goi_y)).strip()
    except Exception as e:
        return None, 'không gọi được cửa đọc (%s)' % type(e).__name__
    x = j.get('message') if isinstance(j, dict) else None
    if not isinstance(x, dict):
        return None, 'cửa đọc trả dữ liệu không đúng dạng'
    return sach_sau(x), ''


def _cat(khoi):
    if not khoi.get('bi_cat'):
        return ''
    phan = []
    if khoi.get('doc_bi_cat'):
        phan.append('đọc chạm trần')
    if khoi.get('so_bi_bo'):
        phan.append('máy chủ bỏ bớt %s mục' % khoi['so_bi_bo'])
    return ' (bị cắt: %s)' % (', '.join(phan) or 'không rõ')


def _con(ds, hien, ten):
    con = len(ds or []) - hien
    return ['  - còn %d %s nữa, xem dòng KET_QUA_JSON' % (con, ten)] if con > 0 else []


def tom_tat(kq):
    """Bảng markdown ngắn cho trang tóm tắt của job. THUẦN."""
    d = ['## Kiểm site', '']
    d.append('- Site lên: %s (%s)' % ('có' if kq['ping'] else 'KHÔNG', kq['ping_cau']))
    av = kq.get('appver') or '?'
    if kq.get('appver_mong'):
        d.append('- APPVER: %s, mong %s: %s' % (av, kq['appver_mong'], 'khớp' if av == kq['appver_mong'] else 'LỆCH'))
    else:
        d.append('- APPVER: %s' % av)
    if kq.get('appver_cau'):
        d.append('  - %s' % kq['appver_cau'])
    bc = kq.get('bao_cao')
    if not bc:
        d.append('- Tóm tắt site: chưa đọc được (%s)' % (kq.get('bao_cao_cau') or 'không rõ'))
        return '\n'.join(d) + '\n'
    d.append('- Đọc từ %s tới %s (giờ site)' % (bc.get('tu_luc'), bc.get('luc_site')))
    if bc.get('hen_gio_tat'):
        d.append('- **Bộ hẹn giờ của site đang TẮT**')
    loi = bc.get('loi') or {}
    d.append('- Error Log: %s dòng%s' % (loi.get('tong', 0), _cat(loi)))
    d.extend(_con(loi.get('nhom'), 20, 'nhóm'))
    for g in (loi.get('nhom') or [])[:20]:
        d.append('  - %s lần | %s | %s | %s | %s | %s tới %s' % (
            g.get('so_lan'), g.get('nhom'), g.get('lop_loi'), g.get('cho') or '-', g.get('doctype') or '-',
            g.get('dau'), g.get('cuoi')))
    bv = bc.get('ban_va') or {}
    d.append('- Patch Log: %s dòng%s' % (bv.get('tong', 0), _cat(bv)))
    d.extend(_con(bv.get('ds'), 15, 'bản vá cũ hơn'))
    for b in (bv.get('ds') or [])[-15:]:
        d.append('  - %s %s%s' % (b.get('luc'), b.get('ban_va'), ' (bỏ qua)' if b.get('bo_qua') else ''))
    tv = bc.get('tac_vu_hong') or {}
    d.append('- Tác vụ nền hỏng: %s lần%s' % (tv.get('tong', 0), _cat(tv)))
    d.extend(_con(tv.get('nhom'), 15, 'tác vụ'))
    for t in (tv.get('nhom') or [])[:15]:
        d.append('  - %s lần | %s | cuối %s' % (t.get('so_lan'), t.get('tac_vu'), t.get('cuoi')))
    return '\n'.join(d) + '\n'


def ma_tra_ve(kq):
    """0 đạt, 1 hỏng, 2 thiếu khoá. THUẦN."""
    if not kq['ping']:
        return 1
    # Codex #805: không đọc được APPVER là hỏng, kể cả khi không có số mong để so.
    if not kq.get('appver'):
        return 1
    if kq.get('appver_mong') and kq.get('appver') != kq['appver_mong']:
        return 1
    if not kq.get('co_khoa'):
        return 2
    if not kq.get('bao_cao'):
        return 1
    return 0


def chay(env, mo=_mo, ngu=time.sleep, dong_ho=time.monotonic):
    site = (env.get('SITE_URL') or 'https://app.thevagabondpatisserie.com').strip().rstrip('/')
    if not site.startswith('https://'):
        raise ValueError('SITE_URL phải bắt đầu bằng https://')
    tu_luc = kiem_moc(env.get('TU_LUC'))
    appver_mong = (env.get('APPVER_MONG') or '').strip()
    if appver_mong and not appver_mong.isdigit():
        raise ValueError('APPVER_MONG chỉ gồm chữ số')
    try:
        cho_phut = min(15, max(0, int(env.get('CHO_PHUT') or 0)))
    except ValueError:
        cho_phut = 0
    khoa_k, khoa_s = (env.get('VGB_SITE_API_KEY') or '').strip(), (env.get('VGB_SITE_API_SECRET') or '').strip()
    kq = {'site': site, 'appver_mong': appver_mong, 'co_khoa': bool(khoa_k and khoa_s),
          'luc_chay_utc': dt.datetime.now(dt.timezone.utc).strftime('%Y-%m-%d %H:%M:%S')}
    kq['ping'], kq['ping_cau'] = cho_ping(site, cho_phut, mo, ngu, dong_ho)
    kq['appver'], kq['appver_cau'] = doc_js(site, mo) if kq['ping'] else ('', 'bỏ qua vì site chưa lên')
    kq['bao_cao'], kq['bao_cao_cau'] = None, 'chưa có khoá VGB_SITE_API_KEY, VGB_SITE_API_SECRET trong Secrets'
    if kq['ping'] and kq['co_khoa']:
        kq['bao_cao'], kq['bao_cao_cau'] = doc_bao_cao(site, khoa_k + ':' + khoa_s, tu_luc, mo)
    return kq


def main():
    kq = chay(os.environ)
    print(DAU_JSON + json.dumps(kq, ensure_ascii=False, sort_keys=True))
    bang = tom_tat(kq)
    print(bang)
    duong = os.environ.get('GITHUB_STEP_SUMMARY')
    if duong:
        with open(duong, 'a', encoding='utf-8') as f:
            f.write(bang)
    return ma_tra_ve(kq)


if __name__ == '__main__':
    sys.exit(main())
