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

	cac_to: MỌI tờ phải nộp của các ngày gần đó, kể cả tờ đã nộp: [{name, ngay, ngay_nhan, bep, loai, mon: [{ma, ten}], nop_luc, bo_luc}].
	Ảnh cũ được so lại mỗi lượt chạy, nên ảnh đã thuộc về tờ hôm qua thì không được ăn sang tờ cùng món của hôm nay. Tờ chụp còn trống thì không tính.
	Có mã in trên giấy thì theo mã. Chỉ có tên mà hợp nhiều tờ thì không đoán: để người đánh dấu tay còn hơn báo đủ sai."""
	con, ra, da = list(cac_to), [], set()
	hom = (luc - timedelta(hours=6)).date()  # gửi quá nửa đêm vẫn là giấy của ngày vừa làm
	for g in giay or []:
		if not isinstance(g, dict) or g.get("loai") not in (SO_LENH, CAN_ME) or g.get("viet") is False:
			continue
		if g["loai"] == CAN_ME and _ma(g) and _ma(g) in da:
			continue  # mục khác của tờ vừa tính, hay chụp trùng
		bep = _chuan(g.get("bep"))
		# Ảnh gửi trước lúc in thì không thể là tờ đó.
		hop = lambda t: t["loai"] == g["loai"] and (not bep or _tu(bep) <= _tu(t["bep"])) and not (t.get("creation") and t["creation"] > luc)  # noqa: E731
		if g["loai"] == SO_LENH:
			ra += [t["name"] for t in _so_lenh(g, hom, [t for t in cac_to if hop(t)]) if not t.get("nop_luc") and not t.get("bo_luc") and t["name"] not in ra]
			continue
		t = _can_me(g, hom, [t for t in con if hop(t)])
		if t:
			if not t.get("nop_luc") and not t.get("bo_luc"):
				ra.append(t["name"])
			con.remove(t)
			da |= {str(m["ma"]).upper() for m in t["mon"]}
	return ra


def _ma(g):
	return str(g.get("ma_btp") or "").strip().upper()


def _mot(ds):
	return ds[0] if len(ds) == 1 else None


def _so_lenh(g, hom, ds):
	"""Các tờ Sổ lệnh có trên ảnh. Ngày đó chỉ một tờ thì là tờ đó. Nhiều tờ thì phải có món đã ghi số CHỈ nằm trên tờ nào
	mới tính tờ đó: máy đọc có thể gộp hai trang chụp liền nhau thành một, mà chụp một trang thì không được tính trang kia.
	Món từng nằm trên hai trang vì phiếu đổi rồi in lại thì không chứng minh được trang nào."""
	can = doc_ngay(g.get("can_cho"), hom)
	d = doc_ngay(g.get("ngay"), hom) or hom
	ds = [t for t in ds if (t.get("ngay_nhan") == can if can else t["ngay"] == d)]
	if len(ds) <= 1:
		return ds
	dong = [x for x in (g.get("dong") if isinstance(g.get("dong"), list) else []) if isinstance(x, dict)]
	ma, ten = {str(x.get("ma") or "").strip().upper() for x in dong} - {""}, {_chuan(x.get("ten")) for x in dong if not x.get("ma")} - {""}
	thay = [(t, {str(m["ma"]).upper() for m in t["mon"][1:]} & ma, {_chuan(m["ten"]) for m in t["mon"][1:]} & ten) for t in ds]
	return [t for t, a, b in thay if a - set().union(*[x for u, x, _y in thay if u is not t]) or b - set().union(*[y for u, _x, y in thay if u is not t])]


def _can_me(g, hom, ds):
	d = doc_ngay(g.get("ngay"), hom) or hom
	ma = _ma(g)
	if ma:
		# Bếp hay ghi lệch một ngày: mã đã đúng thì lấy tờ gần ngày nhất, không quá một ngày.
		co = sorted((abs((t["ngay"] - d).days), 0 if t.get("nop_luc") else 1, t["name"]) for t in ds if ma in {str(m["ma"]).upper() for m in t["mon"]})
		if co:
			return next(t for t in ds if t["name"] == co[0][2]) if co[0][0] <= 1 else None
	ten = _chuan(g.get("ten"))
	ds = [t for t in ds if t["ngay"] == d]
	dung = [t for t in ds if ten and any(_chuan(m["ten"]) == ten for m in t["mon"])]
	if dung or len(_tu(ten)) < 2:
		return _mot(dung)
	return _mot([t for t in ds if any(_tu(ten) <= _tu(m["ten"]) for m in t["mon"])])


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
	"""Sáu ngày thứ Hai tới thứ Bảy của một bếp: {ngay: [{t, du}], so, dat}."""
	ngay = [dict(t=THU[i], du=dem_ngay(cac_to, thu_hai + timedelta(days=i), bay_gio)["du"]) for i in range(NGAY_TUAN)]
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
