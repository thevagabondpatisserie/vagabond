"""v1163 trên ERPNext THẬT: việc trên hệ thống trong thẻ Việc của ca. Phiếu còn dở thì chưa Ra ca, xử lý xong thì ra được,
tắt công tắc là thôi giữ, báo kẹt thì ra được mà vẫn 0 điểm, xử lý sau Ra ca thành Xong muộn.

Người, lịch, kho, món, phiếu đều do ca tạo. Kho phụ trách, cài đặt đọc từ ca, không chạm Cài đặt nhân sự hay phiếu thật.
"""
import datetime
import uuid
from contextlib import contextmanager
from unittest.mock import patch

import frappe
from frappe.utils import add_days, get_datetime, getdate, nowdate

from vagabond import cham_cong as cc
from vagabond import cong_viec as cv
from vagabond import ho_so_nhan_su as hs_m
from vagabond import nhan_dieu_chuyen as ndc
from vagabond import viec_he_thong as ht
from vagabond import xuat_kho
from vagabond.khung.kiem_that import nen
from vagabond.khung.kiem_that.gram_bom_252 import _kho_rieng
from vagabond.khung.kiem_that.nen import ca, cong_ty, dung, khong_nem, la
from vagabond.khung.kiem_that.tat_lo_545 import _phieu
from vagabond.khung.kiem_that.thu_cham_cong_703 import _cd_ca, _chuyen
from vagabond.khung.kiem_that.thu_cong_viec_752 import _gui, _viec
from vagabond.khung.kiem_that.thu_nhan_du_1053 import _ncc
from vagabond.khung.kiem_that.thu_nhan_nvl import _chuyen as _phieu_chuyen
from vagabond.khung.kiem_that.thu_nhan_nvl import _mon_thuong, _yeu_cau
from vagabond.khung.kiem_that.thu_tra_thieu_639 import _luu


def nem(nhan, ham):
	"""Phải bị từ chối bằng câu báo của app, không phải lỗi máy."""
	try:
		ham()
	except frappe.ValidationError:
		return
	dung(nhan, False)


def _nay():
	return str(getdate(nowdate()))


def _tu():
	return "%s 00:00:00" % add_days(_nay(), -1)


def _cu_di(dt, ten, luc=None):
	"""Lùi giờ lập và giờ ghi sổ về hôm qua, như phiếu chuyển đã nằm chờ."""
	luc = luc or "%s 10:00:00" % add_days(_nay(), -1)
	frappe.db.set_value(dt, ten, {"creation": luc, "modified": luc}, update_modified=False)


def _hang_chuyen(mon, nguon, den, cty):
	se = _phieu_chuyen(mon, nguon, den, [{"qty": 1}], cty)
	se.submit()
	_cu_di("Stock Entry", se.name)
	return se.name


def _kho_co_hang(so=100):
	cty = cong_ty()
	nguon, den = _kho_rieng(cty, "1163A")[0], _kho_rieng(cty, "1163B")[0]
	mon = _mon_thuong("NVLT-KT1163")
	return cty, nguon, den, mon, khong_nem("nhập kho nguồn", lambda: _phieu(cty, nguon, mon, so, "Material Receipt", 300))


@contextmanager
def _nguoi_lam(che_do, kho):
	"""Một nhân viên giả có ca sáng hôm nay, giữ kho giả. Trả hộp có cham(giờ), the(), lich, cvc (đổi được chế độ)."""
	tag = uuid.uuid4().hex[:6]
	hs, nv, bp, _t, _d = _chuyen(tag)
	ip = "203.0.113.%d" % (int(tag[:2], 16) % 200 + 1)
	cd, cvc = _cd_ca(ip), cv.lay_cai_dat({"cai_dat": {"chan_dem": 0, "bao_khong": 0}, "he_thong": {"nhan_hang": {"che_do": che_do, "tu": _tu()}}})
	ho = frappe._dict(frappe.db.get_value(hs_m.DT, hs[0], ["name", "nhan_vien", "ho_ten", "bo_phan", "loai_nv"], as_dict=True))
	dy = {"anh": 0, "vi_tri": 1, "thiet_bi": 1, "phien_ban": cc.PHIEN_BAN_DONG_Y}
	x = frappe._dict(cvc=cvc, ho=ho, bp=bp, hs=hs[0], nay=_nay())
	x.cham = lambda gio: cc._cham(ho, dy, cd, "a" * 8 + tag + "b" * 10, None, None, None, "Máy thử", bay_gio="%s %s:00" % (x.nay, gio))
	x.the = lambda: cv.cho_cua_toi(ho, cc.dong_lich({"name": x.lich}), "%s 14:35:00" % x.nay)
	with patch.object(cc, "_cd", lambda: cd), patch.object(cc, "_ip", lambda: ip), patch.object(cc, "toi", lambda: ho), \
			patch.object(cc, "_bay_gio", lambda: get_datetime("%s 14:35:00" % x.nay)), patch.object(cc, "quan_ly_cua", lambda *a, **k: (True, set(), set())), \
			patch.object(cv, "cai_dat", lambda: cvc), patch.object(xuat_kho, "_kho_phu_trach", lambda *a: [kho]), patch.object(ndc, "phai_bam_nhan", lambda k: k == kho):
		x.lich = cc._xep_them(x.nay, "sang-kt", nv[0], "d-kt")["ma"]
		nen._DA_TAO.append((cc.DT_LICH, x.lich))
		_gui(x.nay, bp, [x.lich])
		la("vào ca không bị chặn", x.cham("06:05")["loai"], "Vào ca")
		yield x


def _chan(x, ten):
	try:
		x.cham("14:35")
		dung(ten + ": phải bị chặn", False)
	except frappe.ValidationError as e:
		frappe.clear_messages()
		dung("%s: %s" % (ten, e), "Nhận hàng chuyển tới (còn 1 phiếu)" in str(e))
	la(ten + ": chưa ghi Ra ca", frappe.db.get_value(cc.DT_LICH, x.lich, "ra_luc"), None)


def _diem(x):
	"""Chấm lúc trưa hôm sau: dòng ghi lúc Ra ca mang giờ thật, chấm ở 23:00 cùng ngày thì ca chạy sau 23:00 sẽ thấy việc chưa tới hạn."""
	return [(n["so"], n["tb"]) for n in cv.lam_diem_thang(x.nay[:7], chi_lich=[x.lich], bay_gio="%s 12:00:00" % add_days(x.nay, 1))["nguoi"]]


@ca("v1163 thật: còn phiếu chuyển chưa bấm nhận thì không Ra ca; bấm nhận xong Ra ca được, 10 điểm")
def _khoa_nhan_hang():
	cty, nguon, den, mon, co = _kho_co_hang()
	if not co:
		return
	with _nguoi_lam(ht.KHOA, den) as x:
		se = _hang_chuyen(mon, nguon, den, cty)
		_chan(x, "chưa nhận")
		t = x.the()
		la("thẻ", (t["con_chan"], t["chan_bat"], t["ds"][0]["mo"]), (1, 1, {"loai": "nhan_hang", "ma": se}))
		x.cvc["he_thong"]["nhan_hang"]["che_do"] = ht.TAT
		la("tắt công tắc là thẻ hết giữ ngay", x.the(), None)
		x.cvc["he_thong"]["nhan_hang"]["che_do"] = ht.KHOA
		_chan(x, "bật lại")
		frappe.db.set_value("Stock Entry", se, {"vgb_nhan_tt": "Đã nhận đủ", "vgb_nhan_boi": frappe.session.user, "vgb_nhan_luc": "%s 23:59:00" % x.nay}, update_modified=False)
		la("nhận xong thì Ra ca được", x.cham("14:35")["loai"], "Ra ca")
		la("máy ghi Xong", {k: v.trang_thai for k, v in _viec([x.lich]).items()}, {"nhan_hang": cv.XONG})
		la("10 điểm", _diem(x), [(1, 10.0)])


@ca("v1163 thật: kẹt thì báo lý do, vẫn Ra ca được, 0 điểm; quản lý chấp nhận thì không tính; không bấm tay Đã xong được")
def _ket():
	cty, nguon, den, mon, co = _kho_co_hang()
	if not co:
		return
	with _nguoi_lam(ht.KHOA, den) as x:
		_hang_chuyen(mon, nguon, den, cty)
		for ten, doi, chua in (("thiếu lý do", ("ht:nhan_hang", "khong", ""), "Ghi lý do"), ("bấm Đã xong", ("ht:nhan_hang", "xong", ""), "máy tự biết xong")):
			try:
				cv.danh_dau(*doi)
				dung(ten + " phải bị từ chối", False)
			except frappe.ValidationError as e:
				frappe.clear_messages()
				dung("%s: %s" % (ten, e), chua in str(e))
		la("báo kẹt", cv.danh_dau("ht:nhan_hang", "khong", "Hàng chưa tới nơi")["viec"]["k"], "khong")
		la("thẻ thôi giữ", x.the()["con_chan"], 0)
		la("Ra ca được", x.cham("14:35")["loai"], "Ra ca")
		v = _viec([x.lich])["nhan_hang"]
		la("giữ lý do, 0 điểm", (v.trang_thai, _diem(x)), (cv.KHONG, [(1, 0.0)]))
		try:
			cv._danh_dau(x.ho, v.name, "xong", None, None, None)
			dung("bấm tay trên dòng đã ghi phải bị từ chối", False)
		except frappe.ValidationError:
			frappe.clear_messages()
		d = frappe.get_doc(cv.DT, v.name)
		d.xet = cv.CHAP_NHAN
		d.flags.vgb_cv = True
		d.save(ignore_permissions=True)
		la("chấp nhận thì không tính", _diem(x), [])


@ca("v1163 thật: hai ca nối tiếp chỉ bấm Vào ca đầu: báo kẹt ở ca đầu hay khi đã sang ca sau đều Ra ca được, một dòng kết quả")
def _noi_tiep():
	cty, nguon, den, mon, co = _kho_co_hang()
	if not co:
		return
	for ten, luc in (("báo lúc còn ca đầu", "14:20"), ("báo khi đã sang ca sau", "14:40")):
		with _nguoi_lam(ht.KHOA, den) as x:
			_hang_chuyen(mon, nguon, den, cty)
			b = cc._xep_them(x.nay, "toi-kt", x.ho.nhan_vien, "d-kt")["ma"]
			nen._DA_TAO.append((cc.DT_LICH, b))
			_gui(x.nay, x.bp, [b])
			try:
				x.cham("14:35")
				dung(ten + ": chưa báo thì phải bị chặn", False)
			except frappe.ValidationError:
				frappe.clear_messages()
			ht.bao_khong(x.ho, "ht:nhan_hang", "Hàng chưa tới nơi", "%s %s:00" % (x.nay, luc))
			r = x.cham("14:45")
			la(ten + ": Ra ca nối tiếp", (r["loai"], r["lich_ca"]), ("Ra ca", b))
			la(ten + ": một dòng, giữ lý do", [(v.trang_thai, v.ly_do) for v in frappe.get_all(cv.DT, filters={"cau_hinh": ht.MA_CH, "lich_ca": ["in", [x.lich, b]]},
				fields=["trang_thai", "ly_do"])], [(cv.KHONG, "Hàng chưa tới nơi")])


@ca("v1163 thật: chỉ nhắc thì Ra ca được, quản lý thấy còn sót; bấm nhận trong 24 giờ thành Xong muộn 5 điểm; quên Ra ca máy cũng ghi")
def _nhac():
	cty, nguon, den, mon, co = _kho_co_hang()
	if not co:
		return
	with _nguoi_lam(ht.NHAC, den) as x:
		se = _hang_chuyen(mon, nguon, den, cty)
		la("không giữ", (x.the()["con_chan"], x.cham("14:35")["loai"]), (0, "Ra ca"))
		la("còn sót, 0 điểm", (ht.con_sot_cua([x.lich]), _diem(x)), ("Còn sót: Nhận hàng chuyển tới 1", [(1, 0.0)]))
		sau = get_datetime("%s 23:00:00" % x.nay)
		la("chưa ai xử lý thì giữ nguyên", ht.quet([x.lich], sau), 0)
		frappe.db.set_value("Stock Entry", se, "vgb_nhan_tt", "Đã nhận đủ", update_modified=False)
		la("xử lý xong", (ht.quet([x.lich], sau), _viec([x.lich])["nhan_hang"].trang_thai, _diem(x), ht.quet([x.lich], sau)), (1, cv.XONG_MUON, [(1, 5.0)], 0))
	with _nguoi_lam(ht.NHAC, den) as x:
		_hang_chuyen(mon, nguon, den, cty)
		frappe.db.set_value(hs_m.DT, x.hs, "nguoi_dung", frappe.session.user, update_modified=False)
		la("mới hết ca thì chưa ghi", ht.quet([x.lich], get_datetime("%s 15:00:00" % x.nay)), 0)
		la("quên Ra ca quá hai giờ", (ht.quet([x.lich], get_datetime("%s 17:00:00" % x.nay)), _viec([x.lich])["nhan_hang"].trang_thai), (1, cv.CHUA))


@ca("v1163 thật (Codex #1161): báo Không làm được một việc rồi quên Ra ca: máy vẫn ghi việc còn lại, giữ lý do, lượt sau không ghi lại")
def _bao_roi_quen():
	cty, nguon, den, mon, co = _kho_co_hang()
	if not co:
		return
	with _nguoi_lam(ht.KHOA, den) as x:
		_hang_chuyen(mon, nguon, den, cty)
		x.cvc["he_thong"]["soan_hang"] = dict(x.cvc["he_thong"]["nhan_hang"], che_do=ht.NHAC)
		_cu_di("Material Request", _yeu_cau(mon, den, nguon, 5, cty).name)
		frappe.db.set_value(hs_m.DT, x.hs, "nguoi_dung", frappe.session.user, update_modified=False)
		ht.bao_khong(x.ho, "ht:nhan_hang", "Hàng chưa tới nơi", "%s 14:20:00" % x.nay)
		tt = lambda: {k: v.trang_thai for k, v in _viec([x.lich]).items()}
		la("máy ghi việc còn lại", (ht.quet([x.lich], get_datetime("%s 17:00:00" % x.nay)), tt()), (1, {"nhan_hang": cv.KHONG, "soan_hang": cv.CHUA}))
		la("lượt sau thôi", (ht.quet([x.lich], get_datetime("%s 18:00:00" % x.nay)), tt()), (0, {"nhan_hang": cv.KHONG, "soan_hang": cv.CHUA}))


@ca("v1191 thật: quên Ra ca thì chỉ chịu phiếu có trước giờ hết ca; bản vá gỡ điểm 0 oan, dòng đúng và dòng quản lý đã chấm giữ nguyên")
def _quen_het_gio():
	from vagabond.patches import v1191_quen_ra_ca as bv

	cty, nguon, den, mon, co = _kho_co_hang()
	if not co:
		return
	chi_soan = lambda x: x.cvc.update({"he_thong": dict(ht.lay({}), soan_hang={"che_do": ht.NHAC, "tu": _tu()})})
	for ten, gio, mong in (("lập trước giờ hết ca", "14:29:59", 1), ("lập sau giờ hết ca", "14:30:01", 0)):
		with _nguoi_lam(ht.NHAC, den) as x:
			chi_soan(x)
			_cd1, kt = cc.khung_ca(*frappe.db.get_value(cc.DT_LICH, x.lich, ["ngay", "gio_vao", "gio_ra"]))
			la("ca giả hết lúc 14:30", str(kt)[11:], "14:30:00")
			_cu_di("Material Request", _yeu_cau(mon, den, nguon, 5, cty).name, "%s %s" % (x.nay, gio))
			frappe.db.set_value(hs_m.DT, x.hs, "nguoi_dung", frappe.session.user, update_modified=False)
			la(ten, (ht.quet([x.lich], get_datetime("%s 17:00:00" % x.nay)), len(_viec([x.lich]))), (mong, mong))
			# Phiếu đã xử lý xong: lập trong ca thì được Xong, lập sau ca thì không có dòng nào (Codex #1204).
			frappe.db.delete(cv.DT, {"lich_ca": x.lich})
			with patch("vagabond.phieu_xin.soan_duoc", lambda *a, **k: {}):
				ht.quet([x.lich], get_datetime("%s 17:00:00" % x.nay))
			la(ten + ", đã xử lý", [v.trang_thai for v in _viec([x.lich]).values()], [cv.XONG] * mong)
			frappe.db.delete(cv.DT, {"lich_ca": x.lich})
			frappe.db.sql("update `tabMaterial Request` set docstatus = 2 where set_from_warehouse = %s", (den,))
	with _nguoi_lam(ht.NHAC, den) as x:
		chi_soan(x)
		cu = _yeu_cau(mon, den, nguon, 5, cty).name
		moi = _yeu_cau(mon, den, nguon, 5, cty).name
		_cu_di("Material Request", cu)
		_cu_di("Material Request", moi, "%s 16:00:00" % x.nay)
		r = cc.dong_lich({"name": x.lich})
		# Đúng cách bản trước chấm: không có giờ hết ca nên tính cả hai phiếu.
		ht.ghi_ket_qua(r, x.cvc["he_thong"], frappe.session.user, get_datetime("%s 17:00:00" % x.nay))
		v = _viec([x.lich])["soan_hang"].name
		doc = lambda: ht.doc_ma(frappe.db.get_value(cv.DT, v, "gia_tri"))
		la("dòng cũ tính cả hai", sorted(doc()), sorted([cu, moi]))
		that = ht.go_tinh_oan
		with patch.object(ht, "go_tinh_oan", lambda: that([x.lich])):
			bv.execute()
			la("còn phiếu có từ trước thì giữ dòng, bỏ phiếu sau", doc(), [cu])
			frappe.db.set_value(cv.DT, v, {"gia_tri": '["%s"]' % moi, "diem_qly": "0"}, update_modified=False)
			bv.execute()
			la("quản lý đã chấm thì không đụng", doc(), [moi])
			frappe.db.set_value(cv.DT, v, "diem_qly", "", update_modified=False)
			frappe.db.set_value(cc.DT_LICH, x.lich, "ra_luc", "%s 16:30:00" % x.nay, update_modified=False)
			bv.execute()
			la("người có bấm Ra ca thì không đụng", doc(), [moi])
			frappe.db.set_value(cc.DT_LICH, x.lich, "ra_luc", None, update_modified=False)
			bv.execute()
			la("chỉ còn phiếu lập sau thì gỡ dòng", frappe.db.exists(cv.DT, v), None)
			# Dòng khách chờ bản trước đã ghi: chỉ có mã hội thoại nên phải đọc lại giờ tin nhắn (Codex #1204).
			from vagabond import hop_thu_khach as H

			def khach(*tin):
				h = _luu(frappe.get_doc({"doctype": H.DT_HT, "kenh": "zalo", "khoa": "kiem1191-" + uuid.uuid4().hex[:8],
					"ma_khach_kenh": "k" + uuid.uuid4().hex[:8], "ten_hien": "Khách Giả 1191"})).name
				for gio, chieu in tin:
					_luu(frappe.get_doc({"doctype": H.DT_TIN, "hoi_thoai": h, "chieu": chieu, "luc": "%s %s" % (x.nay, gio), "noi_dung": "thử",
						"trang_thai": "Đã gửi" if chieu == "Ra" else "", "khoa": "kiem1191-" + uuid.uuid4().hex}))
				return h
			trong = khach(("12:00:00", "Vào"), ("17:30:00", "Ra"))
			sau = khach(("12:00:00", "Vào"), ("12:10:00", "Ra"), ("14:31:00", "Vào"))
			chua_du = khach(("13:00:00", "Vào"))
			for ten, ds, mong in (("khách nhắn sau giờ hết ca hay chưa đợi đủ hai giờ thì bỏ", [trong, sau, chua_du], [trong]), ("chỉ còn khách như vậy thì gỡ dòng", [sau, chua_du], None)):
				ht.ghi_ket_qua(r, x.cvc["he_thong"], frappe.session.user, get_datetime("%s 17:00:00" % x.nay), co={"khach_cho": {"con": ds}})
				k = _viec([x.lich])["khach_cho"].name
				bv.execute()
				co = frappe.db.get_value(cv.DT, k, "gia_tri")
				la(ten, ht.doc_ma(co) if co else None, mong)
				frappe.db.delete(cv.DT, {"lich_ca": x.lich})


@ca("v1163 thật: bảy nguồn còn lại đọc đúng bảng thật: phiếu của ca hiện ra, xử lý xong thì hết")
def _nguon():
	from vagabond import ca_quay, gom_mua, khach_cho
	from vagabond import hop_thu_khach as H

	cty, nguon, den, mon, co = _kho_co_hang()
	if not co:
		return
	nay, toi, ncc = _nay(), frappe.session.user, _ncc()
	mai = get_datetime("%s 12:00:00" % add_days(nay, 2))
	ld = {ma: {"che_do": 1, "tu": _tu()} for ma in ht.MA}

	def doc(ma, bo_phan="Kho - KT", luc=None, kho=nguon, **them):
		r = frappe._dict(name="KT1163", nhan_vien="", bo_phan=bo_phan, diem="d-kt", ngay=nay, vao_luc=None)
		r.update(them)
		loi = []
		with patch.object(xuat_kho, "_kho_phu_trach", lambda *a: [kho]), patch.object(frappe, "log_error", lambda *a, **k: loi.append(str(a[0])[-300:])):
			x = ht.doc(r, {ma: ld[ma]}, toi, luc or get_datetime(frappe.utils.now_datetime()))
		la("%s đọc không lỗi" % ma, loi, [])
		x = x.get(ma) or {}
		con, mo = x.get("con") or [], x.get("mo") or {}
		if ma not in ("chot_ket", "khach_cho", "thu_mua"):
			# Đường mở phải chỉ tới đúng các phiếu đang đếm (Codex #1161).
			la("%s: đường mở đủ phiếu" % ma, [i["ma"] for i in mo["ds"]] if mo.get("ds") else [i for i in [mo.get("ma")] if i], con)
		return con

	def treo(ma, ten):
		return ht.con_treo(ma, [ten])
	# Giao hàng
	vd = _luu(frappe.get_doc({"doctype": "Van Don", "ngay_giao": nay, "ma_don": "KT1163" + uuid.uuid4().hex[:6], "khach": "Khách giả", "sdt": "0900001163",
		"dia_chi": "1 Đường Thử", "kenh": "Shipper nội bộ", "shipper": toi, "trang_thai": "Đang giao"})).name
	dung("đơn đang giao", vd in doc("giao_hang") and treo("giao_hang", vd) == [vd])
	cu, ld["giao_hang"] = ld["giao_hang"], {"che_do": 1, "tu": str(frappe.utils.now_datetime() + datetime.timedelta(minutes=5))[:19]}
	if ld["giao_hang"]["tu"][:10] == nay:
		dung("đơn lập trước lúc bật trong cùng ngày thì không tính", vd not in doc("giao_hang"))
	ld["giao_hang"] = cu
	frappe.db.set_value("Van Don", vd, "trang_thai", "Đã giao")
	dung("giao xong thì hết", vd not in doc("giao_hang") and treo("giao_hang", vd) == [])
	# Soạn hàng, phiếu xuất nháp
	mr = _yeu_cau(mon, nguon, den, 5, cty).name
	la("soạn hàng: kho nguồn thấy, kho nhận không", (doc("soan_hang"), doc("soan_hang", kho=den), treo("soan_hang", mr)), ([mr], [], [mr]))
	se = _phieu_chuyen(mon, nguon, den, [{"qty": 1}], cty)
	la("xuất nháp", (doc("xuat_nhap"), treo("xuat_nhap", se.name)), ([se.name], [se.name]))
	frappe.db.set_value("Stock Entry", se.name, "vgb_huy", 1)
	la("bỏ phiếu thì hết", (doc("xuat_nhap"), treo("xuat_nhap", se.name)), ([], []))
	# Đơn mua quá hẹn, phiếu nhập nháp
	po = _luu(frappe.get_doc(dict(doctype="Purchase Order", company=cty, supplier=ncc, currency="VND", conversion_rate=1, transaction_date=nay, schedule_date=nay,
		items=[dict(item_code=mon, qty=10, rate=1000, warehouse=nguon, schedule_date=nay)])))
	po.submit()
	yc = _luu(frappe.get_doc({"doctype": "Material Request", "material_request_type": "Purchase", "company": cty, "transaction_date": nay, "schedule_date": nay,
		"items": [{"item_code": mon, "qty": 3, "uom": frappe.db.get_value("Item", mon, "stock_uom"), "conversion_factor": 1, "warehouse": nguon, "schedule_date": nay}]}))
	yc.submit()
	dung("tới hẹn hôm nay thì chưa tính", po.name not in doc("thu_mua", "Thu mua - KT") and yc.name not in doc("thu_mua", "Thu mua - KT"))
	qua = doc("thu_mua", "Thu mua - KT", mai)
	dung("quá hẹn: đơn mua và yêu cầu mua chưa đặt", po.name in qua and (yc.name in qua) == (yc.name in {d["phieu"] for d in gom_mua.dong_cho_gom()}))
	la("bộ phận khác không có việc này", doc("thu_mua", "Kho - KT", mai), [])
	la("còn treo", treo("thu_mua", po.name), [po.name])
	pn = frappe.new_doc("Purchase Receipt")
	pn.update(dict(company=cty, supplier=ncc, posting_date=nay))
	pn.append("items", {"item_code": mon, "qty": 10, "rate": 1000, "warehouse": nguon, "purchase_order": po.name, "purchase_order_item": po.items[0].name})
	_luu(pn)
	la("v1385 phiếu lập sẵn, hàng chưa về: chưa phải việc của Kho", (doc("dem_nhap"), treo("dem_nhap", pn.name)), ([], []))
	from vagabond.nhan_du import O_ANH

	frappe.db.set_value("Purchase Receipt", pn.name, O_ANH[0], "/files/anh-gia-1163.jpg", update_modified=False)
	pn.reload()
	la("phiếu nhập nháp: đúng kho", (doc("dem_nhap"), doc("dem_nhap", kho=den), treo("dem_nhap", pn.name)), ([pn.name], [], [pn.name]))
	# v1210: không vào được màn nhận hàng thì không giao việc; hàng chưa về thì hôm nay thôi nhắc, mai hỏi lại.
	with patch.object(frappe, "get_roles", lambda *a: ["Employee", "Bộ phận đặt hàng"]):
		la("người không có quyền nhập kho không có việc này", doc("dem_nhap"), [])
	from vagabond import kenh_zalo

	tin = []
	with patch.object(kenh_zalo, "bao", lambda *a, **k: tin.append((a, k))):
		with patch.object(xuat_kho, "_kho_phu_trach", lambda *a: [den]):
			nem("kho khác không báo thay được", lambda: ht.hang_chua_ve(pn.name))
		with patch.object(xuat_kho, "_kho_phu_trach", lambda *a: [nguon]):
			with patch.object(frappe, "get_roles", lambda *a: ["Employee"]):
				nem("không có quyền nhập kho thì không báo được", lambda: ht.hang_chua_ve(pn.name))
			la("chưa ai báo được thì phiếu còn nguyên", (doc("dem_nhap"), tin), ([pn.name], []))
			la("báo hai lần chỉ ghi một", (ht.hang_chua_ve(pn.name), ht.hang_chua_ve(pn.name)), ({"ok": 1}, {"ok": 1, "da_co": 1}))
	la("một tin, đúng người lập đơn, đúng đơn, không vào nhóm", [(k["nguoi_giu"], k["nguon"], k["vao_nhom"]) for _a, k in tin], [([[po.owner]], po.name, 0)])
	la("hàng chưa về: hết nhắc, không còn treo", (doc("dem_nhap"), treo("dem_nhap", pn.name)), ([], []))
	frappe.db.set_value("Purchase Receipt", pn.name, ht.O_CHUA_VE, add_days(nay, -1), update_modified=False)
	la("báo từ hôm qua thì hôm nay hỏi lại", (doc("dem_nhap"), treo("dem_nhap", pn.name)), ([pn.name], [pn.name]))
	frappe.db.set_value("Purchase Receipt", pn.name, ht.O_CHUA_VE, nay, update_modified=False)
	pn.reload()
	pn.submit()
	with patch.object(xuat_kho, "_kho_phu_trach", lambda *a: [nguon]):
		nem("phiếu đã ghi nhận thì không báo chưa về được", lambda: ht.hang_chua_ve(pn.name))
	la("ghi sổ rồi thì hết, đơn mua cũng hết", (doc("dem_nhap"), treo("dem_nhap", pn.name), treo("thu_mua", po.name)), ([], [], []))
	# Khách chờ
	ht1 = _luu(frappe.get_doc({"doctype": H.DT_HT, "kenh": "zalo", "khoa": "kiem1163-" + uuid.uuid4().hex[:8], "ma_khach_kenh": "k" + uuid.uuid4().hex[:8],
		"ten_hien": "Khách Giả 1163", "khach_nhan_cuoi": frappe.utils.now_datetime() - datetime.timedelta(hours=3), "cho_tra_loi": 1, "so_chua_doc": 1,
		"han_nhan": frappe.utils.now_datetime() + datetime.timedelta(days=2)})).name
	with patch.object(H, "gui_bat", lambda *a: True):
		trong = ht1 in [x["ht"] for x in khach_cho._ds(H.cd(), frappe.utils.now_datetime())]
		dung("khách thử có trong hàng chờ", trong)
		dung("khách chờ quá hai giờ", ht1 in doc("khach_cho", "Sales - KT") and ht1 not in doc("khach_cho", "Kho - KT"))
		dung("mới một giờ thì chưa", ht1 not in doc("khach_cho", "Sales - KT", frappe.utils.now_datetime() - datetime.timedelta(hours=2)))
	la("còn chờ", treo("khach_cho", ht1), [ht1])
	frappe.db.set_value(H.DT_HT, ht1, "cho_tra_loi", 0)
	la("trả lời rồi thì hết", treo("khach_cho", ht1), [])
	# Chốt két: người mở ca bị giữ khi về sau cùng, đồng nghiệp còn làm thì không.
	hs, nv, bp, _t, _d = _chuyen(uuid.uuid4().hex[:6], 2)
	cq = _luu(frappe.get_doc({"doctype": ca_quay.CA, "quay": "KT1163", "ngay": nay, "trang_thai": ca_quay.TT_DANG_MO, "nguoi_mo": toi,
		"mo_luc": frappe.utils.now_datetime(), "tien_le_dau_ca": 0})).name
	dung("một mình thì phải chốt", cq in doc("chot_ket", bp, nhan_vien=nv[0]) and treo("chot_ket", cq) == [cq])
	cd = _cd_ca("203.0.113.9")
	with patch.object(cc, "_cd", lambda: cd), patch.object(cc, "quan_ly_cua", lambda *a, **k: (True, set(), set())):
		b = cc._xep_them(nay, "sang-kt", nv[1], "d-kt")["ma"]
		nen._DA_TAO.append((cc.DT_LICH, b))
		_gui(nay, bp, [b])
	trua = get_datetime("%s 12:00:00" % nay)
	frappe.db.set_value(cc.DT_LICH, b, "vao_luc", "%s 06:00:00" % nay)
	la("đồng nghiệp còn trong ca thì không giữ", cq in doc("chot_ket", bp, trua, nhan_vien=nv[0]), False)
	frappe.db.set_value(cc.DT_LICH, b, "ra_luc", "%s 11:00:00" % nay)
	dung("đồng nghiệp về rồi thì phải chốt", cq in doc("chot_ket", bp, trua, nhan_vien=nv[0]))


@ca("v1163 thật: bản vá bật khoá 4 (v1334 thêm đếm bánh), nhắc 5 từ lúc chạy, giữ nguyên cài đặt cũ; chạy lại không đổi gì; tắt từng việc lưu được")
def _ban_va():
	from vagabond.patches import v1163_viec_he_thong as bv

	with nen.singles_rieng(cc.DT_CD):
		frappe.db.set_single_value(cc.DT_CD, {"cong_viec": '{"cai_dat": {"chan_ra": 0, "muc_dat": 7}}', "ban_cong_viec": 4})
		bv.execute()
		x = cv.cai_dat()
		la("khoá 5, nhắc 5, cài đặt cũ còn", (sorted(v["che_do"] for ma, v in x["he_thong"].items() if ma not in ht.MA_SALES), "chan_ra" in x["cai_dat"], x["cai_dat"]["muc_dat"], cv._ban()),
			([0] + [1] * 5 + [2] * 5, False, 7, 5))
		moc = x["he_thong"]["chot_ket"]["tu"]
		dung("mốc là lúc chạy: " + moc, moc[:10] == _nay())
		kq = cv.cai_dat_luu({"he_thong": {"chot_ket": 0}}, 5)
		la("tắt một việc, việc khác giữ nguyên", (kq["cv"]["he_thong"]["chot_ket"]["che_do"], kq["cv"]["he_thong"]["nhan_hang"], len(kq["viec_ht"])),
			(0, {"che_do": 2, "tu": moc}, len(ht.MA)))
		la("ba việc Sales tắt, chờ bật Tự giao", [x["he_thong"][ma]["che_do"] for ma in ht.MA_SALES], [0, 0, 0])
		bv.execute()
		la("chạy lại không bật lại việc đã tắt", (cv.cai_dat()["he_thong"]["chot_ket"]["che_do"], cv._ban()), (0, 6))


@ca("v1210 thật: bản vá bỏ điểm 0 của việc Đếm phiếu nhập, giữ việc khác, giữ dòng quản lý đã chấm hay đã xét; chạy lại không đổi")
def _go_dem_nhap():
	from vagabond.patches import v1210_dem_nhap_oan as bv

	nay = _nay()

	def dong(lich, ma, tt="Chưa làm"):
		d = frappe.get_doc({"doctype": cv.DT, "khoa": uuid.uuid4().hex, "ngay": nay, "diem": "d-kt", "nhom": "lc:" + lich, "cach": "rieng", "lich_ca": lich,
			"cau_hinh": ht.MA_CH, "ma_viec": ma, "ten_viec": ht.TEN[ma], "trang_thai": tt, "gia_tri": "[]", "han_tu": nay + " 06:00:00", "han_den": nay + " 14:00:00"})
		d.flags.vgb_cv = True
		d.flags.ignore_links = True
		return _luu(d).name
	ma = ["KT1210-" + uuid.uuid4().hex[:8] for _i in range(4)]
	oan, khac = dong(ma[0], "dem_nhap"), dong(ma[0], "soan_hang")
	xong, cham, xet = dong(ma[1], "dem_nhap", "Xong"), dong(ma[2], "dem_nhap"), dong(ma[3], "dem_nhap")
	frappe.db.set_value(cv.DT, cham, "diem_qly", "5")
	frappe.db.set_value(cv.DT, xet, "xet", "Không chấp nhận")
	# Chạy đúng execute() như lúc cập nhật site; chỉ thu phạm vi về dòng của ca để không đụng dòng thật.
	that, bo = ht.go_dem_nhap_oan, []
	with patch.object(ht, "go_dem_nhap_oan", lambda *a: bo.append(that(ma))):
		bv.execute()
		bv.execute()
	la("lần đầu bỏ đúng một dòng, lần hai không đổi", bo, [1, 0])
	la("dòng khác giữ nguyên", [bool(frappe.db.exists(cv.DT, x)) for x in (oan, khac, xong, cham, xet)], [False, True, True, True, True])
