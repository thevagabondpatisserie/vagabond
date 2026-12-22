# -*- coding: utf-8 -*-
"""v967 bot Zalo hỗ trợ nhân viên: trả lời cách dùng app, đọc ảnh, chuyển việc cần quyết cho giám đốc.

Anh Việt 22/12/2026 muốn một bot Zalo thay anh hỗ trợ công việc trên app, cả tiệm nhắn vào được, gửi được
ảnh. Zalo cá nhân không có đường chính thức cho máy trả lời, nên dùng bot Zalo tiệm đang có.

MỘT TIN ĐI QUA ĐÂU
- kenh_zalo.nhan nhận tin, gọi nhan_tin(): lọc người, chống Zalo gọi lại, giữ ảnh, rồi xếp tra_loi() chạy nền.
- tra_loi() cho mô hình rẻ đọc tin và ảnh (LUAT_HIEU), rồi:
  - câu về cách dùng app: tro_ly.tra_cuu, cùng sổ tay, cùng ba lớp chặn, cùng hạn mức với trợ lý trong app;
  - câu xin duyệt, lương, giá, chính sách, hay sổ tay chưa có: nhắn riêng giám đốc. Bot không tự quyết.
- Giám đốc nhắn "#12 ..." thì bot gửi câu đó vào chat riêng của người hỏi.

AI ĐƯỢC HỎI: người đã nối Zalo với tài khoản app (Vagabond Zalo Rieng), tài khoản còn bật, là người của tiệm.
Tắt công tắc trong Cài đặt, Trợ lý thì mọi thứ trở lại như trước v967: không đọc, không lưu nội dung tin.
"""

import base64
import re
import time
from urllib.parse import urlparse

import frappe
from frappe.utils import cint

from vagabond import zalo_tro_ly_thuan as T

S = "Vagabond Settings"
NOI = "Vagabond Zalo Rieng"
# Ảnh gửi trước, câu hỏi nhắn sau: ghép trong 10 phút. Câu hỏi trước, ảnh sau: ghép trong 2 phút.
GIU_ANH = 10 * 60
GIU_CAU = 2 * 60
GIU_NGU_CANH = 15 * 60
GIU_MA_TIN = 24 * 3600
NHAC_THUA = 10 * 60
ANH_TOI_DA = 10 * 1024 * 1024
ANH_GUI_MO_HINH = 3 * 1024 * 1024
CHO_HIEU = 25
CHO_DUYET, DA_TRA_LOI, CHUA_CHUYEN = "Chờ giám đốc", "Đã trả lời", "Chưa chuyển được"


def dang_bat():
	return bool(cint(frappe.db.get_single_value(S, "tro_ly_zalo_bat")))


def _khoa(loai, tin):
	return "vgb_ztl_%s:%s:%s" % (loai, tin["chat_id"], tin["nguoi"])


def nguoi_cua(chat_id):
	"""Tài khoản đã nối Zalo này, còn bật, là người của tiệm (cùng phép với màn Sổ tay); None nếu không."""
	from vagabond.nguoi_dung import trong_pham_vi_quan_ly
	from vagabond.tro_ly_so_tay import duoc_xem_so_tay

	u = frappe.db.get_value(NOI, {"chat_id": str(chat_id), "bat": 1}, "user") if chat_id else None
	tk = frappe.db.get_value("User", u, ["enabled", "user_type"], as_dict=True) if u else None
	if not tk or not cint(tk.enabled):
		return None
	return u if duoc_xem_so_tay(u, tk.user_type, frappe.get_roles(u), trong_pham_vi_quan_ly) else None


def _lan_dau(khoa, giay):
	"""True cho đúng một lượt trong `giay`. Redis lỗi thì cho qua: thà trả lời hai lần còn hơn im."""
	c = frappe.cache()
	try:
		return bool(c.set(c.make_key(khoa), 1, nx=True, ex=giay))
	except Exception:
		return True


def nhan_tin(goi, bot):
	"""Gọi trong kenh_zalo.nhan. Trả tham số để xếp tra_loi() sau khi commit, hoặc None nếu bot không cần làm gì.
	Chạy lúc nhan() đang giữ khoá Cài đặt nên hai tin sát nhau không giành nhau ô ảnh."""
	if not dang_bat():
		return None
	tin = T.doc_tin(goi)
	if not tin:
		return None
	user = nguoi_cua(tin["nguoi"])
	if not user and not tin["nhom"]:
		return None
	if tin["ma"] and not _lan_dau("vgb_ztl_ma:%s:%s" % (bot, tin["ma"]), GIU_MA_TIN):
		return None
	ra = {"chat_id": tin["chat_id"], "nguoi": tin["nguoi"], "nhom": tin["nhom"], "bot": bot, "user": user}
	if not user:
		return dict(ra, viec="chua_noi") if _lan_dau(_khoa("nhac", tin), NHAC_THUA) else None
	if tin["khac"]:
		return dict(ra, viec="khong_doc_duoc") if _lan_dau(_khoa("khac", tin), NHAC_THUA) else None
	c = frappe.cache()
	anh = tin["anh"]
	if tin["chu"]:
		if T.la_xa_giao(tin["chu"]):
			return None
		if not anh:
			anh = c.get_value(_khoa("anh", tin)) or []
			c.set_value(_khoa("cau", tin), tin["chu"], expires_in_sec=GIU_CAU)
		c.delete_value(_khoa("anh", tin))
		return dict(ra, viec="hoi", chu=tin["chu"], anh=anh)
	cau = c.get_value(_khoa("cau", tin))
	if cau:
		c.delete_value(_khoa("cau", tin))
		return dict(ra, viec="hoi", chu=cau, anh=anh)
	c.set_value(_khoa("anh", tin), ((c.get_value(_khoa("anh", tin)) or []) + anh)[-T.TRAN_ANH:], expires_in_sec=GIU_ANH)
	return dict(ra, viec="cho_hoi") if _lan_dau(_khoa("chohoi", tin), GIU_CAU) else None


# ------------------------------------------------------------ chạy nền

def _gui(chat_id, chu, bot=None, anh=None):
	"""Gửi một câu, tự cắt nếu dài. Trả True khi mọi phần Zalo đã nhận."""
	from vagabond import kenh_zalo

	xong = True
	for i, p in enumerate(T.chia_tin(chu)):
		tt, loi = kenh_zalo._gui_zalo(chat_id, p, anh=anh if i == 0 else None, bot=bot)
		if tt != "Đã gửi" and i == 0 and anh:
			tt, loi = kenh_zalo._gui_zalo(chat_id, p, bot=bot)
		if tt != "Đã gửi":
			xong = False
			frappe.log_error("Chưa gửi được câu trả lời tới %s: %s" % (kenh_zalo.ma_ngan(chat_id), loi), "zalo_tro_ly: gui")
	return xong


CAU_NGAN = {"chua_noi": T.CAU_NHOM_CHUA_NOI, "khong_doc_duoc": T.CAU_CHI_CHU_ANH, "cho_hoi": T.CAU_CHO_HOI}


def tra_loi(chat_id, nguoi, nhom=0, bot=None, user=None, viec="hoi", chu="", anh=None):
	"""Worker: trả lời một tin. Chạy bằng chính tài khoản người hỏi để nhật ký và hạn mức tính đúng người."""
	# Tin có thể nằm hàng đợi một lúc: công tắc, tài khoản và chủ Zalo phải đọc lại, không tin bản lúc nhận.
	if not dang_bat() or nguoi_cua(nguoi) != user:
		return
	if viec in CAU_NGAN:
		return _gui(chat_id, CAU_NGAN[viec], bot)
	cu = frappe.session.user
	frappe.set_user(user)
	try:
		_lam({"chat_id": chat_id, "nguoi": nguoi, "nhom": nhom}, bot, user, chu, anh or [])
	except Exception:
		frappe.db.rollback()
		frappe.log_error(frappe.get_traceback(), "zalo_tro_ly: tra loi")
		_gui(chat_id, T.CAU_BAN, bot)
	finally:
		frappe.set_user(cu)


def _lam(tin, bot, user, chu, anh):
	from vagabond import kenh_zalo, tro_ly
	from vagabond.lib import cfg

	cid = tin["chat_id"]
	lenh = None if tin["nhom"] else T.doc_lenh(chu)
	if lenh and _tra_loi_gd(user, lenh[0], lenh[1], cid, bot):
		return
	cache = frappe.cache()
	truoc = cache.get_value(_khoa("ngu_canh", tin)) or {}
	if T.la_bao_sai(chu) and truoc.get("nhat_ky"):
		frappe.db.set_value(tro_ly.NHAT_KY, truoc["nhat_ky"], {"bao_loi": 1, "ly_do_bao_loi": "Báo sai trên Zalo"})
		frappe.db.commit()
		_gui(cid, T.CAU_GHI_SAI, bot)
		return
	c = cfg()
	try:
		tro_ly.soat_han_muc(c)
	except frappe.ValidationError as e:
		_gui(cid, str(e), bot)
		return
	kenh_zalo._goi("sendChatAction", {"chat_id": cid, "action": "typing"}, bot or kenh_zalo.BOT_CHINH)
	khoi = _tai_anh(anh)
	if anh and not khoi:
		_gui(cid, T.CAU_ANH_HONG, bot)
		return
	hieu = _hieu(c, chu, khoi, truoc)
	if not hieu:
		if khoi:
			_gui(cid, T.CAU_BAN, bot)
			return
		hieu = {"loai": T.HOI, "cau_hoi": chu, "anh": "", "soan_san": ""}
	cau = T.cau_tra(hieu)
	if hieu["loai"] == T.CHAO:
		tro_ly.ghi_nhat_ky_zalo(cau or chu, T.CAU_CHAO, "ngoai")
		_gui(cid, T.CAU_CHAO, bot)
		return
	if hieu["loai"] == T.CAN_QUYET:
		nk = tro_ly.ghi_nhat_ky_zalo(cau, "", "chuyen")
		noi = _chuyen(nk, user, cau, hieu["soan_san"], anh)
	else:
		try:
			r = tro_ly.tra_cuu(cau, kenh="Zalo")
		except frappe.ValidationError as e:
			# Câu lỗi của trợ lý viết cho người cài đặt (hết số dư, sai khoá): nhân viên chỉ cần biết đang bận.
			frappe.log_error(str(e)[:2000], "zalo_tro_ly: tra cuu")
			_gui(cid, T.CAU_BAN, bot)
			return
		nk, noi = r["nhat_ky"], None
		if r["loai"] == "thieu" or (r["loai"] == "so_tay" and T.nen_chuyen(r["tra_loi"])):
			noi = _chuyen(nk, user, cau, "", anh, r["tra_loi"])
		if noi is None:
			from vagabond import lien_ket_app

			noi = T.thanh_chu(r["tra_loi"], lien_ket_app.goc_app())
			if r["loai"] == "goi_y":
				noi = T.NHAN_GOI_Y + noi
			if r["loai"] in ("so_tay", "goi_y"):
				noi += T.CUOI_CAU
	cache.set_value(_khoa("ngu_canh", tin), {"hoi": hieu["cau_hoi"], "anh": hieu["anh"] or "", "nhat_ky": nk}, expires_in_sec=GIU_NGU_CANH)
	_gui(cid, noi, bot)


# ------------------------------------------------------------ ảnh và bước hiểu tin

def _tai_anh(ds):
	"""Tải ảnh từ link Zalo thành khối ảnh gửi mô hình. Không lưu ảnh. Ảnh hỏng thì bỏ, ghi máy chủ và mã lỗi."""
	import requests

	from vagabond.doc_so_cong_thuc import loai_anh

	ra = []
	for url in (ds or [])[:T.TRAN_ANH]:
		may = ""
		try:
			p = urlparse(str(url))
			may = p.hostname or ""
			# Chỉ tên miền https, không đi theo chuyển hướng: link không được dẫn máy chủ vào mạng trong.
			if p.scheme != "https" or p.port not in (None, 443) or not re.match(r"^(?:[a-z0-9-]+\.)+[a-z]{2,}$", may):
				raise ValueError("link anh la")
			b = b""
			het = time.monotonic() + 20
			with requests.get(url, timeout=10, stream=True, allow_redirects=False) as r:
				if r.status_code != 200:
					raise ValueError("ma %s" % r.status_code)
				for x in r.iter_content(65536):
					b += x
					if len(b) > ANH_TOI_DA or time.monotonic() > het:
						raise ValueError("anh qua lon hoac qua lau")
			if not loai_anh(b):
				raise ValueError("khong phai anh")
			b = _thu_nho(b)
			ra.append({"type": "image", "source": {"type": "base64", "media_type": loai_anh(b), "data": base64.b64encode(b).decode()}})
		except Exception as e:
			frappe.log_error("Không tải được ảnh từ máy %s: %s" % (may, str(e)[:200] if isinstance(e, ValueError) else type(e).__name__),
				"zalo_tro_ly: anh")
	return ra


def _thu_nho(b):
	"""Ảnh nặng thì thu về cạnh dài 1600 điểm, đủ đọc chữ trên ảnh chụp màn hình."""
	if len(b) <= ANH_GUI_MO_HINH:
		return b
	import io

	from PIL import Image

	a = Image.open(io.BytesIO(b)).convert("RGB")
	a.thumbnail((1600, 1600))
	o = io.BytesIO()
	a.save(o, "JPEG", quality=85)
	return o.getvalue()


def _hieu(c, chu, khoi, truoc):
	"""Mô hình rẻ đọc tin và ảnh. None khi không dùng được."""
	import requests

	from vagabond import mo_hinh_ai, tro_ly
	from vagabond.lib import key

	khoa = key(c, "tro_ly_khoa")
	if not khoa:
		return None
	nd = khoi + [{"type": "text", "text": T.loi_nguoi(chu, truoc)}]
	try:
		r, _m = mo_hinh_ai.goi(requests, khoa, mo_hinh_ai.MO_HINH_DOC_ANH,
			lambda m: mo_hinh_ai.than_yeu_cau(m, T.LUAT_HIEU, nd, 500, tro_ly.NHIET_DO), CHO_HIEU, tro_ly.API, viec="tro_ly_huong_dan")
	except (requests.Timeout, requests.ConnectionError) as e:
		frappe.log_error(type(e).__name__, "zalo_tro_ly: hieu tin")
		return None
	if r.status_code >= 400:
		frappe.log_error(r.text[:2000], "zalo_tro_ly: hieu tin")
		return None
	return T.doc_hieu(mo_hinh_ai.doc_chu(r.json()), chu)


# ------------------------------------------------------------ chuyển giám đốc

def nguoi_nhan():
	"""(tài khoản giám đốc nhận câu chuyển, mã chat, bot); mã chat rỗng nếu người đó chưa nối Zalo hay đã nghỉ."""
	u = str(frappe.db.get_single_value(S, "tro_ly_zalo_nguoi") or "").strip()
	if not u or not cint(frappe.db.get_value("User", u, "enabled")) or "Giám đốc" not in frappe.get_roles(u):
		return u, "", ""
	z = frappe.db.get_value(NOI, {"user": u, "bat": 1}, ["chat_id", "bot"], as_dict=True) or {}
	return u, str(z.get("chat_id") or "").strip(), str(z.get("bot") or "1")


def _chuyen(nhat_ky, user, cau, soan_san, anh, tra_loi_san=""):
	"""Nhắn riêng giám đốc câu này. Trả câu báo người hỏi; None nếu người hỏi chính là giám đốc nhận câu
	chuyển (khi đó hiện luôn câu trả lời của trợ lý). Chỉ nói đã chuyển khi Zalo báo đã nhận."""
	from frappe.model.naming import getseries

	from vagabond import tro_ly

	gd, chat, bot = nguoi_nhan()
	if gd == user:
		return None if tra_loi_san else "Việc này anh chị là người quyết, Hệ thống không trả lời thay."
	so = int(getseries("VGB-ZALO-HOI-", 1))
	frappe.db.set_value(tro_ly.NHAT_KY, nhat_ky, {"so_chuyen": so, "nguoi_giu": gd, "cau_soan": soan_san, "trang_thai_chuyen": CHO_DUYET})
	# Lưu trước khi gửi: giám đốc trả lời ngay lập tức thì vẫn tìm thấy câu #so.
	frappe.db.commit()
	ten = frappe.db.get_value("User", user, "full_name") or user
	if chat and _gui(chat, T.tin_giam_doc(so, ten, cau, soan_san), bot, anh[0] if anh else None):
		return T.cau_da_chuyen(so)
	frappe.db.set_value(tro_ly.NHAT_KY, nhat_ky, "trang_thai_chuyen", CHUA_CHUYEN)
	frappe.db.commit()
	return T.CAU_CHUA_CHUYEN


def _tra_loi_gd(user, so, chu, cid, bot):
	"""Giám đốc nhắn "#so ...": gửi câu trả lời vào chat riêng của người hỏi. False nếu câu #so không phải của
	người này (khi đó tin được coi là câu hỏi thường)."""
	from vagabond import tro_ly

	if "Giám đốc" not in frappe.get_roles(user):
		return False
	# Khoá dòng rồi mới đọc trạng thái: hai tin trả lời sát nhau thì chỉ một câu được gửi.
	d = frappe.db.sql("""select name, owner, cau_hoi, cau_soan, trang_thai_chuyen from `tab%s`
		where so_chuyen = %%s and nguoi_giu = %%s for update""" % tro_ly.NHAT_KY, (so, user), as_dict=True)
	if not d:
		return False
	d = d[0]
	ten = frappe.db.get_value("User", d.owner, "full_name") or d.owner
	if d.trang_thai_chuyen == DA_TRA_LOI:
		bao = "Câu #%d đã trả lời rồi. Cần nói thêm thì nhắn trực tiếp %s." % (so, ten)
	else:
		gui = d.cau_soan if T.la_dong_y_nhap(chu) and d.cau_soan else chu
		z = frappe.db.get_value(NOI, {"user": d.owner, "bat": 1}, ["chat_id", "bot"], as_dict=True) or {}
		if not gui or (T.la_dong_y_nhap(chu) and not d.cau_soan):
			bao = "Câu #%d chưa có câu soạn sẵn. Nhắn #%d rồi câu trả lời." % (so, so)
		elif not z.get("chat_id") or nguoi_cua(z.get("chat_id")) != d.owner:
			bao = "%s đã nghỉ hoặc không còn nối Zalo nên chưa gửi được câu #%d." % (ten, so)
		elif not _gui(z.chat_id, T.tin_tra_loi_gd(d.cau_hoi, gui), z.bot):
			bao = "Chưa gửi được cho %s. Nhắn lại #%d để thử lần nữa." % (ten, so)
		else:
			frappe.db.set_value(tro_ly.NHAT_KY, d.name, {"trang_thai_chuyen": DA_TRA_LOI, "gd_tra_loi": gui})
			bao = "Đã gửi cho %s." % ten
	frappe.db.commit()
	_gui(cid, bao, bot)
	return True


# ------------------------------------------------------------ công tắc

def trang_thai():
	"""Phần bot Zalo của màn Cài đặt, Trợ lý."""
	u, chat, _b = nguoi_nhan()
	return {"zalo_bat": 1 if dang_bat() else 0, "zalo_da_noi": frappe.db.count(NOI, {"bat": 1, "chat_id": ["!=", ""]}),
		"zalo_nguoi": (frappe.db.get_value("User", u, "full_name") or u) if u else "", "zalo_nguoi_noi": 1 if chat else 0}


def dat_cong_tac(d, bat):
	"""Đặt công tắc lên bản ghi Cài đặt `d` đang lưu. Người bật là người nhận câu cần quyết, nên phải là giám đốc
	và đã nối Zalo: bật mà không ai nhận thì mọi câu cần quyết rơi mất."""
	bat = 1 if cint(bat) else 0
	if bat and not cint(d.get("tro_ly_zalo_bat")):
		u = frappe.session.user
		if "Giám đốc" not in frappe.get_roles(u):
			frappe.throw("Chỉ giám đốc bật được bot Zalo, vì người bật nhận các câu cần quyết.")
		if not frappe.db.get_value(NOI, {"user": u, "bat": 1, "chat_id": ["!=", ""]}, "name"):
			frappe.throw("Nối Zalo của bạn trước: Cài đặt, Nhận tin việc qua Zalo. Câu cần quyết sẽ gửi vào Zalo đó.")
		if not cint(d.get("tro_ly_bat")):
			frappe.throw("Bật trợ lý hướng dẫn trước, bot Zalo dùng chung trợ lý đó.")
		d.tro_ly_zalo_nguoi = u
	d.tro_ly_zalo_bat = bat
