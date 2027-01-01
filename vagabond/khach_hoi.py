"""v1367 Khách đang hỏi gì: câu khách hỏi trong chat thành gợi ý bài cho Marketing (anh Việt 01/01/2027 chọn "Làm luôn").

Mỗi tuần một lần, cùng lượt với de_xuat_tuan: đọc tin khách tự gõ trong 7 ngày, đếm theo SỐ KHÁCH chứ không theo số tin.
- Món nhiều người hỏi mà ít người mua, và đang còn bán: tối đa hai ý.
- Câu hỏi lặp lại: tối đa ba ý.
Chỉ ra con số. Không chép câu chat, tên hay số điện thoại của ai; dưới 5 khách thì không nêu. Chat riêng của nhân viên, nhóm chat,
Sonneto và chat khiếu nại không được đọc. Câu bấm sẵn từ quảng cáo không tính. Luật cố định, không gọi AI, không tự đăng.
"""

import re
import unicodedata
from datetime import timedelta

import frappe

NGAY = 7
IT_NHAT = 5  # dưới chừng này khách thì chưa phải chuyện chung, và có thể đoán ra là ai
SO_MON, SO_CAU = 2, 3
MUA_IT = 0.4  # dưới chừng này phần khách hỏi đã mua thì là hỏi nhiều mà ít mua
BAM_SAN = (4, 4)  # một câu từ 4 chữ, giống hệt nhau ở từ 4 khách: nút câu hỏi của quảng cáo, không phải khách tự gõ
NGAY_NGHI_CAU = 28  # câu hỏi đã có bài trong chừng này ngày thì nhường câu khác
THU = (2, 4, 6, 1, 3)  # xen với ba ngày của bánh mùa (de_xuat_tuan.THU_DANG)
LO = 500

# Dòng bánh: (khoá, tên trên màn, mẫu tìm trong tin khách, mẫu tìm trong tên món). Mẫu viết không dấu: khách hay gõ không dấu.
DONG = (
	("panettone", "Panettone", r"panet+on+e?|panetone|saigonettone|tiramittone", r"panettone|saigonettone|tiramittone"),
	("khuccay", "Bánh khúc cây", r"khuc cay|buche", r"buche"),
	("hoptet", "Hộp bánh Tết", r"(?:hop|hop banh|hop qua|qua) tet|banh tet|eau de mui", r"banh tet|eau de mui"),
	("tiramisu", "Tiramisu", r"tiramisu", r"tiramisu|tira missing"),
	("millecrepe", "Bánh ngàn lớp", r"mil+es? ?crepes?|crepes?|ngan lop", r"mille crepes?|ngan lop"),
	("croissant", "Croissant", r"croissants?|sung bo|sung trau", r"croissant"),
	("cheesecake", "Cheesecake", r"cheese ?cakes?", r"cheesecake"),
	("matcha", "Bánh vị matcha", r"matcha", r"matcha"),
	("socola", "Bánh chocolate", r"chocolate|socola|so co la", r"chocolate|cocoa|chocolatine"),
	("saurieng", "Bánh sầu riêng", r"sau rieng|durian", r"sau rieng|durian"),
	("choux", "Bánh choux", r"choux|su kem", r"choux"),
	("canele", "Bánh canelé", r"canele", r"canele"),
	("banhquy", "Cookie, biscotti", r"cookies?|biscotti|banh quy", r"cookie|biscotti"),
	("banhmi", "Bánh mì", r"banh mi|shiopan|shokupan|brioche", r"banh mi|shiopan|shokupan|brioche"),
)

# Câu hỏi lặp: (khoá, khách hỏi gì, tên bài gợi ý, cách làm, mẫu tìm). Mẫu là lời KHÁCH (khách xưng hô với tiệm), không hiện
# ra màn; viết e[m] để bộ soi giọng hệ thống (thu_xung_ho) không đọc nhầm thành câu của app.
CAU = (
	("sinhnhat", "hỏi bánh sinh nhật", "Chọn bánh sinh nhật: mấy người ăn thì lấy cỡ nào",
		"Nhiều ảnh, mỗi ảnh một chiếc bánh kèm cỡ, số người ăn và giá.", r"banh (?:kem )?(?:mung )?sinh nhat|(?:dat|mua|tiec) (?:banh )?sinh nhat"),
	("gia", "hỏi giá", "Bánh theo tầm giá: dễ chọn, dễ tặng",
		"Nhiều ảnh, mỗi ảnh một tầm giá với hai hoặc ba món, ghi giá ngay trên ảnh.",
		r"gia bao nhieu|bao nhieu tien|nhieu tien|xin gia|hoi gia|gia sao|gia the nao|gia banh|banh gia|bang gia"),
	("co", "hỏi hoặc chọn cỡ bánh", "Cỡ bánh nào cho mấy người ăn",
		"Chụp các cỡ bánh cạnh nhau, có bàn tay hoặc đĩa để thấy độ lớn, ghi số người ăn.",
		r"size|co nao|may nguoi|bao nhieu nguoi|kich thuoc|bao lon"),
	("consan", "hỏi hôm nay còn bánh gì", "Xem bánh có sẵn hôm nay ở đâu",
		"Story quay tủ bánh buổi sáng, gắn link trang bánh có sẵn hôm nay.", r"con banh|co san|con (?:khong|ko|k)|hom nay co|hom nay con"),
	("giao", "hỏi giao hàng, phí giao", "Bánh tới tay bạn thế nào",
		"Reels từ lúc đóng hộp tới lúc giao, ghi khu vực giao và mức miễn phí giao đúng như trang Giao hàng trên web.",
		r"phi ship|phi giao|tien ship|free ?ship|ship bao|co ship|co giao|giao (?:toi|den|duoc|dc|tan)|ship (?:toi|den|duoc|dc)"),
	("dattruoc", "hỏi phải đặt trước bao lâu", "Đặt trước bao lâu thì kịp",
		"Một ảnh ghi rõ món nào nhận trong ngày, món nào phải đặt trước mấy ngày.", r"dat truoc|truoc may|truoc bao|(?:khoang|mat|lam|doi|cho) bao lau|bao lau (?:thi|se|moi|la) (?:co|nhan|xong|lay|giao)|co kip|kip (?:khong|ko|k)"),
	("cuahang", "hỏi địa chỉ, giờ mở cửa", "Ghé The Vagabond: địa chỉ và giờ mở cửa",
		"Ảnh mặt tiền từng cửa hàng, ghi địa chỉ, giờ mở cửa và chỗ gửi xe.", r"(?:xin|hoi) dia chi|dia chi (?:tiem|shop|quan|cua hang|ben (?:minh|e[m]?|ban)|o dau)|(?:tiem|shop|cua hang|quan) (?:o dau|nam o)|chi nhanh|cua hang nao|mo cua|dong cua|nghi tet"),
	("loichuc", "nhờ ghi lời chúc, thiệp", "Viết gì lên bánh, lên thiệp",
		"Quay cận cảnh viết lời chúc, kèm vài câu chúc ngắn để khách mượn.", r"loi chuc|viet chu|viet len|ghi len banh|thiep"),
	("baoquan", "hỏi để được bao lâu, bảo quản", "Mua về để được bao lâu, ăn thế nào cho ngon",
		"Nhiều ảnh: để tủ mát hay nhiệt độ phòng, mấy ngày, lấy ra trước khi ăn bao lâu. Lấy số đúng như trang món trên web.",
		r"bao quan|(?:de|giu|trong|duoc|dc) (?:duoc |dc )?(?:bao lau|may ngay|may tieng|lau)|han su dung|hsd|tu lanh|ngan mat|ngan dong"),
	("congty", "hỏi đặt cho công ty, số lượng nhiều", "Quà và tiệc bánh cho công ty",
		"Ảnh một đơn quà đã giao (xin phép khách, che tên), ghi cách đặt và hoá đơn.", r"(?:cho|tang|qua) (?:ben )?(?:cong ty|cty|doanh nghiep)|(?:cong ty|cty) (?:minh|e[m]|chi|anh|toi|dat|can|muon)|chiet khau|so luong (?:lon|nhieu)|bao gia|tea ?break|in logo"),
	("chonvi", "nhờ chọn vị", "Ba vị khác nhau ở đâu",
		"Mỗi ảnh một vị: lát cắt, vị chính, hợp với ai.", r"khac nhau|khac gi|khac biet|vi gi|vi nao|ngon nhat|best ?seller|ban chay|nen chon"),
	("dongot", "hỏi độ ngọt", "Bánh nào ít ngọt",
		"Xếp vài món từ ít ngọt tới ngọt, mỗi món một câu tả vị.", r"it ngot|ngot khong|ngot ko|do ngot|ngot qua|qua ngot|ngot nhieu"),
	("thanhphan", "hỏi thành phần, dị ứng", "Trong bánh có gì",
		"Chọn một món, kể từng nguyên liệu. Ghi rõ món có trứng, sữa, hạt, rượu theo đúng trang món.",
		r"di ung|gluten|lactose|dau phong|thanh phan|co ruou|co con khong"),
)
_TEN_CHUNG = re.compile(r"\b(?:banh|slice|hu|hop|set|full size|mini size|mini|size|\d+ ?(?:cm|gr|g|cai)|\d+)\b")


def khong_dau(s):
	"""THUẦN: chữ thường, không dấu, chỉ còn chữ, số và một khoảng trắng."""
	s = unicodedata.normalize("NFD", str(s or "").lower())
	s = "".join(c for c in s if not unicodedata.combining(c)).replace("đ", "d")
	return " ".join(re.sub(r"[^a-z0-9 ]+", " ", s).split())


def _mau(m):
	return re.compile(r"\b(?:%s)\b" % m)


def ten_rieng(ten):
	"""THUẦN: tên riêng của một món ("Bánh Momi (16cm)" ra "momi") để dò trong tin khách. Tên có chữ tiếng Việt thì trống:
	bỏ dấu đi là lẫn với lời nói thường ("Bánh Khúc" với "khúc cây")."""
	goc = re.split(r"[(,]| - ", str(ten or ""))[0]
	chu = [w for w in goc.split() if khong_dau(w) not in ("banh", "hu", "hop")]
	if any(unicodedata.normalize("NFD", w.lower().replace("đ", "d")) != w.lower() and not re.search("[éèêëçîïôûâ]", w.lower()) for w in chu):
		return ""
	k = " ".join(_TEN_CHUNG.sub(" ", khong_dau(goc)).split())
	return k if len(k) >= 4 else ""


def bo_bam_san(tin):
	"""THUẦN: {hội thoại: [câu không dấu]} từ [(hội thoại, chữ)], bỏ câu bấm sẵn của quảng cáo."""
	ra, dem = {}, {}
	for ht, chu in tin or []:
		c = khong_dau(chu)
		if c:
			ra.setdefault(ht, []).append(c)
			dem.setdefault(c, set()).add(ht)
	san = {c for c, hs in dem.items() if len(hs) >= BAM_SAN[1] and len(c.split()) >= BAM_SAN[0]}
	return {ht: [c for c in ds if c not in san] for ht, ds in ra.items()}


def _ai_hoi(chat, mau):
	return {ht for ht, ds in chat.items() if any(mau.search(c) for c in ds)}


def dong_dang_ban(mon):
	"""THUẦN: dòng bánh và món có tên riêng đang bán: [{ma, ten, anh, mau}]. mon: [{ten, anh}] chỉ gồm món khách mua được lúc này."""
	ra, da = [], set()
	ten = [(khong_dau(m.get("ten")), m) for m in mon or []]
	for k, nhan, hoi, co in DONG:
		c = _mau(co)
		khop = [m for t, m in ten if c.search(t)]
		if khop:
			ra.append({"ma": k, "ten": nhan, "anh": next((m["anh"] for m in khop if m.get("anh")), ""), "mau": _mau(hoi)})
	chung = [_mau(x[2]) for x in DONG] + [_mau(x[3]) for x in DONG]
	for _t, m in ten:
		k = ten_rieng(m.get("ten"))
		if not k or k in da or any(c.search(k) for c in chung):
			continue
		da.add(k)
		ra.append({"ma": "m_" + k.replace(" ", "_")[:40], "ten": " ".join(re.split(r"[(,]| - ", m["ten"])[0].split()), "anh": m.get("anh") or "", "mau": _mau(re.escape(k))})
	return ra


def dem_mon(chat, dong):
	"""THUẦN: [{ma, ten, anh, ai}] từng dòng bánh, ai: các hội thoại có hỏi."""
	return [dict({o: d[o] for o in ("ma", "ten", "anh")}, ai=_ai_hoi(chat, d["mau"])) for d in dong]


def chon_mon(ds, mua, bo=(), so=SO_MON):
	"""THUẦN: món nhiều khách hỏi mà ít người mua. mua: hội thoại đã mua; bo: mã nên nhường (vừa có bài, đã nằm ở Tuần này nên đăng)."""
	ra = []
	for d in ds:
		hoi, da = len(d["ai"]), len(d["ai"] & set(mua))
		if hoi >= IT_NHAT and da <= hoi * MUA_IT and d["ma"] not in bo:
			ra.append({"ma": d["ma"], "ten": d["ten"], "anh": d["anh"], "hoi": hoi, "mua": da})
	ra.sort(key=lambda d: (-(d["hoi"] - d["mua"]), d["ten"]))
	return ra[:so]


def chon_cau(chat, bo=(), so=SO_CAU):
	"""THUẦN: câu hỏi lặp nhiều nhất, bỏ câu đã có bài gần đây."""
	ra = [{"ma": k, "hoi": len(_ai_hoi(chat, _mau(m))), "chu": chu, "ten": ten, "cach": cach} for k, chu, ten, cach, m in CAU if k not in bo]
	return sorted([d for d in ra if d["hoi"] >= IT_NHAT], key=lambda d: -d["hoi"])[:so]


def thanh_y(tuan, mon, cau, tong):
	"""THUẦN: các ý cho màn và bài nháp, cùng khuôn với đề xuất của de_xuat_tuan."""
	from vagabond.de_xuat_tuan import KENH, khoa

	ra = []
	for d in mon:
		ra.append({"k": khoa(tuan, "hoi_" + d["ma"]), "ma": d["ma"], "loai": "mon", "ten": "%s: trả lời điều khách còn phân vân" % d["ten"], "mon": d["ten"], "anh": d["anh"],
			"mo": "%d khách hỏi, %s." % (d["hoi"], "%d khách đã mua" % d["mua"] if d["mua"] else "chưa thấy đơn nào trong chat"),
			"cach": "Nói rõ giá, cỡ, ngày nhận được bánh và một ảnh lát cắt."})
	for d in cau:
		ra.append({"k": khoa(tuan, "hoi_" + d["ma"]), "ma": d["ma"], "loai": "cau", "ten": d["ten"], "mon": "", "anh": "",
			"mo": "%d trong %d khách nhắn tuần qua %s." % (d["hoi"], tong, d["chu"]), "cach": d["cach"]})
	for y in ra:
		y.update({"hen": "", "kenh": list(KENH), "y_chinh": "%s\n%s\nCách làm: %s\nKiểm lại giá, ngày, số liệu trên web trước khi viết. Mời khách đặt trên web." % (y["ten"], y["mo"], y["cach"])})
	return ra


def xep_gio(ds, tuan, vang, bai_khac, bay_gio):
	"""THUẦN: giờ đăng gợi ý, không trùng bài đã hẹn, không trùng nhau."""
	from datetime import datetime

	from vagabond.bai_dang import gio_de_xuat

	goc, da = datetime.strptime(tuan, "%Y-%m-%d"), list(bai_khac or [])
	for i, y in enumerate(ds):
		y["hen"] = gio_de_xuat(vang, y["kenh"], da, max(bay_gio, goc + timedelta(days=THU[i % len(THU)])))
		if y["hen"]:
			da.append({"name": y["k"], "tieu_de": y["ten"], "luc": datetime.strptime(y["hen"], "%Y-%m-%d %H:%M"), "kenh": y["kenh"]})
	return ds


def khoa_gan(ma, tuan):
	"""THUẦN: khoá của ý này ở tuần này và các tuần còn trong hạn nghỉ, để biết đã có bài từ ý đó chưa."""
	from datetime import datetime

	from vagabond.de_xuat_tuan import khoa

	d = datetime.strptime(tuan, "%Y-%m-%d")
	return {khoa(str(d - timedelta(days=7 * i))[:10], "hoi_" + ma) for i in range(NGAY_NGHI_CAU // 7 + 1)}


# ------------------------------------------------------------ chạm hệ


def _hoi_thoai(tu, chi=None):
	"""Tên các hội thoại có khách nhắn từ mốc này mà Marketing được tính vào số đếm. chi: chỉ những bản này (ca bench)."""
	from vagabond import kenh_sonneto
	from vagabond.pancake_tin_thuan import RIENG, la_nhom

	ds = frappe.get_all("Vagabond Hoi Thoai", filters=[["khach_nhan_cuoi", ">=", tu]] + ([["name", "in", list(chi) or ["__khong__"]]] if chi is not None else []),
		fields=["name", "kenh", "chu_rieng", "ma_khach_kenh", "khong_nhan", "loai_chat"], limit_page_length=0, ignore_permissions=True)
	return [h.name for h in ds if h.kenh != RIENG and not h.chu_rieng and not la_nhom(h.ma_khach_kenh) and not kenh_sonneto.la(h.kenh)
		and not int(h.khong_nhan or 0) and (h.loai_chat or "") != "Khiếu nại"]


def _tin(hts, chieu, tu, den):
	ra = []
	for i in range(0, len(hts), LO):
		ra += frappe.db.sql("""select hoi_thoai, chieu, nguon, noi_dung, trang_thai, luc from `tabVagabond Tin Nhan`
			where hoi_thoai in %s and chieu in %s and luc >= %s and luc < %s and ifnull(chu_rieng, '') = '' order by luc, creation""",
			(tuple(hts[i:i + LO]), tuple(chieu), tu, den), as_dict=True)
	return ra


def _da_mua(hts, tu, den):
	"""Các hội thoại đã mua, cùng phép với Chat khách chưa chốt (co_hoi_thuan.da_mua_xong). Chỉ đọc lời tiệm: ở đây
	khách mua rồi hỏi thêm vẫn là khách đã mua."""
	from vagabond import co_hoi
	from vagabond.co_hoi_thuan import da_mua_xong

	hts = sorted(hts)
	if not hts:
		return set()
	theo = {}
	for t in _tin(hts, ("Ra",), tu, den):
		theo.setdefault(t.hoi_thoai, []).append(t)
	co = set()
	for i in range(0, len(hts), LO):
		co |= set(frappe.get_all("Vagabond Don Hop Thu", filters=[["hoi_thoai", "in", hts[i:i + LO]], ["gui_luc", ">=", tu]], pluck="hoi_thoai", limit_page_length=0, ignore_permissions=True))
	don = {h: co_hoi._don_chat_con([["hoi_thoai", "=", h], ["gui_luc", ">=", tu]]) for h in co}
	# Có đơn còn hiệu lực là đã mua; không có đơn thì xét lời tiệm báo nhận tiền.
	return {h for h in hts if don.get(h) or da_mua_xong(theo.get(h), ())}


def _mon_ban(chi=None):
	"""Món khách mua được lúc này: món thường đang bật bán, và bánh mùa còn số. chi: chỉ những mã này (ca bench)."""
	from vagabond import phan_tich, tat_ban_web
	from vagabond.de_xuat_tuan import _mon_mua

	ds = frappe.get_all("Item", filters=[["disabled", "=", 0], ["is_sales_item", "=", 1], ["standard_rate", ">", 0], ["item_code", "like", "BA%"]] + ([["item_code", "in", list(chi) or ["__khong__"]]] if chi is not None else []),
		fields=["item_code", "item_name", "image"], limit_page_length=0, ignore_permissions=True)
	ds = [d for d in ds if phan_tich.la_mon_ban(d.item_code) and not phan_tich.la_mua_vu(d.item_code) and not d.item_code.upper().startswith(("BAWS", "BAEV"))]
	tat = tat_ban_web.bang([d.item_code for d in ds])
	return [{"ten": m["ten"], "anh": m["anh"]} for m in _mon_mua()[0] if int(m.get("con") or 0) > 0] + [
		{"ten": d.item_name, "anh": d.image or ""} for d in ds if not int((tat.get(d.item_code) or {}).get("tat") or 0)]


def tinh(tuan, bay_gio, bai, da_y, vang, bai_khac, chi=None):
	"""Các ý của tuần. bai: bài 30 ngày qua (de_xuat_tuan._bai_gan); da_y: đề xuất bánh mùa cùng tuần, để không nêu một món hai lần."""
	from vagabond.de_xuat_tuan import NGAY_NGHI_MON

	tu = bay_gio - timedelta(days=NGAY)
	hts = _hoi_thoai(tu, chi)
	chat = bo_bam_san([(t.hoi_thoai, t.noi_dung) for t in _tin(hts, ("Vào",), tu, bay_gio)])
	dong = dong_dang_ban(_mon_ban())
	ds = dem_mon(chat, dong)
	moi = [b for b in bai or [] if str(b["luc"])[:10] >= str(bay_gio - timedelta(days=NGAY_NGHI_MON - 1))[:10]]
	chu = [khong_dau(b["chu"]) for b in moi] + [khong_dau(y.get("ten")) for y in da_y or []]
	bo = {d["ma"] for d in dong if any(d["mau"].search(c) for c in chu)}
	can = [d for d in ds if len(d["ai"]) >= IT_NHAT and d["ma"] not in bo]
	mua = _da_mua(set().union(*[d["ai"] for d in can]) if can else set(), tu, bay_gio)
	viet = {b.get("y") for b in bai or []}
	bo_cau = {c[0] for c in CAU if viet & khoa_gan(c[0], tuan)}
	return xep_gio(thanh_y(tuan, chon_mon(can, mua), chon_cau(chat, bo_cau), len(chat)), tuan, vang, bai_khac, bay_gio)


def con_hien(y, bai, bay_gio):
	"""THUẦN: ý món thì rút khi món vừa có bài khác; ý câu hỏi giữ cả tuần."""
	from vagabond.de_xuat_tuan import NGAY_NGHI_MON

	if y.get("loai") != "mon":
		return True
	mau = next((_mau(d[2]) for d in DONG if d[0] == y.get("ma")), None) or _mau(re.escape(khong_dau(y.get("mon"))))
	moc = str(bay_gio - timedelta(days=NGAY_NGHI_MON - 1))[:10]
	return not any(b.get("y") != y.get("k") and str(b["luc"])[:10] >= moc and mau.search(khong_dau(b["chu"])) for b in bai or [])
