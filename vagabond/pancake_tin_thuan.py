# -*- coding: utf-8 -*-
"""v964 Chat tư vấn khách nhận tin Facebook, Instagram, TikTok (v979) qua Pancake: phần THUẦN.

Anh Việt 22/12/2026: chưa chờ được Meta duyệt ứng dụng thì mở thêm cửa lấy tin qua
API của Pancake, có công tắc chọn nhận từ Pancake hay từ Meta (từng kênh).

Tài liệu: developer.pancake.biz (openapi.yaml). Mỗi trang một mã truy cập
(page_access_token), quản trị trang lấy ở Pancake > Cài đặt trang > Công cụ,
ô "Public API access token".
  - GET v2 /pages/{trang}/conversations: 60 hội thoại mỗi trang, mới trước;
  - GET v1 /pages/{trang}/conversations/{ma}/messages: 30 tin mỗi lượt, mới trước;
  - POST cùng đường: {"action": "reply_inbox", "message": chữ}; HTTP 200 vẫn có thể
    là success=false.
Giờ Pancake trả là giờ UTC không ghi múi.

v979 (anh Việt 23/12/2026): giữ Pancake làm cầu nối tin nhắn lâu dài. Lấy thêm tên, ảnh đại
diện, giới tính, ngày sinh của khách (ho_so), và nhận thêm tin TikTok. TikTok chỉ có đường
Pancake, không có ô chọn nguồn; mã trang dạng ttm_ kèm chữ và số.

v1066 (anh Việt 26/12/2026): Zalo cá nhân của tiệm, cũng chỉ có đường Pancake. Mã trang pzl_ kèm số;
hội thoại một người là pzl_u_, nhóm là pzl_g_. Chỉ nhận hội thoại một người: xem bo_hoi_thoai.
"""

import datetime as _dt
import html
import re
from urllib.parse import quote

# v1144: Zalo riêng của một nhân viên, chỉ người đó xem được. Luật khoá ở chat_rieng.py.
RIENG = "zalo_rieng"
KENH = ("facebook", "instagram", "tiktok", "zalo_cn", RIENG)
TEN = {"facebook": "Facebook", "instagram": "Instagram", "tiktok": "TikTok", "zalo_cn": "Zalo cá nhân", RIENG: "Zalo riêng"}
NGUON = ("Meta", "Pancake")
# Tên ô trên Vagabond Cai Dat Hop Thu của từng kênh.
O = {
	"facebook": {"nguon": "fb_nguon", "trang": "pc_fb_trang", "ma": "pc_fb_ma", "tu": "pc_fb_tu", "moc": "pc_fb_moc"},
	"instagram": {"nguon": "ig_nguon", "trang": "pc_ig_trang", "ma": "pc_ig_ma", "tu": "pc_ig_tu", "moc": "pc_ig_moc"},
	# TikTok không có đường Meta nên không có ô nguồn: luôn là Pancake.
	"tiktok": {"nguon": "", "trang": "pc_tt_trang", "ma": "pc_tt_ma", "tu": "pc_tt_tu", "moc": "pc_tt_moc", "bat": ("tt_nhan", "tt_gui")},
	"zalo_cn": {"nguon": "", "trang": "pc_zcn_trang", "ma": "pc_zcn_ma", "tu": "pc_zcn_tu", "moc": "pc_zcn_moc", "bat": ("zcn_nhan", "zcn_gui")},
	RIENG: {"nguon": "", "trang": "pc_zcr_trang", "ma": "pc_zcr_ma", "tu": "pc_zcr_tu", "moc": "pc_zcr_moc", "bat": ("zcr_nhan", "zcr_gui")},
}
O_NGUON = tuple(O[k]["nguon"] for k in KENH if O[k]["nguon"])
O_TRANG = tuple(O[k]["trang"] for k in KENH)
O_MA = tuple(O[k]["ma"] for k in KENH)
TRANG_HT = 60
TRANG_TIN = 30
# Đọc lùi một chút so với mốc lần trước, tin trùng mã thì cửa ghi bỏ qua.
LUI_GIAY = 120
RE_TRANG = re.compile(r"^(igo_)?\d{5,30}$")
# Mã thật dài khoảng 40 ký tự. Chặn ở 80 để khoá hội thoại và mã hội thoại Pancake (ghép mã trang) vừa ô 140.
RE_TRANG_TT = re.compile(r"^ttm_[A-Za-z0-9_-]{5,76}$")
RE_TRANG_ZCN = re.compile(r"^pzl_\d{5,30}$")
GOC_ANH = "https://pages.fm/api/v1/pages/%s/avatar/%s"
# Tên ô khoá trên màn Pancake, để câu chỉ chỗ khớp chữ người dùng thấy.
TEN_O_MA = "Public API access token"


def qua_pancake(c, kenh):
	"""Kênh này đang nhận và gửi tin qua Pancake. Ô chưa từng lưu là Meta; TikTok, Zalo cá nhân chỉ có Pancake."""
	o = O.get(kenh)
	if o and not o["nguon"]:
		return True
	return bool(o) and str((c.get(o["nguon"]) if c else "") or "") == "Pancake"


def loi_trang(o, chu):
	"""Câu lỗi của ô mã trang, rỗng nếu đúng dạng. o: tên ô."""
	if o == O["tiktok"]["trang"]:
		return "" if RE_TRANG_TT.match(chu) else "Mã trang TikTok trên Pancake bắt đầu bằng ttm_, chép nguyên từ địa chỉ trang Pancake."
	if o in (O["zalo_cn"]["trang"], O[RIENG]["trang"]):
		return "" if RE_TRANG_ZCN.match(chu) else "Mã trang Zalo trên Pancake gồm pzl_ và dãy số, chép nguyên từ địa chỉ trang Pancake."
	return "" if RE_TRANG.match(chu) else "Mã trang trên Pancake chỉ gồm chữ số (Instagram có igo_ đứng trước)."


def ma_kenh(trang):
	"""Mã kênh lưu trên hội thoại, cùng dạng Meta gửi: bỏ tiền tố igo_ của Pancake,
	để đổi nguồn tin mà khách cũ không thành hội thoại mới."""
	t = str(trang or "").strip()
	return t[4:] if t.startswith("igo_") else t


def _bo_trang(ma, trang):
	"""Mã khách không kèm mã trang: Pancake có lúc ghép "<trang>_<khách>"."""
	ma = str(ma or "")
	for dau in (str(trang or ""), ma_kenh(trang)):
		if dau and ma.startswith(dau + "_"):
			ma = ma[len(dau) + 1:]
	return ma[4:] if ma.startswith("igo_") else ma


def ma_khach(ht, trang):
	"""Mã khách trên kênh (PSID) của một hội thoại Pancake, "" nếu không chắc."""
	ht = ht or {}
	if ma_nhom(ht):
		return ma_nhom(ht)
	cua_trang = {str(trang or ""), ma_kenh(trang)}
	ung = [ht.get("from_psid"), (ht.get("page_customer") or {}).get("psid")]
	ung += [(k or {}).get("fb_id") for k in ht.get("customers") or []]
	ung += [(ht.get("from") or {}).get("id"), ht.get("id")]
	for x in ung:
		m = _bo_trang(x, trang)
		if m and m not in cua_trang:
			return m
	return ""


def ten_khach(ht, trang):
	ht = ht or {}
	ma = ma_khach(ht, trang)
	for k in ht.get("customers") or []:
		if _bo_trang((k or {}).get("fb_id"), trang) == ma and k.get("name"):
			return str(k["name"])[:140]
	tu = ht.get("from") or {}
	if _bo_trang(tu.get("id"), trang) == ma and tu.get("name"):
		return str(tu["name"])[:140]
	return str((ht.get("page_customer") or {}).get("name") or "")[:140]


def _gioi_tinh(x):
	return {"male": "Nam", "nam": "Nam", "female": "Nữ", "nữ": "Nữ"}.get(str(x or "").strip().lower(), "")


def _ngay_sinh(x):
	"""{date, month, year} hoặc 'YYYY-MM-DD' (phần chưa biết là 0) -> '05/03/1990', '05/03', hoặc ""."""
	if isinstance(x, dict):
		ds = [x.get("year"), x.get("month"), x.get("date")]
	else:
		m = re.match(r"^(\d{4})-(\d\d)-(\d\d)", str(x or ""))
		ds = m.groups() if m else (0, 0, 0)
	try:
		nam, thang, ngay = (int(v or 0) for v in ds)
		# Năm chưa biết vẫn giữ ngày tháng; 2000 là năm nhuận để 29/02 không bị bỏ.
		_dt.date(nam or 2000, thang, ngay)
	except (TypeError, ValueError):
		return ""
	return "%02d/%02d" % (ngay, thang) + ("/%d" % nam if 1900 <= nam <= _dt.date.today().year else "")


def anh_khach(trang, khach):
	"""Địa chỉ ảnh đại diện Pancake giữ cho khách của trang. Ảnh của chính kênh có hạn vài ngày rồi
	hỏng, địa chỉ này thì không."""
	return GOC_ANH % (quote(str(trang), safe=""), quote(str(khach), safe="=")) if trang and khach else ""


def ho_so(ht, goi, trang, khach=""):
	"""Hồ sơ khách từ hội thoại (ht) và lời trả đường đọc tin (goi): {ten, anh, gioi_tinh, ngay_sinh},
	thiếu gì thì để rỗng. khach: mã khách đã biết (hội thoại cũ, không có ht)."""
	ht, goi = ht if isinstance(ht, dict) else {}, goi if isinstance(goi, dict) else {}
	khach = khach or ma_khach(ht, trang)
	if not khach:
		return {}
	cac = [k for g in (goi, ht) for k in (g.get("customers") or []) if isinstance(k, dict)]
	dung = [k for k in cac if _bo_trang(k.get("fb_id"), trang) == khach]
	rieng = dung[0] if dung else {}
	tu = goi.get("conv_from") if isinstance(goi.get("conv_from"), dict) else {}
	ten = next((str(k["name"]) for k in dung if k.get("name")), "") or ten_khach(ht, trang)
	if not ten and _bo_trang(tu.get("id"), trang) == khach:
		ten = str(tu.get("name") or "")
	nha = rieng.get("personal_info") if isinstance(rieng.get("personal_info"), dict) else {}
	ra = {"ten": ten.strip()[:140], "anh": anh_khach(trang, khach), "gioi_tinh": _gioi_tinh(goi.get("gender") or nha.get("gender")),
		"ngay_sinh": _ngay_sinh(goi.get("birthday") or rieng.get("birthday"))}
	if la_zalo_cn(trang):
		nguoi = [x for x in ((ht.get("from") or {}), tu, rieng) if isinstance(x, dict)]
		anh = next((str(x["avatar_url"]) for x in nguoi if str(x.get("avatar_url") or "").startswith("https://")), "")
		so = so_zalo(ht)
		ra.update({"anh": anh or ra["anh"]}, **({"sdt": so} if so else {}))
	return ra


def la_zalo_cn(trang):
	return str(trang or "").startswith("pzl_")


def so_zalo(ht):
	"""Số điện thoại Zalo của người nhắn (bạn bè mới có), dạng 0xxxxxxxxx, rỗng nếu không có."""
	from vagabond.lib import sdt

	tu = (ht or {}).get("from")
	return sdt((tu if isinstance(tu, dict) else {}).get("phone_number") or "")


def la_nhom(ma):
	"""v1082 THUẦN, MỘT nguồn: mã khách trên kênh (ma_khach_kenh) là của một nhóm chat Zalo, không phải một người."""
	return str(ma or "").startswith("pzl_g_")


def ma_nhom(ht):
	"""Mã nhóm của hội thoại Pancake, "" nếu không CHẮC là nhóm: mã hội thoại, mã người gửi và cờ nhóm phải cùng nói vậy."""
	tu = (ht or {}).get("from")
	tu = tu if isinstance(tu, dict) else {}
	return str(tu["id"]) if tu.get("is_group") and la_nhom(tu.get("id")) and la_nhom((ht or {}).get("id")) else ""


def bo_hoi_thoai(kenh, ht, trang):
	"""Zalo cá nhân: nhận hội thoại CHẮC là với một người, hoặc chắc là một nhóm chat (anh Việt 26/12/2026: "Nhóm chat cũng
	phải vào"). Cuộc nhắn với chính mình và khuôn lạ (Pancake đổi cách ghi, không rõ người hay nhóm) thì bỏ.
	Zalo riêng cũng nhận nhóm (anh Việt 28/12/2026: "nhóm chat cũng cho vào luôn"), vẫn chỉ chủ số Zalo xem được."""
	if kenh not in ("zalo_cn", RIENG) or ma_nhom(ht):
		return False
	ht = ht or {}
	tu = ht.get("from") if isinstance(ht.get("from"), dict) else {}
	if tu.get("is_group") or any((k or {}).get("is_group_customer") for k in ht.get("customers") or []):
		return True
	khach = ma_khach(ht, trang)
	return not (str(ht.get("id") or "").startswith("pzl_u_") and khach.startswith("pzl_u_")) or khach[6:] == str(trang)[4:]


# Zalo cá nhân: lượt thả cảm xúc và dòng Zalo nhắc sinh nhật không phải tin khách nhắn, không được tính là chờ trả lời.
KHONG_PHAI_TIN = ("reaction", "pzl_chat_recommended")


def khong_phai_tin(m):
	return any(isinstance(a, dict) and str(a.get("type") or "").lower() in KHONG_PHAI_TIN for a in m.get("attachments") or [])


def giay_utc(s):
	"""'2026-12-22T03:04:05.123456' (UTC không ghi múi) hoặc có Z, +07:00 -> giây; hỏng thì 0."""
	s = str(s or "").strip().replace(" ", "T")
	if not s:
		return 0
	if s.endswith("Z"):
		s = s[:-1] + "+00:00"
	m = re.match(r"^(\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d)(\.\d+)?([+-]\d\d:?\d\d)?$", s)
	if not m:
		return 0
	mui = m.group(3) or "+00:00"
	if ":" not in mui:
		mui = mui[:3] + ":" + mui[3:]
	try:
		d = _dt.datetime.fromisoformat(m.group(1) + mui)
	except ValueError:
		return 0
	return d.timestamp() + float(m.group(2) or 0)


def chu_tin(m):
	"""Chữ của tin: ưu tiên bản gốc; bản hiển thị có thể mang thẻ HTML."""
	goc = m.get("original_message")
	if goc:
		return str(goc).strip()
	s = re.sub(r"(?i)<br\s*/?>|</(div|p)>", "\n", str(m.get("message") or ""))
	return html.unescape(re.sub(r"<[^>]*>", "", s)).strip()


def la_tin_trang(m, trang):
	"""Tin do Trang gửi: người gửi là trang, hoặc có mã nhân viên, máy tự gửi."""
	tu = m.get("from") or {}
	if str(tu.get("id") or "") in (str(trang), ma_kenh(trang)) or (la_zalo_cn(trang) and str(tu.get("id") or "") == "pzl_u_" + str(trang)[4:]):
		return True
	return any(tu.get(k) for k in ("admin_id", "uid", "ai_generated", "is_automated"))


def _tep(a):
	return str(((a.get("video_data") or {}).get("url")) or a.get("url") or a.get("link") or "")


# v1025 (anh Việt 24/12/2026): tin tiệm gửi từ Pancake hiện "[Tin khác]". Pancake trả đính kèm
# loại "link" (thẻ chuyển khoản, liên kết, có tên) và "instagram_story_reply" (trả lời story,
# mang story_link.url). Ghi chữ đọc được thay cho "[Tin khác]".
LOAI_LIEN_KET = ("link", "share", "template", "fallback")
LOAI_STORY = {"instagram_story_reply": "[Trả lời tin story]", "story_reply": "[Trả lời tin story]",
	"reply_to_story": "[Trả lời tin story]", "story_mention": "[Nhắc tiệm trong tin story]",
	"instagram_story_mention": "[Nhắc tiệm trong tin story]"}


# v1085: khách bấm Trả lời một tin cũ thì Pancake kèm tin đó ở đây.
LOAI_TRICH = "replied_message"


def dinh_kem(a):
	"""Một đính kèm Pancake -> (loại, chữ, đường dẫn) để ghi tin."""
	from vagabond import hop_thu_thuan as t

	kieu = str(a.get("type") or "").lower()
	if kieu in LOAI_STORY:
		return "Khác", LOAI_STORY[kieu], str((a.get("story_link") or {}).get("url") or _tep(a))
	if kieu in LOAI_LIEN_KET:
		ten = " ".join(str(a.get("name") or a.get("title") or "").split())[:300]
		return "Khác", ("[Liên kết] " + ten) if ten else "[Liên kết]", _tep(a)
	loai = t._loai_tep("video" if "video" in kieu else kieu)
	return loai, t._chu_tep(loai), _tep(a)


def tin_goc(kenh, trang, m, nhom=False):
	"""v1085: tin khách đang trả lời. Pancake để trong đính kèm loại replied_message (mã, người nhắn, chữ, ảnh của tin gốc);
	trả lời story nằm ở đính kèm loại riêng. Mọi kênh cùng một dạng."""
	from vagabond import hop_thu_thuan as t, trich_tin

	for a in m.get("attachments") or []:
		if not isinstance(a, dict):
			continue
		if a.get("type") == LOAI_TRICH:
			tep = [dinh_kem(b) for b in a.get("attachments") or [] if isinstance(b, dict)]
			anh = [x[2] for x in tep if x[0] == "Ảnh"]
			ra = la_tin_trang(a, trang)
			ten = str((a.get("from") or {}).get("name") or "") if nhom and not ra else ""
			return trich_tin.trich(t.khoa_tin(kenh, a["id"]) if a.get("id") else "", ("Ra" if ra else "Vào") if a.get("from") else "", ten,
				chu_tin(a) or (tep[0][1] if tep and not anh else ""), anh[0] if anh else "", len(anh))
		if str(a.get("type") or "").lower() in LOAI_STORY and "reply" in str(a["type"]).lower():
			return trich_tin.trich(chieu="Ra", chu=trich_tin.CHU_STORY, anh=dinh_kem(a)[2])
	return {}


def doc_tin(kenh, trang, ht, ds_tin, tu_giay):
	"""Tin Pancake của MỘT hội thoại -> khuôn ghi_tin của hop_thu_khach, cũ trước.

	Bỏ: bình luận, tin đã gỡ, tin trước lúc bật (tu_giay), dòng báo của hệ thống Pancake."""
	from vagabond import hop_thu_thuan as t

	khach = ma_khach(ht, trang)
	if not khach:
		return []
	ten = ten_khach(ht, trang)
	nhom = la_nhom(khach)
	qc = next((str(x) for x in (ht or {}).get("ad_ids") or [] if x), "")
	ra = []
	for m in ds_tin or []:
		luc = giay_utc(m.get("inserted_at"))
		if not m.get("id") or m.get("is_removed") or luc < tu_giay or str(m.get("type") or "INBOX") != "INBOX" or khong_phai_tin(m):
			continue
		tep = [a for a in m.get("attachments") or [] if isinstance(a, dict) and a.get("type") != "system_message"]
		chu = chu_tin(m)
		if not chu and not tep:
			continue
		# v1085: tin gốc được trích không phải tệp của tin này.
		tep = [a for a in tep if a.get("type") != LOAI_TRICH] or ([] if chu else [{}])
		chung = {"quang_cao": qc, "ten": ten, "trich": tin_goc(kenh, trang, m, nhom)}
		chieu = "Ra" if la_tin_trang(m, trang) else "Vào"
		ms = int(luc * 1000)
		# v1082: trong nhóm phải biết ai nhắn; tin của tiệm thì đã có tên Sales hay "Gửi từ Pancake".
		tu = m.get("from") if isinstance(m.get("from"), dict) else {}
		chung["nguoi_gui"] = str(tu.get("name") or tu.get("displayName") or "Thành viên nhóm") if nhom and chieu == "Vào" else ""
		if chu:
			ra.append(t._tin(kenh, ma_kenh(trang), khach, m["id"], chieu, ms, chu, "Chữ", "", **chung))
		for i, a in enumerate(tep):
			# TikTok gửi video chia sẻ với loại riêng (embed_ttm_video).
			loai, chu_tep, duong = dinh_kem(a)
			if chu and loai == "Khác":
				continue
			ra.append(t._tin(kenh, ma_kenh(trang), khach, "%s#%d" % (m["id"], i) if (chu or i) else m["id"], chieu, ms,
				chu_tep, loai, duong, **chung))
	return sorted(ra, key=lambda x: x["luc_ms"])


def kiem_nguon(c, thay):
	"""Câu lỗi khi một kênh chọn Pancake mà thiếu mã trang hoặc mã truy cập. c: đọc giá trị
	SAU khi ghi (hàm lấy theo tên ô). TikTok, Zalo không có ô nguồn: xét khi bật Nhận hoặc Trả lời."""
	loi = []
	rieng = c(O[RIENG]["trang"])
	if rieng and rieng == c(O["zalo_cn"]["trang"]):
		loi.append("Zalo cá nhân và Zalo riêng đang khai cùng một Mã trang. Mỗi số Zalo chỉ khai ở một kênh.")
	for k, ten in TEN.items():
		o = O[k]
		dung = str(c(o["nguon"]) or "") == "Pancake" if o["nguon"] else any(str(c(x) or 0) == "1" for x in o["bat"])
		if dung and not (c(o["trang"]) and c(o["ma"])):
			loi.append("%s nhận tin từ Pancake cần đủ Mã trang và Mã truy cập trang của Pancake." % ten)
		if dung and k == RIENG and not c("zcr_chu"):
			loi.append("Zalo riêng cần chọn chủ số Zalo trước khi bật.")
	return loi


def goi_the_mon(mon, chu_kem=""):
	"""Gửi món qua Pancake: API không nhận thẻ có nút, mỗi món một tin chữ kèm link đặt."""
	from vagabond import hop_thu_thuan as t

	ra = []
	chu_kem = str(chu_kem or "").strip()
	if chu_kem:
		ra.append({"vai": "chu", "loai": "Chữ", "chu": chu_kem, "the": [], "msg": {"text": chu_kem}})
	for i, m in enumerate(mon or []):
		chu = "\n".join(x for x in (t.tieu_de_the(m), t.phu_the(m), ("%s: %s" % (t.NUT_WEB, m["link"])) if m.get("link") else "") if x)
		ra.append({"vai": "mon:%d" % i, "loai": "Thẻ món", "chu": chu, "the": [t.the_hien(m)], "msg": {"text": chu}})
	return ra


def tu_choi_rieng(ma_http, j):
	"""Pancake từ chối đúng yêu cầu này (hội thoại đã xoá, mã lạ), không phải lỗi mạng, khoá hay quá lượt:
	hỏi lại cũng vậy."""
	j = j if isinstance(j, dict) else {}
	return 200 <= ma_http < 500 and ma_http not in (401, 403, 408, 429) and j.get("error_code") not in (102, 105, 190)


def loi_pancake(ma_http, j):
	"""Câu cho người dùng từ một phản hồi hỏng, rỗng nếu thành công."""
	j = j if isinstance(j, dict) else {}
	if ma_http == 200 and j.get("success") is not False and not j.get("error_code"):
		return ""
	if ma_http in (401, 403) or j.get("error_code") in (102, 105, 190):
		return "Pancake không nhận Mã truy cập trang. Lấy lại mã ở Pancake, Cài đặt trang, Công cụ, ô %s rồi dán vào Kết nối kênh." % TEN_O_MA
	if ma_http == 429:
		return "Pancake đang giới hạn lượt gọi. Chờ một phút rồi thử lại."
	if ma_http >= 500:
		return "Máy chủ Pancake đang trục trặc (mã %s). Thử lại sau ít phút." % ma_http
	chu = str(j.get("message") or "").strip()[:200]
	return "Pancake chưa nhận yêu cầu%s." % (": " + chu.rstrip(".") if chu else " (mã %s)" % ma_http)
