"""Cửa đọc theo ảnh chụp B3a; chưa hiệu lực giữ cửa vai B2a."""
# Import tại cửa gọi được giữ ở các mô đun có phép thuần nhập bằng Frappe giả.
# Không kéo quyen_vao vào phần phép thuần khi chưa cần kiểm cửa.
import frappe
from vagabond.quyen_vao_thuan import O_THU_DUOC, VAI_BAO_VE, quyet_dinh, pham_vi_su_co


def doc_chinh_sach_hieu_luc(ma_o=None):
    """Duy nhất nguồn hiệu lực; dấu DB nhớ trong request, an toàn trước migrate."""
    from vagabond import quyen_hieu_luc as h
    state = h.doc_dau()
    # Cửa ngoài đợt giữ đường cũ, kể cả khi đệm ảnh chụp chưa có.
    # Boot không truyền mã nên vẫn đọc đủ bản để vẽ mọi ô.
    scope = pham_vi_su_co(state) if state.get('su_co') else state['pham_vi']
    if ma_o is not None and ma_o not in scope:
        return None
    if not state.get('su_co') and not state['ban']:
        return None
    try:
        cs = h.doc_ban(state)
        cs['phien_ban'] = state['the_he']
        return cs
    except Exception:
        return {'luoc_do':1, 'su_co':True, 'nguoi':{}, 'phien_ban':state['the_he'],
                'pham_vi':pham_vi_su_co(state)}


def _danh_tinh(user):
    memo = getattr(frappe.local, '_vgb_b3a_nguoi', None)
    if memo is None:
        memo = {}; frappe.local._vgb_b3a_nguoi = memo
    if user not in memo:
        memo[user] = frappe.db.get_value('User', user, ['creation','enabled'], as_dict=True) or {}
    return memo[user]


def _giu_cu(cs, user):
    if user == 'Administrator':
        return True
    if 'luoc_do' in cs and not _danh_tinh(user).get('enabled'):
        return False
    roles = frappe.get_roles(user) if 'luoc_do' in cs else cs['nguoi'].get(user, {}).get('vai', ())
    return bool(set(roles) & VAI_BAO_VE)


def duoc_vao(ma_o, user=None):
    cs = doc_chinh_sach_hieu_luc(ma_o)
    if cs is None:
        return True  # Chỉ đi tiếp; cửa vai cũ vẫn bắt buộc chạy.
    if ma_o not in (pham_vi_su_co(cs) if cs.get('su_co') else cs.get('pham_vi', O_THU_DUOC)):
        return 'luoc_do' in cs
    user = frappe.session.user if user is None else user
    if _giu_cu(cs, user):
        return True
    if cs.get('su_co'):
        return False
    if 'luoc_do' in cs:
        from vagabond.quyen_hieu_luc_thuan import duoc_doc
        n = _danh_tinh(user)
        return duoc_doc(cs, ma_o, user, n.get('creation'), frappe.get_roles(user), bool(n.get('enabled')))
    n = cs['nguoi'].get(user)
    if not n or user == 'Guest':
        return False
    pc = cs.get('phan_cong', {}).get(user, {})
    return quyet_dinh(ma_o, n, cs['dong'], pc.get('kiem_nhiem', ()), pc.get('ngoai_le', ()))


def dang_ap(ma_o):
    """Ô thuộc phạm vi ảnh chụp đang hiệu lực; dùng cùng dấu nhớ trong yêu cầu."""
    cs = doc_chinh_sach_hieu_luc(ma_o)
    return cs is not None and ma_o in cs.get('pham_vi', O_THU_DUOC)


def o_vao(ma, *cha):
    """Màn con còn lối vào hợp lệ từ cha; ngoài đợt vẫn đi qua cửa vai cũ."""
    return next((m for m in (ma,) + cha if duoc_vao(m) is not False), ma)


def kiem_doc_o(ma_o, kiem_cu):
    cs = doc_chinh_sach_hieu_luc(ma_o)
    if cs is None or ('luoc_do' in cs and ma_o not in cs['pham_vi']) or _giu_cu(cs, frappe.session.user):
        return kiem_cu()
    result = duoc_vao(ma_o)
    if result is None:
        return kiem_cu()
    if not result:
        message = 'Chưa đọc được quyền của mục này. Các việc khác vẫn dùng được.' if cs.get('su_co') else 'Bạn chưa được vào mục này.'
        frappe.throw(message, frappe.PermissionError)


def ghep_boot(kq):
    cs = doc_chinh_sach_hieu_luc()
    if cs is None:
        return
    cu = kq['o_trang_chu']
    cu['hieu_luc'] = cs['phien_ban']
    if _giu_cu(cs, frappe.session.user):
        return
    scope = set(pham_vi_su_co(cs) if cs.get('su_co') else cs.get('pham_vi', O_THU_DUOC))
    old = set(cu['ma'])
    decisions = {ma: duoc_vao(ma) for ma in scope}
    cu['ma'] = sorted((old - scope) | {ma for ma, allow in decisions.items() if allow is True or (allow is None and ma in old)})
    if cs.get('su_co'):
        cu['loi_quyen'] = 'Chưa đọc được quyền của mục này. Các việc khác vẫn dùng được.'


def cach_mo_tep(ten):
    """Chỉ ảnh mới mở thẳng; tệp khác (html, svg) chạy được mã nên buộc tải về."""
    return "inline" if str(ten or "").lower().endswith((".png", ".jpg", ".jpeg", ".webp", ".gif")) else "attachment"
