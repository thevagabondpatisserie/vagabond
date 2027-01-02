# -*- coding: utf-8 -*-
"""v1159: máy báo Sales trong ca khi đơn sắp tới giờ mà chưa ai nhận giao, chưa gắn điểm lấy.

Anh Việt 28/12/2026 16:36 hỏi "Máy có giúp được gì trong phần này triệt để thêm không?" sau khi Sales xin mọi đơn trong
ngày, kể cả đơn chờ trả tiền, nằm ở ô Cần phân công "để không bị miss đơn".

  - Danh sách đơn lấy đúng từ màn Đơn hàng (so_don.danh_sach), nên máy báo và màn luôn cùng một luật.
  - Còn NHAC_PHUT phút tới khung giờ thì báo, gộp mọi đơn trong một thông báo, mỗi đơn một lần; dời giờ thì báo lại.
    Chưa máy nào nhận được (gửi hỏng, không ai để gửi) thì lượt quét sau báo lại.
  - Chỉ thông báo trên điện thoại cho người trong ca, không vào nhóm Zalo. Không ghi tên khách: màn khoá ai cũng đọc được.
  - Chỉ nhắc, không chặn, không tự phân công.

v1162 (anh Việt 28/12/2026 16:59 chọn làm): gần giờ giao mà khách chưa trả tiền thì nhắc Sales gửi lại mã QR. Cùng cách
báo, thông báo riêng, dấu riêng. Hệ thống không tự nhắn khách.
"""

import frappe

from vagabond import chong_nham

NHAC_PHUT = 60
# Quá giờ lâu hơn chừng này thì thôi báo, dòng có thể quên giao trên màn nói tiếp.
QUA_PHUT = 60
# Điện thoại mất mạng thì hãng giữ tin tới giờ hẹn của đơn sớm nhất, ít nhất chừng này phút.
GIU_IT_NHAT = 15
# Khách cần thời gian mở máy chuyển tiền nên nhắc đòi tiền sớm hơn; bằng lúc dòng đỏ hiện trên màn.
NHAC_TRA_PHUT = chong_nham.GAP_PHUT
DUONG = "/quan-ly-don-hang-dat-truoc"
TAG = "chua-phan-cong"
TAG_TRA = "chua-tra-tien"


def chon(rows, o="con_phut", som=NHAC_PHUT):
	"""THUẦN: đơn phải báo. con_phut (chưa ai nhận), con_phut_tra (chưa trả tiền) do so_don chốt."""
	return [r for r in rows or [] if r.get(o) is not None and -QUA_PHUT <= r[o] <= som and (r.get("vdo") or {}).get("name")]


def hen(r):
	"""THUẦN: đơn hẹn lúc nào, để dời giờ thì báo lại."""
	return "%s %s" % (str(r.get("ngay") or "")[:10], r.get("gio") or "")


def chu(ds):
	"""THUẦN: (tiêu đề, thân). Tiêu đề iPhone chỉ hiện khoảng 20 chữ nên số đơn đứng đầu."""
	som = min(ds, key=lambda r: r["con_phut"])
	n = som["con_phut"]
	than = "Sớm nhất %s, %s." % (som.get("gio") or "hôm nay", "còn %d phút" % n if n > 0 else "đã tới giờ")
	tra = sum(1 for r in ds if r.get("tt") == "cho_tt")
	if tra:
		than += " %d đơn khách chưa trả tiền." % tra
	return "%d đơn chưa phân công" % len(ds), than + " Bấm để mở Đơn hàng Madeleine."


def chu_tra(ds):
	"""THUẦN: (tiêu đề, thân) của tin nhắc gửi lại mã QR."""
	som = min(ds, key=lambda r: r["con_phut_tra"])
	n = som["con_phut_tra"]
	return "%d đơn chưa trả tiền" % len(ds), "Giao sớm nhất %s, %s. Mở ô Chờ trả tiền, gửi lại mã QR cho khách." % (
		som.get("gio") or "hôm nay", "còn %d phút" % n if n > 0 else "đã tới giờ")


# Hai việc nhắc: ô phút, nhắc sớm bao nhiêu phút, dấu trên vận đơn, chữ, tag.
VIEC = {
	"gan": ("con_phut", NHAC_PHUT, "nhac", chu, TAG),
	"tra": ("con_phut_tra", NHAC_TRA_PHUT, "nhac_tra", chu_tra, TAG_TRA),
}


def _con_viec(d, viec):
	"""THUẦN: đọc lại sau khoá, vận đơn này còn việc phải nhắc không."""
	if viec == "tra":
		# Tiền về thì số phải thu về 0 ngay dưới cùng khoá này (van_don.cap_nhat_thu), nên đọc ở đây là số mới nhất.
		return not d.diem_pickup and d.trang_thai in ("Chờ giao", "Đang giao") and float(d.tien_thu_ho or 0) > 0
	return not (d.shipper or d.booking_id or d.diem_pickup) and d.trang_thai == "Chờ giao"


def _giu(ds, viec):
	"""Khoá vận đơn, bỏ đơn vừa xong việc hoặc đã báo, ghi đã báo TRƯỚC khi gửi. Trả các đơn còn phải báo."""
	theo = {r["vdo"]["name"]: r for r in ds}
	ra = []
	for d in frappe.db.sql("""select name, ban_chup, shipper, booking_id, diem_pickup, trang_thai, tien_thu_ho from `tabVan Don`
		where name in %(ten)s order by name for update""", {"ten": tuple(theo)}, as_dict=True):
		r = theo[d.name]
		if not _con_viec(d, viec) or not chong_nham.can_nhac(d.ban_chup, hen(r), VIEC[viec][2]):
			continue
		frappe.db.set_value("Van Don", d.name, "ban_chup", chong_nham.ghi_nhac(d.ban_chup, hen(r), VIEC[viec][2]), update_modified=False)
		ra.append(r)
	return ra


def _nha(ds, viec):
	"""Không máy nào nhận được tin: khoá lại, đọc lại rồi bỏ đúng dấu của lượt này để lượt quét sau báo lại."""
	theo = {r["vdo"]["name"]: r for r in ds}
	for d in frappe.db.sql("select name, ban_chup from `tabVan Don` where name in %(ten)s order by name for update", {"ten": tuple(theo)}, as_dict=True):
		moi = chong_nham.bo_nhac(d.ban_chup, hen(theo[d.name]), VIEC[viec][2])
		if moi != (d.ban_chup or ""):
			frappe.db.set_value("Van Don", d.name, "ban_chup", moi, update_modified=False)


def nhac(rows, chot=None, viec="gan"):
	"""Báo một lượt từ các dòng của màn Đơn hàng. Trả số đơn vừa báo tới ít nhất một máy.

	chot: việc làm ngay sau khi ghi dấu, trước khi gửi (lịch chạy truyền commit để nhả khoá vận đơn, Sales không phải
	chờ mạng của hãng điện thoại mới lưu được phân công)."""
	from vagabond import chuong_chat, thong_bao

	o, som, _dau, chu_cua, tag = VIEC[viec]
	ds = chon(rows, o, som)
	nguoi = chuong_chat.chon_nguoi(chuong_chat._sales(), chuong_chat._dang_lam(frappe.utils.now_datetime()), set()) if ds else []
	ds = _giu(ds, viec) if nguoi else []
	if not ds:
		return 0
	if chot:
		chot()
	tieu_de, than = chu_cua(ds)
	giu = max(GIU_IT_NHAT, min(r[o] for r in ds))
	if sum((thong_bao.gui(u, tieu_de, than, DUONG, tag, giu_phut=giu) or {}).get("gui") or 0 for u in nguoi):
		return len(ds)
	_nha(ds, viec)
	return 0


def quet():
	"""Lịch 15 phút một lần, trong giờ bán."""
	from vagabond import chuong_chat, so_don

	if not chuong_chat.GIO_TU <= frappe.utils.now_datetime().hour < chuong_chat.GIO_DEN:
		return 0
	nay = frappe.utils.nowdate()
	rows = so_don.danh_sach(nay, nay)["rows"]
	n = nhac(rows, frappe.db.commit)
	frappe.db.commit()
	# Lượt trên chờ mạng của hãng điện thoại: đọc lại danh sách, đơn vừa trả hay vừa huỷ trong lúc đó thì thôi nhắc.
	n += nhac(so_don.danh_sach(nay, nay)["rows"], frappe.db.commit, "tra")
	frappe.db.commit()
	return n
