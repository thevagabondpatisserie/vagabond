# -*- coding: utf-8 -*-
"""Soát báo giá in giúp Thu mua (anh Việt 31/12/2026): "máy đề xuất duyệt những điểm bất thường hay là cảnh báo gì đó
cho Uyên để đi thương lượng lại giá. Chứ Uyên cũng không nhớ được lịch sử mua hàng đâu."

Toàn bộ tệp THUẦN, dat_in.py đọc dữ liệu rồi gọi. Chỉ NHẮC: không chặn duyệt giá, không tự duyệt, không tự trả giá.
Mọi đơn giá là giá một cái ĐÃ GỒM THUẾ. Mốc để thương lượng chỉ lấy giá từng có thật với số lượng không nhiều hơn hẳn
lần này: nhà in giảm giá theo số lượng nên giá của lần in nhiều gấp đôi không phải là mốc đúng.
"""

import re

LECH_PT = 5.0       # cao hơn từ mức này mới nhắc
GAP_LA = 3.0        # đơn giá gấp từng này lần thì nhiều khả năng ghi nhầm số
NOI_SL = 1.2        # số lượng của mốc so được phép nhiều hơn lần này tối đa 20%
THANG_XEM = 24      # giá thấp nhất chỉ tìm trong từng này tháng

DO, VANG, XANH = "r", "w", "g"

_CHUA_GOM = re.compile(r"(chua|khong) (bao )?(gom|tinh)|chua (co )?(thue|vat)")
_DON_VI = r"(?:hop|tui|cai|to|tem|nhan|bo|cuon|thiep|chiec|ly|cup|de|bao|the|phong bi)"
_SO_YC = re.compile(r"(?:(?:sl|so luong)\s*:?\s*(\d[\d.,]*))|(?:(\d[\d.,]*)\s*%s\b)" % _DON_VI)
_KICH = re.compile(r"(\d+(?:[.,]\d+)?)\s*(?:mm|cm)?\s*[x*]\s*(\d+(?:[.,]\d+)?)(?:\s*(?:mm|cm)?\s*[x*]\s*(\d+(?:[.,]\d+)?))?\s*(mm|cm)?")
# Loại vật: phải cùng loại mới gọi là gần giống.
_LOAI = (("phong bi", "phong bi"), ("nhan", "nhan"), ("tem", "nhan"), ("sticker", "nhan"), ("decal", "nhan"), ("hop", "hop"), ("tui", "tui"), ("thiep", "thiep"),
	("card", "thiep"), ("cup", "cup"), ("ly", "ly"), ("de", "de"), ("menu", "menu"), ("khan", "khan"), ("bao", "bao"))
_BO = set("in giay mau size mm cm gsm vgb logo banh the vagabond kich thuoc mat cho cua va moi file xanh den trang nau duong".split())


def chu(n):
	return "{:,.0f}".format(float(n or 0)).replace(",", ".")


def _le(n):
	return ("%.1f" % n).replace(".", ",").replace(",0", "")


def _pt(n):
	return _le(n) + "%"


def _bd(s):
	from vagabond.atelier_core import bo_dau
	return " ".join(bo_dau(s).split())


def _ngay(iso):
	s = str(iso or "")[:10].split("-")
	return "%s/%s/%s" % (s[2], s[1], s[0]) if len(s) == 3 else ""


def cung_nha(a, b):
	"""Cùng một nhà in: cùng mã nhà cung cấp, hoặc cùng tên khi một bên chưa có mã."""
	if a.get("ma_nha") and b.get("ma_nha"):
		return a["ma_nha"] == b["ma_nha"]
	return bool(_bd(a.get("nha_in"))) and _bd(a.get("nha_in")) == _bd(b.get("nha_in"))


def so_yeu_cau(chu_yc):
	"""Số lượng ghi trong yêu cầu; không có hay có nhiều số khác nhau thì None, không đoán."""
	ra = set()
	for m in _SO_YC.finditer(_bd(chu_yc)):
		s = re.sub(r"[.,]", "", m.group(1) or m.group(2))
		if s.isdigit() and int(s) > 1:
			ra.add(int(s))
	return ra.pop() if len(ra) == 1 else None


def soat(g, lich_su, khac=(), yeu_cau="", han="", hom_nay=""):
	"""Một báo giá đang chờ duyệt. Trả {"dau": [{muc, ngan, chu}], "muc_tieu": {don_gia, tong, bot, vi} hoặc None}.

	g, lich_su, khac: {nha_in, ma_nha, so_luong, tong, don_gia, ngay}. lich_su mới nhất đứng đầu; khac là báo giá của
	nhà khác cho cùng việc in này."""
	dau, moc = [], []
	them = lambda muc, ngan, cau: dau.append({"muc": muc, "ngan": ngan, "chu": cau})
	dg, sl = float(g.get("don_gia") or 0), float(g.get("so_luong") or 0)
	ls = [x for x in lich_su or [] if float(x.get("don_gia") or 0) > 0]
	cao = lambda moc_gia: (dg - moc_gia) / moc_gia * 100
	du_sl = lambda x: bool(x.get("so_luong")) and float(x["so_luong"]) <= sl * NOI_SL
	nhac_sl = lambda x: "%s, %s, in %s cái" % (x["nha_in"], _ngay(x.get("ngay")), chu(x["so_luong"])) if x.get("so_luong") else "%s, %s" % (x["nha_in"], _ngay(x.get("ngay")))
	if not dg:
		them(VANG, "Báo giá thiếu số lượng", "Báo giá không ghi số lượng nên chưa so được giá một cái. Hỏi lại số lượng của mức giá này.")
	la_so = False
	if dg and ls:
		cu = ls[0]
		lech = cao(cu["don_gia"])
		if lech >= (GAP_LA - 1) * 100:
			la_so = True
			them(DO, "Gấp %s lần giá lần trước" % _le(dg / cu["don_gia"]), "Đơn giá gấp %s lần lần trước (%s đ một cái). Kiểm xem có ghi nhầm số tiền, số lượng hay khác quy cách." % (_le(dg / cu["don_gia"]), chu(cu["don_gia"])))
		elif lech >= LECH_PT and du_sl(cu):
			them(DO, "Cao hơn lần trước %s" % _pt(lech), "Đơn giá cao hơn lần trước %s dù lần này không in ít hơn. Lần trước %s đ một cái (%s)." % (_pt(lech), chu(cu["don_gia"]), nhac_sl(cu)))
			moc.append((cu["don_gia"], "lan_truoc"))
		elif lech >= LECH_PT:
			them(VANG, "Cao hơn lần trước %s" % _pt(lech), "Đơn giá cao hơn lần trước %s%s. Hỏi thêm giá nếu in bằng lần trước." % (_pt(lech), ", nhưng lần này in ít hơn (%s so với %s cái)" % (chu(sl), chu(cu["so_luong"])) if cu.get("so_luong") else ""))
		elif lech <= -50:
			them(VANG, "Thấp hơn lần trước %s" % _pt(-lech), "Đơn giá thấp hơn lần trước %s. Hỏi lại chất liệu, quy cách có giữ như cũ không." % _pt(-lech))
		if not la_so:
			nha = next((x for x in ls[1:] if cung_nha(x, g)), None) if not cung_nha(cu, g) else None
			if nha and cao(nha["don_gia"]) >= LECH_PT:
				them(DO if du_sl(nha) else VANG, "Nhà in này từng lấy rẻ hơn", "Chính nhà in này từng lấy %s đ một cái (%s)." % (chu(nha["don_gia"]), nhac_sl(nha)))
				if du_sl(nha):
					moc.append((nha["don_gia"], "nha_nay"))
			tu = _lui_thang(hom_nay, THANG_XEM)
			co = [x for x in ls if x is not cu and x is not nha and du_sl(x) and str(x.get("ngay") or "") >= tu]
			re_ = min(co, key=lambda x: x["don_gia"], default=None)
			if re_ and cao(re_["don_gia"]) >= LECH_PT and all(re_["don_gia"] < m[0] for m in moc):
				them(VANG, "Từng đặt được giá thấp hơn", "Từng đặt được giá thấp hơn: %s đ một cái (%s)." % (chu(re_["don_gia"]), nhac_sl(re_)))
				moc.append((re_["don_gia"], "nha_nay" if cung_nha(re_, g) else "tung_dat"))
	if dg and not la_so:
		re_ = min((x for x in khac or [] if float(x.get("don_gia") or 0) > 0 and du_sl(x)), key=lambda x: x["don_gia"], default=None)
		if re_ and cao(re_["don_gia"]) >= LECH_PT:
			them(VANG, "Cao hơn nhà in khác %s" % _pt(cao(re_["don_gia"])), "%s báo %s đ một cái cho cùng việc này, nhà in này cao hơn %s." % (re_["nha_in"], chu(re_["don_gia"]), _pt(cao(re_["don_gia"]))))
			moc.append((re_["don_gia"], "bao_gia_khac"))
	yc = so_yeu_cau(yeu_cau)
	# Bội số là một yêu cầu nhiều mẫu, mỗi mẫu một số lượng: không phải lệch.
	if yc and sl and sl % yc:
		them(VANG, "Số lượng lệch yêu cầu", "Báo giá cho %s cái, trong khi yêu cầu ghi %s. Hỏi lại đúng số lượng cần in." % (chu(sl), chu(yc)))
	if _CHUA_GOM.search(_bd(g.get("ghi_chu"))):
		them(VANG, "Giá chưa gồm đủ phí", "Nhà in ghi chú giá chưa gồm đủ. Hỏi tổng trọn gói rồi mới duyệt.")
	if han and g.get("ngay_giao") and str(g["ngay_giao"])[:10] > str(han)[:10]:
		them(VANG, "Giao trễ hơn ngày cần", "Nhà in hẹn giao %s, trễ hơn ngày cần hàng %s." % (_ngay(g["ngay_giao"]), _ngay(han)))
	if not ls and not [x for x in khac or [] if float(x.get("tong") or 0) > 0]:
		them(VANG, "Chưa có giá để so", "Mẫu này chưa có giá cũ và mới một nhà in báo. Nên hỏi thêm một nhà in để có giá so.")
	mt = None
	if moc and sl:
		gia, vi = min(moc)
		tong = int(round(gia * sl / 1000.0) * 1000)
		bot = float(g["tong"]) - tong
		if bot > 0:
			mt = {"don_gia": gia, "tong": tong, "bot": bot, "vi": vi}
	dau.sort(key=lambda x: x["muc"] != DO)
	return {"dau": dau, "muc_tieu": mt}


def _lui_thang(iso, n):
	s = str(iso or "")[:10].split("-")
	if len(s) != 3:
		return ""
	t = int(s[0]) * 12 + int(s[1]) - 1 - n
	return "%04d-%02d-%s" % (t // 12, t % 12 + 1, s[2])


def kich_thuoc(s):
	"""Các kích thước trong chữ, đổi ra mm và xếp tăng dần: "6x12cm" -> (60, 120). Không ghi đơn vị thì số lớn là mm."""
	ra = []
	for m in _KICH.finditer(_bd(s)):
		so = [float(x.replace(",", ".")) for x in m.groups()[:3] if x]
		if m.group(4) == "cm" or (not m.group(4) and max(so) < 100):
			so = [x * 10 for x in so]
		ra.append(tuple(sorted(round(x, 1) for x in so)))
	return ra


def _vet(s):
	"""(loại vật, các từ riêng) của một tên hàng."""
	t = re.sub(r"\b\d+(?:[.,]\d+)?\s*(?:gsm|ml|oz)\b", " ", _KICH.sub(" ", _bd(s)))
	tu = re.findall(r"[a-z0-9]+", t)
	cau = " %s " % " ".join(tu)
	loai = min(((cau.find(" %s " % k), v) for k, v in _LOAI if " %s " % k in cau), default=(0, ""))[1]
	return loai, {x for x in tu if x not in _BO and x not in {k for k, _v in _LOAI} and (len(x) > 1 or x.isdigit())}


def gan_giong(ten, kho, ds, toi_da=3):
	"""Hàng in đã mua giống việc này nhất: cùng loại vật, và cùng kích thước hoặc chung từ riêng. ds: [{ten, ngay, ...}]."""
	loai, tu = _vet(ten)
	co = set(kich_thuoc("%s ; %s" % (ten, kho)))
	ra = []
	for x in ds or []:
		l2, t2 = _vet(x.get("ten"))
		if not loai or l2 != loai:
			continue
		cung = any(len(a) == len(b) and all(abs(p - q) <= 0.05 * max(p, q) for p, q in zip(a, b)) for a in co for b in kich_thuoc(x.get("ten")) + kich_thuoc(x.get("kho")))
		chung = len(tu & t2)
		if cung or chung:
			ra.append((2 * int(cung) + chung, str(x.get("ngay") or ""), dict(x, cung_co=int(cung))))
	ra.sort(key=lambda r: r[:2], reverse=True)
	return [r[2] for r in ra[:toi_da]]


def cau_tin(kq):
	"""Một câu cho tin báo Thu mua: điểm nặng nhất, rỗng khi không có gì đáng nói."""
	return (kq.get("dau") or [{}])[0].get("chu", "")
