"""Đọc trang theo dõi chuyến xe của hãng từ link Sales dán vào (anh Việt 01/01/2027: dán link thì tự có mã cuốc, cước,
khỏi chụp màn hình; khách xem tài xế ngay trên trang đơn, không phải bấm hai lần).

Mới có GreenSM: trang tracking.greensm.com lấy dữ liệu từ hai địa chỉ công khai, ai cầm link cũng xem được. Hãng không cam
kết giữ nguyên, nên mọi lỗi ở đây đều im lặng trả None: Sales vẫn chụp màn hình được, khách vẫn còn nút mở trang của hãng.
Chỉ gọi đúng địa chỉ cố định của hãng, không mở link lạ."""

import datetime
import json
import re

from vagabond.theo_doi_giao_thuan import km_giua

GOC = "https://api.gsm-api.net"
MIEN = "tracking.greensm.com"
GIAY_CO, GIAY_KHONG = 15, 60  # giữ vị trí vừa đọc; không đọc được thì nghỉ lâu hơn rồi mới hỏi lại


def ma_chia_se(link):
	"""Mã chia sẻ trong link GreenSM, "" khi không đúng link đó. THUẦN.

	App GreenSM chia sẻ link có thêm đoạn nước và ngôn ngữ trước mã (/vnm-vi/, /vnm-en/); link không có đoạn đó cũng nhận."""
	m = re.match(r"^https://%s/(?:[a-z]{2,3}-[a-z]{2}/)?([A-Za-z0-9]{4,20})/?(?:[?#].*)?$" % re.escape(MIEN), str(link or ""), re.I | re.A)
	return m.group(1) if m else ""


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


def _goi(duong):
	"""Đọc một địa chỉ cố định của hãng, trả phần data. None khi hỏng."""
	try:
		import requests

		r = requests.get(GOC + duong, timeout=(3, 6), allow_redirects=False, headers={"Accept": "application/json"})
		v = r.json() if r.status_code == 200 else None
		return v.get("data") if isinstance(v, dict) else None
	except Exception:
		return None


def chuyen(link):
	"""Chuyến xe đọc từ link, None khi link không phải của GreenSM hoặc chưa đọc được."""
	ma = ma_chia_se(link)
	return doc_chuyen(_goi("/order/v1/public/shared/%s" % ma)) if ma else None


def vi_tri(link):
	"""Vị trí tài xế cho trang đơn của khách. Nhiều khách, nhiều lượt làm mới dùng chung một lần hỏi hãng."""
	import frappe

	ma = ma_chia_se(link)
	if not ma:
		return None
	khoa = "vgb_vi_tri_xe:" + ma
	try:
		cu = frappe.cache().get_value(khoa)
		v = json.loads(cu) if cu else None
		if v is None:
			moi = doc_vi_tri(_goi("/location-handler/v1/public/driver/shared_order/%s/locations" % ma))
			v = dict(moi, luc=moi["luc"].isoformat()) if moi else {}
			frappe.cache().set_value(khoa, json.dumps(v), expires_in_sec=GIAY_CO if v else GIAY_KHONG)
		return dict(v, luc=datetime.datetime.fromisoformat(v["luc"])) if v else None
	except Exception:
		return None
