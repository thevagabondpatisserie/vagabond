# -*- coding: utf-8 -*-
"""v1239 Soát phiếu hoàn tiền trước khi Kế toán chuyển: phép THUẦN (không chạm Frappe).

Anh Việt 30/12/2026: "Máy can thiệp luôn để soát được không? Bắt nối bằng chứng với chat trong Madeleine chưa?", rồi
chọn "Máy tự nối, thiếu thì nhắc": hệ thống tự tìm đoạn chat, so tiền, so tài khoản, nêu điểm cần xem. KHÔNG chặn Sales
gửi, KHÔNG duyệt hay chi thay ai.

Năm điểm: tiền khách đã trả, loại phiếu, khách nhắn trong chat, tài khoản nhận, hoàn trùng."""

import re
import unicodedata

from vagabond.hop_thu_thuan import TU_KHIEU_NAI, _co_tu, _la_so_dien_thoai, bo_dau
from vagabond.huy_don_thuan import doc_tai_khoan, y_huy

DAT, XEM, NHAC = "Dat", "Can xem", "Nhac"
NHAN = {DAT: "Nên chi", XEM: "Cần xem"}

LOAI_DU, LOAI_HUY_NHAP, LOAI_HUY_PANCAKE = "Tien nop thua", "Huy don chua ghi so", "Huy don Pancake"
TEN_NGUON = (("sepay", "chuyển khoản"), ("onepay", "OnePay"), ("the", "quẹt thẻ"), ("tien_mat", "tiền mặt quầy ghi"))
# Sai số làm tròn cho phép khi so hai số tiền.
SAI = 1
DOAN_TOI_DA = 12


def vnd(v):
	return "{:,.0f}".format(float(v or 0)).replace(",", ".") + " đ"


def duoi(so):
	"""Bốn số cuối của một số tài khoản: câu soát không bao giờ in đủ số."""
	x = re.sub(r"\D", "", str(so or ""))
	return "…" + x[-4:] if x else ""


# ---------------------------------------------------------------- tiền đã nhận ngoài SePay, OnePay

def tien_the_cua_don(dong, cua_hd_khac=0):
	"""Tiền khách quẹt thẻ cho một hoá đơn theo báo cáo máy cà thẻ: các dòng đã nối, trừ dòng hoàn thẻ.
	cua_hd_khac: phần của hoá đơn khác trả CHUNG một lần quẹt (cùng mã chuẩn chi), không phải tiền dư của đơn này."""
	tong = 0.0
	for d in dong or []:
		so = float(d.get("tien_hang") or 0)
		tong += -abs(so) if d.get("loai") == "hoan" else so
	return max(0.0, round(tong - float(cua_hd_khac or 0), 0))


def tien_mat_quay(pt, dong, tong, da_thay):
	"""Tiền mặt quầy ghi đã thu. Đơn trả nhiều cách: đúng dòng Tiền mặt. Đơn chỉ ghi Tiền mặt: cả tờ, nhưng khi sao kê
	hay bảng kê thẻ đã thấy tiền của đơn thì không cộng, vì đó là phương thức ghi nhầm chứ không phải khách trả hai lần."""
	if dong:
		return round(sum(float(d.get("so_tien") or 0) for d in dong if str(d.get("pt") or "").strip() == "Tiền mặt"), 0)
	if str(pt or "").strip() == "Tiền mặt" and float(da_thay or 0) <= 0.5:
		return round(float(tong or 0), 0)
	return 0.0


# ---------------------------------------------------------------- đọc chat

_HOAN = re.compile(r"\bhoan (?:\w+ ){0,3}?(?:tien|coc|thua|du)\b|\b(?:tra|chuyen|ck) (?:\w+ )?lai (?:\w+ ){0,3}?(?:tien|coc|thua|du)\b|"
	r"\b(?:tien|phan) (?:bi )?(?:thua|du)\b|\brefund\b")
_DOI = re.compile(r"\bdoi (?:lai|(?:\w+ ){0,2}?(?:banh|mon|mau|size|vi|loai))\b")
_KHONG_HOAN = re.compile(r"\b(?:khong|ko|k|khoi|dung)(?: can| phai)* hoan\b")


def y_xin(chu):
	"""Tin khách có xin đổi, huỷ, hoàn tiền hay phản ánh bánh không."""
	chu = unicodedata.normalize("NFC", " ".join(str(chu or "").split()))
	tho = bo_dau(chu).lower()
	if y_huy(chu) or _co_tu(tho, TU_KHIEU_NAI):
		return True
	if _HOAN.search(tho) and not _KHONG_HOAN.search(tho):
		return True
	# "đợi bánh", "đôi" bỏ dấu cũng thành "doi": tin có dấu thì phải thấy đúng chữ đổi.
	return bool(_DOI.search(tho)) and ("đổi" in chu.lower() or tho == chu.lower())


def co_so_tien(chu, so):
	"""Tin có nhắc đúng số tiền này không (412.000, 412,000, 412000, 412k)."""
	n = int(round(float(so or 0)))
	if n <= 0:
		return False
	mau = "[.,]?".join("{:,}".format(n).split(","))
	if n % 1000 == 0:
		mau += r"|%d ?k\b" % (n // 1000)
	return bool(re.search(r"(?<![\d.,])(?:%s)(?![\d]|[.,]\d)" % mau, str(chu or "").lower()))


def tim_doan(tins, so_tien):
	"""Đoạn chat làm căn cứ. tins: [{khach, loai, chu, luc}] CŨ TRƯỚC. Trả {y, so, luc, doan}: khách có xin không, có ai nhắc
	đúng số tiền không, giờ tin khách xin, và các tin quanh hai chỗ đó."""
	tins = list(tins or [])
	chu_ = lambda x: x.get("chu") if x.get("loai") == "Chữ" else ""
	y = [i for i, x in enumerate(tins) if x.get("khach") and y_xin(chu_(x))]
	so = [i for i, x in enumerate(tins) if co_so_tien(chu_(x), so_tien)]
	moc = y[-1:] + so[-1:]
	lay = sorted({j for i in moc for j in range(max(0, i - 2), min(len(tins), i + 3))})[-DOAN_TOI_DA:]
	return {"y": bool(y), "so": bool(so), "luc": tins[y[-1]].get("luc") if y else "",
		"doan": [dict(tins[j], dam=1 if j in moc else 0) for j in lay]}


def _cum_so(chu):
	lien = re.sub(r"(?<=\d)[ .\-](?=\d)", "", str(chu or ""))
	return set(re.findall(r"\d+", lien)) | set(re.findall(r"\d+", str(chu or "")))


def so_tai_khoan(so_tk, tins, tra_nh):
	"""Tài khoản trên phiếu so với tin khách. tins CŨ TRƯỚC. Trả (kết quả, số khách nhắn): khop, lech, anh, khong.
	Số tài khoản trùng dạng số điện thoại thì chỉ nhận khi khách nói rõ đó là tài khoản: khách nhắn số liên hệ là chuyện thường."""
	so_tk = re.sub(r"\D", "", str(so_tk or ""))
	khach = [x for x in tins or [] if x.get("khach")]
	chu = [x for x in khach if x.get("loai") == "Chữ"]
	doc = doc_tai_khoan([{"chu": x.get("chu"), "luc": x.get("luc")} for x in reversed(chu)], tra_nh) or {}
	# Số khách nhắn MỚI NHẤT quyết định: khách đổi tài khoản thì số cũ còn trong chat không được tính là khớp.
	if doc.get("so_tk"):
		return ("khop" if doc["so_tk"] == so_tk else "lech"), doc["so_tk"]
	if so_tk and not _la_so_dien_thoai(so_tk) and any(so_tk in _cum_so(x.get("chu")) for x in chu):
		return "khop", so_tk
	return ("anh" if any(x.get("loai") == "Ảnh" for x in khach) else "khong"), ""


def cung_ten(a, b):
	"""Tên chủ tài khoản và tên khách là một: đủ mọi chữ của tên ngắn nằm trong tên dài, ít nhất hai chữ."""
	bo = {"ms", "mr", "mrs", "chi", "anh", "c", "a"}
	x, y = ({t for t in re.findall(r"[a-z]+", bo_dau(unicodedata.normalize("NFC", str(v or ""))).lower())} - bo for v in (a, b))
	nho, lon = sorted((x, y), key=len)
	return len(nho) >= 2 and nho <= lon


# ---------------------------------------------------------------- xếp kết quả

def _dong(ma, ten, muc, cau, ngan=""):
	return {"ma": ma, "ten": ten, "muc": muc, "cau": cau, "ngan": ngan if muc == XEM else ""}


def _tien(x):
	ng, nhan, so, tong = x.get("nguon") or {}, float(x.get("nhan") or 0), float(x["so_tien"]), float(x.get("tong") or 0)
	co = [(ten, float(ng.get(k) or 0)) for k, ten in TEN_NGUON if float(ng.get(k) or 0) > 0.5]
	ke = "Khách đã trả %s%s" % (vnd(nhan), " (%s)" % ", ".join("%s %s" % (t, vnd(s)) if len(co) > 1 else t for t, s in co) if co else "")
	ten = "Tiền khách đã trả"
	if nhan <= 0.5:
		return _dong("tien", ten, XEM, "Chưa thấy tiền của khách trên sao kê và bảng kê thẻ.", "chưa thấy tiền khách trả")
	if x["loai"] == LOAI_DU:
		du = nhan - tong
		if so > du + SAI:
			return _dong("tien", ten, XEM, "%s, đơn %s, phần dư %s, ít hơn số xin chuyển." % (ke, vnd(tong), vnd(max(0, du))), "số chuyển lớn hơn phần dư")
		if float(ng.get("tien_mat") or 0) > 0.5:
			return _dong("tien", ten, XEM, "%s, đơn %s. Phần dư có tính tiền mặt quầy ghi, kiểm lại với quầy." % (ke, vnd(tong)), "phần dư có tiền mặt")
		return _dong("tien", ten, DAT, "%s, đơn %s, dư %s." % (ke, vnd(tong), vnd(du)))
	if so > nhan + SAI:
		return _dong("tien", ten, XEM, "%s, ít hơn số xin hoàn %s." % (ke, vnd(so)), "số hoàn lớn hơn tiền đã nhận")
	if co and all(t == TEN_NGUON[3][1] for t, _s in co):
		return _dong("tien", ten, NHAC, "%s, không có sao kê để đối chiếu." % ke)
	return _dong("tien", ten, DAT, ke + ".")


def trung_phan_du(so_tien, nhan, tong):
	"""Số xin hoàn đúng bằng phần khách trả dư: việc của nút Chuyển lại tiền dư, không phải trả hàng. Một nguồn cho phiếu và form Sales."""
	du = float(nhan or 0) - float(tong or 0)
	return du > 0.5 and abs(float(so_tien or 0) - du) <= SAI


def _loai(x):
	ten = "Loại phiếu"
	if x["loai"] == LOAI_DU:
		return _dong("loai", ten, DAT, "Tiền nộp thừa, doanh thu giữ nguyên.")
	if x["loai"] in (LOAI_HUY_NHAP, LOAI_HUY_PANCAKE):
		return _dong("loai", ten, DAT, "Đơn huỷ, chưa ghi doanh thu.")
	if trung_phan_du(x["so_tien"], x.get("nhan"), x.get("tong")):
		return _dong("loai", ten, XEM, "Số xin hoàn đúng bằng tiền khách trả dư. Từ chối phiếu này, Sales lập lại bằng nút Chuyển lại tiền dư, "
			"nếu không doanh thu bị giảm sai.", "chọn nhầm nút, đây là tiền dư")
	return _dong("loai", ten, DAT, "Trả hàng, doanh thu giảm %s." % vnd(x["so_tien"]))


def _chat(x):
	c, ten = x.get("chat") or {}, "Khách nhắn trong chat"
	if not c.get("co"):
		return _dong("chat", ten, XEM, "Không tìm thấy chat của khách trong Madeleine. Xem ảnh đính kèm.", "chưa có chat của khách")
	if c.get("y"):
		return _dong("chat", ten, DAT, "Khách nhắn xin đổi, huỷ, hoàn tiền hoặc phản ánh lúc %s." % c.get("luc"))
	if c.get("so"):
		return _dong("chat", ten, XEM, "Chat có nhắc đúng %s nhưng chưa thấy khách xin hoàn." % vnd(x["so_tien"]), "khách chưa nhắn xin hoàn")
	return _dong("chat", ten, XEM, "Có chat của khách, chưa thấy tin xin đổi, huỷ hay hoàn tiền.", "khách chưa nhắn xin hoàn")


def _tai_khoan(x):
	k, ten = x.get("tk") or {}, "Tài khoản nhận"
	if k.get("kq") == "khop":
		return _dong("tk", ten, DAT, "Đúng số khách nhắn trong chat (%s)." % duoi(k.get("so")))
	if k.get("kq") == "lech":
		return _dong("tk", ten, XEM, "Khách nhắn số %s, phiếu ghi số %s." % (duoi(k.get("so")), duoi(x.get("so_tk"))), "tài khoản khác số khách nhắn")
	if k.get("da_tra"):
		return _dong("tk", ten, DAT, "Tài khoản đã hoàn cho khách này lần trước (%s)." % duoi(x.get("so_tk")))
	anh = "Khách gửi ảnh trong chat: so số tài khoản với ảnh." if k.get("kq") == "anh" else "Chưa thấy khách nhắn số tài khoản."
	if k.get("ten"):
		return _dong("tk", ten, NHAC, "Tên chủ tài khoản trùng tên khách. " + anh)
	return _dong("tk", ten, XEM, anh, "chưa đối chiếu được tài khoản")


def _trung(x):
	ds, ten = x.get("trung") or [], "Hoàn trùng"
	if not ds:
		return _dong("trung", ten, DAT, "Không có phiếu hoàn khác trùng đơn, trùng tài khoản và số tiền.")
	ke = ", ".join("%s (%s)" % (d["name"], vnd(d.get("so_tien"))) for d in ds[:2]) + (" và %d phiếu nữa" % (len(ds) - 2) if len(ds) > 2 else "")
	return _dong("trung", ten, XEM, "Đã có phiếu %s cho %s." % (ke, "cùng đơn" if ds[0].get("cung_don") else "cùng tài khoản, cùng số tiền"), "có phiếu hoàn khác")


def soat(x):
	"""x: {loai, so_tien, tong, nhan, nguon, so_tk, chat, tk, trung}. Trả {muc, nhan, dong, ngan}."""
	dong = [_tien(x), _loai(x), _chat(x), _tai_khoan(x), _trung(x)]
	xem = [d for d in dong if d["muc"] == XEM]
	muc = XEM if xem else DAT
	return {"muc": muc, "nhan": NHAN[muc], "dong": dong, "ngan": [d["ngan"] for d in xem]}


def cau_ngan(kq):
	"""Một câu cho danh sách và tin Zalo: không có số tài khoản, không có nội dung chat."""
	ds = kq.get("ngan") or []
	return kq["nhan"] + (": " + ", ".join(ds) if ds else "")
