# -*- coding: utf-8 -*-
"""v1229 Trưởng phòng Sales ảo: phần THUẦN. Chọn ai nhận việc, khi nào nhắc, khi nào chuyển quản lý, năm dòng báo cáo.

Số và người nhận tính bằng luật cố định, không gọi AI: hết trần chi AI thì việc và báo cáo vẫn chạy.
Máy không chấm điểm, không xếp hạng ai.
"""

import datetime

TAT, HIEN, GIAO = "tat", "hien", "giao"
CHE_DO = ((HIEN, "Chỉ hiện"), (GIAO, "Tự giao"), (TAT, "Tắt"))
THU_NGAY = 14          # chạy thử chừng này ngày rồi mới gợi ý bật Tự giao
TRAN_MOI_NGUOI = 3     # mỗi người mỗi ngày máy giao tối đa chừng này việc
NHAC_SAU = 120         # giao quá chừng này phút mà chưa bấm Đang làm thì nhắc một lần
LEN_SAU = 60           # nhắc rồi thêm chừng này phút vẫn vậy thì chuyển quản lý
GIO_TU, GIO_DEN = 8, 21
GIO_QUAN_LY = 10       # trước giờ này mà chưa Sales nào vào ca thì chờ, không dồn việc sáng cho quản lý
TEN = "Éclair Tôm Tươi"  # anh Việt đặt tên trưởng phòng Sales ảo 02/01/2027: bán đắt như tôm tươi. Màn app giữ cùng tên ở HSL_TEN (58-crm.js)
TEN_GON = TEN.split(" ")[0]  # tiêu đề thông báo iPhone chỉ hiện chừng 20 chữ
VI_HET_NGUOI = "không còn ai trong ca nhận được"
LUAT_SALES = ("mua_dem_cu", "mua_thua", "mua_web_dong")
LUAT_QUAN_LY = ("mua_lech",)
LUAT_TU_XONG = ("mua_dem_cu", "mua_lech", "mua_web_dong")


def lay(tho):
	"""Cài đặt đã lưu. Chưa lưu gì hay chế độ lạ thì là Chỉ hiện: máy không tự giao khi chưa ai bật."""
	tho = tho if isinstance(tho, dict) else {}
	cd = tho.get("che_do")
	return {"che_do": cd if cd in (TAT, HIEN, GIAO) else HIEN, "tu": str(tho.get("tu") or "")}


def la_sales(bo_phan):
	return str(bo_phan or "").split(" - ")[0].strip() == "Sales"


def quan_ly_that(co_vai, bo_phan, quan):
	"""Trong những người có vai quản lý Sales trên app, ai thật sự quản phòng Sales.

	Vai này cấp cho nhiều bộ phận khác để xem đơn, nên không dùng một mình nó để chuyển việc (31/12/2026: việc đếm bánh vào Marketing).
	bo_phan: {tài khoản: bộ phận trong Nhân sự}; quan: tài khoản được giao quản lý bộ phận Sales ở Quyền nhân sự.
	Thứ tự: người của phòng Sales đang quản phòng này; không có thì người có vai trong phòng Sales; không có nữa thì người quản từ bộ phận khác."""
	trong = [u for u in co_vai if la_sales((bo_phan or {}).get(u))]
	return [u for u in trong if u in quan] or trong or [u for u in co_vai if u in quan]


def chia(viec, trong_ca, quan_ly, da_giu):
	"""Ai nhận việc nào. Trả [{khoa, nguoi, vi}], nguoi rỗng là chưa có ai nhận được.

	trong_ca, quan_ly: tài khoản đã lọc đủ điều kiện, theo thứ tự ưu tiên. da_giu: {tài khoản: số việc máy đã giao hôm nay}."""
	giu, ra = dict(da_giu or {}), []
	for x in viec or []:
		nguoi, vi = "", "chưa có ai nhận được"
		if x["luat"] not in LUAT_QUAN_LY:
			ung = [u for u in trong_ca if giu.get(u, 0) < TRAN_MOI_NGUOI]
			if ung:
				nguoi, vi = min(ung, key=lambda u: (giu.get(u, 0), trong_ca.index(u))), "đang trong ca, ít việc nhất"
		if not nguoi and quan_ly:
			nguoi, vi = quan_ly[0], "việc của quản lý" if x["luat"] in LUAT_QUAN_LY else VI_HET_NGUOI
		if nguoi:
			giu[nguoi] = giu.get(nguoi, 0) + 1
		ra.append({"khoa": x["khoa"], "nguoi": nguoi, "vi": vi})
	return ra


def vi_sao_xong(khoa, tinh_hinh, con_nhieu):
	"""Việc này đã thật sự hết chưa: câu lý do, hoặc rỗng khi còn. Đọc thẳng số của mùa.

	Không suy từ việc nhận định biến mất: mỗi món chỉ hiện một nhận định, số đếm vừa cũ là dòng web đang tắt bị che dù web vẫn tắt."""
	luat = khoa.split("|", 1)[0]
	if luat == "mua_web_dong":
		x = next((x for x in tinh_hinh if khoa == "mua_web_dong|%s|%s" % (x["ma"], x["mua"])), None)
		if x is None:
			return "món không còn trong mùa đang bán"
		if x["tren_web"]:
			return "web đã mở lại"
		return "bánh gần hết" if x["con"] < con_nhieu and not x["dem_cu"] else ""
	ds = [x for x in tinh_hinh if khoa == "%s|%s|" % (luat, x["mua"])]
	if not ds:
		return "mùa đã hết bán"
	if luat == "mua_dem_cu":
		return "" if any(x["dem_cu"] for x in ds) else "đã đếm lại"
	if luat == "mua_lech":
		return "" if any(x["lech_han"] for x in ds) else "đã đếm lại"
	return ""


def buoc_tiep(v, dang_ca, bay_gio):
	"""Việc máy đã giao mà còn mở thì làm gì tiếp: "nhac", "len" hoặc "". Mỗi việc nhắc một lần, chuyển quản lý một lần.

	v: {giao_luc, dang_lam, nhac, len, nguoi: [tài khoản]}; dang_ca: tập tài khoản đang trong ca."""
	if v.get("len") or not GIO_TU <= bay_gio.hour < GIO_DEN:
		return ""
	if not any(u in dang_ca for u in v.get("nguoi") or []):
		return "len"
	if v.get("dang_lam"):
		return ""
	if not v.get("nhac"):
		return "nhac" if bay_gio - v["giao_luc"] >= datetime.timedelta(minutes=NHAC_SAU) else ""
	return "len" if bay_gio - v["nhac"] >= datetime.timedelta(minutes=LEN_SAU) else ""


def _ke(ds, n=2):
	return ", ".join(ds[:n]) + (" và %d món nữa" % (len(ds) - n) if len(ds) > n else "")


def nam_dong(d):
	"""Năm dòng cuối ngày. d: phần nào đọc hỏng thì None, dòng đó nói thẳng là chưa đọc được, không ghi 0."""
	mua, don, khach, viec = d.get("mua"), d.get("don"), d.get("khach"), d.get("viec")
	hong = {"chu": "Chưa đọc được", "mau": "x"}
	if mua is None:
		b1 = b2 = hong
	elif not mua:
		b1, b2 = {"chu": "Không có mùa nào đang bán", "mau": "x"}, {"chu": "Không có", "mau": "g"}
	else:
		cu = [x["ten"] for x in mua if x["dem_cu"]]
		thua = [x for x in mua if x["thua"] and not x["dem_cu"]]
		b1 = {"chu": "%s món, còn bán %s cái%s" % (len(mua), sum(max(0, x["con"]) for x in mua), ". %d món số chưa chắc, cần đếm lại" % len(cu) if cu else ""), "mau": "y" if cu else "g"}
		b2 = {"chu": _ke(["%s thừa %d" % (x["ten"], x["thua"]) for x in sorted(thua, key=lambda x: -x["thua"])]) if thua else "Không có món nào", "mau": "r" if thua else "g"}
		if cu and not thua:
			b2 = {"chu": "Chưa chắc, còn %d món cần đếm" % len(cu), "mau": "y"}
	b3 = hong if don is None else {"chu": "%d đơn, %d chưa phân công, %d chưa trả tiền" % (don["tong"], don["gan"], don["tra"]), "mau": "y" if don["gan"] or don["tra"] else "g"}
	if don and don.get("thieu"):
		b3 = {"chu": "Chưa đọc đủ, thiếu đơn %s. Mới thấy %s" % (", ".join(don["thieu"]), b3["chu"]), "mau": "x"}
	b4 = hong if khach is None else {"chu": "%d khách đang chờ trả lời quá 2 giờ" % khach if khach else "Không khách nào chờ quá 2 giờ", "mau": "r" if khach else "g"}
	if viec is None:
		b5 = hong
	elif d.get("che_do") == GIAO:
		b5 = {"chu": TEN_GON + " giao %d, xong %d, còn mở %d" % (viec["giao"], viec["xong"], viec["mo"]), "mau": "y" if viec["mo"] else "g"}
	else:
		b5 = {"chu": TEN_GON + " định giao %d việc, chưa giao ai" % viec["dinh"], "mau": "b" if viec["dinh"] else "g"}
	return [dict(b1, ten="Bánh mùa", mo="/kiem-banh-theo-mua"), dict(b2, ten="Đang thừa", mo="/kiem-banh-theo-mua"), dict(b3, ten="Đơn giao hôm nay", mo="/quan-ly-don-hang-dat-truoc"),
		dict(b4, ten="Khách chờ", mo="/chat-tu-van-khach"), dict(b5, ten="Việc của Sales", mo="/viec-hom-nay")]


def o_so(d):
	"""Bốn ô số lớn đầu khối. Phần đọc hỏng thì so là "?", không ghi 0."""
	mua, don, khach = d.get("mua"), d.get("don"), d.get("khach")
	hong = {"so": "?", "phu": "Chưa đọc được", "mau": "x"}
	if mua is None:
		a = b = hong
	else:
		chac = [x for x in mua if not x["dem_cu"]]
		cu, thua = len(mua) - len(chac), sum(x["thua"] for x in chac)
		a = {"so": sum(max(0, x["con"]) for x in mua), "phu": "%d món cần đếm lại" % cu if cu else "%d món" % len(mua) if mua else "Không có mùa nào", "mau": "y" if cu else "g"}
		b = {"so": thua, "phu": "%d món" % sum(1 for x in chac if x["thua"]) if thua else "Còn %d món chưa đếm" % cu if cu else "Không món nào", "mau": "r" if thua else "y" if cu else "g"}
		if cu and not chac:
			b["so"] = "?"
	if don is None:
		c = hong
	elif don.get("thieu"):
		c = {"so": don["tong"], "phu": "Thiếu đơn %s" % ", ".join(don["thieu"]), "mau": "x"}
	else:
		c = {"so": don["tong"], "phu": "%d chưa phân công" % don["gan"] if don["gan"] else "%d chưa trả tiền" % don["tra"] if don["tra"] else "Đã phân công đủ", "mau": "y" if don["gan"] or don["tra"] else "g"}
	e = hong if khach is None else {"so": khach, "phu": "Chờ quá 2 giờ" if khach else "Không ai chờ lâu", "mau": "r" if khach else "g"}
	return [dict(a, ten="Bánh mùa còn", mo="/kiem-banh-theo-mua"), dict(b, ten="Có thể thừa", mo="/kiem-banh-theo-mua"),
		dict(c, ten="Đơn hôm nay", mo="/quan-ly-don-hang-dat-truoc"), dict(e, ten="Khách chờ", mo="/chat-tu-van-khach")]


def thanh_banh(mua):
	"""Mỗi món mùa một thanh: đã bán, còn bán kịp, có thể thừa (phần trăm trên chính món đó). Món đáng lo đứng trước.

	Số chưa chắc (đếm cũ) thì không nói thừa: thanh còn lại để xám cho tới khi đếm lại."""
	ra = []
	for x in mua or []:
		ngo, con, ban = bool(x["dem_cu"]), max(0, x["con"]), max(0, x["da_ban"])
		thua = 0 if ngo else min(con, x["thua"])
		chua = bool(x.get("chua_so"))
		if chua:
			bac, chip, mau = 2, "Cần đếm", "y"
		elif x["con"] < 0:
			bac, chip, mau = 0, "Bán quá %d" % -x["con"], "r"
		elif thua:
			bac, chip, mau = 1, "Có thể thừa %d" % thua, "r"
		elif ngo:
			bac, chip, mau = 2, "Cần đếm lại", "y"
		elif con and not x["tren_web"]:
			bac, chip, mau = 3, "Web đang tắt", "y"
		elif not con:
			bac, chip, mau = 5, "Đã hết", "x"
		else:
			bac, chip, mau = 4, "Ổn", "g"
		pt = lambda n: round(100.0 * n / (ban + con), 1) if ban + con else 0
		ra.append({"bac": bac, "ma": x["ma"], "ten": x["ten"], "hinh": x["hinh"], "ban": ban, "con": x["con"], "thua": thua, "ngay_con": x["ngay_con"], "ngo": int(ngo or chua), "chua_so": int(chua),
			"chip": chip, "mau": mau, "p_ban": 0 if chua else pt(ban), "p_con": 100 if chua else pt(con - thua), "p_thua": pt(thua)})
	return sorted(ra, key=lambda x: (x["bac"], -x["thua"], -x["con"]))


COT = (("cho", "Chờ giao"), ("giao", "Đã giao"), ("lam", "Đang làm"), ("xong", "Xong hôm nay"))
O_COT = {"Working": "lam", "Pending Review": "lam", "Completed": "xong"}


def cot_viec(dinh, viec):
	"""Bảng việc Sales theo bước. dinh: việc máy định giao; viec: Task thật đang mở và xong hôm nay."""
	the = {k: [] for k, _ in COT}
	for x in dinh or []:
		the["cho"].append({"tieu_de": x["tieu_de"], "nguoi": x.get("ten") or "", "phu": x["vi"][:1].upper() + x["vi"][1:], "ma": "", "mau": "x" if x.get("ten") else "r"})
	for v in viec or []:
		k = O_COT.get(v["status"], "giao")
		phu = "Xong %s" % v["luc"] if k == "xong" else ("Đã chuyển quản lý, " if v.get("len") else "Đã nhắc, " if v.get("nhac") else "") + "giao %s" % v["luc"]
		the[k].append({"tieu_de": v["tieu_de"], "nguoi": v["nguoi"], "phu": phu[0].upper() + phu[1:], "ma": v["name"], "mau": "g" if k == "xong" else "r" if v.get("len") or v["status"] == "Overdue" else "y" if v.get("nhac") else "b"})
	return [{"k": k, "ten": t, "the": the[k]} for k, t in COT]


def can_quyet(d, hom_nay):
	"""Việc chỉ anh quyết được. Rỗng là không có gì."""
	ra = []
	for x in sorted(d.get("mua") or [], key=lambda x: -x["thua"]):
		# Còn ít ngày mà thừa nhiều thì mời khách thêm không kịp, phải quyết giảm giá hay ngưng làm.
		if x["thua"] and x["ngay_con"] <= 3 and not x["dem_cu"]:
			ra.append({"chu": "%s còn %d cái, còn %d ngày bán, có thể thừa %d. Giảm giá, đem tặng hay để vậy?" % (x["ten"], x["con"], x["ngay_con"], x["thua"]), "mo": "/kiem-banh-theo-mua"})
	khong = [x for x in d.get("dinh") or [] if not x["nguoi"]]
	if khong:
		ra.append({"chu": "%d việc của Sales chưa có ai nhận: không ai đang trong ca và chưa có quản lý Sales. Giao cho ai?" % len(khong), "mo": "/viec-hom-nay"})
	tu = str(d.get("tu") or "")[:10]
	if d.get("che_do") == HIEN and tu:
		n = (hom_nay - datetime.date.fromisoformat(tu)).days
		if n >= THU_NGAY:
			ra.append({"chu": TEN_GON + " đã chạy thử %d ngày. Xem danh sách bên dưới, thấy đúng thì bật Tự giao." % n, "mo": ""})
	return ra[:4]


def tin_toi(dong, quyet):
	"""(tiêu đề, thân) của thông báo tối. iPhone chỉ hiện chừng 20 chữ ở tiêu đề."""
	xau = [x for x in dong if x["mau"] in ("r", "y", "x")]
	than = ". ".join("%s: %s" % (x["ten"], x["chu"]) for x in (xau or dong)[:3])
	return TEN_GON + (": %d việc cần anh" % len(quyet) if quyet else ": Sales hôm nay"), than[:220]
