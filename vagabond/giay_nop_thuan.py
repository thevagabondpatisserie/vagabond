# -*- coding: utf-8 -*-
"""Món bếp phải ghi giấy hôm nay, đếm đã ghi, chốt tuần thưởng (anh Việt 30 và 31/12/2026). Phần THUẦN, không chạm Frappe.

Danh sách món tính từ phiếu Yêu cầu sản xuất, không chờ ai in giấy. Mỗi món ghi một lần một tuần, chia đều sáu ngày.
Bếp ghi vào phiếu, sổ tay hay giấy trắng đều được. Máy đọc ảnh bếp gửi nhóm Zalo (giay_bep_zalo.py) rồi so tên, mã với món phải ghi.
Thưởng tính cho cả bếp theo tuần, không theo từng tờ hay từng người, để mọi người xúm vào phụ nhau."""

import re
from datetime import date, datetime, time, timedelta

from vagabond.giay_bep_so_banh_thuan import bo_dau, doc_ngay
from vagabond.giay_bep_thuan import ten_gon

MON = "mon"
GIO_SANG_NGAY = 17
# Nộp muộn nhất 12:00 trưa hôm sau thì ngày đó còn tính là đủ.
HAN_GIO = 12
NGAY_TUAN = 6
MON_TOI_DA = 15
THU = ("T2", "T3", "T4", "T5", "T6", "T7", "CN")


def ngay_lam(ngay_nhan, gui):
	"""Ngày bếp làm một phiếu Yêu cầu sản xuất: hôm trước ngày nhận, nhưng không sớm hơn lúc gửi phiếu. Gửi từ 17 giờ là cho ngày mai."""
	som = gui.date() + timedelta(days=1 if gui.hour >= GIO_SANG_NGAY else 0)
	return max(som, ngay_nhan - timedelta(days=1))


def khoa_mon(ngay, bep, ma):
	"""Khoá duy nhất: một bếp, một món, một ngày chỉ một dòng."""
	return ("%s|%s|%s|%s" % (ngay, bep, MON, ma))[:140]


def ma_cua(t):
	return str(t["mon"][0]["ma"]).upper() if t.get("mon") else ""


def giao_mon(can, to, nay, lan):
	"""Món giao thêm cho một bếp hôm nay, để mỗi món ghi một lần một tuần và chia đều các ngày còn lại tới thứ Bảy.

	can: [{ma, ten, moi, me}] món phiếu hôm nay cần. moi: chưa có công thức. me: số mẻ. to: các dòng của bếp từ đầu tuần, kể cả hôm qua.
	lan: {mã: ngày ghi gần nhất}. Món giao hôm qua chưa ghi thì hôm nay không giao lại: giấy không đề ngày sẽ không biết của hôm nào."""
	if nay.weekday() >= NGAY_TUAN:
		return []
	dau, qua = dau_tuan(nay), nay - timedelta(days=1)
	da = {ma_cua(t) for t in to if t["ngay"] >= dau and t.get("nop_luc")}
	da_truoc = {ma_cua(t) for t in to if dau <= t["ngay"] < nay and t.get("nop_luc")}
	hom_qua = {ma_cua(t) for t in to if t["ngay"] == qua and not t.get("nop_luc")}
	co = {ma_cua(t) for t in to if t["ngay"] == nay}
	# Món bếp tự ghi ngoài danh sách không chiếm chỗ của món được giao: dem_ngay đã lấy nó thay cho một món rồi, trừ ở đây nữa là tính hai lần.
	giao = {ma_cua(t) for t in to if t["ngay"] == nay and not t.get("them")}
	da_giao = {}
	for t in to:
		if dau <= t["ngay"] < nay:
			da_giao[ma_cua(t)] = da_giao.get(ma_cua(t), 0) + 1
	con = ({x["ma"] for x in can} | giao) - da_truoc - hom_qua
	so = min(MON_TOI_DA, -(-len(con) // (NGAY_TUAN - nay.weekday())))
	chon = [x for x in can if x["ma"] not in da | hom_qua | co]
	chon.sort(key=lambda x: (da_giao.get(x["ma"], 0), 0 if x.get("moi") else 1, lan.get(x["ma"]) or date.min, -float(x.get("me") or 0), x["ten"], x["ma"]))
	return chon[:max(0, so - len(giao))]


def ghep_bep(chu, cac):
	"""Tên bếp trên món thành tên bộ phận: "Pastry" ra "Bếp Pastry". Không ra đúng một thì rỗng."""
	x = _chuan(chu)
	if not x:
		return ""
	ra = [b for b in cac if _chuan(b) == x] or [b for b in cac if _tu(x) - {"bep"} and _tu(x) - {"bep"} <= _tu(b)]
	return ra[0] if len(ra) == 1 else ""


def han_nop(ngay):
	return datetime.combine(ngay + timedelta(days=1), time(HAN_GIO, 0))


def _chuan(s):
	return " ".join(re.findall(r"[a-z0-9]+", bo_dau(s)))


def _tu(s):
	return set(_chuan(s).split())


def danh_muc(cac_mon):
	"""Danh mục để tra tên viết tay: [{ma, ten}] thành [{ma, ten, khoa, tu}].

	Tên trong danh mục là "tên tiếng Anh, tên tiếng Việt (ghi chú)". Bếp hay chỉ viết một nửa, nên mỗi nửa là một tên gọi."""
	ra = []
	for m in cac_mon:
		ten = ten_gon(m["ten"])
		gon = re.sub(r"\([^)]*\)", " ", ten)
		khoa = {_chuan(x) for x in [ten, gon] + gon.split(",", 1) + ten.split(",", 1)} - {""}
		ra.append({"ma": str(m["ma"]).upper(), "ten": ten, "khoa": khoa, "tu": _tu(gon)})
	return ra


def tim_mon(ma, ten, dm):
	"""Món trong danh mục mà tờ giấy nói tới, None là không chắc. Có mã thì chỉ theo mã.

	Tên phải đúng hẳn một tên gọi, hoặc ít nhất hai chữ và mọi chữ chỉ có ở DUY NHẤT một món. Hợp hai món thì không đoán."""
	ma = str(ma or "").strip().upper()
	if ma:
		return next((m for m in dm if m["ma"] == ma), None)
	x = _chuan(ten_gon(str(ten or "")))
	ra = [m for m in dm if x and x in m["khoa"]]
	if not ra and len(_tu(x)) >= 2:
		ra = [m for m in dm if _tu(x) <= m["tu"]]
	return ra[0] if len(ra) == 1 else None


def khop(giay, luc, to, dm):
	"""Một lượt ảnh chứng minh món nào đã ghi: (tên các dòng được giao, [{ma, ten, ngay}] món ghi thêm ngoài danh sách giao).

	to: MỌI dòng từ đầu tuần, kể cả đã ghi: [{name, ngay, mon: [{ma}], nop_luc, bo_luc}]. Ảnh cũ được so lại mỗi lượt chạy, nên dòng đã ghi vẫn
	nằm trong phép so để giữ chỗ. Hợp hai ngày thì không đoán. Tờ còn trống thì không tính. Món tuần đó đã ghi rồi thì không thêm lần nữa."""
	xong, them = [], []
	hom = (luc - timedelta(hours=6)).date()  # gửi quá nửa đêm vẫn là giấy của ngày vừa làm
	for g in giay or []:
		if not isinstance(g, dict) or g.get("loai") != "can_me" or g.get("viet") is False:
			continue
		m = tim_mon(g.get("ma_btp"), g.get("ten"), dm)
		if not m:
			continue
		cua, d = [t for t in to if ma_cua(t) == m["ma"]], doc_ngay(g.get("ngay"), hom)
		# Bếp hay ghi lệch một ngày: món đã đúng thì nhận dòng hôm trước hay hôm sau.
		co = _cung_ngay(d, hom, cua, luc) or [t for t in cua if d and abs((t["ngay"] - d).days) == 1]
		if co:
			if len(co) == 1 and not co[0].get("nop_luc") and not co[0].get("bo_luc") and co[0]["name"] not in xong:
				xong.append(co[0]["name"])
			continue
		# Giấy cũ gửi trễ thì tính cho ngày gửi, để ngày cũ đã đủ không thành nộp trễ.
		ngay = d if d and d <= hom and luc <= han_nop(d) else hom
		if any(t["ngay"] == ngay or (t.get("nop_luc") and dau_tuan(t["ngay"]) == dau_tuan(ngay)) for t in cua) or m["ma"] in [x["ma"] for x in them]:
			continue
		them.append({"ma": m["ma"], "ten": m["ten"], "ngay": ngay})
	return xong, them


def _cung_ngay(d, hom, ds, luc):
	"""Các dòng hợp ngày trên giấy. Giấy không ghi ngày mà gửi buổi sáng thì có thể là giấy hôm qua nộp muộn: dòng hôm qua chưa có ảnh nào trước đó vẫn tính là hợp."""
	if d:
		return [t for t in ds if t["ngay"] == d]
	qua = hom - timedelta(days=1)
	return [t for t in ds if t["ngay"] == hom or (t["ngay"] == qua and luc <= han_nop(qua) and not (t.get("nop_luc") and t["nop_luc"] < luc))]


def dem_ngay(cac_to, ngay, bay_gio):
	"""Tình hình một bếp trong một ngày. du: 1 đủ, 0 không đủ, None còn hạn. Ngày không có món nào thì không tính là đủ.

	can: số món phải ghi. Bếp ghi món khác món được giao (dòng `them`) thì món đó thay cho một món được giao: phiếu Yêu cầu sản xuất không phải
	lúc nào cũng đúng việc bếp làm trong ngày, mà điều cần là mỗi ngày có đủ chừng ấy món được ghi, mỗi món một lần một tuần."""
	ds = [t for t in cac_to if t["ngay"] == ngay and not t.get("bo_luc")]
	han = han_nop(ngay)
	xong = [t for t in ds if t.get("nop_luc")]
	kip = [t for t in xong if t["nop_luc"] <= han]
	can = len([t for t in ds if not t.get("them")]) or min(1, len(ds))
	if ds and len(kip) >= can:
		du = 1
	else:
		du = 0 if bay_gio > han else None
	con = max(0, can - len(xong))
	return {"tong": len(ds), "can": can, "con": con, "xong": len(xong), "du": du, "thieu": [t for t in ds if not t.get("nop_luc")] if con else []}


def dau_tuan(d):
	return d - timedelta(days=d.weekday())


def tuan(cac_to, thu_hai, bay_gio, can):
	"""Sáu ngày thứ Hai tới thứ Bảy của một bếp: {ngay: [{t, du, in}], so, dat}.

	in: 1 khi ngày đó có món phải ghi. Ngày không có món nào không được tính là đủ, nhưng trên bảng không gạch chéo như ngày thiếu giấy."""
	dem = [dem_ngay(cac_to, thu_hai + timedelta(days=i), bay_gio) for i in range(NGAY_TUAN)]
	ngay = [{"t": THU[i], "du": x["du"], "in": 1 if x["tong"] else 0} for i, x in enumerate(dem)]
	so = sum(1 for x in ngay if x["du"] == 1)
	return {"ngay": ngay, "so": so, "dat": 1 if so >= can else 0}


def cau_tuan(so, can):
	"""can là 0 khi chương trình thưởng chưa bật: chỉ nói số ngày đủ giấy."""
	if not can:
		return "Tuần này đủ giấy %d ngày" % so
	return "Đủ giấy %d ngày, tuần này đạt" % so if so >= can else "Đủ giấy %d ngày, còn cần %d ngày" % (so, can - so)


def tuan_chot_duoc(thu_hai, bay_gio):
	"""Hết hạn nộp của ngày thứ Bảy thì tuần mới chốt được."""
	return bay_gio > han_nop(thu_hai + timedelta(days=NGAY_TUAN - 1))


def cac_tuan(tu_tuan, so_tuan):
	return [dau_tuan(tu_tuan) + timedelta(days=7 * i) for i in range(max(0, int(so_tuan or 0)))] if tu_tuan else []


def du_tru(so_nguoi, muc, so_tuan):
	"""Dự trù tối đa của cả chương trình, phải đưa giám đốc duyệt trước khi báo bếp."""
	return int(so_nguoi) * int(muc) * int(so_tuan)


def loi_soan(tuan_chon, cd, bay_gio, so_nguoi, da_chi):
	"""Vì sao chưa soạn được phiếu thưởng của tuần; rỗng là được. da_chi: tiền các tuần khác đã soạn."""
	if not cd["bat"]:
		return "Chương trình thưởng nộp giấy đang tắt."
	if tuan_chon not in cac_tuan(cd["tu_tuan"], cd["so_tuan"]):
		return "Tuần này không nằm trong chương trình."
	if not tuan_chot_duoc(tuan_chon, bay_gio):
		return "Tuần chưa hết hạn nộp giấy. Chốt từ trưa Chủ Nhật."
	if not so_nguoi:
		return "Tuần này không có bếp nào đạt, không có thưởng."
	if da_chi + so_nguoi * cd["muc"] > cd["tran"]:
		return "Tổng thưởng sẽ vượt mức đã duyệt. Muốn chi thêm thì giám đốc sửa mức trần trước."
	return ""


def loi_cai_dat(d, so_nguoi):
	"""Kiểm phần giám đốc khai. Rỗng là được."""
	if not isinstance(d.get("tu_tuan"), date) or d["tu_tuan"].weekday() != 0:
		return "Ngày bắt đầu phải là thứ Hai."
	if not 1 <= d["so_tuan"] <= 12:
		return "Số tuần từ 1 tới 12."
	if not 1 <= d["so_ngay_dat"] <= NGAY_TUAN:
		return "Số ngày đủ giấy từ 1 tới %d." % NGAY_TUAN
	if d["muc"] <= 0 or d["tran"] <= 0:
		return "Mức thưởng và mức trần phải lớn hơn 0."
	if d["muc"] * so_nguoi > d["tran"]:
		return "Mức trần chưa đủ cho một tuần."
	return ""


def cau_nhac(so, ten):
	"""(tiêu đề, nội dung) lời nhắc. Nhắc cả bếp số món còn thiếu, không nêu tên ai. ten: các món chưa ghi, có thể nhiều hơn số còn thiếu."""
	du = len(ten) - 3
	return "Còn %d món chưa ghi giấy" % so, "%s%s%s. Ghi vào phiếu, sổ tay hay giấy trắng đều được, rồi chụp gửi nhóm Zalo bếp." % (
		"Chọn trong: " if so < len(ten) else "", "; ".join(ten[:3]), " và %d món khác" % du if du > 0 else "")


def moc_nhac(ca, bay_gio, da):
	"""Người nào nhận lời nhắc lúc này: [(khoá, tài khoản)].

	ca: [{u, bep, bd, kt}] người đang trong ca. Hai lần mỗi ca: qua nửa ca, và 30 phút trước hết ca. da: các khoá đã nhắc.
	Lỡ mốc giữa ca mà đã tới mốc cuối ca thì chỉ nhắc mốc cuối."""
	ra = []
	for c in ca:
		if not c["bd"] <= bay_gio < c["kt"]:
			continue
		moc = "cuoi" if bay_gio >= c["kt"] - timedelta(minutes=30) else "giua" if bay_gio >= c["bd"] + (c["kt"] - c["bd"]) / 2 else ""
		k = "%s|%s|%s" % (c["u"], c["bd"].strftime("%Y-%m-%d %H:%M"), moc)
		if moc and k not in da and k not in [x[0] for x in ra]:
			ra.append((k, c["u"]))
	return ra
