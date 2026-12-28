# -*- coding: utf-8 -*-
"""Nút Khách chờ tiếp theo của Chat tư vấn khách (anh Việt duyệt 25/12/2026, v1060): trả lời xong một khách, bấm một
cái là sang khách chờ lâu nhất. Chỉ tính khách trả lời được ngay trong hệ thống: kênh đã bật gửi và còn giờ nhắn."""


# ------------------------------------------------------------- phép thuần

def chon(ds, nhom):
	"""THUẦN: khách kế tiếp. ds: dict ht, khach (rỗng khi chưa nối hồ sơ), tu (tin đầu tiên chưa được trả lời), mọi kênh của
	một khách tính là một. nhom: các hội thoại của khách đang mở. Khách đang mở đã trả lời thì sang người chờ lâu nhất;
	chưa trả lời mà vẫn bấm thì sang người đứng ngay sau, hết hàng thì vòng lại đầu. Trả (ht hoặc None)."""
	theo = {}
	for x in ds:
		khoa = x.get("khach") or x["ht"]
		if khoa not in theo or (str(x["tu"]), x["ht"]) < theo[khoa]:
			theo[khoa] = (str(x["tu"]), x["ht"])
	nhom = set(nhom)
	minh = {x.get("khach") or x["ht"] for x in ds if x["ht"] in nhom}
	moc = [v for k, v in theo.items() if k in minh]
	khac = sorted(v for k, v in theo.items() if k not in minh)
	if not khac:
		return None
	return next((v[1] for v in khac if moc and v > min(moc)), khac[0][1])


# ------------------------------------------------------------- phần chạm Frappe

import frappe
from frappe.utils import now_datetime


def _loc(c, bay_gio, chi=None):
	"""(where, tham số) của khách đang chờ, dựng trên cùng bộ lọc Chưa trả lời của danh sách. chi: chỉ xét các hội thoại này
	(ca kiểm trên bench)."""
	from vagabond import chat_rieng, hop_thu_khach as H

	kenh = [k for k in H.t.KENH if H.gui_bat(c, k)]
	if not kenh:
		return None, []
	w, p = H.t.dk_loc(H.t.TT_CHUA_TRA_LOI, "", 0, "", chat_rieng.nguoi_xem(), H._sql_luc(bay_gio))
	return w + " and h.kenh in %s" + (" and h.name in %s" if chi else ""), list(p) + [tuple(kenh)] + ([tuple(chi)] if chi else [])


def _gop():
	from vagabond.khach_hang import ds_khach_gop

	return tuple(ds_khach_gop())


def dem_khac(c, bay_gio, cac_ht, chi=None):
	"""Số khách KHÁC đang chờ, cho nhãn trên nút."""
	from vagabond import hop_thu_khach as H

	w, p = _loc(c, bay_gio, chi)
	if not w:
		return 0
	return H._dem_khach(w + " and h.name not in %s", list(p) + [tuple(cac_ht)], _gop())


def _ds(c, bay_gio, chi=None):
	from vagabond import hop_thu_khach as H

	w, p = _loc(c, bay_gio, chi)
	if not w:
		return []
	gop = set(_gop())
	ds = frappe.db.sql("""select h.name ht, h.khach, ifnull((select min(m.luc) from `tab%(tin)s` m where m.hoi_thoai = h.name and m.chieu = 'Vào'
			and m.luc > ifnull((select max(r.luc) from `tab%(tin)s` r where r.hoi_thoai = h.name and r.chieu = 'Ra'
				and r.trang_thai in ('Đã gửi', 'Đang gửi')), '2000-01-01')), h.khach_nhan_cuoi) tu
		from `tab%(ht)s` h where """ % {"tin": H.DT_TIN, "ht": H.DT_HT} + w, tuple(p), as_dict=True)
	return [dict(x, khach="" if x.khach in gop else x.khach) for x in ds]


@frappe.whitelist()
def tiep(ht=None):
	"""Hội thoại của khách chờ kế tiếp, None khi không còn ai."""
	from vagabond import gop_kenh, hop_thu_khach as H

	H._kiem(ht)
	return {"ht": chon(_ds(H.cd(), now_datetime()), gop_kenh.nhom_cua(ht))}
