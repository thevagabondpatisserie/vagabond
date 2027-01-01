"""Theo dõi chuyến GreenSM, Be của vận đơn: tên, số điện thoại, biển số tài xế; giao xong thì vận đơn tự sang Đã giao.

Loan Anh 01/01/2027: gọi xe từ đơn thì không thấy số điện thoại tài xế, giao xong rồi đơn vẫn Đang giao. Trước bản này
máy chỉ đặt xe chứ không hỏi lại GreenSM lần nào.

Luật:
1. Chuyến gọi từ hệ thống (có mã, không phải cuốc ghi tay): hỏi GreenSM mỗi phút. Giao xong, giao hỏng, chuyến huỷ thì
   vận đơn đổi theo đúng các đường sẵn có của van_don.
2. Cuốc ghi tay có link GreenSM hoặc Be: chỉ lấy tài xế để xem, hãng báo đã giao thì nhắc Sales bấm. Link do người dán nên KHÔNG BAO GIỜ dùng để tự đóng đơn.
3. Chỉ coi là giao xong khi MỌI điểm giao của chuyến đã xong. Chuyến kết thúc vì mang bánh quay về thì không phải giao xong.
4. Hỏi hãng xong mới khoá vận đơn, rồi đọc lại: chuyến đã đổi hay người đã bấm trước thì máy thôi."""

import datetime
import json
import time

DT = "Van Don"
KENH = ("GreenSM", "BE")
PHUT_NGHI = 10      # link ghi tay không đọc được (chuyến xong, hãng xoá link) thì thưa bớt lượt hỏi
NGAY_LUI = 2        # chuyến cũ hơn thì thôi hỏi
GIAY_CHAY = 45      # mỗi lượt tối đa chừng này, chuyến lâu chưa hỏi đi trước nên lượt sau tới phần còn lại
PHUT_BAO_KHACH = 45 # giao xong lâu hơn thì không nhắn khách "đã giao" nữa
LY_DO_HONG = "GreenSM báo không giao được, tài xế mang bánh quay lại nơi lấy"


# ---------------------------------------------------------------- phép thuần

def _chu(v):
	return " ".join(str(v or "").replace("_", " ").split())


def _so(v):
	"""+84xxxxxxxxx thành 0xxxxxxxxx để bấm gọi. Số lạ thì bỏ. THUẦN."""
	s = "".join(c for c in str(v or "") if c.isdigit())
	s = "0" + s[2:] if s.startswith("84") else s
	return s if s.startswith("0") and 10 <= len(s) <= 11 else ""


def _luc(v):
	"""Giây epoch của hãng thành giờ Việt Nam. THUẦN."""
	try:
		n = int(float(v or 0))
	except (TypeError, ValueError, OverflowError):
		return None
	return datetime.datetime(1970, 1, 1) + datetime.timedelta(seconds=n, hours=7) if 1.5e9 < n < 4e9 else None


def doc_chuyen(v):
	"""Chi tiết chuyến của GreenSM ra {viec, tt, ten, sdt, bien, xe, xong_luc}. THUẦN. None khi không phải một chuyến.

	viec: "xong", "hong", "huy" hoặc rỗng (chuyến còn chạy, hay chưa đủ chắc để đổi vận đơn)."""
	if not isinstance(v, dict) or not v.get("status"):
		return None
	tt, phu = _chu(v.get("status")).upper(), _chu(v.get("sub_status")).upper()
	diem = [p for p in (v.get("path") if isinstance(v.get("path"), list) else []) if isinstance(p, dict)]
	loai = lambda p: _chu(p.get("type")).upper()  # noqa: E731
	cua = lambda p: _chu(p.get("status")).upper()  # noqa: E731
	giao = [p for p in diem if loai(p) == "DROP OFF"]
	lay_xong = any(loai(p) == "PICK UP" and cua(p) == "COMPLETED" for p in diem)
	tx, xe = [v.get(k) if isinstance(v.get(k), dict) else {} for k in ("driver", "vehicle")]
	ra = {"viec": "", "tt": "", "ten": _chu(tx.get("name"))[:80], "sdt": _so(tx.get("phone_number")), "bien": _chu(xe.get("license_plate"))[:20],
		"xe": " ".join(x for x in (_chu(xe.get("model")), _chu(xe.get("vehicle_color_name")).lower()) if x)[:60], "xong_luc": None}
	if "CANCEL" in tt:
		return dict(ra, viec="huy", tt="Chuyến đã huỷ")
	if any(cua(p) == "FAILED" for p in giao) or any(loai(p) == "RETURN" for p in diem) or phu in ("RETURNING", "RETURNED", "FAILED"):
		return dict(ra, viec="hong", tt="Không giao được, đang mang bánh về")
	if tt == "COMPLETED":
		if not giao or any(cua(p) != "COMPLETED" for p in giao):
			return dict(ra, tt="Chuyến đã kết thúc, kiểm lại với tài xế")
		luc = [x for x in (_luc(p.get("complete_time")) for p in giao) if x]
		return dict(ra, viec="xong", tt="Đã giao", xong_luc=max(luc) if luc else None)
	if tt == "ASSIGNED" or tt == "IN PROCESS":
		gan = any(cua(p).startswith("NEARED") or cua(p) == "ARRIVED" for p in giao)
		return dict(ra, tt=("Tài xế sắp tới nơi giao" if gan else "Tài xế đang giao") if lay_xong else "Tài xế đang tới lấy bánh")
	# Đang tìm xe, hay tài xế cũ vừa bỏ chuyến: tên số cũ không còn đúng.
	return dict(ra, tt="Đang tìm tài xế", ten="", sdt="", bien="", xe="")


def doc_chuyen_be(v):
	"""Một chuyến Be (đọc từ link) thành đúng dạng doc_chuyen. THUẦN. None khi không đọc được."""
	from vagabond.link_chuyen import be_huy

	don = v.get("order") if isinstance(v, dict) and isinstance(v.get("order"), dict) else {}
	chu = _chu(don.get("status_text"))
	if not chu:
		return None
	tx = v.get("driver") if isinstance(v.get("driver"), dict) else {}
	xe = tx.get("vehicle_info") if isinstance(tx.get("vehicle_info"), dict) else {}
	bc = v.get("order_proof") if isinstance(v.get("order_proof"), dict) else {}
	bc = bc.get("proof") if isinstance(bc.get("proof"), dict) else {}
	giao = [p for p in (bc.get("deliveries") if isinstance(bc.get("deliveries"), list) else []) if isinstance(p, dict)]
	luc = [_luc(p.get("unix_delivered_at")) for p in giao]
	ra = {"viec": "", "tt": chu[:60], "ten": _chu(tx.get("name"))[:60], "sdt": _so(tx.get("phone")), "bien": _chu(tx.get("vehicle_no"))[:20],
		"xe": " ".join(x for x in (_chu(xe.get("brand")).capitalize(), _chu(xe.get("model")).capitalize()) if x)[:60], "xong_luc": None}
	if be_huy(v):
		return dict(ra, viec="huy")
	if bc.get("returned"):
		return dict(ra, viec="hong")
	return dict(ra, viec="xong", xong_luc=max(luc)) if luc and all(luc) else ra


def la_link(vd):
	"""Chuyến chỉ biết qua link người dán, không phải chuyến gọi từ hệ thống. THUẦN."""
	return bool(vd.get("cuoc_ngoai")) or vd.get("kenh") != "GreenSM"


def cua_cuoc(vd):
	"""Dấu của chuyến đang gắn, đúng thứ máy dùng để hỏi hãng: link với cuốc ghi tay, mã chuyến với cuốc gọi từ hệ thống.

	Thông tin tài xế lưu kèm dấu này, đổi cuốc hay chỉ sửa link thì thông tin cũ tự hết hiệu lực. THUẦN."""
	return str((vd.get("tracking_url") if la_link(vd) else vd.get("booking_id")) or "")


def o_luu(k, vd, luc):
	return json.dumps({"cuoc": cua_cuoc(vd), "tt": k["tt"], "ten": k["ten"], "sdt": k["sdt"], "bien": k["bien"], "xe": k["xe"], "viec": k["viec"],
		"luc": luc.strftime("%H:%M"), "hoi": luc.isoformat()}, ensure_ascii=False)


def o_hong(vd):
	"""Link này hỏi rồi mà chưa đọc được lần nào. THUẦN."""
	return json.dumps({"cuoc": cua_cuoc(vd), "hong": 1})


def _cua_chuyen_nay(vd):
	try:
		v = json.loads(vd.get("tai_xe") or "null")
	except (TypeError, ValueError):
		return None
	return v if isinstance(v, dict) and v.get("cuoc") and v["cuoc"] == cua_cuoc(vd) else None


def o_xem(vd):
	"""Tài xế cho màn hình, None khi chưa có hay là của cuốc cũ. THUẦN."""
	v = _cua_chuyen_nay(vd)
	return {k: v.get(k) or "" for k in ("tt", "ten", "sdt", "bien", "xe", "luc", "viec", "hoi")} if v and v.get("tt") else None


def vua_thay_chay(vd, bay_gio):
	"""Trong PHUT_BAO_KHACH vừa rồi máy còn thấy chuyến này đang chạy, nên việc hãng báo bây giờ là việc mới. THUẦN."""
	k = o_xem(vd)
	try:
		return bool(k and not k["viec"] and bay_gio - datetime.datetime.fromisoformat(k["hoi"]) <= datetime.timedelta(minutes=PHUT_BAO_KHACH))
	except ValueError:
		return False


def den_luot(vd, bay_gio):
	"""Chuyến đọc qua link: link mới thì hỏi ngay, đã kết thúc thì thôi, lượt trước không đọc được thì chờ PHUT_NGHI. THUẦN."""
	v, luc = _cua_chuyen_nay(vd), vd.get("tai_xe_luc")
	if not v or not luc:
		return True
	if v.get("viec"):
		return False
	return str(v.get("hoi") or "")[:16] == luc.isoformat()[:16] or bay_gio - luc >= datetime.timedelta(minutes=PHUT_NGHI)


# ---------------------------------------------------------------- phần chạm hệ

def _hoi(c, vd):
	from vagabond import greensm, link_chuyen

	if la_link(vd):
		v = link_chuyen.tho(vd.tracking_url)
		return doc_chuyen_be(v) if link_chuyen.ma_be(vd.tracking_url) else doc_chuyen(v)
	return doc_chuyen((greensm.goi(c, "/orders/%s?extra_components=driver,path" % vd.booking_id, phuong_thuc="GET") or {}).get("data"))


def _ap(ten, cuoc, k, bay_gio):
	"""Ghi kết quả vào vận đơn dưới khoá. Trả việc đã làm."""
	import frappe

	from vagabond import van_don

	doc = frappe.get_doc(DT, ten, for_update=True)
	if doc.kenh not in KENH or doc.trang_thai != "Đang giao" or cua_cuoc(doc) != cuoc:
		return ""
	moi = vua_thay_chay(doc, bay_gio)
	o = {"tai_xe_luc": bay_gio}
	if k:
		o["tai_xe"] = o_luu(k, doc, bay_gio)
	elif la_link(doc) and not _cua_chuyen_nay(doc):
		o["tai_xe"] = o_hong(doc)
	frappe.db.set_value(DT, ten, o, update_modified=False)
	doc.update(o)
	viec = k["viec"] if k and not la_link(doc) and not doc.la_dieu_chuyen else ""
	if viec == "xong":
		luc = min(k["xong_luc"] or bay_gio, bay_gio)
		# Hãng không cho giờ giao thì chỉ nhắn khách khi máy vừa thấy chuyến còn chạy, không lấy giờ hỏi làm bằng chứng.
		van_don.xe_giao_xong(doc, luc, bay_gio - luc <= datetime.timedelta(minutes=PHUT_BAO_KHACH) if k["xong_luc"] else moi)
	elif viec == "hong":
		van_don.xe_giao_hong(doc, LY_DO_HONG)
	elif viec == "huy":
		# Không vừa thấy chuyến còn chạy thì không rõ huỷ lúc nào: chỉ báo Sales, không nhắn khách tin muộn.
		van_don.xe_huy(doc, "GreenSM", moi)
	return viec


def quet(chi=None):
	"""Lịch mỗi phút. chi: chỉ hỏi các vận đơn này (ca kiểm). Trả số chuyến đã hỏi."""
	import frappe
	from frappe.utils import add_days, now_datetime, nowdate

	loc = {"kenh": ["in", KENH], "trang_thai": "Đang giao", "ngay_giao": [">=", add_days(nowdate(), -NGAY_LUI)]}
	if chi is not None:
		loc = {"kenh": ["in", KENH], "trang_thai": "Đang giao", "name": ["in", list(chi)]}
	ds = [d for d in frappe.get_all(DT, filters=loc, fields=["name", "kenh", "booking_id", "tracking_url", "cuoc_ngoai", "tai_xe", "tai_xe_luc"],
		order_by="tai_xe_luc asc, creation asc", limit_page_length=0) if cua_cuoc(d)]
	if not ds:
		return 0
	from vagabond import greensm, link_chuyen
	from vagabond.lib import cfg

	c, dau, so = cfg(), time.monotonic(), 0
	hoi_duoc = greensm.co_khoa(c) and not greensm.dang_thu(c)
	for d in ds:
		if time.monotonic() - dau > GIAY_CHAY:
			break
		if not (link_chuyen.co_doc(d.tracking_url) and den_luot(d, now_datetime()) if la_link(d) else d.booking_id and hoi_duoc):
			continue
		so += 1
		loi, k = "", None
		try:
			k = _hoi(c, d)
		except Exception:
			loi = frappe.get_traceback()
		try:
			_ap(d.name, cua_cuoc(d), k, now_datetime())
			frappe.db.commit()
		except Exception:
			loi = frappe.get_traceback()
			frappe.db.rollback()
			# Ghi riêng giờ hỏi: chuyến hỏng không được đứng đầu hàng mãi, chặn chuyến khác.
			frappe.db.set_value(DT, d.name, "tai_xe_luc", now_datetime(), update_modified=False)
			frappe.db.commit()
		if loi:
			_ghi_loi(d.name, loi)
	return so


def _ghi_loi(ten, chu):
	"""Hãng hỏng kéo dài thì mỗi vận đơn chỉ để một Error Log mỗi giờ."""
	import frappe

	from vagabond.greensm import che_loi
	from vagabond.lib import cache_get, cache_set

	khoa = "vgb:gsm:tai-xe-loi:%s" % ten
	if cache_get(khoa):
		return
	cache_set(khoa, "1", 3600)
	frappe.log_error(title="Xe hãng: chưa đọc được chuyến %s" % ten, message=che_loi(chu[-500:]))
	frappe.db.commit()
