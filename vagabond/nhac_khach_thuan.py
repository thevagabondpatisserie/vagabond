# -*- coding: utf-8 -*-
"""v1215 Nhắn lại khách hỏi dở trong Madeleine: phần THUẦN (không chạm Frappe).

Anh Việt 29/12/2026 chọn "Máy soạn, Sales bấm gửi": tới giờ máy soạn sẵn câu, Sales xem rồi
bấm. Máy KHÔNG tự gửi; muốn tự gửi phải có PR riêng và anh duyệt.

Tối đa hai tin một khách: tin 1 sau GIO_IM giờ từ tin cuối của tiệm, tin 2 khoảng GIO_TRUOC_HAN
giờ trước khi hết giờ được nhắn. Chỉ từ 8 giờ tới 21 giờ (co_hoi_thuan.GIO_GUI).
Chỗ không chắc thì không soạn: thà bỏ lỡ một câu nhắn còn hơn nhắn nhầm người đã mua.
"""

import datetime
import json
import re

from vagabond.co_hoi_thuan import GIO_GUI, TRAN_MAC_DINH, da_mua_xong, ngay_gio
from vagabond.goi_y_sales_thuan import bo_dau
from vagabond.tin_tu_dong_thuan import _O, O_XUNG, TRAN_CHU

GIO_IM = 3
GIO_TRUOC_HAN = 2
SL_LON = 20
# Zalo OA nhắn được 7 ngày nhưng chỉ miễn phí 48 giờ đầu.
MOC_TIN_2 = {"zalo": 48}

O_BANH, O_NGAY, O_DON, O_LINK = "[Tên bánh]", "[Ngày nhận]", "[Mã đơn]", "[Link thanh toán]"
# Mã, tên, khách dừng ở đâu, ô dùng được, (chữ tin 1, chữ tin 2). Chữ rỗng: không có tin đó.
NHOM_NHAC_KHACH = (
	("hoi_gia", "Hỏi giá, xin menu rồi im", "Khách hỏi giá hoặc menu, chưa chọn bánh.", (),
		("Dạ [anh/chị] định nhận bánh ngày nào ạ? Em xem giúp những mẫu còn kịp ngày đó.",
			"Dạ em gửi lại trang bánh có đủ ảnh, size và giá ạ. Ưng mẫu nào [anh/chị] nhắn em nhé: thevagabondpatisserie.com/dat-truoc")),
	("chua_size", "Thích một mẫu, chưa chọn size", "Khách nhắc tên bánh nhưng chưa rõ size.", (O_BANH,),
		("Dạ bánh [Tên bánh] [anh/chị] dùng cho khoảng mấy người ạ? Em chọn size vừa đủ cho tiệc.",
			"Dạ nếu còn phân vân size bánh [Tên bánh], [anh/chị] cho em biết số người, em gợi ý ngay ạ.")),
	("chua_ngay", "Đã chọn bánh, chưa có ngày giờ", "Khách chọn bánh rồi, chưa nói ngày nhận.", (O_BANH,),
		("Dạ bánh [Tên bánh] em giao tận nơi hay [anh/chị] ghé lấy ạ? Cho em xin thêm ngày giờ nhận là em lên đơn được rồi.",
			"Dạ em vẫn chờ ngày giờ nhận bánh [Tên bánh] của [anh/chị] ạ. Khi nào tiện [anh/chị] nhắn, em lên đơn ngay.")),
	("phi_giao", "Nghe phí giao rồi im", "Tin cuối của tiệm là báo phí giao.", (),
		("Dạ [anh/chị] có tiện ghé lấy bánh không ạ? Nhận tại 9 Trần Cao Vân hoặc 307/1 Nguyễn Văn Trỗi thì không mất phí giao.", "")),
	("chua_tra", "Có đơn, chưa thanh toán", "Đơn lên từ Madeleine đã gửi link mà chưa trả tiền.", (O_DON, O_LINK),
		("Dạ đơn [Mã đơn] em chưa thấy thanh toán ạ. [anh/chị] có cần đổi món, giờ nhận hay cách trả không để em sửa giúp?",
			"Dạ em gửi lại link đơn [Mã đơn] để [anh/chị] tiện thanh toán ạ: [Link thanh toán]. Nếu đổi ý, [anh/chị] nhắn em một tiếng là được.")),
	("mo_phieu", "Mở phiếu đặt bánh mà chưa gửi", "Khách đã mở phiếu đặt bánh nhưng chưa bấm gửi.", (),
		("Dạ phiếu đặt bánh em gửi có chỗ nào khó điền không ạ? [anh/chị] nhắn thông tin ở đây, em điền giúp.", "")),
	("xem_lai", "Nói để xem lại, hỏi người nhà", "Soạn vào sáng hôm sau, chỉ khi Kiểm bánh còn số cho ngày khách cần.", (O_BANH, O_NGAY),
		("Dạ bánh [Tên bánh] cho ngày [Ngày nhận] hiện vẫn còn nhận ạ. [anh/chị] cần em tư vấn thêm gì không?", "")),
)
_THEO_MA = dict((x[0], x) for x in NHOM_NHAC_KHACH)
KHI = {1: "Tin 1: sau %d giờ khách im" % GIO_IM, 2: "Tin 2: khoảng %d giờ trước khi hết giờ nhắn" % GIO_TRUOC_HAN}
MAU_THU = {O_BANH: "Panettone Classic", O_NGAY: "24/12", O_DON: "VGB2612D0042",
	O_LINK: "https://thevagabondpatisserie.com/don-hang/VGB2612D0042-k7m2xq9p"}


# ---------------------------------------------------------------- cài đặt

def doc_cai(v):
	"""Ô cài đặt (JSON) -> {"bat", "tu", "nhom": {mã: {"bat", "chu": {1: , 2: }}}}. Chưa lưu thì mọi thứ TẮT."""
	try:
		d = json.loads(v) if isinstance(v, str) and v.strip() else (v or {})
	except ValueError:
		d = {}
	d = d if isinstance(d, dict) else {}
	luu = d.get("nhom") if isinstance(d.get("nhom"), dict) else {}
	nhom = {}
	for ma, _ten, _khi, _o, chu in NHOM_NHAC_KHACH:
		x = luu.get(ma) if isinstance(luu.get(ma), dict) else {}
		sua = x.get("chu") if isinstance(x.get("chu"), dict) else {}
		nhom[ma] = {"bat": 1 if x.get("bat") else 0, "chu": {}}
		for lan in (1, 2):
			s = sua.get(str(lan))
			nhom[ma]["chu"][lan] = s if chu[lan - 1] and isinstance(s, str) and s.strip() else chu[lan - 1]
	return {"bat": 1 if d.get("bat") else 0, "tu": str(d.get("tu") or ""), "nhom": nhom}


def o_cua(ma):
	return (O_XUNG,) + tuple(_THEO_MA[ma][3])


def cho_man(k):
	"""Phần Nhắn lại khách của màn Cài đặt trợ lý."""
	ra = []
	for ma, ten, khi, _o, chu in NHOM_NHAC_KHACH:
		x = k["nhom"][ma]
		ra.append({"ma": ma, "ten": ten, "khi_nao": khi, "bat": x["bat"], "tin": [
			{"ma": "nl:%s:%d" % (ma, lan), "ten": "%s, tin %d" % (ten, lan), "khi_nao": KHI[lan] if ma != "xem_lai" else "Một tin, sáng hôm sau",
				"chu": x["chu"][lan], "chu_mac_dinh": chu[lan - 1], "da_sua": 1 if x["chu"][lan] != chu[lan - 1] else 0, "o": list(o_cua(ma))}
			for lan in (1, 2) if chu[lan - 1]]})
	return {"bat": k["bat"], "nhom": ra}


def tach_ma(ma):
	"""'nl:hoi_gia:1' -> ('hoi_gia', 1); lạ thì (None, 0)."""
	p = str(ma or "").split(":")
	if len(p) == 3 and p[0] == "nl" and p[1] in _THEO_MA and p[2] in ("1", "2") and _THEO_MA[p[1]][4][int(p[2]) - 1]:
		return p[1], int(p[2])
	return None, 0


def kiem_chu(ma, lan, chu):
	"""Câu lỗi của một chữ, [] nếu lưu được."""
	from vagabond.hop_thu_thuan import so_tai_khoan_trong

	ten, chu = "%s, tin %d" % (_THEO_MA[ma][1], lan), str(chu or "")
	if not chu.strip():
		return ["%s trống: nhập chữ hoặc bấm Về chữ mặc định." % ten]
	loi = []
	if len(chu) > TRAN_CHU:
		loi.append("%s dài quá %d ký tự." % (ten, TRAN_CHU))
	duoc = set(o.lower() for o in o_cua(ma))
	la = sorted(set("[%s]" % x for x in _O.findall(chu) if ("[%s]" % x).lower() not in duoc))
	if la:
		loi.append("%s có ô %s mà máy không điền được. Chỉ dùng: %s." % (ten, ", ".join(la), ", ".join(o_cua(ma))))
	if so_tai_khoan_trong(_O.sub(" ", chu)):
		loi.append("%s có dãy số giống số tài khoản ngân hàng, bỏ dãy số đó đi." % ten)
	return loi


def kiem_luu(cu, d, bay_gio):
	"""Gộp phần màn gửi lên {"bat", "nhom": {mã: {"bat", "chu": {"1": , "2": }}}} vào cu. Trả (JSON, lỗi).
	Bật từ lúc nào thì chỉ xét chat im từ lúc đó, để không soạn một loạt cho chat cũ."""
	d = d if isinstance(d, dict) else {}
	loi, nhom = [], {}
	gui_nhom = d.get("nhom") if isinstance(d.get("nhom"), dict) else {}
	for ma, _ten, _khi, _o, goc in NHOM_NHAC_KHACH:
		x, g = cu["nhom"][ma], gui_nhom.get(ma) if isinstance(gui_nhom.get(ma), dict) else {}
		gc = g.get("chu") if isinstance(g.get("chu"), dict) else {}
		chu = {}
		for lan in (1, 2):
			if not goc[lan - 1]:
				continue
			c = gc.get(str(lan))
			c = str(x["chu"][lan] if c is None else c).replace("\r\n", "\n").strip()
			loi += kiem_chu(ma, lan, c)
			if c != goc[lan - 1]:
				chu[str(lan)] = c
		nhom[ma] = {"bat": 1 if (x["bat"] if g.get("bat") is None else g["bat"]) else 0, "chu": chu}
	bat = 1 if (cu["bat"] if d.get("bat") is None else d["bat"]) else 0
	tu = cu["tu"]
	if bat and (not cu["bat"] or not tu):
		tu = bay_gio.strftime("%Y-%m-%d %H:%M:%S")
	return json.dumps({"bat": bat, "tu": tu, "nhom": nhom}, ensure_ascii=False, sort_keys=True), loi


# ---------------------------------------------------------------- đọc tin (so trên chữ đã bỏ dấu)

CHU_TIEM_HEN_BAO = re.compile(r"\bde em (hoi|kiem tra|check|xem lai|bao)\b|\bem (se )?(bao|nhan|phan hoi|tra loi) lai\b(?! bep)|"
	r"\bcho em (xin )?(it phut|vai phut|chut|mot chut|xiu|ti|lat)\b|\bbep (se )?(bao|phan hoi)\b")
_DAT_ROI = re.compile(r"\b(da|vua|moi) (dat|mua)\b|\b(dat|mua)( banh)?( (tren|qua|o) \w+)? (roi|xong)\b|\b(mua|dat) (cho|ben|tiem) khac\b")
_NOI_KHAC = re.compile(r"\b(mua|dat|lay)( banh)?( o)? (cho|ben|tiem|noi) khac\b")
CHU_KHACH_THOI = re.compile(r"\bkhong (mua|dat|lay|can)( banh)?( nua| dau)\b|\bthoi (khong|khoi|em|de)\b|\bkhoi (can|nhan)\b|\bdung nhan\b|"
	r"\bhuy (don|giup|banh)\b|\b(de|hen) (dip|khi|lan) (khac|sau)\b")
_CHUA = re.compile(r"\b(chua|khong) (dat|mua)\b")
_DI_UNG = re.compile(r"\bdi ung\b")
CHU_KHACH_XEM_LAI = re.compile(r"\bde ((em|chi|anh|minh|c|a|e|toi) )?(xem|suy nghi|nghi|hoi|ban|tinh)\b|\bsuy nghi them\b|\bxem lai\b|"
	r"\b(hoi|ban)( lai)?( y)? (chong|vo|ong xa|ba xa|me|gia dinh|nguoi nha|sep)\b")
_CONG_TY = re.compile(r"\bcong ty\b|\btea ?break\b|\bsu kien\b|\bhop dong\b|\bbao gia\b|\bso luong (lon|nhieu)\b")
_PHI = re.compile(r"\bphi (giao|ship|van chuyen)\b|\btien ship\b")


def _chu(tin, chieu):
	return [bo_dau(x.get("noi_dung")) for x in tin if x.get("chieu") == chieu]


def khoi_cuoi(tin):
	"""(tin khách liền trước, tin tiệm sau cùng) ở cuối cuộc chat. tin: cũ trước."""
	i = len(tin)
	while i and tin[i - 1].get("chieu") == "Ra":
		i -= 1
	j = i
	while j and tin[j - 1].get("chieu") == "Vào":
		j -= 1
	return tin[j:i], tin[i:]


# ---------------------------------------------------------------- giờ nhắn

def vao_gio(luc):
	"""Dời vào khung 8 giờ tới 21 giờ: đêm thì sang 8 giờ sáng kế tiếp."""
	if luc.hour < GIO_GUI[0]:
		return luc.replace(hour=GIO_GUI[0], minute=0, second=0, microsecond=0)
	if luc.hour >= GIO_GUI[1]:
		return (luc + datetime.timedelta(days=1)).replace(hour=GIO_GUI[0], minute=0, second=0, microsecond=0)
	return luc


def _sang_mai(luc):
	return (luc + datetime.timedelta(days=1)).replace(hour=GIO_GUI[0], minute=0, second=0, microsecond=0)


def den_gio(nhom, lan, kenh, khach_luc, tiem_luc, han):
	"""Lúc soạn câu; None khi rơi ra ngoài giờ được nhắn."""
	som = tiem_luc + datetime.timedelta(hours=GIO_IM)
	if lan == 1:
		luc = max(som, _sang_mai(tiem_luc)) if nhom == "xem_lai" else som
	elif kenh == "zalo_cn":
		luc = max(som, _sang_mai(tiem_luc))
	else:
		h = min(han, khach_luc + datetime.timedelta(hours=MOC_TIN_2[kenh])) if kenh in MOC_TIN_2 else han
		luc = max(som, h - datetime.timedelta(hours=GIO_TRUOC_HAN))
	luc = vao_gio(luc)
	return luc if luc < han else None


# ---------------------------------------------------------------- chọn việc

SOAN, SALES, THOI = "soan", "sales", "thoi"


def _thoi(ly_do):
	return {"viec": THOI, "ly_do": ly_do}


def tach_lan_mua(tin, don=()):
	"""Khách mua xong rồi hỏi mua tiếp ngay trong lượt chat: (tin của lần trước, tin của lần đang hỏi). THUẦN.

	don: lúc lên của các đơn còn hiệu lực. Đã mua xong hay chưa chỉ hỏi co_hoi_thuan.da_mua_xong. Không thấy lần
	mới do chính khách mở lời thì trả ([], tin): coi như vẫn là lần cũ."""
	tin = list(tin or [])
	if not da_mua_xong(tin, don):
		for i in range(len(tin) - 1, 0, -1):
			if da_mua_xong(tin[:i], don):
				return (tin[:i], tin[i:]) if tin[i].get("chieu") == "Vào" else ([], tin)
	return [], tin


def chon(d, hom_nay):
	"""Khách dừng ở đâu, còn được nhắn không. Chưa xét giờ.

	d: loai, giai_doan, khieu_nai, hua, tu_choi (chữ lý do hồ sơ), tin (lượt hiện tại, cũ trước), don
	(None hoặc {ma, tien, ngay}), da_mua, form, moi (gợi ý đọc tới tin khách cuối), dien, goi_y_mon,
	ten_mon, con (hàm (tên, ngày) -> số còn nhận hoặc None), da_gui (tin nhắn lại từ lúc khách im),
	tin_truoc (tin của lần mua trước, chỉ để dò dị ứng), da_bo (Sales đã bấm Bỏ), lien_he (lần liên hệ trong 7 ngày).
	Trả {viec: soan|sales|thoi, nhom, lan, gia_tri, ly_do}."""
	khach, tiem = khoi_cuoi(d.get("tin") or [])
	if not khach or not tiem:
		return _thoi("chưa tới lượt nhắn lại")
	vao = _chu(d["tin"], "Vào")
	if d.get("giai_doan") == "Đã nhận":
		return _thoi("đơn đã xong")
	if d.get("khieu_nai") or d.get("loai") == "Khiếu nại":
		return _thoi("khách đang khiếu nại")
	if d.get("hua"):
		return _thoi("Sales đã đặt giờ nhắn lại")
	if d.get("tu_choi"):
		return _thoi(d["tu_choi"])
	if d.get("da_bo"):
		return _thoi("Sales đã bỏ câu nhắn lại")
	da_gui = int(d.get("da_gui") or 0)
	if da_gui >= 2 or int(d.get("lien_he") or 0) >= TRAN_MAC_DINH:
		return _thoi("đã nhắn đủ số lần")
	if any(_DI_UNG.search(x) for x in vao + _chu(d.get("tin_truoc") or [], "Vào")):
		return _thoi("khách có nhắc dị ứng")
	if any(CHU_KHACH_THOI.search(x) for x in vao):
		return _thoi("khách nói thôi")
	if d.get("da_mua"):
		return _thoi("khách đã mua")
	don = d.get("don")
	# Đơn chưa trả mà khách đã mua nơi khác thì cũng thôi. "Chị đặt rồi" thì có thể là chính đơn này: xét sau.
	if any(_NOI_KHAC.search(x) and not _CHUA.search(x) for x in vao):
		return _thoi("khách nói đã đặt nơi khác")
	no = any(CHU_TIEM_HEN_BAO.search(x) for x in _chu(tiem, "Ra"))

	def soan(nhom, gia_tri=None, bo_tin_1=False):
		if bo_tin_1 and da_gui:
			return _thoi("đã gửi trang bánh")
		lan = 2 if da_gui or bo_tin_1 else 1
		if not _THEO_MA[nhom][4][lan - 1]:
			return _thoi("nhóm này chỉ một tin")
		return {"viec": SOAN, "nhom": nhom, "lan": lan, "gia_tri": gia_tri or {}, "ly_do": _THEO_MA[nhom][1]}

	def sales(ly_do):
		return {"viec": SALES, "ly_do": ly_do}

	if don:
		if don.get("tien") != "cho_tra":
			return _thoi("đơn không chờ thanh toán")
		if str(don.get("ngay") or "9999")[:10] < hom_nay:
			return _thoi("ngày nhận đã qua")
		if no:
			return sales("Tiệm hẹn báo lại mà khách chưa nhận được câu trả lời.")
		return soan("chua_tra", {O_DON: don["ma"]})
	if any(_DAT_ROI.search(x) and not _CHUA.search(x) for x in vao):
		return _thoi("khách nói đã đặt")
	if no:
		return sales("Tiệm hẹn báo lại mà khách chưa nhận được câu trả lời.")
	if d.get("form"):
		return soan("mo_phieu")
	if d.get("loai") not in ("Hỏi mua", "Chốt đơn") and d.get("giai_doan") != "Lên đơn":
		return _thoi("không phải khách hỏi mua")
	if not d.get("moi"):
		return _thoi("trợ lý chưa đọc tới tin cuối")
	dien, mon = d.get("dien") or {}, (d.get("dien") or {}).get("mon") or []
	if any(_CONG_TY.search(x) for x in vao) or sum(int(x.get("sl") or 0) for x in mon) >= SL_LON:
		return sales("Khách công ty hoặc đặt số lượng: Sales gọi điện.")
	ngay = str(dien.get("ngay") or "")[:10]
	if ngay and ngay < hom_nay:
		return _thoi("ngày cần bánh đã qua")
	ten = str((d.get("ten_mon") or {}).get(mon[0]["ma"]) or "") if mon else ""
	if ten and ngay:
		con = d["con"](ten, ngay) if d.get("con") else None
		if con is not None and con <= 0:
			return sales("Bánh %s ngày %s đã hết: gợi ý mẫu khác." % (ten, ngay_ngan(ngay)))
	else:
		con = None
	if any(CHU_KHACH_XEM_LAI.search(x) for x in _chu(khach, "Vào")):
		if con is None:
			return _thoi("chưa rõ bánh, ngày hoặc số còn nhận")
		return soan("xem_lai", {O_BANH: ten, O_NGAY: ngay_ngan(ngay)})
	if not dien.get("tai_quay") and any(_PHI.search(x) and re.search(r"\d", x) for x in _chu(tiem, "Ra")):
		return soan("phi_giao")
	if not mon and d.get("goi_y_mon"):
		return soan("chua_size", {O_BANH: str(d["goi_y_mon"][0].get("ten") or "")}) if d["goi_y_mon"][0].get("ten") else _thoi("chưa rõ tên bánh")
	if mon:
		if not ten:
			return _thoi("chưa rõ tên bánh")
		if not ngay:
			return soan("chua_ngay", {O_BANH: ten})
		if not dien.get("tai_quay") and not dien.get("dia_chi"):
			return sales("Khách đã chọn bánh và ngày, còn thiếu cách nhận hoặc địa chỉ.")
		return sales("Khách đã nói đủ thông tin mà chưa có đơn: Sales lên đơn.")
	# Khách đã nói ngày thì không hỏi lại ngày, chỉ gửi trang bánh ở tin 2.
	return soan("hoi_gia", bo_tin_1=bool(ngay))


def ngay_ngan(s):
	return "%s/%s" % (s[8:10], s[5:7])


def quyet(d, k, bay_gio):
	"""chon() rồi xét công tắc và giờ. Thêm: kenh, khach_luc, tiem_luc, han. Chưa tới giờ thì viec "cho"."""
	khach_luc, tiem_luc, han = ngay_gio(d.get("khach_luc")), ngay_gio(d.get("tiem_luc")), ngay_gio(d.get("han"))
	if not (khach_luc and tiem_luc and han) or bay_gio >= han:
		return _thoi("hết giờ nhắn")
	r = chon(d, bay_gio.strftime("%Y-%m-%d"))
	if r["viec"] == THOI:
		return r
	if r["viec"] == SOAN and not k["nhom"][r["nhom"]]["bat"]:
		return _thoi("nhóm này đang tắt")
	luc = den_gio(r.get("nhom"), r.get("lan") or 1, d.get("kenh"), khach_luc, tiem_luc, han)
	if luc is None:
		return _thoi("tới giờ nhắn thì đã hết hạn của kênh")
	if bay_gio < luc or not (GIO_GUI[0] <= bay_gio.hour < GIO_GUI[1]):
		return dict(r, viec="cho", sau=r["viec"], luc=luc)
	return dict(r, luc=luc)


def so_con(ds, ten):
	"""Số còn nhận của món tên `ten` trong ds của tro_ly_tu_lieu.con_nhan; không khớp chắc một dòng thì None."""
	t = " %s " % bo_dau(ten)
	khop = [x for x in ds or [] if bo_dau(x.get("ten")) and " %s " % bo_dau(x["ten"]) in t]
	if khop:
		dai = max(len(bo_dau(x["ten"])) for x in khop)
		khop = [x for x in khop if len(bo_dau(x["ten"])) == dai]
	if len(khop) > 1:
		khop = [x for x in khop if x.get("co") and re.sub(r"\D", "", x["co"]) in re.findall(r"\d+", t)]
	if len(khop) != 1 or khop[0].get("chua_ro") or khop[0].get("so") is None:
		return None
	return int(khop[0]["so"])
