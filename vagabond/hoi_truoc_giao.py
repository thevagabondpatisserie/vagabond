# -*- coding: utf-8 -*-
"""Xác nhận trước khi giao: phần chạm hệ thống. Luật nằm ở hoi_truoc_giao_thuan.

  - `quet` (lịch 5 phút): đúng ngày giao, trước khung giờ của đơn 90 phút thì nhắn
    NGƯỜI ĐẶT một link. Đơn từ chat nhắn trong khung chat (tin "Hỏi trước khi
    giao", bật ở Cài đặt trợ lý); đơn khác, hoặc khung chat không nhận được, thì
    tin Zalo theo mẫu (ô mã mẫu ở Cài đặt, trống là không gửi). Zalo từ chối riêng
    số đó, hoặc cả tài khoản Zalo hỏng gần 10 phút, thì gửi WhatsApp. Cả hai đang tắt thì lịch không làm gì.
  - `tra_loi`: khách bấm trên trang theo dõi giao hàng.
  - `da_sap_xep`: Sales đã xử yêu cầu đổi của khách.

Không nhắn thẳng người nhận khi khác người đặt: bánh có thể là quà bất ngờ.
"""

import json
import time
from datetime import timedelta

import frappe
from frappe.rate_limiter import rate_limit
from frappe.utils import cint, get_datetime, now_datetime

from vagabond import hoi_truoc_giao_thuan as H
from vagabond.thanh_toan_web_thuan import CHO_XN

DT = "Van Don"
O_MAU = H.O_MAU
KHONG_KENH = H.KHONG_KENH
CHAT_TU_CHOI = "Khung chat không nhận được tin."
PHUT_CHO_CHAT = 60  # kênh chat từ chối thì chừng này phút sau mới thử lại
GIAY_MOT_LUOT = 200  # lịch chạy tối đa chừng này rồi nhường, đơn còn lại để lượt sau


def _mau():
	from vagabond.lib import cfg

	return str(cfg().get(O_MAU) or "").strip()


def _tin_bat():
	from vagabond import tin_tu_dong

	return bool(tin_tu_dong.cai()["tin"]["hoi_giao"]["bat"])


def _khoa(name):
	"""Khoá dòng Vận đơn rồi đọc bản mới nhất."""
	return frappe.db.get_value(DT, name, "*", as_dict=True, for_update=True)


def _ghi(name, gt):
	frappe.db.set_value(DT, name, gt, update_modified=False)


# ---------------------------------------------------------------- gửi

def _don_chat(vd):
	"""(đơn chat, không được hỏi: đơn tạm, đã huỷ, hoặc khách tự điền mà Sales chưa xác nhận)."""
	from vagabond import hop_thu_don, tin_tu_dong

	d = tin_tu_dong.don_cua_van_don(vd)
	# Đọc thẳng đơn web: đơn form có lúc chưa ghi được vào khung chat (cùng cách tin_giao_web.gui).
	if vd.get("pancake_id") and frappe.db.get_value("Vagabond Don Web", {"pancake_id": vd.get("pancake_id")}, "vgb_cho_xn") == CHO_XN:
		return d, True
	if not d:
		return None, False
	x = frappe.db.get_value(tin_tu_dong.DT_DON, d.name, ["tam", "huy_luc", "phieu_dat", "ma_don"], as_dict=True) or {}
	return d, bool(x.get("tam")) or hop_thu_don.da_huy(x)


def _gui_zalo(vd, so, mau, ma, lan, cho_tu, bay_gio):
	"""("gui" | "cho" | "loi", lý do, kênh khách nhận). "cho" là chắc chắn chưa gửi, lượt sau thử lại."""
	from vagabond import kenh_khach
	from vagabond.lib import cfg

	kq, cau = _thu_zalo(vd, so, mau, ma, lan)
	if kq in ("gui", "loi"):
		return kq, cau, "Zalo"
	# Khách chắc chắn chưa nhận qua Zalo, dù lỗi của riêng số này hay của cả tài khoản (anh Việt 31/12/2026: "gửi Zalo không được thì gửi qua WhatsApp").
	if kq == "cho" and not (H.het_cho_zalo(get_datetime(cho_tu), bay_gio) and kenh_khach.wa_khai(cfg())):
		return "cho", cau, ""
	ok, loi_wa = kenh_khach.gui_du_phong(cfg(), so, "hoi_giao", H.gia_tri_zalo(vd, ma))
	return ("gui", "", "WhatsApp") if ok else ("loi", "%s. WhatsApp: %s" % (cau, loi_wa), "")


def _thu_zalo(vd, so, mau, ma, lan):
	"""(kết quả, lý do):
	  gui      khách đã nhận;
	  tu_choi  Zalo từ chối riêng số này (không dùng Zalo, chặn tin), thử lại cũng vậy;
	  cho      chắc chắn chưa gửi vì lỗi của cả tài khoản, lượt sau có thể được;
	  loi      không rõ đã gửi chưa, không gửi thêm đường nào."""
	from vagabond import tin_tu_dong, zalo, zalo_kich_ban
	from vagabond.lib import cfg
	from vagabond.tin_xac_nhan_don import nen_du_phong

	info = zalo.doc_mau(mau)
	if not info.get("ok"):
		return "cho", "Chưa đọc được mẫu Zalo: %s" % info.get("loi")
	data, thieu = zalo_kich_ban.du_lieu_mau(H.gia_tri_zalo(vd, ma), info.get("tham_so"))
	if thieu:
		return "cho", "Mẫu Zalo đòi tham số máy không có: %s." % ", ".join(thieu)
	try:
		zalo.token(cfg())  # xin khoá trước: gui_mau gom lỗi này vào mã -1, không phân biệt được với mạng đứt giữa chừng
	except Exception as e:
		return "cho", "Chưa lấy được khoá Zalo: %s" % str(e)[:200]
	loi, cau = zalo_kich_ban.y_nghia_loi(zalo.gui_mau(cfg(), so, mau, data, "vgb-hg-%s-%s" % (tin_tu_dong.ma_luot(vd), lan)))
	if loi == 0:
		return "gui", ""
	# Mã -1 là mạng đứt giữa chừng, không biết Zalo đã nhận chưa: không gửi lại, không sang WhatsApp.
	return "loi" if loi == -1 else "tu_choi" if nen_du_phong(loi, zalo_kich_ban.LOI_DUNG_LUOT) else "cho", cau


def _chat_dong(ht, chu):
	"""Lý do khung chat lúc này không nhắn được, "" là nhắn được. Xem TRƯỚC khi gọi gui_su_kien, vì hàm đó ghi dòng nội bộ
	mang khoá gửi: khách nhắn lại, khung chat mở ra thì khoá đã bị chiếm."""
	from vagabond import hop_thu_khach

	h = frappe.db.get_value(hop_thu_khach.DT_HT, ht, "*", as_dict=True) if ht else None
	return hop_thu_khach.kiem_truoc_gui(h, chu, hop_thu_khach.cd(), now_datetime()) if h else "Đơn không còn khung chat."


def _gui_chat(d, vd, link, khoa):
	"""("gui" | "chan" | "loi", lý do). Đọc lại chính dòng tin để biết khách đã nhận chưa:
	  gui   tin Đã gửi;
	  chan  chắc chắn khách CHƯA nhận (khung chat đóng, kênh từ chối): chuyển Zalo hoặc lượt sau thử lại;
	  loi   chưa rõ (Đang gửi, Chưa rõ): không gửi lại, không nhắn thêm qua Zalo."""
	from vagabond import hop_thu_khach, tin_tu_dong

	def dong():
		return frappe.db.get_value(hop_thu_khach.DT_TIN, {"hoi_thoai": d.hoi_thoai, "khoa_gui": khoa},
			["name", "chieu", "trang_thai", "loi", "luc"], as_dict=True)

	def chua_toi(x):
		return x.chieu != "Ra" or x.trang_thai == "Lỗi"

	dong_vi = _chat_dong(d.hoi_thoai, link)
	if dong_vi:
		return "chan", dong_vi
	cu = dong()
	if cu and chua_toi(cu):
		if cu.chieu == "Ra" and now_datetime() - get_datetime(cu.luc) < timedelta(minutes=PHUT_CHO_CHAT):
			return "chan", cu.loi or CHAT_TU_CHOI  # kênh vừa từ chối: chưa thử lại để khung chat không đầy dòng lỗi
		# Nhả khoá để gửi lại được, dòng cũ giữ trong lịch sử (cùng cách gui_trong_khoa làm).
		frappe.db.set_value(hop_thu_khach.DT_TIN, cu.name, "khoa_gui", "", update_modified=False)
	kq = tin_tu_dong.gui_su_kien("hoi_giao", d.hoi_thoai, H.gia_tri_tin(vd, d.ma_don, link), khoa)
	if kq not in ("gui", "loi", "da_co"):
		return "chan", CHAT_TU_CHOI
	x = dong()
	if x and x.chieu == "Ra" and x.trang_thai == "Đã gửi":
		return "gui", ""
	if not x or chua_toi(x):
		return "chan", (x or {}).get("loi") or CHAT_TU_CHOI
	return "loi", "Chưa rõ khách đã nhận tin trong khung chat chưa."


def _kenh_chat(ht):
	"""Tên kênh của khung chat để ghi vào Vận đơn, tra khi khách nói không nhận được tin; Zalo cá nhân hay Zalo của tiệm đều là Zalo."""
	from vagabond import hop_thu_khach

	k = frappe.db.get_value(hop_thu_khach.DT_HT, ht, "kenh") or ""
	return "Zalo" if k.startswith("zalo") else hop_thu_khach.t.TEN_KENH.get(k, "")


def gui(name, bay_gio=None, bat_chat=None, mau=None):
	"""Nhắn hỏi MỘT đơn. Ghi "Đã hỏi" và nhả khoá TRƯỚC khi gọi kênh: hai lượt cùng lúc không nhắn hai tin,
	khách bấm trả lời ngay cũng không bị ghi đè. Trả chữ ngắn cho ca kiểm."""
	from vagabond import theo_doi_giao, theo_doi_giao_thuan, tin_tu_dong
	from vagabond.lib import sdt84

	bat_chat = _tin_bat() if bat_chat is None else bat_chat
	mau = _mau() if mau is None else mau
	frappe.db.commit()  # đọc sau khoá không dùng ảnh chụp cũ của giao dịch
	bay_gio = bay_gio or now_datetime()
	vd = _khoa(name)
	if not vd or not H.can_hoi(vd, bay_gio):
		frappe.db.rollback()
		return "thoi"
	d, huy = _don_chat(vd)
	so = sdt84(vd.get("sdt_dat") or "") if mau else ""  # không dùng vd.sdt: có khi là số người được tặng
	if huy:
		frappe.db.rollback()
		return "huy"
	# Tin đang giao trong khung chat đọc khung giờ của đơn chat trước, có thể khác khung trên Vận đơn.
	if d and H.toi_luot_tin_giao(vd, json.loads(d.get("du_lieu") or "{}").get("khung_gio") or vd.get("tag_gio"), bay_gio):
		frappe.db.rollback()
		return "thoi"
	if not ((bat_chat and d) or so):
		# Không nhắn được thì phải hiện ở Cần gọi khách. Không ghi xn_tt để có kênh là máy hỏi ngay.
		gt = {"xn_tt": "", "xn_dau": H.dau(vd), "xn_loi": KHONG_KENH}
		if any((vd.get(k) or "") != v for k, v in gt.items()):
			_ghi(name, gt)
			frappe.db.commit()
		else:
			frappe.db.rollback()
		return "khong_kenh"
	ma = theo_doi_giao.ma_cua(vd)
	lan, dau, cho_tu = cint(vd.get("xn_so_lan")) + 1, H.dau(vd), H.cho_zalo_tu(vd, bay_gio)
	_ghi(name, {"xn_tt": H.DA_HOI, "xn_dau": dau, "xn_hoi_luc": now_datetime(), "xn_so_lan": lan, "xn_loi": "",
		"xn_luc": None, "xn_noi_dung": "", "xn_ten": "", "xn_sdt": "", "xn_kenh": ""})
	frappe.db.commit()
	kq, ly_do, kenh = "loi", "", ""
	try:
		if bat_chat and d:
			# LUẬT 28/12/2026: link theo dõi giao hàng (không có giá), không phải link đơn hàng.
			ten_kenh = _kenh_chat(d.hoi_thoai)
			kq, ly_do = _gui_chat(d, vd, theo_doi_giao_thuan.link(ma), "td:hg:%s:%s" % (tin_tu_dong.ma_luot(vd), lan))
			kenh = ten_kenh if kq in ("gui", "loi") else ""
		# Kênh chat báo "loi" là không rõ khách đã nhận chưa: không nhắn thêm qua Zalo.
		if so and (kq == "chan" or not (bat_chat and d)):
			kq, ly_do, kenh = _gui_zalo(vd, so, mau, ma, lan, cho_tu, bay_gio)
	except Exception:
		frappe.db.rollback()
		frappe.log_error(title="Hỏi trước khi giao: %s" % name, message=frappe.get_traceback())
		kq, ly_do = "loi", "Máy lỗi khi gửi, không biết khách đã nhận chưa nên không gửi lại."
	if kenh:  # ghi riêng một ô, khách đã kịp trả lời thì câu trả lời giữ nguyên
		_ghi(name, {"xn_kenh": kenh})
		frappe.db.commit()
	if kq == "gui":
		return "gui"
	_chua_nhan(name, dau, lan, kq, ly_do, cho_tu)
	return kq


def _chua_nhan(name, dau, lan, kq, ly_do, cho_tu):
	"""Tin không đi được. Khách đã kịp trả lời thì giữ câu trả lời."""
	x = _khoa(name)
	if x and x.xn_tt == H.DA_HOI and x.xn_dau == dau:
		if kq != "loi":  # chắc chắn khách chưa nhận: để trống cho lượt sau thử lại, app hiện Cần gọi khách
			_ghi(name, {"xn_tt": "", "xn_so_lan": lan - 1, "xn_loi": str(ly_do)[:500], "xn_hoi_luc": cho_tu})
		else:
			_ghi(name, {"xn_tt": H.KHONG_NHAN, "xn_loi": str(ly_do)[:500]})
	frappe.db.commit()


def quet(chi=None, bay_gio=None):
	"""Lịch 5 phút. chi: chỉ xét các Vận đơn này (ca kiểm trên bench)."""
	bat_chat, mau = _tin_bat(), _mau()
	if not bat_chat and not mau:
		return 0
	bay_gio = bay_gio or now_datetime()
	from vagabond.van_don import loc_don_khach

	loc = loc_don_khach({"ngay_giao": bay_gio.date(),
		"trang_thai": ["in", ["Chờ giao", "Đang giao"]]})
	if chi is not None:
		loc["name"] = ["in", list(chi) or ["__khong__"]]
	ds = frappe.get_all(DT, filters=loc, fields=sorted(set(H.O_KEM) | {"name", "creation", "roi_bep_luc", "tracking_url", "booking_id", "shipper", "ghi_chu", "ghi_chu_in"}),
		order_by="ngay_giao asc, tag_gio asc, creation asc", limit_page_length=0)
	n, het = 0, time.monotonic() + GIAY_MOT_LUOT
	for v in ds:
		if not H.can_hoi(v, bay_gio):
			continue
		if time.monotonic() > het:
			break
		try:
			kq = gui(v.name, bay_gio, bat_chat, mau)
		except Exception:
			frappe.db.rollback()
			frappe.log_error(title="Hỏi trước khi giao: quét %s" % v.name, message=frappe.get_traceback())
			continue
		if kq == "gui":
			n += 1
	return n


# ---------------------------------------------------------------- khách trả lời

@frappe.whitelist(allow_guest=True, methods=["POST"])
@rate_limit(key="ma", limit=20, seconds=3600)
def tra_loi(ma=None, viec=None, dau=None, noi_dung=None, ten=None, sdt=None, gio=None, dia_chi=None, khac=None):
	"""Khách bấm trên trang theo dõi. Trả {"trang": dữ liệu trang mới, "loi": câu cho khách nếu chưa ghi}."""
	from vagabond import theo_doi_giao

	ma = str(ma or "")[:20]
	r = theo_doi_giao._tim(ma)
	if not r:
		return {"loi": "Link này không đúng hoặc đã bị đổi.", "trang": {"khong_co": 1}}
	gt, loi = H.kiem_tra_loi(str(viec or ""), noi_dung, ten, sdt, gio, dia_chi, khac)
	if loi:
		return {"loi": loi}
	vd = _khoa(r.name)
	if not vd or not H.duoc_tra_loi(vd, now_datetime()):
		frappe.db.rollback()
		return {"loi": "Đơn hàng đang trên đường giao hoặc đã tới giờ giao nên không thay đổi được nữa. "
			"Quý khách vui lòng giữ liên lạc qua điện thoại.", "trang": theo_doi_giao.du_lieu(ma)}
	if H.dau(vd) != str(dau or ""):
		frappe.db.rollback()
		return {"loi": "Thời gian hoặc địa chỉ giao vừa được cập nhật. Quý khách vui lòng xem lại và xác nhận.",
			"trang": theo_doi_giao.du_lieu(ma)}
	gt = H.giu_xin_doi(vd, gt)
	moi = any((vd.get(k) or "") != v for k, v in gt.items()) or not H.tinh_trang(vd)
	if moi:
		_ghi(vd.name, dict(gt, xn_luc=now_datetime(), xn_dau=H.dau(vd)))
		if gt["xn_tt"] == H.XIN_DOI:
			frappe.enqueue("vagabond.hoi_truoc_giao.bao_sales", queue="short", enqueue_after_commit=True, name=vd.name)
	return {"trang": theo_doi_giao.du_lieu(ma)}


def bao_sales(name):
	"""Khách xin đổi: chuông tới Sales đang trong ca, bấm mở thẳng vận đơn; đơn chat thì thêm dòng nội bộ."""
	from vagabond import chuong_chat, hop_thu_khach, tin_tu_dong

	vd = frappe.db.get_value(DT, name, "*", as_dict=True)
	if not vd or vd.xn_tt != H.XIN_DOI:
		return 0
	try:
		d = tin_tu_dong.don_cua_van_don(vd)
		if d and d.hoi_thoai:
			khoa = "xn:%s:%s" % (name, get_datetime(vd.xn_luc).strftime("%y%m%d%H%M%S"))
			if not frappe.db.exists(hop_thu_khach.DT_TIN, {"hoi_thoai": d.hoi_thoai, "khoa_gui": khoa}):
				tin_tu_dong._ghi_noi_bo(d.hoi_thoai, "%s, đơn %s: %s" % (H.chu_doi(vd.xn_noi_dung), d.ma_don or name, vd.xn_noi_dung), khoa)
				frappe.db.commit()
				hop_thu_khach.bao_man(d.hoi_thoai)
	except Exception:
		frappe.db.rollback()
		frappe.log_error(title="Khách xin đổi giao: dòng nội bộ %s" % name, message=frappe.get_traceback())
	bay_gio = now_datetime()
	if not chuong_chat.GIO_TU <= bay_gio.hour < chuong_chat.GIO_DEN:
		return 0  # khách trả lời ban đêm: bao_dem báo lúc sáng
	tieu_de, than = H.tin_sales(vd)
	return chuong_chat.bao_ca(tieu_de, than, "/bep?vd=" + name, "xn-" + name)


def bao_dem():
	"""Lịch đầu giờ sáng: khách xin đổi ngoài giờ báo chuông mà Sales chưa xử thì báo một lượt."""
	from vagabond import chuong_chat

	n = 0
	for v in frappe.get_all(DT, filters={"xn_tt": H.XIN_DOI, "ngay_giao": [">=", frappe.utils.nowdate()],
			"trang_thai": ["in", ["Chờ giao", "Đang giao"]]}, fields=["name", "xn_luc"], limit_page_length=0):
		g = get_datetime(v.xn_luc).hour if v.xn_luc else 0
		if not chuong_chat.GIO_TU <= g < chuong_chat.GIO_DEN:
			n += bao_sales(v.name)
	return n


@frappe.whitelist(methods=["POST"])
def da_sap_xep(name, luc=None):
	"""Sales đã xử yêu cầu đổi của khách. luc: giờ của yêu cầu đang hiện trên màn; khách vừa gửi yêu cầu
	khác thì chưa ghi, màn đọc lại."""
	from vagabond.van_don import _la_sales

	if not _la_sales():
		frappe.throw("Chỉ Sales bấm được Đã báo lại khách.")
	vd = _khoa(name)
	if not vd or vd.xn_tt != H.XIN_DOI or str(vd.xn_luc or "") != str(luc or ""):
		frappe.db.rollback()
		return {"doi_tiep": 1}
	_ghi(name, {"xn_tt": H.DA_XEP, "xn_dau": H.dau(vd)})
	return {"ok": 1}


def gan(ds):
	"""Gắn dòng xác nhận vào các Vận đơn của một danh sách, bỏ ô thô để gói gửi về máy không phình."""
	for d in ds:
		d["xn"] = H.kem_xn(d)
		for o in H.O_DOC:
			d.pop(o, None)
	return ds
