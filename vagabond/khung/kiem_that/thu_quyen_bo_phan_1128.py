"""B1 trên bench thử: khoá riêng, chỉ người/bộ phận giả, rollback bởi nen.

Không gọi cửa trên site thật. Vai của fixture được tạo TRƯỚC mốc so sánh.
Mọi thao tác B1 phải giữ nguyên toàn bộ Has Role và các nguồn role profile.
"""
from contextlib import ExitStack, contextmanager
import json
import uuid
from unittest.mock import patch

import frappe
from vagabond import quyen_bo_phan as q, quyen_bo_phan_doc as dl
from vagabond.khung.kiem_that import nen
from vagabond.khung.kiem_that.nen import ca, dung, la
from vagabond.khung.kiem_that.thu_nhan_su_them_712 import _bo_phan_rieng


def _vai_toan_bo():
    ra = {'vai': frappe.get_all('Has Role', fields=['name', 'parenttype', 'parent', 'parentfield', 'role'], order_by='name', limit_page_length=0)}
    meta = frappe.get_meta('User')
    if meta.has_field('role_profile_name'):
        ra['profile_cu'] = frappe.get_all('User', fields=['name', 'role_profile_name'], order_by='name', limit_page_length=0)
    if meta.has_field('role_profiles'):
        dt = meta.get_field('role_profiles').options
        ra['profile_moi'] = frappe.get_all(dt, fields=['*'], order_by='name', limit_page_length=0)
    ra['profile'] = frappe.get_all('Role Profile', fields=['*'], order_by='name', limit_page_length=0)
    return json.dumps(ra, sort_keys=True, default=str)


def _user(tag, ten, vai, bp=None, web=False, profile=None):
    email = 'b1-%s-%s@example.invalid' % (tag, ten)
    fields = {'role_profiles': [{'role_profile': profile}]} if profile and frappe.get_meta('User').has_field('role_profiles') else ({'role_profile_name': profile} if profile else {})
    frappe.get_doc(dict({'doctype': 'User', 'email': email, 'first_name': 'Người thử ' + ten,
                    'enabled': 1, 'user_type': 'Website User' if web else 'System User',
                    'send_welcome_email': 0, 'roles': [{'role': r} for r in vai]}, **fields)).insert(ignore_permissions=True)
    nen._DA_TAO.append(('User', email))
    if bp is not None:
        e = frappe.get_doc({'doctype': 'Employee', 'first_name': 'Nhân viên thử ' + ten,
                            'gender': 'Male', 'date_of_birth': '2000-01-01', 'date_of_joining': '2026-01-01',
                            'company': nen.cong_ty(), 'status': 'Active', 'user_id': email, 'department': bp})
        e.insert(ignore_permissions=True)
        nen._DA_TAO.append(('Employee', e.name))
        if web:
            # ERPNext gắn vai Employee (có vào bàn làm việc) khi lưu Employee nên
            # tài khoản bị nâng thành System User. Ca cần người còn là tài khoản web.
            frappe.db.delete('Has Role', {'parenttype': 'User', 'parent': email})
            frappe.db.set_value('User', email, 'user_type', 'Website User')
    return email


@contextmanager
def _the_gioi():
    from vagabond import cham_cong, tai_chinh, atelier, nguoi_dung, yeu_cau_ns, onboard
    tag = uuid.uuid4().hex[:10]
    bp = _bo_phan_rieng('B1bep' + tag)
    bp2 = _bo_phan_rieng('B1quay' + tag)
    for r in sorted(set(nguoi_dung.GOI_THEO_KEY['bep']['vai']) | {'Giám đốc', 'Accounts Manager'}):
        if not frappe.db.exists('Role', r):
            frappe.get_doc({'doctype':'Role','role_name':r,'desk_access':1}).insert(ignore_permissions=True)
            nen._DA_TAO.append(('Role',r))
    gd = _user(tag, 'duyet', ['Giám đốc', 'Accounts Manager'])
    role = 'B1 Desk thử ' + tag
    frappe.get_doc({'doctype':'Role','role_name':role,'desk_access':1}).insert(ignore_permissions=True)
    nen._DA_TAO.append(('Role',role))
    kt = _user(tag, 'soan', ['Accounts Manager', role], bp2)
    profile = frappe.get_doc({'doctype':'Role Profile','role_profile':'B1 profile thử '+tag,
                              'roles':[{'role':r} for r in nguoi_dung.GOI_THEO_KEY['bep']['vai']]}).insert(ignore_permissions=True)
    nen._DA_TAO.append(('Role Profile',profile.name))
    nv = _user(tag, 'nhanvien', nguoi_dung.GOI_THEO_KEY['bep']['vai'] + [role], bp, profile=profile.name)
    khac = _user(tag, 'web', [], '', web=True)
    ids = [gd, kt, nv, khac]
    goc, ten = frappe.session.user, 'de-xuat-thu-' + tag
    for u in ids:
        frappe.clear_cache(user=u)
    dung('profile đã trải vai xuống User', set(nguoi_dung.GOI_THEO_KEY['bep']['vai']) <= set(frappe.get_roles(nv)))
    dung('vai tay ngoài profile còn ở người soạn', role in frappe.get_roles(kt))
    la('fixture tài khoản web còn là Website User', frappe.db.get_value('User', khac, 'user_type'), 'Website User')
    doc_that = dl.doc_nguoi
    with ExitStack() as stack:
        stack.enter_context(patch.object(q, 'TEN', ten))
        stack.enter_context(patch.object(q, '_bo_phan', return_value=[frappe._dict(name=bp), frappe._dict(name=bp2)]))
        stack.enter_context(patch.object(dl, 'doc_nguoi', side_effect=lambda chi=None: doc_that(ids if chi is None else [u for u in chi if u in ids])))
        stack.enter_context(nen.singles_rieng(cham_cong.DT_CD, tai_chinh.DT_CAI, atelier.DT_CD, onboard.DT_CD))
        # Huy hiệu không tham gia tính ô, không đếm phiếu của người ngoài fixture.
        stack.enter_context(patch.object(yeu_cau_ns, 'dem_cho_duyet', return_value=0))
        stack.enter_context(patch.object(cham_cong, 'so_dang_ky_cho', return_value=0))
        # Bọc quan sát, vẫn chạy toàn bộ dịch vụ thật. So cả lượt đọc và lượt
        # bị từ chối ngay sau từng lời gọi, không chỉ so ở cuối ca.
        def giu_vai(fn):
            def chay(*args, **kwargs):
                truoc = _vai_toan_bo()
                try:
                    return fn(*args, **kwargs)
                finally:
                    la('vai/profile giữ nguyên sau ' + fn.__name__, _vai_toan_bo(), truoc)
            chay._vgb_goc = fn  # hàm thật đã khai whitelist, cho ca kiểm cửa
            return chay
        for name in ('xem', 'soan_de_xuat', 'xem_truoc', 'luu_bo_phan', 'xem_nguoi', 'luu_nguoi'):
            stack.enter_context(patch.object(q, name, giu_vai(getattr(q, name))))
        try:
            frappe.set_user(gd)
            yield {'gd': gd, 'kt': kt, 'nv': nv, 'khac': khac, 'bp': bp, 'bp2': bp2, 'ids': ids, 'ten': ten}
        finally:
            frappe.set_user(goc)
            # Khung bench chỉ rollback savepoint, không commit request. Nhả các lượt
            # GET_LOCK của riêng ca; trên app callback commit/rollback làm việc này.
            for _ in range(100):
                if frappe.db.sql('select release_lock(%s)', ('vgb_b1_' + ten,))[0][0] != 1:
                    break
            for dt in (q.DT, q.PC):
                loc = {'name': ten} if dt == q.DT else {'ban_quyen': ten}
                for name in frappe.get_all(dt, filters=loc, pluck='name'):
                    nen._DA_TAO.append((dt, name))


def _chan(fn, chu=''):
    truoc = _vai_toan_bo()
    try:
        fn()
    except (frappe.PermissionError, frappe.ValidationError) as e:
        if chu:
            dung('lý do từ chối: ' + chu, chu in str(e))
        frappe.clear_messages()
        return
    finally:
        la('lượt bị từ chối giữ nguyên vai/profile', _vai_toan_bo(), truoc)
    dung('phải từ chối', False)


@ca('v1130 B1 bench: soạn, soạn lại, sửa, xem trước, hai phiên bản; mọi vai và profile giữ nguyên')
def soan_va_sua():
    with _the_gioi() as w:
        truoc = _vai_toan_bo()
        def chay(fn):
            r = fn()
            la('toàn bộ Has Role và role profile giữ nguyên sau thao tác', _vai_toan_bo(), truoc)
            return r
        la('chưa soạn không tạo bản ghi', chay(q.xem)['da_soan'], 0)
        dung('schema không gieo bảng', not frappe.db.exists(q.DT, w['ten']))
        r = chay(lambda: q.soan_de_xuat(0))
        la('đề xuất đầu', r['phien_ban'], 1)
        rows = chay(q.xem_truoc)['nguoi']
        dung('tài khoản web chưa gói vẫn có trong xem trước', w['khac'] in [x['user'] for x in rows])
        dung('người chưa bộ phận ở đầu', rows[0]['chua_bo_phan'])
        r = chay(lambda: q.luu_bo_phan(w['bp'], 'nhan_vien', [], 1))
        r = chay(lambda: q.soan_de_xuat(r['phien_ban']))
        dung('soạn lại giữ nhóm đã bỏ hết', not [x for x in q.xem()['dong'] if x['bo_phan'] == w['bp'] and x['cap'] == 'nhan_vien'])
        r = chay(lambda: q.luu_nguoi(w['nv'], [{'bo_phan': w['bp2'], 'cap': 'nhan_vien'}],
                                  [{'ma_o':'KIT', 'cach':'Bớt', 'ly_do':'Thử phân công', 'nguoi_cap':w['nv'], 'luc_cap':'1900-01-01'}], r['phien_ban']))
        p = chay(lambda: q.xem_nguoi(w['nv']))
        la('máy chủ đóng dấu đúng người', p['ngoai_le'][0]['nguoi_cap'], w['gd'])
        dung('không tin giờ từ client', str(p['ngoai_le'][0]['luc_cap']).startswith('1900') is False)
        r = chay(lambda: q.soan_de_xuat(r['phien_ban']))
        la('soạn lại giữ ngoại lệ đã sửa', q.xem_nguoi(w['nv'])['ngoai_le'][0]['cach'], 'Bớt')
        _chan(lambda: q.luu_bo_phan(w['bp'], 'nhan_vien', ['KIT'], 1), 'người khác sửa')
        la('từ chối phiên bản cũng không ghi vai', _vai_toan_bo(), truoc)
        r = chay(lambda: q.soan_de_xuat(r['phien_ban'], tu_dau=1))
        dung('từ đầu được dựng lại mẫu', any(x['bo_phan']==w['bp'] and x['ma_o']=='KIT' for x in q.xem()['dong']))
        r = chay(lambda: q.luu_bo_phan(w['bp2'], 'nhan_vien', ['HNGD'], r['phien_ban']))
        r = chay(lambda: q.luu_nguoi(w['nv'], [], [{'ma_o':'HNGD','cach':'Thêm','ly_do':'Phân công đã duyệt'}], r['phien_ban']))
        frappe.set_user(w['kt'])
        r = chay(lambda: q.soan_de_xuat(r['phien_ban'], tu_dau=1))
        frappe.set_user(w['gd'])
        chay(lambda: q.soan_de_xuat(r['phien_ban']))
        dung('reset không làm mất dấu giữ dòng giám đốc', any(x['bo_phan']==w['bp2'] and x['ma_o']=='HNGD' for x in q.xem()['dong']))
        nl = chay(lambda: q.xem_nguoi(w['nv']))['ngoai_le']
        la('giữ ngoại lệ giám đốc sau lượt soạn kế tiếp', next(x for x in nl if x['ma_o']=='HNGD')['ly_do'], 'Phân công đã duyệt')


@ca('v1130 B1 bench: cửa dịch vụ và frappe.client, không tự sửa mình, người cài đặt không thay giám đốc')
def cua_quyen():
    from frappe import client
    with _the_gioi() as w:
        q.soan_de_xuat(0)
        q.luu_nguoi(w['nv'], [], [], 1)
        truoc = _vai_toan_bo()
        for u in (w['khac'], w['nv']):
            frappe.set_user(u)
            for fn in (q.xem,q.xem_truoc,lambda:q.xem_nguoi(w['nv']),lambda:q.soan_de_xuat(2),
                       lambda:q.luu_bo_phan(w['bp'],'nhan_vien',[],2),lambda:q.luu_nguoi(w['nv'],[],[],2)):
                _chan(fn)
        # Tài liệu không mở trực tiếp, cả người được dùng dịch vụ cũng phải qua cửa.
        for u in (w['khac'], w['kt'], w['gd']):
            frappe.set_user(u)
            for method in (client.get, client.get_list, client.insert, client.set_value):
                frappe.is_whitelisted(method)
            _chan(lambda: client.get(q.DT, w['ten']))
            _chan(lambda: client.get(q.PC, w['nv']))
            _chan(lambda: client.set_value(q.PC, w['nv'], 'sua_ngoai_le', 0))
            try:
                rows = client.get_list(q.DT, fields=['name'])
                la('API danh sách không lộ đề xuất', rows, [])
            except frappe.PermissionError:
                frappe.clear_messages()
            _chan(lambda: client.insert({'doctype':q.DT,'name':'chen-thu-'+w['ten'], 'trang_thai':'Đề xuất', 'flags':{'vgb_b1_dich_vu':1}}))
            _chan(lambda: client.set_value(q.DT,w['ten'],'phien_ban',999))
        frappe.set_user(w['kt'])
        _chan(lambda:q.luu_nguoi(w['kt'],[],[],2),'Không tự sửa')
        _chan(lambda:q.luu_bo_phan(w['bp2'],'nhan_vien',['HNGD'],2),'Chỉ Giám đốc')
        _chan(lambda:q.luu_nguoi(w['gd'],[],[],2),'giữ nguyên quyền')
        la('mọi lượt bị chặn giữ toàn bộ vai/profile', _vai_toan_bo(), truoc)


@ca('v1130 B1 bench: đọc theo lô bằng boot thật, giữ Website User và giới hạn truy vấn theo số người')
def doc_theo_lo():
    from vagabond import nhan_su
    with _the_gioi() as w:
        people = dl.doc_nguoi()
        dl.hien_nay(people)
        for n in people:
            frappe.set_user(n['user'])
            la('vai lô bằng vai ERPNext thật', set(n['vai']), set(frappe.get_roles()))
            la('ô hiện nay bằng boot thật', n['hien_nay'], nhan_su.o_duoc_vao()['ma'])
        frappe.set_user(w['gd'])
        # 60 bản sao cùng dữ liệu đầu vào: câu đọc phân công theo lô không N+1.
        goc = frappe.db.sql
        dem = []
        def sql(*a, **kw):
            dem.append(1)
            return goc(*a, **kw)
        with patch.object(frappe.db, 'sql', side_effect=sql):
            dl.ngu_canh_theo_lo(people)
            it = len(dem)
            dem.clear()
            dl.ngu_canh_theo_lo((people * 60)[:60])
            nhieu = len(dem)
        dung('60 người không thành hàng trăm truy vấn', nhieu <= it + 5 and nhieu < 50)


@ca('v1130 B1 bench: người bảo vệ không đổi, kể cả chính người soạn chưa có bộ phận')
def bao_ve_giu_nguyen():
    with _the_gioi() as w:
        truoc = _vai_toan_bo()
        q.soan_de_xuat(0)
        for reset in (0, 1):
            q.soan_de_xuat(q.xem()['phien_ban'], tu_dau=reset)
            row = next(x for x in q.xem_truoc()['nguoi'] if x['user']==w['gd'])
            la('không thêm', row['them'], [])
            la('không bớt', row['bot'], [])
            dung('không yêu cầu xếp bộ phận', not row['chua_bo_phan'])
            dung('không soạn ngoại lệ người bảo vệ', w['gd'] not in q._phan_cong_lo())
            p = q.xem_nguoi(w['gd'])
            dung('màn khoá sửa', p['bao_ve'] and not p['sua_duoc'])
            _chan(lambda: q.luu_nguoi(w['gd'], [], [], q.xem()['phien_ban']), 'giữ nguyên quyền')
        la('giữ toàn bộ vai và profile', _vai_toan_bo(), truoc)


@ca('v1130 B1 bench: chặn cấp và thu ô bảo vệ qua kiêm nhiệm, soạn lại không tự tăng')
def gian_tiep():
    with _the_gioi() as w:
        q.soan_de_xuat(0)
        r=q.luu_bo_phan(w['bp2'],'nhan_vien',['HNGD'],1)
        frappe.set_user(w['kt'])
        _chan(lambda:q.luu_nguoi(w['nv'],[{'bo_phan':w['bp2'],'cap':'nhan_vien'}],[],r['phien_ban']), 'bảo vệ')
        frappe.set_user(w['gd'])
        r=q.luu_nguoi(w['nv'],[{'bo_phan':w['bp2'],'cap':'nhan_vien'}],[],r['phien_ban'])
        frappe.set_user(w['kt'])
        _chan(lambda:q.luu_nguoi(w['nv'],[],[],r['phien_ban']), 'bảo vệ')
        frappe.set_user(w['gd'])
        r=q.luu_bo_phan(w['bp2'],'nhan_vien',[],r['phien_ban'])
        q.luu_nguoi(w['kt'],[],[],r['phien_ban'])
        frappe.set_user(w['kt'])
        for reset in (0,1):
            before=next(x for x in q.xem_truoc()['nguoi'] if x['user']==w['kt'])['de_xuat']
            q.soan_de_xuat(q.xem()['phien_ban'],tu_dau=reset)
            after=next(x for x in q.xem_truoc()['nguoi'] if x['user']==w['kt'])['de_xuat']
            dung('không tự tăng khi soạn', set(after)<=set(before))
