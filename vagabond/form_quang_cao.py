# -*- coding: utf-8 -*-
"""Khách điền form quảng cáo của Facebook, Instagram vào thẳng Madeleine (anh Việt chọn 02/01/2027).

Khách điền form mà không bấm nhắn tin thì trước đây chỉ nằm ở Meta Business Suite, không ai gọi. Máy hỏi Meta 5 phút một lần, mỗi
khách một dòng ở Chưa trả lời, kênh Form quảng cáo. Kênh này KHÔNG nhắn lại được: Meta chỉ cho số điện thoại, nên Sales bấm gọi.

Khách điền form rồi nhắn luôn qua Messenger (tin "Tôi đã điền mẫu" có số điện thoại) thì đã có chat: phiếu form nằm trong chat đó, không
thành dòng thứ hai. Chat cũ còn giờ nhắn thì cũng nối vào chat cũ. Form của Trang Sonneto chưa lấy.

Chỉ ĐỌC Meta. Không gửi gì cho khách, không ghi gì lên Meta.
"""

import json
import re

from vagabond.form_qc_ten import KENH

QUYEN = "leads_retrieval, ads_management, pages_manage_ads, pages_read_engagement, pages_show_list"
NGAY_LUI = 14  # Mỗi lượt đọc lại từng này ngày: lỡ vài lượt, hay bật sau khi chạy quảng cáo, vẫn không mất khách.
CHO_PHUT = 3  # Khách vừa điền thường bấm gửi tin ngay sau đó; chờ tin vào trước để khỏi thành hai dòng.
TRANG_TOI_DA = 40
TRAN_CHU = 3500
TEN_O = {"full_name": "Họ tên", "first_name": "Tên", "last_name": "Họ", "phone_number": "Số điện thoại", "phone": "Số điện thoại", "email": "Email",
	"street_address": "Địa chỉ", "city": "Thành phố", "state": "Tỉnh", "province": "Tỉnh", "company_name": "Công ty", "job_title": "Chức vụ",
	"date_of_birth": "Ngày sinh", "gender": "Giới tính", "zip_code": "Mã bưu chính", "post_code": "Mã bưu chính", "work_email": "Email công việc",
	"work_phone_number": "Số điện thoại công việc"}
O_SO = ("phone_number", "phone", "work_phone_number")


# ------------------------------------------------------------------ THUẦN

def cac_o(lead):
	"""THUẦN: [(mã ô, chữ khách điền)], bỏ ô trống, giữ thứ tự của form."""
	ra = []
	for o in lead.get("field_data") or []:
		if not isinstance(o, dict):
			continue
		v = o.get("values")
		chu = ", ".join(str(x).strip() for x in (v if isinstance(v, list) else [v]) if x is not None and str(x).strip())
		if chu:
			ra.append((str(o.get("name") or "").strip(), chu))
	return ra


def ten_o(ma):
	"""THUẦN: câu hỏi tự đặt thì Meta trả tên ô nối bằng gạch dưới, đổi lại thành câu."""
	if ma in TEN_O:
		return TEN_O[ma]
	chu = re.sub(r"\s+", " ", str(ma or "").replace("_", " ")).strip(" :")
	return chu[:1].upper() + chu[1:] if chu else "Câu trả lời"


def doc_lead(lead, ten_form, tim_sdt):
	"""THUẦN: một lượt điền form -> {ma, luc_ms, ten, sdt, chu}. None: không có gì để gọi, hay là lượt điền thử của Meta."""
	from vagabond.doi_chieu_tin import ms

	o = cac_o(lead)
	luc = ms(lead.get("created_time"))
	if not lead.get("id") or not luc or not o or any("<test lead" in v.lower() for _, v in o):
		return None
	d = dict(reversed(o))
	so = next((s for s in (tim_sdt(d.get(k)) for k in O_SO) if s), "")
	ten = d.get("full_name") or " ".join(x for x in (d.get("last_name"), d.get("first_name")) if x)
	dau = 'Khách điền form quảng cáo%s:' % (' "%s"' % str(ten_form).strip() if str(ten_form or "").strip() else "")
	return {"ma": str(lead["id"]), "luc_ms": luc, "ten": ten[:140], "sdt": so,
		"chu": "\n".join([dau] + ["%s%s %s" % (ten_o(k), "" if ten_o(k).endswith("?") else ":", v) for k, v in o])[:TRAN_CHU]}


def thanh_tin(x):
	"""THUẦN: gói cho hop_thu_khach.ghi_tin. Cùng một số điền hai form thì về cùng một dòng khách."""
	return {"kenh": KENH, "ma_kenh": "form", "ma_khach": x["sdt"] or x["ma"], "ma_tin": x["ma"], "chieu": "Vào", "luc_ms": x["luc_ms"],
		"noi_dung": x["chu"], "loai": "Chữ", "tep": "", "ten": x["ten"]}


# ------------------------------------------------------------- phần chạm Frappe

import frappe
from frappe.utils import add_to_date, cint, get_datetime, now_datetime

KHOA_TT = "vgb_form_qc_tt"


def _hk():
	from vagabond import hop_thu_khach

	return hop_thu_khach


def _ghi_tt(ok, chu=""):
	try:
		frappe.cache().set_value(KHOA_TT, {"luc": str(now_datetime())[:19], "ok": 1 if ok else 0, "chu": chu}, expires_in_sec=7 * 86400)
	except Exception:
		# Dòng tình trạng chỉ để xem, hỏng thì việc lấy khách vẫn chạy.
		pass


def tinh_trang():
	"""Lần hỏi Meta gần nhất, cho mục Kết nối kênh."""
	try:
		return frappe.cache().get_value(KHOA_TT) or {}
	except Exception:
		return {}


def _moi_trang(H, duong, params):
	"""Mọi trang của một danh sách trên Meta. Chưa đọc hết mà quá nhiều trang thì báo, không lặng lẽ bỏ phần sau."""
	ra, sau = [], ""
	for _ in range(TRANG_TOI_DA):
		j = H._graph_trang("GET", duong, kenh="facebook", params=dict(params, **({"after": sau} if sau else {})))
		ra += [x for x in j.get("data") or [] if isinstance(x, dict)]
		pg = j.get("paging") or {}
		sau = (pg.get("cursors") or {}).get("after") or ""
		if not sau or not pg.get("next"):
			return ra
	from vagabond import loi_gian

	loi_gian.ghi("form_quang_cao: danh sách của Meta quá dài, chưa đọc hết", "%s: đã đọc %d dòng." % (duong, len(ra)), fr=frappe)
	return ra


def _mot_nguoi(ds):
	"""Các chat mang cùng một số có chắc là của một người không: chỉ một chat, hay đã chung một hồ sơ khách."""
	return len(ds) == 1 or bool(ds and ds[0].khach and len({h.khach for h in ds}) == 1)


def _da_nhan_tin(H, so, luc):
	"""Chat mà khách gửi chính số này từ lúc điền form trở đi: khách điền xong bấm nhắn tin, Sales đã thấy khách."""
	for h in _chat_cung_so(H, so):
		for x in frappe.get_all(H.DT_TIN, filters={"hoi_thoai": h.name, "chieu": "Vào", "ma_tin": ["not like", KENH + ":%"], "luc": [">=", add_to_date(luc, minutes=-1)]},
				fields=["noi_dung"], order_by="luc asc", limit_page_length=50):
			if H.t.tim_sdt(x.noi_dung) == so:
				return h.name
	return ""


def _chat_cung_so(H, so):
	"""Chat kênh khác đang mang số này, mới nhất trước. Chat riêng của một người, nhóm chat, chat Sonneto thì không đụng tới,
	chat Sales đã bấm Không phải hay Bỏ nối cũng vậy: số đó chưa chắc của người đang chat.
	Một số nằm ở hai chat chưa chung hồ sơ thì chưa biết của ai: không trả chat nào, xét trên MỌI chat chứ không chỉ chat còn giờ nhắn
	hay vừa nhắn số (Codex #1502). Dòng Form quảng cáo đứng riêng, khách vẫn có người gọi."""
	if not so:
		return []
	ds = frappe.get_all(H.DT_HT, filters={"sdt": so, "kenh": ["not in", (KENH, H.P.RIENG) + H.SO.KENH], "khong_nhan": 0, "khong_tu_noi": 0},
		fields=["name", "kenh", "ma_khach_kenh", "khach_nhan_cuoi", "so_chua_doc", "tin_cuoi_luc", "khach"], order_by="tin_cuoi_luc desc", limit_page_length=10)
	ds = [h for h in ds if not H.P.la_nhom(h.ma_khach_kenh)]
	return ds if _mot_nguoi(ds) else []


def _ghi_dong(H, ht, ma_tin, luc, chu, chieu="Vào"):
	"""Phiếu form nằm thẳng trong chat đang có. Không dời giờ nhắn của kênh: điền form không mở thêm 24 giờ của Facebook."""
	frappe.get_doc({"doctype": H.DT_TIN, "hoi_thoai": ht, "chieu": chieu, "loai": "Chữ", "noi_dung": chu, "ma_tin": ma_tin, "luc": luc,
		"nguon": "Khách" if chieu == "Vào" else "Hệ thống", "trang_thai": "Đã nhận"}).insert(ignore_permissions=True)


def ghi(x):
	"""Ghi một lượt điền form. Trả "moi" (dòng khách mới hay lượt điền mới), "chat_cu" (nối vào chat đang có), "" (đã ghi rồi, kênh đang tắt)."""
	H = _hk()
	if not H.nhan_bat(H.cd(), KENH):
		return ""
	ma_tin = H.t.khoa_tin(KENH, x["ma"])
	if frappe.db.exists(H.DT_TIN, {"ma_tin": ma_tin}):
		return ""
	luc = H._luc(x["luc_ms"])
	ht = _da_nhan_tin(H, x["sdt"], luc)
	if ht:
		_ghi_dong(H, ht, ma_tin, luc, x["chu"])
		H.bao_man(ht, sau_commit=True)
		return "chat_cu"
	nay = H._giay(now_datetime())
	cu = next((h for h in _chat_cung_so(H, x["sdt"]) if H.t.cua_so(h.kenh, H._giay(h.khach_nhan_cuoi), nay)["mo"]), None)
	if cu:
		_ghi_dong(H, cu.name, ma_tin, luc, x["chu"])
		h = frappe.db.get_value(H.DT_HT, cu.name, ["so_chua_doc", "tin_cuoi_luc"], as_dict=True, for_update=True)
		if not H._tiem_dap_sau(cu.name, luc):
			cap = {"cho_tra_loi": 1, "so_chua_doc": cint(h.so_chua_doc) + 1, "luu_tru": 0, "doc_luc": None, "quay_lai": 0}
			if not h.tin_cuoi_luc or get_datetime(h.tin_cuoi_luc) <= luc:
				cap.update({"tin_cuoi": "Vừa điền form quảng cáo", "tin_cuoi_luc": luc, "tin_cuoi_chieu": "Vào"})
			frappe.db.set_value(H.DT_HT, cu.name, cap)
			H._bao_chuong(cu.name, luc)
		H.bao_man(cu.name, sau_commit=True)
		return "chat_cu"
	tin = H.ghi_tin(thanh_tin(x))
	if not tin:
		return ""
	ht = frappe.db.get_value(H.DT_TIN, tin, "hoi_thoai")
	h = frappe.db.get_value(H.DT_HT, ht, ["khach", "sdt"], as_dict=True)
	if x["sdt"] and not h.khach:
		if h.sdt != x["sdt"]:
			frappe.db.set_value(H.DT_HT, ht, "sdt", x["sdt"])
		# Số khách tự điền cho chính mình, như WhatsApp: đúng một hồ sơ trùng số thì nối, khung chat tự chung với các kênh cũ.
		H.tu_noi_theo_sdt(ht, x["sdt"])
	return "moi"


def don_trung():
	"""Khách điền form xong, một lúc sau mới nhắn qua kênh khác: phiếu form chuyển sang chat đó để Sales đọc câu trả lời ngay chỗ đang
	chat, dòng Form quảng cáo rời Chưa trả lời và ghi khách đang ở kênh nào. Cả khách Sales đã liên hệ rồi. Không dời giờ nhắn của kênh kia."""
	H, n = _hk(), 0
	for h in frappe.get_all(H.DT_HT, filters={"kenh": KENH, "khong_tu_noi": 0, "sdt": ["is", "set"], "khach_nhan_cuoi": [">=", add_to_date(now_datetime(), days=-NGAY_LUI)]},
			fields=["name", "sdt", "khach_nhan_cuoi"], limit_page_length=0):
		cua_phieu = {"hoi_thoai": h.name, "chieu": "Vào", "ma_tin": ["like", KENH + ":%"]}
		kia = _da_nhan_tin(H, h.sdt, h.khach_nhan_cuoi) if frappe.db.exists(H.DT_TIN, cua_phieu) else ""
		if not kia:
			continue
		# Khoá rồi mới đọc lại: khách vừa điền thêm form thì để lượt sau xét theo giờ mới.
		if frappe.db.get_value(H.DT_HT, h.name, "khach_nhan_cuoi", for_update=True) != h.khach_nhan_cuoi:
			continue
		for p in frappe.get_all(H.DT_TIN, filters=cua_phieu, pluck="name", limit_page_length=0):
			frappe.db.set_value(H.DT_TIN, p, "hoi_thoai", kia)
		frappe.db.set_value(H.DT_HT, h.name, {"cho_tra_loi": 0, "so_chua_doc": 0, "hua_nhan_lai": 0, "hen_luc": None})
		_ghi_dong(H, h.name, "noi:fqc:%s:%s" % (h.name, str(h.khach_nhan_cuoi)[:19]), now_datetime(),
			"Khách đã nhắn qua %s. Phiếu form đã chuyển sang chat đó, trả lời khách ở đó." % H.t.TEN_KENH[frappe.db.get_value(H.DT_HT, kia, "kenh")], "Nội bộ")
		H.bao_man(h.name, sau_commit=True)
		H.bao_man(kia, sau_commit=True)
		n += 1
	return n


def quet():
	"""Lịch 5 phút một lần. Một lượt điền hỏng không làm mất các lượt khác: lượt sau đọc lại."""
	from vagabond import loi_gian
	from vagabond.lib import giau_khoa

	H = _hk()
	if frappe.flags.get("vagabond_kiem_that") or not H.nhan_bat(H.cd(), KENH):
		return {}
	return chay(H, loi_gian, giau_khoa)


def chay(H, loi_gian, giau_khoa):
	from vagabond.doi_chieu_tin import _ms_site

	# Giờ site đổi ra mốc UTC thật: máy chủ chạy giờ UTC, lấy thẳng .timestamp() thì lệch bảy tiếng và mất bước chờ 3 phút.
	tu, den = _ms_site(H, add_to_date(now_datetime(), days=-NGAY_LUI)) // 1000, _ms_site(H, add_to_date(now_datetime(), minutes=-CHO_PHUT)) // 1000
	dem, hong = {"moi": 0, "chat_cu": 0}, 0
	try:
		ds = []
		for f in _moi_trang(H, "me/leadgen_forms", {"fields": "id,name", "limit": 100}):
			for l in _moi_trang(H, "%s/leads" % f["id"], {"fields": "id,created_time,field_data", "limit": 100,
					"filtering": json.dumps([{"field": "time_created", "operator": "GREATER_THAN", "value": tu}])}):
				x = doc_lead(l, f.get("name"), H.t.tim_sdt)
				if x and x["luc_ms"] / 1000.0 <= den:
					ds.append(x)
	except Exception as e:
		frappe.db.rollback()
		chu = str(e) if isinstance(e, H.LoiGui) else "Chưa đọc được trả lời của Meta."
		_ghi_tt(0, "%s Mã Facebook ở Cài đặt lõi và API cần có quyền %s." % (chu, QUYEN))
		loi_gian.ghi("form_quang_cao: chưa lấy được khách điền form quảng cáo", giau_khoa(frappe.get_traceback()), fr=frappe)
		frappe.db.commit()
		return {"loi": 1}
	# Đọc Meta xong mới mở giao dịch ghi: trong lúc chờ, tin của khách có thể vừa vào.
	frappe.db.commit()
	for x in sorted(ds, key=lambda y: y["luc_ms"]):
		try:
			kq = ghi(x)
			frappe.db.commit()
			if kq:
				dem[kq] += 1
		except Exception:
			frappe.db.rollback()
			hong += 1
			loi_gian.ghi("form_quang_cao: chưa ghi được một khách điền form", giau_khoa(frappe.get_traceback()), fr=frappe)
			frappe.db.commit()
	don_trung()
	_ghi_tt(not hong, "Còn %d khách chưa ghi được, máy thử lại sau 5 phút." % hong if hong else "")
	frappe.db.commit()
	return dict(dem, hong=hong)


@frappe.whitelist(methods=["POST"])
def da_goi(ht=None):
	"""Nút Đã liên hệ: dòng Form quảng cáo rời Chưa trả lời, ghi ai liên hệ lúc nào. Bấm hai lần không ghi hai dòng."""
	H = _hk()
	H._kiem(ht)
	h = frappe.db.get_value(H.DT_HT, ht, ["name", "kenh", "cho_tra_loi", "hua_nhan_lai", "sales", "giai_doan"], as_dict=True, for_update=True) if ht else None
	if not h or h.kenh != KENH:
		frappe.throw("Nút này chỉ dùng cho khách điền form quảng cáo.")
	if not cint(h.cho_tra_loi) and not cint(h.hua_nhan_lai):
		return {"ok": 1}
	cap = {"cho_tra_loi": 0, "so_chua_doc": 0, "hua_nhan_lai": 0, "hen_luc": None}
	if not h.sales:
		cap["sales"] = frappe.session.user
	if h.giai_doan == "Mới hỏi":
		cap["giai_doan"] = "Tư vấn"
	frappe.db.set_value(H.DT_HT, ht, cap)
	frappe.get_doc({"doctype": H.DT_TIN, "hoi_thoai": ht, "chieu": "Nội bộ", "loai": "Chữ", "noi_dung": "Đã liên hệ khách.", "luc": now_datetime(),
		"ma_tin": "noi:goi:" + frappe.generate_hash(length=16), "nguon": "Sales", "nguoi": frappe.session.user, "trang_thai": "Đã nhận"}).insert(ignore_permissions=True)
	frappe.db.commit()
	H.bao_man(ht)
	return {"ok": 1}
