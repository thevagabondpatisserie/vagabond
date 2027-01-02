"""Đọc theo lô cho B1. Không đổi session, không sửa cache quyền hay vai của ai."""
import frappe
from vagabond import quyen_bo_phan_thuan as t


def doc_nguoi(chi=None):
    from vagabond import ho_so_nhan_su as hs, nguoi_dung as nd
    loc = {'enabled': 1, 'name': ['not in', ['Guest', 'Administrator']]}
    if chi is not None:
        loc['name'] = ['in', [u for u in chi if u not in ('Guest', 'Administrator')] or ['']]
    fields = ['name', 'full_name', 'user_type']
    if frappe.get_meta('User').has_field('custom_phong_ban'):
        fields.append('custom_phong_ban')
    users = frappe.get_all('User', filters=loc, fields=fields, limit_page_length=0)
    ids = [u.name for u in users] or ['']
    roles = {u.name: set() for u in users}
    # Has Role là vai hiệu lực, gồm vai profile đã được Frappe trải xuống User.
    # Vai tự động theo frappe.permissions.get_roles v16, không suy ra gói thành vai.
    for r in frappe.get_all('Has Role', filters={'parenttype': 'User', 'parent': ['in', ids]},
                            fields=['parent', 'role'], limit_page_length=0):
        if r.role not in ('All', 'Guest', 'Desk User', 'Administrator'):
            roles[r.parent].add(r.role)
    ho_so = frappe.get_all(hs.DT, filters={'nguoi_dung': ['in', ids]},
                          fields=['name', 'nguoi_dung', 'nhan_vien', 'bo_phan', 'chuc_vu', 'trang_thai'],
                          order_by='creation desc', limit_page_length=0)
    h_by = {}
    for r in ho_so:
        h_by.setdefault(r.nguoi_dung, r)
    e_ids = [r.nhan_vien for r in ho_so if r.nhan_vien]
    # HR liên kết Employee bằng hồ sơ hoặc user_id; không lấy designation làm cấp.
    emps = frappe.get_all('Employee', or_filters={'name': ['in', e_ids or ['']], 'user_id': ['in', ids]},
                         fields=['name', 'user_id', 'department', 'status'], limit_page_length=0)
    em = {r.name: r for r in emps}
    eu = {r.user_id: r for r in emps if r.user_id}
    defaults = {r.parent: nd.doc_khoa_da_luu(r.defvalue) for r in frappe.get_all('DefaultValue',
                filters={'parent': ['in', ids], 'defkey': nd.KHOA_GOI_DA_LUU},
                fields=['parent', 'defvalue'], limit_page_length=0)}
    co_that = set(frappe.get_all('Role', pluck='name', limit_page_length=0))
    ra = []
    for u in users:
        v = roles[u.name] | {'All', 'Guest'} | ({'Desk User'} if u.user_type == 'System User' else set())
        h = h_by.get(u.name)
        e = em.get(h.nhan_vien) if h and h.nhan_vien else eu.get(u.name)
        # Theo tài khoản đang bật, không giấu người đã nghỉ nhưng chưa khoá User.
        if not (h or e or nd.trong_pham_vi_quan_ly(u.user_type, v, bool(u.get('custom_phong_ban')))):
            continue
        # Employee là nguồn chính. Khi chưa có Employee dùng hồ sơ, sau cùng tài khoản.
        bp = (e.department if e else h.bo_phan if h else u.get('custom_phong_ban')) or ''
        ra.append({'user': u.name, 'ten': u.full_name or u.name, 'bo_phan': bp,
                   'cap': t.cap_chuan(h.chuc_vu if h else ''), 'vai': sorted(v), 'user_type': u.user_type,
                   'ho_so': h, 'goi': [g['k'] for g in nd.doan_cac_goi(v, co_that, defaults.get(u.name))]})
    return ra


def ngu_canh_theo_lo(nguoi):
    """Ngữ cảnh thật cho danh_ba_o, dùng cửa gốc có tham số dữ liệu theo lô.

    Không cần đếm huy hiệu yêu cầu chờ duyệt hay đọc quyền DocType: hai phần đó
    không tham gia tinh_o. Boot vẫn trả đầy đủ chúng cho thao tác trên trang chủ.
    """
    from vagabond import cham_cong as cc, onboard, tai_chinh as tc
    from vagabond import brief_thiet_ke as brief, ke_hoach_marketing as kh, tim_khach_si as si
    from vagabond import atelier, nguoi_dung as nd
    from vagabond.quyen_phan_he import QUYEN_THU_MUA
    from vagabond.ban_hang import QUYEN_BAN_HANG, QUYEN_BAN_VA_KE_TOAN
    from vagabond.bao_cao import QUYEN_XEM
    from vagabond.phan_tich import QUYEN_BANG_SANG
    from vagabond.khung.ds import danh_ba_theo_vai
    ids = [n['user'] for n in nguoi] or ['']
    giao_b = set(frappe.get_all(brief.DT, filters={'nguoi_lam': ['in', ids]}, pluck='nguoi_lam', limit_page_length=0))
    giao_k = set(frappe.get_all(kh.DT_VIEC, filters={'nguoi': ['in', ids], 'parenttype': kh.DT}, pluck='nguoi', limit_page_length=0))
    cd, pns, tai_chinh, atl = cc._cd(), onboard.pns_lam_tren_app(), tc._nguoi_xem(), atelier.cai_dat()
    dm, ra = {}, {}
    for n in nguoi:
        user, vai = n['user'], set(n['vai'])
        key = tuple(sorted(vai))
        if key not in dm:
            dm[key] = {r['ma']: r['ten'] for r in danh_ba_theo_vai(vai)}
        nut = {c: int(cc.la_quan_ly(vai, user, c, cd=cd, pns=pns)) for c in ('duyet', 'xep_lich', 'bang_cong')}
        ra[user] = {'quyen_nen': {'ban_hang': bool(vai & QUYEN_BAN_VA_KE_TOAN),
                    'cong_chung': bool(vai & QUYEN_BAN_HANG), 'bao_cao': bool(vai & QUYEN_XEM),
                    'bang_sang': bool(vai & QUYEN_BANG_SANG), 'tai_chinh': tc.duoc_xem(user, vai, tai_chinh)},
                    'cham_cong': {'ql': int(any(nut.values())), 'duyet': nut['duyet'], 'xep': nut['xep_lich'],
                        'bang': nut['bang_cong'], 'ql_nv': int(cc.la_quan_ly_nv(vai, user, cd=cd))},
                    'ho_so_nv': n.get('ho_so'), 'brief': brief.co_brief(user, vai, user in giao_b),
                    'ke_hoach_mkt': kh.co_ke_hoach(user, vai, user in giao_k), 'tim_si': int(si.duoc_dung(user, vai)),
                    'atelier_tao': not atl['tat'] and bool(vai & QUYEN_THU_MUA or nd.trong_pham_vi_quan_ly(n['user_type'], vai)),
                    'danh_muc': dm[key]}
    return ra


def hien_nay(nguoi):
    from vagabond.nhan_su import tinh_o_hien_nay
    contexts = ngu_canh_theo_lo(nguoi)
    for n in nguoi:
        n['hien_nay'] = tinh_o_hien_nay(n['vai'], contexts[n['user']])
    return nguoi


def o_cua_goi():
    """Cùng đường vai/ngữ cảnh cho mẫu gói, không mượn ngữ cảnh của người quản trị."""
    from vagabond.nguoi_dung import GOI
    # user giả chỉ dùng tính toán; không tạo hoặc ghi tài khoản.
    mau = [{'user': '', 'vai': g['vai'], 'user_type': 'System User', 'goi_mau': g['k']} for g in GOI]
    # Mỗi gói có khoá riêng để ngữ cảnh của hai gói không đè nhau.
    for i, n in enumerate(mau):
        n['user'] = 'goi-b1-%s@example.invalid' % i
    hien_nay(mau)
    return {n['goi_mau']: n['hien_nay'] for n in mau}
