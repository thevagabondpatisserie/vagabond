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
