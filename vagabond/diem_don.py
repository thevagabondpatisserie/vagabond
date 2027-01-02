# -*- coding: utf-8 -*-
"""Khách tự dùng điểm thành viên trên link của đơn lên từ Chat tư vấn khách, Sales không phải bấm gì.

Anh Việt 27/12/2026: "Làm sao cho khách dùng điểm được khi chat để lên đơn, mà nhân viên không cần phải thao tác. Chắc là
nên làm ở trong cái link thanh toán." Trang: trang/tt.html, dữ liệu: trang_don.xem. Phần thuần: diem_don_thuan.py.

- Link có thể bị chuyển cho người khác: mã xác thực chỉ gửi về số người đặt đọc từ đơn ở máy chủ, trang không gửi số lên;
  chưa xác thực thì không trả số dư.
- Mọi lần đổi số điểm của đơn đi qua cua_don.sua (khoá dòng đơn), sổ điểm ghi cùng giao dịch: số điểm nằm trên đơn
  luôn bằng số đang giữ trong sổ, bấm hai lần hay chạy lại không trừ, không trả hai lần.
- Đơn huỷ, bớt món, khách đã chuyển theo số cũ: can_lai tự trả điểm. Sales sửa nhầm rồi sửa lại thì tự giữ lại (v1404). Hoá đơn đã ghi sổ thì không đổi tổng của đơn nữa.
Không bút toán: phần giảm vào hoá đơn nháp như giảm giá của đơn, kế toán chốt như trước."""

import frappe
from frappe.utils import add_days, get_datetime, now_datetime, nowdate

from vagabond import cua_don
from vagabond import diem_don_thuan as T
from vagabond import so_don_erp_thuan as S

try:
	from frappe.rate_limiter import rate_limit
except ImportError:  # Frappe giả của bộ kiểm tầng khung

	def rate_limit(**_kw):
		return lambda f: f


GHI_CHU = "Đơn đặt trước %s"
NGAY_BO_QUA = 3  # đơn trả trước quá ngày nhận chừng này ngày mà chưa trả, chưa giao: coi như khách bỏ
VD_CHUA_GIAO = ("Chờ giao", "Huỷ")


def _cd():
	from vagabond import diem_otp

	return diem_otp._cd()


def _hoa_don_ghi_so(ma):
	return bool(frappe.db.exists("Sales Invoice", {"custom_pancake_id": ma, "docstatus": 1}))


# ---------------------------------------------------------------- móc trong cua_don.sua

def con_sau_sua(ma, cu, o, khoa=False):
	"""(điểm, tiền, hồ sơ khách) đơn giữ sau khi đổi từ cu sang o: MỘT nơi cho xem trước và lúc lưu. khoa: đang lưu, khoá hồ sơ
	khách rồi mới đọc số dư."""
	from vagabond import diem_otp, diem_web, the_so_don

	diem, tien = T.dang_dung(o)
	khach = o.get("diem_khach") or ""
	nho, khach_nho = T.cho_lai(o)
	if (not diem and not nho) or _hoa_don_ghi_so(ma):
		return diem, tien, khach
	if diem:
		n, t = T.con_giu(cu, o, _cd())
		if n < diem:
			return n, t, khach
	if not nho or T.chua_diem(o) <= T.chua_diem(cu) or (khach and khach != khach_nho):
		return diem, tien, khach
	# Sales đổi người đặt, khách lên quán sỉ hay hết quyền dùng điểm thì thôi.
	if (_khach_duoc(o.get("bill_phone_number")) or {}).get("name") != khach_nho:
		return diem, tien, khach
	if khoa:
		frappe.db.sql("select name from `tabCustomer` where name=%s for update", (khach_nho,))
	so_du = diem_web._so_du_khoa(khach_nho) if khoa else diem_otp._so_du(khach_nho)
	con = the_so_don.con_phai_tra(ma, dict(T.don_chua_diem(o), id=ma, so_don_erp=1))
	return T.lay_lai(cu, o, so_du, con, _cd()) + (khach_nho,)


def can_lai(ma, cu, o):
	"""Đơn đang giữ điểm vừa đổi: trả lại phần điểm không còn được dùng; Sales sửa nhầm rồi sửa lại thì giữ lại đúng phần vừa
	trả. Cùng giao dịch dưới khoá dòng đơn. Trả số điểm đã trả cho khách, số âm là vừa giữ lại."""
	from vagabond import diem_otp
	from vagabond.khach_hang import _ghi_so_diem

	diem = T.dang_dung(o)[0]
	con, tien, khach = con_sau_sua(ma, cu, o, khoa=True)
	if con == diem:
		if o.get("status") in S.DA_HUY:
			o.pop("diem_cho_lai", None)
		return 0
	frappe.db.sql("select name from `tabCustomer` where name=%s for update", (khach,))
	_ghi_so_diem(khach, diem - con, diem_otp.LOAI_HOAN if con < diem else diem_otp.LOAI_TRU, None, GHI_CHU % ma)
	nho = T.cho_lai(o)[0] + diem - con
	giu_nho = nho > 0 and (con > diem or T.sales_bot_tien(cu, o))
	T.dat(o, con, tien, khach)
	if giu_nho:
		o["diem_cho_lai"] = {"diem": nho, "khach": khach}
	return diem - con


def bao_tra_lai(ma, o, tra, khach):
	"""Sau can_lai (tra âm là vừa giữ lại): ghi vết trên đơn, một dòng nội bộ cho Sales, cập nhật tổng trên thẻ đơn. Đơn huỷ thì báo khách."""
	huy = o.get("status") in S.DA_HUY
	_ghi_vet(ma, "Hệ thống giữ lại %s điểm khách đã dùng cho đơn: tiền đơn được sửa tăng trở lại." % _so(-tra) if tra < 0 else "Hệ thống trả lại %s điểm cho khách: %s." % (_so(tra), "đơn đã huỷ" if huy else "tiền đơn thay đổi hoặc khách đã trả đủ"))
	frappe.enqueue("vagabond.diem_don.dong_bo_tong", queue="short", enqueue_after_commit=True, ma=ma)
	if huy:
		_bao_khach(khach, ma, tra)


def _bao_khach(khach, ma, diem):
	try:
		from vagabond import zalo_kich_ban

		zalo_kich_ban.cho_hoan_diem(khach, ma, diem)
	except Exception:
		frappe.log_error(title="Điểm trên link đơn: xếp tin hoàn điểm", message=frappe.get_traceback())


def _so(n):
	return "{:,}".format(int(n)).replace(",", ".")


def _the(ma, *cot, khoa=False):
	"""Thẻ đơn (Vagabond Don Hop Thu) của một mã đơn. khoa: khoá dòng rồi mới đọc."""
	from vagabond import hop_thu_don

	return frappe.db.get_value(hop_thu_don.DT, {"ma_don": ma, "trang_thai": "Đã lên đơn"}, ["name", "hoi_thoai"] + list(cot), as_dict=True, for_update=khoa)


def _ghi_vet(ma, chu):
	from vagabond import don_erp, hop_thu_don

	don_erp._vet(ma, chu)
	d = _the(ma)
	if d:
		hop_thu_don._ghi_noi_bo(d.hoi_thoai, "Đơn %s: %s" % (ma, chu), "Administrator")


def dong_bo_tong(ma):
	"""Tổng ghi trên thẻ đơn của Chat theo đúng sổ đơn."""
	from vagabond import hop_thu_don

	d = _the(ma, "tong")
	tong = int(frappe.db.get_value(cua_don.DT, ma, "phai_tra") or 0)
	if d and int(d.tong or 0) != tong:
		frappe.db.set_value(hop_thu_don.DT, d.name, "tong", tong, update_modified=False)


def tong_sua(ma, p):
	"""Tổng của thẻ Tạo đơn, trừ cả điểm khách đang dùng cho đơn đang sửa. ma: mã đơn đang sửa, rỗng khi soạn đơn mới."""
	import json

	from vagabond import hop_thu_thuan as t

	tong = t.tong_don(p)
	cu = json.loads(frappe.db.get_value(cua_don.DT, ma, "du_lieu") or "{}") if ma and cua_don.la_ma(ma) else {}
	if not cu.get("diem_tru") and not cu.get("diem_cho_lai"):
		return tong
	tien = con_sau_sua(ma, cu, T.ban_sua(cu, tong, p.get("sdt")))[1]
	return t.tong_don(p, tien)


# ---------------------------------------------------------------- khách dùng trên trang

def _khach_duoc(sdt):
	"""Hồ sơ khách của số người đặt được dùng điểm, None khi không có, trùng hồ sơ, hạng không dùng điểm hay quán sỉ."""
	from vagabond import diem_web, gia_si_don

	kh = diem_web.khach_cua_sdt(sdt)
	if not kh or str(kh.get("vgb_hang") or "").strip().upper() in diem_web.HANG_CAM_TIEU:
		return None
	return None if gia_si_don.khach_si(kh["name"]) or gia_si_don.khach_si_cho_don(kh["name"], sdt) else kh


def _mo(ma, o):
	"""Đơn còn đổi số tiền được không: chưa huỷ, chưa giao, chưa gọi xe, hoá đơn chưa ghi sổ, quầy chưa thu hộ khoản nào.
	Khoản quầy thu hộ không nằm trong ô đã trả của đơn: đổi số tiền sau đó mà khách trả theo số cũ thì máy không thấy khách trả dư."""
	from vagabond import don_erp, thu_ho_quay

	if don_erp._ly_do_khoa(dict(o, id=ma)) or thu_ho_quay.da_thu_theo_don([ma]).get(ma):
		return False
	# Đã gọi xe thì hãng đang giữ số tiền thu hộ cũ.
	return not frappe.db.exists("Van Don", {"pancake_id": ma, "trang_thai": ["!=", "Huỷ"], "booking_id": ["is", "set"]})


def cho_trang(d, da_tra, het_han):
	"""Khối Điểm thành viên trên trang của đơn, None là không hiện. Không bao giờ làm hỏng trang."""
	try:
		return _cho_trang(d, da_tra, het_han)
	except Exception:
		frappe.log_error(title="Điểm trên link đơn", message=frappe.get_traceback())
		return None


def _cho_trang(d, da_tra, het_han):
	from vagabond import diem_web, kenh_khach, the_so_don
	from vagabond.diem_otp import _so_du
	from vagabond.lib import cfg

	ma = str(d.get("ma_don") or "").upper()
	if not cua_don.la_ma(ma) or d.get("tam"):
		return None
	o = cua_don.doc(ma)
	if not o or o.get("status") in S.DA_HUY:
		return None
	sdt = o.get("bill_phone_number")
	if o.get("diem_tru"):
		doi = not da_tra and not het_han and diem_web.phien_dung_so(sdt) and _mo(ma, o) and (_khach_duoc(sdt) or {}).get("name") == o.get("diem_khach")
		return {"tt": "da_dung", "diem": int(o["diem_tru"]), "tien": int(o["tien_diem"]), "bo": 1 if doi else 0}
	if da_tra or het_han:
		return None
	kh = _khach_duoc(sdt)
	if not kh or not _mo(ma, o):
		return None
	so_du = _so_du(kh["name"])
	diem, tien = T.duoc_dung(o, so_du, the_so_don.con_phai_tra(ma, o), _cd())
	if not diem:
		return None
	if diem_web.phien_dung_so(sdt):
		return {"tt": "dung_duoc", "so_du": int(so_du), "diem": diem, "tien": tien}
	kenh = [k for k, mo in kenh_khach.kenh_mo(cfg()).items() if mo]
	return {"tt": "can_xac_thuc", "duoi": T.duoi_so(sdt), "kenh": kenh} if kenh else None


def _don(m):
	"""(thẻ đơn, đơn) của mã trên link, (None, None) khi link không ra đơn chat trong sổ đơn ERP."""
	from vagabond import trang_don

	d = trang_don.tim(str(m or "")[:64])
	if not d or d.tam or not cua_don.la_ma(d.ma_don):
		return None, None
	return d, cua_don.doc(d.ma_don)


@frappe.whitelist(allow_guest=True, methods=["POST"])
def gui_ma(m=None, kenh=None):
	"""Gửi mã xác thực về số người đặt đọc từ đơn. Giới hạn lượt gửi nằm ở thanh_vien.gui_ma."""
	from vagabond import thanh_vien

	d, o = _don(m)
	if not o or not _khach_duoc(o.get("bill_phone_number")):
		return {"ok": 0, "ly_do": "khong", "cau": T.CAU["khong"]}
	r = thanh_vien.gui_ma(o["bill_phone_number"], kenh)
	r.pop("so", None)
	return r


@frappe.whitelist(allow_guest=True, methods=["POST"])
def xac_thuc(m=None, ma=None):
	"""Đúng mã thì trình duyệt này có phiên Thành viên của số người đặt. Giới hạn lượt thử nằm ở thanh_vien.xac_thuc."""
	from vagabond import thanh_vien

	d, o = _don(m)
	if not o:
		return {"ok": 0, "ly_do": "khong", "cau": T.CAU["khong"]}
	return thanh_vien.xac_thuc(o.get("bill_phone_number"), ma)


@frappe.whitelist(allow_guest=True, methods=["POST"])
@rate_limit(limit=20, seconds=600)
def dung(m=None, diem=None):
	"""Khách bấm Dùng điểm. diem: số trang đang hiện; số thật tính lại dưới khoá, khác thì khách xem lại rồi bấm lại."""
	return _doi(m, lambda ma, o, khach: _tru(ma, o, khach, diem))


@frappe.whitelist(allow_guest=True, methods=["POST"])
@rate_limit(limit=20, seconds=600)
def bo(m=None):
	"""Khách đổi ý trước khi trả tiền."""
	return _doi(m, lambda ma, o, khach: _tra_het(ma, o) if o.get("diem_khach") in (None, "", khach) else None)


def _tru(ma, o, khach, xin):
	from vagabond import diem_otp, diem_web, the_so_don
	from vagabond.khach_hang import _ghi_so_diem

	if T.dang_dung(o)[0]:
		return 0  # bấm hai lần, hay đang mở trang trên hai máy
	frappe.db.sql("select name from `tabCustomer` where name=%s for update", (khach,))
	diem, tien = T.duoc_dung(o, diem_web._so_du_khoa(khach), the_so_don.con_phai_tra(ma, dict(o, id=ma, so_don_erp=1)), _cd())
	if not diem or str(diem) != str(xin):
		return None
	_ghi_so_diem(khach, -diem, diem_otp.LOAI_TRU, None, GHI_CHU % ma)
	T.dat(o, diem, tien, khach)
	return diem


def _tra_het(ma, o):
	from vagabond import diem_otp
	from vagabond.khach_hang import _ghi_so_diem

	diem, _tien = T.dang_dung(o)
	if not diem:
		return 0
	khach = o["diem_khach"]
	frappe.db.sql("select name from `tabCustomer` where name=%s for update", (khach,))
	_ghi_so_diem(khach, diem, diem_otp.LOAI_HOAN, None, GHI_CHU % ma)
	T.dat(o, 0, 0, "")
	return -diem


def _doi(m, viec):
	"""Khung chung của Dùng điểm và Bỏ dùng điểm: đúng chủ điểm, soát tiền vừa về, đổi dưới khoá, rồi làm lại mã QR."""
	from vagabond import diem_web, hop_thu_don, trang_don
	from vagabond import trang_don_thuan

	d, o = _don(m)
	if not o:
		return {"ok": 0, "cau": T.CAU["khong"]}
	sdt = o.get("bill_phone_number")
	if not diem_web.phien_dung_so(sdt):
		return {"ok": 0, "ly_do": "can_xac_thuc", "cau": T.CAU["can_xac_thuc"]}
	kh = _khach_duoc(sdt)
	if not kh or trang_don_thuan.con_giay(get_datetime(d.han_tra) if d.get("han_tra") else None, now_datetime()) == 0:
		return {"ok": 0, "cau": T.CAU["khong"]}
	# Khách vừa chuyển khoản mà nhịp 5 phút chưa ghi: ghi tiền lên đơn trước, đủ rồi thì không trừ điểm nữa.
	cua_don.quet_tien([d.ma_don])
	frappe.db.commit()
	# Khoá thẻ đơn trước rồi mới tới đơn, cùng thứ tự với Sửa đơn (sua_don.cap_nhat_don).
	frappe.db.sql("select name from `tab%s` where name=%%s for update" % hop_thu_don.DT, (d.name,))
	kq = {}

	def doi(o2):
		from vagabond import the_so_don

		if o2.get("status") in S.DA_HUY or not _mo(d.ma_don, o2) or the_so_don.con_phai_tra(d.ma_don, dict(o2, id=d.ma_don, so_don_erp=1)) < 1:
			return False
		# Codex #1098: Sales đổi số người đặt trong lúc yêu cầu này chờ khoá thì phiên của số cũ hết quyền trên đơn.
		so2 = o2.get("bill_phone_number")
		kh2 = _khach_duoc(so2) if diem_web.phien_dung_so(so2) else None
		if not kh2:
			kq["doi"] = None
			return False
		kq["doi"] = viec(d.ma_don, o2, kh2["name"])
		return bool(kq["doi"])

	cua_don.sua(d.ma_don, {}, diem=doi)
	n = kq.get("doi", 0)
	if n:
		_ghi_vet(d.ma_don, "Khách %s %s điểm trên link thanh toán, khách còn phải trả %s." % ("tự dùng" if n > 0 else "bỏ dùng", _so(abs(n)),
			S.vnd((cua_don.doc(d.ma_don) or {}).get("con_thu"))))
		dong_bo_tong(d.ma_don)
	frappe.db.commit()
	trang_don.quen_tien(d.ma_don)
	if n:
		_ma_qr_moi(d.ma_don)
	return {"ok": 0 if n is None else 1, "cau": T.CAU["da_doi"] if n is None else "", "trang": trang_don.xem(m)}


def _ma_qr_moi(ma):
	"""Số tiền đổi thì mã QR cũ mang số cũ: đóng mã cũ, lập mã theo số mới. Trả đủ rồi (đã cọc trước) thì ghi Đã thanh toán."""
	from vagabond import thanh_toan

	cho = frappe.get_all("Vagabond Yeu Cau TT", filters={"ma_don": ma, "tinh_trang": "Cho thanh toan"}, pluck="name")
	if (cua_don.doc(ma) or {}).get("con_thu", 0) <= 0:
		cua_don.xong_tien(ma)
	elif cho:
		try:
			thanh_toan.chuan_bi_yeu_cau(ma)
		except Exception:
			# Không để khách quét mã mang số tiền cũ. Sales gửi lại link là có mã mới.
			frappe.db.rollback()
			for x in cho:
				frappe.db.set_value("Vagabond Yeu Cau TT", x, "tinh_trang", "Da huy")
			frappe.log_error(title="Điểm trên link đơn: chưa lập được mã QR mới", message=frappe.get_traceback())
	frappe.db.commit()


# ---------------------------------------------------------------- lưới an toàn, chạy định kỳ

def quet_tra_diem(chi=None):
	"""Đơn còn giữ điểm mà đã huỷ, hay khách bỏ không trả: trả điểm. chi: danh sách mã đơn của ca kiểm."""
	n = 0
	for ma in _con_giu(chi):
		try:
			n += 1 if tra_neu_bo(ma) else 0
			frappe.db.commit()
		except Exception:
			frappe.db.rollback()
			frappe.log_error(title="Điểm trên link đơn: trả điểm định kỳ", message=frappe.get_traceback())
	return n


def _han_bo():
	return get_datetime(add_days(nowdate(), -NGAY_BO_QUA))


def ma_dang_giu(chi=None):
	"""Mã các đơn còn giữ điểm, đọc từ sổ điểm nên không quét cả sổ đơn. chi: chỉ xét các mã này."""
	from vagabond import diem_otp

	dau = GHI_CHU % ""
	if chi is not None and not chi:
		return []
	loc, gt = ("in", tuple(dau + x for x in chi)) if chi is not None else ("like", dau + "VGB%")
	return [r[0][len(dau):] for r in frappe.db.sql("select ghi_chu from `tab%s` where ghi_chu %s %%s and loai in (%%s, %%s) group by ghi_chu having sum(diem) < 0"
		% (diem_otp.SO_DIEM, loc), (gt, diem_otp.LOAI_TRU, diem_otp.LOAI_HOAN))]


def _con_giu(chi=None):
	"""Mã các đơn đã huỷ, hoặc quá ngày nhận mà chưa trả đồng nào, còn giữ điểm."""
	ds = ma_dang_giu(chi)
	if not ds:
		return []
	return [r[0] for r in frappe.db.sql("select name from `tab%s` where name in %%s and (trang_thai in %%s or (ifnull(da_tra, 0) <= 0 and giao_luc < %%s))"
		% cua_don.DT, (tuple(ds), S.DA_HUY, _han_bo()))]


def tra_neu_bo(ma):
	"""Trả hết điểm của một đơn đã huỷ hoặc bị bỏ. Kiểm lại dưới khoá."""
	from vagabond import hop_thu_don, the_so_don

	# Khách vừa chuyển khoản mà nhịp 5 phút chưa ghi: ghi tiền lên đơn trước, có tiền rồi thì không phải khách bỏ (Codex #1098).
	cua_don.quet_tien([ma])
	# Sang giao dịch mới rồi khoá thẻ trước, đơn sau (cùng thứ tự với Sửa đơn): mọi phép đọc dưới đây thấy bản mới nhất.
	frappe.db.commit()
	the = _the(ma, "du_lieu", khoa=True)
	tra_truoc = (hop_thu_don._du_lieu(the) if the else {}).get("thanh_toan") in ("chuyen_khoan", "the")
	kq = {}

	def doi(o):
		if _hoa_don_ghi_so(ma):
			return False
		if o.get("status") not in S.DA_HUY:
			vd = frappe.get_all("Van Don", filters={"pancake_id": ma}, pluck="trang_thai")
			# Không chắc là khách bỏ (trả lúc nhận, đã trả một phần, quầy đã thu, bánh đã đi hay không rõ) thì giữ nguyên.
			con = the_so_don.con_phai_tra(ma, dict(o, id=ma, so_don_erp=1))
			# Codex #1098: ngày nhận cũng đọc lại dưới khoá, Sales có thể vừa dời ngày.
			giao = frappe.db.sql("select giao_luc from `tab%s` where name=%%s for update" % cua_don.DT, (ma,))[0][0]
			if not giao or get_datetime(giao) >= _han_bo() or not tra_truoc or S.so(o.get("prepaid")) > 0 or con < o["total_price_after_sub_discount"] or not vd or [x for x in vd if x not in VD_CHUA_GIAO]:
				return False
		kq["khach"], kq["o"] = o.get("diem_khach"), o
		kq["n"] = -_tra_het(ma, o)
		return kq["n"] > 0

	cua_don.sua(ma, {}, diem=doi)
	if not kq.get("n"):
		return False
	_ghi_vet(ma, "Hệ thống trả lại %s điểm cho khách: %s." % (_so(kq["n"]), "đơn đã huỷ" if kq["o"].get("status") in S.DA_HUY else "quá ngày nhận mà chưa thanh toán"))
	dong_bo_tong(ma)
	_bao_khach(kq["khach"], ma, kq["n"])
	for x in frappe.get_all("Vagabond Yeu Cau TT", filters={"ma_don": ma, "tinh_trang": "Cho thanh toan"}, pluck="name"):
		frappe.db.set_value("Vagabond Yeu Cau TT", x, "tinh_trang", "Da huy")
	return True
