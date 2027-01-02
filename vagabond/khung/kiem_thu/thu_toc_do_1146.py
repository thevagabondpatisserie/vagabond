"""v1146: ba chỗ chậm đo được ngày 28/12/2026.

Màn Hoá đơn chưa trừ kho và Bill chưa khớp đối tác hỏi cơ sở dữ liệu và dựng lại danh sách điểm bán cho
TỪNG bill; máy quét của Facebook mở dồn một trang khách làm cả app chậm."""
import sys
import types
from unittest.mock import patch

import frappe

from vagabond import diem_ban, doi_soat_vendor as V, may_quet as mq, tru_kho_bu as tb
from vagabond.khung.kiem_thu.nen import Doi, ca, dung, la

MIEN = "thevagabondpatisserie.com"
UA = "facebookexternalhit/1.1 (+http://www.facebook.com/externalhit_uatext.php)"


@ca("v1146 tra mã điểm theo quầy: mỗi quầy hỏi một lần trong lượt, lượt sau hỏi lại nên đổi Cài đặt có hiệu lực ngay")
def _quay():
	hoi = []
	with patch.object(diem_ban, "ma_theo_quay", lambda q: hoi.append(q) or (q or "SALES")):
		tra = diem_ban.tra_ma_quay()
		la("kết quả như hỏi từng bill", [tra(q) for q in ("D1", "", None, "D1", "", "X")], ["D1", "SALES", "SALES", "D1", "SALES", "X"])
		la("mỗi quầy một lần", hoi, ["D1", "", None, "X"])
		diem_ban.tra_ma_quay()("D1")
	la("lượt mới hỏi lại", len(hoi), 5)


@ca("v1146 Hoá đơn chưa trừ kho: 600 tờ chỉ đọc ngày bật một lần, tra điểm bán theo quầy, kết quả từng tờ giữ nguyên")
def _tru_kho():
	doc, kho = [], []
	rows = [Doi(name="HD%d" % i, posting_date="2026-12-01" if i % 2 else "2026-10-01", vgb_quay="D1" if i % 3 else "", vgb_chua_tru_kho=1,
		vgb_tru_bu="", docstatus=1, vgb_nvl_ct=None) for i in range(600)]
	hang = {r.name: [Doi(item_code="NUOC-THU", stock_qty=2)] for r in rows}

	def ton(cap, khoa=False):
		return {k: 5.0 for k in cap}
	with patch.object(tb, "_dong_hang_nhieu", lambda t: (hang, {})), patch.object(tb, "da_tru_nhieu", lambda t: {}), \
			patch.object(tb, "_phieu_nhieu", lambda t: {}), patch.object(tb, "_ton", ton), \
			patch.object(tb, "_kho_diem_ban", lambda r: kho.append(1) or ("K-" + (r.vgb_quay or "SALES"))), \
			patch.object(frappe, "get_cached_value", lambda dt, ma, o: (1 if ma == "SYRUP-THU" else 0) if o == "is_stock_item" else ma, create=True), \
			patch("vagabond.tru_nvl_cong_thuc.bom_cua", lambda ma: {"sl": 1, "kho": "K-D1", "ten": "B", "phantom": 0, "tp": [("SYRUP-THU", 3)]} if ma == "NUOC-THU" else None), \
			patch("vagabond.hach_toan_kho._moc", lambda o: doc.append(o) or "2026-11-01"), \
			patch.object(diem_ban, "ten_diem", lambda: {}), patch.object(diem_ban, "ma_theo_quay", lambda q: q or "SALES"):
		ra = tb._dung(rows)
	la("đọc ngày bật một lần, tra kho theo hai quầy", (len(doc), len(kho)), (1, 2))
	la("đủ tờ", len(ra), 600)
	la("tờ sau ngày bật cần nguyên liệu, đúng kho", (ra[1]["dong"][0]["ma"], ra[1]["dong"][0]["can"], ra[1]["kho"], ra[1]["diem"]), ("SYRUP-THU", 6.0, "K-D1", "D1"))
	la("tờ trước ngày bật không tính", (ra[0]["dong"], ra[0]["diem"]), ([], "SALES"))


@ca("v1146 nút Trừ bù từng tờ vẫn tự đọc ngày bật, ngày trống là tắt")
def _tu_doc():
	from vagabond import tru_nvl_cong_thuc as ct
	doc = []
	with patch("vagabond.hach_toan_kho._moc", lambda o: doc.append(o) or None):
		la("trống là tắt", ct.can_cong_thuc([], "K", "2026-12-01"), {})
		la("có đọc", len(doc), 1)
		la("đã đọc sẵn chuỗi rỗng thì không đọc lại", (ct.ap_dung("2026-12-01", ""), len(doc)), (False, 1))


@ca("v1146 Bill chưa khớp đối tác: 1.200 bill đọc mã thanh toán theo lô 500, đủ mã, bỏ mã trống")
def _bill():
	hoi = []

	def get_all(dt, filters=None, fields=None, **k):
		lo = filters["parent"][1]
		hoi.append((len(lo), filters["parenttype"], k.get("limit_page_length")))
		return [Doi(parent=t, ma_tham_chieu=m) for t in lo for m in ("M1-" + t, None, "M2-" + t)]
	with patch.object(frappe, "get_all", get_all), patch.object(frappe, "db", Doi(table_exists=lambda t: True)):
		ra = V._ma_dong_tt(["HD%d" % i for i in range(1200)])
		la("không bill thì không hỏi", (V._ma_dong_tt([]), len(hoi)), ({}, 3))
	la("ba lô, không cắt", hoi, [(500, "Sales Invoice", 0), (500, "Sales Invoice", 0), (200, "Sales Invoice", 0)])
	la("đủ mã", (len(ra), ra["HD1199"]), (1200, ["M1-HD1199", "M2-HD1199"]))


@ca("v1146 nhận máy quét Facebook theo tên hoặc dải địa chỉ; khách mở trong app Facebook không phải máy quét")
def _nhan():
	for ten, ip, mong in ((UA, "1.2.3.4", True), ("meta-externalagent/1.1", "", True), ("Mozilla/5.0", "173.252.70.1", True),
			("Mozilla/5.0", "69.171.230.5", True), ("", "2a03:2880:f0::1", True), ("Mozilla/5.0 [FBAN/FBIOS;FBAV/500.0]", "14.161.0.9", False),
			("Googlebot/2.1", "66.249.66.1", False), ("Mozilla/5.0", "", False), (None, "rác", False)):
		la("%s %s" % (ten, ip), mq.la_may_quet(ten, ip), mong)


@ca("v1146 CHẶN: trang đơn, biên nhận, giỏ hàng, app nội bộ, tên miền khác, tham số lạ không bao giờ được nhớ")
def _chan():
	f = mq.trang_duoc_nho
	for d in ("/", "/banh", "/banh/very-cherry-2-0", "/in-season", "/in-season/eau-de-mui", "/mon/eau-de-mui", "/uu-dai"):
		la(d, f(MIEN, d, "GET", ["fbclid", "utm_source"]), mq.TIEN_TO + d)
	for d in ("/don-hang/VGB-GIA-abc", "/banh/xong", "/banh/xong/ma-gia", "/gio-hang", "/gio-hang/x", "/bep", "/app", "/thanh-vien",
			"/api/method/ping", "/mon", "/mon/a/b", "/theo-doi/x", "/login", "/files/a.jpg"):
		la(d, f(MIEN, d, "GET", []), "")
	for m in ("app." + MIEN, "delivery." + MIEN, "supplier." + MIEN, "hr." + MIEN, ""):
		la(m, f(m, "/", "GET", []), "")
	la("POST", f(MIEN, "/", "POST", []), "")
	la("HEAD", f(MIEN, "/", "HEAD", []), "")
	la("tham số lạ", f(MIEN, "/", "GET", ["ma", "fbclid"]), "")


class _Tra:
	def __init__(self, than, status=200, content_type="text/html; charset=utf-8", headers=None):
		self.than, self.status_code, self.mimetype, self.headers = than, status, content_type.split(";")[0], headers or {}

	def get_data(self):
		return self.than


class _Loi(Exception):
	def __init__(self, response=None):
		self.response = response


def _req(ua=UA, duong="/mon/eau-de-mui", mien=MIEN):
	return types.SimpleNamespace(headers={"User-Agent": ua}, host=mien, path=duong, method="GET", args={})


def _mo(kho, req, tra=None, user="Guest", ip="1.2.3.4"):
	"""Chạy hai hàm móc THẬT như Frappe; trả thân trang lấy từ bản nhớ, None là phải dựng."""
	mo = {"werkzeug": types.ModuleType("werkzeug"), "werkzeug.exceptions": types.SimpleNamespace(HTTPException=_Loi),
		"werkzeug.wrappers": types.SimpleNamespace(Response=_Tra)}
	cache = types.SimpleNamespace(get_value=kho.get, set_value=lambda k, v, expires_in_sec=None: kho.__setitem__(k, v) or kho.__setitem__("han", expires_in_sec))
	with patch.dict(sys.modules, mo), patch.object(frappe, "cache", lambda: cache), \
			patch.object(frappe, "session", types.SimpleNamespace(user=user)), \
			patch.object(frappe, "local", types.SimpleNamespace(request=req, request_ip=ip)):
		try:
			mq.truoc_request()
		except _Loi as e:
			mq.sau_request(response=e.response, request=req)
			return e.response.than
		mq.sau_request(response=tra, request=req)
	return None


@ca("v1146 lượt quét đầu dựng trang và nhớ 10 phút, lượt sau trả thẳng; bản nhớ bỏ mã phiên; khách luôn nhận trang mới")
def _luot():
	kho, trang = {}, _Tra(b'<meta name="csrf-token" content="GIA123">Trang')
	la("lượt đầu dựng", _mo(kho, _req(), trang), None)
	la("hạn", kho.pop("han"), 600)
	la("lượt sau", _mo(kho, _req(), trang), b'<meta name="csrf-token" content="">Trang')
	la("trả từ bản nhớ thì không gia hạn", "han" in kho, False)
	la("khách thường", _mo(kho, _req(ua="Mozilla/5.0 Safari"), trang), None)
	la("người đang đăng nhập", _mo(kho, _req(), trang, user="a@vidu.test"), None)
	la("trang khác", _mo(kho, _req(duong="/uu-dai"), None), None)


@ca("v1146 CHẶN: khách thường, trang lỗi, chuyển hướng, tệp không phải trang không vào bản nhớ; bộ nhớ hỏng thì trang vẫn dựng")
def _khong_nho():
	kho = {}
	_mo(kho, _req(ua="Mozilla/5.0 Safari"), _Tra(b"x"))
	_mo(kho, _req(), _Tra(b"x"), user="a@vidu.test")
	for t in (_Tra(b"x", 404), _Tra(b"x", 301), _Tra(b"x", 500), _Tra(b"{}", content_type="application/json"), None):
		_mo(kho, _req(), t)
	_mo(kho, _req(duong="/don-hang/VGB-GIA"), _Tra(b"x"))
	la("không nhớ gì", kho, {})

	def hong():
		raise RuntimeError("Redis hỏng")
	with patch.object(frappe, "cache", hong), patch.object(frappe, "session", types.SimpleNamespace(user="Guest")), \
			patch.object(frappe, "local", types.SimpleNamespace(request=_req(), request_ip="")):
		la("nuốt lỗi", (mq.truoc_request(), mq.sau_request(response=_Tra(b"x"), request=_req())), (None, None))
		la("không có request", mq.sau_request(response=None, request=None), None)


@ca("v1146 hooks: hàm trả bản nhớ đứng sau hook tên miền, có hàm nhớ sau lượt gọi")
def _moc():
	from vagabond import hooks
	la("trước", hooks.before_request[0], "vagabond.ten_mien.truoc_request")
	dung("có trả bản nhớ", "vagabond.may_quet.truoc_request" in hooks.before_request)
	dung("sau", "vagabond.may_quet.sau_request" in hooks.after_request)
