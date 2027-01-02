# -*- coding: utf-8 -*-
"""v757 Tin tự động gửi khách trong Chat tư vấn khách: phần chạm hệ thống.

Chữ mẫu, điền ô, xưng hô nằm ở tin_tu_dong_thuan (thuần). Tệp này:
  - đọc cài đặt (ô tin_tu_dong của Vagabond Cai Dat Hop Thu);
  - nối sự kiện: Lên đơn, tiền chuyển khoản về (đơn ERP), Vận đơn gọi xe, tài xế
    Ahamove huỷ, giao xong, tới quầy chờ khách lấy;
  - gửi qua ĐÚNG cửa gửi chung hop_thu_khach.gui_trong_khoa (chặn số tài khoản,
    kênh chưa bật, hết giờ nhắn). Mỗi sự kiện có khoá gửi riêng: chạy lại, bấm hai
    lần hay việc nền chạy hai lượt vẫn chỉ một tin;
  - hết giờ nhắn (Facebook, Instagram, WhatsApp 24 giờ; TikTok 48 giờ; Zalo 7 ngày) hoặc kênh chưa
    bật gửi: KHÔNG gửi, ghi một dòng nội bộ vào hội thoại để Sales gọi khách;
  - nút Mời đánh giá Google (Sales bấm) và chip xưng hô Anh/Chị trên hội thoại.

Tin theo sự kiện gửi trong việc nền (sau khi giao dịch của sự kiện đã ghi), để
Lên đơn, Gọi xe, Giao xong không phải chờ Messenger hay Zalo trả lời, và lỗi
kênh không làm hỏng thao tác chính. Mọi điểm nối bọc try: lỗi chỉ vào Error Log.
"""

import json
import secrets
from datetime import timedelta

import frappe
from frappe.utils import cint, flt, get_datetime, now_datetime

from vagabond import chat_rieng
from vagabond import hop_thu_khach as hop_thu
from vagabond import hop_thu_thuan as t
from vagabond import tin_tu_dong_thuan as T

DT_DON = "Vagabond Don Hop Thu"
XUNG_CHON = ("", "Anh", "Chị")


# ---------------------------------------------------------------- cài đặt

def cai(c=None):
	"""Cài đặt tin tự động (T.doc_cai). Câu hẹn đã sửa trước v757 ở ô cau_hen vẫn
	được dùng tới khi lưu chữ ở mục mới (dữ liệu cũ trên site). Câu hẹn đúng bằng chữ
	mặc định cũ (gọi khách là "mình") thì coi như chưa sửa: dùng chữ mới xưng anh/chị."""
	c = c or hop_thu.cd()
	cu = str(c.get("cau_hen") or "").strip()
	chu_cu = {"hen": cu} if cu and cu != t.CAU_HEN_MAC_DINH else {}
	return T.doc_cai(c.get("tin_tu_dong"), chu_cu)


def ds_cua_hang():
	from vagabond import pickup

	return [{"ma": x["ma"], "ten": x.get("nhan") or x["ma"]} for x in pickup.ds()]


def ten_cua_hang(ma):
	if not ma:
		return ""
	return {x["ma"]: x["ten"] for x in ds_cua_hang()}.get(ma, "")


def cho_man_cai_dat(c):
	"""Mục Tin tự động gửi khách của màn Cài đặt trợ lý."""
	k = cai(c)
	tin = []
	for m in T.MAU:
		x = k["tin"][m[0]]
		tin.append({"ma": m[0], "ten": m[1], "khi_nao": m[2], "kieu": m[3], "bat": x["bat"], "chu": x["chu"],
			"chu_mac_dinh": m[7], "da_sua": x["da_sua"], "o": list(T.o_cua(m[0])), "bat_buoc": list(m[5])})
	lk = k["link_danh_gia"]
	return tin, [{"ma": x["ma"], "ten": x["ten"], "url": lk.get(x["ma"], "")} for x in ds_cua_hang()]


def luu_tu_man(c, tin_moi, link_moi):
	"""Gộp phần màn Cài đặt gửi lên vào ô tin_tu_dong. Lỗi thì ném, không lưu gì."""
	if isinstance(tin_moi, str):
		tin_moi = json.loads(tin_moi or "{}")
	if isinstance(link_moi, str):
		link_moi = json.loads(link_moi or "{}")
	if isinstance(tin_moi, list):
		tin_moi = dict((str(x.get("ma")), x) for x in tin_moi if isinstance(x, dict))
	if isinstance(link_moi, list):
		link_moi = dict((str(x.get("ma")), x.get("url") or "") for x in link_moi if isinstance(x, dict))
	if link_moi is not None:
		hop_le = {x["ma"] for x in ds_cua_hang()}
		la = [k for k, u in link_moi.items() if str(u or "").strip() and k not in hop_le]
		if la:
			frappe.throw("Cửa hàng %s không còn nhận đơn, không khai link đánh giá được." % ", ".join(la))
	moi, loi = T.kiem_luu(cai(c), {"tin": tin_moi or {}, "link_danh_gia": link_moi})
	if loi:
		frappe.throw("<br>".join("- " + x for x in loi), title="Chưa lưu được tin tự động")
	c.tin_tu_dong = moi


@frappe.whitelist(methods=["POST"])
def xem_thu(ma=None, chu=None, xung=None):
	"""Khung "Khách sẽ thấy" của sheet Sửa chữ: điền dữ liệu giả, kèm câu lỗi nếu có."""
	hop_thu._kiem()
	from vagabond import nhac_khach_thuan as N

	nhom, lan = N.tach_ma(ma)
	if nhom:
		# v1219: câu nhắn lại khách hỏi dở, sửa chữ bằng cùng sheet.
		return {"chu": T.dien(chu, N.MAU_THU, str(xung or "chị")), "loi": N.kiem_chu(nhom, lan, chu)}
	if ma not in T.MA:
		frappe.throw("Tin lạ.")
	x = str(xung or "chị")
	return {"chu": T.dien(chu, T.MAU_THU, x if x in ("anh", "chị", "anh/chị", T.GOI_KHI_CHUA_RO) else "chị"), "loi": T.kiem_chu(ma, chu)}


# ---------------------------------------------------------------- xưng hô

def _tin_khach(hts, so=20, tu=None):
	# Chữ của chat riêng là bản mã: máy không đọc để đoán gì, kể cả khi lọt vào danh sách.
	loc = {"hoi_thoai": ["in", list(hts) or ["__khong__"]], "chieu": "Vào", "loai": "Chữ"}
	if tu is not None:
		loc["luc"] = [">=", tu]
	return [x for x in frappe.get_all(hop_thu.DT_TIN, filters=loc, pluck="noi_dung", order_by="luc desc",
		limit_page_length=so) if x and not str(x).startswith(chat_rieng.DAU)]


def _tin_sales(ht, so=20):
	"""v1093: tin người của tiệm gõ cho khách (trên app hay trên Pancake, Facebook), mới trước; không lấy tin máy, trợ lý."""
	return [x for x in frappe.get_all(hop_thu.DT_TIN, filters={"hoi_thoai": ht, "chieu": "Ra", "loai": "Chữ",
		"nguon": ["in", ["Sales", "Trang hoặc Pancake"]], "trang_thai": "Đã gửi"}, pluck="noi_dung", order_by="luc desc",
		limit_page_length=so) if x and not str(x).startswith(chat_rieng.DAU)]


def xung_cua(ht):
	h = frappe.db.get_value(hop_thu.DT_HT, ht, ["xung_ho", "khach", "gioi_tinh_kenh", "ma_khach_kenh", "ten_hien", "ten_kenh_khach"], as_dict=True) or {}
	if hop_thu.P.la_nhom(h.get("ma_khach_kenh")):
		return "anh/chị"  # v1082: nhóm nhiều người, không đoán một cách gọi
	gt = frappe.db.get_value("Customer", h.get("khach"), "gender") if h.get("khach") else None
	return T.xung_ho(h.get("xung_ho"), gt, _tin_khach([ht]), h.get("gioi_tinh_kenh"), _tin_sales(ht),
		(h.get("ten_hien") if h.get("khach") else "") or h.get("ten_kenh_khach"))


@frappe.whitelist(methods=["POST"])
def luu_xung_ho(ht=None, xung=None):
	"""Chip Gọi khách trên hội thoại: Anh, Chị, hoặc "" (máy tự đoán)."""
	hop_thu._kiem(ht)
	x = str(xung or "")
	if x not in XUNG_CHON:
		frappe.throw("Chỉ chọn Anh, Chị hoặc Để máy đoán.")
	if not frappe.db.exists(hop_thu.DT_HT, ht):
		frappe.throw("Không tìm thấy hội thoại.")
	frappe.db.set_value(hop_thu.DT_HT, ht, "xung_ho", x, update_modified=False)
	frappe.db.commit()
	from vagabond import hop_thu_don

	return {"xung_chon": x, "xung": xung_cua(ht), "goi": hop_thu_don.goi_y_ten(ht)}


def soan(ma, ht, gia_tri, k=None):
	"""Chữ gửi khách của tin `ma` cho hội thoại `ht` (đã điền ô và xưng hô)."""
	k = k or cai()
	chu = k["tin"][ma]["chu"]
	if ma == "xac_nhan" and (gia_tri or {}).get(T.O_LINK_TT):
		chu = T.kem_link(chu)
	elif ma == "xac_nhan" and (gia_tri or {}).get(T.O_LINK_DON):
		chu = chu.rstrip() + "\n" + T.DONG_LINK_DON
	return T.dien(chu, gia_tri, xung_cua(ht))


# ---------------------------------------------------------------- gửi theo sự kiện

def _ghi_noi_bo(ht, chu, khoa):
	frappe.get_doc({"doctype": hop_thu.DT_TIN, "hoi_thoai": ht, "chieu": "Nội bộ", "loai": "Chữ", "noi_dung": chu,
		"ma_tin": "noi:" + secrets.token_hex(10), "luc": now_datetime(), "nguon": "Hệ thống",
		"nguoi": "Administrator", "trang_thai": "Đã nhận", "khoa_gui": khoa}).insert(ignore_permissions=True)


def link_kem(ten_don):
	"""v1082 (anh Việt 26/12/2026): link thanh toán đi kèm tin Xác nhận đơn, để Sales khỏi bấm Gửi QR.
	Chưa xin được mã thì trả "": tin vẫn gửi, nút Gửi QR vẫn còn cho Sales."""
	from vagabond import hop_thu_don

	try:
		d = frappe.get_doc(DT_DON, ten_don)
		if d.trang_thai != "Đã lên đơn":
			return ""
		return hop_thu_don.link_tra(d, json.loads(d.du_lieu or "{}"))
	except Exception as e:
		frappe.db.rollback()
		frappe.log_error(title="Tin Xác nhận đơn: chưa có link thanh toán", message="%s\n%s" % (e, frappe.get_traceback()))
		return ""


def o_link(ten_don, link):
	"""v1085: ô link của tin Xác nhận đơn. Còn phải trả thì là link thanh toán; không thì cùng link đó để
	khách xem trạng thái đơn. Hỏng thì tin vẫn gửi, không kèm link."""
	if link:
		return {T.O_LINK_TT: link}
	from vagabond import hop_thu_don

	try:
		d = frappe.get_doc(DT_DON, ten_don)
		return {T.O_LINK_TT: "", T.O_LINK_DON: hop_thu_don.link_theo_doi(d, json.loads(d.du_lieu or "{}"))}
	except Exception:
		frappe.db.rollback()
		frappe.log_error(title="Tin Xác nhận đơn: chưa có link của đơn", message=frappe.get_traceback())
		return {T.O_LINK_TT: ""}


def chu_xac_nhan(d, p, ht, o):
	"""Chữ tin Xác nhận đơn của một đơn đã lên (nút Gửi xác nhận)."""
	gt = T.gia_tri_don(p, d.ma_don, d.tong, ten_cua_hang((p or {}).get("cua_hang")))
	gt.update(o)
	return soan("xac_nhan", ht, gt)


def _con_giao(ma, vd, don, khoa, gia_tri=None):
	"""Vận đơn và đơn còn đáng nhận tin này không, đọc SAU khoá ngay trước lúc gửi (Codex #1121): trong lúc việc nền chờ,
	Sales có thể đã huỷ đơn, chuyển về Tạm, rút phân công, gọi xe khác, đổi hãng, đổi điểm lấy.
	Hãng xe và cửa hàng ghi trong tin phải còn đúng; sai thì thôi, lượt quét sau xếp lại tin đúng. Khoá đơn trước, Vận đơn sau; nhả khi gửi commit."""
	from vagabond import hop_thu_don, tin_giao_web

	frappe.db.commit()  # đọc sau khoá không dùng ảnh chụp cũ của giao dịch
	x = frappe.db.get_value(DT_DON, don, ["tam", "huy_luc", "phieu_dat", "ma_don"], as_dict=True, for_update=True)
	if not x or x.get("tam") or hop_thu_don.da_huy(x, khoa=True):
		return False
	v = frappe.db.get_value("Van Don", vd, ["name", "trang_thai", "kenh", "shipper", "diem_pickup", "booking_id", "pancake_id", "giao_lai"], as_dict=True, for_update=True)
	if not v:
		return False
	if ma != "tai_xe_huy" and khoa_van_don(ma, v)[:60] != khoa:
		return False  # việc xếp từ lượt giao trước (hay chuyến xe trước) chạy muộn
	if ma == "san_sang":
		diem = ten_cua_hang(v.diem_pickup)
		return v.trang_thai == "Chờ khách lấy" and bool(v.diem_pickup) and (not diem or diem == (gia_tri or {}).get("[Cửa hàng]"))
	if ma in ("goi_xe", "dang_giao", "sap_toi"):
		if v.trang_thai != "Đang giao" or v.diem_pickup:
			return False
		if ma != "sap_toi" and tin_giao_web.zalo_da_bao(v, khoa=True):
			return False  # v1141: khách đã nhận link này qua Zalo
		if ma == "goi_xe":
			return (v.kenh or "") == (gia_tri or {}).get("[Hãng xe]")
		return bool(v.shipper) and v.kenh not in T.KENH_HANG_XE
	return True


def gui_su_kien(ma, ht, gia_tri, khoa, don=None, vd=None, don_giao=None):
	"""Việc nền: gửi tin `ma` cho hội thoại `ht`. Trả một chữ ngắn cho ca kiểm:
	tat, khong_ht, nhom, rieng, sonneto, huy, da_co, chan, gui, loi. `vd`, `don_giao`: Vận đơn và đơn chat của tin giao hàng."""
	c = hop_thu.cd()
	k = cai(c)
	if ma not in T.MA or not k["tin"][ma]["bat"]:
		return "tat"
	if not ht or not frappe.db.exists(hop_thu.DT_HT, ht):
		return "khong_ht"
	if hop_thu.P.la_nhom(frappe.db.get_value(hop_thu.DT_HT, ht, "ma_khach_kenh")):
		return "nhom"  # v1082: nhóm chat không nhận tin tự động
	if chat_rieng.chu_cua(ht) is not None:
		return "rieng"  # v1144: máy không tự nhắn từ Zalo riêng của một người
	kenh = frappe.db.get_value(hop_thu.DT_HT, ht, "kenh")
	if kenh == hop_thu.t.FQ.KENH:
		return "form_qc"  # khách điền form quảng cáo, chưa có đường nhắn
	if hop_thu.SO.la(kenh):
		return "sonneto"  # câu tự động soạn cho The Vagabond, không gửi từ Trang Sonneto
	khoa = str(khoa)[:60]
	if don:
		from vagabond import hop_thu_don

		# Đơn có thể vừa bị huỷ trong lúc việc nền chờ tới lượt.
		if hop_thu_don.da_huy(frappe.db.get_value(DT_DON, don, ["huy_luc", "phieu_dat", "ma_don"], as_dict=True) or {}):
			return "huy"
	link = ""
	if don and not frappe.db.exists(hop_thu.DT_TIN, {"hoi_thoai": ht, "khoa_gui": khoa}):
		# Dựng TRƯỚC khi khoá hội thoại: lượt hỏi mã có thể mất vài giây, không giữ khung chat chờ.
		link = link_kem(don)
		gia_tri = dict(gia_tri or {}, **o_link(don, link))
	if don:
		# Hàng đợi chậm thì Sales có thể đã bấm Gửi xác nhận: khoá dòng đơn, đọc lại, đã gửi hay đang gửi thì thôi.
		x = hop_thu_don.giu_luot_xac_nhan(don)
		if hop_thu_don.da_huy(x):
			return "huy"
		if hop_thu_don.da_gui_tay(don, x):
			return "da_co"
	if vd and not _con_giao(ma, vd, don_giao, khoa, gia_tri):
		return "huy"
	# Khoá hội thoại rồi mới đọc khoá gửi: hai lượt việc nền cùng lúc thì lượt sau thấy dòng của lượt trước.
	frappe.db.sql("select name from `tab%s` where name = %%s for update" % hop_thu.DT_HT, ht)
	if frappe.db.exists(hop_thu.DT_TIN, {"hoi_thoai": ht, "khoa_gui": khoa}):
		return "da_co"
	ten = T.mau(ma)[1]
	chu = soan(ma, ht, gia_tri, k)
	h = frappe.db.get_value(hop_thu.DT_HT, ht, "*", as_dict=True)
	chan = hop_thu.kiem_truoc_gui(h, chu, c, now_datetime())
	if chan:
		_ghi_noi_bo(ht, "Chưa gửi tin %s cho khách: %s" % (ten, chan), khoa)
		frappe.db.commit()
		hop_thu.bao_man(ht)
		return "chan"
	try:
		kq = hop_thu.gui_trong_khoa(ht, chu, "Hệ thống", None, khoa)
	except frappe.ValidationError as e:
		frappe.db.rollback()
		_ghi_noi_bo(ht, "Chưa gửi tin %s cho khách: %s" % (ten, str(e)[:300]), khoa)
		frappe.db.commit()
		return "chan"
	if kq.get("ok") and don:
		hop_thu_don.ghi_da_xac_nhan(don, ht, link)
		frappe.db.commit()
	return "gui" if kq.get("ok") else "loi"


def xep(ma, ht, gia_tri, khoa, **them):
	"""Xếp việc nền gửi tin, chỉ khi tin đang bật. Không ném lỗi ra thao tác chính."""
	try:
		if not ht or not cai()["tin"][ma]["bat"]:
			return 0
		frappe.enqueue("vagabond.tin_tu_dong.gui_su_kien", queue="short", enqueue_after_commit=True,
			job_id="tin_td_" + str(khoa)[:60], deduplicate=True, ma=ma, ht=ht, gia_tri=gia_tri, khoa=str(khoa)[:60], **them)
		return 1
	except Exception:
		frappe.log_error(title="Tin tự động gửi khách: chưa xếp được %s" % ma, message=frappe.get_traceback())
		return 0


def sau_len_don(d, p):
	"""Tin Xác nhận đơn: gọi trong hop_thu_don._gan_don, trước commit của lượt Lên đơn."""
	try:
		gt = T.gia_tri_don(p, d.ma_don, d.tong, ten_cua_hang((p or {}).get("cua_hang")))
		return xep("xac_nhan", d.hoi_thoai, gt, "td:xn:%s" % d.name, don=d.name)
	except Exception:
		frappe.log_error(title="Tin tự động gửi khách: Xác nhận đơn", message=frappe.get_traceback())
		return 0


def sau_nhan_tien(so_name, ma):
	"""Tin Đã nhận tiền: gọi trong don_chat_erp._khi_tien_ve (lần đầu tiền về khớp đơn ERP)."""
	try:
		nhap = frappe.db.get_value("Sales Order", so_name, "vgb_cht_nhap")
		d = frappe.db.get_value(DT_DON, nhap, ["name", "hoi_thoai", "du_lieu", "ma_don"], as_dict=True) if nhap else None
		if not d:
			return 0
		p = json.loads(d.du_lieu or "{}")
		tong = flt(frappe.db.get_value("Sales Order", so_name, "rounded_total")) or flt(
			frappe.db.get_value("Sales Order", so_name, "grand_total"))
		gt = T.gia_tri_don(p, ma or d.ma_don, tong, ten_cua_hang(p.get("cua_hang")))
		gt["[Số tiền]"] = T.so_tien(tong)
		return xep("nhan_tien", d.hoi_thoai, gt, "td:nt:%s" % so_name)
	except Exception:
		frappe.log_error(title="Tin tự động gửi khách: Đã nhận tiền", message=frappe.get_traceback())
		return 0


def nhan_tien_don_chat(d, p):
	"""v1082: tin Đã nhận tiền cho đơn chat nằm ở Pancake hay sổ đơn ERP (không có phiếu đặt), xếp đúng lượt
	tiền vừa khớp. Khoá theo đơn và số tiền: chạy lại không gửi trùng, đơn sửa tăng tiền trả thêm vẫn báo.
	Đơn đã qua ngày nhận thì thôi, câu "chuẩn bị bánh đúng hẹn" không còn đúng."""
	try:
		if not d.get("hoi_thoai") or str((p or {}).get("ngay") or "")[:10] < str(frappe.utils.nowdate()):
			return 0
		gt = T.gia_tri_don(p, d.get("ma_don"), d.get("tong"), ten_cua_hang((p or {}).get("cua_hang")))
		gt["[Số tiền]"] = T.so_tien(d.get("tong"))
		return xep("nhan_tien", d.get("hoi_thoai"), gt, "td:nt:%s:%s" % (d.get("name"), int(flt(d.get("tong")))))
	except Exception:
		frappe.log_error(title="Tin tự động gửi khách: Đã nhận tiền", message=frappe.get_traceback())
		return 0


def nhan_tien_ma(ma_don):
	"""Như trên, gọi từ sổ đơn ERP (cua_don._ghi_tien) khi đơn vừa trả đủ."""
	r = frappe.get_all(DT_DON, filters={"don_pancake": str(ma_don), "trang_thai": "Đã lên đơn"},
		fields=["name", "hoi_thoai", "du_lieu", "ma_don", "tong"], limit_page_length=1)
	return nhan_tien_don_chat(r[0], json.loads(r[0].du_lieu or "{}")) if r else 0


def don_cua_van_don(vd):
	"""Bản nháp đơn chat (đã lên đơn) của một Vận đơn: theo mã đơn Pancake, rồi theo mã
	đơn (mã CHT của đơn ERP). Vận đơn không xuất phát từ chat thì None."""
	truong = ["name", "hoi_thoai", "du_lieu", "ma_don"]
	pid = str(vd.get("pancake_id") or "").strip()
	if pid:
		r = frappe.get_all(DT_DON, filters={"don_pancake": pid, "trang_thai": "Đã lên đơn"}, fields=truong,
			order_by="creation desc", limit_page_length=1)
		if r:
			return r[0]
	ma = str(vd.get("ma_don") or "").strip()
	if ma:
		r = frappe.get_all(DT_DON, filters={"ma_don": ma, "trang_thai": "Đã lên đơn"}, fields=truong,
			order_by="creation desc", limit_page_length=1)
		if r:
			return r[0]
	return None


def ma_luot(vd):
	"""Vận đơn kèm lượt giao trong mọi khoá tin gửi khách: hẹn giao lại thì khách nhận tin của lượt mới, tin lượt cũ không tính."""
	n = cint(vd.get("giao_lai"))
	return "%s:L%d" % (vd.get("name"), n) if n else vd.get("name")


def khoa_van_don(ma, vd):
	if ma == "goi_xe":
		return "td:gx:%s:%s" % (ma_luot(vd), str(vd.get("booking_id") or "")[-16:])
	if ma == "tai_xe_huy":
		return "td:th:%s:%s" % (vd.name, get_datetime(vd.get("modified") or now_datetime()).strftime("%y%m%d%H%M%S"))
	return "td:%s:%s" % ({"giao_xong": "gg", "san_sang": "ss", "dang_giao": "dg", "sap_toi": "st"}[ma], ma_luot(vd))


def sau_van_don(vd, ma):
	"""Tin theo Vận đơn: goi_xe (book_xe), tai_xe_huy (Ahamove báo huỷ), giao_xong, san_sang,
	dang_giao (bắt đầu giao), sap_toi (điểm kế tiếp).

	v930: [Link theo dõi] là trang theo dõi của tiệm (delivery.thevagabondpatisserie.com/<mã>),
	đơn gọi xe hãng cũng dùng trang này (trang có nút Xem tài xế của hãng)."""
	try:
		d = don_cua_van_don(vd)
		if not d:
			return 0
		if vd.get("diem_pickup") and ma in ("goi_xe", "dang_giao", "sap_toi"):
			return 0  # xe chở bánh ra quầy, khách tự tới lấy: không báo khách là bánh đang tới nhà
		p = json.loads(d.du_lieu or "{}")
		lk = ""
		if ma in ("goi_xe", "dang_giao", "sap_toi", "giao_xong"):
			try:
				from vagabond import theo_doi_giao

				lk = theo_doi_giao.link_cua(vd)
			except Exception:
				# không tạo được mã thì vẫn gửi tin bằng link hãng xe (nếu có), không bỏ cả tin
				frappe.log_error(title="Link theo dõi giao hàng", message=frappe.get_traceback())
				lk = ""
		gt = {
			"[Mã đơn]": d.ma_don or vd.get("ma_don") or "",
			"[Hãng xe]": vd.get("kenh") or "",
			"[Link theo dõi]": lk or vd.get("tracking_url") or "",
			"[Cửa hàng]": ten_cua_hang(vd.get("diem_pickup")) or ten_cua_hang(p.get("cua_hang")),
			"[Giờ nhận]": str(p.get("khung_gio") or vd.get("tag_gio") or "").strip(),
		}
		if ma in ("goi_xe", "dang_giao", "sap_toi") and not gt["[Link theo dõi]"]:
			return 0
		return xep(ma, d.hoi_thoai, gt, khoa_van_don(ma, vd), vd=vd.name, don_giao=d.name)
	except Exception:
		frappe.log_error(title="Tin tự động gửi khách: Vận đơn %s" % ma, message=frappe.get_traceback())
		return 0


def quet_giao(chi=None):
	"""v1136 (anh Việt 28/12/2026 "đã bật rồi nhưng mà không tự gửi"): mỗi 5 phút soát Vận đơn hôm nay của đơn lên từ
	chat, đơn nào đáng nhận tin theo trạng thái mà chưa có tin thì xếp gửi. Cùng khoá gửi với các nút (khoa_van_don):
	nút đã gửi thì lưới thôi, lưới đã gửi thì nút thôi. `chi`: chỉ soát các Vận đơn này (ca kiểm). Trả số tin vừa xếp."""
	k = cai()["tin"]
	if not any(k[m]["bat"] for m in ("goi_xe", "dang_giao", "san_sang")):
		return 0
	from vagabond import hop_thu_don, tin_giao_web

	bay_gio = now_datetime()
	loc = {"ngay_giao": bay_gio.strftime("%Y-%m-%d"), "trang_thai": ["in", ["Đang giao", "Chờ khách lấy"]], "la_dieu_chuyen": 0}
	if chi is not None:
		loc["name"] = ["in", list(chi)]
	vds = frappe.get_all("Van Don", filters=loc, fields=["name", "ma_don", "pancake_id", "ngay_giao", "trang_thai", "kenh", "shipper", "diem_pickup",
		"booking_id", "tag_gio", "ghi_chu", "ghi_chu_in", "la_dieu_chuyen", "giao_lai"], limit_page_length=0)
	so = 0
	for v in vds:
		try:
			d = don_cua_van_don(v)
			if not d:
				continue
			ma = T.tin_giao_can_gui(v, json.loads(d.du_lieu or "{}").get("khung_gio") or v.get("tag_gio"), bay_gio)
			if not ma or not k[ma]["bat"] or frappe.db.exists(hop_thu.DT_TIN, {"hoi_thoai": d.hoi_thoai, "khoa_gui": khoa_van_don(ma, v)[:60]}):
				continue
			x = frappe.db.get_value(DT_DON, d.name, ["tam", "huy_luc", "phieu_dat", "ma_don"], as_dict=True) or {}
			if x.get("tam") or hop_thu_don.da_huy(x):
				continue
			if ma != "san_sang" and tin_giao_web.zalo_da_bao(v):
				continue
			so += sau_van_don(frappe.get_doc("Van Don", v.name), ma)
		except Exception:
			frappe.log_error(title="Tin tự động gửi khách: soát Vận đơn", message="%s\n%s" % (v.name, frappe.get_traceback()))
	return so


# ---------------------------------------------------------------- mời đánh giá Google

def _hts_cua_khach(ht, khach):
	if not khach:
		return [ht]
	ds = frappe.get_all(hop_thu.DT_HT, filters={"khach": khach, "kenh": ["!=", chat_rieng.RIENG]}, pluck="name", limit_page_length=0)
	return list(set(ds) | {ht})


def danh_gia(ht):
	"""Nút Mời đánh giá Google trên hội thoại: được bấm không, vì sao, có gợi ý không."""
	h = frappe.db.get_value(hop_thu.DT_HT, ht, ["khach", "kenh"], as_dict=True) or {}
	if hop_thu.SO.la(h.get("kenh")):
		return {"duoc": 0, "ly_do": "Link đánh giá Google là của The Vagabond nên không mời khách nhắn qua Sonneto.", "goi_y": 0, "cua_hang": [], "mac_dinh": ""}
	if h.get("kenh") == hop_thu.t.FQ.KENH:
		return {"duoc": 0, "ly_do": "Khách điền form quảng cáo, chưa nhắn tin nên chưa gửi lời mời được.", "goi_y": 0, "cua_hang": [], "mac_dinh": ""}
	hts = _hts_cua_khach(ht, h.get("khach"))
	bay_gio = now_datetime()
	tu = bay_gio - timedelta(days=T.NGAY_KHOA_PHAN_NAN)
	phan_nan = T.co_phan_nan(_tin_khach(hts, 0, tu))
	if not phan_nan:
		nhom = frappe.get_all(hop_thu.DT_TIN, filters={"hoi_thoai": ["in", hts], "luc": [">=", tu],
			"nhom": ["is", "set"]}, pluck="nhom", limit_page_length=0)
		phan_nan = any(("khieu_nai" in (x or "")) or ("hoan_tien" in (x or "")) for x in nhom)
	if not phan_nan:
		phan_nan = _co_van_don_loi(hts, tu)
	truoc = frappe.get_all(hop_thu.DT_TIN, filters={"hoi_thoai": ["in", hts], "khoa_gui": ["like", "dg:%"],
		"trang_thai": ["in", ["Đã gửi", "Chưa rõ", "Đang gửi"]]}, pluck="luc", order_by="luc desc", limit_page_length=1)
	ngay = (bay_gio - get_datetime(truoc[0])).days if truoc and truoc[0] else None
	k = cai()
	ch = [x for x in ds_cua_hang() if k["link_danh_gia"].get(x["ma"])]
	duoc, ly_do = T.quyet_danh_gia(phan_nan, ngay, bool(ch))
	don = frappe.get_all(DT_DON, filters={"hoi_thoai": ht, "trang_thai": "Đã lên đơn"}, pluck="du_lieu",
		order_by="creation desc", limit_page_length=1)
	mac_dinh = ""
	if don:
		try:
			mac_dinh = json.loads(don[0] or "{}").get("cua_hang") or ""
		except ValueError:
			mac_dinh = ""
	return {"duoc": duoc, "ly_do": ly_do, "goi_y": 1 if duoc and T.co_khen(_tin_khach([ht], 5)) else 0,
		"cua_hang": ch, "mac_dinh": mac_dinh if any(x["ma"] == mac_dinh for x in ch) else (ch[0]["ma"] if ch else "")}


def _co_van_don_loi(hts, tu):
	"""Vận đơn của các đơn chat này giao không được trong khoảng xét."""
	don = frappe.get_all(DT_DON, filters={"hoi_thoai": ["in", hts], "trang_thai": "Đã lên đơn"},
		fields=["don_pancake", "ma_don"], limit_page_length=0)
	pid = [x.don_pancake for x in don if x.don_pancake]
	ma = [x.ma_don for x in don if x.ma_don]
	for loc in ({"pancake_id": ["in", pid]} if pid else None, {"ma_don": ["in", ma]} if ma else None):
		if loc and frappe.get_all("Van Don", filters=dict(loc, trang_thai="Không giao được", modified=[">=", tu]),
				pluck="name", limit_page_length=1):
			return True
	return False


@frappe.whitelist(methods=["POST"])
def moi_danh_gia(ht=None, cua_hang=None, khoa_gui=None):
	"""Sales bấm Mời đánh giá Google, chọn cửa hàng: gửi tin mời kèm link đánh giá."""
	hop_thu._kiem(ht)
	if not frappe.db.exists(hop_thu.DT_HT, ht):
		frappe.throw("Không tìm thấy hội thoại.")
	khoa = "dg:" + str(khoa_gui or secrets.token_hex(8))[:50]
	# Bấm lại cùng khoá (mạng chậm): cửa gửi trả dòng đã có, không gửi lần hai, không xét lại 90 ngày.
	if not frappe.db.exists(hop_thu.DT_TIN, {"hoi_thoai": ht, "khoa_gui": khoa}):
		frappe.db.sql("select name from `tab%s` where name = %%s for update" % hop_thu.DT_HT, ht)
		dg = danh_gia(ht)
		if not dg["duoc"]:
			frappe.throw(dg["ly_do"], title="Chưa mời đánh giá được")
	link = cai()["link_danh_gia"].get(str(cua_hang or ""))
	if not link:
		frappe.throw("Cửa hàng này chưa khai link đánh giá Google. Chọn cửa hàng khác.")
	chu = soan("danh_gia", ht, {"[Cửa hàng]": ten_cua_hang(cua_hang), "[Link đánh giá]": link})
	kq = hop_thu.gui_trong_khoa(ht, chu, "Sales", frappe.session.user, khoa)
	if not kq.get("ok"):
		frappe.throw(kq.get("loi") or "Kênh chưa nhận tin.", title="Chưa gửi được lời mời")
	return {"ok": 1}


def cho_hoi_thoai(ht, xung_chon):
	"""Phần thêm của màn Hội thoại (hop_thu_khach.mo): xưng hô và nút Mời đánh giá."""
	try:
		return {"xung_chon": xung_chon or "", "xung": xung_cua(ht), "danh_gia": danh_gia(ht)}
	except Exception:
		frappe.log_error(title="Tin tự động gửi khách: màn Hội thoại", message=frappe.get_traceback())
		return {"xung_chon": xung_chon or "", "xung": "anh/chị",
			"danh_gia": {"duoc": 0, "ly_do": "Chưa đọc được điều kiện mời đánh giá, mở lại hội thoại.", "goi_y": 0,
				"cua_hang": [], "mac_dinh": ""}}
