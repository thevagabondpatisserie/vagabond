# -*- coding: utf-8 -*-
"""Một khách nhắn nhiều kênh thì chung một khung chat (anh Việt 25/12/2026, v1060).

Hội thoại của từng kênh vẫn là một bản ghi riêng (mỗi kênh một giờ nhắn, một mã khách). Các hội thoại đã nối
CÙNG một hồ sơ khách là một nhóm: danh sách ra một dòng, khung chat trộn tin theo giờ, tin nào cũng mang tên kênh,
trả lời đi ra kênh khách vừa nhắn. Tách ra: Bỏ nối ở hội thoại của kênh đó.

Số khách gõ trong chat có thể là số người nhận bánh, nên trùng số thì máy chỉ GỢI Ý, Sales bấm Gộp một lần (anh Việt
chọn 25/12/2026). Đơn đã lên thì số người đặt do Sales xác nhận: máy tự nối (hop_thu_don._gan_don).
"""

TOI_DA = 10


# ------------------------------------------------------------- phép thuần

def dk_mot_dong(where, bang):
	"""THUẦN: mỗi khách một dòng. where (của hop_thu_thuan.dk_loc, bí danh h.) lặp lại cho bí danh g.: giữ hội thoại mới
	nhất TRONG các hội thoại khớp bộ lọc, nên lọc Chưa trả lời hay lọc một kênh không làm mất khách.
	Chat Zalo riêng không gộp với ai: luôn một dòng riêng, chỉ chủ thấy (where đã lọc).
	Tham số theo thứ tự: của where, khách gộp, rồi của where lần nữa."""
	return ("%s and (ifnull(h.khach, '') = '' or h.khach in %%s or h.kenh = 'zalo_rieng' or not exists (select 1 from `tab%s` g where g.khach = h.khach and g.kenh != 'zalo_rieng' and %s"
		" and (g.tin_cuoi_luc > h.tin_cuoi_luc or (g.tin_cuoi_luc = h.tin_cuoi_luc and g.name > h.name))))"
		% (where, bang, where.replace("h.", "g.")))


# Đếm KHÁCH, không đếm hội thoại: số trên chip bằng số dòng của danh sách. Tham số: khách gộp.
DEM = "count(distinct case when ifnull(h.khach, '') = '' or h.khach in %s or h.kenh = 'zalo_rieng' then h.name else h.khach end)"


def chon_tra_loi(ds, ht):
	"""THUẦN: kênh trả lời khi vừa mở là kênh khách nhắn gần nhất, kể cả khi kênh đó chưa bật gửi trong hệ thống (màn dặn
	trả lời trên Pancake): không tự lái câu trả lời sang kênh khách không chờ. Kênh đó đã hết giờ nhắn thì kênh gần nhất
	còn gửi được; khách chưa nhắn kênh nào thì giữ hội thoại đang mở."""
	co = sorted((x for x in ds if x.get("khach_nhan_cuoi")), key=lambda x: str(x["khach_nhan_cuoi"]), reverse=True)
	if not co:
		return ht
	if co[0].get("mo"):
		return co[0]["ht"]
	return next((x["ht"] for x in co if x.get("mo") and x.get("gui_bat")), co[0]["ht"])


# ------------------------------------------------------------- phần chạm Frappe

import frappe
from frappe.utils import cint

from vagabond import chat_rieng


def nhom(ht, khach):
	"""Mọi hội thoại cùng hồ sơ với ht, ht đứng đầu. Chưa nối hồ sơ hay khách lẻ dùng chung thì chỉ một mình nó.
	Chat riêng không gộp với kênh nào, và không kênh nào thấy nó."""
	if not ht or not khach or chat_rieng.chu_cua(ht) is not None:
		return [ht]
	from vagabond import hop_thu_khach as H
	from vagabond.khach_hang import la_khach_gop

	if la_khach_gop(khach):
		return [ht]
	ds = frappe.get_all(H.DT_HT, filters={"khach": khach, "name": ["!=", ht], "kenh": ["!=", chat_rieng.RIENG]}, pluck="name", order_by="tin_cuoi_luc desc",
		limit_page_length=TOI_DA - 1)
	return [ht] + list(ds)


def nhom_cua(ht):
	from vagabond import hop_thu_khach as H

	return nhom(ht, frappe.db.get_value(H.DT_HT, ht, "khach")) if ht else [ht]


def kenh_ds(cac_ht, c, bay_gio):
	"""Các kênh của khung chat, kênh khách nhắn gần nhất trước."""
	from vagabond import hop_thu_khach as H

	ra = []
	for x in frappe.get_all(H.DT_HT, filters={"name": ["in", cac_ht]}, fields=["name", "kenh", "khach_nhan_cuoi"], limit_page_length=TOI_DA):
		cs = H.t.cua_so(x.kenh, H._giay(x.khach_nhan_cuoi), H._giay(bay_gio))
		ra.append({"ht": x.name, "kenh": x.kenh, "ten_kenh": H.t.TEN_KENH[x.kenh], "khach_nhan_cuoi": str(x.khach_nhan_cuoi or ""),
			"mo": cs["mo"], "con": cs["chu"], "gui_bat": 1 if H.gui_bat(c, x.kenh) else 0})
	return sorted(ra, key=lambda x: x["khach_nhan_cuoi"], reverse=True)


def them_vao_dong(ds):
	"""Dòng danh sách: các kênh khác của cùng khách, tổng tin mới. ds: dòng đã cắt trang."""
	from vagabond import hop_thu_khach as H
	from vagabond.khach_hang import la_khach_gop

	khach = sorted({r["khach"] for r in ds if not la_khach_gop(r.get("khach")) and not chat_rieng.la_rieng(r)})
	theo = {}
	if khach:
		for x in frappe.get_all(H.DT_HT, filters={"khach": ["in", khach], "kenh": ["!=", chat_rieng.RIENG]}, fields=["name", "khach", "kenh", "so_chua_doc"],
				order_by="tin_cuoi_luc desc", limit_page_length=0):
			theo.setdefault(x.khach, []).append(x)
	for r in ds:
		cung = [] if chat_rieng.la_rieng(r) else theo.get(r.get("khach")) or []
		r["nhom"] = [x.name for x in cung] or [r["name"]]
		r["kenh_khac"] = sorted({x.kenh for x in cung} - {r["kenh"]})
		if cung:
			r["so_chua_doc"] = sum(cint(x.so_chua_doc) for x in cung)


def _cung_so(h):
	"""Hội thoại khác khách cũng nhắn số này mà chưa nối hồ sơ nào. Không nhắc tới chat riêng của ai."""
	from vagabond import hop_thu_khach as H

	return frappe.get_all(H.DT_HT, filters={"sdt": h["sdt"], "khach": ["is", "not set"], "khong_tu_noi": 0, "name": ["!=", h["name"]], "kenh": ["!=", chat_rieng.RIENG]},
		fields=["name", "kenh"], order_by="tin_cuoi_luc desc", limit_page_length=5)


def goi_y(h):
	"""Đầu khung chat: số khách nhắn trùng hồ sơ có sẵn, hoặc trùng số ở chat kênh khác chưa có hồ sơ. Không có gì thì None."""
	from vagabond import hop_thu_khach as H

	if h.get("khach") or not h.get("sdt") or cint(h.get("khong_tu_noi")):
		return None
	# Màn tải lại mỗi 15 giây: dò hồ sơ theo số phải quét danh sách khách nên nhớ hai phút.
	khoa = "vgb_gop_kenh:" + str(h["sdt"])
	hs = frappe.cache.get_value(khoa)
	if hs is None:
		hs = [{"khach": x.name, "ten": x.customer_name} for x in H.khach_trung_sdt(h["sdt"])]
		frappe.cache.set_value(khoa, hs, expires_in_sec=120)
	cung = [] if hs else _cung_so(h)
	if not hs and not cung:
		return None
	return {"sdt": h["sdt"], "ho_so": hs, "kenh": sorted({H.t.TEN_KENH[x.kenh] for x in cung})}


@frappe.whitelist(methods=["POST"])
def gop(ht=None, khach=None):
	"""Sales bấm Gộp: nối hội thoại vào hồ sơ trùng số. Chưa có hồ sơ thì lập hồ sơ theo số khách nhắn rồi nối luôn các chat
	kênh khác khách cũng nhắn số đó."""
	from vagabond import hop_thu_khach as H

	H._kiem(ht)
	h = frappe.db.get_value(H.DT_HT, ht, ["name", "khach", "sdt", "ten_hien", "khong_tu_noi"], as_dict=True)
	if not h:
		frappe.throw("Không tìm thấy hội thoại.")
	if khach:
		if khach not in [x.name for x in H.khach_trung_sdt(h.sdt)]:
			frappe.throw("Hồ sơ này không còn trùng số khách nhắn. Mở lại hội thoại.")
		return H.noi_khach(ht, khach)
	if h.khach:
		return {"ok": 1}
	if h.sdt:
		# Hai Sales bấm Gộp cùng lúc ở hai kênh của cùng khách: khoá mọi chat cùng số rồi mới đọc, người sau thấy hồ sơ
		# người trước vừa lập, không ra hai hồ sơ một số.
		frappe.db.sql("select name from `tab%s` where sdt = %%s order by name for update" % H.DT_HT, (h.sdt,))
		if frappe.db.get_value(H.DT_HT, h.name, "khach", for_update=True):
			return {"ok": 1}
	cung = _cung_so(h) if h.sdt else []
	if not cung:
		frappe.throw("Không còn chat nào trùng số này. Mở lại hội thoại.")
	from vagabond.nhap_khach import khach_cho_don

	ma = khach_cho_don(h.sdt, h.ten_hien or "", "Chat tư vấn khách")
	if not ma:
		frappe.throw("Chưa lập được hồ sơ theo số %s. Kiểm lại số khách nhắn." % h.sdt)
	for x in [h.name] + [x.name for x in cung]:
		H._gan_khach(x, ma)
	frappe.db.commit()
	return {"ok": 1, "khach": ma}


@frappe.whitelist(methods=["POST"])
def khong_gop(ht=None):
	"""Số khách nhắn không phải số của khách: thôi gợi ý ở hội thoại này. Sales vẫn nối tay được."""
	from vagabond import hop_thu_khach as H

	H._kiem(ht)
	if not frappe.db.exists(H.DT_HT, ht):
		frappe.throw("Không tìm thấy hội thoại.")
	frappe.db.set_value(H.DT_HT, ht, "khong_tu_noi", 1)
	frappe.db.commit()
	return {"ok": 1}


def da_tra_loi(ht, luc):
	"""Sales vừa trả lời ở khung chat chung: các kênh khác của khách thôi mang nhãn Chưa trả lời, trừ kênh khách nhắn sau lúc
	Sales bấm gửi."""
	from vagabond import hop_thu_khach as H

	# Tin đã tới khách: hỏng ở bước dọn nhãn này thì ghi lại, không báo Sales là chưa gửi được.
	try:
		khac = nhom_cua(ht)[1:]
		if khac:
			frappe.db.sql("update `tab%s` set cho_tra_loi = 0 where name in %%s and cho_tra_loi = 1 and khach_nhan_cuoi <= %%s" % H.DT_HT,
				(tuple(khac), luc))
			frappe.db.commit()
	except Exception:
		frappe.log_error(title="Chat tư vấn khách: chưa bỏ nhãn Chưa trả lời ở kênh khác", message=frappe.get_traceback())


def ht_gui(d, ht):
	"""Gửi QR, link thẻ ra kênh Sales đang trả lời, chỉ khi kênh đó là của cùng khách với đơn."""
	if not ht or ht == d.hoi_thoai:
		return d.hoi_thoai
	if ht in nhom_cua(d.hoi_thoai):
		return ht
	if chat_rieng.chu_cua(ht) is None and chat_rieng.chu_cua(d.hoi_thoai) is None:
		return d.hoi_thoai
	# Một bên là chat riêng nên không cùng nhóm, nhưng cùng một hồ sơ khách: gửi ở khung chat người bấm đang mở.
	from vagabond import hop_thu_khach as H
	from vagabond.khach_hang import la_khach_gop

	a, b = (frappe.db.get_value(H.DT_HT, x, "khach") for x in (ht, d.hoi_thoai))
	return ht if a and a == b and not la_khach_gop(a) else d.hoi_thoai
