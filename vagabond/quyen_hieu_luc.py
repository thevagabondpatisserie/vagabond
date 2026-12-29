"""Hạ tầng bản hiệu lực B3a.

Đã nối cửa đọc và hoàn tất chốt cấp bù ở mẩu B. Dịch vụ áp dụng
không gán hoặc gỡ vai; chỉ mở khi đã migrate trường cấp ban đầu.
"""
from contextlib import contextmanager
from contextvars import ContextVar
from copy import deepcopy
import json

import frappe
from frappe.model.document import Document
from vagabond.quyen_hieu_luc_thuan import doc_chup

DT = 'Vagabond Lan Quyen'
SINGLE = 'Vagabond Hieu Luc Quyen'
_GHI = ContextVar('vgb_b3a_ghi', default=False)


def _cam():
    frappe.throw('Bản quyền chỉ được ghi qua dịch vụ áp dụng quyền.', frappe.PermissionError)


class BanQuyenBatBien(Document):
    def validate(self):
        if not _GHI.get() or (self.doctype == DT and not self.is_new()):
            _cam()

    def on_trash(self):
        _cam()

    def before_rename(self, *args, **kwargs):
        _cam()

    def check_permission(self, permtype='read', permlevel=None):
        if _GHI.get():
            return True
        if permtype == 'create' and self._khung_trong():
            return True
        if permtype != 'read':
            _cam()
        return super().check_permission(permtype, permlevel)

    def _khung_trong(self):
        """frappe.installer.init_singles dựng dòng rỗng cho mọi Single lúc cài app.

        Chỉ cho đúng việc đó: Single, không mang dấu, do lõi gọi với cờ bỏ validate
        (trình duyệt không đặt được cờ này) và DB chưa có dấu nào.
        """
        return bool(self.doctype == SINGLE and self.flags.ignore_validate
                    and not self.get('trang_thai_json')
                    and not frappe.db.sql('select 1 from `tabSingles` where doctype=%s and field=%s and value<>%s',
                                          (SINGLE, 'trang_thai_json', '')))


def _the_he_lich_su():
    if not frappe.db.exists('DocType', DT):
        return None
    rows = frappe.db.sql('select max(the_he) from `tabVagabond Lan Quyen`')
    return int(rows[0][0]) if rows and rows[0][0] is not None else None


def doc_dau(current=False):
    """Một SQL khi có dấu hợp lệ; lỗi đọc dấu phải ngừng cấp bù.

    tabSingles thuộc lõi Frappe, đã có trước doctype B3a. Thiếu dòng Single
    chỉ là chưa bật khi không còn lịch sử; thiếu bảng lõi hoặc DB lỗi là sự cố.
    Không dùng site config làm nguồn thứ hai.
    """
    memo = getattr(frappe.local, '_vgb_b3a_dau', None)
    if memo is not None:
        return deepcopy(memo)
    state = {}
    try:
        rows = frappe.db.sql('select value from `tabSingles` where doctype=%s and field=%s' + (' for update' if current else ''),
                             (SINGLE, 'trang_thai_json'))
        raw = rows[0][0] if rows else None
        if not raw:
            state = {'da_tung_bat':False, 'the_he':0, 'ban':'', 'pham_vi':[]}
            if _the_he_lich_su() is not None:
                raise ValueError('Mất dấu nhưng còn lịch sử')
        else:
            state = json.loads(raw)
            if (not isinstance(state, dict) or type(state.get('da_tung_bat')) is not bool
                    or type(state.get('the_he')) is not int or state['the_he'] < 0
                    or not isinstance(state.get('ban'), str)
                    or not isinstance(state.get('pham_vi'), list)
                    or not all(isinstance(o,str) and o for o in state['pham_vi'])):
                raise ValueError('Dấu hiệu lực không hợp lệ')
            if state['ban'] and not state['da_tung_bat']:
                raise ValueError('Bản hiệu lực thiếu dấu đã bật')
    except Exception:
        scope = state.get('pham_vi', []) if isinstance(state, dict) else []
        scope = scope if isinstance(scope, list) and all(isinstance(x, str) for x in scope) else []
        number = state.get('the_he', -1) if isinstance(state, dict) else -1
        state = {'da_tung_bat':True, 'su_co':True, 'the_he':-1, 'ban':'', 'pham_vi':scope,
                 'the_he_doc_duoc': number if type(number) is int else -1}
    frappe.local._vgb_b3a_dau = deepcopy(state)
    return state


def da_ngung_cap_bu():
    return doc_dau()['da_tung_bat']


def doc_ban(state):
    """Đệm nội dung bất biến; không đệm con trỏ giữa các request."""
    if state.get('su_co'):
        raise ValueError('Chưa đọc được dấu hiệu lực.')
    if not state['ban']:
        return None
    def kiem(noi_dung, dau):
        result = doc_chup(noi_dung, dau)
        if set(result['pham_vi']) != set(state['pham_vi']):
            raise ValueError('Phạm vi bản quyền không khớp dấu hiệu lực.')
        return result
    key = 'vgb_b3a:%s:%s' % (state['the_he'], state['ban'])
    cache = frappe.cache
    saved = None
    try:
        saved = cache.get_value(key)
    except Exception:
        pass
    if saved is not None:
        return kiem(saved['noi_dung'], saved['dau'])
    row = frappe.db.get_value(DT, state['ban'], ['noi_dung','dau'], as_dict=True)
    if not row:
        raise ValueError('Không thấy bản quyền đã áp dụng.')
    result = kiem(row.noi_dung, row.dau)
    try:
        cache.set_value(key, {'noi_dung':row.noi_dung,'dau':row.dau})
    except Exception:
        pass
    return result


# Mẩu B đã chặn cấp bù; vẫn phải migrate trường vé trước khi áp dụng.
CHAN_AP_DUNG_CHO_NGUNG_CAP_BU = False


def _quyen():
    from vagabond import quyen_bo_phan as b1
    if frappe.session.user in ('Guest', None, '') or not b1._gd():
        frappe.throw('Chỉ Giám đốc hoặc Chủ công ty được áp dụng quyền.', frappe.PermissionError)


def _xoa_nho():
    frappe.local._vgb_b3a_dau = None
    frappe.local._vgb_b3a_nguoi = {}


@contextmanager
def _khoa():
    from vagabond import quyen_bo_phan as b1
    # Điểm vào là một thao tác riêng. Không rollback việc ghi của người gọi.
    if getattr(frappe.db, 'transaction_writes', 0):
        frappe.throw('Áp dụng quyền phải là một yêu cầu riêng.')
    frappe.db.rollback()
    name = 'vgb_b1_' + b1.TEN
    if not frappe.db.sql('select get_lock(%s, 10)', (name,))[0][0]:
        frappe.throw('Đang có người lưu quyền. Thử lại sau ít giây.')
    # Lượt phải chờ khóa vẫn giữ ảnh đọc mở từ trước lúc chờ (đo trên MariaDB thật), nên
    # không thấy bản người trước vừa lưu. Mở giao dịch mới; khóa theo kết nối, không bị nhả.
    frappe.db.rollback()
    def nha():
        try:
            frappe.db.sql('select release_lock(%s)', (name,))
        finally:
            _xoa_nho()
    frappe.db.after_commit.add(nha)
    frappe.db.after_rollback.add(nha)
    _xoa_nho()
    token = _GHI.set(True)
    try:
        yield
    except Exception:
        frappe.db.rollback()
        raise
    finally:
        _GHI.reset(token)


def _dich(lan):
    row = frappe.db.get_value(DT, lan, ['name','loai','noi_dung','dau'], as_dict=True)
    if not row or row.loai != 'Áp dụng':
        frappe.throw('Chọn một bản đã áp dụng trong lịch sử.')
    return doc_chup(row.noi_dung, row.dau)


def _du_lieu():
    from vagabond import quyen_bo_phan as b1
    from vagabond.quyen_hieu_luc_thuan import chup
    from vagabond.quyen_vao_thuan import O_THU_DUOC
    b = b1._bang()
    people = b1._nguoi_hien_nay()
    ids = [n['user'] for n in people]
    identity = {r.name: str(r.creation) for r in frappe.get_all('User',
                filters={'name':['in', ids or ['']]}, fields=['name','creation'], limit_page_length=0)}
    for n in people:
        n['creation'] = identity[n['user']]
        # Nguồn HR cần JSON ổn định, không mang Document vào bộ băm.
        if n.get('ho_so') is not None:
            n['ho_so'] = dict(n['ho_so'])
    people = json.loads(frappe.as_json(people))
    pc = json.loads(frappe.as_json(b1._phan_cong_lo()))
    snapshot = chup(people, b1._ds_dong(b), pc, O_THU_DUOC, b.phien_ban)
    return b, people, snapshot


def _thong_tin_ban(current, draft, people):
    from vagabond.quyen_hieu_luc_thuan import ma_xem
    missing = sum(1 for n in people if current and
                  (n['user'] not in current['nguoi'] or
                   current['nguoi'][n['user']]['creation'] != str(n['creation'])))
    changed = bool(current and ma_xem(current['nguon']) != ma_xem(draft['noi_dung']['nguon']))
    return {'chua_co_trong_ban': missing, 'de_xuat_da_doi': changed}


def _xem(loai='Áp dụng', lan='', ly_do=''):
    from vagabond.quyen_hieu_luc_thuan import doi_nguoi, duoc_doc, ma_xem, giu_cu
    state = doc_dau()
    b, people, draft = _du_lieu()
    if loai not in ('Áp dụng','Quay lại','Tắt'):
        frappe.throw('Thao tác quyền chưa đúng.')
    if loai == 'Áp dụng' and not b.da_soan:
        frappe.throw('Cần soạn đề xuất trước khi áp dụng.')
    target = draft['noi_dung'] if loai == 'Áp dụng' else _dich(lan) if loai == 'Quay lại' else None
    current_fault = bool(state.get('su_co'))
    try:
        current = doc_ban(state)
    except Exception:
        current = None
        current_fault = True
        state = dict(state, su_co=True)
        if loai != 'Tắt':
            frappe.throw('Bản hiện tại bị lỗi. Tắt áp dụng trước khi chọn bản khác.')
    from vagabond.quyen_vao_thuan import pham_vi_su_co
    current_scope = pham_vi_su_co(state) if current_fault else state['pham_vi']
    scope = sorted(set(current_scope) | set(target['pham_vi'] if target else []))
    rows = []
    for n in people:
        old, new = set(n['hien_nay']), set(n['hien_nay'])
        for snap, dest in ((current,old),(target,new)):
            if snap and not giu_cu(n['user'],n['vai']):
                for o in snap['pham_vi']:
                    allow = duoc_doc(snap,o,n['user'],n['creation'],n['vai'])
                    if allow is True:
                        dest.add(o)
                    elif allow is False:
                        dest.discard(o)
        if current_fault and not giu_cu(n['user'], n['vai']):
            old.difference_update(scope)
        change = doi_nguoi(old,new,scope)
        if loai == 'Áp dụng':
            from vagabond.quyen_bo_phan_thuan import tinh_de_xuat
            source = draft['noi_dung']['nguon']
            pc = source['phan_cong'].get(n['user'], {})
            proposed = tinh_de_xuat(n,source['dong'],pc.get('kiem_nhiem',()),pc.get('ngoai_le',()))
            rest = doi_nguoi(old,proposed,scope)
            change.update(chua_them=rest['chua_them'],chua_bot=rest['chua_bot'])
        rows.append(dict(user=n['user'],ten=n['ten'], **change))
    # Lý do chỉ để ghi sổ, không nằm trong mã xem: gõ lý do không bắt xem lại.
    value = {'loai':loai,'lan':lan,'phien_ban':int(b.phien_ban or 0),
             'the_he':state['the_he'],'nguoi_bam':frappe.session.user,'trang_thai':state,
             'du_lieu':draft,'dich':target,'nguoi':rows,'pham_vi':scope,
             **_thong_tin_ban(current, draft, people)}
    # Timestamp/datetime của nguồn HR chuẩn hoá thành chuỗi ISO trước khi băm.
    value = json.loads(frappe.as_json(value))
    return dict(value, ma_xem=ma_xem(value))


@frappe.whitelist()
def xem_truoc(loai='Áp dụng', lan='', ly_do=''):
    from vagabond.quyen_vao import kiem_doc_o
    kiem_doc_o('NSCD', lambda: None)
    _quyen()
    value = _xem(loai,lan,ly_do)
    return _cho_man(value)


def _cho_man(value):
    from vagabond.danh_ba_o import DANH_BA
    names = {o['ma']:o['ten'] for o in DANH_BA}
    result = {k:value[k] for k in ('loai','lan','phien_ban','the_he','ma_xem','nguoi','pham_vi','chua_co_trong_ban','de_xuat_da_doi')}
    result['ten_muc'] = {ma:names.get(ma,'Mục không còn dùng') for row in value['nguoi'] for key in ('them','bot','chua_them','chua_bot') for ma in row.get(key,[])}
    result['so_muc'] = len(value['pham_vi'])
    return result


def khoi_tao_dau():
    """Migrate chỉ ghi dấu chưa bật; không sửa dòng hỏng hoặc mất dấu có lịch sử."""
    from vagabond import quyen_bo_phan as b
    if not frappe.db.table_exists(DT):
        return  # Bản vá có thể chạy trước khi dựng doctype; after_migrate chạy lại.
    name = 'vgb_b1_' + b.TEN
    if not frappe.db.sql('select get_lock(%s, 2)', (name,))[0][0]:
        return
    def nha():
        frappe.db.sql('select release_lock(%s)', (name,))
        _xoa_nho()
    frappe.db.after_commit.add(nha)
    frappe.db.after_rollback.add(nha)
    if frappe.db.sql('select value from tabSingles where doctype=%s and field=%s for update', (SINGLE,'trang_thai_json')):
        return
    # Current read, không dùng read view đã mở trước khi chờ khóa migrate.
    if frappe.db.sql('select name from `tabVagabond Lan Quyen` limit 1 for update'):
        return
    frappe.db.set_single_value(SINGLE,'trang_thai_json',json.dumps({'da_tung_bat':False,'the_he':0,'ban':'','pham_vi':[]}))
    _xoa_nho()


def _luu_su_kien(loai, state, target, code, key, reason, fingerprint):
    from vagabond.quyen_hieu_luc_thuan import chuan, ma_xem
    generation = state['the_he'] + 1
    if state.get('su_co') or loai == 'Khẩn cấp':
        generation = max(_the_he_lich_su() or 0, state.get('the_he_doc_duoc', -1), state['the_he']) + 1
    doc = frappe.get_doc({'doctype':DT,'loai':loai,'nguoi':frappe.session.user,
        'luc':frappe.utils.now_datetime(),'ly_do':reason,'ban_truoc':state['ban'],
        'ban_dich':target if isinstance(target,str) else '', 'the_he':generation,
        'khoa_bam':key, 'yeu_cau':fingerprint, 'ma_xem':code,
        'noi_dung':chuan(target) if isinstance(target,dict) else '',
        'dau':ma_xem(target) if isinstance(target,dict) else ''})
    doc.insert(ignore_permissions=True)
    pointer = doc.name if loai == 'Áp dụng' else target or ''
    snapshot = target if isinstance(target,dict) else _dich(target) if target else None
    new = {'da_tung_bat':state['da_tung_bat'] or loai == 'Áp dụng', 'the_he':generation,
           'ban':pointer,'pham_vi':snapshot['pham_vi'] if snapshot else [],'lan_cuoi':doc.name}
    frappe.db.set_single_value(SINGLE, 'trang_thai_json', chuan(new))
    frappe.db.after_commit.add(_xoa_nho)
    _xoa_nho()  # Chỉ memo trong request ghi; cache liên request chỉ đổi sau commit.
    return {'lan':doc.name,'the_he':generation,'ban':pointer}


def _thuc_hien(loai, phien_ban, the_he, ma_xem, khoa_bam, lan='', ly_do=''):
    from vagabond.quyen_hieu_luc_thuan import ma_xem as bam, kiem_xem_truoc
    if not isinstance(khoa_bam,str) or not 12 <= len(khoa_bam) <= 100:
        frappe.throw('Mã lượt bấm chưa đúng.')
    fingerprint = bam([frappe.session.user,loai,str(phien_ban),str(the_he),ma_xem,lan,ly_do])
    with _khoa():
        _quyen()
        old = frappe.db.get_value(DT, {'khoa_bam':khoa_bam}, ['name','yeu_cau','the_he','loai','ban_dich'], as_dict=True)
        if old:
            if old.yeu_cau != fingerprint:
                frappe.throw('Mã lượt bấm đã dùng cho yêu cầu khác.')
            return {'lan':old.name,'the_he':old.the_he,'ban':old.name if old.loai == 'Áp dụng' else old.ban_dich or ''}
        if loai in ('Áp dụng','Quay lại') and CHAN_AP_DUNG_CHO_NGUNG_CAP_BU:
            frappe.throw('Chưa mở áp dụng quyền: đang hoàn tất ngừng cấp bù.')
        if loai in ('Áp dụng','Quay lại'):
            from vagabond.quyen_cap_ban_dau import TRUONG
            if not frappe.get_meta('User').has_field(TRUONG):
                frappe.throw('Cần cập nhật cấu trúc trước khi áp dụng quyền.')
        value = _xem(loai,lan,ly_do)
        value.pop('ma_xem')
        try:
            kiem_xem_truoc(ma_xem,value,phien_ban,the_he)
        except ValueError as e:
            frappe.throw(str(e))
        target = value['dich'] if loai == 'Áp dụng' else lan if loai == 'Quay lại' else ''
        return _luu_su_kien(loai,value['trang_thai'],target,ma_xem,khoa_bam,ly_do,fingerprint)


@frappe.whitelist(methods=['POST'])
def ap_dung(phien_ban, the_he, ma_xem, khoa_bam):
    return _thuc_hien('Áp dụng',phien_ban,the_he,ma_xem,khoa_bam)


@frappe.whitelist(methods=['POST'])
def quay_lai(lan, phien_ban, the_he, ma_xem, khoa_bam, ly_do=''):
    return _thuc_hien('Quay lại',phien_ban,the_he,ma_xem,khoa_bam,lan,ly_do)


@frappe.whitelist(methods=['POST'])
def tat(phien_ban, the_he, ma_xem, khoa_bam, ly_do=''):
    return _thuc_hien('Tắt',phien_ban,the_he,ma_xem,khoa_bam,ly_do=ly_do)


@frappe.whitelist()
def trang_thai():
    from vagabond.quyen_vao import kiem_doc_o
    kiem_doc_o('NSCD', lambda: None)
    from vagabond import quyen_bo_phan as b
    b._quyen()
    state = doc_dau()
    _, people, draft = _du_lieu()
    try:
        current = doc_ban(state)
    except Exception:
        current = None
        state = dict(state, su_co=True)
    if state.get('su_co'):
        from vagabond.quyen_vao_thuan import pham_vi_su_co
        state = dict(state, pham_vi=pham_vi_su_co(state))
    luc = frappe.db.get_value(DT,state['ban'],'luc') if state['ban'] else None
    return dict(state, duoc_ap_dung=b._gd(), luc=str(luc or ''), so_muc=len(state['pham_vi']), chan_ap_dung=CHAN_AP_DUNG_CHO_NGUNG_CAP_BU, **_thong_tin_ban(current, draft, people))


@frappe.whitelist()
def lich_su():
    from vagabond.quyen_vao import kiem_doc_o
    kiem_doc_o('NSCD', lambda: None)
    from vagabond import quyen_bo_phan as b
    b._quyen()
    rows = frappe.get_all(DT, fields=['name','loai','nguoi','luc','ly_do','the_he','ban_truoc','ban_dich'],
                          order_by='the_he desc',limit_page_length=100)
    names = {r.name:r.full_name for r in frappe.get_all('User',filters={'name':['in',list({r.nguoi for r in rows}) or ['']]},fields=['name','full_name'])}
    return [dict(r,ten_nguoi=names.get(r.nguoi) or 'Người quản trị') for r in rows]


def tat_khan_cap(ly_do, the_he):
    """Chỉ console; người gọi commit sau thành công. Không whitelist."""
    if frappe.session.user != 'Administrator' or not str(ly_do).strip():
        _cam()
    with _khoa():
        state = doc_dau()
        if state['the_he'] != int(the_he):
            frappe.throw('Thế hệ đã đổi. Đọc lại trước khi tắt.')
        return _luu_su_kien('Khẩn cấp',state,'','',frappe.generate_hash(length=32),ly_do,'')
