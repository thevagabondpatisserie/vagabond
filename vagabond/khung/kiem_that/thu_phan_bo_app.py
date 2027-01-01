"""Các đợt chi và cấn cọc trên lõi ERPNext thật."""
import frappe
from frappe.utils import today
from vagabond import ho_so_tt as hs, coc_app
from vagabond.khung.kiem_that.nen import ca, la, dung, _DA_TAO
from vagabond.khung.kiem_that.thu_ho_so_tt_v445 import _hoa_don_mua, _tk_ngan_hang, _unc_gia, _giao_dich_ngan_hang
from vagabond.khung.kiem_that.thu_doi_chieu_app_247 import _ghi


def _app(hd, tien, tt="Da duyet"):
    h = frappe.new_doc("Vagabond Ho So TT")
    h.ma, h.loai, h.ngay = hs._sinh_ma(), "NCC", today()
    h.tk_chi = _tk_ngan_hang(hd.company)
    h.nha_cung_cap, h.ten_ncc = hd.supplier, hd.supplier_name
    h.trang_thai, h.da_tam_ung = tt, 0
    h.append("dong", {"hoa_don": hd.name, "so_tien": tien,
        "tong_hd": hd.grand_total, "con_no": hd.outstanding_amount})
    h.insert(ignore_permissions=True)
    _DA_TAO.append((h.doctype, h.name))
    return h


def _chan(lam):
    try:
        lam()
    except frappe.ValidationError as exc:
        return str(exc)
    dung("phải chặn", False)


@ca("Payment Entry Desk/API: meta không còn bắt buộc và máy chủ tự điền tham chiếu")
def _tham_chieu_tien_that():
    from erpnext.accounts.doctype.payment_entry.payment_entry import get_payment_entry
    hd = _hoa_don_mua(10000000)
    ba = _tk_ngan_hang(hd.company)
    tk = frappe.db.get_value("Bank Account", ba, "account")
    meta = frappe.get_meta("Payment Entry")
    for o in ("reference_no", "reference_date"):
        df = meta.get_field(o)
        la(o + " không reqd", int(df.reqd or 0), 0)
        dung(o + " không mandatory_depends_on", not df.mandatory_depends_on)
    pe = get_payment_entry("Purchase Invoice", hd.name,
        party_amount=1000000, bank_account=tk)
    pe.bank_account = ba
    pe.reference_no, pe.reference_date = "", None
    pe.insert(ignore_permissions=True)
    _DA_TAO.append((pe.doctype, pe.name))
    pe.reload()
    la("máy chủ điền số", pe.reference_no, "CK-" + today().replace("-", ""))
    la("máy chủ điền ngày", str(pe.reference_date), today())


@ca("APP từng đợt: 10 triệu trả 3 rồi 7, lõi GL/BT và retry")
def _():
    hd = _hoa_don_mua(10000000)
    a = _app(hd, 3000000)
    b = _app(hd, 7000000)
    _chan(lambda: _app(hd, 1))
    for h, tien, no in ((a, 3000000, 7000000), (b, 7000000, 0)):
        _unc_gia(h)
        g = _giao_dich_ngan_hang(h.name, tien, hd.company)
        _ghi(h, g)
        hd.reload()
        la("dư nợ", float(hd.outstanding_amount), float(no))
        la("retry", hs.danh_dau_da_tra(h.name, gui_thu=0)["da_lam_roi"], 1)


@ca("APP từng đợt: nháp không giữ tiền, gửi duyệt phải kiểm lại")
def _():
    hd = _hoa_don_mua(10000000)
    a, b = _app(hd, 7000000, "Nhap"), _app(hd, 7000000, "Nhap")
    a.trang_thai = "Cho ke toan"
    a.save(ignore_permissions=True)
    b.trang_thai = "Cho ke toan"
    _chan(lambda: b.save(ignore_permissions=True))
    a.dong[0].so_tien = 9000000
    _chan(lambda: a.save(ignore_permissions=True))


@ca("APP cọc: cấn lõi giảm nợ, không thêm GL ngân hàng, retry không cấn đôi")
def _():
    hd, pe, g = _coc()
    truoc = frappe.db.count("GL Entry", {"voucher_type": "Payment Entry", "voucher_no": pe.name})
    args = dict(ncc=hd.supplier, payment_entry=pe.name,
        hoa_don=[{"hoa_don": hd.name, "so_tien": 2000000}], ma_lan="thu-coc-app-247-0001")
    coc_app.can_coc(**args)
    hd.reload()
    la("nợ sau cấn", float(hd.outstanding_amount), 8000000.0)
    la("retry", coc_app.can_coc(**args)["da_lam_roi"], 1)
    hd.reload()
    la("không cấn hai lần", float(hd.outstanding_amount), 8000000.0)
    la("không thêm GL", frappe.db.count("GL Entry", {"voucher_type": "Payment Entry", "voucher_no": pe.name}), truoc)
    args["hoa_don"][0]["so_tien"] = 1000000
    _chan(lambda: coc_app.can_coc(**args))


def _coc(theo_po=False, dien_giai=False):
    from erpnext.accounts.doctype.payment_entry.payment_entry import get_payment_entry
    hd = _hoa_don_mua(10000000)
    ba = _tk_ngan_hang(hd.company)
    tk = frappe.db.get_value("Bank Account", ba, "account")
    dt, ten = "Purchase Invoice", hd.name
    if theo_po:
        po = frappe.get_doc({"doctype": "Purchase Order", "supplier": hd.supplier,
            "company": hd.company, "transaction_date": today(), "schedule_date": today(),
            "currency": "VND", "conversion_rate": 1, "items": [{"item_code": hd.items[0].item_code,
            "qty": 1, "rate": 10000000, "schedule_date": today(), "uom": hd.items[0].uom}]})
        po.insert(ignore_permissions=True)
        _DA_TAO.append((po.doctype, po.name))
        po.submit()
        dt, ten = "Purchase Order", po.name
    pe = get_payment_entry(dt, ten, party_amount=3000000, bank_account=tk)
    if not theo_po:
        pe.set("references", [])
    pe.bank_account = ba
    pe.reference_no, pe.reference_date = "COC-APP-THU", today()
    if theo_po and dien_giai:
        # Đúng câu diễn giải màn Trả trước NCC ghi (tra_truoc._ghi_chu).
        from vagabond import tra_truoc
        tra_truoc._ghi_chu(pe, po, 3000000, "Tiền gửi ngân hàng (ca kiểm)", "Uỷ nhiệm chi", "")
    pe.insert(ignore_permissions=True)
    _DA_TAO.append((pe.doctype, pe.name))
    f = frappe.get_doc({"doctype": "File", "file_name": "UNC-coc-thu.txt",
        "content": "UNC thu tren bench", "is_private": 1,
        "attached_to_doctype": "Payment Entry", "attached_to_name": pe.name})
    f.insert(ignore_permissions=True)
    _DA_TAO.append((f.doctype, f.name))
    g = _giao_dich_ngan_hang(pe.name, 3000000, hd.company)
    if theo_po:
        # Phiếu neo Purchase Order đi qua hàng rào duyệt chi (duyet_chi), mà
        # hàng rào đó đọc ô `workflow_state`. Ô này do Workflow của Frappe
        # sinh ra trên site thật; bench không dựng Workflow nên Payment Entry
        # KHÔNG có cột đó, và bản trước ngã ở đây với lỗi MariaDB 1054.
        #
        # KHÔNG dựng cột trong lúc chạy: thêm cột là DDL, MariaDB tự commit,
        # điểm lưu hoàn nguyên của bộ kiểm sẽ vỡ. Ca này kiểm CẤN CỌC neo PO,
        # không kiểm chữ ký duyệt chi (chữ ký đã có ca riêng của duyet_chi),
        # nên nền được dựng bằng đúng cờ mà chính hàng rào công nhận.
        pe.vgb_chi_unc = frappe.as_json([f.file_url])
        pe.save(ignore_permissions=True)
        pe.flags.vgb_da_soat_duyet_chi = 1
        pe.submit()
        pe.reload()
    else:
        pe.submit()
    coc_app.noi_sao_ke_coc(hd.supplier, pe.name, g.name)
    coc_app.noi_sao_ke_coc(hd.supplier, pe.name, g.name)
    g.reload()
    la("sao kê chỉ một liên kết", len(g.payment_entries), 1)
    return hd, pe, g


@ca("APP cọc neo PO: số chưa phân bổ 0 vẫn cấn được và trả phần còn lại")
def _():
    hd, pe, g = _coc(theo_po=True)
    la("PE chưa phân bổ bằng 0", float(pe.unallocated_amount), 0.0)
    ds = coc_app.danh_sach(hd.supplier)
    dung("cọc PO có trong danh sách", any(x["name"] == pe.name for x in ds["rows"]))
    # Codex #821: Dự chi đọc cùng nguồn đối chiếu lõi, nên thấy cả cọc neo đơn mua.
    from vagabond import du_chi
    dung("Dự chi báo cọc neo đơn mua còn cấn được",
        pe.name in (du_chi.tra_truoc_chua_noi([hd.supplier]).get(hd.supplier) or {}).get("phieu", []))
    kq = coc_app.can_coc(hd.supplier, pe.name,
        [{"hoa_don": hd.name, "so_tien": 3000000}], "coc-po-247-0001")
    la("cấn được", kq["ok"], 1)
    dung("cấn hết thì Dự chi thôi báo phiếu này",
        pe.name not in (du_chi.tra_truoc_chua_noi([hd.supplier]).get(hd.supplier) or {}).get("phieu", []))
    hd.reload()
    la("còn nợ 7 triệu", float(hd.outstanding_amount), 7000000.0)
    h = _app(hd, 7000000)
    _unc_gia(h)
    g2 = _giao_dich_ngan_hang(h.name, 7000000, hd.company)
    _ghi(h, g2)
    hd.reload()
    la("hết nợ", float(hd.outstanding_amount), 0.0)


@ca("v823 trả trước NCC đã cấn hết vào hoá đơn vẫn nhận ra đơn mua gốc (chị Dung 15/12)")
def _():
    # ERPNext v16 cấn trừ khoản ứng trước bằng cách xoá dòng trỏ đơn mua và
    # thêm dòng trỏ hoá đơn mua mang dấu advance_voucher_*. Màn Hồ sơ thanh
    # toán (tra_truoc.gom_phieu) phải đọc được dấu đó, không thì phiếu biến
    # mất. Ca đọc lại bảng tham chiếu THẬT sau khi cấn, chỉ của phiếu ca dựng.
    from vagabond import tra_truoc as tt
    hd, pe, g = _coc(theo_po=True)
    po = [r.reference_name for r in pe.references if r.reference_doctype == "Purchase Order"]
    la("trước khi cấn phiếu trỏ đúng một đơn mua", len(po), 1)
    kq = coc_app.can_coc(hd.supplier, pe.name,
        [{"hoa_don": hd.name, "so_tien": 3000000}], "coc-po-823-0001")
    la("cấn được", kq["ok"], 1)
    dong = frappe.get_all("Payment Entry Reference",
        filters={"parent": pe.name},
        fields=["parent", "reference_doctype", "reference_name",
            "advance_voucher_type", "advance_voucher_no"],
        order_by="idx asc")
    la("cấn hết thì không còn dòng trỏ thẳng đơn mua",
        [d.reference_name for d in dong if d.reference_doctype == "Purchase Order"], [])
    neo = tt.neo_don_mua(dong)
    la("vẫn nhận ra đơn mua gốc và hoá đơn đã cấn",
        neo.get(pe.name), {"don": po, "hd": [hd.name]})


@ca("v830 gỡ hoá đơn đã nối nhầm: hoá đơn về còn nợ, phiếu chi không đổi tiền và sổ cái, bấm lại không gỡ hai lần")
def _():
    # Chị Dung 15/12: nối nhầm hoá đơn vào phiếu chi, cần gỡ ra để nối đúng
    # phiếu. Chỉ chứng từ ca dựng; Unreconcile Payment lõi chạy thật.
    from vagabond.khung.kiem_that.nen import so_cai_cua
    hd, pe, g = _coc()
    kq = coc_app.can_coc(hd.supplier, pe.name,
        [{"hoa_don": hd.name, "so_tien": 3000000}], "coc-830-noi-0001")
    la("nối được", kq["ok"], 1)
    hd.reload()
    no_sau_noi = float(hd.outstanding_amount)
    gl_truoc = sorted((x["account"], float(x["debit"]), float(x["credit"]))
        for x in so_cai_cua(frappe.get_doc("Payment Entry", pe.name)))
    ds = coc_app.go_duoc(pe.name)["rows"]
    la("màn thấy đúng tờ gỡ được", [(x["hoa_don"], x["tien"]) for x in ds], [(hd.name, 3000000.0)])
    # #793: số trước/sau đọc từ chứng từ thật, sổ chưa khoá nên không có lý do chặn.
    xt = {"tien": 3000000.0, "hd_truoc": no_sau_noi, "hd_sau": no_sau_noi + 3000000.0, "pe_truoc": 0.0, "pe_sau": 3000000.0}
    la("số trước và sau khi gỡ", ds[0]["xem_truoc"], xt)
    la("sổ chưa khoá thì gỡ được", ds[0]["khoa"], "")
    from vagabond import du_chi
    la("trước khi gỡ Dự chi không báo phiếu này", pe.name in (du_chi.tra_truoc_chua_noi([hd.supplier]).get(hd.supplier) or {}).get("phieu", []), False)
    kq = coc_app.go_hoa_don_da_noi(pe.name, hd.name, "noi nham phieu, ca kiem", "go-830-ca-0001")
    la("gỡ được", (kq["ok"], kq["hoa_don"], kq["tien"]), (1, hd.name, 3000000.0))
    la("kết quả mang số trước/sau", kq["xem_truoc"], xt)
    tt = du_chi.tra_truoc_chua_noi([hd.supplier]).get(hd.supplier) or {}
    dung("gỡ xong Dự chi báo phiếu còn tiền chưa nối", pe.name in tt.get("phieu", []) and tt.get("tien", 0) >= 3000000.0)
    _DA_TAO.append(("Unreconcile Payment", kq["go_phan_bo"]))
    hd.reload()
    la("hoá đơn quay lại còn nợ thêm đúng số đã gỡ", float(hd.outstanding_amount), no_sau_noi + 3000000.0)
    p = frappe.get_doc("Payment Entry", pe.name)
    la("phiếu chi vẫn ghi sổ", p.docstatus, 1)
    la("phiếu chi trở lại chưa phân bổ đủ tiền", float(p.unallocated_amount), 3000000.0)
    la("phiếu không còn trỏ tờ đã gỡ", [r.reference_name for r in p.references
        if r.reference_doctype == "Purchase Invoice" and float(r.allocated_amount) > 0], [])
    gl_sau = sorted((x["account"], float(x["debit"]), float(x["credit"])) for x in so_cai_cua(p))
    la("sổ cái phiếu chi không đổi", gl_sau, gl_truoc)
    la("màn hết tờ gỡ được", coc_app.go_duoc(pe.name)["rows"], [])
    kq2 = coc_app.go_hoa_don_da_noi(pe.name, hd.name, "noi nham phieu, ca kiem", "go-830-ca-0001")
    la("bấm lại trả kết quả cũ, không gỡ lần hai", (kq2.get("da_lam_roi"), kq2["go_phan_bo"]), (1, kq["go_phan_bo"]))
    la("chỉ một chứng từ gỡ", frappe.db.count("Unreconcile Payment", {"voucher_no": pe.name, "docstatus": 1}), 1)
    _chan(lambda: coc_app.go_hoa_don_da_noi(pe.name, hd.name, "noi nham lan nua", "go-830-ca-0002"))
    # Codex 4940278316: nối lại tờ đó bằng Payment Reconciliation lõi (như trên
    # Desk, không qua app): phần đó không phải lần cấn trên app, không gỡ được.
    rec, payments = coc_app._doi_chieu(frappe.get_doc("Payment Entry", pe.name))
    hd.reload()
    match = [i.as_dict() for i in rec.invoices if i.invoice_type == "Purchase Invoice" and i.invoice_number == hd.name]
    la("Desk thấy tờ vừa gỡ", len(match), 1)
    match[0]["outstanding_amount"] = 3000000.0
    rec.allocate_entries({"payments": payments, "invoices": match})
    rec.reconcile()
    p = frappe.get_doc("Payment Entry", pe.name)
    la("nối lại trên Desk đủ 3 triệu", sum(float(r.allocated_amount) for r in p.references
        if r.reference_doctype == "Purchase Invoice" and r.reference_name == hd.name), 3000000.0)
    la("nối lại trên Desk thì app không cho gỡ", coc_app.go_duoc(pe.name)["rows"], [])
    _chan(lambda: coc_app.go_hoa_don_da_noi(pe.name, hd.name, "noi nham lan ba", "go-830-ca-0003"))


@ca("v830 phiếu trả trước bị gỡ hết hoá đơn vẫn là phiếu trả trước, nối lại được (chị Dung 16/12)")
def _():
    # Chị Dung 16/12 (APP-261210-000219): gỡ hoá đơn khỏi phiếu trả trước thì
    # phiếu mất khỏi Hồ sơ thanh toán. ERPNext v16 gỡ phân bổ chỉ trả lại dòng
    # đơn mua khi có payment_request, nên phiếu mất neo. App nhận lại theo diễn
    # giải. Chỉ chứng từ ca dựng; Unreconcile Payment lõi chạy thật.
    from vagabond import tra_truoc as tt
    hd, pe, g = _coc(theo_po=True, dien_giai=True)
    po = [r.reference_name for r in pe.references if r.reference_doctype == "Purchase Order"]
    la("diễn giải mang đúng đơn mua",
        tt.don_mua_dien_giai(frappe.db.get_value("Payment Entry", pe.name, "remarks")), po[0])
    kq = coc_app.can_coc(hd.supplier, pe.name,
        [{"hoa_don": hd.name, "so_tien": 3000000}], "coc-po-830-dg-0001")
    la("cấn được", kq["ok"], 1)
    kq = coc_app.go_hoa_don_da_noi(pe.name, hd.name, "noi nham phieu, ca kiem", "go-830-dg-0001")
    la("gỡ được", kq["ok"], 1)
    _DA_TAO.append(("Unreconcile Payment", kq["go_phan_bo"]))
    p = frappe.get_doc("Payment Entry", pe.name)
    la("ERPNext gỡ xong không trả lại dòng đơn mua (đúng lỗi chị Dung gặp)",
        [r.reference_name for r in p.references if r.reference_doctype == "Purchase Order"], [])
    la("neo theo dòng tham chiếu đã mất", tt.neo_don_mua([dict(parent=p.name,
        reference_doctype=r.reference_doctype, reference_name=r.reference_name,
        advance_voucher_type=r.get("advance_voucher_type"), advance_voucher_no=r.get("advance_voucher_no"))
        for r in p.references]), {})
    la("vẫn nhận ra phiếu trả trước theo diễn giải", tt.neo_phieu(p), {"don": po, "hd": [], "du_phong": 1})
    x = coc_app.tra_truoc_xem(pe.name)
    la("màn phiếu chi vẫn có khối trả trước, đủ tiền chưa cấn",
        (x["la_tra_truoc"], x["don_mua"], x["con_coc"]), (1, po, 3000000.0))
    dung("hoá đơn vừa gỡ có trong danh sách nối lại", hd.name in [h["name"] for h in x["hoa_don"]])
    kq = coc_app.can_coc(hd.supplier, pe.name,
        [{"hoa_don": hd.name, "so_tien": 3000000}], "coc-po-830-dg-0002")
    la("nối lại được", kq["ok"], 1)
    p.reload()
    n = tt.neo_phieu(p)
    la("nối lại xong vẫn nhận đơn mua gốc và hoá đơn", (n["don"], n["hd"]), (po, [hd.name]))


@ca("v837 chuỗi duyệt phiếu chi đọc vết Workflow thật và tên người, chỉ phiếu ca dựng")
def _():
    from vagabond import duyet_chi
    hd, pe, g = _coc()
    c = frappe.get_doc({"doctype": "Comment", "comment_type": "Workflow", "reference_doctype": "Payment Entry",
        "reference_name": pe.name, "content": duyet_chi.TT_CHO_GD})
    c.insert(ignore_permissions=True)
    _DA_TAO.append((c.doctype, c.name))
    ra = duyet_chi.chuoi_duyet(pe.name)["buoc"]
    la("bốn bước theo thứ tự", [x["ma"] for x in ra], ["lap", "fin", "gd", "chi"])
    la("kế toán đã kiểm, giám đốc chưa", (ra[1]["xong"], ra[2]["xong"]), (1, 0))
    dung("tên người là tên đầy đủ, không rỗng", bool(ra[1]["ai"]))
    la("phiếu đã ghi sổ thì bước chuyển tiền xong", ra[3]["xong"], 1)


@ca("v837 thêm chứng từ vào phiếu chi đã ghi sổ: buộc tệp, không đổi bút toán, bấm lại không buộc hai lần")
def _():
    from vagabond import duyet_chi
    from vagabond.khung.kiem_that.nen import so_cai_cua
    hd, pe, g = _coc()
    gl = sorted((x["account"], float(x["debit"]), float(x["credit"])) for x in so_cai_cua(frappe.get_doc("Payment Entry", pe.name)))
    f = frappe.get_doc({"doctype": "File", "file_name": "hoa-don-gia-837.txt", "content": "hoa don gia", "is_private": 1})
    f.insert(ignore_permissions=True)
    _DA_TAO.append((f.doctype, f.name))
    kq = duyet_chi.them_chung_tu(pe.name, frappe.as_json([f.file_url]))
    la("thêm được một tệp", (kq["ok"], kq["so_tep"]), (1, 1))
    la("tệp thuộc đúng phiếu", frappe.db.get_value("File", f.name, ["attached_to_doctype", "attached_to_name"]),
        ("Payment Entry", pe.name))
    kq2 = duyet_chi.them_chung_tu(pe.name, frappe.as_json([f.file_url]))
    la("bấm lại không sinh bản sao", (kq2["so_tep"], frappe.db.count("File", {"file_url": f.file_url})), (1, 1))
    p = frappe.get_doc("Payment Entry", pe.name)
    la("phiếu vẫn ghi sổ, sổ cái không đổi", (p.docstatus, sorted((x["account"], float(x["debit"]), float(x["credit"])) for x in so_cai_cua(p))), (1, gl))


@ca("APP cọc: bộ đối chiếu lõi không cắt mất hóa đơn thứ 51")
def _():
    dau, pe, g = _coc()
    hoa_don = [dau]
    for _i in range(50):
        hoa_don.append(_hoa_don_mua(1000, dau.supplier))
    rec, _payments = coc_app._doi_chieu(pe)
    thay = {r.invoice_number for r in rec.invoices
        if r.invoice_type == "Purchase Invoice"}
    dung("thấy đủ cả 51 hóa đơn vừa dựng", all(h.name in thay for h in hoa_don))
    # Đối chứng ngay bằng lõi có trần cũ, không đoán thứ tự theo tên/ngày.
    rec.invoice_limit = 50
    rec.get_unreconciled_entries()
    bi_cat = {r.invoice_number for r in rec.invoices}
    ngoai_tran = [h for h in hoa_don if h.name not in bi_cat]
    dung("trần cũ thực sự bỏ ít nhất một hóa đơn", bool(ngoai_tran))
    dich = ngoai_tran[0]
    no_truoc = float(dich.outstanding_amount)
    kq = coc_app.can_coc(dau.supplier, pe.name,
        [{"hoa_don": dich.name, "so_tien": 1000}], "coc-ngoai-50-247-0001")
    la("cấn thật ngoài trần", kq["ok"], 1)
    dich.reload()
    pe.reload()
    la("nợ giảm đúng", float(dich.outstanding_amount), no_truoc - 1000)
    la("cọc giảm đúng", float(pe.unallocated_amount), 2999000.0)


@ca("APP cọc: từ chối số đã bị APP khác giữ, retry cùng kết quả")
def _():
    hd, pe, g = _coc()
    _app(hd, 9000000)
    args = dict(ncc=hd.supplier, payment_entry=pe.name,
        hoa_don=[{"hoa_don": hd.name, "so_tien": 2000000}], ma_lan="coc-bi-giu-247-0001")
    kq = coc_app.can_coc(**args)
    la("từ chối", kq["ok"], 0)
    la("retry từ chối", coc_app.can_coc(**args)["ok"], 0)
    pe.reload(); hd.reload()
    la("cọc nguyên", float(pe.unallocated_amount), 3000000.0)
    la("nợ nguyên", float(hd.outstanding_amount), 10000000.0)


@ca("APP cửa tạo trên app: số 0/âm không thành toàn bộ hóa đơn, 3 triệu giữ đúng")
def _():
    hd = _hoa_don_mua(10000000)
    for tien in (0, -1, "NaN", "Infinity", "abc"):
        _chan(lambda: hs.tao(ncc=hd.supplier, hoa_don=[{"hoa_don": hd.name, "so_tien": tien}]))
    kq = hs.tao(ncc=hd.supplier, hoa_don=[{"hoa_don": hd.name, "so_tien": 3000000}])
    h = frappe.get_doc("Vagabond Ho So TT", kq["ma"])
    _DA_TAO.append((h.doctype, h.name))
    la("3 triệu trên dòng", float(h.dong[0].so_tien), 3000000.0)
    la("3 triệu trên tổng", float(h.tong_tien), 3000000.0)
    la("nháp", h.trang_thai, "Nhap")


@ca("APP Document: đổi NCC sau lập mới và đổi phân bổ sau duyệt bị chặn")
def _():
    hd = _hoa_don_mua(10000000)
    h = _app(hd, 3000000)
    h.dong[0].so_tien = 4000000
    _chan(lambda: h.save(ignore_permissions=True))
    h.reload()
    la("số đã duyệt còn nguyên", float(h.dong[0].so_tien), 3000000.0)
    other = frappe.copy_doc(frappe.get_doc("Supplier", hd.supplier))
    other.supplier_name = "Thử APP NCC khác " + frappe.generate_hash(length=8)
    other.insert(ignore_permissions=True)
    _DA_TAO.append((other.doctype, other.name))
    moi = frappe.copy_doc(h)
    moi.ma, moi.trang_thai, moi.nha_cung_cap = hs._sinh_ma(), "Nhap", other.name
    cau = _chan(lambda: moi.insert(ignore_permissions=True))
    dung("chặn đúng sai NCC", "không thuộc nhà cung cấp" in cau)


@ca("APP bản in: có số gốc, đã giảm nợ, đợt chi và lịch sử lõi")
def _():
    hd, pe, g = _coc()
    kq = coc_app.can_coc(hd.supplier, pe.name,
        [{"hoa_don": hd.name, "so_tien": 3000000}], "coc-in-247-0001")
    la("cấn trước", kq["ok"], 1)
    hd.reload()
    h = _app(hd, 4000000)
    html = hs._to_app_html(h.name)
    import re
    chu = " ".join(re.sub(r"<[^>]+>", "", html).split())
    dung("gốc10 triệu", "Gốc: %s đ" % hs._tien(10000000) in chu)
    dung("đã giảm nợ3 triệu", "Đã giảm nợ trước: " + hs._tien(3000000) in chu)
    dung("đợt này4 triệu", "Chi đợt này: " + hs._tien(4000000) in chu)
    dung("còn nợ lúc in7 triệu", "Còn nợ lúc in: " + hs._tien(7000000) in chu)
    dung("dẫn đúng PE cọc", pe.name in html)


@ca("APP cọc: lỗi sau reconcile phải thoát ra, HTTP rollback và retry không cấn đôi")
def _():
    from unittest.mock import patch
    from erpnext.accounts.doctype.payment_reconciliation.payment_reconciliation import PaymentReconciliation
    hd, pe, g = _coc()
    args = dict(ncc=hd.supplier, payment_entry=pe.name,
        hoa_don=[{"hoa_don": hd.name, "so_tien": 2000000}], ma_lan="coc-rollback-247-0001")
    goc = PaymentReconciliation.reconcile
    def hong_sau_ghi(rec):
        goc(rec)
        raise RuntimeError("Lỗi thử sau reconcile")
    frappe.db.savepoint("coc_http_rollback")
    try:
        with patch.object(PaymentReconciliation, "reconcile", hong_sau_ghi):
            coc_app.can_coc(**args)
    except RuntimeError as exc:
        la("lỗi tới biên request", str(exc), "Lỗi thử sau reconcile")
        # Giống biên POST của Frappe: lỗi không bị endpoint nuốt thành ok0.
        frappe.db.rollback(save_point="coc_http_rollback")
    else:
        dung("endpoint không được nuốt lỗi sau ghi", False)
    pe.reload(); hd.reload()
    la("nợ nguyên sau rollback", float(hd.outstanding_amount), 10000000.0)
    la("cọc nguyên sau rollback", float(pe.unallocated_amount), 3000000.0)
    dung("chưa ghi lần thành công", "coc-rollback-247-0001" not in (pe.get("vgb_lan_can_coc") or ""))
    la("retry thành công", coc_app.can_coc(**args)["ok"], 1)
    la("lặp chỉ trả kết quả cũ", coc_app.can_coc(**args)["da_lam_roi"], 1)
    hd.reload()
    la("chỉ giảm một lần", float(hd.outstanding_amount), 8000000.0)
