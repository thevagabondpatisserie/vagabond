# -*- coding: utf-8 -*-
"""v1005 (ảnh anh Việt gửi 24/12/2026): bot Zalo nội bộ vượt hạn mức tin của tháng.

Zalo trả mã 429 "vượt quá hạn mức tin nhắn hàng tháng của Bot" (docs.zaloplatforms.com/docs/BOT/
error_code). Trước bản này tin nhóm ghi Lỗi rồi thôi: không gửi lại, không hiện ở chuông trong app,
nên bộ phận mất tin mà không ai biết. Từ bản này:

- Tin nhóm bị từ chối vì hết hạn mức: bắn thông báo đẩy của app cho đúng người thuộc bộ phận của
  tin (zalo_rieng.BO_PHAN_NHAN), và chuông trong app hiện tin đó (chuong._doc_tin).
- Bot vừa hết hạn mức: báo giám đốc và quản trị một lần mỗi tháng cho mỗi bot.
- Gần chạm trần (80%, 95%): báo trước, kèm loại tin gửi nhiều nhất.

Vẫn gọi Zalo cho từng tin như cũ: tài liệu không nói ngày nào hạn mức tính lại, nên thử tiếp thì
qua tháng mới bot tự chạy lại mà không ai phải bật.
"""

import hashlib

import frappe
from frappe.utils import now_datetime

# Tài liệu chính thức không ghi con số; 3.000 tin mỗi tháng là số của gói Basic miễn phí theo các bài
# viết ngoài (10 tới 12/2026). Chỉ dùng để báo trước. Lúc hết thật thì theo mã 429, không theo số này.
HAN_MUC_THANG = 3000
MUC_BAO = (95, 80)
LOI_HET = "Zalo báo lỗi 429:"
KHOA_BAO = "vgb_bot_zalo_han_muc"
VAI_BAO = ("AP Giám đốc", "System Manager")
MAN_CHUONG = "/chuong-thong-bao"


# ------------------------------------------------------------------ THUẦN

def la_het(tt, loi):
	"""THUẦN: kết quả gửi này là hết hạn mức tháng của bot (câu lỗi do kenh_zalo.doc_ket_qua soạn)."""
	return tt == "Lỗi" and str(loi or "").startswith(LOI_HET)


def dem_tin(dong, bot_cua):
	"""THUẦN: {bot: {"tong": n, "loai": {mã tin: n}}} từ các dòng sổ tin đã gửi trong tháng.

	dong: [{"chat_id","trang_thai","ma_lo","ma_tin"}]. Tin gộp: nhiều dòng sổ đi chung một lô, đếm
	MỘT tin mỗi lô, tính cho mã tin đầu tiên. Lô dài bị cắt nhiều tin vẫn đếm một, và câu bot trả lời
	nhân viên không nằm trong sổ này, nên số ra là số ÍT NHẤT."""
	ra, lo = {}, set()
	for r in dong or []:
		if r.get("trang_thai") == "Đã gửi gộp":
			k = r.get("ma_lo")
			if k and k in lo:
				continue
			lo.add(k)
		b = ra.setdefault(bot_cua(r.get("chat_id")), {"tong": 0, "loai": {}})
		b["tong"] += 1
		m = r.get("ma_tin") or ""
		b["loai"][m] = b["loai"].get(m, 0) + 1
	return ra


def muc_can_bao(so, han_muc=HAN_MUC_THANG):
	"""THUẦN: mức phần trăm cao nhất đã chạm (95, 80), 0 nếu chưa tới mức nào."""
	for m in MUC_BAO:
		if so * 100 >= m * han_muc:
			return m
	return 0


def bo_phan_cua_tin(ma_tin, danh_muc):
	"""THUẦN: tập bộ phận của một hay nhiều mã tin. Tin Hệ thống, hay mã lạ, về Ban giám đốc vì
	không phòng ban nào nhận riêng tin Hệ thống."""
	ra = set()
	for m in ma_tin or []:
		v = (danh_muc or {}).get(m)
		bp = v[0] if v else ""
		ra.add(bp if bp and bp != "Hệ thống" else "Ban giám đốc")
	return ra


def nguoi_can_day(nguoi, bo_phan, bo_phan_nhan, bo=()):
	"""THUẦN: tài khoản nhận thông báo đẩy: phòng ban nhận riêng một trong các bộ phận này, trừ `bo`
	(người đã nối Zalo riêng và nhận chính tin này: dòng tin riêng của họ tự lo dự phòng)."""
	bp = set(bo_phan or ())
	return sorted(u["name"] for u in nguoi or []
		if u.get("name") not in set(bo) and bp & set(bo_phan_nhan(u.get("phong_ban"))))


def cau_sap_het(ten_bot, so, muc, nhieu_nhat, han_muc=HAN_MUC_THANG):
	"""THUẦN: (tiêu đề, thân) báo trước cho giám đốc."""
	cham = lambda n: "{:,}".format(n).replace(",", ".")
	than = "Tháng này đã gửi ít nhất %s tin, mức miễn phí khoảng %s tin." % (cham(so), cham(han_muc))
	if nhieu_nhat:
		than += " Nhiều nhất: %s." % "; ".join("%s (%s)" % (t, cham(n)) for t, n in nhieu_nhat)
	return "%s đã dùng hơn %d%% hạn mức tháng" % (ten_bot, muc), than


# ------------------------------------------------------------- phần chạm Frappe

def _lan_dau(khoa, giay):
	"""True cho đúng một lượt trong `giay`. Redis lỗi thì cho qua: thà báo hai lần còn hơn im."""
	c = frappe.cache()
	try:
		return bool(c.set(c.make_key(khoa), 1, nx=True, ex=giay))
	except Exception:
		return True


def _bao_mot_lan(bot, muc, tieu_de, than):
	"""Báo giám đốc, quản trị một lần mỗi tháng cho mỗi (bot, mức). Mốc nằm ở cơ sở dữ liệu nên
	không mất khi deploy xoá bộ nhớ đệm; khoá Redis chỉ chặn hai worker báo cùng lúc."""
	khoa = "%s:%s:%s:%s" % (KHOA_BAO, now_datetime().strftime("%Y-%m"), bot, muc)
	if frappe.db.get_default(khoa, parent=KHOA_BAO) or not _lan_dau(khoa, 600):
		return False
	frappe.db.set_default(khoa, "1", parent=KHOA_BAO)
	frappe.db.commit()
	from vagabond import thong_bao

	thong_bao.bao_cho_vai(list(VAI_BAO), tieu_de, than, MAN_CHUONG, khoa)
	return True


def sau_gui(n, tt, loi, noi_dung, ma_tin):
	"""kenh_zalo gọi sau mỗi lần gửi, đã ghi sổ và commit. Hết hạn mức thì xếp việc nền báo qua app.
	KHÔNG ném lỗi thường: tin kế tiếp trong lô vẫn phải được gửi."""
	if not la_het(tt, loi):
		return
	from vagabond.loi_csdl import chet_giao_dich

	try:
		frappe.enqueue("vagabond.han_muc_bot.bao_het", queue="short", chat_id=str((n or {}).get("chat_id") or ""),
			rieng=1 if (n or {}).get("rieng") else 0, noi_dung=noi_dung, ma_tin=sorted({m for m in ma_tin or [] if m}))
	except Exception as e:
		if chet_giao_dich(e):
			raise
		frappe.log_error("Chưa xếp được thông báo đẩy khi bot Zalo hết hạn mức.", "han_muc_bot: xep loi")


def bao_het(chat_id, rieng, noi_dung, ma_tin):
	"""Việc nền: báo bot đã hết hạn mức; tin nhóm thì đẩy cho người của bộ phận. Tin gửi riêng một
	người đã có zalo_rieng.bao_du_phong lo."""
	from vagabond import chuong, kenh_zalo, thong_bao, zalo_rieng

	bot = kenh_zalo._bot_chat(chat_id)
	_bao_mot_lan(bot, "het", "%s đã hết hạn mức tin tháng này" % _ten_bot(bot),
		"Zalo không nhận thêm tin của bot. Tin nội bộ chuyển sang chuông và thông báo đẩy trong app.")
	if rieng:
		return
	# Cùng một tin gửi nhiều nhóm thì mỗi người chỉ kêu một lần.
	dau = hashlib.sha1(("%s|%s" % (",".join(ma_tin or []), noi_dung or "")).encode("utf-8")).hexdigest()[:20]
	if not _lan_dau("%s:tin:%s" % (KHOA_BAO, dau), 3600):
		return
	tieu_de, _, link = chuong.tach_tin(noi_dung)
	noi = [r for r in zalo_rieng.noi_nhan() if any(kenh_zalo.chon_nhom([r], None, None, m) for m in ma_tin or [])]
	nguoi = frappe.db.sql("select name, %s as phong_ban from `tabUser` where enabled = 1" % zalo_rieng._cot_phong_ban(),
		as_dict=True)
	for u in nguoi_can_day(nguoi, bo_phan_cua_tin(ma_tin, kenh_zalo.TIN), zalo_rieng.bo_phan_nhan, {r.get("user") for r in noi}):
		thong_bao.gui(u, tieu_de[:80] or "Tin mới", "Bot Zalo hết hạn mức nên tin này gửi qua app. Bấm để mở.",
			link or MAN_CHUONG, "het-" + dau)


def _ten_bot(bot):
	from vagabond import kenh_zalo

	try:
		ten = kenh_zalo.ten_cua_bot(bot, kenh_zalo._bot_them())
		return "Bot Zalo chính" if ten == "bot chính" else "Bot Zalo %s" % ten
	except Exception:
		return "Bot Zalo"


def kiem():
	"""Lịch 08:05 và 17:05: đếm tin mỗi bot đã gửi trong tháng, gần chạm trần thì báo trước."""
	from vagabond import kenh_zalo

	if not kenh_zalo._bat():
		return
	dau_thang = now_datetime().replace(day=1, hour=0, minute=0, second=0, microsecond=0)
	dong = frappe.get_all("Vagabond Tin Kenh", filters={"trang_thai": ["in", ["Đã gửi", "Đã gửi gộp"]],
		"luc_gui": [">=", str(dau_thang)]}, fields=["chat_id", "trang_thai", "ma_lo", "ma_tin"],
		order_by="creation asc", limit_page_length=0)
	nho = {}

	def bot_cua(chat):
		if chat not in nho:
			nho[chat] = kenh_zalo._bot_chat(chat)
		return nho[chat]

	for bot, d in dem_tin(dong, bot_cua).items():
		muc = muc_can_bao(d["tong"])
		if not muc:
			continue
		top = sorted(d["loai"].items(), key=lambda x: (-x[1], x[0]))[:3]
		ten = [((kenh_zalo.TIN.get(m) or ("", "Tin khác"))[1], so) for m, so in top]
		_bao_mot_lan(bot, muc, *cau_sap_het(_ten_bot(bot), d["tong"], muc, ten))
