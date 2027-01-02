"""v1384 bench: máy đọc hoá đơn thật trong điểm lưu, tự lập phiếu hoa hồng, đi hết chuỗi duyệt rồi vào bảng lương.

Tầng khung đã kiểm phép tính. Tầng này hỏi điều bản giả không trả lời được: câu đọc hoá đơn, tờ trả hàng, sổ đơn có
đúng cột không, số trên phiếu có bằng tỷ lệ nhân tiền hoá đơn không, duyệt xong có còn đúng số đó không.

Người, hoá đơn, đơn là dữ liệu giả của ca, đưa về tháng 3 năm 2001 để không dính số khác trên site.
"""
import json
import uuid
from contextlib import contextmanager
from unittest.mock import patch

import frappe
from frappe.utils import flt

from vagabond import de_nghi_chi as dc
from vagabond import gioi_thieu as gt
from vagabond import hoa_hong_lap as lap
from vagabond import hoa_hong_may as m
from vagabond import kpi, so_don, thong_bao
from vagabond import ttnb_thuong as tt
from vagabond.khung.kiem_that import nen
from vagabond.khung.kiem_that.nen import ca, la
from vagabond.khung.kiem_that.thu_hach_toan_kho_542 import _hoa_don, _nen, _sach
from vagabond.khung.kiem_that.thu_kpi_tu_khai_1379 import _tk
from vagabond.khung.kiem_that.thu_ma_cap_so import _mon_thu
from vagabond.khung.kiem_that.thu_nhan_su_them_712 import _nguoi
from vagabond.khung.kiem_that.thu_ttnb_may_1040 import _chan, _ky

TR = 1000000
DIEM = [{"ma": "QGIA", "ten": "Quầy giả", "ten_ngan": "", "ngan": "", "nhan": "", "dia_chi": "12 Đường Giả 1380, Quận 1"}]


def _don(tai_quay):
	o = {"received_at_shop": tai_quay, "shipping_address": {"address": DIEM[0]["dia_chi"] if tai_quay else "99 Phố Khác, Quận 3"}}
	d = frappe.get_doc({"doctype": "Vagabond So Don", "trang_thai": 1, "ten_khach": "Khách Giả", "sdt": "0900000000",
		"giao_luc": "2001-03-10 10:00:00", "du_lieu": json.dumps(o)})
	d.flags.qua_cua_don = True
	d.insert(ignore_permissions=True)
	nen._DA_TAO.append((d.doctype, d.name))
	return d.name


def _to(ct, mon, tien, nhom, **o):
	"""Một hoá đơn đã ghi sổ của ca, đưa về 10/03/2001 với đúng tiền và nhóm món cần thử."""
	hd = _hoa_don(ct, mon, 1)
	hd.submit()
	frappe.db.set_value("Sales Invoice", hd.name, dict({"posting_date": "2001-03-10", "custom_nguon": "Pancake"}, **o), update_modified=False)
	frappe.db.set_value("Sales Invoice Item", hd.items[0].name, {"amount": tien, "item_group": nhom}, update_modified=False)
	return hd.name


@contextmanager
def _canh(nguoi, nv=None):
	chuong = []
	ds = [{"nguoi": u, "vai": v, "tu": "2001-01-01", "den": ""} for u, v in nguoi]
	for t in ("2001-01", "2001-02", "2001-03", "2001-04"):
		if frappe.db.exists("Sales Invoice", {"posting_date": ["like", t + "%"], "docstatus": 1}):
			raise AssertionError("Tháng giả của ca đã có hoá đơn: %s" % t)
	with patch.object(m, "KY_DAU", "2001-03"), patch.object(lap, "_cf", lambda: {"nguoi": ds, "muc": []}), \
			patch.object(so_don, "_ds_diem", lambda: DIEM), patch.object(kpi, "nowdate", lambda: "2001-04-10"), \
			patch.object(lap, "nowdate", lambda: "2001-04-10"), patch.object(kpi, "_nhan_vien_cua", lambda u: (nv or {}).get(u, "")), \
			patch.object(thong_bao, "gui", lambda *a, **k: chuong.append(a)), \
			patch.object(thong_bao, "bao_cho_vai", lambda *a, **k: chuong.append(a)):
		yield chuong


def _phieu(u):
	ten = frappe.db.get_value(kpi.DT, {"ky": "2001-03", "nguoi": u}, "name")
	if ten and (kpi.DT, ten) not in nen._DA_TAO:
		nen._DA_TAO.append((kpi.DT, ten))
	return frappe.get_doc(kpi.DT, ten) if ten else None


@ca("v1384 máy lập phiếu hoa hồng: đúng tỷ lệ nhân tiền hoá đơn, trừ hàng trả, tách nhận tại quầy; ngày 6 chuyển kế toán; duyệt xong giữ số, vào lương, không đề nghị chi, không ghi sổ")
@_sach
def _chuoi():
	ct, *_ = _nen("KT1380-")
	mon = _mon_thu("KT1380B" + nen.chu_thu(6).upper())
	_hs, nv, _bp, _ho = _nguoi("KM" + uuid.uuid4().hex[:5], 3)
	sl, mk, ch = _tk("Kiểm Sales"), _tk("Kiểm Marketing"), _tk("Kiểm Cửa Hàng")
	ho_so = dict(zip((sl, mk, ch), nv))
	with _canh([(sl, m.SALES), (mk, m.MARKETING), (ch, m.CUA_HANG)], ho_so):
		goc = _to(ct, mon, 2000 * TR, m.NHOM_BO, custom_pancake_id=_don(False))
		_to(ct, mon, -10 * TR, m.NHOM_BO, is_return=1, return_against=goc)
		_to(ct, mon, 10 * TR, m.NHOM_BO, custom_pancake_id=_don(True))
		_to(ct, mon, 8 * TR, "Bánh miếng", custom_nguon="GrabFood")
		_to(ct, mon, 900 * TR, m.NHOM_BO, vgb_huy=1)
		so_gl, so_chi = frappe.db.count("GL Entry"), frappe.db.count(dc.DT)

		r = lap.chay([sl, mk, ch], "2001-04-01")
		la("ngày 1 lập ba phiếu, không lỗi", (len(r["tao"]), r["chuyen"], r["loi"]), (3, [], []))
		# Quý I đủ ba tháng nên mốc 1.800 triệu.
		mong = {sl: 0.03 * (1990 - 1800) * TR, mk: 0.015 * (2000 - 1800) * TR + 0.01 * 8 * TR, ch: 0.05 * 10 * TR}
		for u, so in mong.items():
			la("tiền trên phiếu", (round(flt(_phieu(u).hoa_hong)), _phieu(u).trang_thai), (round(so), kpi.TT_QUAN_LY))
		r = lap.chay([sl, mk, ch], "2001-04-02")

		def sua(o, v):
			d = _phieu(sl)
			d.set(o, v)
			d.save(ignore_permissions=True)
		_chan("sửa bảng tính qua API", lambda: sua("so_lieu", "{}"), "không sửa")
		_chan("đổi loại phiếu qua API", lambda: sua("bo", "gioi_thieu"), "không sửa")
		la("sáng hôm sau không lập thêm phiếu", (r["tao"], frappe.db.count(kpi.DT, {"ky": "2001-03", "nguoi": ["in", list(mong)]})), ([], 3))

		kpi.bo_app(_phieu(mk).name, 1)
		la("bỏ khoản app", round(flt(_phieu(mk).hoa_hong)), 3 * TR)
		lap.chay([mk], "2001-04-03")
		la("máy tính lại vẫn nhớ đã bỏ", round(flt(_phieu(mk).hoa_hong)), 3 * TR)
		kpi.bo_app(_phieu(mk).name, 0)
		la("tính lại khoản app", round(flt(_phieu(mk).hoa_hong)), round(mong[mk]))
		_chan("phiếu không phải Marketing", lambda: kpi.bo_app(_phieu(sl).name, 1), "Marketing")

		r = lap.chay([sl, mk, ch], "2001-04-06")
		la("ngày 6 chuyển kế toán", (len(r["chuyen"]), {_phieu(u).trang_thai for u in mong}), (3, {kpi.TT_KE_TOAN}))
		# Hoá đơn đổi sau khi kế toán nhận thì số trên phiếu đứng yên.
		frappe.db.set_value("Sales Invoice", goc, "vgb_huy", 1, update_modified=False)
		lap.chay([sl, mk, ch], "2001-04-07")
		with _ky(nv, "2001-04-10"):
			for u, so in mong.items():
				kpi.duyet(_phieu(u).name)
				kpi.duyet(_phieu(u).name)
				p = _phieu(u)
				la("duyệt xong: đúng số, vào lương tháng 3", (round(flt(p.hoa_hong)), p.trang_thai, p.thang_luong), (round(so), kpi.TT_VAO_LUONG, "2001-03"))
			la("bảng lương cộng đúng tổng", round(sum(flt(x.get("tien")) for x in tt.cua_thang("2001-03", nv))), round(sum(mong.values())))
		la("không đề nghị chi, không ghi sổ", (frappe.db.count(dc.DT), frappe.db.count("GL Entry")), (so_chi, so_gl))


def _may(ky, vai, thuong):
	return {"ky": ky, "vai": vai, "thuong": thuong, "mua": 0, "gt": 0, "no_sau": 0, "app_bo": 0, "dau_van": []}


def _phieu_cu(u, vai, ky, thuong, tt_=kpi.TT_VAO_LUONG, dong=1, **may):
	d = frappe.get_doc({"doctype": kpi.DT, "ky": ky, "tu_ngay": ky + "-01", "den_ngay": ky + "-28", "nguoi": u, "ten_nguoi": "Kiểm Phiếu Cũ",
		"bo": vai, "hoa_hong": thuong, "hoa_hong_tho": thuong, "xep_loai": "Máy tính", "he_so": 1, "trang_thai": tt_, "dong_bang": dong,
		"so_lieu": json.dumps({"may": dict(_may(ky, vai, thuong), **may)})})
	d.flags.ignore_permissions = d.flags.vgb_kpi_buoc = True
	d.insert(ignore_permissions=True)
	nen._DA_TAO.append((d.doctype, d.name))
	return d.name


@ca("v1384 vẫn giữ vị trí, đơn tháng trước bị trả hàng: máy đọc đúng tờ gốc và thu lại đúng phần đã trả")
@_sach
def _tra_thang_sau():
	ct, *_ = _nen("KT1380-")
	mon = _mon_thu("KT1380T" + nen.chu_thu(6).upper())
	ch = _tk("Kiểm Trả Hàng")
	with _canh([(ch, m.CUA_HANG)]):
		goc = _to(ct, mon, 10 * TR, m.NHOM_BO, custom_pancake_id=_don(True))
		_to(ct, mon, -4 * TR, m.NHOM_BO, is_return=1, return_against=goc, posting_date="2001-04-05")
		tinh = lambda ky: lap.tinh(ch, m.CUA_HANG, (lap.getdate("2001-01-01"), None), ky)
		thu = lambda: [(k["thu"], k["hoa_hong"], k["no_sau"], k["so"]["bo_d1"]) for k in [tinh("2001-04")]]
		la("tháng 3 còn đang tính: trừ ngay, không ghi nợ (F2a)", [(k["thu"], k["hoa_hong"], k["hoan_den"]) for k in [tinh("2001-03")]], [(0, 300000, "2001-04-09")])
		la("chưa trả đồng nào thì không thu", thu(), [(0, 0, 0, 0)])
		ten = _phieu_cu(ch, m.CUA_HANG, "2001-03", 500000, hoan_den="2001-03-31")
		la("đã trả 500.000 cho đơn 10 triệu, trả hàng 4 triệu: thu 200.000 (F2c), chưa có gì trừ thì mang sang", thu(), [(200000, 0, 200000, 0)])
		frappe.db.set_value(kpi.DT, ten, "so_lieu", json.dumps({"may": dict(_may("2001-03", m.CUA_HANG, 300000), hoan_den="2001-04-09")}))
		la("phiếu tháng 3 đã trừ tờ trả đó rồi thì không thu nữa", thu(), [(0, 0, 0, 0)])


@ca("v1384 Bảng chỉ tiêu: lưu mức và người giữ giữ nguyên phần cấu hình khác, có nhật ký; hai người một vị trí bị chặn")
def _cai_dat():
	a, b = _tk("Kiểm Giữ Một"), _tk("Kiểm Giữ Hai")
	with nen.singles_rieng("Vagabond Settings"):
		frappe.db.set_single_value("Vagabond Settings", kpi.TRUONG_CAU_HINH, json.dumps({"giu_lai": 7}))
		kpi.luu_may(muc=json.dumps({"ch_sp_ct": 30 * TR}), nguoi=json.dumps([{"nguoi": a, "vai": m.CUA_HANG, "tu": "2027-01-01", "den": ""}]))
		cf = json.loads(frappe.db.get_single_value("Vagabond Settings", kpi.TRUONG_CAU_HINH))
		la("phần khác còn nguyên", cf.get("giu_lai"), 7)
		la("người giữ, nhật ký", ([x["nguoi"] for x in cf["may"]["nguoi"]], len(cf["may"]["nhat_ky"])), ([a], 2))
		_chan("hai người một vị trí", lambda: kpi.luu_may(nguoi=json.dumps([{"nguoi": x, "vai": m.SALES, "tu": "2027-01-01", "den": ""}
			for x in (a, b)])), "hai người")


@ca("v1384 phiếu kỳ sau chờ phiếu kỳ trước chốt: còn mở thì không chuyển bước; kỳ trước đổi số thì phải tính lại; không rút ngược; giới thiệu không ghi đè phiếu máy")
def _cho_ky_truoc():
	u = _tk("Kiểm Nối Kỳ")

	def dat(ky, tt_, thuong, dau, dong):
		return _phieu_cu(u, m.SALES, ky, thuong, tt_, dong, dau_van=dau)
	with patch.object(m, "KY_DAU", "2001-02"), patch.object(kpi, "nowdate", lambda: "2001-04-10"), \
			patch.object(lap, "_cf", lambda: {"nguoi": [{"nguoi": u, "vai": m.SALES, "tu": "2001-02-01", "den": ""}]}):
		truoc = dat("2001-02", kpi.TT_KE_TOAN, 6 * TR, [], 0)
		sau = dat("2001-03", kpi.TT_KE_TOAN, 0, [["2001-02", m.SALES, 6 * TR, 0, 0, 0, 0, "2001-02-28"]], 0)
		_chan("kỳ trước còn mở", lambda: kpi.duyet(sau), "chưa duyệt xong")
		frappe.db.set_value(kpi.DT, truoc, {"dong_bang": 1, "trang_thai": kpi.TT_VAO_LUONG})
		kpi.duyet(sau)
		la("kỳ trước chốt thì đi tiếp", frappe.db.get_value(kpi.DT, sau, "trang_thai"), kpi.TT_GIAM_DOC)
		kq = json.loads(frappe.db.get_value(kpi.DT, truoc, "so_lieu"))
		kq["may"]["thuong"] = 0
		frappe.db.set_value(kpi.DT, truoc, "so_lieu", json.dumps(kq))
		_chan("kỳ trước đổi số", lambda: kpi.duyet(sau), "đã đổi")
		frappe.db.set_value(kpi.DT, sau, "dong_bang", 0)
		with patch.object(gt, "_dong_thang", lambda ky=None, *a: ("2001-03", [])), patch.object(gt, "_phieu_thang", lambda ky: []), \
				patch.object(gt, "ke_hoach_kpi", lambda *a: [{"viec": "cap_nhat", "nguoi": u, "so": 9 * TR, "don": [], "phieu": sau}]):
			r = gt.dua_vao_kpi("2001-03")
		la("giới thiệu không ghi đè phiếu máy", (len(r["giu"]), flt(frappe.db.get_value(kpi.DT, sau, gt.O_KPI_HH))), (1, 0.0))
		frappe.db.set_value(kpi.DT, sau, {"dong_bang": 1, "trang_thai": kpi.TT_VAO_LUONG, "thang_luong": "2001-03"})
		frappe.db.set_value(kpi.DT, truoc, "thang_luong", "2001-02")
		_chan("rút kỳ trước khi kỳ sau đã chốt", lambda: kpi.tra_lai(truoc, "Ca kiểm"), "Rút phiếu kỳ đó trước")
