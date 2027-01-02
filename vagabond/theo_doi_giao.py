# -*- coding: utf-8 -*-
"""v930 Trang theo dõi giao hàng cho khách: delivery.thevagabondpatisserie.com/<mã>.

Phần quyết định nằm ở `theo_doi_giao_thuan` (kiểm thử không cần site). Tệp này
chỉ đọc, ghi Vận đơn và phát trang.

Ba đường vào:
  - Trang khách: hook `page_renderer` (TrangTheoDoi), tên miền delivery /<mã>
    (ten_mien.truoc_request đưa đường khác trên delivery về trang chủ tiệm),
    hoặc đường dự phòng /theo-doi/<mã> trên mọi tên miền.
  - Trang tự làm mới: `trang_thai` (khách vãng lai, có giới hạn lượt gọi).
  - App nội bộ: `lay_link` (Sales chép link gửi khách đơn Pancake), `bat_dau_giao`
    (nhân viên giao hàng bấm khi đã lấy bánh rời tiệm),
    `bao_vi_tri` (màn Vận đơn của nhân viên giao hàng gửi vị trí khi đang chở đơn).

Mã trong link là chuỗi ngẫu nhiên, không phải mã đơn: ai đoán mã đơn cũng không
xem được địa chỉ, ảnh giao của người khác. Vị trí người giao chỉ giữ trong bộ nhớ
đệm 30 phút, không ghi vào cơ sở dữ liệu.
"""

import json
import mimetypes
import secrets

import frappe
from frappe.rate_limiter import rate_limit
from frappe.utils import flt, get_datetime, now_datetime

from vagabond import hoi_truoc_giao_thuan as H
from vagabond import link_chuyen
from vagabond import theo_doi_giao_thuan as T

DT = "Van Don"
KHOA_VI_TRI = "vgb_vi_tri_giao"
GIAY_GIU_VI_TRI = 30 * 60
TRUONG = ["name", "trang_thai", "kenh", "ma_don", "ngay_giao", "gio_giao", "gio_du_kien", "dia_chi",
	"lat", "lng", "roi_bep_luc", "giao_luc", "anh_giao", "tracking_url", "creation", "shipper",
	"ma_theo_doi", "thu_tu", "tag_gio", "booking_id", "la_dieu_chuyen", "diem_pickup", "don_si", "don_event", "cach_nhan"] + list(H.O_DOC)


# ---------------------------------------------------------------- mã và link

def ma_cua(doc):
	"""Mã theo dõi của một Vận đơn, tạo khi chưa có. Ghi thẳng ô, không đụng mốc sửa."""
	ma = doc.get("ma_theo_doi")
	if not T.ma_hop_le(ma) and doc.get("name"):
		# bản Vận đơn trong tay có thể đọc trước khi mã được tạo: đọc lại ô, đừng tạo mã mới
		# đè lên mã đã gửi khách (link cũ sẽ chết)
		ma = frappe.db.get_value(DT, doc.name, "ma_theo_doi", for_update=True)
	if T.ma_hop_le(ma):
		doc.ma_theo_doi = ma
		return ma
	for _ in range(8):
		ma = T.tao_ma(secrets.randbelow)
		if not frappe.db.exists(DT, {"ma_theo_doi": ma}):
			break
	frappe.db.set_value(DT, doc.name, "ma_theo_doi", ma, update_modified=False)
	doc.ma_theo_doi = ma
	return ma


def link_cua(doc):
	"""Link gửi khách. Đơn khách tự lấy, điều chuyển nội bộ thì không có link."""
	if doc.get("la_dieu_chuyen") or doc.get("diem_pickup") or doc.get("kenh") == "Khách tự lấy":
		return ""
	ma = ma_cua(doc)
	# v1085 (anh Việt 27/12/2026): đơn lên từ chat chỉ dùng MỘT link cho mọi việc.
	from vagabond import trang_don

	return trang_don.link_giao_cua(doc) or T.link(ma)


def _kiem_quyen():
	from vagabond.van_don import _kiem_quyen_xem

	_kiem_quyen_xem()


@frappe.whitelist()
def lay_link(name):
	"""Nút "Chép link theo dõi gửi khách" trên Chi tiết vận đơn."""
	_kiem_quyen()
	doc = frappe.get_doc(DT, name)
	from vagabond.van_don import _kiem_don

	_kiem_don(doc)
	u = link_cua(doc)
	if not u:
		frappe.throw("Đơn khách tự lấy hay điều chuyển nội bộ không có link theo dõi giao hàng.")
	return {"link": u}


# ---------------------------------------------------------------- bắt đầu giao

def _bat_dau(doc, toi, luc):
	"""Ghi giờ rời tiệm cho một đơn và gửi tin Đang giao. Trả 1 nếu vừa ghi."""
	if doc.trang_thai not in ("Chờ giao", "Đang giao") or doc.get("roi_bep_luc"):
		return 0
	if doc.get("diem_pickup") or doc.get("kenh") in T.KENH_HANG_XE or doc.get("kenh") == "Khách tự lấy":
		return 0
	if not doc.shipper:
		doc.shipper = toi
		from vagabond.van_don import chup_gan

		chup_gan(doc)
	doc.trang_thai = "Đang giao"
	doc.roi_bep_luc = luc
	doc.flags.ignore_permissions = True
	doc.save()
	link_cua(doc)
	from vagabond import tin_tu_dong

	tin_tu_dong.sau_van_don(doc, "dang_giao")
	return 1


@frappe.whitelist(methods=["POST"])
def bat_dau_giao(name):
	"""Nhân viên giao hàng đã lấy bánh, bắt đầu đi giao một đơn."""
	_kiem_quyen()
	frappe.db.get_value(DT, name, "name", for_update=True)
	doc = frappe.get_doc(DT, name)
	if doc.trang_thai not in ("Chờ giao", "Đang giao"):
		frappe.throw("Đơn đang ở trạng thái %s, không bắt đầu giao được." % doc.trang_thai)
	if doc.shipper and doc.shipper != frappe.session.user:
		from vagabond.van_don import _la_sales

		if not _la_sales():
			frappe.throw("Đơn này đã giao cho người khác.")
	_bat_dau(doc, frappe.session.user, now_datetime())
	return {"name": doc.name, "roi_bep_luc": str(doc.roi_bep_luc or "")}


def bao_diem_ke_tiep(doc):
	"""Sau khi giao xong một đơn: đơn kế tiếp của cùng người giao nhận tin Bánh sắp tới.
	Gọi từ van_don.giao_xong. Không ném lỗi ra thao tác Giao xong."""
	try:
		if not doc.get("shipper") or doc.get("kenh") in T.KENH_HANG_XE:
			return 0
		ds = _dang_cho(doc.shipper)
		for d in ds:
			if T.la_diem_ke_tiep(d.name, ds):
				from vagabond import tin_tu_dong

				return tin_tu_dong.sau_van_don(frappe.get_doc(DT, d.name), "sap_toi")
		return 0
	except Exception:
		frappe.log_error(title="Theo dõi giao hàng: tin Bánh sắp tới", message=frappe.get_traceback())
		return 0


# ---------------------------------------------------------------- vị trí

def _dang_cho(user):
	return frappe.get_all(DT, filters={"shipper": user, "trang_thai": "Đang giao", "roi_bep_luc": ["is", "set"]},
		fields=["name", "thu_tu", "ngay_giao"], limit_page_length=0)


def _khoa_vi_tri(user):
	return "%s:%s" % (KHOA_VI_TRI, user)


@frappe.whitelist(methods=["POST"])
def bao_vi_tri(lat, lng):
	"""Màn Vận đơn của nhân viên giao hàng gửi vị trí, mỗi phút một lần khi đang chở đơn.
	Không chở đơn nào thì bỏ, không lưu (đi về nhà sau ca thì không ai thấy)."""
	_kiem_quyen()
	la, ln = flt(lat), flt(lng)
	if not (-90 <= la <= 90 and -180 <= ln <= 180) or (not la and not ln):
		return {"luu": 0}
	toi = frappe.session.user
	if not _dang_cho(toi):
		frappe.cache().delete_value(_khoa_vi_tri(toi))
		return {"luu": 0}
	# Codex #917: khoá riêng từng người có hạn thật 30 phút, điện thoại tắt giữa chừng thì tự xoá.
	frappe.cache().set_value(_khoa_vi_tri(toi), json.dumps({"lat": la, "lng": ln, "luc": str(now_datetime())}),
		expires_in_sec=GIAY_GIU_VI_TRI)
	return {"luu": 1}


def _vi_tri(user):
	try:
		v = frappe.cache().get_value(_khoa_vi_tri(user))
		d = json.loads(v) if isinstance(v, (str, bytes)) else (v or None)
		if not d:
			return None
		d["luc"] = get_datetime(d.get("luc"))
		if (now_datetime() - d["luc"]).total_seconds() > GIAY_GIU_VI_TRI:
			return None
		return d
	except Exception:
		return None


# ---------------------------------------------------------------- dữ liệu trang

def _tim(ma):
	if not T.ma_hop_le(ma):
		return None
	r = frappe.get_all(DT, filters={"ma_theo_doi": ma}, fields=TRUONG, limit_page_length=1)
	return r[0] if r else None


def _anh_mon(ma_hang):
	if not ma_hang:
		return ""
	# Codex #917: Item v16 chỉ có ô image (website_image không có trên doctype).
	u = frappe.db.get_value("Item", ma_hang, "image")
	return u if u and not str(u).startswith("/private/") else ""


def du_lieu(ma):
	vd = _tim(ma)
	if not vd:
		return {"khong_co": 1}
	mon = frappe.get_all("Van Don Mon", filters={"parent": vd.name, "parenttype": DT},
		fields=["ten", "ma_hang", "so_luong", "ghi_chu", "tang"], order_by="idx asc", limit_page_length=50)
	for m in mon:
		m["anh"] = _anh_mon(m.ma_hang)
	ten = ""
	vi_tri = None
	ke_tiep = False
	if vd.shipper and vd.kenh not in T.KENH_HANG_XE:
		ten = frappe.db.get_value("User", vd.shipper, "full_name") or ""
		if vd.trang_thai == "Đang giao" and vd.roi_bep_luc:
			ke_tiep = T.la_diem_ke_tiep(vd.name, _dang_cho(vd.shipper))
			if ke_tiep:
				vi_tri = _vi_tri(vd.shipper)
	elif vd.trang_thai == "Đang giao" and vd.tracking_url:
		vi_tri = link_chuyen.vi_tri(vd.tracking_url)
	d = T.dung_trang(dict(vd), [dict(m) for m in mon], now_datetime(), ten, vi_tri, ke_tiep)
	if not d.get("het_han"):
		d["xn"] = H.khoi_trang(vd, now_datetime())
	return d


@frappe.whitelist(allow_guest=True)
@rate_limit(limit=60, seconds=60)
def trang_thai(ma):
	"""Trang theo dõi tự gọi mỗi 30 giây để làm mới."""
	return du_lieu(str(ma or "")[:20])


# ---------------------------------------------------------------- phát trang

def _doc_mau():
	with open(frappe.get_app_path("vagabond", "templates", "theo_doi_giao.html"), encoding="utf-8") as f:
		return f.read()


def dung_html(d, ma):
	"""Ghép dữ liệu vào mẫu trang. JSON nhúng chặn "</" để không thoát khỏi thẻ script."""
	js = json.dumps(d, ensure_ascii=False, default=str).replace("</", "<\\/")
	from vagabond import xem_truoc_link
	return xem_truoc_link.chen(_doc_mau(), "giao_hang").replace("__DU_LIEU__", js).replace("__MA__", ma)


def _anh_giao(ma):
	"""Ảnh giao hàng thành công (tệp riêng tư) chỉ trả khi link còn hạn và đơn đã giao."""
	vd = _tim(ma)
	if not vd or vd.trang_thai != "Đã giao" or not vd.anh_giao:
		return None
	if not T.con_han(vd.trang_thai, vd.giao_luc, now_datetime()):
		return None
	f = frappe.get_all("File", filters={"file_url": vd.anh_giao}, pluck="name", limit_page_length=1)
	if not f:
		return None
	kieu = mimetypes.guess_type(vd.anh_giao)[0] or "image/jpeg"
	return frappe.get_doc("File", f[0]).get_content(), kieu


try:
	from frappe.website.page_renderers.base_renderer import BaseRenderer
except Exception:  # bộ kiểm khung không có Frappe
	BaseRenderer = object


class TrangTheoDoi(BaseRenderer):
	"""Bộ dựng trang theo dõi. Frappe tạo bộ dựng cho MỌI request web: đường
	khác thì không đọc gì, can_render trả False ngay."""

	def __init__(self, path=None, http_status_code=None):
		self.path = str(path or "").strip("/ ")
		self.http_status_code = http_status_code or 200
		self.headers = None
		self.kq = None
		try:
			req = getattr(frappe.local, "request", None)
			if req:
				self.kq = T.ma_tu_duong(req.host, req.path)
		except Exception:
			self.kq = None

	def can_render(self):
		return bool(self.kq)

	def render(self):
		from werkzeug.wrappers import Response

		ma, phan = self.kq
		if phan == "anh":
			try:
				noi = _anh_giao(ma)
			except Exception:
				noi = None
			if not noi:
				return Response("", status=404)
			r = Response(noi[0], mimetype=noi[1])
			r.headers["Cache-Control"] = "private, max-age=3600"
			return r
		try:
			d = du_lieu(ma)
		except Exception:
			frappe.log_error(title="Trang theo dõi giao hàng", message=frappe.get_traceback())
			d = {"loi": 1}
		r = Response(dung_html(d, ma), mimetype="text/html")
		r.headers["Cache-Control"] = "no-store"
		r.headers["X-Robots-Tag"] = "noindex, nofollow"
		return r
