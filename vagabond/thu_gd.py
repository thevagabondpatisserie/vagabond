# -*- coding: utf-8 -*-
"""v1213 Thư của giám đốc: đọc hộp thư riêng qua IMAP, tóm tắt mỗi sáng, tìm và đọc thư ngay trên màn Hôm nay (phần chạm hệ).

Anh Việt 29/12/2026: "em cho anh chỗ nhập mật khẩu, em đọc luôn", "em đưa vào erp mà đọc luôn", đọc mail mỗi ngày.

KHOÁ RIÊNG TƯ
1. Chỉ chủ hộp thư, tức tài khoản có vai Giám đốc đã khai, thấy phần này. Người khác hỏi thì hệ thống trả về rỗng.
2. Không dùng Email Account của ERPNext: thư kéo về đó thành Communication, vai khác đọc được, và thư bị đánh dấu đã đọc.
3. Thư KHÔNG lưu trên hệ thống. Chỉ lưu bản tóm tắt gần nhất và mật khẩu, đều MÃ HOÁ kèm tên chủ (chat_rieng.dong). Tắt là xoá cả hai.
4. Chỉ đọc: mở thư mục ở chế độ readonly và lấy thư bằng BODY.PEEK. Không có đường gửi, xoá hay chuyển thư.
5. Nhật ký lỗi chỉ ghi loại lỗi. Chuông điện thoại chỉ ghi số thư, không ghi nội dung.
Không chặn được: người giữ khoá site trên máy chủ. Phần đầu của thư mới có gửi cho mô hình AI để tóm tắt."""

import functools
import json
import re
import time

import frappe
from frappe.utils import add_to_date, cint, get_datetime, now_datetime

from vagabond import chat_rieng, thu_gd_thuan as T

DT = "Vagabond Thu Giam Doc"
KHOA = "vgb_thu_gd"
VAI = "Giám đốc"
CHU_KHOA = "khoa:thu_gd"
HET_GIO = 25
TRAN_TIM = 35
GIO_TIM = 55
TRAN_DOC = 120
CHO_KHOA = 180
BYTE_TOM = 60000
BYTE_XEM = 3000000


class LoiHop(Exception):
	"""Lỗi hộp thư đã viết thành câu cho người dùng, không kèm nội dung thư."""


# ---------------------------------------------------------------- khoá

def _kin(ham):
	"""Lỗi lạ của Frappe ghi Error Log kèm giá trị biến, tức kèm mật khẩu hay thư. Ở đây chỉ ghi tên hàm và loại lỗi."""
	@functools.wraps(ham)
	def chay_(*a, **k):
		k.pop("cmd", None)
		bao = "Hệ thống chưa làm được việc này. Thử lại sau ít phút."
		try:
			return ham(*a, **k)
		except LoiHop as e:
			bao = str(e)
		except Exception as e:
			if (getattr(e, "http_status_code", None) or 500) < 500:
				raise
			loai = type(e).__name__
			frappe.db.rollback()
			frappe.log_error(title="Thư giám đốc: thao tác bị lỗi", message="%s: %s" % (ham.__name__, loai))
			frappe.db.commit()
		frappe.throw(bao)
	return chay_


def _cd():
	return frappe.get_doc(DT)


def _duoc_khai(u):
	return bool(u) and VAI in frappe.get_roles(u)


def _chu_con_dung(u):
	return bool(u) and bool(cint(frappe.db.get_value("User", u, "enabled"))) and _duoc_khai(u)


def _la_chu(c):
	return bool(c.get("chu")) and c.get("chu") == chat_rieng.nguoi_xem() and _duoc_khai(c.get("chu"))


def _kiem():
	c = _cd()
	if not _la_chu(c):
		frappe.throw("Phần này chỉ chủ hộp thư mở được.", frappe.PermissionError)
	if not cint(c.bat):
		frappe.throw("Hộp thư đang tắt. Nhập lại mật khẩu để bật.")
	return c


def _mat_khau(c):
	from vagabond.lib import key

	v = key(c, "ma")
	mk = chat_rieng.mo_chu(v, CHU_KHOA) if v.startswith(chat_rieng.DAU) else ""
	return "" if mk == chat_rieng.CHU_KHONG_DOC else mk


def _mo_kin(c):
	try:
		d = json.loads(chat_rieng.mo_chu(c.get("kin"), c.get("chu")) or "{}")
	except ValueError:
		return {}
	return d if isinstance(d, dict) else {}


# ---------------------------------------------------------------- hộp thư

def _noi(dia_chi, mat_khau):
	"""Đăng nhập máy chủ thư của tên miền. Máy chủ lấy từ hộp thư cùng tên miền đã khai trong ERP, người dùng không phải biết."""
	import imaplib

	from vagabond.doi_soat_thu import chon_may_chu, ly_do_imap

	hop = frappe.get_all("Email Account", fields=["email_id", "email_server", "incoming_port"], limit_page_length=0)
	may, cong = chon_may_chu(dia_chi, "", 0, hop)
	if not may:
		raise LoiHop("Hệ thống chưa biết máy chủ thư của địa chỉ này. Chỉ nối được hộp thư theo tên miền của tiệm.")
	if not mat_khau:
		raise LoiHop("Chưa có mật khẩu hộp thư.")
	try:
		m = imaplib.IMAP4_SSL(may, cong, timeout=HET_GIO)
	except Exception as e:
		raise LoiHop("Chưa nối được hộp thư: " + ly_do_imap(e)) from None
	try:
		# Mật khẩu có dấu: LOGIN của imaplib chỉ nhận ASCII, AUTHENTICATE PLAIN nhận mọi chữ.
		if mat_khau.isascii():
			m.login(dia_chi, mat_khau)
		else:
			m.authenticate("PLAIN", lambda _x: ("\0%s\0%s" % (dia_chi, mat_khau)).encode("utf-8"))
	except Exception as e:
		_dong_hop(m)
		raise LoiHop("Chưa đăng nhập được: " + ly_do_imap(e)) from None
	return m


def _dong_hop(m):
	try:
		m.logout()
	except Exception:
		pass


def _hop(c, viec):
	"""Mở hộp thư, làm việc, luôn đóng. Lỗi đường truyền thành câu gọn, không lộ chi tiết thư."""
	m = _noi(c.dia_chi, _mat_khau(c))
	try:
		return viec(m)
	except (OSError, m.error) as e:
		# Câu gốc của imaplib có thể kèm một đoạn thư nên không đưa ra màn hay vào bảng.
		raise LoiHop("Hộp thư đang lỗi: " + ("máy chủ thư trả lời quá chậm." if isinstance(e, TimeoutError) else "mất kết nối tới máy chủ thư.") + " Thử lại sau ít phút.") from None
	finally:
		_dong_hop(m)


def _cac_thu_muc(m):
	kq, du = m.list()
	ds = T.doc_thu_muc(du) if kq == "OK" else []
	if not ds:
		raise LoiHop("Hộp thư không trả danh sách thư mục.")
	return ds


def _mo_tm(m, ma):
	return m.select(T.trich_ten(ma), readonly=True)[0] == "OK"


def _mo_du(m, ma):
	"""Thư mục của bản tóm tắt: không mở được thì cả lượt là hỏng, để mốc đọc không trôi qua thư bị sót."""
	if not _mo_tm(m, ma):
		raise LoiHop("Chưa mở được Hộp thư đến hoặc Spam. Hệ thống sẽ thử lại.")


def _uid(m, *dk):
	kq, du = m.uid("SEARCH", *dk)
	if kq != "OK":
		raise LoiHop("Hộp thư không trả kết quả tìm.")
	return sorted((int(x) for x in (du[0] or b"").split()), reverse=True)


def _luc(dau):
	"""Giờ máy chủ nhận thư, theo giờ của hệ thống."""
	import imaplib

	t = imaplib.Internaldate2tuple(dau or b"")
	return add_to_date(now_datetime(), seconds=-int(time.time() - time.mktime(t))) if t else None


def _nap(m, uids, phan):
	du = []
	for i in range(0, len(uids), 500):
		kq, d = m.uid("FETCH", ",".join(str(x) for x in uids[i:i + 500]), "(%s)" % phan)
		if kq != "OK":
			raise LoiHop("Hộp thư không trả nội dung thư.")
		du += list(d or []) + [b""]
	return du


def _gio(m, uids):
	"""[(uid, giờ nhận)] mới nhất trước. Thư cũ chuyển vào thư mục có mã mới hơn nên không được xếp theo mã."""
	ra = []
	for x in _nap(m, uids, "UID INTERNALDATE"):
		u = re.search(rb"\bUID (\d+)", x) if isinstance(x, bytes) else None
		luc = _luc(x) if u else None
		if luc:
			ra.append((int(u.group(1)), luc))
	return sorted(ra, key=lambda x: (x[1], x[0]), reverse=True)


def _lay(m, uids, phan):
	"""[(uid, giờ nhận, bytes)] theo thứ tự uids."""
	du, co = _nap(m, uids, "UID INTERNALDATE " + phan), {}
	for i, x in enumerate(du):
		if not (isinstance(x, tuple) and len(x) > 1):
			continue
		sau = du[i + 1] if i + 1 < len(du) and isinstance(du[i + 1], bytes) else b""
		dau = x[0] + b" " + sau
		u = re.search(rb"\bUID (\d+)", dau)
		if u:
			co[int(u.group(1))] = (_luc(dau), x[1])
	return [(u,) + co[u] for u in uids if u in co]


# ---------------------------------------------------------------- tóm tắt mỗi sáng

def chay_sang():
	"""Mỗi giờ từ 7 tới 12 giờ: sáng nay chưa tóm tắt xong thì làm, xong rồi thì dừng ngay. Hỏng giờ này còn giờ sau."""
	if frappe.flags.get("vagabond_kiem_that") or not cint(frappe.db.get_single_value(DT, "bat")):
		return 0
	if str(frappe.db.get_single_value(DT, "sang_luc") or "")[:10] == str(now_datetime())[:10]:
		return 0
	return chay(1)


def chay(sang=0):
	"""Một lượt tóm tắt. Khoá có tên để lịch và nút Đọc lại ngay không chạy chồng; lượt người bấm thì chờ lượt đang chạy xong."""
	khoa = ("%s:%s" % (KHOA, frappe.local.site))[:64]
	if not cint((frappe.db.sql("select get_lock(%s, %s)", (khoa, 0 if sang else CHO_KHOA)) or [[0]])[0][0]):
		return 0
	try:
		return _mot_luot(sang)
	except Exception as e:
		frappe.db.rollback()
		if not isinstance(e, LoiHop):
			frappe.log_error(title="Thư giám đốc: lượt đọc bị lỗi", message="Loại lỗi: %s" % type(e).__name__)
		frappe.db.set_single_value(DT, "loi", (str(e) if isinstance(e, LoiHop) else "Hệ thống chưa đọc được thư. Bấm Đọc lại ngay.")[:140], update_modified=False)
		frappe.db.commit()
		return 0
	finally:
		frappe.db.sql("select release_lock(%s)", (khoa,))


def _thu_moi(m, tu):
	"""(thư nhận sau mốc ở Hộp thư đến và Spam mới nhất trước, số thư bị bỏ vì quá nhiều)."""
	from vagabond.hoa_don_thu import ngay_imap

	ra, han = [], time.monotonic() + TRAN_DOC
	cac = [x for x in _cac_thu_muc(m) if x["loai"] in ("den", "spam")]
	if not any(x["loai"] == "den" for x in cac):
		raise LoiHop("Không thấy Hộp thư đến trong hộp thư.")
	for tm in cac:
		_mo_du(m, tm["ma"])
		# SINCE chỉ tính theo ngày của máy chủ: lùi thêm một ngày rồi lọc lại theo giờ.
		for u, luc in _gio(m, _uid(m, "SINCE", ngay_imap(str(add_to_date(tu, days=-1))[:10]))):
			if luc > tu:
				ra.append({"tm": tm["ma"], "uid": u, "gio": luc, "luc": str(luc)[:16], "spam": 1 if tm["loai"] == "spam" else 0})
	ra.sort(key=lambda x: x["gio"], reverse=True)
	chon, dang = ra[:T.SO_TOM], None
	for x in sorted(chon, key=lambda x: x["tm"]):
		if time.monotonic() > han:
			raise LoiHop("Hộp thư trả lời quá chậm.")
		if x["tm"] != dang:
			dang = x["tm"]
			_mo_du(m, dang)
		d = _lay(m, [x["uid"]], "BODY.PEEK[]<0.%d>" % BYTE_TOM)
		if d:
			x.update(T.tach_thu(d[0][2]))
	# Thư vừa bị chuyển hay xoá giữa lượt thì không có nội dung: bỏ, không hiện dòng rỗng.
	return [x for x in chon if "tieu_de" in x], len(ra) - len(chon)


def _ai(nd):
	import requests

	from vagabond import mo_hinh_ai, tro_ly
	from vagabond.lib import cfg, key

	khoa = key(cfg(), "tro_ly_khoa")
	if not khoa:
		return ""
	try:
		r, _m = mo_hinh_ai.goi(requests, khoa, mo_hinh_ai.MO_HINH_MAC_DINH, lambda m: mo_hinh_ai.than_yeu_cau(m, T.LUAT_TOM, nd, 8000), 90, tro_ly.API, viec="thu_giam_doc")
		return mo_hinh_ai.doc_chu(r.json()) if r.status_code < 400 else ""
	except Exception:
		# Không ghi vết: vết lỗi có thể mang nội dung thư. Thư chưa tóm tắt vẫn hiện trên màn.
		return ""


def _mot_luot(sang):
	c = _cd()
	if not cint(c.bat) or not _chu_con_dung(c.chu):
		return 0
	nay = now_datetime()
	# Lượt sáng lấy thư từ lượt sáng trước. Đọc lại trong ngày giữ nguyên mốc của bản đang hiện, để thư buổi sáng không biến mất.
	cu = c.sang_luc if sang else c.moc
	tu = max(get_datetime(cu) if cu else add_to_date(nay, days=-1), add_to_date(nay, days=-T.LUI_TOI_DA))
	ds, bo = _hop(c, lambda m: _thu_moi(m, tu))
	frappe.db.commit()
	tom = T.doc_tom(_ai(T.loi_nguoi(ds)), len(ds)) if ds else {}
	thu = T.xep(ds, tom)
	# Đọc và tóm tắt mất cả phút: đọc lại Cài đặt dưới khoá, vừa tắt hay đổi hộp thì bỏ bản này.
	frappe.db.sql("select value from tabSingles where doctype = %s for update", (DT,))
	m = _cd()
	if not cint(m.bat) or (m.chu, m.dia_chi) != (c.chu, c.dia_chi):
		frappe.db.commit()
		return 0
	kin = {"ds": [x for x in thu if x["muc"] != T.DE_BIET], "de_biet": len([x for x in thu if x["muc"] == T.DE_BIET]), "bo": bo}
	if sang:
		frappe.db.set_single_value(DT, "sang_luc", nay, update_modified=False)
	for o, v in (("kin", chat_rieng.dong(json.dumps(kin, ensure_ascii=False), c.chu)), ("moc", tu), ("xong_luc", nay), ("loi", "")):
		frappe.db.set_single_value(DT, o, v, update_modified=False)
	frappe.db.commit()
	so = len([x for x in thu if x["muc"] == T.XU_LY])
	if sang and so:
		from vagabond import thong_bao

		thong_bao.gui(c.chu, "%d thư cần xử lý" % so, "Mở Hôm nay của giám đốc để đọc tóm tắt.", "/hom-nay-giam-doc", tag="thu-giam-doc")
	return len(ds) or 1


# ---------------------------------------------------------------- màn Hôm nay của giám đốc

def _goi_man(c):
	if not _la_chu(c):
		# Chưa ai khai, hay chủ cũ đã nghỉ: giám đốc thì được mời khai; mọi người khác không biết phần này có tồn tại.
		return {"khai": 1} if not _chu_con_dung(c.get("chu")) and _duoc_khai(chat_rieng.nguoi_xem()) else None
	d = _mo_kin(c)
	return {"bat": cint(c.bat), "dia_chi": c.dia_chi or "", "luc": str(c.xong_luc or "")[:16], "tu": str(c.moc or "")[:16], "loi": c.loi or "", "ds": d.get("ds") or [],
		"de_biet": cint(d.get("de_biet")), "bo": cint(d.get("bo"))}


@frappe.whitelist()
@_kin
def cho_man():
	"""Khối Thư của màn Hôm nay. None khi người xem không phải chủ hộp thư."""
	return _goi_man(_cd())


def _xep_hang():
	frappe.enqueue("vagabond.thu_gd.chay", queue="long", timeout=900, enqueue_after_commit=True, sang=0)


@frappe.whitelist(methods=["POST"])
@_kin
def luu(dia_chi=None, mat_khau=None):
	"""Đăng nhập thử TRƯỚC, đúng mới lưu. Người khai đầu tiên là chủ; chủ còn làm thì người khác không giành được."""
	u = chat_rieng.nguoi_xem()
	if not _duoc_khai(u):
		frappe.throw("Phần này chỉ dành cho giám đốc.", frappe.PermissionError)
	dia = dia_chi.strip().lower() if isinstance(dia_chi, str) else ""
	mk = mat_khau.strip("\r\n") if isinstance(mat_khau, str) else ""
	if not re.fullmatch(r"[a-z0-9._%+-]+@[a-z0-9-]+(\.[a-z0-9-]+)+", dia):
		frappe.throw("Địa chỉ hộp thư chưa đúng.")
	_giu_chu(_cd(), u)
	if not mk:
		frappe.throw("Nhập mật khẩu hộp thư.")
	_dong_hop(_noi(dia, mk))
	frappe.db.sql("select value from tabSingles where doctype = %s for update", (DT,))
	d = _cd()
	_giu_chu(d, u)
	if (d.chu, d.dia_chi) != (u, dia):
		d.kin, d.moc, d.xong_luc, d.sang_luc = "", None, None, None
	d.chu, d.dia_chi, d.ma, d.bat, d.loi = u, dia, chat_rieng.dong(mk, CHU_KHOA), 1, ""
	d.flags.vgb_thu_gd = True
	d.save(ignore_permissions=True)
	_xep_hang()
	frappe.db.commit()
	return _goi_man(_cd())


def _giu_chu(d, u):
	if d.chu and d.chu != u and _chu_con_dung(d.chu):
		frappe.throw("Phần này chỉ chủ hộp thư mở được.", frappe.PermissionError)


@frappe.whitelist(methods=["POST"])
@_kin
def tat():
	"""Tắt là xoá mật khẩu và bản tóm tắt."""
	if not _la_chu(_cd()):
		frappe.throw("Phần này chỉ chủ hộp thư mở được.", frappe.PermissionError)
	frappe.db.sql("select value from tabSingles where doctype = %s for update", (DT,))
	d = _cd()
	d.bat, d.ma, d.kin, d.loi, d.moc, d.xong_luc, d.sang_luc = 0, "", "", "", None, None, None
	d.flags.vgb_thu_gd = True
	d.save(ignore_permissions=True)
	frappe.db.commit()
	return _goi_man(_cd())


@frappe.whitelist(methods=["POST"])
@_kin
def doc_lai():
	"""Nút Đọc lại ngay: xếp một lượt tóm tắt, không rung điện thoại."""
	_kiem()
	_xep_hang()
	frappe.db.commit()
	return {"ok": 1}


@frappe.whitelist(methods=["POST"])
@_kin
def tim(q=None):
	"""Tìm trong mọi thư mục, kể cả Spam và Thùng rác, thư mới nhất trước. Không lưu lại gì."""
	chu, loi = T.ma_tim(q)
	if loi:
		frappe.throw(loi)
	return _hop(_kiem(), lambda m: _tim(m, chu))


def _tim(m, chu):
	ra, tong, het, han = [], 0, 1, time.monotonic() + TRAN_TIM
	# Tìm chữ trong thân thư lâu hơn các lệnh khác.
	m.sock.settimeout(GIO_TIM)
	for tm in _cac_thu_muc(m):
		if time.monotonic() > han:
			het = 0
			break
		try:
			if not _mo_tm(m, tm["ma"]):
				het = 0
				continue
			# Chữ tìm đi bằng literal nên dấu ngoặc hay xuống dòng không thành lệnh IMAP.
			m.literal = chu.encode("utf-8")
			uids = _uid(m, "CHARSET", "UTF-8", "TEXT")
			ds = _lay(m, [x[0] for x in _gio(m, uids)[:T.SO_TIM]], "BODY.PEEK[HEADER.FIELDS (FROM SUBJECT)]")
		except (OSError, m.error):
			# Thư mục lớn quá giờ: đưa phần đã tìm được và nói rõ là chưa hết.
			if not ra:
				raise
			het = 0
			break
		tong += len(uids)
		for u, luc, tho in ds:
			d = T.tach_thu(tho)
			ra.append({"tm": tm["ma"], "uid": u, "ten": d["ten"], "tieu_de": d["tieu_de"], "luc": luc, "muc_thu": tm["ten"], "spam": 1 if tm["loai"] == "spam" else 0})
	# Xếp chung theo giờ đủ giây, chỉ rút gọn sau khi đã chọn.
	ra.sort(key=lambda x: x["luc"], reverse=True)
	return {"q": chu, "ds": [dict(x, luc=str(x["luc"])[:16]) for x in ra[:T.SO_TIM]], "tong": tong, "het": het}


@frappe.whitelist(methods=["POST"])
@_kin
def xem(tm=None, uid=None):
	"""Đọc một thư. Thư không bị đánh dấu đã đọc."""
	c, u = _kiem(), cint(uid)
	if not isinstance(tm, str) or u <= 0:
		frappe.throw("Không tìm thấy thư này.")
	return _hop(c, lambda m: _xem(m, tm, u))


def _xem(m, tm, u):
	muc = next((x for x in _cac_thu_muc(m) if x["ma"] == tm), None)
	d = _lay(m, [u], "BODY.PEEK[]<0.%d>" % BYTE_XEM) if muc and _mo_tm(m, tm) else []
	if not d:
		raise LoiHop("Thư này đã được chuyển hoặc xoá khỏi hộp thư. Tìm lại theo tiêu đề.")
	return dict(T.tach_thu(d[0][2]), luc=str(d[0][1] or "")[:16], muc_thu=muc["ten"], spam=1 if muc["loai"] == "spam" else 0)
