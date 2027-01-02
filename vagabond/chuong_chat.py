# -*- coding: utf-8 -*-
"""v1059: chuông "Chat khách" cho người có vai Sales (anh Việt 25/12/2026: "Báo cho tất cả bạn nào có vai sales
... làm sao để các bạn không bị loãng thông báo với những loại thông báo khác").

Đo trên site 25/12: mỗi ngày khoảng 470 lượt khách chờ trả lời, báo từng lượt thì ai cũng tắt chuông. Nên:
- khách chờ quá CHO_PHUT phút chưa ai mở đọc hay trả lời mới tính (v1116);
- gộp thành MỘT thông báo "N khách đang chờ trả lời" (cùng tag nên số mới thay số cũ), cách nhau GIAN_PHUT phút;
- rung khi có khách MỚI quá hạn chờ; v1372: chỉ còn khách cũ thì NHAC_LAI_PHUT phút nhắc lại một lần, tới khi có người trả lời;
- ngoài khung giờ thì không rung, sáng ra rung một lần cho mọi khách nhắn ban đêm;
- mỗi người tắt riêng được loại này ở Cài đặt, Thông báo trên điện thoại.
Không ghi tên khách hay nội dung tin lên thông báo: màn khoá ai cũng đọc được.

v1144 Zalo riêng (anh Việt 28/12/2026: "cho chuông luôn em"): một thông báo khác, cùng cách tính, CHỈ gửi tới chủ số Zalo, không xét ca
vì không ai trả lời thay được. Người khác không nhận, thông báo Chat khách chung không đếm chat riêng.
"""

import datetime

CHO_PHUT = 2
GIAN_PHUT = 10
NHAC_LAI_PHUT = 30
GIO_TU, GIO_DEN = 7, 22
CA_TOI_DA_GIO = 16
DUONG = "/chat-tu-van-khach"
TAG = "chat-khach"
TAG_RIENG = "chat-rieng"
VAI = "Sales User"
DANG_LAM = ("Vào ca", "Vào lại")
KHOA_TAT = "vgb_chuong_chat_tat"
KHOA_LAN_CUOI = "vgb_chuong_chat_lan_cuoi"
KHOA_RIENG = "vgb_chuong_rieng_lan_cuoi:"


# ------------------------------------------------------------------ THUẦN

def nen_rung(cho_tu, lan_cuoi, bay_gio, nhac_lai=True):
	"""THUẦN: (có rung không, số khách đang chờ quá hạn, khách chờ lâu nhất bao nhiêu phút).

	cho_tu: thời điểm từng hội thoại bắt đầu chờ. lan_cuoi: lần rung trước (None là chưa rung lần nào).
	nhac_lai: khách cũ vẫn chờ thì NHAC_LAI_PHUT phút rung lại; Zalo riêng không nhắc lại."""
	han = datetime.timedelta(minutes=CHO_PHUT)
	qua = [c for c in cho_tu if c + han <= bay_gio]
	if not qua:
		return False, 0, 0
	lau = int((bay_gio - min(qua)).total_seconds() // 60)
	if not GIO_TU <= bay_gio.hour < GIO_DEN:
		return False, len(qua), lau
	if lan_cuoi:
		if bay_gio - lan_cuoi < datetime.timedelta(minutes=GIAN_PHUT):
			return False, len(qua), lau
		if not any(c + han > lan_cuoi for c in qua) and not (nhac_lai and bay_gio - lan_cuoi >= datetime.timedelta(minutes=NHAC_LAI_PHUT)):
			return False, len(qua), lau
	return True, len(qua), lau


def chu(so, lau, rieng=False):
	"""THUẦN: (tiêu đề, thân) của thông báo."""
	cho = "%d phút" % lau if lau < 60 else "%d giờ" % (lau // 60)
	if rieng:
		return "Zalo riêng", "%d cuộc chat đang chờ trả lời, lâu nhất %s." % (so, cho)
	return "Madeleine", "%d khách đang chờ trả lời, lâu nhất %s." % (so, cho)


def chon_nguoi(sales, dang_lam, tat):
	"""THUẦN: ai nhận. Người đang trong ca; không ai trong ca thì cả vai Sales. Người đã tắt thì không nhận,
	và xét SAU khi chọn ca: người trong ca tự tắt không làm chuông đổ sang người đang nghỉ."""
	trong_ca = [u for u in sales if u in dang_lam]
	return [u for u in (trong_ca or sales) if u not in tat]


def dang_lam_tu(luot):
	"""THUẦN: tập tài khoản đang trong ca, từ [(tài khoản, loại lượt chấm)] cũ trước mới sau."""
	cuoi = {}
	for u, loai in luot:
		if u:
			cuoi[u] = loai
	return {u for u, loai in cuoi.items() if loai in DANG_LAM}


# ------------------------------------------------------------- phần chạm Frappe

import frappe
from frappe.utils import cint, get_datetime, now_datetime


def _cho_tu(bay_gio, chi_ht=None, chu_rieng=None):
	"""Mỗi hội thoại đang chờ trả lời, còn trong giờ được nhắn: lúc tin khách đầu tiên sau lần trả lời cuối VÀO hệ thống.
	chu_rieng: chỉ đếm chat Zalo riêng của đúng người này. Không truyền thì KHÔNG đếm chat riêng: chuông chung rung máy mọi Sales trong ca.
	chi_ht: chỉ xét các hội thoại này (ca kiểm trên bench)."""
	from vagabond import hop_thu_khach as H

	c = H.cd()
	kenh = [k for k in H.O_KENH if (k == H.P.RIENG) == bool(chu_rieng) and H.nhan_bat(c, k)] if cint(c.get("bat")) else []
	if not kenh:
		return []
	loc = (" and h.name in %(chi)s" if chi_ht else "") + (" and h.chu_rieng = %(chu)s" if chu_rieng else "")
	return [get_datetime(r[0]) for r in frappe.db.sql("""select min(m.creation) from `tabVagabond Hoi Thoai` h
		join `tabVagabond Tin Nhan` m on m.hoi_thoai = h.name and m.chieu = 'Vào'
		where """ + H.t.DK_CHUA_DOC + """ and ifnull(h.luu_tru, 0) = 0 and h.kenh in %(kenh)s and h.han_nhan > %(nay)s
			and h.khach_nhan_cuoi > %(tu)s
			and m.luc > ifnull((select max(r.luc) from `tabVagabond Tin Nhan` r where r.hoi_thoai = h.name
				and """ + H.t.DK_TIEM_DAP + """), '2000-01-01')
			""" + loc + " group by h.name", {"kenh": tuple(kenh), "chi": tuple(chi_ht or ()), "chu": chu_rieng, "nay": bay_gio, "tu": bay_gio - datetime.timedelta(hours=24)}) if r[0]]


def _sales(chi=None):
	"""Tài khoản đang mở có vai Sales. chi: chỉ xét các tài khoản này (ca kiểm trên bench)."""
	return [r[0] for r in frappe.db.sql("""select distinct u.name from `tabUser` u
		join `tabHas Role` r on r.parent = u.name and r.parenttype = 'User'
		where u.enabled = 1 and u.user_type = 'System User' and u.name != 'Administrator' and r.role = %(vai)s
			""" + (" and u.name in %(chi)s" if chi else "") + " order by u.name", {"vai": VAI, "chi": tuple(chi or ())})]


def _dang_lam(bay_gio, chi=None):
	return dang_lam_tu(frappe.db.sql("""select nguoi_dung, loai from `tabVagabond Luot Cham`
		where luc > %(tu)s and luc <= %(den)s
			""" + (" and nguoi_dung in %(chi)s" if chi else "") + " order by luc, creation",
		{"tu": bay_gio - datetime.timedelta(hours=CA_TOI_DA_GIO), "den": bay_gio, "chi": tuple(chi or ())}))


def bao_ca(tieu_de, than, duong, tag, tru=""):
	"""Chuông một việc giao hàng cho Sales đang trong ca (không ai trong ca thì cả vai Sales), trừ người vừa bấm. Trả số máy nhận."""
	from vagabond import thong_bao

	return sum((thong_bao.gui(u, tieu_de, than, duong, tag) or {}).get("gui") or 0
		for u in chon_nguoi(_sales(), _dang_lam(now_datetime()), {tru}))


def _da_tat(u):
	return cint(frappe.defaults.get_user_default(KHOA_TAT, u))


def _den_luc(khoa, cho_tu, bay_gio, nhac_lai=True):
	"""(số cuộc chờ, chờ lâu nhất) khi tới lúc rung, None khi chưa. Ghi mốc rung TRƯỚC khi gửi: gửi lỗi thì chờ nhịp sau, không rung dồn."""
	cu = frappe.cache.get_value(khoa)
	rung, so, lau = nen_rung(cho_tu, get_datetime(cu) if cu else None, bay_gio, nhac_lai)
	if not rung:
		return None
	frappe.cache.set_value(khoa, str(bay_gio))
	return so, lau


def quet():
	"""Lịch mỗi phút: chuông chung cho Sales, rồi chuông riêng cho chủ Zalo riêng."""
	bay_gio = now_datetime()
	return _quet_chung(bay_gio) + _quet_rieng(bay_gio)


def _quet_rieng(bay_gio):
	"""Chuông của Zalo riêng: chỉ chủ đang khai ở Kết nối kênh, còn mở được Chat tư vấn khách, chưa tắt công tắc Chat khách."""
	from vagabond import chat_rieng, hop_thu_khach as H, thong_bao

	chu_so = H.cd().get("zcr_chu")
	if not chu_so or not chat_rieng.lam_chu_duoc(chu_so) or _da_tat(chu_so):
		return 0
	r = _den_luc(KHOA_RIENG + chu_so, _cho_tu(bay_gio, chu_rieng=chu_so), bay_gio, nhac_lai=False)
	return (thong_bao.gui(chu_so, *chu(*r, rieng=True), DUONG, TAG_RIENG) or {}).get("gui", 0) if r else 0


def _quet_chung(bay_gio):
	from vagabond import thong_bao

	r = _den_luc(KHOA_LAN_CUOI, _cho_tu(bay_gio), bay_gio)
	if not r:
		return 0
	so, lau = r
	sales = _sales()
	tieu_de, than = chu(so, lau)
	n = 0
	for u in chon_nguoi(sales, _dang_lam(bay_gio), {x for x in sales if _da_tat(x)}):
		n += (thong_bao.gui(u, tieu_de, than, DUONG, TAG) or {}).get("gui", 0)
	return n


def _duoc_nhan():
	"""Người đang đăng nhập có nhận loại thông báo này không: vai Sales, hoặc chủ Zalo riêng chỉ có vai Sales Manager."""
	from vagabond import chat_rieng, hop_thu_khach as H

	return VAI in frappe.get_roles() or chat_rieng.la_chu(H.cd())


@frappe.whitelist()
def cua_toi():
	"""Công tắc Chat khách của chính người đang đăng nhập. la_sales = 0 thì màn không vẽ công tắc."""
	return {"la_sales": 1 if _duoc_nhan() else 0, "bat": 0 if _da_tat(frappe.session.user) else 1,
		"cho_phut": CHO_PHUT, "gian_phut": GIAN_PHUT, "nhac_lai_phut": NHAC_LAI_PHUT, "gio_tu": GIO_TU, "gio_den": GIO_DEN}


@frappe.whitelist(methods=["POST"])
def dat(bat=1):
	"""Tắt, bật chuông Chat khách cho chính mình."""
	if not _duoc_nhan():
		frappe.throw("Thông báo Chat khách chỉ dành cho vai Sales.", frappe.PermissionError)
	frappe.defaults.set_user_default(KHOA_TAT, "0" if cint(bat) else "1", user=frappe.session.user)
	return cua_toi()
