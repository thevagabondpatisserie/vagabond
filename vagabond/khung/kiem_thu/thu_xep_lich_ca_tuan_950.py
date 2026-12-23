"""Ca kiểm v950: Xếp lịch cả tuần theo người, từng giờ trong ngày, đổi một ca đã xếp.

Phần thuần và phần máy chủ với bản giả; màn chạy trong hanh_vi/xep_lich_ca_tuan_950.js; ghi và lùi thật
trên ERPNext ở kiem_that/thu_xep_lich_ca_tuan_950.py. Dữ liệu giả.
"""

import subprocess
from pathlib import Path
from unittest.mock import patch

from vagabond.khung.kiem_thu.nen import ca, dung, la, BANG_GIA
from vagabond import cham_cong as cc

GOC = Path(__file__).resolve().parents[3]
D = cc.frappe._dict


@ca("v950 Điểm làm: số người cần lúc 10h, 15h, 19h; để trống là chưa khai, 0 là đã khai 0, số lạ bị ghìm; điểm cũ chưa có ô vẫn đọc được")
def _can():
	goc = {"ma": "d1", "ten": "Điểm Một"}

	def can(**k):
		loi, d = cc.chuan_diem(dict(goc, **k))
		la("không lỗi", loi, "")
		return [d["can_%d" % g] for g in cc.MOC_CAN]
	la("điểm cũ", can(), [None, None, None])
	la("trống, 0, số chữ", can(can_10="", can_15=0, can_19="4"), [None, 0, 4])
	la("lưu lại lần hai giữ nguyên", can(can_10=None, can_15=0, can_19=4), [None, 0, 4])
	dung("số quá lớn không lọt", (can(can_10=9999)[0] or 0) <= 200)


@ca("v950 xep_lich_xem: ca ở điểm khác trả riêng để tính giờ tuần, không lẫn vào lịch điểm đang xem, bỏ lượt đăng ký; số người cần lấy đúng điểm đang xem")
def _xem():
	cd = cc.lay_cai_dat({})
	cd.update({"ca": [], "diem": [{"ma": "d1", "ten": "Điểm Một", "hoat_dong": 1, "can_10": 3, "can_15": 0}, {"ma": "d2", "ten": "Điểm Hai", "hoat_dong": 1, "can_10": 9}]})

	def r(ten, diem, tt, ngay="2026-12-01", vao="07:00", ra="15:30"):
		return D(name=ten, ngay=ngay, ca="fs", ten_ca="Full Sáng", nhan_vien="E1", ho_ten="Người Một", bo_phan="BP1", diem=diem, trang_thai=tt, gio_vao=vao, gio_ra=ra,
			nghi_giua=30, phat_sinh=0, vao_luc=None, ra_luc=None)
	BANG_GIA["Employee"] = [{"department": "BP1"}]
	from vagabond import yeu_cau_ns as yc
	from vagabond import onboard
	pv = [(True, set(), set())]
	with patch.object(cc, "_kiem_quan_ly", lambda chuc=None: None), patch.object(cc, "quan_ly_cua", lambda **k: pv[0]), patch.object(cc, "_cd", lambda: cd), \
			patch.object(cc, "dong_lich", lambda *a, **k: [r("L1", "d1", cc.DA_GUI), r("L2", "d2", cc.DA_GUI), r("L3", "d2", cc.DANG_KY), r("L4", "", cc.NHAP),
				r("T1", "d1", cc.DA_GUI, "2026-11-29", "22:00", "06:00"), r("T2", "d1", cc.DA_GUI, "2026-11-29"), r("T3", "d2", cc.DA_GUI, "2026-11-29", "22:00", "06:00")]), \
			patch.object(cc, "_nhan_vien_bp", lambda b, chi_nv=None: []), patch.object(yc, "nghi_trong", lambda a, b, ds: {}), patch.object(onboard, "_ten_bp", lambda b: b), \
			patch.object(cc, "_mau_tho", lambda: []), patch.object(cc, "_hom_nay", lambda: cc.ngay("2026-12-01")):
		kq = cc.xep_lich_xem("2026-12-01", "d1", "", 1)
		theo_quyen, khac = [], []
		for q, tc, bp in ((pv[0], 0, "BP1"), ((False, {"BP1"}, set()), 1, ""), ((False, set(), {"d1"}), 1, "")):
			pv[0] = q
			x = cc.xep_lich_xem("2026-12-01", "d1", bp, tc)
			theo_quyen.append(x["can_gio"]["10"])
			khac.append((len(x["dong_khac"]), x["du_gio"]))
	la("số cần của cả điểm chỉ trả khi thấy đủ mọi bộ phận (Codex #933): một bộ phận, phụ trách bộ phận, phụ trách điểm", theo_quyen, [None, None, 3])
	la("ca ở điểm khác chỉ trả trong phạm vi được xếp (Codex #933): người phụ trách một điểm không thấy, và được nói giờ tuần chưa đủ", khac, [(1, 1), (1, 1), (0, 0)])
	la("ca đêm Chủ Nhật trước trả riêng", [x["ma"] for x in kq["dong_truoc"]], ["T1"])
	la("dòng của điểm", [(x["ma"], x["ten_ca"], x["nghi_giua"]) for x in kq["dong"]], [("L1", "Full Sáng", 30), ("L4", "Full Sáng", 30)])
	la("làm nơi khác", [(x["nhan_vien"], x["ten_diem"], x["gio_vao"], x["nghi_giua"]) for x in kq["dong_khac"]], [("E1", "Điểm Hai", "07:00", 30)])
	la("số người cần", kq["can_gio"], {"10": 3, "15": 0, "19": None})


@ca("v950 xep_doi: giữ ngày và điểm, đổi đúng ca hoặc người; thêm hỏng thì lùi điểm lưu và báo nguyên lỗi; đăng ký, ca phát sinh, ca đã huỷ, không đổi gì thì chặn trước khi bỏ ca cũ")
def _doi():
	goc = D(ngay="2026-12-01", ca="fs", nhan_vien="E1", diem="d1", trang_thai=cc.DA_GUI, phat_sinh=0)

	def chay(dong, hong=False, **k):
		nk = []

		def them(*a):
			nk.append(("them",) + a)
			if hong:
				raise cc.frappe.ValidationError("đã có ca cùng giờ")
			return {"ma": "L9"}
		loi = ""
		with patch.object(cc, "_kiem_quan_ly", lambda chuc=None: nk.append(("quyen", chuc))), patch.object(cc.frappe.db, "get_value", lambda *a, **kw: nk.append(("khoa", kw.get("for_update"))) or dong), \
				patch.object(cc.frappe.db, "savepoint", lambda t: nk.append(("luu", t)), create=True), patch.object(cc.frappe.db, "rollback", lambda save_point=None: nk.append(("lui", save_point)), create=True), \
				patch.object(cc, "xep_bo", lambda ma: nk.append(("bo", ma))), patch.object(cc, "xep_them", them):
			try:
				cc.xep_doi("L1", **k)
			except cc.frappe.ValidationError as e:
				loi = str(e)
		return nk, loi
	dau = [("quyen", "xep_lich"), ("khoa", True)]
	giua = [("luu", "vgb_xep_doi"), ("bo", "L1")]
	la("đổi ca", chay(goc, ca="ft"), (dau + giua + [("them", "2026-12-01", "ft", "E1", "d1")], ""))
	la("đổi người", chay(goc, nhan_vien="E2"), (dau + giua + [("them", "2026-12-01", "fs", "E2", "d1")], ""))
	la("hỏng thì lùi", chay(goc, hong=True, ca="ft"), (dau + giua + [("them", "2026-12-01", "ft", "E1", "d1"), ("lui", "vgb_xep_doi")], "đã có ca cùng giờ"))
	for ten, dong, k in (("đăng ký", D(goc, trang_thai=cc.DANG_KY), {"ca": "ft"}), ("phát sinh", D(goc, phat_sinh=1), {"ca": "ft"}), ("đã huỷ", D(goc, trang_thai=cc.HUY), {"ca": "ft"}),
			("không thấy", None, {"ca": "ft"}), ("không đổi gì", goc, {}), ("chọn lại y cũ", goc, {"ca": "fs", "nhan_vien": "E1"})):
		nk, loi = chay(dong, **k)
		dung(ten + " bị chặn, chưa bỏ ca cũ", loi and nk == dau)


@ca("v950 màn Xếp lịch cả tuần và từng giờ chạy thật trong DOM giả (hanh_vi/xep_lich_ca_tuan_950.js)")
def _man():
	r = subprocess.run(["node", "vagabond/khung/kiem_thu/hanh_vi/xep_lich_ca_tuan_950.js"], cwd=GOC, capture_output=True, text=True, timeout=180)
	dung("node: " + (r.stdout[-1500:] + r.stderr[-500:]), r.returncode == 0 and " 0 ca hong" in r.stdout)
