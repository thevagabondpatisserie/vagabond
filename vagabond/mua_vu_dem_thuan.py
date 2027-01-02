# -*- coding: utf-8 -*-
"""v1229 Đếm bánh mùa cuối ngày: phần THUẦN (không chạm Frappe).

Trước bản này số đếm tay của bánh mùa chỉ đổi bảng theo ngày, còn số cả mùa mà web, cảnh báo và gợi ý
sản xuất đọc thì vẫn là số máy cộng trừ. Đếm sai một lần là xin làm gấp rồi thừa.

Cách tính. Lưu SỐ ĐẾM GỐC và danh sách đơn CÒN GIỮ BÁNH lúc đếm, không lưu kết quả đã trừ sẵn: đơn huỷ,
dời ngày, giao trễ thì mỗi lần đồng bộ tính lại từ hai thứ đó.

  một đơn còn giữ bánh  <=>  có trong danh sách lúc đếm, hoặc lập SAU lần đọc đơn của lúc đếm
  tồn đầu ngày mai = số đếm - bánh của đơn còn giữ hẹn tới hôm nay + bánh của đơn hẹn sau hôm nay đã rời tủ sớm

Đơn hẹn từ ngày mai trở đi thì lịch theo ngày tự trừ, không trừ ở đây lần nữa.
Người đếm đếm mọi hộp (đã xếp ruột hay chưa) và mọi ruột (kể cả ruột đã nằm trong hộp).
"""

import json

QUA_HEN_NGAY = 3  # đơn hẹn quá chừng này ngày mà chưa ai bấm giao thì coi như đã giao, vận đơn cũ hay bị bỏ quên


def _i(v):
	try:
		return int(float(v or 0))
	except (TypeError, ValueError):
		return 0


def don_goi(x):
	"""Một đơn thành dòng gọn để cất: [mã, giờ lập, trạng thái, ngày hẹn, {món: số}, 1 nếu là hoá đơn kênh khác]."""
	return [x["id"], x.get("tao") or "", x.get("tt"), x.get("ngay") or "", x.get("mon") or {}, 1 if x.get("bill") else 0]


def don_mo(chuoi):
	"""Đọc lại danh sách đã cất. Hỏng thì None: chưa biết đơn nào còn giữ bánh, không được coi là không có đơn."""
	try:
		ds = json.loads(chuoi) if chuoi else None
	except (TypeError, ValueError):
		return None
	if not isinstance(ds, list):
		return None
	return [{"id": str(x[0]), "tao": x[1], "tt": x[2], "ngay": x[3], "mon": x[4] or {}, "bill": _i(x[5])} for x in ds if isinstance(x, list) and len(x) == 6]


def doc_giu(chuoi):
	"""Danh sách mã đơn còn giữ bánh lúc đếm; None khi dòng này không có (số chốt tay kiểu cũ)."""
	try:
		ds = json.loads(chuoi) if chuoi else None
	except (TypeError, ValueError):
		return None
	return {str(x) for x in ds} if isinstance(ds, list) else None


def chua_roi(don, van_don, ngay, moc_cu, da_roi):
	"""{mã đơn} còn giữ bánh trong tủ lúc đếm ngày `ngay`.

	van_don: {mã đơn: vận đơn}; moc_cu: ngày hẹn sớm nhất còn tính là giữ; da_roi: hàm (vận đơn, trạng thái đơn)."""
	ra = set()
	for x in don:
		if x["bill"]:
			# Hoá đơn quầy, Grab... ra là bánh đi. Chỉ hoá đơn ghi cho ngày sau mới còn bánh trong tủ.
			if x["ngay"] > ngay:
				ra.add(x["id"])
			continue
		if x["ngay"] < moc_cu or _i(x["tt"]) == 3 or da_roi(van_don.get(x["id"]), x["tt"]):
			continue
		ra.add(x["id"])
	return ra


def con_giu(x, giu, moc_don, moc_bill):
	"""Đơn này lúc đếm còn giữ bánh không. Đơn lập sau lần đọc đơn thì chưa ai kịp lấy bánh trước lúc đếm."""
	if x["id"] in giu:
		return True
	moc = moc_bill if x["bill"] else moc_don
	return bool(x["tao"]) and bool(moc) and str(x["tao"])[:19] > str(moc)[:19]


def _an(don, dinh_muc, doi_ruot):
	"""{món: số bánh} của các đơn, hộp thì tính luôn ruột bên trong, ngày nào có khai đổi ruột thì theo khai của ngày đó."""
	from vagabond.mua_vu import ap_doi_ruot, banh_le_trong_hop, gom_doi_ruot, ma_la_hop

	hop, theo_ngay = ma_la_hop(dinh_muc), {}
	for x in don:
		o = theo_ngay.setdefault(x["ngay"], {})
		for ma, sl in x["mon"].items():
			o[ma] = o.get(ma, 0) + _i(sl)
	ra = {}
	for ngay, o in theo_ngay.items():
		ban_hop = {m: o.get(m, 0) for m in hop}
		# Dòng đổi ruột khai theo ngày và mã hộp, không theo đơn: chỉ áp cho phần hộp đang xét, không quá số hộp khai.
		doi, con = [], dict(ban_hop)
		for r in doi_ruot or []:
			if str(r.get("ngay") or "")[:10] != ngay:
				continue
			n = min(_i(r.get("so_hop")), max(0, con.get(r.get("ma_hop"), 0)))
			if n:
				doi.append(dict(r, so_hop=n))
		ruot = ap_doi_ruot(banh_le_trong_hop(dinh_muc, ban_hop), gom_doi_ruot(doi))
		for ma in set(o) | set(ruot):
			ra[ma] = ra.get(ma, 0) + o.get(ma, 0) + (0 if ma in hop else ruot.get(ma, 0))
	return ra


def so_giu(don, giu, dinh_muc, doi_ruot):
	"""{món: số bánh đã hứa cho khách mà còn nằm trong tủ}, mọi ngày hẹn. Dùng để biết trong tủ phải có bao nhiêu."""
	return _an([x for x in don if x["id"] in giu], dinh_muc, doi_ruot)


def ton_sang_mai(dem, ngay, ma, don, giu, moc_don, moc_bill, dinh_muc, doi_ruot):
	"""Tồn đầu ngày sau ngày đếm của một món. don: MỌI đơn còn hiệu lực của mùa, đọc mới nhất."""
	tru = _an([x for x in don if x["ngay"] <= ngay and con_giu(x, giu, moc_don, moc_bill)], dinh_muc, doi_ruot)
	bu = _an([x for x in don if x["ngay"] > ngay and not con_giu(x, giu, moc_don, moc_bill)], dinh_muc, doi_ruot)
	return _i(dem) - tru.get(ma, 0) + bu.get(ma, 0)


# ------------------------------------------------------------ đang thừa

NGAY_NHIN = 7        # nhịp bán đọc trên chừng này ngày mở bán gần nhất
NGAY_DU = 7          # ít ngày mở bán hơn thì chưa đủ dữ liệu, không báo
THUA_PHAN = 0.2      # còn thừa ít nhất chừng này phần của số còn, và
THUA_IT_NHAT = 10    # ít nhất chừng này cái, mới báo


def nhip_ban(dat_theo_ngay, ngay_mo):
	"""Số khách ĐẶT trung bình một ngày, chỉ chia cho ngày thật sự mở bán và còn hàng. None khi chưa đủ ngày."""
	ds = sorted(set(ngay_mo))[-NGAY_NHIN:]
	if len(ds) < NGAY_DU:
		return None
	return sum(_i(dat_theo_ngay.get(d)) for d in ds) / float(len(ds))


def du_kien_thua(con, nhip, ngay_con_ban):
	"""Hết mùa còn thừa bao nhiêu nếu bán như bây giờ. Không đáng báo thì 0."""
	if nhip is None or _i(con) <= 0:
		return 0
	thua = int(_i(con) - nhip * max(0, _i(ngay_con_ban)))
	return thua if thua >= THUA_IT_NHAT and thua >= THUA_PHAN * _i(con) else 0


DAU_CHUA_SO = "Mùa này chưa ghi số bánh làm"
CAU_CHUA_SO = DAU_CHUA_SO + " nên số đếm này là số bắt đầu"
LECH_IT_NHAT = 10


def nhac_hop_khong(n, dem, la_hop, dang_ban):
	"""Câu nhắc thêm khi đếm một loại hộp bánh ra 0: vỏ hộp chưa xếp bánh cũng là hàng. Chỉ nhắc, người đếm vẫn lưu được.

	dem: gồm cả số ở quầy, còn hàng ở quầy thì web chưa ngưng. dang_ban: hàm, chỉ hỏi khi cần."""
	if n or not la_hop:
		return ""
	return "Đếm cả hộp chưa xếp bánh, kể cả hộp để trong kho." + (" Lưu 0 là web ngưng bán hộp này." if not dem and dang_ban() else "")


def lech_han(dem, may):
	"""Số đếm lệch hẳn số hệ thống: đáng hỏi lại người đếm một câu. Lệch từ 10 cái, và gấp 10 lần hay dưới một phần mười
	(đếm 0 mà hệ thống còn 400, gõ dư một số 0). Cùng mốc 10 lần với phiếu kiểm kê. Chỉ hỏi, không chặn."""
	dem, may = _i(dem), max(0, _i(may))
	return abs(dem - may) >= LECH_IT_NHAT and (dem * 10 <= may or dem >= 10 * max(1, may))


def co_nguon(d):
	"""Món đã có ai ghi hàng vào trong mùa này chưa."""
	return _i(d.get("san_xuat")) + _i(d.get("nha_in_giao")) > 0


def phai_dem(d):
	"""Món có hàng vào thì đếm. Chưa ghi hàng vào mà đang có người mua thì cũng đếm, trừ bánh chỉ bán trong hộp."""
	return co_nguon(d) or (not _i(d.get("khong_tran")) and _i(d.get("da_dat")) + _i(d.get("cho_chot")) + _i(d.get("don_khac")) > 0)


def cau_truoc_xin(tinh_hinh, cac_ma):
	"""Câu nhắc trước khi xin bếp làm thêm bánh mùa, mỗi món một câu. Món đếm mới, đang khớp, không thừa thì không nhắc."""
	ra, can = [], set(cac_ma or [])
	for d in tinh_hinh or []:
		if d["ma"] not in can:
			continue
		if d.get("chua_so"):
			ra.append("%s: chưa đếm lần nào, chưa biết còn bao nhiêu" % d["ten"])
		elif d.get("dem_cu"):
			ra.append("%s: %s, máy đang ghi còn %d" % (d["ten"], d["dem_cu"], _i(d["con"])))
		elif _i(d.get("thua")):
			ra.append("%s: còn %d cái, hết mùa có thể thừa %d" % (d["ten"], _i(d["con"]), _i(d["thua"])))
	return ra


NEN = (("day", "Nên đăng bài"), ("ban", "Đang bán đều"), ("dem", "Chờ đếm lại, khoan đăng"), ("ngung", "Nên ngưng đăng"))


def nen_dang(d):
	"""Marketing nên làm gì với món này: đẩy, bán đều, chờ đếm lại hay ngưng. Một chỗ quyết định, màn chỉ vẽ."""
	con, nhip = _i(d.get("con")), d.get("nhip")
	if d.get("chua_so"):
		return "dem"
	if con <= 0 or not _i(d.get("tren_web")):
		return "ngung"
	if d.get("dem_cu"):
		return "dem"
	if _i(d.get("thua")):
		return "day"
	return "ngung" if nhip is not None and con < nhip else "ban"


def dem_cu(ngay_dem, sx_luc_dem, sx_nay, hom_nay, so_ngay):
	"""Vì sao số đếm này không tin được nữa; rỗng là còn tốt. so_ngay: số ngày từ lần đếm tới hom_nay."""
	if not ngay_dem:
		return "chưa đếm lần nào"
	if _i(sx_nay) > _i(sx_luc_dem):
		return "bếp ghi thêm %d cái cho ngày đã đếm" % (_i(sx_nay) - _i(sx_luc_dem))
	return "đã %d ngày chưa đếm lại" % so_ngay if so_ngay >= 2 else ""
