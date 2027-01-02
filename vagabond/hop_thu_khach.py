# -*- coding: utf-8 -*-
"""v729 Chat tư vấn khách đa kênh: phần chạm hệ (nhận tin, gửi tin, danh sách).

Đọc hop_thu_thuan.py trước: luật cửa sổ nhắn, chặn số tài khoản, ba chế độ
trợ lý đều nằm ở đó. Tệp này chỉ ghi, đọc và gọi mạng.

Đường đi của một tin khách:
  Meta / Zalo gửi sự kiện có chữ ký -> `meta`, `whatsapp.webhook`,
  `zalo_oa.nhan_su_kien` -> `ghi_tin` (trùng mã tin thì bỏ, khoá hội thoại
  rồi mới cập nhật) -> trợ lý soạn ở hàng đợi nền (hop_thu_tro_ly.py).
Đường đi của một tin trả lời: màn Hội thoại -> `gui` (chặn số tài khoản,
kiểm cửa sổ, khoá chống gửi hai lần) -> API chính thức của kênh.

Mọi kênh mặc định TẮT. Quản trị hệ thống bật từng kênh nhận, từng kênh gửi ở
Cài đặt Chat tư vấn khách, sau khi thử thật trên Trang (anh Việt: giữ Pancake qua
Noel, chặng 1 chỉ đọc song song).

Dữ liệu chat là dữ liệu cá nhân của khách: chỉ vai Sales, quản lý cửa hàng
và quản trị đọc được (VAI_XEM), mỗi tin gửi đi ghi người gửi.
"""

import datetime
import json
import secrets
import time

import frappe
from frappe.utils import cint, get_datetime, now_datetime

from vagabond import hop_thu_thuan as t
from vagabond import chat_rieng, kenh_sonneto as SO, pancake_tin_thuan as P, trich_tin

from vagabond.bo_loc_luu import tri_sach

DT_HT = "Vagabond Hoi Thoai"
DT_TIN = "Vagabond Tin Nhan"
DT_DC = "Vagabond Dia Chi Khach"
DT_CD = "Vagabond Cai Dat Hop Thu"
VAI_XEM = ("Sales User", "Sales Manager", "System Manager", "VGB - Quản lý cửa hàng")
VAI_CAI = ("Sales Manager", "System Manager", "Giám đốc")
VAI_KET_NOI = ("System Manager",)
O_KENH = {"facebook": ("fb_nhan", "fb_gui"), "instagram": ("ig_nhan", "ig_gui"), SO.FB: SO.O_KENH[SO.FB], SO.IG: SO.O_KENH[SO.IG],
	"tiktok": ("tt_nhan", "tt_gui"), "zalo": ("zl_nhan", "zl_gui"), "zalo_cn": ("zcn_nhan", "zcn_gui"), P.RIENG: ("zcr_nhan", "zcr_gui"), "whatsapp": ("wa_nhan", "wa_gui"), t.FQ.KENH: (t.FQ.O_BAT, "")}  # Form quảng cáo chỉ nhận
TRANG_DS = 50
TRANG_TIN = 60
SU_KIEN = "vgb_hop_thu"
TRAN_TIN = 2000  # Messenger nhận tối đa 2000 ký tự một tin.


# ---------------------------------------------------------------- quyền, cài đặt

def _co(vai):
	return bool(set(vai) & set(frappe.get_roles()))


def _kiem(ht=None):
	"""Vai xem Chat tư vấn khách. ht: hội thoại sắp đọc hay sửa; chat riêng chỉ chủ đi tiếp (chat_rieng.py)."""
	if not _co(VAI_XEM):
		frappe.throw("Tài khoản của bạn chưa được mở Madeleine (Chat tư vấn khách). Báo quản trị hệ thống cấp vai Sales.",
			frappe.PermissionError)
	chat_rieng.kiem(ht)


def cd():
	return frappe.get_doc(DT_CD)


def _khoa_cd(c, o):
	from vagabond.lib import key

	try:
		# Mã trang Zalo riêng mã hoá thêm một lớp; ô khác trả nguyên.
		return chat_rieng.mo_chu(key(c, o), chat_rieng.CHU_KHOA)
	except Exception:
		return ""


def _du_chu(c, kenh):
	"""Zalo riêng chưa có chủ thì không nhận, không gửi: tin vào mà không biết của ai là lọt."""
	return kenh != P.RIENG or bool(c.get("zcr_chu"))


def nhan_bat(c, kenh):
	return bool(cint(c.get("bat"))) and bool(cint(c.get(O_KENH[kenh][0]))) and _du_chu(c, kenh)


def gui_bat(c, kenh):
	return bool(O_KENH[kenh][1]) and bool(cint(c.get("bat"))) and bool(cint(c.get(O_KENH[kenh][1]))) and _du_chu(c, kenh)


# ---------------------------------------------------------------- thời gian

def _luc(ms):
	"""Mốc của kênh (mili giây UTC) -> giờ site. Mốc lạ (lệch quá xa) thì lấy giờ hiện tại."""
	from datetime import datetime, timedelta, timezone

	from frappe.utils import convert_utc_to_system_timezone

	bay_gio = now_datetime()
	try:
		d = datetime.fromtimestamp(int(ms) / 1000.0, tz=timezone.utc).replace(tzinfo=None)
		d = convert_utc_to_system_timezone(d).replace(tzinfo=None)
	except Exception:
		return bay_gio
	if d > bay_gio + timedelta(minutes=5) or d < bay_gio - timedelta(days=30):
		return bay_gio
	return d


def _giay(dt):
	return int(get_datetime(dt).timestamp()) if dt else 0


def _han(kenh, luc):
	from datetime import timedelta

	return get_datetime(luc) + timedelta(hours=t.CUA_SO_GIO[kenh])


def _sql_luc(dt):
	return get_datetime(dt).strftime("%Y-%m-%d %H:%M:%S")


# ---------------------------------------------------------------- ghi tin vào

def _hoi_thoai_cua(tin, tao=True):
	"""Tên hội thoại của tin, khoá dòng. Chưa có thì tạo (hai sự kiện cùng lúc:
	một bên tạo, bên kia gặp trùng khoá thì đọc lại)."""
	chu = (frappe.db.get_single_value(DT_CD, "zcr_chu") or "") if tin["kenh"] == P.RIENG else None
	if chu == "":
		return "", False
	khoa = chat_rieng.khoa_ht(tin["kenh"], tin["ma_kenh"], tin["ma_khach"], chu)
	ten = frappe.db.get_value(DT_HT, {"khoa": khoa}, "name", for_update=True)
	if ten or not tao:
		return ten, False
	d = frappe.get_doc({
		"doctype": DT_HT, "khoa": khoa, "kenh": tin["kenh"], "ma_kenh": tin["ma_kenh"],
		"ma_khach_kenh": tin["ma_khach"], "ten_kenh_khach": tin.get("ten") or "",
		"ten_hien": tin.get("ten") or "Khách %s" % t.TEN_KENH[tin["kenh"]], "giai_doan": "Mới hỏi",
		"nguon_qc": tin.get("quang_cao") or "", "chu_rieng": chu,
	})
	try:
		d.insert(ignore_permissions=True)
	except frappe.DuplicateEntryError:
		return frappe.db.get_value(DT_HT, {"khoa": khoa}, "name", for_update=True), False
	return d.name, True


NHAN_TEP = (t._chu_tep("Ảnh"), t._chu_tep("Tệp"))


def _la_vong_cua_minh(ht, tin):
	"""Tin vọng (Trang gửi đi) trùng câu hệ thống vừa gửi trong 10 phút: bỏ,
	vì dòng tin đó đã có (Meta gửi vọng có khi tới trước khi mình kịp ghi mã tin)."""
	if tin["chieu"] != "Ra":
		return False
	from datetime import timedelta

	loc = {"hoi_thoai": ht, "chieu": "Ra", "nguon": ["in", ["Sales", "Trợ lý", "Hệ thống"]],
		"noi_dung": tin["noi_dung"], "luc": [">=", now_datetime() - timedelta(minutes=10)]}
	if tin["noi_dung"] in NHAN_TEP:
		# Tệp Lỗi hay Chưa rõ không nuốt tin vọng: tin hiện thành dòng riêng, có ảnh, để Sales tự thấy khách đã nhận gì.
		loc["trang_thai"] = ["in", ["Đang gửi", "Đã gửi"]]
	chu = chat_rieng.chu_cua(ht)
	if chu is not None:
		return bool(chat_rieng.tin_cung_chu(loc, loc.pop("noi_dung"), chu))
	return bool(frappe.db.exists(DT_TIN, loc))


def _tu_bat(ht, tin, luc):
	khach = frappe.db.get_value(DT_HT, ht, "khach_nhan_cuoi")
	return t.la_tu_bat(tin["kenh"], tin.get("loai"), tin.get("noi_dung"), tin.get("tep"), (luc - get_datetime(khach)).total_seconds() if khach else None)


def _xet_lai_tu_bat(ht, tin, luc):
	"""Câu tự động tới TRƯỚC tin khách thì lúc ghi chưa biết nó cách tin khách mấy giây, nên bị ghi là tiệm trả lời. Tin khách tới rồi thì xét
	lại các tin chiều Ra ngay sau đó (Codex #1449)."""
	for r in frappe.get_all(DT_TIN, filters={"hoi_thoai": ht, "chieu": "Ra", "nguon": "Trang hoặc Pancake", "luc": [">=", luc]},
			fields=["name", "loai", "noi_dung", "tep", "luc"], order_by="luc asc", limit_page_length=20):
		if t.la_tu_bat(tin["kenh"], r.loai, r.noi_dung, r.tep, (get_datetime(r.luc) - luc).total_seconds()):
			frappe.db.set_value(DT_TIN, r.name, {"nguon": "Hệ thống", "nguoi_gui": t.TU_BAT}, update_modified=False)


TIEM_DAP = ["Sales", "Trợ lý", "Trang hoặc Pancake"]


def _tiem_dap_sau(ht, luc):
	return bool(frappe.db.exists(DT_TIN, {"hoi_thoai": ht, "chieu": "Ra", "trang_thai": ["in", ["Đã gửi", "Đang gửi"]], "luc": [">=", luc],
		"nguon": ["in", TIEM_DAP]}))


def _xac_nhan_chua_ro(ht, tin, ma_tin):
	"""Tin vọng của Trang trùng câu đang Chưa rõ hoặc CÒN Đang gửi (vọng tới trước
	khi lời gọi kênh trả về, Codex #671 vòng 3): kênh đã gửi thật, ghi Đã gửi.
	Cửa gửi đọc lại dòng sau khoá nên không ghi đè xác nhận này."""
	from datetime import timedelta

	if tin["noi_dung"] in NHAN_TEP:
		# Codex #1069: mọi ảnh chung một nhãn, không biết là tệp nào nên không xác nhận hộ.
		return

	loc = {"hoi_thoai": ht, "chieu": "Ra", "trang_thai": ["in", ["Chưa rõ", "Đang gửi"]], "luc": [">=", now_datetime() - timedelta(minutes=10)]}
	chu = chat_rieng.chu_cua(ht)
	if chu is not None:
		r = chat_rieng.tin_cung_chu(loc, tin["noi_dung"], chu)
	else:
		ds = frappe.get_all(DT_TIN, filters=dict(loc, noi_dung=tin["noi_dung"]), fields=["name"], order_by="luc desc", limit_page_length=1)
		r = ds[0].name if ds else ""
	if r:
		frappe.db.set_value(DT_TIN, r, {"trang_thai": "Đã gửi", "loi": "", "ma_tin": ma_tin})


def ghi_tin(tin, nguon="Meta"):
	"""Ghi một tin từ kênh vào sổ. Trả tên tin vừa ghi, hoặc "" (kênh tắt, tin
	trùng, tin vọng của chính mình). Gọi trong giao dịch của cửa nhận.
	nguon (v964): cửa đưa tin vào; Facebook, Instagram chỉ nhận từ cửa đang chọn, TikTok, Zalo cá nhân chỉ từ Pancake, không ghi hai lần."""
	c = cd()
	if tin.get("kenh") not in t.KENH or not nhan_bat(c, tin["kenh"]):
		return ""
	if tin["kenh"] in P.KENH and P.qua_pancake(c, tin["kenh"]) != (nguon == "Pancake"):
		return ""
	rieng = tin["kenh"] == P.RIENG
	ma_tin = t.khoa_tin(tin["kenh"], tin["ma_tin"])
	if frappe.db.exists(DT_TIN, {"ma_tin": ma_tin}):
		if rieng:
			chat_rieng.bu(ma_tin, tin)
		else:
			trich_tin.bu(ma_tin, tin.get("trich"))
		return ""
	ht, moi = _hoi_thoai_cua(tin)
	if not ht:
		return ""
	if tin["kenh"] in ("zalo_cn", P.RIENG) and cint(frappe.db.get_value(DT_HT, ht, "khong_nhan", for_update=True)):
		return ""
	if _la_vong_cua_minh(ht, tin):
		_xac_nhan_chua_ro(ht, tin, ma_tin)
		if rieng:
			chat_rieng.bu(ma_tin, tin, ht)
		return ""
	luc = _luc(tin.get("luc_ms"))
	vao = tin["chieu"] == "Vào"
	nhom = rieng or P.la_nhom(tin["ma_khach"])
	tu_bat = not vao and not nhom and _tu_bat(ht, tin, luc)
	d = frappe.get_doc({
		"doctype": DT_TIN, "hoi_thoai": ht, "chieu": tin["chieu"], "loai": tin.get("loai") or "Chữ",
		"noi_dung": tin.get("noi_dung") or (t.CHU_TU_BAT if tu_bat else ""), "tep": tin.get("tep") or "", "ma_tin": ma_tin, "luc": luc,
		"nguon": "Khách" if vao else "Hệ thống" if tu_bat else "Trang hoặc Pancake", "trang_thai": "Đã nhận" if vao else "Đã gửi",
		"nguoi_gui": t.TU_BAT if tu_bat else tin.get("nguoi_gui") or "", "trich": json.dumps(tin["trich"], ensure_ascii=False) if tin.get("trich") else None,
	})
	# v1082 nhóm Zalo: nhiều người chung một khung, nên số điện thoại, xưng hô không đoán từ tin và trợ lý không đọc, không soạn.
	# v1144 chat riêng cũng vậy: trợ lý không đọc, không đoán gì từ chữ trong tin.
	# Kênh Sonneto: vẫn nhận số điện thoại khách gõ, nhưng trợ lý (soạn cho The Vagabond) không đọc, không soạn.
	tro_ly = not nhom and not t.may_im(tin["kenh"])
	try:
		d.insert(ignore_permissions=True)
	except frappe.DuplicateEntryError:
		return ""
	if tu_bat and not moi:
		# v1372: chỉ lưu để xem lại. Không đụng tin cuối, nhãn Chưa trả lời, lời hứa, câu đang soạn.
		bao_man(ht, sau_commit=True)
		return d.name
	if vao and not nhom:
		_xet_lai_tu_bat(ht, tin, luc)
	h = frappe.db.get_value(DT_HT, ht, ["tin_cuoi_luc", "tin_cuoi_chieu", "khach_nhan_cuoi", "so_chua_doc", "giai_doan", "khach", "sdt",
		"xung_ho", "cho_nhac", "hua_nhan_lai", "hen_luc"], as_dict=True) or {}
	if cint(h.get("cho_nhac")):
		# v1219: khách hay tiệm vừa nhắn thêm thì câu nhắn lại đang chờ hết hợp.
		from vagabond import nhac_khach

		nhac_khach.bo_nhap(ht)
	moi_nhat = not h.get("tin_cuoi_luc") or get_datetime(h["tin_cuoi_luc"]) <= luc
	cap = {}
	if moi_nhat:
		xem = t.xem_truoc(tin["chieu"], tin.get("noi_dung"), tin.get("loai"))
		cap.update({"tin_cuoi": ("%s: %s" % (tin["nguoi_gui"], xem))[:140] if tin.get("nguoi_gui") else xem,
			"tin_cuoi_luc": luc, "tin_cuoi_chieu": tin["chieu"], "luu_tru": 0})
	if vao:
		if not h.get("khach_nhan_cuoi") or get_datetime(h["khach_nhan_cuoi"]) <= luc:
			cap.update({"khach_nhan_cuoi": luc, "han_nhan": _han(tin["kenh"], luc)})
		if moi_nhat or (h.get("tin_cuoi_chieu") == "Ra" and not _tiem_dap_sau(ht, luc)):
			# Vế sau: thẻ tự động mở đầu cuộc chat tới trước, tin khách tới sau mà mang giờ sớm hơn.
			cap["cho_tra_loi"] = 1
			if not moi_nhat:
				cap.update({"tin_cuoi": t.xem_truoc("Vào", tin.get("noi_dung"), tin.get("loai")), "tin_cuoi_luc": luc, "tin_cuoi_chieu": "Vào"})
		cap.update({"so_chua_doc": cint(h.get("so_chua_doc")) + 1, "doc_luc": None, "quay_lai": 0})
		# Lần hỏi mới sau khi đơn cũ đã xong: giai đoạn quay về Mới hỏi.
		if h.get("giai_doan") == "Đã nhận":
			cap["giai_doan"] = "Mới hỏi"
			# v777: loại chat Sales chọn tay cho lần hỏi trước trả về cho trợ lý xếp lại.
			cap["loai_chat_tay"] = 0
		from vagabond import hop_thu_goi_y

		if hop_thu_goi_y.bat(c) and tro_ly:
			# v777 Gợi ý cho Sales: hẹn trợ lý đọc lại sau khi khách ngừng nhắn (tin rời gom một lượt).
			cap["goi_y_cho"] = hop_thu_goi_y.G.hen_doc(now_datetime(), hop_thu_goi_y.CHO_GIAY)
		xung = "" if nhom else _xung_tu_tra_loi(ht, h, tin.get("noi_dung"))
		if xung:
			cap["xung_ho"] = xung
		if not nhom and not h.get("khach") and not h.get("sdt"):
			so = t.tim_sdt(tin.get("noi_dung"))
			if so:
				cap["sdt"] = so
	elif moi_nhat:
		cap.update({"cho_tra_loi": 0, "may_dap": 0})
		if cint(h.get("hua_nhan_lai")):
			from vagabond import nhac_khach

			nhac_khach.sales_da_nhan(ht, h)
	if tin.get("quang_cao"):
		cap["nguon_qc"] = tin["quang_cao"]
	if tin.get("ten") and moi:
		cap["ten_kenh_khach"] = tin["ten"]
	if cap:
		frappe.db.set_value(DT_HT, ht, chat_rieng.cap_tin_cuoi(cap, chat_rieng.chu_cua(ht)) if rieng else cap, update_modified=True)
	if moi:
		_noi_san(ht, tin)
		frappe.enqueue("vagabond.hop_thu_khach.lay_ten", queue="short", ht=ht, enqueue_after_commit=True,
			job_id="hop_thu_ten_" + ht, deduplicate=True)
	# v771: WhatsApp cho biết chắc số người nhắn; đúng một hồ sơ trùng số thì tự nối.
	if vao and tin["kenh"] == "whatsapp" and not h.get("khach"):
		tu_noi_theo_sdt(ht, tin["ma_khach"])
	if vao and tro_ly and cint(c.get("tro_ly_bat")) and not _soan_theo_hen(c):
		frappe.enqueue("vagabond.hop_thu_tro_ly.soan", queue="short", ht=ht, enqueue_after_commit=True,
			job_id="hop_thu_soan_" + ht, deduplicate=True)
	if vao and moi_nhat:
		_bao_chuong(ht, luc)
	bao_man(ht, sau_commit=True)
	return d.name


def _soan_theo_hen(c):
	"""v923: Gợi ý cho Sales bật thì trợ lý soạn cùng nhịp hẹn của Gợi ý (khách ngừng nhắn
	hop_thu_goi_y.CHO_GIAY giây), không soạn ngay từ tin đầu của một tràng tin rời: hop_thu_goi_y.quet
	xếp việc soạn. Gợi ý tắt thì không có nhịp hẹn, soạn ngay như cũ."""
	from vagabond import hop_thu_goi_y

	return bool(hop_thu_goi_y.bat(c))


def _xung_tu_tra_loi(ht, h, chu):
	"""v810 (anh Việt 14/12/2026): trợ lý đã hỏi "anh hay chị" (khoá xh:<ht>) và khách trả lời thì tự
	gán chip Gọi. Sales đã chọn chip rồi thì không đổi."""
	if h.get("xung_ho") or not frappe.db.exists(DT_TIN, {"hoi_thoai": ht, "khoa_gui": "xh:" + ht, "trang_thai": "Đã gửi"}):
		return ""
	return t.doc_xung_tra_loi(chu)


def _noi_san(ht, tin):
	"""Hội thoại mới mà kênh đã cho biết khách là ai thì nối sẵn:
	- Zalo: người quan tâm OA đã tự chia sẻ số điện thoại (zalo_oa.py ghi khách);
	- WhatsApp: mã khách chính là số điện thoại, ghi số; ghi_tin tự nối khi đúng
	  một hồ sơ trùng số (v771), còn lại Sales xác nhận nối."""
	if tin["kenh"] == "zalo":
		from vagabond.zalo_oa import DT_QUAN_TAM

		q = frappe.db.get_value(DT_QUAN_TAM, tin["ma_khach"], ["khach", "sdt", "ten_zalo"], as_dict=True)
		if q and q.get("khach"):
			_gan_khach(ht, q["khach"], q.get("sdt") or "")
		elif q and q.get("ten_zalo"):
			frappe.db.set_value(DT_HT, ht, {"ten_kenh_khach": q["ten_zalo"], "ten_hien": q["ten_zalo"]})
	elif tin["kenh"] == "whatsapp":
		from vagabond.lib import sdt

		so = sdt(tin["ma_khach"])
		if so:
			frappe.db.set_value(DT_HT, ht, "sdt", so)


def khach_trung_sdt(so, gioi_han=3):
	"""Hồ sơ khách (Customer đang dùng, không phải khách gộp của quầy) có số di
	động trùng số này. MỘT nguồn cho gợi ý nối ở thẻ Thông tin và cho tự nối (v771).
	Codex #710: so trên số đã bỏ ký tự trang trí ở CẢ hai phía (0900 000 777 =
	0900000777 = +84900000777) và loại khách gộp TRONG câu, trước giới hạn, để
	hai hồ sơ thật không bị đếm thành một."""
	from vagabond.khach_hang import ds_khach_gop
	from vagabond.lib import sdt_so

	dang = t.dang_so_luu(sdt_so(so))
	if not dang:
		return []
	sach = "ifnull(mobile_no, '')"
	for c in t.KY_TU_SO_TRANG_TRI:
		sach = "replace(%s, '%s', '')" % (sach, c)
	return frappe.db.sql("select name, customer_name from `tabCustomer` where disabled = 0 and name not in %s and "
		+ sach + " in %s limit %s", (tuple(ds_khach_gop()), dang, int(gioi_han)), as_dict=True)


def tu_noi_theo_sdt(ht, so):
	"""v771 (anh Việt 10/12): kênh cho biết chắc số của người nhắn (WhatsApp) và
	ĐÚNG MỘT hồ sơ khách trùng số thì máy tự nối. Hai hồ sơ trở lên cùng số thì
	để Sales chọn. Số khách gõ trong tin không dùng (có thể là số người nhận).
	Trả mã khách đã nối hoặc ""."""
	from vagabond.khach_hang import la_khach_gop

	# Codex #710: khoá dòng hội thoại rồi mới đọc. Đã có khách, hay Sales đã bấm
	# Bỏ nối (khong_tu_noi) thì không tự nối lại; Bỏ nối bấm cùng lúc chờ khoá.
	hang = frappe.db.sql("select khach, khong_tu_noi from `tab%s` where name = %%s for update" % DT_HT, (ht,), as_dict=True)
	if not t.duoc_tu_noi(hang[0] if hang else None):
		return ""
	k = t.chon_tu_noi([x.name for x in khach_trung_sdt(so) if not la_khach_gop(x.name)])
	if k:
		_gan_khach(ht, k, so)
	return k


def _gan_khach(ht, khach, so=""):
	if P.la_nhom(frappe.db.get_value(DT_HT, ht, "ma_khach_kenh")):
		# v1082: nối nhóm vào hồ sơ là gộp nhóm với khung chat riêng của khách, câu trả lời riêng có thể lọt vào nhóm.
		return
	ten = frappe.db.get_value("Customer", khach, "customer_name") or khach
	if not so:
		so = frappe.db.get_value("Customer", khach, "mobile_no") or ""
	from vagabond.lib import sdt

	frappe.db.set_value(DT_HT, ht, {"khach": khach, "ten_hien": ten, "sdt": sdt(so) or so})
	# v751 (anh Việt 08/12): nối khách là sổ địa chỉ tự có địa chỉ cũ (Vận đơn, Pancake).
	frappe.enqueue("vagabond.so_dia_chi.gom_nen", queue="short", khach=khach, enqueue_after_commit=True,
		job_id="gom_dc_" + khach, deduplicate=True)


# ---------------------------------------------------------------- cửa nhận

def _tra(chu, ma=200):
	from werkzeug.wrappers import Response

	return Response(chu, status=ma, mimetype="text/plain")


@frappe.whitelist(allow_guest=True, methods=["GET", "POST"])
def meta(**_ts):
	"""Cửa nhận sự kiện Messenger và Instagram của Meta.

	GET: Meta kiểm đường dẫn (hub.verify_token phải khớp ô Verify token).
	POST: kiểm X-Hub-Signature-256 bằng App Secret, sai thì 401 không ghi gì.
	Lỗi xử lý thì ghi Error Log và vẫn trả 200, để Meta không bắn lại mãi
	(Meta tắt webhook của ứng dụng nếu lỗi kéo dài).
	"""
	import hmac

	from vagabond import da_xem, whatsapp
	from vagabond.lib import cfg

	c = cd()
	req = frappe.request
	if req is not None and req.method == "GET":
		fd = frappe.form_dict or {}
		vt = _khoa_cd(c, "meta_verify_token")
		if vt and fd.get("hub.mode") == "subscribe" and hmac.compare_digest(str(fd.get("hub.verify_token") or ""), vt):
			return _tra(str(fd.get("hub.challenge") or ""))
		return _tra("forbidden", 403)
	than = req.get_data() if req is not None else b""
	bi_mat = _khoa_cd(c, "meta_app_secret") or _khoa_cd(cfg(), "wa_app_secret")
	if not whatsapp.chu_ky_dung(than, frappe.get_request_header("X-Hub-Signature-256") or "", bi_mat):
		return _tra("chu ky sai", 401)
	try:
		goi = json.loads(than.decode("utf-8") or "{}")
		bang_so = SO.bang_ma(c.get(SO.O_TRANG), c.get(SO.O_IG))
		for tin in t.doc_meta(goi, bang_so):
			nhan_tin(tin)
	except Exception:
		frappe.db.rollback()
		frappe.log_error(title="Chat tư vấn khách: xử lý sự kiện Meta", message=frappe.get_traceback())
		return _tra("ok")
	da_xem.nhan(lambda g: da_xem.doc_meta(g, bang_so), goi)
	return _tra("ok")


LAN_GHI = 3


def nhan_tin(tin):
	"""v1372: cửa nhận từ kênh. Mỗi tin một giao dịch: trước đây một tin lỗi là mất mọi tin chung gói, mà kênh đã nhận câu trả lời 200 nên không
	gửi lại. Lỗi (hai gói cùng khách giành khoá) thì ghi lại tới LAN_GHI lần; vẫn không được thì để dấu, doi_chieu_tin đọc lại từ kênh sau."""
	if frappe.flags.get("vagabond_kiem_that"):
		return ghi_tin(tin)
	for lan in range(LAN_GHI):
		try:
			ten = ghi_tin(tin)
			frappe.db.commit()
			return ten
		except Exception:
			loi = frappe.get_traceback()
			frappe.db.rollback()
			time.sleep(0.2 * lan)
	frappe.log_error(title="Chat tư vấn khách: chưa ghi được một tin từ %s" % t.TEN_KENH.get(tin.get("kenh"), "kênh lạ"), message=loi)
	frappe.db.commit()
	return ""


def nhan_whatsapp(goi):
	"""Gọi từ whatsapp.webhook sau khi chữ ký đã đúng."""
	n = 0
	for tin in t.doc_whatsapp(goi):
		if nhan_tin(tin):
			n += 1
	return n


def nhan_zalo(goi):
	"""Gọi từ zalo_oa.nhan_su_kien sau khi chữ ký đã đúng."""
	n = 0
	for tin in t.doc_zalo(goi):
		if nhan_tin(tin):
			n += 1
	return n


def lay_ten(ht):
	"""Việc nền: tên và ảnh đại diện của khách trên kênh (Facebook, Instagram, Zalo).
	Lỗi thì để nguyên tên tạm, không làm hỏng gì."""
	h = frappe.db.get_value(DT_HT, ht, ["kenh", "ma_khach_kenh", "khach", "ten_kenh_khach"], as_dict=True)
	if not h or P.qua_pancake(cd(), h.kenh):
		# Nguồn Pancake: tên, ảnh đã đi kèm tin (pancake_tin._ghi_ho_so), không hỏi Meta.
		return
	ten, anh = "", ""
	try:
		if SO.goc(h.kenh) in ("facebook", "instagram"):
			truong = "first_name,last_name,profile_pic" if SO.goc(h.kenh) == "facebook" else "name,username,profile_pic"
			try:
				j = _graph_trang("GET", h.ma_khach_kenh, kenh=h.kenh, params={"fields": truong})
			except LoiGui:
				# v1229: Meta không cho đọc hồ sơ của vài khách (3 khách mỗi ngày); tên vẫn có ở danh sách người trong hội thoại.
				j = t.ten_tu_hoi_thoai(_graph_trang("GET", "me/conversations", kenh=h.kenh, params={"user_id": h.ma_khach_kenh,
					"platform": "messenger" if SO.goc(h.kenh) == "facebook" else "instagram", "fields": "participants"}), h.ma_khach_kenh)
				if not j:
					raise
			ten = (j.get("name") or " ".join(x for x in (j.get("last_name"), j.get("first_name")) if x) or j.get("username") or "")
			anh = j.get("profile_pic") or ""
		elif h.kenh == "zalo":
			ok, _loi, j = _zalo_get("user/detail", {"data": json.dumps({"user_id": h.ma_khach_kenh})})
			d = (j or {}).get("data") or {}
			ten = d.get("display_name") or ""
			anh = (d.get("avatars") or {}).get("240") or d.get("avatar") or ""
	except Exception:
		# v904: việc nền chạy cho mỗi khách mới; Facebook từ chối đọc tên thì cùng một lỗi
		# lặp cả trăm lần một ngày (site 18/12: 105 dòng). Giãn 6 giờ một dòng.
		from vagabond import loi_gian

		loi_gian.ghi("hop_thu_khach: chưa lấy được tên khách", frappe.get_traceback(), fr=frappe)
		return
	cap = {}
	if ten:
		cap["ten_kenh_khach"] = ten[:140]
		if not h.khach:
			cap["ten_hien"] = ten[:140]
	if anh:
		cap["anh_dai_dien"] = anh[:1000]
	if cap:
		frappe.db.set_value(DT_HT, ht, cap, update_modified=False)
		frappe.db.commit()
		bao_man(ht)


# ---------------------------------------------------------------- nhịp của màn
KHOA_NHIP = "vgb_hop_thu_nhip"
# v1201 chuông tin khách: mã của tin khách mới nhất, chỉ đổi khi KHÁCH nhắn. Chat riêng có khoá theo chủ, người khác không nghe.
KHOA_TIN_KHACH = "vgb_hop_thu_tin_khach"
TIN_MOI_PHUT = 10


def ma_tin_khach():
	"""Mã một tin khách: mốc mili giây rồi phần ngẫu nhiên. Mốc tăng dần để app biết lời đáp cũ tới muộn mà không kêu lại."""
	return "%d-%s" % (time.time() * 1000, secrets.token_hex(3))


def tro_ly_doc(ht):
	"""Trợ lý được đọc hội thoại này không: chat riêng, chat Sonneto, form quảng cáo thì không. MỘT nơi trả lời."""
	return chat_rieng.chu_cua(ht) is None and not t.may_im(frappe.db.get_value(DT_HT, ht, "kenh"))


def _bao_chuong(ht, luc):
	"""Khách vừa nhắn: đổi mã sau commit để app đang mở kêu. Tin cũ đọc bù từ kênh (quá TIN_MOI_PHUT) thì không kêu."""
	if get_datetime(luc) < now_datetime() - datetime.timedelta(minutes=TIN_MOI_PHUT):
		return
	chu = chat_rieng.chu_cua(ht)
	if chu == "":
		return
	khoa = KHOA_TIN_KHACH + (":" + chu if chu else "")

	def dat():
		try:
			frappe.cache().set_value(khoa, ma_tin_khach(), expires_in_sec=86400)
		except Exception:
			# Mất một tiếng chuông, không được làm hỏng việc nhận tin.
			pass
	frappe.db.after_commit.add(dat)


def bao_man(ht, sau_commit=False):
	"""Báo mọi màn chat đang mở là hội thoại vừa đổi. MỘT chỗ cho mọi nơi (v1082).
	Đổi mã nhịp SAU commit: màn thấy nhịp mới rồi mới đọc, đọc trước commit là sót tin."""
	def dat():
		try:
			frappe.cache().set_value(KHOA_NHIP, secrets.token_hex(6), expires_in_sec=86400)
		except Exception:
			# Nhịp chỉ để hiện nhanh; hỏng thì màn vẫn tự tải lại mỗi 15 giây.
			pass
	# Chat riêng: chỉ báo máy của chủ, người khác không biết có tin.
	chu = chat_rieng.chu_cua(ht)
	frappe.publish_realtime(SU_KIEN, {"ht": ht}, after_commit=sau_commit, **({"user": chu} if chu is not None else {}))
	if sau_commit:
		frappe.db.after_commit.add(dat)
	else:
		dat()


@frappe.whitelist()
def nhip():
	"""Màn chat hỏi mỗi 3 giây: có gì mới không. Chỉ đọc bộ nhớ đệm, không chạm bảng hội thoại;
	mã đổi thì màn mới tải lại. Không có nội dung khách trong lời trả."""
	_kiem()
	from vagabond import pancake_tin

	pancake_tin.nhac_quet()
	kho, toi = frappe.cache(), chat_rieng.nguoi_xem()
	return {"n": kho.get_value(KHOA_NHIP) or "", "k": kho.get_value(KHOA_TIN_KHACH) or "",
		"kr": (kho.get_value(KHOA_TIN_KHACH + ":" + toi) or "") if toi else ""}


# ---------------------------------------------------------------- gọi kênh

class LoiGui(Exception):
	"""Kênh TỪ CHỐI tin: chắc chắn chưa tới khách, bấm lại gửi được."""


class LoiChuaRo(LoiGui):
	"""Mất phản hồi SAU khi yêu cầu đã đi (hết giờ chờ, lỗi đọc trả lời): kênh có
	thể đã gửi cho khách. Giữ khoá gửi, không cho gửi lại cùng câu (Codex #671)."""


CHU_CHUA_RO = ("Chưa biết khách đã nhận tin chưa (mất phản hồi từ kênh). Xem tin trên Messenger, Zalo hoặc "
	"Pancake; khách chưa nhận thì sửa câu rồi gửi lại.")


class LoiMaTrang(LoiGui):
	"""Meta từ chối mã Trang (mã lỗi 190): chắc chắn chưa gửi, được xin mã mới rồi gửi lại."""


def _token_trang(lam_moi=False, kenh=""):
	"""Mã Trang để gửi tin; kênh Sonneto lấy mã của Trang Sonneto, không bao giờ mượn Trang The Vagabond. v1082: trước đây mỗi tin hỏi Meta /me/accounts rồi mới gửi, Sales chờ gấp
	đôi (đo 26/12: 2,3 tới 2,9 giây một tin). Nay giữ sẵn tối đa GIO_MA_TRANG giờ, lưu dạng MÃ HOÁ
	bằng khoá của site. Khoá nhớ gồm dấu của mã khai ở Cài đặt nên đổi mã hay đổi Trang là áp ngay."""
	import hashlib

	from frappe.utils.password import decrypt, encrypt

	from vagabond import mxh

	c, hieu = mxh._cfg(), mxh.HIEU_SO if SO.la(kenh) else mxh.HIEU_VGB
	khoa = "vgb_ma_trang:" + hashlib.sha256(json.dumps(mxh.nguon_cua(c, hieu)).encode()).hexdigest()[:24]
	if not lam_moi:
		try:
			luu = frappe.cache().get_value(khoa)
			if luu:
				return decrypt(luu)
		except Exception:
			# Bản nhớ hỏng thì xin lại Meta như trước, không chặn Sales gửi.
			pass
	try:
		tok = mxh._trang_hieu(c, hieu)["token"]
	except mxh.LoiDang as e:
		raise LoiGui(e.chu)
	try:
		frappe.cache().set_value(khoa, encrypt(tok), expires_in_sec=GIO_MA_TRANG * 3600)
	except Exception:
		pass
	return tok


GIO_MA_TRANG = 6


def _graph_trang(phuong_thuc, duong, *, kenh, **k):
	"""Gọi Meta bằng mã Trang đã giữ sẵn. kenh bắt buộc để không nơi nào quên mà gửi nhầm từ Trang khác. Mã cũ bị từ chối thì xin mã mới, gọi lại ĐÚNG MỘT lần.
	Lỗi khác, nhất là Chưa rõ, ném thẳng: gọi lại có thể gửi khách hai tin."""
	try:
		return _graph(phuong_thuc, duong, _token_trang(kenh=kenh), **k)
	except LoiMaTrang:
		return _graph(phuong_thuc, duong, _token_trang(lam_moi=True, kenh=kenh), **k)


def _graph(phuong_thuc, duong, tok, params=None, than=None, form=None, tep=None):
	"""form, tep: gửi kèm nội dung tệp (tep_khach.py) thay cho thân JSON."""
	import requests

	from vagabond import mxh
	from vagabond.lib import giau_khoa

	p = dict(params or {})
	p["access_token"] = tok
	try:
		r = requests.request(phuong_thuc, "%s/%s" % (mxh.GRAPH, duong), params=p, json=than, timeout=60 if tep else 20,
			**({"data": form, "files": tep} if tep else {}))
	except requests.exceptions.ConnectTimeout:
		# Chưa nối được tới Meta: yêu cầu chưa đi, chắc chắn chưa gửi.
		raise LoiGui("Chưa gọi được Meta (mất kết nối). Bấm gửi lại sau ít phút.")
	except Exception:
		frappe.log_error(title="Chat tư vấn khách: lỗi mạng khi gọi Meta", message=giau_khoa(frappe.get_traceback()))
		raise LoiChuaRo(CHU_CHUA_RO)
	try:
		j = r.json() if r.content else {}
	except ValueError:
		if r.status_code < 400:
			raise LoiChuaRo(CHU_CHUA_RO)
		j = {}
	if r.status_code >= 400 or (isinstance(j, dict) and j.get("error")):
		loi = j.get("error") if isinstance(j, dict) else None
		lop = LoiMaTrang if isinstance(loi, dict) and cint(loi.get("code")) == 190 else LoiGui
		raise lop(t.loi_giu_chat(j) or mxh.loi_de_hieu("Facebook", j))
	return j if isinstance(j, dict) else {}


def _zalo_get(duong, params, goc=None):
	"""goc: gốc đường dẫn khác OA_API (zalo_oa.OA_API_DOC_TIN)."""
	import requests

	from vagabond import zalo
	from vagabond.lib import TIMEOUT
	from vagabond.zalo_oa import OA_API, ket_qua_zalo

	from vagabond.lib import cfg

	tok = zalo.token(cfg())
	r = requests.get("%s/%s" % (goc or OA_API, duong), headers={"access_token": tok}, params=params, timeout=TIMEOUT)
	j = r.json() if r.content else {}
	ok, loi = ket_qua_zalo(j)
	return ok, loi, j


def _gui_kenh(h, chu, msg=None):
	"""Gửi một tin qua API chính thức của kênh. Trả mã tin của kênh; lỗi thì ném LoiGui.
	msg (v764): thân tin đúng khuôn của kênh (thẻ món, hop_thu_thuan.goi_the_mon); không có thì gửi chữ."""
	if frappe.flags.get("vagabond_kiem_that"):
		raise LoiGui("Đang chạy kiểm thử tích hợp, không gửi tin ra ngoài.")
	if (msg or {}).get("vgb_tep"):
		from vagabond import tep_khach

		return tep_khach.gui_kenh(h, msg["vgb_tep"], P.qua_pancake(cd(), h.kenh))
	if P.qua_pancake(cd(), h.kenh):
		from vagabond import pancake_tin

		return pancake_tin.gui(h, (msg or {}).get("text") or chu)
	if SO.goc(h.kenh) in ("facebook", "instagram"):
		j = _graph_trang("POST", "me/messages", kenh=h.kenh, than={"recipient": {"id": h.ma_khach_kenh},
			"messaging_type": "RESPONSE", "message": msg or {"text": chu}})
		return str(j.get("message_id") or "")
	if h.kenh == "zalo":
		from vagabond import zalo_oa

		ok, loi, j = zalo_oa._post("message/cs", {"recipient": {"user_id": h.ma_khach_kenh}, "message": msg or {"text": chu}})
		if not ok and loi == "Không gọi được Zalo":
			raise LoiChuaRo(CHU_CHUA_RO)
		if not ok:
			raise LoiGui("Zalo chưa nhận tin: %s" % (loi or "lỗi không rõ"))
		return str(((j or {}).get("data") or {}).get("message_id") or "")
	if h.kenh == "whatsapp":
		from vagabond import whatsapp
		from vagabond.lib import cfg, key

		c = cfg()
		phone_id, tok = whatsapp.chi_so(c.get("wa_phone_id")), key(c, "wa_token")
		if not (phone_id and tok):
			raise LoiGui("Chưa điền Phone Number ID hoặc token WhatsApp trong Cài đặt lõi và API.")
		than = {"messaging_product": "whatsapp", "to": whatsapp.chi_so(h.ma_khach_kenh)}
		than.update(msg or {"type": "text", "text": {"body": chu}})
		ma, j = whatsapp._goi("POST", "%s/messages" % phone_id, tok, than)
		if not ma:
			# whatsapp._goi trả 0 khi lỗi mạng: không biết Meta đã nhận chưa.
			raise LoiChuaRo(CHU_CHUA_RO)
		if ma not in (200, 201) or (j or {}).get("error"):
			raise LoiGui("WhatsApp chưa nhận tin: %s" % (((j or {}).get("error") or {}).get("message") or "lỗi không rõ"))
		return str((((j or {}).get("messages") or [{}])[0]).get("id") or "")
	raise LoiGui("Kênh lạ.")


# ---------------------------------------------------------------- gửi

def kiem_truoc_gui(h, chu, c, bay_gio):
	"""Câu chặn trước khi gửi, hoặc "" nếu gửi được. Dùng chung cho Sales gửi
	tay, trợ lý tự gửi và tin QR, để không đường nào lọt."""
	chu = str(chu or "").strip()
	if not chu:
		return "Tin trống."
	if len(chu) > TRAN_TIN:
		return "Tin dài quá %d ký tự, tách thành hai tin." % TRAN_TIN
	so = t.so_tai_khoan_trong(chu)
	if so:
		return ("Tin có dãy số %s giống số tài khoản ngân hàng nên hệ thống không gửi. Gửi mã QR hoặc link "
			"thanh toán của đơn thay cho số tài khoản." % so)
	if h.kenh == t.FQ.KENH:
		return "Khách điền form quảng cáo chưa nhắn tin nên không trả lời ở đây được. Gọi điện hoặc nhắn Zalo cho khách."
	if not gui_bat(c, h.kenh):
		return ("Kênh %s chưa bật trả lời từ hệ thống (đang chạy song song với Pancake). Trả lời trên Pancake, "
			"hoặc nhờ quản trị hệ thống bật ở Cài đặt Madeleine." % t.TEN_KENH[h.kenh])
	cs = t.cua_so(h.kenh, _giay(h.khach_nhan_cuoi), _giay(bay_gio))
	if not cs["mo"]:
		return ("Đã quá thời gian được nhắn của %s (khách nhắn lần cuối quá %d giờ). Gọi điện hoặc nhắn Zalo cho khách."
			% (t.TEN_KENH[h.kenh], t.CUA_SO_GIO[h.kenh]))
	return ""


def _tin_khach_cuoi(ht):
	r = frappe.get_all(DT_TIN, filters={"hoi_thoai": ht, "chieu": "Vào"}, fields=["name"],
		order_by="luc desc, creation desc", limit_page_length=1)
	return r[0].name if r else ""


def gui_trong_khoa(ht, chu, nguon, nguoi, khoa_gui, du_thao=None, tin_khach_cuoi=None, goi=None, ban_goi_y=None):
	"""Gửi một tin. Khoá hội thoại, ghi dòng Đang gửi và commit TRƯỚC khi gọi
	kênh: bấm hai lần (cùng khoa_gui) thì lần sau trả dòng đã có, không gửi lại.
	tin_khach_cuoi (trợ lý tự gửi): tin khách mà câu soạn trả lời; khách đã nhắn
	thêm thì KHÔNG gửi, câu soạn nằm lại chờ Sales (Codex #671).
	goi (v764 thẻ món, v1093 tệp): {"loai", "msg", "the", "tep"} một tin đúng khuôn kênh; chu là chữ lưu sổ của tin đó.
	ban_goi_y (v1131): câu Gợi ý cho Sales mà Sales chèn rồi gửi; ghi vào ban_tro_ly để học chỗ Sales sửa.
	Trả dict {ok, tin, loi, chua_ro, bo_qua}."""
	frappe.db.sql("select name from `tab%s` where name = %%s for update" % DT_HT, ht)
	h = frappe.db.get_value(DT_HT, ht, "*", as_dict=True)
	if not h:
		frappe.throw("Không tìm thấy hội thoại.")
	c = cd()
	chu_rieng = (h.get("chu_rieng") or "") if h.kenh == P.RIENG else None
	if chu_rieng is not None:
		if not nguoi:
			# v1144: máy không tự gửi gì vào chat riêng, chỉ chủ bấm mới gửi.
			return {"ok": 0, "tin": du_thao or "", "bo_qua": 1, "loi": "Máy không tự gửi tin vào chat riêng."}
		chat_rieng.kiem_chu(chu_rieng)
		if nguoi != chu_rieng or c.get("zcr_chu") != chu_rieng:
			frappe.throw("Số Zalo riêng này không còn nối với tài khoản của bạn nên chưa gửi được. Báo quản trị hệ thống xem mục Kết nối kênh.",
				frappe.PermissionError, title="Chưa gửi được")
	if not nguoi and P.la_nhom(h.get("ma_khach_kenh")):
		# v1082: máy không tự gửi gì vào nhóm chat, chỉ Sales bấm mới gửi.
		return {"ok": 0, "tin": du_thao or "", "bo_qua": 1, "loi": "Máy không tự gửi tin vào nhóm chat."}
	if not nguoi and SO.la(h.kenh):
		return {"ok": 0, "tin": du_thao or "", "bo_qua": 1, "loi": SO.CHU_MAY}
	if tin_khach_cuoi and _tin_khach_cuoi(ht) != tin_khach_cuoi:
		return {"ok": 0, "tin": du_thao or "", "bo_qua": 1,
			"loi": "Khách vừa nhắn thêm sau câu trợ lý soạn: câu soạn chờ Sales duyệt."}
	if tin_khach_cuoi and h.get("loai_chat") == "Khiếu nại":
		# v777 (Codex #716): đọc loại chat HIỆN HÀNH dưới khoá. Sales vừa đổi sang Khiếu nại trong lúc
		# trợ lý đang soạn thì câu soạn không tự gửi, nằm lại chờ Sales duyệt.
		return {"ok": 0, "tin": du_thao or "", "bo_qua": 1,
			"loi": "Hội thoại đang là Khiếu nại: câu trợ lý soạn chờ Sales duyệt."}
	if khoa_gui:
		cu = frappe.db.get_value(DT_TIN, {"hoi_thoai": ht, "khoa_gui": khoa_gui}, ["name", "trang_thai", "loi"], as_dict=True)
		if cu and cu.trang_thai == "Lỗi":
			# Lần trước kênh đã TỪ CHỐI (chắc chắn chưa tới khách): nhả khoá để
			# bấm lại gửi được, dòng lỗi cũ giữ trong lịch sử.
			frappe.db.set_value(DT_TIN, cu.name, "khoa_gui", "")
		elif cu:
			return {"ok": 1 if cu.trang_thai == "Đã gửi" else 0, "tin": cu.name, "lap": 1,
				"chua_ro": 1 if cu.trang_thai == "Chưa rõ" else 0,
				"loi": "" if cu.trang_thai == "Đã gửi" else CHU_CHUA_RO if cu.trang_thai == "Chưa rõ"
					else "Tin trước đang gửi, chờ vài giây rồi mở lại hội thoại."}
	bay_gio = now_datetime()
	chan = kiem_truoc_gui(h, chu, c, bay_gio)
	if chan:
		frappe.throw(chan, title="Chưa gửi được")
	chu = str(chu).strip()
	if du_thao:
		d = frappe.get_doc(DT_TIN, du_thao)
		if d.hoi_thoai != ht or d.trang_thai != "Chờ duyệt":
			frappe.throw("Câu trợ lý soạn này đã được gửi hoặc bỏ. Mở lại hội thoại.")
		if (d.noi_dung or "").strip() != chu:
			nguon = "Sales"
			# v811 (#774 mục 7.2): giữ bản trợ lý soạn để học chỗ Sales sửa (lần sửa đầu là bản gốc).
			if not d.get("ban_tro_ly"):
				d.ban_tro_ly = d.noi_dung or ""
		d.update({"noi_dung": chu, "trang_thai": "Đang gửi", "nguon": nguon, "nguoi": nguoi, "luc": bay_gio,
			"khoa_gui": khoa_gui or "", "loi": ""})
		d.save(ignore_permissions=True)
	else:
		d = frappe.get_doc({"doctype": DT_TIN, "hoi_thoai": ht, "chieu": "Ra", "loai": (goi or {}).get("loai") or "Chữ",
			"noi_dung": chu, "ma_tin": "gui:" + secrets.token_hex(10), "luc": bay_gio, "nguon": nguon, "nguoi": nguoi,
			"trang_thai": "Đang gửi", "khoa_gui": khoa_gui or "", "tep": (goi or {}).get("tep") or "",
			"the_mon": json.dumps((goi or {}).get("the"), ensure_ascii=False) if (goi or {}).get("the") else "",
			"ban_tro_ly": ban_goi_y or ""})
		d.insert(ignore_permissions=True)
	frappe.db.commit()
	try:
		ma = _gui_kenh(h, chu, goi["msg"]) if goi else _gui_kenh(h, chu)
	except LoiGui as e:
		# Tin vọng của Trang có thể đã tới TRONG lúc chờ kênh và ghi dòng này Đã gửi
		# (_xac_nhan_chua_ro): khoá dòng, đọc lại rồi mới ghi, không đè xác nhận đó.
		if frappe.db.get_value(DT_TIN, d.name, "trang_thai", for_update=True) != "Đã gửi":
			if isinstance(e, LoiChuaRo):
				# Giữ khoa_gui: bấm lại cùng câu trả lời Chưa rõ, không gửi lần hai. Tin
				# vọng cùng câu tới sau sẽ chuyển dòng này thành Đã gửi.
				frappe.db.set_value(DT_TIN, d.name, {"trang_thai": "Chưa rõ", "loi": str(e)[:500]})
				frappe.db.commit()
				return {"ok": 0, "tin": d.name, "loi": str(e), "chua_ro": 1}
			frappe.db.set_value(DT_TIN, d.name, {"trang_thai": "Lỗi", "loi": str(e)[:500]})
			frappe.db.commit()
			return {"ok": 0, "tin": d.name, "loi": str(e)}
		ma = None
	cap = {"trang_thai": "Đã gửi"}
	if ma and not frappe.db.exists(DT_TIN, {"ma_tin": t.khoa_tin(h.kenh, ma)}):
		cap["ma_tin"] = t.khoa_tin(h.kenh, ma)
	frappe.db.set_value(DT_TIN, d.name, cap)
	# Khoá và đọc lại hội thoại SAU lời gọi kênh: khách có thể đã nhắn thêm trong
	# lúc chờ (commit trước khi gọi kênh đã nhả khoá).
	frappe.db.sql("select name from `tab%s` where name = %%s for update" % DT_HT, ht)
	h2 = frappe.db.get_value(DT_HT, ht, ["khach_nhan_cuoi", "tin_cuoi_luc", "giai_doan", "sales"], as_dict=True) or {}
	ht_cap = t.cap_sau_gui(h.khach_nhan_cuoi, h2, chu, bay_gio, nguoi, nguon)
	if ht_cap:
		frappe.db.set_value(DT_HT, ht, chat_rieng.cap_tin_cuoi(ht_cap, chu_rieng), update_modified=True)
	_tinh_du_thao(ht)
	if not du_thao and cint(h.get("cho_nhac")):
		# v1219: Sales tự nhắn tin khác thì câu nhắn lại đang chờ bỏ luôn, khách không nhận hai câu.
		from vagabond import nhac_khach

		nhac_khach.bo_nhap(ht)
	if nguoi and cint(h.get("hua_nhan_lai")):
		from vagabond import nhac_khach

		nhac_khach.sales_da_nhan(ht, h)
	frappe.db.commit()
	bao_man(ht)
	return {"ok": 1, "tin": d.name, "loi": ""}


def _tra_loi_cuoi(ht):
	"""Lúc tiệm trả lời khách gần nhất (Sales, Trang, Pancake hay trợ lý tự gửi); tin hệ thống tự báo không tính."""
	r = frappe.get_all(DT_TIN, filters={"hoi_thoai": ht, "chieu": "Ra", "trang_thai": "Đã gửi",
		"nguon": ["in", TIEM_DAP]}, pluck="luc", order_by="luc desc", limit_page_length=1)
	return r[0] if r else None


def _tinh_du_thao(ht):
	"""MỘT nơi tính hội thoại còn câu soạn chờ Sales không, và có phải câu nhắn lại khách (v1219)."""
	cho = frappe.get_all(DT_TIN, filters={"hoi_thoai": ht, "trang_thai": "Chờ duyệt"}, pluck="nhac_lai", limit_page_length=0)
	frappe.db.set_value(DT_HT, ht, {"co_du_thao": 1 if cho else 0, "cho_nhac": 1 if any(cho) else 0}, update_modified=False)


@frappe.whitelist(methods=["POST"])
@chat_rieng.kin
def gui(ht=None, noi_dung=None, khoa_gui=None, du_thao=None, goi_y=None):
	"""Sales gửi tin (hoặc gửi câu trợ lý soạn, có thể đã sửa).
	goi_y=1 (v1131): ô soạn có câu "hỏi phần còn thiếu" Sales chèn từ Gợi ý cho Sales. Máy chủ lấy câu gốc từ
	gợi ý đang lưu trên hội thoại (không tin chữ máy khách gửi lên) và ghi làm bản gốc để học chỗ Sales sửa."""
	ht = str(ht or "")
	_kiem(ht)
	du_thao = str(du_thao or "") or None
	chat_rieng.kiem_tin(du_thao)
	if du_thao:
		from vagabond import nhac_khach

		nhac_khach.truoc_khi_gui(ht, du_thao)
	ban_goi_y = ""
	if cint(goi_y) and not du_thao:
		from vagabond import tro_ly_tu_lieu_thuan as TLT

		ban_goi_y = TLT.cau_goi_y_goc(frappe.db.get_value(DT_HT, ht, "goi_y"), noi_dung)
	from vagabond import gop_kenh

	luc = now_datetime()
	mon = _mon_kem(du_thao)
	kq = gui_trong_khoa(ht, noi_dung, "Trợ lý" if du_thao else "Sales", frappe.session.user,
		str(khoa_gui or "")[:60], du_thao, ban_goi_y=ban_goi_y or None)
	if not kq["ok"]:
		frappe.throw(kq["loi"] or "Kênh chưa nhận tin.", title="Chưa gửi được")
	gop_kenh.da_tra_loi(ht, luc)
	if mon:
		# v810: câu trợ lý soạn kèm thẻ món; Sales duyệt câu thì thẻ đi theo, khoá riêng theo câu nên
		# bấm lại không gửi trùng thẻ đã tới khách.
		try:
			r = gui_the(ht, mon, "", "Sales", frappe.session.user, "dt:%s:mon" % du_thao)
		except frappe.ValidationError as e:
			frappe.db.rollback()
			r = {"loi": str(e)}
		if r["loi"]:
			frappe.throw("Đã gửi câu trả lời. Thẻ món chưa gửi được: %s Bấm Gửi món để gửi lại thẻ." % r["loi"],
				title="Chưa gửi xong")
	return kq


def _mon_kem(du_thao):
	"""Mã món trợ lý định gửi kèm câu soạn (ô mon_kem, JSON [{ma, ten}])."""
	if not du_thao:
		return []
	try:
		ds = json.loads(frappe.db.get_value(DT_TIN, du_thao, "mon_kem") or "[]")
	except ValueError:
		return []
	return [x["ma"] for x in ds if isinstance(x, dict) and x.get("ma")]


@frappe.whitelist(methods=["POST"])
@chat_rieng.kin
def gui_mon(ht=None, mon=None, chu_kem=None, khoa_gui=None):
	"""v764 (anh Việt duyệt 09/12/2026): Sales tick một hoặc nhiều món, gửi khách thẻ có ảnh, giá, mô tả
	và hai nút "Xem và đặt trên web", "Đặt qua tin nhắn". Một lần bấm có thể ra nhiều tin (câu kèm, băng
	chuyền, hay mỗi món một tin ở Zalo, WhatsApp): mỗi tin một khoá gửi riêng theo vai tin (khoa_gui:chu, :the, :mon:i, :nut), nên
	bấm lại sau lỗi chỉ gửi những tin chưa đi, không gửi trùng tin đã tới khách."""
	_kiem(ht)
	from vagabond import gop_kenh

	luc = now_datetime()
	ma_ds = json.loads(mon) if isinstance(mon, str) and mon.strip().startswith("[") else mon
	r = gui_the(str(ht or ""), ma_ds, chu_kem, "Sales", frappe.session.user, str(khoa_gui or "")[:50] or secrets.token_hex(8))
	if r["loi"]:
		truoc = ("Đã gửi %d trên %d tin. " % (r["da"], r["tong"])) if r["da"] else ""
		frappe.throw(truoc + r["loi"] + (" Bấm gửi lại: tin đã tới khách không gửi lại."
			if r["da"] and not r["chua_ro"] else ""), title="Chưa gửi xong")
	gop_kenh.da_tra_loi(str(ht or ""), luc)
	return {"ok": 1, "so_tin": r["tong"], "so_mon": r["so_mon"]}


def gui_the(ht, ma_ds, chu_kem, nguon, nguoi, khoa, tin_khach_cuoi=None):
	"""Một cửa gửi thẻ món cho nút Gửi món của Sales và cho trợ lý (v810, anh Việt 14/12/2026: trợ lý
	dùng Gửi món thay đoạn chữ dài). Mã món kiểm lại ở cửa ghi: đang bán, có giá, không mã sỉ (ném lỗi).
	Lỗi kênh không ném: trả {"da", "tong", "loi", "chua_ro", "so_mon"} để bên gọi báo đúng chỗ.
	tin_khach_cuoi (trợ lý tự gửi, Codex #775): tin khách mà câu trả lời đáp; cửa gửi kiểm lại dưới khoá
	TRƯỚC TỪNG TIN, khách đã nhắn thêm hay hội thoại thành Khiếu nại thì dừng, không gửi tiếp thẻ."""
	from vagabond import hop_thu_don

	ma_ds, loi = t.chon_mon_hop_le(ma_ds)
	if loi:
		frappe.throw(loi, title="Chưa gửi được")
	si = [m for m in ma_ds if hop_thu_don.la_ma_si(m)]
	if si:
		frappe.throw("Món %s là mã bánh sỉ, không gửi cho khách lẻ. Bỏ món này rồi gửi lại." % ", ".join(si), title="Chưa gửi được")
	the = hop_thu_don.the_mon_cua(ma_ds)
	la = [m for m in ma_ds if m not in {x["ma"] for x in the}]
	if la:
		frappe.throw("Món %s không còn bán hoặc chưa có giá. Bỏ món này rồi gửi lại." % ", ".join(la), title="Chưa gửi được")
	kenh = frappe.db.get_value(DT_HT, ht, "kenh")
	if not kenh:
		frappe.throw("Không tìm thấy hội thoại.")
	chu_kem = str(chu_kem or "").strip()[:TRAN_TIN]
	goi_ds = P.goi_the_mon(the, chu_kem) if P.qua_pancake(cd(), kenh) else t.goi_the_mon(kenh, the, chu_kem)
	da = 0
	for g in goi_ds:
		kq = gui_trong_khoa(ht, g["chu"], nguon, nguoi, "%s:%s" % (khoa, g["vai"]), tin_khach_cuoi=tin_khach_cuoi, goi=g)
		if not kq["ok"]:
			return {"da": da, "tong": len(goi_ds), "loi": kq["loi"] or "Kênh chưa nhận tin.",
				"chua_ro": 1 if kq.get("chua_ro") else 0, "so_mon": len(the)}
		da += 1
	return {"da": da, "tong": len(goi_ds), "loi": "", "chua_ro": 0, "so_mon": len(the)}


@frappe.whitelist(methods=["POST"])
def bo_du_thao(tin=None):
	_kiem()
	chat_rieng.kiem_tin(tin)
	d = frappe.get_doc(DT_TIN, tin)
	# Khoá hội thoại như cửa gửi rồi đọc lại: trợ lý có thể vừa nhận câu này để tự gửi.
	frappe.db.sql("select name from `tab%s` where name = %%s for update" % DT_HT, d.hoi_thoai)
	if frappe.db.get_value(DT_TIN, d.name, "trang_thai", for_update=True) == "Chờ duyệt":
		frappe.db.set_value(DT_TIN, d.name, {"trang_thai": "Đã bỏ", "nguoi": frappe.session.user})
		_tinh_du_thao(d.hoi_thoai)
		frappe.db.commit()
	return {"ok": 1}


# ---------------------------------------------------------------- danh sách

def _ds_dong(r, bay_gio_giay):
	r = dict(r)
	r["la_nhom"] = 1 if P.la_nhom(r.get("ma_khach_kenh")) else 0
	kin = r.pop("tin_cuoi_kin", None)
	if r.pop("chu_rieng", None):
		r["tin_cuoi"] = chat_rieng.mo_chu(kin, chat_rieng.nguoi_xem()) or ""
	han = _giay(r.get("han_nhan"))
	r["tt"] = t.trang_thai_dong(dict(r, han_nhan=han), bay_gio_giay)
	r["tt_chu"], r["tt_mau"] = t.TT_DONG[r["tt"]]
	# v1335: đã trả lời khách rồi thì nhãn "Trợ lý đã soạn" không còn đúng (câu soạn cũ không bày nữa).
	r["co_du_thao"] = 1 if cint(r.get("co_du_thao")) and (cint(r.get("cho_tra_loi")) or cint(r.get("cho_nhac"))) else 0
	r["may_dap"] = t.con_may(r)
	r["con"] = t.chu_con_lai(han - bay_gio_giay) if han > bay_gio_giay else "Hết giờ nhắn"
	r["tin_cuoi_luc"] = str(r.get("tin_cuoi_luc") or "")
	r["han_nhan"] = str(r.get("han_nhan") or "")
	r["hen_luc"] = str(r.get("hen_luc") or "")
	return r


COT_DS = ("name", "kenh", "ten_hien", "ten_kenh_khach", "anh_dai_dien", "khach", "sdt", "sales", "giai_doan",
	"hua_nhan_lai", "hen_luc", "tin_cuoi", "tin_cuoi_luc", "tin_cuoi_chieu", "han_nhan", "cho_tra_loi",
	"so_chua_doc", "may_dap", "co_du_thao", "cho_nhac", "loai_chat", "ma_khach_kenh", "chu_rieng", "tin_cuoi_kin")


def _dem_khach(where, ts, gop):
	from vagabond import gop_kenh

	return cint(frappe.db.sql("select %s from `tab%s` h where %s" % (gop_kenh.DEM, DT_HT, where), (gop,) + tuple(ts))[0][0])


def _dem_theo(cot, where, ts, gop):
	from vagabond import gop_kenh

	return frappe.db.sql("select %s, %s from `tab%s` h where %s group by %s" % (cot, gop_kenh.DEM, DT_HT, where, cot), (gop,) + tuple(ts))


@frappe.whitelist()
@chat_rieng.kin
def danh_sach(tt="", kenh="", so_ngay=1, tim="", bat_dau=0, giai_doan="", loai="", sdt="", sales="", xep=""):
	"""Màn Chat tư vấn khách: dòng hội thoại kèm số đếm từng chip trên ĐỦ bộ lọc."""
	_kiem()
	from vagabond import pancake_tin

	pancake_tin.nhac_quet()
	bay_gio = now_datetime()
	bg = _sql_luc(bay_gio)
	so_ngay = cint(so_ngay)
	if so_ngay not in t.LOC_NGAY:
		so_ngay = 1
	from vagabond import gop_kenh
	from vagabond.khach_hang import ds_khach_gop

	# v1060: một khách nhiều kênh là một dòng, mọi số đếm là số khách.
	gop = tuple(ds_khach_gop())
	tt = tri_sach(tt, t.LOC_TT)
	from vagabond import goi_y_sales_thuan as G
	from vagabond.bo_loc_luu import tri

	kenh = tri_sach(kenh, t.KENH)
	gd = giai_doan if giai_doan in t.GIAI_DOAN else ""
	loai = tri_sach(loai, G.LOAI_CHAT)
	sdt = sdt if sdt in (t.SDT_CO, t.SDT_KHONG) else ""
	sales, xep = str(sales or "")[:2000], "doi" if xep == "doi" else ""
	# Người đang xem: chat riêng chỉ hiện khi đúng chủ (dk_loc). Đăng nhập hộ thì ra chuỗi rỗng, không thấy chat riêng.
	nguoi = chat_rieng.nguoi_xem()
	from vagabond import tim_tin

	don = tim_tin.ht_theo_don(tim)
	try:
		where, ts = t.dk_loc(tt, kenh, so_ngay, tim, nguoi, bg, gd, loai, sdt, sales, don=don)
	except ValueError:
		frappe.throw("Bộ lọc không hợp lệ.")
	bat_dau = max(0, cint(bat_dau))
	# Thứ tự lấy từ một nguồn t.thu_tu, cùng thứ tự trên mọi trang.
	xep_theo, so_bg = t.thu_tu(xep, DT_TIN)
	dong = frappe.db.sql("select %s from `tab%s` h where %s order by %s limit %%s offset %%s"
		% (", ".join("h." + x for x in COT_DS), DT_HT, gop_kenh.dk_mot_dong(where, DT_HT), xep_theo),
		tuple(ts) + (gop,) + tuple(ts) + (bg,) * so_bg + (TRANG_DS + 1, bat_dau), as_dict=True)
	con = 1 if len(dong) > TRANG_DS else 0
	dong = dong[:TRANG_DS]
	g = _giay(bay_gio)
	dem_tt = {}
	for ma in t.LOC_TT:
		w, p = t.dk_loc(ma, kenh, so_ngay, tim, nguoi, bg, gd, loai, sdt, sales, don=don)
		dem_tt[ma] = _dem_khach(w, p, gop)
	w, p = t.dk_loc(tt, "", so_ngay, tim, nguoi, bg, gd, loai, sdt, sales, don=don)
	dem_kenh = {"": _dem_khach(w, p, gop)}
	for k, n in _dem_theo("h.kenh", w, p, gop):
		dem_kenh[k] = cint(n)
	# Hai chip hiệu: khách nhắn nhiều kênh là một dòng nên đếm bằng đúng phép lọc, không cộng trừ số theo kênh.
	dem_hieu = {"vgb": dem_kenh[""], "so": 0}
	if any(dem_kenh.get(k) for k in SO.KENH):
		for ma, loc in SO.LOC_HIEU.items():
			w, p = t.dk_loc(tt, loc, so_ngay, tim, nguoi, bg, gd, loai, sdt, sales, don=don)
			dem_hieu[ma] = _dem_khach(w, p, gop)
	# v777: chip loại chat có đếm trên ĐỦ bộ lọc đang xem (trừ chính chip loại).
	w, p = t.dk_loc(tt, kenh, so_ngay, tim, nguoi, bg, gd, "", sdt, sales, don=don)
	dem_loai = {"": _dem_khach(w, p, gop)}
	for k, n in _dem_theo("ifnull(h.loai_chat, '')", w, p, gop):
		if k:
			dem_loai[k] = cint(n)
	dem_sdt = {}
	for ma in ("", t.SDT_CO, t.SDT_KHONG):
		w, p = t.dk_loc(tt, kenh, so_ngay, tim, nguoi, bg, gd, loai, ma, sales, don=don)
		dem_sdt[ma] = _dem_khach(w, p, gop)
	w, p = t.dk_loc(tt, kenh, so_ngay, tim, nguoi, bg, gd, loai, sdt, don=don)
	dem_sales = {"": _dem_khach(w, p, gop)}
	for k, n in _dem_theo("ifnull(h.sales, '')", w, p, gop):
		dem_sales[k or t.CHUA_CO_NGUOI] = cint(n)
	dang = [x for x in tri(sales)[1] if x != t.CHUA_CO_NGUOI]
	ten_sales = _ten_nguoi([r.sales for r in dong] + [x for x in dem_sales if x and x != t.CHUA_CO_NGUOI] + dang)
	ra = []
	for r in dong:
		x = _ds_dong(r, g)
		x["ten_sales"] = ten_sales.get(r.sales or "", "")
		x["loai_mau"] = G.MAU_LOAI.get(r.get("loai_chat") or "", "xm")
		ra.append(x)
	gop_kenh.them_vao_dong(ra)
	c = cd()
	return {
		"ds": ra, "con_nua": con, "bat_dau": bat_dau, "dem_tt": dem_tt, "dem_kenh": dem_kenh, "dem_hieu": dem_hieu, "giai_doan": gd,
		"loai": loai, "dem_loai": dem_loai, "dem_sdt": dem_sdt, "dem_sales": dem_sales,
		"sales_ds": sorted(({"k": x, "ten": ten_sales.get(x) or x.split("@")[0]} for x in set(dem_sales) | set(dang) if x and x != t.CHUA_CO_NGUOI),
			key=lambda x: x["ten"]) + [{"k": t.CHUA_CO_NGUOI, "ten": "Chưa có người"}],
		"loai_ds": [{"ma": x, "mau": G.MAU_LOAI[x]} for x in G.LOAI_CHAT],
		"tom": {"chua_tra_loi": dem_tt.get(t.TT_CHUA_TRA_LOI, 0), "cho_tt": dem_tt.get(t.TT_CHO_TT, 0),
			"hua": dem_tt.get(t.TT_HUA, 0)},
		"loc_tt": [{"ma": m, "ten": t.TEN_LOC_TT[m]} for m in t.LOC_TT],
		"loc_ngay": [{"ma": m, "ten": t.TEN_LOC_NGAY[m]} for m in t.LOC_NGAY],
		"kenh": [{"ma": k, "ten": t.TEN_KENH[k], "nhan": 1 if nhan_bat(c, k) else 0} for k in t.KENH
			if k != P.RIENG or chat_rieng.thay_kenh(c)],
		"bat": cint(c.get("bat")), "duoc_cai": 1 if _co(VAI_CAI) else 0,
	}


@frappe.whitelist()
def dem():
	"""Số trên ô Chat tư vấn khách ở trang chủ: khách ở Chưa trả lời. Chat tư vấn chưa
	bật hoặc người không có vai Sales thì 0, không báo lỗi trên trang chủ."""
	if not _co(VAI_XEM) or not cint(cd().get("bat")):
		return {"so": 0}
	from vagabond.khach_hang import ds_khach_gop

	w, p = t.dk_loc(t.TT_CHUA_TRA_LOI, "", 0, "", chat_rieng.nguoi_xem(), _sql_luc(now_datetime()))
	return {"so": _dem_khach(w, p, tuple(ds_khach_gop()))}


def _ten_nguoi(ds):
	ds = list({x for x in ds if x})
	if not ds:
		return {}
	return dict(frappe.db.sql("select name, full_name from `tabUser` where name in %s", (tuple(ds),)))


# ---------------------------------------------------------------- một hội thoại

@frappe.whitelist()
@chat_rieng.kin
def mo(ht=None, truoc=None, tu_chon=0, xem=1):
	"""Màn Hội thoại: đầu trang, tin nhắn (60 tin mới nhất, `truoc` để xem tin
	cũ hơn), câu trợ lý đang chờ duyệt, ghi chú nội bộ. Mở là đọc hết tin.
	v1116: đọc rồi là khách rời Chưa trả lời, nên máy tự tải lại, tự mở khách đầu danh sách thì gửi xem=0: tin mới tới mà
	không ai chạm vào khung chat vẫn là chưa đọc.
	v1060: tin của mọi kênh cùng khách trộn theo giờ; ht là kênh đang trả lời. tu_chon: máy chọn kênh trả lời
	(kênh khách vừa nhắn), app đọc lại ở ht.name."""
	_kiem(ht)
	from vagabond import da_xem, gop_kenh

	h = frappe.db.get_value(DT_HT, ht, "*", as_dict=True)
	if not h:
		frappe.throw("Không tìm thấy hội thoại.")
	c = cd()
	bay_gio = now_datetime()
	cac_ht = gop_kenh.nhom(ht, h.khach)
	kenh_ds = gop_kenh.kenh_ds(cac_ht, c, bay_gio) if len(cac_ht) > 1 else []
	if kenh_ds and cint(tu_chon):
		moi = gop_kenh.chon_tra_loi(kenh_ds, ht)
		if moi != ht:
			ht, h = moi, frappe.db.get_value(DT_HT, moi, "*", as_dict=True)
	# Lấy TRƯỚC khi đọc tin: khách nhắn thêm hay có người Đánh dấu chưa đọc giữa chừng thì modified đã đổi, phần đánh dấu ở
	# dưới không xoá. So modified chứ không so số đếm: người khác đọc xong rồi khách nhắn tiếp thì số quay về đúng số cũ (Codex #1097).
	chua_doc = {x.name: x for x in frappe.get_all(DT_HT, filters={"name": ["in", cac_ht]}, or_filters={"so_chua_doc": [">", 0], "may_dap": 1},
		fields=["name", "so_chua_doc", "may_dap", "modified"], limit_page_length=0)}
	loc = {"hoi_thoai": ["in", cac_ht], "trang_thai": ["not in", ["Chờ duyệt", "Đã bỏ"]], "chieu": ["!=", "Nội bộ"]}
	if truoc:
		loc["luc"] = ["<", truoc]
	tin = frappe.get_all(DT_TIN, filters=loc, fields=["name", "hoi_thoai", "chieu", "loai", "noi_dung", "tep", "luc", "nguon",
		"nguoi", "nguoi_gui", "trang_thai", "loi", "dua_tren", "the_mon", "chu_de", "danh_gia", "trich"], order_by="luc desc, creation desc",
		limit_page_length=TRANG_TIN + 1)
	con_cu = 1 if len(tin) > TRANG_TIN else 0
	tin = list(reversed(tin[:TRANG_TIN]))
	du_thao = frappe.get_all(DT_TIN, filters={"hoi_thoai": ht, "trang_thai": ["in", ["Chờ duyệt", "Đã bỏ"]]},
		fields=["name", "trang_thai", "noi_dung", "dua_tren", "nhom", "luc", "ly_do_cho", "mon_kem", "chu_de", "danh_gia", "nhac_lai"], order_by="luc desc",
		limit_page_length=0)
	# v1335: câu soạn cho tin đã trả lời xong thì không bày nữa, mỗi lúc chỉ một câu mới nhất.
	du_thao = t.cau_con_dung(du_thao, _tra_loi_cuoi(ht))
	ghi_chu = frappe.get_all(DT_TIN, filters={"hoi_thoai": ["in", cac_ht], "chieu": "Nội bộ"},
		fields=["name", "noi_dung", "tep", "luc", "nguoi"], order_by="luc desc", limit_page_length=20)
	ten = _ten_nguoi([x.nguoi for x in tin] + [x.nguoi for x in ghi_chu] + [h.sales])
	for x in tin + ghi_chu:
		x["ten_nguoi"] = ten.get(x.nguoi or "", "")
		x["luc"] = str(x.luc or "")
	if chat_rieng.la_rieng(h):
		chat_rieng.mo_dong(tin)
		chat_rieng.mo_dong(ghi_chu)
	trich_tin.gan(tin)
	for x in tin:
		# v764: thẻ món đã gửi, app vẽ lại thành thẻ có ảnh.
		try:
			x["the_mon"] = json.loads(x.the_mon) if x.get("the_mon") else []
		except ValueError:
			x["the_mon"] = []
	for x in du_thao:
		x["luc"] = str(x.luc or "")
		x["nhom_chu"] = [dict((a, b) for a, b, _ in t.NHOM_QUAN_TRONG).get(m, m) for m in (x.nhom or "").split(",") if m]
		# v810: thẻ món trợ lý định gửi kèm câu này (tên để Sales đọc trước khi duyệt).
		try:
			x["mon_kem"] = [m.get("ten") or m.get("ma") for m in json.loads(x.mon_kem or "[]") if isinstance(m, dict)]
		except ValueError:
			x["mon_kem"] = []
	if chua_doc and cint(xem) and not truoc:
		for x in chua_doc.values():
			frappe.db.sql("update `tab%s` set so_chua_doc = 0, may_dap = 0, doc_luc = %%s where name = %%s and modified = %%s" % DT_HT, (bay_gio, x.name, x.modified))
		frappe.db.commit()
		bao_man(ht)
		chua_doc = {}
	cs = t.cua_so(h.kenh, _giay(h.khach_nhan_cuoi), _giay(bay_gio))
	from vagabond import tin_tu_dong

	# v757: chip Gọi khách (anh/chị) và nút Mời đánh giá Google.
	them = tin_tu_dong.cho_hoi_thoai(ht, h.get("xung_ho"))
	from vagabond import hop_thu_goi_y

	# v777: loại chat, tóm tắt và Gợi ý cho Sales (chỉ Sales thấy).
	goi_y = hop_thu_goi_y.cho_hoi_thoai(h)
	# v810 (#774): một dòng cho Sales biết lượt trợ lý gần nhất làm gì và vì sao (chờ duyệt, trễ, lỗi).
	try:
		nk = json.loads(h.get("tl_trang_thai") or "{}")
	except ValueError:
		nk = {}
	tro_ly = t.chu_nhat_ky(nk, h.khach_nhan_cuoi, bay_gio, 0 if chat_rieng.la_rieng(h) or t.may_im(h.kenh) else cint(c.get("tro_ly_bat")), cho_tra_loi=cint(h.cho_tra_loi))
	goi_y_gop = gop_kenh.goi_y(h)
	from vagabond import khach_cho

	cho_khac = khach_cho.dem_khac(c, bay_gio, cac_ht) if not truoc else 0
	h = _ds_dong({k: h.get(k) for k in COT_DS + ("nguon_qc", "khach_nhan_cuoi")}, _giay(bay_gio))
	h["khach_nhan_cuoi"] = str(h.get("khach_nhan_cuoi") or "")
	h["ten_sales"] = ten.get(h.get("sales") or "", "")
	return {
		"ht": h, "chua_doc": sum(max(cint(x.so_chua_doc), cint(x.may_dap)) for x in chua_doc.values()), "tin": tin, "con_cu": con_cu, "du_thao": du_thao, "ghi_chu": ghi_chu,
		"cua_so": cs, "gui_bat": 1 if gui_bat(c, h["kenh"]) else 0,
		"giai_doan": [{"ma": g, "giai_thich": t.GIAI_THICH_GIAI_DOAN[g]} for g in t.GIAI_DOAN],
		"cau_mau": cau_mau(c),
		"xung": them["xung"], "xung_chon": them["xung_chon"], "danh_gia": them["danh_gia"], "goi_y": goi_y,
		"tro_ly": tro_ly, "kenh_ds": kenh_ds, "goi_y_gop": goi_y_gop, "cho_khac": cho_khac,
		"da_xem": da_xem.cho_app(cac_ht),
	}


def cau_mau(c):
	"""Câu mẫu Sales chèn nhanh: mỗi đoạn trong sổ tay mở đầu bằng '## Tên câu'."""
	ra, ten, dong = [], "", []
	for d in str(c.get("so_tay") or "").splitlines():
		if d.startswith("## "):
			if ten and "\n".join(dong).strip():
				ra.append({"ten": ten, "chu": "\n".join(dong).strip()})
			ten, dong = d[3:].strip(), []
		elif ten:
			dong.append(d)
	if ten and "\n".join(dong).strip():
		ra.append({"ten": ten, "chu": "\n".join(dong).strip()})
	return ra[:40]


@frappe.whitelist(methods=["POST"])
def doi_giai_doan(ht=None, giai_doan=None):
	_kiem(ht)
	if giai_doan not in t.GIAI_DOAN:
		frappe.throw("Giai đoạn không hợp lệ.")
	frappe.db.set_value(DT_HT, ht, {"giai_doan": giai_doan, "hua_nhan_lai": 0 if giai_doan == "Đã nhận" else
		cint(frappe.db.get_value(DT_HT, ht, "hua_nhan_lai"))})
	frappe.db.commit()
	return {"ok": 1}


@frappe.whitelist(methods=["POST"])
def hua_nhan_lai(ht=None, bat=1, hen_luc=None):
	"""Bật hoặc tắt Hứa nhắn lại. Bật thì ghi giờ nhắc (để trống: tối nay 17:00)."""
	_kiem(ht)
	bat = cint(bat)
	cap = {"hua_nhan_lai": bat}
	if bat:
		cap["hen_luc"] = get_datetime(hen_luc) if hen_luc else None
	else:
		cap["hen_luc"] = None
	frappe.db.set_value(DT_HT, ht, cap)
	frappe.db.commit()
	return {"ok": 1}


@frappe.whitelist(methods=["POST"])
@chat_rieng.kin
def ghi_chu(ht=None, noi_dung=None, tep=None):
	"""Ghi chú nội bộ của Sales (khách không thấy). Có thể kèm ảnh đã tải lên."""
	_kiem(ht)
	nd = str(noi_dung or "").strip()
	if not nd and not tep:
		frappe.throw("Ghi chú trống.")
	if not frappe.db.exists(DT_HT, ht):
		frappe.throw("Không tìm thấy hội thoại.")
	d = frappe.get_doc({"doctype": DT_TIN, "hoi_thoai": ht, "chieu": "Nội bộ", "loai": "Ảnh" if tep and not nd else "Chữ",
		"noi_dung": nd[:4000], "tep": str(tep or "")[:1000], "ma_tin": "noi:" + secrets.token_hex(10),
		"luc": now_datetime(), "nguon": "Sales", "nguoi": frappe.session.user, "trang_thai": "Đã nhận"})
	d.insert(ignore_permissions=True)
	frappe.db.commit()
	return {"ok": 1, "tin": d.name}


@frappe.whitelist()
def tim_khach(tim=None):
	"""Tìm khách để nối hội thoại: theo số điện thoại hoặc tên. Tối đa 20 khách."""
	_kiem()
	from vagabond.lib import sdt, sdt_so

	q = str(tim or "").strip()
	if len(q) < 2:
		return []
	so = sdt_so(q)
	if so:
		ds = frappe.db.sql("""select name, customer_name, mobile_no from `tabCustomer`
			where disabled = 0 and (mobile_no like %s or name like %s) limit 20""", ("%" + so, "%" + so + "%"), as_dict=True)
	else:
		from vagabond import tim_kiem

		khop = tim_kiem.ten_khop("Customer", q, ["name", "customer_name", "mobile_no"], 20) or []
		ds = frappe.get_all("Customer", filters={"name": ["in", khop or ["__khong__"]], "disabled": 0},
			fields=["name", "customer_name", "mobile_no"], limit_page_length=20)
	return [{"khach": x.name, "ten": x.customer_name, "sdt": sdt(x.mobile_no) or x.mobile_no or ""} for x in ds]


@frappe.whitelist(methods=["POST"])
def noi_khach(ht=None, khach=None):
	"""Sales xác nhận hội thoại này là của khách nào. Chỉ người bấm mới nối;
	không bao giờ tự nối theo tên."""
	_kiem(ht)
	if not frappe.db.exists(DT_HT, ht):
		frappe.throw("Không tìm thấy hội thoại.")
	if P.la_nhom(frappe.db.get_value(DT_HT, ht, "ma_khach_kenh")):
		frappe.throw("Nhóm chat có nhiều người nên không nối vào hồ sơ của một khách. Gõ số điện thoại người đặt ở thẻ Tạo đơn, hệ thống tự tìm đúng hồ sơ.")
	if not khach or not frappe.db.exists("Customer", khach):
		frappe.throw("Không có khách hàng %s." % (khach or "(trống)"))
	from vagabond.khach_hang import la_khach_gop

	if la_khach_gop(khach):
		frappe.throw("Đây là mã khách lẻ dùng chung của quầy, không nối hội thoại vào được. Chọn đúng hồ sơ của khách.")
	_gan_khach(ht, khach)
	# Sales chủ động nối đúng hồ sơ: gỡ cờ chặn tự nối (Codex #710).
	frappe.db.set_value(DT_HT, ht, "khong_tu_noi", 0)
	frappe.db.commit()
	return {"ok": 1}


@frappe.whitelist(methods=["POST"])
def bo_noi_khach(ht=None):
	_kiem(ht)
	h = frappe.db.get_value(DT_HT, ht, ["ten_kenh_khach", "kenh"], as_dict=True)
	if not h:
		frappe.throw("Không tìm thấy hội thoại.")
	# Codex #710: Sales bỏ nối thì hội thoại này không tự nối lại theo số nữa
	# (số trùng chưa chắc cùng người, ví dụ số nhà mạng cấp lại), tới khi Sales nối tay.
	frappe.db.sql("select name from `tab%s` where name = %%s for update" % DT_HT, (ht,))
	frappe.db.set_value(DT_HT, ht, {"khach": None, "ten_hien": h.ten_kenh_khach or "Khách %s" % t.TEN_KENH[h.kenh],
		"khong_tu_noi": 1})
	frappe.db.commit()
	return {"ok": 1}


@frappe.whitelist(methods=["POST"])
def doi_sales(ht=None, sales=None):
	_kiem(ht)
	if sales and not frappe.db.exists("User", {"name": sales, "enabled": 1}):
		frappe.throw("Không có tài khoản %s." % sales)
	frappe.db.set_value(DT_HT, ht, "sales", sales or None)
	frappe.db.commit()
	return {"ok": 1}


@frappe.whitelist(methods=["POST"])
def luu_tru(ht=None, bat=1):
	_kiem(ht)
	frappe.db.set_value(DT_HT, ht, "luu_tru", 1 if cint(bat) else 0)
	frappe.db.commit()
	return {"ok": 1}


@frappe.whitelist(methods=["POST"])
def danh_dau_chua_doc(ht=None):
	"""v1116 (Sales xin, anh Việt chọn 27/12/2026): đọc rồi mà chưa trả lời ngay được thì đưa khách trở lại Chưa trả lời.
	het_gio = 1: kênh hết giờ nhắn nên khách nằm ở lọc Hết giờ nhắn."""
	_kiem(ht)
	h = frappe.db.get_value(DT_HT, ht, ["name", "so_chua_doc", "han_nhan"], as_dict=True, for_update=True) if ht else None
	if not h:
		frappe.throw("Không tìm thấy hội thoại.")
	frappe.db.set_value(DT_HT, ht, {"cho_tra_loi": 1, "so_chua_doc": max(1, cint(h.so_chua_doc)), "luu_tru": 0, "doc_luc": None, "quay_lai": 0})
	frappe.db.commit()
	bao_man(ht)
	return {"ok": 1, "het_gio": 0 if h.han_nhan and get_datetime(h.han_nhan) > now_datetime() else 1}


@frappe.whitelist(methods=["POST"])
def khong_phai_khach(ht=None, bat=1):
	"""Zalo cá nhân (v1066): người nhà, nhà cung cấp nhắn Zalo tiệm. bat=1: ẩn hội thoại, từ giờ không ghi tin của
	người này nữa. bat=0 (bấm nhầm): nhận lại khi người đó nhắn tiếp, kéo theo tin đã lỡ."""
	_kiem(ht)
	h = frappe.db.get_value(DT_HT, ht, ["name", "kenh"], as_dict=True, for_update=True) if ht else None
	if not h or h.kenh not in ("zalo_cn", P.RIENG):
		frappe.throw("Chỉ dùng cho hội thoại Zalo cá nhân, Zalo riêng.")
	bat = 1 if cint(bat) else 0
	frappe.db.set_value(DT_HT, ht, dict({"khong_nhan": bat, "luu_tru": bat}, **({"cho_tra_loi": 0, "so_chua_doc": 0, "hua_nhan_lai": 0, "goi_y_cho": None} if bat else {})))
	frappe.db.commit()
	return {"ok": 1}


@frappe.whitelist()
def ds_khong_phai_khach():
	"""Những người Sales đã bấm Không phải khách, mới nhất trước, để nhận lại khi bấm nhầm.
	Người bị ẩn ở Zalo riêng chỉ hiện với chủ số Zalo."""
	_kiem()
	cot = ["name", "ten_hien", "modified"]
	ds = frappe.get_all(DT_HT, filters={"kenh": "zalo_cn", "khong_nhan": 1}, fields=cot, limit_page_length=0)
	toi = chat_rieng.nguoi_xem()
	if toi:
		ds += frappe.get_all(DT_HT, filters={"kenh": P.RIENG, "chu_rieng": toi, "khong_nhan": 1}, fields=cot, limit_page_length=0)
	return [{"ht": x.name, "ten": x.ten_hien, "luc": str(x.modified)} for x in sorted(ds, key=lambda x: str(x.modified), reverse=True)]


@frappe.whitelist()
def ds_sales():
	"""Người được chọn làm Sales phụ trách hay Sales chốt đơn: tài khoản đang
	dùng có vai Sales."""
	_kiem()
	ds = frappe.db.sql("""select distinct u.name, u.full_name from `tabUser` u
		join `tabHas Role` r on r.parent = u.name and r.parenttype = 'User'
		where u.enabled = 1 and u.user_type = 'System User' and r.role in ('Sales User', 'Sales Manager')
		order by u.full_name""", as_dict=True)
	return [{"ma": x.name, "ten": x.full_name or x.name} for x in ds]


# ---------------------------------------------------------------- giai đoạn khách

@frappe.whitelist()
@chat_rieng.kin
def giai_doan(kenh="", so_ngay=7):
	"""Màn Giai đoạn khách: số hội thoại từng giai đoạn và việc cần làm hôm nay."""
	_kiem()
	from datetime import timedelta

	bay_gio = now_datetime()
	so_ngay = cint(so_ngay)
	if so_ngay not in t.LOC_NGAY:
		so_ngay = 7
	kenh = tri_sach(kenh, t.KENH)
	nguoi, c = chat_rieng.nguoi_xem(), cd()
	w, p = t.dk_loc("", kenh, so_ngay, "", nguoi, _sql_luc(bay_gio))
	dem = dict(frappe.db.sql("select h.giai_doan, count(*) from `tab%s` h where %s group by h.giai_doan" % (DT_HT, w), tuple(p)))
	hua = cint(frappe.db.sql("select count(*) from `tab%s` h where %s and h.hua_nhan_lai = 1" % (DT_HT, w), tuple(p))[0][0])
	w2, p2 = t.dk_loc("", kenh, 0, "", nguoi, _sql_luc(bay_gio))
	cuoi_ngay = _sql_luc(bay_gio.replace(hour=23, minute=59, second=59))
	can = frappe.db.sql(
		"""select %s from `tab%s` h where %s and (
			(h.hua_nhan_lai = 1 and (h.hen_luc is null or h.hen_luc <= %%s))
			or (h.giai_doan = 'Thanh toán' and h.tin_cuoi_luc <= %%s) or h.cho_nhac = 1
			or (%s))
		order by (%s) desc, h.hen_luc asc, h.tin_cuoi_luc desc limit 100"""
		% (", ".join("h." + x for x in COT_DS), DT_HT, w2, t.DK_CHUA_DOC, t.DK_CHUA_DOC),
		tuple(p2) + (cuoi_ngay, _sql_luc(bay_gio - timedelta(hours=1))), as_dict=True)
	g = _giay(bay_gio)
	return {
		"pheu": [{"ma": gd, "so": cint(dem.get(gd)), "giai_thich": t.GIAI_THICH_GIAI_DOAN[gd]} for gd in t.GIAI_DOAN],
		"hua": hua,
		"can_lam": [_ds_dong(r, g) for r in can],
		"kenh": [{"ma": k, "ten": t.TEN_KENH[k]} for k in t.KENH if k != P.RIENG or chat_rieng.thay_kenh(c)],
		"loc_ngay": [{"ma": m, "ten": t.TEN_LOC_NGAY[m]} for m in t.LOC_NGAY],
	}


# ---------------------------------------------------------------- thông tin khách

@frappe.whitelist()
@chat_rieng.kin
def thong_tin(ht=None):
	"""Thẻ Thông tin: tổng quan khách lấy từ hồ sơ khách và trang thành viên
	(hạng, điểm, đã mua, mua ở đâu, món hay mua, dịp, ví ưu đãi, đồng ý nhận tin),
	các kênh của khách, dòng thời gian. Chưa nối hồ sơ thì chỉ có phần kênh."""
	_kiem(ht)
	h = frappe.db.get_value(DT_HT, ht, ["name", "kenh", "khach", "sdt", "ten_hien", "ten_kenh_khach", "giai_doan",
		"sales", "khach_nhan_cuoi", "han_nhan", "anh_dai_dien", "gioi_tinh_kenh", "ngay_sinh_kenh"], as_dict=True)
	if not h:
		frappe.throw("Không tìm thấy hội thoại.")
	bay_gio = now_datetime()
	ra = {"ht": {k: str(v) if k in ("khach_nhan_cuoi", "han_nhan") and v else v for k, v in h.items()}, "khach": None}
	kenh = frappe.get_all(DT_HT, filters={"name": ["in", chat_rieng.ht_cung_khach(ht, h.khach, 10)]},
		fields=["name", "kenh", "ten_kenh_khach", "khach_nhan_cuoi", "tin_cuoi_luc", "gioi_tinh_kenh", "ngay_sinh_kenh"], order_by="tin_cuoi_luc desc",
		limit_page_length=10)
	for k in kenh:
		cs = t.cua_so(k.kenh, _giay(k.khach_nhan_cuoi), _giay(bay_gio))
		k["con"] = cs["chu"]
		k["mo"] = cs["mo"]
		k["ten_kenh"] = t.TEN_KENH[k.kenh]
		k["khach_nhan_cuoi"] = str(k.khach_nhan_cuoi or "")
		k["tin_cuoi_luc"] = str(k.tin_cuoi_luc or "")
	ra["kenh"] = kenh
	ra["ghi_chu"] = ghi_chu_cua(ht, h.khach)
	# v757: xem lại đơn đã đặt ngay trên màn chat (góp ý quầy 09/12).
	from vagabond import hop_thu_don

	ra["don"] = hop_thu_don.don_da_dat(ht, h.khach)
	ten = _ten_nguoi([x.nguoi for x in ra["ghi_chu"]] + [h.sales])
	for x in ra["ghi_chu"]:
		x["ten_nguoi"] = ten.get(x.nguoi or "", "")
	ra["ht"]["ten_sales"] = ten.get(h.sales or "", "")
	if h.sdt and not h.khach:
		goi_y = khach_trung_sdt(h.sdt)
		ra["goi_y_khach"] = [{"khach": x.name, "ten": x.customer_name} for x in goi_y]
	if not h.khach:
		return ra
	from vagabond import crm, khach_hang

	hs = khach_hang.ho_so(h.khach)
	try:
		crm_hs = crm.ho_so_crm(h.khach)
	except frappe.PermissionError:
		crm_hs = {}
	ra["khach"] = hs
	ra["crm"] = crm_hs
	ra["mua_o_dau"] = mua_o_dau(h.khach)
	ra["dong_thoi_gian"] = dong_thoi_gian(h.khach)
	ra["vi"] = _vi_uu_dai(h.khach)
	ra["so_dia_chi"] = frappe.db.count(DT_DC, {"khach": h.khach})
	# v1059: công ty khách hay xuất hoá đơn.
	from vagabond import cong_ty_khach

	ra["cong_ty"] = cong_ty_khach.cua(h.khach)
	return ra


def ghi_chu_cua(ht, khach):
	"""Ghi chú nội bộ của Sales: của mọi hội thoại cùng khách (đã nối hồ sơ),
	hoặc của riêng hội thoại này. 20 ghi chú mới nhất."""
	cac_ht = chat_rieng.ht_cung_khach(ht, khach, 20)
	ds = frappe.get_all(DT_TIN, filters={"hoi_thoai": ["in", cac_ht], "chieu": "Nội bộ"},
		fields=["name", "noi_dung", "tep", "luc", "nguoi", "nguon"], order_by="luc desc", limit_page_length=20)
	for x in chat_rieng.mo_dong(ds):
		x["luc"] = str(x.luc or "")
	return ds


def mua_o_dau(khach):
	"""Khách mua ở đâu: theo nguồn đơn và điểm bán của hoá đơn đã ghi sổ (cùng
	cột báo cáo BC03 dùng), cộng lịch sử Fabi cũ thành một dòng riêng."""
	from vagabond import diem_ban

	ds = frappe.db.sql(
		"""select ifnull(custom_nguon, '') nguon, ifnull(vgb_quay, '') quay, count(*) so, sum(grand_total) tien
		from `tabSales Invoice` where customer = %s and docstatus = 1 and ifnull(vgb_huy, 0) = 0
		and ifnull(is_return, 0) = 0 group by 1, 2""", (khach,), as_dict=True)
	ten = diem_ban.ten_diem()
	gom = {}
	for r in ds:
		k = ten_noi_mua(r.nguon, ten.get(r.quay, r.quay))
		o = gom.setdefault(k, {"noi": k, "so": 0, "tien": 0})
		o["so"] += cint(r.so)
		o["tien"] += int(r.tien or 0)
	f = frappe.db.get_value("Customer", khach, ["vgb_so_don_cu", "vgb_chi_tieu_cu"], as_dict=True) if frappe.db.has_column(
		"Customer", "vgb_so_don_cu") else None
	if f and cint(f.vgb_so_don_cu):
		gom["Lịch sử Fabi"] = {"noi": "Lịch sử Fabi (trước 08/2026)", "so": cint(f.vgb_so_don_cu), "tien": int(f.vgb_chi_tieu_cu or 0)}
	return sorted(gom.values(), key=lambda x: -x["so"])


def ten_noi_mua(nguon, ten_diem):
	"""Tên dòng 'mua ở đâu' từ nguồn đơn và điểm bán. THUẦN."""
	n = t.bo_dau(nguon)
	if "grab" in n:
		return "Grab"
	if "shopee" in n:
		return "ShopeeFood"
	if "web" in n:
		return "Đặt trên web"
	if "facebook" in n or n in ("fb", "messenger"):
		return "Facebook"
	if "zalo" in n:
		return "Zalo"
	if "instagram" in n:
		return "Instagram"
	if "tiktok" in n:
		return "TikTok"
	if ten_diem:
		return "Tại quầy %s" % ten_diem
	return nguon or "Khác"


def dong_thoi_gian(khach, so=20):
	"""Mọi lần mua (hoá đơn đã ghi sổ) và liên hệ (gọi, nhắn) của khách, mới nhất trước."""
	from vagabond import diem_ban

	ten = diem_ban.ten_diem()
	hd = frappe.db.sql(
		"""select s.name, s.posting_date ngay, s.grand_total tien, ifnull(s.custom_nguon, '') nguon, ifnull(s.vgb_quay, '') quay,
		(select group_concat(i.item_name separator ', ') from `tabSales Invoice Item` i where i.parent = s.name) mon
		from `tabSales Invoice` s where s.customer = %s and s.docstatus = 1 and ifnull(s.vgb_huy, 0) = 0
		order by s.posting_date desc, s.creation desc limit %s""", (khach, so), as_dict=True)
	ra = [{"ngay": str(r.ngay), "loai": "mua", "chu": ten_noi_mua(r.nguon, ten.get(r.quay, r.quay)),
		"phu": (r.mon or "")[:160], "tien": int(r.tien or 0), "ma": r.name} for r in hd]
	lh = frappe.get_all("Vagabond Lien He Khach", filters={"khach": khach}, fields=["kenh", "ket_qua", "luc"],
		order_by="luc desc", limit_page_length=so)
	ra += [{"ngay": str(x.luc or "")[:10], "loai": "lien_he", "chu": x.kenh or "Liên hệ", "phu": x.ket_qua or ""} for x in lh]
	ht = frappe.get_all(DT_HT, filters={"khach": khach, "kenh": ["!=", P.RIENG]}, fields=["kenh", "tin_cuoi", "tin_cuoi_luc"],
		order_by="tin_cuoi_luc desc", limit_page_length=so)
	ra += [{"ngay": str(x.tin_cuoi_luc or "")[:10], "loai": "nhan", "chu": "Nhắn " + t.TEN_KENH.get(x.kenh, x.kenh),
		"phu": x.tin_cuoi or ""} for x in ht]
	ra.sort(key=lambda x: x["ngay"], reverse=True)
	return ra[:so]


def _vi_uu_dai(khach):
	"""Mã ưu đãi riêng của khách còn dùng được (đọc như trang thành viên)."""
	try:
		from frappe.utils import getdate

		from vagabond import thanh_vien

		return [x for x in thanh_vien._vi(khach, getdate()) if x.get("trang_thai") == "dung_duoc"]
	except Exception:
		return []


# ---------------------------------------------------------------- cài đặt

@frappe.whitelist()
def cai_dat():
	"""Màn Cài đặt trợ lý trả lời khách. Không bao giờ trả khoá ra ngoài."""
	_kiem()
	c = cd()
	ma_che_do = dict((v, k) for k, v in t.TEN_CHE_DO.items()).get(c.get("che_do") or "", t.CHE_DO_MAC_DINH)
	from vagabond import tin_tu_dong

	from vagabond import nhac_khach

	tin_td, link_dg = tin_tu_dong.cho_man_cai_dat(c)
	return {
		"bat": cint(c.get("bat")),
		# v757: mục Tin tự động gửi khách (câu hẹn ngoài giờ nằm trong đây).
		"tin_tu_dong": tin_td, "link_danh_gia": link_dg,
		# v1219: mục Nhắn lại khách hỏi dở (máy soạn, Sales bấm gửi).
		"nhan_lai": nhac_khach.cho_man_cai_dat(c),
		# v761: mục Form đặt bánh gửi khách (tiêu đề, lời dặn, hạn link, ô hiện hay ẩn).
		"form_khach": _form_cai_dat(c),
		"kenh": [{"ma": k, "ten": t.TEN_KENH[k], "nhan": 1 if cint(c.get(O_KENH[k][0])) else 0,
			"gui": 1 if cint(c.get(O_KENH[k][1])) else 0} for k in t.KENH if k != P.RIENG and not t.may_im(k)],
		"tro_ly_bat": cint(c.get("tro_ly_bat")),
		"goi_y_bat": cint(c.get("goi_y_bat")), "tu_dien_bat": cint(c.get("tu_dien_bat")),
		"che_do": ma_che_do,
		"che_do_ds": [{"ma": m, "ten": t.TEN_CHE_DO[m], "giai_thich": t.GIAI_THICH_CHE_DO[m]} for m in t.CHE_DO],
		"quan_trong": doc_ds(c.get("quan_trong"), t.QUAN_TRONG_MAC_DINH),
		"quan_trong_ds": [{"ma": a, "ten": b, "giai_thich": g, "luon": 1 if a in t.QUAN_TRONG_LUON else 0}
			for a, b, g in t.NHOM_QUAN_TRONG],
		"tu_dong_kenh": doc_ds(c.get("tu_dong_kenh"), ()),
		"gio_tu": c.get("gio_tu") or t.GIO_LAM_MAC_DINH[0],
		"gio_den": c.get("gio_den") or t.GIO_LAM_MAC_DINH[1],
		"so_tay": c.get("so_tay") or "",
		# v811 (#774 mục 7): tư liệu mới của trợ lý và sổ tay chia mục.
		"tl_tu_lieu_moi": cint(c.get("tl_tu_lieu_moi")),
		"so_tay_muc": _muc_so_tay_man(c),
		"co_khoa_meta": 1 if _khoa_cd(c, "meta_verify_token") else 0,
		"duoc_sua": 1 if _co(VAI_CAI) else 0,
		"cua_nhan_meta": "/api/method/vagabond.hop_thu_khach.meta",
		"ket_noi": _ket_noi(c),
	}


def _muc_so_tay_man(c):
	from frappe.utils import nowdate

	from vagabond import tro_ly_tu_lieu as TL
	from vagabond import tro_ly_tu_lieu_thuan as TT

	muc = TL.muc_so_tay(c)
	can = set(TT.muc_can_xem(muc, nowdate()))
	return [dict(m, can_xem=1 if m["tieu_de"] in can else 0) for m in muc]


def _luu_muc_so_tay(c, ds):
	"""v811: bảng con sổ tay chia mục. Mục đổi chữ thì ghi ngày cập nhật hôm nay; mục giữ nguyên
	giữ ngày cũ (nhắc xem lại sau 60 ngày)."""
	from frappe.utils import nowdate

	cu = {(r.tieu_de or "", r.noi_dung or ""): str(r.cap_nhat or "") for r in (c.get("so_tay_muc") or [])}
	c.set("so_tay_muc", [])
	for m in (ds or [])[:30]:
		td = str((m or {}).get("tieu_de") or "").strip()[:80]
		nd = str((m or {}).get("noi_dung") or "").strip()[:8000]
		if not td or not nd:
			continue
		c.append("so_tay_muc", {"tieu_de": td, "noi_dung": nd, "cap_nhat": cu.get((td, nd)) or nowdate()})


def _form_cai_dat(c):
	from vagabond import form_khach_thuan as F

	ch = F.doc_cau_hinh(c.get("form_khach"))
	ch["han_ds"] = [{"gio": g, "ten": F.chu_han(g)} for g in F.HAN_GIO]
	ch["o_ds"] = [{"ma": a, "ten": b, "giai_thich": g} for a, b, g in F.O_TUY]
	return ch


def _ket_noi(c):
	"""Mục Kết nối kênh (v743): công tắc từng kênh và cờ đã khai khoá. Không bao giờ
	trả chữ của khoá. Chỉ quản trị hệ thống sửa được (như quyền ghi trang Desk)."""
	from vagabond.lib import cfg

	from vagabond import form_quang_cao

	s = cfg()
	# Kênh Zalo riêng chỉ quản trị và chủ số Zalo thấy phần khai; nội dung tin thì chỉ chủ (chat_rieng.py).
	thay = _co(VAI_KET_NOI) or chat_rieng.la_chu(c)
	return {
		"sua": 1 if _co(VAI_KET_NOI) else 0,
		"rieng": _khai_rieng(c) if thay else None,
		"bat": cint(c.get("bat")),
		"pancake": [_nguon_pancake(c, k) for k in P.KENH if k != P.RIENG or thay],
		"kenh": [{"ma": k, "ten": t.TEN_KENH[k], "o_nhan": O_KENH[k][0], "o_gui": O_KENH[k][1],
			"nhan": 1 if cint(c.get(O_KENH[k][0])) else 0, "gui": 1 if O_KENH[k][1] and cint(c.get(O_KENH[k][1])) else 0} for k in t.KENH
			if k != P.RIENG or thay],
		"form_qc": form_quang_cao.tinh_trang(),
		"so_dang_ky": 1 if c.get(SO.O_TRANG) and c.get(SO.O_IG) else 0,
		"khoa": {
			"meta_verify_token": 1 if _khoa_cd(c, "meta_verify_token") else 0,
			"meta_app_secret": 1 if _khoa_cd(c, "meta_app_secret") else 0,
			# Ô App Secret trống thì điểm nhận Meta dùng App Secret của mục WhatsApp.
			"wa_app_secret": 1 if _khoa_cd(s, "wa_app_secret") else 0,
			"zalo_oa_khoa_webhook": 1 if _khoa_cd(s, "zalo_oa_khoa_webhook") else 0,
		},
		# v749: lần gần nhất Zalo gửi sự kiện về, khớp chữ ký hay bị từ chối vì sao.
		"zalo_ky": _dau_ky_zalo(),
	}


def _khai_rieng(c):
	"""Chủ Zalo riêng cho mục Kết nối kênh. duoc_doi: đã có chat riêng thì chỉ chủ đổi được chủ."""
	chu = c.get("zcr_chu") or ""
	return {"chu": chu, "ten": _ten_nguoi([chu]).get(chu, chu), "la_chu": 1 if chat_rieng.la_chu(c) else 0,
		"duoc_doi": 1 if chat_rieng.duoc_doi_chu(chu) else 0}


def _nguon_pancake(c, k):
	from vagabond import pancake_tin

	o = P.O[k]
	return {"kenh": k, "ten": t.TEN_KENH[k], "o_nguon": o["nguon"], "o_trang": o["trang"], "o_ma": o["ma"],
		"nguon": "Pancake" if P.qua_pancake(c, k) else "Meta", "trang": c.get(o["trang"]) or "",
		"co_ma": 1 if _khoa_cd(c, o["ma"]) else 0, "tt": pancake_tin.tinh_trang(k)}


def _dau_ky_zalo():
	from vagabond import zalo_oa

	return zalo_oa.dau_ky()


@frappe.whitelist(methods=["POST"])
def luu_ket_noi(du_lieu=None):
	"""Nút "Lưu kết nối" (màn Trợ lý trả lời khách, mục Kết nối kênh): bật tắt kênh,
	khai Verify token và App Secret của Meta. Chỉ quản trị hệ thống. Khoá để trống là
	giữ khoá cũ. Trả lại mục Kết nối kênh, không trả khoá."""
	from vagabond import cua_don

	_kiem()
	d = json.loads(du_lieu) if isinstance(du_lieu, str) else (du_lieu or {})
	# Chủ Zalo riêng tự khai được phần của mình, không sửa được ô nào khác.
	cua_minh = isinstance(d, dict) and set(d) - {"xoa_khoa"} | set(d.get("xoa_khoa") or []) <= set(t.O_RIENG)
	if not (_co(VAI_KET_NOI) or (cua_minh and chat_rieng.la_chu(cd()))):
		frappe.throw("Chỉ quản trị hệ thống bật kênh và khai khoá được.", frappe.PermissionError)
	thay, loi = t.kiem_ket_noi(d)
	if loi:
		frappe.throw(" ".join(loi))
	c = cd()
	truoc = {k: (P.qua_pancake(c, k), str(c.get(P.O[k]["trang"]) or "")) for k in P.KENH}
	for k, v in thay.items():
		c.set(k, v)
	loi = P.kiem_nguon(lambda o: _gia_tri_sau(c, o, thay), thay) + t.loi_hai_cong_tac_don(c)
	if loi:
		frappe.throw(" ".join(loi))
	for k in P.KENH:
		if P.qua_pancake(c, k) and truoc[k] != (True, str(c.get(P.O[k]["trang"]) or "")):
			# Vừa chuyển sang Pancake, hoặc đổi sang trang khác: chỉ nhận tin từ lúc này, không đổ lại lịch sử cũ thành tin mới.
			c.set(P.O[k]["tu"], int(time.time()))
			c.set(P.O[k]["moc"], 0)
	c.flags.ignore_permissions = True
	c.save()
	cua_don.quen()
	frappe.db.commit()
	return _ket_noi(cd())


def _gia_tri_sau(c, o, thay):
	"""Giá trị ô sau khi lưu; ô khoá không gõ lại thì đọc khoá đang có."""
	if o in P.O_MA and o not in thay:
		return _khoa_cd(c, o)
	return c.get(o)


@frappe.whitelist(methods=["POST"])
def dang_ky_trang(hieu=None):
	"""Nút "Đăng ký nhận tin Trang" (màn Cài đặt trợ lý, mục Kết nối kênh). hieu "sonneto": Trang Sonneto.

	POST /{trang}/subscribed_apps bằng token Trang lấy từ token người dùng hệ thống
	ở Cài đặt lõi và API. Không có bước này Meta không gửi tin Messenger, Instagram
	của Trang về cửa nhận. Bấm lại nhiều lần không sao: Meta ghi đè cùng một đăng ký.
	Không trả token ra ngoài."""
	_kiem()
	if not _co(VAI_CAI):
		frappe.throw("Chỉ giám đốc, quản lý Sales và quản trị hệ thống đăng ký nhận tin được.", frappe.PermissionError)
	import requests

	from vagabond import mxh

	if hieu not in (None, "", mxh.HIEU_VGB, mxh.HIEU_SO):
		frappe.throw("Thương hiệu không hợp lệ.")
	so = hieu == mxh.HIEU_SO
	try:
		tr = mxh._trang_hieu(mxh._cfg(), mxh.HIEU_SO if so else mxh.HIEU_VGB)
	except mxh.LoiDang as e:
		frappe.throw(e.chu)
	if so:
		_ghi_ma_sonneto(tr)
	try:
		r = requests.post("%s/%s/subscribed_apps" % (mxh.GRAPH, tr["id"]), timeout=20,
			params={"subscribed_fields": t.TRUONG_TRANG, "access_token": tr["token"]})
		try:
			j = r.json() if r.content else {}
		except ValueError:
			j = {}
	except Exception:
		j = None
	ok, chu = t.ket_qua_dang_ky_trang(j)
	if not ok:
		frappe.throw(chu)
	ig = (tr.get("ig") or {}).get("username") or ""
	return {"ok": 1, "trang": tr.get("ten") or "", "ig": ig}


def _ghi_ma_sonneto(tr):
	"""Ghi mã Trang, mã Instagram Sonneto TRƯỚC khi xin Meta gửi tin: tin tới mà chưa có mã là lẫn vào kênh The Vagabond.
	Thiếu Instagram thì dừng, vì Meta gửi tin Instagram theo cùng đăng ký của Trang."""
	ig = str((tr.get("ig") or {}).get("id") or "")
	if not ig:
		frappe.throw("Chưa thấy tài khoản Instagram nối với Trang Sonneto nên chưa đăng ký. Nối Instagram với Trang trên Meta rồi bấm lại.")
	c = cd()
	c.set(SO.O_TRANG, str(tr["id"]))
	c.set(SO.O_IG, ig)
	c.flags.ignore_permissions = True
	c.save()
	frappe.db.commit()


def doc_ds(v, mac_dinh):
	"""Ô danh sách lưu dạng JSON. Ô chưa từng lưu (None) thì lấy mặc định; danh
	sách rỗng là người dùng đã chọn bỏ hết, giữ nguyên rỗng."""
	if v is None or v == "":
		return list(mac_dinh)
	try:
		x = json.loads(v)
	except ValueError:
		return list(mac_dinh)
	return [str(i) for i in x] if isinstance(x, list) else list(mac_dinh)


@frappe.whitelist(methods=["POST"])
def luu_cai_dat(du_lieu=None):
	"""Lưu chế độ trợ lý, nhóm tin quan trọng, kênh tự gửi, giờ làm, sổ tay, tin tự động.
	Bật kênh nhận, gửi và khoá Meta lưu bằng nút Lưu kết nối (luu_ket_noi), không ở đây."""
	_kiem()
	if not _co(VAI_CAI):
		frappe.throw("Chỉ giám đốc, quản lý Sales và quản trị hệ thống sửa được cài đặt trợ lý.", frappe.PermissionError)
	d = json.loads(du_lieu) if isinstance(du_lieu, str) else (du_lieu or {})
	c = cd()
	if d.get("che_do") is not None:
		if d["che_do"] not in t.CHE_DO:
			frappe.throw("Chế độ không hợp lệ.")
		c.che_do = t.TEN_CHE_DO[d["che_do"]]
	if d.get("tro_ly_bat") is not None:
		c.tro_ly_bat = 1 if cint(d["tro_ly_bat"]) else 0
	# v777: Gợi ý cho Sales và Tự điền nháp đơn (mặc định tắt; tự điền cần gợi ý bật).
	for o in ("goi_y_bat", "tu_dien_bat"):
		if d.get(o) is not None:
			c.set(o, 1 if cint(d[o]) else 0)
	if not cint(c.get("goi_y_bat")):
		c.tu_dien_bat = 0
	if d.get("quan_trong") is not None:
		qt = [m for m in d["quan_trong"] if m in t.MA_QUAN_TRONG]
		c.quan_trong = json.dumps(sorted(set(qt) | set(t.QUAN_TRONG_LUON)))
	if d.get("tu_dong_kenh") is not None:
		c.tu_dong_kenh = json.dumps([k for k in d["tu_dong_kenh"] if k in t.KENH and k != P.RIENG and not t.may_im(k)])
	for o in ("gio_tu", "gio_den"):
		if d.get(o) is not None:
			v = str(d[o]).strip()
			if not t.gio_hop_le(v):
				frappe.throw("Giờ làm việc phải dạng 08:00, từ 00:00 tới 23:59.")
			c.set(o, v)
	if d.get("tin_tu_dong") is not None or d.get("link_danh_gia") is not None:
		# v757: câu hẹn ngoài giờ và các tin tự động lưu chung ở ô tin_tu_dong (một nguồn).
		from vagabond import tin_tu_dong

		tin_tu_dong.luu_tu_man(c, d.get("tin_tu_dong"), d.get("link_danh_gia"))
	if d.get("nhan_lai") is not None:
		from vagabond import nhac_khach

		nhac_khach.luu_tu_man(c, d["nhan_lai"])
	if d.get("form_khach") is not None:
		from vagabond import form_khach

		form_khach.luu_tu_man(c, d["form_khach"])
	if d.get("so_tay") is not None:
		c.so_tay = str(d["so_tay"])[:60000]
	if d.get("tl_tu_lieu_moi") is not None:
		c.tl_tu_lieu_moi = 1 if cint(d["tl_tu_lieu_moi"]) else 0
	if d.get("so_tay_muc") is not None:
		_luu_muc_so_tay(c, d["so_tay_muc"] if isinstance(d["so_tay_muc"], list) else [])
	c.flags.ignore_permissions = True
	c.save()
	frappe.db.commit()
	return cai_dat()
