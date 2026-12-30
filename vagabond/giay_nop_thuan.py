# -*- coding: utf-8 -*-
"""Đếm giấy bếp phải nộp và đã nộp, chốt tuần thưởng (anh Việt 30/12/2026). Phần THUẦN, không chạm Frappe.

In tờ nào từ app thì nộp lại tờ đó. Máy đọc ảnh bếp gửi nhóm Zalo (giay_bep_zalo.py) rồi so tên, mã với tờ đã in.
Thưởng tính cho cả bếp theo tuần, không theo từng tờ hay từng người, để mọi người xúm vào phụ nhau."""

import hashlib
import re
from datetime import date, datetime, time, timedelta

from vagabond.giay_bep_so_banh_thuan import bo_dau, doc_ngay

SO_LENH, CAN_ME = "so_lenh", "can_me"
TEN_SO_LENH = "Sổ lệnh sản xuất"
GIO_SANG_NGAY = 17
# Nộp muộn nhất 12:00 trưa hôm sau thì ngày đó còn tính là đủ.
HAN_GIO = 12
NGAY_TUAN = 6
THU = ("T2", "T3", "T4", "T5", "T6", "T7", "CN")


def ngay_lam(ngay_nhan, bay_gio):
	"""Ngày bếp làm tờ vừa in. Có ngày nhận bánh thì là hôm trước đó, không lùi về quá khứ; không có thì hôm nay, in sau 17 giờ là cho ngày mai."""
	nay = bay_gio.date()
	if ngay_nhan:
		return max(nay, ngay_nhan - timedelta(days=1))
	return nay + timedelta(days=1) if bay_gio.hour >= GIO_SANG_NGAY else nay


def khoa_to(ngay, bep, loai, cac_ma):
	"""Khoá duy nhất của tờ: in lại đúng tờ đó thì không thêm. Danh sách mã dài nên băm."""
	ma = ",".join(sorted(cac_ma))
	return ("%s|%s|%s|%s" % (ngay, bep, loai, hashlib.sha1(ma.encode()).hexdigest()[:16]))[:140]


def trang_so_lenh(cac_trang, ngay_nhan=None):
	"""Các tờ Sổ lệnh vừa in của MỘT bếp thành tờ phải nộp. cac_trang: [[món]], mỗi phần tử một tờ giấy; tờ trống là [].

	Món đầu của mỗi tờ là số trang, để in lại nhận ra đúng trang cũ dù món trên phiếu đã đổi. Các món sau để biết ảnh chụp trang nào."""
	ten = TEN_SO_LENH + (" cho ngày %s" % ngay_nhan.strftime("%d/%m") if ngay_nhan else "")
	return [{"loai": SO_LENH, "ten": ten + (", tờ %d" % i if len(cac_trang) > 1 else ""),
		"mon": [{"ma": "%s/%d" % (SO_LENH, i), "ten": TEN_SO_LENH}] + [{"ma": m["ma"], "ten": m["ten"]} for m in ds]} for i, ds in enumerate(cac_trang, 1)]


def so_lenh_cu(x, ngay_nhan, dang):
	"""Tờ Sổ lệnh đã ghi trùng trang với tờ vừa in. Hai ngày nhận khác nhau là hai tờ; tờ trống chưa có ngày nhận thì là một."""
	return next((t for t in dang if t["mon"] and t["mon"][0]["ma"] == x["mon"][0]["ma"]
		and (not ngay_nhan or not t.get("ngay_nhan") or t["ngay_nhan"] == ngay_nhan)), None)


def gop_mon(cu, moi):
	"""Món của một trang qua mọi lần in. Giữ cả món của bản in trước: bếp có thể nộp tờ in trước khi phiếu đổi."""
	co = {m["ma"] for m in cu}
	return cu + [m for m in moi if m["ma"] not in co]


def da_co(mon, dang):
	"""Mọi món trên tờ sắp ghi đã nằm trên các tờ phải nộp của ngày đó: in lại hay in theo cách khác, không thêm tờ."""
	co = {m["ma"] for t in dang for m in t["mon"]}
	return bool(mon) and all(m["ma"] in co for m in mon)


def ghep_bep(chu, cac):
	"""Tên bếp trên món hay trên giấy thành tên bộ phận: "Pastry" ra "Bếp Pastry". Không ra đúng một thì rỗng."""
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


def goc_bep(chu):
	return " ".join(sorted(_tu(chu) - {"bep"}))


def khop(giay, luc, cac_to):
	"""Tên (name) các tờ phải nộp mà lượt ảnh `giay` chứng minh đã nộp.

	cac_to: MỌI tờ phải nộp của các ngày gần đó, kể cả tờ đã nộp: [{name, ngay, ngay_nhan, bep, loai, mon: [{ma, ten}], creation, nop_luc, bo_luc}].
	Một luật cho mọi loại giấy: mục đọc được chỉ chứng minh tờ DUY NHẤT có thể chứa nó. Mục nằm được trên hai tờ thì không chứng minh tờ nào,
	để quản lý đánh dấu tay còn hơn báo đủ sai. Không chia theo ảnh, vì một ảnh có thể chụp nhiều tờ và một tờ có thể nằm trên hai ảnh.
	Ảnh cũ được so lại mỗi lượt chạy, nên tờ đã nộp vẫn nằm trong phép so để giữ chỗ. Tờ chụp còn trống thì không tính."""
	ra = []
	hom = (luc - timedelta(hours=6)).date()  # gửi quá nửa đêm vẫn là giấy của ngày vừa làm
	for g in giay or []:
		if not isinstance(g, dict) or g.get("loai") not in (SO_LENH, CAN_ME) or g.get("viet") is False:
			continue
		bep = _chuan(g.get("bep"))
		# Ảnh gửi trước lúc in thì không thể là tờ đó.
		ds = [t for t in cac_to if t["loai"] == g["loai"] and (not bep or _tu(bep) <= _tu(t["bep"])) and not (t.get("creation") and t["creation"] > luc)]
		ra += [t["name"] for t in (_so_lenh if g["loai"] == SO_LENH else _can_me)(g, hom, ds, luc) if not t.get("nop_luc") and not t.get("bo_luc") and t["name"] not in ra]
	return ra


def _cung_ngay(g, hom, ds, luc):
	"""Các tờ hợp ngày trên giấy. Giấy không ghi ngày mà gửi buổi sáng thì có thể là giấy hôm qua nộp muộn: tờ hôm qua chưa có ảnh nào trước đó vẫn tính là hợp."""
	d = doc_ngay(g.get("ngay"), hom)
	if d:
		return [t for t in ds if t["ngay"] == d]
	qua = hom - timedelta(days=1)
	return [t for t in ds if t["ngay"] == hom or (t["ngay"] == qua and luc <= han_nop(qua) and not (t.get("nop_luc") and t["nop_luc"] < luc))]


def _so_lenh(g, hom, ds, luc):
	"""Các tờ Sổ lệnh có trên ảnh. Chỉ một tờ hợp ngày thì là tờ đó. Nhiều tờ thì phải có món đã ghi số CHỈ nằm trên tờ nào mới tính tờ đó:
	máy đọc có thể gộp hai trang chụp liền nhau thành một, mà chụp một trang thì không được tính trang kia."""
	can = doc_ngay(g.get("can_cho"), hom)
	ds = [t for t in ds if t.get("ngay_nhan") == can] if can else _cung_ngay(g, hom, ds, luc)
	if len(ds) <= 1:
		return ds
	ra = []
	for x in g.get("dong") if isinstance(g.get("dong"), list) else []:
		if isinstance(x, dict):
			t = _chua(ds, str(x.get("ma") or "").strip().upper(), _chuan(x.get("ten")))
			ra += [y for y in t if len(t) == 1 and y not in ra]
	return ra


def _can_me(g, hom, ds, luc):
	ma, ten = str(g.get("ma_btp") or "").strip().upper(), _chuan(g.get("ten"))
	co = _chua(_cung_ngay(g, hom, ds, luc), ma, ten)
	d = doc_ngay(g.get("ngay"), hom)
	if not co and ma and d:
		# Bếp hay ghi lệch một ngày: mã in trên giấy đã đúng thì nhận tờ hôm trước hay hôm sau.
		co = _chua([t for t in ds if abs((t["ngay"] - d).days) == 1], ma, "")
	return co if len(co) == 1 else []


def _chua(ds, ma, ten):
	"""Các tờ có món này. Có mã trên giấy thì chỉ theo mã; không có mã thì tên phải đúng hẳn, không đoán theo vài chữ chung."""
	if ma:
		return [t for t in ds if any(str(m["ma"]).upper() == ma for m in t["mon"])]
	return [t for t in ds if ten and any(_chuan(m["ten"]) == ten for m in t["mon"])]


def dem_ngay(cac_to, ngay, bay_gio):
	"""Tình hình một bếp trong một ngày. du: 1 đủ, 0 không đủ, None còn hạn. Ngày không in tờ nào thì không tính là đủ."""
	ds = [t for t in cac_to if t["ngay"] == ngay and not t.get("bo_luc")]
	han = han_nop(ngay)
	xong = [t for t in ds if t.get("nop_luc")]
	kip = [t for t in xong if t["nop_luc"] <= han]
	if ds and len(kip) == len(ds):
		du = 1
	else:
		du = 0 if bay_gio > han else None
	return {"tong": len(ds), "xong": len(xong), "du": du, "thieu": [t for t in ds if not t.get("nop_luc")]}


def dau_tuan(d):
	return d - timedelta(days=d.weekday())


def tuan(cac_to, thu_hai, bay_gio, can):
	"""Sáu ngày thứ Hai tới thứ Bảy của một bếp: {ngay: [{t, du, in}], so, dat}.

	in: 1 khi ngày đó có tờ phải nộp. Ngày không in tờ nào không được tính là đủ, nhưng trên bảng không gạch chéo như ngày thiếu giấy."""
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
	"""(tiêu đề, nội dung) lời nhắc. Nhắc cả bếp số tờ thiếu, không nêu tên ai."""
	du = len(ten) - 3
	return "Còn thiếu %d tờ giấy" % so, "%s%s. Mở Bảng thông báo ở Nhân sự, xung phong nhận một tờ." % (
		", ".join(ten[:3]), " và %d tờ khác" % du if du > 0 else "")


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
