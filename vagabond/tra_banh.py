# -*- coding: utf-8 -*-
"""v1227 Tra bánh có sẵn: một nguồn cho màn Đơn hàng và Madeleine, đọc từ bảng Kiểm bánh hôm nay.

Anh Việt 30/12/2026: khách hỏi "hôm nay bánh nào có sẵn" thì máy phải tra Kiểm bánh để Sales gửi nhanh bằng Gửi món.
Trước bản này nút Gửi món (chip Đang có) và Gửi menu đã đọc Kiểm bánh, còn trợ lý thì không được đưa số bánh nào.

Chỉ ĐỌC: không ghi Kiểm bánh, không giữ chỗ, không tự gửi khách. Số còn là số Có thể bán đã trừ đơn web đang giữ,
cùng phép với trang đặt bánh (kiem_banh.con_tung_dong), nên ba nơi không lệch nhau.
"""

import re
import unicodedata

import frappe
from frappe.utils import cint, get_datetime, getdate, now_datetime

from vagabond import goi_y_sales_thuan as G

TRAN_DONG_AI = 40
TRAN_DONG_PHU = 3


# ------------------------------------------------------------------ THUẦN

def chon_gui(nhom, co_hoi=(), tran=10):
	"""THUẦN: mã tick sẵn trong Gửi món. nhom: nhóm bánh của co_the_ban_hom_nay. Khách nói cỡ (co_hoi, cm) mà có
	bánh đúng cỡ thì chỉ lấy cỡ đó. Mỗi loại bánh một cỡ trước, còn chỗ mới thêm cỡ khác, để khách thấy nhiều loại."""
	ds = []
	for g in nhom or []:
		co = [s for s in g.get("sizes") or [] if int(s.get("con") or 0) > 0 and int(s.get("gia") or 0) > 0]
		if co:
			ds.append(co)
	dung = [[s for s in co if int(s.get("cm") or 0) in co_hoi] for co in ds]
	if any(dung):
		ds = [x for x in dung if x]
	ds.sort(key=lambda co: -sum(int(s["con"]) for s in co))
	ra = []
	for vong in range(max([len(x) for x in ds] or [0])):
		ra += [co[vong]["ma"] for co in ds if len(co) > vong]
	return ra[:tran]


def viec_gui(nhom, chu, tran=10):
	"""THUẦN: việc đứng đầu Gợi ý khi khách hỏi bánh có sẵn. Chỉ mở Gửi món đã tick sẵn, Sales xem rồi mới gửi."""
	ma = chon_gui(nhom, G.co_hoi(chu), tran)
	if not ma:
		return {"ma": "co_san", "may": 1, "mon": [], "chu": "Chọn món đặt trước",
			"phu": "Khách hỏi bánh có sẵn: Kiểm bánh hôm nay không còn bánh bán được, mời khách đặt trước."}
	return {"ma": "co_san", "may": 1, "mon": ma, "chu": "Gửi %d bánh có sẵn" % len(ma),
		"phu": "Khách hỏi bánh có sẵn: máy chọn sẵn theo Kiểm bánh hôm nay, xem lại rồi gửi."}


def chu_con(ma_ds, con, ten_mon):
	"""THUẦN: "Kiểm bánh hôm nay: X còn 2, Y hết." cho các món trợ lý gợi ý. Món không có trên Kiểm bánh (cà phê,
	bánh mì) thì không nói gì. con: {mã: số}."""
	ds = ["%s %s" % ((ten_mon or {}).get(m) or m, ("còn %d" % con[m]) if con[m] > 0 else "hết") for m in ma_ds or [] if m in (con or {})]
	return "Kiểm bánh hôm nay: %s." % ", ".join(ds[:TRAN_DONG_PHU]) if ds else ""


def ghep_viec(viec, them, con_ma, ten_mon):
	"""THUẦN: đặt việc co_san lên đầu; việc Gửi món của trợ lý kèm số còn, và bỏ khi mọi món của nó đã nằm trong
	danh sách bánh có sẵn (hai nút cùng một việc)."""
	san = {m for v in them for m in v.get("mon") or []}
	ra = list(them)
	for v in viec or []:
		if v.get("ma") == "gui_mon":
			if san and set(v.get("mon") or []) <= san:
				continue
			phu = chu_con(v.get("mon"), con_ma, ten_mon)
			v = dict(v, phu=phu) if phu else v
		ra.append(v)
	return ra


def khoi_ai(mon):
	"""THUẦN: khối chữ đưa trợ lý, nằm ở phần đổi theo lượt. mon: [{ma, ten, con}] đang còn. Trợ lý không được nói
	số còn cho khách; máy chủ chặn tự gửi câu loại này (khang_dinh_con)."""
	ds = [m for m in mon or [] if int(m.get("con") or 0) > 0][:TRAN_DONG_AI]
	dau = "BÁNH CÓ SẴN HÔM NAY theo Kiểm bánh (mã | tên | còn):\n"
	if not ds:
		return dau + "(không còn bánh nào có sẵn hôm nay; mời khách đặt trước)\n"
	return dau + "\n".join("%s | %s | %d" % (m["ma"], m["ten"], int(m["con"])) for m in ds) + (
		"\nKhách hỏi bánh có sẵn hôm nay thì chỉ gợi ý món trong danh sách này, dùng đúng mã. Không nói số còn cho khách, "
		"không giữ chỗ. Khách hỏi ngày khác thì không dùng danh sách này.\n")


LUAT_SOAN = ("Khách hỏi bánh có sẵn hôm nay: nêu 2 tới 4 tên bánh trong danh sách trên bằng câu mềm (\"hiện The Vagabond đang có ...\"), "
	"đưa tối đa 3 mã vào \"mon\", hỏi khách thích loại nào, đặt can_nguoi = true.\n")


# "có" đứng riêng (có dấu, không lẫn "cỡ", "cô"), "còn", "sẵn": câu khẳng định một bánh đang bán.
_RE_NOI_CON = re.compile(r"(?<!\w)(có|còn|sẵn|have|available|in stock)(?!\w)")
# Câu nói còn hàng mà không cần nêu tên bánh: "Dạ còn ạ", "Dạ có ạ", "bên em đang có", "có sẵn".
_RE_CON_NGAN = re.compile(r"(?<!\w)(đang có|hiện có|có sẵn|còn bánh|còn hàng|vẫn còn|available|in stock)(?!\w)"
	r"|^\W*(dạ|vâng|yes|ok)?\W*(vâng\W*)?(bên \w+|tiệm|the vagabond|bánh|mẫu)?\W*(này|đó)?\W*(vẫn\s+)?(có|còn|we do|we have)(?!\w)")
# Khách hỏi còn hàng: có dấu thì "còn", "sẵn"; gõ không dấu thì phải có đuôi hỏi, vì "con" còn là con cái.
_RE_KHACH_HOI_CON = re.compile(r"(?<!\w)(còn|sẵn|available|in stock)(?!\w)|\bcon\b.{0,40}\b(khong|ko|k|kg|hong|hok|hem|hog)\b|\bco san\b|\bsan\s+(khong|ko|k)\b")


def khang_dinh_con(tra_loi, ten_banh, khach=()):
	"""THUẦN: câu soạn này có thể khiến khách hiểu một bánh đang còn. Thì Sales phải duyệt: số bánh đổi từng phút, máy
	không tự khẳng định. ten_banh: tên gốc MỌI bánh trên bảng, kể cả đã hết. Xét cả câu hỏi lẫn câu trả lời:
	1. khách hỏi còn hàng (hỏi chung hay hỏi đích danh): câu trả lời nào cũng chờ, kể cả "Dạ còn ạ" hay chỉ gửi thẻ món;
	2. câu trả lời tự nói đang có, có sẵn, còn;
	3. tên bánh nằm ở câu hỏi hoặc câu trả lời, và câu trả lời có chữ có, còn, sẵn.
	Câu chỉ tả vị, báo giá thì tự gửi như cũ."""
	khach = [unicodedata.normalize("NFC", str(x or "")).lower() for x in khach or []]
	if G.co_hoi_co_san(khach) or any(_RE_KHACH_HOI_CON.search(x) for x in khach):
		return True
	tra_loi = unicodedata.normalize("NFC", str(tra_loi or "")).lower()
	if _RE_CON_NGAN.search(tra_loi):
		return True
	chu = " %s " % " | ".join(G.bo_dau(x) for x in khach + [tra_loi])
	return bool(_RE_NOI_CON.search(tra_loi)) and any(" %s " % x in chu for x in map(G.bo_dau, ten_banh or []) if x)


def gop(dong, con, mon, mai, tach):
	"""THUẦN: dòng Kiểm bánh -> danh sách bánh của bảng tra, các cỡ của một loại nằm chung.
	con: [số còn theo thứ tự dòng]. mon: {mã: {ten, gia, anh}}. mai: {mã: số web nhận giao ngày mai}.
	Xếp: còn nhiều trước, rồi nhận giao mai, rồi hết. Mã sỉ (BAWS) bỏ."""
	theo, thu_tu = {}, []
	for d, n in zip(dong or [], con or []):
		ma = str(d.get("ma_hang") or "")
		if not ma or ma.upper().startswith("BAWS"):
			continue
		m = (mon or {}).get(ma) or {}
		goc, cm = tach(m.get("ten") or d.get("ten_banh") or ma)
		k = goc.lower()
		if k not in theo:
			theo[k] = {"ten": goc, "anh": "", "co": []}
			thu_tu.append(k)
		g = theo[k]
		g["anh"] = g["anh"] or m.get("anh") or d.get("hinh") or ""
		cu = next((x for x in g["co"] if x["ma"] == ma), None)
		if cu:
			cu["con"] += int(n or 0)
			cu["giu"] += int(d.get("cho_chot") or 0)
			continue
		g["co"].append({"ma": ma, "cm": cm, "gia": int(m.get("gia") or 0), "con": int(n or 0),
			"giu": int(d.get("cho_chot") or 0), "mai": max(0, int((mai or {}).get(ma) or 0))})
	ra = []
	for k in thu_tu:
		g = theo[k]
		g["co"].sort(key=lambda s: s["cm"] or 999)
		g["con"], g["mai"] = sum(s["con"] for s in g["co"]), sum(s["mai"] for s in g["co"])
		g["loai"] = "co" if g["con"] > 0 else "mai" if g["mai"] > 0 else "het"
		ra.append(g)
	return sorted(ra, key=lambda g: (-g["con"], -g["mai"], g["ten"].lower()))


# ------------------------------------------------------------- CHẠM HỆ (chỉ đọc)

def _phieu():
	ma = "KB-%s" % getdate()
	return frappe.get_doc("Kiem Banh Ngay", ma) if frappe.db.exists("Kiem Banh Ngay", ma) else None


def con_theo_ma():
	"""{mã: số còn hôm nay} của MỌI dòng Kiểm bánh, kể cả đã hết (0), bỏ mã sỉ. Chưa mở bảng hôm nay thì rỗng."""
	from vagabond import kiem_banh

	doc = _phieu()
	ra = {}
	for d, n in zip(doc.dong, kiem_banh.con_tung_dong(doc.dong, getdate())) if doc else ():
		ma = str(d.ma_hang or "")
		if ma and not ma.upper().startswith("BAWS"):
			ra[ma] = ra.get(ma, 0) + int(n or 0)
	return ra


def mon_dang_co():
	"""Bánh khách mua được ngay hôm nay cho trợ lý: cùng nguồn chip Đang có của Gửi món."""
	from vagabond import hop_thu_don

	return [{"ma": m["ma"], "ten": m.get("ten_day") or m.get("ten") or m["ma"], "con": cint(m.get("con"))}
		for m in hop_thu_don._banh_dang_co().get("mon") or []]


def mon_cho_ai():
	"""Như mon_dang_co, đọc lỗi thì None: trợ lý vẫn soạn như trước, không vì Kiểm bánh mà đứng."""
	try:
		return mon_dang_co()
	except Exception:
		frappe.log_error(title="Trợ lý chưa đọc được bánh có sẵn", message=frappe.get_traceback())
		return None


def ten_tren_bang():
	"""Tên gốc (bỏ cỡ, bỏ chữ Bánh Ổ) của mọi bánh trên bảng Kiểm bánh hôm nay, kể cả đã hết. Đọc lỗi thì rỗng."""
	try:
		from vagabond import kiem_banh

		doc = _phieu()
		return sorted({kiem_banh._tach_ten_size(d.ten_banh)[0] for d in doc.dong if d.ten_banh}) if doc else []
	except Exception:
		frappe.log_error(title="Trợ lý chưa đọc được tên bánh trên Kiểm bánh", message=frappe.get_traceback())
		return []


def _tin_chua_tra_loi(ht):
	"""Chữ khách nhắn trong hôm nay mà Sales chưa trả lời, cũ trước."""
	from vagabond import hop_thu_goi_y, huy_don
	from vagabond import hop_thu_khach as hop_thu

	if not huy_don._doc_duoc(ht):
		return []
	tin = frappe.get_all(hop_thu.DT_TIN, filters={"hoi_thoai": ["in", huy_don._cac_ht(ht)], "chieu": ["in", ["Vào", "Ra"]],
		"luc": [">=", now_datetime().strftime("%Y-%m-%d 00:00:00")], "trang_thai": ["not in", hop_thu_goi_y.TT_TIN_BO]},
		fields=["chieu", "nguon", "noi_dung", "luc"], order_by="luc desc, creation desc", limit_page_length=30)
	return G.chua_tra_loi([dict(x, luc=get_datetime(x.luc)) for x in reversed(tin)])


def viec_goi_y(ht, loai=""):
	"""Khách vừa hỏi bánh có sẵn hôm nay: một việc mở Gửi món đã tick sẵn. Đọc bằng luật, thấy ngay, không chờ trợ lý."""
	if loai == "Khiếu nại":
		return []
	tin = _tin_chua_tra_loi(ht)
	if not G.co_hoi_co_san(tin):
		return []
	from vagabond import hop_thu_don
	from vagabond import hop_thu_thuan as t

	return [viec_gui(hop_thu_don._banh_dang_co().get("nhom"), " ".join(tin), t.TRAN_THE)]


def them_viec(ht, loai, viec, ten_mon):
	"""Ghép số Kiểm bánh vào danh sách việc của Gợi ý cho Sales. Lỗi thì trả nguyên danh sách cũ."""
	try:
		them = viec_goi_y(ht, loai)
		con = con_theo_ma() if any(v.get("ma") == "gui_mon" for v in viec or []) else {}
		return ghep_viec(viec, them, con, ten_mon)
	except Exception:
		frappe.log_error(title="Gợi ý bánh có sẵn", message=frappe.get_traceback())
		return viec


def _mai():
	"""{mã: số web nhận giao ngày mai}. Đọc lỗi thì rỗng: bảng vẫn có số hôm nay."""
	try:
		from vagabond import btp

		return {d["ma_hang"]: cint(((d.get("web") or [[None, 0]])[0] or [None, 0])[1]) for d in btp.bang_btp().get("dong") or []}
	except Exception:
		frappe.log_error(title="Bảng tra bánh: chưa đọc được số nhận giao mai", message=frappe.get_traceback())
		return {}


@frappe.whitelist()
def bang_tra():
	"""Nút Bánh có sẵn ở màn Đơn hàng: bánh hôm nay còn mấy cái, đang giữ chỗ, nhận giao mai; `chu` là tin soạn sẵn
	để Sales chép gửi khách (cùng câu với Gửi menu của Madeleine)."""
	from vagabond import hop_thu_don, kiem_banh, so_don
	from vagabond import hop_thu_thuan as t
	from vagabond.anh_web import chon_anh
	from vagabond.ten_mien import link_gui_khach

	so_don._kiem_quyen()
	doc = _phieu()
	if not doc:
		return {"co_so": 0, "ds": [], "luc": "", "chu": ""}
	it = {x.name: x for x in frappe.get_all("Item", filters={"name": ["in", [d.ma_hang for d in doc.dong] or [""]]},
		fields=["name", "item_name", "standard_rate", "image"], limit_page_length=0)}
	mon = {d.ma_hang: {"ten": it[d.ma_hang].item_name, "gia": cint(it[d.ma_hang].standard_rate),
		"anh": chon_anh(it[d.ma_hang].image, (), d.hinh, ma_hang=d.ma_hang)[0]} for d in doc.dong if d.ma_hang in it}
	return {"co_so": 1, "luc": str(doc.dong_bo_luc or "")[11:16],
		"ds": gop([d.as_dict() for d in doc.dong], kiem_banh.con_tung_dong(doc.dong, getdate()), mon, _mai(), kiem_banh._tach_ten_size),
		"chu": t.chu_menu_banh(hop_thu_don._banh_dang_co().get("nhom"), link_gui_khach("/banh-co-san-hom-nay"))}
