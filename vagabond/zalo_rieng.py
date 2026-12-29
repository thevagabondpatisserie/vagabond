# -*- coding: utf-8 -*-
"""v870: tin việc nội bộ gửi Zalo RIÊNG từng người (anh Việt chọn 16/12/2026, hướng A + B).

Vì sao
------
Anh Việt 16/12/2026: "Phần tin nhắc qua zalo anh phải tự thao tác nhiều quá (tạo bot,
add bot,...)". Gốc của việc lặp: mỗi bot Zalo chỉ vào được khoảng hai nhóm (kenh_zalo,
mục NHIỀU BOT v606) và Zalo không có API tạo bot hay tự vào nhóm. Bot nhắn riêng một
người thì không vướng giới hạn nhóm, nên một bot đủ cho cả tiệm.

Cách chạy
---------
- Nhân viên mở "Nhận tin việc qua Zalo" trong app, lấy mã 4 số, nhắn mã đó cho bot
  (chat riêng). Điểm nhận của bot (kenh_zalo.nhan) thấy mã thì nối mã chat riêng đó với
  tài khoản đã lấy mã. Mã sống 30 phút, dùng một lần, chỉ nối đúng tài khoản đã lấy.
- Mỗi người đã nối là một "nơi nhận" giống một nhóm: kenh_zalo._cac_nhom() trả thêm một
  dòng cho người đó, ô Tin nhận là mọi loại tin gom (tin_gop) của bộ phận người đó, trừ
  loại người đó tắt. Vì vậy toàn bộ đường gửi cũ (sổ tin, chống trùng, giờ im, gom giờ,
  hỏi lại việc còn mở, gửi bù) áp nguyên cho tin riêng, không viết đường gửi thứ hai.
- Bộ phận lấy từ ô Phòng ban trên tài khoản (cùng nguồn với chuông app, chuong.py).
- Zalo từ chối gửi cho một người (người đó chặn bot, xoá chat) thì máy bắn thông báo đẩy
  của app (thong_bao.gui) cho người đó với cùng tiêu đề: hướng B, chuông app dự phòng.
- Các nhóm Zalo đang có KHÔNG đổi. Người nối riêng mà vẫn ở nhóm thì nhận cả hai tới khi
  quản trị tắt nhóm.

Không gửi gì khi chưa ai nối: bản này chỉ thêm cửa nối, không tự bật cho ai.

v903: nối bằng LINK, không chép mã (anh Việt 17/12/2026: "có cách nào kết nối luôn trong app
được không nhỉ, đừng bắt copy rồi nhắn vào zalo"). Zalo không cho app mở sẵn khung chat bot
hay điền sẵn tin, và bot chỉ nhắn được người đã nhắn nó trước, nên nhân viên vẫn nhắn bot một
lần. Tin chat riêng KHÔNG phải mã, từ một Zalo chưa nối, thì bot gửi lại một link một lần
(sống 30 phút). Bấm link mở màn Nhận tin việc qua Zalo trong app (đăng nhập nếu cần), màn hỏi
"Nối Zalo <tên Zalo> với tài khoản của bạn?", bấm Nối Zalo này là xong. Link chỉ mang mã chat
của Zalo đã nhắn; tài khoản là người đang đăng nhập bấm nối. Cách gửi mã 4 số vẫn giữ.
"""

import json
import random
import re
import secrets

# ------------------------------------------------------------------ THUẦN

DT = "Vagabond Zalo Rieng"
MA_SONG_GIAY = 30 * 60
GIO_IM = ("22:00", "06:00")
TIEN_TO_NHOM = "Riêng: "
# v930: ô Tin nhận của người đã nối mà bộ phận không nhận loại nào; không trùng mã tin nào.
KHONG_NHAN_BO_PHAN = "chi_tin_dich_danh"
KHOA_LINK = "vgb_zalo_rieng_link"
DOI_CHU = "Zalo này đã nối cho người khác, tin của người cũ không gửi."

# Phòng ban (tên trên site, đã bỏ đuôi " - TV") -> bộ phận tin (kenh_zalo.BO_PHAN) người
# đó nhận RIÊNG. Khác chuong.BO_PHAN_TIN (để XEM lại trong app, giám đốc xem hết): ở đây là
# tin bắn vào điện thoại, nên mỗi người chỉ nhận đúng việc của bộ phận mình.
BO_PHAN_NHAN = {
	"Bếp Baker": ("Bếp",),
	"Bếp Pastry": ("Bếp",),
	"Sonneto Lab": ("Bếp",),
	"Kế toán": ("Hoá đơn, kế toán",),
	"Thu mua": ("Thu mua",),
	"Kho": ("Kho",),
	"Sales": ("Bán hàng, cửa hàng",),
	"Thu ngân": ("Bán hàng, cửa hàng",),
	"Pha chế": ("Bán hàng, cửa hàng",),
	"Marketing": ("Marketing",),
	"Vận hành": ("Bán hàng, cửa hàng", "Kho"),
	"Nhân sự": ("Nhân sự",),
	# v913 (anh Việt 18/12/2026, ảnh "Tài khoản chưa gắn bộ phận"): ba bộ phận trên site chưa có trong bảng
	# nên người đã gắn vẫn bị báo chưa gắn. Bảo vệ, Tạp vụ chưa có loại tin riêng, màn nói rõ.
	"Giám đốc": ("Ban giám đốc",),
	"Phục vụ": ("Bán hàng, cửa hàng",),
	"Giao hàng": ("Bán hàng, cửa hàng",),
	"Ban Giám đốc": ("Ban giám đốc",),
	"Ban giám đốc": ("Ban giám đốc",),
}

# v903: link nối gửi trong chat riêng. Mã link chỉ gồm chữ, số, gạch (token_urlsafe).
DUONG_MAN = "/nhan-tin-viec-qua-zalo"
MAU_LINK = re.compile(r"^[A-Za-z0-9_-]{16,64}$")
LINK_SONG_GIAY = 30 * 60
# Một Zalo chưa nối nhắn liền nhiều tin thì chỉ gửi link một lần trong khoảng này.
GUI_LINK_CACH_GIAY = 2 * 60

# "VGB 4821", "vgb4821", "4821": chỉ nhận đúng 4 chữ số, có hay không chữ VGB phía trước.
MAU_MA = re.compile(r"^\s*(?:vgb\s*[-:]?\s*)?(\d{4})\s*$", re.I)


def ten_phong_ban(pb):
	"""THUẦN: "Bếp Baker - TV" -> "Bếp Baker"."""
	t = str(pb or "").strip()
	return t[:-5].strip() if t.endswith(" - TV") else t


def bo_phan_nhan(phong_ban):
	"""THUẦN: các bộ phận tin người này nhận riêng; () nếu phòng ban chưa khai."""
	return tuple(BO_PHAN_NHAN.get(ten_phong_ban(phong_ban)) or ())


def tach_ds(s):
	return [x.strip() for x in str(s or "").replace(";", ",").split(",") if x.strip()]


def loai_cua_bo_phan(bo_phan, tin_gop):
	"""THUẦN: các mã gom (tin_gop.dung_danh_muc) thuộc những bộ phận này, đúng thứ tự danh mục."""
	bp = set(bo_phan or ())
	return [g for g, v in (tin_gop or {}).items() if v and v[0] in bp]


def ma_nhan(bo_phan, tin_gop, tat):
	"""THUẦN: mã gom người này nhận: mọi loại của bộ phận, trừ loại đã tắt."""
	bo = set(tach_ds(tat))
	return [g for g in loai_cua_bo_phan(bo_phan, tin_gop) if g not in bo]


def dong_noi_nhan(r, tin_gop):
	"""THUẦN: một người đã nối -> một dòng cùng dạng dòng nhóm Zalo (Vagabond Kenh Zalo),
	để chon_nhom, giờ im, gom giờ, gửi bù dùng chung đường cũ. Không có mã chat, hoặc tắt hết
	mọi loại, thì None (chon_nhom coi ô Tin nhận trống là "nhận tất", nên không được trả dòng trống)."""
	ma = ma_nhan(bo_phan_nhan(r.get("phong_ban")), tin_gop, r.get("tat_ma"))
	chat = str(r.get("chat_id") or "").strip()
	if not chat:
		return None
	# v930 (nguoi_giu.py): tin gửi ĐÍCH DANH người giữ việc tới được mọi người đã nối, kể cả
	# khác bộ phận của tin (hồ sơ trả về người lập bên Thu mua) hay chưa gắn bộ phận; chỉ trừ
	# loại người đó đã tắt. Đọc ở nguoi_giu.chon và kenh_zalo.rieng_con_nhan.
	tat = set(tach_ds(r.get("tat_ma")))
	ca_nhan = [g for g in (tin_gop or {}) if g not in tat]
	if not ma and not ca_nhan:
		return None
	# Không nhận loại nào theo bộ phận thì ô Tin nhận mang KHONG_NHAN_BO_PHAN (không khớp mã
	# tin nào): chon_nhom coi ô trống là "nhận tất", nên không được để trống.
	return {"ten_nhom": TIEN_TO_NHOM + str(r.get("ten") or r.get("user") or ""), "chat_id": chat,
		"bat": 1, "tin_nhan": ", ".join(ma) or KHONG_NHAN_BO_PHAN, "loai_tin": "", "chu_de": "",
		"im_tu": GIO_IM[0], "im_den": GIO_IM[1], "bot": str(r.get("bot") or "1"), "user": r.get("user"),
		"rieng": 1, "tin_ca_nhan": ca_nhan}


def doc_ma(cap_nhat):
	"""THUẦN: (mã chat, mã 4 số) nếu cập nhật của bot là tin CHAT RIÊNG chỉ gồm mã nối;
	không thì (mã chat, None). Tin nhóm không bao giờ nối được người."""
	msg = (cap_nhat or {}).get("message") or ((cap_nhat or {}).get("result") or {}).get("message") or {}
	chat = msg.get("chat") or {}
	cid = str(chat.get("id") or "").strip()
	loai = str(chat.get("chat_type") or chat.get("type") or "").upper()
	if not cid or loai != "PRIVATE":
		return cid, None
	m = MAU_MA.match(str(msg.get("text") or ""))
	return cid, (m.group(1) if m else None)


def sinh_ma(dang_dung, rnd=None):
	"""THUẦN: mã 4 số chưa nằm trong `dang_dung`; None nếu hết chỗ."""
	rnd = rnd or random.SystemRandom()
	for _ in range(60):
		m = "%04d" % rnd.randrange(1000, 10000)
		if m not in dang_dung:
			return m
	return None


def soan_da_noi(ten, bo_phan):
	"""THUẦN: tin bot trả lời sau khi nối xong."""
	bp = ", ".join(bo_phan) if bo_phan else "bộ phận của bạn"
	return ("✅ Đã nối Zalo với tài khoản %s trên hệ thống Vagabond.\n"
		"Từ giờ việc cần làm của %s gửi riêng vào đây. Tin trong 22:00 tới 06:00 gộp lại gửi buổi sáng, "
		"cảnh báo khẩn vẫn gửi ngay.\nMuốn ngừng: app > Cài đặt > Nhận tin việc qua Zalo." % (ten, bp))


def soan_link_noi(link):
	"""THUẦN (v903): tin bot gửi cho Zalo chưa nối vừa nhắn bot."""
	return ("Chào bạn. Bấm link dưới để nối Zalo này với tài khoản của bạn trên app Vagabond, "
		"rồi bấm Nối Zalo này:\n%s\nLink dùng một lần trong 30 phút. Chưa đăng nhập thì đăng nhập "
		"app một lần, màn nối tự mở tiếp." % link)


def link_noi(goc, ma_link):
	"""THUẦN (v903): đường mở màn nối trong app."""
	return str(goc or "").rstrip("/") + DUONG_MAN + "?noi=" + ma_link


def ma_link_hop_le(v):
	"""THUẦN (v903): mã link lấy từ địa chỉ, chỉ nhận đúng dạng máy sinh."""
	v = str(v or "").strip()
	return v if MAU_LINK.match(v) else ""


def soan_ma_sai():
	return ("Mã này không đúng hoặc đã quá 30 phút. Vào app > Cài đặt > Nhận tin việc qua Zalo "
		"để lấy mã mới rồi gửi lại.")


def tong_hop(ds):
	"""THUẦN: đếm theo trạng thái và bộ phận cho màn Ai đã nhận tin Zalo.

	ds: [{"tt": "noi"|"chua"|"loi", "bo_phan": [..]}]. Trả {"tt": {...}, "bp": {...}}."""
	tt, bp = {"tat_ca": 0, "noi": 0, "chua": 0, "loi": 0}, {}
	for r in ds or []:
		tt["tat_ca"] += 1
		tt[r.get("tt") or "chua"] = tt.get(r.get("tt") or "chua", 0) + 1
		for b in (r.get("bo_phan") or ["Chưa gắn bộ phận"]):
			bp[b] = bp.get(b, 0) + 1
	return {"tt": tt, "bp": bp}


def trang_thai_nguoi(noi, loi_cuoi):
	"""THUẦN: "noi" đã nối và gửi được, "loi" đã nối mà lần gửi cuối Zalo từ chối, "chua"."""
	if not noi:
		return "chua"
	return "loi" if str(loi_cuoi or "").strip() else "noi"


# ------------------------------------------------------------- CHẠM HỆ
import frappe  # noqa: E402
from frappe.utils import now_datetime  # noqa: E402


def _danh_muc():
	from vagabond import kenh_zalo
	return kenh_zalo.TIN_GOP


def _phong_ban(user):
	from vagabond import nguoi_dung
	return nguoi_dung._bo_phan_cua(user)


def _co_bang():
	try:
		return bool(frappe.db.table_exists(DT))
	except Exception:
		return False


def noi_nhan():
	"""Các dòng nơi nhận của người đã nối, tài khoản còn bật. Gọi từ kenh_zalo._cac_nhom().
	Bảng chưa có (site chưa migrate) thì rỗng, nhóm vẫn chạy như cũ."""
	if not _co_bang():
		return []
	rows = frappe.db.sql("""select z.user, z.chat_id, z.bot, z.tat_ma, u.full_name as ten, %s as phong_ban
		from `tab%s` z join `tabUser` u on u.name = z.user
		where z.bat = 1 and u.enabled = 1 and ifnull(z.chat_id, '') != ''""" % (_cot_phong_ban("u."), DT), as_dict=True)
	tg = _danh_muc()
	return [d for d in (dong_noi_nhan(r, tg) for r in rows) if d]


def _cot_phong_ban(tien_to=""):
	"""Biểu thức SQL đọc phòng ban như nguoi_dung._bo_phan_cua (custom_phong_ban rồi
	custom_bo_phan). Hai ô là Custom Field tạo trên site, bench cài mới chưa có: thiếu ô
	nào thì bỏ ô đó, thiếu cả hai thì chuỗi rỗng."""
	try:
		m = frappe.get_meta("User")
		co = [f for f in ("custom_phong_ban", "custom_bo_phan") if m.has_field(f)]
	except Exception:
		co = []
	if not co:
		return "''"
	if len(co) == 1:
		return "ifnull(%s%s, '')" % (tien_to, co[0])
	return "coalesce(nullif(%s%s, ''), %s%s, '')" % (tien_to, co[0], tien_to, co[1])


def _ban_ghi(user):
	return frappe.db.get_value(DT, {"user": user}, ["name", "chat_id", "bot", "tat_ma", "bat", "luc_noi", "loi_cuoi"],
		as_dict=True) if _co_bang() else None


def _link_bot():
	try:
		return frappe.defaults.get_global_default(KHOA_LINK) or ""
	except Exception:
		return ""


def _khoa_link(ma_link):
	return "vgb_zr_link:%s" % ma_link


def _khoa_da_gui_link(chat_id):
	return "vgb_zr_dagui:%s" % chat_id


def _gianh(c, khoa):
	"""Lấy MỘT LẦN một khoá bộ nhớ đệm: hai lượt bấm cùng lúc thì chỉ một lượt được True
	(xoá trên Redis trả số khoá đã xoá). Bản giả không có delete thì đọc rồi xoá."""
	try:
		return bool(c.delete(c.make_key(khoa)))
	except AttributeError:
		co = c.get_value(khoa) is not None
		c.delete_value(khoa)
		return co


def _khoa_ma(ma):
	return "vgb_zr_ma:%s" % ma


def _khoa_nguoi(user):
	return "vgb_zr_nguoi:%s" % user


def _chi_dang_nhap():
	if frappe.session.user in ("Guest", "", None):
		frappe.throw("Cần đăng nhập.", frappe.PermissionError)


def _xem_danh_sach():
	if not _duoc_xem_danh_sach():
		frappe.throw("Chỉ quản lý và quản trị hệ thống xem được danh sách này.", frappe.PermissionError)


@frappe.whitelist()
def cua_toi():
	"""Màn Nhận tin việc qua Zalo của chính người đang mở."""
	_chi_dang_nhap()
	u = frappe.session.user
	pb = _phong_ban(u)
	bp = bo_phan_nhan(pb)
	r = _ban_ghi(u) or {}
	tg = _danh_muc()
	tat = set(tach_ds(r.get("tat_ma")))
	loai = [{"ma": g, "ten": tg[g][1], "nhom": tg[g][3], "nhan": 0 if g in tat else 1}
		for g in loai_cua_bo_phan(bp, tg)]
	noi = bool(r.get("chat_id")) and bool(r.get("bat"))
	return {"san_sang": 1 if _co_bang() else 0, "phong_ban": ten_phong_ban(pb), "bo_phan": list(bp),
		"da_noi": 1 if noi else 0, "luc_noi": str(r.get("luc_noi") or "")[:16], "loi_cuoi": r.get("loi_cuoi") or "",
		"loai": loai, "gio_im": list(GIO_IM), "link_bot": _link_bot(),
		"ma": frappe.cache().get_value(_khoa_nguoi(u)) or ""}


@frappe.whitelist(methods=["POST"])
def lay_ma():
	"""Cấp mã nối 4 số cho người đang mở, sống 30 phút. Lấy lại trong 30 phút thì trả mã cũ."""
	_chi_dang_nhap()
	if not _co_bang():
		frappe.throw("Hệ thống chưa cập nhật xong phần nhận tin Zalo riêng. Thử lại sau ít phút.")
	u = frappe.session.user
	c = frappe.cache()
	cu = c.get_value(_khoa_nguoi(u))
	if cu and c.get_value(_khoa_ma(cu)) == u:
		return {"ma": cu, "link_bot": _link_bot()}
	ma = None
	for _ in range(20):
		m = sinh_ma(set())
		if m and not c.get_value(_khoa_ma(m)):
			ma = m
			break
	if not ma:
		frappe.throw("Chưa cấp được mã, bấm lại sau vài giây.")
	c.set_value(_khoa_ma(ma), u, expires_in_sec=MA_SONG_GIAY)
	c.set_value(_khoa_nguoi(u), ma, expires_in_sec=MA_SONG_GIAY)
	return {"ma": ma, "link_bot": _link_bot()}


def noi_bang_ma(chat_id, ma, bot):
	"""Gọi từ kenh_zalo.nhan khi có tin chat riêng là mã 4 số. Trả (user, tên) nếu nối được,
	(None, None) nếu mã sai hoặc hết hạn. Mã dùng một lần. Một mã chat chỉ thuộc một người:
	nối cho người mới thì bỏ nối của người cũ (máy dùng chung một Zalo)."""
	c = frappe.cache()
	u = c.get_value(_khoa_ma(ma))
	if not u or not _co_bang():
		return None, None
	c.delete_value(_khoa_ma(ma))
	c.delete_value(_khoa_nguoi(u))
	return _noi_chat(u, chat_id, bot)


def _noi_chat(u, chat_id, bot):
	"""Nối mã chat riêng với tài khoản u (dùng chung cho nối bằng mã và nối bằng link)."""
	chat_id = str(chat_id).strip()
	for ten in frappe.get_all(DT, filters={"chat_id": chat_id, "user": ["!=", u]}, pluck="name"):
		frappe.db.set_value(DT, ten, {"chat_id": "", "bat": 0})
	gt = {"chat_id": chat_id, "bot": str(bot or "1"), "bat": 1, "luc_noi": now_datetime(), "loi_cuoi": ""}
	ten = frappe.db.get_value(DT, {"user": u}, "name")
	dang = frappe.db.get_value(DT, ten, ["chat_id", "bat"], as_dict=True) if ten else None
	if not (dang and str(dang.get("chat_id") or "").strip() == chat_id and dang.get("bat")):
		# Codex #822 P1: mã chat này vừa đổi chủ (người khác nối trước đó, hay ai đó đã Ngừng
		# nhận rồi để lại tin đang xếp hàng): tin chưa gửi của mã chat này là của người cũ,
		# bỏ hết, không để rơi vào Zalo người mới. Cùng người nối lại đúng Zalo đang nhận thì giữ.
		bo_tin_cho(chat_id)
	if dang and str(dang.get("chat_id") or "").strip() not in ("", chat_id):
		# Người này chuyển sang Zalo khác: tin còn xếp ở Zalo cũ không gửi nữa.
		bo_tin_cho(str(dang.get("chat_id")).strip())
	if ten:
		frappe.db.set_value(DT, ten, gt)
	else:
		try:
			frappe.get_doc(dict(gt, doctype=DT, user=u)).insert(ignore_permissions=True)
		except frappe.DuplicateEntryError:
			# Zalo gửi lại cùng tin (hay hai tin sát nhau): lượt kia vừa tạo dòng của người này.
			frappe.db.set_value(DT, frappe.db.get_value(DT, {"user": u}, "name"), gt)
	return u, frappe.db.get_value("User", u, "full_name") or u


def can_gui_link(chat_id):
	"""v903: gọi từ kenh_zalo.nhan khi chat riêng nhắn bot một tin KHÔNG phải mã. True nếu nên
	gửi link nối: bảng đã có, Zalo này chưa nối cho ai, và chưa gửi link trong 2 phút qua.
	Ghi dấu đã gửi ngay tại đây (trước khi xếp việc) để hai tin sát nhau chỉ ra một link."""
	chat_id = str(chat_id or "").strip()
	if not chat_id or not _co_bang():
		return False
	if frappe.db.get_value(DT, {"chat_id": chat_id, "bat": 1}, "name"):
		return False
	c = frappe.cache()
	if c.get_value(_khoa_da_gui_link(chat_id)):
		return False
	c.set_value(_khoa_da_gui_link(chat_id), 1, expires_in_sec=GUI_LINK_CACH_GIAY)
	return True


def gui_link(chat_id, bot=None, ten_zalo=""):
	"""Worker (v903): tạo mã link một lần cho Zalo vừa nhắn và gửi link vào chat riêng đó."""
	from vagabond import kenh_zalo, lien_ket_app
	ma_link = secrets.token_urlsafe(18)
	frappe.cache().set_value(_khoa_link(ma_link), {"chat_id": str(chat_id).strip(), "bot": str(bot or "1"),
		"ten": str(ten_zalo or "")[:80]}, expires_in_sec=LINK_SONG_GIAY)
	# Codex #854: gửi bằng ĐÚNG bot vừa nhận tin (chat chưa nối, có thể đã rời danh sách 20 chat).
	tt, loi = kenh_zalo._gui_zalo(chat_id, soan_link_noi(link_noi(lien_ket_app.goc_app(), ma_link)), bot=bot)
	if tt != "Đã gửi":
		frappe.log_error("Chưa gửi được link nối Zalo riêng %s: %s" % (kenh_zalo.ma_ngan(chat_id), loi),
			"zalo_rieng: gui link")


def _doc_link(noi):
	v = ma_link_hop_le(noi)
	d = frappe.cache().get_value(_khoa_link(v)) if v else None
	return v, (d if isinstance(d, dict) and d.get("chat_id") else None)


@frappe.whitelist()
def xem_link(noi=None):
	"""v903: màn nối hỏi lại trước khi nối: link còn dùng được không, Zalo tên gì. Không nối."""
	_chi_dang_nhap()
	_v, d = _doc_link(noi)
	if not d:
		return {"hop_le": 0}
	u = frappe.session.user
	return {"hop_le": 1, "ten_zalo": d.get("ten") or "", "ten_ban": frappe.db.get_value("User", u, "full_name") or u}


@frappe.whitelist(methods=["POST"])
def noi_bang_link(noi=None):
	"""v903: người đang đăng nhập bấm Nối Zalo này trên màn mở từ link bot gửi. Link dùng một
	lần: hai lượt bấm cùng lúc (hay hai người cùng mở) thì chỉ một lượt nối."""
	_chi_dang_nhap()
	if not _co_bang():
		frappe.throw("Hệ thống chưa cập nhật xong phần nhận tin Zalo riêng. Thử lại sau ít phút.")
	v, d = _doc_link(noi)
	if not d or not _gianh(frappe.cache(), _khoa_link(v)):
		frappe.throw("Link này đã dùng hoặc đã quá 30 phút. Nhắn bot một chữ bất kỳ để nhận link mới.")
	u = frappe.session.user
	c = frappe.cache()
	cu = c.get_value(_khoa_nguoi(u))
	if cu:
		# Mã 4 số còn treo của người này không dùng được nữa.
		c.delete_value(_khoa_ma(cu))
		c.delete_value(_khoa_nguoi(u))
	_noi_chat(u, d["chat_id"], d.get("bot"))
	try:
		frappe.enqueue("vagabond.zalo_rieng.tra_loi", queue="short", chat_id=d["chat_id"], user=u, bot=d.get("bot"))
	except Exception:
		frappe.log_error("Chưa xếp được tin báo đã nối Zalo riêng.", "zalo_rieng: noi link")
	return cua_toi()


def bo_tin_cho(chat_id):
	"""Bỏ mọi dòng tin CHƯA gửi (Chờ gửi, Hoãn giờ im, Hoãn gom) của một mã chat."""
	from vagabond import kenh_zalo
	frappe.db.sql("""update `tabVagabond Tin Kenh` set trang_thai=%s, loi=%s, luc_gui=%s
		where chat_id=%s and trang_thai in (%s, 'Hoãn giờ im', %s)""",
		(kenh_zalo.BO_QUA, DOI_CHU, now_datetime(), str(chat_id), kenh_zalo.CHO_GUI, kenh_zalo.HOAN_GOM))


def tra_loi(chat_id, user, bot=None):
	"""Worker: bot trả lời trong chat riêng sau khi có người gửi mã hay bấm nối bằng link.
	bot: bot vừa nhận tin (Codex #854), để mã sai từ Zalo chưa nối vẫn trả lời đúng bot."""
	from vagabond import kenh_zalo
	if user:
		tin = soan_da_noi(frappe.db.get_value("User", user, "full_name") or user, list(bo_phan_nhan(_phong_ban(user))))
	else:
		tin = soan_ma_sai()
	tt, loi = kenh_zalo._gui_zalo(chat_id, tin, bot=bot)
	if tt != "Đã gửi":
		frappe.log_error("Chưa trả lời được chat riêng Zalo %s: %s" % (kenh_zalo.ma_ngan(chat_id), loi),
			"zalo_rieng: tra loi")


@frappe.whitelist(methods=["POST"])
def luu(tat_ma=None):
	"""Người đang mở tắt hay bật từng loại tin của mình. tat_ma: chuỗi mã gom cách dấu phẩy."""
	_chi_dang_nhap()
	r = _ban_ghi(frappe.session.user)
	if not r:
		frappe.throw("Bạn chưa nối Zalo.")
	hop_le = set(_danh_muc())
	tat = [m for m in tach_ds(tat_ma) if m in hop_le]
	frappe.db.set_value(DT, r["name"], "tat_ma", ", ".join(tat))
	return {"ok": 1}


@frappe.whitelist(methods=["POST"])
def ngung():
	"""Người đang mở ngừng nhận tin Zalo riêng. Giữ bản ghi (ai, lúc nào), chỉ bỏ mã chat."""
	_chi_dang_nhap()
	r = _ban_ghi(frappe.session.user)
	if r:
		frappe.db.set_value(DT, r["name"], {"bat": 0, "chat_id": ""})
		if str(r.get("chat_id") or "").strip():
			# Codex #822 P1 (cùng loại): tin đang xếp tới Zalo này không gửi nữa.
			bo_tin_cho(str(r.get("chat_id")).strip())
	return {"ok": 1}


@frappe.whitelist(methods=["POST"])
def gui_thu():
	"""Gửi một tin thử vào Zalo riêng của CHÍNH người đang bấm."""
	from vagabond import kenh_zalo
	_chi_dang_nhap()
	r = _ban_ghi(frappe.session.user)
	if not r or not r.get("chat_id") or not r.get("bat"):
		frappe.throw("Bạn chưa nối Zalo.")
	tt, loi = kenh_zalo._gui_zalo(r["chat_id"], "✅ Tin thử từ hệ thống Vagabond. Bạn đã nhận được thì không cần làm gì.")
	frappe.db.set_value(DT, r["name"], "loi_cuoi", "" if tt == "Đã gửi" else (loi or tt)[:300])
	return {"ok": 1 if tt == "Đã gửi" else 0, "loi": "" if tt == "Đã gửi" else loi}


@frappe.whitelist()
def danh_sach():
	"""Cửa đọc CDZRDS; quyền thao tác và các lối dùng chung giữ vai cũ."""
	from vagabond.quyen_vao import kiem_doc_o, dang_ap
	ma_o = 'CDZRDS'
	kiem_doc_o(ma_o, lambda: _xem_danh_sach())
	if dang_ap(ma_o) and not _duoc_xem_danh_sach():
		from vagabond.ncc import _cong_ty_doc
		nv = frappe.get_all("Employee", filters={"company": _cong_ty_doc(), "status": "Active"},
		    fields=["employee_name", "user_id"], limit_page_length=0)
		users = [r["user_id"] for r in nv if r.get("user_id")]
		noi = {r["user"]: r.get("bat") for r in frappe.get_all(DT, filters={"user": ["in", users]}, fields=["user", "bat"], limit_page_length=0)} if users and _co_bang() else {}
		return {"chi_doc": 1, "dong": [{"ten": r.get("employee_name") or "Nhân viên", "tt": "Đang nhận tin" if noi.get(r["user_id"]) else "Chưa bật nhận tin"}
		    for r in nv if r.get("user_id")],
		    "an": "liên hệ, mã Zalo và nhật ký. Chỉ quản lý và quản trị xem được."}
	return _doc_danh_sach()


def _doc_danh_sach():
	"""Màn Ai đã nhận tin Zalo: mọi tài khoản nhân viên đang bật, kèm trạng thái nối."""
	_xem_danh_sach()
	noi = {r.user: r for r in frappe.get_all(DT, fields=["user", "chat_id", "bat", "luc_noi", "loi_cuoi"])} \
		if _co_bang() else {}
	nguoi = frappe.db.sql("""select name, full_name, %s as phong_ban from `tabUser`
		where enabled = 1 and user_type = 'System User' and name not in ('Administrator', 'Guest')
		order by full_name""" % _cot_phong_ban(), as_dict=True)
	ds = []
	for u in nguoi:
		z = noi.get(u.name) or {}
		da = bool(z.get("chat_id")) and bool(z.get("bat"))
		ds.append({"user": u.name, "ten": u.full_name or u.name, "phong_ban": ten_phong_ban(u.phong_ban),
			"bo_phan": list(bo_phan_nhan(u.phong_ban)), "tt": trang_thai_nguoi(da, z.get("loi_cuoi")),
			"luc_noi": str(z.get("luc_noi") or "")[:16] if da else "", "loi": z.get("loi_cuoi") or "" if da else ""})
	sua = "System Manager" in frappe.get_roles()
	from frappe.utils import today
	return {"ds": ds, "dem": tong_hop(ds), "link_bot": _link_bot(), "sua_link": 1 if sua else 0, "hom_nay": today()}


@frappe.whitelist(methods=["POST"])
def luu_link(link=None):
	"""Quản trị dán đường mở chat với bot (lấy ở trang quản lý bot Zalo), một lần cho cả tiệm."""
	if "System Manager" not in frappe.get_roles():
		frappe.throw("Chỉ quản trị hệ thống sửa được.", frappe.PermissionError)
	v = str(link or "").strip()
	if v and not re.match(r"^https://(?:[\w-]+\.)*zalo\.me/\S+$", v):
		frappe.throw("Đường mở bot phải bắt đầu bằng https:// và thuộc zalo.me.")
	frappe.defaults.set_global_default(KHOA_LINK, v)
	return {"ok": 1, "link_bot": v}


@frappe.whitelist(methods=["POST"])
def nhac_chua_noi():
	"""Bắn thông báo trong app cho người chưa nối: mở thẳng màn Nhận tin việc qua Zalo."""
	from vagabond import thong_bao
	_xem_danh_sach()
	d = _doc_danh_sach()
	n = 0
	for r in d["ds"]:
		if r["tt"] == "chua" and r["bo_phan"]:
			n += (thong_bao.gui(r["user"], "Nối Zalo để nhận việc", "Mở app, bấm Nhận tin việc qua Zalo, nhắn bot một chữ rồi bấm link bot gửi lại.",
				"/nhan-tin-viec-qua-zalo", "zalo-rieng-moi") or {}).get("gui", 0)
	return {"gui": n}


def bao_du_phong(user, noi_dung, loi):
	"""Hướng B: Zalo từ chối gửi tin riêng cho một người thì bắn thông báo đẩy của app
	với tiêu đề và đường mở của tin, và ghi lỗi lên bản ghi để màn danh sách báo đỏ."""
	from vagabond import chuong, thong_bao
	try:
		tieu_de, than, link = chuong.tach_tin(noi_dung)
		thong_bao.gui(user, tieu_de[:80] or "Việc mới", (than or "Mở app để xem.")[:160], link or "/bep", None)
		ten = frappe.db.get_value(DT, {"user": user}, "name")
		if ten:
			frappe.db.set_value(DT, ten, "loi_cuoi", str(loi or "Zalo từ chối")[:300])
	except Exception:
		frappe.log_error(frappe.get_traceback(), "zalo_rieng: du phong loi")


def da_gui_duoc(user):
	"""Gửi riêng thành công thì xoá dấu lỗi cũ (người đó đã bỏ chặn bot)."""
	try:
		ten = frappe.db.get_value(DT, {"user": user, "loi_cuoi": ["!=", ""]}, "name")
		if ten:
			frappe.db.set_value(DT, ten, "loi_cuoi", "")
	except Exception:
		pass


def ghi_json(x):
	return json.dumps(x, ensure_ascii=False)


def _duoc_xem_danh_sach():
	return bool(set(frappe.get_roles()) & {"System Manager", "Giám đốc", "AP Giám đốc", "Quản lý cửa hàng", "Quản lý người dùng"})
