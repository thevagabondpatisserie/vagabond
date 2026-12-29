"""Công nợ NCC: xem dư hóa đơn và xử lý chứng từ cũ mà không nhập kho lại.

#391: file đã chi ngoài ERP là bằng chứng để kế toán kiểm, không phải lệnh
xóa nợ. Màn và Excel dùng cùng một bộ lọc; số hiện tại không giả làm số
chốt quá khứ hay dư thuần sau bù tiền trả trước/Journal Entry.
"""
from datetime import date
from decimal import Decimal


def _so(v):
    return Decimal(str(v or 0))


def tong_theo_so(r):
    """THUẦN: tổng hoá đơn theo tiền tệ TÀI KHOẢN công nợ, cùng đơn vị với outstanding_amount và sổ cái.
    ERPNext de591661 accounts/utils.py:update_voucher_outstanding ghi
    outstanding_in_account_currency vào PI, không phải currency HĐ."""
    return _so((r.get("rounded_total") or r.get("grand_total")) if r.get("account_currency") == r.get("currency") else (r.get("base_rounded_total") or r.get("base_grand_total")))


def tong_hop(ds, hom_nay, trang_thai="con_no", tu_khoa="", ky="", nhom=""):
    """THUẦN: chỉ nhận hóa đơn cùng công ty, không cộng lẫn các đồng tiền."""
    from vagabond.bo_loc_thuan import qua
    from vagabond.khung.cong_cu_ds import khoang_ky
    tu, den = khoang_ky(ky, hom_nay)
    tim = str(tu_khoa or "").strip().casefold()
    dong, dem = [], {"tat_ca": 0, "con_no": 0, "qua_han": 0, "mot_phan": 0, "het_no": 0}
    for r in ds:
        ngay = str(r.get("bill_date") or r.get("posting_date") or "")[:10]
        if tu and not (tu <= ngay <= den):
            continue
        if nhom and r.get("supplier_group") != nhom:
            continue
        if tim and tim not in " ".join(str(r.get(k) or "") for k in
                ("name", "supplier", "supplier_name", "ma_ncc", "bill_no")).casefold():
            continue
        no = _so(r.get("outstanding_amount"))
        tong = tong_theo_so(r)
        # v653 (#555): hạn dự tính theo "Số ngày được nợ" của nhà cung cấp
        # (du_chi.han_du_tinh, một nguồn). Gần như mọi hoá đơn mua có hạn
        # ghi sổ bằng đúng ngày hoá đơn nên chip Quá hạn đếm cả 350 tờ.
        han = str(r.get("han_du_tinh") or r.get("due_date") or "")[:10]
        tre = max(0, (date.fromisoformat(str(hom_nay)[:10]) - date.fromisoformat(han)).days) if han else 0
        het = no == 0
        phan = 0 < no < tong
        dem["tat_ca"] += 1
        dem["het_no"] += int(het)
        dem["con_no"] += int(no > 0)
        dem["qua_han"] += int(no > 0 and tre > 0)
        dem["mot_phan"] += int(phan)
        thuoc = {"tat_ca": True, "con_no": no > 0, "qua_han": no > 0 and tre > 0, "mot_phan": phan, "het_no": het}
        if not qua(trang_thai, thuoc.get):
            continue
        dong.append(dict(r, ngay=ngay, han=han, tre_ngay=tre if no > 0 else 0,
            con_no=float(no),
            trang_thai="Hết dư nợ" if het else ("Giảm một phần" if phan else "Còn nợ")))
    dong.sort(key=lambda r: (-bool(r["tre_ngay"]), r["account_currency"], -r["con_no"], r["han"], r["name"]))
    tong_tien, qua_han = {}, {}
    for r in dong:
        tien_te = r["account_currency"]
        tong_tien[tien_te] = tong_tien.get(tien_te, Decimal(0)) + _so(r["con_no"])
        if r["tre_ngay"]:
            qua_han[tien_te] = qua_han.get(tien_te, Decimal(0)) + _so(r["con_no"])
    return {"dong": dong, "dem": dem, "so_hd": len(dong),
        "so_ncc": len({r["supplier"] for r in dong}),
        "tong_theo_tien": {k: float(v) for k, v in tong_tien.items()},
        "qua_han_theo_tien": {k: float(v) for k, v in qua_han.items()}}



import frappe
from frappe.utils import nowdate, cint


def chon_cong_ty(cong_ty=None):
    """Kiểm quyền rồi trả (các công ty được xem, công ty đang chọn). Hai thẻ của màn cùng gọi vào đây."""
    from vagabond.mua_hang import _kiem_quyen
    _kiem_quyen()
    # get_list giữ User Permission; không lấy dữ liệu công ty ngoài quyền.
    cty = frappe.get_list("Company", fields=["name", "default_currency"], order_by="name", limit_page_length=0)
    ten = cong_ty or frappe.defaults.get_user_default("Company")
    if not ten and len(cty) == 1:
        ten = cty[0].name
    return cty, next((r for r in cty if r.name == ten), None)


def _doc(cong_ty=None, chi_doc=False):
    cty, co = _cong_ty_doc_cnpt(cong_ty) if chi_doc else chon_cong_ty(cong_ty)
    doc = frappe.get_all if chi_doc else frappe.get_list
    if not co:
        return cty, None, []
    ten = co.name
    ds = doc("Purchase Invoice", filters={"docstatus": 1, "company": ten,
        "is_return": 0, "outstanding_amount": [">=", 0]}, fields=["name", "supplier", "supplier_name",
        "posting_date", "bill_date", "bill_no", "due_date", "grand_total", "base_grand_total",
        "rounded_total", "base_rounded_total", "outstanding_amount", "currency", "conversion_rate", "credit_to", "company"],
        order_by="posting_date desc, name desc", limit_page_length=0)
    # Không truy vấn mỗi hóa đơn; tên/mã NCC chỉ nối vào chứng từ đã được phép đọc.
    ncc = {r.name: r for r in doc("Supplier", filters={"name": ["in", list({r.supplier for r in ds}) or [""]]},
        fields=["name", "supplier_group", "custom_ma_ncc"], limit_page_length=0)}
    tk = dict(frappe.get_all("Account", filters={"company": ten, "name": ["in", list({r.credit_to for r in ds}) or [""]]},
        fields=["name", "account_currency"], as_list=True, limit_page_length=0))
    for r in ds:
        if not tk.get(r.credit_to):
            frappe.throw("Chưa xác định tiền tệ tài khoản công nợ. Kế toán kiểm tài khoản trước khi cộng số.")
        r.update(ma_ncc=ncc.get(r.supplier, {}).get("custom_ma_ncc") or r.supplier,
            supplier_group=ncc.get(r.supplier, {}).get("supplier_group") or "Chưa phân nhóm",
            account_currency=tk.get(r.credit_to) or co.default_currency,
            company_currency=co.default_currency)
    return cty, co, ds


def _ket_qua(cong_ty=None, trang_thai="con_no", tu_khoa="", ky="", nhom="", chi_doc=False, **bo_qua):
    from vagabond.bo_loc_thuan import tri_sach
    if not trang_thai or tri_sach(trang_thai, ("tat_ca", "con_no", "qua_han", "mot_phan", "het_no")) != trang_thai:
        frappe.throw("Chọn lại trạng thái công nợ rồi tải lại.")
    cty, co, ds = _doc(cong_ty, chi_doc=True) if chi_doc else _doc(cong_ty)
    from vagabond.du_chi import gan_han_du_tinh
    gan_han_du_tinh([r for r in ds if (r.get("outstanding_amount") or 0) > 0])
    kq = tong_hop(ds, nowdate(), trang_thai, tu_khoa, ky, nhom)
    kq.update(cong_ty=co.name if co else "", tien_te=co.default_currency if co else "",
        cac_cong_ty=[r.name for r in cty], cac_nhom=sorted({r["supplier_group"] for r in ds}),
        ngay_doc=nowdate(), nguon="Dư hóa đơn đã ghi sổ hiện tại; chưa bù tiền trả trước và bút toán khác.")
    return kq


@frappe.whitelist()
def danh_sach(cong_ty=None, trang_thai="con_no", tu_khoa="", ky="", nhom="", trang=0):
    from vagabond.quyen_vao import kiem_doc_o
    chi_doc = kiem_doc_o("CNPT", lambda: True) is None and _chi_doc_cnpt()
    kq = _ket_qua(cong_ty, trang_thai, tu_khoa, ky, nhom, chi_doc=chi_doc)
    dau = max(0, cint(trang)) * 30
    kq["dong"] = kq["dong"][dau:dau + 30]
    kq["con_nua"] = dau + 30 < kq["so_hd"]
    # v549: phần đã trả trước ERP đang chờ kế toán duyệt, để dòng không nói
    # "chưa làm gì" khi Uyên đã gửi. Chỉ đọc 30 dòng đang xem.
    ten = [r["name"] for r in kq["dong"]]
    cho = {}
    if ten:
        # Codex #403 vòng 3: kế toán duyệt ngay trên dòng nên phải THẤY bằng
        # chứng: UNC, ngày đã trả, ghi chú, người gửi, lúc gửi.
        loc_je = ""
        tham_so_je = (tuple(ten), DAU_TRUOC_ERP + "%")
        if chi_doc:
            loc_je = " and je.company = %s and a.parenttype = 'Journal Entry' and a.party_type = 'Supplier' and exists (select 1 from `tabPurchase Invoice` h where h.name=a.reference_name and h.company=je.company and h.supplier=a.party and h.credit_to=a.account)"
            tham_so_je += (kq["cong_ty"],)
        hang = frappe.db.sql("""select a.reference_name, je.name, sum(a.debit_in_account_currency),
                    je.owner, je.creation, je.cheque_date, je.user_remark
                from `tabJournal Entry` je join `tabJournal Entry Account` a on a.parent = je.name
                where je.docstatus = 0 and a.reference_type = 'Purchase Invoice' and a.reference_name in %s
                  and je.user_remark like %s""" + loc_je + " group by a.reference_name, je.name",
                tham_so_je)
        tep = {}
        if hang:
            for f in frappe.get_all("File", filters={"attached_to_doctype": "Journal Entry",
                    "attached_to_name": ["in", [h[1] for h in hang]]}, fields=["attached_to_name", "file_url"] + (["name"] if chi_doc else []), order_by="creation"):
                if (f.file_url or "").startswith(("/private/files/", "/files/")):
                    tep.setdefault(f.attached_to_name, []).append(f.name if chi_doc else f.file_url)
        # v552: kế toán thấy vế Có đang là tài khoản nào trước khi bấm duyệt.
        vco = {}
        if hang and not chi_doc:
            for je_, tk_ in frappe.db.sql("""select parent, account from `tabJournal Entry Account`
                    where parent in %s and credit_in_account_currency > 0 order by idx""",
                    (tuple({h[1] for h in hang}),)):
                vco.setdefault(je_, [])
                if tk_ not in vco[je_]:
                    vco[je_].append(tk_)
        for hd, je, tien, ai, luc, ngay_tra, dg in hang:
            cho.setdefault(hd, []).append({"je": je, "so_tien": float(tien or 0), "unc": [_url_unc(hd, f) for f in tep.get(je, [])] if chi_doc else tep.get(je, []),
                "tk_co": ", ".join(_nhan_tk(t) for t in vco.get(je, [])),
                "tk_co_ma": (vco.get(je) or [""])[0],
                "nguoi_gui": frappe.utils.get_fullname(ai), "luc_gui": str(luc)[:16],
                "ngay_tra": str(ngay_tra or "")[:10], "dien_giai": "" if chi_doc else (dg or "")[len(DAU_TRUOC_ERP):].strip()})
    # v673: phiếu cấn trừ phí đối tác (lập từ đối soát) còn nháp, chờ kế toán
    # trưởng xác nhận, để dòng hoá đơn không nói "chưa làm gì".
    phi_dt = {}
    if ten:
        for hd_, ten_, tien_ in frappe.db.sql("""select p.hoa_don, c.name, c.tong_bu
                from `tabVagabond Can Tru Phi` p join `tabVagabond Can Tru San` c on c.name = p.parent
                where p.parenttype = 'Vagabond Can Tru San' and c.docstatus = 0 and c.doi_soat = 1
                  and p.hoa_don in %s order by c.creation desc""", (tuple(ten),)):
            phi_dt.setdefault(hd_, []).append({"name": ten_, "tong_bu": float(tien_ or 0)})
    for r in kq["dong"]:
        r["cho_duyet"] = cho.get(r["name"], [])
        r["phieu_phi"] = phi_dt.get(r["name"], [])
        # v673: hoá đơn của đối tác giữ phí (Grab, Shopee, OnePay...) có lối cấn
        # trừ theo đối soát; nhà cung cấp thường giữ lối một chạm như cũ.
        r["phi_doi_tac"] = bool(_doan_doi_tac(r.get("supplier_name")))
    kq["ke_toan"] = _la_ke_toan()
    # v552: danh sách tài khoản Có cho hộp Duyệt ghi sổ (chỉ khi có thẻ chờ).
    kq["tk_co_chon"] = tk_co_chon_duoc(kq.get("cong_ty")) if (cho and kq["ke_toan"] and kq.get("cong_ty")) else []
    return kq


def xuat_ds(**khac):
    from vagabond.quyen_vao import kiem_doc_o
    chi_doc = kiem_doc_o("CNPT", lambda: True) is None and _chi_doc_cnpt()
    khac.pop("chi_doc", None)
    kq = _ket_qua(chi_doc=chi_doc, **khac)
    cot = [("company", "Công ty", "chu"), ("ma_ncc", "Mã NCC", "chu"),
        ("supplier", "Mã ERP NCC", "chu"), ("supplier_name", "Nhà cung cấp", "chu"),
        ("name", "Mã hóa đơn ERP", "chu"), ("bill_no", "Số hóa đơn NCC", "chu"),
        ("ngay", "Ngày hóa đơn", "ngay"), ("posting_date", "Ngày hạch toán", "ngay"),
        ("han", "Hạn trả", "ngay"), ("trang_thai", "Trạng thái dư", "chu"),
        ("grand_total", "Tổng hóa đơn", "tien"), ("currency", "Tiền tệ hóa đơn", "chu"),
        ("con_no", "Dư theo TK công nợ", "tien"), ("account_currency", "Tiền tệ TK công nợ", "chu"),
        ("nguon", "Phạm vi số liệu", "chu"), ("ngay_doc", "Ngày đọc dư hiện tại", "ngay")]
    return "Du-hoa-don-NCC", [dict(k=k, nhan=n, kieu=t) for k, n, t in cot], [
        dict(r, nguon=kq["nguon"], ngay_doc=kq["ngay_doc"]) for r in kq["dong"]]


def _cap_chung_tu(hoa_don, payment_entry=None, khoa=False):
    """Đúng công ty/NCC/tài khoản trước khi cho xem hoặc gắn bằng chứng."""
    from vagabond import ho_so_tt as hs, coc_app
    hs._kiem(hs.VAI_FIN, "cấn trừ công nợ nhà cung cấp")
    hd = frappe.get_doc("Purchase Invoice", hoa_don)
    hd.check_permission("read")
    if hd.docstatus != 1 or hd.is_return:
        frappe.throw("Chọn hóa đơn mua thường đã ghi sổ để cấn trừ.")
    if not payment_entry:
        return hd, None
    pe, _ = coc_app._phieu(payment_entry, hd.supplier, khoa=khoa, can_sao_ke=False)
    if pe.company != hd.company or pe.paid_to != hd.credit_to or hd.currency != "VND":
        frappe.throw("Chọn khoản đã trả cùng công ty, nhà cung cấp, tài khoản công nợ và tiền VND của hóa đơn.")
    return hd, pe


@frappe.whitelist()
def khoan_da_tra(hoa_don):
    from vagabond import coc_app, tep_dinh_kem
    from vagabond.quyen_vao import kiem_doc_o
    chi_doc = kiem_doc_o("CNPT", lambda: True) is None and _chi_doc_cnpt()
    if chi_doc:
        hd = _hoa_don_doc_cnpt(hoa_don)
        rows = frappe.get_all("Payment Entry", filters={"docstatus": 1, "company": hd.company,
            "party_type": "Supplier", "party": hd.supplier, "paid_to": hd.credit_to},
            fields=["name", "posting_date", "paid_amount", "unallocated_amount"], limit_page_length=0)
        return {"rows": [dict(name=r.name, ngay=str(r.posting_date), tien=r.paid_amount,
            con_coc=r.unallocated_amount, unc=[]) for r in rows], "hoa_don": hd.name,
            "ncc": hd.supplier, "con_no": hd.outstanding_amount}
    hd, _ = _cap_chung_tu(hoa_don)
    # Chỉ trả lựa chọn cùng công ty/tài khoản; không đợi bấm cấn mới báo sai.
    hop_le = set(frappe.get_list("Payment Entry", filters={"docstatus": 1,
        "company": hd.company, "party_type": "Supplier", "party": hd.supplier,
        "paid_to": hd.credit_to}, pluck="name", limit_page_length=0))
    ds = [r for r in coc_app.danh_sach(hd.supplier)["rows"] if r["name"] in hop_le]
    for r in ds:
        pe = frappe.get_doc("Payment Entry", r["name"])
        pe.check_permission("read")
        r["unc"] = tep_dinh_kem.doc_ds(pe.get("vgb_chi_unc"))
        r["unc"] = [u for u in r["unc"] if u.startswith(("/private/files/", "/files/"))]
    return {"rows": ds, "hoa_don": hd.name, "ncc": hd.supplier, "con_no": hd.outstanding_amount}


@frappe.whitelist(methods=["POST"])
def luu_unc(hoa_don, payment_entry, unc):
    """Chỉ gắn tệp vào phiếu đã chi, tuyệt đối không ghi giảm công nợ."""
    from vagabond import tep_dinh_kem
    _, pe = _cap_chung_tu(hoa_don, payment_entry, khoa=True)
    pe.check_permission("write")
    cu = tep_dinh_kem.doc_ds(pe.get("vgb_chi_unc"))
    urls = tep_dinh_kem.doc_ds(unc)
    if not urls:
        frappe.throw("Chọn tệp UNC trước khi lưu.")
    if len(set(cu + urls)) > tep_dinh_kem.CAP_SO_TEP:
        frappe.throw("Phiếu đã đủ số tệp cho phép. Mở phiếu để xem các tệp đã đính.")
    them = tep_dinh_kem.gan_vao("Payment Entry", pe.name, "vgb_chi_unc", urls)
    if len(them) != len(urls):
        frappe.throw("Có tệp không còn tồn tại. Chọn lại tệp UNC rồi lưu.")
    moi = tep_dinh_kem.doc_ds(tep_dinh_kem.ghi_ds(cu + them))
    frappe.db.set_value("Payment Entry", pe.name, "vgb_chi_unc", tep_dinh_kem.ghi_ds(moi))
    if moi != cu:
        pe.add_comment("Comment", "Đính bổ sung UNC từ màn công nợ NCC; không thay số dư hay bút toán.")
    return {"so_unc": len(moi)}


# ---------------------------------------------------------------------------
# v549: hóa đơn đã trả TRƯỚC KHI LÊN ERP.
#
# Ca thật 01/10/2026: hóa đơn Printeco 04/04/2026 (212.090.400 đ) trả từ tháng
# 4, trước khi ERP chạy, nên trên ERP không có phiếu chi nào để cấn. Nút Cấn
# trừ công nợ của v548 chỉ cấn được vào phiếu chi đã có, nên với hóa đơn này
# chỉ hiện hướng dẫn. Anh Việt chốt cách ghi:
#   Nợ 331 (đúng NCC, đúng hóa đơn) / Có tài khoản tạm "chờ xử lý đầu kỳ"
#   (Account loại Temporary của công ty).
# Không Có 1121: tiền đã ra khỏi ngân hàng trước khi lên ERP, số dư ngân hàng
# mang sang ERP đã trừ khoản này rồi, Có 1121 nữa là trừ hai lần. Kế toán kết
# chuyển tài khoản tạm khi chốt số dư đầu kỳ.
# Thu mua (Uyên) lập bút toán NHÁP kèm UNC; kế toán duyệt mới ghi sổ. Kế toán
# tự lập thì ghi sổ luôn.
#
# v552, 02/10/2026: chị Dung (kế toán) đổi cách ghi, anh Việt chuyển lời:
#   Nợ 331 Phải trả người bán / Có 11211 Tiền gửi MB Bank
# và muốn tự sửa được tài khoản trên app trước khi ghi sổ. Máy đặt sẵn vế Có
# là tài khoản số hiệu SO_TK_CO_TRUOC_ERP; công ty không có tài khoản đó thì
# lùi về tài khoản tạm như v549. Hạch toán theo bản chất từng khoản là việc
# của kế toán (anh Việt chốt 30/09/2026), máy chỉ đặt mặc định.
# Anh Việt 02/10/2026: "nhiều nút quá, chảy ra nhiều vị trí, kế toán mệt".
# Nên MỘT chỗ duy nhất: kế toán chọn vế Có ngay lúc bấm Duyệt ghi sổ trên thẻ
# chờ duyệt (duyet_truoc_erp nhận tk_co). Màn Bút toán chỉ hiện để tra cứu,
# không ghi sổ, không đổi tài khoản loại bút toán này.
# ---------------------------------------------------------------------------

SO_TK_CO_TRUOC_ERP = "11211"

DAU_TRUOC_ERP = "[Trả trước khi lên ERP]"
# Codex #403: Từ chối/Rút lại KHÔNG xóa bút toán nháp (mất dấu vết ai gửi, ai
# bỏ, UNC nào). Đổi dấu đầu diễn giải để nháp ra khỏi phần chờ duyệt, giữ bản ghi.
DAU_DA_BO = "[Đã bỏ - trả trước ERP]"


def kiem_so_tien_truoc_erp(so_tien, con_no, dang_cho=0):
    """THUẦN: lỗi (chuỗi) hoặc None. Không vượt dư trừ phần đang chờ duyệt."""
    try:
        tien = _so(so_tien)
    except Exception:
        return "Nhập số tiền đã trả bằng số."
    if tien <= 0:
        return "Nhập số tiền đã trả lớn hơn 0."
    con = _so(con_no) - _so(dang_cho)
    if con <= 0:
        return "Hóa đơn này đã có khoản chờ kế toán duyệt bằng toàn bộ dư nợ. Chờ duyệt xong rồi xem lại."
    if tien > con:
        return "Số tiền vượt phần còn nợ có thể cấn (%s đ)." % "{:,.0f}".format(con).replace(",", ".")
    return None


def kiem_ngay_tra(ngay_tra, ngay_hd, hom_nay):
    """THUẦN: ngày đã trả phải có, không sau hôm nay. Trả lỗi hoặc None."""
    n = str(ngay_tra or "")[:10]
    if len(n) != 10:
        return "Chọn ngày đã trả cho nhà cung cấp."
    if n > str(hom_nay)[:10]:
        return "Ngày đã trả không được sau hôm nay."
    return None


def dong_but_toan_truoc_erp(hd, tk_tam, so_tien, ttcp=None):
    """THUẦN: hai dòng Journal Entry. hd là dict có name, supplier, credit_to."""
    tien = float(_so(so_tien))
    no = {"account": hd["credit_to"], "party_type": "Supplier", "party": hd["supplier"],
        "debit_in_account_currency": tien, "reference_type": "Purchase Invoice",
        "reference_name": hd["name"]}
    co = {"account": tk_tam, "credit_in_account_currency": tien}
    if ttcp:
        no["cost_center"] = ttcp
        co["cost_center"] = ttcp
    return [no, co]


def _vai_lap_truoc_erp():
    from vagabond import ho_so_tt as hs
    return hs.VAI_LAP | hs.VAI_FIN


def _doan_doi_tac(ten):
    from vagabond.can_tru_phi import doan_doi_tac
    return doan_doi_tac(ten)


def _la_ke_toan():
    from vagabond import ho_so_tt as hs
    return bool(hs.VAI_FIN & hs._vai())


def _tk_tam(cong_ty):
    ds = frappe.get_all("Account", filters={"company": cong_ty, "account_type": "Temporary",
        "is_group": 0, "disabled": 0}, pluck="name", order_by="name")
    if len(ds) != 1:
        frappe.throw("Công ty %s cần đúng một tài khoản tạm (loại Temporary) để ghi khoản đã trả "
            "trước khi lên ERP; đang có %s. Báo kế toán kiểm danh mục tài khoản." % (cong_ty, len(ds)))
    return ds[0]


def _tk_co_truoc_erp(cong_ty):
    """Vế Có mặc định: 11211 tiền gửi MB Bank (chị Dung 02/10/2026); thiếu thì tài khoản tạm."""
    ds = frappe.get_all("Account", filters={"company": cong_ty, "account_number": SO_TK_CO_TRUOC_ERP,
        "is_group": 0, "disabled": 0}, pluck="name", order_by="name")
    if len(ds) == 1:
        return ds[0]
    return _tk_tam(cong_ty)


def tk_co_chon_duoc(cong_ty):
    """Các tài khoản kế toán chọn làm vế Có khi duyệt: tiền gửi/tiền mặt VND
    chi tiết đang dùng, cộng tài khoản tạm. [{ma, ten}], mặc định đứng đầu."""
    ds = frappe.get_all("Account", filters={"company": cong_ty, "is_group": 0, "disabled": 0,
        "account_type": ["in", ["Bank", "Cash", "Temporary"]]},
        fields=["name", "account_number", "account_name", "account_currency"], order_by="account_number asc, name asc")
    from vagabond.but_toan import nhan_tk
    mac_dinh = _tk_co_truoc_erp(cong_ty)
    ra = [{"ma": r.name, "ten": nhan_tk(r.account_number, r.account_name)} for r in ds
        if (r.account_currency or "VND") == "VND"]
    ra.sort(key=lambda x: x["ma"] != mac_dinh)
    return ra


def doi_ve_co(doc, tk_co):
    """Đổi mọi dòng vế Có không gắn NCC/hóa đơn của bút toán nháp sang tk_co.

    Trả số dòng đã đổi. Kiểm tài khoản bằng but_toan.kiem_tk_moi (chi tiết,
    đúng công ty, đang dùng, không phải công nợ, đúng tiền tệ)."""
    from vagabond.but_toan import dong_doi_duoc, kiem_tk_moi
    moi = frappe.db.get_value("Account", tk_co,
        ["name", "company", "is_group", "disabled", "account_type", "account_currency"], as_dict=True)
    doi = 0
    for a in doc.accounts:
        if float(a.credit_in_account_currency or 0) > 0 and dong_doi_duoc(a):
            loi = kiem_tk_moi(moi, doc.company, a.account_currency)
            if loi:
                frappe.throw(loi)
            if a.account != moi.name:
                a.account = moi.name
                doi += 1
    return doi


def _nhan_tk(tk):
    from vagabond.but_toan import nhan_tk
    r = frappe.db.get_value("Account", tk, ["account_number", "account_name"], as_dict=True) or {}
    return nhan_tk(r.get("account_number"), r.get("account_name") or tk)


def _cho_duyet(hoa_don, cong_ty=None):
    """Bút toán nháp của luồng này đang treo trên hóa đơn: [(tên, tiền)]."""
    loc = ""
    args = (hoa_don, DAU_TRUOC_ERP + "%")
    if cong_ty:
        loc = " and je.company = %s and a.parenttype = 'Journal Entry' and a.party_type = 'Supplier' and exists (select 1 from `tabPurchase Invoice` h where h.name=a.reference_name and h.company=je.company and h.supplier=a.party and h.credit_to=a.account)"
        args += (cong_ty,)
    rows = frappe.db.sql("""select je.name, sum(a.debit_in_account_currency)
        from `tabJournal Entry` je join `tabJournal Entry Account` a on a.parent = je.name
        where je.docstatus = 0 and a.reference_type = 'Purchase Invoice' and a.reference_name = %s
          and je.user_remark like %s""" + loc + """
        group by je.name order by je.creation""", args)
    return [(r[0], float(r[1] or 0)) for r in rows]


def _hd_truoc_erp(hoa_don):
    from vagabond import ho_so_tt as hs
    hs._kiem(_vai_lap_truoc_erp(), "ghi khoản đã trả trước khi lên ERP")
    hd = frappe.get_doc("Purchase Invoice", hoa_don)
    hd.check_permission("read")
    if hd.docstatus != 1 or hd.is_return:
        frappe.throw("Chọn hóa đơn mua thường đã ghi sổ.")
    if hd.currency != "VND" or (frappe.db.get_value("Account", hd.credit_to, "account_currency") or "VND") != "VND":
        frappe.throw("Hóa đơn ngoại tệ: kế toán xử lý ở Đối chiếu thanh toán lõi.")
    return hd


@frappe.whitelist()
def xem_truoc_erp(hoa_don):
    """Màn khai khoản đã trả trước ERP: dư, phần đang chờ duyệt, ai được duyệt."""
    from vagabond.quyen_vao import kiem_doc_o
    chi_doc = kiem_doc_o("CNPT", lambda: True) is None and _chi_doc_cnpt()
    hd = _hoa_don_doc_cnpt(hoa_don) if chi_doc else _hd_truoc_erp(hoa_don)
    cho = _cho_duyet(hd.name, cong_ty=hd.company) if chi_doc else _cho_duyet(hd.name)
    return {"hoa_don": hd.name, "ncc": hd.supplier, "ten_ncc": hd.supplier_name, "bill_no": hd.bill_no or "",
        "con_no": float(hd.outstanding_amount), "cho_duyet": [{"je": j, "so_tien": t} for j, t in cho],
        "dang_cho": sum(t for _, t in cho), "ke_toan": _la_ke_toan(), "tk_tam": "" if chi_doc else _tk_tam(hd.company),
        "tk_co": "" if chi_doc else _nhan_tk(_tk_co_truoc_erp(hd.company))}


@frappe.whitelist(methods=["POST"])
def lap_truoc_erp(hoa_don, so_tien, ngay_tra, unc=None, ghi_chu="", ma_lan=""):
    """Thu mua lập nháp chờ kế toán duyệt; kế toán lập thì ghi sổ luôn.

    ma_lan chống bấm hai lần khi mất phản hồi: cùng mã thì trả lại bút toán cũ."""
    from frappe.utils import nowdate
    from vagabond import tep_dinh_kem
    hd = _hd_truoc_erp(hoa_don)
    ma_lan = str(ma_lan or "").strip()[:60]
    # Codex #403: KHÓA hóa đơn TRƯỚC rồi mới tra mã lần. Tra trước khóa thì hai
    # yêu cầu cùng mã chạy chồng đều qua được bước tra, yêu cầu sau chờ khóa
    # xong lại lập thêm một bút toán.
    frappe.db.sql("select name from `tabPurchase Invoice` where name=%s for update", hd.name)
    if ma_lan:
        cu = frappe.db.get_value("Journal Entry", {"cheque_no": ma_lan, "docstatus": ["<", 2],
            "user_remark": ["like", DAU_TRUOC_ERP + "%"]}, ["name", "docstatus"], as_dict=True)
        if cu:
            return {"je": cu.name, "da_ghi_so": cu.docstatus == 1, "da_lam_roi": 1}
    hd.reload()
    loi = kiem_ngay_tra(ngay_tra, hd.bill_date or hd.posting_date, nowdate()) or \
        kiem_so_tien_truoc_erp(so_tien, hd.outstanding_amount, sum(t for _, t in _cho_duyet(hd.name)))
    if loi:
        frappe.throw(loi)
    urls = tep_dinh_kem.doc_ds(unc)
    ke_toan = _la_ke_toan()
    if not urls and not ke_toan:
        frappe.throw("Đính UNC hoặc phiếu chi của khoản đã trả để kế toán duyệt.")
    ttcp = frappe.db.get_value("Company", hd.company, "cost_center")
    je = frappe.new_doc("Journal Entry")
    je.voucher_type = "Journal Entry"
    je.company = hd.company
    je.posting_date = nowdate()
    je.cheque_no = ma_lan or None
    je.cheque_date = str(ngay_tra)[:10] if ma_lan else None
    je.user_remark = "%s Cấn hóa đơn %s (HĐ %s) của %s, đã trả ngày %s. %s" % (
        DAU_TRUOC_ERP, hd.name, hd.bill_no or "", hd.supplier_name, str(ngay_tra)[:10], (ghi_chu or "").strip()[:300])
    for r in dong_but_toan_truoc_erp({"name": hd.name, "supplier": hd.supplier, "credit_to": hd.credit_to},
            _tk_co_truoc_erp(hd.company), so_tien, ttcp):
        je.append("accounts", r)
    je.flags.ignore_permissions = True
    je.insert(ignore_permissions=True)
    if urls:
        da = tep_dinh_kem.gan_vao("Journal Entry", je.name, "unc_truoc_erp", urls)
        if len(da) != len(urls):
            frappe.throw("Có tệp UNC không còn tồn tại. Chọn lại tệp rồi gửi.")
    if ke_toan:
        je.submit()
    je.add_comment("Comment", "Lập từ màn Công nợ phải trả: khoản đã trả trước khi lên ERP%s." % (
        ", kế toán ghi sổ luôn" if ke_toan else ", chờ kế toán duyệt"))
    if not ke_toan:
        # v562 (#410): báo nhóm Kế toán trên Zalo. Gửi sau commit, lỗi không chặn lưu.
        from vagabond import kenh_zalo
        kenh_zalo.bao("viec", "cong_no", "Khoản trả trước ERP chờ duyệt: %s" % je.name,
            ["HĐ %s của %s" % (hd.bill_no or hd.name, hd.supplier_name),
             "%s đ, đã trả ngày %s" % ("{:,.0f}".format(float(_so(so_tien))).replace(",", "."), str(ngay_tra)[:10]),
             "Gửi bởi %s" % frappe.utils.get_fullname(frappe.session.user)],
            link=frappe.utils.get_url("/cong-no-phai-tra"), khoa="cho_duyet:" + je.name,
            nguoi="Kế toán", han="Trong ngày", kiem="cho_duyet_truoc_erp", nguon=je.name,
            ma_tin="kt_tra_truoc_erp")
    return {"je": je.name, "da_ghi_so": je.docstatus == 1}


def la_cho_duyet_truoc_erp(docstatus, user_remark):
    """THUẦN: bút toán còn đang chờ kế toán duyệt (nháp, còn dấu luồng trả trước).

    Đã ghi sổ, đã hủy, hoặc bị từ chối/rút lại (đổi sang DAU_DA_BO) là hết việc."""
    return docstatus == 0 and str(user_remark or "").startswith(DAU_TRUOC_ERP)


def con_cho_duyet_truoc_erp(je):
    """v562 Codex #413: tin Zalo "chờ duyệt" hỏi lại ngay trước khi gửi."""
    r = frappe.db.get_value("Journal Entry", je, ["docstatus", "user_remark"], as_dict=True)
    return bool(r) and la_cho_duyet_truoc_erp(r.docstatus, r.user_remark)


@frappe.whitelist(methods=["POST"])
def duyet_truoc_erp(je, tk_co=None):
    """Kế toán duyệt bút toán nháp của luồng này. Kiểm lại dư tại lúc duyệt.

    v552: tk_co là tài khoản vế Có kế toán chọn ngay trong hộp duyệt."""
    from vagabond import ho_so_tt as hs
    hs._kiem(hs.VAI_FIN, "duyệt khoản đã trả trước khi lên ERP")
    doc = frappe.get_doc("Journal Entry", je)
    if not (doc.user_remark or "").startswith(DAU_TRUOC_ERP):
        frappe.throw("Bút toán này không thuộc luồng khoản đã trả trước khi lên ERP.")
    if doc.docstatus == 1:
        return {"je": doc.name, "da_ghi_so": True, "da_lam_roi": 1}
    if doc.docstatus != 0:
        frappe.throw("Bút toán đã hủy.")
    doc.check_permission("submit")
    # Codex #403: kiểm dư SỐNG ngay lúc duyệt, có khóa. Sau khi Uyên gửi, một
    # phiếu chi khác có thể đã giảm dư; duyệt nguyên số cũ là cấn quá dư.
    hd_ten = next((a.reference_name for a in doc.accounts if a.reference_type == "Purchase Invoice"), None)
    if not hd_ten:
        frappe.throw("Bút toán không gắn hóa đơn mua nào.")
    frappe.db.sql("select name from `tabPurchase Invoice` where name=%s for update", hd_ten)
    con_no = frappe.db.get_value("Purchase Invoice", hd_ten, "outstanding_amount")
    tien = sum(float(a.debit_in_account_currency or 0) for a in doc.accounts if a.reference_name == hd_ten)
    khac = sum(t for j, t in _cho_duyet(hd_ten) if j != doc.name)
    loi = kiem_so_tien_truoc_erp(tien, con_no, khac)
    if loi:
        frappe.throw("Không duyệt được %s: %s Hóa đơn %s hiện còn %s đ. Từ chối nháp này rồi để thu mua gửi lại đúng số."
            % (doc.name, loi, hd_ten, "{:,.0f}".format(float(con_no or 0)).replace(",", ".")))
    if tk_co:
        cu = [a.account for a in doc.accounts if float(a.credit_in_account_currency or 0) > 0]
        if doi_ve_co(doc, tk_co):
            doc.add_comment("Comment", "Kế toán chọn vế Có %s khi duyệt (trước đó: %s)." % (tk_co, ", ".join(cu)))
    doc.submit()
    return {"je": doc.name, "da_ghi_so": True}


@frappe.whitelist(methods=["POST"])
def bo_truoc_erp(je):
    """Kế toán từ chối hoặc người lập rút lại một bút toán NHÁP của luồng này."""
    from vagabond import ho_so_tt as hs
    doc = frappe.get_doc("Journal Entry", je)
    if not (doc.user_remark or "").startswith(DAU_TRUOC_ERP) or doc.docstatus != 0:
        frappe.throw("Chỉ bỏ được bút toán nháp của luồng khoản đã trả trước khi lên ERP.")
    tu_chu = doc.owner == frappe.session.user
    if not tu_chu:
        hs._kiem(hs.VAI_FIN, "từ chối khoản đã trả trước khi lên ERP")
    # Không xóa: giữ nháp, UNC và người gửi; đổi dấu để ra khỏi phần chờ duyệt.
    frappe.db.set_value("Journal Entry", doc.name, "user_remark",
        DAU_DA_BO + doc.user_remark[len(DAU_TRUOC_ERP):])
    doc.add_comment("Comment", "%s bởi %s. Bút toán giữ lại ở trạng thái nháp, không ghi sổ." % (
        "Rút lại" if tu_chu else "Từ chối", frappe.session.user))
    return {"ok": 1}


def _chi_doc_cnpt():
    from vagabond.quyen_phan_he import QUYEN_THU_MUA
    return not bool(QUYEN_THU_MUA & set(frappe.get_roles()))


def _cong_ty_doc_cnpt(cong_ty=None):
    from vagabond.ncc import _cong_ty_doc
    ten = _cong_ty_doc()
    if cong_ty and cong_ty != ten:
        frappe.throw("Công ty không thuộc công nợ đang xem.", frappe.PermissionError)
    co = frappe.db.get_value("Company", ten, ["name", "default_currency"], as_dict=True)
    if not co:
        frappe.throw("Chưa có công ty mặc định hợp lệ.", frappe.PermissionError)
    return [co], co


def _hoa_don_doc_cnpt(hoa_don):
    _, co = _cong_ty_doc_cnpt()
    if not frappe.db.exists("Purchase Invoice", {"name": hoa_don, "company": co.name,
            "docstatus": 1, "is_return": 0, "outstanding_amount": [">=", 0]}):
        frappe.throw("Hoá đơn không thuộc công nợ đang xem.", frappe.PermissionError)
    return frappe.get_doc("Purchase Invoice", hoa_don)


def _url_unc(hoa_don, tep):
    from urllib.parse import urlencode
    return "/api/method/vagabond.cong_no_ncc.tai_unc?" + urlencode({"hoa_don": hoa_don, "tep": tep})


@frappe.whitelist()
def tai_unc(hoa_don, tep):
    from vagabond.quyen_vao import kiem_doc_o
    from vagabond.mua_hang import _kiem_quyen
    kiem_doc_o("CNPT", _kiem_quyen)
    hd = _hoa_don_doc_cnpt(hoa_don)
    f = frappe.get_doc("File", tep)
    if f.attached_to_doctype != "Journal Entry" or not f.attached_to_name:
        frappe.throw("Tệp không thuộc bút toán của hoá đơn.", frappe.PermissionError)
    lien_ket = frappe.db.sql("""select je.name from `tabJournal Entry` je
        join `tabJournal Entry Account` a on a.parent=je.name and a.parenttype='Journal Entry'
        where je.name=%s and je.company=%s and je.docstatus=0 and je.user_remark like %s
        and a.reference_type='Purchase Invoice' and a.reference_name=%s
        and a.party_type='Supplier' and a.party=%s and a.account=%s""",
        (f.attached_to_name, hd.company, DAU_TRUOC_ERP+'%', hd.name, hd.supplier, hd.credit_to))
    if not lien_ket or not (f.file_url or '').startswith(('/files/', '/private/files/')):
        frappe.throw("Bút toán không thuộc hoá đơn đang xem.", frappe.PermissionError)
    frappe.local.response.filename = f.file_name
    frappe.local.response.filecontent = f.get_content()
    frappe.local.response.type = "download"
    frappe.local.response.display_content_as = "attachment"
