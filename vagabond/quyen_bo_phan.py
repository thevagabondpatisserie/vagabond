"""B1: dịch vụ đề xuất quyền. Không áp dụng, không ghi vai, không hook cấp vai."""
import json
from copy import deepcopy
from contextlib import contextmanager
from contextvars import ContextVar

import frappe
from frappe.model.document import Document
from vagabond import quyen_bo_phan_thuan as t
from vagabond import quyen_bo_phan_doc as doc_lo

DT = 'Vagabond Bang Quyen'
PC = 'Vagabond Phan Cong Quyen'
TEN = 'de-xuat-bo-phan'
_DANG_GHI = ContextVar('vgb_b1_dich_vu', default=False)


def _quyen():
    from vagabond.cham_cong import la_cai_dat_ns
    if frappe.session.user in ('Guest', '', None) or not la_cai_dat_ns():
        frappe.throw('Quyền theo bộ phận chỉ mở cho người được dùng Cài đặt nhân sự.', frappe.PermissionError)


def _gd():
    # Dùng đúng quy ước hiện có: gói Chủ công ty giữ System Manager.
    # AP Giám đốc riêng lẻ không phải quyền cấp giám đốc (PR 927).
    from vagabond.nguoi_dung import loi_leo_quyen, VAI_CAP_GD
    return not loi_leo_quyen(frappe.get_roles(), VAI_CAP_GD, ())


def _cam():
    frappe.throw('Bảng đề xuất chỉ đọc và sửa qua Quyền theo bộ phận trong Cài đặt nhân sự.', frappe.PermissionError)


class TaiLieuDeXuat(Document):
    """Không tin doc.flags gửi từ client; chỉ dịch vụ trong request được ghi."""
    def check_permission(self, permtype='read', permlevel=None):
        if not _DANG_GHI.get():
            _cam()
        return True

    def validate(self):
        if not _DANG_GHI.get():
            _cam()
        if self.doctype == DT and self.trang_thai != 'Đề xuất':
            frappe.throw('Bản này chỉ lưu đề xuất, chưa áp dụng.')

    def on_trash(self):
        if not _DANG_GHI.get():
            _cam()

    def before_rename(self, *args, **kwargs):
        _cam()


def quyen_tai_lieu(doc=None, ptype=None, user=None, **kwargs):
    return bool(_DANG_GHI.get())


def loc_tai_lieu(user=None, **kwargs):
    return '' if _DANG_GHI.get() else '1=0'


@contextmanager
def _ghi():
    _quyen()
    # Một khóa cho cả bảng và mọi phân công, giữ tới commit/rollback của request.
    # Không thả khóa trong finally trước khi Frappe commit.
    if not frappe.db.sql("select get_lock(%s, 10)", ('vgb_b1_' + TEN,))[0][0]:
        frappe.throw('Đang có người lưu đề xuất. Đợi vài giây rồi thử lại.')
    ten_khoa = 'vgb_b1_' + TEN

    def nha():
        frappe.db.sql('select release_lock(%s)', (ten_khoa,))

    frappe.db.after_commit.add(nha)
    frappe.db.after_rollback.add(nha)
    token = _DANG_GHI.set(True)
    try:
        yield
    finally:
        _DANG_GHI.reset(token)


def _bang():
    khoa = bool(_DANG_GHI.get())
    # Current read cả khi bảng chưa tồn tại: lượt soạn đầu chờ khoá không được
    # nhìn lại snapshot cũ và nhầm rằng người trước chưa tạo bảng.
    co = frappe.db.get_value(DT, TEN, 'name', for_update=True) if khoa else frappe.db.exists(DT, TEN)
    if co:
        # Đọc mới sau khóa, không lấy get_cached_doc.
        return frappe.get_doc(DT, TEN, for_update=khoa)
    return frappe.get_doc({'doctype': DT, 'name': TEN, '__islocal': 1, 'trang_thai': 'Đề xuất',
                          'phien_ban': 0, 'da_soan': 0, 'dong': [], 'nhom_da_sua': '[]'})


def _ban(doc, ban):
    try:
        t.kiem_ban(ban, doc.phien_ban)
    except ValueError as e:
        frappe.throw(str(e))


def _luu(doc):
    doc.phien_ban = int(doc.phien_ban or 0) + 1
    doc.save(ignore_permissions=True)
    return {'phien_ban': doc.phien_ban, 'da_soan': int(doc.da_soan), 'trang_thai': 'Đề xuất, chưa áp dụng'}


def _doc_json(value, loai):
    try:
        ra = json.loads(value) if isinstance(value, str) else value
    except (ValueError, TypeError):
        ra = None
    if not isinstance(ra, loai):
        frappe.throw('Dữ liệu chưa đúng. Tải lại đề xuất rồi thử lại.')
    return ra


def _bo_phan():
    from vagabond.bo_phan_chung import ds_bo_phan
    return [frappe._dict(name=r['ma']) for r in ds_bo_phan()]


def _ds_dong(b):
    return [{'bo_phan': r.bo_phan, 'cap': r.cap, 'ma_o': r.ma_o} for r in b.dong]


def _phan_cong_lo():
    parents = frappe.get_all(PC, filters={'ban_quyen': TEN}, fields=['name', 'nguoi_dung', 'sua_ngoai_le'], limit_page_length=0)
    ra = {p.nguoi_dung: {'name': p.name, 'sua_ngoai_le': p.sua_ngoai_le, 'kiem_nhiem': [], 'ngoai_le': []} for p in parents}
    by_name = {v['name']: v for v in ra.values()}
    for dt, field, fields in (
        ('Vagabond Quyen Kiem Nhiem', 'kiem_nhiem', ['bo_phan', 'cap']),
        ('Vagabond Quyen Ngoai Le', 'ngoai_le', ['ma_o', 'cach', 'ly_do', 'nguoi_cap', 'luc_cap', 'may_soan', 'cho_xem']),
    ):
        for r in frappe.get_all(dt, filters={'parenttype': PC, 'parent': ['in', list(by_name) or ['']]},
                                fields=['parent'] + fields, order_by='idx', limit_page_length=0):
            by_name[r.parent][field].append({f: r.get(f) for f in fields})
    return ra


def _nguoi_hien_nay():
    return doc_lo.hien_nay(doc_lo.doc_nguoi())


def _catalogue():
    from vagabond.quyen_vao_thuan import O_THU_DUOC
    from vagabond.danh_ba_o import PHAN_HE
    return {'phan_he': [{'ma': p['k'], 'ten': p['ten']} for p in PHAN_HE] + [{'ma': 'RIENG', 'ten': 'Tiện ích'}],
            'o': [{'ma': k, 'ten': o['ten'], 'phan_he': o['vi_tri'][0][0] if o['vi_tri'] else 'RIENG',
                   'chung': k in t.AI_CUNG_VAO, 'theo_nguoi': k in t.THEO_NGUOI,
                   'thu_duoc': k in O_THU_DUOC, 'bao_ve': k in t.O_GIAM_DOC} for k, o in t.O.items()],
            'cap': [{'ma': k, 'ten': ten} for k, ten in t.CAP]}


@frappe.whitelist()
def xem():
    from vagabond.quyen_vao import kiem_doc_o
    from vagabond.cham_cong import la_cai_dat_ns, _cai_dat_chi_doc
    kiem_doc_o("NSCD", _quyen)
    if not la_cai_dat_ns():
        return _cai_dat_chi_doc()
    return _doc_xem()


def _doc_xem():
    _quyen()
    b = _bang()
    return dict(_catalogue(), phien_ban=int(b.phien_ban or 0), da_soan=int(b.da_soan or 0),
                dong=_ds_dong(b), bo_phan=[{'ma': r.name, 'ten': r.name} for r in _bo_phan()],
                giam_doc=_gd(), trang_thai='Đề xuất, chưa áp dụng',
                chu='Quyền hiện tại của mọi người giữ nguyên.',
                chua_thu='Các mục đã hỗ trợ có thể kiểm soát khi bảng được áp dụng. Các mục còn lại chưa hỗ trợ. Hiện chưa ai bị đổi quyền.')


def _kiem_hieu_dung(nguoi, cu, pc_cu, moi, pc_moi, da_soan=True, thu=False):
    """Một cửa hiệu dụng, gọi trong khóa trước mọi ghi bảng/phân công."""
    loi = []
    gd = _gd()
    for n in nguoi:
        u = n['user']
        p0, p1 = pc_cu.get(u, {}), pc_moi.get(u, {})
        truoc = set(t.tinh_de_xuat(n, cu, p0.get('kiem_nhiem', []), p0.get('ngoai_le', [])))
        if not da_soan and u == frappe.session.user:
            truoc = set(n['hien_nay'])
        sau = set(t.tinh_de_xuat(n, moi, p1.get('kiem_nhiem', []), p1.get('ngoai_le', [])))
        bao_ve = (truoc ^ sau) & t.O_GIAM_DOC if not gd else set()
        tu_tang = sau - truoc if u == frappe.session.user else set()
        if bao_ve or tu_tang:
            loi.append((n, bao_ve | tu_tang))
    if loi and not thu:
        frappe.throw('Không tự thêm quyền cho mình hoặc làm đổi ô bảo vệ của người khác. Nhờ Giám đốc hoặc Chủ công ty xem.', frappe.PermissionError)
    return loi


@frappe.whitelist(methods=['POST'])
def soan_de_xuat(ban=None, tu_dau=0):
    with _ghi():
        b = _bang()
        _ban(b, ban)
        reset = str(tu_dau) == '1'
        nguoi = _nguoi_hien_nay()
        pc = _phan_cong_lo()
        pc_moi = deepcopy(pc)
        for n in nguoi:
            n['kiem_nhiem'] = pc.get(n['user'], {}).get('kiem_nhiem', [])
        from vagabond.nguoi_dung import GOI_THEO_KEY, goi_goi_y
        bp = [r.name for r in _bo_phan()]
        mac_dinh = {ma: goi_goi_y(ma)[0] for ma in bp}
        for n in nguoi:
            n['sales_quay'] = any(mac_dinh.get(ma) in ('sales', 'quay') for ma, _ in t.phan_cong(n, n['kiem_nhiem']))
        cu = _ds_dong(b)
        dong = t.soan(nguoi, bp, GOI_THEO_KEY, mac_dinh,
                      doc_lo.o_cua_goi(), cu, [] if reset else json.loads(b.nhom_da_sua or '[]'))
        gd = _gd()
        can_gd, bo_qua_toi = 0, 0
        nhom_bao_ve = set()
        if not gd:
            cu_bv = {(r['bo_phan'], r['cap'], r['ma_o']) for r in cu if r['ma_o'] in t.O_GIAM_DOC}
            moi_bv = {(r['bo_phan'], r['cap'], r['ma_o']) for r in dong if r['ma_o'] in t.O_GIAM_DOC}
            nhom_bao_ve = {(bp, cap) for bp, cap, ma in cu_bv ^ moi_bv}
            can_gd += len([r for r in dong if r['ma_o'] in t.O_GIAM_DOC])
            dong = [r for r in dong if r['ma_o'] not in t.O_GIAM_DOC]
            dong += [r for r in cu if r['ma_o'] in t.O_GIAM_DOC]
        if reset:
            # Không xoá dấu giữ phần giám đốc qua đường reset của người cài đặt.
            # Nếu mất dấu, lượt soạn thường tiếp theo của giám đốc sẽ đè phần cũ.
            giu_nhom = {(r['bo_phan'], r['cap']) for r in cu if r['ma_o'] in t.O_GIAM_DOC} if not gd else set()
            b.nhom_da_sua = json.dumps([x for x in json.loads(b.nhom_da_sua or '[]')
                                       if tuple(x) in giu_nhom], ensure_ascii=False)
        for n in nguoi:
            u = n['user']
            old = pc.get(u, {})
            if set(n['vai']) & t.VAI_BAO_VE:
                continue
            if u == frappe.session.user:
                bo_qua_toi += 1
                continue
            if old.get('sua_ngoai_le') and not reset:
                continue
            extras = t.giu_hien_nay(n, dong)
            if not gd:
                can_gd += len([x for x in extras if x['ma_o'] in t.O_GIAM_DOC])
                extras = [x for x in extras if x['ma_o'] not in t.O_GIAM_DOC]
                extras += [x for x in old.get('ngoai_le', []) if x['ma_o'] in t.O_GIAM_DOC]
            if not old and not extras:
                continue
            pc_moi[u] = dict(old, ngoai_le=[dict(x) if x.get('nguoi_cap') else _dau(x) for x in extras],
                             sua_ngoai_le=int(not gd and bool(old.get('sua_ngoai_le')) and
                             any(x['ma_o'] in t.O_GIAM_DOC for x in old.get('ngoai_le', []))))
        can_xem = set(nhom_bao_ve)
        # Thu hẹp dần: giữ nhóm cũ và phân công cũ của người bị ảnh hưởng.
        # Lần đầu chỉ bỏ ô vượt, không dựng quyền mới để bù cho người bấm.
        for _ in range(len(nguoi) + len(dong) + 2):
            loi = _kiem_hieu_dung(nguoi, cu, pc, dong, pc_moi, bool(b.da_soan), thu=True)
            if not loi:
                break
            for n, cam in loi:
                u = n['user']
                nhom = set(t.phan_cong(n, pc_moi.get(u, {}).get('kiem_nhiem', [])))
                can_xem.update(nhom)
                if b.da_soan:
                    dong = [r for r in dong if (r['bo_phan'], r['cap']) not in nhom]
                    dong += [dict(r) for r in cu if (r['bo_phan'], r['cap']) in nhom]
                else:
                    dong = [r for r in dong if not ((r['bo_phan'], r['cap']) in nhom and r['ma_o'] in cam)]
                if u in pc:
                    pc_moi[u] = deepcopy(pc[u])
                else:
                    pc_moi.pop(u, None)
        _kiem_hieu_dung(nguoi, cu, pc, dong, pc_moi, bool(b.da_soan))
        b.set('dong', dong)
        # Giữ cả dấu sửa tay cho nhóm không được phép soạn lại.
        giu = json.loads(b.nhom_da_sua or '[]')
        for nhom in can_xem:
            if list(nhom) not in giu:
                giu.append(list(nhom))
        b.nhom_da_sua = json.dumps(giu, ensure_ascii=False)
        for u, moi in pc_moi.items():
            if moi == pc.get(u):
                continue
            p = _person(u)
            p.set('ngoai_le', moi.get('ngoai_le', []))
            p.sua_ngoai_le = moi.get('sua_ngoai_le', 0)
            if b.is_new():
                b.save(ignore_permissions=True)
            p.save(ignore_permissions=True)
        b.da_soan = 1
        ra = _luu(b)
        ra.update(can_giam_doc=can_gd, bo_qua_chinh_minh=bo_qua_toi, nhom_can_xem=len(can_xem),
                  thong_bao='%s nhóm cần Giám đốc hoặc Chủ công ty xem lại, máy chưa đổi các nhóm này.' % len(can_xem) if can_xem else '')
        return ra


def _person(user):
    if frappe.db.exists(PC, user):
        p = frappe.get_doc(PC, user)
        if p.ban_quyen != TEN:
            frappe.throw('Phân công thuộc bảng khác. Tải lại đề xuất.')
        return p
    return frappe.get_doc({'doctype': PC, 'nguoi_dung': user, 'ban_quyen': TEN, 'kiem_nhiem': [], 'ngoai_le': []})


def _dau(r):
    return dict(r, nguoi_cap=frappe.session.user, luc_cap=frappe.utils.now_datetime())


def _kiem_o(ds):
    try:
        return t.kiem_o(ds)
    except ValueError as e:
        frappe.throw(str(e))


def _kiem_gd(cu, moi, vai=()):
    if not _gd() and ((set(cu) ^ set(moi)) & t.O_GIAM_DOC or set(vai) & t.VAI_BAO_VE):
        frappe.throw('Chỉ Giám đốc hoặc Chủ công ty được sửa phần quyền này.', frappe.PermissionError)


@frappe.whitelist(methods=['POST'])
def luu_bo_phan(bo_phan=None, cap=None, cac_o=None, ban=None):
    with _ghi():
        b = _bang()
        _ban(b, ban)
        if not b.da_soan:
            frappe.throw('Bấm Soạn đề xuất trước khi sửa.')
        if bo_phan not in {r.name for r in _bo_phan()} or cap not in t.CAP_K:
            frappe.throw('Chọn bộ phận đang dùng và cấp quản lý trong danh sách.')
        moi = _kiem_o(_doc_json(cac_o, list))
        cu = _ds_dong(b)
        trong = [r['ma_o'] for r in cu if (r['bo_phan'], r['cap']) == (bo_phan, cap)]
        _kiem_gd(trong, moi)
        dong = [r for r in cu if (r['bo_phan'], r['cap']) != (bo_phan, cap)] + [{'bo_phan': bo_phan, 'cap': cap, 'ma_o': ma} for ma in moi]
        pc = _phan_cong_lo()
        _kiem_hieu_dung(_nguoi_hien_nay(), cu, pc, dong, pc)
        b.set('dong', dong)
        nhom = json.loads(b.nhom_da_sua or '[]')
        if [bo_phan, cap] not in nhom:
            nhom.append([bo_phan, cap])
        b.nhom_da_sua = json.dumps(nhom, ensure_ascii=False)
        return _luu(b)


@frappe.whitelist()
def xem_truoc():
    from vagabond.quyen_vao import kiem_doc_o
    kiem_doc_o('NSCD', lambda: None)
    _quyen()
    b = _bang()
    if not b.da_soan:
        return {'phien_ban': int(b.phien_ban or 0), 'da_soan': 0, 'nguoi': []}
    pc = _phan_cong_lo()
    rows = []
    for n in _nguoi_hien_nay():
        p = pc.get(n['user'], {})
        r = t.xem_truoc(n, _ds_dong(b), p.get('kiem_nhiem', []), p.get('ngoai_le', []))
        rows.append(dict(r, user=n['user'], ten=n['ten'], bo_phan=n['bo_phan'],
                         cho_xem=sum(bool(x.get('cho_xem')) for x in p.get('ngoai_le', [])),
                         bao_ve=bool(set(n['vai']) & t.VAI_BAO_VE)))
    rows.sort(key=lambda r: (not r['chua_bo_phan'], r['ten'].casefold(), r['user']))
    return {'phien_ban': int(b.phien_ban), 'da_soan': 1, 'nguoi': rows}


def _tim_nguoi(user=None, nhan_vien=None, ho_so=None):
    if nhan_vien or ho_so:
        if ho_so:
            user = frappe.db.get_value('Vagabond Ho So Nhan Su', ho_so, 'nguoi_dung')
        else:
            user = frappe.db.get_value('Vagabond Ho So Nhan Su', {'nhan_vien': nhan_vien}, 'nguoi_dung') or frappe.db.get_value('Employee', nhan_vien, 'user_id')
    rows = doc_lo.doc_nguoi([user]) if user else []
    if not rows:
        frappe.throw('Người này chưa có tài khoản đang dùng để soạn quyền.')
    return rows[0]


@frappe.whitelist()
def xem_nguoi(user=None, nhan_vien=None, ho_so=None):
    from vagabond.quyen_vao import kiem_doc_o
    kiem_doc_o("NSCD", lambda: None)
    return _doc_xem_nguoi(user, nhan_vien, ho_so)


def _doc_xem_nguoi(user=None, nhan_vien=None, ho_so=None):
    _quyen()
    n = _tim_nguoi(user, nhan_vien, ho_so)
    b = _bang()
    p = _phan_cong_lo().get(n['user'], {})
    # Chỉ trả trường nghiệp vụ, không trả vai hoặc hồ sơ nhân sự thô.
    cap_boi = [x.get('nguoi_cap') for x in p.get('ngoai_le', []) if x.get('nguoi_cap')]
    ten = {r.name: r.full_name for r in frappe.get_all('User', filters={'name': ['in', cap_boi or ['']]}, fields=['name', 'full_name'], limit_page_length=0)}
    for r in p.get('ngoai_le', []):
        r['ten_nguoi_cap'] = ten.get(r.get('nguoi_cap')) or 'Người phụ trách'
    return {'user': n['user'], 'ten': n['ten'], 'bo_phan': n['bo_phan'], 'cap': n['cap'],
            'phien_ban': int(b.phien_ban or 0), 'da_soan': int(b.da_soan or 0),
            'kiem_nhiem': p.get('kiem_nhiem', []), 'ngoai_le': p.get('ngoai_le', []),
            'tu_sua': n['user'] == frappe.session.user,
            'bao_ve': bool(set(n['vai']) & t.VAI_BAO_VE),
            'sua_duoc': not bool(set(n['vai']) & t.VAI_BAO_VE)}


@frappe.whitelist(methods=['POST'])
def luu_nguoi(user=None, kiem_nhiem=None, ngoai_le=None, ban=None):
    with _ghi():
        b = _bang()
        _ban(b, ban)
        if not b.da_soan:
            frappe.throw('Bấm Soạn đề xuất trước khi sửa.')
        n = _tim_nguoi(user)
        if set(n['vai']) & t.VAI_BAO_VE:
            frappe.throw('Người này giữ nguyên quyền hiện nay, không đổi theo bảng', frappe.PermissionError)
        p = _person(n['user'])
        _kiem_gd([], [], n['vai'])
        kn = _doc_json(kiem_nhiem, list)
        nl = _doc_json(ngoai_le, list)
        cac_bp = {r.name for r in _bo_phan()}
        if any(not isinstance(r, dict) or r.get('bo_phan') not in cac_bp or r.get('cap') not in t.CAP_K for r in kn):
            frappe.throw('Chọn bộ phận và cấp quản lý trong danh sách.')
        if len({r['bo_phan'] for r in kn}) != len(kn) or any(r['bo_phan'] == n['bo_phan'] for r in kn):
            frappe.throw('Bộ phận kiêm nhiệm không được trùng nhau hoặc trùng bộ phận chính.')
        kn = [{'bo_phan': r['bo_phan'], 'cap': r['cap']} for r in kn]
        if any(not isinstance(r, dict) or r.get('cach') not in ('Thêm', 'Bớt') or
               not isinstance(r.get('ly_do'), str) or not r['ly_do'].strip() or len(r['ly_do']) > 500 for r in nl):
            frappe.throw('Mỗi ngoại lệ cần chọn Thêm hoặc Bớt và ghi lý do tối đa 500 ký tự.')
        _kiem_o([r.get('ma_o') for r in nl])
        if len({r['ma_o'] for r in nl}) != len(nl):
            frappe.throw('Mỗi ô chỉ có một ngoại lệ, chọn Thêm hoặc Bớt.')
        cu = [{'ma_o': r.ma_o, 'cach': r.cach, 'ly_do': r.ly_do} for r in p.ngoai_le]
        moi = [{'ma_o': r['ma_o'], 'cach': r['cach'], 'ly_do': r['ly_do'].strip()} for r in nl]
        if n['user'] == frappe.session.user:
            # Cấm cả tự sửa phân công để không lách đường tự thêm quyền.
            frappe.throw('Không tự sửa phân công quyền hoặc ngoại lệ của mình.', frappe.PermissionError)
        if not _gd() and [r for r in cu if r['ma_o'] in t.O_GIAM_DOC] != [r for r in moi if r['ma_o'] in t.O_GIAM_DOC]:
            frappe.throw('Chỉ Giám đốc hoặc Chủ công ty sửa ngoại lệ quyền giám đốc.', frappe.PermissionError)
        old_by = {r.ma_o: r.as_dict() for r in p.ngoai_le}
        out = []
        for r in moi:
            old = old_by.get(r['ma_o'])
            if old and all(old[k] == r[k] for k in r):
                out.append({k: old.get(k) for k in ('ma_o', 'cach', 'ly_do', 'nguoi_cap', 'luc_cap', 'may_soan', 'cho_xem')})
            else:
                out.append(_dau(dict(r, may_soan=0, cho_xem=0)))
        pc = _phan_cong_lo()
        pc_moi = deepcopy(pc)
        pc_moi[n['user']] = dict(pc.get(n['user'], {}), kiem_nhiem=kn, ngoai_le=out)
        _kiem_hieu_dung(_nguoi_hien_nay(), _ds_dong(b), pc, _ds_dong(b), pc_moi)
        p.set('kiem_nhiem', kn)
        p.set('ngoai_le', out)
        p.sua_ngoai_le = 1
        p.save(ignore_permissions=True)
        return _luu(b)


@frappe.whitelist()
def xem_nguoi_nsnv(user=None, nhan_vien=None, ho_so=None):
    from vagabond.quyen_vao import kiem_doc_o
    kiem_doc_o("NSNV", lambda: None)
    return _doc_xem_nguoi(user, nhan_vien, ho_so)


@frappe.whitelist()
def xem_nsnv():
    from vagabond.quyen_vao import kiem_doc_o
    kiem_doc_o("NSNV", lambda: None)
    return _doc_xem()


@frappe.whitelist()
def xem_nscdc():
    from vagabond.quyen_vao import kiem_doc_o, o_vao
    kiem_doc_o(o_vao("NSCDC", "NSCD"), lambda: None)
    return _doc_xem()
