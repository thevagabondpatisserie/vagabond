# -*- coding: utf-8 -*-
"""Thẻ ở màn Cấp quản lý duyệt đơn: đủ dữ kiện để duyệt đúng lượt (#749 phần 2, NS03, NS05).

Trước đây hai lượt Ca phát sinh cùng người, cùng ngày, cùng lý do hiện hai thẻ giống hệt; nút Duyệt gửi hai mã khác
nhau mà người duyệt không phân biệt được. Bộ phận và điểm hiện bằng mã thô ("Marketing - TV", "d1").

Mô đun này:
- đọc giờ thực, giờ sửa, thời lượng, trạng thái của từng lượt từ dòng lịch (THUẦN);
- gom các lượt theo người và ngày công: lượt mấy trên mấy, tổng giờ trong ngày (không cộng phần chồng), dấu hiệu
  chồng giờ, lượt lặp, thiếu giờ ra (THUẦN);
- đổi mã bộ phận, mã điểm thành tên theo danh mục, mã không còn thì ghi chưa xác định (THUẦN), tải tên theo lô;
- công dự kiến nếu duyệt lấy từ đúng hàm tính công dùng chung cham_cong.tinh_ca, không tính riêng ở đây.

Mã gốc (bo_phan, diem, ma) giữ nguyên trong dữ liệu trả về để lọc, phân quyền và ghi.
"""

import datetime

from vagabond import cham_cong as cc
from vagabond.bo_phan_nguoi import ten_ngan_bo_phan

GIO_HAN_DANG_LAM = 16  # quá 16 giờ chưa có giờ ra thì coi là thiếu giờ ra, không còn là đang làm
BP_CHUA_RO = "Bộ phận chưa xác định"
DIEM_CHUA_RO = "Điểm chưa xác định"
DANG_LAM = "Đang làm"
THIEU_RA = "Thiếu giờ ra"
DA_RA = "Đã ra"


# ------------------------------------------------------------------ THUẦN

def ten_bo_phan(ma, co_trong_danh_muc):
	"""THUẦN: tên ngắn của bộ phận theo quy tắc công ty, bỏ đuôi viết tắt công ty. Mã rỗng trả "". Mã không còn trong
	danh mục trả câu chưa xác định (không lộ mã thô)."""
	ma = str(ma or "").strip()
	if not ma:
		return ""
	if ma not in co_trong_danh_muc:
		return BP_CHUA_RO
	return ten_ngan_bo_phan(ma)


def ten_diem(ma, ten_theo_ma):
	"""THUẦN: tên điểm làm theo danh mục điểm trong Cài đặt chấm công."""
	ma = str(ma or "").strip()
	if not ma:
		return ""
	return ten_theo_ma.get(ma) or DIEM_CHUA_RO


def nhan_noi(bo_phan, diem, co_bp, ten_theo_ma):
	"""THUẦN: "Marketing · Bếp Tổng", "Thu ngân · D1"."""
	return " · ".join(x for x in (ten_bo_phan(bo_phan, co_bp), ten_diem(diem, ten_theo_ma)) if x)


def hhmm(t):
	return t.strftime("%H:%M") if t else ""


def do_dai(giay):
	"""THUẦN: "4 giờ 17 phút", "45 phút". Cắt xuống phút, không làm tròn lên."""
	p = max(0, int(giay or 0)) // 60
	if p < 60:
		return "%d phút" % p
	return "%d giờ" % (p // 60) + (" %d phút" % (p % 60) if p % 60 else "")


def luot_tu_lich(l, bay_gio, dung_gio_sua=True):
	"""THUẦN: một lượt làm từ dòng lịch (dict có vao_luc, ra_luc, sua_vao, sua_ra, ngay).
	Trả {vao, ra (giờ dùng tính công), vao_cham, ra_cham (giờ chấm thật), sua (câu giờ sửa), giay, tt}."""
	vao_c, ra_c = cc.luc(l.get("vao_luc")), cc.luc(l.get("ra_luc"))
	sv, sr = cc.luc(l.get("sua_vao")), cc.luc(l.get("sua_ra"))
	vao = (sv if dung_gio_sua and sv else None) or vao_c
	ra = (sr if dung_gio_sua and sr else None) or ra_c
	sua = []
	if sv and sv != vao_c:
		sua.append("vào %s sửa thành %s" % (hhmm(vao_c) or "trống", hhmm(sv)))
	if sr and sr != ra_c:
		sua.append("ra %s sửa thành %s" % (hhmm(ra_c) or "trống", hhmm(sr)))
	bg = cc.luc(bay_gio)
	if ra and vao and ra > vao:
		tt, giay = DA_RA, int((ra - vao).total_seconds())
	elif vao and bg and bg >= vao and (bg - vao) < datetime.timedelta(hours=GIO_HAN_DANG_LAM):
		tt, giay = DANG_LAM, int((bg - vao).total_seconds())
	else:
		tt, giay = THIEU_RA, 0
	return {"vao": vao, "ra": ra if tt == DA_RA else None, "vao_cham": vao_c, "ra_cham": ra_c, "sua": "; ".join(sua),
		"giay": giay, "tt": tt}


def gom_luot(ds):
	"""THUẦN: ds = [{ma, nhan_vien, ngay, vao, ra, tt}] (vao, ra là datetime hoặc None). Gom theo người và ngày công,
	xếp theo giờ vào. Ghi vào từng phần tử: khoa (người|ngày), luot_so, luot_tong, dau_hieu (danh sách), và cho cả nhóm
	tong_giay: tổng các khoảng đã ra, phần chồng chỉ tính một lần, khoảng trống không tính.
	Dấu hiệu: "Lượt lặp" khi hai lượt cùng giờ vào và ra (sai không quá 1 phút); "Chồng giờ" khi hai khoảng giao nhau;
	"Thiếu giờ ra", "Đang làm" theo trạng thái lượt. Trả dict khoa -> tong_giay."""
	nhom = {}
	for x in ds:
		x["khoa"] = "%s|%s" % (x.get("nhan_vien") or "", x.get("ngay") or "")
		nhom.setdefault(x["khoa"], []).append(x)
	tong = {}
	moc = datetime.datetime(1900, 1, 1)
	for k, a in nhom.items():
		a.sort(key=lambda y: (y.get("vao") or moc, str(y.get("ma") or "")))
		for i, x in enumerate(a):
			x["luot_so"], x["luot_tong"] = i + 1, len(a)
			x["dau_hieu"] = [x["tt"]] if x.get("tt") in (THIEU_RA, DANG_LAM) else []
		for i, x in enumerate(a):
			for y in a[i + 1:]:
				if not (x.get("vao") and y.get("vao")):
					continue
				gan = abs((x["vao"] - y["vao"]).total_seconds()) <= 60
				if gan and (x.get("ra") and y.get("ra") and abs((x["ra"] - y["ra"]).total_seconds()) <= 60 or not x.get("ra") and not y.get("ra")):
					for z in (x, y):
						if "Lượt lặp" not in z["dau_hieu"]:
							z["dau_hieu"].append("Lượt lặp")
					continue
				xr = x.get("ra") or x["vao"]
				yr = y.get("ra") or y["vao"]
				if x["vao"] < yr and y["vao"] < xr:
					for z in (x, y):
						if "Chồng giờ" not in z["dau_hieu"]:
							z["dau_hieu"].append("Chồng giờ")
		khoang = sorted((x["vao"], x["ra"]) for x in a if x.get("vao") and x.get("ra") and x["ra"] > x["vao"])
		giay, dau, cuoi = 0, None, None
		for v, r in khoang:
			if cuoi is None or v > cuoi:
				if cuoi is not None:
					giay += int((cuoi - dau).total_seconds())
				dau, cuoi = v, r
			elif r > cuoi:
				cuoi = r
		if cuoi is not None:
			giay += int((cuoi - dau).total_seconds())
		tong[k] = giay
	return tong


def tom_tat_luot(x):
	"""THUẦN: dòng tóm tắt một lượt: "Lượt 2/2 · 13:00 - 17:00 · 4 giờ", "08:00 - Đang làm · 3 giờ 10 phút"."""
	gio = "%s - %s" % (hhmm(x.get("vao")) or "?", hhmm(x.get("ra")) or x.get("tt") or "?")
	phan = []
	if int(x.get("luot_tong") or 1) > 1:
		phan.append("Lượt %d/%d" % (x["luot_so"], x["luot_tong"]))
	phan.append(gio)
	if x.get("giay"):
		phan.append(do_dai(x["giay"]))
	return " · ".join(phan)


def chu_cong(cong):
	"""THUẦN: 0,5 công; 1 công."""
	c = round(float(cong or 0), 3)
	s = ("%.3f" % c).rstrip("0").rstrip(".")
	return s.replace(".", ",") + " công"


# ------------------------------------------------------------------ chạm hệ

def ten_danh_muc(dong):
	"""Tải theo lô: tập mã bộ phận còn trong danh mục và tên điểm theo mã."""
	import frappe
	ma_bp = sorted({str(x.get("bo_phan") or "") for x in dong if x.get("bo_phan")})
	co_bp = set(frappe.get_all("Department", filters={"name": ["in", ma_bp]}, pluck="name")) if ma_bp else set()
	diem = {str(d.get("ma")): d.get("ten") or "" for d in (cc._cd().get("diem") or [])}
	return co_bp, diem


def bo_sung(dong, cd, bay_gio):
	"""Gắn tên nơi làm, giờ từng lượt, gom theo người và ngày, công dự kiến cho các thẻ ở màn duyệt.
	dong: các dict của yeu_cau_ns._dong (có ma, loai, bo_phan, diem, ngay, tt) và _lich (mã dòng lịch)."""
	import frappe
	co_bp, diem = ten_danh_muc(dong)
	for x in dong:
		x["noi"] = nhan_noi(x.get("bo_phan"), x.get("diem"), co_bp, diem)
	ps = [x for x in dong if x.get("loai") == "phat_sinh" and x.get("_lich")]
	if not ps:
		return dong
	lich = {r.name: r for r in cc.dong_lich({}, chi_ma=[x["_lich"] for x in ps])}
	for x in ps:
		l = lich.get(x["_lich"])
		if not l:
			x["luot"] = None
			x["ly_do_chua_tinh"] = "Không còn dòng lịch của lượt này."
			continue
		lt = luot_tu_lich(l, bay_gio, bool(cd.get("dung_gio_sua")))
		x["luot"] = lt
		x["_nv"] = l.nhan_vien
		x["ban_lich"] = int(l.ban_luu or 0)
		x["tt_luot"] = lt["tt"]
		if lt["tt"] != DA_RA:
			x["ly_do_chua_tinh"] = "Chưa tính được công: %s." % lt["tt"].lower()
		else:
			try:
				k = cc.tinh_ca(dict(l, trang_thai=cc.DA_GUI), cd, bay_gio)
				x["cong_du_kien"] = k.get("cong") or 0
			except Exception:
				frappe.log_error(frappe.get_traceback(), "vgb the_duyet_ns cong du kien")
				x["ly_do_chua_tinh"] = "Chưa tính được công."
	# gom_luot đọc khoá tt: dùng trạng thái lượt, không dùng trạng thái đơn
	goc = [dict(ma=x["ma"], nhan_vien=x.get("_nv"), ngay=x.get("ngay"), vao=x["luot"]["vao"], ra=x["luot"]["ra"], tt=x["tt_luot"])
		for x in ps if x.get("luot")]
	tong = gom_luot(goc)
	theo_ma = {g["ma"]: g for g in goc}
	for x in ps:
		g = theo_ma.get(x["ma"])
		if not g:
			continue
		x["khoa_ngay"], x["luot_so"], x["luot_tong"], x["dau_hieu"] = g["khoa"], g["luot_so"], g["luot_tong"], g["dau_hieu"]
		x["tong_ngay"] = do_dai(tong.get(g["khoa"]) or 0)
		x["tom_tat"] = tom_tat_luot(dict(x["luot"], luot_so=g["luot_so"], luot_tong=g["luot_tong"]))
		x["vao_cham"] = hhmm(x["luot"]["vao_cham"])
		x["ra_cham"] = hhmm(x["luot"]["ra_cham"])
		x["sua"] = x["luot"]["sua"]
		x["gio_vao"], x["gio_ra"] = hhmm(x["luot"]["vao"]), hhmm(x["luot"]["ra"])
		if x.get("cong_du_kien") is not None:
			x["chu_cong"] = "Duyệt lượt này: dự kiến " + chu_cong(x["cong_du_kien"])
	for x in dong:
		if x.get("luot"):
			x["giay_luot"] = x["luot"]["giay"]
		for k in ("luot", "_lich", "_nv"):
			x.pop(k, None)
	return dong
