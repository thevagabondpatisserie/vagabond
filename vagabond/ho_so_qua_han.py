# -*- coding: utf-8 -*-
"""Báo Kế toán khi nhân viên quá hạn bổ sung hồ sơ (v943, anh Việt 22/12/2026).

Mục hồ sơ ở mức "Bổ sung trong 30 ngày" quá hạn mà nhân viên đang làm chưa bổ sung đủ thì:
- Việc cần làm của Kế toán có một dòng cho mỗi người, bấm là mở đúng hồ sơ (ho_so_nhan_su.viec);
- 08:20 mỗi sáng, người vừa quá hạn được báo qua Zalo riêng của Kế toán, sau đó mỗi 7 ngày một lần tới
  khi đủ. Nhiều người cùng quá hạn gom một tin, link mở đúng tập người trong tin (nhac_viec.py).

Hạn và mục thiếu lấy từ MỘT nơi tính là ho_so_nhan_su.nhac_cua. Tin chỉ có tên và bộ phận, không có
số giấy tờ, số điện thoại. Phần THUẦN ở trên, phần chạm hệ ở dưới.
"""

import frappe

NHOM = "Nhân viên quá hạn bổ sung hồ sơ"
MOI_NGAY = 7


# ------------------------------------------------------------------ thuần

def toi_ngay_bao(con):
	"""THUẦN: hôm nay có báo Zalo không: ngày đầu quá hạn (con = -1), rồi cứ MOI_NGAY ngày một lần."""
	return con is not None and con < 0 and (-con - 1) % MOI_NGAY == 0


def loc_mot_ho_so(ds):
	"""THUẦN: một nhân viên có nhiều hồ sơ thì chỉ xét hồ sơ mới nhất, đúng hồ sơ màn Chấm công đọc."""
	ra = {}
	for r in ds or []:
		c = ra.get(r["nhan_vien"])
		if c is None or str(r["creation"]) > str(c["creation"]):
			ra[r["nhan_vien"]] = r
	return list(ra.values())


def cau_dong(r, nhac):
	"""THUẦN: dòng phụ ở Việc cần làm."""
	return " · ".join(x for x in (r.get("ho_ten"), r.get("ten_bo_phan"), nhac["chu"].lower(), nhac["cau"]) if x)


def soan(ds, link):
	"""THUẦN: tin Zalo từ [(hồ sơ, lời nhắc)]."""
	from vagabond import nhac_viec
	if len(ds) == 1:
		r, n = ds[0]
		ten = "%s%s" % (r.get("ho_ten") or r["name"], " (%s)" % r["ten_bo_phan"] if r.get("ten_bo_phan") else "")
		return nhac_viec.soan("Hồ sơ nhân sự", "Nhắc %s bổ sung hồ sơ, đã %s. %s" % (ten, n["chu"].lower(), n["cau"]), "Mở hồ sơ", link)
	return nhac_viec.soan("Hồ sơ nhân sự", "Nhắc %d nhân viên quá hạn bổ sung hồ sơ: %s" % (len(ds),
		nhac_viec.ke_ten([r.get("ho_ten") or r["name"] for r, _n in ds], 8, "người")), "Mở danh sách để xem còn thiếu gì", link)


# ------------------------------------------------------------------ chạm hệ

def danh_sach(chi_ma=None, cd=None):
	"""[(hồ sơ, lời nhắc)] của nhân viên ĐANG LÀM đã quá hạn, quá lâu nhất đứng trước. Hồ sơ đang chờ
	duyệt không tính: nhân viên chưa bổ sung được, việc là của người duyệt. chi_ma: ca bench truyền đúng
	hồ sơ của ca."""
	from vagabond import ho_so_nhan_su as hs
	cd = cd or hs._cd()
	loc = {"nhan_vien": ["is", "set"]}
	if chi_ma is not None:
		loc["name"] = ["in", list(chi_ma) or [""]]
	if "han" not in cd["muc"].values():
		# Chưa mục nào ở mức 30 ngày: chỉ hồ sơ mời bằng số mới có hạn (ô Email).
		loc["nv_tu_dien"] = 1
	ds = loc_mot_ho_so(frappe.get_all(hs.DT, filters=loc, fields=["*"], limit_page_length=0))
	dang_lam = set(frappe.get_all("Employee", filters={"name": ["in", [r.nhan_vien for r in ds] or [""]], "status": "Active"},
		pluck="name", limit_page_length=0))
	ra = []
	for r in ds:
		if r.nhan_vien not in dang_lam or r.trang_thai == hs.CHO_DUYET:
			continue
		n = hs.nhac_cua(r, cd)
		if n and n["tt"] == "qua_han":
			ra.append((r, n))
	return sorted(ra, key=lambda x: (x[1]["han"], x[0].name))


def _ke_toan():
	from vagabond.ho_so_nhan_su import VAI_KE_TOAN
	ds = frappe.get_all("Has Role", filters={"parenttype": "User", "role": ["in", sorted(VAI_KE_TOAN)]}, pluck="parent",
		limit_page_length=0)
	return sorted(set(ds) - {"Administrator", "Guest"})


def bao_ke_toan(chi_ma=None):
	"""08:20 hằng ngày: báo Kế toán người vừa quá hạn, và nhắc lại mỗi 7 ngày."""
	from vagabond import kenh_zalo, nhac_viec
	from vagabond.ho_so_nhan_su import VAI_KE_TOAN, _hom_nay
	ds = [x for x in danh_sach(chi_ma) if toi_ngay_bao(x[1]["con"])]
	if not ds:
		return {"bao": 0}
	nguoi = _ke_toan()
	for lo in nhac_viec.chia_lo(ds, ma=lambda x: x[0].name):
		ma = [r.name for r, _n in lo]
		link = nhac_viec.link("hs", ma)
		kenh_zalo.bao_hoac_ghi_loi("viec", "tuyen_dung", NHOM, [], link=link, khoa=nhac_viec.khoa("hs", "qua_han", ma, _hom_nay()),
			ma_tin="ns_ho_so_qua_han", kiem="ho_so_qua_han", nguon=nhac_viec.ghep_nguon(ma), noi_dung=soan(lo, link),
			nguoi_giu=[nguoi] if nguoi else None, vai_giu=VAI_KE_TOAN)
	return {"bao": len(ds)}


def _con(nguon):
	from vagabond import nhac_viec
	ma = nhac_viec.tach_nguon(nguon)
	return danh_sach(ma) if ma else []


def con_qua_han(nguon):
	"""Cho kênh Zalo (DIEU_KIEN "ho_so_qua_han"): còn ai trong tin chưa bổ sung đủ không."""
	return bool(_con(nguon))


def soan_lai(nguon):
	"""Cho kênh Zalo (SOAN_LAI "ho_so_qua_han"): soạn lại chỉ với người còn quá hạn lúc gửi."""
	from vagabond import nhac_viec
	ds = _con(nguon)
	return soan(ds, nhac_viec.link("hs", [r.name for r, _n in ds])) if ds else None


def tap(ma):
	"""Màn Việc được nhắc, loại hs: các hồ sơ trong tin, chỉ hồ sơ người đang mở xem được. Chỉ đọc."""
	from vagabond import ho_so_nhan_su as hs
	cd, vai, ra = hs._cd(), hs._vai(), []
	for r in frappe.get_all(hs.DT, filters={"name": ["in", list(ma) or [""]]}, fields=["*"], order_by="ho_ten asc", limit_page_length=0):
		if not hs.xem_duoc(vai, r.nguoi_dung == frappe.session.user):
			continue
		n = hs.nhac_cua(r, cd)
		ra.append({"ma": r.name, "ten": r.ho_ten or r.name, "phu": n["cau"] if n else "Đã bổ sung đủ hồ sơ",
			"nhom": r.ten_bo_phan or "Chưa có bộ phận", "chu": n["chu"] if n and n["tt"] == "qua_han" else ("Còn thiếu" if n else "Đã đủ"),
			"mau": ("r" if n["tt"] == "qua_han" else "y") if n else "g", "mo": "hs"})
	return {"dong": ra, "an": len(ma) - len(ra), "mo_rong": {"khoa": "NSNV", "chu": "Mọi nhân viên"}}
