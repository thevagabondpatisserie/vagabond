"""APP là một đợt chi. Giữ tiền theo hóa đơn, khóa trước khi đọc dư nợ."""
from decimal import Decimal, InvalidOperation

GIU = ("Cho ke toan", "Cho giam doc", "Da duyet")


def tien_hop_le(value):
    """Không để flt biến dữ liệu lỗi, NaN hay số 0 thành toàn bộ dư nợ."""
    if isinstance(value, bool):
        raise ValueError("Số tiền phải là số dương hữu hạn.")
    try:
        tien = Decimal(str(value))
    except (InvalidOperation, ValueError, TypeError):
        raise ValueError("Số tiền phải là số dương hữu hạn.") from None
    if not tien.is_finite() or tien <= 0:
        raise ValueError("Số tiền phải là số dương hữu hạn.")
    return tien


def gom(dong):
    ra = {}
    for d in dong or []:
        hd = str(d.get("hoa_don") or "").strip()
        if hd:
            ra[hd] = ra.get(hd, Decimal(0)) + tien_hop_le(d.get("so_tien"))
    return ra


def _dinh_dang_tien(value):
    """Dinh dang VND ngay tai bien loi, khong phu thuoc mo dun giao dien."""
    tien = Decimal(str(value or 0))
    chu = format(tien, "f")
    nguyen, cham, le = chu.partition(".")
    nguyen = format(int(nguyen or "0"), ",").replace(",", ".")
    le = le.rstrip("0")
    return nguyen + (("," + le) if le else "")


def dang_giu_chi_tiet(tru_ho_so="", khoa=False, hoa_don=None, cong_ty=None):
    import frappe
    co_loc_hoa_don = hoa_don is not None
    hoa_don = tuple(sorted(set(hoa_don or ())))
    if co_loc_hoa_don and not hoa_don:
        return {}
    # Đọc từng dòng để không dựa vào aggregate snapshot sau lúc chờ khóa.
    dieu_kien_hd = " and d.hoa_don in %s" if co_loc_hoa_don else ""
    tham_so = (GIU, tru_ho_so, hoa_don) if co_loc_hoa_don else (GIU, tru_ho_so)
    if cong_ty is not None:
        from vagabond.ho_so_tt import _ma_doc_cong_ty
        hop_le = _ma_doc_cong_ty(cong_ty)
        if not hop_le:
            return {}
        dieu_kien_hd += " and p.name in %s"
        tham_so += (tuple(hop_le),)
    rows = frappe.db.sql("""select d.hoa_don, d.so_tien, p.name, p.ma
        from `tabVagabond Ho So TT Dong` d
        join `tabVagabond Ho So TT` p on p.name=d.parent
        where p.trang_thai in %s and p.name != %s and ifnull(d.hoa_don,'') != ''
        """ + dieu_kien_hd + (" for update" if khoa else ""), tham_so, as_dict=True)
    theo_app = {}
    for r in rows:
        key = (r.name, r.ma, r.hoa_don)
        theo_app[key] = theo_app.get(key, Decimal(0)) + tien_hop_le(r.so_tien)
    if theo_app:
        da_chi = frappe.db.sql("""select pe.vgb_ho_so_tt, r.reference_name, r.allocated_amount
            from `tabPayment Entry Reference` r join `tabPayment Entry` pe on pe.name=r.parent
            where pe.docstatus=1 and pe.vgb_ho_so_tt in %s
            and r.reference_doctype='Purchase Invoice'""" + (" and pe.company=%s" if cong_ty is not None else "") + (" for update" if khoa else ""),
            (tuple(sorted({k[0] for k in theo_app})),) + ((cong_ty,) if cong_ty is not None else ()), as_dict=True)
        chi_muc = {(key[0], key[2]): key for key in theo_app}
        for r in da_chi:
            key = chi_muc.get((r.vgb_ho_so_tt, r.reference_name))
            if key:
                theo_app[key] -= Decimal(str(r.allocated_amount or 0))
    if theo_app:
        can = frappe.db.sql("""select j.vgb_ho_so_tt, d.reference_name, d.debit_in_account_currency
            from `tabJournal Entry Account` d join `tabJournal Entry` j on j.name=d.parent
            where j.docstatus=1 and j.vgb_ho_so_tt in %s
            and d.reference_type='Purchase Invoice'""" + (" and j.company=%s" if cong_ty is not None else "") + (" for update" if khoa else ""),
            (tuple(sorted({k[0] for k in theo_app})),) + ((cong_ty,) if cong_ty is not None else ()), as_dict=True)
        for r in can:
            key = chi_muc.get((r.vgb_ho_so_tt, r.reference_name))
            if key:
                theo_app[key] -= Decimal(str(r.debit_in_account_currency or 0))
    return {key: tien for key, tien in theo_app.items() if tien > 0}


def dang_giu(tru_ho_so="", khoa=False, hoa_don=None):
    theo_app = dang_giu_chi_tiet(tru_ho_so, khoa, hoa_don)
    ra = {}
    for (_, _, hd), tien in theo_app.items():
        ra[hd] = ra.get(hd, Decimal(0)) + tien
    return ra


def kiem(dong, tru_ho_so="", khoa=True):
    import frappe
    try:
        return _kiem(dong, tru_ho_so, khoa)
    except frappe.QueryDeadlockError:
        # Giữ loại lỗi giao dịch để caller không coi là từ chối tiền kiểm
        # rồi commit một kết quả trên transaction đã bị MariaDB hủy.
        frappe.throw("Có người đang xử lý cùng công nợ. Tải lại danh sách và kiểm số tiền còn được đề nghị trước khi gửi lại.", frappe.QueryDeadlockError)


def _kiem(dong, tru_ho_so="", khoa=True):
    import frappe
    try:
        ke = gom(dong)
    except ValueError as exc:
        frappe.throw(str(exc))
    if not ke:
        return
    # Thứ tự ổn định cho các APP chứa nhiều hóa đơn.
    hd = {}
    for ten in sorted(ke):
        hd[ten] = frappe.db.get_value("Purchase Invoice", ten,
            ["docstatus", "outstanding_amount", "supplier", "company", "currency"], as_dict=True, for_update=khoa)
    # Chi khoa cac APP co chung hoa don voi yeu cau nay. Khoa toan bo APP
    # dang hoat dong lam hai nha cung cap doc lap phai cho nhau vo ich.
    giu = dang_giu(tru_ho_so, khoa=khoa, hoa_don=ke)
    for ten, tien in ke.items():
        r = hd[ten]
        if not r or r.docstatus != 1:
            frappe.throw("Hóa đơn %s chưa ghi sổ hoặc đã hủy. Kiểm lại trước khi đề nghị chi." % ten)
        no = Decimal(str(r.outstanding_amount or 0))
        dang = giu.get(ten, Decimal(0))
        if tien + dang > no:
            frappe.throw("Hóa đơn %s còn nợ %s đ, APP khác đang giữ %s đ; đợt này chỉ được đề nghị tối đa %s đ. Mở lại danh sách để cập nhật." %
                (ten, _dinh_dang_tien(no), _dinh_dang_tien(dang),
                 _dinh_dang_tien(max(Decimal(0), no-dang))))

    return hd


def kiem_luu(doc):
    import frappe
    chan_doi_sau_duyet(doc)
    # Khoản đã chi phải được kiểm bằng bộ chứng từ lõi, không so lại với dư
    # nợ đã giảm do chính Payment Entry của nó.
    if doc.trang_thai in ("Da thanh toan", "Huy", "Tu choi"):
        return
    if not doc.is_new() and frappe.db.exists("Payment Entry", {"vgb_ho_so_tt": doc.name, "docstatus": 1}):
        return
    from vagabond.tam_ung_app import dong_con_lai
    dong = dong_con_lai(doc) if doc.get("vgb_can_ung") else doc.get("dong")
    invoices = kiem(dong, doc.name or "") or {}
    if (doc.get("loai") or "NCC") in ("NCC", "TK cong ty"):
        # APP gom nhiều NCC là luồng hiện có; mỗi PE vẫn lấy NCC từ hóa đơn.
        # Tên NCC đầu hồ sơ phải thuộc tập hóa đơn, không được đổi sang người khác.
        if invoices and doc.nha_cung_cap not in {hd.supplier for hd in invoices.values()}:
            frappe.throw("Hóa đơn không thuộc nhà cung cấp của hồ sơ.")
        if len({hd.company for hd in invoices.values()}) > 1:
            frappe.throw("Một APP chỉ dùng hóa đơn trong cùng công ty.")


def dau_van_tay(doc):
    return (
        tuple((k, str(doc.get(k) or "")) for k in
              ("loai", "nha_cung_cap", "nguoi_ung", "tk_chi", "stk_nhan", "ngan_hang_nhan", "da_tam_ung")),
        tuple(sorted((str(d.get("hoa_don") or ""), str(d.get("so_tien") or 0),
                      str(d.get("tk_no") or ""), str(d.get("tk_co") or ""))
                     for d in doc.get("dong") or [])),
    )


def chan_doi_sau_duyet(doc):
    import frappe
    if doc.flags.get("vgb_tam_ung"):
        return
    cu = doc.get_doc_before_save()
    if cu and cu.trang_thai in GIU + ("Da thanh toan",) and dau_van_tay(cu) != dau_van_tay(doc):
        frappe.throw("Hồ sơ đã gửi duyệt. Từ chối hoặc hủy hồ sơ trước khi sửa tiền, phân bổ hay người nhận, rồi gửi duyệt lại.")
