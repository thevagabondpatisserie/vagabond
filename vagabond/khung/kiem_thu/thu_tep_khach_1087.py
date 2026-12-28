# -*- coding: utf-8 -*-
"""v1093 (anh Việt 27/12/2026): nút gửi ảnh, video, tài liệu trong Chat tư vấn khách; ảnh tự nén, tự đổi tên, app xoá sau 30 ngày."""

import io
import json
import os
import subprocess
import types
import unittest.mock as um

from vagabond.khung.kiem_thu.nen import Doi, ca, dung, gia_lap, la

gia_lap()

import frappe  # noqa: E402

from vagabond import hop_thu_khach as H, pancake_tin as PT, tep_khach as K  # noqa: E402

PDF = b"%PDF-1.7 bao gia thu"
MP4 = b"\x00\x00\x00\x18ftypisom0000"


class Nem(Exception):
	pass


def _nem(cau="", *a, **k):
	raise Nem(cau)


@ca("v1093 đoán loại theo RUỘT tệp: đổi đuôi không lừa được, tệp lạ và ảnh HEIC bị từ chối")
def _doan():
	for b, ten, mong in ((b"\xff\xd8\xff\xe0", "a.pdf", ("anh", "jpg")), (b"\x89PNG\r\n\x1a\n", "a", ("anh", "png")), (b"RIFF0000WEBPVP8 ", "a", ("anh", "webp")),
			(b"RIFF0000WAVEfmt ", "a.webp", ("", "")), (MP4, "a.txt", ("video", "mp4")), (b"\x00\x00\x00\x14ftypqt  0000", "a", ("video", "mov")),
			(b"\x00\x00\x00\x18ftypheic0000", "a.heic", ("", "")), (PDF, "x.docx", ("tai_lieu", "pdf")), (b"PK\x03\x04xx", "x.docx", ("tai_lieu", "docx")),
			(b"PK\x03\x04xx", "x.zip", ("", "")), (b"MZ\x90", "bao-gia.pdf", ("", "")), (b"<html>", "a.jpg", ("", "")), (b"", "a.jpg", ("", ""))):
		la("%r %s" % (b[:8], ten), K.doan(b, ten), mong)


@ca("v1093 kênh không nhận thì báo trước bằng việc cần làm; qua Pancake chỉ giữ trần chung")
def _chan():
	def c(kenh, loai, duoi, mb, pc=False):
		return K.cau_chan(kenh, pc, loai, duoi, int(mb * K.MB), "Kênh")

	for tham in (("facebook", "tai_lieu", "xlsx", 24), ("instagram", "tai_lieu", "pdf", 5), ("whatsapp", "video", "mp4", 16), ("zalo", "tai_lieu", "docx", 5), ("zalo", "video", "mp4", 9, True), ("tiktok", "anh", "jpg", 0.5, True)):
		la("cho gửi %s" % (tham,), c(*tham), "")
	dung("Instagram chỉ PDF", "chỉ nhận tài liệu dạng PDF" in c("instagram", "tai_lieu", "docx", 1))
	dung("WhatsApp 16 MB", "tối đa 16 MB, tệp này 17,0 MB" in c("whatsapp", "video", "mp4", 17))
	dung("Zalo OA không video", "chưa cho gửi video" in c("zalo", "video", "mp4", 1))
	dung("Zalo OA 5 MB", "tối đa 5 MB" in c("zalo", "tai_lieu", "pdf", 5.5))
	for loai, duoi in (("video", "mp4"), ("tai_lieu", "pdf")):
		dung("v1112 TikTok chỉ nhận ảnh: %s" % loai, "chưa cho gửi" in c("tiktok", loai, duoi, 1, True))
	dung("tệp lạ", "Chỉ gửi được ảnh" in c("facebook", "", "", 1))


@ca("v1093 tên tệp: ảnh và video bỏ tên máy ảnh, tài liệu giữ ý, không dấu, có ngày")
def _ten():
	la("ảnh", K.ten_dep("anh", "jpg", "IMG_0001.HEIC", "27-12-2026"), "the-vagabond_anh_27-12-2026.jpg")
	t = K.ten_dep("tai_lieu", "pdf", "Báo giá tiệc Tết/../x.pdf", "27-12-2026")
	dung(t, t.startswith("the-vagabond_") and t.endswith("_27-12-2026.pdf") and "/" not in t and ".." not in t and t.isascii() and "bao-gia" in t.lower())
	la("tên rỗng", K.ten_dep("tai_lieu", "pdf", "", "27-12-2026"), "the-vagabond_tai-lieu_27-12-2026.pdf")


@ca("v1093 thân tin đúng khuôn từng kênh")
def _than():
	la("messenger ảnh", K.than_url("facebook", "anh", "U", "T"), {"attachment": {"type": "image", "payload": {"url": "U"}}})
	la("instagram tài liệu", K.than_url("instagram", "tai_lieu", "U", "T")["attachment"]["type"], "file")
	la("whatsapp tài liệu", K.than_url("whatsapp", "tai_lieu", "U", "T"), {"type": "document", "document": {"link": "U", "filename": "T"}})
	la("whatsapp video", K.than_url("whatsapp", "video", "U", "T"), {"type": "video", "video": {"link": "U"}})
	la("zalo ảnh", K.than_url("zalo", "anh", "U", "T")["attachment"]["payload"]["elements"], [{"media_type": "image", "url": "U"}])


@ca("v1093 nén ảnh: cạnh dài 1600, dưới 900 KB, bỏ thông tin chụp, PNG trong suốt ra nền trắng; ảnh đã nhỏ giữ nguyên")
def _nen():
	try:
		from PIL import Image
	except ImportError:
		# CI tầng một không có Pillow: ca bench thu_tep_khach_1087 nén thật trên Frappe.
		return
	buf = io.BytesIO()
	ex = Image.Exif()
	ex[0x010F] = "May Thu"
	Image.effect_noise((2600, 1300), 90).convert("RGB").save(buf, "JPEG", quality=95, exif=ex)
	ra = K.nen(buf.getvalue())
	a = Image.open(io.BytesIO(ra))
	dung("nhỏ lại", len(buf.getvalue()) > K.ANH_TOI_DA >= len(ra) and max(a.size) <= 1600 and a.size[0] == a.size[1] * 2)
	la("bỏ thông tin chụp", len(a.getexif()), 0)
	la("ảnh đã nhỏ giữ nguyên", K.nen(ra) == ra, True)
	buf = io.BytesIO()
	Image.new("RGBA", (40, 40), (0, 0, 0, 0)).save(buf, "PNG")
	dung("nền trắng", min(Image.open(io.BytesIO(K.nen(buf.getvalue()))).convert("RGB").getpixel((5, 5))) > 250)
	with um.patch.object(frappe, "throw", _nem):
		try:
			K.nen(b"\xff\xd8\xffhong")
			dung("ảnh hỏng phải báo", False)
		except Nem as e:
			dung("ảnh hỏng", "Không đọc được ảnh" in str(e))


def _gui(kq=None, cu=None, b=PDF, ten="Báo giá.pdf", khoa="K1", kenh="facebook", chan="", sau=None):
	"""Chạy gui_tep với cửa gửi giả. Trả (kết quả hoặc câu lỗi, việc đã làm)."""
	viec = {"cat": [], "bo": [], "gui": [], "dat": []}

	def gv(dt, loc, cot=None, *a, **k):
		if dt == H.DT_HT:
			return Doi(name="HT-1", kenh=kenh)
		if isinstance(loc, dict):
			return Doi(cu) if cu else None
		return sau

	def gtk(*a, **k):
		viec["gui"].append((a, k.get("goi")))
		return kq or {"ok": 1, "tin": "T1", "loi": ""}

	db = um.Mock(get_value=gv, set_value=lambda *a, **k: viec["dat"].append(a))
	with um.patch.object(frappe, "db", db, create=True), um.patch.object(frappe, "throw", _nem), um.patch.object(H, "cd", lambda: Doi({})), \
			um.patch.object(H, "gui_trong_khoa", gtk), um.patch.object(H, "kiem_truoc_gui", lambda *a: chan), um.patch.object(H.P, "qua_pancake", lambda c, k: False), \
			um.patch.object(K, "_cat", lambda ht, b, ten: viec["cat"].append(ten) or Doi(name="F1", file_url="/files/x.pdf")), \
			um.patch.object(K, "_bo", lambda n: viec["bo"].append(n)), um.patch("frappe.utils.get_url", lambda u: "https://a.vi-du" + u, create=True):
		try:
			return K.gui_tep("HT-1", b, ten, khoa, "sales@vi-du.test"), viec
		except Nem as e:
			return str(e), viec


@ca("v1093 gửi được: cất một tệp, tin ghi link, đi qua cửa gửi chung với đúng khoá; tệp giữ lại cho Sales xem")
def _gui_duoc():
	kq, v = _gui()
	(a, goi), = v["gui"]
	la("khoá, nguồn", (a[2], a[3], a[4]), ("Sales", "sales@vi-du.test", "K1"))
	la("tin", (goi["loai"], goi["tep"], goi["msg"]["vgb_tep"]["loai"], goi["msg"]["vgb_tep"]["b"]), ("Tệp", "https://a.vi-du/files/x.pdf", "tai_lieu", PDF))
	la("không xoá", (len(v["cat"]), v["bo"], kq["tep"]), (1, [], "https://a.vi-du/files/x.pdf"))


@ca("v1093 bấm lại: khoá đã gửi, đang gửi hay chưa rõ thì KHÔNG cất thêm tệp, KHÔNG mang tệp đi gửi; khoá Lỗi thì gửi lại được")
def _bam_lai():
	for tt in ("Đã gửi", "Đang gửi", "Chưa rõ"):
		kq, v = _gui(cu={"trang_thai": tt, "loai": "Tệp", "noi_dung": "[Tệp đính kèm]", "tep": "U"})
		la(tt, (v["cat"], [g for a, g in v["gui"]], kq["tep"]), ([], [None], "U"))
	kq, v = _gui(cu={"trang_thai": "Lỗi", "loai": "Tệp", "noi_dung": "", "tep": ""})
	la("Lỗi gửi lại", (len(v["cat"]), v["gui"][0][1]["loai"]), (1, "Tệp"))


@ca("v1093 kênh từ chối thì bỏ tệp vừa cất; chưa rõ thì giữ; hai lượt cùng lúc thì bỏ bản thừa")
def _tu_choi():
	kq, v = _gui(kq={"ok": 0, "tin": "T1", "loi": "Từ chối"}, sau="https://a.vi-du/files/x.pdf")
	la("bỏ tệp, xoá link chết", (v["bo"], v["dat"]), (["F1"], [(H.DT_TIN, "T1", "tep", "")]))
	kq, v = _gui(kq={"ok": 0, "tin": "T1", "loi": "?", "chua_ro": 1})
	la("chưa rõ giữ tệp", (v["bo"], v["dat"]), ([], []))
	kq, v = _gui(kq={"ok": 1, "tin": "T1", "loi": "", "lap": 1}, sau="U-KIA")
	la("lặp", (v["bo"], kq["tep"], v["dat"]), (["F1"], "U-KIA", []))


@ca("v1093 chặn trước khi cất: tệp lạ, quá nặng, quá giờ được nhắn, thiếu khoá đều không cất và không gửi")
def _chan_truoc():
	for ten, k in (("lạ", {"b": b"MZ"}), ("nặng", {"b": PDF + b"0" * K.TRAN}), ("quá giờ", {"chan": "Quá 24 giờ"}), ("thiếu khoá", {"khoa": ""}), ("instagram word", {"kenh": "instagram", "b": b"PK\x03\x04", "ten": "a.docx"})):
		kq, v = _gui(**k)
		la(ten, (isinstance(kq, str), v["cat"], v["gui"]), (True, [], []))


@ca("v1093 đưa tới kênh: Pancake hai bước, tin mang mã tệp và không mang chữ; đưa tệp hỏng thì chắc chắn chưa gửi")
def _pancake():
	goi = []

	def gia(hong=None, ma="C1"):
		def f(pt, duong, tok, params=None, than=None, phien="v1", tep=None):
			goi.append((duong.rsplit("/", 1)[-1], than, tep))
			if hong is not None and len(goi) - 1 == hong:
				raise PT.LoiMang("mất phản hồi")
			return {"id": ma} if tep else {"success": True, "id": "m1"}
		return f

	h = Doi(kenh="facebook", ma_khach_kenh="9", pc_hoi_thoai="1_9")
	x = {"loai": "tai_lieu", "duoi": "pdf", "ten": "bao-gia.pdf", "url": "U", "b": PDF}
	with um.patch.object(H, "cd", lambda: Doi({})), um.patch.object(PT, "_khai", lambda c, k: ("1", "TOK")):
		with um.patch.object(PT, "_goi", gia()):
			K.gui_kenh(h, x, True)
		la("hai bước", [(g[1], bool(g[2])) for g in goi], [(None, True), ({"action": "reply_inbox", "content_ids": ["C1"]}, False)])
		la("tên khách thấy", goi[0][2]["file"], ("bao-gia.pdf", PDF, "application/pdf"))
		for ten, f, lop, so in (("hỏng lúc đưa tệp", gia(0), H.LoiGui, 1), ("không trả mã", gia(ma=""), H.LoiGui, 1), ("mất phản hồi lúc gửi tin", gia(1), H.LoiChuaRo, 2)):
			goi.clear()
			with um.patch.object(PT, "_goi", f):
				try:
					K.gui_kenh(h, x, True)
					dung(ten + " phải báo lỗi", False)
				except H.LoiGui as e:
					la(ten, (type(e), len(goi)), (lop, so))


@ca("v1093 Messenger đẩy thẳng tài liệu để khách thấy tên sạch; ảnh gửi theo link; Zalo OA đưa tệp lên trước")
def _kenh():
	ra = []
	h = Doi(kenh="facebook", ma_khach_kenh="9")
	x = {"loai": "tai_lieu", "duoi": "pdf", "ten": "bao-gia.pdf", "url": "U", "b": PDF}
	with um.patch.object(H, "_graph_trang", lambda *a, **k: ra.append(k) or {"message_id": "m"}), um.patch.object(H, "_gui_kenh", lambda h, chu, msg: ra.append(msg) or "z"), \
			um.patch.object(K, "_len_zalo", lambda kem: "MA"):
		la("mã tin", K.gui_kenh(h, x, False), "m")
		la("người nhận", (json.loads(ra[0]["form"]["recipient"]), ra[0]["tep"]["filedata"][0]), ({"id": "9"}, "bao-gia.pdf"))
		K.gui_kenh(h, dict(x, loai="anh", duoi="jpg"), False)
		la("ảnh theo link", ra[1]["attachment"]["payload"], {"url": "U"})
		K.gui_kenh(Doi(kenh="zalo", ma_khach_kenh="9"), x, False)
		la("zalo", ra[2]["attachment"], {"type": "file", "payload": {"token": "MA"}})


@ca("v1093 bench không gửi tệp ra ngoài: cờ kiểm thật chặn trước khi tới kênh")
def _chan_bench():
	with um.patch.object(H.frappe, "flags", Doi(vagabond_kiem_that=1), create=True), um.patch.object(K, "gui_kenh", _nem):
		try:
			H._gui_kenh(Doi(kenh="facebook"), "", {"vgb_tep": {}})
			dung("phải chặn", False)
		except H.LoiGui:
			pass


@ca("v1093 cửa gui: kiểm quyền trước khi đọc tệp; kênh từ chối thì báo lỗi, không đánh dấu đã trả lời")
def _cua():
	thu_tu = []
	yc = types.SimpleNamespace(files={"tep": types.SimpleNamespace(stream=io.BytesIO(PDF), filename="a.pdf")})
	from vagabond import gop_kenh

	def chay(kq, kiem=lambda *a: thu_tu.append("kiem")):
		del thu_tu[:]
		with um.patch.object(H, "_kiem", kiem), um.patch.object(frappe, "request", yc, create=True), um.patch.object(frappe, "throw", _nem), \
				um.patch.object(frappe, "session", Doi(user="s@vi-du.test"), create=True), um.patch.object(K, "gui_tep", lambda *a: thu_tu.append("gui") or kq), \
				um.patch.object(gop_kenh, "da_tra_loi", lambda *a: thu_tu.append("tra_loi")):
			try:
				return K.gui("HT-1", "K1")
			except Nem as e:
				return str(e)

	chay({"ok": 1})
	la("đúng thứ tự", thu_tu, ["kiem", "gui", "tra_loi"])
	la("từ chối", (chay({"ok": 0, "loi": "Kênh bận"}), thu_tu), ("Kênh bận", ["kiem", "gui"]))
	la("không có quyền", (chay({"ok": 1}, lambda *a: _nem("quyền")), thu_tu), ("quyền", []))


@ca("v1093 màn thật: chọn tệp thấy trước, gửi đúng thứ tự, lỗi giữ khoá, tệp quá 30 ngày có câu báo")
def _man():
	r = subprocess.run(["node", os.path.join(os.path.dirname(os.path.abspath(__file__)), "hanh_vi", "tep_khach_1087.js")], capture_output=True, text=True, timeout=60)
	la("node", r.stderr[-600:], "")
	la("mọi điều", [k for k, v in json.loads(r.stdout or '{"rong":0}').items() if v is not True], [])


@ca("v1093 xem ảnh to: bấm ảnh thì phóng tới chỗ vừa bấm, bấm lần nữa về vừa màn; dấu nhân, nền tối, Esc, nút quay lại đều đóng")
def _xem_anh():
	r = subprocess.run(["node", os.path.join(os.path.dirname(os.path.abspath(__file__)), "hanh_vi", "xem_anh_1087.js")], capture_output=True, text=True, timeout=60)
	la("node", r.stderr[-600:], "")
	la("mọi điều", [k for k, v in json.loads(r.stdout or '{"rong":0}').items() if v is not True], [])


def _hai_anh(vong_giua=None):
	"""Ảnh A Chưa rõ, rồi gửi ảnh B; vong_giua chạy khi B đang chờ kênh. Trả (kho, kết quả B, dòng A, dòng B)."""
	from vagabond.khung.kiem_thu.thu_hop_thu_729 import CD_BAT, Kho, Moi, _ht_mo

	kho = Kho(CD_BAT)
	_ht_mo(kho)
	kho.bang["Vagabond Hoi Thoai"]["HT-1"]["khoa"] = "facebook:PAGE1:U1"
	lan = []

	def kenh(h, c, msg=None):
		lan.append(1)
		if len(lan) == 1:
			raise H.LoiChuaRo("hết giờ")
		if vong_giua:
			vong_giua()
		raise H.LoiGui("Kênh từ chối")
	goi = {"loai": "Ảnh", "tep": "U", "msg": {}}
	return kho, kenh, goi, Moi


@ca("v1093 Codex #1069: tin vọng của ảnh A (Chưa rõ) tới lúc ảnh B đang gửi thì KHÔNG nhận nhầm là B; kênh từ chối B thì B là Lỗi")
def _vong_nham():
	import datetime as dt

	from vagabond.khung.kiem_thu.thu_hop_thu_729 import BAY_GIO

	def vong(ma, nd="[Ảnh]"):
		return H.ghi_tin(H.t._tin("facebook", "PAGE1", "U1", ma, "Ra", int((BAY_GIO - dt.timedelta(hours=7)).timestamp() * 1000), nd, loai="Ảnh", tep="https://k.vi-du/a.jpg"))

	kho, kenh, goi, Moi = _hai_anh(lambda: vong("mid-a"))
	with Moi(kho), um.patch.object(H, "_gui_kenh", kenh):
		a = H.gui_trong_khoa("HT-1", "[Ảnh]", "Sales", "s@x", "ka", goi=goi)
		b = H.gui_trong_khoa("HT-1", "[Ảnh]", "Sales", "s@x", "kb", goi=goi)
		bang = kho.bang["Vagabond Tin Nhan"]
		la("B không được nhận nhầm", (b["ok"], bang[b["tin"]]["trang_thai"], bang[a["tin"]]["trang_thai"]), (0, "Lỗi", "Chưa rõ"))
		so = len(bang)
		dung("lượt đọc sau: ảnh khách nhận được hiện thành dòng riêng, Sales thấy", bool(vong("mid-a")) and len(bang) == so + 1)
		la("A vẫn Chưa rõ, bấm lại không gửi nữa", (bang[a["tin"]]["trang_thai"], H.gui_trong_khoa("HT-1", "[Ảnh]", "Sales", "s@x", "ka", goi=goi).get("lap")), ("Chưa rõ", 1))


@ca("v1093 ảnh đã gửi xong: tin vọng tới trễ không đẻ dòng thứ hai")
def _vong_thuong():
	import datetime as dt

	from vagabond.khung.kiem_thu.thu_hop_thu_729 import BAY_GIO

	kho, _k, goi, Moi = _hai_anh()
	with Moi(kho), um.patch.object(H, "_gui_kenh", lambda *a: ""):
		H.gui_trong_khoa("HT-1", "[Ảnh]", "Sales", "s@x", "ka", goi=goi)
		H.ghi_tin(H.t._tin("facebook", "PAGE1", "U1", "mid-1", "Ra", int((BAY_GIO - dt.timedelta(hours=7)).timestamp() * 1000), "[Ảnh]", loai="Ảnh", tep="V"))
		la("một dòng", len(kho.bang["Vagabond Tin Nhan"]), 1)
