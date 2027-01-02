"""v1420 chạy thật trong điểm lưu: máy ghi kho bánh Pastry theo Sổ lệnh bếp chụp, rồi chuyển theo số giao.

Cổng kế toán H10.5: đối chiếu tờ giấy tới số tiền, chiều Nợ/Có, tài khoản 621, 154, 632, kho bếp, kho nhận. Mọi mã, kho,
tờ giấy, hoá đơn là của ca (chi_hd, giay), không commit, không đọc tờ thật. Một bánh ăn 330 nguyên liệu giá 1.000."""

from datetime import datetime

import frappe
from frappe.utils import add_days, getdate, today

from vagabond import may_ghi_sx as M, sx_theo_giay as G, sx_theo_giay_thuan as T
from vagabond.khung.kiem_that.nen import ca, dung, la
from vagabond.khung.kiem_that.thu_hach_toan_kho_542 import _bat, _gl, _so
from vagabond.khung.kiem_that.thu_may_ghi_sx_1134 import _ban, _dung, _phieu_may, _sach_may
from vagabond.khung.kiem_that.thu_tru_kho_bu_550 import _ton

TEN = "Bánh Mơ Xanh"


def _tiem(nvl=2000):
	# Kho "tổng" của ca đóng vai kho thành phẩm của bếp: kho phải dựng trước phiếu kho đầu tiên.
	w = _dung(nvl=nvl, tong=1)
	_bat(M.O_TU)
	return w


def _giay(w, so, giao, ngay=None, tu=None, hong=0):
	ngay = getdate(ngay or today())
	return {"kho_bep": w.tong, "noi": {"SALES": w.kho_tp}, "tu": tu or add_days(today(), -3), "bep_cua": lambda ma: "pastry" if ma == w.tp else "",
		"cac": [{"luc": datetime.combine(getdate(today()), datetime.min.time().replace(hour=18)), "khoa": ["giay:%016d" % 1], "banh": [{"ma": w.tp, "ten": TEN}],
			"to": [{"loai": "so_lenh", "ngay": ngay.strftime("%d/%m"), "anh": 1, "dong": [{"stt": 1, "ma": w.tp, "ten": TEN, "so": so, "hong": hong, "giao": giao}]}]}]}


def _chuyen(ma):
	return frappe.db.sql_list("""select s.name from `tabStock Entry` s join `tabStock Entry Detail` d on d.parent = s.name
		where s.docstatus = 1 and s.purpose = 'Material Transfer' and s.vgb_so_lenh_ngay is not null and d.item_code = %s order by s.creation""", (ma,))


@ca("v1420 tờ ghi làm 3 giao 2, bán 2: kho bếp nhập 3 (Nợ kho / Có 154 990.000), chuyển 2 (660.000), hoá đơn trừ 2 (Nợ 632 660.000), còn 1 ở kho bếp; chạy lại không ghi thêm")
@_sach_may
def _tron():
	w = _tiem()
	hd = _ban(w, 2)
	giay = _giay(w, 3, {"SALES": 2})
	kq = M.chay(chi_hd=[hd.name], dem={w.tp: 3}, commit=False, giay=giay)
	la("ghi theo tờ, không ghi thêm theo số bán", (kq["giay"]["lam"], kq["da"], kq["chua"], kq["giay"]["lech"], kq["hd"]), ({w.tp: 3.0}, {}, {}, {}, 1))
	la("tồn kho bếp, kho nhận, nguyên liệu", (_ton(w.tp, w.tong), _ton(w.tp, w.kho_tp), _ton(w.nvl, w.bep)), (1.0, 0.0, 1010.0))
	sx, ch = _phieu_may(w.tp), _chuyen(w.tp)
	la("một phiếu sản xuất, một phiếu chuyển", (len(sx), len(ch)), (1, 1))
	tk_bep = frappe.db.get_value("Warehouse", w.tong, "account")
	gl = _gl("Stock Entry", sx[0])
	la("nhập kho bếp: Nợ kho bếp, Có 154", (_so(gl, tk_bep), _so(gl, w.tk154)), (990000.0, -990000.0))
	gl = _gl("Stock Entry", ch[0])
	la("chuyển: Nợ kho nhận, Có kho bếp", (_so(gl, w.tk_tp), _so(gl, tk_bep)), (660000.0, -660000.0))
	la("hai phiếu mang ngày của tờ", {str(frappe.db.get_value("Stock Entry", n, M.O_GIAY_NGAY)) for n in (sx[0], ch[0])}, {today()})
	dung("phiếu nói rõ theo tờ", "theo Sổ lệnh bếp ngày" in (frappe.db.get_value("Stock Entry", sx[0], "remarks") or ""))
	hd.reload()
	la("hoá đơn đã trừ kho", hd.vgb_chua_tru_kho, 0)
	kq = M.chay(chi_hd=[hd.name], dem={w.tp: 3}, commit=False, giay=giay)
	la("chạy lại", (kq["giay"]["lam"], kq["giay"]["phieu"], kq["da"], len(_phieu_may(w.tp))), ({}, [], {}, 1))


@ca("v1420 đêm trước ghi theo số bán 1, tờ tới muộn ghi làm 3 giao 2: chỉ nhập thêm 2, chuyển thêm 1; tờ hôm nay không bị trừ nhầm số của tờ hôm qua")
@_sach_may
def _muon():
	w = _tiem()
	hd = _ban(w, 1)
	la("chưa có tờ: ghi theo số bán", M.chay(chi_hd=[hd.name], dem={}, commit=False, giay={"cac": [], "kho_bep": w.tong, "tu": today()})["da"], {(w.tp, w.kho_tp): 1.0})
	qua = add_days(today(), -1)
	frappe.db.sql("update `tabStock Entry` set posting_date = %s where name = %s", (qua, _phieu_may(w.tp)[0]))
	kq = M.chay(chi_hd=[hd.name], dem={}, commit=False, giay=_giay(w, 3, {"SALES": 2}, qua))
	la("thêm phần thiếu", (kq["giay"]["lam"], len(kq["giay"]["phieu"]), kq["giay"]["lech"]), ({w.tp: 2.0}, 1, {}))
	la("kho bếp 1, kho nhận 1", (_ton(w.tp, w.tong), _ton(w.tp, w.kho_tp)), (1.0, 1.0))
	kq = M.chay(chi_hd=[hd.name], dem={}, commit=False, giay=_giay(w, 2, {"SALES": 0}))
	la("tờ hôm nay ghi đủ 2", kq["giay"]["lam"], {w.tp: 2.0})


@ca("v1420 không được ghi: trước ngày bắt đầu, dòng chưa ghi giao, bánh đã kiểm kê, phiếu máy bị kế toán huỷ; dòng chưa rõ vẫn ghi theo số bán để hoá đơn không kẹt")
@_sach_may
def _khong_ghi():
	w = _tiem()
	hd = _ban(w, 1)
	r = G.chay(today(), False, _giay(w, 3, {"SALES": 2}, tu=add_days(today(), 2)))
	la("trước ngày bắt đầu: chỉ tính thử", (r["lam"], r["phieu"], r["ro"], len(_phieu_may(w.tp))), ({}, [], {}, 0))
	dung("nói số trên tờ, không hứa ghi được: %r" % r["lech"], "theo tờ cần nhập thêm 3, chuyển Sales 2; chưa kiểm nguyên liệu" in r["lech"][(w.tp, "")][1])
	kq = M.chay(chi_hd=[hd.name], dem={}, commit=False, giay=_giay(w, 3, {}))
	la("chưa ghi giao: theo số bán", (kq["giay"]["lam"], kq["da"], kq["hd"]), ({}, {(w.tp, w.kho_tp): 1.0}, 1))
	la("có dòng lệch", kq["giay"]["lech"][(w.tp, "")][1], T.LD_CHUA_GIAO)
	r = G.chay(today(), False, _giay(w, 3, {"SALES": 2}))
	la("ghi nốt", r["lam"], {w.tp: 2.0})
	frappe.get_doc("Stock Entry", r["phieu"][0]).cancel()
	r = G.chay(today(), False, _giay(w, 3, {"SALES": 2}))
	la("phiếu chuyển bị huỷ: không lập lại", (r["lam"], r["phieu"]), ({}, []))
	kk = frappe.get_doc({"doctype": "Stock Reconciliation", "company": w.ct, "purpose": "Stock Reconciliation", "set_posting_time": 1, "posting_date": today(),
		"posting_time": frappe.utils.nowtime(), "expense_account": w.tk632,
		"items": [{"item_code": w.tp, "warehouse": w.tong, "qty": 5, "valuation_rate": 330000}]})
	kk.insert(ignore_permissions=True)
	kk.submit()
	r = G.chay(today(), False, _giay(w, 9, {"SALES": 5}))
	la("đã kiểm kê bánh: không ghi", (r["lam"], r["phieu"], r["ro"]), ({}, [], {}))
	dung("nêu lý do", "đã kiểm kê bánh này" in r["lech"][(w.tp, "")][1])


@ca("v1420 ô ngày để trống: chỉ chạy thử, không phiếu nào theo tờ, không lưu dấu đã ghi, bánh vẫn ghi theo số bán; nêu chỗ chặn đã biết")
@_sach_may
def _de_trong():
	w = _tiem()
	hd = _ban(w, 1)
	trong = dict(_giay(w, 3, {"SALES": 2}), tu=None)
	ct = frappe.db.get_value("BOM", {"item": w.tp, "is_default": 1, "docstatus": 1}, "name")
	frappe.db.set_value("BOM", ct, "is_default", 0)
	dung("chưa có công thức", M.LD_KHONG_CT in G.chay(today(), False, trong)["lech"][(w.tp, "")][1])
	frappe.db.set_value("BOM", ct, "is_default", 1)
	la("tờ không ghi giao: một dòng cho cả tờ", list(G.chay(today(), False, dict(_giay(w, 3, {}), tu=None))["lech"]), [("", "")])
	kq = M.chay(chi_hd=[hd.name], dem={}, commit=False, giay=trong)
	la("không ghi theo tờ, ghi theo số bán", (kq["giay"]["lam"], kq["giay"]["phieu"], kq["giay"]["ro"], kq["da"]), ({}, [], {}, {(w.tp, w.kho_tp): 1.0}))
	la("không phiếu chuyển, không dấu", (_chuyen(w.tp), M._da_ghi_theo_to({w.tp}, add_days(today(), -3))), ([], {}))
	dung("báo số trên tờ: %r" % kq["giay"]["lech"], "chạy thử: theo tờ cần nhập thêm 3, chuyển Sales 2; chưa kiểm nguyên liệu" in kq["giay"]["lech"][(w.tp, "")][1])


@ca("v1420 nguyên liệu chỉ đủ 1 trong 3: nhập 1, chuyển 1, phần thiếu nêu ra; nơi nhận đếm thiếu thì BC18 có dòng lệch")
@_sach_may
def _thieu():
	w = _tiem(nvl=400)
	r = G.chay(today(), False, _giay(w, 3, {"SALES": 2}))
	la("được 1, chuyển 1", (r["lam"], len(r["phieu"]), _ton(w.tp, w.tong), _ton(w.tp, w.kho_tp)), ({w.tp: 1.0}, 1, 0.0, 1.0))
	dung("lý do thiếu nguyên liệu: %r" % r["lech"], "chưa đủ nguyên liệu" in r["lech"][(w.tp, "")][1])
	la("còn 1 chưa chuyển", r["lech"][(w.tp, "SALES")][0], 1.0)
	p = frappe.get_doc("Stock Entry", r["phieu"][0])
	frappe.db.set_value("Stock Entry Detail", p.items[0].name, "vgb_sl_nhan", 0.5, update_modified=False)
	frappe.db.set_value("Stock Entry", p.name, "vgb_nhan_tt", "Nhận thiếu", update_modified=False)
	la("dòng nhận lệch", [(x["ma"], x["sl"]) for x in G.nhan_lech(today(), today()) if x["ma"] == w.tp], [(w.tp, 0.5)])


@ca("v1420 tờ hôm qua ghi 2, Kiểm bánh hôm qua 3 vì gồm bánh hỏng: các đêm sau khi tờ hết hạn đọc vẫn không nhập thêm, không trừ thêm nguyên liệu; hôm nay thiếu tờ thì vẫn ghi đủ theo Kiểm bánh, không báo bán vượt")
@_sach_may
def _dem_thu_ba():
	w = _tiem()
	_bat(M.O_TU, add_days(today(), -8))
	qua = add_days(today(), -1)
	kq = M.chay(chi_hd=[], dem={w.tp: {qua: 3}}, commit=False, giay=_giay(w, 2, {"SALES": 1}, qua))
	la("ghi 2 theo tờ", (kq["giay"]["lam"], kq["da"], _ton(w.nvl, w.bep)), ({w.tp: 2.0}, {}, 1340.0))
	het = {"cac": [], "kho_bep": w.tong, "noi": {"SALES": w.kho_tp}, "tu": add_days(today(), -3)}
	kq = M.chay(chi_hd=[], dem={w.tp: {qua: 3}}, commit=False, giay=het)
	la("tờ hết hạn đọc: không nhập thêm", (kq["da"], kq["giay"]["lech"], len(_phieu_may(w.tp)), _ton(w.nvl, w.bep)), ({}, {}, 1, 1340.0))
	kq = M.chay(chi_hd=[], dem={w.tp: {qua: 3, today(): 1}}, commit=False, giay=_giay(w, 2, {"SALES": 1}, qua))
	la("hôm nay thiếu tờ: ghi 1 theo Kiểm bánh, không báo bán vượt", (kq["da"], kq["giay"]["lech"], _ton(w.nvl, w.bep)), ({(w.tp, M._kho_kiem_banh()): 1.0}, {}, 1010.0))
	la("số đã vào kho tính đúng ngày của tờ", M._da_vao({w.tp}, getdate(qua), getdate(today())), {w.tp: {qua: 2.0, today(): 1.0}})
