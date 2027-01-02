"""Ca kiểm v828: Ghi chính thức hàng loạt người thử việc chuyển từ iPOS (anh Việt chọn 16/12/2026).

Dữ liệu trong ca là dữ liệu giả.
"""

import json
import re
import subprocess
import types
import unittest.mock as um
from pathlib import Path

from vagabond.khung.kiem_thu import loc_gon_ma
from vagabond.khung.kiem_thu.nen import ca, dung, gia_lap, la, nem

frappe = gia_lap()
from vagabond import thu_viec as TV  # noqa: E402

GOC = Path(__file__).resolve().parents[3]
HN = "2026-12-16"


def _r(ma, bd="", het="", tt="Đang thử việc"):
	return {"ho_so": ma, "ho_ten": "Người " + ma, "ten_bo_phan": "Bếp", "tv_ipos": tt, "ngay_bat_dau": bd, "het_thu_viec": het}


@ca("v828 ngày chính thức: iPOS có ngày hết thì cộng 1, không có thì vào làm cộng 60 ngày; chưa tới thì chưa ghi; thiếu ngày thì Cần sửa")
def _ke_hoach():
	kh = TV.ke_hoach_ct([
		_r("A", bd="2026-05-12", het="2026-07-11"),
		_r("B", bd="2026-07-21", tt="Chưa rõ"),
		_r("C", bd="2026-11-01"),
		_r("D"),
		_r("E", bd="2026-10-17"),
		_r("F", bd="2026-06-01", het="2026-05-01"),
		_r("G", bd="2026-05-01", tt="Chính thức"),
		_r("H", bd="2025-12-31"),
	], HN)
	d = {x["ho_so"]: x for x in kh["dong"]}
	la("có ngày hết iPOS", (d["A"]["kq"], d["A"]["ngay"], d["A"]["cach"]), ("se_ghi", "2026-07-12", "ipos"))
	la("chưa rõ: vào làm + 60", (d["B"]["kq"], d["B"]["ngay"], d["B"]["cach"]), ("se_ghi", "2026-09-19", "vao_lam"))
	la("chưa đủ 60 ngày", (d["C"]["kq"], d["C"]["ngay"]), ("chua_toi", "2026-12-31"))
	dung("chưa tới nói rõ ngày", "31/12/2026" in d["C"]["ly_do"])
	la("thiếu cả hai ngày", (d["D"]["kq"], d["D"]["ngay"]), ("loi", ""))
	la("đúng 60 ngày tới hôm nay thì ghi", (d["E"]["kq"], d["E"]["ngay"]), ("se_ghi", HN))
	la("ngày hết iPOS trước ngày vào làm: Cần sửa theo luật ghi nhận từng người", (d["F"]["kq"], d["F"]["ly_do"]), ("loi", "Ngày phải sau ngày vào làm."))
	la("đã chính thức: không ghi", d["G"]["kq"], "loi")
	la("qua năm", d["H"]["ngay"], "2026-03-01")
	la("đếm", kh["dem"], {"se_ghi": 4, "chua_toi": 1, "loi": 3})
	la("không có người", TV.ke_hoach_ct([], HN)["dong"], [])
	la("ngày giờ hay chữ đều đọc được", TV.ke_hoach_ct([_r("X", bd="2026-01-01 08:00:00")], HN)["dong"][0]["ngay"], "2026-03-02")


class _Doc(types.SimpleNamespace):
	pass


@ca("v828 ghi hàng loạt: khoá chung, tính lại sau khoá, khoá từng hồ sơ rồi đọc lại; người vừa ghi nhận tay hay vừa nghỉ thì bỏ qua; nhả khoá kể cả khi lỗi")
def _ghi():
	from vagabond import ho_so_nhan_su as hs_m
	bd = "2026-05-01"
	docs = {"A": _Doc(name="A", tv_ipos="Đang thử việc", nhan_vien="E-A", ngay_bat_dau=bd, het_thu_viec=None),
		"B": _Doc(name="B", tv_ipos="Chính thức", nhan_vien="E-B", ngay_bat_dau=bd, het_thu_viec=None),
		"C": _Doc(name="C", tv_ipos="Chưa rõ", nhan_vien="E-C", ngay_bat_dau=bd, het_thu_viec=None),
		# Codex #800: lượt Nhập ngày chính thức từ iPOS vừa ghi ngày hết thử việc SAU lúc lập kế hoạch.
		"G": _Doc(name="G", tv_ipos="Đang thử việc", nhan_vien="E-G", ngay_bat_dau=bd, het_thu_viec="2026-08-31"),
		"H": _Doc(name="H", tv_ipos="Đang thử việc", nhan_vien="E-H", ngay_bat_dau=bd, het_thu_viec="2026-12-31"),
		# Codex #800: Kế toán vừa nhập ngày chính thức thẳng trên Employee.
		"K": _Doc(name="K", tv_ipos="Chưa rõ", nhan_vien="E-K", ngay_bat_dau=bd, het_thu_viec=None)}
	trang = {"E-A": ("Active", None), "E-B": ("Active", None), "E-C": ("Left", None), "E-G": ("Active", None),
		"E-H": ("Active", None), "E-K": ("Active", "2026-06-15")}
	khoa_nv = []

	def gv(dt, n, f, *a, **k):
		khoa_nv.append((n, k.get("for_update")))
		return frappe._dict(status=trang[n][0], final_confirmation_date=trang[n][1])
	sql, ghi_nv, luu, nk, khoa = [], [], [], [], []

	def sq(q, v=None, *a, **k):
		sql.append((q, v))
		return [[1]]
	ds = [_r("A", bd=bd), _r("B", bd=bd), _r("C", bd=bd), _r("D", bd="2026-12-10"), _r("G", bd=bd), _r("H", bd=bd), _r("K", bd=bd)]
	with um.patch.object(frappe.db, "sql", sq), \
			um.patch.object(TV, "ds_tv_ipos", lambda chi_hs=None: [dict(x) for x in ds]), \
			um.patch.object(TV, "_hom_nay", lambda: TV._ngay(HN)), \
			um.patch.object(hs_m, "_doc_khoa", lambda m: (khoa.append(m), docs[m])[1]), \
			um.patch.object(hs_m, "_luu", lambda d: luu.append(d.name)), \
			um.patch.object(hs_m, "_ghi_nk", lambda d, v, g="": nk.append((d.name, v, g))), \
			um.patch.object(frappe.db, "get_value", gv, create=True), \
			um.patch.object(frappe.db, "set_value", lambda dt, n, f, v, *a, **k: ghi_nv.append((dt, n, f, v)), create=True):
		kq = TV.lam_ghi_ct()
	la("khoá từng hồ sơ Sẽ ghi (không khoá người chưa tới ngày)", khoa, ["A", "B", "C", "G", "H", "K"])
	la("chỉ ghi người còn thử việc, đang làm, chưa có ngày chính thức; ngày tính lại từ hồ sơ đã khoá", ghi_nv,
		[("Employee", "E-A", "final_confirmation_date", "2026-06-30"), ("Employee", "E-G", "final_confirmation_date", "2026-09-01")])
	la("Employee đọc kèm khoá dòng", sorted(set(khoa_nv)), [("E-A", True), ("E-C", True), ("E-G", True), ("E-H", True), ("E-K", True)])
	la("ngày hết mới sau hôm nay thì chưa ghi", (docs["H"].tv_ipos, [d["kq"] for d in kq["dong"] if d["ho_so"] == "H"]), ("Đang thử việc", ["chua_toi"]))
	la("ngày Kế toán đã nhập giữ nguyên", (docs["K"].tv_ipos, trang["E-K"][1]), ("Chưa rõ", "2026-06-15"))
	la("hồ sơ", (docs["A"].tv_ipos, docs["A"].tv_ipos_xong, docs["B"].tv_ipos), ("Chính thức", "2026-06-30", "Chính thức"))
	la("lưu và nhật ký", (luu, nk[0][1]), (["A", "G"], "Ghi chính thức hàng loạt"))
	dung("nhật ký nói cách tính", "Vào làm cộng 60 ngày" in nk[0][2])
	la("đếm đã ghi", kq["da_ghi"], 2)
	la("lấy rồi nhả khoá chung", [q.split("(")[0].split()[-1] for q, v in sql], ["get_lock", "release_lock"])
	sql.clear()

	def hong(m):
		raise RuntimeError("x")
	with um.patch.object(frappe.db, "sql", sq), \
			um.patch.object(TV, "ds_tv_ipos", lambda chi_hs=None: [dict(x) for x in ds]), \
			um.patch.object(TV, "_hom_nay", lambda: TV._ngay(HN)), \
			um.patch.object(hs_m, "_doc_khoa", hong):
		nem("lỗi giữa chừng", TV.lam_ghi_ct)
	dung("lỗi vẫn nhả khoá", "release_lock" in sql[-1][0])
	with um.patch.object(frappe.db, "sql", lambda *a, **k: [[0]]):
		nem("đang có lượt khác", TV.lam_ghi_ct)


@ca("v828 quyền: Kế toán, giám đốc chạy thử và ghi được; vai khác bị chặn; hai hàm có trong danh sách cửa ngõ")
def _quyen():
	goi = []
	with um.patch.object(TV, "_vai", lambda: {"Sales User"}), um.patch.object(TV, "_pns_thao_tac", lambda v: False), \
			um.patch.object(TV, "lam_ghi_ct", lambda *a, **k: goi.append(1)):
		nem("Sales không xem trước", TV.chay_thu_ct)
		nem("Sales không ghi", TV.ghi_ct)
	la("không chạm tới phần ghi", goi, [])
	with um.patch.object(TV, "_vai", lambda: {"Giám đốc"}), um.patch.object(TV, "_pns_thao_tac", lambda v: False), \
			um.patch.object(TV, "ds_tv_ipos", lambda chi_hs=None: [_r("A", bd="2026-05-01")]), \
			um.patch.object(TV, "_hom_nay", lambda: TV._ngay(HN)):
		kq = TV.chay_thu_ct()
		la("giám đốc xem trước", (kq["dem"], kq["so_ngay"]), ({"se_ghi": 1}, 60))
	dung("Giám đốc là người duyệt", TV.la_nguoi_duyet({"Giám đốc"}))
	s = (GOC / "vagabond/khung/kiem_thu/thu_cua_ngo.py").read_text(encoding="utf-8")
	dung("cửa ngõ", '"chay_thu_ct", "ghi_ct"' in s)


@ca("v828 dòng việc nhắc mở màn Ghi chính thức hàng loạt, nói rõ iPOS ghi gì; chỉ người có hồ sơ Nhân viên đang làm")
def _viec():
	import sys
	import vagabond
	vtd = types.ModuleType("vagabond.viec_tu_dong")
	vtd.dong_viec = lambda l, ma, tieu, phu, ngay, qh: {"loai": l, "ma": ma, "tieu_de": tieu, "phu": phu}
	ds = [frappe._dict(name="A", ho_ten="Người A", ten_bo_phan="Bếp", tv_ipos="Chưa rõ", ngay_bat_dau="2026-05-01")]
	with um.patch.object(TV, "ds_tv_ipos", lambda chi_hs=None: ds), um.patch.dict(sys.modules, {"vagabond.viec_tu_dong": vtd}), \
			um.patch.object(vagabond, "viec_tu_dong", vtd, create=True):
		v = TV.viec_tv_ipos()
	la("mở màn mới", (v[0]["mo"], v[0]["tieu_de"]), ("ghi_ct", "Ghi chính thức người thử việc từ iPOS"))
	dung("nói iPOS chưa có dữ liệu", "chưa có dữ liệu thử việc" in v[0]["phu"])
	hs = [frappe._dict(name="A", nhan_vien="E1"), frappe._dict(name="B", nhan_vien="E2"), frappe._dict(name="C", nhan_vien="E3")]
	goi = []

	def ga(dt, filters=None, **k):
		goi.append((dt, filters))
		return hs if dt != "Employee" else [frappe._dict(name="E1", final_confirmation_date=None),
			frappe._dict(name="E3", final_confirmation_date="2026-06-15")]
	with um.patch.object(frappe, "get_all", ga):
		r = TV.ds_tv_ipos()
	la("bỏ người đã nghỉ và người đã có ngày chính thức trên Employee (Codex #800)", [x["ho_so"] for x in r], ["A"])
	la("lọc Employee đang làm trong một lần đọc", goi[1], ("Employee", {"name": ["in", ["E1", "E2", "E3"]], "status": "Active"}))


@ca("v914 dòng việc chỉ hiện người đã tới ngày chính thức; thiếu ngày vẫn hiện để ghi tay")
def _viec_toi_han():
	import sys
	import vagabond
	vtd = types.ModuleType("vagabond.viec_tu_dong")
	vtd.dong_viec = lambda l, ma, tieu, phu, ngay, qh: {"loai": l, "ma": ma, "tieu_de": tieu, "phu": phu}
	r = lambda ma, bd=None, het=None: frappe._dict(name=ma, ho_ten="Người " + ma, ten_bo_phan="Bếp", tv_ipos="Đang thử việc",
		ngay_bat_dau=bd, het_thu_viec=het)
	ds = [
		r("DU", bd="2026-06-01"),            # 01/06 + 60 = 31/07, đã qua
		r("MOC", bd="2026-06-16"),           # 16/06 + 60 = 15/08, đúng hôm nay
		r("CHUA", bd="2026-07-01"),          # 01/07 + 60 = 30/08, chưa tới
		r("HET_IPOS", bd="2026-07-20", het="2026-08-20"),  # iPOS ghi hết 20/08, chưa tới
		r("THIEU"),                          # thiếu ngày: vẫn nhắc để ghi tay
	]
	with um.patch.object(TV, "ds_tv_ipos", lambda chi_hs=None: ds), um.patch.object(TV, "_hom_nay", lambda: TV._ngay("2026-08-15")), \
			um.patch.dict(sys.modules, {"vagabond.viec_tu_dong": vtd}), um.patch.object(vagabond, "viec_tu_dong", vtd, create=True):
		v = TV.viec_tv_ipos()
	la("chỉ người tới hạn và người thiếu ngày", [x["ma"] for x in v], ["DU", "MOC", "THIEU"])
	la("cùng luật với xem trước", sorted(d["ho_so"] for d in TV.ke_hoach_ct(
		[{"ho_so": h.name, "tv_ipos": h.tv_ipos, "ngay_bat_dau": h.ngay_bat_dau, "het_thu_viec": h.het_thu_viec} for h in ds],
		"2026-08-15")["dong"] if d["kq"] != TV.CT_CHUA_TOI), ["DU", "MOC", "THIEU"])


@ca("v828 màn app: vgbGo mở màn từ dòng việc, nút ở ô Nhân viên, lọc ba hàng chip (chạy thật tctLoc bằng node)")
def _man():
	s = (GOC / "vagabond/public/js/bep/86-chuyen-ho-so.js").read_text(encoding="utf-8")
	t = (GOC / "vagabond/public/js/bep/02-trang-chu.js").read_text(encoding="utf-8")
	n = (GOC / "vagabond/public/js/bep/85-nhan-vien.js").read_text(encoding="utf-8")
	dung("dòng việc mở màn", "x.mo === 'ghi_ct') return go(scrTvCt)" in t)
	dung("nút ở ô Nhân viên", "data-nvtct" in n and "go(scrTvCt)" in n)
	dung("gọi đúng hàm máy chủ", "vagabond.thu_viec.chay_thu_ct" in s and "vagabond.thu_viec.ghi_ct" in s)
	m = re.search(r"var TCT_KQ = .*?\nvar tctS = null;", s, re.S)
	f = re.search(r"function tctLoc\(dong, loc, bo\) \{.*?\n\}\n", s, re.S)
	js = (loc_gon_ma.ma() + "function vgbKhop(a, q) { return a.join(' ').toLowerCase().indexOf(q.toLowerCase()) >= 0; }\n" + m.group(0) + "\n" + f.group(0) +
		"var d=[{ho_ten:'An',bo_phan:'Bếp',kq:'se_ghi',tv_ipos:'Chưa rõ',cach:'vao_lam'},{ho_ten:'Bình',bo_phan:'Sales',kq:'chua_toi',tv_ipos:'Đang thử việc',cach:'ipos'}];" +
		"console.log(JSON.stringify([tctLoc(d,{kq:'se_ghi'}).length, tctLoc(d,{kq:'se_ghi'},'kq').length, tctLoc(d,{tt:'Đang thử việc'}).length, tctLoc(d,{cach:'vao_lam'}).length, tctLoc(d,{tim:'sales'}).length, TCT_KQ.length, TCT_TT.length, TCT_CACH.length]));")
	ra = subprocess.run(["node", "-e", js], capture_output=True, text=True, timeout=30)
	la("lọc", json.loads(ra.stdout or "null"), [1, 2, 1, 1, 1, 4, 3, 3])
	for chu in ("Sẽ ghi", "Chưa tới ngày", "Cần sửa", "Mọi trạng thái", "Chưa có dữ liệu", "Vào làm + 60 ngày"):
		dung("chip ngắn: " + chu, len(chu) <= 18)
	dung("không có dấu gạch dài", "\u2014" not in s and "\u2013" not in s)
