# -*- coding: utf-8 -*-
"""v839 (chị Dung báo, anh Việt chuyển 16/12/2026): Đối soát nhà cung cấp.

1. Dòng nguồn trên màn Đối soát bị nén thành cột chữ dọc trên điện thoại
   (lớp .shi là flex hàng ngang): kiểm bằng kịch bản chụp
   cong_cu/ui_b/kich_ban_836_doi_soat_dong.cjs.
2. Dòng OnePay "Không thấy chứng từ" của đơn trả trước: ghi chú nói rõ máy tự
   lập hoá đơn vào ngày giao, kế toán và Sales không phải làm gì (anh Việt
   chốt: máy tự lên hoá đơn). Đơn đã có hoá đơn nháp thì ghi tên hoá đơn.
3. Tệp tải tay lên trước khi có mẫu (beFood 09/12) nằm ở Mẫu chưa nhận: nút
   "Đọc lại tệp" đọc lại đúng tệp đã lưu, giữ kết luận giám đốc đã duyệt.
Dữ liệu trong ca là dữ liệu giả.
"""
from types import SimpleNamespace as NS
from unittest.mock import patch

from vagabond import doi_soat_khop as K
from vagabond.khung.kiem_thu.nen import ca, dung, la


def _d(so, tien=680000, ngay="2026-12-14"):
	return dict(loai="ban", ngay=ngay, ma_tham_chieu="S11111O%sT121256" % so, tien_hang=tien, giam_gia=0)


@ca("v839 OnePay: dòng chưa có hoá đơn bán ghi rõ máy tự lập hoá đơn ngày giao, không bắt Sales hay kế toán làm gì")
def _():
	kq = K.khop_hoa_don("onepay", [_d("200040"), _d("200041", 650000)], [], hd_nhap={"200040": "HD-NHAP-1"})
	la("cả hai vẫn chưa nối", [kq[0]["trang_thai"], kq[1]["trang_thai"]], ["Không thấy chứng từ"] * 2)
	dung("đơn có hoá đơn nháp ghi tên hoá đơn nháp", "hoá đơn nháp HD-NHAP-1" in kq[0]["ghi_chu"])
	dung("đơn chưa có hoá đơn: chưa tới ngày giao, máy tự lập", "chưa tới ngày giao" in kq[1]["ghi_chu"]
		and "Máy tự lập hoá đơn vào ngày giao" in kq[1]["ghi_chu"])
	for g in (kq[0]["ghi_chu"], kq[1]["ghi_chu"]):
		dung("không bảo báo Sales lên hoá đơn", "Sales" not in g)
		dung("nói kế toán không cần làm gì", "Kế toán không cần làm gì" in g)
	kq = K.khop_hoa_don("onepay", [_d("200041")], [])
	dung("không truyền hoá đơn nháp vẫn chạy như cũ", "#200041 chưa tới ngày giao" in kq[0]["ghi_chu"])
	kq = K.khop_hoa_don("onepay", [dict(_d(""), ma_tham_chieu="KHONG-MA")], [])
	la("dòng không có số đơn giữ câu cũ", kq[0]["ghi_chu"],
		"Không có hoá đơn bán cùng mã hoặc cùng tiền trong khoảng ngày.")


def _hd_nhap(kieu, dong_ds, si_ds, co_o=("custom_pancake_display_id", "vgb_huy")):
	"""_hd_nhap_theo_so thật với bản giả lọc hoá đơn bán đúng theo bộ lọc gửi xuống."""
	from vagabond import doi_soat_vendor as V
	bat = {"loc": []}

	def get_all(dt, filters=None, **k):
		bat["loc"].append(dict(filters))
		ra = []
		for s in si_ds:
			if any(s.get(o) != v for o, v in filters.items() if o != "custom_pancake_display_id"):
				continue
			if s["custom_pancake_display_id"] in filters["custom_pancake_display_id"][1]:
				ra.append(NS(**s))
		return ra
	with patch.object(V.frappe, "get_all", get_all, create=True), \
			patch.object(V.frappe, "get_meta", lambda dt: NS(has_field=lambda f: f in co_o), create=True):
		return V._hd_nhap_theo_so(kieu, dong_ds, "CT"), bat


def _si(name, so, docstatus=0, company="CT", huy=0):
	return dict(name=name, custom_pancake_display_id=so, docstatus=docstatus, company=company, vgb_huy=huy)


@ca("v839 hoá đơn nháp theo số đơn: chỉ hoá đơn nháp, đúng pháp nhân, chưa huỷ mềm; đọc theo lô 500")
def _():
	si = [_si("HD-1", "200040"), _si("HD-2", "200041", docstatus=1), _si("HD-3", "200042", company="KHAC"),
		_si("HD-4", "200043", huy=1)]
	ra, bat = _hd_nhap("onepay", [_d(s) for s in ("200040", "200041", "200042", "200043")], si)
	la("chỉ HD-1", ra, {"200040": "HD-1"})
	la("lọc nháp, pháp nhân, chưa huỷ", {k: v for k, v in bat["loc"][0].items() if k != "custom_pancake_display_id"},
		{"docstatus": 0, "company": "CT", "vgb_huy": 0})
	ra, bat = _hd_nhap("onepay", [_d(str(300000 + i)) for i in range(1201)],
		[_si("HD-CUOI", "301200")])
	la("1201 số đơn đọc 3 lô", len(bat["loc"]), 3)
	la("đơn cuối vẫn thấy", ra, {"301200": "HD-CUOI"})
	ra, bat = _hd_nhap("onepay", [_d("200040")], [_si("HD-1", "200040")], co_o=("custom_pancake_display_id",))
	dung("site không có ô vgb_huy thì không lọc ô đó", "vgb_huy" not in bat["loc"][0] and ra == {"200040": "HD-1"})
	ra, bat = _hd_nhap("grab", [dict(_d("200040"))], [_si("HD-1", "200040")])
	dung("nguồn không phải OnePay không đọc", ra == {} and bat["loc"] == [])
	ra, bat = _hd_nhap("onepay", [_d("200040")], [_si("HD-1", "200040")], co_o=())
	dung("site không có ô số đơn Pancake thì không đọc", ra == {} and bat["loc"] == [])


def _n(**k):
	n = dict(name="DSN-1", company="CT", kenh_nhan="Tải tay", trang_thai="Lỗi tệp", tep="/private/files/a.xlsx",
		ten_tep="a.xlsx", duong_vao="Đã duyệt")
	n.update(k)
	return n


@ca("v839 Đọc lại tệp: chỉ nguồn tải tay còn tệp, đang lỗi, chưa bị từ chối")
def _():
	from vagabond import doi_soat_vendor as V
	dung("tải tay lỗi tệp đã duyệt", V.doc_lai_tep_duoc(_n()))
	dung("cần xử lý cũng được", V.doc_lai_tep_duoc(_n(trang_thai="Cần xử lý")))
	dung("chờ duyệt cũng được", V.doc_lai_tep_duoc(_n(duong_vao="Chờ duyệt")))
	dung("đã nhận thì không", not V.doc_lai_tep_duoc(_n(trang_thai="Đã nhận")))
	dung("từ chối thì không", not V.doc_lai_tep_duoc(_n(duong_vao="Từ chối")))
	dung("hộp thư dùng Đọc lại thư gốc", not V.doc_lai_tep_duoc(_n(kenh_nhan="Hộp thư đối soát")))
	dung("không còn tệp thì không", not V.doc_lai_tep_duoc(_n(tep="")))
	dung("đọc được cả đối tượng có thuộc tính", V.doc_lai_tep_duoc(NS(**_n())))


class _Loi(Exception):
	pass


def _goi_doc_lai(n, tep_co=True, quyen=True, cong_ty_xem=("CT",)):
	from vagabond import doi_soat_vendor as V
	bat = {"nhan": [], "get_all": []}

	class Hang(dict):
		__getattr__ = dict.get

	def get_value(dt, name, f=None, as_dict=False, **k):
		if dt == V.DT_NGUON and isinstance(f, list):
			return Hang(n) if n and name == n["name"] else None
		return {"trang_thai": "Đã nhận", "vendor": "beFood"}.get(f)

	def get_all(dt, filters=None, **k):
		bat["get_all"].append((dt, dict(filters)))
		return ["FILE-1"] if tep_co and dt == "File" and filters == {"file_url": n["tep"]} else []

	def nhan_byte(ten, byte, kenh, **k):
		bat["nhan"].append(dict(ten=ten, byte=byte, kenh=kenh, **k))
		return [dict(name=n["name"], trang_thai="Đã nhận", da_co=0)]

	def chan(ghi=False):
		if not quyen:
			raise _Loi("quyen")

	def chan_ct(ct):
		if ct not in cong_ty_xem:
			raise _Loi("cong_ty")

	def throw(msg, *a, **k):
		raise _Loi(msg)
	with patch.object(V.frappe.db, "get_value", get_value, create=True), \
			patch.object(V.frappe, "get_all", get_all, create=True), \
			patch.object(V.frappe, "get_doc", lambda dt, name: NS(get_content=lambda: b"PK-gia", file_name="goc.xlsx"),
				create=True), \
			patch.object(V.frappe, "throw", throw, create=True), \
			patch.object(V, "_chan", chan), patch.object(V, "_chan_cong_ty", chan_ct), \
			patch.object(V, "_nhan_byte", nhan_byte):
		try:
			return V.doc_lai_tep(n["name"] if n else "DSN-X"), bat
		except _Loi as e:
			return "LOI: %s" % e, bat


@ca("v839 Đọc lại tệp: đọc đúng tệp đã lưu vào đúng pháp nhân và kênh cũ, không ghi đè đường vào; chặn quyền và nguồn không hợp lệ")
def _():
	ra, bat = _goi_doc_lai(_n())
	la("đọc đúng một lần", len(bat["nhan"]), 1)
	x = bat["nhan"][0]
	la("tên, byte, kênh, tệp, pháp nhân", (x["ten"], x["byte"], x["kenh"], x["file_url"], x["cong_ty"]),
		("a.xlsx", b"PK-gia", "Tải tay", "/private/files/a.xlsx", "CT"))
	dung("không gửi 'them' (giữ đường vào, lý do tải tay)", "them" not in x)
	la("trả trạng thái mới", (ra["trang_thai"], ra["vendor"]), ("Đã nhận", "beFood"))
	ra, bat = _goi_doc_lai(_n(ten_tep=""))
	la("thiếu tên tệp thì lấy tên bản ghi File", bat["nhan"][0]["ten"], "goc.xlsx")
	for mo_ta, n, k in (("từ chối", _n(duong_vao="Từ chối"), {}), ("hộp thư", _n(kenh_nhan="Hộp thư đối soát"), {}),
			("đã nhận", _n(trang_thai="Đã nhận"), {}), ("mất tệp", _n(), {"tep_co": False}),
			("không quyền", _n(), {"quyen": False}), ("pháp nhân khác", _n(company="KHAC"), {}),
			("không có nguồn", None, {})):
		ra, bat = _goi_doc_lai(n, **k)
		dung("%s: báo lỗi" % mo_ta, isinstance(ra, str) and ra.startswith("LOI"))
		la("%s: không đọc" % mo_ta, bat["nhan"], [])
