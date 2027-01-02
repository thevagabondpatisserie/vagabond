"""Theo dõi chuyến GreenSM, Be của vận đơn: tên, số điện thoại, biển số tài xế; giao xong thì vận đơn tự sang Đã giao.

Loan Anh 01/01/2027: gọi xe từ đơn thì không thấy số điện thoại tài xế, giao xong rồi đơn vẫn Đang giao. Trước bản này
máy chỉ đặt xe chứ không hỏi lại GreenSM lần nào.

Luật:
1. Chuyến gọi từ hệ thống (có mã, không phải cuốc ghi tay): hỏi GreenSM mỗi phút. Giao xong, giao hỏng, chuyến huỷ thì
   vận đơn đổi theo đúng các đường sẵn có của van_don.
2. Cuốc ghi tay có link GreenSM hoặc Be (anh Việt 02/01/2027: "nó phải tự cập nhật theo trạng thái của đơn bên app, chứ vừa dán vào
   mà đã thành đã giao thì sao mà được"): vận đơn đổi theo hãng khi máy ĐÃ THẤY chuyến đó còn chạy VÀ có điểm giao trên link đúng là đơn
   này. Thiếu một trong hai (dán lúc xe đã giao xong, link không ra đơn này) thì chỉ nhắc Sales bấm. Chuyến nhiều điểm xét riêng điểm của đơn.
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
LY_DO_HONG = "%s báo không giao được, tài xế mang bánh quay lại nơi lấy"
TT_HET = "Chuyến đã kết thúc, kiểm lại với tài xế"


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
	"""Chi tiết chuyến của GreenSM ra {viec, tt, ten, sdt, bien, xe, xong_luc, diem, het}. THUẦN. None khi không phải một chuyến.

	diem: từng điểm giao, {ten, sdt, dia_chi, ghi_chu, tt: "xong", "hong" hoặc rỗng, luc}. het: hãng đã khép chuyến.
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
		"xe": " ".join(x for x in (_chu(xe.get("model")), _chu(xe.get("vehicle_color_name")).lower()) if x)[:60], "xong_luc": None,
		"diem": [{"ten": p.get("name"), "dia_chi": p.get("address"), "ghi_chu": p.get("address_note"), "luc": _luc(p.get("complete_time")),
			"tt": {"COMPLETED": "xong", "FAILED": "hong"}.get(cua(p), "")} for p in giao], "het": tt == "COMPLETED"}
	if "CANCEL" in tt:
		return dict(ra, viec="huy", tt="Chuyến đã huỷ")
	if any(cua(p) == "FAILED" for p in giao) or any(loai(p) == "RETURN" for p in diem) or phu in ("RETURNING", "RETURNED", "FAILED"):
		return dict(ra, viec="hong", tt="Không giao được, đang mang bánh về")
	if tt == "COMPLETED":
		if not giao or any(cua(p) != "COMPLETED" for p in giao):
			return dict(ra, tt=TT_HET)
		luc = [x for x in (_luc(p.get("complete_time")) for p in giao) if x]
		return dict(ra, viec="xong", tt="Đã giao", xong_luc=max(luc) if luc else None)
	if tt == "ASSIGNED" or tt == "IN PROCESS":
		gan = any(cua(p).startswith("NEARED") or cua(p) == "ARRIVED" for p in giao)
		return dict(ra, tt=("Tài xế sắp tới nơi giao" if gan else "Tài xế đang giao") if lay_xong else "Tài xế đang tới lấy bánh")
	# Đang tìm xe, hay tài xế cũ vừa bỏ chuyến: tên số cũ không còn đúng.
	return dict(ra, tt="Đang tìm tài xế", ten="", sdt="", bien="", xe="")


def doc_chuyen_be(v):
	"""Một chuyến Be (đọc từ link) thành đúng dạng doc_chuyen. THUẦN. None khi không đọc được."""
	from vagabond.link_chuyen import be_huy, giao_be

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
		"xe": " ".join(x for x in (_chu(xe.get("brand")).capitalize(), _chu(xe.get("model")).capitalize()) if x)[:60], "xong_luc": None,
		"diem": [{"ten": p.get("name"), "sdt": p.get("phone_no") or p.get("phone"), "dia_chi": p.get("address"), "luc": _luc(p.get("unix_delivered_at")),
			"tt": "xong" if _luc(p.get("unix_delivered_at")) else ""} for p in giao_be(v)], "het": bool(luc) and all(luc)}
	if be_huy(v):
		return dict(ra, viec="huy")
	if bc.get("returned"):
		return dict(ra, viec="hong")
	return dict(ra, viec="xong", xong_luc=max(luc)) if luc and all(luc) else ra


def chac_diem(d, don):
	"""Điểm giao này là của đơn này chắc tới đâu, từ 3 là nhận. THUẦN. Cùng thước với lúc dán link (cuoc_ngoai.diem_giong), thêm một
	trường hợp: đúng tên người nhận, đúng số nhà, tên đường chỉ trùng một phần vì app của hãng ghi khác."""
	from vagabond.cuoc_ngoai import diem_giong, gan_dia_chi

	n = diem_giong(d, don)
	return 3 if n == 2 and gan_dia_chi(d.get("dia_chi"), don.get("dia_chi")) else n


def theo_don(k, don):
	"""Chuyến đọc qua link thành việc của RIÊNG đơn này. THUẦN. Trả (k, mức): mức 0 là chưa đủ chắc để tự đổi vận đơn.

	Chuyến nhiều điểm: điểm của đơn này giao xong là đơn này xong, không chờ các điểm sau. Trùng điểm số thì mọi điểm trùng phải cùng xong."""
	muc = [chac_diem(d, don) for d in k["diem"]]
	cao = max(muc, default=0)
	# Chỉ trùng địa chỉ (3 điểm) mà cuốc còn điểm không địa chỉ, không số khách thì điểm đó cũng có thể là của đơn này.
	mo_ho = cao == 3 and any(m < 3 and not d.get("dia_chi") and not d.get("sdt") for d, m in zip(k["diem"], muc))
	if cao >= 3 and not mo_ho:
		cua = [d for d, m in zip(k["diem"], muc) if m == cao]
		tt = {d["tt"] for d in cua}
		# Hãng báo mang bánh về mà không nói điểm nào hỏng thì không lấy dấu đã giao của điểm làm chứng.
		ro = k["viec"] != "hong" or any(d["tt"] == "hong" for d in k["diem"])
		if tt == {"xong"} and ro:
			luc = [d["luc"] for d in cua if d["luc"]]
			return dict(k, viec="xong", tt="Đã giao", xong_luc=max(luc) if luc else None), cao
		# Các điểm trùng mức mà kết quả trái nhau, hay hãng báo xong cả chuyến mà riêng điểm của đơn chưa có dấu xong: chưa đủ chắc, rơi xuống dưới.
		if {"": True, "huy": "xong" not in tt, "hong": tt == {"hong"} or len(k["diem"]) == 1}.get(k["viec"], False):
			return k, cao
	if k["viec"] == "hong" and len(k["diem"]) > 1 and not k["het"]:
		# Điểm hỏng là của đơn khác, hay không rõ của ai: nhắc Sales hỏi tài xế (kiem) mà vẫn hỏi hãng tiếp tới khi chuyến khép.
		return dict(k, viec="", kiem=1, tt="Có điểm giao không giao được"), 0
	return k, 0


def nguoi_nhan_cua(don):
	"""Đơn nhìn từ NGƯỜI NHẬN. THUẦN. Đơn tặng có người đặt khác người nhận, mà xe giao cho người nhận: số, tên người đặt khớp
	một điểm khác trên cuốc thì điểm đó là đơn khác của họ."""
	return dict(don, khach=don.get("nguoi_nhan") or don.get("khach"), sdt=don.get("sdt_nhan") or don.get("sdt"))


def la_link(vd):
	"""Chuyến chỉ biết qua link người dán, không phải chuyến gọi từ hệ thống. THUẦN."""
	return bool(vd.get("cuoc_ngoai")) or vd.get("kenh") != "GreenSM"


def cua_cuoc(vd):
	"""Dấu của chuyến đang gắn, đúng thứ máy dùng để hỏi hãng: link với cuốc ghi tay, mã chuyến với cuốc gọi từ hệ thống.

	Thông tin tài xế lưu kèm dấu này, đổi cuốc hay chỉ sửa link thì thông tin cũ tự hết hiệu lực. THUẦN."""
	return str((vd.get("tracking_url") if la_link(vd) else vd.get("booking_id")) or "")


def o_luu(k, vd, luc):
	return json.dumps({"cuoc": cua_cuoc(vd), "tt": k["tt"], "ten": k["ten"], "sdt": k["sdt"], "bien": k["bien"], "xe": k["xe"], "viec": k["viec"], "kiem": k.get("kiem") or 0,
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


def da_thay_chay(vd):
	"""Lượt hỏi trước máy đã thấy chính chuyến này chưa xong. THUẦN. Link dán lúc xe đã giao thì không bao giờ có dấu này."""
	k = o_xem(vd)
	return bool(k and not k["viec"] and k["tt"] != TT_HET)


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


def _dung_don(doc, k, don, muc):
	"""Không có đơn khác trong ngày hợp với điểm giao này hơn: cùng toà nhà mà tên trên link là khách khác thì là dán nhầm."""
	from vagabond import cuoc_ngoai, pickup

	diem = pickup.ds()
	cua = [d for d in k["diem"] if chac_diem(d, don) == muc]
	for x in cuoc_ngoai._don_trong_ngay(doc.ngay_giao):
		if x.name != doc.name and not (doc.cuoc_ngoai and x.cuoc_ngoai == doc.cuoc_ngoai):
			kia = dict(nguoi_nhan_cua(x), dia_chi=cuoc_ngoai._noi_cua(x, diem))
			if any(chac_diem(d, kia) > muc for d in cua):
				return False
	return True


def _viec_link(doc, k, chay):
	"""(k của riêng đơn này, việc được tự làm) cho chuyến đọc qua link. chay: máy đã thấy chuyến này còn chạy."""
	from vagabond import cuoc_ngoai, pickup

	don = {o: doc.get(o) for o in ("ma_don", "khach", "nguoi_nhan", "sdt", "sdt_nhan")}
	don = nguoi_nhan_cua(don)
	don["dia_chi"] = cuoc_ngoai._noi_cua(doc, pickup.ds())
	k, muc = theo_don(k, don)
	tu = k["viec"] and chay and muc and not (k["viec"] == "huy" and doc.da_doi_soat) and _dung_don(doc, k, don, muc)
	return k, k["viec"] if tu else ""


def _ap(ten, cuoc, k, bay_gio):
	"""Ghi kết quả vào vận đơn dưới khoá. Trả việc đã làm."""
	import frappe

	from vagabond import cuoc_ngoai, link_chuyen, van_don

	doc = frappe.get_doc(DT, ten, for_update=True)
	if doc.kenh not in KENH or doc.trang_thai != "Đang giao" or cua_cuoc(doc) != cuoc:
		return ""
	moi, qua_link = vua_thay_chay(doc, bay_gio), la_link(doc)
	viec = k["viec"] if k else ""
	if k and qua_link:
		k, viec = _viec_link(doc, k, da_thay_chay(doc))
	o = {"tai_xe_luc": bay_gio}
	if k:
		o["tai_xe"] = o_luu(k, doc, bay_gio)
	elif qua_link and not _cua_chuyen_nay(doc):
		o["tai_xe"] = o_hong(doc)
	frappe.db.set_value(DT, ten, o, update_modified=False)
	doc.update(o)
	if doc.la_dieu_chuyen:
		return ""
	hang = "Be" if qua_link and link_chuyen.ma_be(doc.tracking_url) else "GreenSM"
	if viec == "xong":
		luc = min(k["xong_luc"] or bay_gio, bay_gio)
		# Hãng không cho giờ giao thì chỉ nhắn khách khi máy vừa thấy chuyến còn chạy, không lấy giờ hỏi làm bằng chứng.
		van_don.xe_giao_xong(doc, luc, bay_gio - luc <= datetime.timedelta(minutes=PHUT_BAO_KHACH) if k["xong_luc"] else moi)
	elif viec == "hong":
		van_don.xe_giao_hong(doc, LY_DO_HONG % hang)
	elif viec == "huy":
		# Không vừa thấy chuyến còn chạy thì không rõ huỷ lúc nào: chỉ báo Sales, không nhắn khách tin muộn. Chuyến tự đặt trên app
		# thì người huỷ thường là Sales để đặt xe khác, nên cũng không nhắn khách.
		if qua_link:
			cuoc_ngoai.go_cuoc(doc)
		van_don.xe_huy(doc, hang, moi and not qua_link)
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
