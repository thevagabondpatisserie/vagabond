"""Ca kiểm v874: Bạn đồng hành và Đậu tích phước trên màn Chấm công (ban_dong_hanh.py, dau_tich_phuoc.py).

Anh Việt duyệt 16/12/2026 (PR 808): bạn đồng hành lớn theo số ca, không phạt; Đậu tích phước là lời
cảm ơn riêng, tặng kèm là lời hứa, không điểm, không bảng xếp hạng. Dữ liệu trong ca là dữ liệu giả.
"""

import datetime
import re
import subprocess
import types
import unittest.mock as um
from pathlib import Path

from vagabond.khung.kiem_thu.nen import ca, dung, gia_lap, la, nem

frappe = gia_lap()
from vagabond import ban_dong_hanh as bdh  # noqa: E402
from vagabond import dau_tich_phuoc as dtp  # noqa: E402

GOC = Path(__file__).resolve().parents[3]
JS = GOC / "vagabond/public/js/bep/87-cham-cong.js"
TOI = frappe._dict(name="HS-GIA-1", nhan_vien="NV-GIA-1", ho_ten="Nguyễn Văn Giả")
BG = datetime.datetime(2026, 8, 15, 18, 0, 0)


@ca("v874 kiểm một lần tặng: người nhận, tự tặng, câu trống, quá dài, món lạ, món khác thiếu tên, trần ngày")
def _kiem():
	la("thiếu người nhận", dtp.kiem_gui("A", "", "Cảm ơn", "", "")[0], "Chọn người nhận hạt đậu.")
	dung("không tự tặng", "không tự tặng" in dtp.kiem_gui("A", "A", "Cảm ơn", "", "")[0])
	la("câu chỉ khoảng trắng", dtp.kiem_gui("A", "B", "   ", "", "")[0], "Viết một câu cảm ơn ngắn.")
	dung("câu quá 200", "dài quá" in dtp.kiem_gui("A", "B", "x" * 201, "", "")[0])
	la("câu đúng 200 vẫn được", dtp.kiem_gui("A", "B", "x" * 200, "", "")[0], None)
	dung("món lạ", "không có trong danh sách" in dtp.kiem_gui("A", "B", "Cảm ơn", "ruou", "")[0])
	la("món khác thiếu tên", dtp.kiem_gui("A", "B", "Cảm ơn", "mon_khac", "  ")[0], "Ghi tên món bạn muốn tặng kèm.")
	loi, s = dtp.kiem_gui("A", "B", "  Cảm ơn   bạn  ", "mon_khac", " Một ly  nước mía ")
	la("làm sạch khoảng trắng", (loi, s), (None, {"cau": "Cảm ơn bạn", "kem": "mon_khac", "mon": "Một ly nước mía"}))
	la("món thường bỏ tên món", dtp.kiem_gui("A", "B", "Cảm ơn", "tra_sua", "lạ")[1]["mon"], "")
	la("kem None là chỉ lời cảm ơn", dtp.kiem_gui("A", "B", "Cảm ơn", None, "")[1]["kem"], "")
	la("tới trần ngày", dtp.kiem_gui("A", "B", "Cảm ơn", "", "", dtp.TRAN_NGAY)[0] is not None, True)
	la("dưới trần ngày", dtp.kiem_gui("A", "B", "Cảm ơn", "", "", dtp.TRAN_NGAY - 1)[0], None)


@ca("v874 khoảng ngày Hũ đậu và chữ giờ: thứ Hai đầu tuần, ngày 1, cuối tháng 2, nửa đêm, hôm qua qua tháng")
def _ngay():
	d = datetime.date
	la("tuần: Chủ Nhật 16/08 về thứ Hai 10/08", dtp.tu_ngay("tuan", d(2026, 8, 16)), d(2026, 8, 10))
	la("tuần: thứ Hai giữ nguyên", dtp.tu_ngay("tuan", d(2026, 8, 10)), d(2026, 8, 10))
	la("tuần qua tháng", dtp.tu_ngay("tuan", d(2026, 3, 1)), d(2026, 2, 23))
	la("tháng: 28/02", dtp.tu_ngay("thang", d(2026, 2, 28)), d(2026, 2, 1))
	la("tháng: 31/12", dtp.tu_ngay("thang", d(2026, 12, 31)), d(2026, 12, 1))
	la("khoảng lạ là tháng", dtp.tu_ngay("abc", d(2026, 12, 31)), d(2026, 12, 1))
	la("tất cả", dtp.tu_ngay("tat", d(2026, 12, 31)), None)
	hn = d(2026, 3, 1)
	la("hôm nay", dtp.chu_luc(datetime.datetime(2026, 3, 1, 0, 0), hn), "Hôm nay 00:00")
	la("hôm qua qua tháng", dtp.chu_luc(datetime.datetime(2026, 2, 28, 23, 59), hn), "Hôm qua 23:59")
	la("ngày khác", dtp.chu_luc(datetime.datetime(2026, 2, 26, 8, 0), hn), "Thứ Năm 26/02")
	la("trống", dtp.chu_luc(None, hn), "")
	la("bộ phận bỏ đuôi công ty", (dtp.ten_bo_phan("Phục vụ - TV"), dtp.ten_bo_phan("Bếp"), dtp.ten_bo_phan(None)), ("Phục vụ", "Bếp", ""))


@ca("v874 một nguồn: mã 8 bạn đồng hành và mã tặng kèm trên app khớp máy chủ, đủ hình cho mỗi mã")
def _mot_nguon():
	js = JS.read_text(encoding="utf-8")
	khoi = js[js.index("var BDH_DS = ["):js.index("var BDH_CAP")]
	la("8 bạn cùng thứ tự", tuple(re.findall(r"ma: '([a-z-]+)'", khoi)), bdh.DS_MA)
	kk = js[js.index("var BDH_KEM = ["):js.index("function bdhAnhDau")]
	app = re.findall(r"\{ k: '([a-z_]*)', ten: '([^']+)', mon: '[^']+', anh: '([a-z-]+)' \}", kk)
	la("mã và nhãn tặng kèm", [(k, t) for k, t, _ in app], list(dtp.KEM.items()))
	hinh = GOC / "vagabond/public/images/ban_dong_hanh"
	thieu = [a for _, _, a in app if not (hinh / ("dau-%s.png" % a)).exists()]
	thieu += ["%s-%s-%d" % (m, d, c) for m in bdh.DS_MA for d in ("chao", "vuon-vai", "ngu") for c in (1, 2, 3)
		if not (hinh / ("%s-%s-%d.png" % (m, d, c))).exists()]
	la("đủ hình", thieu, [])
	dung("mọi nhãn tặng kèm có chữ Tặng kèm (anh Việt 16/12)", all(t.startswith("Tặng kèm") for k, t in dtp.KEM.items() if k))
	la("mã bạn hợp lệ", (bdh.ma_hop_le(" meo-muop "), bdh.ma_hop_le("am-tra"), bdh.ma_hop_le(None)), ("meo-muop", None, None))


class _Doc(dict):
	def __getattr__(self, k):
		return self.get(k)

	def insert(self, **k):
		_Doc.da_ghi.append(dict(self, flags=vars(self.flags).copy()))
		self["name"] = "DTP-GIA-%d" % len(_Doc.da_ghi)


def _vao_gui(khoa_cu=None, dem=0, nv=None):
	"""Chạy _gui với frappe giả: khoa_cu là hạt đã ghi với cùng khoá; dem số hạt đã tặng hôm nay."""
	_Doc.da_ghi = []
	nv = nv if nv is not None else frappe._dict(name="NV-GIA-2", employee_name="Trần Thị Giả", status="Active")

	def get_value(dt, loc, cot=None, **k):
		if dt == dtp.DT:
			return khoa_cu
		if dt == "Employee":
			return nv if nv and loc == nv.get("name") else None
		return None

	def get_doc(d):
		x = _Doc(d)
		x.flags = types.SimpleNamespace()
		return x
	dem_goi = []

	def count(dt, loc):
		dem_goi.append(loc)
		return dem
	return um.patch.multiple(frappe.db, get_value=get_value, count=count, create=True), um.patch.object(frappe, "get_doc", get_doc), dem_goi


@ca("v874 tặng hạt đậu: bấm hai lần cùng khoá chỉ ghi một hạt; người nghỉ việc, tự tặng, quá trần bị chặn; ghi có cờ và khoá theo người")
def _gui():
	p1, p2, dem_goi = _vao_gui()
	with p1, p2:
		r = dtp._gui(TOI, "NV-GIA-2", "Cảm ơn bạn đã đỡ quầy.", "tra_sua", "", "k1", BG)
	la("ghi một hạt", len(_Doc.da_ghi), 1)
	g = _Doc.da_ghi[0]
	la("người tặng là người đăng nhập, khoá theo người", (g["nguoi_gui"], g["ten_nhan"], g["khoa"], g["flags"].get("vgb_dau")),
		("NV-GIA-1", "Trần Thị Giả", "NV-GIA-1:k1", True))
	la("trả tên người nhận", r["ten"], "Trần Thị Giả")
	la("đếm trần ngày theo người tặng từ nửa đêm", dem_goi[0], {"nguoi_gui": "NV-GIA-1", "luc": [">=", datetime.datetime(2026, 8, 15)]})
	p1, p2, _ = _vao_gui(khoa_cu=frappe._dict(name="DTP-CU", ten_nhan="Trần Thị Giả"))
	with p1, p2:
		r = dtp._gui(TOI, "NV-GIA-2", "Cảm ơn", "", "", "k1", BG)
	la("bấm lại cùng khoá: không ghi thêm", (len(_Doc.da_ghi), r["ma"], r.get("lap")), (0, "DTP-CU", 1))
	p1, p2, _ = _vao_gui(nv=frappe._dict(name="NV-GIA-2", employee_name="X", status="Left"))
	with p1, p2:
		nem("người đã nghỉ", lambda: dtp._gui(TOI, "NV-GIA-2", "Cảm ơn", "", "", "k2", BG), frappe.ValidationError)
	la("không ghi cho người đã nghỉ", len(_Doc.da_ghi), 0)
	p1, p2, _ = _vao_gui()
	with p1, p2:
		nem("tự tặng", lambda: dtp._gui(TOI, "NV-GIA-1", "Cảm ơn", "", "", "k3", BG), frappe.ValidationError)
	p1, p2, _ = _vao_gui(dem=dtp.TRAN_NGAY)
	with p1, p2:
		nem("quá trần ngày", lambda: dtp._gui(TOI, "NV-GIA-2", "Cảm ơn", "", "", "k4", BG), frappe.ValidationError)
	la("không ghi khi bị chặn", len(_Doc.da_ghi), 0)


@ca("v874 Hũ đậu chỉ đọc hạt của mình: mọi lượt đọc, đếm có lọc theo người đăng nhập; chỉ hạt nhận được đang hiện thành đã xem")
def _hu():
	dem_goi, doc_goi, sql_goi = [], [], []
	dong = [frappe._dict(name="DTP-1", ten_gui="Bảo Ngọc", ten_nhan="Nguyễn Văn Giả", cau="Cảm ơn", kem="tra_sua", mon="",
		da_moi=0, da_doc=0, luc=datetime.datetime(2026, 8, 15, 8, 0))]

	def get_all(dt, filters=None, **k):
		doc_goi.append(filters)
		return dong
	vao = um.patch.multiple(frappe.db, count=lambda dt, loc: dem_goi.append(loc) or 0, sql=lambda q, a=None, **k: sql_goi.append((q, a)), create=True)
	with vao, um.patch.object(frappe, "get_all", get_all), um.patch.object(dtp, "_toi", lambda: TOI):
		r = dtp.hu_dau("nhan", "cho_moi", "tuan")
		dung("mọi lượt đếm có người đăng nhập", all("NV-GIA-1" in (x.get("nguoi_nhan"), x.get("nguoi_gui")) for x in dem_goi))
		la("lọc danh sách", doc_goi[0], {"luc": [">=", datetime.datetime(2026, 8, 10)], "nguoi_nhan": "NV-GIA-1", "kem": ["is", "set"], "da_moi": 0})
		la("đánh dấu đã xem đúng hạt, đúng người nhận", sql_goi[0][1], {"m": ("DTP-1",), "nv": "NV-GIA-1"})
		la("dòng hiện tên người tặng", (r["dong"][0]["ten"], r["dong"][0]["luc"]), ("Bảo Ngọc", "Hôm nay 08:00"))
		doc_goi.clear(); sql_goi.clear(); dem_goi.clear()
		r = dtp.hu_dau("gui", "", "tat")
		la("xem đã tặng: lọc theo người tặng, không lọc ngày", doc_goi[0], {"nguoi_gui": "NV-GIA-1"})
		la("xem đã tặng không đánh dấu đã xem", sql_goi, [])
		la("dòng hiện tên người nhận", r["dong"][0]["ten"], "Nguyễn Văn Giả")


@ca("v874 Đã được mời: chỉ người nhận ghi được, đọc sau khoá dòng, hạt chỉ có lời cảm ơn thì báo, bấm lại không ghi lại")
def _da_moi():
	ghi = []
	for dong, ky_vong in (([], "khong_thay"), ([frappe._dict(name="D", nguoi_nhan="NV-KHAC", kem="ca_phe", da_moi=0)], "khong_thay"),
			([frappe._dict(name="D", nguoi_nhan="NV-GIA-1", kem="", da_moi=0)], "khong_kem"),
			([frappe._dict(name="D", nguoi_nhan="NV-GIA-1", kem="ca_phe", da_moi=1)], "lap"),
			([frappe._dict(name="D", nguoi_nhan="NV-GIA-1", kem="ca_phe", da_moi=0)], "ghi")):
		cau = []
		vao = um.patch.multiple(frappe.db, sql=lambda q, a=None, **k: cau.append(q) or dong, set_value=lambda *a, **k: ghi.append(a), create=True)
		with vao, um.patch.object(dtp, "_toi", lambda: TOI):
			if ky_vong in ("khong_thay", "khong_kem"):
				nem(ky_vong, lambda: dtp.da_moi("D"), frappe.ValidationError)
			else:
				n = len(ghi)
				dtp.da_moi("D")
				la(ky_vong, len(ghi) - n, 1 if ky_vong == "ghi" else 0)
		dung("đọc dòng có khoá " + ky_vong, "for update" in cau[0])
	la("ghi đúng ô", ghi[-1][2]["da_moi"], 1)


@ca("v874 màn Chấm công, Hũ đậu, Tặng đậu tích phước chạy thật trong DOM giả (hanh_vi/ban_dong_hanh_874.js)")
def _hanh_vi():
	r = subprocess.run(["node", "vagabond/khung/kiem_thu/hanh_vi/ban_dong_hanh_874.js"], cwd=GOC, capture_output=True, text=True, timeout=120)
	la("node xanh", (r.returncode, r.stderr[-600:]), (0, ""))
	dung("đủ ca", "ca dat" in r.stdout)


@ca("v875 Góc tĩnh toàn màn hình: logic chuỗi, mõ, tiếng, ba kiểu chạy thật trong node (hanh_vi/tinh_tam_toan_man_875.cjs); app nạp đúng tệp và đủ hình")
def _tinh_tam_toan_man():
	r = subprocess.run(["node", "vagabond/khung/kiem_thu/hanh_vi/tinh_tam_toan_man_875.cjs"], cwd=GOC, capture_output=True, text=True, timeout=120)
	la("node xanh", (r.returncode, r.stderr[-600:]), (0, ""))
	js = JS.read_text(encoding="utf-8")
	dung("app nạp tệp toàn màn hình, không còn hộp nhỏ", "tinh_tam_toan_man.js" in js and "bdhKhungTinh" not in js and "bdhTiengMo" not in js)
	dung("tệp mã có trong app", (GOC / "vagabond/public/js/tinh_tam_toan_man.js").exists())
