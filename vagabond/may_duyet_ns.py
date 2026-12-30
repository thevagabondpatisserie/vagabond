"""Máy duyệt đơn nhân sự là chính (anh Việt 30/12/2026: "hạn chế đơn người duyệt. Máy duyệt là chính. Như kiểu đi làm phải đủ 8
tiếng"). Điều kiện: docs/nghiep-vu/de-xuat-may-duyet-don-nhan-su-30-12-2026.md, bản 2.

Tăng ca: phần quá 8 tiếng thật là MỘT quỹ chung của cả ngày, chia lần lượt theo giờ hết ca. Quỹ tính lại mỗi lần đọc bảng công
(cham_cong.tinh_nhieu), nên giờ một ca bị sửa hay lượt bị từ chối thì tăng ca cả ngày tự đúng theo, không tin số lưu trong đơn.
Lịch trong ngày dưới 8 tiếng hoặc có Ca phát sinh thì máy không đặt ra chính sách: người phụ trách quyết như cũ.
Đi muộn, về sớm: gửi trước giờ vào ca, ít phút, ít lần thì máy duyệt; công vẫn theo cài đặt tính công.
Chỉ áp cho ca từ TU_NGAY. Công tắc may_duyet_don và các mức nằm ở Cài đặt chấm công.
"""

import datetime

import frappe

from vagabond import cham_cong as cc
from vagabond.quen_ra import TU_NGAY

NGAY_DU = 480
DUYET, TRA, NGUOI = "duyet", "tra", "nguoi"
DAU_DUYET, DAU_TRA = "Hệ thống tự duyệt: ", "Hệ thống trả lại: "
MUON_SOM = ("di_muon", "ve_som")
LOAI_MAY = ("tang_ca",) + MUON_SOM


# ------------------------------------------------------------- thuần

def ap_dung(cd, ngay):
	return bool(cd.get("may_duyet_don")) and cc.ngay(ngay) >= TU_NGAY


def _phut(a, b):
	return max(0, int((b - a).total_seconds() // 60))


def quy_ngay(ds, cd):
	"""THUẦN: quỹ tăng ca của một người trong một ngày. ds: MỌI ca của ngày đó. Trả lich, lam: phút có lịch, phút làm thật; du: quỹ
	8 tiếng áp được (lịch đủ 8 tiếng, không có Ca phát sinh); cho_xn: còn lượt chưa được xác nhận; phut: {mã ca: phút tăng ca}."""
	ds = [r for r in ds if r.get("trang_thai") in (cc.DA_GUI, cc.CHO_DUYET)]
	q = {"lich": 0, "lam": 0, "ps": False, "cho_xn": any(int(r.get("cho_xac_nhan") or 0) for r in ds), "phut": {}}
	xep = []
	for r in ds:
		bd, kt = cc.khung_ca(r.get("ngay"), r.get("gio_vao"), r.get("gio_ra"))
		vao, ra = cc.gio_dung(r, cd)
		ra = ra or cc.ra_du_phong(r)
		if int(r.get("phat_sinh") or 0):
			q["ps"] = q["ps"] or bool(vao)
		elif bd:
			q["lich"] += max(0, _phut(bd, kt) - int(r.get("nghi_giua") or 0))
			xep.append((kt, str(r["name"]), r))
		if vao and ra and ra > vao:
			q["lam"] += max(0, _phut(vao, ra) - cc.nghi_tru(r, vao, ra))
	from vagabond import tang_ca
	q["du"] = q["lich"] >= NGAY_DU and not q["ps"]
	con = max(0, q["lam"] - NGAY_DU)
	for _kt, ma, r in sorted(xep, key=lambda x: x[:2]):
		q["phut"][ma] = min(con, tang_ca.phut_o_lai(r, cd))
		con -= q["phut"][ma]
	return q


def con_ca(ds, ma, bay_gio):
	"""THUẦN: trong ngày còn ca khác chưa xong, chưa biết đủ 8 tiếng hay không."""
	for r in ds:
		_bd, kt = cc.khung_ca(r.get("ngay"), r.get("gio_vao"), r.get("gio_ra"))
		if r["name"] != ma and r.get("trang_thai") == cc.DA_GUI and not int(r.get("phat_sinh") or 0) and kt and not r.get("ra_luc") and kt > cc.luc(bay_gio):
			return True
	return False


def quyet_tang_ca(ma, xin, q, con, da_ngay, thang, cd):
	"""THUẦN: (việc, số phút, câu) cho một đơn tăng ca. da_ngay, thang: phút tăng ca khác đã duyệt hay đang chờ của ngày, của tháng."""
	from vagabond.tang_ca import BUOC_PHUT, chu_phut, lam_tron
	if q["ps"]:
		return NGUOI, xin, "Ngày này có Ca phát sinh."
	if not q["du"]:
		return NGUOI, xin, "Lịch cả ngày %s, dưới 8 giờ." % chu_phut(q["lich"])
	if con:
		return NGUOI, xin, "Trong ngày còn ca chưa xong."
	lam, p = "Cả ngày làm thật %s" % chu_phut(q["lam"]), min(int(xin), lam_tron(q["phut"].get(ma)))
	if q["cho_xn"]:
		return NGUOI, xin, "Lượt chấm của ngày này còn chờ xác nhận."
	if p < BUOC_PHUT:
		return TRA, xin, lam + (", chưa quá 8 giờ nên không có tăng ca." if q["lam"] < NGAY_DU + BUOC_PHUT else ", phần quá 8 giờ đã tính cho ca khác.")
	if da_ngay + p > cd["may_tc_ngay_gio"] * 60:
		return NGUOI, p, "%s. Tăng ca quá %s giờ trong ngày." % (lam, so(cd["may_tc_ngay_gio"]))
	if q["lam"] > cd["may_ngay_gio"] * 60:
		return NGUOI, p, "%s, quá %s giờ." % (lam, so(cd["may_ngay_gio"]))
	if thang + p > cd["may_tc_thang_gio"] * 60:
		return NGUOI, p, "%s. Tăng ca quá %s giờ trong tháng." % (lam, so(cd["may_tc_thang_gio"]))
	return DUYET, p, "%s, tăng ca %s." % (lam[:1].lower() + lam[1:], chu_phut(p))


def quyet_muon_som(lich, so_phut, lan, bay_gio, cd):
	"""THUẦN: (việc, câu) cho đơn xin đi muộn, về sớm. lan: số đơn đi muộn và về sớm khác trong tháng, cộng chung."""
	bd, _kt = cc.khung_ca(lich.get("ngay"), lich.get("gio_vao"), lich.get("gio_ra"))
	if not bd or cc.luc(bay_gio) >= bd:
		return NGUOI, "Gửi sau giờ vào ca."
	if int(so_phut) > cd["may_muon_phut"]:
		return NGUOI, "Quá %s phút." % so(cd["may_muon_phut"])
	if lan >= cd["may_muon_lan"]:
		return NGUOI, "Tháng này đã có %d lần đi muộn, về sớm." % lan
	return DUYET, "gửi trước giờ vào ca, %d phút, lần %d trong tháng." % (int(so_phut), lan + 1)


def so(x):
	return ("%g" % x).replace(".", ",")


def may_tu_duyet(r):
	"""THUẦN: đơn do hệ thống tự duyệt, chưa ai bấm: người phụ trách còn từ chối lại được."""
	return r.get("loai") in LOAI_MAY and str(r.get("thong_tin") or "").startswith(DAU_DUYET) and not r.get("nguoi_duyet_1") and not r.get("nguoi_duyet_2")


def da_bi_nguoi_tu_choi(cu):
	"""THUẦN: lần gửi trước bị NGƯỜI từ chối thì máy không duyệt đè. cu: các đơn đã bị từ chối cùng ca, cùng loại."""
	return any(not str(x.get("thong_tin") or "").startswith(DAU_TRA) for x in cu)


# ------------------------------------------------------------- phần chạm Frappe

def ca_trong_ngay(cap):
	"""{(nhân viên, ngày): mọi ca của ngày}. cap: tập (nhân viên, ngày)."""
	ra = {}
	if cap:
		for r in cc.dong_lich({"nhan_vien": ["in", sorted({x[0] for x in cap})], "ngay": ["in", sorted({x[1] for x in cap})], "trang_thai": ["in", [cc.DA_GUI, cc.CHO_DUYET]]}):
			ra.setdefault((r.nhan_vien, cc.ngay(r.ngay)), []).append(r)
	return ra


def quy_cua(ds, cd):
	"""{(nhân viên, ngày): quỹ} cho các ca có tăng ca đã duyệt; ngày luật chưa áp thì không có trong kết quả."""
	cap = {(r.nhan_vien, cc.ngay(r.ngay)) for r in ds if ap_dung(cd, r.ngay)}
	return {k: quy_ngay(v, cd) for k, v in ca_trong_ngay(cap).items()}


def tran_tang_ca(r, cd):
	"""Số phút tăng ca nhiều nhất của một ca theo quỹ ngày; None là không áp quỹ (dưới 8 tiếng lịch, Ca phát sinh, ca cũ)."""
	q = quy_cua([r], cd).get((r.nhan_vien, cc.ngay(r.ngay)))
	return (q["phut"].get(r.name) or 0, q) if q and q["du"] else (None, q)


def _da_tu_choi(ma_ca, loai):
	from vagabond import yeu_cau_ns as yc
	return frappe.db.sql("select name, thong_tin from `tab" + yc.DT + "` where lich_ca=%s and loai=%s and trang_thai=%s for update", (ma_ca, loai, yc.TU_CHOI), as_dict=True)


def xet_tang_ca(r, xin, da_ngay, thang, cd, bay_gio=None):
	"""Quyết một đơn tăng ca SAU khi đã khoá người. Trả (việc, số phút, câu)."""
	if not ap_dung(cd, r.ngay):
		return NGUOI, xin, ""
	ds = ca_trong_ngay({(r.nhan_vien, cc.ngay(r.ngay))}).get((r.nhan_vien, cc.ngay(r.ngay)), [])
	viec, p, cau = quyet_tang_ca(r.name, xin, quy_ngay(ds, cd), con_ca(ds, r.name, bay_gio or cc._bay_gio()), da_ngay, thang, cd)
	cu = _da_tu_choi(r.name, "tang_ca")
	if viec != NGUOI and cu and (viec == TRA or da_bi_nguoi_tu_choi(cu)):
		return NGUOI, p, "Gửi lại sau khi bị từ chối."
	return viec, p, cau


def da_duyet_cung_ca(lich, loai, cot=("name",)):
	"""Đơn đi muộn, về sớm ĐÃ duyệt của đúng ca, đúng loại, mới nhất trước. Đọc có khoá để thấy cả lượt bấm trước vừa ghi xong."""
	from vagabond import yeu_cau_ns as yc
	if loai not in MUON_SOM or not lich:
		return []
	return frappe.db.sql("select " + ", ".join(cot) + " from `tab" + yc.DT + "` where lich_ca=%s and loai=%s and trang_thai=%s order by creation desc for update",
		(lich["name"], loai, yc.DA_DUYET), as_dict=True)


def xet_muon_som(hs, loai, lich, so_phut, cd, bay_gio):
	"""Quyết đơn đi muộn, về sớm SAU khi đã khoá người. Đọc có khoá để thấy đơn lượt bấm trước vừa ghi."""
	from vagabond import tang_ca
	from vagabond import yeu_cau_ns as yc
	if not ap_dung(cd, lich.ngay) or int(cd["yeu_cau"][loai]["cap"]) != 1 or tang_ca._ky_khoa(lich.ngay):
		return NGUOI, ""
	lan = len(frappe.db.sql("select name from `tab" + yc.DT + "` where nhan_vien=%s and loai in %s and trang_thai not in %s and ngay between %s and %s for update",
		(hs.nhan_vien, MUON_SOM, (yc.DA_HUY, yc.TU_CHOI), cc.dau_thang(lich.ngay), cc.cuoi_thang(lich.ngay))))
	viec, cau = quyet_muon_som(lich, so_phut, lan, bay_gio, cd)
	if viec == DUYET and da_duyet_cung_ca(lich, loai):
		return NGUOI, "Ca này đã có một đơn được duyệt với số phút khác."
	if viec == DUYET and da_bi_nguoi_tu_choi(_da_tu_choi(lich.name, loai)):
		return NGUOI, ""
	return viec, cau


def ghi(gt, viec, cau):
	"""Điền kết quả của máy vào dữ liệu đơn sắp tạo. Để người duyệt thì đơn vẫn mang câu nói vì sao máy không tự duyệt."""
	from vagabond import yeu_cau_ns as yc
	if viec == DUYET:
		gt.update({"trang_thai": yc.DA_DUYET, "thong_tin": (DAU_DUYET + cau)[:300]})
	elif viec == TRA:
		gt.update({"trang_thai": yc.TU_CHOI, "thong_tin": (DAU_TRA + cau)[:300], "ly_do_tu_choi": cau[:300]})
	return gt


def nhat_ky(doc, viec, cau):
	from vagabond import yeu_cau_ns as yc
	if viec in (DUYET, TRA):
		yc._nk(doc, "Duyệt" if viec == DUYET else "Từ chối", doc.thong_tin, "Hệ thống")
	elif cau:
		yc._nk(doc, "Chuyển người duyệt", cau, "Hệ thống")


def bao_gop(chi_ma=None, bay_gio=None):
	"""Việc nền 09:00: người phụ trách nhận MỘT tin gộp các đơn máy đã duyệt hôm qua, để xem lại và từ chối đơn thấy sai."""
	from vagabond import nhac_duyet_ns, thong_bao
	from vagabond import yeu_cau_ns as yc
	hom_nay = (cc.luc(bay_gio) or cc._bay_gio()).date()
	loc = {"loai": ["in", LOAI_MAY], "trang_thai": yc.DA_DUYET, "thong_tin": ["like", DAU_DUYET + "%"],
		"creation": ["between", [str(hom_nay - datetime.timedelta(days=1)) + " 00:00:00", str(hom_nay - datetime.timedelta(days=1)) + " 23:59:59"]]}
	if chi_ma is not None:
		loc["name"] = ["in", list(chi_ma) or [""]]
	theo = {}
	for nguoi in nhac_duyet_ns._nhan_cua(frappe.get_all(yc.DT, filters=loc, fields=yc.F, limit_page_length=0)).values():
		for u in nguoi:
			theo[u] = theo.get(u, 0) + 1
	return sum(1 for u, n in sorted(theo.items()) if (thong_bao.gui(u, "Hệ thống đã duyệt %d đơn" % n,
		"Tăng ca, đi muộn, về sớm hôm qua của bộ phận bạn.\nBấm để xem, thấy sai thì từ chối.", "/duyet-nhan-su?tt=da_duyet", "maydns", giu_phut=600) or {}).get("gui"))
