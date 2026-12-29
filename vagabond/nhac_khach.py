# -*- coding: utf-8 -*-
"""v1219 Nhắn lại khách hỏi dở trong Madeleine: phần chạm hệ thống.

Anh Việt 29/12/2026 chọn "Máy soạn, Sales bấm gửi". Lịch 10 phút tìm khách đã im đủ lâu, soạn sẵn
một câu theo chỗ khách dừng (nhac_khach_thuan) thành tin "Chờ duyệt" như câu trợ lý soạn: Sales
thấy trong khung chat, bấm Gửi, Sửa hoặc Bỏ. Máy KHÔNG tự gửi: tệp này không gọi cửa gửi nào.

  - Câu soạn mang ô nhac_lai ("hoi_gia:1") để đếm và để không lẫn với câu trợ lý trả lời.
  - Khách hay tiệm nhắn thêm thì câu soạn tự bỏ (bo_nhap); đơn vừa trả tiền thì lượt quét bỏ, và
    lúc Sales bấm Gửi máy xét lại lần cuối (truoc_khi_gui).
  - Chỗ không nên nhắn mà cần người (tiệm còn nợ câu trả lời, khách công ty, bánh hết): bật Hứa
    nhắn lại kèm một dòng nội bộ, để Sales thấy ở Cần làm hôm nay.
  - Chat Zalo riêng và nhóm chat: không đọc, không soạn.
Công tắc chung, công tắc từng nhóm ở Cài đặt trợ lý, mặc định TẮT. Dừng khẩn của Hôm nay dừng luôn việc này.
"""

import secrets
from datetime import timedelta

import frappe
from frappe.utils import cint, get_datetime, now_datetime

from vagabond import chat_rieng
from vagabond import co_hoi
from vagabond import goi_y_sales_thuan as G
from vagabond import hop_thu_khach as hop_thu
from vagabond import hop_thu_thuan as t
from vagabond import nhac_khach_thuan as N
from vagabond.co_hoi_thuan import da_mua_xong
from vagabond.pancake_tin_thuan import la_nhom

KHOA_QUET = "vgb_nhac_khach_quet"
SO_TIN = 60
NGAY = 7
DA_DI = ["Đã gửi", "Đang gửi", "Chưa rõ"]


def cai(c=None):
	return N.doc_cai((c or hop_thu.cd()).get("nhan_lai"))


def luu_tu_man(c, d):
	"""Ghi phần Nhắn lại khách của màn Cài đặt trợ lý vào c (chưa save). Lỗi thì ném, không lưu gì."""
	moi, loi = N.kiem_luu(cai(c), d, now_datetime())
	if loi:
		frappe.throw("<br>".join("- " + x for x in loi), title="Chưa lưu được câu nhắn lại khách")
	c.nhan_lai = moi


# ---------------------------------------------------------------- đọc một hội thoại

def _tin(ht):
	ds = frappe.get_all(hop_thu.DT_TIN, filters={"hoi_thoai": ht, "chieu": ["!=", "Nội bộ"],
		"trang_thai": ["not in", ["Chờ duyệt", "Đã bỏ", "Lỗi"]]}, fields=["name", "chieu", "nguon", "trang_thai", "noi_dung", "luc", "nhac_lai"],
		order_by="luc desc, creation desc", limit_page_length=SO_TIN)
	ds = list(reversed(ds))
	return ds[t.dau_luot([x.luc for x in ds]):]


def _don(cac_ht, bay_gio):
	"""Đơn mới nhất còn hiệu lực lên từ chat trong NGAY ngày: {ten, ma, tien, ngay, luc}, hoặc None."""
	from vagabond import hop_thu_don as D

	for d in frappe.get_all(D.DT, filters={"hoi_thoai": ["in", cac_ht], "trang_thai": "Đã lên đơn",
			"gui_luc": [">=", bay_gio - timedelta(days=NGAY)]}, fields=D.COT_DON, order_by="gui_luc desc", limit_page_length=0):
		d["_p"] = D._du_lieu(d)
		tien = (D.tien_cac_don([d]).get(d.name) or {}).get("ma")
		if tien == "da_huy" or D.da_huy(d):
			continue
		return {"ten": d.name, "ma": d.ma_don, "tien": "tam" if cint(d.get("tam")) else tien, "ngay": str(d["_p"].get("ngay") or ""), "luc": d.gui_luc}
	return None


def _tu_choi(khach):
	if not khach:
		return ""
	hs = frappe.db.get_value(co_hoi.DT_HO_SO, khach, ["dy_zalo", "dy_goi", "khong_quang_cao"], as_dict=True) or {}
	if cint(hs.get("khong_quang_cao")) or "Từ chối" in (hs.get("dy_zalo"), hs.get("dy_goi")):
		return "khách không muốn nhận tin"
	return ""


def _con(ten, ngay):
	from vagabond import tro_ly_tu_lieu

	try:
		return N.so_con(tro_ly_tu_lieu.con_nhan(ngay), ten)
	except Exception:
		frappe.log_error(title="Nhắn lại khách: chưa đọc được số còn nhận", message=frappe.get_traceback())
		return None


def xet(h, k, bay_gio):
	"""Hội thoại h (dòng đủ cột) lúc này nên làm gì: (kết quả nhac_khach_thuan.quyet, đơn chờ trả hoặc None)."""
	from vagabond import gop_kenh

	if chat_rieng.la_rieng(h) or la_nhom(h.get("ma_khach_kenh")):
		return N._thoi("chat riêng hoặc nhóm chat"), None
	if hop_thu.SO.la(h.get("kenh")):
		return N._thoi("câu nhắn lại soạn cho The Vagabond, không dùng ở chat Sonneto"), None
	if cint(h.get("luu_tru")) or cint(h.get("khong_nhan")) or cint(h.get("cho_tra_loi")) or h.get("tin_cuoi_chieu") != "Ra":
		return N._thoi("chưa tới lượt nhắn lại"), None
	if not h.get("khach_nhan_cuoi") or not h.get("han_nhan"):
		return N._thoi("hết giờ nhắn"), None
	cac_ht = gop_kenh.nhom(h.name, h.get("khach"))
	khac = [x for x in cac_ht if x != h.name]
	if khac and frappe.db.exists(hop_thu.DT_HT, {"name": ["in", khac], "tin_cuoi_luc": [">", h.tin_cuoi_luc]}):
		return N._thoi("khách đang nói chuyện ở kênh khác"), None
	tin = _tin(h.name)
	if not tin:
		return N._thoi("chưa có tin"), None
	gy = G.doc_luu(h.get("goi_y"))
	khach_cuoi = [x for x in tin if x.chieu == "Vào" and str(x.noi_dung or "").strip()]
	moi = bool(khach_cuoi and gy.get("tin") == khach_cuoi[-1].name)
	don = _don(cac_ht, bay_gio)
	if don and don["tien"] != "cho_tra" and get_datetime(don["luc"]) < get_datetime(tin[0].luc):
		don = None  # đơn cũ đã xong, khách đang hỏi chuyện mới
	# Mua xong rồi hỏi mua thêm ngay trong lượt (Codex #1234): đơn, tin, tiền cũ không nói gì về lần này.
	truoc = []
	if not don or don["tien"] not in ("cho_tra", "tam"):
		truoc, tin = N.tach_lan_mua(tin, [don["luc"]] if don else [])
		don = None if truoc else don
	ch = {"khach": h.get("khach"), "sdt": h.get("sdt")}
	sau = don["luc"] if don else tin[0].luc
	# Đơn còn ở Pancake thì chỉ thấy tiền qua câu tiệm báo đã nhận (một phép với màn Hôm nay).
	da_mua = co_hoi._da_mua(ch, sau) or co_hoi._cho_tien(ch, sau) or da_mua_xong(tin)
	moc7 = bay_gio - timedelta(days=NGAY)
	nhac = frappe.get_all(hop_thu.DT_TIN, filters={"hoi_thoai": ["in", cac_ht], "nhac_lai": ["is", "set"], "luc": [">=", moc7]},
		fields=["hoi_thoai", "trang_thai", "nguoi", "luc"], limit_page_length=0)
	tu = get_datetime(h.khach_nhan_cuoi)
	mon = [x.get("ma") for x in (gy.get("dien") or {}).get("mon") or []]
	return N.quyet({
		"kenh": h.kenh, "khach_luc": tu, "tiem_luc": h.tin_cuoi_luc, "han": h.han_nhan,
		"loai": h.get("loai_chat"), "giai_doan": h.get("giai_doan"), "hua": cint(h.get("hua_nhan_lai")),
		"khieu_nai": co_hoi._khieu_nai(ch, bay_gio), "tu_choi": _tu_choi(h.get("khach")), "tin": tin, "tin_truoc": truoc, "don": don, "da_mua": da_mua,
		"form": bool(frappe.db.exists(co_hoi.DT_FORM, {"hoi_thoai": h.name, "trang_thai": "Chờ khách điền", "mo_luc": [">=", tin[0].luc]})),
		"moi": moi, "dien": gy.get("dien"), "goi_y_mon": gy.get("goi_y_mon"),
		"ten_mon": dict(frappe.get_all("Item", filters={"name": ["in", mon]}, fields=["name", "item_name"], as_list=True)) if mon else {},
		"con": _con, "da_gui": len([x for x in nhac if x.hoi_thoai == h.name and x.trang_thai in DA_DI and get_datetime(x.luc) > tu]),
		"da_bo": any(x.trang_thai == "Đã bỏ" and x.nguoi and get_datetime(x.luc) > tu for x in nhac),
		"lien_he": len([x for x in nhac if x.trang_thai in DA_DI]) + (co_hoi._so_lien_he(h.khach, bay_gio) if h.get("khach") else 0),
	}, k, bay_gio), don


# ---------------------------------------------------------------- quét

def quet(chi=None):
	"""Lịch 10 phút. chi: các hội thoại của ca bench (ca không đọc hội thoại thật)."""
	if frappe.flags.get("vagabond_kiem_that") and chi is None:
		return None
	c = hop_thu.cd()
	k = cai(c)
	if not k["bat"] or not cint(c.get("bat")) or cint(co_hoi._cai_dat().get("co_hoi_dung_khan")):
		return _don_het(chi)
	if not frappe.db.sql("select get_lock(%s, 0)", KHOA_QUET)[0][0]:
		return {"bo": 1}
	try:
		return _quet(k, c, now_datetime(), chi)
	finally:
		frappe.db.sql("select release_lock(%s)", KHOA_QUET)


def _don_het(chi):
	"""Vừa tắt công tắc hay bấm Dừng khẩn: câu đang chờ cũng bỏ, Sales không gửi nhầm."""
	loc = {"cho_nhac": 1}
	if chi is not None:
		loc["name"] = ["in", list(chi) or ["__khong__"]]
	n = 0
	for ht in frappe.get_all(hop_thu.DT_HT, filters=loc, pluck="name", limit_page_length=0):
		n += bo_nhap(ht)
		frappe.db.commit()
	return {"tat": 1, "bo_nhap": n}


def _quet(k, c, bay_gio, chi):
	kq = {"soan": 0, "sales": 0, "bo_nhap": 0, "loi": 0}
	moc = max(bay_gio - timedelta(days=NGAY), get_datetime(k["tu"]) if k["tu"] else bay_gio)
	loc, ts = "", [bay_gio, moc, bay_gio - timedelta(hours=N.GIO_IM), chat_rieng.RIENG]
	if chi is not None:
		loc = " and h.name in %s"
		ts.append(tuple(chi) or ("__khong__",))
	ds = frappe.db.sql("""select h.name from `tab%s` h where (h.cho_nhac = 1 or (ifnull(h.luu_tru, 0) = 0 and ifnull(h.cho_tra_loi, 0) = 0
		and ifnull(h.hua_nhan_lai, 0) = 0 and h.tin_cuoi_chieu = 'Ra' and h.han_nhan > %%s and h.tin_cuoi_luc between %%s and %%s))
		and h.kenh != %%s%s order by h.han_nhan asc""" % (hop_thu.DT_HT, loc), tuple(ts))
	for (ht,) in ds:
		try:
			_mot(ht, k, c, bay_gio, kq)
			frappe.db.commit()
		except Exception:
			frappe.db.rollback()
			kq["loi"] += 1
			frappe.log_error(title="Nhắn lại khách: " + ht, message=frappe.get_traceback())
	return kq


def _mot(ht, k, c, bay_gio, kq):
	h = frappe.db.get_value(hop_thu.DT_HT, ht, "*", as_dict=True)
	if not h or not hop_thu.gui_bat(c, h.kenh):
		if h and cint(h.cho_nhac):
			kq["bo_nhap"] += bo_nhap(ht)
		return
	r, don = xet(h, k, bay_gio)
	nhap = frappe.get_all(hop_thu.DT_TIN, filters={"hoi_thoai": ht, "trang_thai": "Chờ duyệt"}, fields=["name", "nhac_lai"], limit_page_length=0)
	cua_minh = [x for x in nhap if x.nhac_lai]
	if cua_minh:
		# Chưa tới giờ (đêm) thì giữ; hết điều kiện hay đổi tình huống thì bỏ, lượt này soạn lại nếu cần.
		con = r["viec"] == N.SOAN or (r["viec"] == "cho" and r["sau"] == N.SOAN)
		if con and all(x.nhac_lai.split(":")[0] == r["nhom"] for x in cua_minh):
			return
		kq["bo_nhap"] += bo_nhap(ht)
	elif nhap:
		return  # câu trợ lý soạn đang chờ Sales
	if r["viec"] not in (N.SOAN, N.SALES):
		return
	chu = ""
	if r["viec"] == N.SOAN:
		chu = _soan_chu(ht, r, don, k)
		if not chu:
			return
	# Link thanh toán có thể đã ghi và nhả giao dịch: khoá rồi đọc lại, có tin mới thì thôi.
	frappe.db.commit()
	r2 = frappe.db.sql("select tin_cuoi_luc, cho_tra_loi, hua_nhan_lai from `tab%s` where name = %%s for update" % hop_thu.DT_HT, ht)
	if not r2 or get_datetime(r2[0][0]) != get_datetime(h.tin_cuoi_luc) or cint(r2[0][1]) or cint(r2[0][2]):
		return
	if r["viec"] == N.SALES:
		kq["sales"] += _giao_sales(ht, r["ly_do"], h)
		return
	if frappe.db.exists(hop_thu.DT_TIN, {"hoi_thoai": ht, "trang_thai": "Chờ duyệt"}):
		return
	frappe.get_doc({"doctype": hop_thu.DT_TIN, "hoi_thoai": ht, "chieu": "Ra", "loai": "Chữ", "noi_dung": chu,
		"ma_tin": "nhac:" + secrets.token_hex(10), "luc": bay_gio, "nguon": "Trợ lý", "trang_thai": "Chờ duyệt",
		"nhac_lai": "%s:%d" % (r["nhom"], r["lan"]), "ly_do_cho": "%s, im từ %s" % (r["ly_do"].rstrip("."), get_datetime(h.tin_cuoi_luc).strftime("%H:%M %d/%m"))
		}).insert(ignore_permissions=True)
	hop_thu._tinh_du_thao(ht)
	kq["soan"] += 1
	hop_thu.bao_man(ht, sau_commit=True)


def _soan_chu(ht, r, don, k):
	from vagabond import tin_tu_dong

	gt = dict(r["gia_tri"])
	chu = k["nhom"][r["nhom"]]["chu"][r["lan"]]
	if r["nhom"] == "chua_tra" and N.O_LINK.lower() in chu.lower():
		from vagabond import hop_thu_don as D

		d = frappe.get_doc(D.DT, don["ten"])
		gt[N.O_LINK] = D.link_tra(d, D._du_lieu(d))
		if not gt[N.O_LINK]:
			return ""
	return tin_tu_dong.T.dien(chu, gt, tin_tu_dong.xung_cua(ht))


def sales_da_nhan(ht, h):
	"""Tiệm vừa trả lời khách (trong app, trên Pancake hay trên kênh): Hứa nhắn lại do MÁY bật thì tắt. Lời hứa Sales
	tự đặt thì giữ. Nhận ra bằng giờ hẹn trùng đúng giờ dòng nội bộ của máy: khách nhắn thêm hay không đều nhận ra."""
	if cint(h.get("hua_nhan_lai")) and h.get("hen_luc") and frappe.db.exists(hop_thu.DT_TIN, {"hoi_thoai": ht,
			"khoa_gui": ["like", "nhac_sales:%"], "luc": h.get("hen_luc")}):
		frappe.db.set_value(hop_thu.DT_HT, ht, {"hua_nhan_lai": 0, "hen_luc": None}, update_modified=False)


def _giao_sales(ht, ly_do, h):
	"""Việc cần người: bật Hứa nhắn lại, hẹn ngay lúc này. Mỗi lần khách im chỉ báo một lần."""
	khoa = "nhac_sales:%s:%s" % (ht, get_datetime(h.get("khach_nhan_cuoi")).strftime("%Y%m%d%H%M%S"))
	if frappe.db.exists(hop_thu.DT_TIN, {"hoi_thoai": ht, "khoa_gui": khoa}):
		return 0
	from vagabond import tin_tu_dong

	tin_tu_dong._ghi_noi_bo(ht, "Khách đang chờ. " + ly_do, khoa)
	frappe.db.set_value(hop_thu.DT_HT, ht, {"hua_nhan_lai": 1,
		"hen_luc": frappe.db.get_value(hop_thu.DT_TIN, {"hoi_thoai": ht, "khoa_gui": khoa}, "luc")}, update_modified=False)
	hop_thu.bao_man(ht, sau_commit=True)
	return 1


# ---------------------------------------------------------------- bỏ câu soạn, xét lại lúc gửi

def bo_nhap(ht):
	"""Bỏ câu nhắn lại đang chờ (máy bỏ, không ghi người). Trả số câu đã bỏ. Nơi gọi tự commit."""
	ds = frappe.get_all(hop_thu.DT_TIN, filters={"hoi_thoai": ht, "trang_thai": "Chờ duyệt", "nhac_lai": ["is", "set"]}, pluck="name", limit_page_length=0)
	for x in ds:
		frappe.db.set_value(hop_thu.DT_TIN, x, "trang_thai", "Đã bỏ", update_modified=False)
	hop_thu._tinh_du_thao(ht)
	return len(ds)


def truoc_khi_gui(ht, du_thao):
	"""Sales bấm Gửi câu nhắn lại: xét lại lần cuối, khách vừa trả tiền hay vừa đặt nơi khác thì không gửi.
	Không xét giờ và công tắc: Sales đã quyết gửi thì gửi."""
	nl = frappe.db.get_value(hop_thu.DT_TIN, du_thao, "nhac_lai") if du_thao else None
	if not nl:
		return
	h = frappe.db.get_value(hop_thu.DT_HT, ht, "*", as_dict=True)
	k = cai()
	for x in k["nhom"].values():
		x["bat"] = 1
	r, _d = xet(h, k, now_datetime())
	viec = r.get("sau") or r["viec"]
	if viec == N.SOAN and r["nhom"] == nl.split(":")[0]:
		return
	bo_nhap(ht)
	frappe.db.commit()
	frappe.throw("Câu nhắn lại này không còn hợp: %s. Câu soạn đã bỏ, cần thì tự nhắn khách."
		% (r.get("ly_do") or "tình huống của khách đã đổi").rstrip(".").lower(), title="Chưa gửi")


# ---------------------------------------------------------------- màn Cài đặt

def so_tuan(bay_gio=None):
	"""Bảy ngày qua theo nhóm: đã gửi, khách nhắn lại, có đơn (sau câu nhắn, trong 3 ngày)."""
	from vagabond import hop_thu_don as D

	moc = (bay_gio or now_datetime()) - timedelta(days=NGAY)
	ra = {}
	for nl, gui, lai, don in frappe.db.sql("""select substring_index(m.nhac_lai, ':', 1), count(*),
			sum(exists (select 1 from `tab%(tin)s` v where v.hoi_thoai = m.hoi_thoai and v.chieu = 'Vào' and v.luc > m.luc
				and v.luc <= date_add(m.luc, interval 3 day))),
			sum(exists (select 1 from `tab%(don)s` d where d.hoi_thoai = m.hoi_thoai and d.trang_thai = 'Đã lên đơn' and d.gui_luc > m.luc
				and d.gui_luc <= date_add(m.luc, interval 3 day)))
			from `tab%(tin)s` m where ifnull(m.nhac_lai, '') != '' and m.trang_thai = 'Đã gửi' and m.luc >= %%s
			group by substring_index(m.nhac_lai, ':', 1)""" % {"tin": hop_thu.DT_TIN, "don": D.DT}, (moc,)):
		ra[nl] = {"gui": cint(gui), "lai": cint(lai), "don": cint(don)}
	return ra


def cho_man_cai_dat(c):
	k = N.cho_man(cai(c))
	so = so_tuan()
	for x in k["nhom"]:
		x["so"] = so.get(x["ma"]) or {"gui": 0, "lai": 0, "don": 0}
	return k
