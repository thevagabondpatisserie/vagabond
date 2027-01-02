# -*- coding: utf-8 -*-
"""v1144 Zalo riêng của một nhân viên trong Chat tư vấn khách: chỉ chính người đó xem được.

Anh Việt 28/12/2026: nối Zalo cá nhân đang chăm khách quen vào app, nhưng trong đó có tin riêng tư nên chỉ chủ số Zalo đọc
được, trên đúng tài khoản ERP của mình. Kênh zalo_rieng đi qua Pancake như Zalo cá nhân của tiệm; mọi luật khoá nằm ở đây:

1. Hội thoại mang ô chu_rieng, ghi lúc tạo, không đổi được. Cửa nào nhận mã hội thoại cũng gọi `kiem`; truy vấn danh sách
   loại kênh này trừ khi hỏi đúng tên chủ (hop_thu_thuan.dk_loc, gop_kenh). Desk, /api/resource, báo cáo đi qua hai hook quyền
   ở cuối tệp, chặn cả System Manager.
2. Chữ, tệp, tin trích, câu xem trước lưu dạng MÃ HOÁ bằng khoá của site, bên trong ghi tên chủ. Đọc thẳng bảng hay sửa ô
   chu_rieng sang tên khác đều không ra nội dung.
3. Trợ lý, gợi ý, học câu mẫu, tin tự động không chạm vào kênh này. Chuông chỉ rung máy của chủ (chuong_chat).
4. Đơn và hồ sơ khách dùng chung như thường: chủ nối hội thoại vào hồ sơ, lên đơn, người khác thấy đơn chứ không thấy chat.

Không chặn được: người giữ khoá site trên máy chủ, tài khoản Administrator đổi mã nguồn, người có quyền trang đó bên Pancake."""

import functools
import hashlib
import inspect
import json
import time

import frappe

from vagabond.pancake_tin_thuan import RIENG

DT_HT = "Vagabond Hoi Thoai"
DT_TIN = "Vagabond Tin Nhan"
DT_CD = "Vagabond Cai Dat Hop Thu"
DAU = "vgbmh1:"
# Tên chủ ghi trong bản mã của Mã truy cập trang: System Manager đọc ô khoá qua API chỉ thấy bản mã.
CHU_KHOA = "khoa:pancake"
O_KIN = ("noi_dung", "tep", "trich", "the_mon", "ban_tro_ly")
CHU_KHONG_DOC = "[Không đọc được tin này]"
CHU_CHAN = "Đây là chat Zalo riêng, chỉ chủ số Zalo xem được trên tài khoản của mình. Đơn và hồ sơ khách vẫn xem như thường."


# ---------------------------------------------------------------- ai là chủ

def nguoi_xem():
	"""Tài khoản đang xem, để so với chủ. Quản trị đang đăng nhập hộ thì không tính là chủ."""
	ss = frappe.session
	if (getattr(ss, "data", None) or {}).get("impersonated_by"):
		return ""
	u = ss.user or ""
	return "" if u == "Guest" else u


def la_rieng(h):
	return bool(h) and h.get("kenh") == RIENG


def chu_cua(ht):
	"""Chủ của hội thoại riêng ("" khi hỏng dữ liệu: không ai xem được); None khi là chat chung hay không có."""
	h = frappe.db.get_value(DT_HT, ht, ["kenh", "chu_rieng"], as_dict=True) if ht else None
	return (h.get("chu_rieng") or "") if la_rieng(h) else None


def kiem_chu(chu):
	if chu is not None and (not chu or chu != nguoi_xem()):
		frappe.throw(CHU_CHAN, frappe.PermissionError, title="Chat riêng")


def kiem(ht):
	"""Chặn ở máy chủ: hội thoại riêng chỉ chủ đi tiếp. Mã phải là chữ: gửi lên một bộ lọc thay cho mã là lách được."""
	if not ht:
		return
	if not isinstance(ht, str):
		frappe.throw("Mã hội thoại không hợp lệ.")
	kiem_chu(chu_cua(ht))


def kiem_tin(tin):
	"""Như trên, khi màn gửi lên mã tin nhắn."""
	if tin and not isinstance(tin, str):
		frappe.throw("Mã tin không hợp lệ.")
	kiem(frappe.db.get_value(DT_TIN, tin, "hoi_thoai") if tin else None)


def la_chu(c):
	"""Người đang xem là chủ Zalo riêng khai ở Kết nối kênh."""
	return bool(c.get("zcr_chu")) and c.get("zcr_chu") == nguoi_xem()


def thay_kenh(c):
	"""Chip lọc Zalo riêng: chủ hiện tại, hoặc người còn chat riêng cũ của mình."""
	toi = nguoi_xem()
	return bool(toi) and (la_chu(c) or bool(frappe.db.exists(DT_HT, {"chu_rieng": toi})))


def ht_cung_khach(ht, khach, so):
	"""Hội thoại cùng hồ sơ khách để đọc chung (kênh, ghi chú nội bộ). Chat riêng chỉ hiện ở chính nó."""
	ds = frappe.get_all(DT_HT, filters={"khach": khach, "kenh": ["!=", RIENG]}, pluck="name", order_by="tin_cuoi_luc desc",
		limit_page_length=so) if khach else []
	return list(ds) if ht in ds else [ht] + list(ds)


def khoa_ht(kenh, ma_kenh, ma_khach, chu=None):
	"""Khoá hội thoại. Kênh riêng kèm dấu của chủ: đổi chủ thì khách cũ thành hội thoại mới, không rơi vào chat của chủ trước."""
	from vagabond.hop_thu_thuan import khoa_hoi_thoai

	k = khoa_hoi_thoai(kenh, ma_kenh, ma_khach)
	if kenh != RIENG:
		return k
	chu = chu or frappe.db.get_single_value(DT_CD, "zcr_chu") or ""
	return "%s:%s" % (k, hashlib.sha256(chu.encode("utf-8")).hexdigest()[:8])


# ---------------------------------------------------------------- mã hoá

def dong(chu_goc, chu):
	"""Mã hoá một ô của hội thoại riêng, buộc vào tên chủ. Ô trống giữ trống."""
	if not chu_goc:
		return ""
	from frappe.utils.password import encrypt

	return DAU + encrypt(json.dumps([chu, str(chu_goc)], ensure_ascii=False))


def mo_chu(v, chu):
	"""Giải mã cho đúng chủ. Ô không mã hoá trả nguyên; sai chủ hay hỏng khoá thì trả câu báo, không ném lỗi."""
	if not str(v or "").startswith(DAU):
		return v
	from frappe.utils.password import decrypt

	try:
		ai, chu_goc = json.loads(decrypt(str(v)[len(DAU):]))
	except Exception:
		frappe.clear_messages()
		return CHU_KHONG_DOC
	return chu_goc if chu and ai == chu else CHU_KHONG_DOC


def mo_dong(ds, chu=None):
	"""Giải mã tại chỗ các ô kín của danh sách dòng tin. chu trống: người đang xem."""
	for x in ds:
		for o in O_KIN:
			if str(x.get(o) or "").startswith(DAU):
				ro = mo_chu(x[o], chu or nguoi_xem())
				# Đường dẫn tệp, tin trích, thẻ món là dữ liệu máy đọc: hỏng thì để trống.
				x[o] = "" if ro == CHU_KHONG_DOC and o != "noi_dung" else ro
	return ds


def dong_tin(d):
	"""before_insert của Vagabond Tin Nhan: MỘT chỗ mã hoá cho mọi đường ghi tin, kể cả dòng nội bộ của máy."""
	chu = chu_cua(d.hoi_thoai)
	d.chu_rieng = chu or None
	if chu is None:
		return
	for o in O_KIN:
		if d.get(o):
			d.set(o, dong(d.get(o), chu))


def giu_tin(d):
	"""validate của Vagabond Tin Nhan: tin riêng không chuyển sang hội thoại khác."""
	cu = None if d.is_new() else d.get_doc_before_save()
	if cu and cu.get("chu_rieng") and (cu.hoi_thoai != d.hoi_thoai or cu.chu_rieng != d.chu_rieng):
		frappe.throw("Tin ở chat riêng không chuyển được.", frappe.PermissionError)
	if d.get("chu_rieng"):
		for o in O_KIN:
			if d.get(o) and not str(d.get(o)).startswith(DAU):
				d.set(o, dong(d.get(o), d.chu_rieng))


def giu_hoi_thoai(d):
	"""validate của Vagabond Hoi Thoai: chat riêng luôn có chủ, và chủ hay kênh không đổi được."""
	cu = None if d.is_new() else d.get_doc_before_save()
	if d.kenh == RIENG and not d.chu_rieng:
		frappe.throw("Chat riêng phải có chủ.")
	if cu and RIENG in (cu.kenh, d.kenh) and (cu.kenh, cu.chu_rieng) != (d.kenh, d.chu_rieng):
		frappe.throw("Chat riêng không đổi chủ, không đổi kênh.", frappe.PermissionError)


def cap_tin_cuoi(cap, chu):
	"""Câu xem trước của chat riêng nằm ở ô mã hoá, ô tin_cuoi (ai xem bảng cũng thấy) để trống."""
	if chu is not None and "tin_cuoi" in cap:
		cap["tin_cuoi_kin"] = dong(cap["tin_cuoi"], chu)
		cap["tin_cuoi"] = ""
	return cap


# ---------------------------------------------------------------- tin vọng

def tin_cung_chu(loc, chu_tin, chu, so=30):
	"""Tên tin mới nhất khớp bộ lọc và cùng chữ, "" nếu không có. Bản mã mỗi lần mỗi khác nên phải mở ra rồi mới so."""
	for x in frappe.get_all(DT_TIN, filters=loc, fields=["name", "noi_dung"], order_by="luc desc", limit_page_length=so):
		if mo_chu(x.noi_dung, chu) == chu_tin:
			return x.name
	return ""


def bu(ma_tin, tin, ht=None):
	"""Tin Pancake đọc lại: bù link tệp (tệp gửi từ app không cất ở máy chủ) và phần trích còn trống.
	ht: tin vọng tới trước khi mình kịp ghi mã tin, chỉ gán khi đúng MỘT dòng tệp đang chờ link."""
	from frappe.utils import add_to_date, now_datetime

	r = frappe.db.get_value(DT_TIN, {"ma_tin": ma_tin}, ["name", "tep", "trich", "chu_rieng"], as_dict=True)
	if not r and ht and tin.get("tep"):
		cho = frappe.get_all(DT_TIN, filters={"hoi_thoai": ht, "chieu": "Ra", "loai": tin.get("loai"), "tep": ["is", "not set"],
			"trang_thai": ["in", ["Đang gửi", "Đã gửi"]], "nguon": "Sales", "luc": [">=", add_to_date(now_datetime(), minutes=-10)]},
			fields=["name", "tep", "trich", "chu_rieng"], limit_page_length=2)
		r = cho[0] if len(cho) == 1 else None
	if not r or not r.get("chu_rieng"):
		return
	chu, cap = r.chu_rieng, {}
	if tin.get("tep") and not r.get("tep"):
		cap["tep"] = dong(tin["tep"], chu)
	if tin.get("trich") and not r.get("trich"):
		cap["trich"] = dong(json.dumps(tin["trich"], ensure_ascii=False), chu)
	if cap:
		frappe.db.set_value(DT_TIN, r.name, cap, update_modified=False)


# ---------------------------------------------------------------- nhật ký lỗi

def _co_rieng():
	try:
		return bool(frappe.db.exists(DT_HT, {"chu_rieng": frappe.session.user}))
	except Exception:
		return True


def kin(ham):
	"""Bọc cửa nào mở nội dung chat riêng. Lỗi lạ của Frappe ghi Error Log kèm giá trị biến, tức là kèm cả tin nhắn, mà quản trị
	đọc được Error Log. Người có chat riêng gặp lỗi lạ thì chỉ ghi tên hàm và loại lỗi."""
	ten = set(inspect.signature(ham).parameters)

	@functools.wraps(ham)
	def chay(*a, **k):
		try:
			return ham(*a, **{x: v for x, v in k.items() if x in ten})
		except Exception as e:
			if (getattr(e, "http_status_code", None) or 500) < 500 or not _co_rieng():
				raise
			loai = type(e).__name__
		frappe.db.rollback()
		frappe.log_error(title="Chat riêng: thao tác bị lỗi", message="%s: %s" % (ham.__name__, loai))
		frappe.db.commit()
		frappe.throw("Hệ thống chưa làm được việc này. Thử lại sau ít phút, vẫn lỗi thì báo quản trị hệ thống.")
	return chay


# ---------------------------------------------------------------- cài đặt

def lam_chu_duoc(u):
	"""Tài khoản đang dùng và có vai xem Chat tư vấn khách. MỘT nguồn cho lúc chọn chủ và lúc rung chuông riêng."""
	from vagabond.hop_thu_khach import VAI_XEM

	return bool(u) and u not in ("Administrator", "Guest") and bool(frappe.db.exists("User", {"name": u, "enabled": 1})) and bool(set(VAI_XEM) & set(frappe.get_roles(u)))


def kiem_nguoi(u):
	"""Chủ mà không mở được Chat tư vấn khách thì tin vào không ai đọc được."""
	if u and not lam_chu_duoc(u):
		frappe.throw("Tài khoản chủ Zalo riêng phải đang dùng và có vai Sales.")


def duoc_doi_chu(chu):
	"""Đã có chat riêng thì chỉ chính chủ nhường được, trừ khi tài khoản chủ đã khoá (người đó nghỉ)."""
	return not chu or chu == nguoi_xem() or not frappe.db.exists(DT_HT, {"chu_rieng": chu}) or not frappe.db.get_value("User", chu, "enabled")


def giu_cai_dat(d):
	"""validate của Cài đặt Chat tư vấn khách. Đổi chủ thì chat cũ vẫn thuộc chủ cũ, chủ mới chỉ nhận tin từ lúc
	đổi. Mã truy cập mã hoá thêm một lớp trước khi vào ô khoá."""
	cu = d.get_doc_before_save()
	truoc = (cu.get("zcr_chu") if cu else "") or ""
	if (d.get("zcr_chu") or "") != truoc:
		kiem_nguoi(d.get("zcr_chu"))
		if not duoc_doi_chu(truoc):
			frappe.throw("Zalo riêng đang có chủ. Chỉ chủ số Zalo đổi được, trên tài khoản của mình.", frappe.PermissionError)
		d.pc_zcr_tu, d.pc_zcr_moc = int(time.time()), 0
	# v1192: số Zalo giám đốc đọc ở màn Hôm nay thì không được đưa vào Madeleine.
	from vagabond.pancake_tin_thuan import O_TRANG

	moi = [str(d.get(o) or "").strip() for o in O_TRANG if d.get(o) and d.get(o) != (cu.get(o) if cu else None)]
	if moi and frappe.db.get_single_value("Vagabond Zalo Giam Doc", "trang") in moi:
		frappe.throw("Số Zalo này đang dùng riêng ở màn Hôm nay của giám đốc, không nối vào Madeleine được.")
	ma = str(d.get("pc_zcr_ma") or "")
	if ma and ma.strip("*") and not ma.startswith(DAU):
		d.pc_zcr_ma = dong(ma, CHU_KHOA)


# ---------------------------------------------------------------- quyền trên Desk, API, báo cáo

def dieu_kien_ht(user=None):
	return _dieu_kien(DT_HT, "kenh", user)


def dieu_kien_tin(user=None):
	return _dieu_kien(DT_TIN, "", user)


def _dieu_kien(dt, kenh, user):
	u = _nguoi_hoi(user)
	chung = "ifnull(`tab%s`.chu_rieng, '') = ''" % dt + (" and `tab%s`.%s != '%s'" % (dt, kenh, RIENG) if kenh else "")
	return "((%s) or `tab%s`.chu_rieng = %s)" % (chung, dt, frappe.db.escape(u)) if u else "(%s)" % chung


def _nguoi_hoi(user):
	"""Người đang hỏi quyền; đang đăng nhập hộ thì rỗng, như mọi cửa khác."""
	return nguoi_xem() if not user or user == frappe.session.user else user


def co_quyen(doc, ptype=None, user=None):
	"""has_permission: trả False là chặn, kể cả System Manager; True không cấp thêm quyền vai."""
	chu = doc.get("chu_rieng") or ""
	if not chu and doc.get("kenh") != RIENG:
		return True
	return bool(chu) and chu == _nguoi_hoi(user)
