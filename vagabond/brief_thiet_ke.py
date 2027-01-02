# -*- coding: utf-8 -*-
"""v949 Brief thiết kế: phần đầu của app Marketing (anh Việt 22/12/2026).

Vì sao có tệp này
-----------------
Việc thiết kế bài mạng xã hội, bao bì, video nhắn lắt nhắt qua Zalo nên bị trôi, không
theo dõi được tiến độ. Ở đây mỗi việc là MỘT brief: điền đủ ô bắt buộc theo loại, giao
đúng một người, mỗi lần nộp là một bản giữ lại, góp ý ghim số ngay trên ảnh, và lúc nào
cũng biết brief đang chờ ai.

  Chờ nhận -> Đang làm -> Chờ duyệt -> Đã duyệt
                 ^            |
                 +- Cần sửa <-+        Bao bì, video: Chờ duyệt -> Chờ giám đốc -> Đã duyệt

  - Người giao là người soạn được bài đăng (bai_dang.QUYEN_SOAN), người duyệt là
    bai_dang.QUYEN_DUYET: một nguồn quyền với màn Bài đăng mạng xã hội.
  - Người làm là tài khoản nội bộ được giao, không cần vai nào: chỉ thấy brief của mình.
    Quyền đọc (để mở tệp riêng tư) chia sẻ theo từng brief, đổi người thì gỡ.
  - Người làm không tự duyệt bản của mình, trừ giám đốc.
  - Bản thiết kế giữ TỆP GỐC, không nén (ảnh nén từng làm bài đăng mờ, v755).
  - Chức vụ (Designer...) đọc từ ô Chức danh của hồ sơ nhân viên, chỉ để xếp designer lên đầu
    danh sách chọn; không có danh sách tên hay chức vụ riêng ở đây.

Phần THUẦN đứng trước vạch, phần chạm hệ đứng sau.
"""

import json
from datetime import date, datetime, timedelta

import frappe

from vagabond import kich_ban_video as kbv
from vagabond import video_brief as vdb
from vagabond.bo_loc_luu import dk_sql, tri, tri_sach

DT = "Vagabond Brief Thiet Ke"

L_MXH, L_BAO_BI, L_VIDEO, L_IN = "Mạng xã hội", "Bao bì", "Video", "In ấn"
LOAI = (L_MXH, L_BAO_BI, L_VIDEO, L_IN)
# Bao bì đặt in cả nghìn cái, video tốn công dựng lại: giám đốc duyệt cuối.
LOAI_GIAM_DOC = (L_BAO_BI, L_VIDEO)
# Duyệt thiết kế xong còn đi nhà in: báo giá, Thu mua duyệt giá, đặt in (dat_in.py).
LOAI_IN = (L_BAO_BI, L_IN)
# Nộp thêm được ảnh gốc, video gốc sau khi duyệt. Không gồm loại đem in: file in phải đúng bản đã duyệt, đổi thì đi đường sửa mẫu (dat_in.py).
LOAI_DANG = (L_MXH, L_VIDEO)
CHO_AI = ("Tiệm dùng", "In để tặng", "In cho đơn khách")

TT_CHO_NHAN, TT_LAM, TT_DUYET, TT_SUA = "Chờ nhận", "Đang làm", "Chờ duyệt", "Cần sửa"
TT_GD, TT_XONG, TT_HUY = "Chờ giám đốc", "Đã duyệt", "Đã huỷ"
TT_CUA_NGUOI_LAM = (TT_CHO_NHAN, TT_LAM, TT_SUA)
TT_MO = TT_CUA_NGUOI_LAM + (TT_DUYET, TT_GD)
TRANG_THAI = (TT_CHO_NHAN, TT_LAM, TT_DUYET, TT_SUA, TT_GD, TT_XONG, TT_HUY)

# Khổ điền sẵn: mã -> (loại, tên, khổ, đăng ở đâu).
KHO = {
	"post": (L_MXH, "Bài đăng dọc", "1080 x 1350 px", "Facebook, Instagram, Threads"),
	"story": (L_MXH, "Story", "1080 x 1920 px", "Facebook, Instagram"),
	"vuong": (L_MXH, "Bài vuông", "1080 x 1080 px", "Facebook, Zalo OA"),
	"banner": (L_MXH, "Banner web", "1920 x 800 px", "Trang web đặt bánh"),
	"v916": (L_VIDEO, "Video dọc 9:16", "1080 x 1920 px", "Reels, TikTok, Story"),
	"v45": (L_VIDEO, "Video 4:5", "1080 x 1350 px", "Bảng tin Facebook, Instagram"),
	"v169": (L_VIDEO, "Video ngang 16:9", "1920 x 1080 px", "YouTube, màn hình tại quầy"),
}

TRAN = {"ten": 140, "muc_dich": 1000, "chu_bat_buoc": 2000, "luu_y": 2000, "co_khac": 140, "chat_lieu": 140, "don_khach": 140}
NHAN_O = {"ten": "Tên việc", "loai": "Loại", "muc_dich": "Để làm gì, cho ai xem", "chu_bat_buoc": "Chữ bắt buộc có",
	"luu_y": "Lưu ý", "co": "Khổ", "dai": "Kích thước hộp", "rong": "Kích thước hộp", "cao": "Kích thước hộp", "co_khac": "Khổ",
	"nha_in": "Nhà in", "chat_lieu": "Chất liệu, số lượng",
	"dung_cho": "In cho ai", "don_khach": "Đơn của khách", "thoi_luong": "Thời lượng", "kenh": "Kênh đăng", "kich_ban": "Kịch bản quay", "han": "Cần xong trước"}
TOI_DA_TEP = 10
# Tệp người làm nộp thêm sau khi duyệt, để đăng. Đứng riêng với bản nộp: bản đã duyệt không đổi (v1314).
T_NOP, T_GOC = "Bản nộp", "Bản gốc"
TOI_DA_GOC = 30
TOI_DA_GOP_Y = 40
MOT_TRANG = 30
DUOI_ANH = ("jpg", "jpeg", "png", "webp", "gif")
DUOI_NHAN = DUOI_ANH + ("pdf", "ai", "psd", "svg", "zip")


def _so(v):
	"""THUẦN: số không âm từ ô gõ tay ("12,5" là 12.5). Trống hay sai thì None."""
	s = str(v if v is not None else "").strip().replace(",", ".")
	try:
		n = float(s)
	except ValueError:
		return None
	return n if 0 <= n < 100000 else None


def ngay(v):
	"""THUẦN: date từ chuỗi, date hay datetime. Sai thì None."""
	if isinstance(v, datetime):
		return v.date()
	if isinstance(v, date):
		return v
	try:
		return datetime.strptime(str(v or "")[:10], "%Y-%m-%d").date()
	except ValueError:
		return None


def chuan_co(co, loai):
	"""THUẦN: danh sách mã khổ hợp lệ của loại này, đúng thứ tự bảng, không trùng."""
	co = set(x.strip() for x in (co.split(",") if isinstance(co, str) else (co or [])))
	return [k for k, v in KHO.items() if k in co and v[0] == loai]


def chuan(d):
	"""THUẦN: chỉ giữ ô của form, cắt trần, bỏ ô không thuộc loại đang chọn."""
	d = d or {}
	loai = d.get("loai") if d.get("loai") in LOAI else ""
	ra = {"loai": loai}
	for o, tran in TRAN.items():
		ra[o] = str(d.get(o) or "").strip()[:tran]
	ra["ten"] = " ".join(ra["ten"].split())
	co = chuan_co(d.get("co"), loai)
	ra["co"] = ",".join(co)
	ra["dang_o"] = "; ".join("%s: %s" % (KHO[k][1], KHO[k][3]) for k in co)
	for o in ("dai", "rong", "cao"):
		ra[o] = (_so(d.get(o)) or 0) if loai == L_BAO_BI else 0
	ra["nha_in"] = (str(d.get("nha_in") or "").strip() or None) if loai in LOAI_IN else None
	if loai not in LOAI_IN:
		ra["chat_lieu"] = ""
	# In ấn phải chọn; bao bì gần như luôn của tiệm nên để trống là Tiệm dùng.
	ra["dung_cho"] = d.get("dung_cho") if loai in LOAI_IN and d.get("dung_cho") in CHO_AI else ("Tiệm dùng" if loai == L_BAO_BI else "")
	if ra["dung_cho"] != "In cho đơn khách":
		ra["don_khach"] = ""
	if loai != L_IN:
		ra["co_khac"] = ""
	ra["thoi_luong"] = int(_so(d.get("thoi_luong")) or 0) if loai == L_VIDEO else 0
	ra["kenh"] = d.get("kenh") if loai == L_VIDEO and d.get("kenh") in kbv.KENH else ""
	ra["kich_ban"] = kbv.chuoi(d.get("kich_ban")) if loai == L_VIDEO else ""
	n = ngay(d.get("han"))
	ra["han"] = n.isoformat() if n else ""
	return ra


def thieu(d, hom_nay, han_cu=None):
	"""THUẦN: danh sách việc còn thiếu trên brief đã chuan(). Rỗng là gửi được.
	han_cu: hạn đang lưu; sửa brief quá hạn mà giữ nguyên hạn thì không bị chặn."""
	ra = []
	if not d.get("loai"):
		return ["Chọn loại thiết kế"]
	if not d.get("ten"):
		ra.append("Điền Tên việc")
	if d["loai"] == L_MXH and not d.get("co"):
		ra.append("Chọn khổ ảnh")
	if d["loai"] == L_VIDEO and not d.get("co"):
		ra.append("Chọn khổ video")
	if d["loai"] == L_BAO_BI and not (d["dai"] > 0 and d["rong"] > 0 and d["cao"] > 0):
		ra.append("Điền đủ Dài, Rộng, Cao của hộp")
	if d["loai"] == L_IN and not d.get("co_khac"):
		ra.append("Điền khổ cần in")
	if d["loai"] == L_IN and not d.get("dung_cho"):
		ra.append("Chọn In cho ai: tiệm dùng, để tặng hay in cho đơn khách")
	# Video thường chỉ có hình, nhạc, giọng đọc: chữ trên hình nằm ở từng cảnh, không bắt ghi.
	if d["loai"] != L_VIDEO and not d.get("chu_bat_buoc"):
		ra.append("Điền Chữ bắt buộc có (không có chữ thì ghi Không có chữ)")
	n = ngay(d.get("han"))
	if not n:
		ra.append("Chọn ngày Cần xong trước")
	elif n < ngay(hom_nay) and n != ngay(han_cu):
		ra.append("Ngày Cần xong trước đã qua, chọn ngày từ hôm nay")
	return ra


def chu_so(n):
	n = float(n or 0)
	return ("%d" % n) if n == int(n) else ("%.1f" % n).replace(".", ",")


def chu_kho(d):
	"""THUẦN: khổ cần làm, viết một dòng cho người đọc."""
	loai = d.get("loai")
	if loai == L_BAO_BI:
		return "Hộp %s x %s x %s cm" % tuple(chu_so(d.get(o)) for o in ("dai", "rong", "cao"))
	if loai == L_IN:
		return d.get("co_khac") or ""
	ra = ", ".join("%s %s" % (KHO[k][1], KHO[k][2]) for k in chuan_co(d.get("co"), loai))
	if loai == L_VIDEO and d.get("thoi_luong"):
		ra += ", dài %s giây" % int(d["thoi_luong"])
	return ra


def giu(tt, loai=""):
	"""THUẦN: brief đang ở tay ai. Rỗng là đã xong hoặc đã huỷ."""
	if tt in TT_CUA_NGUOI_LAM:
		return "Người quay" if loai == L_VIDEO else "Designer"
	return {TT_DUYET: "Marketing", TT_GD: "Giám đốc"}.get(tt, "")


def qua_han(tt, han, hom_nay):
	"""THUẦN: số ngày quá hạn, 0 là chưa quá hoặc brief đã đóng."""
	n = ngay(han)
	if tt not in TT_MO or not n:
		return 0
	return max(0, (ngay(hom_nay) - n).days)


def sau_duyet(loai, la_gd):
	"""THUẦN: trạng thái sau khi bấm Duyệt ở bước Chờ duyệt."""
	return TT_GD if loai in LOAI_GIAM_DOC and not la_gd else TT_XONG


def quyen(d, user, soan, duyet, gd, tm=False):
	"""THUẦN: người này làm được gì trên brief d. Một nguồn cho nút trên màn và cổng máy chủ.
	tm: Thu mua xem mọi brief Bao bì, In ấn và tự lo brief in do mình lập."""
	tt, lam = d.get("trang_thai"), d.get("nguoi_lam") == user
	tm = bool(tm and d.get("loai") in LOAI_IN)
	cua_tm = tm and d.get("nguoi_giao") == user
	# Người làm không tự duyệt bản của mình; giám đốc thì được.
	duyet_duoc = (tt == TT_DUYET and duyet and (gd or not lam)) or (tt == TT_GD and gd)
	return {
		"xem": bool(soan or lam or gd or tm),
		"sua": bool((soan or cua_tm) and tt in TT_CUA_NGUOI_LAM),
		"nhan": bool(lam and tt == TT_CHO_NHAN),
		# Marketing nộp giúp khi designer gửi tệp qua đường khác.
		"nop": bool((lam or duyet) and tt in TT_CUA_NGUOI_LAM),
		# Duyệt trên ảnh ghép xem trước xong mới xuất ảnh gốc đúng cỡ (anh Việt 31/12/2026).
		"nop_goc": bool((lam or duyet) and tt == TT_XONG and d.get("loai") in LOAI_DANG),
		"danh_dau": bool((lam or duyet) and tt == TT_SUA),
		# Tích cảnh đã quay, ghi góc quay của mình (kich_ban_video.ghi_quay).
		"quay": bool(lam and tt in TT_CUA_NGUOI_LAM and d.get("loai") == L_VIDEO),
		"duyet": bool(duyet_duoc),
		"huy": bool((soan or cua_tm) and tt in TT_MO),
		"tao_bai": bool(soan and tt == TT_XONG and d.get("loai") == L_MXH),
	}


def gop_y_mo(ds, vong=None):
	"""THUẦN: góp ý chưa sửa (của một bản, hoặc mọi bản)."""
	return [g for g in ds or [] if not int(g.get("sua_vong") or 0) and (vong is None or int(g.get("vong") or 0) == int(vong))]


def tep_goc(tep, vong):
	"""THUẦN: tệp gốc nộp thêm cho đúng bản đã duyệt. Bị trả lại rồi duyệt bản khác thì tệp gốc của bản cũ không dùng nữa."""
	return [t for t in tep or [] if t.get("loai") == T_GOC and int(t.get("vong") or 0) == int(vong or 0)]


def qua_tep_goc(tep, vong):
	"""THUẦN: quá số tệp gốc giữ được. Video đã tự xoá chỉ còn dòng ghi nên không chiếm chỗ (Codex #1366)."""
	return len([t for t in tep_goc(tep, vong) if t.get("file_url") or t.get("link")]) > TOI_DA_GOC


def anh_dang(tep, vong):
	"""THUẦN: ảnh đưa vào bài đăng. Có ảnh gốc thì lấy ảnh gốc, không thì lấy ảnh của bản duyệt."""
	anh = [t for t in tep or [] if int(t.get("vong") or 0) == int(vong or 0) and t.get("file_url") and duoi(t.get("ten_tep")) in ("jpg", "jpeg", "png", "webp")]
	goc = tep_goc(anh, vong)
	return goc or [t for t in anh if t.get("loai") != T_GOC]


def duoi(ten):
	s = str(ten or "").split("?")[0].lower()
	return s.rsplit(".", 1)[-1] if "." in s else ""


def chuan_link(s):
	"""THUẦN: link bản nộp. Chỉ nhận http, https một dòng; sai thì ""."""
	s = str(s or "").strip()
	if not s or len(s) > 1000 or any(c.isspace() for c in s) or any(c in s for c in "\"'<>"):
		return ""
	return s if s.lower().startswith(("https://", "http://")) and len(s) > 11 else ""


def khac(cu, moi):
	"""THUẦN: tên các ô đã đổi giữa brief đang lưu và bản vừa sửa, để báo designer."""
	ra = []
	for o in NHAN_O:
		a, b = cu.get(o), moi.get(o)
		if o == "han":
			a, b = str(ngay(a) or ""), str(ngay(b) or "")
		elif o == "kich_ban":
			# Dấu đã quay, góc của người quay không phải yêu cầu mới của người giao.
			a, b = kbv.chuoi(a), kbv.chuoi(b)
		if (a or "") != (b or "") and NHAN_O[o] not in ra:
			ra.append(NHAN_O[o])
	return ra


def khoang_han(k, hom_nay):
	"""THUẦN: (từ, tới) theo hạn cho chip khoảng ngày. Tuần tính từ thứ Hai."""
	n = ngay(hom_nay)
	if k == "tuan_nay":
		dau = n - timedelta(days=n.weekday())
		return dau, dau + timedelta(days=6)
	if k == "thang_nay":
		sau = (n.replace(day=1) + timedelta(days=32)).replace(day=1)
		return n.replace(day=1), sau - timedelta(days=1)
	return None, None


def xep_nguoi(ds):
	"""THUẦN: designer lên đầu, rồi bộ phận Marketing, rồi theo tên. ds: {user, ten, chuc_danh, bo_phan}."""
	def bac(r):
		if "design" in str(r.get("chuc_danh") or "").lower() or "thiết kế" in str(r.get("chuc_danh") or "").lower():
			return 0
		return 1 if "marketing" in str(r.get("bo_phan") or "").lower() else 2
	return sorted(ds, key=lambda r: (bac(r), str(r.get("ten") or "").lower()))


TIN_VIDEO = {"giao": "Brief quay video mới: %s", "tra": "Video cần sửa: %s", "nop": "Video chờ duyệt: %s", "gd": "Video chờ giám đốc duyệt: %s",
	"xong": "Video đã duyệt: %s", "huy": "Brief quay video đã huỷ: %s", "nhac": "Brief quay video tới hạn: %s", "cho_lam": "Brief quay video đang chờ: %s"}


# Anh Việt 02/01/2027: giao và nhắc designer, người quay "trong tuần, không gửi vào thứ Bảy và Chủ nhật".
VIEC_CUA_NGUOI_LAM = ("giao", "doi", "tra", "nhac", "cho_lam")


def trong_tuan(d):
	"""THUẦN: thứ Hai tới thứ Sáu."""
	return ngay(d).weekday() < 5


def nhac_gi(tt, han, hom_nay):
	"""THUẦN: (việc báo, câu kèm) của lượt nhắc sáng, hoặc None khi hôm nay không nhắc. Việc đang ở người làm thì
	nhắc mỗi ngày trong tuần, chưa tới hạn cũng nhắc; việc chờ duyệt thì chỉ nhắc khi tới hạn."""
	lam, hn, h = tt in TT_CUA_NGUOI_LAM, ngay(hom_nay), ngay(han)
	if tt not in TT_MO or (lam and not trong_tuan(hn)):
		return None
	if h and h <= hn:
		n = qua_han(tt, h, hn)
		return "nhac", "%s, %s" % ("Quá hạn %d ngày" % n if n else "Hạn là hôm nay", tt.lower())
	return ("cho_lam", tt) if lam else None


def tin(viec, d, them=""):
	"""THUẦN: (tiêu đề, các dòng) của tin Zalo riêng cho người tới lượt."""
	ten = d.get("ten") or d.get("name")
	han = ngay(d.get("han"))
	han = "Cần xong trước: %s" % han.strftime("%d/%m") if han else ""
	video = d.get("loai") == L_VIDEO
	td = dict({
		"giao": "Brief thiết kế mới: %s", "goc": "Góc quay cần xem: %s", "doi": "Brief vừa đổi yêu cầu: %s", "tra": "Bản thiết kế cần sửa: %s",
		"nop": "Bản thiết kế chờ duyệt: %s", "gd": "Thiết kế chờ giám đốc duyệt: %s", "xong": "Thiết kế đã duyệt: %s", "tep_goc": "Đã có tệp gốc: %s",
		"huy": "Brief thiết kế đã huỷ: %s", "nhac": "Brief thiết kế tới hạn: %s", "cho_lam": "Brief thiết kế đang chờ: %s",
	}, **(TIN_VIDEO if video else {}))[viec] % ten
	dong = ["%s, %s" % (d.get("kenh") or d.get("loai"), chu_kho(d))] if viec in ("giao", "gd") else []
	if viec in VIEC_CUA_NGUOI_LAM and han:
		dong.append(han)
	if them:
		dong.append(them)
	return td, dong


# ==================================================================== PHẦN CHẠM HỆ


def _vai(user=None):
	return set(frappe.get_roles(user or frappe.session.user))


def _bac(user=None, vai=None):
	"""(soạn, duyệt, giám đốc) của người này, đọc đúng bộ quyền của Bài đăng mạng xã hội."""
	from vagabond import bai_dang as bd
	v = set(vai) if vai is not None else _vai(user)
	return bool(v & set(bd.QUYEN_SOAN)), bool(v & set(bd.QUYEN_DUYET)), bd.la_giam_doc(v)


def _tm(user=None, vai=None):
	from vagabond import dat_in
	return dat_in.la_thu_mua(user, vai)


def _chi_thu_mua(user, vai=None):
	"""Người đọc brief chỉ nhờ vai Thu mua: Desk, API tài liệu và tệp đính kèm cũng phải theo `quyen`."""
	vai = set(vai) if vai is not None else _vai(user)
	soan, duyet, gd = _bac(user, vai)
	return bool(_tm(user, vai) and not (soan or duyet or gd or user == "Administrator"))


def co_quyen_doc(doc, ptype=None, user=None):
	"""Hook has_permission. Chỉ thu hẹp quyền Thu mua; người khác theo vai và chia sẻ như cũ."""
	user = user or frappe.session.user
	return bool(not _chi_thu_mua(user) or doc.get("loai") in LOAI_IN or doc.get("nguoi_lam") == user)


def dieu_kien_doc(user=None):
	"""Hook permission_query_conditions, cùng luật với co_quyen_doc."""
	user = user or frappe.session.user
	if not _chi_thu_mua(user):
		return ""
	return "(`tab%s`.loai in (%s) or `tab%s`.nguoi_lam = %s)" % (DT, ", ".join(frappe.db.escape(x) for x in LOAI_IN), DT, frappe.db.escape(user))


def _quyen(doc):
	return quyen(doc if isinstance(doc, dict) else doc.as_dict(), frappe.session.user, *_bac(), tm=_tm())


def _doc_khoa(ma):
	"""Đọc brief SAU khi khoá dòng: hai người bấm cùng lúc thì người sau thấy trạng thái mới."""
	if not ma or not frappe.db.sql("select name from `tab%s` where name=%%s for update" % DT, (ma,)):
		frappe.throw("Không thấy brief %s." % (ma or ""))
	return frappe.get_doc(DT, ma, for_update=True)


def _doi(doc, ban_luu):
	"""Bản trên màn đã cũ hơn bản đang lưu."""
	try:
		return int(ban_luu) != int(doc.ban_luu or 0)
	except (TypeError, ValueError):
		return True


def _kiem(doc, viec, cau):
	if not _quyen(doc)[viec]:
		frappe.throw(cau, frappe.PermissionError)


def _bay_gio():
	return frappe.utils.now_datetime().replace(microsecond=0)


def _hom_nay():
	return ngay(frappe.utils.nowdate())


def _ghi_nk(doc, chu):
	try:
		ds = json.loads(doc.nhat_ky or "[]")
	except ValueError:
		ds = []
	ds.append({"luc": str(_bay_gio()), "nguoi": frappe.session.user, "chu": chu})
	doc.nhat_ky = json.dumps(ds[-200:], ensure_ascii=False)


def _luu(doc, chu="", tt=None):
	if tt and tt != doc.trang_thai:
		doc.trang_thai = tt
		doc.doi_luc = _bay_gio()
	if chu:
		_ghi_nk(doc, chu)
	doc.ban_luu = int(doc.ban_luu or 0) + 1
	doc.flags.vgb_brief = True
	doc.save(ignore_permissions=True)


def _ten(user):
	if user == "Guest":
		return "Nhà in"  # gửi báo giá qua link (trang_nha_in.py)
	return (frappe.utils.get_fullname(user) or user) if user else ""


def _gan_tep(doc, ds, loai, vong):
	"""Gắn các tệp chính người này vừa tải lên (upload_file, riêng tư) vào brief."""
	ds = [x for x in dict.fromkeys(ds or []) if isinstance(x, str) and x]
	if len(ds) > TOI_DA_TEP:
		frappe.throw("Mỗi lần tối đa %d tệp." % TOI_DA_TEP)
	so_video = 0
	for ten in ds:
		f = frappe.db.get_value("File", ten, ["name", "file_name", "file_url", "owner", "is_private", "attached_to_name"], as_dict=True)
		# Chỉ nhận tệp của chính mình và chưa thuộc chứng từ nào: không mượn brief để mở tệp người khác.
		if not f or f.owner != frappe.session.user or f.attached_to_name or not f.is_private:
			frappe.throw("Tệp chưa tải lên xong. Bỏ tệp rồi chọn lại.")
		so_video += int(vdb.la_video(f.file_name))
		if so_video > vdb.TOI_DA_VIDEO:
			frappe.throw("Mỗi lần nộp tối đa %d video." % vdb.TOI_DA_VIDEO)
		if duoi(f.file_name) not in DUOI_NHAN + (vdb.DUOI_VIDEO if doc.loai == L_VIDEO and loai in (T_NOP, T_GOC) else ()):
			frappe.throw("Tệp %s không nhận được. Dùng JPG, PNG, WEBP, PDF, AI, PSD, SVG, ZIP hoặc dán link." % f.file_name)
		frappe.db.set_value("File", f.name, {"attached_to_doctype": DT, "attached_to_name": doc.name}, update_modified=False)
		doc.append("tep", {"loai": loai, "vong": vong, "ten_tep": f.file_name, "file_url": f.file_url,
			"nguoi": frappe.session.user, "luc": _bay_gio()})


def _chia_se(doc, cu=None):
	"""Người làm đọc được đúng brief của mình (và tệp gắn vào); người cũ thì gỡ."""
	if cu and cu != doc.nguoi_lam:
		frappe.share.remove(DT, doc.name, cu, flags={"ignore_share_permission": True, "ignore_permissions": True})
	if doc.nguoi_lam and not frappe.has_permission(DT, "read", doc=doc.name, user=doc.nguoi_lam):
		frappe.share.add(DT, doc.name, doc.nguoi_lam, read=1, flags={"ignore_share_permission": True})


def _nguoi_gd():
	from vagabond import bai_dang as bd
	from vagabond import giao_viec
	return giao_viec._nguoi_theo_vai(bd.VAI_GIAM_DOC)


def _nguoi_duyet(r):
	"""Ai duyệt bản này: người giao, nếu họ duyệt được; không thì cả bộ phận Marketing trừ người làm."""
	if r.nguoi_giao and quyen({"trang_thai": TT_DUYET, "nguoi_lam": r.nguoi_lam}, r.nguoi_giao, *_bac(r.nguoi_giao))["duyet"]:
		return [r.nguoi_giao]
	from vagabond import giao_viec
	from vagabond.vai_cua_hang import VAI_MARKETING
	return [u for u in giao_viec._nguoi_theo_vai([VAI_MARKETING]) if u != r.nguoi_lam]


def _link(ma):
	from vagabond import lien_ket_app
	return lien_ket_app.link("/brief-thiet-ke?mo=%s" % ma)


def con_mo(nguon):
	"""kenh_zalo.DIEU_KIEN: "mã|trạng thái lúc báo", việc đặt in là "mã|in|bước". Brief đã sang bước khác thì bỏ tin chờ gửi."""
	ma, _x, tt = str(nguon or "").partition("|")
	if tt.startswith("in|"):
		return frappe.db.get_value(DT, ma, "in_tt") == tt[3:]
	return frappe.db.get_value(DT, ma, "trang_thai") == tt


def _bao(doc, viec, nguoi, them="", khoa=""):
	"""Thông báo app (điện thoại rung, có dòng trong chuông) cho đúng người tới lượt, không qua Zalo (v1251, anh Việt
	30/12/2026). Không tự báo chính mình."""
	nguoi = [u for u in dict.fromkeys(nguoi or []) if u and u != frappe.session.user]
	if viec in VIEC_CUA_NGUOI_LAM and not trong_tuan(_hom_nay()):
		# Cuối tuần không báo người làm; sáng thứ Hai nhac_han báo mọi brief đang ở họ.
		lam = (doc if isinstance(doc, dict) else doc.as_dict()).get("nguoi_lam")
		nguoi = [u for u in nguoi if u != lam]
	if not nguoi:
		return
	from vagabond import kenh_zalo
	# Dòng get_all là frappe._dict: hỏi thuộc tính nào cũng "có" (trả None), nên phân biệt bằng kiểu.
	d = doc if isinstance(doc, dict) else doc.as_dict()
	td, dong = tin(viec, d, them)
	chung = dict(link=_link(d["name"]), khoa=khoa or "brief:%s:%s:%s" % (viec, d["name"], d.get("ban_luu")),
		nguoi_giu=[nguoi], kiem="brief_con_mo", nguon="%s|%s" % (d["name"], d["trang_thai"]), chi_app=1)
	if d["trang_thai"] == TT_GD:
		kenh_zalo.bao("viec", "don_web", td, dong, ma_tin="bgd_brief_cho_duyet", **chung)
	else:
		kenh_zalo.bao("viec", "don_web", td, dong, ma_tin="mkt_brief", **chung)


def _cho_man(doc, **them):
	d = doc.as_dict()
	try:
		nk = json.loads(doc.nhat_ky or "[]")
	except ValueError:
		nk = []
	bac = _bac()
	q = quyen(d, frappe.session.user, *bac, tm=_tm())
	tep = [{"ma": t.name, "loai": t.loai, "vong": t.vong, "ten": t.ten_tep, "url": t.file_url, "link": t.link,
		"anh": duoi(t.ten_tep) in DUOI_ANH, "video": int(vdb.la_video(t.ten_tep)), "da_xoa": int(vdb.la_video(t.ten_tep) and not t.file_url), "nguoi": _ten(t.nguoi), "luc": str(t.luc or ""),
		"xoa": str(vdb.hen_xoa(TT_XONG, t.luc) or "") if t.loai == T_GOC and vdb.la_video(t.ten_tep) else ""} for t in doc.tep]
	gy = [{"ma": g.name, "vong": g.vong, "so": g.so, "tep": g.tep, "x": g.x, "y": g.y, "chu": g.chu, "nguoi": _ten(g.nguoi),
		"sua_vong": int(g.sua_vong or 0), "xoa": int(q["duyet"] and g.nguoi == frappe.session.user and int(g.vong or 0) == int(doc.vong or 0))}
		for g in doc.gop_y]
	ra = {o: d.get(o) for o in ("name", "loai", "trang_thai", "vong", "ban_luu", "nguoi_lam", "nguoi_giao", "bai_dang",
		"ly_do_tra", "ly_do_huy", "co", "dang_o", "dai", "rong", "cao", "nha_in", "dung_cho", "thoi_luong", "kenh") + tuple(TRAN)}
	if doc.loai == L_VIDEO:
		kb = kbv.day_du(d.get("kich_ban"))
		ra.update({"kich_ban": kb, "nhac_quay": kbv.nhac_them(kb, doc.thoi_luong), "xoa_video": str(vdb.hen_xoa(doc.trang_thai, doc.duyet_luc) or "")})
	ra.update({"han": str(ngay(doc.han) or ""), "kho_chu": chu_kho(d), "giu": giu(doc.trang_thai, doc.loai), "qua_han": qua_han(doc.trang_thai, doc.han, _hom_nay()),
		"cho_thu_hai": int(doc.trang_thai in TT_CUA_NGUOI_LAM and not trong_tuan(_hom_nay())),
		"ten_lam": _ten(doc.nguoi_lam), "ten_giao": _ten(doc.nguoi_giao), "ten_duyet": _ten(doc.nguoi_duyet),
		"duyet_luc": str(doc.duyet_luc or ""), "tep": tep, "gop_y": gy, "quyen": q,
		"can_gd": int(doc.loai in LOAI_GIAM_DOC), "chuyen_gd": int(doc.trang_thai == TT_DUYET and sau_duyet(doc.loai, bac[2]) == TT_GD),
		"ten_nha_in": (frappe.db.get_value("Supplier", doc.nha_in, "supplier_name") or doc.nha_in) if doc.nha_in else "",
		"nhat_ky": [dict(x, nguoi=_ten(x.get("nguoi"))) for x in reversed(nk)]})
	from vagabond import dat_in
	ra["dat_in"], ra["sua_in"] = dat_in.cho_man(doc), int(dat_in.dang_sua_mau(d))
	ra.update(them)
	return ra


def _nguoi_chon(chi_user=None):
	"""Nhân viên đang làm có tài khoản đang bật. Tài khoản đọc ở hồ sơ nhân sự trước, rồi mới tới user_id:
	người vào làm qua hồ sơ nhân sự không gắn user_id (Codex #950), như bo_phan_ns._nguoi. chi_user: chỉ đọc các tài khoản này."""
	loc = "" if chi_user is None else " and u.name in %(chi)s"
	ds = frappe.db.sql("""select u.name as user, e.employee_name as ten, e.designation as chuc_danh, e.department as bo_phan
		from `tabEmployee` e left join `tabVagabond Ho So Nhan Su` h on h.nhan_vien = e.name
		join `tabUser` u on u.name = coalesce(nullif(h.nguoi_dung, ''), e.user_id)
		where e.status = 'Active' and u.enabled = 1 and u.name not in ('Guest', 'Administrator')""" + loc,
		{"chi": tuple(chi_user or [""])}, as_dict=True)
	ra = {}
	for r in ds:
		r["bo_phan"] = str(r.bo_phan or "").rsplit(" - ", 1)[0]
		ra.setdefault(r.user, r)
	return xep_nguoi(list(ra.values()))


def _kiem_nguoi_lam(user):
	if not user or user not in {r["user"] for r in _nguoi_chon([user])}:
		frappe.throw("Chọn người làm trong danh sách nhân viên đang có tài khoản.")


@frappe.whitelist()
def cai_dat():
	"""Danh mục cho màn: khổ điền sẵn, người chọn được, nhà in (chỉ người soạn)."""
	soan, duyet, gd = _bac()
	tm = _tm()
	ra = {"soan": int(soan), "thu_mua": int(tm), "loai_tao": list(LOAI if soan else LOAI_IN if tm else ()), "loai_in": list(LOAI_IN), "duyet": int(duyet), "gd": int(gd), "loai": list(LOAI), "loai_gd": list(LOAI_GIAM_DOC),
		"trang_thai": list(TRANG_THAI), "kho": [{"k": k, "loai": v[0], "ten": v[1], "co": v[2], "dang": v[3]} for k, v in KHO.items()]}
	if soan or tm:
		ra["nguoi"] = _nguoi_chon()
		# Người mình vừa giao gần nhất, để lần sau khỏi chọn lại. Quay video và thiết kế là hai người nên nhớ riêng.
		for o, dau in (("nguoi_gan", "!="), ("nguoi_gan_video", "=")):
			gan = frappe.get_all(DT, filters={"nguoi_giao": frappe.session.user, "loai": [dau, L_VIDEO]}, pluck="nguoi_lam", order_by="creation desc", limit_page_length=1)
			ra[o] = gan[0] if gan else ""
		ra["video"] = {"kenh": list(kbv.KENH), "hoc": list(kbv.HOC), "cach_nhac": list(kbv.CACH_NHAC), "giong": list(kbv.GIONG),
			"tran_tham_khao": kbv.TRAN_THAM_KHAO, "tran_canh": kbv.TRAN_CANH, "tieng_giay": kbv.TIENG_MOT_GIAY}
		ra["nha_in"] = frappe.get_all("Supplier", filters={"disabled": 0}, fields=["name", "supplier_name as ten", "supplier_group as nhom"],
			order_by="supplier_name asc", limit_page_length=0)
	return ra


def co_brief(user=None, vai=None, da_giao=None):
	"""Ô Brief thiết kế có hiện cho người này không: 2 đang/đã được giao brief, 1 người soạn theo vai, 0 không.

	v1101: trang chủ cần biết lý do. Gói Sales có Sales Manager (người soạn theo vai) nhưng anh Việt
	chọn Sales không thấy phân hệ Marketing; người được giao brief thì vẫn thấy việc của mình."""
	user = user or frappe.session.user
	if da_giao if da_giao is not None else frappe.db.exists(DT, {"nguoi_lam": user}):
		return 2
	# Thu mua duyệt giá in, đặt in bao bì: việc của mình, không phải người soạn theo vai.
	if _tm(user, vai):
		return 2
	return 1 if any(_bac(user, vai)) else 0


@frappe.whitelist()
def danh_sach(trang_thai=None, loai=None, han=None, tim=None, trang=1):
	"""Danh sách brief. Người soạn thấy hết; Thu mua thấy mọi brief Bao bì, In ấn; người làm chỉ thấy brief giao cho mình.
	Việc in chưa đặt xong vẫn tính là đang mở dù thiết kế đã duyệt."""
	from vagabond import dat_in
	soan, duyet, gd = _bac()
	tm = _tm()
	hn = _hom_nay()
	dk, gt = {}, {"hn": hn}
	dang_tk = "b.trang_thai in ('%s')" % "','".join(TT_MO)
	co_in = "(b.trang_thai = '%s' and b.loai in ('%s'))" % (TT_XONG, "','".join(LOAI_IN))
	buoc_in = "ifnull(nullif(b.in_tt, ''), '%s')" % dat_in.IN_BG
	mo = "(%s or (%s and %s in ('%s')))" % (dang_tk, co_in, buoc_in, "','".join(dat_in.IN_MO))
	if not (soan or gd):
		dk["nguoi"] = "b.nguoi_lam = %(toi)s" + (" or b.loai in ('%s')" % "','".join(LOAI_IN) if tm else "")
		gt["toi"] = frappe.session.user
	m, v = dk_sql("b.loai", loai, LOAI, "loai")
	if m:
		dk["loai"], gt["loai"] = m, v
	tu, den = khoang_han(han, hn)
	if tu:
		dk["han"] = "b.han between %(tu)s and %(den)s"
		gt.update(tu=tu, den=den)
	tim = " ".join(str(tim or "").split())[:80]
	if tim:
		dk["tim"] = "(b.ten like %(tim)s or b.name like %(tim)s or u.full_name like %(tim)s)"
		gt["tim"] = "%" + tim.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_") + "%"

	def _tt(k):
		if k == "mo":
			return mo
		if k == "qua_han":
			return dang_tk + " and b.han < %(hn)s"
		if k in dat_in.IN_TT:
			return "%s and %s = %s" % (co_in, buoc_in, frappe.db.escape(k))
		return "b.trang_thai = " + frappe.db.escape(k)

	tru, chon = tri(tri_sach(trang_thai, ("mo", "qua_han") + TRANG_THAI + dat_in.IN_TT))
	if chon:
		# ifnull: dòng thiếu hạn cho ra NULL, loại trừ mà không bọc thì dòng đó biến mất.
		dk["tt"] = ("not " if tru else "") + "ifnull(%s, 0)" % " or ".join("(%s)" % _tt(k) for k in chon)
	tu_bang = " from `tab%s` b left join `tabUser` u on u.name = b.nguoi_lam where " % DT

	def _where(bo=""):
		return tu_bang + (" and ".join("(%s)" % v for k, v in dk.items() if k != bo) or "1=1")

	dem_tt, tong, mo_so, qh = {}, 0, 0, 0
	for r in frappe.db.sql("select b.trang_thai as tt, if(" + co_in + ", " + buoc_in + ", '') as itt, count(*) as n, sum(b.han < %(hn)s) as qh"
			+ _where("tt") + " group by 1, 2", gt, as_dict=True):
		dem_tt[r.tt] = dem_tt.get(r.tt, 0) + int(r.n)
		tong += int(r.n)
		if r.itt:
			dem_tt[r.itt] = int(r.n)
			mo_so += int(r.n) if r.itt in dat_in.IN_MO else 0
		if r.tt in TT_MO:
			mo_so += int(r.n)
			qh += int(r.qh or 0)
	dem_tt.update({"tat_ca": tong, "mo": mo_so, "qua_han": qh})
	dem_loai = {r.loai: int(r.n) for r in frappe.db.sql("select b.loai, count(*) as n" + _where("loai") + " group by b.loai", gt, as_dict=True)}
	dem_loai["tat_ca"] = sum(dem_loai.values())
	try:
		trang = max(1, int(trang or 1))
	except (TypeError, ValueError):
		trang = 1
	# Việc đang mở xếp theo hạn gần nhất; việc đã đóng xếp mới nhất trước.
	ds = frappe.db.sql("select b.name, b.ten, b.loai, b.trang_thai, b.han, b.vong, b.nguoi_lam, b.in_tt, b.kenh, u.full_name as ten_lam" + _where()
		+ " order by (" + mo + ") desc, if(" + mo + ", b.han, null) asc, b.modified desc, b.name desc limit %(lay)s offset %(bo)s",
		dict(gt, lay=MOT_TRANG + 1, bo=(trang - 1) * MOT_TRANG), as_dict=True)
	con_nua = len(ds) > MOT_TRANG
	ds = ds[:MOT_TRANG]
	anh = {}
	if ds:
		for t in frappe.get_all("Vagabond Brief Tep", filters={"parenttype": DT, "parent": ["in", [r.name for r in ds]], "file_url": ["is", "set"], "loai": ["!=", T_GOC]},
				fields=["parent", "file_url", "ten_tep", "vong"], order_by="vong desc, idx asc", limit_page_length=0):
			if duoi(t.ten_tep) in DUOI_ANH:
				anh.setdefault(t.parent, t.file_url)
	return {"ds": [{"name": r.name, "ten": r.ten, "loai": r.loai, "trang_thai": r.trang_thai, "han": str(r.han or ""), "vong": int(r.vong or 0),
		"ten_lam": r.ten_lam or r.nguoi_lam, "giu": dat_in.giu(dat_in.buoc(r)) or giu(r.trang_thai, r.loai), "kenh": r.kenh or "", "in_tt": dat_in.buoc(r), "qua_han": qua_han(r.trang_thai, r.han, hn), "anh": anh.get(r.name, "")} for r in ds],
		"dem_tt": dem_tt, "dem_loai": dem_loai, "trang": trang, "con_nua": int(con_nua), "soan": int(soan or tm), "soan_video": int(soan)}


@frappe.whitelist()
def chi_tiet(ma=None):
	if not ma or not frappe.db.exists(DT, ma):
		frappe.throw("Không thấy brief %s." % (ma or ""))
	doc = frappe.get_doc(DT, ma)
	_kiem(doc, "xem", "Brief này giao cho người khác nên không mở được.")
	return _cho_man(doc)


def _doc_json(v, mac):
	try:
		x = json.loads(v) if isinstance(v, str) else v
	except ValueError:
		x = None
	return x if isinstance(x, type(mac)) else mac


def _kiem_nha_in(d):
	if d["nha_in"] and not frappe.db.exists("Supplier", {"name": d["nha_in"], "disabled": 0}):
		frappe.throw("Nhà in không có trong danh sách nhà cung cấp đang dùng.")


@frappe.whitelist()
def tao(du_lieu=None, nguoi_lam=None, tep=None, khoa_tao=None, tu_viec=None, co_file=0):
	"""Gửi brief mới cho người làm. khoa_tao do màn sinh một lần cho mỗi form: bấm hai lần hay
	mạng gửi lại thì vẫn đúng một brief. tu_viec: "mã kế hoạch|dòng việc" khi viết từ Kế hoạch marketing (v954).
	co_file: file in đã làm xong ngoài app, tệp đính kèm là bản 1 và vào thẳng Chờ duyệt."""
	soan = _bac()[0]
	if not (soan or _tm()):
		frappe.throw("Chỉ Marketing, quản lý và giám đốc lập được brief thiết kế.", frappe.PermissionError)
	khoa_tao = str(khoa_tao or "").strip()[:60]
	if len(khoa_tao) < 8:
		frappe.throw("Màn này đã cũ. Tải lại app rồi gửi lại brief.")
	khoa_tao = "%s:%s" % (frappe.session.user, khoa_tao)

	def _co_roi(khoa=""):
		ma = frappe.db.sql("select name from `tab%s` where khoa_tao=%%s%s" % (DT, khoa), (khoa_tao,))
		return _cho_man(frappe.get_doc(DT, ma[0][0]), da_co=1) if ma else None
	co = _co_roi()
	if co:
		return co
	d = chuan(_doc_json(du_lieu, {}))
	if not soan and d["loai"] not in LOAI_IN:
		frappe.throw("Thu mua lập được brief Bao bì và In ấn.", frappe.PermissionError)
	co_file = bool(frappe.utils.cint(co_file)) and d["loai"] in LOAI_IN
	if co_file and not _doc_json(tep, []):
		frappe.throw("Đính kèm file in, hoặc bỏ chọn Đã có file in.")
	loi = thieu(d, _hom_nay())
	if loi:
		frappe.throw("Brief còn thiếu: %s." % "; ".join(loi))
	_kiem_nguoi_lam(nguoi_lam)
	_kiem_nha_in(d)
	if tu_viec:
		# Khoá việc TRƯỚC khi tạo: hai người cùng mở Viết brief của một việc thì người sau nhận lại
		# brief người trước vừa gửi, designer không nhận hai brief cho một việc (Codex #940).
		# v1019: "ev:<đơn>" là brief in logo, thiệp viết từ khối Việc các bộ phận của đơn event.
		nguon_viec = _nguon_viec(tu_viec)
		cu = nguon_viec.brief_cua_viec(tu_viec)
		if cu:
			return _cho_man(frappe.get_doc(DT, cu), da_co=1, viec_da_co=1)
	doc = frappe.get_doc(dict(d, doctype=DT, trang_thai=TT_CHO_NHAN, nguoi_lam=nguoi_lam, nguoi_giao=frappe.session.user,
		vong=0, ban_luu=1, khoa_tao=khoa_tao, doi_luc=_bay_gio()))
	doc.flags.vgb_brief = True
	frappe.db.savepoint("vgb_brief_tao")
	try:
		doc.insert(ignore_permissions=True)
	except (frappe.UniqueValidationError, frappe.DuplicateEntryError):
		frappe.db.rollback(save_point="vgb_brief_tao")
		# Lượt kia vừa ghi xong: đọc có khoá để thấy bản mới nhất, không đọc theo ảnh chụp cũ.
		co = _co_roi(" for update")
		if co:
			return co
		raise
	if co_file:
		_gan_tep(doc, _doc_json(tep, []), "Bản nộp", 1)
		doc.vong = 1
		_luu(doc, "Giao cho %s, đã có sẵn file in" % _ten(nguoi_lam), TT_DUYET)
		_chia_se(doc)
		_bao(doc, "nop", _nguoi_duyet(doc), "Bản 1, đã có sẵn file in")
	else:
		_gan_tep(doc, _doc_json(tep, []), "Ảnh mẫu", 0)
		_luu(doc, "Giao brief cho %s" % _ten(nguoi_lam))
		_chia_se(doc)
		_bao(doc, "giao", [doc.nguoi_lam])
	if tu_viec:
		nguon_viec.noi_brief(tu_viec, doc.name)
	return _cho_man(doc)


def _nguon_viec(tu_viec):
	"""Mô đun giữ việc brief này viết từ: đơn event ("ev:...") hay Kế hoạch marketing."""
	if str(tu_viec or "").startswith("ev:"):
		from vagabond import don_event
		return don_event
	from vagabond import ke_hoach_marketing
	return ke_hoach_marketing


@frappe.whitelist()
def sua(ma=None, ban_luu=None, du_lieu=None, nguoi_lam=None, tep=None):
	"""Sửa yêu cầu, đổi hạn, đổi người khi brief còn ở phía designer. Designer được báo ô nào đổi."""
	doc = _doc_khoa(ma)
	_kiem(doc, "sua", "Brief đang %s nên không sửa yêu cầu được." % doc.trang_thai.lower())
	if _doi(doc, ban_luu):
		return _cho_man(doc, xung_dot=1)
	d = chuan(_doc_json(du_lieu, {}))
	d["loai"] = d["loai"] or doc.loai
	loi = thieu(d, _hom_nay(), doc.han)
	if loi:
		frappe.throw("Brief còn thiếu: %s." % "; ".join(loi))
	_kiem_nha_in(d)
	if d["loai"] == L_VIDEO:
		d["kich_ban"] = kbv.giu_phan_quay(doc.kich_ban, d["kich_ban"])
	doi = khac(doc.as_dict(), d)
	cu, kho_cu = doc.nguoi_lam, chu_kho(doc.as_dict())
	doc.update(d)
	doc.han = d["han"]
	from vagabond import dat_in
	dat_in.sau_sua_yeu_cau(doc, kho_cu)
	so_tep = len(doc.tep)
	_gan_tep(doc, _doc_json(tep, []), "Ảnh mẫu", 0)
	if len(doc.tep) > so_tep:
		doi.append("Ảnh mẫu")
	doi_nguoi = bool(nguoi_lam) and nguoi_lam != cu
	if doi_nguoi:
		_kiem_nguoi_lam(nguoi_lam)
		doc.nguoi_lam = nguoi_lam
	if not doi and not doi_nguoi:
		return _cho_man(doc)
	chu = "; ".join(x for x in ("Đổi: %s" % ", ".join(doi) if doi else "", "Giao lại cho %s" % _ten(nguoi_lam) if doi_nguoi else "") if x)
	# Đổi người khi chưa có bản nào thì người mới bấm Nhận việc; đang Cần sửa thì giữ góp ý đang mở.
	_luu(doc, chu, TT_CHO_NHAN if doi_nguoi and doc.trang_thai == TT_LAM else None)
	_chia_se(doc, cu)
	if doi_nguoi:
		_bao(doc, "giao", [doc.nguoi_lam])
	else:
		_bao(doc, "doi", [doc.nguoi_lam], "Vừa đổi: %s" % ", ".join(doi))
	return _cho_man(doc)


@frappe.whitelist()
def nhan(ma=None):
	doc = _doc_khoa(ma)
	if doc.nguoi_lam == frappe.session.user and doc.trang_thai == TT_LAM:
		return _cho_man(doc)
	_kiem(doc, "nhan", "Brief này không chờ bạn nhận.")
	_luu(doc, "Nhận việc", TT_LAM)
	return _cho_man(doc)


@frappe.whitelist()
def nop(ma=None, ban_luu=None, tep=None, link=None):
	"""Nộp một bản: tệp gốc hoặc link. Mỗi lần nộp là một bản mới, bản cũ giữ nguyên."""
	doc = _doc_khoa(ma)
	q = _quyen(doc)
	if not q["xem"]:
		frappe.throw("Brief này giao cho người khác nên không nộp được.", frappe.PermissionError)
	if doc.trang_thai not in TT_CUA_NGUOI_LAM or _doi(doc, ban_luu):
		# Bấm hai lần, hay brief vừa đổi yêu cầu: không nộp chồng, trả bản mới cho màn.
		return _cho_man(doc, xung_dot=1)
	_kiem(doc, "nop", "Chỉ người được giao và Marketing nộp được bản thiết kế.")
	ds, lk = _doc_json(tep, []), chuan_link(link)
	if str(link or "").strip() and not lk:
		frappe.throw("Link chưa đúng. Chép nguyên link bắt đầu bằng https://.")
	if not ds and not lk:
		frappe.throw("Chọn tệp hoặc dán link bản thiết kế.")
	vong = int(doc.vong or 0) + 1
	_gan_tep(doc, ds, T_NOP, vong)
	if lk:
		doc.append("tep", {"loai": T_NOP, "vong": vong, "link": lk, "ten_tep": "", "nguoi": frappe.session.user, "luc": _bay_gio()})
	doc.vong = vong
	_luu(doc, "Nộp bản %d" % vong, TT_DUYET)
	_bao(doc, "nop", _nguoi_duyet(doc), "Bản %d, %s nộp" % (vong, _ten(frappe.session.user)))
	return _cho_man(doc)


@frappe.whitelist(methods=["POST"])
def nop_goc(ma=None, ban_luu=None, tep=None, link=None):
	"""Nộp thêm tệp gốc cho bản đã duyệt: không ra bản mới, không đổi trạng thái, bản đã duyệt giữ nguyên."""
	doc = _doc_khoa(ma)
	_kiem(doc, "xem", "Brief này giao cho người khác nên không nộp được.")
	if doc.trang_thai != TT_XONG or _doi(doc, ban_luu):
		return _cho_man(doc, xung_dot=1)
	_kiem(doc, "nop_goc", "Chỉ người được giao và Marketing nộp được tệp gốc.")
	ds, lk = _doc_json(tep, []), chuan_link(link)
	if str(link or "").strip() and not lk:
		frappe.throw("Link chưa đúng. Chép nguyên link bắt đầu bằng https://.")
	if not ds and not lk:
		frappe.throw("Chọn tệp hoặc dán link.")
	truoc = len(doc.tep)
	_gan_tep(doc, ds, T_GOC, doc.vong)
	if lk:
		doc.append("tep", {"loai": T_GOC, "vong": doc.vong, "link": lk, "ten_tep": "", "nguoi": frappe.session.user, "luc": _bay_gio()})
	if qua_tep_goc(doc.tep, doc.vong):
		frappe.throw("Mỗi brief giữ tối đa %d tệp gốc. Bỏ bớt tệp cũ, hoặc dán link thư mục." % TOI_DA_GOC)
	so = len(doc.tep) - truoc
	_luu(doc, "Nộp thêm %d tệp gốc cho bản %s đã duyệt" % (so, doc.vong))
	bai = doc.bai_dang and ". Bài đăng đã tạo trước đó, mở bài để đổi ảnh"
	_bao(doc, "tep_goc", [doc.nguoi_giao], "%s nộp %d tệp%s" % (_ten(frappe.session.user), so, bai or ""))
	return _cho_man(doc)


@frappe.whitelist(methods=["POST"])
def bo_goc(ma=None, dong=None):
	"""Bỏ một tệp gốc nộp nhầm. Không đụng được bản đã duyệt."""
	doc = _doc_khoa(ma)
	_kiem(doc, "nop_goc", "Brief không ở bước Đã duyệt nên không bỏ tệp gốc được.")
	bo = [t for t in tep_goc(doc.tep, doc.vong) if t.name == dong]
	if bo:
		url = vdb.url_xoa([t.as_dict() for t in doc.tep], {dong})
		doc.set("tep", [t for t in doc.tep if t.name != dong])
		for i, t in enumerate(doc.tep, 1):
			t.idx = i
		_luu(doc, "Bỏ tệp gốc %s" % (bo[0].ten_tep or bo[0].link))
		for ten in frappe.get_all("File", filters={"attached_to_doctype": DT, "attached_to_name": doc.name, "file_url": ["in", url or [""]]}, pluck="name"):
			vdb._xoa_file(ten)
	return _cho_man(doc)


@frappe.whitelist(methods=["POST"])
def tai_video(ma=None, khoa=None, vi_tri=None, tong=None):
	"""Một khúc video của bản sắp nộp (video_brief.tai_khuc)."""
	khuc = frappe.request.files.get("khuc")
	return vdb.tai_khuc(ma, khoa, vi_tri, tong, khuc.stream.read(vdb.TRAN_KHUC + 1) if khuc else b"")


@frappe.whitelist()
def gop_y(ma=None, vong=None, chu=None, tep=None, x=None, y=None):
	"""Ghim một góp ý lên ảnh của bản mới nhất (hoặc góp ý chung khi không có toạ độ)."""
	doc = _doc_khoa(ma)
	_kiem(doc, "duyet", "Brief không chờ bạn duyệt nên không góp ý được.")
	if str(vong) != str(doc.vong):
		return _cho_man(doc, xung_dot=1)
	chu = str(chu or "").strip()[:1000]
	if not chu:
		frappe.throw("Ghi nội dung cần sửa.")
	trong = [g for g in doc.gop_y if int(g.vong or 0) == int(doc.vong)]
	if len(trong) >= TOI_DA_GOP_Y:
		frappe.throw("Một bản tối đa %d góp ý." % TOI_DA_GOP_Y)
	px, py = _so(x), _so(y)
	hop = {t.name for t in doc.tep if int(t.vong or 0) == int(doc.vong) and duoi(t.ten_tep) in DUOI_ANH}
	quay = {t.name for t in doc.tep if int(t.vong or 0) == int(doc.vong) and vdb.la_video(t.ten_tep)}
	ghim = tep in hop and px is not None and py is not None and px <= 100 and py <= 100
	doc.append("gop_y", {"vong": doc.vong, "so": max([int(g.so or 0) for g in doc.gop_y] or [0]) + 1, "chu": chu, "tep": tep if ghim or tep in quay else "",
		"x": px if ghim else 0, "y": py if ghim else 0, "nguoi": frappe.session.user, "luc": _bay_gio(), "sua_vong": 0})
	_luu(doc)
	return _cho_man(doc)


@frappe.whitelist()
def xoa_gop_y(ma=None, dong=None):
	"""Bỏ góp ý của chính mình khi chưa bấm Trả lại."""
	doc = _doc_khoa(ma)
	_kiem(doc, "duyet", "Brief không chờ bạn duyệt nên không bỏ góp ý được.")
	con = [g for g in doc.gop_y if not (g.name == dong and g.nguoi == frappe.session.user and int(g.vong or 0) == int(doc.vong or 0))]
	if len(con) != len(doc.gop_y):
		doc.set("gop_y", con)
		# Số ghim chạy liền qua các bản (góp ý 3 ở bản 1 và bản 2 không trùng số).
		so = max([int(g.so or 0) for g in con if int(g.vong or 0) != int(doc.vong or 0)] or [0])
		for i, g in enumerate(con, 1):
			g.idx = i
			if int(g.vong or 0) == int(doc.vong or 0):
				so += 1
				g.so = so
		_luu(doc)
	return _cho_man(doc)


@frappe.whitelist()
def danh_dau(ma=None, dong=None, xong=1):
	"""Người làm đánh dấu một góp ý đã sửa: ghi sửa ở bản sắp nộp."""
	doc = _doc_khoa(ma)
	_kiem(doc, "danh_dau", "Brief không ở bước Cần sửa.")
	for g in doc.gop_y:
		if g.name == dong and int(g.sua_vong or 0) in (0, int(doc.vong or 0) + 1):
			g.sua_vong = int(doc.vong or 0) + 1 if frappe.utils.cint(xong) else 0
			_luu(doc)
			break
	return _cho_man(doc)


@frappe.whitelist()
def tra_lai(ma=None, ban_luu=None, loi_nhan=None):
	doc = _doc_khoa(ma)
	if doc.trang_thai not in (TT_DUYET, TT_GD) or _doi(doc, ban_luu):
		_kiem(doc, "xem", "Brief này giao cho người khác nên không mở được.")
		return _cho_man(doc, xung_dot=1)
	_kiem(doc, "duyet", "Brief không chờ bạn duyệt.")
	loi_nhan = str(loi_nhan or "").strip()[:1000]
	so = len(gop_y_mo([g.as_dict() for g in doc.gop_y]))
	if not so and not loi_nhan:
		frappe.throw("Ghim ít nhất một góp ý hoặc ghi lời nhắn để designer biết sửa gì.")
	doc.ly_do_tra = loi_nhan
	_luu(doc, "Trả lại bản %s%s" % (doc.vong, ", %d góp ý" % so if so else ""), TT_SUA)
	_bao(doc, "tra", [doc.nguoi_lam], ("%d góp ý chờ sửa" % so) if so else loi_nhan[:200])
	return _cho_man(doc)


@frappe.whitelist()
def duyet(ma=None, ban_luu=None):
	doc = _doc_khoa(ma)
	if doc.trang_thai not in (TT_DUYET, TT_GD) or _doi(doc, ban_luu):
		_kiem(doc, "xem", "Brief này giao cho người khác nên không mở được.")
		return _cho_man(doc, xung_dot=1)
	_kiem(doc, "duyet", "Người làm không tự duyệt bản của mình." if doc.nguoi_lam == frappe.session.user else "Brief không chờ bạn duyệt.")
	if doc.trang_thai == TT_DUYET and sau_duyet(doc.loai, _bac()[2]) == TT_GD:
		from vagabond import duyet_hinh_chat
		doc.ly_do_tra = ""
		_luu(doc, "Duyệt bản %s, chuyển giám đốc duyệt" % doc.vong, TT_GD)
		# Khung chat không phát được video: giám đốc vẫn nhận thông báo app để mở brief xem.
		if doc.loai == L_VIDEO or not duyet_hinh_chat.dang_chay():
			_bao(doc, "gd", _nguoi_gd())
	else:
		_duyet_xong(doc, "Duyệt bản %s" % doc.vong, "Bản %s được duyệt" % doc.vong)
	return _cho_man(doc)


def _duyet_xong(doc, nhat_ky, tin_bao):
	"""Bước duyệt cuối, một nguồn cho nút Duyệt trên app và câu trả lời trong chat (duyet_hinh_chat). Người gọi đã kiểm quyền."""
	from vagabond import dat_in
	doc.ly_do_tra = ""
	doc.nguoi_duyet, doc.duyet_luc = frappe.session.user, _bay_gio()
	dat_in.sau_duyet_thiet_ke(doc)
	_luu(doc, nhat_ky, TT_XONG)
	_bao(doc, "xong", [doc.nguoi_lam, doc.nguoi_giao], "%s%s" % (tin_bao, ". Gửi nhà in xin báo giá rồi ghi vào brief" if doc.in_tt else ""))


@frappe.whitelist()
def huy(ma=None, ly_do=None):
	doc = _doc_khoa(ma)
	if doc.trang_thai == TT_HUY:
		_kiem(doc, "xem", "Brief này giao cho người khác nên không mở được.")
		return _cho_man(doc)
	_kiem(doc, "huy", "Brief đang %s nên không huỷ được." % doc.trang_thai.lower())
	ly_do = str(ly_do or "").strip()[:500]
	if not ly_do:
		frappe.throw("Ghi lý do huỷ để designer biết.")
	doc.ly_do_huy = ly_do
	_luu(doc, "Huỷ brief: %s" % ly_do, TT_HUY)
	_bao(doc, "huy", [doc.nguoi_lam], ly_do[:200])
	return _cho_man(doc)


@frappe.whitelist()
def tao_bai(ma=None):
	"""Brief mạng xã hội đã duyệt: tạo bài nháp trong Bài đăng mạng xã hội kèm ảnh gốc, chưa có ảnh gốc thì ảnh bản duyệt.
	Đã tạo rồi thì trả lại đúng bài đó."""
	from vagabond import bai_dang as bd
	doc = _doc_khoa(ma)
	_kiem(doc, "tao_bai", "Chỉ tạo bài từ brief mạng xã hội đã duyệt.")
	if doc.bai_dang and frappe.db.exists(bd.DT, doc.bai_dang):
		return _cho_man(doc)
	anh = anh_dang(doc.tep, doc.vong)
	bai = bd.tao(kieu=bd.KIEU_STORY if doc.co == "story" else bd.KIEU_BAI)["bai"]
	bai = bd.luu(bai["name"], bai["ban_luu"], {"y_chinh": doc.ten})["bai"]
	bo = du = 0
	for t in anh:
		# Brief giữ tới 30 ảnh gốc, bài đăng ít hơn: lấy đủ chỗ rồi báo số còn lại, không để cả thao tác hỏng (Codex #1366).
		if len(bai.get("anh") or []) >= bd.TOI_DA_ANH_BAI:
			du += 1
			continue
		goc = frappe.get_doc("File", {"file_url": t.file_url, "attached_to_doctype": DT, "attached_to_name": doc.name})
		# Ảnh bài đăng phải công khai để Facebook, Instagram đọc được; tệp gốc của brief vẫn riêng tư.
		f = frappe.get_doc({"doctype": "File", "file_name": t.ten_tep, "content": goc.get_content(), "is_private": 0,
			"attached_to_doctype": bd.DT, "attached_to_name": bai["name"]})
		f.insert(ignore_permissions=True)
		do = bd._do_anh(f.file_url)
		if not do or not do["rong"]:
			bo += 1
			continue
		bai = bd.them_anh(bai["name"], bai["ban_luu"], f.file_url)["bai"]
	doc.bai_dang = bai["name"]
	_luu(doc, "Tạo bài đăng %s" % bai["name"])
	return _cho_man(doc, bo_anh=bo, khong_anh=int(not anh), anh_goc=max(0, len(tep_goc(anh, doc.vong)) - du - bo), du_anh=du)


# ------------------------------------------------------------ Việc cần làm, nhắc hạn


def viec(nguoi, vai, chi_ma=None):
	"""Dòng Việc cần làm của đúng người này: brief chờ mình nhận, làm, sửa; bản chờ mình duyệt.
	chi_ma: chỉ xét các brief này (ca kiểm tích hợp)."""
	from vagabond import bai_dang as bd
	from vagabond import viec_tu_dong as vtd
	vai, hn, ra = set(vai or ()), _hom_nay(), []
	gd = bd.la_giam_doc(vai)
	loc = {} if chi_ma is None else {"name": ["in", list(chi_ma) or [""]]}
	cot = ["name", "ten", "loai", "trang_thai", "han", "vong", "nguoi_lam", "nguoi_giao"]

	def them(r, nhom, phu, tt):
		n = qua_han(r.trang_thai, r.han, hn)
		d = vtd.dong_viec("brief", r.name, nhom, "%s · %s" % (r.ten, phu), str(r.han or ""), bool(n))
		if not n:
			d["tt"] = tt
		ra.append(d)

	for r in frappe.get_all(DT, filters=dict(loc, nguoi_lam=nguoi, trang_thai=["in", TT_CUA_NGUOI_LAM]), fields=cot, order_by="han asc", limit_page_length=0):
		video = r.loai == L_VIDEO
		them(r, {TT_CHO_NHAN: "Brief quay video mới" if video else "Brief thiết kế mới", TT_LAM: "Brief quay video đang làm" if video else "Brief thiết kế đang làm",
			TT_SUA: "Video cần sửa" if video else "Bản thiết kế cần sửa"}[r.trang_thai],
			"%s giao" % _ten(r.nguoi_giao), {TT_CHO_NHAN: "cho_nhan", TT_LAM: "cho_lam", TT_SUA: "tra_lai"}[r.trang_thai])
	if vai & set(bd.QUYEN_DUYET):
		for r in frappe.get_all(DT, filters=dict(loc, trang_thai=TT_DUYET), fields=cot, order_by="han asc", limit_page_length=0):
			# Giám đốc chỉ thấy bản của brief chính mình giao; Marketing thấy mọi bản trừ bản mình làm.
			if (r.nguoi_giao == nguoi) if gd else (r.nguoi_lam != nguoi):
				them(r, "Video chờ duyệt" if r.loai == L_VIDEO else "Bản thiết kế chờ duyệt", "bản %s, %s làm" % (r.vong, _ten(r.nguoi_lam)), "cho_duyet")
	if gd:
		for r in frappe.get_all(DT, filters=dict(loc, trang_thai=TT_GD), fields=cot, order_by="han asc", limit_page_length=0):
			them(r, "Thiết kế chờ giám đốc duyệt", "%s, bản %s" % (r.loai, r.vong), "cho_duyet")
	from vagabond import dat_in
	dat_in.viec(nguoi, vai, them, cot, loc)
	return ra


def nhac_han(chi_ma=None):
	"""08:20 mỗi sáng, mỗi brief một lần một ngày, nhắc đúng người đang giữ theo nhac_gi. chi_ma: chỉ xét các brief này (ca kiểm tích hợp)."""
	hn = _hom_nay()
	loc = {"trang_thai": ["in", TT_MO]}
	if chi_ma is not None:
		loc["name"] = ["in", list(chi_ma) or [""]]
	so = 0
	for r in frappe.get_all(DT, filters=loc, fields=["name", "ten", "loai", "trang_thai", "han", "kenh", "nguoi_lam", "nguoi_giao", "ban_luu"], order_by="han asc", limit_page_length=0):
		viec = nhac_gi(r.trang_thai, r.han, hn)
		if not viec:
			continue
		ai = [r.nguoi_lam] if r.trang_thai in TT_CUA_NGUOI_LAM else (_nguoi_duyet(r) if r.trang_thai == TT_DUYET else _nguoi_gd())
		_bao(r, viec[0], ai, viec[1], khoa="brief_nhac:%s:%s" % (r.name, hn))
		so += 1
	return so
