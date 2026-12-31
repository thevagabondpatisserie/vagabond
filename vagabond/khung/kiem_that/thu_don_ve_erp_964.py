"""v964 ca TÍCH HỢP: đơn Pancake thành đơn đặt trước ERP, nối YCSX; tin Pancake vào Chat tư vấn khách.

Trên ERPNext thật:
  1. Đơn Mới ra phiếu nháp; xác nhận thì ghi sổ; tổng = tổng Pancake đã trừ giảm giá; không có
     bút toán, không có dòng kho; chạy lại y nguyên không lập phiếu thứ hai.
  2. Phiếu sinh từ Pancake KHÔNG vào phép đếm giữ chỗ của Kiểm bánh, cùng món ở phiếu thường thì có.
  3. YCSX lập từ gợi ý đánh dấu đúng dòng; đổi số lượng thì phiếu cũ huỷ, phiếu thay thế mang dấu
     và báo Đổi sau YCSX; Đã báo bếp chốt lại; huỷ YCSX bỏ dấu.
  4. Giao xong thì đóng phiếu; huỷ đơn thì huỷ phiếu. Món thiếu mã báo lỗi ở Vận đơn, không ra phiếu.
  5. Hội thoại Pancake ghi đúng một lần vào sổ tin, giữ mã hội thoại để trả lời.

Dữ liệu giả, cách ly (H8 loại 15): khách, món, mẫu thuế của ca; Cài đặt riêng (singles_rieng); mã
Pancake, mã trang bịa. Không gọi mạng, không commit, mọi chứng từ lùi lại theo điểm lưu của nen."""

import json
import time
from unittest.mock import patch

import frappe
from frappe.utils import add_days, flt, today

from vagabond import don_ve_erp as D
from vagabond.khung.kiem_that import nen
from vagabond.khung.kiem_that.nen import ca, dung, khong_nem, la
from vagabond.khung.kiem_that.thu_cua_thue_243 import _mon
from vagabond.khung.kiem_that.thu_don_chat_erp_747 import _khach, _luu, _mau_thue

SDT = "0900000964"


def _don(pid, ma, sl=2, tt=0, ngay=None, giam=0):
	return {"id": pid, "display_id": "T964", "status": tt, "bill_full_name": "Khách Kiểm 964", "bill_phone_number": SDT,
		"estimate_delivery_date": (ngay or str(add_days(today(), 3))) + "T03:00:00", "total_discount": giam, "shipping_fee": 0,
		"items": [{"quantity": sl, "variation_info": {"display_id": ma, "name": "Bánh kiểm 964", "retail_price": 27000}}]}


def _phieu(pid):
	r = D.phieu_theo_don([pid]).get(pid)
	return frappe.get_doc("Sales Order", r.name) if r else None


class _Canh:
	"""Khách, mẫu thuế, món bếp làm của riêng ca; công tắc bật trong Cài đặt riêng."""

	def __init__(self, ma):
		ct = nen.cong_ty()
		khach = _khach()
		self.vao = [patch("vagabond.hoa_don_thue_vnd.nap_mau_thue", _mau_thue(ct)), patch("vagabond.ban_hang._cong_ty", lambda: ct),
			patch("vagabond.nhap_khach.khach_cho_don", lambda *a: khach), patch.object(D, "bat", lambda: 1),
			patch.object(D, "mon_bep_lam", lambda ds: {m: frappe._dict(name=m, item_name=m, image="") for m in ds if m == ma})]

	def __enter__(self):
		for p in self.vao:
			p.start()
		return self

	def __exit__(self, *a):
		for p in reversed(self.vao):
			p.stop()


def _lam(o):
	return khong_nem("đơn vào ERP", lambda: D.mot_don(o, D.phieu_theo_don([o["id"]]).get(o["id"])))


def _ycsx(ma, sl, ngay, don=None):
	kho = frappe.db.get_value("Warehouse", {"company": nen.cong_ty(), "is_group": 0, "disabled": 0}, "name")
	d = frappe.get_doc({"doctype": "Material Request", "material_request_type": "Manufacture", "company": nen.cong_ty(),
		"transaction_date": today(), "schedule_date": ngay, "vgb_don_dat": json.dumps(don) if don else None,
		"items": [{"item_code": ma, "qty": sl, "schedule_date": ngay, "warehouse": kho, "uom": frappe.db.get_value("Item", ma, "stock_uom"),
			"conversion_factor": 1}]})
	d.flags.ignore_permissions = True
	d.insert(ignore_permissions=True)
	return d


@ca("v964 đơn Pancake: Mới ra phiếu nháp, xác nhận thì ghi sổ, đúng tổng, không bút toán không dòng kho, chạy lại không lập đôi, không giữ chỗ Kiểm bánh hai lần, giao xong đóng, huỷ thì huỷ")
def _vong_doi():
	ma, pid = _mon(None), "THU964-" + frappe.generate_hash(length=10)
	ngay = str(add_days(today(), 3))
	with _Canh(ma):
		_lam(_don(pid, ma, giam=4000))
		so = _phieu(pid)
		dung("có phiếu", bool(so))
		if not so:
			return
		la("nháp, đúng ngày, đúng tổng", (so.docstatus, str(so.delivery_date), flt(so.rounded_total) or flt(so.grand_total), so.vgb_pc_ma),
			(0, ngay, 50000.0, "T964"))
		_lam(_don(pid, ma, sl=3, giam=4000))
		la("đơn Mới đổi số: sửa tại chỗ", (_phieu(pid).name, flt(_phieu(pid).items[0].qty)), (so.name, 3.0))
		_lam(_don(pid, ma, sl=3, tt=1, giam=4000))
		la("xác nhận: ghi sổ đúng phiếu đó", (_phieu(pid).name, _phieu(pid).docstatus), (so.name, 1))
		la("chạy lại không làm gì", _lam(_don(pid, ma, sl=3, tt=1, giam=4000)), None)
		la("một phiếu", frappe.db.count("Sales Order", {"vgb_pc_id": pid}), 1)
		la("không bút toán, không kho", (frappe.db.count("GL Entry", {"voucher_no": so.name}), frappe.db.count("Stock Ledger Entry", {"voucher_no": so.name})), (0, 0))
		from vagabond import dat_banh

		dung("không vào phép đếm giữ chỗ", so.name not in {d.get("parent") for d in dat_banh.dong_phieu_dat(ngay)})
		dung("không vào phép đếm mẻ", so.name not in {d.get("parent") for d in dat_banh.dong_tieu_thu(ngay, str(add_days(ngay, 1)))})
		frappe.db.set_value("Sales Order", so.name, "vgb_pc_id", None)
		dung("đối chứng: phiếu thường thì có", so.name in {d.get("parent") for d in dat_banh.dong_phieu_dat(ngay)}
			and so.name in {d.get("parent") for d in dat_banh.dong_tieu_thu(ngay, str(add_days(ngay, 1)))})
		frappe.db.set_value("Sales Order", so.name, "vgb_pc_id", pid)
		_lam(_don(pid, ma, sl=3, tt=3, giam=4000))
		la("đã giao: đóng", _phieu(pid).status, "Closed")
		_lam(_don(pid, ma, sl=3, tt=2, giam=4000))
		dung("quay lại đang giao: mở lại", _phieu(pid).status != "Closed")
		_lam(_don(pid, ma, sl=3, tt=3, giam=4000))
		_lam(_don(pid, ma, sl=3, tt=6))
		la("huỷ: phiếu huỷ, không xoá", (_phieu(pid), frappe.db.get_value("Sales Order", so.name, "docstatus")), (None, 2))
		pid2 = pid + "B"
		_lam(_don(pid2, ma))
		ten = _phieu(pid2).name
		_lam(_don(pid2, ma, tt=7))
		la("huỷ đơn còn nháp: giữ dấu vết", frappe.db.get_value("Sales Order", ten, "docstatus"), 2)


def _khach_co_lien_he():
	"""Khách giả có người liên hệ chính, như khách máy tạo từ số điện thoại."""
	kh = _khach()
	lh = _luu(frappe.get_doc({"doctype": "Contact", "first_name": "Liên hệ " + kh, "is_primary_contact": 1,
		"links": [{"link_doctype": "Customer", "link_name": kh}]})).name
	frappe.db.set_value("Customer", kh, "customer_primary_contact", lh)
	return kh, lh


@ca("v1326 đơn đổi khách: phiếu đặt nháp nhận khách mới cùng người liên hệ của khách mới, vẫn một phiếu, xác nhận thì ghi sổ được; phiếu đã ghi sổ đổi khách thì phiếu thay thế cũng vậy")
def _doi_khach():
	ma, pid = _mon(None), "THU1326-" + frappe.generate_hash(length=10)
	(a, la_a), (b, la_b) = _khach_co_lien_he(), _khach_co_lien_he()
	xem = lambda d: (d.customer, d.customer_name, d.contact_person, d.docstatus)
	ten = lambda kh: frappe.db.get_value("Customer", kh, "customer_name")
	with _Canh(ma):
		with patch("vagabond.nhap_khach.khach_cho_don", lambda *x: a):
			_lam(_don(pid, ma))
		so = _phieu(pid)
		la("phiếu nháp của khách đầu", xem(so), (a, ten(a), la_a, 0))
		with patch("vagabond.nhap_khach.khach_cho_don", lambda *x: b):
			_lam(dict(_don(pid, ma), bill_phone_number="0900001326"))
			moi = _phieu(pid)
			la("đổi khách ngay trên phiếu nháp", (moi.name, xem(moi)), (so.name, (b, ten(b), la_b, 0)))
			_lam(dict(_don(pid, ma, tt=1), bill_phone_number="0900001326"))
			la("xác nhận thì ghi sổ", _phieu(pid).docstatus, 1)
		with patch("vagabond.nhap_khach.khach_cho_don", lambda *x: a):
			_lam(_don(pid, ma, tt=1))
		la("đã ghi sổ mà đổi khách: phiếu thay thế đúng khách", xem(_phieu(pid)), (a, ten(a), la_a, 1))
		la("phiếu cũ đã huỷ, tổng giữ nguyên", (frappe.db.get_value("Sales Order", so.name, "docstatus"),
			flt(_phieu(pid).grand_total)), (2, flt(so.grand_total)))


@ca("v1134 đơn còn nháp sửa vào hôm sau: phiếu đặt nhận số mới, hạn thanh toán lập lại, vẫn một phiếu, xác nhận thì ghi sổ được")
def _sua_hom_sau():
	ma, pid = _mon(None), "THU1134-" + frappe.generate_hash(length=10)
	qua = str(add_days(today(), -1))
	with _Canh(ma):
		_lam(_don(pid, ma))
		so = _phieu(pid)
		frappe.db.set_value("Sales Order", so.name, "transaction_date", qua)
		frappe.db.sql("update `tabPayment Schedule` set due_date=%s where parent=%s and parenttype='Sales Order'", (qua, so.name))
		dung("phiếu hôm qua có lịch thanh toán", len(_phieu(pid).payment_schedule) == 1)
		_lam(_don(pid, ma, sl=5))
		moi = _phieu(pid)
		la("cùng phiếu, nhận số mới, hạn không còn ở hôm qua", (moi.name, flt(moi.items[0].qty), str(moi.transaction_date),
			[str(r.due_date) >= today() for r in moi.payment_schedule], frappe.db.count("Sales Order", {"vgb_pc_id": pid})),
			(so.name, 5.0, today(), [True], 1))
		la("lịch thanh toán đúng tổng phiếu", sum(flt(r.payment_amount) for r in moi.payment_schedule), flt(moi.rounded_total) or flt(moi.grand_total))
		_lam(_don(pid, ma, sl=5, tt=1))
		la("xác nhận thì ghi sổ", _phieu(pid).docstatus, 1)


def _chia_theo_so(ma, ngay, a, b, dau):
	"""Codex #948: đơn a cần 5, đơn b cần 4, danh sách gợi ý có cả hai."""
	ds = {_phieu(a).name: [ma], _phieu(b).name: [ma]}
	mr = _ycsx(ma, 1, ngay, ds)
	la("hạ còn 1: không đơn nào được phủ", (dau(a)[0], dau(b)[0]), (None, None))
	mr.items[0].qty = 9
	mr.save(ignore_permissions=True)
	mr.submit()
	la("nháp sửa lên 9 rồi gửi: chia lại, đủ cả hai", (dau(a), dau(b)), ((mr.name, 5.0), (mr.name, 4.0)))
	mr.cancel()
	mr = _ycsx(ma, 9, ngay, ds)
	la("lúc lập đủ cả hai", (dau(a)[0], dau(b)[0]), (mr.name, mr.name))
	mr.items[0].qty = 5
	mr.save(ignore_permissions=True)
	mr.submit()
	la("nháp hạ còn 5 rồi gửi: bỏ dấu đơn không còn đủ bánh", sum(1 for x in (dau(a), dau(b)) if x[0]), 1)
	mr.cancel()
	mr = _ycsx(ma, 6, ngay, dict(ds, _bu={ma: 3}))
	la("Kiểm bánh đã trừ 3 cái tồn: phiếu 6 phủ đơn 9", (dau(a)[0], dau(b)[0]), (mr.name, mr.name))
	mr.delete(ignore_permissions=True)


def _hai_phieu(ma, ngay, c, dau):
	"""Codex #948 vòng 2: đơn 2 cái đã có phiếu, khách thêm thành 5, phiếu thứ hai làm 3 cái thêm; huỷ lần lượt từng phiếu."""
	_lam(_don(c, ma, sl=2, tt=1, ngay=ngay))
	m1 = _ycsx(ma, 2, ngay, {_phieu(c).name: [ma]})
	m1.submit()
	_lam(_don(c, ma, sl=5, tt=1, ngay=ngay))
	m2 = _ycsx(ma, 3, ngay, {_phieu(c).name: [ma]})
	m2.submit()

	def xem():
		r = [{"pancake_id": c, "tt": "cho_giao"}]
		D.gan_vao_dong(r)
		return dau(c)[1], r[0]["ycsx"], r[0]["ycsx_phieu"]
	la("hai phiếu cùng làm", xem(), (5.0, "du", sorted([m1.name, m2.name])))
	m1.cancel()
	la("huỷ phiếu đầu: còn phần phiếu sau", xem(), (3.0, "mot_phan", [m2.name]))
	m3 = _ycsx(ma, 2, ngay, {_phieu(c).name: [ma]})
	la("phiếu làm bù 2 cái", xem(), (5.0, "du", sorted([m2.name, m3.name])))
	m2.cancel()
	la("huỷ phiếu sau: còn phần làm bù", xem(), (2.0, "mot_phan", [m3.name]))
	# Phiếu làm bù bị huỷ giữa lúc phiếu 3 cái đã chọn đơn mà chưa khoá dòng: đọc lại thấy thiếu 5, chỉ được ghi 3.
	doc_goc = D._dong_can

	def doc_roi_huy(*x):
		ra = doc_goc(*x)
		D._bo_dau(m3.name)
		return ra
	with patch.object(D, "_dong_can", doc_roi_huy):
		m4 = _ycsx(ma, 3, ngay, {_phieu(c).name: [ma]})
	la("không ghi quá số bánh của phiếu", xem(), (3.0, "mot_phan", [m4.name]))
	m4.delete(ignore_permissions=True)
	m3.delete(ignore_permissions=True)
	la("xoá hết phiếu: về chưa lên", xem(), (0.0, "chua", []))


@ca("v964 nối YCSX: phiếu từ gợi ý đánh dấu đúng đơn, đổi số lượng thì phiếu thay thế mang dấu và báo đổi, Đã báo bếp chốt lại, huỷ YCSX bỏ dấu; phiếu tay phủ đơn theo số")
def _noi_ycsx():
	ma, goc = _mon(None), "THU964-" + frappe.generate_hash(length=10)
	ngay = str(add_days(today(), 3650))
	a, b = goc + "A", goc + "B"
	with _Canh(ma):
		_lam(_don(a, ma, sl=2, tt=1, ngay=ngay))
		_lam(_don(b, ma, sl=4, tt=0, ngay=ngay))
		ds, don, _ = D.goi_y_cho(ngay, set())
		la("gợi ý gộp hai đơn", ([(d["ma_hang"], d["can"]) for d in ds], sorted(don.get(ma) or [])), ([(ma, 6)], sorted([_phieu(a).name, _phieu(b).name])))
		la("mã Kiểm bánh đã có thì không cộng thêm, vẫn biết đơn", (D.goi_y_cho(ngay, {ma})[0], len(D.goi_y_cho(ngay, {ma})[1][ma])), ([], 2))
		mr = _ycsx(ma, 2, ngay, {_phieu(a).name: [ma]})
		dau = lambda pid: (_phieu(pid).items[0].vgb_ycsx, flt(_phieu(pid).items[0].vgb_ycsx_sl))  # noqa: E731
		la("chỉ đơn trong danh sách", (dau(a), dau(b)[0]), ((mr.name, 2.0), None))
		mr.submit()
		la("gửi phiếu giữ dấu", dau(a), (mr.name, 2.0))
		cu = _phieu(a).name
		_lam(_don(a, ma, sl=5, tt=1, ngay=ngay))
		moi = _phieu(a)
		la("phiếu thay thế", (moi.amended_from, frappe.db.get_value("Sales Order", cu, "docstatus"), moi.docstatus, dau(a)), (cu, 2, 1, (mr.name, 2.0)))
		rows = [{"pancake_id": a, "tt": "cho_giao"}, {"pancake_id": b, "tt": "cho_giao"}, {"pancake_id": "KHONG-CO", "tt": "cho_giao"}]
		D.gan_vao_dong(rows)
		la("màn", [(r.get("so"), r.get("ycsx")) for r in rows], [(moi.name, "doi"), (_phieu(b).name, "chua"), (None, None)])
		rows = [{"pancake_id": a, "tt": "cho_giao", "tien": 1}, {"pancake_id": b, "tt": "cho_giao", "tien": None}, {"pancake_id": "KHONG-CO", "tien": 7}]
		D.gan_vao_dong(rows)
		la("tiền trên màn theo phiếu đặt mới nhất, nguồn không ghi tiền thì để trống", [r["tien"] for r in rows], [flt(moi.grand_total), None, 7])
		la("gợi ý chỉ còn phần thêm", D.goi_y_cho(ngay, set())[0][0]["can"], 3 + 4)
		khong_nem("đã báo bếp", lambda: D.da_bao_bep(moi.name))
		la("chốt lại", dau(a), (mr.name, 5.0))
		mr.reload()
		mr.flags.ignore_permissions = True
		mr.cancel()
		la("huỷ YCSX bỏ dấu", dau(a)[0], None)
		tay = _ycsx(ma, 5, ngay)
		# Cùng giờ nhận thì phiếu lập trước đứng trước: đơn b (4 cái) trước phiếu thay thế của đơn a (5 cái).
		la("phiếu tay 5 cái phủ đơn 4, không phủ nửa đơn 5", (dau(a)[0], dau(b)), (None, (tay.name, 4.0)))
		tay.delete(ignore_permissions=True)
		la("xoá phiếu nháp bỏ dấu", dau(b)[0], None)
		_chia_theo_so(ma, ngay, a, b, dau)
		_hai_phieu(ma, ngay, goc + "C", dau)
		la("xoá phiếu nháp bỏ dấu cả hai", (dau(a)[0], dau(b)[0]), (None, None))


@ca("v964 đơn có món thiếu mã: không ra phiếu, lý do nằm ở Vận đơn, đơn khác cùng lượt vẫn vào; sửa xong thì hết báo")
def _loi():
	from vagabond.khung.kiem_that.thu_dong_bo_237 import tao

	vd, ma = tao(), _mon(None)
	with _Canh(ma), patch.object(frappe.db, "commit", lambda *a, **k: None), patch.object(frappe.db, "rollback", lambda *a, **k: None):
		tot = "THU964-" + frappe.generate_hash(length=10)
		xau = _don(vd.pancake_id, "KHONG-CO-" + frappe.generate_hash(length=6))
		ra = D.dong_bo([xau, _don(tot, ma)])
		la("kết quả", (ra["ghi"], ra["loi"]), (1, 1))
		dung("lý do", "chưa có mã" in (frappe.db.get_value("Van Don", vd.name, "loi_don_erp") or ""))
		la("phiếu", (_phieu(vd.pancake_id), bool(_phieu(tot))), (None, True))
		D.dong_bo([_don(vd.pancake_id, ma)])
		la("hết báo", (frappe.db.get_value("Van Don", vd.name, "loi_don_erp"), bool(_phieu(vd.pancake_id))), (None, True))


@ca("v964 tin Pancake vào sổ tin thật một lần, đúng chiều, giữ mã hội thoại; chọn Pancake thì sự kiện Meta của kênh bị bỏ")
def _tin():
	from vagabond import hop_thu_khach as H
	from vagabond import hop_thu_thuan as t
	from vagabond import pancake_tin as pt

	trang, khach = "964" + str(int(time.time())), "7964" + str(int(time.time()))
	bay = int(time.time())
	luc = lambda g: time.strftime("%Y-%m-%dT%H:%M:%S", time.gmtime(g))  # noqa: E731
	ht = {"id": trang + "_" + khach, "type": "INBOX", "updated_at": luc(bay), "from": {"id": khach, "name": "Khách Kiểm 964"}}
	nha = {"gender": "female", "birthday": {"date": 5, "month": 3, "year": 0}, "customers": [{"fb_id": khach, "name": "Khách Kiểm 964"}]}
	tin = [{"id": "m964b" + khach, "type": "INBOX", "original_message": "tiệm chào", "from": {"id": trang}, "inserted_at": luc(bay)},
		{"id": "m964a" + khach, "type": "INBOX", "original_message": "còn bánh không", "from": {"id": khach}, "inserted_at": luc(bay - 5)}]

	def goi(pt_, duong, tok, params=None, than=None, phien="v1"):
		return {"conversations": [ht]} if duong.endswith("/conversations") else dict(nha, messages=tin)
	with nen.singles_rieng(H.DT_CD), patch.object(frappe.db, "commit", lambda *a, **k: None), patch.object(frappe.db, "rollback", lambda *a, **k: None), \
			patch.object(frappe, "enqueue", lambda *a, **k: None), patch.object(pt, "_goi", goi):
		for o, v in (("bat", 1), ("fb_nhan", 1), ("fb_nguon", "Pancake"), ("pc_fb_trang", trang), ("pc_fb_tu", bay - 100)):
			frappe.db.set_single_value(H.DT_CD, o, v, update_modified=False)
		with patch.object(pt, "_khai", lambda c, k: (trang, "tok")):
			la("hai tin mới", khong_nem("quét", lambda: pt._quet_kenh(H.cd(), "facebook", time.monotonic() + 20)), 2)
			frappe.cache().delete_value("%s%s:%s" % (pt.KHOA_XONG, trang, ht["id"]))
			la("quét lại không ghi đôi", khong_nem("quét lại", lambda: pt._quet_kenh(H.cd(), "facebook", time.monotonic() + 20)), 0)
		ten = frappe.db.get_value(H.DT_HT, {"khoa": "facebook:%s:%s" % (trang, khach)}, ["name", "pc_hoi_thoai"], as_dict=True)
		la("mã hội thoại Pancake", ten and ten.pc_hoi_thoai, ht["id"])
		la("chiều tin", sorted(frappe.get_all(H.DT_TIN, filters={"hoi_thoai": ten.name}, pluck="chieu")) if ten else None, ["Ra", "Vào"])
		hs = ["ten_hien", "ten_kenh_khach", "gioi_tinh_kenh", "ngay_sinh_kenh"]
		la("v979 hồ sơ khách", frappe.db.get_value(H.DT_HT, ten.name, hs), ("Khách Kiểm 964", "Khách Kiểm 964", "Nữ", "05/03"))
		dung("v979 ảnh, dấu đã hỏi", all(frappe.db.get_value(H.DT_HT, ten.name, ["anh_dai_dien", "ho_so_luc"])))
		# Hội thoại có từ trước (tin Meta), chưa có tên: hỏi bù một lần rồi thôi.
		frappe.db.set_value(H.DT_HT, ten.name, {"ten_hien": "Khách Facebook", "ten_kenh_khach": "", "pc_hoi_thoai": "", "ho_so_luc": None})
		with patch.object(pt, "_khai", lambda c, k: (trang, "tok")):
			la("v979 hỏi bù", (khong_nem("hỏi bù", lambda: pt._bu_ho_so(H.cd(), "facebook", time.monotonic() + 20)), frappe.db.get_value(H.DT_HT, ten.name, "ten_hien")), (1, "Khách Kiểm 964"))
			la("v979 hỏi rồi thì thôi", pt._bu_ho_so(H.cd(), "facebook", time.monotonic() + 20), 0)
		la("v979 thẻ Thông tin", (H.thong_tin(ten.name)["ht"]["gioi_tinh_kenh"], H.thong_tin(ten.name)["kenh"][0]["ngay_sinh_kenh"]), ("Nữ", "05/03"))
		la("Meta bị bỏ", H.ghi_tin(t._tin("facebook", trang, khach, "meta964", "Vào", bay * 1000, "từ Meta", "Chữ", "")), "")
	frappe.cache().delete_value("%s%s:%s" % (pt.KHOA_XONG, trang, ht["id"]))


@ca("v979 tin TikTok qua Pancake: mã khách dài vẫn tạo được hội thoại thật, hai khách khác hoa thường là hai hội thoại, giờ nhắn 48 giờ, chưa bật thì không ghi")
def _tin_tiktok():
	from vagabond import hop_thu_khach as H
	from vagabond import pancake_tin as pt

	bay = int(time.time())
	trang, khach = "ttm_-gia" + str(bay) + "x" * 24, "ttm_AbC" + str(bay) + "z" * 74 + "=="
	luc = time.strftime("%Y-%m-%dT%H:%M:%S", time.gmtime(bay - 5))
	hts = [{"id": "%s_c%d" % (trang, i), "type": "INBOX", "updated_at": luc, "from": {"id": k, "name": "Khách Tóp %d" % i}, "customers": [{"fb_id": k, "name": "Khách Tóp %d" % i}]}
		for i, k in enumerate((khach, khach.replace("AbC", "aBc")))]

	def goi(pt_, duong, tok, params=None, than=None, phien="v1"):
		if duong.endswith("/conversations"):
			return {"conversations": hts}
		h = next(x for x in hts if x["id"] in duong)
		return {"messages": [{"id": "ttm" + h["id"][-2:] + str(bay), "type": "INBOX", "original_message": "còn bánh không", "from": h["from"], "inserted_at": luc}]}
	with nen.singles_rieng(H.DT_CD), patch.object(frappe.db, "commit", lambda *a, **k: None), patch.object(frappe.db, "rollback", lambda *a, **k: None), \
			patch.object(frappe, "enqueue", lambda *a, **k: None), patch.object(pt, "_goi", goi), patch.object(pt, "_khai", lambda c, k: (trang, "tok")):
		for o, v in (("bat", 1), ("tt_nhan", 0), ("pc_tt_trang", trang), ("pc_tt_tu", bay - 100), ("pc_tt_moc", 0)):
			frappe.db.set_single_value(H.DT_CD, o, v, update_modified=False)
		dung("chưa bật: kênh không nằm trong lượt quét", "tiktok" not in pt._kenh_dang_nhan(H.cd()))
		frappe.db.set_single_value(H.DT_CD, "tt_nhan", 1, update_modified=False)
		la("hai tin mới", khong_nem("quét", lambda: pt._quet_kenh(H.cd(), "tiktok", time.monotonic() + 20)), 2)
		ds = frappe.get_all(H.DT_HT, filters={"ma_kenh": trang}, fields=["name", "kenh", "ma_khach_kenh", "ten_hien", "pc_hoi_thoai", "khach_nhan_cuoi", "han_nhan"], order_by="ten_hien")
		la("hai hội thoại", [(x.kenh, x.ma_khach_kenh, x.ten_hien, x.pc_hoi_thoai) for x in ds], [("tiktok", h["from"]["id"], h["from"]["name"], h["id"]) for h in hts])
		la("48 giờ", [int((x.han_nhan - x.khach_nhan_cuoi).total_seconds()) for x in ds], [48 * 3600] * 2)
	for h in hts:
		frappe.cache().delete_value("%s%s:%s" % (pt.KHOA_XONG, trang, h["id"]))


@ca("v979 tin Instagram qua Pancake: mã tin dài hơn 140 ký tự vẫn ghi được tin thật, đọc lại không ghi đôi; trả lời xong lưu được mã tin dài")
def _tin_instagram():
	from vagabond import hop_thu_khach as H
	from vagabond import pancake_tin as pt

	bay = int(time.time())
	so, khach = "979" + str(bay), "7979" + str(bay)
	trang = "igo_" + so
	luc = lambda g: time.strftime("%Y-%m-%dT%H:%M:%S", time.gmtime(g))  # noqa: E731
	ht = {"id": trang + "_" + khach, "type": "INBOX", "updated_at": luc(bay - 5), "from": {"id": khach, "name": "Khách Ảnh"}}
	dai = "aWdHaWE" + str(bay) + "Zk9" * 55
	tin = [{"id": dai + "B", "type": "INBOX", "original_message": "còn bánh không", "from": {"id": khach}, "inserted_at": luc(bay - 5),
			"attachments": [{"type": "photo", "url": "https://example.com/a.jpg"}]},
		{"id": dai + "A", "type": "INBOX", "original_message": "chào tiệm", "from": {"id": khach}, "inserted_at": luc(bay - 9)}]

	def goi(pt_, duong, tok, params=None, than=None, phien="v1"):
		return {"conversations": [ht]} if duong.endswith("/conversations") else {"messages": tin}
	with nen.singles_rieng(H.DT_CD), patch.object(frappe.db, "commit", lambda *a, **k: None), patch.object(frappe.db, "rollback", lambda *a, **k: None), \
			patch.object(frappe, "enqueue", lambda *a, **k: None), patch.object(pt, "_goi", goi), patch.object(pt, "_khai", lambda c, k: (trang, "tok")):
		for o, v in (("bat", 1), ("ig_nhan", 1), ("ig_gui", 1), ("ig_nguon", "Pancake"), ("pc_ig_trang", trang), ("pc_ig_tu", bay - 100), ("pc_ig_moc", 0)):
			frappe.db.set_single_value(H.DT_CD, o, v, update_modified=False)
		quet = lambda: pt._quet_kenh(H.cd(), "instagram", time.monotonic() + 20)  # noqa: E731
		la("hai chữ một ảnh", khong_nem("quét", quet), 3)
		frappe.cache().delete_value("%s%s:%s" % (pt.KHOA_XONG, trang, ht["id"]))
		la("quét lại không ghi đôi", khong_nem("quét lại", quet), 0)
		ten = frappe.db.get_value(H.DT_HT, {"khoa": "instagram:%s:%s" % (so, khach)})
		la("tin của khách", frappe.db.count(H.DT_TIN, {"hoi_thoai": ten, "chieu": "Vào"}), 3)
		# Cửa gửi thật bị khoá trong lúc kiểm: thay riêng nó, phần ghi mã tin chạy trên ERPNext thật.
		with patch.object(H, "_gui_kenh", lambda *a, **k: dai + "C"):
			kq = khong_nem("trả lời", lambda: H.gui(ten, "dạ còn ạ", "khoa979" + str(bay)))
		la("lưu mã tin gửi", kq and (kq["ok"], frappe.db.get_value(H.DT_TIN, kq["tin"], "ma_tin")), (1, H.t.khoa_tin("instagram", dai + "C")))
	frappe.cache().delete_value("%s%s:%s" % (pt.KHOA_XONG, trang, ht["id"]))
