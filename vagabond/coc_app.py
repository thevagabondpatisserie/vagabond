"""Cấn cọc đã ghi sổ qua Payment Reconciliation lõi, trước khi lập đợt chi.

Không tạo thêm bút toán ngân hàng cho khoản đã chi. APP chỉ đề nghị phần
còn nợ sau cấn; lịch sử nằm trên Payment Entry Reference/Payment Ledger.
"""
import json
import frappe
from frappe.utils import flt
from vagabond import ho_so_tt as hs
from vagabond.phan_bo_app import gom, kiem

def xep_hoa_don_can(ds, don_mua=()):
    """Hoá đơn gợi ý cấn cho một khoản trả trước. THUẦN (v528).

    Tờ lập từ CHÍNH đơn mua được trả trước lên đầu, rồi tờ cũ trước. Chỉ tờ
    còn nợ; tờ không còn nợ thì cấn vào cũng không có gì để giảm.
    """
    dm = set(don_mua or ())
    ra = []
    for r in ds or []:
        if flt(r.get("outstanding_amount")) <= 0:
            continue
        x = dict(r)
        x["cung_don"] = 1 if dm & set(r.get("don_mua") or ()) else 0
        ra.append(x)
    return sorted(ra, key=lambda x: (-x["cung_don"], str(x.get("bill_date") or x.get("posting_date") or ""),
        str(x.get("name") or "")))


TRUONG_MOI = {"Payment Entry": [{"fieldname": "vgb_lan_can_coc",
    "label": "Lịch sử yêu cầu cấn cọc APP", "fieldtype": "Long Text", "ignore_xss_filter": 1,
    "read_only": 1, "hidden": 1, "no_copy": 1, "allow_on_submit": 1, "print_hide": 1}]}


def _phieu(name, ncc, khoa=False, can_sao_ke=True):
    pe = frappe.get_doc("Payment Entry", name, for_update=khoa)
    pe.check_permission("read")
    if (pe.docstatus != 1 or pe.payment_type != "Pay" or pe.party_type != "Supplier"
            or pe.party != ncc
            or pe.paid_from_account_currency != "VND" or pe.paid_to_account_currency != "VND"
            or flt(pe.source_exchange_rate) != 1 or flt(pe.target_exchange_rate) != 1
            or pe.get("vgb_ho_so_tt")):
        frappe.throw("Chọn khoản cọc nhà cung cấp đã ghi sổ, còn tiền chưa cấn, bằng VND và chưa thuộc APP khác.")
    links = frappe.db.sql("""select b.name, d.allocated_amount from `tabBank Transaction Payments` d
        join `tabBank Transaction` b on b.name=d.parent
        where d.payment_document='Payment Entry' and d.payment_entry=%s
        and b.docstatus=1 and b.bank_account=%s""" + (" for update" if khoa else ""), (pe.name, pe.bank_account), as_dict=True)
    if can_sao_ke and sum(flt(r.allocated_amount) for r in links) < flt(pe.paid_amount):
        frappe.throw("Khoản cọc %s chưa đối chiếu đủ tiền trên sao kê. Kế toán đối chiếu trước khi cấn." % pe.name)
    return pe, links


@frappe.whitelist()
def danh_sach(ncc):
    hs._kiem(hs.VAI_FIN, "xem cọc nhà cung cấp")
    ra = []
    doi_chieu = {}
    for r in frappe.get_list("Payment Entry", filters={"docstatus": 1,
            "payment_type": "Pay", "party_type": "Supplier", "party": ncc}, fields=["name", "posting_date"],
            order_by="posting_date, name", limit_page_length=0):
        try:
            pe, links = _phieu(r.name, ncc, can_sao_ke=False)
            rec, payments = _doi_chieu(pe, doi_chieu)
            con = sum(flt(p.get("amount")) for p in payments)
            if con <= 0:
                continue
        except frappe.ValidationError:
            continue
        ra.append({"name": pe.name, "ngay": str(pe.posting_date),
            "con_coc": con, "sao_ke": [x.name for x in links],
            "can_noi_sao_ke": sum(flt(x.allocated_amount) for x in links) < flt(pe.paid_amount)})
    return {"rows": ra}


@frappe.whitelist(methods=["POST"])
def can_coc(ncc, payment_entry, hoa_don, ma_lan):
    hs._kiem(hs.VAI_FIN, "cấn cọc nhà cung cấp")
    dong = frappe.parse_json(hoa_don)
    if not isinstance(dong, list) or not dong:
        frappe.throw("Chọn hóa đơn và số tiền cấn vào từng hóa đơn.")
    try:
        ke = gom(dong)
    except ValueError as exc:
        frappe.throw(str(exc))
    from vagabond.lan_nhan import doc_ma_lan
    ma_lan = doc_ma_lan(ma_lan)
    payload = {"ncc": ncc, "hoa_don": {k: str(v) for k, v in sorted(ke.items())}}
    # Khóa hóa đơn trước, sau đó PE; đọc nhật ký trước khi so dư nợ để
    # lần đã hoàn tất vẫn được nhận diện khi dư nợ/cọc đã về 0.
    for ten in sorted(ke):
        frappe.db.get_value("Purchase Invoice", ten, "name", for_update=True)
    pe_cu = frappe.get_doc("Payment Entry", payment_entry, for_update=True)
    pe_cu.check_permission("read")
    lich_su = json.loads(pe_cu.get("vgb_lan_can_coc") or "{}")
    if ma_lan in lich_su:
        cu = lich_su[ma_lan]
        if cu["payload"] != payload or pe_cu.docstatus != 1:
            frappe.throw("Mã lần cấn đã dùng với nội dung khác hoặc chứng từ đã hủy. Kiểm lại chứng từ trước khi thao tác tiếp.")
        return dict(cu["ket_qua"], da_lam_roi=1)
    try:
        # Cùng thứ tự khóa với các APP: hóa đơn trước, tiền cọc sau.
        hien_tai = kiem(dong)
        pe, links = _phieu(payment_entry, ncc, khoa=True)
        tong = sum(ke.values())
        _kiem_snapshot_pe(pe)
        rec, payments = _doi_chieu(pe)
        con_coc = sum(flt(p.get("amount")) for p in payments)
        if not ke or float(tong) > con_coc:
            frappe.throw("Khoản cọc không còn đủ tiền. Tải lại trước khi cấn; không bấm lặp để thử.")
        invoices = []
        for ten, tien in sorted(ke.items()):
            hd = frappe.get_doc("Purchase Invoice", ten)
            hd.check_permission("read")
            if flt(hd.outstanding_amount) != flt(hien_tai[ten].outstanding_amount):
                frappe.throw("Công nợ vừa thay đổi. Tải lại hóa đơn trước khi cấn cọc.")
            if hd.supplier != ncc or hd.company != pe.company or hd.credit_to != pe.paid_to or hd.currency != "VND":
                frappe.throw("Hóa đơn %s không khớp nhà cung cấp, công ty, tài khoản công nợ hoặc tiền tệ của cọc." % ten)
            match = [i.as_dict() for i in rec.invoices if i.invoice_type == "Purchase Invoice" and i.invoice_number == ten]
            if len(match) != 1:
                frappe.throw("Không tìm được dư nợ lõi của hóa đơn %s." % ten)
            match[0]["outstanding_amount"] = float(tien)
            invoices.extend(match)
        rec.allocate_entries({"payments": payments, "invoices": invoices})
    except frappe.QueryDeadlockError:
        raise
    except frappe.ValidationError as exc:
        # Chỉ phần tiền kiểm đọc dữ liệu/allocate trong bộ nhớ ở trên.
        # Chưa gọi reconcile và chưa ghi chứng từ: lưu kết quả từ chối để
        # retry sau mất phản hồi nhận cùng kết quả, rồi sửa một lần mới.
        ket_qua = {"ok": 0, "loi": str(exc), "payment_entry": payment_entry}
        lich_su[ma_lan] = {"payload": payload, "ket_qua": ket_qua}
        frappe.db.set_value("Payment Entry", payment_entry, "vgb_lan_can_coc", json.dumps(lich_su), update_modified=False)
        return ket_qua
    rec.reconcile()
    pe.reload()
    pe.add_comment("Comment", "Cấn cọc từ APP bởi %s: %s. Sao kê: %s." %
        (frappe.session.user, ", ".join("%s: %s đ" % (k, v) for k, v in ke.items()),
         ", ".join(x.name for x in links)))
    ket_qua = {"ok": 1, "payment_entry": pe.name, "da_can": float(tong), "con_coc": con_coc - float(tong)}
    lich_su[ma_lan] = {"payload": payload, "ket_qua": ket_qua}
    frappe.db.set_value("Payment Entry", pe.name, "vgb_lan_can_coc", json.dumps(lich_su), update_modified=False)
    return ket_qua


def chan_sua_lich_su(doc, method=None):
    cu = doc.get_doc_before_save()
    if (doc.get("vgb_lan_can_coc") or "") != ((cu.get("vgb_lan_can_coc") or "") if cu else ""):
        frappe.throw("Lịch sử lần cấn cọc do máy chủ ghi. Không sửa hoặc xóa trực tiếp.")


def _doi_chieu(pe, bo_nho=None):
    # ERPNext de591661: khoản ứng có thể còn ở reference Purchase Order,
    # dù PE.unallocated_amount=0. Đọc khả dụng từ PLE qua bộ đối chiếu lõi.
    khoa = (pe.company, pe.party, pe.paid_to)
    rec = bo_nho.get(khoa) if bo_nho is not None else None
    if rec is None:
        rec = frappe.new_doc("Payment Reconciliation")
        rec.company, rec.party_type, rec.party = pe.company, "Supplier", pe.party
        rec.receivable_payable_account = pe.paid_to
        # Hai gia tri mac dinh cua ERPNext deu la 50. Neu khong bo gioi han,
        # coc hoac hoa don thu 51 van con tren so nhung APP bao khong tim thay.
        rec.invoice_limit = 0
        rec.payment_limit = 0
        rec.get_unreconciled_entries()
        if bo_nho is not None:
            bo_nho[khoa] = rec
    payments = [p.as_dict() for p in rec.payments
                if p.reference_type == "Payment Entry" and p.reference_name == pe.name and flt(p.amount) > 0]
    return rec, payments


@frappe.whitelist()
def sao_ke_coc(ncc, payment_entry):
    hs._kiem(hs.VAI_FIN, "chọn sao kê cọc")
    pe, _ = _phieu(payment_entry, ncc, can_sao_ke=False)
    rows = frappe.get_list("Bank Transaction", filters={"docstatus": 1,
        "bank_account": pe.bank_account, "currency": "VND", "deposit": 0,
        "withdrawal": pe.paid_amount, "unallocated_amount": pe.paid_amount},
        fields=["name", "date", "description", "withdrawal"], order_by="date desc", limit_page_length=0)
    return {"rows": rows}


@frappe.whitelist(methods=["POST"])
def noi_sao_ke_coc(ncc, payment_entry, giao_dich):
    hs._kiem(hs.VAI_FIN, "nối sao kê cọc")
    pe, links = _phieu(payment_entry, ncc, khoa=True, can_sao_ke=False)
    g = frappe.get_doc("Bank Transaction", giao_dich, for_update=True)
    g.check_permission("read")
    if any(r.name != g.name and flt(r.allocated_amount) > 0 for r in links):
        frappe.throw("Phiếu cọc đã nối sao kê khác. Không nối cùng khoản chi hai lần.")
    if (g.docstatus != 1 or g.bank_account != pe.bank_account or g.currency != "VND"
            or flt(g.deposit) != 0 or flt(g.withdrawal) != flt(pe.paid_amount)):
        frappe.throw("Sao kê phải đúng tài khoản, tiền ra và tiền tệ của phiếu cọc.")
    from vagabond.doi_chieu_app import _chu_khac
    chu = _chu_khac(g, frappe._dict(name=pe.name))
    if chu and chu != pe.name:
        frappe.throw("Sao kê đã được %s sử dụng." % chu)
    if links:
        if len(links) == 1 and links[0].name == g.name and flt(links[0].allocated_amount) == flt(pe.paid_amount):
            return {"ok": 1, "giao_dich": g.name, "payment_entry": pe.name, "da_lam_roi": 1}
        frappe.throw("Liên kết sao kê cọc chưa khớp đủ tiền. Kế toán kiểm trong Đối chiếu ngân hàng.")
    for r in g.payment_entries:
        if r.payment_document != "Payment Entry" or r.payment_entry != pe.name:
            frappe.throw("Sao kê đã nối chứng từ khác, không dùng lại cho cọc.")
    if not g.payment_entries:
        if flt(g.unallocated_amount) != flt(pe.paid_amount):
            frappe.throw("Sao kê không còn đủ tiền chưa phân bổ.")
        g.add_payment_entries([{"payment_doctype": "Payment Entry", "payment_name": pe.name}])
        g.save(ignore_permissions=True)
    _phieu(pe.name, ncc)
    return {"ok": 1, "giao_dich": g.name, "payment_entry": pe.name}


def _kiem_snapshot_pe(pe):
    # Current read sau khóa không tự làm mới snapshot của các truy vấn lõi
    # trên MariaDB REPEATABLE READ. Nếu snapshot đã cũ thì dừng trước ghi.
    snap = frappe.get_doc("Payment Entry", pe.name)
    for k in ("docstatus", "party", "party_type", "company", "paid_from", "paid_to", "bank_account"):
        if snap.get(k) != pe.get(k):
            frappe.throw("Phiếu cọc vừa thay đổi. Tải lại trước khi cấn.")
    for k in ("paid_amount", "received_amount", "unallocated_amount"):
        if flt(snap.get(k)) != flt(pe.get(k)):
            frappe.throw("Số tiền cọc vừa thay đổi. Tải lại trước khi cấn.")
    rows = frappe.db.sql("""select name, reference_doctype, reference_name, allocated_amount
        from `tabPayment Entry Reference` where parent=%s for update""", (pe.name,), as_dict=True)
    def refs(ds):
        return sorted((r.name, r.reference_doctype or "", r.reference_name or "", flt(r.allocated_amount)) for r in ds)
    if refs(rows) != refs(snap.references):
        frappe.throw("Phân bổ cọc vừa thay đổi. Tải lại trước khi cấn.")


@frappe.whitelist()
def tra_truoc_xem(payment_entry):
    """Tình hình một phiếu trả trước đã ghi sổ, cho màn phiếu chi (v528).

    Anh Việt 25/09/2026: khoản chi trước, hoá đơn về sau thì trên phiếu phải
    có đủ ba việc: khớp sao kê, đính uỷ nhiệm chi, nối hoá đơn về (cấn trừ).
    Hàm này chỉ ĐỌC; ba việc ghi đi đúng ba cửa đã có: noi_sao_ke_coc,
    duyet_chi.dinh_unc_sau, can_coc.
    """
    hs._kiem(hs.VAI_FIN, "xem khoản trả trước")
    from vagabond.tra_truoc import neo_phieu
    from vagabond import tep_dinh_kem
    pe = frappe.get_doc("Payment Entry", payment_entry)
    pe.check_permission("read")
    # Neo đơn mua đọc cả dòng đã cấn và diễn giải (phiếu bị gỡ hoá đơn mất
    # dòng đơn mua, chị Dung 16/12/2026): xem tra_truoc.neo_phieu.
    neo = neo_phieu(pe) if pe.docstatus == 1 else None
    if not neo:
        return {"la_tra_truoc": 0}
    pe, links = _phieu(pe.name, pe.party, can_sao_ke=False)
    _rec, payments = _doi_chieu(pe)
    con_coc = sum(flt(p.get("amount")) for p in payments)
    don_mua = sorted(neo["don"])
    da_can = [{"hoa_don": r.reference_name, "tien": flt(r.allocated_amount)}
        for r in pe.references if r.reference_doctype == "Purchase Invoice"]
    loc = {"supplier": pe.party, "company": pe.company, "docstatus": 1, "outstanding_amount": [">", 0],
        "credit_to": pe.paid_to, "currency": "VND"}
    hd = frappe.get_list("Purchase Invoice", filters=loc,
        fields=["name", "bill_no", "bill_date", "posting_date", "grand_total", "outstanding_amount"],
        order_by="posting_date asc", limit_page_length=200)
    if hd:
        theo = {}
        for r in frappe.get_all("Purchase Invoice Item", filters={"parent": ["in", [x.name for x in hd]],
                "purchase_order": ["is", "set"]}, fields=["parent", "purchase_order"], limit_page_length=0):
            theo.setdefault(r.parent, set()).add(r.purchase_order)
        for x in hd:
            x["don_mua"] = sorted(theo.get(x.name) or ())
    nhap = frappe.get_list("Purchase Invoice", filters={"supplier": pe.party, "company": pe.company,
        "docstatus": 0, "vgb_huy": ["!=", 1]}, fields=["name", "bill_no", "grand_total"], limit_page_length=20)
    return {
        "la_tra_truoc": 1, "payment_entry": pe.name, "ncc": pe.party, "ten_ncc": pe.party_name or pe.party,
        "tien": flt(pe.paid_amount), "con_coc": con_coc, "don_mua": don_mua,
        "sao_ke": [x.name for x in links],
        "can_noi_sao_ke": 1 if sum(flt(x.allocated_amount) for x in links) < flt(pe.paid_amount) else 0,
        "so_unc": len(tep_dinh_kem.doc_ds(pe.get("vgb_chi_unc"))),
        "da_can": da_can,
        "hoa_don": [{"name": x["name"], "bill_no": x.get("bill_no") or "", "ngay": str(x.get("bill_date") or x.get("posting_date") or ""),
            "tong": flt(x.get("grand_total")), "con_no": flt(x.get("outstanding_amount")), "cung_don": x["cung_don"]}
            for x in xep_hoa_don_can(hd, don_mua)],
        "nhap": [{"name": x.name, "bill_no": x.bill_no or "", "tong": flt(x.grand_total)} for x in nhap],
    }



# ---------------------------------------------------------------- v830
# Gỡ hoá đơn đã nối (chị Dung 15/12/2026: nối nhầm hoá đơn vào phiếu
# APP-26-11-167 thay vì khoản trả trước ngày 05/11, app không có đường gỡ).
#
# Chỉ gỡ được đúng phần mà một lần cấn trên app (can_coc, ghi trong
# vgb_lan_can_coc) đã nối vào phiếu, và hoá đơn đó vẫn còn nằm trên phiếu.
# Phân bổ gốc của phiếu (phiếu trả công nợ lập kèm hoá đơn, phiếu của hồ sơ
# APP) không gỡ ở đây. Gỡ bằng Unreconcile Payment lõi qua
# tra_truoc_ncc.go_phan_bo: tiền đã chi và bút toán chi giữ nguyên, hoá đơn
# quay lại còn nợ, lịch sử giữ trên chứng từ Unreconcile Payment.

TIEN_TO_GO = "go:"
LY_DO_TOI_THIEU = 5


def hoa_don_go_duoc(lich_su, refs):
    """Hoá đơn gỡ được trên một phiếu chi. THUẦN.

    `lich_su`: dict đọc từ vgb_lan_can_coc. `refs`: dòng tham chiếu hiện có
    của phiếu. Trả [{"hoa_don", "tien"}], tiền là tổng đang phân bổ vào tờ đó.

    Codex 4940278316: Unreconcile lõi (go_phan_bo) gỡ TOÀN BỘ phân bổ của
    phiếu vào một tờ, nên chỉ cho gỡ khi phân bổ hiện tại đúng bằng phần mà
    các lần cấn trên app còn hiệu lực (cấn trừ đi các lần gỡ đã làm). Tờ gỡ
    rồi nối lại trên Desk (phần app còn 0) hoặc tờ vừa có phân bổ gốc vừa
    có phần cấn thêm trên app (hiện tại lớn hơn phần app) đều không gỡ ở đây.
    """
    con = {}
    for khoa, lan in (lich_su or {}).items():
        if not isinstance(lan, dict) or not (lan.get("ket_qua") or {}).get("ok"):
            continue
        if str(khoa).startswith(TIEN_TO_GO):
            kq = lan.get("ket_qua") or {}
            if kq.get("hoa_don"):
                con[kq["hoa_don"]] = con.get(kq["hoa_don"], 0.0) - flt(kq.get("tien"))
            continue
        for ten, tien in (((lan.get("payload") or {}).get("hoa_don") or {}).items()):
            con[ten] = con.get(ten, 0.0) + flt(tien)
    tien = {}
    for r in refs or []:
        if r.get("reference_doctype") != "Purchase Invoice":
            continue
        ten = r.get("reference_name")
        if ten and flt(r.get("allocated_amount")) > 0:
            tien[ten] = tien.get(ten, 0.0) + flt(r.get("allocated_amount"))
    return [{"hoa_don": k, "tien": v} for k, v in sorted(tien.items())
        if con.get(k, 0.0) > 0.5 and abs(v - con[k]) < 0.5]


def xem_truoc_go(tien, hd_con_no, pe_chua_phan_bo):
    """Số trước và sau khi gỡ, cho hộp xác nhận và lời ghi lịch sử. THUẦN.

    #793 (Gỡ cấn): kế toán phải thấy hoá đơn còn nợ bao nhiêu và phiếu chi
    còn bao nhiêu chưa phân bổ, trước và sau khi gỡ, rồi mới bấm."""
    t = round(flt(tien), 2)
    a, b = round(flt(hd_con_no), 2), round(flt(pe_chua_phan_bo), 2)
    return {"tien": t, "hd_truoc": a, "hd_sau": round(a + t, 2), "pe_truoc": b, "pe_sau": round(b + t, 2)}


def ly_do_khong_go(moc_khoa, ngay_pe, ngay_hd, cty_pe, cty_hd, ncc_pe, ncc_hd):
    """Câu báo vì sao không gỡ được tờ này ở app, rỗng là gỡ được. THUẦN.

    #793: Unreconcile Payment lõi không qua hook khoá sổ của app (chung_tu.KHOA_XOA
    không có nó), nên kiểm ngày khoá ở đây: phiếu hay hoá đơn nằm trong vùng đã
    khoá thì không gỡ. Khác công ty, khác nhà cung cấp thì dữ liệu đã lệch,
    không gỡ ở app."""
    if cty_hd and cty_pe and cty_hd != cty_pe:
        return "Hoá đơn thuộc công ty khác với phiếu chi. Kế toán xem lại trên Desk."
    if ncc_hd and ncc_pe and ncc_hd != ncc_pe:
        return "Hoá đơn của nhà cung cấp khác với phiếu chi. Kế toán xem lại trên Desk."
    if moc_khoa:
        for ten, ngay in (("Phiếu chi", ngay_pe), ("Hoá đơn", ngay_hd)):
            if ngay and str(ngay)[:10] <= str(moc_khoa)[:10]:
                return ("%s ngày %s nằm trong vùng sổ đã khoá đến %s. Kế toán trưởng mở khoá ở Cài đặt, "
                    "mục Khoá sổ, rồi gỡ lại." % (ten, _dmy(ngay), _dmy(moc_khoa)))
    return ""


def _dmy(v):
    s = str(v or "")[:10]
    return "%s/%s/%s" % (s[8:10], s[5:7], s[:4]) if len(s) == 10 else s


def kiem_ly_do_go(ly_do):
    """Lý do gỡ đã đủ chưa. THUẦN. Trả (được, lý do đã gọn, câu báo)."""
    ly_do = " ".join(str(ly_do or "").split())
    if len(ly_do) < LY_DO_TOI_THIEU:
        return False, ly_do, "Ghi lý do gỡ (ví dụ: nối nhầm, đúng ra nối vào phiếu trả trước ngày 05/11)."
    return True, ly_do, ""


def _lich_su(pe):
    try:
        return json.loads(pe.get("vgb_lan_can_coc") or "{}") or {}
    except ValueError:
        return {}


@frappe.whitelist()
def go_duoc(payment_entry):
    """Danh sách hoá đơn gỡ được trên phiếu, cho màn Duyệt phiếu chi. Chỉ đọc."""
    hs._kiem(hs.VAI_FIN, "xem hoá đơn đã nối")
    pe = frappe.get_doc("Payment Entry", payment_entry)
    pe.check_permission("read")
    if pe.docstatus != 1 or pe.payment_type != "Pay" or pe.party_type != "Supplier":
        return {"rows": []}
    rows = hoa_don_go_duoc(_lich_su(pe), [r.as_dict() for r in pe.references])
    moc = _moc_khoa()
    for r in rows:
        hd = _hd_go(r["hoa_don"])
        r["xem_truoc"] = xem_truoc_go(r["tien"], hd.get("outstanding_amount"), pe.unallocated_amount)
        r["khoa"] = ly_do_khong_go(moc, pe.posting_date, hd.get("posting_date"), pe.company,
            hd.get("company"), pe.party, hd.get("supplier"))
    return {"rows": rows}


def _moc_khoa():
    from vagabond import chung_tu
    return chung_tu.ngay_khoa()


def _hd_go(hoa_don):
    return frappe.db.get_value("Purchase Invoice", hoa_don,
        ["outstanding_amount", "posting_date", "company", "supplier"], as_dict=True) or {}


@frappe.whitelist(methods=["POST"])
def go_hoa_don_da_noi(payment_entry, hoa_don, ly_do, ma_lan):
    """Gỡ một hoá đơn đã nối nhầm khỏi phiếu chi. Chỉ kế toán, bắt buộc lý do."""
    hs._kiem(hs.VAI_FIN, "gỡ hoá đơn đã nối")
    from vagabond.lan_nhan import doc_ma_lan
    from vagabond.tra_truoc_ncc import go_phan_bo
    ma_lan = doc_ma_lan(ma_lan)
    duoc, ly_do, bao = kiem_ly_do_go(ly_do)
    if not duoc:
        frappe.throw(bao)
    hoa_don = (hoa_don or "").strip()
    payload = {"hoa_don": hoa_don, "ly_do": ly_do}
    # Cùng thứ tự khoá với can_coc: hoá đơn trước, phiếu sau.
    if hoa_don:
        frappe.db.get_value("Purchase Invoice", hoa_don, "name", for_update=True)
    pe = frappe.get_doc("Payment Entry", payment_entry, for_update=True)
    pe.check_permission("read")
    lich_su = _lich_su(pe)
    khoa = TIEN_TO_GO + ma_lan
    if khoa in lich_su:
        cu = lich_su[khoa]
        if cu.get("payload") != payload:
            frappe.throw("Mã lần gỡ đã dùng với nội dung khác. Tải lại phiếu rồi làm lại.")
        return dict(cu.get("ket_qua") or {}, da_lam_roi=1)
    if pe.docstatus != 1 or pe.payment_type != "Pay" or pe.party_type != "Supplier":
        frappe.throw("Chỉ gỡ được trên phiếu chi nhà cung cấp đã ghi sổ.")
    co = {x["hoa_don"]: x["tien"] for x in hoa_don_go_duoc(lich_su, [r.as_dict() for r in pe.references])}
    if hoa_don not in co:
        frappe.throw("Hoá đơn %s không do lần cấn trên app nối vào phiếu %s, hoặc đã gỡ rồi. Tải lại phiếu."
            % (hoa_don or "(trống)", pe.name))
    # #793: đọc hoá đơn SAU khoá (đã khoá tờ ở trên) rồi mới kiểm khoá sổ,
    # công ty, nhà cung cấp và tính số trước/sau.
    hd = _hd_go(hoa_don)
    khong = ly_do_khong_go(_moc_khoa(), pe.posting_date, hd.get("posting_date"), pe.company,
        hd.get("company"), pe.party, hd.get("supplier"))
    if khong:
        frappe.throw(khong, title="Chưa gỡ được")
    xt = xem_truoc_go(co[hoa_don], hd.get("outstanding_amount"), pe.unallocated_amount)
    u = go_phan_bo(pe.name, hoa_don)
    if not u:
        frappe.throw("Chưa gỡ được: phiếu %s không còn phân bổ vào hoá đơn %s. Tải lại phiếu." % (pe.name, hoa_don))
    d = lambda v: "{:,.0f}".format(flt(v)).replace(",", ".")  # noqa: E731
    pe.add_comment("Comment", ("Gỡ hoá đơn đã nối %s (%s đ) bởi %s. Lý do: %s. Chứng từ gỡ: %s. "
        "Hoá đơn còn nợ %s đ thành %s đ; phiếu chưa phân bổ %s đ thành %s đ.") %
        (hoa_don, d(co[hoa_don]), frappe.session.user, ly_do, u, d(xt["hd_truoc"]), d(xt["hd_sau"]),
            d(xt["pe_truoc"]), d(xt["pe_sau"])))
    ket_qua = {"ok": 1, "payment_entry": pe.name, "hoa_don": hoa_don, "tien": co[hoa_don], "go_phan_bo": u,
        "xem_truoc": xt}
    lich_su[khoa] = {"payload": payload, "ket_qua": ket_qua}
    frappe.db.set_value("Payment Entry", pe.name, "vgb_lan_can_coc", json.dumps(lich_su), update_modified=False)
    return ket_qua
