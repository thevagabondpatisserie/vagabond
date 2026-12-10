# -*- coding: utf-8 -*-
"""Gửi ĐƠN THẬT đã thanh toán về Meta để chiến dịch học đúng (anh Việt duyệt 09/12/2026).

Vì sao có tệp này
--------------------------------------------------------------------
Minh Vũ (Marketing) báo 09/12/2026: từ khi mất Trang cũ, chiến dịch "không học
được" vì khách bấm quảng cáo rồi NHẮN TIN để Sales lên đơn, hoặc Sales đặt web
hộ. Meta chỉ thấy đơn web khách tự gửi (sự kiện GuiDon, Purchase của
don_web.py). Mọi đơn chat, đơn quầy chưa bao giờ được báo lại cho Meta.

Kế hoạch anh duyệt: /mnt/project-files/quang-cao-meta/ (bước 2a, 2c).

Cách làm
--------------------------------------------------------------------
- Hoá đơn bán hàng ghi sổ (không phải hoá đơn trả hàng, tổng lớn hơn 0) thì xếp
  MỘT sự kiện Purchase gửi Conversions API, qua đúng Pixel và token đang dùng
  cho đơn web. Không cần Meta xét duyệt app.
- Chỉ gửi SỐ ĐIỆN THOẠI (và email nếu có) đã BĂM SHA-256, quốc gia vn băm.
  Không gửi tên, địa chỉ, món. Meta tự khớp số đó với người đã xem hoặc bấm
  quảng cáo.
- Nguồn: hoá đơn quầy (có vgb_quay) đi "physical_store"; còn lại (đơn Pancake
  không phải đơn web, đơn chat lên thẳng ERP) đi "chat".
- KHÔNG gửi:
  * hoá đơn của đơn web đã có Vagabond Don Web: don_web.py gửi Purchase riêng,
    gửi thêm ở đây là đếm hai lần;
  * đơn sàn (GrabFood, ShopeeFood...): số điện thoại bị sàn che, không phải
    khách của quảng cáo mình;
  * khách bán sỉ (mã BSI- hay nhóm khách sỉ), khách chung (Khách lẻ, Khách vãng lai) và khách
    không có số điện thoại;
  * khách nằm trong Danh sách không quảng cáo của CRM.
- Hai công tắc trong Cài đặt, mặc định TẮT: gửi đơn chat, gửi đơn quầy.
- event_id là "si-<số hoá đơn>": gửi lại hai lần Meta cũng chỉ đếm một. Đã gửi
  thì ghi giờ vào ô ẩn vgb_meta_mua_luc của hoá đơn, không gửi lại.
- Lỗi gửi chỉ ghi Error Log với số hoá đơn và mã HTTP. Không ghi token, không
  ghi số điện thoại. Hook nuốt mọi lỗi: ghi sổ hoá đơn quan trọng hơn đo
  quảng cáo.

Phần THUẦN ở trên, phần chạm Frappe ở dưới dòng `import frappe`.
"""

import re

from vagabond import don_web as M

NGUON_QUAY = "physical_store"
NGUON_CHAT = "chat"
# Chữ trong ô nguồn đơn của hoá đơn quầy cho biết đó là đơn sàn.
RE_SAN = re.compile(r"grab|shopee|baemin|befood|\bbe\b|gojek|xanh ngon", re.I)
# Khách chung của quầy, của Pancake: số điện thoại (nếu có) không phải của người mua.
RE_KHACH_CHUNG = re.compile(r"^\s*kh[aá]ch\s+(l[eẻ]|b[aá]n\s+l[eẻ]|v[aã]ng\s+lai)", re.I)


def chon_nguon(hd):
	"""Hoá đơn này gửi về Meta theo nguồn nào, hay không gửi. THUẦN.

	hd: dict gồm is_return, docstatus, grand_total, customer, vgb_quay, custom_nguon,
	custom_pancake_id, co_don_web (đã có Vagabond Don Web), khach_si (nhóm khách
	sỉ), khach_chung (giỏ dùng chung như Khách lẻ Online), bat_chat, bat_quay.
	Trả (nguon hoặc None, lý do)."""
	if int(hd.get("docstatus") or 0) != 1:
		return None, "chua_ghi_so"
	if int(hd.get("is_return") or 0):
		return None, "tra_hang"
	if float(hd.get("grand_total") or 0) <= 0:
		return None, "khong_tien"
	if hd.get("co_don_web"):
		return None, "don_web_gui_rieng"
	pid = str(hd.get("custom_pancake_id") or "")
	if pid.startswith("BSI-") or hd.get("khach_si"):
		return None, "ban_si"
	if RE_SAN.search(str(hd.get("custom_nguon") or "")):
		return None, "don_san"
	if hd.get("khach_chung") or not str(hd.get("customer") or "").strip() or RE_KHACH_CHUNG.search(str(hd.get("customer") or "")):
		return None, "khach_chung"
	if str(hd.get("vgb_quay") or "").strip():
		return (NGUON_QUAY, "") if hd.get("bat_quay") else (None, "tat_quay")
	return (NGUON_CHAT, "") if hd.get("bat_chat") else (None, "tat_chat")


def event_id(ten_hd):
	"""Mã sự kiện cố định theo hoá đơn: gửi lại Meta tự bỏ bản trùng. THUẦN."""
	return "si-%s" % str(ten_hd or "").strip()


def goi_mua(ten_hd, luc_unix, gia_tri, nguon, sdt, email=None):
	"""Một sự kiện Purchase cho đơn thật. THUẦN. Không có số điện thoại hợp lệ
	thì trả None: gửi sự kiện không có gì để khớp chỉ làm bẩn số của Meta."""
	ph = M.sdt_quoc_te(sdt)
	if not ph:
		return None
	ud = {"ph": [M.bam(ph)], "country": [M.bam("vn")]}
	thu = str(email or "").strip().lower()
	if thu and "@" in thu:
		ud.update(em=[M.bam(thu)])
	return {
		"event_name": "Purchase",
		"event_time": int(luc_unix),
		"event_id": event_id(ten_hd),
		"action_source": nguon,
		"user_data": ud,
		"custom_data": {"value": int(round(float(gia_tri or 0))), "currency": "VND"},
	}


TRUONG_MOI = {
	"Vagabond Settings": [
		{"fieldname": "sec_meta_don_that", "fieldtype": "Section Break", "insert_after": "meta_ads_trang_thai",
			"label": "Gửi đơn thật về Meta"},
		{"fieldname": "meta_don_that_chat", "fieldtype": "Check", "insert_after": "sec_meta_don_that", "default": "0",
			"label": "Gửi đơn chat đã ghi sổ về Meta",
			"description": "Hoá đơn của đơn chat (Pancake, Chat tư vấn khách) ghi sổ xong thì báo Meta một lượt mua, "
				"chỉ kèm số điện thoại khách đã mã hoá. Đơn web đã tự báo, không báo lại."},
		{"fieldname": "meta_don_that_quay", "fieldtype": "Check", "insert_after": "meta_don_that_chat", "default": "0",
			"label": "Gửi đơn quầy của khách có số điện thoại về Meta",
			"description": "Khách xem quảng cáo rồi ghé tiệm: hoá đơn quầy có số điện thoại khách thì báo Meta một lượt mua, "
				"số điện thoại đã mã hoá. Đơn sàn (Grab, Shopee...) không báo."},
	],
	"Sales Invoice": [
		{"fieldname": "vgb_meta_mua_luc", "fieldtype": "Datetime", "insert_after": "remarks",
			"label": "Đã báo Meta lúc", "read_only": 1, "hidden": 1, "no_copy": 1, "allow_on_submit": 1,
			"print_hide": 1, "report_hide": 1},
	],
}


# ------------------------------------------------------------------ phần chạm Frappe
import frappe  # noqa: E402
from frappe.utils import cint, now_datetime  # noqa: E402

DT_DON_WEB = "Vagabond Don Web"
DT_HO_SO = "Vagabond Ho So CRM"


def _co_don_web(doc):
	ma = [str(x).strip() for x in (doc.get("custom_pancake_id"), doc.get("custom_pancake_display_id")) if str(x or "").strip()]
	if frappe.db.exists(DT_DON_WEB, {"sales_invoice": doc.name}):
		return True
	if not ma:
		return False
	return bool(frappe.db.exists(DT_DON_WEB, {"pancake_display_id": ["in", ma]})
		or frappe.db.exists(DT_DON_WEB, {"pancake_id": ["in", ma]}))


def _loai_khach(khach):
	"""Khách sỉ theo nhóm khách (đơn tay của khách sỉ không có mã BSI-, Codex #698),
	giỏ dùng chung theo danh sách của khach_hang. Một nguồn: khach_hang._la_si."""
	from vagabond import khach_hang

	if not khach:
		return {"khach_si": False, "khach_chung": True}
	nhom = frappe.db.get_value("Customer", khach, "customer_group")
	return {"khach_si": bool(khach_hang._la_si(nhom)), "khach_chung": bool(khach_hang.la_khach_gop(khach))}


def _cong_tac():
	from vagabond.lib import cfg_o

	return {"bat_chat": cint(cfg_o("meta_don_that_chat")), "bat_quay": cint(cfg_o("meta_don_that_quay"))}


def khi_ghi_so_hoa_don(doc, method=None):
	"""Hook Sales Invoice on_submit. Nuốt mọi lỗi: không bao giờ chặn ghi sổ."""
	try:
		if getattr(frappe.flags, "vagabond_kiem_that", False):
			return
		ct = _cong_tac()
		if not (ct["bat_chat"] or ct["bat_quay"]):
			return
		if not (M.pixel_id() and _token()):
			return
		hd = {k: doc.get(k) for k in ("docstatus", "is_return", "grand_total", "customer", "vgb_quay",
			"custom_nguon", "custom_pancake_id")}
		hd.update(ct)
		hd["co_don_web"] = _co_don_web(doc)
		hd.update(_loai_khach(doc.get("customer")))
		nguon, _ = chon_nguon(hd)
		if not nguon:
			return
		frappe.enqueue("vagabond.meta_don_that.gui", queue="short", ten_hd=doc.name, nguon=nguon,
			enqueue_after_commit=True)
	except Exception:
		frappe.log_error(title="Meta đơn thật: chưa xếp được", message="Hoá đơn %s" % getattr(doc, "name", ""))


def _sdt_email(khach):
	"""Số điện thoại và email của khách. Khách nằm trong Danh sách không quảng
	cáo thì trả rỗng: không gửi."""
	if not khach:
		return "", ""
	if frappe.db.exists(DT_HO_SO, khach) and cint(frappe.db.get_value(DT_HO_SO, khach, "khong_quang_cao")):
		return "", ""
	c = frappe.db.get_value("Customer", khach, ["mobile_no", "email_id"], as_dict=True) or {}
	sdt = c.get("mobile_no") or ""
	if not sdt and frappe.db.exists(DT_HO_SO, khach):
		sdt = frappe.db.get_value(DT_HO_SO, khach, "sdt") or ""
	return sdt, c.get("email_id") or ""


def _token():
	from vagabond.lib import cfg, key

	return key(cfg(), "meta_capi_token")


def gui_su_kien(su_kien):
	"""POST một lô sự kiện lên Conversions API của Pixel đang dùng. Trả (ok, lỗi đã
	che). Lỗi 4xx (trừ 429) không thử lại."""
	import time

	import requests
	from vagabond.lib import cfg_o

	px, tk = M.pixel_id(), _token()
	if not (px and tk):
		return False, "chưa khai Pixel hoặc token"
	than = {"data": su_kien}
	ma_thu = str(cfg_o("meta_test_event_code") or "").strip()
	if ma_thu:
		than["test_event_code"] = ma_thu
	from vagabond import meta_graph
	phien = meta_graph.chon(cfg_o("meta_graph_phien_ban"))
	url = "https://graph.facebook.com/%s/%s/events" % (phien, px)
	loi = ""
	for cho in (0, 5, 20):
		if cho:
			time.sleep(cho)
		try:
			r = requests.post(url, params={"access_token": tk}, json=than, timeout=10)
		except Exception as e:
			loi = "không nối được (%s)" % type(e).__name__
			continue
		if r.status_code == 200:
			return True, ""
		tb = ""
		try:
			tb = str(((r.json() or {}).get("error") or {}).get("message") or "")[:200]
		except Exception:
			pass
		loi = "HTTP %s %s" % (r.status_code, tb.replace(tk, "***"))
		if 400 <= r.status_code < 500 and r.status_code != 429:
			break
	return False, loi


def gui(ten_hd, nguon):
	"""Gửi một sự kiện Purchase cho hoá đơn. Đọc lại hoá đơn dưới khoá dòng để hai
	lượt chạy cùng lúc không cùng gửi (H8 loại 1); đã có giờ gửi thì thôi."""
	if getattr(frappe.flags, "vagabond_kiem_that", False):
		return
	r = frappe.db.sql("""select name, customer, grand_total, docstatus, vgb_meta_mua_luc
		from `tabSales Invoice` where name=%s for update""", (ten_hd,), as_dict=True)
	if not r or r[0].vgb_meta_mua_luc or cint(r[0].docstatus) != 1:
		return
	sdt, email = _sdt_email(r[0].customer)
	goi = goi_mua(ten_hd, M._unix(now_datetime()), r[0].grand_total, nguon, sdt, email)
	if not goi:
		return
	ok, loi = gui_su_kien([goi])
	if ok:
		frappe.db.set_value("Sales Invoice", ten_hd, "vgb_meta_mua_luc", now_datetime(), update_modified=False)
		frappe.db.commit()
		return
	frappe.db.rollback()
	frappe.log_error(title="Meta đơn thật: chưa gửi được", message="Hoá đơn %s: %s" % (ten_hd, loi))
