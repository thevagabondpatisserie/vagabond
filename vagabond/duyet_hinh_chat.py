# -*- coding: utf-8 -*-
"""v1251 Giám đốc duyệt hình ngay trong chat, không phải mở app (anh Việt 30/12/2026 chọn "Mọi hình, em soi trước").

Designer nộp hình ở màn Brief thiết kế như cũ. Tài khoản máy có vai VAI_DUA lấy các bản đang chờ, đưa giám đốc xem trong
khung chat, rồi ghi lại câu trả lời của giám đốc vào đúng brief. Không có màn mới.

KHOÁ
1. Chỉ vai VAI_DUA gọi được. Vai không vào Desk, không quyền doctype nào, chỉ thấy bản nộp mới nhất của brief.
2. Câu trả lời gắn với đúng số bản giám đốc đã xem: designer nộp bản khác, brief đã xong hay đã huỷ thì không ghi, trả xung_dot.
3. Nhật ký ghi rõ giám đốc trả lời trong chat; người bấm là tài khoản máy, không mượn tên giám đốc.
4. Marketing vẫn duyệt được như cũ. Bản mạng xã hội Marketing duyệt trước thì giám đốc vẫn được xem, còn trả lại được khi chưa tạo bài đăng."""

import io
import json

import frappe

from vagabond import brief_thiet_ke as B

# Tên khớp dòng trong vai_cua_hang.BANG_VAI (ca thu_duyet_hinh_chat_1251 chốt).
VAI_DUA = "VGB - Đưa hình giám đốc duyệt"
# Bản Marketing đã duyệt thì còn đưa giám đốc xem trong chừng này ngày.
NGAY_DA_DUYET = 3
CANH_TOI_DA = 1800
TRAN_TEP = 20 * 1024 * 1024
O_BRIEF = ("name", "ten", "loai", "trang_thai", "vong", "muc_dich", "chu_bat_buoc", "luu_y")


# ------------------------------------------------------------------ THUẦN

def da_dua(nhat_ky, vong):
	"""THUẦN: bản này đã đưa giám đốc xem chưa (đọc nhật ký brief)."""
	try:
		return any(isinstance(x, dict) and x.get("dua") == int(vong or 0) for x in json.loads(nhat_ky or "[]"))
	except (ValueError, TypeError):
		return False


def ghi_duoc(d, viec, gd_chot=False):
	"""THUẦN: câu trả lời của giám đốc còn ghi được vào brief d không. viec: "duyet" hoặc "sua".
	gd_chot: bản này giám đốc đã duyệt (trong chat hay trên app), nên không ghi đè; chỉ bản Marketing duyệt mới trả lại được."""
	if d.get("trang_thai") in (B.TT_DUYET, B.TT_GD):
		return True
	return bool(viec == "sua" and not gd_chot and d.get("trang_thai") == B.TT_XONG and d.get("loai") == B.L_MXH and not d.get("bai_dang"))


# ------------------------------------------------------------------ CHẠM HỆ

def _kiem():
	if frappe.session.user == "Guest" or VAI_DUA not in frappe.get_roles():
		frappe.throw("Tài khoản này không đưa hình cho giám đốc duyệt được.", frappe.PermissionError)


def dang_chay():
	"""Có tài khoản máy đang bật để đưa hình vào chat không. Có thì giám đốc khỏi nhận thêm thông báo app cho cùng bản đó."""
	from vagabond import giao_viec
	return bool(giao_viec._nguoi_theo_vai([VAI_DUA]))


def _gd_chot(user):
	"""Người duyệt này là giám đốc (trên app) hoặc tài khoản máy ghi lời giám đốc (trong chat)."""
	return bool(user and (B._bac(user)[2] or VAI_DUA in frappe.get_roles(user)))


def _ban_nop(doc):
	return [t for t in doc.tep if t.loai == "Bản nộp" and int(t.vong or 0) == int(doc.vong or 0)]


def _dong(doc):
	d = {o: doc.get(o) for o in O_BRIEF}
	d.update({"kho": B.chu_kho(doc.as_dict()), "han": str(B.ngay(doc.han) or ""), "nguoi_lam": B._ten(doc.nguoi_lam), "nguoi_giao": B._ten(doc.nguoi_giao),
		"da_dua": int(da_dua(doc.nhat_ky, doc.vong)), "marketing_da_duyet": int(doc.trang_thai in (B.TT_GD, B.TT_XONG)),
		"sua_duoc": int(ghi_duoc(doc, "sua", _gd_chot(doc.nguoi_duyet))), "link_app": B._link(doc.name),
		"tep": [{"ma": t.name, "ten": t.ten_tep or "", "link": t.link or "", "xem_duoc": int(B.duoi(t.ten_tep) in B.DUOI_ANH + ("pdf",))} for t in _ban_nop(doc)],
		"gop_y": [{"so": g.so, "ban": g.vong, "chu": g.chu, "da_sua": int(bool(g.sua_vong))} for g in doc.gop_y]})
	return d


@frappe.whitelist(methods=["POST"])
def cho_xem(moi=1, chi_ma=None):
	"""Các bản thiết kế giám đốc cần xem: đang chờ duyệt, và bản mạng xã hội Marketing vừa duyệt mà giám đốc chưa thấy.
	moi=1 bỏ bản đã đưa. chi_ma: chỉ xét các brief này (ca kiểm tích hợp)."""
	_kiem()
	loc = {} if chi_ma is None else {"name": ["in", (json.loads(chi_ma) if isinstance(chi_ma, str) else list(chi_ma)) or [""]]}
	ds = frappe.get_all(B.DT, filters=dict(loc, trang_thai=["in", (B.TT_DUYET, B.TT_GD)]), pluck="name", order_by="han asc, name asc", limit_page_length=0)
	tu = frappe.utils.add_days(frappe.utils.now_datetime(), -NGAY_DA_DUYET)
	ds += [r.name for r in frappe.get_all(B.DT, filters=dict(loc, trang_thai=B.TT_XONG, loai=["in", (B.L_MXH, B.L_IN)], duyet_luc=[">=", tu]),
		fields=["name", "nguoi_duyet"], order_by="duyet_luc asc", limit_page_length=0) if not _gd_chot(r.nguoi_duyet)]
	ra = []
	for ma in ds:
		d = _dong(frappe.get_doc(B.DT, ma))
		if d["tep"] and not (frappe.utils.cint(moi) and d["da_dua"]):
			ra.append(d)
	return ra


@frappe.whitelist(methods=["POST"])
def hinh(ma=None, tep=None):
	"""Tải một tệp của bản nộp mới nhất: ảnh thu còn cạnh dài CANH_TOI_DA để xem trong chat, PDF giữ nguyên. Tệp gốc không đổi."""
	_kiem()
	if not isinstance(ma, str) or not frappe.db.exists(B.DT, ma):
		frappe.throw("Không thấy brief này.")
	doc = frappe.get_doc(B.DT, ma)
	t = next((x for x in _ban_nop(doc) if x.name == tep and x.file_url), None)
	duoi = B.duoi(t.ten_tep) if t else ""
	if duoi not in B.DUOI_ANH + ("pdf",):
		frappe.throw("Tệp này không xem trước được.")
	f = frappe.get_doc("File", {"file_url": t.file_url, "attached_to_doctype": B.DT, "attached_to_name": doc.name})
	nd = f.get_content()
	if isinstance(nd, str):
		nd = nd.encode("utf-8", "surrogateescape")
	if duoi != "pdf":
		from PIL import Image, ImageOps
		with Image.open(io.BytesIO(nd)) as im:
			im = ImageOps.exif_transpose(im).convert("RGBA")
			im.thumbnail((CANH_TOI_DA, CANH_TOI_DA))
			nen = Image.new("RGB", im.size, (255, 255, 255))
			nen.paste(im, mask=im.getchannel("A"))
			b = io.BytesIO()
			nen.save(b, "JPEG", quality=88)
			nd, duoi = b.getvalue(), "jpg"
	if len(nd) > TRAN_TEP:
		frappe.throw("Tệp nặng quá, mở trên app để xem.")
	frappe.local.response.filename = "%s-ban-%s.%s" % (doc.name, doc.vong, duoi)
	frappe.local.response.filecontent = nd
	frappe.local.response.type = "download"


def _khoa(ma, vong, viec):
	"""Brief đã khoá dòng nếu câu trả lời còn đúng bản đang chờ; không thì None."""
	doc = B._doc_khoa(ma if isinstance(ma, str) else None)
	return doc, str(vong) == str(doc.vong) and ghi_duoc(doc, viec, _gd_chot(doc.nguoi_duyet))


@frappe.whitelist(methods=["POST"])
def da_gui(ma=None, vong=None):
	"""Ghi dấu bản này đã đưa giám đốc xem. Không đổi số lần lưu: người đang mở brief trên app không bị báo brief vừa đổi."""
	_kiem()
	doc = B._doc_khoa(ma if isinstance(ma, str) else None)
	if str(vong) != str(doc.vong):
		return {"xung_dot": 1, "vong": doc.vong}
	if not da_dua(doc.nhat_ky, doc.vong):
		B._ghi_nk(doc, "Đã đưa giám đốc xem bản %s trong chat" % doc.vong)
		nk = json.loads(doc.nhat_ky)
		nk[-1]["dua"] = int(doc.vong)
		frappe.db.set_value(B.DT, doc.name, "nhat_ky", json.dumps(nk, ensure_ascii=False), update_modified=False)
	return {"ok": 1}


@frappe.whitelist(methods=["POST"])
def tra_loi(ma=None, vong=None, viec=None, loi=None):
	"""Ghi câu trả lời của giám đốc cho đúng bản `vong`. viec: duyet, hoặc sua kèm lời cần sửa."""
	_kiem()
	if viec not in ("duyet", "sua"):
		frappe.throw("Câu trả lời phải là duyệt hoặc sửa.")
	loi = str(loi or "").strip()[:1000]
	if viec == "sua" and not loi:
		frappe.throw("Ghi giám đốc cần sửa gì.")
	doc, duoc = _khoa(ma, vong, viec)
	if not duoc:
		return {"xung_dot": 1, "trang_thai": doc.trang_thai, "vong": doc.vong}
	if viec == "duyet":
		B._duyet_xong(doc, "Giám đốc duyệt bản %s, trả lời trong chat" % doc.vong, "Giám đốc duyệt bản %s" % doc.vong)
	else:
		doc.ly_do_tra, doc.nguoi_duyet, doc.duyet_luc = loi, None, None
		B._luu(doc, "Giám đốc trả lại bản %s, trả lời trong chat" % doc.vong, B.TT_SUA)
		B._bao(doc, "tra", [doc.nguoi_lam, doc.nguoi_giao], "Giám đốc: %s" % loi[:200])
	return {"ok": 1, "trang_thai": doc.trang_thai}
