# -*- coding: utf-8 -*-
"""v811 (#774 mục 7): dựng tư liệu cho Trợ lý trả lời khách (phần chạm Frappe).

Phép chọn, định dạng nằm ở tro_ly_tu_lieu_thuan. Mỗi khối đọc hỏng thì rỗng, ghi Error Log,
trợ lý vẫn soạn được với các khối còn lại (không làm câu trả lời khách dừng vì một nguồn phụ).

Công tắc (Cài đặt Chat tư vấn khách, mặc định tắt, mùa Noel):
- tl_tu_lieu_moi: hồ sơ món theo chữ khách, khách đã biết, còn nhận theo ngày, ưu đãi đơn đầu,
  câu mẫu, sổ tay chia mục. Tắt thì trợ lý dùng đúng tư liệu của v810.
"""

import datetime
import json

import frappe
from frappe.utils import cint, getdate, now_datetime

from vagabond import tro_ly_tu_lieu_thuan as T

DT_CAU_MAU = "Vagabond Cau Mau Tro Ly"


def bat(c):
	return 1 if cint((c or {}).get("tl_tu_lieu_moi")) else 0


def _an_toan(ten, ham, mac_dinh):
	try:
		return ham()
	except Exception:
		frappe.log_error(title="Trợ lý trả lời khách: chưa đọc được " + ten, message=frappe.get_traceback())
		return mac_dinh


# ---------------------------------------------------------------- hồ sơ món
def _danh_muc_web():
	from vagabond import in_san_web, kiem_banh

	return in_san_web.danh_muc(kiem_banh.co_the_ban_hom_nay())


def ho_so_mon(dm=None):
	"""Món đang bán cho trợ lý, MỘT nguồn với Điền từ chat và Gửi món (hop_thu_don._mon_cho_ai: bán
	trong 90 ngày, món mới sửa 30 ngày, có giá), thêm nhóm, mô tả (danh mục, rồi mô tả trang /mon)
	và cờ bánh mùa (danh mục trang đặt bánh)."""
	from vagabond import hop_thu_don

	goc = hop_thu_don._mon_cho_ai()
	if not goc:
		return []
	ma = [m.ma for m in goc]
	them = {x.name: x for x in frappe.get_all("Item", filters={"name": ["in", ma]},
		fields=["name", "item_group", "description"], limit_page_length=len(ma))}
	web = _an_toan("mô tả trang /mon", hop_thu_don._web_theo_ma, {})
	dm = dm if dm is not None else _an_toan("danh mục trang đặt bánh", _danh_muc_web, {})
	mua = set(z["id"] for c in (dm or {}).get("cakes") or [] if c.get("seasonal") for z in c.get("sizes") or [])
	ra = []
	for m in goc:
		x = them.get(m.ma) or {}
		ra.append({"ma": m.ma, "ten": m.ten or m.ma, "gia": m.gia, "nhom": x.get("item_group") or "",
			"mo_ta": x.get("description") or (web.get(m.ma) or {}).get("mo_ta") or "", "mua": 1 if m.ma in mua else 0})
	return ra


# ---------------------------------------------------------------- còn nhận theo ngày
def con_nhan(ngay, dm=None, bay=None):
	"""[{ten, co, so}] của ngày (YYYY-MM-DD), cùng phép với trang đặt bánh (in_san_web: hôm nay đọc số
	có sẵn, ngày sau đọc _so_dat_truoc). Ngày web không mở trên lịch thì None (trợ lý chuyển Sales)."""
	from vagabond import in_san_web as W

	bay = bay or now_datetime()
	try:
		chon = (datetime.date.fromisoformat(str(ngay)[:10]) - bay.date()).days
	except ValueError:
		return None
	dm = dm if dm is not None else _danh_muc_web()
	if chon < 0 or chon >= W._so_ngay_lich(dm, bay):
		return None
	if chon > 0 and chon not in W.lich_dat_truoc(dm, bay)["ngay"]:
		return None
	ra = []
	dbt = dm.get("dbt") or {}
	for c in dm.get("cakes") or []:
		for s in c.get("sizes") or []:
			chua_ro = False
			if chon == 0:
				so = int(dm["hom_nay"].get(s["id"]) or 0)
			elif s["id"] in dbt or c.get("chi_dot"):
				# Codex #778: món Đặc biệt tuần, món theo đợt có luật ngày giao, chốt đợt, suất riêng
				# (dac_biet_tuan.kiem_don, vuot_suat): trợ lý không đoán, ghi chưa rõ để Sales kiểm.
				so, chua_ro = None, True
			else:
				so = W._so_dat_truoc(dm, s["id"], chon, bay) if dm.get("co_truoc") else None
			ra.append({"ten": c.get("k") or s["id"], "co": ("%scm" % s["cm"]) if s.get("cm") else "", "so": so, "chua_ro": chua_ro})
	return ra


# ---------------------------------------------------------------- khách đã biết
def _don_cu(ht):
	from vagabond import hop_thu_don

	ra = []
	for x in frappe.get_all(hop_thu_don.DT, filters={"hoi_thoai": ht, "trang_thai": "Đã lên đơn"},
			fields=["du_lieu", "gui_luc"], order_by="gui_luc desc", limit_page_length=3):
		try:
			p = json.loads(x.du_lieu or "{}") or {}
		except ValueError:
			p = {}
		mon = [str(m.get("ten") or m.get("ma") or "") for m in p.get("mon") or [] if isinstance(m, dict)]
		ra.append({"ngay": str(p.get("ngay") or x.gui_luc or "")[:10], "mon": [m for m in mon if m]})
	return ra


def khoi_khach(h, xung):
	"""Khối KHÁCH ĐÃ BIẾT. Sổ địa chỉ chỉ đọc khi hội thoại đã nối hồ sơ khách (anh Việt 14/12, kịch
	bản 6); chỉ lấy chữ địa chỉ, không lấy tên người nhận, số điện thoại."""
	dc = []
	if h.get("khach") and frappe.db.exists("Customer", h.get("khach")):
		from vagabond import hop_thu_don

		dc = [x.get("dia_chi") for x in hop_thu_don.so_dia_chi_cua(h["khach"]) if x.get("dia_chi")]
	return T.khoi_khach(xung, dc, _don_cu(h["name"]))


# ---------------------------------------------------------------- câu mẫu, sổ tay
def cau_mau_da_duyet(tran=60):
	return frappe.get_all(DT_CAU_MAU, filters={"trang_thai": "Đã duyệt", "nguon": ["!=", T.NGUON_TU_THEM]}, fields=["chu_de", "cau"],
		order_by="modified desc", limit_page_length=tran)


def cau_tu_them():
	"""Câu tự thêm đang dùng: mới nhất TRAN_TU_THEM câu, xếp theo lúc thêm để hai lượt liền nhau ra đúng từng byte."""
	return frappe.get_all(DT_CAU_MAU, filters={"trang_thai": "Đã duyệt", "nguon": T.NGUON_TU_THEM},
		fields=["chu_de", "khi_nao", "cau"], order_by="creation desc, name desc", limit_page_length=T.TRAN_TU_THEM)[::-1]


def muc_so_tay(c):
	return [{"tieu_de": r.get("tieu_de"), "noi_dung": r.get("noi_dung"), "cap_nhat": str(r.get("cap_nhat") or "")}
		for r in (c.get("so_tay_muc") or [])]


def so_tay(c):
	"""Sổ tay đưa vào tư liệu: chia mục khi bật tư liệu mới, không thì ô sổ tay cũ như v810."""
	if bat(c):
		return T.khoi_so_tay(muc_so_tay(c), c.get("so_tay"))
	return c.get("so_tay") or ""


def don_dau_web():
	from vagabond import don_dau_web as D

	return T.cau_don_dau(D.chuan(D.doc_o()))


# ---------------------------------------------------------------- ghép
def phan_so_tay(chu):
	"""v874 THUẦN: khối sổ tay đứng ĐẦU lời gửi trợ lý (phần không đổi giữa các lượt, đọc cache).
	Một nguồn cho cả tư liệu mới (dung_hai_phan) lẫn bản cũ (hop_thu_tro_ly.soan khi tư liệu tắt)."""
	return "SỔ TAY TRẢ LỜI KHÁCH:\n" + ((chu or "(chưa có)")[:30000]) + "\n\n"


def dung(c, h, tin, xung, loai=None, bay_gio=None):
	"""Tư liệu cho MỘT câu soạn. Trả (chữ tư liệu, danh sách món đã đưa vào).

	tin: tin của lượt (name, chieu, noi_dung, luc), cũ trước. loai: chủ đề đoán trước (loại chat)
	để chọn câu mẫu cùng chủ đề. v874: chữ = phần không đổi + phần đổi theo lượt (dung_hai_phan),
	bộ đề thử chạy đúng chữ như câu gửi khách thật."""
	(on_dinh, thay_doi), mon = dung_hai_phan(c, h, tin, xung, loai, bay_gio)
	return on_dinh + thay_doi, mon


def dung_hai_phan(c, h, tin, xung, loai=None, bay_gio=None):
	"""v874: như dung nhưng trả ((phần không đổi, phần đổi theo lượt), món). Phần không đổi chỉ có
	sổ tay (giống từng byte giữa các hội thoại để đọc cache); giờ phút, món theo chữ khách, khách
	đã biết, số còn nhận, ưu đãi, câu mẫu nằm ở phần sau."""
	bay_gio = bay_gio or now_datetime()
	vao = [x for x in tin if x.chieu == "Vào"]
	dm = _an_toan("danh mục trang đặt bánh", _danh_muc_web, {})
	ds = _an_toan("hồ sơ món", lambda: ho_so_mon(dm), [])
	mon = T.chon_mon([x.noi_dung or "" for x in vao], ds)
	from vagabond import nguyen_lieu_mon

	nl = _an_toan("nguyên liệu thật của bánh", lambda: nguyen_lieu_mon.cho_mon([m.get("ma") for m in mon]), {})
	mon = [dict(m, nguyen_lieu=nl.get(m.get("ma")) or "") for m in mon]
	phan = ["Hôm nay: %s." % bay_gio.strftime("%d/%m/%Y %H:%M"),
		"MÓN (mã | tên | giá | nhóm | mô tả):\n" + (T.dong_mon(mon) or "(chưa có)")]
	k = _an_toan("khách đã biết", lambda: khoi_khach(h, xung), "")
	if k:
		phan.append(k)
	ngay = T.doc_ngay([(x.noi_dung or "", str(getdate(x.luc))) for x in vao], bay_gio.date().isoformat())
	if ngay:
		cn = _an_toan("số còn nhận theo ngày", lambda: con_nhan(ngay, dm, bay_gio), None)
		phan.append(T.khoi_con_nhan(ngay, cn) if cn is not None else
			"CÒN NHẬN NGÀY %s: web chưa mở nhận ngày này hoặc chưa đọc được, không khẳng định còn hay hết, ghi vào can_tra."
			% T.ngay_vn(ngay))
		if cn and T.sap_het(cn):
			phan.append("Ngày này gần hết bánh thật: được nhắc khách đặt sớm.")
	else:
		# v1335: khách chưa nói ngày thì đưa bánh có sẵn hôm nay (bản cũ có từ v1227, bản này thiếu).
		from vagabond import tra_banh

		co_san = _an_toan("bánh có sẵn hôm nay", tra_banh.mon_cho_ai, None)
		if co_san is not None:
			phan.append(tra_banh.khoi_ai(co_san) + tra_banh.LUAT_SOAN)
	ud = _an_toan("ưu đãi đơn đầu web", don_dau_web, "")
	if ud:
		phan.append(ud)
	cm = T.khoi_cau_mau(T.chon_cau_mau(_an_toan("câu mẫu", cau_mau_da_duyet, []), loai))
	if cm:
		phan.append(cm)
	return (phan_so_tay(so_tay(c)) + T.khoi_tu_them(_an_toan("câu tự thêm", cau_tu_them, [])), "\n\n".join(phan) + "\n"), mon


def mon_thieu_mo_ta():
	"""Món đang bán chưa có mô tả cho trợ lý (màn Cài đặt trợ lý nhắc Marketing)."""
	return T.mon_thieu_mo_ta(ho_so_mon())
