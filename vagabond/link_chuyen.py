"""Đọc trang theo dõi chuyến xe của hãng từ link Sales dán vào (anh Việt 01/01/2027: dán link thì tự có mã cuốc, cước,
khỏi chụp màn hình; khách xem tài xế ngay trên trang đơn, không phải bấm hai lần).

GreenSM (tracking.greensm.com) và Be (tracking.be.com.vn): trang của hãng lấy dữ liệu từ địa chỉ công khai, ai cầm link cũng xem
được. Be không có API cho đối tác nên link này là đường duy nhất. Hãng không cam kết giữ nguyên, nên mọi lỗi ở đây đều im lặng trả None: Sales vẫn chụp màn hình được, khách vẫn còn nút mở trang của hãng.
Chỉ gọi đúng địa chỉ cố định của hãng, không mở link lạ."""

import datetime
import json
import re

from vagabond.theo_doi_giao_thuan import km_giua

GOC = "https://api.gsm-api.net"
MIEN = "tracking.greensm.com"
GOC_BE = "https://tracking.be.com.vn/api"
GIAY_CO, GIAY_KHONG = 15, 60  # giữ vị trí vừa đọc; không đọc được thì nghỉ lâu hơn rồi mới hỏi lại


def ma_chia_se(link):
	"""Mã chia sẻ trong link GreenSM, "" khi không đúng link đó. THUẦN.

	App GreenSM chia sẻ link có thêm đoạn nước và ngôn ngữ trước mã (/vnm-vi/, /vnm-en/); link không có đoạn đó cũng nhận."""
	m = re.match(r"^https://%s/(?:[a-z]{2,3}-[a-z]{2}/)?([A-Za-z0-9]{4,20})/?(?:[?#].*)?$" % re.escape(MIEN), str(link or ""), re.I | re.A)
	return m.group(1) if m else ""


def ma_be(link):
	"""Mã chia sẻ trong link Be, "" khi không đúng link đó. THUẦN."""
	m = re.match(r"^https://tracking\.be\.com\.vn/([A-Za-z0-9_\-]{6,24})/?(?:[?#].*)?$", str(link or ""), re.I | re.A)
	return m.group(1) if m else ""


def co_doc(link):
	"""Link này máy đọc được chuyến hay không. THUẦN."""
	return bool(ma_chia_se(link) or ma_be(link))


def _toa_do(d):
	try:
		la, ln = float(d.get("latitude", d.get("lat"))), float(d.get("longitude", d.get("lng")))
	except (TypeError, ValueError, AttributeError):
		return None
	return (la, ln) if -90 <= la <= 90 and -180 <= ln <= 180 and (la or ln) else None


def doc_chuyen(v):
	"""Dữ liệu chuyến GreenSM thành đúng dạng cuoc_ngoai.doc_tra_loi nhận. THUẦN. None khi không phải một chuyến.

	Hãng chỉ cho tổng km cả chuyến: chia cho từng chặng theo khoảng cách giữa các điểm, thiếu toạ độ thì để trống (cước chia đều)."""
	if not isinstance(v, dict) or not re.match(r"^[0-9A-Za-z\-]{6,40}$", str(v.get("id") or "")):
		return None
	duong = [p for p in (v.get("path") if isinstance(v.get("path"), list) else []) if isinstance(p, dict)]
	loai = lambda p: re.sub(r"[^A-Z]", "", str(p.get("type") or "").upper())  # noqa: E731
	lay = next((p for p in duong if loai(p) == "PICKUP"), None)
	giao = [p for p in duong if loai(p) == "DROPOFF"]
	if not giao:
		return None
	try:
		tong = float(v.get("distance") or 0)
	except (TypeError, ValueError):
		tong = 0
	cho = [_toa_do(p) for p in [lay or {}] + giao]
	km = [None] * len(giao)
	if tong > 0 and len(giao) == 1:
		km = [tong]
	elif tong > 0 and all(cho):
		chang = [km_giua(*(a + b)) for a, b in zip(cho, cho[1:])]
		if min(chang) > 0:
			km = [round(tong * x / sum(chang), 2) for x in chang]
	phi = v.get("fee") if isinstance(v.get("fee"), dict) else {}
	tra = phi.get("total_pay")
	tra = int(round(tra)) if isinstance(tra, (int, float)) and not isinstance(tra, bool) and tra >= 0 else None
	return {"hang": "GreenSM", "ma": str(v["id"]), "thuc_tra": tra, "da_huy": "CANCEL" in str(v.get("status") or "").upper(),
		"diem_lay": (lay or {}).get("address"), "diem_giao": [{"ten": p.get("name"), "dia_chi": p.get("address"),
			"ghi_chu": p.get("address_note"), "km": k} for p, k in zip(giao, km)]}


def be_huy(v):
	"""Chuyến Be đã huỷ. THUẦN."""
	don, giao = (v.get(k) if isinstance(v.get(k), dict) else {} for k in ("order", "delivery"))
	return bool(str(giao.get("cancel_reason") or "").strip()) or bool(re.search(r"hủy|huỷ|cancel", str(don.get("status_text") or ""), re.I))


def giao_be(v):
	"""MỌI điểm giao của chuyến Be, kể cả điểm thiếu địa chỉ, để không tưởng nhầm cuốc nhiều điểm là một điểm. THUẦN.

	Chỉ khi cuốc không có bảng điểm, hay có đúng một điểm thiếu địa chỉ, mới lấy nơi giao chính. Nhiều điểm thì không biết nơi giao
	chính là dòng nào: giữ nguyên từng dòng với số khách, giờ giao của chính nó."""
	bc = v.get("order_proof") if isinstance(v.get("order_proof"), dict) else {}
	bc = bc.get("proof") if isinstance(bc.get("proof"), dict) else {}
	giao = [p for p in (bc.get("deliveries") if isinstance(bc.get("deliveries"), list) else []) if isinstance(p, dict)]
	chinh = v.get("delivery")
	if len(giao) > 1 or (giao and giao[0].get("address")) or not (isinstance(chinh, dict) and chinh.get("address")):
		return giao
	return [dict(chinh, unix_delivered_at=giao[0].get("unix_delivered_at") if giao else None)]


def doc_chuyen_be(v):
	"""Dữ liệu chuyến Be thành đúng dạng cuoc_ngoai.doc_tra_loi nhận. THUẦN. None khi không phải một chuyến.

	engagement_id là Mã đơn Be ghi trên app. total_fare là cước gốc, customer_fare là số thực trả sau giảm."""
	don = v.get("order") if isinstance(v, dict) and isinstance(v.get("order"), dict) else {}
	if not re.match(r"^\d{6,20}$", str(don.get("engagement_id") or "")):
		return None
	giao = [p for p in giao_be(v) if p.get("address")]
	if not giao and isinstance(v.get("delivery"), dict) and v["delivery"].get("address"):
		giao = [v["delivery"]]
	if not giao:
		return None
	so = lambda x: int(round(x)) if isinstance(x, (int, float)) and not isinstance(x, bool) and x >= 0 else None  # noqa: E731
	goc, tra = so(don.get("total_fare")), so(don.get("customer_fare"))
	return {"hang": "BE", "ma": str(don["engagement_id"]), "truoc_giam": goc, "giam": so(don.get("discount")), "thuc_tra": tra, "da_huy": be_huy(v),
		"diem_lay": (v.get("pickup") if isinstance(v.get("pickup"), dict) else {}).get("address"),
		"diem_giao": [{"ten": p.get("name"), "sdt": p.get("phone_no") or p.get("phone"), "dia_chi": p.get("address"), "km": None} for p in giao]}


def doc_vi_tri_be(v):
	"""Vị trí mới nhất của tài xế Be. Cùng dạng doc_vi_tri. THUẦN."""
	ra = None
	for p in (v.get("logs") if isinstance(v, dict) and isinstance(v.get("logs"), list) else [])[-200:]:
		cho = _toa_do({"lat": p.get("source_latitude"), "lng": p.get("source_longitude")}) if isinstance(p, dict) else None
		try:
			giay = int(p.get("log_on_unix")) if cho else 0
		except (TypeError, ValueError):
			continue
		if not 1.5e9 < giay < 4e9:
			continue
		luc = datetime.datetime(1970, 1, 1) + datetime.timedelta(seconds=giay, hours=7)
		if ra is None or luc > ra["luc"]:
			ra = {"lat": cho[0], "lng": cho[1], "luc": luc}
	return ra


def doc_vi_tri(v):
	"""Vị trí mới nhất của tài xế: {lat, lng, luc (giờ Việt Nam)}. THUẦN. None khi không có."""
	ra = None
	for p in (v.get("locations") if isinstance(v, dict) and isinstance(v.get("locations"), list) else [])[:200]:
		cho = _toa_do(p)
		m = re.match(r"^(\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d)(?:\.\d+)?Z$", str(p.get("time") or "")) if cho else None
		if not m:
			continue
		try:
			luc = datetime.datetime.strptime(m.group(1), "%Y-%m-%dT%H:%M:%S") + datetime.timedelta(hours=7)
		except ValueError:
			continue
		if ra is None or luc > ra["luc"]:
			ra = {"lat": cho[0], "lng": cho[1], "luc": luc}
	return ra


def _goi(duong, goc=GOC):
	"""Đọc một địa chỉ cố định của hãng, trả phần data. None khi hỏng."""
	try:
		import requests

		r = requests.get(goc + duong, timeout=(3, 6), allow_redirects=False, headers={"Accept": "application/json"})
		v = r.json() if r.status_code == 200 else None
		return v.get("data") if isinstance(v, dict) else None
	except Exception:
		return None


def chuyen(link):
	"""Chuyến xe đọc từ link, None khi link không phải của GreenSM, Be hoặc chưa đọc được."""
	v = tho(link)
	return (doc_chuyen_be(v) if ma_be(link) else doc_chuyen(v)) if v else None


def tho(link):
	"""Dữ liệu chuyến đúng như hãng trả, None khi chưa đọc được."""
	ma, be = ma_chia_se(link), ma_be(link)
	if be:
		return _goi("/order-detail?token=%s" % be, GOC_BE)
	return _goi("/order/v1/public/shared/%s" % ma) if ma else None


def vi_tri(link):
	"""Vị trí tài xế cho trang đơn của khách. Nhiều khách, nhiều lượt làm mới dùng chung một lần hỏi hãng."""
	import frappe

	ma, be = ma_chia_se(link), ma_be(link)
	if not (ma or be):
		return None
	khoa = "vgb_vi_tri_xe:" + (ma or "be:" + be)
	try:
		cu = frappe.cache().get_value(khoa)
		v = json.loads(cu) if cu else None
		if v is None:
			moi = doc_vi_tri_be(_goi("/order-tracking?token=%s&last_id=0" % be, GOC_BE)) if be else doc_vi_tri(_goi("/location-handler/v1/public/driver/shared_order/%s/locations" % ma))
			v = dict(moi, luc=moi["luc"].isoformat()) if moi else {}
			frappe.cache().set_value(khoa, json.dumps(v), expires_in_sec=GIAY_CO if v else GIAY_KHONG)
		return dict(v, luc=datetime.datetime.fromisoformat(v["luc"])) if v else None
	except Exception:
		return None
