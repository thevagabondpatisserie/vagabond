"""Ca kiểm #762: chip Tất cả ở hàng Bộ phận của Xếp lịch.

Tất cả là cờ lọc riêng (tat_ca), không phải mã bộ phận: gộp đúng các bộ phận người xếp được phép ở
điểm đang chọn, không gộp điểm. + Thêm người thấy đủ người các bộ phận đó, mỗi nhân viên một dòng.
Ca riêng của bộ phận chỉ nhận người bộ phận đó (kiểm ở máy chủ). Gửi lịch, Chép tuần, Nhận hết đòi
rõ phạm vi: một bộ phận, hoặc cờ Tất cả kèm điểm làm (v948). Dữ liệu giả.
"""

import subprocess
from pathlib import Path
from unittest.mock import patch

from vagabond.khung.kiem_thu.nen import ca, dung, la, BANG_GIA
from vagabond import cham_cong as cc

GOC = Path(__file__).resolve().parents[3]

CA = [{"ma": "fs", "ten": "Full Sáng", "vao": "06:00", "ra": "14:30", "hoat_dong": 1, "diem": [], "bo_phan": []},
	{"ma": "cb", "ten": "Ca bếp", "vao": "07:00", "ra": "15:00", "hoat_dong": 1, "diem": ["d1"], "bo_phan": ["BP2"]},
	{"ma": "cv", "ten": "Ca bảo vệ đêm", "vao": "22:00", "ra": "06:00", "hoat_dong": 1, "diem": [], "bo_phan": ["BP1"]},
	{"ma": "tat", "ten": "Ca tắt", "vao": "08:00", "ra": "12:00", "hoat_dong": 0, "diem": [], "bo_phan": []},
	{"ma": "d2r", "ten": "Ca riêng điểm hai", "vao": "09:00", "ra": "17:00", "hoat_dong": 1, "diem": ["d2"], "bo_phan": []}]


@ca("#762 bp_tat_ca: Tất cả bằng đúng hợp các bộ phận được xếp ở điểm đang chọn (toàn quyền, quản lý điểm, quản lý bộ phận)")
def _pham_vi():
	ds = ["BP1", "BP2", "BP3"]
	la("Kế toán, giám đốc: mọi bộ phận", cc.bp_tat_ca(ds, (True, set(), set()), "d1"), ds)
	la("phụ trách điểm d1 ở d1: mọi bộ phận", cc.bp_tat_ca(ds, (False, set(), {"d1"}), "d1"), ds)
	la("phụ trách điểm d1 ở d2: không bộ phận nào", cc.bp_tat_ca(ds, (False, set(), {"d1"}), "d2"), [])
	la("phụ trách Bếp: chỉ Bếp", cc.bp_tat_ca(ds, (False, {"BP2"}, set()), "d1"), ["BP2"])
	la("phụ trách Bếp và điểm d1 ở d2: chỉ Bếp", cc.bp_tat_ca(ds, (False, {"BP2"}, {"d1"}), "d2"), ["BP2"])
	# So với điều kiện chặn khi chọn từng bộ phận trong xep_lich_xem: bộ phận b xem được khi tat hoặc b trong bp hoặc diem trong ds_diem.
	for pv in ((True, set(), set()), (False, {"BP1", "BP3"}, set()), (False, set(), {"d2"}), (False, {"BP2"}, {"d1"})):
		for d in ("d1", "d2"):
			tung = [b for b in ds if pv[0] or b in pv[1] or d in pv[2]]
			la("hợp từng bộ phận %s %s" % (sorted(pv[1]), d), cc.bp_tat_ca(ds, pv, d), tung)


@ca("#762 ca_cua_diem_bp: ca chung và ca riêng của bộ phận được xem, đúng điểm; ca tắt, ca điểm khác không hiện; một bộ phận như cũ")
def _ca():
	la("Tất cả ở d1", [c["ma"] for c in cc.ca_cua_diem_bp(CA, "d1", ["BP1", "BP2", "BP3"])], ["fs", "cb", "cv"])
	la("Tất cả ở d2", [c["ma"] for c in cc.ca_cua_diem_bp(CA, "d2", ["BP1", "BP2", "BP3"])], ["fs", "cv", "d2r"])
	la("chỉ Phục vụ ở d1", [c["ma"] for c in cc.ca_cua_diem_bp(CA, "d1", ["BP3"])], ["fs"])
	la("bộ phận rỗng: chỉ ca chung", [c["ma"] for c in cc.ca_cua_diem_bp(CA, "d1", [""])], ["fs"])
	cu = [c for c in CA if c.get("hoat_dong") and (not c.get("diem") or "d1" in c["diem"]) and (not c.get("bo_phan") or "BP2" in c["bo_phan"])]
	la("một bộ phận: giống điều kiện cũ", cc.ca_cua_diem_bp(CA, "d1", ["BP2"]), cu)


@ca("#762 gop_nhan_vien: mỗi nhân viên một dòng dù nhiều hồ sơ, người trùng tên khác mã đều có, xếp theo tên")
def _gop():
	ds = [{"nhan_vien": "E2", "ho_ten": "Nguyễn An", "bo_phan": "BP2"}, {"nhan_vien": "E1", "ho_ten": "Nguyễn An", "bo_phan": "BP1"},
		{"nhan_vien": "E4", "ho_ten": "Lê Chi", "bo_phan": "BP3"}, {"nhan_vien": "E4", "ho_ten": "Lê Chi", "bo_phan": "BP3"},
		{"nhan_vien": "", "ho_ten": "Không mã"}]
	la("gộp", [(n["nhan_vien"], n["bo_phan"]) for n in cc.gop_nhan_vien(ds)], [("E4", "BP3"), ("E1", "BP1"), ("E2", "BP2")])
	la("250 người không mất ai", len(cc.gop_nhan_vien([{"nhan_vien": "E%03d" % i, "ho_ten": "Người %d" % (i % 7)} for i in range(250)])), 250)


@ca("#762 ca_nhan_duoc: ca riêng Bếp không nhận người Bảo vệ; ca chỉ ở d1 không xếp ở d2; ca chung nhận mọi bộ phận")
def _nhan():
	c = {x["ma"]: x for x in CA}
	la("Bếp vào ca bếp", cc.ca_nhan_duoc(c["cb"], "BP2", "d1"), "")
	dung("Bảo vệ vào ca bếp bị chặn", "chỉ dành cho bộ phận khác" in cc.ca_nhan_duoc(c["cb"], "BP1", "d1"))
	dung("ca bếp ở d2 bị chặn", "không áp ở điểm này" in cc.ca_nhan_duoc(c["cb"], "BP2", "d2"))
	la("ca chung", [cc.ca_nhan_duoc(c["fs"], b, "d2") for b in ("BP1", "BP2", "BP3", "")], ["", "", "", ""])
	la("không thấy ca để _xep_them báo", cc.ca_nhan_duoc(None, "BP1", "d1"), "")


def _xem(pv, diem, bo_phan="", tat_ca=None):
	"""Gọi xep_lich_xem thật với máy chủ giả: hai điểm, ba bộ phận, người và dòng lịch giả."""
	cd = cc.lay_cai_dat({})
	cd.update({"ca": CA, "diem": [{"ma": "d1", "ten": "Điểm Một", "hoat_dong": 1}, {"ma": "d2", "ten": "Điểm Hai", "hoat_dong": 1}]})
	nguoi = {"BP1": [{"nhan_vien": "E1", "ho_ten": "Nguyễn An", "loai_nv": "", "bo_phan": "BP1"}],
		"BP2": [{"nhan_vien": "E2", "ho_ten": "Nguyễn An", "loai_nv": "", "bo_phan": "BP2"}, {"nhan_vien": "E3", "ho_ten": "Trần Bình", "loai_nv": "", "bo_phan": "BP2"}],
		"BP3": [{"nhan_vien": "E4", "ho_ten": "Lê Chi", "loai_nv": "", "bo_phan": "BP3"}]}
	loc = []

	def dong(f, chi_ma=None):
		loc.append(f)
		return []
	BANG_GIA["Employee"] = [{"department": b} for b in ("BP1", "BP2", "BP3")]
	from vagabond import yeu_cau_ns as yc
	from vagabond import onboard
	with patch.object(cc, "_kiem_quan_ly", lambda chuc=None: None), patch.object(cc, "quan_ly_cua", lambda **k: pv), \
			patch.object(cc, "_cd", lambda: cd), patch.object(cc, "dong_lich", dong), \
			patch.object(cc, "_nhan_vien_bp", lambda b, chi_nv=None: [dict(n) for n in nguoi.get(b, [])]), \
			patch.object(yc, "nghi_trong", lambda a, b, ds: {}), patch.object(onboard, "_ten_bp", lambda b: {"BP1": "Bảo vệ", "BP2": "Bếp", "BP3": "Phục vụ"}.get(b, b)), \
			patch.object(cc, "_mau_tho", lambda: []), patch.object(cc, "_hom_nay", lambda: cc.ngay("2026-12-01")):
		kq = cc.xep_lich_xem("2026-12-01", diem, bo_phan, tat_ca)
	return kq, loc


@ca("#762 xep_lich_xem tat_ca=1: bo_phan trả rỗng, đủ người ba bộ phận, ca đúng điểm, đọc lịch đúng các bộ phận; không cờ thì như cũ")
def _xem_tat_ca():
	kq, loc = _xem((True, set(), set()), "d1", tat_ca="1")
	la("cờ và bộ phận", (kq["tat_ca"], kq["bo_phan"], kq["ds_xem"], kq["diem"]), (1, "", ["BP1", "BP2", "BP3"], "d1"))
	la("người", [n["nhan_vien"] for n in kq["nhan_vien"]], ["E4", "E1", "E2", "E3"])
	la("ca", [c["ma"] for c in kq["ca"]], ["fs", "cb", "cv"])
	la("đọc lịch các bộ phận", loc[0]["bo_phan"], ["in", ["BP1", "BP2", "BP3"]])
	la("không mẫu lịch khi xem Tất cả", kq["mau"], [])
	kq, loc = _xem((True, set(), set()), "d1", "BP2")
	la("một bộ phận như cũ", (kq["tat_ca"], kq["bo_phan"], [n["nhan_vien"] for n in kq["nhan_vien"]], [c["ma"] for c in kq["ca"]], loc[0]["bo_phan"]),
		(0, "BP2", ["E2", "E3"], ["fs", "cb"], "BP2"))
	kq, loc = _xem((False, {"BP2"}, set()), "d1", tat_ca=1)
	la("phụ trách Bếp chọn Tất cả: chỉ Bếp", (kq["ds_xem"], [n["nhan_vien"] for n in kq["nhan_vien"]], [b["ma"] for b in kq["ds_bo_phan"]]),
		(["BP2"], ["E2", "E3"], ["BP2"]))
	kq, loc = _xem((False, set(), {"d2"}), "d2", tat_ca=1)
	la("phụ trách điểm hai: mọi bộ phận ở điểm hai", (kq["diem"], kq["ds_xem"], [c["ma"] for c in kq["ca"]]), ("d2", ["BP1", "BP2", "BP3"], ["fs", "cv", "d2r"]))
	with patch.object(cc.frappe, "PermissionError", PermissionError, create=True):
		try:
			_xem((False, set(), {"d2"}), "d1", tat_ca=1)
			dung("phụ trách điểm hai xem Tất cả ở điểm một phải bị chặn", False)
		except cc.frappe.ValidationError as e:
			dung("báo không xếp được", "không xếp lịch" in str(e))


@ca("v948 Gửi lịch, Chép tuần trước, Nhận hết với cờ Tất cả: đọc đúng các bộ phận màn đang hiện theo quyền, chỉ dòng của điểm đang chọn; thiếu điểm hay ngoài quyền thì chặn; người ngoài phạm vi chỉ bị bỏ qua")
def _ghi_tat_ca():
	cd = cc.lay_cai_dat({})
	cd.update({"ca": CA, "diem": [{"ma": "d1", "ten": "Điểm Một", "hoat_dong": 1}, {"ma": "d2", "ten": "Điểm Hai", "hoat_dong": 1}]})
	D = cc.frappe._dict
	mau = [D(name="L1", bo_phan="BP1", diem="d1", ca="fs", nhan_vien="E1", ngay="2026-11-24"), D(name="L2", bo_phan="BP2", diem="d2", ca="fs", nhan_vien="E2", ngay="2026-11-24"),
		D(name="L3", bo_phan="BP2", diem="d1", ca="fs", nhan_vien="E3", ngay="2026-11-25")]
	BANG_GIA["Employee"] = [{"department": b} for b in ("BP1", "BP2", "BP3")]

	def chay(ham, pv, diem="d1", hong=()):
		loc, lam = [], []

		def dong(f, chi_ma=None):
			loc.append(f)
			return [r for r in mau if r.bo_phan in f["bo_phan"][1]]

		def mot(ma):
			if ma in hong:
				raise PermissionError("ngoài phạm vi")
			lam.append(ma)
		with patch.object(cc, "_kiem_quan_ly", lambda chuc=None: None), patch.object(cc, "quan_ly_cua", lambda *a, **k: pv), patch.object(cc, "_cd", lambda: cd), \
				patch.object(cc, "dong_lich", dong), patch.object(cc, "_xep_them", lambda n, ca_, nv, d, bo_ban=False: mot(nv)), patch.object(cc, "_nhan_mot", lambda ma, p, nhan_het=False: mot(ma)), patch.object(cc, "_dk_cho", lambda ds: [dict(r, ma=r.name) for r in ds]), \
				patch.object(cc.frappe, "PermissionError", PermissionError, create=True), patch.object(cc.frappe, "clear_messages", lambda: None, create=True), \
				patch.object(cc.frappe.db, "sql", lambda q, ts=None, *a, **k: mot(ts[2])):
			kq = getattr(cc, ham)("2026-12-01", diem, "", 1)
		return loc[0]["bo_phan"], lam, kq

	tat = (True, set(), set())
	la("gửi: đủ ba bộ phận, chỉ điểm một", chay("gui_lich", tat), (["in", ["BP1", "BP2", "BP3"]], ["L1", "L3"], {"so": 2}))
	la("chép: đủ ba bộ phận, chỉ điểm một", chay("chep_tuan_truoc", tat), (["in", ["BP1", "BP2", "BP3"]], ["E1", "E3"], {"da": 2, "bo": 0}))
	la("nhận hết: đủ ba bộ phận, chỉ điểm một", chay("xep_nhan_het", tat), (["in", ["BP1", "BP2", "BP3"]], ["L1", "L3"], {"da": 2, "bo": 0, "chon": 0}))
	for ham in ("gui_lich", "chep_tuan_truoc", "xep_nhan_het"):
		la(ham + ": phụ trách Bếp chỉ làm cho Bếp", chay(ham, (False, {"BP2"}, set()))[:1], (["in", ["BP2"]],))
		for ten, pv, diem in (("thiếu điểm", tat, ""), ("điểm lạ", tat, "d9"), ("phụ trách điểm hai làm ở điểm một", (False, set(), {"d2"}), "d1")):
			try:
				chay(ham, pv, diem)
				loi = False
			except (cc.frappe.ValidationError, PermissionError):
				loi = True
			dung("%s: %s phải bị chặn" % (ham, ten), loi)
	la("chép: người ngoài phạm vi bỏ qua, người sau vẫn chép", chay("chep_tuan_truoc", tat, hong=("E1",))[1:], (["E3"], {"da": 1, "bo": 1}))
	la("nhận hết: dòng ngoài phạm vi bỏ qua", chay("xep_nhan_het", tat, hong=("L1",))[1:], (["L3"], {"da": 1, "bo": 1, "chon": 0}))


@ca("#762 Gửi lịch, Chép tuần trước, Nhận hết không có bộ phận và không có cờ Tất cả thì chặn; xep_them kiểm ca riêng trước khi ghi; xuất Excel không đổi")
def _ghi():
	for ham in ("gui_lich", "chep_tuan_truoc", "xep_nhan_het"):
		with patch.object(cc, "_kiem_quan_ly", lambda chuc=None: None), patch.object(cc, "dong_lich", lambda *a, **k: dung("không được đọc lịch", False)):
			try:
				getattr(cc, ham)("2026-12-01", "d1", "")
				dung(ham + " phải chặn khi bộ phận rỗng", False)
			except cc.frappe.ValidationError as e:
				dung(ham + " báo chọn bộ phận", "Chọn một bộ phận" in str(e))
	ghi = []
	BANG_GIA["Vagabond Ho So Nhan Su"] = []
	cd = cc.lay_cai_dat({})
	cd.update({"ca": CA})
	with patch.object(cc, "_kiem_quan_ly", lambda chuc=None: None), patch.object(cc, "_cd", lambda: cd), \
			patch.object(cc.frappe.db, "get_value", lambda *a, **k: "BP1"), patch.object(cc, "_xep_them", lambda *a: ghi.append(a) or {"ma": "L9"}):
		try:
			cc.xep_them("2026-12-01", "cb", "E1", "d1")
			dung("Bảo vệ vào ca bếp phải bị chặn", False)
		except cc.frappe.ValidationError as e:
			dung("báo ca của bộ phận khác", "bộ phận khác" in str(e))
		la("chưa ghi", ghi, [])
		la("ca chung thì ghi", cc.xep_them("2026-12-01", "fs", "E1", "d1"), {"ma": "L9"})
	n = (GOC / "vagabond" / "bao_cao_ns.py").read_text()
	dung("xuất Excel gọi xep_lich_xem không cờ Tất cả", 'cc.xep_lich_xem(ts.get("tuan"), ts.get("diem"), ts.get("bo_phan"))' in n)


@ca("#762 màn Xếp lịch chạy thật trong DOM giả (hanh_vi/xep_lich_tat_ca_762.js)")
def _man():
	r = subprocess.run(["node", "vagabond/khung/kiem_thu/hanh_vi/xep_lich_tat_ca_762.js"], cwd=GOC, capture_output=True, text=True, timeout=180)
	dung("node: " + (r.stdout[-1500:] + r.stderr[-500:]), r.returncode == 0 and " 0 ca hong" in r.stdout)
