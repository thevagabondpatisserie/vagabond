# Tạm thời (16/12/2026): dò chỗ trong mã của các lỗi lặp. CHỈ ĐỌC, chỉ in tên tệp mã, dòng, hàm,
# lớp lỗi và DẠNG câu lỗi đã che (chuỗi trong nháy, số, chữ có dấu). Không in tiêu đề, không tên bản ghi.
import collections, hashlib, json, os, re, urllib.error, urllib.parse, urllib.request
site = (os.environ.get('SITE_URL') or 'https://app.thevagabondpatisserie.com').rstrip('/')
khoa = os.environ['VGB_SITE_API_KEY'] + ':' + os.environ['VGB_SITE_API_SECRET']
TU, DEN = os.environ.get('TU_LUC', '2026-12-16 14:00'), os.environ.get('DEN_LUC', '2026-12-16 18:30')
KHUNG = re.compile(r'File "([^"]+)", line (\d+), in ([A-Za-z_<>][A-Za-z0-9_<>]*)')
def che(s):
    s = re.sub(r"'[^']*'|\"[^\"]*\"", "<s>", s)
    s = re.sub(r'[^\s@]+@[^\s@]+', '<thu>', s)
    s = re.sub(r'\d+', '<n>', s)
    s = re.sub(r'\S*[^\x00-\x7f]\S*', '<chu>', s)
    return s[:120]
def lay(trang):
    q = {'fields': json.dumps(['method', 'error', 'creation']),
         'filters': json.dumps([['creation', '>=', TU], ['creation', '<=', DEN]]),
         'order_by': 'creation desc', 'limit_page_length': 500, 'limit_start': trang * 500}
    url = site + '/api/resource/Error%20Log?' + urllib.parse.urlencode(q)
    r = urllib.request.Request(url, headers={'Authorization': 'token ' + khoa, 'Accept': 'application/json', 'User-Agent': 'Vagabond-KiemSite'})
    return json.loads(urllib.request.urlopen(r, timeout=60).read())['data']
try:
    ds = []
    for t in range(8):
        x = lay(t); ds += x
        if len(x) < 500: break
except urllib.error.HTTPError as e:
    print('HTTP', e.code); raise SystemExit(0)
nhom = collections.OrderedDict()
for d in ds:
    vet = d.get('error') or ''
    dong = [l.strip() for l in vet.splitlines() if l.strip()]
    cuoi = dong[-1] if dong else ''
    lop = cuoi.split(':', 1)[0][:60]
    if not re.match(r'^[A-Za-z_][\w.]*$', lop): lop = 'khong_ro'
    if not lop.endswith(('ValueError', 'LockTimeoutError', 'Timeout', 'TypeError', 'KeyError')): continue
    msg = che(cuoi.split(':', 1)[1]) if ':' in cuoi else ''
    kh = [('%s:%s %s' % (p.split('apps/', 1)[-1], n, h)) for p, n, h in KHUNG.findall(vet)]
    kh = [k for k in kh if re.match(r'^[\w./\-]+:\d+ \S+$', k)]
    tieu = hashlib.sha256((d.get('method') or '').encode()).hexdigest()[:8]
    k = (lop, msg, tuple(kh[-14:]))
    g = nhom.setdefault(k, {'so': 0, 'dau': d['creation'][:19], 'cuoi': d['creation'][:19], 'tieu_de_bam': set()})
    g['so'] += 1; g['dau'] = min(g['dau'], d['creation'][:19]); g['tieu_de_bam'].add(tieu)
print('TONG_DOC', len(ds))
for (lop, msg, kh), g in sorted(nhom.items(), key=lambda x: -x[1]['so']):
    print('=== %s x%d %s..%s tieu_de_bam=%s' % (lop, g['so'], g['dau'], g['cuoi'], sorted(g['tieu_de_bam'])[:5]))
    print('    cau:', msg)
    for k in kh: print('    ', k)
