"""Cửa đọc B2a. Không có đường kích hoạt; B3 mới thay bộ đọc hiệu lực."""
# Import tại cửa gọi được giữ ở các mô đun có phép thuần nhập bằng Frappe giả.
# Không kéo quyen_vao vào phần phép thuần khi chưa cần kiểm cửa.
import frappe
from vagabond.quyen_vao_thuan import O_THU_DUOC, VAI_BAO_VE, quyet_dinh


def doc_chinh_sach_hieu_luc():
    """Duy nhất nguồn hiệu lực. B2 không SQL, an toàn trước migrate."""
    return None


def _giu_cu(cs, user):
    return user == 'Administrator' or bool(set(cs['nguoi'].get(user, {}).get('vai', ())) & VAI_BAO_VE)


def duoc_vao(ma_o, user=None):
    cs = doc_chinh_sach_hieu_luc()
    if cs is None:
        return True  # Chỉ đi tiếp; cửa vai cũ vẫn bắt buộc chạy.
    if ma_o not in O_THU_DUOC:
        return False
    user = frappe.session.user if user is None else user
    if _giu_cu(cs, user):
        return True
    n = cs['nguoi'].get(user)
    if not n or user == 'Guest':
        return False
    pc = cs.get('phan_cong', {}).get(user, {})
    return quyet_dinh(ma_o, n, cs['dong'], pc.get('kiem_nhiem', ()), pc.get('ngoai_le', ()))


def kiem_doc_o(ma_o, kiem_cu):
    cs = doc_chinh_sach_hieu_luc()
    if cs is None or _giu_cu(cs, frappe.session.user):
        return kiem_cu()
    if not duoc_vao(ma_o):
        frappe.throw('Bạn chưa được vào mục này.', frappe.PermissionError)


def ghep_boot(kq):
    cs = doc_chinh_sach_hieu_luc()
    if cs is None:
        return
    cu = kq['o_trang_chu']
    cu['hieu_luc'] = cs['phien_ban']
    if _giu_cu(cs, frappe.session.user):
        return
    cu['ma'] = sorted((set(cu['ma']) - O_THU_DUOC) | {ma for ma in O_THU_DUOC if duoc_vao(ma)})
