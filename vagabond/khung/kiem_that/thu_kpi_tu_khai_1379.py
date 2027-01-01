"""v1378: phiếu hoa hồng đi trọn chuỗi duyệt trên ERPNext thật rồi cộng vào bảng lương của tháng.

Số trong tệp tính lương phải bằng đúng số đã duyệt, không có đề nghị chi, không ghi sổ. Mã cũ chốt phiếu tự khai
ở 0 đ và lập đề nghị chi. Người, phiếu và kỳ công (tháng 3, 4 năm 2001) là dữ liệu giả của ca.
"""
import io
import uuid
from unittest.mock import patch

import frappe
from frappe.utils import cstr, flt

from vagabond import de_nghi_chi as dc
from vagabond import kpi
from vagabond import luong_ky as lk
from vagabond import ttnb_thuong as tt
from vagabond.khung.kiem_that.nen import _DA_TAO, ca, dung, la
from vagabond.khung.kiem_that.thu_nhan_su_them_712 import _nguoi
from vagabond.khung.kiem_that.thu_ttnb_may_1040 import _chan, _ky


def _tk(ten):
	u = frappe.get_doc({"doctype": "User", "email": "kt1379-%s@example.test" % uuid.uuid4().hex[:8],
		"first_name": ten, "enabled": 1, "send_welcome_email": 0}).insert(ignore_permissions=True)
	_DA_TAO.append((u.doctype, u.name))
	return u.name


def _phieu(u, tien, ky="2001-03", tt_dau=None):
	d = frappe.get_doc({"doctype": kpi.DT, "ky": ky, "tu_ngay": ky + "-01", "den_ngay": ky + "-28",
		"nguoi": u, "ten_nguoi": "Kiểm Tự Khai", "bo": "tu_khai", "tu_khai": 1, "hoa_hong": tien,
		"hoa_hong_tho": tien, "xep_loai": "Tự khai", "he_so": 1, "trang_thai": tt_dau or kpi.TT_KE_TOAN})
	d.flags.ignore_permissions = d.flags.vgb_kpi_buoc = True
	d.insert(ignore_permissions=True)
	_DA_TAO.append((d.doctype, d.name))
	return d.name


def _xem(ma):
	return frappe.db.get_value(kpi.DT, ma, ["trang_thai", "hoa_hong", "dong_bang", "thang_luong", "nhan_vien", "phieu_chi"], as_dict=True)


@ca("v1378 phiếu hoa hồng: duyệt xong giữ đúng tiền và cộng vào bảng lương; không đề nghị chi, không ghi sổ; rút được khi chưa chốt, chốt rồi thì không")
def _tron_chuoi():
	from openpyxl import load_workbook
	_hs, nv, _bp, _ho = _nguoi("KP" + uuid.uuid4().hex[:5], 2)
	tk = [_tk("Kiểm Một"), _tk("Kiểm Hai")]
	for n in nv:
		frappe.db.set_value("Employee", n, "date_of_joining", "2001-01-02")
	so_gl, so_chi = frappe.db.count("GL Entry"), frappe.db.count(dc.DT)
	with _ky(nv), patch.object(kpi, "nowdate", lambda: "2001-03-20"), \
			patch.object(kpi, "_nhan_vien_cua", lambda u: dict(zip(tk, nv)).get(u, "")):
		p1, p2 = _phieu(tk[0], 1234000), _phieu(tk[1], 560000)
		_chan("dựng lại đè phiếu tự khai", lambda: kpi.dung_phieu("2001-03", tk[0], "sales"), "tự khai")
		kpi.tra_lai(p1, "Ca kiểm: trả về bước đầu")
		for buoc in (kpi.TT_KE_TOAN, kpi.TT_GIAM_DOC, kpi.TT_VAO_LUONG):
			kpi.duyet(p1)
			r = _xem(p1)
			la("bước và tiền", (r.trang_thai, flt(r.hoa_hong)), (buoc, 1234000.0))
		la("giám đốc duyệt xong thì chốt, vào lương tháng 3", (r.dong_bang, r.thang_luong, r.nhan_vien, r.phieu_chi), (1, "2001-03", nv[0], None))

		def sua(ma, **o):
			d = frappe.get_doc(kpi.DT, ma)
			d.update(o)
			d.save(ignore_permissions=True)
		_chan("đổi số tiền qua API", lambda: sua(p1, hoa_hong=9000000), "không sửa")
		_chan("đổi tháng lương qua API", lambda: sua(p1, thang_luong="2001-04"), "chỉ đổi bằng nút")
		_chan("đổi ngày cuối kỳ qua API", lambda: sua(p2, den_ngay="2001-04-30"), "không sửa")
		_chan("tự đặt đã duyệt qua API", lambda: sua(p2, trang_thai=kpi.TT_VAO_LUONG), "chỉ đổi bằng nút")

		kpi.tra_lai(p1, "Ca kiểm: rút để duyệt lại")
		r = _xem(p1)
		la("rút lại thì ra khỏi bảng lương", (r.trang_thai, r.dong_bang, r.thang_luong), (kpi.TT_GIAM_DOC, 0, None))
		la("không còn khoản nào của người này", tt.cua_thang("2001-03", nv), [])
		kpi.duyet(p1)

		lk.dat_khoa("2001-03", 1, frappe.session.user)
		_chan("đã chốt thì không rút", lambda: kpi.tra_lai(p1, "Ca kiểm: rút muộn"), "đã chốt")
		kpi.duyet(p2)
		kpi.duyet(p2)
		la("tháng 3 đã chốt thì sang tháng 4", _xem(p2).thang_luong, "2001-04")
		wb = load_workbook(io.BytesIO(lk.lam_tep("2001-03", 1)[0]))
		cot = [c.value for c in wb["Salary"][cstr("BX")] if isinstance(c.value, (int, float)) and c.value]
		la("cột Tiền thưởng của bản đã chốt", [x for x in cot if x in (1234000, 560000)], [1234000])
		la("trang Thưởng", [(h[3].value, h[5].value, h[6].value) for h in wb["Thuong"].iter_rows(min_row=3)],
			[("Hoa hồng kỳ 03/2001", 1234000, p1)])
	la("không lập đề nghị chi, không ghi sổ cái", (frappe.db.count(dc.DT), frappe.db.count("GL Entry")), (so_chi, so_gl))


@ca("v1378 phiếu kỳ cũ hoặc người chưa nối hồ sơ: duyệt xong đứng chờ, bấm Cộng vào lương mới vào; bấm lần hai bị chặn")
def _cho_bam():
	_hs, nv, _bp, _ho = _nguoi("KC" + uuid.uuid4().hex[:5], 1)
	u = _tk("Kiểm Kỳ Cũ")
	with _ky(nv, "2001-04-10"), patch.object(kpi, "nowdate", lambda: "2001-04-10"):
		cu = _phieu(u, 700000, ky="2001-01", tt_dau=kpi.TT_GIAM_DOC)
		dung("nhắc kỳ cũ", "đã trả chưa" in kpi.duyet(cu)["nhac"])
		la("chưa vào lương", (_xem(cu).trang_thai, _xem(cu).thang_luong), (kpi.TT_DUYET, None))
		_chan("chưa nối hồ sơ", lambda: kpi.cong_luong(cu), "chưa nối")
		with patch.object(kpi, "_nhan_vien_cua", lambda x: nv[0]):
			la("vào tháng trước, không lùi xa hơn", kpi.cong_luong(cu)["thang_luong"], "2001-03")
			lech = _phieu(u, 340000, ky="2001-03", tt_dau=kpi.TT_GIAM_DOC)
			frappe.db.set_value(kpi.DT, lech, "den_ngay", "2001-04-30")
			kpi.duyet(lech)
			la("ngày cuối kỳ bị sửa lệch từ trước: vẫn vào đúng tháng của kỳ", _xem(lech).thang_luong, "2001-03")
			la("tháng 4 không có khoản nào", tt.cua_thang("2001-04", nv), [])
		_chan("bấm lần hai", lambda: kpi.cong_luong(cu), "đã giám đốc duyệt")
