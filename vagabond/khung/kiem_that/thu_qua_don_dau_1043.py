"""v1043 bench: quà cho đơn đặt đầu tiên của mùa trên ERPNext thật (anh Việt 25/12/2026).

Đi đúng đường thật: lượt đồng bộ đơn của mùa (mua_vu._keo_that) kéo đơn từ một kho đơn GIẢ trong bộ nhớ, chia suất,
việc nền viết dòng quà, màn Kiểm bánh theo mùa và trang khách đọc lại. Bản vá v1043 chạy thật execute().

Dữ liệu GIẢ, cách ly (H8 loại 15): mùa, món, đơn của ca; mùa đặt mười năm sau; hàm đọc quà của trang khách nhận đúng
danh sách mùa của ca; mùa thật được chứng minh giữ nguyên bằng số đếm và mốc sửa cuối."""
import copy
from contextlib import ExitStack, contextmanager
from types import SimpleNamespace
from unittest.mock import patch

import frappe

from vagabond import mua_vu as mv
from vagabond import qua_don_dau as q
from vagabond.khung.kiem_that.nen import ca, dung, la
from vagabond.khung.kiem_that.thu_mua_vu_web_693 import _mon
from vagabond.patches import v1043_hop_tet_eau_de_mui as V

TEN = "Mua Kiem Thu Qua 1043"
QUA = "khăn thử 1043"
DONG = "Tặng " + QUA


class _KhoDon:
	"""Nơi giữ đơn giả: đủ đọc một đơn, sửa một đơn, như API đơn."""

	def __init__(self):
		self.don, self.put_lan, self.hong = {}, [], set()

	def them(self, ma, luc, hang, status=1, note=""):
		self.don[ma] = {"id": ma, "display_id": "S-" + ma, "status": status, "inserted_at": luc, "note": note, "note_print": "",
			"estimate_delivery_date": "2036-01-10T03:00:00", "bill_full_name": "Khách Thử",
			"items": [{"quantity": 1, "variation_info": {"display_id": hang, "name": "Hộp Thử 1043"}}]}

	def get(self, url, **k):
		ma = url.rsplit("/", 1)[1]
		if ma in self.hong:
			return SimpleNamespace(status_code=500, json=lambda: {})
		o = self.don.get(ma)
		return SimpleNamespace(status_code=200 if o else 404, json=lambda: {"data": copy.deepcopy(o)})

	def put(self, url, json=None, **k):
		ma = url.rsplit("/", 1)[1]
		self.put_lan.append(ma)
		self.don[ma].update(json)
		return SimpleNamespace(status_code=200)


def _that():
	r = frappe.db.sql("select count(*), max(modified) from `tabVagabond Mua Vu` where name != %s", (TEN,))[0]
	return int(r[0]), str(r[1] or "")


@contextmanager
def _canh(kho, xep):
	with ExitStack() as st:
		for p in (patch.object(frappe.db, "commit", lambda *a, **k: None), patch.object(frappe.db, "rollback", lambda *a, **k: None),
				patch.object(mv, "_keo_don", lambda *a: copy.deepcopy([o for o in kho.don.values() if not o.get("an")])),
				patch.object(q, "_mang", lambda: (kho, frappe._dict(pancake_shop_id="1"), "THU")),
				patch("vagabond.pancake_nhip.con_nghi", lambda: False),
				patch.object(frappe, "enqueue", lambda ham, **k: xep.append((ham, k)))):
			st.enter_context(p)
		yield


def _mua(ma, **them):
	return frappe.get_doc(dict({"doctype": mv.DT, "ten_mua": TEN, "tinh_trang": "Dang ban", "tu_ngay": "2036-01-01", "den_ngay": "2036-01-31",
		"dong": [{"ma_hang": ma, "ten_banh": "Hộp Thử 1043", "sx_dau_mua": 50, "nhom_web": V.TEN_CU}]}, **them))


def _suat(cot="trang_thai"):
	return {r.pancake_id: r[cot] for r in frappe.get_all(q.DT, filters={"mua": TEN}, fields=["pancake_id", cot])}


@ca("v1043 bench: đồng bộ đơn mùa chia suất theo giờ đặt chung web và Sales, viết dòng quà một lần, huỷ thì chuyển suất, đủ suất thì màn và trang khách biết")
def _():
	that = _that()
	ma = _mon("BASS-KIEM-1043-A", "Hộp Thử 1043", 100000) or "BASS-KIEM-1043-A"
	loi = ""
	try:
		_mua(ma, qua_ten=QUA, qua_ma_hang=ma, qua_so_don=0).insert(ignore_permissions=True)
	except frappe.ValidationError as e:
		loi = str(e)
	dung("khai quà mà số đơn 0 thì báo: " + loi[:60], "Số đơn được tặng" in loi)
	doc = _mua(ma, qua_ten=QUA, qua_ma_hang=ma, qua_so_don=2, qua_truoc_ngay="2035-12-30").insert(ignore_permissions=True)
	kho, xep = _KhoDon(), []
	# Giờ trong đơn là UTC: 16:59:59 ngày 29/12 là 23:59:59 giờ Việt Nam.
	kho.them("K1", "2035-12-01T03:00:00", ma, note="Giao cổng sau")
	kho.them("K2", "2035-12-02T03:00:00", ma)
	kho.them("K3", "2035-12-29T16:59:59", ma)
	kho.them("K4", "2035-12-29T17:00:00", ma)
	kho.them("K5", "2035-11-01T03:00:00", ma, status=6)
	# K3 là đơn web, khách bấm gửi trước mọi đơn khác.
	w = frappe.get_doc({"doctype": "Vagabond Don Web", "name": "KIEM-1043-WEB", "pancake_id": "K3"})
	w.db_insert(ignore_if_duplicate=True)
	frappe.db.sql("update `tabVagabond Don Web` set creation='2035-11-20 08:00:00' where name=%s", (w.name,))
	chay = lambda: (doc.reload(), mv._keo_that(doc, TEN, None, "THU"))[1]  # noqa: E731
	with _canh(kho, xep):
		b = chay()
		la("hai suất: đơn web sớm nhất rồi K1", _suat(), {"K1": q.GIU, "K3": q.GIU})
		la("nguồn đơn", _suat("nguon"), {"K1": "Sales", "K3": "Web"})
		la("màn Kiểm bánh theo mùa", (b["qua"]["da"], b["qua"]["so"], b["qua"]["con"], b["qua"]["ten"]), (2, 2, 0, QUA))
		la("xếp một việc nền", [x[0] for x in xep], ["vagabond.qua_don_dau.ghi_chu"])
		# v1161: thẻ Tạo đơn. Hai suất đã hết: đơn mới không hứa quà, đơn đang sửa đã giữ suất thì vẫn thấy.
		la("thẻ, đơn mới", q.cho_the(None, [TEN]), [])
		la("thẻ, đơn đang sửa", ([x["co_suat"] for x in q.cho_the("K1", [TEN])], q.cho_the("K2", [TEN])), ([1], []))
		frappe.db.set_value(mv.DT, TEN, "qua_so_don", 5, update_modified=False)
		la("thẻ, còn suất", [(x["ma_hang"], x["con"], x["dong"]) for x in q.cho_the(None, [TEN])], [(ma, 3, DONG)])
		frappe.db.set_value(mv.DT, TEN, {"qua_so_don": 5, "tinh_trang": "Da dong"}, update_modified=False)
		la("thẻ, mùa đã đóng", q.cho_the(None, [TEN]), [])
		frappe.db.set_value(mv.DT, TEN, {"qua_so_don": 2, "tinh_trang": "Dang ban"}, update_modified=False)
		q.ghi_chu(TEN)
		la("dòng quà, giữ chữ Sales", (kho.don["K1"]["note"], kho.don["K1"]["note_print"], kho.don["K3"]["note"], kho.don["K2"]["note"]), ("Giao cổng sau\n" + DONG, DONG, DONG, ""))
		chay()
		q.ghi_chu(TEN)
		la("chạy lại không ghi thêm", sorted(kho.put_lan), ["K1", "K3"])
		kho.don["K1"]["note"] = "Sales đã xoá dòng quà"
		chay()
		q.ghi_chu(TEN)
		la("Sales xoá tay thì không viết lại", kho.don["K1"]["note"], "Sales đã xoá dòng quà")
		# Huỷ K1: suất sang K2. K4 trễ hạn không bao giờ được.
		kho.don["K1"]["status"] = 6
		kho.hong.add("K2")
		chay()
		la("chuyển suất", _suat(), {"K1": q.TRA, "K3": q.GIU, "K2": q.GIU})
		q.ghi_chu(TEN)
		la("lượt lỗi được nhớ, chờ lượt sau", (_suat("ghi_chu")["K2"], _suat("lan_loi")["K2"]), (q.CHO_GHI, 1))
		kho.hong.clear()
		q.ghi_chu(TEN)
		la("lượt sau ghi được", (kho.don["K2"]["note"], _suat("lan_loi")["K2"]), (DONG, 0))
		# Codex 3: K1 huỷ lúc còn dòng quà, mở lại khi đã hết suất thì dòng quà phải mất.
		kho.don["K1"]["note"] = "Giao cổng sau\n" + DONG
		la("đơn huỷ được nhớ là còn dòng quà", _suat("ghi_chu")["K1"], q.CON_DONG)
		kho.don["K1"]["status"] = 1
		chay()
		q.ghi_chu(TEN)
		la("mở lại không có suất thì gỡ", (_suat()["K1"], _suat("ghi_chu")["K1"], kho.don["K1"]["note"], kho.don["K1"]["note_print"]), (q.TRA, q.DA_GO, "Giao cổng sau", ""))
		kho.don["K1"]["status"] = 6
		chay()
		# K3 bỏ hộp khỏi đơn: gỡ dòng quà.
		kho.don["K3"]["items"][0]["variation_info"]["display_id"] = "KHAC-1043"
		chay()
		q.ghi_chu(TEN)
		la("bỏ hộp thì gỡ dòng quà và trả suất", (kho.don["K3"]["note"], _suat()["K3"]), ("", q.TRA))
		# K2 dời ngày giao ra ngoài mùa rồi huỷ: không còn trong danh sách mùa, soát riêng từng đơn.
		kho.don["K2"]["an"] = 1
		xep.clear()
		chay()
		la("vắng mặt vẫn giữ suất", (_suat()["K2"], xep[0][1]["vang"]), (q.GIU, ["K2"]))
		q.ghi_chu(TEN, ["K2"])
		la("đơn còn sống thì giữ", _suat()["K2"], q.GIU)
		kho.don["K2"]["status"] = 7
		q.ghi_chu(TEN, ["K2"])
		la("đã xoá thì trả", _suat()["K2"], q.TRA)
	# Trang khách: hạn của ca ở năm 2035 nên còn hạn; còn suất thì giữ câu, hết suất hoặc hết hạn thì bỏ.
	la("còn suất", q.ten_qua_het([TEN]), [])
	frappe.db.set_value(mv.DT, TEN, "qua_truoc_ngay", "2020-01-01", update_modified=False)
	la("hết hạn", q.ten_qua_het([TEN]), [QUA])
	khoi = [{"loai": "thong_bao", "tieu_de": "Hộp Thử", "noi_dung": DONG + " cho 2 đơn"}]
	with patch.object(q, "ten_qua_het", lambda: [QUA]):
		la("câu quà biến mất", q.khoi_cho_web(khoi)[0], {"loai": "thong_bao", "tieu_de": "Hộp Thử", "noi_dung": ""})
	la("mùa thật giữ nguyên", _that(), that)


@ca("v1043 bench: dòng quà vào đơn ERP thật bằng một lần khoá, giữ chữ Sales vừa lưu, viết lại không thêm; gỡ trả về như cũ")
def _():
	from vagabond import cua_don as C
	from vagabond.khung.kiem_that import thu_so_don_erp_965 as T

	with T._canh():
		ma = T._banh(100000)
		pid = C.tao({"bill_full_name": "Khách Thử", "bill_phone_number": "0900000043", "note": "cổng trước", "estimate_delivery_date": T.NGAY + "T03:00:00",
			"received_at_shop": True, "items": [{"variation_id": ma, "quantity": 1}]}, trang_thai=1)["id"]
		cu = C.doc(pid)
		C.sua(pid, {"note": "cổng sau"})
		la("viết", q._sua_ghi_chu(pid, cu, True, DONG), True)
		o = C.doc(pid)
		la("giữ chữ Sales lưu sau lúc máy đọc", (o["note"], o["note_print"]), ("cổng sau\n" + DONG, DONG))
		la("tiền và món không đổi", (o["total_price_after_sub_discount"], len(o["items"])), (cu["total_price_after_sub_discount"], len(cu["items"])))
		moc = frappe.db.get_value(C.DT, pid, "modified")
		q._sua_ghi_chu(pid, cu, True, DONG)
		la("viết lại không ghi thêm", frappe.db.get_value(C.DT, pid, "modified"), moc)
		q._sua_ghi_chu(pid, cu, False, DONG)
		la("gỡ", (C.doc(pid)["note"], C.doc(pid)["note_print"]), ("cổng sau", ""))


@ca("v1043 bench: bản vá đổi tên thẻ và khai quà đúng một lần, ô người đã đổi thì giữ, mùa đã đóng không chạm")
def _():
	that = _that()
	ma = _mon("BASS-KIEM-1043-B", "Hộp Thử 1043 B", 100000) or "BASS-KIEM-1043-B"
	_mua(ma).insert(ignore_permissions=True)
	o = lambda: (frappe.db.get_value("Vagabond Mua Vu Dong", {"parent": TEN, "ma_hang": ma}, "nhom_web"),) + tuple(  # noqa: E731
		str(x or "") for x in frappe.db.get_value(mv.DT, TEN, ["qua_ten", "qua_ma_hang", "qua_so_don", "qua_truoc_ngay"]))
	with patch.object(V, "MA", ma), patch.object(V, "QUA", dict(V.QUA, qua_ma_hang=ma)):
		frappe.db.set_value(mv.DT, TEN, "tinh_trang", "Da dong", update_modified=False)
		V.execute()
		la("mùa đã đóng", o()[0], V.TEN_CU)
		frappe.db.set_value(mv.DT, TEN, "tinh_trang", "Dang ban", update_modified=False)
		V.execute()
		la("đổi tên và khai quà", o(), (V.TEN_MOI, "khăn bandana", ma, "150", "2026-12-30"))
		frappe.db.set_value(mv.DT, TEN, "qua_so_don", 200, update_modified=False)
		frappe.db.set_value("Vagabond Mua Vu Dong", {"parent": TEN, "ma_hang": ma}, "nhom_web", "Tên Marketing đổi", update_modified=False)
		V.execute()
		la("chạy lại giữ ô người đã đổi", (o()[0], o()[3]), ("Tên Marketing đổi", "200"))
	frappe.get_doc(mv.DT, TEN).save(ignore_permissions=True)
	la("mùa thật giữ nguyên", _that(), that)


@ca("v1161 bench: đơn ERP giữ suất thì có thêm một món khăn 0 đ, tiền khách không đổi, hoá đơn và đơn đặt trước nhận đúng dòng; bản vá đổi đơn cũ")
def _():
	from vagabond import ban_hang as B
	from vagabond import cua_don as C
	from vagabond.khung.kiem_that import thu_so_don_erp_965 as T
	from vagabond.patches import v1161_mon_qua_hop_tet as V2

	that = _that()
	hop, khan = _mon("BASS-KIEM-1161-H", "Hộp Thử 1161", 100000), _mon("BPKG-KIEM-1161-K", "Khăn Thử 1161", 60000)
	_mua(hop, qua_ten=QUA, qua_ma_hang=hop, qua_so_don=5).insert(ignore_permissions=True)
	with T._canh():
		pid = C.tao({"bill_full_name": "Khách Thử", "bill_phone_number": "0900000043", "note": "cổng trước", "estimate_delivery_date": T.NGAY + "T03:00:00",
			"received_at_shop": True, "items": [{"variation_id": hop, "quantity": 2}]}, trang_thai=1)["id"]
		goc = C.doc(pid)
		with patch("vagabond.pancake_nhip.con_nghi", lambda: False), patch.object(frappe.db, "rollback", lambda *a, **k: None), \
				patch.object(q, "_mang", lambda: (C.qua(None), frappe._dict(pancake_shop_id="1"), "THU")):
			q._giu_suat(TEN, goc, 2000000000, False)
			q.ghi_chu(TEN)
			la("chưa khai món quà: dòng ghi chú", (C.doc(pid)["note_print"], len(C.doc(pid)["items"])), (DONG, 1))
			with patch.object(V2, "MA", hop), patch.object(V2, "MON", khan):
				V2.execute()
			la("bản vá", (frappe.db.get_value(mv.DT, TEN, "qua_mon"), _suat("ghi_chu")), (khan, {pid: q.CHO_GHI}))
			la("bản vá chạy lại không đổi gì", V2.ap(hop, khan), {"mua": 0, "don": 0})
			q.ghi_chu(TEN)
			o = C.doc(pid)
			la("một món khăn thay ghi chú", ([(x["variation_id"], x["quantity"]) for x in o["items"]], o["note"], o["note_print"], _suat("ghi_chu")),
				([(hop, 2), (khan, 1)], "cổng trước", "", {pid: q.DA_GHI}))
			la("khách phải trả không đổi", o["total_price_after_sub_discount"], goc["total_price_after_sub_discount"])
			la("khách xem đơn thấy khăn", [(m["ten"], m["sl"]) for m in q.mon_theo_don([pid, "123"])[pid]], [("Khăn Thử 1161", 1)])
			rows, thieu = B._dong_hang(o)
			la("dòng hoá đơn", ([(r["item_code"], r["qty"], r["rate"], r.get("is_free_item") or 0) for r in rows], thieu), ([(hop, 2, 100000, 0), (khan, 1, 0, 1)], []))
			C.sua(pid, {"items": [{"variation_id": hop, "quantity": 3}]})
			la("Sales sửa số hộp, khăn còn nguyên", [(x["variation_id"], x["quantity"]) for x in C.doc(pid)["items"]], [(hop, 3), (khan, 1)])
			# Đơn cũ bên Pancake giữ ghi chú, hoá đơn vẫn có khăn; suất đã trả thì không.
			cu = {"id": "KIEM1161", "status": 1, "items": [{"quantity": 1, "variation_info": {"display_id": hop, "retail_price": 100000}}]}
			q._giu_suat(TEN, cu, 2000000000, False)
			la("đơn Pancake", [(r["item_code"], r["rate"]) for r in B._dong_hang(cu)[0]], [(hop, 100000), (khan, 0)])
			q._tra_suat(TEN, "KIEM1161", cu)
			la("đơn Pancake trả suất", [r["item_code"] for r in B._dong_hang(cu)[0]], [hop])
			frappe.db.set_value(q.DT, {"mua": TEN, "pancake_id": "KIEM1161"}, "ghi_chu", q.KHONG_CAN)
			q._tra_suat(TEN, pid, dict(C.doc(pid)))
			q.ghi_chu(TEN)
			la("trả suất thì gỡ khăn", [x["variation_id"] for x in C.doc(pid)["items"]], [hop])
	la("mùa thật giữ nguyên", _that(), that)


@ca("v1161 bench: hoá đơn có khăn tặng ghi sổ: khách trả đúng tiền hộp, xuất kho cả hai, giá vốn hộp vào 632, giá mua khăn vào chi phí biếu tặng")
def _():
	from erpnext.stock.doctype.stock_entry.stock_entry_utils import make_stock_entry

	from vagabond import ban_hang as B
	from vagabond import hach_toan_kho as hk
	from vagabond.khung.kiem_that import nen
	from vagabond.khung.kiem_that import thu_hach_toan_kho_542 as K

	hop, khan = (K._mon_thu("KT1161-%s-%s" % (x, frappe.generate_hash(length=8))) for x in "HK")
	try:
		ct, kho, _tk621, _tk154, tk632 = K._nen("KT1161-")
		tk_tang = K._tk(ct, "64181", "Chi phí biếu tặng khách hàng", "Expense")
		for ma, gia in ((hop, 40000), (khan, 25000)):
			ph = make_stock_entry(item_code=ma, qty=10, company=ct, to_warehouse=kho, rate=gia, do_not_save=True)
			K._luu(ph)
			ph.submit()
		o = {"id": "", "items": [{"quantity": 2, "variation_info": {"display_id": hop, "retail_price": 108000}},
			dict(q.dong_qua(khan, hop), variation_info={"display_id": khan, "retail_price": 60000})]}
		with patch.object(hk, "_tk_mon_tang", lambda cty: tk_tang):
			hd = K._hoa_don(ct, hop, 2)
			hd.set("items", [])
			for r in B._dong_hang(o)[0]:
				hd.append("items", r)
			hd.save()
			hd.reload()
			hd.flags.ignore_permissions = True
			la("khăn 0 đ, khách trả đúng tiền hộp", ([(d.item_code, d.rate, d.amount) for d in hd.items], hd.grand_total), ([(hop, 108000, 216000), (khan, 0, 0)], 216000))
			la("tài khoản từng dòng", [d.expense_account for d in hd.items], [tk632, tk_tang])
			hd.submit()
		hd.reload()
		gl = K._gl("Sales Invoice", hd.name)
		xuat = {r.item_code: (r.actual_qty, -r.stock_value_difference) for r in frappe.get_all("Stock Ledger Entry",
			filters={"voucher_type": "Sales Invoice", "voucher_no": hd.name, "is_cancelled": 0}, fields=["item_code", "actual_qty", "stock_value_difference"])}
		la("xuất kho", {m: x[0] for m, x in xuat.items()}, {hop: -2, khan: -1})
		dung("có giá vốn khăn", xuat[khan][1] > 0)
		la("632 chỉ có giá vốn hộp, biếu tặng đúng giá khăn", (K._so(gl, tk632), K._so(gl, tk_tang)), (round(xuat[hop][1], 2), round(xuat[khan][1], 2)))
		la("sổ cân, phải thu", (round(sum(d.debit - d.credit for d in gl), 2), hd.outstanding_amount), (0, 216000))
		# Chưa khai tài khoản, khai sai: về 632, không chặn hoá đơn.
		with nen.singles_rieng("Vagabond Settings"):
			doi = []
			for tk in ("", "Không có thật", tk_tang):
				with patch("vagabond.lib.cfg", lambda: frappe._dict(tk_chi_phi_qua_tang=tk)):
					doi.append(hk._tk_mon_tang(ct))
			la("đọc tài khoản biếu tặng", doi, ["", "", tk_tang])
	finally:
		K._tat()
