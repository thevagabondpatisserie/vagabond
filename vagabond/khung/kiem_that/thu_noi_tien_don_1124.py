"""v1128 ca TÍCH HỢP: nối tiền chuyển khoản không mang mã vào đơn ERP (anh Việt 27/12/2026, #1102).

  1. Khoản không mã, đúng số, đúng một đơn: đơn được ghi tiền một lần dù quét lại; dòng sao kê báo đã có chủ với mọi
     chứng từ khác; gỡ thì đơn còn thu lại, máy không nối lại.
  2. Không được nối: hai đơn cùng số, đơn chọn tiền mặt, tiền mới về, chứng từ khác đang chờ cùng số, khoản đã có chủ,
     khoản vào tài khoản khác.
  3. H10.5: trước khi nối thì cửa ghi sổ chặn; nối xong hoá đơn ghi sổ qua đúng cửa cũ, sổ cái cân, phải thu đúng tổng
     đơn, tiền vào đúng một tài khoản ngân hàng.

Dữ liệu giả, cách ly (H8 loại 15): đơn, tài khoản, dòng sao kê của ca; lượt quét chỉ nhận danh sách của ca. Không commit."""

from contextlib import ExitStack, contextmanager
from unittest.mock import patch

import frappe
from frappe.utils import add_to_date, flt, now_datetime, today

from vagabond import cua_don as C
from vagabond import doi_soat_sepay as dss
from vagabond import don_erp as E
from vagabond import hop_thu_don as D
from vagabond import noi_tien_don as N
from vagabond import thanh_toan_nhieu as ttn
from vagabond import thanh_toan_web as tw
from vagabond.khung.kiem_that import nen
from vagabond.khung.kiem_that.nen import ca, dung, khong_nem, la
from vagabond.khung.kiem_that.thu_don_chat_erp_747 import _khach, _mau_thue, _sao_ke
from vagabond.khung.kiem_that.thu_ho_so_tt_v445 import _tk_ngan_hang
from vagabond.khung.kiem_that.thu_sepay_mb_247 import _tai_khoan_cong_ty_moi
from vagabond.khung.kiem_that.thu_so_don_erp_965 import _banh, _canh, _len, _p, _sales_moi, _so_sach, nem

TK = {"bank": "MB", "stk": "VQRQKIEM1124", "ten": "TIEM KIEM 1124", "rieng": 0}
ND = "QKIEM1124  VAGABOND1 1  KHACH GIA chuyen tien"


@contextmanager
def _nen():
	with _canh(), ExitStack() as st:
		st.enter_context(patch("vagabond.tai_khoan.tk_cho", lambda *a, **k: dict(TK)))
		st.enter_context(patch.object(frappe.db, "rollback", lambda *a, **k: None))
		yield _tai_khoan_cong_ty_moi(_tk_ngan_hang(nen.cong_ty())).name


def _don(ma, **k):
	d = _len(_p(ma, sl=1, phi_giao=0, giam=0, **k))["ma"]
	_lui(C.DT, d, 60)
	return d


def _lui(dt, ten, phut):
	frappe.db.set_value(dt, ten, "creation", add_to_date(now_datetime(), minutes=-phut), update_modified=False)


def _ve(ba, tien, nd=ND, phut=20):
	g = _sao_ke(ba, tien, nd).name
	_lui(N.BT, g, phut)
	frappe.db.set_value(N.BT, g, "vgb_gio_gd", frappe.db.get_value(N.BT, g, "creation"), update_modified=False)
	return g


def _quet(don, gd):
	return khong_nem("quét nối", lambda: N.quet(don, gd))


@ca("v1128 khoản không mang mã tự vào đúng đơn một lần, có vết; dòng sao kê báo đã có chủ; trang QR đóng; gỡ thì đơn còn thu lại và máy không nối lại; không chứng từ")
def _noi():
	ma = _banh(123457)
	with _nen() as ba:
		a = _don(ma)
		yc = frappe.get_doc({"doctype": "Vagabond Yeu Cau TT", "ma_don": a, "ma_bam": frappe.generate_hash(length=16), "so_tien": 123457, "tinh_trang": "Cho thanh toan"}).insert(ignore_permissions=True)
		g = _ve(ba, 123457)
		la("chưa nối: chưa có chủ", dss.chu_cua_giao_dich([g]), {})
		la("nối, quét lại không nối nữa", (_quet([a], [g]), _quet([a], [g])), (1, 0))
		khong_nem("lượt dò theo mã chạy sau", lambda: C.quet_tien([a]))
		x = E.mo(a)["don"]
		la("đơn đủ tiền, một khoản", (x["tien"]["da_tra"], x["tien"]["con"], [(n["gd"], n["tien"]) for n in x["noi"]]), (123457, 0, [(g, 123457)]))
		la("trang QR", frappe.db.get_value("Vagabond Yeu Cau TT", yc.name, "tinh_trang"), "Da thanh toan")
		tc = frappe.db.get_value(N.BT, g, "reference_number")
		la("chủ, hỏi bằng tên, bằng số tham chiếu, trong khoá", (dss.chu_cua_giao_dich([g]), dss.chu_cua_giao_dich([tc]), dss.chu_cua_giao_dich([g], khoa=True)),
			({g: "đơn " + a}, {tc: "đơn " + a}, {g: "đơn " + a}))
		dung("có vết", "Máy nối khoản" in " ".join(frappe.get_all("Comment", filters={"reference_doctype": C.DT, "reference_name": a}, pluck="content")))
		nem("gỡ khoản không phải của đơn", lambda: N.go(a, "KHONG-CO-1124"))
		y = khong_nem("gỡ", lambda: N.go(a, g))
		la("trang QR mở lại", frappe.db.get_value("Vagabond Yeu Cau TT", yc.name, "tinh_trang"), "Cho thanh toan")
		la("còn thu lại", (y["tien"]["da_tra"], y["tien"]["con"], y["noi"]), (0, 123457, []))
		la("không tự nối lại", (_quet([a], [g]), C.doc(a)["prepaid"], dss.chu_cua_giao_dich([g])), (0, 0, {}))
		khong_nem("dò theo mã cũng không", lambda: C.quet_tien([a]))
		la("vẫn chưa trả", C.doc(a)["prepaid"], 0)
		la("không chứng từ", _so_sach(a), (0, 0, 0))


@ca("v1128 KHÔNG được nối: hai đơn cùng số, đơn chọn tiền mặt, tiền vừa về, nội dung có mã khác, tài khoản khác, chứng từ khác chờ cùng số, khoản đã có chủ")
def _khong():
	ma, m2, m3 = _banh(123461), _banh(123463), _banh(123467)
	with _nen() as ba:
		a, b = _don(ma), _don(ma)
		la("hai đơn cùng số", _quet([a, b], [_ve(ba, 123461)]), 0)
		la("tiền mặt", _quet([_don(m2, thanh_toan="tien_mat")], [_ve(ba, 123463)]), 0)
		c = _don(m3)
		la("tiền vừa về chưa tới 10 phút", _quet([c], [_ve(ba, 123467, phut=3)]), 0)
		la("nội dung có mã bill", _quet([c], [_ve(ba, 123467, "QKIEM1124 VGBAC345")]), 0)
		la("vào tài khoản khác", _quet([c], [_ve(ba, 123467, "KHACH GIA chuyen tien")]), 0)
		la("hai khoản cùng số", _quet([c], [_ve(ba, 123467), _ve(ba, 123467, phut=15)]), 0)
		yc = frappe.get_doc({"doctype": "Vagabond Yeu Cau TT", "ma_don": "KT1124", "ma_bam": frappe.generate_hash(length=16), "so_tien": 123467, "tinh_trang": "Cho thanh toan"}).insert(ignore_permissions=True)
		g = _ve(ba, 123467)
		la("yêu cầu khác chờ cùng số", _quet([c], [g]), 0)
		frappe.db.set_value("Vagabond Yeu Cau TT", yc.name, "tinh_trang", "Da huy")
		with patch("vagabond.ung_truoc_don.chu_trong_khoa", lambda *k: {g: "phiếu khác"}):
			la("đã có chủ", _quet([c], [g]), 0)
		# Sao kê cũ vừa nạp bù: giờ tạo là bây giờ, nhưng ngân hàng ghi tiền về trước lúc lên đơn.
		# Sao kê nạp từ tệp chỉ có ngày: hôm trước, cùng ngày đều không chắc tiền về sau đơn. Ngày sau hẳn ngày lên đơn thì nối được.
		len_don = frappe.utils.getdate(frappe.db.get_value(C.DT, c, "creation"))
		for ten, o in (("có giờ cũ", {"vgb_gio_gd": add_to_date(now_datetime(), hours=-5)}), ("chín ngày trước", {"vgb_gio_gd": None, "date": add_to_date(len_don, days=-9)}),
				("hôm trước", {"vgb_gio_gd": None, "date": add_to_date(len_don, days=-1)}), ("cùng ngày", {"vgb_gio_gd": None, "date": len_don})):
			bu = _ve(ba, 123467)
			frappe.db.set_value(N.BT, bu, o, update_modified=False)
			la("nạp bù khoản cũ, " + ten, _quet([c], [bu]), 0)
		la("mọi đơn còn nguyên", [C.doc(x)["prepaid"] for x in (a, b, c)], [0, 0, 0])
		la("hết vướng thì nối", (_quet([c], [g]), C.doc(c)["prepaid"]), (1, 123467))


@ca("v1128 H10.5 ghi sổ: chưa nối thì cửa ghi sổ chặn; nối xong ghi sổ qua cửa cũ, sổ cái cân, phải thu bằng tổng đơn, tiền vào đúng một tài khoản; ghi sổ rồi không gỡ được")
def _ghi_so():
	from vagabond import ban_hang

	ma, ct, sales, khach = _banh(108000), nen.cong_ty(), _sales_moi(), _khach()

	def dong_bo(d):
		with patch.object(frappe.local, "vgb_dong_bo", True, create=True), patch("vagabond.hoa_don_thue_vnd.nap_mau_thue", _mau_thue(ct)), \
				patch("vagabond.nhap_khach.khach_cho_don", lambda *a: khach):
			khong_nem("đồng bộ nháp", lambda: ban_hang._upsert_hoa_don(C.doc(d), today(), ct, khach))
		return frappe.get_doc("Sales Invoice", frappe.db.get_value("Sales Invoice", {"custom_pancake_id": d}))
	with _nen() as ba, patch.object(D, "_sales_hop_le", lambda: {sales}):
		d = _don(ma, sales=sales)
		khong_nem("khách chốt", lambda: E.doi_trang_thai(d, 1))
		si = dong_bo(d)
		si.vgb_pt_thanh_toan = "Chuyển khoản"
		nem("chưa thấy tiền thì chưa ghi sổ", lambda: ban_hang._soat_sepay(si))
		g = _ve(ba, 108000)
		la("nối", _quet([d], [g]), 1)
		si = dong_bo(d)
		la("nháp tự có cách trả", (si.docstatus, si.vgb_pt_thanh_toan, flt(si.grand_total)), (0, "Chuyển khoản", 108000.0))
		la("hoá đơn của chính đơn không bị coi là chủ khác", (dss.chu_cua_giao_dich([g], bo_qua_hoa_don=si.name), bool(dss.chu_cua_giao_dich([g]))), ({}, True))
		with patch.object(ban_hang, "_tu_xuat_hddt", side_effect=AssertionError("Ca kiểm không phát hành")):
			la("ghi sổ qua cửa cũ", ban_hang._ghi_so_mot_don(si, cho_xuat=False), (1, 0, ""))
		si.reload()
		gl = frappe.get_all("GL Entry", filters={"voucher_no": si.name, "is_cancelled": 0}, fields=["account", "debit", "credit", "party_type"])
		loai = {x.account: frappe.db.get_value("Account", x.account, "account_type") for x in gl}
		la("đã ghi sổ, sổ cân", (si.docstatus, round(sum(flt(x.debit) - flt(x.credit) for x in gl), 2)), (1, 0))
		la("phải thu khách bằng tổng đơn", sum(flt(x.debit) for x in gl if x.party_type == "Customer"), 108000.0)
		la("doanh thu và thuế bằng tổng đơn", sum(flt(x.credit) for x in gl if loai[x.account] == "Tax" or frappe.db.get_value("Account", x.account, "root_type") == "Income"), 108000.0)
		dung("tiền nếu ghi thì vào một tài khoản, đúng số", [flt(x.debit) for x in gl if loai[x.account] in ("Bank", "Cash") and flt(x.debit)] in ([], [108000.0]))
		nem("ghi sổ rồi không gỡ", lambda: N.go(d, g))
		la("dòng sao kê không bị sửa số", flt(frappe.db.get_value(N.BT, g, "unallocated_amount")), 108000.0)


@contextmanager
def _bill_giu(ma):
	"""Bill nháp đã gắn khoản bằng số tham chiếu (pos_gan_tien ghi đúng ô này), không ghi tên dòng sao kê."""
	si = frappe.get_doc({"doctype": "Sales Invoice", "name": "KIEM-1124-" + frappe.generate_hash(length=8), "company": nen.cong_ty(), "customer": _khach(),
		"docstatus": 0, "grand_total": 1, "vgb_huy": 0, "vgb_ma_tham_chieu": ma})
	si.db_insert()
	yield
	frappe.db.set_value("Sales Invoice", si.name, "vgb_huy", 1, update_modified=False)


@contextmanager
def _bill_chia(ck):
	"""Bill nháp cách trả chính là tiền mặt, chia thêm một dòng chuyển khoản."""
	si = frappe.get_doc({"doctype": "Sales Invoice", "name": "KIEM-1124-" + frappe.generate_hash(length=8), "company": nen.cong_ty(), "customer": _khach(),
		"docstatus": 0, "grand_total": ck + 200000, "vgb_huy": 0, "vgb_pt_thanh_toan": "Tiền mặt"})
	si.db_insert()
	for i, (pt, so) in enumerate((("Tiền mặt", 200000), ("Chuyển khoản", ck)), 1):
		frappe.get_doc({"doctype": ttn.DT_DONG, "name": frappe.generate_hash(length=10), "parent": si.name, "parenttype": "Sales Invoice", "parentfield": ttn.BANG,
			"idx": i, "pt": pt, "so_tien": so}).db_insert()
	yield
	frappe.db.set_value("Sales Invoice", si.name, "vgb_huy", 1, update_modified=False)


def _phieu_dat(tien):
	so = frappe.get_doc({"doctype": "Sales Order", "name": "KIEM-1124-" + frappe.generate_hash(length=8), "company": nen.cong_ty(), "customer": _khach(),
		"docstatus": 1, "grand_total": tien, "rounded_total": tien, "vgb_si_ma": "BSIKIEM1124", "vgb_si_tt": "Trả trước"})
	so.db_insert()
	_lui("Sales Order", so.name, 60)
	return so.name


def _don_web(tien):
	w = frappe.new_doc("Vagabond Don Web")
	w.update({"trang_thai": "Dang gui", "thanh_toan": "bank", "tien_banh": tien, "tu_lay": 1})
	w.flags.ignore_permissions = w.flags.ignore_mandatory = True
	w.insert()
	_lui("Vagabond Don Web", w.name, 60)
	return w.name


@ca("v1128 KHÔNG được nối (Codex): bill đã gắn khoản bằng số tham chiếu; đơn khác đổi thành cùng số hay đơn đổi cách trả ngay trước lúc ghi; phiếu đặt trả trước, đơn web chờ cùng số; sổ thu trang bánh không khớp. Đơn từ trang bánh nối thì sổ thu đủ theo, gỡ thì trả về")
def _khong_2():
	ma, m2 = _banh(123479), _banh(123481)
	with _nen() as ba:
		a, b = _don(ma), _don(m2)
		g = _ve(ba, 123479)
		x = {"name": g, "tien": 123479.0, "luc": frappe.utils.get_datetime(frappe.db.get_value(N.BT, g, "creation")), "reference_number": frappe.db.get_value(N.BT, g, "reference_number")}
		la("lập cặp", N.chon(N._don_thieu([a, b]), N._khoan_troi([g])), {g: a})
		# Giữa lúc lập cặp và lúc ghi, đơn b thành cùng số còn thiếu.
		frappe.db.set_value(C.DT, b, "phai_tra", 123479)
		la("đọc lại thấy hai đơn cùng số", N._noi(a, x, [a, b], [g]), 0)
		frappe.db.set_value(C.DT, b, "phai_tra", 123481)
		cu = frappe.db.get_value(C.DT, a, "du_lieu")
		frappe.db.set_value(C.DT, a, "du_lieu", frappe.as_json(dict(frappe.parse_json(cu), note="Thanh toán: Tiền mặt khi nhận")))
		la("đọc lại thấy đã đổi sang tiền mặt", N._noi(a, x, [a, b], [g]), 0)
		frappe.db.set_value(C.DT, a, "du_lieu", cu)
		# Khách của đơn b có mã QR cũ đúng số này, sau đó số còn thu đổi (dùng điểm, Sales sửa đơn): khoản này có thể của b.
		yc = frappe.get_doc({"doctype": "Vagabond Yeu Cau TT", "ma_don": b, "ma_bam": frappe.generate_hash(length=16), "so_tien": 123479, "tinh_trang": "Da huy"}).insert(ignore_permissions=True)
		_lui(yc.doctype, yc.name, 40)
		for tt in ("Da huy", "Da thanh toan"):
			frappe.db.set_value(yc.doctype, yc.name, "tinh_trang", tt)
			la("mã QR cũ của đơn khác, " + tt, (_quet([a, b], [g]), N._noi_khac_cho(x, a)), (0, "mã QR cũ của đơn " + b))
		la("mã QR của chính đơn thì không vướng", N._qr_cu_don_khac(x, b), "")
		frappe.db.set_value(C.DT, b, "da_tra", 123479)
		la("đơn kia đã trả số đó thì hết vướng", N._qr_cu_don_khac(x, a), "")
		frappe.db.set_value(C.DT, b, "da_tra", 0)
		frappe.db.set_value(yc.doctype, yc.name, "so_tien", 1)
		for khoa in (g, x["reference_number"]):
			with _bill_giu(khoa):
				la("bill giữ khoản", (_quet([a, b], [g]), "đã gắn khoản này" in N._noi_khac_cho(x)), (0, True))
		with _bill_chia(123479):
			la("bill khác chờ phần chuyển khoản đúng số này", (_quet([a, b], [g]), "hoá đơn KIEM-1124-" in N._noi_khac_cho(x)), (0, True))
		so = _phieu_dat(123479)
		dung("phiếu đặt chờ cùng số", "BSIKIEM1124" in N._noi_khac_cho(x))
		la("nên không nối", _quet([a, b], [g]), 0)
		frappe.db.set_value("Sales Order", so, "docstatus", 2, update_modified=False)
		w = _don_web(123479)
		dung("đơn web chờ cùng số", w in N._noi_khac_cho(x))
		la("nên không nối", _quet([a, b], [g]), 0)
		# Đơn web đó chính là đơn a mà quầy, thẻ đã thu một phần: sổ thu trang bánh không chờ đúng số này nên không nối.
		frappe.db.set_value("Vagabond Don Web", w, {"pancake_id": a, "vgb_tt_trang_thai": "Thu thieu", "vgb_tt_da_thu": 1000})
		la("sổ thu trang bánh không khớp", (N._don_thieu([a])[0]["tu"], _quet([a, b], [g])), (0, 0))
		la("đơn nguyên cho tới khi hết vướng", C.doc(a)["prepaid"], 0)
		frappe.db.set_value("Vagabond Don Web", w, {"vgb_tt_trang_thai": "", "vgb_tt_da_thu": 0})
		with patch.object(tw, "sau_thu") as bao:
			la("hết vướng thì nối", (_quet([a, b], [g]), C.doc(a)["prepaid"]), (1, 123479))
		d = tw._doc(w)
		la("sổ thu trang bánh đủ tiền, báo Sales một lần", (d.vgb_tt_trang_thai, flt(d.vgb_tt_da_thu), bao.call_count), ("Da thu", 123479, 1))
		dung("ghi sang đơn không cộng lần hai", not tw.ttt.than_pancake_ds(tw.ttt.doc_ds_gd(d.vgb_tt_ma_gd), d.vgb_tt_cach, d.vgb_tt_da_thu, C.doc(a)))
		khong_nem("gỡ", lambda: N.go(a, g))
		d = tw._doc(w)
		la("gỡ thì biên nhận lại đòi đủ tiền", (d.vgb_tt_trang_thai or "", flt(d.vgb_tt_da_thu), tw.ttt.doc_ds_gd(d.vgb_tt_ma_gd), C.doc(a)["prepaid"]), ("", 0, [], 0))
		la("khớp lại không tự nhận khoản đã gỡ", tw.khop_ck(w), "")


def _chen(dt, **o):
	d = frappe.get_doc(dict({"doctype": dt, "name": "KIEM-1128-" + frappe.generate_hash(length=8)}, **o))
	d.db_insert()
	return d.name


@ca("v1128 KHÔNG được nối (Codex): số tiền đúng bằng phần còn thu của phiếu công nợ, tờ công nợ, tổng nợ của khách, phiếu thu hợp đồng, tiền cọc báo giá; nội dung mang mã phiếu công nợ. Hết vướng thì nối")
def _khong_3():
	tien = 123491
	ma = _banh(tien)
	with _nen() as ba:
		a = _don(ma)
		g = _ve(ba, tien)
		x = N._khoan_troi([g])[0]
		khach = _khach()
		la("chưa có gì vướng", N._no_cho(x), "")

		def vuong(ten, dt, chua, bo, **o):
			n = _chen(dt, **o)
			la(ten, (_quet([a], [g]), chua in N._no_cho(x)), (0, True))
			frappe.db.set_value(dt, n, bo, update_modified=False)
			la(ten + ", xong thì hết vướng", N._no_cho(x), "")

		# Phiếu gom hai tờ, từng tờ nhỏ hơn khoản chuyển; phiếu đã thu một phần thì tính phần còn lại. Phiếu lập từ lâu vẫn tính.
		vuong("phiếu công nợ", "Vagabond Cong No", "DNTT-KIEM-1", {"trang_thai": "Huy"}, ma_phieu="DNTT-KIEM-1", khach=khach, trang_thai="Cho thu", tong_tien=tien, creation=add_to_date(now_datetime(), days=-40))
		vuong("phiếu còn thiếu", "Vagabond Cong No", "DNTT-KIEM-2", {"trang_thai": "Da thu du"}, ma_phieu="DNTT-KIEM-2", khach=khach, trang_thai="Thu thieu", tong_tien=tien + 50000, da_thu=50000)
		vuong("phiếu thu hợp đồng", "Vagabond Thu Hop Dong", "hợp đồng", {"trang_thai": "Huy"}, ma_phieu="PTHD-KIEM-1", trang_thai="Cho thu", so_tien=tien)
		vuong("cọc báo giá", "Bao Gia Ban Hang", "báo giá", {"trang_thai": "Khách từ chối"}, trang_thai="Đã gửi khách", la_mau=0, dat_coc_tien=tien, tong_cong=tien * 2)

		def to_no(so):
			return _chen("Sales Invoice", company=nen.cong_ty(), customer=khach, customer_name=khach, docstatus=1, posting_date=add_to_date(today(), days=-30),
				grand_total=so, outstanding_amount=so, vgb_pt_thanh_toan="Công nợ", vgb_huy=0, creation=add_to_date(now_datetime(), days=-30))
		mot = to_no(tien)
		la("một tờ công nợ cũ", (_quet([a], [g]), mot in N._no_cho(x)), (0, True))
		frappe.db.set_value("Sales Invoice", mot, {"grand_total": 23491, "outstanding_amount": 23491}, update_modified=False)
		hai = to_no(100000)
		la("tổng nợ hai tờ", (_quet([a], [g]), "tổng công nợ" in N._no_cho(x)), (0, True))
		for n in (mot, hai):
			frappe.db.set_value("Sales Invoice", n, "docstatus", 2, update_modified=False)
		# Mã phiếu đời cũ dính liền chữ khác: nội dung không tách được, nhưng phiếu đang mở thì nhận ra.
		cn = _chen("Vagabond Cong No", ma_phieu="CNKIEM28", khach=khach, trang_thai="Cho thu", tong_tien=999999)
		la("mang mã phiếu đang mở", "CNKIEM28" in N._no_cho(dict(x, mo_ta=ND + "CNKIEM28")), True)
		la("không mang mã, khác số", N._no_cho(x), "")
		frappe.db.set_value("Vagabond Cong No", cn, "trang_thai", "Huy", update_modified=False)
		la("hết vướng thì nối", (_quet([a], [g]), C.doc(a)["prepaid"]), (1, tien))


@ca("v1128 hai khoản cùng số tiền, một khoản đã có chủ (bill gắn số tham chiếu, bill giữ dòng sao kê) thì khoản còn lại vẫn tự nối; chưa ai có chủ thì không nối")
def _mot_da_co_chu():
	for i, o in enumerate(("vgb_ma_tham_chieu", "vgb_gd_sepay")):
		tien = 123493 + i * 4
		ma = _banh(tien)
		with _nen() as ba:
			a = _don(ma)
			g1, g2 = _ve(ba, tien), _ve(ba, tien, phut=15)
			la("chưa có chủ: phân vân, " + o, _quet([a], [g1, g2]), 0)
			_chen("Sales Invoice", company=nen.cong_ty(), customer=_khach(), docstatus=0, grand_total=1, vgb_huy=0,
				**{o: frappe.db.get_value(N.BT, g1, "reference_number") if i == 0 else g1})
			la("còn đúng một khoản, " + o, (_quet([a], [g1, g2]), C.doc(a)["prepaid"], frappe.db.get_value(N.BT, g1, N.O) or "", frappe.db.get_value(N.BT, g2, N.O)), (1, tien, "", a))
