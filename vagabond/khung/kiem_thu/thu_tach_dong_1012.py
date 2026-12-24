"""v1012: một dòng hoá đơn gộp nhiều mã của phiếu nhập, và dòng "Phí khác" giả.

Dữ liệu giả cùng dạng ca nến sinh nhật (12/2026):
  * hoá đơn ghi một dòng "nến chữ số" 200 cái, phiếu nhập nhận ba mã 100 + 50 + 50
    Hộp: không có đường nối;
  * đơn giá hai dòng khác bị giá phiếu nhập đè lệch vài đồng, máy bù phần thiếu
    bằng dòng "Phí khác theo hoá đơn, không chịu thuế" không có trên hoá đơn VAT.
"""

import json
import os
import subprocess
from unittest.mock import patch

from vagabond import doi_chieu_mua as dc, dung_lai_hddt as dl, luong_hoa_don_goc as lg
from vagabond import minvoice_chung_tu as mc, mua_dich_vu as dv
from vagabond.khung.kiem_thu.nen import ca, dung, la
from vagabond.khung.kiem_thu.thu_doi_chieu_252 import _dong_man, _xem_mau
from vagabond.khung.kiem_thu.thu_gop_dong_742 import _gia_lap
from vagabond.khung.kiem_thu.thu_mua_hddt_227 import To, _thue

TEN = "Nến chữ số các loại"
GIA = 4321.55


def _dong(**them):
	d = dict(name="D1", idx=1, item_code="NEN1", item_name="Nến số 1", ten_hang_ncc=TEN, qty=200, rate=GIA,
		amount=864310, uom="Hộp", stock_uom="Hộp", conversion_factor=1, description=TEN + " (Cái)",
		vgb_dvt_ncc="Cái", vgb_mon_may_doan="", expense_account="TK HANG", purchase_receipt="", pr_detail="")
	d.update(them)
	return To(**d)


def _r(ten, ma, sl, gia=GIA, uom="Hộp", hs=1):
	return dict(name=ten, item_code=ma, item_name="Món " + ma, qty=sl, rate=gia, amount=sl * gia,
		uom=uom, stock_uom=uom, conversion_factor=hs, stock_qty=sl * hs)


def _nen():
	return [_r("R1", "NEN1", 100, 4321), _r("R0", "NEN0", 50, 4600), _r("R2", "NEN2", 50, 4321)]


def _goi_y(dong, phieu):
	from vagabond import hang_duoc_mua

	with _gia_lap({"P": phieu}), patch.object(hang_duoc_mua, "ma_chung_cua", lambda m: {}):
		return {i: [r["name"] for r in ds] for i, ds in
			dc.goi_y_tach(dong, dc._kho_con_lai_tu_dong("PI", dong, ["P"])).items()}


@ca("v1012: dòng 200 cái ứng với ba mã 100 + 50 + 50 thì gợi ý tách, kể cả dòng chưa gắn mã")
def _goi_y_dung():
	la("đủ ba dòng phiếu", _goi_y([_dong()], _nen()), {1: ["R1", "R0", "R2"]})
	la("dòng trống mã", _goi_y([_dong(item_code="")], _nen()), {1: ["R1", "R0", "R2"]})
	la("món khác giá xa trên phiếu không lẫn vào",
		_goi_y([_dong()], _nen() + [_r("R9", "KHAY", 50, 90000)]), {1: ["R1", "R0", "R2"]})


@ca("v1012: KHÔNG gợi ý khi tổng lệch, khác đơn vị, hai cách ghép, mã đã có dòng khác, đã nối, đủ lượng")
def _goi_y_sai():
	hai_cach = _nen() + [_r("R3", "NEN3", 50)]
	for nhan, dong, phieu in (
		("phiếu thiếu", [_dong()], _nen()[:2]),
		("phiếu khác đơn vị", [_dong()], _nen()[:2] + [_r("R2", "NEN2", 50, uom="Thùng")]),
		("hai cách ghép", [_dong()], hai_cach),
		("mã kia đã có dòng hoá đơn riêng", [_dong(), _dong(name="D2", idx=2, item_code="NEN2", qty=50)], _nen()),
		("mã của dòng nằm ở hai dòng hoá đơn", [_dong(), _dong(name="D2", idx=2)], _nen()),
		("mã của dòng nằm ở hai dòng hoá đơn khác số lượng", [_dong(), _dong(name="D2", idx=2, qty=30)], _nen()),
		("dòng đã nối", [_dong(purchase_receipt="PX", pr_detail="X")], _nen()),
		("mã của dòng còn đủ lượng", [_dong(qty=100)], _nen()),
		("giá mã của dòng quá xa", [_dong()], [_r("R1", "NEN1", 100, 9000)] + _nen()[1:]),
		("mã người đã gắn không có trên phiếu", [_dong(item_code="LYGIAY")], _nen()),
		("hoá đơn âm", [_dong(qty=-200)], _nen()),
		("dòng có đơn mua nguồn", [_dong(po_detail="PO1")], _nen()),
		("hai dòng hoá đơn cùng nhận một nhóm", [_dong(item_code=""), _dong(name="D2", idx=2, item_code="")], _nen()),
		("hai mã trên phiếu quá nhiều", [_dong()], _nen() + [_r("K%d" % i, "K%d" % i, 7) for i in range(11)]),
	):
		la(nhan, _goi_y(dong, phieu), {})


@ca("v1012 (Codex #987): màn so sánh đọc đủ ô mà bước tách dùng, không mời bấm rồi từ chối")
def _cung_truong():
	doc = []
	class _B:
		def get_all(self, *a, **k):
			doc.extend(k["fields"])
			return []
	with patch.object(dc, "frappe", _B()):
		dc._dong_hd("PI")
	can = {"idx", "item_code", "qty", "rate", "uom", "conversion_factor", "purchase_receipt", "po_detail"}
	la("không thiếu ô nào", can - set(doc), set())


def _to(*dong):
	t = To(name="PI", items=list(dong))
	t.set("items", t.items)
	return t


@ca("v1012: tách rồi nối giữ đúng tổng tiền, đúng mã, đúng dòng phiếu; bấm lại không tách thêm")
def _tach():
	t = _to(_dong(vgb_mon_may_doan="NEN1"))
	tach = [{"idx": 1, "pr": ["R1", "R0", "R2"]}]
	with _gia_lap({"P": _nen()}):
		can = dc._tach_dong(t, ["P"], tach)
		ra = dc._noi(t, ["P"], True)
		la("nối đủ ba dòng", (ra["da_noi"], ra["loi"], can), (3, [], ["R1", "R0", "R2"]))
		la("bấm lại không đổi", (dc._noi(t, ["P"], True)["da_noi"], len(t.items)), (0, 3))
	la("đúng mã, lượng, dòng phiếu", [(d.item_code, d.qty, d.pr_detail) for d in t.items],
		[("NEN1", 100, "R1"), ("NEN0", 50, "R0"), ("NEN2", 50, "R2")])
	la("tiền máy ghi đúng dòng gốc", sum(mc.tien_dong_may_ghi(d.qty, d.rate, 2, 0, 3) for d in t.items),
		mc.tien_dong_may_ghi(200, GIA, 2, 0, 3))
	dung("giá theo hoá đơn, không theo phiếu nhập", all(abs(d.rate - GIA) < 0.02 for d in t.items))
	dung("giữ tên nhà cung cấp, tài khoản; hết dấu máy đoán", all(d.ten_hang_ncc == TEN
		and d.expense_account == "TK HANG" and not d.vgb_mon_may_doan for d in t.items))
	dung("diễn giải không để lại đơn vị chờ đối chiếu", all(
		not dc.dvt_mua.dvt_tren_hoa_don(d.description) and TEN in d.description for d in t.items))


@ca("v1012: tổng lẻ chia ba dòng vẫn đúng từng đồng")
def _tach_le():
	gia = 1000.33
	t = _to(_dong(qty=100, rate=gia))
	phieu = [_r("R1", "NEN1", 33, 1000), _r("R0", "NEN0", 33, 1000), _r("R2", "NEN2", 34, 1000)]
	with _gia_lap({"P": phieu}, dp=(9, 0, 3)):
		dc._tach_dong(t, ["P"], [{"idx": 1, "pr": ["R0", "R1", "R2"]}])
	la("tổng từng đồng", sum(mc.tien_dong_may_ghi(d.qty, d.rate, 9, 0, 3) for d in t.items),
		mc.tien_dong_may_ghi(100, gia, 9, 0, 3))


@ca("v1012: màn cũ gửi dòng phiếu khác gợi ý lúc này thì dừng, tờ giữ nguyên")
def _man_cu():
	def nem(cau, **k):
		raise ValueError(cau)
	for phieu, gui in ((_nen()[:2], ["R0", "R1", "R2"]), (_nen(), ["R0", "R1"]), (_nen(), [])):
		t = _to(_dong())
		with _gia_lap({"P": phieu}):
			dc.frappe.throw = nem
			try:
				dc._tach_dong(t, ["P"], [{"idx": 1, "pr": gui}])
				dung("phải dừng", False)
			except ValueError as e:
				dung("nói rõ số liệu vừa đổi", "vừa thay đổi" in str(e))
		la("còn nguyên một dòng", [(d.item_code, d.qty) for d in t.items], [("NEN1", 200)])


# ------------------------------------------------------ dòng "Phí khác" giả

DAI = "Ly giấy thử nghiệm in hoa văn mẫu " * 6


def _goc(phi=0):
	return {"so_hd": "1", "ky_hieu": "MAU", "tong_tien": 5000400 + phi, "tien_thue": 0, "tien_truoc_thue": 5000400,
		"chi_tiet": [{"ten": DAI, "sluong": 200, "dgia": 15000.9, "thtien": 3000180, "dvtinh": "Cái"},
			{"ten": "Nắp ly", "sluong": 200, "dgia": 10001.1, "thtien": 2000220, "dvtinh": "Cái"}]}


def _hai_dong(phi=0):
	ds = [To(item_code="LY", item_name="Ly", ten_hang_ncc=DAI[:140], qty=200, rate=15000.88, amount=3000176, conversion_factor=1, uom="Cái"),
		To(item_code="NAP", item_name="Nắp", ten_hang_ncc="Nắp ly", qty=200, rate=10001.09, amount=2000218, conversion_factor=1, uom="Cái")]
	if phi:
		ds.append(To(item_code=None, item_name=dv.TEN_DONG_PHI, qty=1, rate=phi, amount=phi, conversion_factor=1, uom="Nos"))
	return ds


def _luu(t, g, dvt=lambda *a: ("Cái", 1)):
	"""Đúng thứ tự hook before_validate thật: mua_dich_vu trước, dung_lai_hddt sau."""
	with patch.object(dl, "_goc", lambda *a: g), patch.object(dl, "hoc_ma_hang", lambda *a: 0), \
		patch.object(dl, "_do_chinh_xac", lambda *a: (2, 0, 3)), patch.object(dl, "_dung_dong_tai_cho", _khong_dung_lai), \
		patch.object(mc, "don_vi_theo_ma", dvt), \
		patch.object(dl.frappe, "clear_last_message", lambda: None, create=True), \
		patch.object(dl.frappe, "msgprint", lambda *a, **k: None, create=True), \
		patch.object(dv, "_trung_tam_mac_dinh", lambda d: "CC"):
		dv._can_theo_dau_hoa_don(t, g)
		dl.dong_bo_luc_luu(t)


def _khong_dung_lai(*a):
	raise AssertionError("không được dựng lại cả bảng dòng hàng")


def _tien(t):
	return round(sum(d.qty * d.rate for d in t.items), 2)


def _pi(dong):
	t = To(name="PI", supplier="NCC", docstatus=0, custom_minvoice_id="M", items=[], taxes=[_thue(0)])
	t.set("items", dong)
	return t


@ca("v1012: đơn giá bị đè lệch 6 đồng thì kéo giá về hoá đơn, không bịa dòng phí")
def _khong_bia_phi():
	t = _pi(_hai_dong())
	for lan in range(2):
		_luu(t, _goc())
		la("lần %d: vẫn hai dòng" % lan, len(t.items), 2)
		la("lần %d: đúng tiền hoá đơn" % lan, _tien(t), 5000400)
	la("tên dài 200 ký tự vẫn kéo được giá", t.items[0].rate, 15000.9)


@ca("v1012: bước cân theo đầu hoá đơn tự nó không thêm dòng phí khi hoá đơn không có phí")
def _buoc_can():
	t = _pi(_hai_dong())
	with patch.object(dv, "_trung_tam_mac_dinh", lambda d: "CC"):
		dv._can_theo_dau_hoa_don(t, _goc())
	la("vẫn hai dòng", len(t.items), 2)


@ca("v1012: tờ nháp đang dính dòng phí giả thì lưu lại là tự gỡ, mã hàng và phiếu nối giữ nguyên")
def _go_phi_gia():
	t = _pi(_hai_dong(6))
	t.items[1].purchase_receipt, t.items[1].pr_detail = "P", "R"
	_luu(t, _goc())
	la("gỡ dòng phí, giữ mã", [d.item_code for d in t.items], ["LY", "NAP"])
	la("đúng tiền", _tien(t), 5000400)
	la("giữ phiếu nối", t.items[1].pr_detail, "R")


@ca("v1012: một dòng chưa khai quy đổi đơn vị không làm tờ kẹt giá sai và dòng phí giả; ghi sổ vẫn bị chặn")
def _chua_khai_don_vi():
	def nem(*a):
		raise dl.frappe.ValidationError("chưa xác định được quy đổi")
	for phi in (0, 6):
		t = _pi(_hai_dong(phi))
		_luu(t, _goc(), nem)
		la("hai dòng, đúng tiền", (len(t.items), _tien(t)), (2, 5000400))
	t = _pi(_hai_dong())
	t.docstatus, t._action = 1, "submit"
	bi = 0
	try:
		_luu(t, _goc(), nem)
	except dl.frappe.ValidationError:
		bi = 1
	la("ghi sổ bị chặn", bi, 1)


@ca("v1012: phí thật trên đầu hoá đơn vẫn được thêm và không bị gỡ")
def _phi_that():
	t = _pi(_hai_dong())
	t.items[0].rate, t.items[0].amount = 15000.9, 3000180
	t.items[1].rate, t.items[1].amount = 10001.1, 2000220
	for _ in range(2):
		_luu(t, _goc(77181))
		la("có đúng một dòng phí", [d.rate for d in t.items if d.item_name == dv.TEN_DONG_PHI], [77181])


@ca("v1012: kéo giá xong vẫn không khớp thì giữ nguyên dòng phí và đơn giá đang có")
def _khong_chac():
	t = _pi(_hai_dong(6))
	t.items[1].ten_hang_ncc = "Tên không có trên hoá đơn"
	with patch.object(dl, "_do_chinh_xac", lambda *a: (2, 0, 3)), patch.object(mc, "don_vi_theo_ma", lambda *a: ("Cái", 1)):
		la("không gỡ", dl._go_dong_phi_gia(t, _goc()), False)
	la("giữ ba dòng, giữ giá", [d.rate for d in t.items], [15000.88, 10001.09, 6])
	t = _pi(_hai_dong(6))
	t.items[2].item_code = "PHI"
	la("dòng phí người đã gắn mã thì không đụng", dl._go_dong_phi_gia(t, _goc()), False)


# ------------------------------------------------- lưu lại sau khi tách


def _da_tach():
	t = _to(_dong())
	with _gia_lap({"P": _nen()}):
		dc._tach_dong(t, ["P"], [{"idx": 1, "pr": ["R0", "R1", "R2"]}])
		dc._noi(t, ["P"], True)
	return t


@ca("v1012: giá một dòng con bị đè thì kéo về, không nhân 200 lên từng dòng con")
def _ghim_nhom():
	t = _da_tach()
	t.items[1].rate = 4600
	g = {"tong_tien": 864310, "chi_tiet": [{"ten": TEN, "sluong": 200, "dgia": GIA, "thtien": 864310, "dvtinh": "Cái"}]}
	with patch.object(dl, "_do_chinh_xac", lambda *a: (2, 0, 3)):
		dl.ghim_lai_theo_goc(t, g)
	la("lượng giữ", [d.qty for d in t.items], [100, 50, 50])
	la("tiền máy ghi về gốc", sum(mc.tien_dong_may_ghi(d.qty, d.rate, 2, 0, 3) for d in t.items), 864310)


@ca("v1012: tên đã tách nhiều mã thì không học mã nào; đủ lượng thì không cảnh báo")
def _hoc_va_canh_bao():
	t = _da_tach()
	g = {"mst_doi_tac": "0", "tong_tien": 864310, "chi_tiet": [{"ten": TEN, "sluong": 200, "dgia": GIA, "dvtinh": "Cái"}]}
	goi = []
	with patch.object(dl.frappe.db, "get_value", lambda *a, **k: goi.append(a)), \
		patch.object(dl.frappe, "get_doc", lambda *a, **k: goi.append(a), create=True):
		la("không học", dl.hoc_ma_hang(t, g), 0)
	la("không đọc ghi ánh xạ", goi, [])
	with patch.object(lg.frappe.db, "get_value", lambda *a: 1):
		la("đủ 200 thì yên", lg.sai_luong(t, g), [])
		t.items[2].qty = 40
		dung("thiếu lượng vẫn báo", bool(lg.sai_luong(t, g)))


@ca("v1012: màn Đối chiếu mua vẽ nút tách, bấm gửi đúng dòng và đúng dòng phiếu")
def _man():
	js = os.path.join(os.path.dirname(os.path.abspath(__file__)), "gia_lap_dcm.js")
	gy = [{"pr": "R%d" % i, "item_code": "NEN%d" % i, "item_name": "Nến số %d" % i, "sl": sl, "dvt": "Hộp"}
		for i, sl in ((1, 100), (0, 50), (2, 50))]
	ss = {"dong": [_dong_man(idx=4, item_code="NEN1", item_name="Nến số 1", sl_hd=200, goi_y_tach=gy)], "thua": [], "tien_hd": 864310,
		"tien_pnk": 864310, "lech_tien": 0, "khop": 0, "so_lech_dvt": 0, "so_noi_cu": 0, "hd_da_dung": [],
		"vuot_lech_gia_duoc": 1, "nguong_lech": 1000}

	def chay(xem, so, *them):
		return subprocess.run(["node", js, json.dumps(xem), json.dumps(so), *them], capture_output=True, text=True, timeout=60)
	r = chay(_xem_mau(), ss, "data-dcmtach=4")
	la("chạy được", (r.returncode, r.stderr[:300]), (0, ""))
	ra = json.loads(r.stdout)
	dung("kể đủ ba mã", all("Nến số %d" % i in ra["so_sanh"] for i in range(3)) and "Tách thành 3 dòng" in ra["so_sanh"])
	dung("nút đứng trước, danh sách mã thu gọn", ra["so_sanh"].index("data-dcmtach") < ra["so_sanh"].index("<details")
		< ra["so_sanh"].index("Nến số 0"))
	gui = [x["a"] for x in ra["api_args"] if x["m"].endswith("noi_phieu")]
	la("một lần nối", len(gui), 1)
	la("gửi đúng", json.loads(gui[0]["tach"]), [{"idx": 4, "pr": ["R1", "R0", "R2"]}])
	dung("người chỉ xem không có nút", "data-dcmtach" not in json.loads(chay(_xem_mau(lam_duoc=0), ss).stdout)["so_sanh"])
