"""Ca kiểm v806 (#763): xem lại việc Đã hoàn thành, ai làm và hoàn thành lúc nào.

Anh Việt giao 14/12/2026 (tiếp #690): từ Chấm công có lối Đã hoàn thành, xem lại sau Ra ca và sang ngày,
đúng người bấm và giờ thật (kể cả ca qua đêm, việc chấm lại điểm); quyền kiểm ở máy chủ cho danh sách,
số đếm, chi tiết, bằng chứng; giữ nguyên chặn Ra ca. MỘT nguồn lịch sử: dòng Vagabond Viec Ca.

Tầng khung: phép thuần (giờ, người, sắp xếp, trang, tìm, phạm vi của nhân viên) và đường danh_sach,
chi_tiet, xem_tep chạy trên bảng giả (lịch, việc, người đều giả). Tầng bench ở kiem_that/thu_viec_da_xong_806.py.
"""

import contextlib
import datetime
import re
import subprocess
from pathlib import Path

import frappe

from vagabond.khung.kiem_thu.nen import ca, dung, la
from vagabond import cong_viec as cv

GOC = Path(__file__).resolve().parents[3]
HN = datetime.date(2026, 12, 14)
BG = datetime.datetime(2026, 12, 14, 10, 0, 0)
DA_GUI = "Đã gửi"


def _v(name, **k):
	v = {"name": name, "khoa": name, "ngay": "2026-12-13", "diem": "d1", "nhom": "ca:FT", "cach": "chung", "lich_ca": "L1",
		"nhan_vien": None, "ho_ten": "", "bo_phan": "BP Quầy", "ca": "FT", "ten_ca": "Full Tối", "cau_hinh": "q1",
		"ten_cau_hinh": "Đóng cửa", "ma_viec": name, "ten_viec": "Việc " + name, "bang_chung": "", "han_tu": "2026-12-13 21:45:00",
		"han_den": "2026-12-13 22:30:00", "chan_ra": 1, "cho_muon": 1, "phat_muon": 0, "tien_muon": 0, "phat_khong": 0,
		"tien_khong": 0, "trang_thai": cv.CHUA, "luc_xong": None, "nguoi_xong": None, "nv_xong": None, "ho_ten_xong": None,
		"tep": None, "loai_tep": None, "ly_do": None, "xet": None, "nguoi_xet": None, "luc_xet": None, "diem_qly": None,
		"nhan_xet": None, "nguoi_cham": None, "ban_luu": 0}
	v.update(k)
	return v


def _l(name, nv, **k):
	r = {"name": name, "ngay": "2026-12-13", "nhan_vien": nv, "ho_ten": "Người " + nv, "bo_phan": "BP Quầy", "diem": "d1", "ca": "FT",
		"ten_ca": "Full Tối", "trang_thai": DA_GUI}
	r.update(k)
	return r


def _khop(r, loc):
	for k, dk in (loc or {}).items():
		gt = r.get(k)
		if isinstance(dk, list):
			op, x = dk[0], dk[1]
			if op == "between":
				if not (str(x[0]) <= str(gt)[:10] <= str(x[1])):
					return False
			elif op == "in":
				if gt not in x and str(gt) not in [str(y) for y in x]:
					return False
			else:
				raise AssertionError("bộ lọc giả chưa hỗ trợ " + op)
		elif str(gt) != str(dk):
			return False
	return True


class _Cc:
	"""cham_cong giả: phạm vi quản lý, hồ sơ, lịch Đã gửi theo từng ca kiểm."""
	DA_GUI = DA_GUI

	def __init__(self, pv, hs, lich):
		self.pv, self.hs, self.lich = pv, hs, lich

	def quan_ly_cua(self, *a, **k):
		return self.pv

	def la_quan_ly(self, *a, **k):
		return bool(self.pv[0] or self.pv[1] or self.pv[2])

	def toi(self):
		return self.hs

	def _bay_gio(self):
		return BG

	def _hom_nay(self):
		return HN

	def la_ke_toan_gd(self, *a, **k):
		return False

	def _cd(self):
		return {"diem": [{"ma": "d1", "ten": "Điểm Mẫu A", "hoat_dong": 1}, {"ma": "d2", "ten": "Điểm Mẫu B", "hoat_dong": 1}]}

	def _nghi_va_xin(self, ds):
		return {}

	def dong_lich(self, loc, chi=None):
		return [frappe._dict(r) for r in self.lich if _khop(r, loc) and (chi is None or r["name"] in chi)]

	@staticmethod
	def _trong_pham_vi(r, pv):
		tat, bp, diem = pv
		return tat or (r.get("bo_phan") in bp) or (r.get("diem") in diem)


class _Quyen(Exception):
	pass


@contextlib.contextmanager
def _mo(viec, pv, hs=None, lich=(), dam=None):
	"""Chạy cong_viec trên bảng giả: get_all lọc thật theo bộ lọc, get_value theo tên."""
	bang = {v["name"]: dict(v) for v in viec}
	c = _Cc(pv, frappe._dict(hs) if hs else None, list(lich))
	goc = {k: getattr(cv, k) for k in ("_cc", "_chuc_vu_cua", "_dam_bao_khoang")}
	g_throw = frappe.throw
	g_all, g_val, g_quyen, g_ten = frappe.get_all, frappe.db.get_value, getattr(frappe, "PermissionError", None), frappe.utils.__dict__.get("get_fullname")

	def get_all(dt, filters=None, fields=None, **k):
		if dt == "Employee":
			return []
		assert dt == cv.DT, dt
		return [frappe._dict(r) for r in bang.values() if _khop(r, filters)]

	def get_value(dt, ma, f=None, as_dict=False, **k):
		r = bang.get(ma)
		return frappe._dict(r) if r else None

	cv._cc = lambda: c
	cv._chuc_vu_cua = lambda s: {}
	cv._dam_bao_khoang = (lambda tu, den, pv, chi=None: dam.append((str(tu), str(den)))) if dam is not None else (lambda *a, **k: None)
	frappe.get_all, frappe.db.get_value, frappe.PermissionError = get_all, get_value, _Quyen
	frappe.utils.get_fullname = lambda u: {"ql@mau": "Quản Lý Mẫu"}.get(u, u)

	def throw(msg, exc=None, *a, **k):
		raise (exc or frappe.ValidationError)(msg)
	frappe.throw = throw
	try:
		yield bang
	finally:
		for k, x in goc.items():
			setattr(cv, k, x)
		frappe.get_all, frappe.db.get_value, frappe.throw = g_all, g_val, g_throw
		if g_quyen is None:
			del frappe.PermissionError
		else:
			frappe.PermissionError = g_quyen
		if g_ten is None:
			del frappe.utils.get_fullname
		else:
			frappe.utils.get_fullname = g_ten


def _bi_chan(f):
	try:
		f()
	except _Quyen:
		return True
	return False


# Bộ việc giả dùng chung: ca tối 13/12 qua đêm, việc chung hai người, người được giao khác người bấm,
# xong muộn, Không làm được, chấm lại điểm, dữ liệu cũ thiếu giờ, và việc ở điểm khác.
def _bo():
	return [
		_v("a1", trang_thai=cv.XONG, luc_xong="2026-12-13 21:50:00", nv_xong="NV-B", ho_ten_xong="Người Mẫu B", nguoi_xong="b@mau"),
		_v("a2", nhom="lc:L1", cach="rieng", nhan_vien="NV-A", ho_ten="Người Mẫu A", trang_thai=cv.XONG,
			luc_xong="2026-12-14 01:30:00", nv_xong="NV-C", ho_ten_xong="Người Mẫu C", han_den="2026-12-14 02:00:00"),
		_v("a3", trang_thai=cv.XONG_MUON, luc_xong="2026-12-13 23:10:00", nv_xong="NV-A", ho_ten_xong="Người Mẫu A",
			diem_qly="8", nguoi_cham="ql@mau", luc_xet="2026-12-14 08:15:00"),
		_v("a4", trang_thai=cv.KHONG, luc_xong="2026-12-13 22:00:00", nv_xong="NV-A", ho_ten_xong="Người Mẫu A", ly_do="Hết khăn lau"),
		_v("a5", trang_thai=cv.XONG, luc_xong=None, ho_ten_xong=None),
		_v("a6", trang_thai=cv.CHUA),
		_v("b1", diem="d2", bo_phan="BP Bếp", nhom="ca:FS", ca="FS", ten_ca="Full Sáng", trang_thai=cv.XONG, luc_xong="2026-12-13 09:00:00",
			nv_xong="NV-D", ho_ten_xong="Người Mẫu D"),
	]


LICH = [_l("L1", "NV-A"), _l("L2", "NV-B"), _l("L3", "NV-C"), _l("L4", "NV-D", diem="d2", bo_phan="BP Bếp", ca="FS", ten_ca="Full Sáng")]


@ca("v806 giờ thật: ca qua đêm ghi 'sau nửa đêm'; khác năm thì có năm; thiếu giờ là 'chưa có thông tin', không đoán")
def _gio():
	la("cùng ngày ca", cv.chu_luc("2026-12-13 21:50:00", "2026-12-13"), "21:50 ngày 13/12")
	la("ca qua đêm", cv.chu_luc("2026-12-14 01:30:00", "2026-12-13"), "01:30 ngày 14/12 (sau nửa đêm)")
	la("sang năm mới", cv.chu_luc("2027-01-01 00:20:00", "2026-12-31"), "00:20 ngày 01/01/2027 (sau nửa đêm)")
	la("thiếu giờ", cv.chu_luc(None, "2026-12-13"), cv.CHUA_CO_TT)
	la("chuỗi rỗng là thiếu", cv.chu_luc("", "2026-12-13"), cv.CHUA_CO_TT)


@ca("v806 người bấm: lấy đúng người và giờ máy chủ ghi lúc bấm, tách khỏi người được giao; việc chưa làm không có; thiếu thì nói thiếu")
def _nguoi():
	b = {v["name"]: v for v in _bo()}
	x = cv.thong_tin_xong(b["a2"])
	la("người được giao A, người bấm C", (b["a2"]["ho_ten"], x["nguoi"]), ("Người Mẫu A", "Người Mẫu C"))
	la("giờ thật qua đêm", (x["luc"], x["qua_dem"], x["luc_iso"]), ("01:30 ngày 14/12 (sau nửa đêm)", 1, "2026-12-14 01:30"))
	la("chưa làm: không có người bấm", cv.thong_tin_xong(b["a6"]), None)
	t = cv.thong_tin_xong(b["a5"])
	la("dữ liệu cũ thiếu: chưa có thông tin, cờ thiếu", (t["nguoi"], t["luc"], t["thieu"]), (cv.CHUA_CO_TT, cv.CHUA_CO_TT, 1))
	la("Không làm được: người báo và giờ báo", (cv.thong_tin_xong(b["a4"])["nguoi"], cv.thong_tin_xong(b["a4"])["luc"]), ("Người Mẫu A", "22:00 ngày 13/12"))
	# Chấm lại không đổi người bấm, giờ bấm.
	la("chấm lại 8 điểm: người và giờ bấm giữ nguyên", cv.thong_tin_xong(b["a3"])["nguoi"] + " " + cv.thong_tin_xong(b["a3"])["luc"],
		"Người Mẫu A 23:10 ngày 13/12")


@ca("v806 Đã hoàn thành: gồm Xong và Xong muộn; mới nhất trước theo giờ bấm; thiếu giờ xếp cuối; trang 30, đếm phần còn lại")
def _sap_trang():
	dung("Đã hoàn thành có Xong", cv.thuoc_chip("xong", "da_xong") and cv.thuoc_chip("xong_muon", "da_xong"))
	dung("Đã hoàn thành không có Không làm được, Chưa làm", not cv.thuoc_chip("khong", "da_xong") and not cv.thuoc_chip("chua", "da_xong"))
	dung("chip Xong cũ vẫn lọc đúng", cv.thuoc_chip("xong", "xong") and not cv.thuoc_chip("xong_muon", "xong"))
	dung("Không làm được gồm cả đã xét", all(cv.thuoc_chip(k, "khong") for k in ("khong", "khong_nhan", "chap_nhan")))
	d = [{"ma": "x", "luc_xong": "2026-12-13 21:50"}, {"ma": "y", "luc_xong": ""}, {"ma": "z", "luc_xong": "2026-12-14 01:30"}]
	la("mới nhất trước, thiếu giờ cuối", [r["ma"] for r in cv.sap_moi_nhat(d)], ["z", "x", "y"])
	ds = list(range(65))
	la("trang đầu", (cv.cat_trang(ds, 0)[0][:2], cv.cat_trang(ds, 0)[1]), ([0, 1], 35))
	la("trang 3 còn 0", (cv.cat_trang(ds, 2)[0], cv.cat_trang(ds, 2)[1]), (list(range(60, 65)), 0))
	la("trang sai về 0", cv.cat_trang(ds, "abc")[2], 0)
	la("trang âm về 0", cv.cat_trang(ds, -3)[2], 0)
	dung("tìm bỏ dấu nhiều từ", cv.khop_tim({"ten": "Đóng lò nướng", "nguoi_xong": "Người Mẫu C"}, "dong lo mau c"))
	dung("tìm không khớp", not cv.khop_tim({"ten": "Đóng lò nướng"}, "tat den"))
	la("ngày chọn hợp lệ", cv.khoang_xem("chon", "2026-11-02", HN), (datetime.date(2026, 11, 2),) * 2)
	la("ngày tương lai bị từ chối", cv.khoang_xem("chon", "2026-12-15", HN), (None, None))
	la("ngày sai bị từ chối", cv.khoang_xem("chon", "2026-13-40", HN), (None, None))


@ca("v806 tài khoản cửa hàng (phụ trách điểm d1): Đã hoàn thành ngày hôm qua sau Ra ca, mới nhất trước, đúng người bấm, đếm trong phạm vi; điểm khác không lọt")
def _cua_hang():
	dam = []
	with _mo(_bo(), (False, set(), {"d1"}), None, LICH, dam):
		kq = cv.danh_sach("hom_qua", None, "da_xong")
	la("chỉ Xong và Xong muộn của d1, mới nhất trước, thiếu giờ cuối", [r["ma"] for r in kq["dong"]], ["a2", "a3", "a1", "a5"])
	la("dòng a2: người bấm C, giờ sau nửa đêm, ca và ngày ca", (kq["dong"][0]["nguoi_xong"], kq["dong"][0]["xong"]["luc"], kq["dong"][0]["ten_ca"],
		kq["dong"][0]["ngay"]), ("Người Mẫu C", "01:30 ngày 14/12 (sau nửa đêm)", "Full Tối", "2026-12-13"))
	la("dòng a2 ghi người được giao A (khác người bấm C); việc chung để trống", (kq["dong"][0]["giao"], kq["dong"][2]["giao"]), ("Người Mẫu A", ""))
	la("số đếm trong phạm vi (không đếm việc điểm d2)", (kq["dem"][""], kq["dem"]["da_xong"], kq["dem"]["khong"]), (6, 4, 1))
	la("chip điểm theo quyền: chỉ d1", [d["ma"] for d in kq["diem"]], ["d1"])
	la("là quản lý, không sửa cấu hình", (kq["ql"], kq["sua_cau_hinh"]), (1, 0))
	la("dựng việc cho đúng hôm qua", dam, [("2026-12-13", "2026-12-13")])
	dung("việc điểm khác không lọt", all(r["diem"] == "d1" for r in kq["dong"]))


@ca("v806 xem ngày cũ: chỉ đọc việc đã có, không dựng việc cho ca đã qua lâu; ngày tương lai bị chặn ở máy chủ")
def _ngay_cu():
	dam = []
	cu = [_v("o1", ngay="2026-11-02", trang_thai=cv.XONG, luc_xong="2026-11-02 20:00:00", ho_ten_xong="Người Mẫu B", nv_xong="NV-B")]
	with _mo(cu, (True, set(), set()), None, [], dam):
		kq = cv.danh_sach("chon", None, "da_xong", None, "2026-11-02")
		la("ngày cũ đọc được", [r["ma"] for r in kq["dong"]], ["o1"])
		la("không dựng việc cho tháng trước", dam, [])
		kq = cv.danh_sach("chon", None, "da_xong", None, "2026-12-02")
		la("ngày trong tháng này vẫn dựng như chip Tháng này", dam, [("2026-12-02", "2026-12-02")])
		try:
			cv.danh_sach("chon", None, "da_xong", None, "2026-12-20")
			dung("ngày tương lai phải bị chặn", False)
		except frappe.ValidationError as e:
			dung("câu chặn: %s" % e, "hôm nay trở về trước" in str(e))


@ca("v806 nhân viên: chỉ thấy việc của ca mình (việc chung của nhóm, việc mình bấm), không thấy việc người khác ở ca khác; chi tiết chỉ xem, không chấm")
def _nhan_vien():
	hs = {"name": "HS-C", "nhan_vien": "NV-C", "ho_ten": "Người Mẫu C"}
	lich = LICH + [_l("L9", "NV-C", ngay="2026-12-12", ca="FS", ten_ca="Full Sáng")]
	bo = _bo() + [_v("c1", ngay="2026-12-12", nhom="ca:FT", trang_thai=cv.XONG, luc_xong="2026-12-12 21:00:00", ho_ten_xong="Người Mẫu B", nv_xong="NV-B")]
	with _mo(bo, (False, set(), set()), hs, lich):
		kq = cv.danh_sach("7_ngay", None, "da_xong")
		la("việc chung ca FT 13/12 và việc riêng của A mà C bấm; không có việc d2, không có ca FT 12/12 C không làm",
			sorted(r["ma"] for r in kq["dong"]), ["a1", "a2", "a3", "a5"])
		la("không phải quản lý: ẩn điểm tháng, cấu hình", (kq["ql"], kq["sua_cau_hinh"]), (0, 0))
		ct = cv.chi_tiet("a3")
		la("chi tiết chỉ xem: không chấm, không xét", (ct["cham_duoc"], ct["xet_duoc"], ct["ql"]), (0, 0, 0))
		la("người chấm lại tách riêng, đúng giờ chấm", (ct["cham"]["nguoi"], ct["cham"]["luc"], ct["cham"]["diem"], ct["xong"]["nguoi"]),
			("Quản Lý Mẫu", "08:15 ngày 14/12 (sau nửa đêm)", 8, "Người Mẫu A"))
		dung("việc điểm khác: chi tiết bị chặn", _bi_chan(lambda: cv.chi_tiet("b1")))
		dung("việc ca FT 12/12 không phải của C: chi tiết bị chặn", _bi_chan(lambda: cv.chi_tiet("c1")))
		dung("mã không có: bị chặn, không lộ", _bi_chan(lambda: cv.chi_tiet("khong-co")))


@ca("v806 chi tiết: người được giao (A) khác người bấm (C); việc chung ghi cả ca; thiếu dữ liệu nói chưa có thông tin")
def _chi_tiet():
	with _mo(_bo(), (True, set(), set()), None, LICH):
		ct = cv.chi_tiet("a2")
		la("giao A, bấm C, giờ qua đêm", (ct["giao"], ct["xong"]["nguoi"], ct["luc_xong"]), ("Người Mẫu A", "Người Mẫu C", "01:30 ngày 14/12 (sau nửa đêm)"))
		la("việc chung", cv.chi_tiet("a1")["giao"], "Cả ca Full Tối")
		ct = cv.chi_tiet("a5")
		la("thiếu dữ liệu", (ct["xong"]["nguoi"], ct["xong"]["luc"], ct["xong"]["thieu"]), (cv.CHUA_CO_TT, cv.CHUA_CO_TT, 1))
		la("chưa chấm lại thì không có người chấm", ct["cham"], None)
		la("quản lý chấm được việc người khác", ct["cham_duoc"], 1)


@ca("v806 ngoài phạm vi: người không quản lý, không hồ sơ bị chặn ở danh sách, số đếm, chi tiết, bằng chứng; quản lý điểm d2 không xem việc d1")
def _ngoai():
	with _mo(_bo(), (False, set(), set()), None, LICH):
		dung("danh sách (kèm số đếm) bị chặn", _bi_chan(lambda: cv.danh_sach("hom_qua", None, "da_xong")))
		dung("chi tiết bị chặn", _bi_chan(lambda: cv.chi_tiet("a1")))
	with _mo([_v("t1", trang_thai=cv.XONG, tep="/private/files/viec-t1.jpg", loai_tep="anh", nv_xong="NV-B")], (False, set(), {"d2"}), None, LICH):
		dung("quản lý d2: chi tiết việc d1 bị chặn", _bi_chan(lambda: cv.chi_tiet("t1")))
		dung("quản lý d2: ảnh bằng chứng việc d1 bị chặn", _bi_chan(lambda: cv.xem_tep("t1")))
		la("quản lý d2: danh sách không có việc d1", [r["ma"] for r in cv.danh_sach("hom_qua", None, "")["dong"]], [])


@ca("v806 trang và tìm ở máy chủ: lọc phạm vi, trạng thái, tìm TRƯỚC khi cắt trang; Tải thêm nối đúng phần còn lại, không trùng")
def _trang_may_chu():
	bo = [_v("p%02d" % i, trang_thai=cv.XONG, luc_xong="2026-12-13 %02d:%02d:00" % (8 + i // 60, i % 60), nv_xong="NV-B",
		ho_ten_xong="Người Mẫu Bình" if i % 2 else "Người Mẫu Cúc") for i in range(45)]
	bo += [_v("q%02d" % i, diem="d2", bo_phan="BP Bếp", trang_thai=cv.XONG, luc_xong="2026-12-13 23:%02d:00" % i) for i in range(20)]
	with _mo(bo, (False, set(), {"d1"}), None, LICH):
		t0 = cv.danh_sach("hom_qua", None, "da_xong")
		t1 = cv.danh_sach("hom_qua", None, "da_xong", None, None, None, 1)
		ma = [r["ma"] for r in t0["dong"] + t1["dong"]]
		la("đủ 45 việc trong phạm vi, không trùng, không lọt d2", (len(ma), len(set(ma)), any(m.startswith("q") for m in ma)), (45, 45, False))
		la("trang đầu còn 15, trang sau còn 0", (t0["con"], t1["con"], t0["tong"]), (15, 0, 45))
		la("mới nhất trước", ma[0], "p44")
		tim = cv.danh_sach("hom_qua", None, "da_xong", None, None, "mau cuc")
		la("tìm cả các trang chưa tải", (tim["tong"], all(r["nguoi_xong"] == "Người Mẫu Cúc" for r in tim["dong"])), (23, True))


@ca("v806 màn Công việc và lối từ Chấm công chạy thật (hanh_vi/viec_da_xong_806.js)")
def _man():
	r = subprocess.run(["node", "vagabond/khung/kiem_thu/hanh_vi/viec_da_xong_806.js"], cwd=GOC, capture_output=True, text=True, timeout=120)
	la(r.stdout[-1500:] + r.stderr[-1500:], r.returncode, 0)
	so = re.search(r"(\d+) ca dat, 0 ca hong", r.stdout)
	dung("đủ số ca", so and int(so.group(1)) >= 6)
