"""v1367 Khách đang hỏi gì: câu khách hỏi trong chat thành gợi ý bài cho Marketing (anh Việt 01/01/2027 chọn "Làm luôn").

Mỗi tuần một lần, cùng lượt với de_xuat_tuan: đọc tin khách tự gõ trong 7 ngày, đếm theo CUỘC CHAT chứ không theo số tin.
Các chat đã nối cùng một hồ sơ khách là một; chat chưa nối thì không đoán theo tên hay số, nên chữ trên màn là "cuộc chat".
- Món nhiều người hỏi mà ít người có đơn đúng món đó, và đang còn bán: tối đa hai ý. Chỉ biết đơn lên từ chat, không biết đơn web, quầy.
- Câu hỏi lặp lại: tối đa ba ý.
Chỉ ra con số. Không chép câu chat, tên hay số điện thoại của ai; dưới 5 khách thì không nêu. Chat riêng của nhân viên, nhóm chat,
Sonneto và chat khiếu nại không được đọc. Câu có thể là nút bấm sẵn của quảng cáo thì để riêng, ghi ra là chưa tính, không bỏ
âm thầm. Luật cố định, không gọi AI, không tự đăng.
"""

import re
import unicodedata
from datetime import timedelta

import frappe

NGAY = 7
IT_NHAT = 5  # dưới chừng này cuộc chat thì chưa phải chuyện chung, và có thể đoán ra là ai
SO_MON, SO_CAU = 2, 3
MUA_IT = 0.4  # dưới chừng này phần cuộc chat hỏi đã có đơn thì là hỏi nhiều mà ít mua
# Kênh không báo tin nào là nút bấm sẵn của quảng cáo. Nút luôn là câu viết chuẩn, viết hoa đầu câu, có dấu hỏi, giống nhau từng
# ký tự; khách tự gõ trùng ý thì vẫn khác nhau chữ hoa, dấu câu. Từ 4 chữ, ở từ 4 cuộc chat.
BAM_SAN = (4, 4)
NGAY_NGHI_CAU = 28  # câu hỏi đã có bài trong chừng này ngày thì nhường câu khác
THU = (2, 4, 6, 1, 3)  # xen với ba ngày của bánh mùa (de_xuat_tuan.THU_DANG)
LO = 500
# Bánh sỉ, tiệc, và topping: "Hũ sốt panettone" đang bán không có nghĩa là còn panettone.
KHONG_LA_BANH = ("BAWS", "BAEV", "BATP")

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


def tach_bam_san(tin):
	"""THUẦN: [(người, chữ)] ra (câu khách tự gõ, câu có thể là nút bấm sẵn), mỗi bên {người: [câu không dấu]}."""
	dem = {}
	for ai, chu in tin or []:
		dem.setdefault(str(chu or "").strip(), set()).add(ai)
	nut = {c for c, hs in dem.items() if len(hs) >= BAM_SAN[1] and len(c.split()) >= BAM_SAN[0] and c.endswith("?") and c[0].isupper()}
	go, san = {}, {}
	for ai, chu in tin or []:
		c = khong_dau(chu)
		if c:
			go.setdefault(ai, [])
			(san if str(chu).strip() in nut else go).setdefault(ai, []).append(c)
	return go, san


def _ai_hoi(chat, mau):
	return {ht for ht, ds in chat.items() if any(mau.search(c) for c in ds)}


def gan_het(ds):
	"""THUẦN: các món này đều là bánh mùa (có số còn) mà cộng lại không đủ cho số cuộc chat ít nhất thì gọi khách tới cũng không có bánh."""
	return all(m.get("con") is not None for m in ds) and sum(int(m["con"]) for m in ds) < IT_NHAT


def dong_dang_ban(mon):
	"""THUẦN: dòng bánh và món có tên riêng đang bán: [{ma, ten, anh, mau}]. mon: [{ten, anh, con}] chỉ gồm món khách mua được lúc này;
	con: số còn của bánh mùa, món thường thì không có."""
	ra, da = [], set()
	ten = [(khong_dau(m.get("ten")), m) for m in mon or []]
	for k, nhan, hoi, co in DONG:
		c = _mau(co)
		khop = [m for t, m in ten if c.search(t)]
		if khop and not gan_het(khop):
			ra.append({"ma": k, "ten": nhan, "anh": next((m["anh"] for m in khop if m.get("anh")), ""), "mau": _mau(hoi)})
	chung = [_mau(x[2]) for x in DONG] + [_mau(x[3]) for x in DONG]
	for _t, m in ten:
		k = ten_rieng(m.get("ten"))
		if not k or k in da or any(c.search(k) for c in chung):
			continue
		da.add(k)
		if gan_het([x for _t2, x in ten if ten_rieng(x.get("ten")) == k]):
			continue
		ra.append({"ma": "m_" + k.replace(" ", "_")[:40], "ten": " ".join(re.split(r"[(,]| - ", m["ten"])[0].split()), "anh": m.get("anh") or "", "mau": _mau(re.escape(k))})
	return ra


def dem_mon(chat, dong, san=None):
	"""THUẦN: [{ma, ten, anh, ai, chua}] từng dòng bánh. ai: người có hỏi; chua: số người chỉ gửi câu có thể là nút bấm sẵn."""
	ra = []
	for d in dong:
		ai = _ai_hoi(chat, d["mau"])
		ra.append(dict({o: d[o] for o in ("ma", "ten", "anh")}, ai=ai, chua=len(_ai_hoi(san or {}, d["mau"]) - ai)))
	return ra


def mua_dong(don, dong):
	"""THUẦN: {mã dòng bánh: {người}} từ {người: [tên món trong đơn còn hiệu lực]}. Hỏi croissant rồi mua tiramisu thì chưa mua croissant."""
	ra = {}
	for d in dong:
		co = _mau(next((x[3] for x in DONG if x[0] == d["ma"]), "") or re.escape(khong_dau(ten_rieng(d["ten"]))))
		ra[d["ma"]] = {ai for ai, ten in (don or {}).items() if any(co.search(khong_dau(t)) for t in ten)}
	return ra


def chon_mon(ds, mua, chua_ro=(), bo=(), so=SO_MON):
	"""THUẦN: món nhiều người hỏi mà ít người mua. mua: {mã: người có đơn đúng món}; chua_ro: người đã trả tiền mà không biết
	mua món nào, chỉ dùng để dè dặt, không đếm là đã mua; bo: mã nên nhường (vừa có bài, đã nằm ở Tuần này nên đăng)."""
	ra = []
	for d in ds:
		hoi, da = len(d["ai"]), d["ai"] & mua.get(d["ma"], set())
		ro = len((d["ai"] & set(chua_ro)) - da)
		if hoi >= IT_NHAT and len(da) + ro <= hoi * MUA_IT and d["ma"] not in bo:
			ra.append({"ma": d["ma"], "ten": d["ten"], "anh": d["anh"], "hoi": hoi, "mua": len(da), "ro": ro, "chua": d.get("chua") or 0})
	ra.sort(key=lambda d: (-(d["hoi"] - d["mua"] - d["ro"]), d["ten"]))
	return ra[:so]


def chon_cau(chat, san=None, bo=(), so=SO_CAU):
	"""THUẦN: câu hỏi lặp nhiều nhất, bỏ câu đã có bài gần đây."""
	ra = []
	for k, chu, ten, cach, m in CAU:
		ai = _ai_hoi(chat, _mau(m))
		if len(ai) >= IT_NHAT and k not in bo:
			ra.append({"ma": k, "hoi": len(ai), "chu": chu, "ten": ten, "cach": cach, "chua": len(_ai_hoi(san or {}, _mau(m)) - ai)})
	return sorted(ra, key=lambda d: -d["hoi"])[:so]


def _chua_tinh(d):
	return " Chưa tính %d cuộc chat chỉ gửi câu có thể là nút bấm sẵn của quảng cáo." % d["chua"] if d.get("chua") else ""


def thanh_y(tuan, mon, cau, tong):
	"""THUẦN: các ý cho màn và bài nháp, cùng khuôn với đề xuất của de_xuat_tuan."""
	from vagabond.de_xuat_tuan import KENH, khoa

	ra = []
	for d in mon:
		ra.append({"k": khoa(tuan, "hoi_" + d["ma"]), "ma": d["ma"], "loai": "mon", "ten": "%s: trả lời điều khách còn phân vân" % d["ten"], "mon": d["ten"], "anh": d["anh"],
			"mo": "%d cuộc chat hỏi, %s%s.%s" % (d["hoi"], "%d cuộc đã lên đơn món này qua chat" % d["mua"] if d["mua"] else "chưa có đơn món này qua chat",
				", %d cuộc đã trả tiền nhưng chưa rõ món" % d["ro"] if d.get("ro") else "", _chua_tinh(d)),
			"cach": "Nói rõ giá, cỡ, ngày nhận được bánh và một ảnh lát cắt."})
	for d in cau:
		ra.append({"k": khoa(tuan, "hoi_" + d["ma"]), "ma": d["ma"], "loai": "cau", "ten": d["ten"], "mon": "", "anh": "",
			"mo": "%d trong %d cuộc chat tuần qua %s.%s" % (d["hoi"], tong, d["chu"], _chua_tinh(d)), "cach": d["cach"]})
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
	"""{hội thoại: người} có khách nhắn từ mốc này mà Marketing được tính vào số đếm. Người là hồ sơ khách đã nối, chưa nối thì
	là chính hội thoại. chi: chỉ những bản này (ca bench)."""
	from vagabond import kenh_sonneto
	from vagabond.pancake_tin_thuan import RIENG, la_nhom

	ds = frappe.get_all("Vagabond Hoi Thoai", filters=[["khach_nhan_cuoi", ">=", tu]] + ([["name", "in", list(chi) or ["__khong__"]]] if chi is not None else []),
		fields=["name", "khach", "kenh", "chu_rieng", "ma_khach_kenh", "khong_nhan", "loai_chat"], limit_page_length=0, ignore_permissions=True)
	return {h.name: "kh:" + h.khach if h.khach else h.name for h in ds if h.kenh != RIENG and not h.chu_rieng and not la_nhom(h.ma_khach_kenh) and not kenh_sonneto.la(h.kenh)
		and not int(h.khong_nhan or 0) and (h.loai_chat or "") != "Khiếu nại"}


def _tin(hts, chieu, tu, den):
	ra = []
	for i in range(0, len(hts), LO):
		ra += frappe.db.sql("""select hoi_thoai, chieu, nguon, noi_dung, trang_thai, luc from `tabVagabond Tin Nhan`
			where hoi_thoai in %s and chieu in %s and luc >= %s and luc < %s and ifnull(chu_rieng, '') = '' order by luc, creation""",
			(tuple(hts[i:i + LO]), tuple(chieu), tu, den), as_dict=True)
	return ra


def _mua_gi(ht_ai, tu, den):
	"""({người: [tên món]} của đơn lên từ chat còn hiệu lực, {người đã trả tiền mà không thấy đơn}). Chỉ đọc lời tiệm: ở đây
	khách mua rồi hỏi thêm vẫn là khách đã mua. Phép đọc lời báo nhận tiền là của Chat khách chưa chốt (co_hoi_thuan)."""
	from vagabond import co_hoi
	from vagabond.co_hoi_thuan import da_mua_xong

	hts, don, tra = sorted(ht_ai), {}, set()
	for i in range(0, len(hts), LO):
		for d in co_hoi.don_chat_con([["hoi_thoai", "in", hts[i:i + LO]], ["gui_luc", ">=", tu]], ("hoi_thoai", "du_lieu")):
			mon = frappe.parse_json(d.du_lieu or "{}").get("mon") or []
			don.setdefault(ht_ai[d.hoi_thoai], []).extend(str(m.get("ten") or "") for m in mon)
	theo = {}
	for t in _tin(hts, ("Ra",), tu, den):
		theo.setdefault(t.hoi_thoai, []).append(t)
	for h, ds in theo.items():
		if da_mua_xong(ds, ()):
			tra.add(ht_ai[h])
	# Đơn không ghi món nào thì cũng là chưa rõ món.
	return don, {a for a in tra | set(don) if not any(don.get(a) or ())}


def _mon_ban(chi=None):
	"""Món khách mua được lúc này: món thường đang bật bán, và bánh mùa còn số. chi: chỉ những mã này (ca bench)."""
	from vagabond import phan_tich, tat_ban_web
	from vagabond.de_xuat_tuan import _mon_mua

	ds = frappe.get_all("Item", filters=[["disabled", "=", 0], ["is_sales_item", "=", 1], ["standard_rate", ">", 0], ["item_code", "like", "BA%"]] + ([["item_code", "in", list(chi) or ["__khong__"]]] if chi is not None else []),
		fields=["item_code", "item_name", "image"], limit_page_length=0, ignore_permissions=True)
	ds = [d for d in ds if phan_tich.la_mon_ban(d.item_code) and not phan_tich.la_mua_vu(d.item_code) and not d.item_code.upper().startswith(KHONG_LA_BANH)]
	tat = tat_ban_web.bang([d.item_code for d in ds])
	return [{"ten": m["ten"], "anh": m["anh"], "con": int(m["con"])} for m in _mon_mua()[0] if int(m.get("con") or 0) > 0] + [
		{"ten": d.item_name, "anh": d.image or ""} for d in ds if not int((tat.get(d.item_code) or {}).get("tat") or 0)]


def tinh(tuan, bay_gio, bai, da_y, vang, bai_khac, chi=None):
	"""Các ý của tuần. bai: bài 30 ngày qua (de_xuat_tuan._bai_gan); da_y: đề xuất bánh mùa cùng tuần, để không nêu một món hai lần."""
	from vagabond.de_xuat_tuan import NGAY_NGHI_MON

	tu = bay_gio - timedelta(days=NGAY)
	ht_ai = _hoi_thoai(tu, chi)
	chat, san = tach_bam_san([(ht_ai[t.hoi_thoai], t.noi_dung) for t in _tin(sorted(ht_ai), ("Vào",), tu, bay_gio)])
	dong = dong_dang_ban(_mon_ban())
	ds = dem_mon(chat, dong, san)
	moi = [b for b in bai or [] if str(b["luc"])[:10] >= str(bay_gio - timedelta(days=NGAY_NGHI_MON - 1))[:10]]
	chu = [khong_dau(b["chu"]) for b in moi] + [khong_dau(y.get("ten")) for y in da_y or []]
	bo = {d["ma"] for d in dong if any(d["mau"].search(c) for c in chu)}
	can = [d for d in ds if len(d["ai"]) >= IT_NHAT and d["ma"] not in bo]
	hoi = set().union(*[d["ai"] for d in can]) if can else set()
	don, chua_ro = _mua_gi({h: a for h, a in ht_ai.items() if a in hoi}, tu, bay_gio) if hoi else ({}, set())
	viet = {b.get("y") for b in bai or []}
	bo_cau = {c[0] for c in CAU if viet & khoa_gan(c[0], tuan)}
	return xep_gio(thanh_y(tuan, chon_mon(can, mua_dong(don, dong), chua_ro), chon_cau(chat, san, bo_cau), len(chat)), tuan, vang, bai_khac, bay_gio)


def con_ban(ds):
	"""Các ý còn đáng viết lúc mở màn: gợi ý lập từ sáng thứ Hai, bánh hết giữa tuần thì ý món đó rút. Ý câu hỏi giữ nguyên."""
	if not any(y.get("loai") == "mon" for y in ds):
		return ds
	con = {d["ma"] for d in dong_dang_ban(_mon_ban())}
	return [y for y in ds if y.get("loai") != "mon" or y.get("ma") in con]


def con_hien(y, bai, bay_gio):
	"""THUẦN: ý món thì rút khi món vừa có bài khác; ý câu hỏi giữ cả tuần."""
	from vagabond.de_xuat_tuan import NGAY_NGHI_MON

	if y.get("loai") != "mon":
		return True
	mau = next((_mau(d[2]) for d in DONG if d[0] == y.get("ma")), None) or _mau(re.escape(khong_dau(y.get("mon"))))
	moc = str(bay_gio - timedelta(days=NGAY_NGHI_MON - 1))[:10]
	return not any(b.get("y") != y.get("k") and str(b["luc"])[:10] >= moc and mau.search(khong_dau(b["chu"])) for b in bai or [])
