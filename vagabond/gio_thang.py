# -*- coding: utf-8 -*-
"""v1252: báo số tiếng còn phải làm trong tháng cho người chấm Ca phát sinh (anh Việt 30/12/2026: "nhớ báo cho bạn ấy là
trong tháng này còn phải làm bao nhiêu tiếng", áp cho quản lý bộ phận, văn phòng, kho).

Số giờ, chuẩn tháng lấy từ cham_cong.tong_hop như Bảng chấm công, tệp này không tự tính lại. Ai làm ca phát sinh là chính
thì máy tự nhận ra theo ca trong tháng, không ai phải khai danh sách. Số chỉ để nhắc, không chặn Vào ca, Ra ca, không đổi công.
"""

import datetime

import frappe


TU_THANG = "2027-01"     # tháng 12/2026 còn nhiều ngày chấm ở iPOS, số giờ trong app chưa đủ nên chưa báo


# ------------------------------------------------------------------ THUẦN

def so(n):
	"""THUẦN: 66.75 thành "66,75"; 216.0 thành "216". Giữ hai số lẻ để đã làm cộng còn lại ra đúng số cần, như Bảng chấm công."""
	return ("%.2f" % float(n or 0)).rstrip("0").rstrip(".").replace(".", ",")


def them(p, tinh, cd, bay_gio):
	"""THUẦN: thêm vào kết quả ps_thang_cua phần cần để nhắc. tinh: [(dòng lịch, kết quả tinh_ca)] cả tháng.
	chinh: ca phát sinh nhiều hơn ca có lịch. con: số tiếng còn phải làm sau khi trừ ca có lịch chưa làm tới."""
	from vagabond.cham_cong import cuoi_thang, gio_mot_cong_ps, ngay

	d0 = ngay(p["thang"] + "-01")
	cuoi = cuoi_thang(d0)
	con_hieu_luc = [(r, t) for r, t in tinh if t["k"] != "huy"]
	ps = [t for r, t in con_hieu_luc if int(r.get("phat_sinh") or 0)]
	lich = [(r, t) for r, t in con_hieu_luc if not int(r.get("phat_sinh") or 0)]
	da_xep = sum(float(r.get("he_so") or 1) for r, t in lich if _chua_xong(r, t, cd)) * gio_mot_cong_ps(cd)
	return dict(p, chinh=1 if p["thang"] >= TU_THANG and len(ps) > len(lich) else 0, da_xep=round(da_xep, 2), con=round(max(0.0, p["thieu"] - da_xep), 2),
		ngay_con=(cuoi - min(max(ngay(bay_gio), d0), cuoi)).days, dang=1 if any(t["k"] == "dang_lam" for t in ps) else 0)


def _chua_xong(r, t, cd):
	"""THUẦN: ca có lịch chưa làm xong. Vào muộn thì tinh_ca ghi di_muon ngay khi ca còn đang chạy (Codex #1287), nên phải
	nhìn thêm: chưa có giờ ra và chưa ra giờ công nào."""
	from vagabond.cham_cong import gio_dung

	if t["k"] in ("sap_toi", "chua_cham", "dang_lam"):
		return True
	return t["k"] == "di_muon" and not t.get("gio") and not gio_dung(r, cd)[1]


def _thang(p):
	return str(int(p["thang"][5:7]))


def ngan(p):
	"""THUẦN: đoạn ngắn đứng sau chữ Ca phát sinh trong tin báo giám đốc."""
	if not p or not p.get("chinh"):
		return ""
	if p.get("moi_vao"):
		return "tháng %s đã làm %s tiếng" % (_thang(p), so(p["gio"]))
	if p["con"] > 0:
		return "tháng %s còn %s tiếng" % (_thang(p), so(p["con"]))
	# Codex #1287: phần thiếu đã có ca xếp sẵn thì chưa phải đủ giờ, ca đó còn phải làm.
	return ("tháng %s còn ca đã xếp" if p["thieu"] > 0 else "tháng %s đủ giờ") % _thang(p)


def _chua_tru(p):
	"""THUẦN: chuẩn tháng đếm cả ngày lễ như bảng lương Adecco, nên nói rõ khi tháng có lễ hay có nghỉ đã duyệt."""
	ds = [t for k, t in (("co_le", "ngày lễ"), ("co_nghi", "ngày nghỉ đã duyệt")) if p.get(k)]
	return " Chưa trừ %s." % ", ".join(ds) if ds and p["con"] > 0 else ""


def cau(p):
	"""THUẦN: một câu cho màn Chấm công, biên nhận và thông báo của chính nhân viên. Rỗng khi người này làm theo lịch là chính."""
	if not p or not p.get("chinh"):
		return ""
	dau = "Tháng %s: đã làm %s" % (_thang(p), so(p["gio"]))
	if p.get("moi_vao"):
		# Vào làm giữa tháng thì chuẩn cả tháng không phải số người này phải làm.
		s = dau + " tiếng ca phát sinh"
	elif p["con"] > 0:
		s = "%s/%s tiếng, còn phải làm %s tiếng%s%s" % (dau, so(p["can"]), so(p["con"]),
			" ngoài ca đã xếp" if p["da_xep"] > 0 else "",
			" trong %d ngày nữa" % p["ngay_con"] if p["ngay_con"] else ", hôm nay là ngày cuối tháng")
	else:
		s = "%s/%s tiếng, %s" % (dau, so(p["can"]), "phần còn lại đã có ca xếp sẵn" if p["thieu"] > 0 else "đã đủ giờ")
	return s + ("." if not p.get("dang") else ". Chưa tính ca đang làm.") + _chua_tru(p)


def tin(p, vao, ra):
	"""THUẦN: (tiêu đề, thân) thông báo gửi chính nhân viên sau Ra ca. Tiêu đề iPhone chỉ hiện khoảng 20 chữ nên số đứng đầu."""
	if p.get("moi_vao"):
		td = "Đã làm %s tiếng" % so(p["gio"])
	else:
		td = "Còn %s tiếng" % so(p["con"]) if p["con"] > 0 else "Còn ca đã xếp" if p["thieu"] > 0 else "Đủ giờ tháng %s" % _thang(p)
	return td, "%s\nCa vừa xong: vào %s, ra %s" % (cau(p), vao or "chưa rõ", ra or "chưa rõ")


# ------------------------------------------------------------- phần chạm Frappe

def bo_sung(p, tinh, nhan_vien, cd, bay_gio):
	"""Gọi từ ps_thang_cua khi đọc đủ tháng của chính nhân viên."""
	from vagabond.cham_cong import cuoi_thang, ngay
	from vagabond.tang_ca import la_le
	from vagabond.yeu_cau_ns import nghi_trong

	p = them(p, tinh, cd, bay_gio)
	if p["chinh"]:
		d0 = ngay(p["thang"] + "-01")
		vao = ngay(frappe.db.get_value("Employee", nhan_vien, "date_of_joining"))
		p["moi_vao"] = 1 if vao and vao > d0 else 0
		p["co_le"] = 1 if any(la_le(d0 + datetime.timedelta(days=i), cd.get("ngay_le"), cd.get("bo_le")) for i in range((cuoi_thang(d0) - d0).days + 1)) else 0
		p["co_nghi"] = 1 if nghi_trong(d0, cuoi_thang(d0), [nhan_vien]) else 0
	p["cau"] = cau(p)
	return p


def cua_ca(r, cd, bay_gio):
	"""Số tháng của người trong Ca phát sinh r. KHÔNG BAO GIỜ ném lỗi: nhắc giờ không được làm hỏng lượt chấm hay tin báo."""
	if not r or not int(r.get("phat_sinh") or 0):
		return None
	try:
		from vagabond.cham_cong import ps_thang_cua
		return ps_thang_cua(r.get("nhan_vien"), r.get("ngay"), cd, bay_gio)
	except Exception:
		frappe.log_error(frappe.get_traceback(), "gio_thang: doc so tieng")
		return None


def bao_nhan_vien(luot, r, p):
	"""Thông báo số tiếng còn lại tới điện thoại của chính người vừa Ra ca."""
	if not cau(p) or not luot.get("nguoi_dung"):
		return 0
	from vagabond import thong_bao
	from vagabond.cham_cong import gio_dang_dung, gio_phut

	td, than = tin(p, gio_dang_dung(r)[0], gio_phut(luot.get("luc")))
	return 1 if (thong_bao.gui(luot["nguoi_dung"], td, than, "/cham-cong", "giothang:%s" % p["thang"], giu_phut=12 * 60) or {}).get("gui") else 0
