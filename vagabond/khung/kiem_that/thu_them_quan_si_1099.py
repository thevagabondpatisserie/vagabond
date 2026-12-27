"""v1099 nút Thêm quán và giấy phép kinh doanh của quán sỉ: ca tích hợp THẬT trên ERPNext (Codex PR 1084).

Hỏi điều bản giả không trả lời được: vai thật của tài khoản (Sales thêm được, Kho bị chặn), hook phiếu đăng ký
trên Frappe thật nhận cờ sales_them mà vẫn chặn bản tạo tay, Sales đọc lại được đăng ký vừa thêm ở màn Khách sỉ
web, tệp giấy phép buộc vào khách và có tên hồ sơ. Dữ liệu giả của riêng ca, số di động giả chưa ai mang.
"""

import base64
import io
import json
import random
import uuid

import frappe

from vagabond import banh_si as bs
from vagabond import tep_dinh_kem
from vagabond.khung.kiem_that import nen
from vagabond.khung.kiem_that.nen import ca, dung, la
from vagabond.khung.kiem_that.thu_banh_si_630 import _khach
from vagabond.khung.kiem_that.thu_brief_thiet_ke_949 import _nguoi
from vagabond.khung.kiem_that.thu_de_xuat_mon_732 import _Doi, _nem


def _so_gia():
	while True:
		so = "0900%06d" % random.randrange(10 ** 6)
		if not frappe.db.exists(bs.DT_DK, {"sdt": so}) and not frappe.db.exists("Customer", {"vgb_si_sdt": so}):
			return so


def _gui(du, ma):
	return bs.them_quan(json.dumps(du, ensure_ascii=False), ma)


@ca("v1099 Thêm quán (bench): Sales thêm và đọc lại được, gửi lại cùng mã ra một bản ghi, sửa rồi gửi lại bị báo, Kho bị chặn, tạo tay không cờ bị chặn")
def _them_quan():
	tag = "".join(random.choice("abcdefghijklmnop") for _ in range(6))
	sales, kho = _nguoi(tag, "sales-1095", ["Sales User"]), _nguoi(tag, "kho-1095", ["Stock User"])
	du = {"ten_quan": "Quán giả %s" % tag, "sdt": _so_gia(), "mst": "", "loai_hinh": "cafe", "luong": "duoi_50"}
	ma = str(uuid.uuid4())
	with _Doi(sales):
		r = _gui(du, ma)
		nen._DA_TAO.append((bs.DT_DK, r["name"]))
		la("đăng ký Chờ duyệt, nhu cầu Sales thêm", [r["trang_thai"], r["nhu_cau"], r["sdt"]], ["Chờ duyệt", bs.NHU_CAU_SALES, du["sdt"]])
		dung("Sales đọc lại ở tab Chờ duyệt", r["name"] in [x["name"] for x in bs.ds_dang_ky("Chờ duyệt")["rows"]])
		la("gửi lại cùng mã ra đúng bản ghi", _gui(du, ma)["name"], r["name"])
		_nem("sửa tên rồi gửi lại cùng mã", lambda: _gui(dict(du, ten_quan="Tên khác %s" % tag), ma), frappe.ValidationError)
		la("số đang chờ duyệt: mã mới mở đăng ký cũ", _gui(du, str(uuid.uuid4())).get("da_co"), 1)
	la("chỉ một đăng ký cho số này", frappe.db.count(bs.DT_DK, {"sdt": du["sdt"]}), 1)
	with _Doi(kho):
		_nem("vai Kho thêm quán", lambda: _gui(dict(du, sdt=_so_gia()), str(uuid.uuid4())), frappe.ValidationError)
	tay = frappe.get_doc({"doctype": bs.DT_DK, "name": "kt1095-" + tag, "ten_quan": "Tạo tay %s" % tag, "sdt": _so_gia(),
		"loai_hinh": "Quán cà phê", "luong_tuan": "Dưới 50 cái", "trang_thai": "Chờ duyệt"})
	_nem("tạo tay không qua cửa", lambda: tay.insert(ignore_permissions=True), frappe.ValidationError)


@ca("v1099 giấy phép kinh doanh (bench): Sales tải, tệp buộc vào khách đúng ô, có tên hồ sơ, ô khách giữ tệp; Kho bị chặn")
def _gpkd():
	from vagabond import ten_ho_so

	tag = "".join(random.choice("abcdefghijklmnop") for _ in range(6))
	sales, kho = _nguoi(tag, "sales-gp", ["Sales User"]), _nguoi(tag, "kho-gp", ["Stock User"])
	kh = _khach("Quán giấy phép %s" % tag, 1)
	# PDF thật một trang trống: Frappe mở PDF ra soát trước khi lưu, ruột giả bị từ chối.
	from pypdf import PdfWriter
	w, bo = PdfWriter(), io.BytesIO()
	w.add_blank_page(72, 72)
	w.add_metadata({"/Title": "giay phep gia %s" % tag})
	w.write(bo)
	nd = base64.b64encode(bo.getvalue()).decode()
	with _Doi(sales):
		url = tep_dinh_kem.nap_tam("GPKD scan (1).pdf", nd, "kt1095")["url"]
		tep = frappe.db.get_value("File", {"file_url": url}, "name")
		r = bs.luu_gpkd(kh.name, json.dumps([url]))
	f = frappe.db.get_value("File", tep, ["attached_to_doctype", "attached_to_name", "attached_to_field"] + ten_ho_so.cot(), as_dict=True)
	try:
		la("tệp buộc vào khách đúng ô", [f.attached_to_doctype, f.attached_to_name, f.attached_to_field], ["Customer", kh.name, bs.O_GPKD])
		if ten_ho_so.cot():
			la("tên hồ sơ", f.get(ten_ho_so.O_TEN), bs.ten_gpkd(kh.name, kh.customer_name, [], "pdf"))
		la("ô khách giữ tệp", [r["url"], frappe.db.get_value("Customer", kh.name, bs.O_GPKD)], [url, url])
		with _Doi(sales):
			dung("màn Giá khách sỉ đọc được", bs.bang_gia(kh.name)["khach"].get("vgb_si_gpkd") == url)
		with _Doi(kho):
			_nem("vai Kho tải giấy phép", lambda: bs.luu_gpkd(kh.name, json.dumps([url])), frappe.ValidationError)
	finally:
		nen.xoa_tep_thu(frappe.get_doc("File", tep))


@ca("v1099 người đặt hàng (bench): Sales lưu hai người, số người thứ hai đăng nhập đúng quán, số chính theo người đầu, quán khác không lấy được số đó, Kho bị chặn")
def _nguoi_dat():
	tag = "".join(random.choice("abcdefghijklmnop") for _ in range(6))
	sales, kho = _nguoi(tag, "sales-nd", ["Sales User"]), _nguoi(tag, "kho-nd", ["Stock User"])
	a, b = _khach("Quán người đặt A %s" % tag, 0), _khach("Quán người đặt B %s" % tag, 0)
	s1, s2 = _so_gia(), _so_gia()
	while s2 == s1:
		s2 = _so_gia()
	ds = [{"ten": "Chị Lan %s" % tag, "chuc_vu": "Kế toán", "sdt": s1}, {"ten": "Anh Minh %s" % tag, "chuc_vu": "", "sdt": s2}]
	with _Doi(sales):
		bs.luu_nguoi_dat(a.name, json.dumps(ds, ensure_ascii=False))
		la("đọc lại người đặt", bs.bang_gia(a.name)["khach"]["nguoi"], [{"sdt": s1, "ten": ds[0]["ten"], "chuc_vu": "Kế toán"}, {"sdt": s2, "ten": ds[1]["ten"], "chuc_vu": ""}])
		_nem("quán B lấy số của Anh Minh", lambda: bs.luu_nguoi_dat(b.name, json.dumps([{"ten": "X", "sdt": s2}])), frappe.ValidationError)
	la("số chính theo người đầu", frappe.db.get_value("Customer", a.name, "vgb_si_sdt"), s1)
	k, ly = bs._khach_cua_sdt(s2)
	la("số người thứ hai đăng nhập đúng quán", [k.name if k else None, ly, (k or {}).get("nguoi_dat", {}).get("ten")], [a.name, "", ds[1]["ten"]])
	with _Doi(kho):
		_nem("vai Kho sửa người đặt", lambda: bs.luu_nguoi_dat(a.name, "[]"), frappe.ValidationError)
