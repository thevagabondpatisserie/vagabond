# -*- coding: utf-8 -*-
"""v729 Thẻ Tạo đơn của Chat tư vấn khách: lên đơn Pancake POS ngay cạnh hội thoại.

Vì sao vẫn lên đơn trên Pancake POS
-----------------------------------
Hôm nay tiền chuyển khoản khớp đơn nhờ MB cấp một số tài khoản ảo cho từng đơn
Pancake (thanh_toan.py), bảng Kiểm bánh, kế hoạch sản xuất, Vận đơn và hoá đơn
đều đọc đơn Pancake. Lên đơn thẳng vào ERP là đổi cách khớp tiền và ghi sổ,
phải Kế toán duyệt trước (chặng 3 của kế hoạch). Nên chặng này đơn đi CÙNG một
đường với đơn web (don_hang.tao_don) và đơn tặng (tang_qua_don.len_don): mã QR
vẫn do Pancake cấp, đối soát và ghi sổ không đổi.

Ba hàng rào (giống tang_qua_don.py):
1. ĐỦ ĐIỀU KIỆN MỚI LÊN ĐƠN: `thieu_de_len_don` trả mọi chỗ thiếu một lượt,
   máy chủ soi lại SAU khi khoá bản nháp. Giá món đọc lại từ hồ sơ món, không
   nhận giá từ màn hình; mã món, Sales chốt đơn kiểm lại ở cửa ghi.
2. MỘT NHÁP MỘT ĐƠN: đóng dấu Đang gửi và commit TRƯỚC khi gọi Pancake; mất
   phản hồi thì lần bấm sau đi tìm đơn theo dòng "Mã nháp chat tư vấn" trong ghi
   chú, không gửi lại.
3. KHÔNG SỐ TÀI KHOẢN TRONG CHAT: nút Gửi QR gửi LINK trang mã QR của đúng đơn
   qua cửa gửi chung (hop_thu.gui_trong_khoa chặn mọi dãy giống số tài khoản).

Chưa làm ở chặng này (ghi trong PR): trừ điểm Club và link thanh toán thẻ cho
đơn chat tư vấn. Hai việc đó đụng sổ điểm và cách khớp tiền thẻ, cần Kế toán duyệt.
"""

import datetime
import json

import frappe
from frappe.utils import cint, flt, get_datetime, now_datetime, nowdate

from vagabond import chat_rieng, combo_don, cua_don, hang_tang_don
from vagabond import form_qc_ten as FQ
from vagabond import hop_thu_khach as hop_thu
from vagabond import hop_thu_thuan as t
from vagabond import so_don_erp_thuan as SD

DT = "Vagabond Don Hop Thu"
# Cột của một đơn đã lên mà bảng xem lại, chip tiền, nhịp kiểm tiền đọc. huy_luc: dấu huỷ
# Pancake ghi bởi huy_don_chat (BL-13, BL-14). Mọi nơi đọc đơn đã lên dùng chung danh sách này.
COT_DON = ["name", "hoi_thoai", "ma_don", "tong", "gui_luc", "link_tt", "phieu_dat", "du_lieu", "huy_luc", "xac_nhan_luc", "tam", "chot_luc"]


def _sales_hop_le():
	return {x["ma"] for x in hop_thu.ds_sales()}


def _gia_mon(cac_ma):
	"""{mã: {ten, gia, anh}} theo hồ sơ món, chỉ món đang bán."""
	if not cac_ma:
		return {}
	# BL-02: mã sỉ không phải món bán lẻ: nháp, lên đơn của Chat không nhận (chuan_nhap báo món không bán).
	cac_ma = [m for m in cac_ma if not la_ma_si(m)]
	if not cac_ma:
		return {}
	ds = frappe.get_all("Item", filters={"name": ["in", list(cac_ma)], "disabled": 0, "is_sales_item": 1},
		fields=["name", "item_name", "standard_rate", "image"], limit_page_length=0)
	return {x.name: {"ten": x.item_name or x.name, "gia": int(x.standard_rate or 0), "anh": x.image or ""} for x in ds}


def _gia_si(p, khach=None):
	"""v1083 (anh Việt 27/12/2026, gộp mã sỉ): đơn của quán sỉ tính giá hợp đồng hay bảng giá sỉ
	của quán trên mã lẻ, theo số cái từng món. Khách là hồ sơ đã nối, chưa nối thì theo số điện
	thoại của đơn (gia_si_don.khach_si_cho_don). Không phải quán sỉ: rỗng, giữ giá niêm yết."""
	from vagabond import gia_si_don

	sl = {}
	for x in p.get("mon") or []:
		try:
			sl[x["ma"]] = sl.get(x["ma"], 0) + int(x.get("sl") or 0)
		except (TypeError, ValueError):
			continue
	if not sl:
		return {}
	return gia_si_don.gia_si_theo_sl(gia_si_don.khach_si_cho_don(khach, p.get("sdt")), sl)


def _them_gia(p, khach=None, tinh_si=True):
	"""Tên, ảnh, giá từng món theo máy chủ. tinh_si=False: chỉ giá niêm yết (gợi ý điền từ chat,
	chưa phải đơn; lúc xem tổng, lưu, lên đơn mới tính giá sỉ của quán)."""
	gia = _gia_mon([x["ma"] for x in p.get("mon") or []])
	si = _gia_si(p, khach) if gia and tinh_si else {}
	for x in p.get("mon") or []:
		g = gia.get(x["ma"]) or {}
		gs = si.get(x["ma"]) if g else None
		x.update({"ten": g.get("ten") or x["ma"], "gia": gs or g.get("gia") or 0, "anh": g.get("anh") or ""})
		if gs:
			x["gia_si"] = 1
		else:
			x.pop("gia_si", None)
	return combo_don.gan(p)


def _sach(du_lieu, khach=None):
	d = json.loads(du_lieu) if isinstance(du_lieu, str) else (du_lieu or {})
	ma = [str((x or {}).get("ma") or "").strip() for x in (d.get("mon") or [])]
	from vagabond import pickup

	p, loi = t.chuan_nhap(d, set(_gia_mon([m for m in ma if m]).keys()), _sales_hop_le(), {x["ma"] for x in pickup.ds()})
	return _them_gia(p, khach), loi


def _doi_qua(p, khach):
	"""Đổi món Sales lỡ thêm tay sang quà 0 đ. Giá sỉ theo bậc số lượng, bớt hay thêm một cái là có thể đổi bậc, mà sổ đơn
	tính theo số cái còn lại: giỏ vừa đổi được đọc lại giá ngay trong phép đổi (Codex #1160)."""
	from vagabond import qua_tang_don

	ra = qua_tang_don.thay_mon_tay(p, lambda gio: _them_gia(gio, khach))
	combo_don.gan(p)  # món vừa thành quà không còn tính tiền nên cũng không nằm trong combo nữa
	return ra


def la_ma_si(ma):
	"""Mã bánh sỉ (BAWS...): chỉ bán cho khách sỉ theo giá riêng (banh_si), không vào danh mục bán lẻ
	của Chat tư vấn khách. Cùng luật trang đặt bánh, Kiểm bánh (anh Việt 10/08/2026). BL-02."""
	return str(ma or "").strip().upper().startswith("BAWS")


def _loc_ban_le(tim):
	"""MỘT bộ lọc danh mục bán lẻ cho ô Thêm món, gợi ý món và sheet Gửi món (BL-02, kiểm thử Sales
	11/12): món đang bán, có giá, không phải mã sỉ; có chữ tìm thì thu hẹp theo tên."""
	loc = dict(_LOC_BAN, name=["not like", "BAWS%"])
	q = str(tim or "").strip()
	if q:
		from vagabond import tim_kiem

		khop = tim_kiem.ten_khop("Item", q, ["name", "item_name"], 200)
		if khop is not None:
			loc["name"] = ["in", [m for m in khop if not la_ma_si(m)] or ["__khong__"]]
	return loc


@frappe.whitelist()
def tim_mon(tim=None, combo=0):
	"""Ô chọn món có tìm: món đang bán, có giá, kèm ảnh. Tối đa 30 món. combo=1: combo bán được hôm nay đứng đầu, mã combo
	(KMCB) của chính các combo đó thôi hiện thành món lẻ. Màn đời cũ không gửi cờ nên vẫn nhận đúng danh sách món."""
	hop_thu._kiem()
	cb = combo_don.tim(tim) if cint(combo) else []
	ma_hang = {c["ma_hang"] for c in cb}
	return cb + _mon_khong_tien(tim) + [m for m in _tim_mon(tim, 30) if m["ma"] not in ma_hang]


def _dia_nia():
	"""v1018: dĩa, nĩa tặng kèm cho thẻ Tạo đơn, cùng hai mã với trang đặt bánh. Mã nào ngừng bán hay có
	giá thì không còn là đồ tặng, không trả."""
	from vagabond.bien_nhan_web import MA_DIA, MA_NIA

	gia = _gia_mon((MA_DIA, MA_NIA))
	return [dict(g, ma=ma) for ma, g in gia.items() if not g["gia"]]


def _mon_khong_tien(tim):
	"""v1018: món 0 đ Sales vẫn phải ghi lên đơn để bếp thấy: dĩa, nĩa tặng, màu bánh mặc định. Chỉ ra
	khi có chữ tìm; món 0 đ khác (dịch vụ, bao bì, bánh thiết kế riêng) không vào thẻ."""
	if not str(tim or "").strip():
		return []
	from vagabond import mau_banh, tim_kiem

	dia_nia = {x["ma"] for x in _dia_nia()}
	khop = tim_kiem.ten_khop("Item", tim, ["name", "item_name"], 200) or []
	return [dict(g, ma=ma, nhom="") for ma, g in _gia_mon(khop).items()
		if not g["gia"] and (ma in dia_nia or mau_banh.tach_mon_mau(g["ten"]))]


def _tim_mon(tim, gioi_han):
	"""Món đang bán, có giá, khớp tên: MỘT nguồn cho ô Thêm món và gợi ý món của Điền từ chat."""
	loc = _loc_ban_le(tim)
	ds = frappe.get_all("Item", filters=loc, fields=["name", "item_name", "standard_rate", "image", "item_group"],
		order_by="modified desc", limit_page_length=gioi_han)
	return [{"ma": x.name, "ten": x.item_name or x.name, "gia": int(x.standard_rate or 0), "anh": x.image or "",
		"nhom": x.item_group or ""} for x in ds]


NHOM_CHIP_GUI_MON = 6


def _web_theo_ma():
	"""Bánh đang có trang /mon trên web (một nguồn với Google Merchant): mã -> {link, anh, mo_ta}.
	v784 (anh Việt 11/12/2026): link mở thẳng khung chọn bánh trên trang đặt bánh, không qua
	trang /mon (trang đó cho khách đến từ Google). Bánh thường lấy theo danh mục trang đặt bánh.
	Đọc hỏng thì rỗng: thẻ vẫn gửi, nút web dẫn về trang đặt bánh."""
	from vagabond import google_merchant as gm

	try:
		ds = gm.mon_dua_google()
	except Exception:
		frappe.log_error(title="Gửi món: không đọc được danh sách bánh trên web", message=frappe.get_traceback())
		ds = []
	try:
		from vagabond import in_san_web, kiem_banh

		cakes = in_san_web.danh_muc(kiem_banh.co_the_ban_hom_nay())["cakes"]
	except Exception:
		frappe.log_error(title="Gửi món: không đọc được danh mục trang đặt bánh", message=frappe.get_traceback())
		cakes = []
	link = gm.link_dat_theo_ma(ds, cakes)
	ra = {ma: {"link": l, "anh": "", "mo_ta": ""} for ma, l in link.items()}
	for m in ds or []:
		if m.get("ma"):
			ra[m["ma"]] = {"link": link.get(m["ma"]) or gm.GOC + "/", "anh": gm.anh_tuyet_doi(m.get("anh")), "mo_ta": m.get("mo_ta") or ""}
	return ra


def _the_tu_item(rows):
	"""Item -> dữ liệu thẻ món: ảnh https, giá, hai dòng mô tả, link web. MỘT nguồn cho sheet Gửi món
	(xem trước) và cửa gửi (gui_mon), để thẻ khách nhận đúng thẻ Sales đã xem."""
	from vagabond import goi_mon_ban
	from vagabond import google_merchant as gm

	web = _web_theo_ma()
	ra = []
	for x in rows:
		w = web.get(x.name) or {}
		ra.append({"ma": x.name, "ten": x.item_name or x.name, "gia": int(x.standard_rate or 0),
			"anh": gm.anh_tuyet_doi(x.image) or w.get("anh") or "", "nhom": x.item_group or "",
			"mo_ta": goi_mon_ban.mo_ta_ngan(x.description, 160) or goi_mon_ban.mo_ta_ngan(w.get("mo_ta"), 160),
			"link": w.get("link") or gm.GOC + "/"})
	return ra


_COT_THE = ["name", "item_name", "standard_rate", "image", "item_group", "description"]
_LOC_BAN = {"disabled": 0, "is_sales_item": 1, "has_variants": 0, "standard_rate": [">", 0]}


def the_mon_cua(ma_ds):
	"""Thẻ của các mã Sales tick, giữ thứ tự tick. Mã không còn bán, chưa có giá hoặc mã sỉ (BL-02) thì
	không có thẻ: cửa gửi kiểm lại ở đây, không tin danh sách màn gửi lên."""
	ma_ds = [m for m in ma_ds if not la_ma_si(m)]
	rows = frappe.get_all("Item", filters=dict(_LOC_BAN, name=["in", list(ma_ds) or ["__khong__"]]), fields=_COT_THE,
		limit_page_length=len(ma_ds) or 1)
	theo = {x["ma"]: x for x in _the_tu_item(rows)}
	return [theo[m] for m in ma_ds if m in theo]


CO_SAN = "__co_san__"  # chip "Đang có": bánh còn bán hôm nay theo Kiểm bánh


def _banh_dang_co():
	"""v1082: bánh khách mua được ngay hôm nay. MỘT nguồn với trang Bánh có sẵn hôm nay trên web:
	kiem_banh.co_the_ban_hom_nay (cột Bán được của màn Kiểm bánh, đã trừ đơn web đang giữ, bỏ mã sỉ và mã
	đang tắt bán), nên tin gửi khách và trang mở từ link không lệch nhau."""
	from vagabond import kiem_banh

	return kiem_banh.co_the_ban_hom_nay() or {}


@frappe.whitelist()
def menu_dang_co(ht=None):
	"""v1082 nút Gửi menu: tin soạn sẵn gồm tên, cỡ, giá mọi bánh đang có và link xem ảnh. Chỉ soạn, không gửi.
	`ngoai`: bánh Kiểm bánh còn bán mà khách không thấy trên web, để Sales biết vì sao không có trong tin."""
	hop_thu._kiem(ht)
	kenh = frappe.db.get_value(hop_thu.DT_HT, str(ht or ""), "kenh")
	if not kenh:
		frappe.throw("Không tìm thấy hội thoại.")
	from vagabond import kiem_banh, tin_banh_co_san
	from vagabond.ten_mien import link_gui_khach

	dc = _banh_dang_co()
	nhom = dc.get("nhom") or []
	co = {s["ma"] for g in nhom for s in g.get("sizes") or []}
	ngoai = [x["ten"] for x in tin_banh_co_san.danh_sach(kiem_banh.bang().get("dong")) if x["ma"] not in co and not la_ma_si(x["ma"])]
	return {"chu": t.chu_menu_banh(nhom, link_gui_khach("/banh-co-san-hom-nay"), kenh), "so": len(nhom), "ngoai": ngoai}


@frappe.whitelist()
def mon_de_gui(tim=None, nhom=None):
	"""v764 sheet Gửi món: món đang bán kèm ảnh, giá, mô tả, link web; chip nhóm món có đếm.
	Tối đa 30 món mỗi lần tìm (gõ tên để thu hẹp)."""
	hop_thu._kiem()
	loc = _loc_ban_le(tim)
	from vagabond import dem_nhom

	# Đếm bằng cú pháp dict (Frappe v16 chặn "count(name) as so" dạng chuỗi), xếp nhiều món trước ở đây.
	dem = sorted(dem_nhom.dem_theo("Item", "item_group", loc).items(), key=lambda x: (-x[1], str(x[0] or "")))
	nhom = str(nhom or "").strip()
	con = {x["ma"]: int(x.get("con") or 0) for x in _banh_dang_co().get("mon") or []}
	if nhom == CO_SAN:
		from vagabond import tim_kiem

		khop = tim_kiem.ten_khop("Item", str(tim), ["name", "item_name"], 200) if str(tim or "").strip() else None
		ds = [dict(x, con=con[x["ma"]]) for x in the_mon_cua(sorted(con)) if khop is None or x["ma"] in khop]
		return {"ds": sorted(ds, key=lambda x: x["ten"]), "nhom": [{"ma": g, "ten": g, "so": so} for g, so in dem if g][:NHOM_CHIP_GUI_MON],
			"tong": sum(so for _g, so in dem), "tran": t.TRAN_THE, "co_san": len(con)}
	if nhom:
		loc["item_group"] = nhom
	rows = frappe.get_all("Item", filters=loc, fields=_COT_THE, order_by="modified desc", limit_page_length=30)
	chip = [{"ma": g, "ten": g, "so": so} for g, so in dem if g][:NHOM_CHIP_GUI_MON]
	if nhom and nhom not in [c["ma"] for c in chip]:
		chip.append({"ma": nhom, "ten": nhom, "so": dict(dem).get(nhom, 0)})
	from vagabond import tra_banh

	# v1227: bánh có trên Kiểm bánh mà hết thì ghi hết, để Sales không gửi nhầm.
	het = {m for m, n in tra_banh.con_theo_ma().items() if n <= 0}
	return {"ds": [dict(x, con=con[x["ma"]]) if x["ma"] in con else dict(x, het=1) if x["ma"] in het else x for x in _the_tu_item(rows)], "nhom": chip,
		"tong": sum(so for _g, so in dem), "tran": t.TRAN_THE, "co_san": len(con)}


NGUON_NGOAI_CHAT = "Sales lên đơn"


def _ht(ht, cot):
	"""Dòng hội thoại của thẻ Tạo đơn. v975: thẻ mở ngoài chat (khách gọi điện, tới tiệm) thì không có
	hội thoại, trả dòng rỗng. Mọi nơi đọc hội thoại của đơn đi qua đây: get_value với tên trống trả
	đại một hội thoại của khách khác."""
	if not ht:
		return frappe._dict()
	return frappe.db.get_value(hop_thu.DT_HT, ht, cot, as_dict=True) or frappe._dict()


def _loc_ngoai_chat():
	"""Đơn lên ngoài chat không có hội thoại để gom, nên mỗi Sales một chỗ soạn riêng."""
	return {"hoi_thoai": ["is", "not set"], "owner": frappe.session.user}


def _kiem_ngoai_chat():
	if not cua_don.bat():
		frappe.throw("Sổ đơn ERP đang tắt nên chưa lên đơn ở đây được. Báo quản trị hệ thống.")


@frappe.whitelist()
def mo_tao_don(ht=None):
	"""Dữ liệu cho thẻ Tạo đơn: bản nháp đang dở (nếu có), điền sẵn từ hồ sơ
	khách, sổ địa chỉ, cửa hàng, khung giờ, cách thanh toán, Sales. ht trống: thẻ mở ngoài chat."""
	hop_thu._kiem(ht)
	if not ht:
		_kiem_ngoai_chat()
	return _the_tao_don(ht)


def _dem_nhap_sang(ht, cac_ht):
	"""v1060: khách đổi kênh giữa lúc đang soạn đơn. Kênh đang trả lời chưa có bản nháp thì mang bản nháp soạn dở ở kênh kia
	sang, để không mất đơn đang soạn và tin Xác nhận đơn đi ra đúng kênh khách đang nhắn."""
	if frappe.db.exists(DT, {"hoi_thoai": ht, "trang_thai": ["in", ["Nháp", "Đang gửi"]]}):
		return
	cu = frappe.get_all(DT, filters={"hoi_thoai": ["in", [x for x in cac_ht if x != ht]], "trang_thai": "Nháp"}, pluck="name",
		order_by="modified desc", limit_page_length=1)
	if cu:
		# Điều kiện Nháp nằm trong câu ghi: đơn vừa bấm Tạo ở máy khác thì không đụng.
		frappe.db.sql("update `tab%s` set hoi_thoai = %%s where name = %%s and trang_thai = 'Nháp'" % DT, (ht, cu[0]))
		frappe.db.commit()


def _the_tao_don(ht):
	from vagabond import cong_ty_khach, gop_kenh, pickup, tang_qua_don, ten_goi

	h = _ht(ht, ["name", "kenh", "khach", "sdt", "ten_hien", "ten_kenh_khach", "nguon_qc", "sales", "anh_dai_dien", "ma_khach_kenh"])
	if ht and not h:
		frappe.throw("Không tìm thấy hội thoại.")
	loc = {"hoi_thoai": ht} if ht else _loc_ngoai_chat()
	cac_ht = gop_kenh.nhom(ht, h.khach) if ht else []
	if len(cac_ht) > 1:
		_dem_nhap_sang(ht, cac_ht)
	nhap = frappe.get_all(DT, filters=dict(loc, trang_thai=["in", ["Nháp", "Đang gửi"]]),
		fields=["name", "du_lieu", "trang_thai", "modified", "khach"], order_by="modified desc", limit_page_length=1)
	if not ht:
		# Ngoài chat chỉ nhắc lại đơn vừa lên hôm nay; đơn cũ nằm ở Quản lý đơn hàng đặt trước.
		loc["gui_luc"] = [">=", nowdate()]
		h.khach = nhap[0].khach if nhap else None
	if len(cac_ht) > 1:
		loc["hoi_thoai"] = ["in", cac_ht]
	da_len = frappe.get_all(DT, filters=dict(loc, trang_thai="Đã lên đơn"),
		fields=COT_DON, order_by="gui_luc desc", limit_page_length=5 if ht else 3)
	# v757: chip tiền (Đã trả tiền, Chờ khách trả) và bảng xem lại đơn, một nguồn với tab Thông tin.
	xem = {x["name"]: x for x in _ve_cac_don(da_len)}
	for x in da_len:
		x["gui_luc"] = str(x.gui_luc or "")
		x.pop("du_lieu", None)
		x["xem"] = xem.get(x.name)
		# v751, v761: đơn trả Thẻ qua link thì nút là Gửi link thẻ, không phải Gửi QR (tính ở ve_don).
		x["the"] = (x["xem"] or {}).get("the") or 0
		x["tien"] = (x["xem"] or {}).get("tien")
	p = None
	if nhap:
		try:
			p = _them_gia(json.loads(nhap[0].du_lieu or "{}"), h.khach if h else None)
		except ValueError:
			p = None
	goi = goi_y_ten(ht, h) if ht else {"ten": "", "tu": "", "xung": ""}
	if p is not None and ht and nhap[0].trang_thai == "Nháp":
		ten_goi.dat(p, goi)
	if p is None:
		p = {"ten": goi["ten"], "ten_may": goi["ten"], "ten_tu": goi["tu"], "sdt": h.sdt or "", "nguoi_nhan_la_nguoi_dat": 1, "mon": [], "tai_quay": 0,
			"thanh_toan": "chuyen_khoan", "sales": frappe.session.user if frappe.session.user in _sales_hop_le() else (h.sales or ""),
			"the": []}
		mac = frappe.get_all(hop_thu.DT_DC, filters={"khach": h.khach, "mac_dinh": 1}, fields=["name", "dia_chi",
			"nguoi_nhan", "sdt_nhan", "lat", "lng"], limit_page_length=1) if h.khach else []
		if mac:
			m = mac[0]
			p.update({"ma_dia_chi": m.name, "dia_chi": m.dia_chi, "lat": m.lat, "lng": m.lng})
			if m.nguoi_nhan and ten_goi.tran(m.nguoi_nhan) != ten_goi.tran(goi["ten"]):
				p.update({"nguoi_nhan_la_nguoi_dat": 0, "ten_nhan": m.nguoi_nhan, "sdt_nhan": m.sdt_nhan or ""})
	tong = t.tong_don(p)
	# v751: Thẻ qua link chỉ mở cho đơn lên thẳng ERP (OnePay ghi sổ như đơn đặt trước).
	erp, the_dung_nay = _erp_bat(), the_dung()
	diem = 0
	if h.khach:
		diem = int(frappe.db.get_value("Customer", h.khach, "vgb_diem") or 0) if frappe.db.has_column("Customer", "vgb_diem") else 0
	return {
		"ma": nhap[0].name if nhap else "", "trang_thai": nhap[0].trang_thai if nhap else "Nháp", "p": p, "tong": tong,
		"da_len": da_len, "ht": {"kenh": h.kenh or "", "ten_kenh": t.TEN_KENH[h.kenh] if ht else "", "khach": h.khach or "",
			"ten_kenh_khach": h.ten_kenh_khach or "", "anh": h.anh_dai_dien or "", "nguon": nguon_chu(h)},
		"so_dia_chi": so_dia_chi_cua(h.khach) if h.khach else [],
		"cong_ty": cong_ty_khach.cua(h.khach),
		"cua_hang": pickup.ds(), "khung_gio": list(tang_qua_don.KHUNG_GIO),
		"thanh_toan": [{"ma": a, "ten": b, "giai_thich": g, "dung": 1 if a != "the" or the_dung_nay else 0} for a, b, g in t.THANH_TOAN if a != t.TANG or _tang_duoc()],
		"tang": hang_tang_don.ds_ly_do() if _tang_duoc() else None,
		"sales": hop_thu.ds_sales(), "diem_club": diem, "erp": erp, "the_dung": the_dung_nay, "ai": _co_ai() if ht and not chat_rieng.la_rieng(h) and h.kenh != FQ.KENH else 0,
		# v777: phiên bản nháp để hai máy cùng sửa không đè nhau; phần tự điền sau tin khách.
		"phien_ban": _phien_ban(nhap[0].modified) if nhap else "", "tu_dien": _tu_dien(ht) if ht else {},
		"dia_nia": _dia_nia(),
		# v1082: tên gợi ý kèm Anh, Chị; xung rỗng thì thẻ hiện hai nút Anh, Chị.
		"goi": goi,
	}


def goi_y_ten(ht, h=None):
	"""v1082 MỘT cửa cho tên gợi ý ở ô Tên người đặt: tên hồ sơ (hay tên trên kênh) kèm cách gọi của hội thoại."""
	from vagabond import ten_goi, tin_tu_dong

	h = h or _ht(ht, ["name", "khach", "ten_hien", "ten_kenh_khach", "ma_khach_kenh"])
	if hop_thu.P.la_nhom(h.get("ma_khach_kenh")):
		return {"ten": "", "tu": "", "xung": "", "nhom": 1}  # tên nhóm không phải tên người đặt
	return ten_goi.goi_y(h.khach, h.ten_hien, h.ten_kenh_khach, tin_tu_dong.xung_cua(ht))


def ten_kem_goi(ht, dien):
	"""v1082: tên trợ lý đọc từ chat hay lấy từ đơn trước cũng mang Anh, Chị như ô tự điền. Trả bản mới, không sửa dien."""
	if not (dien or {}).get("ten"):
		return dien
	from vagabond import ten_goi, tin_tu_dong

	return dict(dien, ten=ten_goi.ghep(dien["ten"], tin_tu_dong.xung_cua(ht)))


def _phien_ban(modified):
	"""Phiên bản nháp = mốc sửa cuối, chuẩn một dạng để so."""
	return str(get_datetime(modified)) if modified else ""


def _tu_dien(ht):
	from vagabond import hop_thu_goi_y

	return hop_thu_goi_y.cho_tao_don(ht)


# ---------------------------------------------------------------- v757 tiền đơn, xem lại đơn

NGAY_QUET_TIEN = 30  # đơn gửi mã trả quá 30 ngày không còn giữ hội thoại ở Thanh toán


def _du_lieu(x):
	"""Dữ liệu của đơn ĐÃ LÊN: giữ tên, giá, ảnh đã lưu lúc lên đơn (Codex #693: giá danh mục
	đổi hay món ngừng bán không được đổi giá đơn cũ); chỉ bổ sung ô còn thiếu từ danh mục."""
	try:
		p = json.loads(x.get("du_lieu") or "{}") or {}
	except ValueError:
		return {}
	mon = [m for m in p.get("mon") or [] if isinstance(m, dict) and m.get("ma")]
	thieu = [m for m in mon if m.get("gia") is None or not m.get("ten") or not m.get("anh")]
	if thieu:
		gia = _gia_mon([m["ma"] for m in thieu])
		for m in thieu:
			g = gia.get(m["ma"]) or {}
			if m.get("gia") is None:
				m["gia"] = g.get("gia") or 0
			if not m.get("ten"):
				m["ten"] = g.get("ten") or m["ma"]
			if not m.get("anh"):
				m["anh"] = g.get("anh") or ""
	return p


def _sao_ke_khop(yc):
	"""Dòng sao kê đã ghi mang nội dung chuyển khoản của MỘT yêu cầu QR Pancake, tiền đủ,
	về sau lúc tạo mã. Chỉ đọc: không chiếm dòng, không lập chứng từ (đơn Pancake ghi sổ
	theo đường đối soát cũ). Trả tên dòng sao kê hay None."""
	nd = t._chu_so(yc.get("noi_dung_ck"))
	if len(nd) < 8:
		return None
	# Codex #693: ngân hàng có thể chèn dấu cách, gạch vào giữa mã ("ABCD 1234-EFGH"). Mẫu lọc
	# SQL đặt % giữa từng ký tự để giữ MỌI dòng mà phép khớp chuẩn hoá phía sau chấp nhận.
	ds = frappe.db.sql("""select name, deposit, description, reference_number from `tabBank Transaction`
		where docstatus = 1 and deposit >= %(tien)s and creation >= %(tu)s
		and (upper(description) like %(m)s or upper(reference_number) like %(m)s)
		order by creation limit 200""", {"tien": flt(yc.get("so_tien")), "tu": yc.get("creation"), "m": t.mau_loc_ck(nd)},
		as_dict=True)
	for g in ds:
		if t.khop_sao_ke(yc.get("noi_dung_ck"), yc.get("so_tien"), g):
			return g.name
	return None


def tien_cac_don(ds, khoa=False):
	"""Tiền của các đơn đã lên (dòng Don Hop Thu kèm p đã đọc ở khoá "_p"). Một nguồn
	cho chip trên thẻ, bảng xem lại đơn và nhịp chuyển giai đoạn. Chỉ đọc.
	khoa: đọc có khoá (for update) yêu cầu QR và phiếu đặt, cho nhịp chuyển giai đoạn.
	Trả {tên nháp: {tt_tien..., "yc_khop": [(yêu cầu, dòng sao kê)]}}."""
	ra = {}
	ma_pc = [str(x.ma_don) for x in ds if x.get("ma_don") and not x.get("phieu_dat") and not (x.get("_p") or {}).get("don_web")]
	# v761: đơn khách tự gửi qua form là đơn web: tiền đọc ở bản ghi đơn web (trang biên nhận
	# có mã QR, thẻ OnePay; khớp tiền theo đường đơn web), không ở yêu cầu QR Pancake.
	ten_web = [str((x.get("_p") or {}).get("don_web")) for x in ds if (x.get("_p") or {}).get("don_web")]
	web = {}
	if ten_web:
		from vagabond import thanh_toan_web_thuan as ttt
		from vagabond import thu_ho_quay as thq

		if khoa:
			# v801: đọc kèm ô quầy thu hộ (khách đặt web, trả tại quầy).
			cac_web = frappe.db.sql("""select name, trang_thai, vgb_tt_trang_thai, vgb_thq_so from `tabVagabond Don Web`
				where name in %(ma)s for update""", {"ma": tuple(ten_web)}, as_dict=True)
		else:
			cac_web = frappe.get_all("Vagabond Don Web", filters={"name": ["in", ten_web]},
				fields=["name", "trang_thai", "vgb_tt_trang_thai"] + list(thq.TRUONG_TT), limit_page_length=0)
		web = {w.name: (thq.tt_thu_gop(w) == ttt.TT_DA_THU, w.trang_thai == "Da huy") for w in cac_web}
	yc = {}
	quay = {}
	if ma_pc:
		from vagabond import thu_ho_quay

		# v1010: khách trả tại quầy cho đơn lên từ chat.
		quay = thu_ho_quay.da_thu_theo_don(ma_pc)
		if khoa:
			# Codex #693: trong khoá phải đọc có khoá, không thì REPEATABLE READ trả ảnh chụp
			# cũ và yêu cầu vừa huỷ ở lượt khác vẫn được tính là đã trả.
			cac_yc = frappe.db.sql("""select name, ma_don, so_tien, noi_dung_ck, tinh_trang, creation
				from `tabVagabond Yeu Cau TT` where ma_don in %(ma)s and tinh_trang != 'Da huy' for update""",
				{"ma": tuple(ma_pc)}, as_dict=True)
		else:
			cac_yc = frappe.get_all("Vagabond Yeu Cau TT", filters={"ma_don": ["in", ma_pc], "tinh_trang": ["!=", "Da huy"]},
				fields=["name", "ma_don", "so_tien", "noi_dung_ck", "tinh_trang", "creation"], limit_page_length=0)
		for y in cac_yc:
			yc.setdefault(str(y.ma_don), []).append(y)
	for x in ds:
		p = x.get("_p") or {}
		pt = p.get("thanh_toan")
		da, huy, khop, diem = False, False, [], 0
		if p.get("don_web"):
			da, huy = web.get(str(p["don_web"]), (False, False))
		elif x.get("phieu_dat"):
			from vagabond import don_chat_erp

			tt = don_chat_erp.tom_tat(x.phieu_dat, khoa=khoa) or {}
			huy = bool(tt.get("huy"))
			da = bool(tt) and flt(tt.get("da_chuyen")) > 0 and flt(tt.get("con_lai")) <= 0
		elif x.get("huy_luc"):
			# BL-13, BL-14 (kiểm thử Sales 11/12): Pancake báo huỷ, máy ghi dấu huy_luc trên
			# đơn chat (huy_don_chat.ap_huy_pancake). Mọi nơi gọi đọc kèm cột huy_luc (COT_DON).
			huy = True
		elif cua_don.la_ma(x.get("ma_don")):
			# v975: đơn trong sổ đơn ERP: tiền đã trả (sao kê báo về và Sales ghi tay) nằm ngay trên đơn.
			o = cua_don.doc(x.ma_don) or {}
			da = flt(o.get("prepaid")) > 0 and flt(o.get("con_thu")) <= 0
			huy = cint(o.get("status")) in SD.DA_HUY
			diem = cint(o.get("tien_diem"))  # khách tự dùng điểm trên link của đơn
		elif pt not in ("tien_mat", t.TANG):
			cua = yc.get(str(x.get("ma_don") or ""), [])
			da = any(y.tinh_trang == "Da thanh toan" for y in cua)
			if not da or p.get("sua"):
				for y in cua:
					g = _sao_ke_khop(y) if y.tinh_trang != "Da thanh toan" else None
					if g:
						khop.append((y.name, g))
				da = da or bool(khop)
			if da and p.get("sua"):
				# v780: đơn đã sửa tăng tổng thì mã đã trả cũ chưa đủ: đã trả khi cộng các mã đủ tổng mới.
				from vagabond import sua_don_thuan as S

				da = S.da_tra_pancake(cua, [a for a, _b in khop]) + S.LECH >= int(x.get("tong") or 0)
		k = quay.get(str(x.get("ma_don") or "").upper())
		if k and not da:
			if cua_don.la_ma(x.get("ma_don")):
				da = thu_ho_quay.con_sau_quay(cua_don.doc(x.ma_don) or {}, k) <= 0
			else:
				# Đơn tăng tiền sau khi quầy thu: chỉ coi là đã trả khi khoản quầy thu cộng các mã khách
				# trả SAU đó đủ tổng mới (mã trả trước đã nằm trong moc).
				from vagabond import sua_don_thuan as S

				sau = [y for y in yc.get(str(x.get("ma_don") or ""), []) if str(y.creation) > k["luc"]]
				da = k["moc"] + S.da_tra_pancake(sau, [a for a, _b in khop]) + S.LECH >= int(x.get("tong") or 0)
		r = t.tt_tien(pt, da, bool(x.get("link_tt")), huy)
		r["yc_khop"] = khop
		r["diem"] = diem
		ra[x.name] = r
	return ra


def _ten_cua_hang():
	from vagabond import pickup

	return {c["ma"]: c.get("ngan") or c.get("nhan") or c["ma"] for c in pickup.ds()}


def _xn_dang(x):
	"""Đơn vừa lên trong hai phút, tin Xác nhận đơn tự động đang trên đường gửi: chưa mời Sales bấm
	Gửi xác nhận, không thì khách nhận hai tin."""
	luc = x.get("chot_luc") or x.get("gui_luc")
	if x.get("xac_nhan_luc") or x.get("tam") or not luc:
		return 0
	from frappe.utils import get_datetime, time_diff_in_seconds

	if time_diff_in_seconds(now_datetime(), get_datetime(luc)) > 120 or chat_rieng.chu_cua(x.get("hoi_thoai")) is not None:
		return 0
	from vagabond import tin_tu_dong

	return 1 if tin_tu_dong.cai()["tin"]["xac_nhan"]["bat"] else 0


def _ve_cac_don(ds):
	"""Dòng Don Hop Thu (có du_lieu) ra bảng xem lại đơn, kèm chip tiền."""
	for x in ds:
		x["_p"] = _du_lieu(x)
	tien = tien_cac_don(ds)
	from vagabond import qua_tang_don

	ten, qua = _ten_cua_hang(), qua_tang_don.mon_theo_don([x.get("ma_don") for x in ds])
	ra = []
	huy = [str(x.ma_don) for x in ds if (tien.get(x.name) or {}).get("ma") == "da_huy" and cua_don.la_ma(x.get("ma_don"))]
	cho = set(frappe.get_all("Vagabond Don Huy", filters={"ma_don": ["in", huy], "trang_thai": "Cho hoan", "da_nhan": [">", 0], "ck_xong": 0}, pluck="ma_don")) if huy else set()
	for x in ds:
		x["cho_hoan"] = str(x.get("ma_don")) in cho
		x["xn_dang"] = _xn_dang(x)
		tt = dict(tien.get(x.name) or {})
		tt.pop("yc_khop", None)
		o = t.ve_don(x, x.pop("_p", {}), tt, ten)
		if qua.get(x.get("ma_don")):
			o["mon"] = list(o.get("mon") or []) + qua[x["ma_don"]]
		ra.append(o)
	return ra


def don_da_dat(ht, khach=None, gioi_han=10):
	"""Tab Thông tin: các đơn đã lên từ Chat tư vấn khách của hội thoại này, và của mọi
	hội thoại cùng hồ sơ khách khi đã nối. Mới nhất trước, tối đa 10 đơn."""
	cac_ht = [ht]
	if khach:
		cac_ht = frappe.get_all(hop_thu.DT_HT, filters={"khach": khach}, pluck="name", limit_page_length=20) or [ht]
		if ht not in cac_ht:
			cac_ht.append(ht)
	ds = frappe.get_all(DT, filters={"hoi_thoai": ["in", cac_ht], "trang_thai": "Đã lên đơn"},
		fields=COT_DON,
		order_by="gui_luc desc", limit_page_length=gioi_han)
	return _ve_cac_don(ds)


def quet_tien_chat(chi_ht=None):
	"""Nhịp 5 phút: hội thoại đang ở giai đoạn Thanh toán mà mọi đơn trả online đã
	trả đủ thì chuyển sang Đã nhận, ghi một dòng nội bộ cho Sales. Mã QR Pancake khớp
	được dòng sao kê thì yêu cầu QR thành Đã thanh toán (trang mã QR báo đã trả).
	v1082: tiền vừa khớp thì khách nhận tin Đã nhận tiền nếu tin đó đang bật. chi_ht: danh sách hội thoại của ca kiểm bench."""
	from frappe.utils import add_days

	loc = {"giai_doan": "Thanh toán"}
	if chi_ht is not None:
		loc["name"] = ["in", list(chi_ht) or ["__khong__"]]
	moc = add_days(now_datetime(), -NGAY_QUET_TIEN)
	so = 0
	for ht in frappe.get_all(hop_thu.DT_HT, filters=loc, pluck="name", limit_page_length=0):
		try:
			so += _quet_mot_ht(ht, moc)
			frappe.db.commit()
		except Exception:
			frappe.db.rollback()
			frappe.log_error(title="Chat tư vấn: kiểm tiền đơn %s" % ht, message=frappe.get_traceback())
	return so


def _don_quet(ht, moc, khoa=False):
	"""Đơn đã lên của hội thoại, gửi mã trong 30 ngày. khoa: đọc có khoá sau khi đã khoá
	hội thoại, để đơn Sales vừa lên ở lượt khác không bị bỏ sót."""
	if khoa:
		return frappe.db.sql("""select %s from `tab%s`
			where hoi_thoai = %%(ht)s and trang_thai = 'Đã lên đơn' and gui_luc >= %%(moc)s for update""" % (", ".join(COT_DON), DT),
			{"ht": ht, "moc": moc}, as_dict=True)
	return frappe.get_all(DT, filters={"hoi_thoai": ht, "trang_thai": "Đã lên đơn", "gui_luc": [">=", moc]},
		fields=COT_DON, limit_page_length=0)


def _quet_mot_ht(ht, moc):
	# Lượt đọc không khoá chỉ để lọc nhanh: không có gì để làm thì không giữ khoá hội thoại.
	ds = _don_quet(ht, moc)
	if not ds:
		return 0
	for x in ds:
		x["_p"] = _du_lieu(x)
	tien = tien_cac_don(ds)
	if not any(r.get("yc_khop") for r in tien.values()) and not t.ht_da_tra_het(list(tien.values())):
		return 0
	# Codex #693: mọi số dùng để quyết định đọc lại SAU khoá. Thứ tự khoá: hội thoại, đơn,
	# yêu cầu QR (cùng thứ tự các lượt gửi tin của Sales, không khoá chéo).
	gd = frappe.db.sql("select giai_doan from `tab%s` where name=%%s for update" % hop_thu.DT_HT, (ht,))
	ds = _don_quet(ht, moc, khoa=True)
	for x in ds:
		x["_p"] = _du_lieu(x)
	tien = tien_cac_don(ds, khoa=True)
	for x in ds:
		for yc, g in (tien.get(x.name) or {}).get("yc_khop") or []:
			# Lượt Kế toán bấm Đã nhận tiền cùng lúc không bị ghi đè.
			cur = frappe.db.sql("select tinh_trang from `tabVagabond Yeu Cau TT` where name=%s for update", (yc,))
			if cur and cur[0][0] == "Cho thanh toan":
				frappe.db.set_value("Vagabond Yeu Cau TT", yc, {"tinh_trang": "Da thanh toan", "tra_luc": now_datetime(),
					"ghi_chu": "Khớp dòng sao kê %s (Chat tư vấn khách)" % g})
	from vagabond import tin_tu_dong

	for x in ds:
		r = tien.get(x.name) or {}
		if r.get("yc_khop") and r.get("ma") == "da_tra":
			tin_tu_dong.nhan_tien_don_chat(x, x["_p"])
	# Sales vừa đổi giai đoạn tay thì không đè.
	if not gd or gd[0][0] != "Thanh toán" or not t.ht_da_tra_het(list(tien.values())):
		return 0
	frappe.db.set_value(hop_thu.DT_HT, ht, "giai_doan", "Đã nhận")
	ma = ", ".join(sorted(str(x.ma_don) for x in ds if (tien.get(x.name) or {}).get("ma") == "da_tra"))
	import secrets

	frappe.get_doc({"doctype": hop_thu.DT_TIN, "hoi_thoai": ht, "chieu": "Nội bộ", "loai": "Chữ",
		"noi_dung": "Khách đã trả đủ tiền đơn %s. Hệ thống chuyển giai đoạn sang Đã nhận." % ma,
		"ma_tin": "noi:" + secrets.token_hex(10), "luc": now_datetime(), "nguon": "Hệ thống",
		"nguoi": "Administrator", "trang_thai": "Đã nhận"}).insert(ignore_permissions=True)
	return 1


def _co_ai():
	"""Nút Điền từ chat chỉ hiện khi trợ lý đã có khoá API."""
	from vagabond.lib import cfg, key

	try:
		return 1 if key(cfg(), "tro_ly_khoa") else 0
	except Exception:
		return 0


def _gui_bien_nhan(d, p, khoa_gui=None, ht=None):
	"""v761: đơn khách tự gửi qua form là đơn web. Trang biên nhận của đơn đã có mã QR và
	nút trả thẻ OnePay của đúng đơn, nên Gửi QR (hay Gửi link thẻ) gửi lại link biên nhận,
	không tạo mã QR Pancake thứ hai cho cùng đơn."""
	ht = ht or d.hoi_thoai
	from vagabond import tin_tu_dong

	if not d.link_tt:
		frappe.throw("Đơn này chưa có link biên nhận. Mở đơn web để lấy link.")
	the = p.get("thanh_toan") == "the"
	gt = {"[Mã đơn]": d.ma_don, "[Số tiền]": tin_tu_dong.T.so_tien(d.tong)}
	gt["[Link thẻ]" if the else "[Link QR]"] = d.link_tt
	chu = tin_tu_dong.soan("the" if the else "qr", ht, gt)
	kq = hop_thu.gui_trong_khoa(ht, chu, "Sales", frappe.session.user,
		str(khoa_gui or ("qr:%s:web" % d.name))[:60])
	if not kq["ok"]:
		frappe.throw(kq["loi"] or "Kênh chưa nhận tin.", title="Chưa gửi được link")
	frappe.db.set_value(hop_thu.DT_HT, ht, "giai_doan", "Thanh toán")
	frappe.db.commit()
	return {"ok": 1, "link": d.link_tt, "so_tien": int(d.tong or 0), "lech": 0, "the": 1 if the else 0}


def co_link_the(d):
	"""Đơn này có đường trả thẻ qua link không: phiếu đặt ERP (v751) hay đơn trong sổ đơn ERP (v1085)."""
	return bool(d.get("phieu_dat") or cua_don.la_ma(d.get("ma_don")))


def link_the_cua(d):
	"""(số còn phải trả, link trang trả thẻ OnePay). MỘT nơi cho nút Gửi link thẻ, tin Xác nhận đơn và trang của khách.
	Không trả thẻ được (đơn huỷ, đủ tiền, OnePay tắt) thì báo lỗi rõ."""
	if d.get("phieu_dat"):
		from vagabond import don_chat_erp

		tt, link = don_chat_erp.link_the(d.phieu_dat)
		return tt["con_lai"], link
	from vagabond import the_so_don

	return the_so_don.link_the(d.ma_don)


def the_dung():
	"""Tạo đơn có chọn được Thẻ qua link không: đơn mới nằm trong ERP và OnePay đang bật."""
	from vagabond import onepay

	return 1 if _erp_bat() or (cua_don.bat() and onepay.dung_duoc()) else 0


def _gui_link_the(d, p, khoa_gui=None, ht=None):
	"""v751 Đơn ERP trả Thẻ qua link: gửi khách link trang trả thẻ OnePay của phiếu
	đặt. OnePay báo thành công thì onepay_dat ghi sổ phiếu thu (đường đã duyệt v637)."""
	ht = ht or d.hoi_thoai
	con, link = gui_de_tra(d, p)
	from vagabond import tin_tu_dong, trang_don

	chu = tin_tu_dong.soan("the", ht, {"[Mã đơn]": d.ma_don, "[Số tiền]": tin_tu_dong.T.so_tien(con),
		"[Link thẻ]": link, "[Hạn link]": trang_don.CHU_HAN})
	kq = hop_thu.gui_trong_khoa(ht, chu, "Sales", frappe.session.user,
		str(khoa_gui or ("the:%s:%s" % (d.name, int(con))))[:60])
	if not kq["ok"]:
		frappe.throw(kq["loi"] or "Kênh chưa nhận tin.", title="Chưa gửi được link thẻ")
	frappe.db.set_value(DT, d.name, "link_tt", link)
	frappe.db.set_value(hop_thu.DT_HT, ht, "giai_doan", "Thanh toán")
	frappe.db.commit()
	return {"ok": 1, "link": link, "so_tien": int(con), "lech": int(d.tong or 0) - int(con), "the": 1}


def _erp_bat():
	from vagabond import don_chat_erp

	return don_chat_erp.bat()


def nguon_chu(h):
	if not h.get("kenh"):
		return NGUON_NGOAI_CHAT
	ten = t.TEN_KENH.get(h.get("kenh"), "")
	return ("%s · quảng cáo %s" % (ten, h.get("nguon_qc"))) if h.get("nguon_qc") else ten


@frappe.whitelist(methods=["POST"])
def xem_tong(du_lieu=None, ma_sua=None, ht=None):
	"""Tổng tiền theo giá niêm yết (MỘT nơi tính: hop_thu_thuan.tinh_tong). ma_sua: thẻ đang Sửa
	đơn (v780) thì món đã có giữ giá lúc lên đơn, cùng phép với xem_sua và cap_nhat_don (Codex #722).
	ht: hội thoại của thẻ. Codex #1067: giá sỉ tính theo CÙNG hồ sơ khách đã nối như luu_nhap và
	_len_don_erp, để giá Sales thấy là giá lên đơn."""
	hop_thu._kiem(ht)
	if ma_sua:
		from vagabond import don_erp, sua_don

		if cua_don.la_ma(ma_sua):
			return don_erp.tong_the(ma_sua, du_lieu)
		p, loi = sua_don.p_sua(ma_sua, du_lieu)
	else:
		khach = _ht(ht or None, ["khach"]).get("khach")
		p, loi = _sach(du_lieu, khach)
	from vagabond import diem_don, qua_tang_don

	don = frappe.db.get_value(DT, ma_sua, "don_pancake") if ma_sua else ""
	# Đơn mới: món quà Sales lỡ thêm tay đổi luôn sang 0 đ. Đơn đã lên thì khách có thể đã trả tiền, chỉ nhắc trên thẻ.
	qua, doi, lai = (qua_tang_don.cho_the(p, don), [], []) if ma_sua else _doi_qua(p, khach)
	from vagabond import si_phi_giao

	return {"tong": diem_don.tong_sua(don, p), "nhac_phi_si": "" if ma_sua else si_phi_giao.nhac_the(p), "qua_tang": qua, "qua_doi": doi, "qua_lai": lai, "mon": p["mon"], "combo": p.get("combo") or [], "loi": loi,
		"thieu": [c for _o, c in _thieu_nhap(p, ma_sua)], "o_thieu": [o for o, _c in _thieu_nhap(p, ma_sua)]}


# Đơn Tạm giữ bánh trước, những ô này điền sau, đủ mới xác nhận được.
# v1297: câu báo sau khi lên đơn tặng.
CAU_TANG = " Đơn hàng tặng: không thu tiền khách. Hoá đơn chờ duyệt ở Đơn hàng tặng rồi mới ghi sổ."


def _tang_duoc():
	"""Dấu Hàng tặng nằm trên đơn của sổ đơn ERP. Đơn còn sang Pancake hay phiếu đặt cũ thì chưa có chỗ giữ dấu này."""
	return cua_don.bat() and not _erp_bat()


O_TAM_BO_QUA = ("dia_chi", "ten_nhan", "sdt_nhan", "thanh_toan", "tang_ma", "tang_them")
CAU_TAM = "Đang giữ bánh, chưa báo khách. Khách chốt thì bấm Xác nhận đơn."


def _thieu_nhap(p, ma_sua=None, tam=0):
	"""Mọi chỗ còn thiếu, sai của đơn trên thẻ. MỘT nguồn cho lúc soạn, lúc lưu nháp và lúc tạo đơn.
	Đơn đang sửa giữ được ngày cũ nên không xét ngày giờ đã qua."""
	return [x for x in t.o_thieu(p) if not (tam and x[0] in O_TAM_BO_QUA)] + ([] if ma_sua else t.moc_da_qua(p, now_datetime()))


@frappe.whitelist(methods=["POST"])
def luu_nhap(ht=None, ma=None, du_lieu=None, phien_ban=None):
	"""Lưu bản nháp. Nháp đã gửi Pancake thì không sửa được nữa.
	v777: máy gửi kèm phiên bản nháp đã đọc; nháp đã được máy khác lưu sau đó thì KHÔNG lưu đè,
	trả bản trên máy chủ để màn hình gộp phần mình vừa sửa vào rồi lưu lại."""
	hop_thu._kiem(ht)
	ht = ht or None
	h = _ht(ht, ["name", "khach"])
	if ht and not h:
		frappe.throw("Không tìm thấy hội thoại.")
	p, loi = _sach(du_lieu, h.khach if h else None)
	if loi:
		frappe.throw("<br>".join(loi), title="Chưa lưu được")
	if not ht:
		_kiem_ngoai_chat()
		from vagabond import nhap_khach

		# Chỉ tìm hồ sơ đã có theo số điện thoại để mở sổ địa chỉ; hồ sơ mới lập lúc đơn vào ERP.
		h.khach = nhap_khach.tim_theo_sdt(p["sdt"]) or None
	tong = t.tong_don(p)["tong"]
	luu = json.dumps({k: v for k, v in p.items()}, ensure_ascii=False)
	if ma:
		frappe.db.sql("select name from `tab%s` where name = %%s for update" % DT, ma)
		d = frappe.get_doc(DT, ma)
		from vagabond import gop_kenh

		# v1060: khách đổi kênh giữa chừng thì bản nháp đã sang kênh kia của cùng khách, máy đang mở vẫn lưu được.
		if (d.hoi_thoai or None) != ht and not (ht and d.hoi_thoai in gop_kenh.nhom(ht, h.khach)) or (not ht and d.owner != frappe.session.user):
			frappe.throw("Bản nháp không thuộc %s." % ("hội thoại này" if ht else "tài khoản này"))
		if d.trang_thai != "Nháp":
			frappe.throw("Đơn này đã lên, không sửa được nữa. Tạo đơn mới nếu khách đổi món.")
		if phien_ban and _phien_ban(d.modified) != _phien_ban(phien_ban):
			try:
				p_may = _them_gia(json.loads(d.du_lieu or "{}"), h.khach)
			except ValueError:
				p_may = {}
			frappe.db.commit()
			return {"ok": 0, "xung_dot": 1, "ma": d.name, "p": p_may, "phien_ban": _phien_ban(d.modified)}
		# Nháp theo kênh của máy vừa lưu: Sales đổi kênh trả lời lúc đang soạn thì tin Xác nhận đơn ra đúng kênh đó.
		d.update({"hoi_thoai": ht, "du_lieu": luu, "tong": tong, "sales": p["sales"] or None, "khach": h.khach or None})
		d.save(ignore_permissions=True)
	else:
		d = frappe.get_doc({"doctype": DT, "hoi_thoai": ht, "khach": h.khach or None, "trang_thai": "Nháp",
			"du_lieu": luu, "tong": tong, "sales": p["sales"] or None})
		d.insert(ignore_permissions=True)
	# Codex #716: phiên bản của CHÍNH lần lưu này, chụp trước khi nhả khoá. Đọc lại sau commit có thể
	# ra phiên bản của máy khác vừa lưu chen, máy này lần sau sẽ lưu đè mà không thấy xung đột.
	pb = _phien_ban(d.modified)
	frappe.db.commit()
	return {"ok": 1, "ma": d.name, "tong": tong, "thieu": [c for _o, c in _thieu_nhap(p)], "o_thieu": [o for o, _c in _thieu_nhap(p)],
		"phien_ban": pb, "khach": h.khach or ""}


# ---------------------------------------------------------------- v754 Điền từ chat

SO_TIN_DIEN = 40
DAI_DIEN = 1200
TRAN_DIEN_NGAY = 300  # số lần bấm Điền từ chat một ngày cho cả tiệm, chặn tiền API chạy quá tay
KHOA_DEM_DIEN = "vagabond:dien_tu_chat:"


def _mon_cho_ai():
	"""Món đang bán cho trợ lý chọn mã: món bán trong 90 ngày qua và món mới sửa trong 30 ngày
	(món mùa vụ chưa bán lần nào). Tối đa 300 món.
	v874: chọn 300 món mới sửa nhất như cũ rồi XẾP THEO MÃ, để danh sách đưa AI giống từng byte giữa
	các lượt (đọc cache), không nhảy thứ tự mỗi khi ai đó sửa một món."""
	return sorted(frappe.db.sql("""select it.name ma, it.item_name ten, it.standard_rate gia from `tabItem` it
		where it.disabled = 0 and it.is_sales_item = 1 and it.has_variants = 0 and ifnull(it.standard_rate, 0) > 0
		and (it.modified >= date_sub(curdate(), interval 30 day) or exists (select 1 from `tabSales Invoice Item` i
			join `tabSales Invoice` s on s.name = i.parent where i.item_code = it.name and s.docstatus = 1
			and s.posting_date >= date_sub(curdate(), interval 90 day)))
		order by it.modified desc limit 300""", as_dict=True), key=lambda m: str(m.get("ma") if isinstance(m, dict) else getattr(m, "ma", "")))


def so_dien_hom_nay():
	"""Số lượt trợ lý đọc hội thoại hôm nay (Điền từ chat bấm tay và v777 tự đọc), chỉ đọc."""
	from frappe.utils import nowdate

	return int(frappe.cache().get_value(KHOA_DEM_DIEN + nowdate()) or 0)


def _dem_dien():
	"""Tăng và trả số lần Điền từ chat hôm nay (bộ nhớ đệm, hết hạn sau hai ngày)."""
	from frappe.utils import nowdate

	k = KHOA_DEM_DIEN + nowdate()
	n = int(frappe.cache().get_value(k) or 0) + 1
	frappe.cache().set_value(k, n, expires_in_sec=2 * 86400)
	return n


@frappe.whitelist(methods=["POST"])
def dien_tu_chat(ht=None):
	"""Nút "Điền từ chat" trên thẻ Tạo đơn: trợ lý đọc 40 tin gần nhất, trả các ô đọc được đã làm
	sạch. KHÔNG lưu nháp, KHÔNG lên đơn: màn hình chỉ điền vào ô còn trống, viền xanh để Sales kiểm."""
	hop_thu._kiem(ht)
	if chat_rieng.chu_cua(ht) is not None:
		frappe.throw("Trợ lý không đọc chat riêng. Điền tay các ô.")
	from vagabond import hop_thu_tro_ly
	from vagabond.lib import cfg, key

	if not frappe.db.exists(hop_thu.DT_HT, ht):
		frappe.throw("Không tìm thấy hội thoại.")
	if frappe.db.get_value(hop_thu.DT_HT, ht, "kenh") == FQ.KENH:
		frappe.throw("Trợ lý không đọc phiếu form quảng cáo. Xem phiếu trong khung chat rồi điền tay các ô.")
	c = cfg()
	if not key(c, "tro_ly_khoa"):
		frappe.throw("Trợ lý chưa có khoá API nên chưa điền được. Báo quản trị hệ thống khai khoá ở Cài đặt, mục Trợ lý.")
	tin = frappe.get_all(hop_thu.DT_TIN, filters={"hoi_thoai": ht, "chieu": ["!=", "Nội bộ"],
		"trang_thai": ["not in", ["Chờ duyệt", "Đã bỏ", "Lỗi"]]}, fields=["chieu", "noi_dung", "luc", "ma_tin"],
		or_filters=FQ.LOC_KHONG_PHIEU, order_by="luc desc", limit_page_length=SO_TIN_DIEN)
	tin = [x for x in FQ.bo_phieu(reversed(tin)) if str(x.noi_dung or "").strip()]
	if not tin:
		frappe.throw("Hội thoại chưa có tin nhắn để trợ lý đọc. Điền tay các ô.")
	if _dem_dien() > TRAN_DIEN_NGAY:
		frappe.throw("Hôm nay đã dùng hết %d lượt Điền từ chat của tiệm. Điền tay các ô, mai dùng lại." % TRAN_DIEN_NGAY)
	ds_mon = _mon_cho_ai()
	moc = moc_don_cua(ht)
	try:
		chu = hop_thu_tro_ly._goi(c, t.LUAT_DIEN_DON, hoi_dien(tin, ds_mon, "", moc), DAI_DIEN, viec="dien_don")
	except Exception:
		frappe.log_error(title="Chat tư vấn khách: Điền từ chat chưa đọc được", message=frappe.get_traceback())
		frappe.throw("Trợ lý chưa đọc được hội thoại lúc này. Thử lại sau ít phút hoặc điền tay.")
	kq = loc_dien(xu_ly_dien(chu, ds_mon), tin, moc, ds_mon)
	return dict(kq, dien=ten_kem_goi(ht, kq["dien"]))


def hoi_dien(tin, ds_mon, them="", moc_don=None):
	"""Câu gửi trợ lý để trích phiếu đặt (một nguồn cho nút Điền từ chat và v777 tự điền):
	hôm nay, khung giờ giao, món đang bán, phần them (v777: câu mẫu), rồi hội thoại.
	v874: trả mo_hinh_ai.HaiPhan (phần không đổi trong ngày, phần đổi theo lượt); .chuoi() ra chữ cũ.
	moc_don (#716): đơn trước đã lên thì tách PHẦN CŨ (chỉ để tóm tắt, xếp loại) khỏi PHẦN MỚI
	(chỉ trích phiếu đặt từ tin khách ở đây). Máy chủ vẫn kiểm lại căn cứ từng ô (loc_dien)."""
	from frappe.utils import nowdate

	from vagabond import goi_y_sales_thuan as G
	from vagabond import tang_qua_don

	cu, moi = G.chia_tin(tin, moc_don)
	if cu:
		hoi = ("PHẦN CŨ, trước lúc đơn trước lên %s (CHỈ để tóm tắt và xếp loại, KHÔNG lấy ô phiếu đặt nào từ đây):\n%s\n\n"
			"PHẦN MỚI, sau đơn trước (chỉ lấy ô phiếu đặt từ tin KHÁCH ở đây; khách nói \"như lần trước\" thì để trống, "
			"Sales sẽ tự chọn dùng lại đơn trước):\n%s") % (t.nhan_ngay(moc_don), t.dong_hoi_thoai(cu), t.dong_hoi_thoai(moi) or "(chưa có tin)")
	else:
		hoi = t.dong_hoi_thoai(tin)
	from vagabond import mo_hinh_ai

	# v874: phần đầu (ngày, khung giờ, món) giống nhau cho mọi hội thoại trong ngày nên đọc cache;
	# câu mẫu, lượt hiện tại và hội thoại đổi theo lượt nên nằm sau.
	on_dinh = "Hôm nay: %s.\nKHUNG GIỜ GIAO: %s.\n\nMÓN (mã | tên | giá):\n%s\n" % (
		t.nhan_ngay(nowdate(), co_gio=False), ", ".join(tang_qua_don.KHUNG_GIO),
		"\n".join("%s | %s | %s" % (m.ma, m.ten or m.ma, int(m.gia or 0)) for m in ds_mon) or "(chưa có)")
	return mo_hinh_ai.HaiPhan(on_dinh, "%s\nHỘI THOẠI (cũ trước, mới sau; đầu dòng là lúc gửi tin):\n%s" % (them, hoi))


def moc_don_cua(ht):
	"""Lúc đơn gần nhất của hội thoại lên (hay đang gửi); chưa có đơn thì None."""
	from frappe.utils import get_datetime

	r = frappe.db.sql("""select max(gui_luc) from `tab%s` where hoi_thoai = %%s
		and trang_thai in ('Đã lên đơn', 'Đang gửi')""" % DT, ht)
	return get_datetime(r[0][0]) if r and r[0][0] else None


def loc_dien(kq, tin, moc_don, ds_mon):
	"""#716 MỘT cửa cho mọi đường tự điền và Điền từ chat: chỉ giữ ô có căn cứ trong tin khách sau
	đơn trước (chưa có đơn thì cả hội thoại), kiểm từng ô ở máy chủ. Thêm lap_lai khi khách nói
	"như lần trước" sau đơn trước (chỉ thành lựa chọn cho Sales, không tự dùng lại)."""
	from vagabond import goi_y_sales_thuan as G

	from frappe.utils import nowdate

	can_cu = G.tin_can_cu(tin, moc_don)
	chu = G.chu_can_cu(tin, moc_don)
	dien, gy, ck = G.loc_can_cu(kq.get("dien"), chu, {m.ma: m.ten or m.ma for m in ds_mon}, kq.get("goi_y_mon"), kq.get("chua_khop"),
		hom_nay=nowdate(), tin_ngay=G.ngay_tin(can_cu, nowdate()))
	return {"dien": dien, "goi_y_mon": gy, "chua_khop": ck, "lap_lai": 1 if moc_don and G.muon_lap_lai(chu) else 0}


def xu_ly_dien(chu, ds_mon):
	"""Làm sạch phần trích phiếu đặt của câu trợ lý trả: {dien, chua_khop, goi_y_mon}."""
	from frappe.utils import nowdate

	from vagabond import tang_qua_don

	chua_sl = []
	dien, _chua = t.doc_ai_dien(chu, {m.ma for m in ds_mon}, tang_qua_don.KHUNG_GIO, nowdate(), chua_sl=chua_sl)
	# v759 (anh Việt 09/12): món khách nhắc mà trợ lý chưa chọn mã thì tìm theo tên trong món đang bán:
	# một món khớp thì thêm luôn, nhiều món thì gợi ý để Sales chọn ở mục Món.
	chua, goi_y = [], []
	for ten_m, sl in chua_sl:
		loai, kq = t.xep_mon_chua_khop(ten_m, sl, _tim_mon(ten_m, 5))
		if loai == "them":
			ds_dien = dien.setdefault("mon", [])
			co = [x for x in ds_dien if x["ma"] == kq["ma"]]
			if co:
				co[0]["sl"] = min(99, co[0]["sl"] + kq["sl"])
			else:
				ds_dien.append(kq)
		elif loai == "chon":
			goi_y.append(kq)
		else:
			chua.append(kq)
	if dien.get("mon"):
		_them_gia(dien, tinh_si=False)
		dien["mon"] = [x for x in dien["mon"] if x.get("gia")]
		if not dien["mon"]:
			dien.pop("mon")
	return {"dien": dien, "chua_khop": chua, "goi_y_mon": goi_y}


# ---------------------------------------------------------------- phí giao

@frappe.whitelist(methods=["POST"])
def tra_phi(cua_hang=None, dia_chi=None, lat=None, lng=None):
	"""Hỏi GreenSM phí giao từ cửa hàng tới địa chỉ khách (chỉ báo giá, không gọi xe)."""
	import time

	from vagabond import don_quay, greensm, pickup
	from vagabond.giao_hang import so_lien_he
	from vagabond.lib import cfg

	hop_thu._kiem()
	c = cfg()
	if not greensm.co_khoa(c):
		frappe.throw("Chưa khai khoá GreenSM trong Cài đặt, mục GreenSM Express. Nhập phí giao tay.")
	ds = {x["ma"]: x for x in pickup.ds()}
	ch = ds.get(cua_hang) or (list(ds.values())[0] if ds else None)
	if not ch:
		frappe.throw("Chưa có cửa hàng nhận đơn để tính phí.")
	toa = don_quay.toa_do_diem({"ma": ch["ma"], "dia_chi": ch.get("dia_chi"), "ten": ch.get("nhan"), "ten_ngan": ch.get("ngan")})
	if not toa:
		frappe.throw("Chưa có toạ độ của cửa hàng %s. Nhập phí giao tay." % ch.get("nhan"))
	if not (lat and lng):
		from vagabond.dia_chi import geocode

		g = geocode(c, str(dia_chi or "").strip()) or {}
		lat, lng = g.get("lat"), g.get("lng")
	if not (lat and lng):
		frappe.throw("Không tìm được vị trí địa chỉ này. Chọn địa chỉ từ gợi ý, hoặc nhập phí giao tay.")
	lay = greensm.diem("PICK UP", toa["lat"], toa["lng"], toa["ten"], so_lien_he(c), toa["dia_chi"], hang=True)
	giao = greensm.diem("DROP OFF", float(lat), float(lng), "Khách", "", str(dia_chi or ""))
	try:
		bg, _than = greensm.bao_gia(c, lay, giao, int(time.time()))
	except greensm.LoiGsm as e:
		frappe.throw("GreenSM chưa báo được giá: %s. Nhập phí giao tay." % str(e)[:200])
	thu = greensm.dang_thu(c)
	return {"phi": int(bg["tong"]), "km": bg.get("km"), "luc": now_datetime().strftime("%H:%M"), "thu": 1 if thu else 0,
		"nguon": "GreenSM%s · %s km · %s" % (" (môi trường thử, giá giả)" if thu else "", bg.get("km") or "?",
			now_datetime().strftime("%H:%M"))}


# ---------------------------------------------------------------- sổ địa chỉ

def so_dia_chi_cua(khach):
	ds = frappe.get_all(hop_thu.DT_DC, filters={"khach": khach}, fields=["name", "ten_goi", "dia_chi", "ghi_chu",
		"nguoi_nhan", "sdt_nhan", "mac_dinh", "so_lan", "lan_cuoi", "nguon", "lat", "lng", "phuong", "tinh", "dia_chi_cu"],
		order_by="mac_dinh desc, lan_cuoi desc, modified desc", limit_page_length=50)
	for x in ds:
		x["lan_cuoi"] = str(x.lan_cuoi or "")
	return ds


@frappe.whitelist()
def so_dia_chi(khach=None):
	hop_thu._kiem()
	if not khach or not frappe.db.exists("Customer", khach):
		frappe.throw("Chưa nối hồ sơ khách nên chưa có sổ địa chỉ.")
	ds = so_dia_chi_cua(khach)
	if not ds:
		# v751 (anh Việt 08/12): sổ trống thì gom địa chỉ cũ của khách (Pancake, Vận đơn) một lần.
		from vagabond import so_dia_chi as sdc

		if sdc.gom_cho_khach(khach, chi_khi_trong=True):
			frappe.db.commit()
			ds = so_dia_chi_cua(khach)
	return ds


@frappe.whitelist(methods=["POST"])
def luu_dia_chi(du_lieu=None):
	"""Thêm hoặc sửa một địa chỉ trong sổ. Đặt mặc định thì bỏ mặc định cũ."""
	hop_thu._kiem()
	d = json.loads(du_lieu) if isinstance(du_lieu, str) else (du_lieu or {})
	khach = str(d.get("khach") or "")
	if not khach or not frappe.db.exists("Customer", khach):
		frappe.throw("Chưa nối hồ sơ khách nên chưa lưu được sổ địa chỉ.")
	dia_chi = str(d.get("dia_chi") or "").strip()
	if len(dia_chi) < 8:
		frappe.throw("Địa chỉ quá ngắn.")
	gt = {"ten_goi": str(d.get("ten_goi") or "").strip()[:140] or "Địa chỉ giao", "dia_chi": dia_chi[:500],
		"ghi_chu": str(d.get("ghi_chu") or "").strip()[:140], "nguoi_nhan": str(d.get("nguoi_nhan") or "").strip()[:140],
		"sdt_nhan": "".join(ch for ch in str(d.get("sdt_nhan") or "") if ch.isdigit())[:15],
		"mac_dinh": 1 if d.get("mac_dinh") else 0,
		"phuong": str(d.get("phuong") or "").strip()[:140], "tinh": str(d.get("tinh") or "").strip()[:140],
		"dia_chi_cu": str(d.get("dia_chi_cu") or "").strip()[:500]}
	for o in ("lat", "lng"):
		try:
			gt[o] = float(d[o]) if d.get(o) not in (None, "") else None
		except (TypeError, ValueError):
			gt[o] = None
	ma = d.get("ma")
	if ma:
		cu = frappe.get_doc(hop_thu.DT_DC, ma)
		if cu.khach != khach:
			frappe.throw("Địa chỉ không thuộc khách này.")
		cu.update(gt)
		cu.save(ignore_permissions=True)
	else:
		cu = frappe.get_doc(dict(gt, doctype=hop_thu.DT_DC, khach=khach, nguon="Chat tư vấn khách"))
		cu.insert(ignore_permissions=True)
	if gt["mac_dinh"]:
		frappe.db.sql("update `tab%s` set mac_dinh = 0 where khach = %%s and name != %%s" % hop_thu.DT_DC, (khach, cu.name))
	frappe.db.commit()
	return {"ok": 1, "ma": cu.name, "ds": so_dia_chi_cua(khach)}


@frappe.whitelist(methods=["POST"])
def bo_dia_chi(ma=None):
	hop_thu._kiem()
	khach = frappe.db.get_value(hop_thu.DT_DC, ma, "khach")
	if not khach:
		frappe.throw("Không tìm thấy địa chỉ.")
	frappe.delete_doc(hop_thu.DT_DC, ma, ignore_permissions=True)
	frappe.db.commit()
	return {"ok": 1, "ds": so_dia_chi_cua(khach)}


def _ghi_so_dia_chi(khach, p):
	"""Sau khi lên đơn: cộng lần giao cho địa chỉ đã chọn, hoặc thêm địa chỉ mới vào sổ."""
	if not khach or p.get("tai_quay") or not p.get("dia_chi"):
		return
	from frappe.utils import nowdate

	ma = p.get("ma_dia_chi")
	if ma and frappe.db.get_value(hop_thu.DT_DC, ma, "khach") == khach:
		frappe.db.sql("update `tab%s` set so_lan = ifnull(so_lan, 0) + 1, lan_cuoi = %%s where name = %%s" % hop_thu.DT_DC,
			(nowdate(), ma))
		return
	if frappe.db.exists(hop_thu.DT_DC, {"khach": khach, "dia_chi": p["dia_chi"]}):
		return
	nhan_rieng = not p.get("nguoi_nhan_la_nguoi_dat")
	frappe.get_doc({"doctype": hop_thu.DT_DC, "khach": khach, "ten_goi": "Địa chỉ giao", "dia_chi": p["dia_chi"],
		"nguoi_nhan": p.get("ten_nhan") if nhan_rieng else p.get("ten"), "sdt_nhan": p.get("sdt_nhan") if nhan_rieng else p.get("sdt"),
		"lat": p.get("lat") or None, "lng": p.get("lng") or None, "so_lan": 1, "lan_cuoi": nowdate(),
		"phuong": p.get("phuong") or "", "tinh": p.get("tinh") or "", "dia_chi_cu": p.get("dia_chi_cu") or "",
		"nguon": "Đơn chat tư vấn", "mac_dinh": 0 if frappe.db.exists(hop_thu.DT_DC, {"khach": khach}) else 1}).insert(ignore_permissions=True)


# ---------------------------------------------------------------- lên đơn

def _tim_tren_pancake(c, k, ma, sdt):
	import requests

	from vagabond.lib import PANCAKE, TIMEOUT

	r = cua_don.qua(requests).get("%s/shops/%s/orders" % (PANCAKE, c.pancake_shop_id),
		params={"api_key": k, "search": sdt, "page_size": 100}, timeout=TIMEOUT)
	if r.status_code != 200:
		frappe.throw("Chưa đọc được sổ đơn để kiểm đơn của bản nháp này (mã %s). Chờ một phút rồi bấm lại, "
			"hệ thống chưa gửi đơn nào thêm." % r.status_code)
	return t.tim_don_cua_nhap((r.json() or {}).get("data") or [], ma)


def _don_trung(ma, sdt, ngay):
	"""[{ma, tien}] đơn còn hiệu lực cùng số người đặt, cùng ngày nhận, ở mọi nguồn: sổ đơn ERP, Vận đơn
	(đơn Pancake, web), đơn lên từ thẻ chưa sang Vận đơn. Một đơn nằm ở nhiều nơi chỉ kể một lần."""
	so = "".join(c for c in str(sdt or "") if c.isdigit())[-9:]
	if len(so) < 9:
		return []
	cung, ra = lambda x: "".join(c for c in str(x or "") if c.isdigit())[-9:] == so, {}
	for r in frappe.get_all(cua_don.DT, filters={"giao_luc": ["between", [ngay + " 00:00:00", ngay + " 23:59:59"]],
			"trang_thai": ["not in", list(SD.DA_HUY)]}, fields=["name", "sdt", "phai_tra"], limit_page_length=0):
		if cung(r.sdt):
			ra[r.name] = {"ma": r.name, "tien": r.phai_tra or 0}
	for r in frappe.get_all("Van Don", filters={"ngay_giao": ngay, "trang_thai": ["!=", "Huỷ"], "la_dieu_chuyen": ["in", [0, None]]},
			fields=["name", "ma_don", "pancake_id", "sdt"], limit_page_length=0):
		if cung(r.sdt):
			ra.setdefault(str(r.pancake_id or r.name), {"ma": r.ma_don or r.name, "tien": 0})
	for r in frappe.get_all(DT, filters={"trang_thai": "Đã lên đơn", "name": ["!=", ma], "huy_luc": ["is", "not set"],
			"du_lieu": ["like", '%"ngay": "' + ngay + '"%']}, fields=["name", "ma_don", "don_pancake", "tong", "du_lieu"], limit_page_length=0):
		# Đơn đã sang sổ đơn ERP thì sổ đó quyết còn hiệu lực hay không.
		if not cua_don.la_ma(r.don_pancake) and cung((json.loads(r.du_lieu or "{}") or {}).get("sdt")):
			ra[str(r.don_pancake or r.name)] = {"ma": r.ma_don or r.name, "tien": r.tong or 0}
	return list(ra.values())


def _ngay_khach(ht):
	"""Các ngày khách nhắc trong chat từ sau đơn gần nhất, tối đa ba ngày: ngày của đơn trước không phải ngày của đơn này."""
	if not ht:
		return []
	tu = frappe.utils.add_days(now_datetime(), -3)
	cu = frappe.db.get_value(DT, {"hoi_thoai": ht, "trang_thai": "Đã lên đơn"}, "gui_luc", order_by="gui_luc desc")
	if cu:
		tu = max(tu, frappe.utils.get_datetime(cu))
	return t.ngay_khach_nhan([(x.noi_dung, x.luc) for x in frappe.get_all(hop_thu.DT_TIN, filters={"hoi_thoai": ht, "chieu": "Vào", "luc": [">", tu]},
		fields=["noi_dung", "luc"], order_by="luc desc", limit_page_length=60)][::-1])


def _nhac(ma):
	"""Điều Sales cần đọc lại trước khi tạo đơn. Đọc hỏng thì thôi nhắc, không cản tạo đơn."""
	d = frappe.db.get_value(DT, ma, ["trang_thai", "du_lieu", "khach", "hoi_thoai"], as_dict=True)
	if not d or d.trang_thai != "Nháp":
		return []
	try:
		p = _them_gia(json.loads(d.du_lieu or "{}"), d.khach)
		if _thieu_nhap(p):
			return []
		con = {r.ma_hang: cint(r.co_the_ban) for r in frappe.get_all("Kiem Banh Dong", filters={"parent": "KB-" + nowdate(), "parenttype": "Kiem Banh Ngay"},
			fields=["ma_hang", "co_the_ban"], limit_page_length=0)} if p["ngay"] == nowdate() else {}
		from vagabond import cong_ty_khach

		khach = d.khach or (frappe.db.get_value(hop_thu.DT_HT, d.hoi_thoai, "khach") if d.hoi_thoai else "")
		return t.nhac_don(p, now_datetime(), _don_trung(ma, p.get("sdt"), p["ngay"]), con,
			cong_ty=cong_ty_khach.cua(khach) if p.get("vat") else None, ngay_khach=_ngay_khach(d.hoi_thoai))
	except Exception:
		frappe.log_error(title="Tạo đơn: chưa soát được đơn trùng, thiếu bánh", message=frappe.get_traceback())
		return []


def _gan_don(d, ht, p, pid, did, phieu_dat=None, chu_noi_bo=None):
	d.don_pancake = pid
	d.ma_don = did
	if phieu_dat:
		d.phieu_dat = phieu_dat
	d.trang_thai = "Đã lên đơn"
	d.gui_luc = d.gui_luc or now_datetime()
	d.gui_boi = d.gui_boi or frappe.session.user
	d.save(ignore_permissions=True)
	h = _ht(ht, ["khach", "giai_doan"])
	if ht and not h.get("khach"):
		# v1060: số người đặt đã được Sales xác nhận khi lên đơn; đúng một hồ sơ trùng số thì nối, các kênh gộp về một chat.
		# Sales đã bấm Bỏ nối hay Không phải thì thôi (tu_noi_theo_sdt đọc cờ dưới khoá).
		try:
			h["khach"] = hop_thu.tu_noi_theo_sdt(ht, p.get("sdt")) or None
		except Exception:
			frappe.log_error(title="Chat tư vấn khách: chưa nối được hồ sơ sau khi lên đơn", message=frappe.get_traceback())
	if h.get("giai_doan") in ("Mới hỏi", "Tư vấn"):
		frappe.db.set_value(hop_thu.DT_HT, ht, "giai_doan", "Lên đơn")
	try:
		_ghi_so_dia_chi(h.get("khach") or (None if ht else d.khach), p)
	except Exception:
		frappe.log_error(title="Chat tư vấn khách: chưa ghi được sổ địa chỉ", message=frappe.get_traceback())
	try:
		from vagabond import cong_ty_khach

		cong_ty_khach.ghi_tu_don(h.get("khach") or (None if ht else d.khach), p)
	except Exception:
		frappe.log_error(title="Chat tư vấn khách: chưa ghi được công ty xuất hoá đơn", message=frappe.get_traceback())
	_ghi_noi_bo(ht, chu_noi_bo or "Đã lên đơn %s %s, khách cần trả %s đ." % (did, "trong ERP" if phieu_dat or cua_don.la_ma(did) else "trong sổ đơn",
		"{:,}".format(int(d.tong or 0)).replace(",", ".")))
	# v757: tin Xác nhận đơn (nếu bật) gửi trong việc nền sau khi lượt này ghi xong.
	from vagabond import tin_tu_dong

	if not d.get("tam"):
		tin_tu_dong.sau_len_don(d, p)
		if pid and not (p or {}).get("don_web"):
			_xep_da_chot(pid)
	frappe.db.commit()


def _xep_da_chot(pid):
	"""Đơn khách đã chốt: chuyển đơn khỏi trạng thái Mới để Kiểm bánh tính vào Đã đặt, không để ở Chờ chốt.
	Chạy nền, hỏng thì đơn vẫn giữ bánh ở Chờ chốt như trước nay."""
	try:
		frappe.enqueue("vagabond.hop_thu_don.day_da_chot", queue="short", enqueue_after_commit=True,
			job_id="chat_chot_%s" % pid, deduplicate=True, pid=str(pid))
	except Exception:
		frappe.log_error(title="Chat tư vấn khách: chưa xếp được việc xác nhận đơn", message=frappe.get_traceback())


def day_da_chot(pid):
	"""Mới (0) thành Đã xác nhận (1). Đọc trạng thái trước: đơn người khác đã chuyển xa hơn thì không kéo lùi.
	Trả trạng thái của đơn sau lượt này, None khi chưa đọc được."""
	from vagabond import so_don_erp_thuan as sd
	from vagabond import van_don
	from vagabond.lib import cfg, key
	from vagabond.tang_qua_don import _doc_don_pancake

	c = cfg()
	o = _doc_don_pancake(c, key(c, "pancake_api_key"), pid)
	if not o or o.get("status") is None:
		return None
	tt = cint(o.get("status"))
	if tt == sd.TT_MOI and van_don._day_trang_thai_pancake(pid, sd.TT_XAC_NHAN):
		return sd.TT_XAC_NHAN
	return tt


@frappe.whitelist(methods=["POST"])
def xac_nhan_don(ma=None):
	"""Đơn Tạm thành đơn thật: soát đủ ô, chuyển Đã đặt ở Kiểm bánh, rồi khách nhận tin Xác nhận đơn
	kèm link thanh toán. Hai người cùng bấm thì chỉ một lượt gửi tin (khoá dòng rồi mới đọc)."""
	hop_thu._kiem()
	from vagabond.lib import PANCAKE_BO_QUA

	if not frappe.db.sql("select name from `tab%s` where name = %%s for update" % DT, ma):
		frappe.throw("Không tìm thấy đơn.")
	d = frappe.get_doc(DT, ma, for_update=True)
	if d.trang_thai != "Đã lên đơn":
		frappe.throw("Đơn chưa lên. Bấm Tạo đơn trước.")
	if da_huy(d, khoa=True):
		frappe.throw("Đơn %s đã huỷ." % d.ma_don, title="Đơn đã huỷ")
	if not d.tam:
		return {"ok": 1, "lap": 1, "loi_nhan": "Đơn %s đã xác nhận rồi." % d.ma_don}
	p = json.loads(d.du_lieu or "{}")
	thieu = _thieu_xac_nhan(p, d.name)
	if thieu:
		frappe.throw("Bấm Sửa đơn để điền thêm:<br>" + "<br>".join("- " + x for x in thieu), title="Chưa xác nhận được")
	if d.don_pancake:
		tt = day_da_chot(d.don_pancake)
		if tt in PANCAKE_BO_QUA:
			frappe.throw(cua_don.chu("Đơn %s đã huỷ trong sổ đơn.", d.ma_don) % d.ma_don, title="Đơn đã huỷ")
		if not tt:
			frappe.throw("Chưa chuyển được đơn %s sang Đã xác nhận. Chờ một phút rồi bấm lại." % d.ma_don, title="Chưa xác nhận được")
	_het_tam(d, p)
	frappe.db.commit()
	cau = "Tin xác nhận đang gửi khách." if _tin_tu_gui(d) else "Bấm Gửi xác nhận để báo khách." if d.hoi_thoai else ""
	return {"ok": 1, "ma_don": d.ma_don, "loi_nhan": ("Đã xác nhận đơn %s. %s" % (d.ma_don, cau)).strip()}


def da_huy(d, khoa=False):
	"""Đơn đã lên còn hiệu lực không, MỘT nơi cho mọi chỗ báo khách. Dấu huy_luc do nhịp đồng bộ ghi nên tới trễ:
	đơn có phiếu đặt thì đọc chính phiếu đó, huỷ hay đóng ở Desk là thôi (Codex #1062); đơn trong sổ đơn ERP thì đọc
	thẳng trạng thái trên sổ đơn, Sales vừa huỷ là trang khách biết ngay (Codex #1069). d phải kèm ma_don."""
	if d.get("huy_luc"):
		return True
	if not d.get("phieu_dat"):
		if not cua_don.la_ma(d.get("ma_don")):
			return False
		tt = frappe.db.get_value(cua_don.DT, str(d.get("ma_don")).strip().upper(), "trang_thai", for_update=bool(khoa))
		return tt is not None and cint(tt) in SD.DA_HUY
	from vagabond import don_chat_erp

	tt = don_chat_erp.tom_tat(d.get("phieu_dat"), khoa=khoa)
	return not tt or bool(tt["huy"])


def _thieu_xac_nhan(p, ten):
	"""Ô còn thiếu trước khi xác nhận đơn Tạm. Đơn khách tự lên qua form đã qua đủ phép soát của trang đặt bánh."""
	return [] if (p or {}).get("don_web") else [c for _o, c in _thieu_nhap(p, ten)]


def _het_tam(d, p):
	from vagabond import tin_tu_dong

	frappe.db.set_value(DT, d.name, {"tam": 0, "chot_luc": now_datetime()})
	if (p or {}).get("don_web"):
		# v1146: đơn khách lên qua form: biên nhận khách đang mở chuyển sang mời thanh toán.
		from vagabond import thanh_toan_web

		thanh_toan_web.mo_thanh_toan(p["don_web"])
	_ghi_noi_bo(d.hoi_thoai, "Đã xác nhận đơn %s." % d.ma_don)
	tin_tu_dong.sau_len_don(d, p)


def _don_tam_cua(ma_don):
	return frappe.db.get_value(DT, {"don_pancake": str(ma_don), "trang_thai": "Đã lên đơn", "tam": 1}, "name")


def kiem_don_tam(ma_don):
	"""Trước khi xác nhận ở Quản lý đơn hàng đặt trước: đơn Tạm còn thiếu ô thì báo rõ ô nào, như nút ở chat."""
	ten = _don_tam_cua(ma_don)
	thieu = _thieu_xac_nhan(json.loads(frappe.db.get_value(DT, ten, "du_lieu") or "{}"), ten) if ten else []
	if thieu:
		frappe.throw("Đơn đang Tạm, bấm Sửa đơn để điền thêm:<br>" + "<br>".join("- " + x for x in thieu), title="Chưa xác nhận được")


def khi_don_xac_nhan(ma_don):
	"""Đơn Tạm được xác nhận ở Quản lý đơn hàng đặt trước (don_erp.doi_trang_thai) thì chat theo cùng."""
	ten = _don_tam_cua(ma_don)
	if ten:
		d = frappe.get_doc(DT, ten)
		_het_tam(d, json.loads(d.du_lieu or "{}"))


def _hoa_don(p, so_erp=False):
	"""Thông tin hoá đơn công ty của thẻ, dạng đơn nhận; không lấy hoá đơn thì rỗng.
	so_erp: đơn nằm ở sổ đơn ERP, giữ được cả công ty không có mã số thuế."""
	from vagabond import don_hang

	if not p.get("vat"):
		return []
	return don_hang._hoa_don_pancake({"tax_code": p.get("mst"), "name": p.get("ten_cty"), "address": p.get("dia_chi_cty"), "email": p.get("email_hd")}, so_erp) or []


def _ghi_noi_bo(ht, chu, nguoi=None):
	if not ht:
		return
	import secrets

	frappe.get_doc({"doctype": hop_thu.DT_TIN, "hoi_thoai": ht, "chieu": "Nội bộ", "loai": "Chữ", "noi_dung": chu,
		"ma_tin": "noi:" + secrets.token_hex(10), "luc": now_datetime(), "nguon": "Hệ thống",
		"nguoi": nguoi or frappe.session.user, "trang_thai": "Đã nhận"}).insert(ignore_permissions=True)


def _dung_vi_qua(d, p, lai):
	"""Món Sales đã chọn được đổi sang quà mà giờ không có quà: món đã về phần tính tiền, lưu nháp, để Sales chọn. Bấm Tạo đơn
	lần nữa thì đơn đi với món tính tiền, không dừng lần hai."""
	p = _them_gia(p, d.get("khach"))
	ten = ", ".join(x.get("ten") or x["ma"] for x in p["mon"] if x["ma"] in {y["ma"] for y in lai})
	d.update({"trang_thai": "Nháp", "du_lieu": json.dumps(p, ensure_ascii=False)})
	d.save(ignore_permissions=True)
	frappe.db.commit()
	frappe.throw("%s không còn được tặng cho đơn này, nên đã trở lại dòng tính tiền. Khách không mua thì bỏ món đó ra, rồi bấm "
		"Tạo đơn lại. Chưa có đơn nào được tạo." % ten, title="Quà tặng vừa hết")


@frappe.whitelist(methods=["POST"])
def len_don(ma=None, soat=0, tam=0):
	"""Gửi bản nháp sang Pancake POS. Bấm lại nhiều lần vẫn chỉ ra một đơn.
	tam=1 (v1082, anh Việt 27/12/2026): đơn Tạm, giữ bánh ở cột Chờ chốt của Kiểm bánh, chưa gửi khách
	xác nhận hay mã QR, chưa bắt đủ địa chỉ và cách trả; Sales bấm Xác nhận đơn khi khách chốt.
	soat=1: có điều cần Sales đọc lại (đơn trùng, giao gấp, thiếu bánh) thì trả danh sách, chưa tạo đơn."""
	from vagabond import don_hang, don_web
	from vagabond.lib import cfg, key

	hop_thu._kiem(frappe.db.get_value(DT, ma, "hoi_thoai") if ma else None)
	nhac = _nhac(ma) if cint(soat) else []
	if nhac:
		return {"ok": 0, "nhac": nhac}
	from vagabond import don_chat_erp

	# Đơn ngoài chat luôn vào sổ đơn ERP, không theo công tắc riêng của đơn chat.
	if don_chat_erp.bat() and frappe.db.get_value(DT, ma, "hoi_thoai"):
		return _len_don_erp(ma, cint(tam))
	c = cfg()
	k = key(c, "pancake_api_key")
	if not k or not c.pancake_shop_id:
		frappe.throw("Thiếu khoá sổ đơn cũ trong Cài đặt nên chưa lên đơn được. Báo quản trị hệ thống.")
	# Khoá bản nháp rồi mới đọc trạng thái: hai người bấm cùng lúc thì người sau
	# chờ ở đây và đọc thấy dấu của người trước.
	frappe.db.sql("select name from `tab%s` where name = %%s for update" % DT, ma)
	if not frappe.db.exists(DT, ma):
		frappe.throw("Không tìm thấy bản nháp đơn.")
	d = frappe.get_doc(DT, ma)
	p = _them_gia(json.loads(d.du_lieu or "{}"), d.get("khach"))
	if not d.hoi_thoai and d.trang_thai == "Nháp":
		_kiem_ngoai_chat()
	if d.trang_thai == "Đã lên đơn":
		return {"ok": 1, "ma_don": d.ma_don, "lap": 1, "loi_nhan": cua_don.chu("Đơn %s đã lên trong sổ đơn.", d.ma_don) % d.ma_don}
	dang_gui = d.trang_thai == "Đang gửi"
	if dang_gui:
		from vagabond.tang_qua_don import con_phai_cho

		da_qua = (now_datetime() - get_datetime(d.gui_luc)).total_seconds() if d.gui_luc else None
		if con_phai_cho(da_qua):
			frappe.throw("Lần gửi trước mới cách đây chưa tới một phút, sổ đơn có thể chưa hiện đơn. Chờ một phút rồi bấm lại.",
				title="Chờ một phút")
		pid, did = _tim_tren_pancake(c, k, d.name, p.get("sdt"))
		if pid:
			_gan_don(d, d.hoi_thoai, p, pid, did)
			return {"ok": 1, "ma_don": did, "tim_lai": 1,
				"loi_nhan": cua_don.chu("Lần gửi trước đã vào sổ đơn, đơn %s.", did) % did}
		d.trang_thai = "Nháp"
	if p.get("thanh_toan") == "the" and not dang_gui and not the_dung():
		frappe.throw("Thẻ qua link đang tắt nên đơn này chưa lên được. Chọn cách trả khác rồi bấm lại.", title="Chưa lên được đơn")
	# Soi lại mã món và Sales ở cửa ghi (người khác có thể đã tắt món, khoá tài khoản).
	p, loi = _sach(p, d.get("khach"))
	from vagabond import qua_tang_don

	# Sales bấm Tạo đơn trước khi thẻ kịp đổi: cửa ghi đổi cùng một phép.
	qua, _doi, lai = _doi_qua(p, d.get("khach"))
	if lai:
		_dung_vi_qua(d, p, lai)
	if not dang_gui:  # gửi lại một lần gửi dở thì giữ lựa chọn Tạm hay Tạo đơn của lần đó
		d.tam = 1 if cint(tam) else 0
	thieu = loi + [c for _o, c in _thieu_nhap(p, tam=d.tam)]
	if p.get("thanh_toan") == t.TANG and not _tang_duoc():
		thieu.append("Hàng tặng chỉ dùng cho đơn nằm trong ERP. Chọn cách trả khác.")
	if thieu:
		d.save(ignore_permissions=True)
		frappe.db.commit()
		frappe.throw("<br>".join("- " + x for x in thieu), title="Chưa lên đơn được")
	hang_goc, hang = [], []
	for x in p["mon"]:
		vid = don_hang._uuid_tu_ma(c, k, x["ma"])
		if not vid:
			frappe.throw("Món %s chưa có trong danh mục của ERP nên chưa lên đơn được. Mở Danh mục kiểm lại mã món." % x["ten"])
		hang_goc.append({"variation_id": x["ma"], "quantity": x["sl"]})
		hang.append({"variation_id": vid, "quantity": x["sl"]})
	tong = t.tong_don(p)
	ten_sales = frappe.db.get_value("User", p["sales"], "full_name") or p["sales"]
	h = _ht(d.hoi_thoai, ["kenh", "nguon_qc"])
	from vagabond import pickup

	ch = {x["ma"]: x for x in pickup.ds()}.get(p["cua_hang"]) or {}
	body = t.than_don_pancake(p, hang, c.pancake_shop_id, d.name, ten_sales, nguon_chu(h),
		don_hang._ngay_pancake(t.moc_giao(p["ngay"], p["khung_gio"])), c.get("pancake_order_source_id"), cua_hang=ch)
	if tong["giam"]:
		body["items"] = don_hang._gan_giam_pancake(hang, hang_goc, {x["ma"]: x["gia"] for x in p["mon"]}, tong["giam"], combo_don.theo_mon(p))
	hd = _hoa_don(p, cua_don.bat())
	if hd:
		body["invoice_info_list"] = hd
	if cua_don.bat():
		body["account_name"] = nguon_chu(h)
		if p.get("qua_tay"):
			body["qua_phai_co"] = p["qua_tay"]
	d.update({"trang_thai": "Đang gửi", "gui_luc": now_datetime(), "gui_boi": frappe.session.user, "tong": tong["tong"],
		"sales": p["sales"], "du_lieu": json.dumps(p, ensure_ascii=False)})
	d.save(ignore_permissions=True)
	frappe.db.commit()
	# v1083: sổ đơn ERP (cua_don) đọc lại giá ở máy chủ; đơn của quán sỉ thì báo mã quán để sổ đơn
	# tính đúng giá sỉ như thẻ vừa hiện. Đơn web không qua đây nên không bao giờ mang cờ này.
	from vagabond import gia_si_don

	with gia_si_don.co_khach_si(d.get("khach"), p):
		ma_http, du, loi_mang = don_hang._gui_pancake(c.pancake_shop_id, k, body, "don hop thu %s" % d.name)
	kq = don_web.phan_loai_pancake(ma_http, du, loi_mang)
	d = frappe.get_doc(DT, ma)
	if kq["ket_qua"] == "da_nhan":
		_gan_don(d, d.hoi_thoai, p, kq["pancake_id"], kq["pancake_display_id"])
		# Thẻ vừa báo có quà mà đơn khác lấy mất lượt cuối: nói ngay để Sales báo khách.
		co = qua_tang_don.qua_trong_don(((du or {}).get("data") or {}).get("items"))
		hut = ", ".join(x["ten"] for x in qua if not co.get(x["ma"]))
		return {"ok": 1, "ma_don": kq["pancake_display_id"], "tong": tong["tong"], "kem_link": _tin_tu_gui(d),
			"loi_nhan": cua_don.chu("Đã lên đơn %s trong sổ đơn.", kq["pancake_display_id"]) % kq["pancake_display_id"]
				+ (" Quà %s vừa hết lượt nên đơn này không có, báo lại khách." % hut if hut else "") + (" " + CAU_TAM if d.tam else " " + _cau_ck(d, p) if p.get("thanh_toan") in ("chuyen_khoan", "the") else CAU_TANG if p.get("thanh_toan") == t.TANG else "")}
	if kq["ket_qua"] == "tu_choi":
		if (du or {}).get("het_qua"):
			lai = [dict(x) for x in p["qua_tay"]]
			qua_tang_don.tra_mon_tay(p, lai)
			_dung_vi_qua(d, p, lai)
		d.trang_thai = "Nháp"
		d.save(ignore_permissions=True)
		frappe.db.commit()
		if cua_don.bat():
			frappe.throw("%s Chưa có đơn nào được tạo." % ((du or {}).get("message") or "ERP không nhận đơn này."), title="Chưa lên được đơn")
		frappe.throw("Sổ đơn không nhận đơn này (mã %s). Chưa có đơn nào được tạo. Kiểm lại địa chỉ, số điện thoại rồi "
			"bấm lại; vẫn lỗi thì báo quản trị hệ thống." % ma_http, title="Chưa lên được đơn")
	return {"ok": 0, "cho": 1, "loi_nhan": "Chưa rõ đơn đã được nhận hay chưa. Chờ một phút rồi bấm Tạo đơn lần nữa: "
		"hệ thống sẽ tìm đơn trước, không tạo đơn thứ hai."}


def _len_don_erp(ma, tam=0):
	"""v747 Lên đơn thẳng vào ERP: phiếu đặt mã CHT (don_chat_erp), không gọi Pancake.
	Không có bước gọi ra ngoài nên cả lượt nằm trong MỘT giao dịch dưới khoá hàng
	của bản nháp: bấm hai lần thì lượt sau chờ khoá rồi thấy đơn lượt trước."""
	from vagabond import don_chat_erp, pickup

	frappe.db.sql("select name from `tab%s` where name = %%s for update" % DT, ma)
	if not frappe.db.exists(DT, ma):
		frappe.throw("Không tìm thấy bản nháp đơn.")
	d = frappe.get_doc(DT, ma)
	if d.trang_thai == "Đã lên đơn":
		return {"ok": 1, "ma_don": d.ma_don, "lap": 1, "loi_nhan": "Đơn %s đã lên rồi." % d.ma_don}
	if d.trang_thai == "Đang gửi":
		frappe.throw("Bản nháp này đã gửi vào sổ đơn trước khi bật lên đơn ERP. Kiểm đơn trong sổ đơn, không lên lại ở đây.",
			title="Đơn đang trong sổ đơn")
	p, loi = _sach(json.loads(d.du_lieu or "{}"), d.get("khach"))
	d.tam = 1 if tam else 0
	thieu = loi + [c for _o, c in _thieu_nhap(p, tam=tam)]
	_tt, loi_tt = don_chat_erp.cach_tra(p.get("thanh_toan"))
	if loi_tt and loi_tt not in thieu:  # đường này lập phiếu đặt có ghi cách trả, đơn Tạm cũng phải chọn
		thieu.append(loi_tt)
	if thieu:
		frappe.throw("<br>".join("- " + x for x in thieu), title="Chưa lên đơn được")
	h = frappe.db.get_value(hop_thu.DT_HT, d.hoi_thoai, ["kenh", "nguon_qc", "khach"], as_dict=True) or {}
	from vagabond import ten_goi, tin_tu_dong

	# v1082: hồ sơ khách mới mang tên thật, không kèm chữ Anh, Chị của phiếu đặt.
	ten_that = ten_goi.bo(p.get("ten"), tin_tu_dong.xung_cua(d.hoi_thoai)) if d.hoi_thoai else p.get("ten")
	khach = don_chat_erp.khach_cua(d.khach or h.get("khach"), p.get("sdt"), ten_that)
	if not khach:
		frappe.throw("Chưa tìm hay tạo được hồ sơ khách theo số điện thoại. Kiểm lại số điện thoại rồi bấm lại.")
	ten_sales = frappe.db.get_value("User", p["sales"], "full_name") or p["sales"]
	ch = {x["ma"]: x for x in pickup.ds()}.get(p["cua_hang"]) or {}
	so = don_chat_erp.lap_phieu_dat(d.name, p, khach, ten_sales, nguon_chu(h), ch)
	tong = int(flt(so.rounded_total) or flt(so.grand_total))
	d.update({"tong": tong, "sales": p["sales"], "khach": khach, "du_lieu": json.dumps(p, ensure_ascii=False)})
	_gan_don(d, d.hoi_thoai, p, "", so.vgb_cht_ma, phieu_dat=so.name)
	cau = CAU_TAM if d.tam else _cau_ck(d, p) if p.get("thanh_toan") in ("chuyen_khoan", "the") else "Khách trả tiền mặt khi nhận."
	return {"ok": 1, "ma_don": so.vgb_cht_ma, "tong": tong, "erp": 1, "kem_link": _tin_tu_gui(d),
		"loi_nhan": "Đã lên đơn %s trong ERP. %s" % (so.vgb_cht_ma, cau)}


def link_thanh_toan(d, p):
	"""(yêu cầu thanh toán, link của đơn) của một đơn chuyển khoản đã lên. MỘT nơi dựng cho nút Gửi QR và
	tin Xác nhận đơn (v1082). Hai lượt cùng lúc (tin xác nhận đang gửi, Sales bấm Gửi QR) chờ nhau
	bằng khoá theo đơn, lượt sau dùng lại yêu cầu của lượt trước, không xin hai mã."""
	from vagabond import thanh_toan, trang_don

	khoa = "vgb_yc_tt:%s" % d.name
	if not frappe.db.sql("select get_lock(%s, 25)", khoa)[0][0]:
		frappe.throw("Mã thanh toán của đơn này đang được tạo. Chờ vài giây rồi bấm lại.")
	try:
		frappe.db.commit()  # đọc lại từ đây: thấy yêu cầu mà lượt trước vừa ghi
		if d.phieu_dat:
			# Đơn ERP: mã QR dựng tại máy vào tài khoản công ty, nội dung = mã CHT.
			from vagabond import don_chat_erp

			yc = don_chat_erp.yeu_cau_qr(d.phieu_dat, p.get("sdt"), p.get("ten"))
		else:
			_c, yc, _minh, _s84, _ten = thanh_toan.chuan_bi_yeu_cau(d.ma_don, p.get("sdt"))
		link = trang_don.link_don(d, de_tra=True)
		frappe.db.commit()  # ghi xong mới nhả khoá
		return yc, link
	finally:
		frappe.db.sql("select release_lock(%s)", khoa)


def gui_de_tra(d, p):
	"""(số còn phải trả, link của đơn) khi gửi khách đơn chọn Thẻ qua link. Đơn trong sổ đơn ERP: trang của đơn có cả mã QR lẫn thẻ,
	khách tự chọn. Thiếu một cách thì vẫn gửi với cách còn lại; hỏng cả hai mới báo Sales."""
	from vagabond import trang_don

	if cua_don.la_ma(d.get("ma_don")):
		try:
			yc, link = link_thanh_toan(d, p)
			return int(yc.so_tien or 0), link
		except Exception:
			frappe.clear_messages()
			frappe.log_error(title="Link thanh toán: chưa lập được mã QR, chỉ còn trả thẻ", message=frappe.get_traceback())
	return link_the_cua(d)[0], trang_don.link_don(d, de_tra=True)


def link_tra(d, p):
	"""Link khách tự trả của một đơn đã lên, "" khi không còn gì để trả qua link (trả lúc nhận, đã đủ, đã huỷ)."""
	if d.get("huy_luc") or p.get("thanh_toan") not in ("chuyen_khoan", "the"):
		return ""
	x = frappe._dict((k, d.get(k)) for k in COT_DON)
	x["_p"] = p
	if (tien_cac_don([x]).get(d.name) or {}).get("ma") in ("da_tra", "da_huy"):
		return ""
	if p.get("don_web"):
		return d.get("link_tt") or ""
	if p.get("thanh_toan") == "chuyen_khoan":
		return link_thanh_toan(d, p)[1]
	return gui_de_tra(d, p)[1] if co_link_the(d) else ""


def link_theo_doi(d, p):
	"""v1085: link của đơn không còn gì để trả qua link (trả lúc nhận, đã trả đủ), cho khách xem trạng thái.
	Đơn web đã có trang biên nhận riêng; đơn huỷ thì thôi."""
	from vagabond import trang_don

	if da_huy(d):
		return ""
	return (d.get("link_tt") or "") if p.get("don_web") else trang_don.link_don(d)


@frappe.whitelist(methods=["POST"])
def gui_xac_nhan(ma=None, khoa_gui=None, ht=None, da_xn=None, chac=0):
	"""v1082 (anh Việt 26/12/2026): Sales gửi (lại) tin Xác nhận đơn, dùng đúng chữ của tin tự động ở Cài đặt
	trợ lý. Dùng cho đơn lên trước khi bật tin tự động, tin chưa tới khách, hoặc đơn vừa sửa.
	da_xn: giờ đã gửi mà màn của Sales đang thấy. Khách vừa nhận tin sau lúc đó thì không gửi thêm.
	Tin trước chưa rõ kết quả (mạng đứt giữa chừng) thì trả hoi=1, Sales xem khung chat rồi bấm chắc (chac=1) mới gửi."""
	hop_thu._kiem()
	d = frappe.get_doc(DT, ma)
	if d.trang_thai != "Đã lên đơn" or not d.ma_don:
		frappe.throw("Đơn chưa lên. Bấm Tạo đơn trước.")
	if d.get("tam"):
		frappe.throw("Đơn %s đang giữ tạm. Bấm Xác nhận đơn trước." % d.ma_don, title="Đơn đang tạm")
	if not d.get("hoi_thoai"):
		frappe.throw("Đơn này lên ngoài chat nên chưa có khung chat để gửi.")
	if da_huy(d):
		frappe.throw("Đơn %s đã huỷ. Không gửi xác nhận cho đơn đã huỷ." % d.ma_don, title="Đơn đã huỷ")
	if _xn_dang(d):
		frappe.throw("Tin xác nhận đang tự gửi. Chờ một phút rồi xem lại khung chat.", title="Đang gửi")
	from vagabond import gop_kenh, tin_tu_dong

	ht = gop_kenh.ht_gui(d, ht)
	chat_rieng.kiem(ht)
	p = json.loads(d.du_lieu or "{}")
	link = tin_tu_dong.link_kem(d.name)
	o_link = tin_tu_dong.o_link(d.name, link)
	dau, khoa = dau_tin_tay(d.name), str(khoa_gui or frappe.generate_hash(length=8))
	khoa = (khoa if khoa.startswith(dau) else dau + khoa)[:60]
	x = giu_luot_xac_nhan(d.name)
	if x.get("tam") or da_huy(x):
		frappe.throw("Đơn %s vừa đổi. Mở lại khung chat rồi xem lại đơn." % d.ma_don, title="Đơn vừa đổi")
	if da_xn is not None and x.get("xac_nhan_luc") and str(x.xac_nhan_luc) != str(da_xn):
		frappe.db.commit()
		return {"ok": 1, "lap": 1, "link": ""}
	moc, vua = x.get("xac_nhan_luc"), now_datetime() - datetime.timedelta(minutes=2)
	truoc = [r for r in _tin_xac_nhan(d.name) if not moc or r.luc > moc]
	toi = [r for r in truoc if r.trang_thai == "Đã gửi"]
	if toi:
		# Tin trước báo chưa rõ rồi kênh xác nhận đã tới (cả lần gửi lại của đơn đã báo): ghi bù giờ báo
		# khách, không gửi thêm. Tin gửi trọn vẹn luôn có giờ báo SAU giờ gửi nên không rơi vào đây.
		ghi_da_xac_nhan(d.name, toi[0].hoi_thoai, link)
		frappe.db.commit()
		return {"ok": 1, "lap": 1, "link": ""}
	if any(r.trang_thai == "Đang gửi" and r.luc >= vua and r.khoa_gui != khoa for r in truoc):
		frappe.throw("Tin xác nhận đang gửi. Chờ một phút rồi xem lại khung chat.", title="Đang gửi")
	if not cint(chac) and any(r.trang_thai == "Chưa rõ" or (r.trang_thai == "Đang gửi" and r.luc < vua) for r in truoc):
		frappe.db.commit()
		return {"ok": 0, "hoi": 1, "link": ""}
	kq = hop_thu.gui_trong_khoa(ht, tin_tu_dong.chu_xac_nhan(d, p, ht, o_link), "Sales", frappe.session.user, khoa)
	if not kq["ok"]:
		frappe.throw(kq["loi"] or "Kênh chưa nhận tin.", title="Chưa gửi được xác nhận")
	ghi_da_xac_nhan(d.name, ht, link)
	frappe.db.commit()
	return {"ok": 1, "link": link}


def dau_tin_tay(ten_don):
	"""Đầu khoá gửi của mọi tin Xác nhận đơn do Sales bấm, để tin tự gửi nhận ra."""
	return "xn:%s:" % ten_don


def giu_luot_xac_nhan(ten_don):
	"""Khoá DÒNG ĐƠN rồi đọc trạng thái mới nhất. Tin tự gửi và nút Gửi xác nhận đều qua đây trước khi gửi, nên
	khách không nhận hai tin dù hàng đợi chậm hay tin đi ở hai kênh đã gộp (Codex #1062). Khoá nhả khi
	gui_trong_khoa ghi dòng Đang gửi. Commit trước để lượt đọc sau khoá không dùng ảnh chụp cũ của giao dịch."""
	frappe.db.commit()
	return frappe.db.get_value(DT, ten_don, ["huy_luc", "phieu_dat", "ma_don", "tam", "xac_nhan_luc"], as_dict=True, for_update=True) or frappe._dict()


def _tin_xac_nhan(ten_don, tay_thoi=False):
	"""Mọi tin Xác nhận đơn đã hoặc có thể đã tới khách của một đơn, tự gửi và Sales bấm, ở mọi hội thoại.
	Dòng Lỗi thì không tính: kênh đã từ chối, chắc chắn chưa tới khách."""
	return [r for k in [["like", dau_tin_tay(ten_don) + "%"]] + ([] if tay_thoi else ["td:xn:%s" % ten_don])
		for r in frappe.get_all(hop_thu.DT_TIN, filters={"khoa_gui": k, "trang_thai": ["in", ["Đang gửi", "Đã gửi", "Chưa rõ"]]},
			fields=["khoa_gui", "trang_thai", "luc", "hoi_thoai"])]


def da_gui_tay(ten_don, x):
	"""Khách đã nhận, hoặc có thể đã nhận, tin Xác nhận đơn: việc nền tới lượt thì thôi."""
	return bool(x.get("xac_nhan_luc") or _tin_xac_nhan(ten_don, tay_thoi=True))


def ghi_da_xac_nhan(ten_don, ht, link):
	"""Sau khi tin Xác nhận đơn đã tới kênh: ghi giờ gửi; có link thì như đã bấm Gửi QR."""
	frappe.db.set_value(DT, ten_don, dict({"xac_nhan_luc": now_datetime()}, **({"link_tt": link} if link else {})))
	if link and frappe.db.get_value(hop_thu.DT_HT, ht, "giai_doan") != "Thanh toán":
		# Cả khách quen đang ở Đã nhận: nhịp kiểm tiền chỉ soát hội thoại ở giai đoạn Thanh toán.
		frappe.db.set_value(hop_thu.DT_HT, ht, "giai_doan", "Thanh toán")


def _tin_tu_gui(d):
	"""Tin Xác nhận đơn có đang tự gửi cho đơn này không (đơn từ chat, tin đang bật). Chat riêng thì máy không tự gửi."""
	from vagabond import tin_tu_dong

	if chat_rieng.chu_cua(d.get("hoi_thoai")) is not None:
		return 0
	try:
		return 1 if d.get("hoi_thoai") and tin_tu_dong.cai()["tin"]["xac_nhan"]["bat"] else 0
	except Exception:
		frappe.log_error(title="Chat tư vấn khách: chưa đọc được cài đặt tin Xác nhận đơn", message=frappe.get_traceback())
		return 0


def _cau_ck(d, p):
	"""Câu báo Sales sau khi lên đơn trả qua link: tin Xác nhận đơn đang bật thì link đi kèm tin đó."""
	return "Tin xác nhận kèm link thanh toán đang gửi khách." if _tin_tu_gui(d) else "Bấm Gửi link thẻ để gửi khách trang trả thẻ." if p.get("thanh_toan") == "the" else "Bấm Gửi QR để gửi khách mã thanh toán."


@frappe.whitelist(methods=["POST"])
def gui_qr(ma=None, khoa_gui=None, ht=None):
	"""Gửi khách link trang mã QR của đúng đơn (mã do Pancake cấp, khớp tiền tự động).
	Không bao giờ gửi số tài khoản. ht: kênh Sales đang trả lời (v1060), chỉ nhận kênh của cùng khách với đơn."""
	hop_thu._kiem()
	d = frappe.get_doc(DT, ma)
	if d.trang_thai != "Đã lên đơn" or not d.ma_don:
		frappe.throw("Đơn chưa lên. Bấm Tạo đơn trước.")
	if d.get("tam"):
		frappe.throw("Đơn %s đang giữ tạm. Bấm Xác nhận đơn trước." % d.ma_don, title="Đơn đang tạm")
	if not d.get("hoi_thoai"):
		frappe.throw("Đơn này lên ngoài chat. Mở đơn ở màn Đơn hàng Madeleine, bấm Mã QR, link để gửi khách.")
	from vagabond import gop_kenh

	ht = gop_kenh.ht_gui(d, ht)
	chat_rieng.kiem(ht)
	p = json.loads(d.du_lieu or "{}")
	if p.get("don_web"):
		return _gui_bien_nhan(d, p, khoa_gui, ht)
	if co_link_the(d) and p.get("thanh_toan") == "the":
		return _gui_link_the(d, p, khoa_gui, ht)
	if d.get("huy_luc"):
		frappe.throw("Đơn %s đã huỷ trong sổ đơn. Không gửi mã QR cho đơn đã huỷ." % d.ma_don, title="Đơn đã huỷ")
	if p.get("thanh_toan") != "chuyen_khoan":
		frappe.throw("Đơn này chọn %s, không gửi mã QR." % dict((a, b) for a, b, _ in t.THANH_TOAN).get(p.get("thanh_toan"), "cách khác"))
	yc, link = link_thanh_toan(d, p)
	from vagabond import tin_tu_dong, trang_don

	chu = tin_tu_dong.soan("qr", ht, {"[Mã đơn]": d.ma_don, "[Số tiền]": tin_tu_dong.T.so_tien(yc.so_tien),
		"[Link QR]": link, "[Hạn link]": trang_don.CHU_HAN})
	kq = hop_thu.gui_trong_khoa(ht, chu, "Sales", frappe.session.user,
		str(khoa_gui or ("qr:%s:%s" % (d.name, yc.name)))[:60])
	if not kq["ok"]:
		frappe.throw(kq["loi"] or "Kênh chưa nhận tin.", title="Chưa gửi được mã QR")
	frappe.db.set_value(DT, d.name, "link_tt", link)
	frappe.db.set_value(hop_thu.DT_HT, ht, "giai_doan", "Thanh toán")
	frappe.db.commit()
	return {"ok": 1, "link": link, "so_tien": int(yc.so_tien or 0), "lech": int(d.tong or 0) - int(yc.so_tien or 0)}
