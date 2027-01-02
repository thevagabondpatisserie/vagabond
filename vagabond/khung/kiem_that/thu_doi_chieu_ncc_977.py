"""Ca bench v977: đối chiếu công nợ với nhà cung cấp trên ERPNext thật.

Chỉ dùng nhà cung cấp, hoá đơn, phiếu chi, bút toán do ca tạo. Thư và Zalo bị thay bằng bản ghi lại, không
gửi ra ngoài. Mọi con số so thẳng với tổng sổ cái của đúng nhà cung cấp đó.
"""
import datetime
import json
import re
from contextlib import contextmanager
from unittest.mock import patch

import frappe
from frappe.utils import getdate, nowdate

from vagabond import cong_ncc as cn
from vagabond import cong_no_ncc
from vagabond import doi_chieu_ncc as dc
from vagabond import doi_chieu_ncc_thuan as t
from vagabond import kenh_zalo
from vagabond import xac_minh_ncc as xm
from vagabond.khung.kiem_that import nen
from vagabond.khung.kiem_that import thu_phan_bo_app as pb
from vagabond.khung.kiem_that.nen import ca, dung, la
from vagabond.khung.kiem_that.thu_cong_no_ncc import _tk_tam
from vagabond.khung.kiem_that.thu_doi_soat_vendor_579 import _pdf_hop_le
from vagabond.khung.kiem_that.thu_ho_so_tt_v445 import _hoa_don_mua


def _goi(ham, **kw):
	"""Gọi hàm khách không qua bộ đếm lượt: trong ca không có địa chỉ mạng của người gọi."""
	return getattr(ham, "__wrapped__", ham)(**kw)


def _ncc(ten):
	d = frappe.get_doc({"doctype": "Supplier", "supplier_name": "KT977 %s %s" % (ten, frappe.generate_hash(length=6)),
		"supplier_group": frappe.db.get_value("Supplier Group", {"is_group": 0}, "name")}).insert(ignore_permissions=True)
	nen._DA_TAO.append((d.doctype, d.name))
	return d.name


def _nguoi(*vai):
	u = frappe.get_doc({"doctype": "User", "email": "kiem977-%s@example.test" % frappe.generate_hash(length=8), "first_name": "Kiểm 977",
		"enabled": 1, "send_welcome_email": 0, "roles": [{"role": v} for v in vai]}).insert(ignore_permissions=True)
	nen._DA_TAO.append((u.doctype, u.name))
	return u.name


def _nho(ncc):
	"""Ghi lại bản ghi app vừa tạo, để nền dọn bộ đệm."""
	for dt in (dc.DT, dc.DT_CONG):
		for n in frappe.get_all(dt, filters={"ncc": ncc}, pluck="name"):
			nen._DA_TAO.append((dt, n))


def _so_cai(ncc, cty):
	return float(frappe.db.sql("select ifnull(sum(credit-debit),0) from `tabGL Entry` where party_type='Supplier' and party=%s and company=%s and is_cancelled=0", (ncc, cty))[0][0])


VAO = "vao-977@ncc.invalid"


def _phien(link):
	"""(mã phiên, kỳ) của link vừa cấp. Link không mở được số liệu (v1060) nên ca thử việc SAU đăng nhập mở phiên thẳng;
	đăng nhập và quyền của từng email có ca riêng, chạy đúng đường thật."""
	ten, bb = link.split("#")[1].split(".")
	return cn.mo_phien(frappe.db.get_value(dc.DT_CONG, ten, ["name", "lan_link"], as_dict=True), VAO), bb


@contextmanager
def _ngoai(sau_ky=False):
	"""Trang supplier coi như đã chạy; thư và Zalo chỉ ghi lại. sau_ky: hôm nay là 03/01 năm sau."""
	thu, tin = [], []
	hn = getdate(nowdate())
	sau = str(datetime.date(hn.year + 1, 1, 3))
	goc = cn._duoc_vao
	vo = [patch.object(cn, "_duoc_vao", lambda e, c: e == VAO or goc(e, c)), patch.object(dc, "trang_da_mo", lambda: True), patch.object(frappe, "sendmail", lambda **k: thu.append(k)), patch.object(kenh_zalo, "bao", lambda *a, **k: tin.append((a, k)))]
	if sau_ky:
		vo += [patch.object(dc, "nowdate", lambda: sau), patch.object(cn, "nowdate", lambda: sau)]
	for v in vo:
		v.start()
	try:
		yield thu, tin
	finally:
		for v in reversed(vo):
			v.stop()


def _nhan_ma(ncc, cty, email="ma-977@ncc.invalid", sdt=""):
	"""Người nhận mã đã duyệt, đặt thẳng: đường đề nghị và duyệt có ca riêng."""
	xm._ghi(dc.cong(ncc, cty).name, xm_email=email, xm_sdt=sdt)


def _xin(ma, bb, dau, kenh="email"):
	"""(trả lời, mã 6 số máy định gửi). Mã chỉ bắt được ở đây vì trang không bao giờ nhận."""
	ra = []
	with patch.object(xm, "_gui", lambda c, k, noi, m: ra.append((k, noi, m)) or True):
		k = _goi(cn.gui_ma, ma=ma, bb=bb, dau=dau, kenh=kenh)
	dung("mã không có trong câu trả lời", not ra or ra[0][2] not in json.dumps(k))
	return k, ra[0] if ra else None


def _xn(ma, bb, dau, ten="Trần Mẫu", **kw):
	_k, x = _xin(ma, bb, dau)
	return _goi(cn.xac_nhan, ma=ma, bb=bb, dau=dau, ten_nguoi=ten, kenh="email", ma_so=x[2], **kw)


def _bi_chan(nhan, ham, *a, **kw):
	try:
		ham(*a, **kw)
		dung(nhan, False)
	except (frappe.PermissionError, frappe.ValidationError):
		dung(nhan, True)


@ca("v977 biên bản khớp sổ cái: hoá đơn, phiếu chi, hoá đơn trả hàng, tiền trả trước khi lên hệ thống; danh sách và chi tiết cùng số, không sinh bút toán")
def _so_khop():
	from erpnext.controllers.sales_and_purchase_return import make_return_doc
	ncc = _ncc("Bơ Sữa Mẫu")
	with patch.object(pb, "_hoa_don_mua", lambda tien: _hoa_don_mua(tien, ncc)):
		hd, pe, _g = pb._coc()
	cty, nam = hd.company, str(getdate(nowdate()).year)
	tra = make_return_doc("Purchase Invoice", hd.name)
	tra.items[0].rate = 500000
	tra.bill_no = "KT977-TRA"
	tra.insert(ignore_permissions=True)
	nen._DA_TAO.append((tra.doctype, tra.name))
	tra.submit()
	hd2 = _hoa_don_mua(2000000, ncc)
	_tk_tam(cty)
	k = cong_no_ncc.lap_truoc_erp(hd2.name, 400000, "2026-04-10", "[]", "", "TE-977-" + frappe.generate_hash(length=8))
	nen._DA_TAO.append(("Journal Entry", k["je"]))
	dung("bút toán trả trước đã ghi sổ", k["da_ghi_so"])
	tu, den, _ten = t.doc_ky(nam, nowdate())
	truoc = frappe.db.count("GL Entry")
	khoi = dc.doc_so(cty, tu, den, ncc)[ncc]
	la("một đồng tiền", len(khoi), 1)
	x = khoi[0]
	thue = float(hd.grand_total) + float(tra.grand_total) + float(hd2.grand_total)
	la("đầu kỳ", x["dau"], 0.0)
	la("phát sinh = các hoá đơn trừ hàng trả", x["phat_sinh"], thue)
	la("đã thanh toán = phiếu chi + trả trước", x["thanh_toan"], 3400000.0)
	la("không có dòng điều chỉnh", x["dieu_chinh"], 0.0)
	la("còn lại đúng số dư sổ cái", x["cuoi"], _so_cai(ncc, cty))
	la("loại của từng chứng từ", {d["ma"]: d["loai"] for d in x["dong"]},
		{hd.name: "Hoá đơn", hd2.name: "Hoá đơn", tra.name: "Hàng trả lại", pe.name: "Thanh toán", k["je"]: "Thanh toán trước khi lên hệ thống"})
	la("số hoá đơn của nhà cung cấp", next(d["so_hd"] for d in x["dong"] if d["ma"] == hd.name), hd.bill_no)
	la("ngày đã trả thật", next(d["ngay_goc"] for d in x["dong"] if d["ma"] == k["je"]), "2026-04-10")
	mai = getdate(nowdate()) + datetime.timedelta(days=1)
	sau = dc.doc_so(cty, mai, mai, ncc)[ncc][0]
	la("kỳ sau: toàn bộ thành số đầu kỳ", (sau["dau"], sau["cuoi"], sau["dong"]), (x["cuoi"], x["cuoi"], []))
	dong = [r for r in dc.danh_sach(cong_ty=cty, ky=nam, tu_khoa=ncc)["dong"] if r["ncc"] == ncc]
	la("danh sách cùng số với chi tiết", (len(dong), dong[0]["tong"], dong[0]["chip"]), (1, t.tong(khoi), "chua_gui"))
	ct = dc.chi_tiet(cong_ty=cty, ky=nam, ncc=ncc)
	la("chi tiết cùng dấu số", t.dau_so(ct["khoi"]), t.dau_so(khoi))
	la("không sinh bút toán nào", frappe.db.count("GL Entry"), truoc)
	tra.reload()
	tra.cancel()
	la("huỷ chứng từ thì số tự đổi theo sổ", dc.doc_so(cty, tu, den, ncc)[ncc][0]["cuoi"], _so_cai(ncc, cty))


@ca("v977 gửi thư, nhà cung cấp mở link, chưa hết kỳ không xác nhận được, sổ đổi thì không nhận, xác nhận xong sổ đổi thì báo Số đã đổi")
def _xac_nhan():
	ncc = _ncc("Bột Mẫu")
	hd = _hoa_don_mua(5000000, ncc)
	cty, nam = hd.company, str(getdate(nowdate()).year)
	with _ngoai() as (thu, _tin):
		_bi_chan("thiếu email thì không gửi", dc.gui, cong_ty=cty, ky=nam, ncc=ncc, email="")
		r = dc.gui(cong_ty=cty, ky=nam, ncc=ncc, email="ke-toan@example.test", lan=0)
		_nho(ncc)
		la("đúng một thư, đúng người nhận", [x["recipients"] for x in thu], [["ke-toan@example.test"]])
		dung("thư có số và link riêng", t.tien(hd.grand_total) in thu[0]["message"] and r["link"] in thu[0]["message"])
		la("bấm lại khi màn cũ: không gửi thư thứ hai", (dc.gui(cong_ty=cty, ky=nam, ncc=ncc, email="ke-toan@example.test", lan=0).get("da_gui_roi"), len(thu)), (1, 1))
		ma, bb = _phien(r["link"])
		k = _goi(cn.du_lieu, ma=ma)
		la("trang mở đúng kỳ, đúng số", (k["ok"], k["bb"]["ma"], k["bb"]["khoi"][0]["cuoi"]), (1, bb, _so_cai(ncc, cty)))
		la("chưa hết kỳ thì không xác nhận được", _goi(cn.xac_nhan, ma=ma, bb=bb, dau=k["bb"]["dau"], ten_nguoi="Trần Mẫu")["ly_do"], "chua_het_ky")
	with _ngoai(sau_ky=True) as (_thu, tin):
		cu = k["bb"]["dau"]
		hd2 = _hoa_don_mua(1000000, ncc)
		so = _goi(cn.xac_nhan, ma=ma, bb=bb, dau=cu, ten_nguoi="Trần Mẫu")
		la("sổ vừa đổi: không nhận, trả số mới", (so["ly_do"], so["bb"]["khoi"][0]["cuoi"], len(tin)), ("so_doi", _so_cai(ncc, cty), 0))
		la("thiếu dấu số cũng không nhận", _goi(cn.xac_nhan, ma=ma, bb=bb, dau="", ten_nguoi="Trần Mẫu")["ly_do"], "so_doi")
		la("thiếu họ tên", _goi(cn.xac_nhan, ma=ma, bb=bb, dau=so["bb"]["dau"], ten_nguoi=" ")["ly_do"], "thieu_ten")
		la("chưa duyệt nơi nhận mã thì không xác nhận được", _goi(cn.xac_nhan, ma=ma, bb=bb, dau=so["bb"]["dau"], ten_nguoi="Trần Mẫu", kenh="email", ma_so="123456")["ly_do"], "chua_lien_he")
		_nhan_ma(ncc, cty)
		ok = _xn(ma, bb, so["bb"]["dau"], chuc_vu="Kế toán công nợ")
		la("xác nhận xong", (ok["ok"], ok["bb"]["tt"], ok["bb"]["ten_nguoi"]), (1, t.XONG, "Trần Mẫu"))
		la("Thu mua nhận đúng một tin", [x[1]["ma_tin"] for x in tin], ["tm_ncc_doi_chieu"])
		_goi(cn.xac_nhan, ma=ma, bb=bb, dau=so["bb"]["dau"], ten_nguoi="Trần Mẫu")
		la("bấm lại không báo lần nữa", len(tin), 1)
		la("đã xác nhận thì không báo lệch được", _goi(cn.bao_lech, ma=ma, bb=bb, ten_nguoi="Trần Mẫu", so_ncc="1")["ly_do"], "da_xac_nhan")
		_bi_chan("đã xác nhận đúng số thì không gửi lại", dc.gui, cong_ty=cty, ky=nam, ncc=ncc, email="ke-toan@example.test")
		hd2.reload()
		hd2.cancel()
		dong = next(x for x in dc.danh_sach(cong_ty=cty, ky=nam, tu_khoa=ncc)["dong"] if x["ncc"] == ncc)
		la("sổ đổi sau khi xác nhận", dong["chip"], "doi")
		la("bản lúc xác nhận giữ nguyên trên trang", _goi(cn.du_lieu, ma=ma, bb=bb)["bb"]["khoi"][0]["cuoi"], so["bb"]["khoi"][0]["cuoi"])
		dc.gui(cong_ty=cty, ky=nam, ncc=ncc, email="ke-toan@example.test")
		la("gửi lại thì chờ xác nhận số mới", _goi(cn.du_lieu, ma=ma, bb=bb)["bb"]["khoi"][0]["cuoi"], _so_cai(ncc, cty))


@ca("v977 báo lệch, gửi tệp, trả lời: chưa trả lời thì không gửi lại được; tệp sai loại và tệp thứ 11 bị từ chối; biên bản PDF dựng được")
def _bao_lech():
	ncc = _ncc("Trứng Mẫu")
	hd = _hoa_don_mua(3000000, ncc)
	cty, nam = hd.company, str(getdate(nowdate()).year)
	with _ngoai() as (_thu, tin):
		r = dc.chep_link(cong_ty=cty, ky=nam, ncc=ncc)
		_nho(ncc)
		la("chép link không gửi thư", len(_thu), 0)
		ma, bb = _phien(r["link"])
		la("số gõ sai", _goi(cn.bao_lech, ma=ma, bb=bb, ten_nguoi="Lê Mẫu", so_ncc="ba triệu")["ly_do"], "so_sai")
		la("không nói lệch gì", _goi(cn.bao_lech, ma=ma, bb=bb, ten_nguoi="Lê Mẫu")["ly_do"], "thieu_lech")
		k = _goi(cn.bao_lech, ma=ma, bb=bb, ten_nguoi="Lê Mẫu", so_ncc="0", ghi_chu="<b>Đã thu đủ</b>")
		la("số 0 là số hợp lệ", (k["ok"], k["bb"]["tt"], k["bb"]["so_ncc"]), (1, t.LECH, "0"))
		dong = next(x for x in dc.danh_sach(cong_ty=cty, ky=nam, tu_khoa=ncc)["dong"] if x["ncc"] == ncc)
		la("danh sách hiện Có lệch", dong["chip"], "lech")
		c = cn._cong(ma)
		la("tệp giả PDF bị từ chối", cn._nhan_tep(c, bb, b"<html>", "bang-ke.pdf")["ly_do"], "tep_sai")
		la("PDF hỏng: có câu báo, không vỡ trang", cn._nhan_tep(c, bb, b"%PDF-1.4 hong", "a.pdf"), {"ok": 0, "ly_do": "tep_sai", "cau": cn.CAU_PDF})
		la("PDF hỏng không để lại tệp", frappe.db.count("File", {"attached_to_name": bb}), 0)
		truoc = frappe.db.get_value(dc.DT, bb, "ghi_chu")
		with patch.object(cn, "_tep_gui", lambda: (b"%PDF-1.4 hong", "bien-ban.pdf")):
			la("báo lệch kèm PDF hỏng: không nhận", _goi(cn.bao_lech, ma=ma, bb=bb, ten_nguoi="Lê Mẫu", ghi_chu="Lời báo mới")["ly_do"], "tep_sai")
		la("PDF hỏng thì lời báo cũng chưa ghi", (frappe.db.get_value(dc.DT, bb, "ghi_chu"), frappe.db.count("File", {"attached_to_name": bb})), (truoc, 0))
		with patch.object(cn, "_tep_gui", lambda: (_pdf_hop_le("977-kem"), "biên bản.pdf")):
			k = _goi(cn.bao_lech, ma=ma, bb=bb, ten_nguoi="Lê Mẫu")
		la("chỉ kèm biên bản cũng báo được", (k["ok"], k["bb"]["tt"], [f["ten"] for f in k["bb"]["tep"]]), (1, t.LECH, ["biên bản.pdf"]))
		dung("tin báo lệch có tên tệp, không gửi thêm tin tệp riêng", len(tin) == 2 and "biên bản.pdf" in str(tin[-1]))
		for i in range(1, t.SO_TEP):
			kq = cn._nhan_tep(c, bb, _pdf_hop_le("977-%d" % i), "bảng kê ../%d.exe" % i)
			la("tệp %d nhận" % i, kq["ok"], 1)
		la("tệp thứ 11", cn._nhan_tep(c, bb, _pdf_hop_le("977-x"), "a.pdf")["ly_do"], "du_tep")
		tep = json.loads(frappe.db.get_value(dc.DT, bb, "tep"))
		for f in tep:
			nen._DA_TAO.append(("File", f["ma"]))
		la("tệp để riêng tư", frappe.db.get_value("File", tep[0]["ma"], "is_private"), 1)
		dung("trang ngoài không lộ mã tệp", all(set(f) == {"ten", "luc"} for f in _goi(cn.du_lieu, ma=ma, bb=bb)["bb"]["tep"]))
		la("hai tin lệch và chín tin tệp", len(tin), 11)
		_bi_chan("đang lệch mà chưa trả lời thì không gửi", dc.gui, cong_ty=cty, ky=nam, ncc=ncc, email="a@example.test")
		dc.gui(cong_ty=cty, ky=nam, ncc=ncc, email="a@example.test", phan_hoi="Đã bổ sung hoá đơn")
		la("nhà cung cấp thấy câu trả lời", _goi(cn.du_lieu, ma=ma, bb=bb)["bb"]["phan_hoi"], "Đã bổ sung hoá đơn")
		kq = _goi(cn.tai_bien_ban, ma=ma, bb=bb)
		dung("biên bản PDF", kq["ok"] and kq["tep"].startswith("JVBER"))


@ca("v977 cổng chặn: link sai, link đã đổi, nhà cung cấp khác, khách, nhân viên không phải Thu mua, sửa tay trên Desk đều không qua; trang chưa chạy thì không gửi")
def _cong_chan():
	a, b = _ncc("Kem Mẫu A"), _ncc("Kem Mẫu B")
	hd = _hoa_don_mua(1000000, a)
	_hoa_don_mua(2000000, b)
	cty, nam = hd.company, str(getdate(nowdate()).year)
	with patch.object(dc, "trang_da_mo", lambda: False):
		_bi_chan("trang chưa chạy thì không gửi", dc.gui, cong_ty=cty, ky=nam, ncc=a, email="a@example.test")
	with _ngoai() as (thu, _tin):
		la_a = _phien(dc.gui(cong_ty=cty, ky=nam, ncc=a, email="a@example.test")["link"])
		la_b = _phien(dc.gui(cong_ty=cty, ky=nam, ncc=b, email="aa@example.test")["link"])
		_nho(a)
		_nho(b)
		truoc = frappe.session.user
		thuong, mua = _nguoi("Employee"), _nguoi("Purchase User")
		try:
			frappe.set_user("Guest")
			k = _goi(cn.du_lieu, ma=la_a[0], bb=la_b[1])
			la("link của A không mở được biên bản của B", (k["bb"]["ma"], [x["ma"] for x in k["ds"]]), (la_a[1], [la_a[1]]))
			for ten, ham, kw in (("xác nhận", cn.xac_nhan, {"dau": "x", "ten_nguoi": "Kẻ lạ"}), ("báo lệch", cn.bao_lech, {"ten_nguoi": "Kẻ lạ", "so_ncc": "1"}), ("xin mã", cn.gui_ma, {"dau": "x", "kenh": "email"}), ("báo không phải họ", cn.khong_phai_toi, {}), ("tải biên bản", cn.tai_bien_ban, {})):
				la("%s chéo nhà cung cấp" % ten, _goi(ham, ma=la_a[0], bb=la_b[1], **kw), cn.KHONG_THAY)
				la("%s bằng mã sai" % ten, _goi(ham, ma=la_a[0][:-1] + ("0" if la_a[0][-1] != "0" else "1"), bb=la_a[1], **kw), cn.LINK_SAI)
			la("gửi tệp chéo nhà cung cấp", cn._nhan_tep(cn._cong(la_a[0]), la_b[1], b"%PDF-1", "a.pdf"), cn.KHONG_THAY)
			for v in (None, "", la_a[0].split("-")[0], "x' or 1=1"):
				la("mã %r" % v, _goi(cn.du_lieu, ma=v), cn.LINK_SAI)
			_bi_chan("khách không xem danh sách", dc.danh_sach, cong_ty=cty, ky=nam)
			_bi_chan("khách không gửi", dc.gui, cong_ty=cty, ky=nam, ncc=a, email="x@example.test")
			frappe.set_user(thuong)
			for ham, kw in ((dc.danh_sach, {}), (dc.chi_tiet, {"ncc": a}), (dc.chep_link, {"ncc": a}), (dc.gui_loat, {}), (dc.tai_bien_ban, {"ncc": a})):
				_bi_chan("nhân viên thường: %s" % ham.__name__, ham, cong_ty=cty, ky=nam, **kw)
			_bi_chan("nhân viên thường không đổi link", dc.doi_link, cong_ty=cty, ncc=a)
			frappe.set_user(mua)
			la("Thu mua xem được", dc.chi_tiet(cong_ty=cty, ky=nam, ncc=a)["chip"], "cho")
			dc.doi_link(cong_ty=cty, ncc=a)
			han_che = _nguoi("Purchase User")
			frappe.set_user(truoc)
			up = frappe.get_doc({"doctype": "User Permission", "user": han_che, "allow": "Supplier", "for_value": a, "apply_to_all_doctypes": 1}).insert(ignore_permissions=True)
			nen._DA_TAO.append((up.doctype, up.name))
			frappe.set_user(han_che)
			la("chỉ được xem A: danh sách chỉ có A", {r["ncc"] for r in dc.danh_sach(cong_ty=cty, ky=nam)["dong"]}, {a})
			la("chỉ được xem A: mở A được", dc.chi_tiet(cong_ty=cty, ky=nam, ncc=a)["ncc"], a)
			for ten, ham, kw in (("mở", dc.chi_tiet, {"cong_ty": cty, "ky": nam, "ncc": b}), ("mở từ tin", dc.chi_tiet, {"ma": la_b[1]}), ("cấp link", dc.chep_link, {"cong_ty": cty, "ky": nam, "ncc": b}),
				("gửi", dc.gui, {"cong_ty": cty, "ky": nam, "ncc": b, "email": "x@example.test"}), ("tải biên bản", dc.tai_bien_ban, {"cong_ty": cty, "ky": nam, "ncc": b}), ("đổi link", dc.doi_link, {"cong_ty": cty, "ncc": b}), ("tải tệp", dc.tai_tep, {"ma": la_b[1], "tep": "x"})):
				_bi_chan("chỉ được xem A: %s B bị chặn" % ten, ham, **kw)
		finally:
			frappe.set_user(truoc)
		la("đổi link thì link cũ chết", _goi(cn.du_lieu, ma=la_a[0]), cn.LINK_SAI)
		moi = _phien(dc.chep_link(cong_ty=cty, ky=nam, ncc=a)["link"])[0]
		la("link mới mở được", _goi(cn.du_lieu, ma=moi)["ok"], 1)
		la("email gõ tay lúc gửi thư không mở được cổng, vì gõ nhầm là lộ", cn.cac_cong_cua("a@example.test"), [])
		thu.clear()
		la("email lạ không nhận mã", (cn.phat_ma_vao("la@example.test"), len(thu)), (0, 0))
		doc = frappe.get_doc(dc.DT, la_a[1])
		doc.trang_thai = t.XONG
		_bi_chan("sửa tay trên Desk", doc.save, ignore_permissions=True)
		_bi_chan("tạo tay link", frappe.get_doc({"doctype": dc.DT_CONG, "khoa": "tay-977", "ncc": b, "cong_ty": cty, "lan_link": 0}).insert, ignore_permissions=True)


@ca("v977 gửi cả loạt: chỉ gửi nhà chưa gửi, thiếu email thì nêu tên, một nhà hỏng không chặn nhà khác")
def _gui_loat():
	a, b = sorted((_ncc("Loạt Mẫu A"), _ncc("Loạt Mẫu B")))
	hd = _hoa_don_mua(1000000, a)
	_hoa_don_mua(1000000, b)
	cty, nam = hd.company, str(getdate(nowdate()).year)
	goc = dc._tat_ca
	cua_ca = lambda co, ky, x: [r for r in goc(co, ky, x) if r["ncc"] in (a, b)]
	with _ngoai() as (thu, _tin), patch.object(dc, "_tat_ca", cua_ca), patch.object(dc, "_email_mac_dinh", lambda n, luu="": "a@example.test" if n == a else ""):
		k = dc.gui_loat(cong_ty=cty, ky=nam)
		_nho(a)
		la("gửi một, thiếu email một", (k["da_gui"], len(k["thieu"]), k["loi"], k["con"], len(thu)), (1, 1, [], 0, 1))
		la("bấm lại không gửi trùng", (dc.gui_loat(cong_ty=cty, ky=nam)["da_gui"], len(thu)), (0, 1))


@ca("v977 nhà cung cấp chỉ dùng Zalo: trả lời lệch và gửi lại số mới bằng link; chứng từ bị huỷ hết thì vẫn gửi lại và xác nhận được số 0")
def _gui_lai_qua_zalo():
	ncc = _ncc("Hoa Mẫu")
	hd = _hoa_don_mua(4000000, ncc)
	cty, nam = hd.company, str(getdate(nowdate()).year)
	kw = {"cong_ty": cty, "ky": nam, "ncc": ncc}
	with _ngoai(sau_ky=True) as (thu, _tin):
		ma, bb = _phien(dc.chep_link(**kw)["link"])
		_nho(ncc)
		_nhan_ma(ncc, cty)
		_goi(cn.bao_lech, ma=ma, bb=bb, ten_nguoi="Lê Mẫu", so_ncc="0")
		dc.chep_link(**kw)
		la("chép lại link không đổi trạng thái", frappe.db.get_value(dc.DT, bb, "trang_thai"), t.LECH)
		_bi_chan("gửi lại mà chưa trả lời", dc.chep_link, moi=1, **kw)
		dc.chep_link(moi=1, phan_hoi="Xin xem lại", lan=1, **kw)
		k = _goi(cn.du_lieu, ma=ma, bb=bb)["bb"]
		la("trả lời qua Zalo", (k["tt"], k["phan_hoi"]), (t.GUI, "Xin xem lại"))
		_xn(ma, bb, k["dau"])
		_bi_chan("đã xác nhận đúng số thì không gửi lại qua link", dc.chep_link, moi=1, **kw)
		hd.reload()
		hd.cancel()
		la("sổ về 0 sau khi xác nhận", dc.chi_tiet(**kw)["chip"], "doi")
		dc.chep_link(**kw)
		la("chép link thường vẫn giữ lời xác nhận cũ", frappe.db.get_value(dc.DT, bb, "trang_thai"), t.XONG)
		dc.chep_link(moi=1, **kw)
		k = _goi(cn.du_lieu, ma=ma, bb=bb)["bb"]
		la("trang hiện số mới là 0", (k["tt"], k["khoi"]), (t.GUI, []))
		la("xác nhận số 0", _xn(ma, bb, k["dau"])["ok"], 1)
		la("thành đã xác nhận, không còn Số đã đổi", dc.chi_tiet(**kw)["chip"], "xong")
		la("không gửi thư nào", len(thu), 0)
		moi = _ncc("Chưa Có Gì")
		_bi_chan("nhà cung cấp chưa từng phát sinh", dc.chep_link, cong_ty=cty, ky=nam, ncc=moi)


@ca("v977 một nhà cung cấp bán cho hai công ty: link của công ty A không thấy, không đụng được biên bản công ty B; đổi link A không giết link B")
def _hai_cong_ty():
	ncc = _ncc("Hai Công Ty Mẫu")
	hd = _hoa_don_mua(1000000, ncc)
	cty, nam = hd.company, str(getdate(nowdate()).year)
	ma_b = "KT977 " + frappe.generate_hash(length=6)
	# Chỉ dòng công ty, không dựng hệ thống tài khoản: ca này thử phạm vi link, không ghi sổ ở công ty B.
	b = frappe.get_doc({"doctype": "Company", "name": ma_b, "company_name": ma_b, "abbr": ma_b[-6:], "default_currency": "VND", "country": "Vietnam"})
	b.db_insert()
	nen._DA_TAO.append(("Company", ma_b))
	tu, den, _ten = t.doc_ky(nam, nowdate())
	with _ngoai(sau_ky=True) as (thu, _tin):
		cb = dc.cong(ncc, ma_b)
		bb_b = dc.luu(frappe.get_doc({"doctype": dc.DT, "khoa": "KT977-" + ma_b, "ncc": ncc, "cong_ty": ma_b, "ky": nam, "tu_ngay": tu, "den_ngay": den, "trang_thai": t.GUI, "so_lan_gui": 1}), True)
		link_b = cn.mo_phien(cb, VAO)
		truoc, mua = frappe.session.user, _nguoi("Purchase User")
		up = frappe.get_doc({"doctype": "User Permission", "user": mua, "allow": "Company", "for_value": cty, "apply_to_all_doctypes": 1}).insert(ignore_permissions=True)
		nen._DA_TAO.append((up.doctype, up.name))
		try:
			frappe.set_user(mua)
			ma, bb_a = _phien(dc.gui(cong_ty=cty, ky=nam, ncc=ncc, email="hai@example.test")["link"])
			_bi_chan("không được cấp link công ty B", dc.chep_link, cong_ty=ma_b, ky=nam, ncc=ncc)
			_bi_chan("không đổi được link công ty B", dc.doi_link, cong_ty=ma_b, ncc=ncc)
			frappe.set_user("Guest")
			k = _goi(cn.du_lieu, ma=ma, bb=bb_b.name)
			la("link A chỉ thấy biên bản A", (k["bb"]["ma"], [x["ma"] for x in k["ds"]]), (bb_a, [bb_a]))
			for ten, ham, kw in (("xác nhận", cn.xac_nhan, {"dau": t.dau_so([]), "ten_nguoi": "Kẻ lạ"}), ("báo lệch", cn.bao_lech, {"ten_nguoi": "Kẻ lạ", "so_ncc": "1"}), ("xin mã", cn.gui_ma, {"dau": "x", "kenh": "email"}), ("báo không phải họ", cn.khong_phai_toi, {}), ("tải biên bản", cn.tai_bien_ban, {})):
				la("link A %s B" % ten, _goi(ham, ma=ma, bb=bb_b.name, **kw), cn.KHONG_THAY)
			la("link A gửi tệp cho B", cn._nhan_tep(cn._cong(ma), bb_b.name, _pdf_hop_le("977-ab"), "a.pdf"), cn.KHONG_THAY)
			la("link B mở đúng B", _goi(cn.du_lieu, ma=link_b)["bb"]["ma"], bb_b.name)
			frappe.set_user(mua)
			dc.doi_link(cong_ty=cty, ncc=ncc)
			frappe.set_user("Guest")
			la("đổi link A: A chết, B còn", (_goi(cn.du_lieu, ma=ma), _goi(cn.du_lieu, ma=link_b)["ok"]), (cn.LINK_SAI, 1))
		finally:
			frappe.set_user(truoc)
			_nho(ncc)
		la("đăng nhập: email gõ tay lúc gửi không vào được công ty nào", cn.cac_cong_cua("hai@example.test"), [])


@ca("v977 chỉ người giữ email, Zalo đã duyệt mới xác nhận được: có link mà không có mã, mã sai, mã của số cũ, mã đã dùng, mã gửi nơi đã đổi đều không qua")
def _dung_nguoi():
	ncc = _ncc("Xác Minh Mẫu")
	hd = _hoa_don_mua(2000000, ncc)
	cty, nam = hd.company, str(getdate(nowdate()).year)
	kw = {"cong_ty": cty, "ky": nam, "ncc": ncc}
	with _ngoai(sau_ky=True) as (thu, tin):
		ma, bb = _phien(dc.chep_link(**kw)["link"])
		_nho(ncc)
		dau = _goi(cn.du_lieu, ma=ma)["bb"]["dau"]
		tra = lambda so, kenh="email", d=None: _goi(cn.xac_nhan, ma=ma, bb=bb, dau=d or dau, ten_nguoi="Trần Mẫu", kenh=kenh, ma_so=so).get("ly_do", "")
		chua = lambda: frappe.db.get_value(dc.DT, bb, "trang_thai")
		la("chưa duyệt nơi nhận thì không gửi mã", _xin(ma, bb, dau), ({"ok": 0, "ly_do": "chua_lien_he"}, None))
		_nhan_ma(ncc, cty, email="", sdt="900000977")
		la("chỉ có Zalo: không mở kênh nào", (_goi(cn.du_lieu, ma=ma)["kenh"], _xin(ma, bb, dau, "zalo")[1]), ([], None))
		_nhan_ma(ncc, cty, sdt="900000977")
		la("trang chỉ thấy nơi nhận đã che", _goi(cn.du_lieu, ma=ma)["kenh"], [{"k": "email", "noi": "ma***@ncc.invalid"}, {"k": "zalo", "noi": "090 *** 977"}])
		la("có link mà chưa xin mã", [tra(x) for x in (None, "", "000000")], ["ma_sai", "ma_sai", "ma_het_han"])
		k, x = _xin(ma, bb, dau)
		la("mã tới đúng email đã duyệt", (k["ok"], x[:2]), (1, ("email", "ma-977@ncc.invalid")))
		sai = "%06d" % ((int(x[2]) + 1) % 1000000)
		la("mã sai; mã đúng nhưng khai kênh khác", (tra(sai), tra(x[2], "zalo"), tra(x[2], "la"), chua()), ("ma_sai", "ma_sai", "chua_lien_he", t.GUI))
		for _i in range(3):
			tra(sai)
		la("sai năm lần thì mã đúng cũng hết dùng", (tra(x[2]), chua()), ("ma_sai_nhieu", t.GUI))
		_k, x = _xin(ma, bb, dau)
		_hoa_don_mua(1000000, ncc)
		moi = _goi(cn.du_lieu, ma=ma)["bb"]["dau"]
		la("sổ đổi thì mã của số cũ không dùng cho số mới", (tra(x[2]), tra(x[2], d=moi), chua()), ("so_doi", "ma_sai", t.GUI))
		_k, x = _xin(ma, bb, moi)
		_nhan_ma(ncc, cty, email="khac-977@ncc.invalid", sdt="900000977")
		la("đổi nơi nhận thì mã gửi nơi cũ chết", (tra(x[2], d=moi), chua()), ("ma_sai", t.GUI))
		_k, x = _xin(ma, bb, moi, "zalo")
		hang = []
		frappe.flags.vagabond_kiem_that = False
		try:
			with patch.object(frappe, "enqueue", lambda ham=None, *a, **k: hang.append((ham, k))):
				la("mã đúng thì xác nhận", (tra(x[2], "zalo", moi), chua()), ("", t.XONG))
		finally:
			frappe.flags.vagabond_kiem_that = True
		gui = [k for ham, k in hang if ham == "vagabond.xac_minh_ncc.gui_bien_nhan"]
		_nhan_ma(ncc, cty, email="moi-977@ncc.invalid", sdt="900000977")
		vet = frappe.db.get_value(dc.DT, bb, ["xn_kenh", "xn_noi"])
		la("lưu mã đã gửi tới đâu", tuple(vet), ("Zalo", "0900000977"))
		thu.clear()
		la("xác nhận xong xếp đúng một thư biên bản", len(gui), 1)
		thu_sau = {k: v for k, v in gui[0].items() if k in ("email", "link", "ban")}
		c = xm.khoa_dong(ma.split("-")[0])
		la("mã đã dùng thì hết", xm.doi_ma(c, bb, moi, "zalo", x[2]), "ma_het_han")
		tin.clear()
		k = _goi(cn.khong_phai_toi, ma=ma, bb=bb)
		la("báo không phải họ: huỷ lời xác nhận, báo động", (k["bb"]["tt"], chua(), len(tin) >= 1), (t.LECH, t.LECH, True))
		_goi(cn.khong_phai_toi, ma=ma, bb=bb)
		la("bấm lại không báo thêm", len(tin), 1)
		dc.chep_link(moi=1, phan_hoi="Đã kiểm lại", lan=1, **kw)
		xm._ghi(c.name, ma_dem=0)
		la("trần năm mã mỗi 30 phút", [_xin(ma, bb, moi)[0].get("ly_do", "") for _i in range(6)], [""] * 5 + ["gui_nhieu"])
		xm._ghi(c.name, ma_dem=0)
		lan_dau = json.loads(thu_sau["ban"]["ban_chup"])
		bat = []
		for buoc in ("đã gửi lại số", "đã xác nhận lần hai bằng số khác, người khác"):
			if bat:
				_hoa_don_mua(4000000, ncc)
				moi2 = _goi(cn.du_lieu, ma=ma)["bb"]["dau"]
				la("xác nhận lần hai", _xn(ma, bb, moi2, ten="Lê Thử")["ok"], 1)
				dc.doi_link(cong_ty=cty, ncc=ncc)
				_nho(ncc)
			thu.clear()
			with patch.object(dc, "html_bien_ban", lambda d, khoi, *a: bat.append((khoi, d.ten_nguoi)) or "<p>Biên bản</p>"):
				xm.gui_bien_nhan(**thu_sau)
			la("thư lần đầu chạy muộn khi " + buoc, (thu[0]["recipients"], len(thu[0]["attachments"]), ma.split("-")[0] in thu[0]["message"], "Trần Mẫu" in thu[0]["message"], "Lê Thử" in thu[0]["message"], bat[-1]),
				(["khac-977@ncc.invalid"], 1, True, True, False, (lan_dau, "Trần Mẫu")))


@ca("v977 người nhận mã: Thu mua đề nghị, Kế toán khác người duyệt; email, số của nhân viên bị từ chối; chưa duyệt thì nơi cũ vẫn dùng")
def _duyet_nguoi_nhan():
	ncc = _ncc("Người Nhận Mẫu")
	hd = _hoa_don_mua(1000000, ncc)
	cty, nam = hd.company, str(getdate(nowdate()).year)
	kw = {"cong_ty": cty, "ncc": ncc}
	mua, kt, kt2 = _nguoi("Purchase User"), _nguoi("Accounts User", "Purchase User"), _nguoi("Accounts User")
	truoc = frappe.session.user
	doc = lambda: tuple(x or "" for x in frappe.db.get_value(dc.DT_CONG, {"ncc": ncc, "cong_ty": cty}, ["xm_email", "cho_email", "cho_nguoi"]) or ())
	with _ngoai():
		try:
			frappe.set_user(mua)
			dc.gui(ky=nam, email="mot-977@ncc.invalid, hai-977@ncc.invalid", lan=0, **kw)
			_nho(ncc)
			la("gửi thư lần đầu thì thành đề nghị, chưa dùng ngay", doc(), ("", "mot-977@ncc.invalid", mua))
			_bi_chan("Thu mua không duyệt được", xm.duyet, email="mot-977@ncc.invalid", **kw)
			_bi_chan("Thu mua không xem danh sách duyệt", xm.ds_cho, cong_ty=cty)
			_bi_chan("email của tài khoản tiệm", xm.de_nghi, email=kt, **kw)
			_bi_chan("email tên miền tiệm", xm.de_nghi, email="ai-do@thevagabondpatisserie.com", **kw)
			frappe.set_user(truoc)
			frappe.db.set_value("User", kt2, "mobile_no", "0900 000 978")
			frappe.set_user(mua)
			_bi_chan("số của nhân viên tiệm", xm.de_nghi, email="ba-977@ncc.invalid", sdt="+84900000978", **kw)
			_bi_chan("chỉ có Zalo thì không có nơi gửi biên bản", xm.de_nghi, sdt="0900000979", **kw)
			_bi_chan("không nhập gì", xm.de_nghi, **kw)
			frappe.set_user(kt)
			xm.de_nghi(email="ba-977@ncc.invalid", sdt="0900000979", **kw)
			_bi_chan("Kế toán tự đề nghị thì không tự duyệt", xm.duyet, email="ba-977@ncc.invalid", sdt="900000979", **kw)
			frappe.set_user(kt2)
			_bi_chan("màn cũ: người nhận vừa đổi", xm.duyet, email="mot-977@ncc.invalid", **kw)
			la("danh sách chờ duyệt có tên", [x["cho_sdt"] for x in xm.ds_cho(cong_ty=cty)["dong"] if x["ncc"] == ncc], ["900000979"])
			xm.duyet(email="ba-977@ncc.invalid", sdt="900000979", **kw)
			la("duyệt xong thì dùng", doc(), ("ba-977@ncc.invalid", "", ""))
			frappe.set_user(mua)
			xm.de_nghi(email="bon-977@ncc.invalid", **kw)
			la("đề nghị mới chưa duyệt: nơi cũ vẫn dùng", doc()[:2], ("ba-977@ncc.invalid", "bon-977@ncc.invalid"))
			frappe.set_user(kt2)
			xm.duyet(email="bon-977@ncc.invalid", dong_y=0, **kw)
			la("không duyệt thì giữ nơi cũ", doc(), ("ba-977@ncc.invalid", "", ""))
		finally:
			frappe.set_user(truoc)


@ca("v1000 email có sẵn trên hồ sơ: dùng luôn để nhận mã và đăng nhập, không phải duyệt; người gửi vừa tự sửa hồ sơ thì vẫn chờ Kế toán")
def _email_ho_so():
	a, b, d = _ncc("Hồ Sơ Có Email"), _ncc("Hồ Sơ Tự Sửa"), _ncc("Hồ Sơ Email Tiệm")
	mua, kt = _nguoi("Purchase User"), _nguoi("Accounts User")
	duoi = frappe.generate_hash(length=6)
	e = {k: "%s-%s@ncc.invalid" % (k, duoi) for k in ("mot", "hai", "ba", "bon")}

	def lien_he(ncc, *ds):
		c = frappe.get_doc({"doctype": "Contact", "first_name": "KT996 " + frappe.generate_hash(length=6), "links": [{"link_doctype": "Supplier", "link_name": ncc}],
			"email_ids": [{"email_id": x, "is_primary": int(not i)} for i, x in enumerate(ds)]}).insert(ignore_permissions=True)
		nen._DA_TAO.append((c.doctype, c.name))
		return c.name

	def sua_boi(ten, u):
		frappe.db.set_value("Contact", ten, "modified_by", u, update_modified=False)

	lien_he(a, e["mot"], e["hai"])
	lh_b = lien_he(b, e["ba"])
	lien_he(d, kt, e["bon"])
	cty = [_hoa_don_mua(1000000, x).company for x in (a, b, d)][0]
	nam = str(getdate(nowdate()).year)
	truoc = frappe.session.user
	doc = lambda n: tuple(x or "" for x in frappe.db.get_value(dc.DT_CONG, {"ncc": n, "cong_ty": cty}, ["xm_email", "xm_duyet", "cho_email"]) or ())
	kw = lambda n: {"cong_ty": cty, "ncc": n}
	with patch.object(xm, "HO_SO_SAN", "2000-01-01"), _ngoai() as (thu, _tin):
		try:
			sua_boi(lh_b, mua)
			frappe.set_user(mua)
			ma = _phien(dc.chep_link(ky=nam, **kw(a))["link"])[0]
			la("chép link Zalo cũng lấy email hồ sơ", doc(a), (e["mot"], "", ""))
			x = dc.chi_tiet(ky=nam, **kw(a))["xm"]
			la("màn ghi lấy từ hồ sơ, không có gì chờ duyệt", (x["email"], x["tu_ho_so"], x["cho"]), (e["mot"], 1, 0))
			la("đổi sang email khác trên hồ sơ: dùng ngay", (xm.de_nghi(email=e["hai"], **kw(a)).get("xong"), doc(a)), (1, (e["hai"], "", "")))
			la("thêm số Zalo thì phải duyệt", (xm.de_nghi(email=e["hai"], sdt="0900000996", **kw(a)).get("xong"), doc(a)), (None, (e["hai"], "", e["hai"])))
			dc.chep_link(ky=nam, **kw(b))
			la("người gửi vừa sửa hồ sơ: chờ duyệt", doc(b), ("", "", e["ba"]))
			la("người gửi vừa sửa hồ sơ: đặt tay cũng chờ duyệt", (xm.de_nghi(email=e["ba"], **kw(b)).get("xong"), doc(b)[0]), (None, ""))
			dc.chep_link(ky=nam, **kw(d))
			la("email của tài khoản tiệm nằm trên hồ sơ thì bỏ qua", doc(d)[0], e["bon"])
			frappe.set_user("Guest")
			la("trang thấy email hồ sơ đã che", _goi(cn.du_lieu, ma=ma)["kenh"], [{"k": "email", "noi": xm.che_email(e["hai"])}])
			thu.clear()
			la("đăng nhập bằng email trên hồ sơ, dù chưa từng nhận thư", (cn.phat_ma_vao(e["mot"]), thu[0]["recipients"], ma in thu[0]["message"]), (1, [e["mot"]], False))
			la("email gần giống, email tiệm không nhận mã", [cn.phat_ma_vao(z) for z in (e["mot"][1:], "x" + e["mot"], kt)], [0, 0, 0])
			la("xin mã: email lạ và email có thật trả cùng một câu", _goi(cn.gui_ma_vao, email="la-%s@ncc.invalid" % duoi), _goi(cn.gui_ma_vao, email=e["mot"]))
			doc_ma = lambda: re.search(r">(\d{6})<", thu[-1]["message"]).group(1)
			vao = lambda so, em=e["mot"]: _goi(cn.vao, email=em, ma_so=so)
			sai = {"ok": 0, "ly_do": "vao_sai"}
			so = doc_ma()
			khac = "%06d" % ((int(so) + 1) % 1000000)
			la("mã sai; mã của người khác", (vao(khac), vao(so, e["ba"])), (sai, sai))
			la("mã đúng: vào đúng một công ty", [x["cong"] for x in vao(so)["ds"]], [ma.split("-")[0]])
			la("mã đã dùng thì hết", vao(so), sai)
			cn.phat_ma_vao(e["mot"])
			cu = doc_ma()
			cn.phat_ma_vao(e["mot"])
			moi = doc_ma()
			dung("mã mới thay mã cũ", cu == moi or vao(cu) == sai)
			for _i in range(5):
				vao("%06d" % ((int(moi) + 1) % 1000000))
			la("sai quá năm lần thì mã đúng cũng hết dùng", vao(moi), sai)
			la("trần năm mã mỗi 30 phút", [cn.phat_ma_vao(e["mot"]) for _i in range(3)], [1, 1, 0])
			frappe.set_user(truoc)
			sua_boi(lh_b, kt)
			frappe.set_user(mua)
			dc.chep_link(ky=nam, moi=1, lan=1, **kw(b))
			la("người khác sửa hồ sơ thì dùng ngay, đề nghị cũ hết", doc(b), (e["ba"], "", ""))
		finally:
			frappe.set_user(truoc)
