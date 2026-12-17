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
	kq = K.khop_hoa_don("onepay", [_d("200040"), _d("200041", 650000)], [],
		hd_theo_so={"200040": dict(name="HD-NHAP-1", docstatus=0)})
	la("cả hai vẫn chưa nối", [kq[0]["trang_thai"], kq[1]["trang_thai"]], ["Không thấy chứng từ"] * 2)
	dung("đơn có hoá đơn nháp ghi tên hoá đơn nháp", "hoá đơn nháp HD-NHAP-1" in kq[0]["ghi_chu"])
	dung("đơn chưa có hoá đơn: máy tự lập vào ngày giao", "chưa có hoá đơn nào" in kq[1]["ghi_chu"]
		and "máy tự lập hoá đơn vào ngày giao" in kq[1]["ghi_chu"])
	for g in (kq[0]["ghi_chu"], kq[1]["ghi_chu"]):
		dung("không bảo báo Sales lên hoá đơn", "Sales" not in g)
		dung("nói kế toán không cần làm gì", "không cần làm gì" in g)
	kq = K.khop_hoa_don("onepay", [_d("200041")], [])
	dung("không truyền hoá đơn vẫn chạy như cũ", "#200041 chưa có hoá đơn nào" in kq[0]["ghi_chu"])
	kq = K.khop_hoa_don("onepay", [dict(_d(""), ma_tham_chieu="KHONG-MA")], [])
	la("dòng không có số đơn giữ câu cũ", kq[0]["ghi_chu"],
		"Không có hoá đơn bán cùng mã hoặc cùng tiền trong khoảng ngày.")


@ca("v839 Codex #811: hai giao dịch cùng một đơn, hay hoá đơn đã ghi sổ mà không nối được, thì không hứa máy tự nối")
def _():
	uv = [dict(name="HD-1", ngay="2026-12-14", tien=680000, ma=["", "200040"], so_don="200040", tien_to="")]
	kq = K.khop_hoa_don("onepay", [_d("200040"), _d("200040")], uv,
		hd_theo_so={"200040": dict(name="HD-1", docstatus=1)})
	la("dòng đầu nối, dòng sau không", [kq[0]["trang_thai"], kq[1]["trang_thai"]], ["Đã nối", "Không thấy chứng từ"])
	dung("dòng sau mời kế toán xem lại", "Kế toán xem lại" in kq[1]["ghi_chu"] and "không cần làm gì" not in kq[1]["ghi_chu"])
	kq = K.khop_hoa_don("onepay", [_d("200040"), _d("200040")], [],
		hd_theo_so={"200040": dict(name="HD-N", docstatus=0)})
	dung("hai giao dịch một đơn còn hoá đơn nháp: vẫn mời xem lại", all("Kế toán xem lại" in kq[i]["ghi_chu"] for i in (0, 1)))
	kq = K.khop_hoa_don("onepay", [_d("200040")], [], hd_theo_so={"200040": dict(name="HD-1", docstatus=1)})
	dung("hoá đơn đã ghi sổ nhưng không là ứng viên (khác phương thức, ngoài ngày): xem lại",
		"đã có hoá đơn HD-1" in kq[0]["ghi_chu"] and "không cần làm gì" not in kq[0]["ghi_chu"])
	kq = K.khop_hoa_don("onepay", [_d("200040"), dict(_d("200040"), loai="hoan")], [],
		hd_theo_so={"200040": dict(name="HD-N", docstatus=0)})
	dung("dòng hoàn cùng số đơn không tính là giao dịch thứ hai", "hoá đơn nháp HD-N" in kq[0]["ghi_chu"])


def _hd_so(kieu, dong_ds, si_ds, co_o=("custom_pancake_display_id", "vgb_huy")):
	"""_hd_theo_so thật với bản giả lọc hoá đơn bán đúng theo bộ lọc gửi xuống."""
	from vagabond import doi_soat_vendor as V
	bat = {"loc": []}

	def khop_loc(s, o, v):
		if isinstance(v, list) and v and v[0] == "in":
			return s.get(o) in v[1]
		return s.get(o) == v

	def get_all(dt, filters=None, **k):
		bat["loc"].append(dict(filters))
		return [NS(**s) for s in si_ds if all(khop_loc(s, o, v) for o, v in filters.items())]
	with patch.object(V.frappe, "get_all", get_all, create=True), \
			patch.object(V.frappe, "get_meta", lambda dt: NS(has_field=lambda f: f in co_o), create=True):
		return V._hd_theo_so(kieu, dong_ds, "CT"), bat


def _si(name, so, docstatus=0, company="CT", huy=0):
	return dict(name=name, custom_pancake_display_id=so, docstatus=docstatus, company=company, vgb_huy=huy)


@ca("v839 hoá đơn theo số đơn: nháp và đã ghi sổ, đúng pháp nhân, chưa huỷ; có hoá đơn đã ghi sổ thì lấy hoá đơn đó; đọc theo lô 500")
def _():
	si = [_si("HD-1", "200040"), _si("HD-2", "200041", docstatus=1), _si("HD-3", "200042", company="KHAC"),
		_si("HD-4", "200043", huy=1), _si("HD-5", "200044", docstatus=2),
		_si("HD-7", "200045", docstatus=0), _si("HD-6", "200045", docstatus=1)]
	ra, bat = _hd_so("onepay", [_d(s) for s in ("200040", "200041", "200042", "200043", "200044", "200045")], si)
	la("đúng hoá đơn", ra, {"200040": dict(name="HD-1", docstatus=0), "200041": dict(name="HD-2", docstatus=1),
		"200045": dict(name="HD-6", docstatus=1)})
	la("lọc", {k: v for k, v in bat["loc"][0].items() if k != "custom_pancake_display_id"},
		{"docstatus": ["in", [0, 1]], "company": "CT", "vgb_huy": 0})
	ra, bat = _hd_so("onepay", [_d(str(300000 + i)) for i in range(1201)], [_si("HD-CUOI", "301200")])
	la("1201 số đơn đọc 3 lô", len(bat["loc"]), 3)
	la("đơn cuối vẫn thấy", ra, {"301200": dict(name="HD-CUOI", docstatus=0)})
	ra, bat = _hd_so("onepay", [_d("200040")], [_si("HD-1", "200040")], co_o=("custom_pancake_display_id",))
	dung("site không có ô vgb_huy thì không lọc ô đó", "vgb_huy" not in bat["loc"][0] and "200040" in ra)
	ra, bat = _hd_so("grab", [dict(_d("200040"))], [_si("HD-1", "200040")])
	dung("nguồn không phải OnePay không đọc", ra == {} and bat["loc"] == [])
	ra, bat = _hd_so("onepay", [_d("200040")], [_si("HD-1", "200040")], co_o=())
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


# ---------------------------------------------------------------- sao kê thẻ nối theo Chi phí Meta (v839)

def _dong_the(ten, nguon, dv, tien, ngay_gd="2026-11-03", ngay_bt="2026-11-05", n=1, loai="phat_sinh", **k):
	d = dict(name=ten, nguon=nguon, loai=loai, ma_su_kien="2316:%s:%s:%s:%d:%d" % (ngay_gd, ngay_bt, dv, tien, n),
		mo_ta=dv, thuc_nhan=tien, trang_thai_khop="Chưa nối", ghi_chu_khop="")
	d.update(k)
	return d


def _gd_meta(dong):
	"""Chạy đúng gop_giao_dich của màn Chi phí Meta trên dòng giả."""
	from vagabond import chi_phi_meta as M
	ra = []
	for d in dong:
		sk = M.tach_su_kien(d["ma_su_kien"])
		ra.append({"name": d["name"], "nguon": d["nguon"], "the4": sk["the4"], "ngay_gd": sk["ngay_gd"], "ngay_bt": sk["ngay_bt"],
			"dv": sk["dv"], "tien": sk["tien"], "n": sk["n"], "phan_loai": M.phan_loai(d["loai"], sk["dv"]),
			"purchase_invoice": d.get("purchase_invoice") or ""})
	return M.gop_giao_dich(ra)


@ca("v839 thẻ: dòng FACEBK nối theo bút toán Chi phí Meta đã ghi sổ, cả bản gõ tay lẫn bản từ thư; chưa ghi sổ thì chờ, nói việc ở màn Chi phí Meta")
def _():
	from vagabond import chi_phi_meta as M
	dong = [_dong_the("A1", "TAY", "FACEBK *AAA", 4000000), _dong_the("B1", "THU", "FACEBK *AAA", 4000000),
		_dong_the("A2", "TAY", "FACEBK *BBB", 2000000, ngay_gd="2026-11-20", ngay_bt="2026-11-21"),
		_dong_the("A3", "TAY", "FACEBK *CCC", 3000000, ngay_gd="2026-11-22", ngay_bt="2026-11-23"),
		_dong_the("A4", "TAY", "FACEBK *DDD", 1000000, ngay_gd="2026-11-24", ngay_bt="2026-11-25"),
		_dong_the("A5", "TAY", "FACEBK *EEE", 500000, ngay_gd="2026-11-26", ngay_bt="2026-11-27", purchase_invoice="HDM-1")]
	gd = _gd_meta(dong)
	la("dòng trùng hai bản gộp một giao dịch", sorted(len(g["bang_chung"]) for g in gd), [1, 1, 1, 1, 2])
	khoa = {g["dv"]: g["khoa"] for g in gd}
	ls = [{"je": "PKT-1", "khoa": [khoa["FACEBK *AAA"]]}, {"je": "PKT-NHAP", "khoa": [khoa["FACEBK *BBB"]]}]
	qd = {"chon:" + khoa["FACEBK *DDD"]: {"gia_tri": "bo", "ly_do": "Ghi ở phiếu chi PC-9"}}
	da_ghi = M.khoa_da_ghi(ls, {"PKT-1"})
	gd_thang = [dict(g) for g in gd]
	M.chon_giao_dich(gd_thang, qd, da_ghi)
	gd_thang[[g["dv"] for g in gd_thang].index("FACEBK *CCC")]["trang_thai"] = M.GD_CHO
	kq = M.ket_qua_dong_the(gd_thang, ls, qd, "2026-11")
	la("đã ghi sổ: cả hai bản Đã nối, ghi tên bút toán", [kq["A1"][:2], kq["B1"][:2]],
		[("Đã nối", "Bút toán chi phí Meta tháng 11/2026: PKT-1.")] * 2)
	la("cùng khoá giao dịch với màn Chi phí Meta", kq["A1"][2], khoa["FACEBK *AAA"])
	la("bút toán nháp chưa ghi sổ: Chưa nối, chờ bút toán", kq["A2"][:2],
		("Chưa nối", "Chờ bút toán Chi phí Meta tháng 11/2026: kế toán lập và ghi sổ ở màn Chi phí Meta."))
	la("chờ kế toán chọn", kq["A3"][0], "Chưa nối")
	la("kế toán ghi ở chứng từ khác: Đã nối kèm lý do", kq["A4"][:2],
		("Đã nối", "Kế toán ghi ở chứng từ khác (màn Chi phí Meta): Ghi ở phiếu chi PC-9."))
	la("có hoá đơn mua", kq["A5"][:2], ("Đã nối", "Hoá đơn mua HDM-1."))
	mb = [{"khoa": "mb:BT-1", "nguon": M.NGUON_MB, "trang_thai": M.GD_DA_GHI, "bang_chung": ["BT-1"]}]
	dung("giao dịch thẻ MB (không phải dòng sao kê thẻ) không vào", "BT-1" not in M.ket_qua_dong_the(mb, ls, {}, "2026-11"))


@ca("v839 thẻ: trả nợ, lãi Không áp dụng; chi khác không thuộc Meta Chưa nối và nói cần chứng từ; chỉ ghi dòng đổi; bỏ dòng Đã thay")
def _():
	from vagabond import doi_soat_vendor as V
	dong = [_dong_the("A1", "N", "FACEBK *AAA", 4000000), _dong_the("P1", "N", "THANH TOAN", 30000000, loai="thanh_toan"),
		_dong_the("L1", "N", "INTEREST", 10000, loai="lai"), _dong_the("F1", "N", "FRAPPE CLOUD", 1343742),
		_dong_the("Y1", "N", "Annual Fee", 220000, loai="phi"), _dong_the("M1", "N", "FACEBK *ZZZ", 900000),
		_dong_the("T1", "N", "FACEBK *AAA", 4000000, trang_thai_khop="Đã thay"),
		_dong_the("K1", "N", "FACEBK *KKK", 700000, trang_thai_khop="Đã nối", ghi_chu_khop="Bút toán chi phí Meta tháng 11/2026: PKT-1.")]
	theo = {"A1": ("Đã nối", "Bút toán chi phí Meta tháng 11/2026: PKT-1.", "k1"),
		"K1": ("Đã nối", "Bút toán chi phí Meta tháng 11/2026: PKT-1.", "k2")}
	kq = V.ket_qua_noi_the(dong, theo)
	la("Meta đã ghi sổ", kq["A1"][0], "Đã nối")
	la("trả nợ, lãi", [kq["P1"][0], kq["L1"][0]], ["Không áp dụng"] * 2)
	dung("chi khác: Chưa nối, cần chứng từ", kq["F1"][0] == "Chưa nối" and "không thuộc Meta" in kq["F1"][1]
		and kq["Y1"][0] == "Chưa nối")
	dung("FACEBK chưa có ở màn Chi phí Meta nói rõ", "chưa có ở màn Chi phí Meta" in kq["M1"][1])
	dung("dòng Đã thay không đụng", "T1" not in kq)
	dung("dòng không đổi không ghi lại", "K1" not in kq)
	theo["A1"] = ("Chưa nối", "Chờ bút toán", "k1")
	dung("Đã nối mà bút toán bị huỷ thì quay về Chưa nối", V.ket_qua_noi_the([dict(dong[0], trang_thai_khop="Đã nối")],
		theo)["A1"][0] == "Chưa nối")


@ca("v839 thẻ: _noi_the đọc Chi phí Meta đúng các tháng giao dịch của nguồn (kể cả giao dịch cuối tháng trước), ghi trạng thái lên dòng")
def _():
	from vagabond import chi_phi_meta as M
	from vagabond import doi_soat_vendor as V
	dong = [NS(**_dong_the("A1", "N", "FACEBK *AAA", 4000000, ngay_gd="2026-10-30", ngay_bt="2026-11-01")),
		NS(**_dong_the("A2", "N", "FACEBK *BBB", 2000000))]
	for d in dong:
		d.get = (lambda k, d=d: getattr(d, k, None))
	bat = {"ky": None, "ghi": {}}

	def theo_meta(cty, cac_ky):
		bat["ky"] = (cty, sorted(cac_ky))
		return {"A1": ("Đã nối", "Bút toán chi phí Meta tháng 10/2026: PKT-10.", "k")}
	with patch.object(M, "dong_the_theo_meta", theo_meta), \
			patch.object(V.frappe.db, "set_value", lambda dt, n, v, **k: bat["ghi"].__setitem__(n, v), create=True):
		V._noi_the(NS(company="CT", name="N"), dong)
	la("đọc đúng pháp nhân và hai tháng", bat["ky"], ("CT", ["2026-10", "2026-11"]))
	la("ghi dòng Meta đã ghi sổ", bat["ghi"]["A1"]["trang_thai_khop"], "Đã nối")
	la("dòng tháng 11 chưa có ở Chi phí Meta", bat["ghi"]["A2"]["trang_thai_khop"], "Chưa nối")


@ca("v839 thẻ: dong_the_theo_meta chạy đúng tinh_thang của màn Chi phí Meta cho từng tháng, bỏ tháng sai dạng")
def _():
	from vagabond import chi_phi_meta as M
	goi = []

	def tinh(cty, ky, bg=None):
		goi.append((cty, ky, bg))
		return {"giao_dich": [{"khoa": "k" + ky, "trang_thai": M.GD_DA_GHI, "bang_chung": ["D" + ky]}],
			"lich_su": [{"je": "PKT-" + ky, "khoa": ["k" + ky]}], "quyet_dinh": {}}
	with patch.object(M, "tinh_thang", tinh), patch.object(M.BN, "doc_ban_ghi", lambda loai, cty, ky: "BG-" + ky), \
			patch.object(M.BN, "ky_hop_le", lambda ky: len(ky) == 7):
		ra = M.dong_the_theo_meta("CT", {"2026-11", "2026-10", "sai"})
	la("hai tháng, đúng bản ghi khoá của tháng", goi, [("CT", "2026-10", "BG-2026-10"), ("CT", "2026-11", "BG-2026-11")])
	la("gộp kết quả", sorted((k, v[0]) for k, v in ra.items()), [("D2026-10", "Đã nối"), ("D2026-11", "Đã nối")])


@ca("v878 thẻ tín dụng: bảng gõ tay mượn dư nợ của bản sao kê gốc trùng kỳ nhiều nhất; bỏ bản chưa dựng được, trùng ít ngày")
def _():
	from vagabond import doi_soat_khop as K
	T = {"0001"}
	uv = [{"name": "PDF-T8", "tu_ngay": "2026-07-31", "den_ngay": "2026-09-02", "ky_the": {"du": True, "dau_ky": 1, "cuoi_ky": 9}, "the": T},
		{"name": "PDF-T9", "tu_ngay": "2026-09-03", "den_ngay": "2026-09-30", "ky_the": {"du": True, "dau_ky": 1}, "the": T},
		{"name": "GO-TAY", "tu_ngay": "2026-08-01", "den_ngay": "2026-08-31", "ky_the": {"du": None}, "the": T}]
	la("tháng 8 lấy bản 31/07-02/09", K.ban_pdf_cung_ky("2026-08-01", "2026-08-31", uv, T)["name"], "PDF-T8")
	la("tháng 9 lấy bản 03/09-30/09 (28 ngày hơn 2 ngày)", K.ban_pdf_cung_ky("2026-09-01", "2026-09-30", uv, T)["name"], "PDF-T9")
	la("trùng dưới 20 ngày thì không", K.ban_pdf_cung_ky("2026-09-20", "2026-10-15", uv, T), None)
	thieu = [{"name": "PDF-T6", "tu_ngay": "2026-06-01", "den_ngay": "2026-06-30", "the": T,
		"ky_the": {"du": False, "ghi_chu": "Chưa có sao kê kỳ trước", "cuoi_ky": 5}}]
	la("bản gốc thiếu kỳ trước thì không mượn", K.ban_pdf_cung_ky("2026-06-01", "2026-06-30", thieu, T), None)
	lech = [{"name": "PDF-L", "tu_ngay": "2026-06-01", "den_ngay": "2026-06-30", "the": T,
		"ky_the": {"du": False, "dau_ky": 1, "ghi_chu": "lệch 5"}}]
	la("bản gốc lệch thật thì mượn", K.ban_pdf_cung_ky("2026-06-01", "2026-06-30", lech, T)["name"], "PDF-L")
	la("thẻ khác thì không mượn (Codex #811)", K.ban_pdf_cung_ky("2026-08-01", "2026-08-31", uv, {"0002"}), None)
	la("thiếu căn cước thẻ thì không mượn", (K.ban_pdf_cung_ky("2026-08-01", "2026-08-31", uv, set()),
		K.ban_pdf_cung_ky("2026-08-01", "2026-08-31", [dict(uv[0], the=set())], T)), (None, None))
	kt = K.ky_the_theo_ban_goc({"du": None, "phat_sinh": 3, "cuoi_ky": 7}, uv[0])
	la("mượn kết quả, ghi nguồn, giữ số gõ tay riêng", (kt["du"], kt["ban_goc"], kt["cuoi_ky"], kt["go_tay"]["phat_sinh"]),
		(True, "PDF-T8", 9, 3))
	goc = {"name": "PDF-X", "ky_the": {"du": True, "dau_ky": 100, "phat_sinh": 200, "phi": 10, "da_tra": 100, "cuoi_ky": 210}}
	kt = K.ky_the_theo_ban_goc({"du": None, "phat_sinh": 150, "phi": 0, "cuoi_ky": 150}, goc)
	la("hai nguồn khác tổng: phương trình trọn của bản gốc (Codex #834)", kt["dau_ky"] + kt["phat_sinh"] + kt["phi"] - kt["da_tra"],
		kt["cuoi_ky"])
	dung("ghi chú nói bản gốc", "PDF-X" in kt["ghi_chu"] and "khớp" in kt["ghi_chu"])


@ca("v878 thẻ tín dụng: đối chiếu bảng gõ tay ghi kết quả dư nợ của bản gốc cùng kỳ; bản gốc chờ duyệt hay từ chối không tính")
def _():
	import json
	from types import SimpleNamespace as NS2
	from unittest.mock import patch as p2
	from vagabond import doi_soat_vendor as V
	nguon = NS2(name="GT8", mau="the_shinhan_bang", tai_khoan="", company="CT", nhom="Thẻ tín dụng", tu_ngay="2026-08-01",
		den_ngay="2026-08-31", du_lieu=json.dumps({"tong": {"spend": 3, "fees": 0, "billing": 3}}))
	the = {"GT8": ["0001:2026-08-02:2026-08-03:A:1:1"], "PDF-CHO": [], "PDF-T8": [], "PDF-KHAC": []}
	ghi = {}

	def get_all(dt, filters=None, **k):
		if k.get("pluck") == "ma_su_kien":
			assert filters.get("trang_thai_khop"), "bỏ dòng Đã thay"
			return the[filters["nguon"]]
		if "mau" in filters and filters["mau"] == nguon.mau:
			return []
		return [NS2(name="PDF-KHAC", tu_ngay="2026-08-01", den_ngay="2026-08-31", duong_vao=None,
				du_lieu=json.dumps({"ky_the": {"du": True, "dau_ky": 5}, "them": {"the": ["0002"]}})),
			NS2(name="PDF-CHO", tu_ngay="2026-08-01", den_ngay="2026-08-31", duong_vao="Chờ duyệt",
				du_lieu=json.dumps({"ky_the": {"du": True, "dau_ky": 0}, "them": {"the": ["0001"]}})),
			NS2(name="PDF-T8", tu_ngay="2026-07-31", den_ngay="2026-09-02", duong_vao=None,
				du_lieu=json.dumps({"ky_the": {"du": True, "dau_ky": 1, "cuoi_ky": 9}, "them": {"the": ["0001"]}}))]
	with p2.object(V.frappe, "get_all", get_all), p2.object(V, "_ghi_them", lambda ten, **k: ghi.update(k)):
		V._ky_the(nguon)
	la("mượn bản gốc đã nhận", (ghi["ky_the"]["du"], ghi["ky_the"]["ban_goc"]), (True, "PDF-T8"))


@ca("v878 Codex #811: lượt mỗi giờ đối chiếu lại nguồn thẻ đã nối hết nhưng chưa có kết quả dư nợ; nguồn khác đã nối hết thì không")
def _():
	from vagabond import doi_soat_khop as K
	from vagabond import doi_soat_vendor as V
	la("các trường hợp", [K.can_noi_lai(r) for r in (
		{"nhom": "Thẻ tín dụng", "so_chua_noi": 0, "kiem_so_du": "Gõ tay"},
		{"nhom": "Thẻ tín dụng", "so_chua_noi": 0, "kiem_so_du": None},
		{"nhom": "Thẻ tín dụng", "so_chua_noi": 0, "kiem_so_du": "Khớp"},
		{"nhom": "Thẻ tín dụng", "so_chua_noi": 0, "kiem_so_du": "Lệch"},
		{"nhom": "Tiền bán", "so_chua_noi": 0, "kiem_so_du": None},
		{"nhom": "Tiền bán", "so_chua_noi": 2})], [True, True, False, False, False, True])
	ds = [{"name": "GT", "nhom": "Thẻ tín dụng", "so_chua_noi": 0, "kiem_so_du": "Gõ tay", "den_ngay": "2026-08-31"},
		{"name": "TB", "nhom": "Tiền bán", "so_chua_noi": 0, "den_ngay": "2026-12-01"}]
	la("hàng chờ có bảng gõ tay", [r["name"] for r in V.chon_nguon_noi_lai(ds, 10)], ["GT"])


@ca("v878 Codex #811: lượt mỗi giờ thật sự chạy đối chiếu bảng gõ tay đã nối hết mà chưa có kết quả dư nợ")
def _():
	from contextlib import nullcontext
	from types import SimpleNamespace as NS2
	from unittest.mock import patch as p2
	from vagabond import doi_soat_vendor as V
	nguon = {"GT": dict(nhom="Thẻ tín dụng", trang_thai="Đã nhận", duong_vao=None, so_chua_noi=0, kiem_so_du="Gõ tay",
		den_ngay="2026-08-31"), "XONG": dict(nhom="Thẻ tín dụng", trang_thai="Đã nhận", duong_vao=None, so_chua_noi=0,
		kiem_so_du="Khớp", den_ngay="2026-09-30")}
	chay = []

	def get_all(dt, filters=None, fields=None, **k):
		dung("không lọc sẵn so_chua_noi trong truy vấn", "so_chua_noi" not in filters)
		return [NS2(name=t, get=lambda f, n=n: n.get(f), **n) for t, n in nguon.items()]
	with p2.object(V.frappe, "get_all", get_all), \
			p2.object(V.frappe.db, "get_value", lambda dt, t, f, as_dict=False, **k: NS2(**nguon[t]) if as_dict else nguon[t].get(f), create=True), \
			p2.object(V.frappe.db, "get_default", lambda k: None, create=True), p2.object(V.frappe.db, "set_default", lambda k, v: None, create=True), \
			p2.object(V.frappe.utils, "nowdate", lambda: "2026-12-16", create=True), \
			p2.object(V.frappe.utils, "add_days", lambda d, n: "2025-11-11", create=True), \
			p2.object(V.frappe.utils, "now_datetime", lambda: "2026-12-16 10:00:00", create=True), \
			p2.object(V, "khoa_doi_chieu", lambda: nullcontext()), p2.object(V, "_doi_chieu", lambda t: chay.append(t)):
		V.doi_chieu_lai_dong()
	la("chỉ bảng chưa có kết quả", chay, ["GT"])
