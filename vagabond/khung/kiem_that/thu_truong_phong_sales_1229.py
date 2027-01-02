# -*- coding: utf-8 -*-
"""v1229 trên ERPNext thật: đếm bánh mùa và trưởng phòng Sales ảo.

Câu tầng khung không trả lời được: ô mới của Mùa vụ, Task có thật sau migrate không; số đếm sống qua lần lưu và đổi
đúng số cả mùa không; ai không có vai có bị chặn không; ToDo của người cũ có đóng khi chuyển việc không; đọc đơn, bill,
hộp thư ở báo cáo có đúng cột không; cả luồng có sinh dòng sổ kho hay sổ cái không (phải KHÔNG).

Mùa của ca nằm ở ngày xa, hàm tìm mùa đang chạy chỉ trả mùa của ca, không gọi Pancake, không gửi thông báo. Dữ liệu giả.
"""

import datetime
import json
from unittest.mock import patch

import frappe
from frappe.utils import add_days, cint, getdate, now_datetime, nowdate

from vagabond import dieu_hanh_sales as S, kiem_cuoi_ngay as K, kiem_kho, mua_vu as M, mua_vu_dem as D, phan_tich as pt, thong_bao
from vagabond.khung.kiem_that.nen import _DA_TAO, _mot, ca, cau_loi, chu_thu, dung, khong_nem, la, singles_rieng
from vagabond.khung.kiem_that.thu_kiem_banh_document import _bang_moi
from vagabond.khung.kiem_that.thu_quyen_bep_lam_764 import _nguoi


XA = "2041-03-05"  # ngày không bản ghi nào của site có


def _so_cai():
	return frappe.db.count("GL Entry"), frappe.db.count("Stock Ledger Entry")


def _chan(ham, *a, **k):
	try:
		ham(*a, **k)
	except (frappe.ValidationError, frappe.PermissionError) as e:
		return cau_loi(e) or type(e).__name__
	return ""


def _la_nguoi(ai, ham):
	truoc = frappe.session.user
	try:
		frappe.set_user(ai)
		return ham()
	finally:
		frappe.set_user(truoc)


def _mua():
	"""(bản ghi mùa, mã món, ngày đếm). Bếp làm 100, khách đặt 10 cái quá hẹn chưa giao và 20 cái giao ngày mai."""
	b, _ma = _bang_moi()
	ngay = str(b.ngay)
	ma = frappe.get_doc({"doctype": "Item", "item_code": "BASS-KT1229-" + chu_thu(6).upper(), "item_name": "Bánh mùa thử", "item_group": _mot("Item Group", {"is_group": 0}),
		"stock_uom": _mot("UOM", {}), "is_stock_item": 0, "is_sales_item": 1}).insert(ignore_permissions=True)
	_DA_TAO.append((ma.doctype, ma.name))
	qua, mai = str(add_days(ngay, -1)), str(add_days(ngay, 1))
	doc = frappe.get_doc({"doctype": M.DT, "ten_mua": "Mua thu " + chu_thu(8), "tinh_trang": "Dang ban", "tu_ngay": add_days(ngay, -5), "den_ngay": add_days(ngay, 5),
		"dong": [{"ma_hang": ma.name, "ten_banh": "Bánh mùa thử", "sx_dau_mua": 100, "da_dat": 30}],
		"lich": [{"ngay": qua, "ma_hang": ma.name, "so_luong": 10}, {"ngay": mai, "ma_hang": ma.name, "so_luong": 20}]}).insert(ignore_permissions=True)
	_DA_TAO.append((doc.doctype, doc.name))
	return doc, ma.name, ngay


def _don(ma, ngay):
	x = lambda k, n, sl: {"id": k, "tao": str(add_days(ngay, -4)) + " 09:00:00", "tt": 1, "ngay": str(add_days(ngay, n)), "mon": {ma: sl}, "bill": 0}
	return [x("KT1229A" + ma[-6:], -1, 10), x("KT1229B" + ma[-6:], 1, 20)]


class _Ngay:
	"""Coi ngày xa của ca là hôm nay, và chỉ thấy mùa của ca."""
	def __init__(self, doc, ngay):
		g = lambda *a: getdate(*a) if a and a[0] is not None else getdate(ngay)
		luc = datetime.datetime.fromisoformat(ngay + " 21:00:00")
		self.ds = [patch.object(D, "getdate", g), patch.object(K, "getdate", g), patch.object(D, "now_datetime", lambda: luc), patch.object(M, "mua_dang_chay", lambda *a: [doc.name]),
			patch.object(kiem_kho, "_diem_co_quay", lambda: []), patch.object(frappe.db, "commit", lambda *a, **k: None)]

	def __enter__(self):
		for p in self.ds:
			p.start()

	def __exit__(self, *a):
		for p in reversed(self.ds):
			p.stop()


def _dong(doc):
	return frappe.get_doc(M.DT, doc.name).dong[0]


@ca("v1229 bánh mùa: Sales lưu số đếm là số cả mùa đi theo ngay dù lệch (v1368), lệch hẳn thì hỏi lại, đồng bộ lại không trừ thêm; người không vai bị chặn; không sinh bút toán")
def _dem():
	doc, ma, ngay = _mua()
	so_cai = _so_cai()
	la("trước khi đếm còn bán 70", cint(_dong(doc).con_thuc_te), 70)
	with _Ngay(doc, ngay):
		dung("chưa đọc đơn lần nào thì chưa cho lưu số đếm", "Đồng bộ" in _chan(D.luu, ngay, {ma: 90}))

		def dong_bo():
			d = frappe.get_doc(M.DT, doc.name, for_update=True)
			D.sau_dong_bo(d, _don(ma, ngay), ngay + " 20:50:00")
			d.save(ignore_permissions=True)
		dong_bo()
		la("đọc đơn xong, chưa đếm thì số không đổi", cint(_dong(doc).con_thuc_te), 70)
		p = D.phieu(ngay)[ma]
		la("tấm đếm không lộ số máy", (p["ket"], p["lo"][0]["so"]), (None, None))
		la("máy thấy còn phải đếm", D.con_phai_dem(ngay), ([ma], []))

		sales, la_ai = _nguoi("sales1229", ["Sales User"]), _nguoi("khong1229", [])
		dung("người không vai không lưu được số đếm", "quyền" in _la_nguoi(la_ai, lambda: _chan(K.luu_dem, "SALES", ngay, json.dumps([{"ma": ma, "so": {"mua": 1}}]))))
		la("số chưa đổi", cint(_dong(doc).con_thuc_te), 70)

		# Cửa lưu mở bảng Kiểm bánh của ngày trước, như lúc Sales đã bấm Đồng bộ. Bảng trống vì bánh mùa nằm ở mùa.
		bang = frappe.get_doc({"doctype": "Kiem Banh Ngay", "ngay": ngay}).insert(ignore_permissions=True)
		_DA_TAO.append((bang.doctype, bang.name))

		def gui(so, **k):
			return _la_nguoi(sales, lambda: K.luu_dem("SALES", ngay, json.dumps([dict({"ma": ma, "so": {"mua": so}}, **k)])))
		kq = gui(0)
		la("đếm 0 mà máy còn 100: hỏi lại, chưa ghi, không lộ số máy", (kq["hoi"], kq["vua"], D.phieu(ngay)[ma]["ket"], cint(_dong(doc).con_thuc_te)), ([{"ma": ma, "ten": "Bánh mùa thử", "dem": 0}], [], None, 70))
		with patch.object(D, "_khai", lambda d: ([{"ma_hop": ma, "ma_banh": "KT1229-RUOT", "so_luong": 1}], [])):
			nhac = gui(0)["hoi"][0].get("nhac") or ""
		la("v1379 món là hộp đang bán: nhắc đếm hộp chưa xếp bánh và web sẽ ngưng, vẫn chưa ghi", ("chưa xếp bánh" in nhac, "web ngưng bán" in nhac, cint(_dong(doc).con_thuc_te)), (True, True, 70))
		kq = gui(0, chac=1)
		la("người đếm xác nhận thì vào luôn, quản lý được nhắc", (kq["hoi"], kq["vua"], cint(_dong(doc).con_thuc_te), {x["ma"]: x for x in D.tinh_hinh()}[ma]["lech_han"]), ([], [ma], -30, 1))
		la("Sales đếm lại 90: không hỏi, vào ngay", (gui(90)["hoi"], cint(_dong(doc).con_thuc_te)), ([], 60))
		k = D.phieu(ngay)[ma]["ket"]
		la("vẫn so với số máy gốc", (k["dem"], k["may"], k["lech"], k["cho"]), (90, 100, -10, 0))
		for lan in (1, 2):
			dong_bo()
			la("đồng bộ lại lần %d vẫn 60" % lan, cint(_dong(doc).con_thuc_te), 60)
		th = {x["ma"]: x for x in D.tinh_hinh()}[ma]
		la("mọi màn khác đọc cùng số", (th["con"], th["lech_han"], th["dem_cu"]), (60, 0, ""))
		dem = lambda: len(frappe.get_doc(M.DT, doc.name).chot_ton)
		mai = str(add_days(ngay, 1))
		for go in (0, 1):
			dung("Sales không sửa, không gỡ được số đếm ở ô Tồn đầu", "quản lý Sales" in _la_nguoi(sales, lambda: _chan(M.dat_ton_dau, doc.name, mai, ma, 999, go)))

		def tren_desk():
			d = frappe.get_doc(M.DT, doc.name)
			d.set("chot_ton", [])
			d.save()
		dung("trên Desk cũng vậy", "quản lý Sales" in _la_nguoi(sales, lambda: _chan(tren_desk)))

		def sua_so():
			d = frappe.get_doc(M.DT, doc.name)
			d.chot_ton[0].so_luong = 999
			d.save()
		dung("sửa riêng số trên Desk cũng chặn", "quản lý Sales" in _la_nguoi(sales, lambda: _chan(sua_so)))

		def ghi_chu():
			d = frappe.get_doc(M.DT, doc.name)
			d.dong[0].ghi_chu = "KT1229"
			d.save()
		_la_nguoi(sales, lambda: khong_nem("Sales sửa ô khác trên Desk vẫn lưu được", ghi_chu))
		_la_nguoi(sales, lambda: khong_nem("Sales bấm Đồng bộ vẫn được", dong_bo))
		la("số còn nguyên", (cint(_dong(doc).con_thuc_te), dem()), (60, 1))
		_la_nguoi(sales, lambda: khong_nem("Sales gõ ô ngày khác", lambda: M.dat_ton_dau(doc.name, str(add_days(ngay, 3)), ma, 999)))
		la("ô Sales gõ chỉ đổi bảng ngày, không đổi số cả mùa", cint(_dong(doc).con_thuc_te), 60)
		_la_nguoi(sales, lambda: khong_nem("Sales gỡ ô mình gõ", lambda: M.dat_ton_dau(doc.name, str(add_days(ngay, 3)), ma, 0, 1)))
		_la_nguoi(sales, lambda: khong_nem("Sales đếm và lưu bình thường", lambda: D.luu(ngay, {ma: 90})))
		la("vẫn 60", (cint(_dong(doc).con_thuc_te), dem()), (60, 1))

		def cho_nhan(so):
			D.luu(ngay, {ma: so}, (ma,))
			d = frappe.get_doc(M.DT, doc.name)
			d.chot_ton[0].cho_chot = 1
			d.flags.vgb_dem = True
			d.save(ignore_permissions=True)
		from vagabond.patches import v1368_so_dem_mua as va
		for so, con, nhan in ((90, 60, [ma]), (0, 70, [])):
			cho_nhan(so)
			la("dòng cũ đang chờ: web theo số máy, app báo đếm lại", (cint(_dong(doc).con_thuc_te), "chưa được tính" in {x["ma"]: x for x in D.tinh_hinh()}[ma]["dem_cu"]), (70, True))
			la("bản vá, đếm %d" % so, (va.execute([doc.name]), cint(_dong(doc).con_thuc_te)), (nhan, con))
			la("chạy lại không đổi", (va.execute([doc.name]), cint(_dong(doc).con_thuc_te)), ([], con))
		D.luu(ngay, {ma: None})
		la("xoá lần đếm thì về số máy", (cint(_dong(doc).con_thuc_te), D.con_phai_dem(ngay)[0]), (70, [ma]))
	la("không sinh dòng sổ cái, sổ kho nào", _so_cai(), so_cai)


@ca("v1270 bánh mùa trước còn bán sang mùa này, chưa ai ghi số làm: có trong tấm đếm, đếm là ra số còn thật; đếm hết sạch thì thôi nhắc")
def _mua_truoc():
	doc, ma, ngay = _mua()
	so_cai, mai = _so_cai(), str(add_days(ngay, 1))
	d = frappe.get_doc(M.DT, doc.name)
	d.dong[0].sx_dau_mua = 0
	d.save(ignore_permissions=True)
	with _Ngay(doc, ngay):
		d = frappe.get_doc(M.DT, doc.name, for_update=True)
		D.sau_dong_bo(d, _don(ma, ngay), ngay + " 20:50:00")
		d.save(ignore_permissions=True)
		xem = lambda: {x["ma"]: x for x in D.tinh_hinh()}[ma]
		la("số máy là số đã bán đổi dấu", cint(_dong(doc).con_thuc_te), -30)
		la("vẫn phải đếm, chưa rõ còn bao nhiêu", (D.con_phai_dem(ngay), ma in D.phieu(ngay), xem()["chua_so"], xem()["con"], xem()["dem_cu"]), (([ma], []), True, 1, 0, "chưa đếm lần nào"))
		for so in (0, 35):
			la("lần đầu đếm %d: không hỏi" % so, D.luu(ngay, {ma: so})[1], [])
			k = D.phieu(ngay)[ma]["ket"]
			la("vào số ngay, không báo lệch", (k["lech"], k["cho"], k["dau"], "chưa ghi số bánh làm" in (k.get("phu") or "")), (0, 0, 1, True))
			la("%d trừ 30 đang giữ" % so, (cint(_dong(doc).con_thuc_te), xem()["chua_so"], xem()["dem_cu"]), (so - 30, 0, ""))
		la("món không mở bán trên web mùa này thì không nói đang bán trên web", xem()["tren_web"], 0)
		la("ngày mai còn bánh thì vẫn nhắc đếm", D.con_phai_dem(mai), ([ma], []))
		D.luu(ngay, {ma: 30})
		D.luu(ngay, {ma: 35})

		def huy_het():
			d = frappe.get_doc(M.DT, doc.name, for_update=True)
			d.dong[0].da_dat = 0
			d.set("lich", [])
			D.sau_dong_bo(d, [], ngay + " 20:55:00")
			d.save(ignore_permissions=True)
		frappe.db.savepoint("kt1270")
		huy_het()
		la("khách huỷ hết: 35 cái trong tủ vẫn thấy, mai vẫn nhắc đếm", (cint(_dong(doc).con_thuc_te), xem()["con"], ma in D.phieu(ngay), D.con_phai_dem(mai)), (35, 35, True, ([ma], [])))
		frappe.db.rollback(save_point="kt1270")
		frappe.clear_document_cache(M.DT, doc.name)
		D.luu(ngay, {ma: 30})
		la("hết sạch thì mai thôi nhắc, tấm đếm vẫn mở được món", (cint(_dong(doc).con_thuc_te), D.con_phai_dem(mai), ma in D.phieu(mai)), (0, ([], []), True))
	la("không sinh dòng sổ cái, sổ kho nào", _so_cai(), so_cai)


def _bang_sang(ma):
	return pt.nhan_dinh_mua([{"mua": "KT1229", "ten_mua": "Mùa thử", "ma": ma, "ten": "Bánh mùa thử", "hinh": "", "con": 60, "nhip": 2.0, "thua": 50, "ngay_con": 5,
		"den_ngay": nowdate(), "dem_cu": "", "lech_han": 0, "tren_web": 1}])


def _mo_todo(ten):
	return frappe.get_all("ToDo", filters={"reference_type": "Task", "reference_name": ten, "status": "Open"}, pluck="allocated_to")


@ca("v1229 máy giao việc bằng Task thật: giao một lần, nhắc một lần, chuyển quản lý thì người cũ thôi phải làm, số đúng lại thì tự đóng; người nhận không tự chuyển")
def _giao():
	ma = "KT1229-" + chu_thu(6)
	a, q = _nguoi("a1229", ["Sales User"]), _nguoi("q1229", ["Sales Manager", "Sales User"])
	meta = frappe.get_meta("Task")
	dung("Task có ba ô mới", all(meta.has_field(f) for f in ("vgb_may_giao", "vgb_may_nhac", "vgb_may_len")))
	nd, tin, nay = _bang_sang(ma), [], now_datetime().replace(hour=11, minute=0)
	khoa = nd[0]["khoa"]
	that, doc_ds = pt._viec_bang_sang, frappe.get_all

	def viec_cua_ca():
		"""Câu đọc thật, thu hẹp về đúng khoá của ca ngay trong câu lọc."""
		with patch.object(frappe, "get_all", lambda dt, **k: doc_ds(dt, **dict(k, filters=dict(k["filters"], vgb_goi_y_khoa=khoa)))):
			return that()
	goc = S._viec_may
	with patch.object(S, "cai_dat", lambda: {"che_do": "giao", "tu": "2026-12-01 08:00:00"}), patch.object(S, "now_datetime", lambda: nay), \
			patch.object(pt, "_doc_bang", lambda: None), patch.object(pt, "_xep_dung", lambda: None), patch.object(pt, "_nhan_dinh_mua", lambda: nd), patch.object(pt, "_viec_bang_sang", viec_cua_ca), \
			patch.object(S, "_viec_may", lambda **k: goc(**dict(k, vgb_goi_y_khoa=khoa))), \
			patch.object(S, "nguoi", lambda b=None: ([a], [q])), patch.object(S, "_dang_ca", lambda b: [a]), patch.object(thong_bao, "gui", lambda u, *k, **kw: tin.append(u) or {"gui": 1}):
		la("giao một việc", S._quet(ghi_xuong=False)["giao"], 1)
		viec = frappe.get_all("Task", filters={"vgb_goi_y_khoa": khoa}, pluck="name")
		for x in viec:
			_DA_TAO.append(("Task", x))
			frappe.db.set_value("Task", x, "creation", nay, update_modified=False)  # giờ giao theo giờ giả 11:00, không theo lúc bench chạy
		la("một Task, đúng người trong ca", (len(viec), _mo_todo(viec[0])), (1, [a]))
		la("quét lại không giao thêm", (S._quet(ghi_xuong=False)["giao"], frappe.db.count("Task", {"vgb_goi_y_khoa": khoa})), (0, 1))
		dung("người nhận không tự chuyển được", "quản lý" in _la_nguoi(a, lambda: _chan(pt.chuyen, viec[0], json.dumps([q]))))
		frappe.db.set_value("Task", viec[0], "creation", nay - datetime.timedelta(minutes=121), update_modified=False)
		tin.clear()
		S._nhac_va_len(nay)
		S._nhac_va_len(nay)
		la("nhắc đúng một lần", tin, [a])
		tin.clear()
		S._nhac_va_len(nay + datetime.timedelta(minutes=61))
		S._nhac_va_len(nay + datetime.timedelta(minutes=200))
		la("chuyển quản lý đúng một lần, người cũ thôi phải làm", (tin, _mo_todo(viec[0])), ([q], [q]))
		_la_nguoi(q, lambda: khong_nem("quản lý chuyển lại", lambda: pt.chuyen(viec[0], json.dumps([a]))))
		la("về lại Sales, vẫn một việc mở", _mo_todo(viec[0]), [a])

	# v1423: việc đếm lệch giao cho người không còn trong ca, bảng đã mất khỏi bộ nhớ đệm. Cả lượt quét phải chạy tới cùng.
	lech = pt.nhan_dinh_mua([{"mua": "KT1423-" + ma, "ten_mua": "Mùa thử", "ma": ma, "ten": "Bánh mùa thử", "hinh": "", "con": 5, "nhip": 0, "thua": 0, "ngay_con": 5,
		"den_ngay": nowdate(), "dem_cu": "", "lech_han": 1, "tren_web": 1}])
	k2, so = lech[0]["khoa"], {"mua": "KT1423-" + ma, "ma": ma, "con": 5, "dem_cu": "", "lech_han": 1, "tren_web": 1}

	def viec_lech():
		with patch.object(frappe, "get_all", lambda dt, **k: doc_ds(dt, **dict(k, filters=dict(k["filters"], vgb_goi_y_khoa=k2)))):
			return that()
	with patch.object(S, "cai_dat", lambda: {"che_do": "giao", "tu": "2026-12-01 08:00:00"}), patch.object(S, "now_datetime", lambda: nay), \
			patch.object(pt, "_doc_bang", lambda: None), patch.object(pt, "_xep_dung", lambda: None), patch.object(pt, "_nhan_dinh_mua", lambda: lech if so["lech_han"] else []), \
			patch.object(pt, "_viec_bang_sang", viec_lech), patch.object(D, "tinh_hinh", lambda: [so]), patch.object(S, "_viec_may", lambda **k: goc(**dict(k, vgb_goi_y_khoa=k2))), \
			patch.object(S, "nguoi", lambda b=None: ([], [q])), patch.object(S, "_dang_ca", lambda b: []):
		with patch.object(S, "nguoi", lambda b=None: ([], [a])):
			la("giao cho người quản lý lúc đó", S._quet(ghi_xuong=False)["giao"], 1)
		v2 = frappe.get_all("Task", filters={"vgb_goi_y_khoa": k2}, pluck="name")[0]
		_DA_TAO.append(("Task", v2))
		la("người giữ hết ca: chuyển quản lý", (S._quet(ghi_xuong=False)["tiep"], _mo_todo(v2), bool(frappe.db.get_value("Task", v2, "vgb_may_len"))), (1, [q], True))
		so["lech_han"] = 0
		la("đếm lại đúng thì tự đóng", (S._quet(ghi_xuong=False)["tu_xong"], frappe.db.get_value("Task", v2, "status"), _mo_todo(v2)), (1, "Completed", []))

	mon = {"mua": "KT1229", "ma": ma, "con": 60, "dem_cu": "", "lech_han": 0, "tren_web": 0}
	khoa_web = "mua_web_dong|%s|KT1229" % ma
	with patch.object(S, "_viec_may", lambda **k: goc(**dict(k, name=viec[0]))), patch.object(D, "tinh_hinh", lambda: [mon]):
		la("thừa thì phải có người báo xong, máy không tự đóng", S._tu_xong(), 0)
		frappe.db.set_value("Task", viec[0], {"vgb_goi_y_luat": "mua_web_dong", "vgb_goi_y_khoa": khoa_web}, update_modified=False)
		mon["dem_cu"] = "đã 2 ngày chưa đếm lại"
		la("số đếm vừa cũ mà web vẫn tắt thì chưa đóng", S._tu_xong(), 0)
		mon["tren_web"] = 1
		la("mở web rồi thì máy tự đóng", S._tu_xong(), 1)
		la("người đã xong vẫn tính vào trần trong ngày", S._da_nhan_hom_nay().get(a), 1)
		xong = [x for x in S._viec_sales() if x["name"] == viec[0]]
		la("bảng cột: việc vừa xong nằm cột Xong, vẫn ghi người làm", (len(xong), xong and xong[0]["status"], bool(xong and xong[0]["nguoi"])), (1, "Completed", True))
	t = frappe.get_doc("Task", viec[0])
	la("Task xong, ToDo đóng", (t.status, _mo_todo(viec[0]), t.completed_by), ("Completed", [], a))
	dung("đã đóng thì không chuyển nữa", "vừa đóng" in _chan(pt.chuyen, viec[0], json.dumps([q])))


@ca("v1330 vai Sales Manager cấp cho nhiều bộ phận: việc chỉ chuyển người quản phòng Sales, không ghi gì")
def _quan_ly_that():
	from vagabond import cham_cong as cc, ho_so_nhan_su as hs
	mk, nv, ql = _nguoi("mk1327", ["Sales Manager"]), _nguoi("nv1327", ["Sales User", "Sales Manager"]), _nguoi("ql1327", ["Sales User", "Sales Manager"])
	bp, truoc = {mk: "Marketing - KT", nv: "Sales - KT", ql: "Sales - KT"}, frappe.db.count("Task")
	cd = {"bo_phan": {}, "diem": [], "quyen": {ql: {"bang_cong": 1, "bo_phan": ["Sales - KT"]}}}
	# Câu SQL đọc vai là thật nhưng chỉ xét ba tài khoản giả của ca; bộ phận, quyền nhân sự cũng là của ca.
	goc = S._theo_vai
	with patch.object(S, "_theo_vai", lambda v: goc(v, chi=[mk, nv, ql])), patch.object(cc, "_cd", lambda: cd), patch.object(hs, "bo_phan_cua_tk", lambda u: bp.get(u, "")), patch.object(S, "_dang_ca", lambda b: [nv, ql, mk]):
		co = S._theo_vai(("Sales Manager",))
		la("cả ba đều giữ vai trên app, không đọc thêm ai", set(co), {mk, nv, ql})
		la("chỉ người quản phòng Sales nhận việc chuyển lên", S.nguoi(datetime.datetime.fromisoformat(XA + " 11:00:00")), ([nv], [ql]))
	la("không sinh việc", frappe.db.count("Task"), truoc)


@ca("v1229 báo cáo của giám đốc chạy được trên cột thật, đủ năm dòng, không ghi gì; Sales không mở và không đổi công tắc được")
def _bao_cao():
	from vagabond import cham_cong as cc
	sales, gd = _nguoi("s1229", ["Sales User"]), _nguoi("gd1229", ["Giám đốc"])
	truoc = frappe.db.count("Task"), _so_cai()
	loi, goc, khach, theo_vai, dang_ca, sql, doc_that = [], S._viec_may, S.khach_cho_lau, S._theo_vai, S._dang_ca, frappe.db.sql, []
	xa = datetime.datetime.fromisoformat(XA + " 11:00:00")

	def ghi_lai(q, *a, **k):
		if "tabSingles" in str(q) and any("'%s'" % cc.DT_CD in x for x in (str(q), repr((a, k)))):
			doc_that.append(str(q)[:80])
		return sql(q, *a, **k)

	# Chỉ đọc phạm vi của ca: ngày xa chưa có đơn nào, hội thoại và Task mang khoá không ai có. Cột, vai, câu SQL vẫn là thật.
	# Chọn người: lịch của ngày xa, vai chỉ xét hai tài khoản của ca, Cài đặt nhân sự riêng của ca; ghi_lai chứng minh không đọc cài đặt thật.
	with patch.object(frappe.db, "sql", ghi_lai), singles_rieng(cc.DT_CD), patch.object(S, "_theo_vai", lambda v: theo_vai(v, chi=[sales, gd])), \
			patch.object(S, "_dang_ca", lambda b: dang_ca(xa)), patch.object(S, "nowdate", lambda: XA), patch.object(S, "khach_cho_lau", lambda: khach(chi=["KT1229-khong-co"])), patch.object(S, "_viec_may", lambda **k: goc(**dict(k, vgb_goi_y_khoa="KT1229|khong|co"))), \
			patch.object(M, "mua_dang_chay", lambda *a: []), patch.object(frappe, "log_error", lambda *a, **k: loi.append(str(a) + str(k))):
		kq = _la_nguoi(gd, lambda: khong_nem("báo cáo", S.bao_cao)) or {}
		la("không phần nào đọc hỏng", loi, [])
		la("đủ năm dòng, không dòng nào hỏng", (len(kq.get("dong") or []), [(x["ten"], x["chu"]) for x in kq.get("dong") or [] if x["chu"].startswith("Chưa đọc")]), (5, []))
		la("đủ bốn ô số, bốn cột việc, không phần nào hỏng", ([x["phu"] for x in kq.get("o") or [] if x["so"] == "?"], len(kq.get("o") or []), [c["k"] for c in kq.get("cot") or []]), ([], 4, ["cho", "giao", "lam", "xong"]))
		dung("Sales không mở được", _la_nguoi(sales, lambda: _chan(S.bao_cao)))
		dung("Sales không đổi được công tắc", "Giám đốc" in _la_nguoi(sales, lambda: _chan(S.dat_che_do, "giao")))
		la("hàm chọn người chạy trên bảng lịch thật", khong_nem("người nhận", lambda: S.nguoi(xa)), ([], []))
	la("không đọc Cài đặt nhân sự thật", doc_that, [])
	la("không sinh việc, bút toán", (frappe.db.count("Task"), _so_cai()), truoc)
