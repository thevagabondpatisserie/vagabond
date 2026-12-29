# -*- coding: utf-8 -*-
"""v1093 Sales gửi ảnh, video, tài liệu cho khách ngay trong Chat tư vấn khách.

Anh Việt 27/12/2026: "Cần thêm nút gửi ảnh, nút gửi video, gửi tài liệu (ví dụ như báo giá)?" và "Ảnh thì em cho tự nén,
tự đổi tên nhé cho nó tối ưu dung lượng, ảnh cũng chỉ giữ 30 ngày thôi thì xoá khỏi hệ thống cho nhẹ bộ nhớ (nhưng vẫn nằm
trên chat của khách)".

Tệp cất ở mục công khai với 16 ký tự ngẫu nhiên trong tên: Meta và WhatsApp tự tới lấy theo link nên không để riêng tư được.
Pancake, Zalo OA và tài liệu Messenger thì đẩy thẳng nội dung lên, khách thấy tên tệp sạch. Gửi đi qua đúng cửa
hop_thu_khach.gui_trong_khoa (khoá hội thoại, khoá chống gửi hai lần, giờ được nhắn, Chưa rõ thì không gửi lại)."""

import re

from vagabond import kenh_sonneto as SO

GIU_NGAY = 30
O_DAU = "tep_gui_khach"
HET_HAN = "het-han"
MB = 1024 * 1024
CANH_ANH, ANH_TOI_DA = 1600, 900 * 1024
# Frappe chỉ nhận yêu cầu tới 25 MB tính cả phần bọc, nên tệp dừng ở 24.
TRAN = 24 * MB
LOAI_TIN = {"anh": "Ảnh", "video": "Tệp", "tai_lieu": "Tệp"}
CHU_LOAI = {"anh": "ảnh", "video": "video", "tai_lieu": "tài liệu"}
MIME = {"jpg": "image/jpeg", "png": "image/png", "webp": "image/webp", "gif": "image/gif", "mp4": "video/mp4", "mov": "video/quicktime",
	"pdf": "application/pdf", "doc": "application/msword", "xls": "application/vnd.ms-excel", "ppt": "application/vnd.ms-powerpoint",
	"docx": "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
	"xlsx": "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
	"pptx": "application/vnd.openxmlformats-officedocument.presentationml.presentation"}
# Theo tài liệu từng kênh, đọc 27/12/2026: loại -> (đuôi nhận, số MB). Ảnh luôn được nén thành JPG dưới 900 KB trước khi tới đây.
# Đi qua Pancake thì Pancake tự đổi khuôn theo kênh, chỉ giữ trần chung.
VAN_PHONG = ("pdf", "doc", "docx", "xls", "xlsx", "ppt", "pptx")
CHUNG = {"anh": (("jpg",), 8), "video": (("mp4", "mov"), 24), "tai_lieu": (VAN_PHONG, 24)}
NHAN = {
	"instagram": dict(CHUNG, tai_lieu=(("pdf",), 24)),
	"whatsapp": dict(CHUNG, video=(("mp4",), 16)),
	"zalo": {"anh": (("jpg",), 1), "tai_lieu": (("pdf", "doc", "docx"), 5)},
}
# TikTok không cho doanh nghiệp gửi video, tài liệu, đi đường nào cũng vậy (thử thật 27/12/2026: Pancake trả lỗi chung chung).
CHI_ANH = ("tiktok",)


# ------------------------------------------------------------------ THUẦN

def doan(b, ten=""):
	"""(loại, đuôi) của một tệp theo RUỘT tệp, tên chỉ để phân biệt các loại Office. Lạ thì ("", ""). THUẦN."""
	b, duoi = bytes(b[:16] or b""), str(ten or "").rsplit(".", 1)[-1].lower()
	if b[:3] == b"\xff\xd8\xff":
		return "anh", "jpg"
	if b[:8] == b"\x89PNG\r\n\x1a\n":
		return "anh", "png"
	if b[:4] == b"RIFF" and b[8:12] == b"WEBP":
		return "anh", "webp"
	if b[:4] == b"GIF8":
		return "anh", "gif"
	if b[4:8] == b"ftyp":
		if b[8:12] in (b"heic", b"heix", b"mif1", b"msf1", b"hevc", b"avif"):
			return "", ""
		return "video", "mov" if b[8:10] == b"qt" else "mp4"
	if b[:5] == b"%PDF-":
		return "tai_lieu", "pdf"
	if b[:4] == b"PK\x03\x04" and duoi in ("docx", "xlsx", "pptx"):
		return "tai_lieu", duoi
	if b[:8] == b"\xd0\xcf\x11\xe0\xa1\xb1\x1a\xe1" and duoi in ("doc", "xls", "ppt"):
		return "tai_lieu", duoi
	return "", ""


def cau_chan(kenh, qua_pancake, loai, duoi, so_byte, ten_kenh=""):
	"""Câu báo khi kênh không nhận tệp này, "" nếu gửi được. THUẦN."""
	if not loai:
		return "Chỉ gửi được ảnh, video MP4 hoặc MOV, và tài liệu PDF, Word, Excel, PowerPoint."
	nhan = (CHUNG if qua_pancake else NHAN.get(SO.goc(kenh), CHUNG)).get(loai) if loai == "anh" or kenh not in CHI_ANH else None
	ten = ten_kenh or kenh
	if not nhan:
		return "%s chưa cho gửi %s. Gửi khách qua kênh khác." % (ten, CHU_LOAI[loai])
	if duoi not in nhan[0]:
		return "%s chỉ nhận %s dạng %s. Đổi tệp sang dạng đó rồi gửi lại." % (ten, CHU_LOAI[loai], ", ".join(x.upper() for x in nhan[0]))
	if so_byte > nhan[1] * MB:
		return "%s nhận %s tối đa %d MB, tệp này %s MB. %s" % (ten, CHU_LOAI[loai], nhan[1], ("%.1f" % (so_byte / MB)).replace(".", ","),
			"Cắt ngắn video rồi gửi lại." if loai == "video" else "Giảm dung lượng tệp rồi gửi lại.")
	return ""


def ten_dep(loai, duoi, ten_goc, ngay):
	"""Tên tệp khách thấy: the-vagabond_<loại hoặc tên tài liệu>_<ngày>.<đuôi>. Ảnh, video hay mang tên máy ảnh nên bỏ tên gốc. THUẦN."""
	from vagabond.ten_ho_so import gon

	giua = {"anh": "anh", "video": "video"}.get(loai) or gon(re.sub(r"\.[A-Za-z0-9]{1,5}$", "", str(ten_goc or "")), 50) or "tai-lieu"
	return "the-vagabond_%s_%s.%s" % (giua, ngay, duoi)


def than_url(kenh, loai, url, ten):
	"""Thân tin cho kênh tự tới lấy tệp theo link (Facebook, Instagram, WhatsApp, ảnh Zalo OA). THUẦN."""
	if kenh == "whatsapp":
		k = {"anh": "image", "video": "video"}.get(loai, "document")
		return {"type": k, k: {"link": url, "filename": ten} if k == "document" else {"link": url}}
	if kenh == "zalo":
		return {"attachment": {"type": "template", "payload": {"template_type": "media", "elements": [{"media_type": "image", "url": url}]}}}
	return {"attachment": {"type": {"anh": "image", "video": "video"}.get(loai, "file"), "payload": {"url": url}}}


# ------------------------------------------------------------- phần chạm hệ

def nen(b):
	"""Ảnh bất kỳ -> JPEG cạnh dài tối đa 1600, dưới 900 KB, bỏ thông tin vị trí chụp. Máy Sales đã nén trước; đây là lớp chắc."""
	import io

	import frappe
	from PIL import Image, ImageOps

	try:
		goc = Image.open(io.BytesIO(b))
		if goc.width * goc.height > 60000000:
			raise ValueError("qua to")
		if goc.format == "JPEG" and max(goc.size) <= CANH_ANH and len(b) <= ANH_TOI_DA and not goc.getexif():
			goc.load()
			return b
		anh = ImageOps.exif_transpose(goc).convert("RGBA")
	except Exception:
		frappe.throw("Không đọc được ảnh này. Chọn ảnh JPG, PNG hoặc WebP.", title="Chưa gửi được")
	nen_trang = Image.new("RGB", anh.size, (255, 255, 255))
	nen_trang.paste(anh, mask=anh.split()[3])
	canh = CANH_ANH
	while True:
		a = nen_trang.copy()
		a.thumbnail((canh, canh), Image.LANCZOS)
		for cl in (82, 72, 62):
			ra = io.BytesIO()
			a.save(ra, "JPEG", quality=cl, optimize=True)
			if ra.tell() <= ANH_TOI_DA:
				return ra.getvalue()
		canh = int(canh * 0.8)


def _cat(ht, b, ten):
	"""Cất tệp, tên có 16 ký tự ngẫu nhiên. Trả dòng File; đường dẫn ở file_url."""
	import secrets

	import frappe

	goc, duoi = ten.rsplit(".", 1)
	try:
		return frappe.get_doc({"doctype": "File", "file_name": "%s_%s.%s" % (goc, secrets.token_hex(8), duoi), "content": b, "is_private": 0,
			"attached_to_doctype": "Vagabond Hoi Thoai", "attached_to_name": ht, "attached_to_field": O_DAU}).insert(ignore_permissions=True)
	except frappe.QueryDeadlockError:
		raise
	except Exception:
		# Frappe đọc thử mọi PDF trước khi cất: tệp hỏng hoặc có mã chạy ngầm thì nó dừng.
		if duoi != "pdf":
			raise
		frappe.clear_messages()
		frappe.throw("Tệp PDF này bị hỏng hoặc có mã chạy ngầm. Xuất lại PDF rồi gửi.", title="Chưa gửi được")


def _bo(ten):
	import frappe

	if frappe.db.exists("File", ten):
		frappe.delete_doc("File", ten, ignore_permissions=True, force=True)


def gui_tep(ht, b, ten_goc, khoa, nguoi):
	"""Kiểm, nén, đổi tên, cất rồi gửi MỘT tệp. Bấm lại cùng khoá thì cửa gửi trả dòng cũ, không cất thêm, không gửi thêm."""
	import frappe
	from frappe.utils import get_url, now_datetime

	from vagabond import chat_rieng, hop_thu_khach as H, hop_thu_thuan as t, pancake_tin_thuan as P

	if not khoa:
		frappe.throw("Thiếu mã lượt gửi. Tải lại màn rồi thử lại.")
	h = frappe.db.get_value(H.DT_HT, ht, "*", as_dict=True)
	if not h:
		frappe.throw("Không tìm thấy hội thoại.")
	cu = frappe.db.get_value(H.DT_TIN, {"hoi_thoai": ht, "khoa_gui": khoa}, ["trang_thai", "loai", "noi_dung", "tep"], as_dict=True)
	rieng = h.kenh == P.RIENG
	if cu and rieng:
		chat_rieng.mo_dong([cu])
	if cu and cu.trang_thai != "Lỗi":
		return dict(H.gui_trong_khoa(ht, cu.noi_dung, "Sales", nguoi, khoa), tep=cu.tep, loai=cu.loai)
	if len(b) > TRAN:
		frappe.throw("Tệp nặng quá 24 MB nên không kênh nào nhận. Cắt ngắn video hoặc giảm dung lượng tệp rồi gửi lại.", title="Chưa gửi được")
	c = H.cd()
	loai, duoi = doan(b, ten_goc)
	if loai == "anh":
		b, duoi = nen(b), "jpg"
	chu = t._chu_tep(LOAI_TIN.get(loai, ""))
	chan = cau_chan(h.kenh, P.qua_pancake(c, h.kenh), loai, duoi, len(b), t.TEN_KENH[h.kenh]) or H.kiem_truoc_gui(h, chu, c, now_datetime())
	if chan:
		frappe.throw(chan, title="Chưa gửi được")
	ten = ten_dep(loai, duoi, ten_goc, now_datetime().strftime("%d-%m-%Y"))
	# Chat riêng: tệp công khai ai có link cũng mở được, nên không cất. Đẩy thẳng lên Pancake, link tới sau theo tin vọng (chat_rieng.bu).
	f = None if rieng else _cat(ht, b, ten)
	url = get_url(f.file_url) if f else ""
	kq = H.gui_trong_khoa(ht, chu, "Sales", nguoi, khoa,
		goi={"loai": LOAI_TIN[loai], "tep": url, "msg": {"vgb_tep": {"loai": loai, "duoi": duoi, "ten": ten, "url": url, "b": b}}})
	if kq.get("lap"):
		# Hai lượt cùng khoá tới một lúc: lượt kia đã gửi, bản cất thừa này bỏ.
		if f:
			_bo(f.name)
			frappe.db.commit()
		return dict(kq, tep=chat_rieng.mo_chu(frappe.db.get_value(H.DT_TIN, kq["tin"], "tep"), chat_rieng.nguoi_xem()) or "", loai=LOAI_TIN[loai])
	if f and not kq["ok"] and not kq.get("chua_ro"):
		_bo(f.name)
		if frappe.db.get_value(H.DT_TIN, kq["tin"], "tep") == url:
			frappe.db.set_value(H.DT_TIN, kq["tin"], "tep", "")
		frappe.db.commit()
	return dict(kq, tep=url, loai=LOAI_TIN[loai])


def gui_kenh(h, x, qua_pancake):
	"""Đưa một tệp tới kênh, trả mã tin. Gọi từ hop_thu_khach._gui_kenh nên lỗi ném đúng lớp của cửa gửi."""
	from vagabond import hop_thu_khach as H

	kem = (x["ten"], x["b"], MIME[x["duoi"]])
	if qua_pancake:
		from vagabond import pancake_tin

		return pancake_tin.gui(h, "", tep=kem)
	if SO.goc(h.kenh) == "facebook" and x["loai"] == "tai_lieu":
		# Messenger hiện tên tệp cho khách: đẩy thẳng để tên không mang đuôi ngẫu nhiên của link.
		import json

		j = H._graph_trang("POST", "me/messages", kenh=h.kenh, form={"recipient": json.dumps({"id": h.ma_khach_kenh}), "messaging_type": "RESPONSE",
			"message": json.dumps({"attachment": {"type": "file", "payload": {}}})}, tep={"filedata": kem})
		return str(j.get("message_id") or "")
	if h.kenh == "zalo" and x["loai"] == "tai_lieu":
		return H._gui_kenh(h, "", {"attachment": {"type": "file", "payload": {"token": _len_zalo(kem)}}})
	return H._gui_kenh(h, "", than_url(h.kenh, x["loai"], x["url"], x["ten"]))


def _len_zalo(kem):
	"""Đẩy tài liệu lên Zalo OA, lấy mã tệp. Hỏng ở bước này thì chắc chắn khách chưa nhận gì."""
	import requests

	from vagabond import hop_thu_khach as H, zalo
	from vagabond.lib import cfg
	from vagabond.zalo_oa import ket_qua_zalo

	try:
		r = requests.post("https://openapi.zalo.me/v2.0/oa/upload/file", headers={"access_token": zalo.token(cfg())}, files={"file": kem}, timeout=60)
		j = r.json() if r.content else {}
	except Exception:
		raise H.LoiGui("Chưa đưa được tệp lên Zalo (mất kết nối). Bấm gửi lại sau ít phút.")
	ok, loi = ket_qua_zalo(j)
	ma = (j.get("data") or {}).get("token") if ok else ""
	if not ma:
		raise H.LoiGui("Zalo chưa nhận tệp: %s" % (loi or "lỗi không rõ"))
	return ma


def don_cu(bay_gio=None, hoi_thoai=None):
	"""Mỗi đêm: xoá khỏi hệ thống tệp đã gửi khách quá 30 ngày. Khách vẫn xem được trong khung chat của khách; dòng tin ở lại,
	ghi dấu hết hạn. hoi_thoai: danh sách của ca kiểm, để ca không đụng tệp thật."""
	import frappe
	from frappe.utils import add_days, add_to_date, now_datetime

	from vagabond import hop_thu_khach as H

	moc = add_days(bay_gio or now_datetime(), -GIU_NGAY)
	loc = {"attached_to_doctype": "Vagabond Hoi Thoai", "attached_to_field": O_DAU, "creation": ["<", moc]}
	if hoi_thoai is not None:
		loc["attached_to_name"] = ["in", hoi_thoai or [""]]
	so = 0
	for f in frappe.get_all("File", filters=loc, fields=["name", "file_url", "attached_to_name"], limit_page_length=0):
		try:
			frappe.db.savepoint("vgb_tep_khach")
			# Gửi lại đúng tệp cũ thì Frappe dùng chung đường dẫn: chỉ ghi hết hạn cho tin cũ, tin mới giữ link.
			frappe.db.set_value(H.DT_TIN, {"hoi_thoai": f.attached_to_name, "tep": ["like", "%" + f.file_url], "luc": ["<", add_to_date(moc, minutes=5)]}, "tep", HET_HAN, update_modified=False)
			_bo(f.name)
			so += 1
		except Exception:
			# Một tệp hỏng không giữ chân các tệp sau; đêm sau thử lại.
			frappe.db.rollback(save_point="vgb_tep_khach")
			frappe.log_error(title="Chat tư vấn khách: chưa xoá được tệp quá 30 ngày", message=frappe.get_traceback())
	return so


import frappe  # noqa: E402

from vagabond import chat_rieng  # noqa: E402


@frappe.whitelist(methods=["POST"])
@chat_rieng.kin
def gui(ht=None, khoa_gui=None):
	"""Sales gửi một ảnh, video hay tài liệu (tệp gửi kèm tên "tep")."""
	from frappe.utils import now_datetime

	from vagabond import gop_kenh, hop_thu_khach as H

	H._kiem(ht)
	f = frappe.request.files.get("tep") if getattr(frappe, "request", None) and frappe.request.files else None
	if not f:
		frappe.throw("Chưa chọn tệp.")
	luc = now_datetime()
	kq = gui_tep(str(ht or ""), f.stream.read(TRAN + 1), f.filename or "", str(khoa_gui or "")[:60], frappe.session.user)
	if not kq["ok"]:
		frappe.throw(kq["loi"] or "Kênh chưa nhận tệp.", title="Chưa gửi được")
	gop_kenh.da_tra_loi(str(ht), luc)
	return kq
