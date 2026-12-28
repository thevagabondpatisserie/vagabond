# -*- coding: utf-8 -*-
"""Mỗi đơn ERP một số tài khoản ảo riêng (v1145, anh Việt 27/12/2026: "khách được phép sửa thông tin chuyển khoản",
chọn "Cho tạo 50 số").

Hồi dùng Pancake mỗi đơn một số tài khoản ảo nên khách xoá mã khỏi nội dung vẫn khớp. MB không cho máy tự xin số theo
đơn, nên tiệm tạo sẵn một dãy số trên SePay, khai ở màn Tài khoản nhận tiền, và máy cấp xoay vòng:

  - Đơn cầm số từ lúc phát mã QR. Số ghi ở MỘT nơi: ô stk_rieng, stk_rieng_luc của sổ đơn.
  - Số chỉ cấp lại khi đơn đang cầm đã trả đủ hay đã huỷ quá GIO_NGHI, hoặc để không trả quá GIO_GIU.
  - Một đơn chỉ gắn với MỘT số suốt đời: mã QR đã gửi khách mang số đó. Số đã sang đơn khác thì đơn cũ dùng tài khoản chung.
  - Hết số thì đơn dùng tài khoản chung như trước, không chặn ai.

Tiền vào số nào thì noi_tien_don.quet nối vào đơn từng cầm số đó còn thiếu đúng số tiền ấy (chon_don)."""

import datetime
import re

GIO_NGHI = 24
GIO_GIU = 72
NGAN_HANG = "MB"
SAI_SO = 1
RE_SO = re.compile(r"^VQR[0-9A-Z]{8,20}$")


def tach(chu):
	"""Các số người khai dán vào, mỗi dòng một số hay cách nhau bằng dấu phẩy: (số đúng dạng, số sai dạng). THUẦN."""
	if isinstance(chu, (list, tuple)):
		chu = "\n".join(str(x or "") for x in chu)
	ds = list(dict.fromkeys(x.upper() for x in re.split(r"[\s,;]+", str(chu or "")) if x))
	return [x for x in ds if RE_SO.match(x)], [x for x in ds if not RE_SO.match(x)]


def nguoi_cam(dons):
	"""{số: đơn cầm gần nhất}. THUẦN. dons [{ma, stk, luc, xong, nghi_tu}]"""
	ra = {}
	for d in dons or []:
		if d["stk"] not in ra or (d["luc"], d["ma"]) > (ra[d["stk"]]["luc"], ra[d["stk"]]["ma"]):
			ra[d["stk"]] = d
	return ra


def chon_so(ds, dons, bay_gio):
	"""Số cấp cho đơn mới, rỗng khi hết số. THUẦN. Số chưa dùng trước, rồi tới số nghỉ lâu nhất."""
	cam = nguoi_cam(dons)
	ranh = []
	for i, stk in enumerate(ds or []):
		d = cam.get(stk)
		if not d:
			return stk
		tu = max(d["luc"], d.get("nghi_tu") or d["luc"]) if d["xong"] else d["luc"]
		if bay_gio - tu >= datetime.timedelta(hours=GIO_NGHI if d["xong"] else GIO_GIU):
			ranh.append((tu, i, stk))
	return min(ranh)[2] if ranh else ""


def chon_don(gd, dons):
	"""Đơn nhận khoản này, rỗng khi chưa chắc. THUẦN.

	gd    {tien, luc, co_gio, ngay, stk}
	dons  MỌI đơn từng cầm số này, kể cả đơn cũ, đã huỷ, đã trả [{ma, con, tung, stk, stk_luc, nhan}]. nhan=0: không được
	      tự nhận tiền. Khách cầm mã QR cũ có thể trả sau khi số đã sang đơn khác: tung là mọi số tiền đơn từng
	      đòi khách (tổng, số trên mã QR đã phát). Đơn khác từng đòi đúng số này thì không biết khách nào chuyển, để người xem."""
	from vagabond.noi_tien_don import chac_sau

	def dung(so):
		return abs(float(so) - float(gd["tien"])) <= SAI_SO
	hop = [d for d in dons or [] if d.get("stk") and d["stk"] == gd.get("stk") and any(dung(x) for x in [d["con"], *d["tung"]])
		and chac_sau(gd, {"luc": d["stk_luc"]})]
	return hop[0]["ma"] if len(hop) == 1 and hop[0]["nhan"] and dung(hop[0]["con"]) else ""


# ------------------------------------------------------------- chạm Frappe

import frappe  # noqa: E402
from frappe.utils import get_datetime, now_datetime  # noqa: E402


def ds_so():
	from vagabond import tai_khoan

	return tai_khoan.cai().get("rieng_don") or []


def _dons(so, khoa=False):
	"""Đơn từng cầm các số này. khoa: đọc bản hiện tại, không đọc ảnh chụp đầu giao dịch."""
	from vagabond import cua_don

	return [{"ma": r.name, "stk": r.stk_rieng, "luc": get_datetime(r.stk_rieng_luc), "nghi_tu": get_datetime(r.modified),
		"xong": 1 if r.trang_thai in cua_don.t.DA_HUY or (r.phai_tra or 0) - (r.da_tra or 0) <= 0.5 else 0}
		for r in frappe.db.sql("""select name, modified, stk_rieng, stk_rieng_luc, trang_thai, phai_tra, da_tra from `tab%s`
			where stk_rieng in %%(so)s and stk_rieng_luc is not null%s""" % (cua_don.DT, " lock in share mode" if khoa else ""), {"so": tuple(so)}, as_dict=True)]


def so_da_cap(chi=None):
	"""Mọi số đang ghi trên đơn, kể cả số đã bỏ khỏi danh sách khai. chi: chỉ xét đơn của ca kiểm."""
	from vagabond import cua_don

	loc = {"stk_rieng": ["is", "set"], "stk_rieng_luc": ["is", "set"]}
	if chi is not None:
		loc["name"] = ["in", list(chi) or [""]]
	return sorted(set(frappe.get_all(cua_don.DT, filters=loc, pluck="stk_rieng", limit_page_length=0)))


def tung_cam(stk, chi=None):
	"""MỌI đơn từng cầm số này cho chon_don, không giới hạn tuổi hay trạng thái đơn (Codex #1137)."""
	from vagabond import cua_don
	from vagabond import thanh_toan_web as tw

	loc = {"stk_rieng": stk, "stk_rieng_luc": ["is", "set"]}
	if chi is not None:
		loc["name"] = ["in", list(chi) or [""]]
	ra = []
	for r in frappe.get_all(cua_don.DT, filters=loc, fields=["name", "trang_thai", "phai_tra", "da_tra", "stk_rieng", "stk_rieng_luc"], limit_page_length=0):
		con, nhan = (r.phai_tra or 0) - (r.da_tra or 0), 0
		web = tw.ten_cua_don(r.name)
		# Đơn sửa sau khi gửi mã QR: khách vẫn có thể trả theo mã cũ mang số tiền cũ (Codex #1137).
		tung = [r.phai_tra or 0] + frappe.get_all("Vagabond Yeu Cau TT", filters={"ma_don": r.name}, pluck="so_tien", limit_page_length=0)
		if web:
			d = tw._doc(web)
			tung.append(tw.ttt.so_tien_online(d, tw._snap(d)))
		if con > 0.5 and r.trang_thai not in cua_don.t.DA_HUY and not frappe.db.exists("Sales Invoice", {"custom_pancake_id": r.name, "docstatus": 1}):
			# Đơn trang bánh có sổ thu riêng: sổ đó cũng phải đang chờ chuyển khoản đúng số này.
			nhan = 1 if not web or tw.cho_ck(web, con) else 0
		ra.append({"ma": r.name, "con": con, "tung": [x or 0 for x in tung], "stk": stk, "stk_luc": get_datetime(r.stk_rieng_luc), "nhan": nhan})
	return ra


def cua(ma):
	"""Số đơn đang cầm. Rỗng khi chưa cấp, số đã sang đơn khác, hay số bị bỏ khỏi danh sách."""
	from vagabond import cua_don

	stk = frappe.db.get_value(cua_don.DT, ma, "stk_rieng") if cua_don.la_ma(ma) else ""
	if not stk or stk not in ds_so():
		return ""
	return stk if nguoi_cam(_dons([stk])).get(stk, {}).get("ma") == ma else ""


def cap(ma):
	"""Số của đơn, chưa có thì cấp. Rỗng khi hết số. Bên gọi commit, và chưa ghi gì trước đó trong cùng giao dịch: ở đây
	khoá dòng cấu hình rồi đọc khoá sổ đơn, bên gọi đang giữ một dòng sổ đơn thì hai lượt có thể khoá chéo nhau."""
	from vagabond import cua_don, tai_khoan

	so = ds_so()
	if not so or not cua_don.la_ma(ma):
		return ""
	co = cua(ma)
	if co:
		return co
	# Hai đơn xin số cùng lúc: xếp hàng ở dòng cấu hình, rồi đọc bản hiện tại.
	frappe.db.sql("select value from `tabSingles` where doctype='Vagabond Settings' and field=%s for update", (tai_khoan.TRUONG,))
	# Lượt khác vừa cấp cho chính đơn này trong lúc mình chờ thì giữ số đó, không ghi đè (Codex #1137).
	rieng = frappe.db.sql("select stk_rieng from `tab%s` where name=%%s lock in share mode" % cua_don.DT, (ma,))
	rieng = rieng[0][0] if rieng else ""
	dons = _dons(so, khoa=True)
	if rieng:
		# Số đã sang đơn khác thì không lấy lại: ghi mốc cấp mới là mất căn cứ xét khoản về trước đó (Codex #1137).
		return rieng if nguoi_cam(dons).get(rieng, {}).get("ma") == ma else ""
	stk = chon_so(so, dons, now_datetime())
	if stk:
		frappe.db.set_value(cua_don.DT, ma, {"stk_rieng": stk, "stk_rieng_luc": now_datetime()}, update_modified=False)
	return stk


def ap(tk, ma, cap_moi=False):
	"""Tài khoản dựng mã QR của đơn: số riêng nếu có, không thì đúng tài khoản chung đưa vào."""
	try:
		stk = cap(ma) if cap_moi else cua(ma)
	except Exception:
		frappe.log_error(title="Số tài khoản riêng của đơn", message=frappe.get_traceback())
		stk = ""
	if not stk:
		return tk
	from vagabond import tai_khoan

	return dict(tk or {}, bank=NGAN_HANG, bin=tai_khoan.bin_cho(NGAN_HANG), stk=stk)


def cap_don_web(d):
	"""Đơn trang bánh trả chuyển khoản: cấp số ngay khi đơn được nhận, để biên nhận của khách chỉ việc đọc. Gọi SAU commit."""
	if d.get("trang_thai") != "Da nhan" or d.get("thanh_toan") != "bank":
		return
	try:
		cap(d.get("pancake_id"))
		frappe.db.commit()
	except Exception:
		frappe.db.rollback()
		frappe.log_error(title="Số tài khoản riêng của đơn", message=frappe.get_traceback())


def so_trong(mo_ta, so):
	"""Khoản này vào số tài khoản ảo nào trong `so`. Rỗng khi không phải. THUẦN. Khớp trọn dấu, vì số này có thể là phần đầu của số kia."""
	from vagabond.doi_soat_ck import dau_tk

	tu = set(re.split(r"[^0-9A-Z]+", str(mo_ta or "").upper()))
	return next((x for x in so or [] if dau_tk(x) and dau_tk(x) in tu), "")
