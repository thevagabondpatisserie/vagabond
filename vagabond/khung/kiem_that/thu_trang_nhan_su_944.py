"""Ca bench v944: trang nhân sự cho Phòng Nhân sự, lịch sử sửa, tài khoản nhận lương chờ xác nhận,
phép cộng dần và bản chốt trên ERPNext thật.

Chỉ dùng người giả của ca (_nguoi, @example.com), tháng cũ 2001 cho kỳ công. Hàm lấy số liệu nhận danh
sách nhân viên của ca; không gửi thư, không đọc hay sửa bản ghi thật.
"""
import datetime
import io
import json
import uuid
from unittest.mock import patch

import frappe

from vagabond import bang_ns
from vagabond import cham_cong as cc
from vagabond import chuyen_ho_so as ch
from vagabond import ho_so_nhan_su as hs_m
from vagabond import lich_su_ns as ls
from vagabond import luong_ky as lk
from vagabond import trang_doi_tac_ns as tr
from vagabond import yeu_cau_ns as yc
from vagabond.khung.kiem_that import nen
from vagabond.khung.kiem_that.nen import ca, dung, la
from vagabond.khung.kiem_that.thu_nhan_su_them_712 import _nguoi

LOAI = {"ma": "phep_kt944", "ten": "Phép thử 944", "co_luong": 1, "ngay_nam": 12, "toi_da_thang": None, "ap_dung": "tat_ca", "cach_cong": "thang", "hoat_dong": 1}


def _cd_944(goc):
	return lambda: dict(goc(), loai_nghi=[LOAI])


def _tep(dong):
	import base64
	from openpyxl import Workbook
	wb = Workbook()
	wb.active.append(["Họ tên", "Email", "Số ngày phép còn lại"])
	for d in dong:
		wb.active.append(d)
	f = io.BytesIO()
	wb.save(f)
	return "data:application/xlsx;base64," + base64.b64encode(f.getvalue()).decode()


def _nghi(nv, ho, tu, den):
	doc = frappe.get_doc({"doctype": yc.DT, "loai": "nghi", "nhan_vien": nv, "ho_ten": ho.ho_ten, "bo_phan": ho.bo_phan, "ngay": tu, "tu_ngay": tu,
		"den_ngay": den, "loai_nghi": LOAI["ma"], "ten_loai_nghi": LOAI["ten"], "ly_do": "Ca thử", "trang_thai": yc.DA_DUYET, "ban_luu": 0})
	doc.flags.vgb_yc = True
	doc.insert(ignore_permissions=True)
	nen._DA_TAO.append((yc.DT, doc.name))


@ca("v944 phép cộng dần trên ERPNext thật: nhập số còn lại, tháng sau cộng 1, trừ ngày nghỉ đã duyệt sau mốc; màn Xin nghỉ và trang nhân sự cùng một số; nhập lại Giữ nguyên")
def _phep():
	hs, nv, _bp, ho = _nguoi("PD" + uuid.uuid4().hex[:5], 2)
	em = [frappe.db.get_value(hs_m.DT, x, "email") for x in hs]
	dau = hs_m._hom_nay().replace(day=1)
	den = dau - datetime.timedelta(days=1)
	with patch.object(cc, "_cd", _cd_944(cc._cd)):
		tep = _tep([["A", em[0], 5.5], ["B", em[1], 0]])
		la("ghi hai người, kể cả số 0", ch.lam_nhap_phep(tep, LOAI["ma"], None, chi_hs=hs, thang=str(den)[:7])["da_ghi"], 2)
		la("chạy lại", ch.lam_nhap_phep(tep, LOAI["ma"], None, chi_hs=hs, thang=str(den)[:7])["da_ghi"], 0)
		la("tháng này", [yc.phep_loai(n, LOAI, dau)["con_nam"] for n in nv], [6.5, 1])
		_nghi(nv[0], ho[0], den, dau)
		la("chỉ trừ ngày sau mốc", yc.phep_loai(nv[0], LOAI, dau)["con_nam"], 5.5)
		d = bang_ns.du_lieu(str(dau)[:7], chi_ma=[], chi_nv=nv)
		la("trang nhân sự cùng số", {n["nhan_vien"]: n["phep_con"] for n in d["nguoi"]}, {nv[0]: 5.5, nv[1]: 1})


@ca("v957 xem lại tháng trước trên ERPNext thật: người ghi chính thức đầu tháng này thì tháng trước vẫn là thử việc, chưa có số phép; người nghỉ tháng này thì tháng trước chưa ghi nghỉ")
def _thang_cu():
	hs, nv, _bp, _ho = _nguoi("TC" + uuid.uuid4().hex[:5], 2)
	dau = hs_m._hom_nay().replace(day=1)
	truoc = dau - datetime.timedelta(days=1)
	for x in nv:
		frappe.db.set_value("Employee", x, "date_of_joining", truoc.replace(day=1))
	frappe.db.set_value(hs_m.DT, hs[0], "het_thu_viec", dau + datetime.timedelta(days=27))
	frappe.db.set_value("Employee", nv[0], "final_confirmation_date", dau)
	frappe.db.set_value("Employee", nv[1], {"status": "Left", "relieving_date": dau})
	with patch.object(cc, "_cd", _cd_944(cc._cd)):
		def xem(ngay):
			return {n["nhan_vien"]: n for n in bang_ns.du_lieu(str(ngay)[:7], chi_ma=[], chi_nv=nv)["nguoi"]}
		cu, moi = xem(truoc), xem(dau)
	la("tình trạng tháng trước, tháng này", (cu[nv[0]]["tinh_trang"], moi[nv[0]]["tinh_trang"]), ("Thử việc", "Chính thức"))
	la("tháng trước chưa có số phép", (cu[nv[0]]["phep_con"], moi[nv[0]]["phep_con"] is not None), (None, True))
	la("ngày nghỉ chỉ hiện từ tháng nghỉ", (cu[nv[1]]["ngay_nghi"], moi[nv[1]]["ngay_nghi"]), ("", str(dau)))


@ca("v957 phiếu hiệu lực đầu tháng duyệt muộn trên ERPNext thật: lịch sử giữ ngày hiệu lực; tệp ghi Effective Date là ngày hiệu lực; sửa hồ sơ thường không có ngày hiệu lực; đơn nghỉ qua hai tháng gửi được khi mỗi tháng đủ phép")
def _hieu_luc():
	from vagabond import bien_dong_ns as bd
	from vagabond import tep_luong_mau as tm
	hs, nv, _bp, ho = _nguoi("HL" + uuid.uuid4().hex[:5], 1)
	loai = "Bán thời gian" if frappe.db.get_value(hs_m.DT, hs[0], "loai_nv") != "Bán thời gian" else "Toàn thời gian"
	hl = bd._hom_nay().replace(day=1) - datetime.timedelta(days=1)
	p = frappe.get_doc({"doctype": bd.DT, "ho_so": hs[0], "nhan_vien": nv[0], "ho_ten": ho[0].ho_ten, "loai": bd.DOI, "ngay_hieu_luc": hl,
		"ly_do": "Ca thử", "trang_thai": bd.DUYET, "ban_luu": 0, "cu": json.dumps({"luong": 7000000, "cach_luong": "Theo tháng"}),
		"moi": json.dumps({"loai_nv": loai, "luong": 8000000, "cach_luong": "Theo tháng"})})
	p.flags.vgb_bien_dong = True
	p.insert(ignore_permissions=True)
	nen._DA_TAO.append((bd.DT, p.name))
	bd.ap(p.name, chi_ma=[])
	la("phiếu đã áp", frappe.db.get_value(bd.DT, p.name, ["trang_thai", "ap_ghi"])[0], bd.AP)
	doc = hs_m._doc_khoa(hs[0])
	doc.noi_o = "Số 2 đường Thử"
	hs_m._luu(doc)
	r = {x.muc: str(x.hieu_luc or "") for x in ls.ds(chi_nv=nv)}
	la("ngày hiệu lực trên lịch sử", (r.get("loai_nv"), r.get("luong"), r.get("noi_o")), (str(hl), str(hl), ""))
	d = bang_ns.du_lieu(str(bd._hom_nay())[:7], chi_ma=[], chi_nv=nv)
	la("ngày trên tệp", sorted({k[0] for k, _c in tm.dong_doi(d["thay_doi"])}), sorted({str(hl), str(bd._hom_nay())}))
	mo = getattr(tr.chi_tiet, "__wrapped__", tr.chi_tiet)
	with patch.object(tr, "_phien", lambda t: frappe._dict(name="THU", email="thu@example.com")), patch.object(tr, "_nk", lambda *a: None), \
			patch.object(tr, "_lay", lambda t: (d, {"khoa": 0})):
		ct = {x["muc"]: x["hieu_luc"] for x in mo("thu", nv[0], str(bd._hom_nay())[:7])["lich_su"]}
	la("mở từng người cũng có ngày hiệu lực", (ct.get("luong"), ct.get("noi_o")), (str(hl), ""))
	dau = bd._hom_nay().replace(day=1)
	goc = {"den": hl.replace(day=1) - datetime.timedelta(days=1), "so": 0}
	frappe.db.set_value(hs_m.DT, hs[0], "phep_ipos", json.dumps({"moc": {LOAI["ma"]: {"den": str(goc["den"]), "so": 0}}}))
	pl = yc.phep_loai(nv[0], LOAI, hl)
	la("mỗi tháng một ngày thì không vượt; hai ngày cuối tháng trước thì vượt", (yc.canh_bao_phep(pl, 2, hl, dau),
		bool(yc.canh_bao_phep(pl, 2, hl - datetime.timedelta(days=1), hl))), ("", True))


@ca("v944 lịch sử trên ERPNext thật: sửa email ở hồ sơ là có dòng trước, sau; người khác không tự sửa hộ được; tài khoản mới chờ Kế toán, xác nhận xong mới áp; dòng lịch sử không sửa, không xoá được")
def _lich_su():
	hs, nv, _bp, _ho = _nguoi("LS" + uuid.uuid4().hex[:5], 1)
	doc = hs_m._doc_khoa(hs[0])
	cu = doc.email
	doc.email = "moi-" + cu
	hs_m._luu(doc)
	r = frappe.get_all(ls.DT, filters={"ho_so": hs[0], "muc": "email"}, fields=["name", "cu", "moi", "trang_thai"])
	la("một dòng email", [(x.cu, x.moi, x.trang_thai) for x in r], [(cu, "moi-" + cu, ls.DA_DOI)])
	hs_m._luu(hs_m._doc_khoa(hs[0]))
	la("lưu không đổi gì thì không thêm dòng", frappe.db.count(ls.DT, {"ho_so": hs[0], "muc": "email"}), 1)
	for viec in ("save", "delete"):
		loi = ""
		try:
			d = frappe.get_doc(ls.DT, r[0].name)
			d.moi = "sua-tay@example.com"
			getattr(d, viec)(ignore_permissions=True)
		except Exception as e:
			loi = type(e).__name__
		dung("chặn %s ngoài hệ thống" % viec, bool(loi))
	b = frappe.get_doc({"doctype": "Bank", "bank_name": "Ngân hàng Thử 944 " + uuid.uuid4().hex[:5]}).insert(ignore_permissions=True)
	nen._DA_TAO.append(("Bank", b.name))
	gt = {"ngan_hang": b.name, "so_tai_khoan": "9990000944", "chu_tai_khoan": "KIEM THU"}
	frappe.db.set_value(hs_m.DT, hs[0], "trang_thai", hs_m.DA_DUYET)
	with patch.object(hs_m, "_la_chu", lambda d: False):
		loi = ""
		try:
			ls.tu_sua(hs[0], json.dumps({"email": "x@example.com"}))
		except frappe.PermissionError:
			loi = "chặn"
		la("không phải chính chủ", loi, "chặn")
	with patch.object(hs_m, "_la_chu", lambda d: True), patch.object(ls, "_bao", lambda *a: None):
		ls.doi_tai_khoan(hs[0], json.dumps(gt), frappe.db.get_value(hs_m.DT, hs[0], "ban_luu"))
	dung("chưa áp", frappe.db.get_value(hs_m.DT, hs[0], "so_tai_khoan") != gt["so_tai_khoan"])
	cho = ls.cho_xac_nhan(chi_hs=hs)
	la("một yêu cầu chờ, đủ số", [(x["so_tai_khoan"], bool(x["luu_y"])) for x in cho], [(gt["so_tai_khoan"], True)])
	with patch.object(hs_m, "_la_chu", lambda d: False), patch.object(cc, "la_ke_toan_gd", lambda *a: True):
		la("xác nhận", ls.xu_ly_tai_khoan(cho[0]["ma"], 1)["tt"], ls.DA_DOI)
		loi = ""
		try:
			ls.xu_ly_tai_khoan(cho[0]["ma"], 1)
		except frappe.ValidationError as e:
			loi = str(e)
		dung("bấm lần hai", "đã được xử lý" in loi)
	la("đã áp", frappe.db.get_value(hs_m.DT, hs[0], "so_tai_khoan"), gt["so_tai_khoan"])
	luu = frappe.get_all(ls.DT, filters={"ho_so": hs[0]}, fields=["cu", "moi", "gia_tri"], limit_page_length=0)
	dung("lịch sử không giữ số đầy đủ sau khi xử lý", gt["so_tai_khoan"] not in json.dumps(luu, ensure_ascii=False))
	_ = nv


@ca("v963 hồ sơ iPOS còn tên ngân hàng cũ trên ERPNext thật: gửi lại đúng số đang dùng thì báo đang dùng, không tạo yêu cầu; chính chủ có thẻ tự sửa và phần bổ sung; email bổ sung có dòng lịch sử")
def _gop_ho_so():
	hs, _nv, _bp, _ho = _nguoi("GH" + uuid.uuid4().hex[:5], 1)
	ten = "Ngân hàng Thử 964 " + uuid.uuid4().hex[:5]
	b = frappe.get_doc({"doctype": "Bank", "bank_name": ten}).insert(ignore_permissions=True)
	nen._DA_TAO.append(("Bank", b.name))
	frappe.db.set_value(hs_m.DT, hs[0], {"trang_thai": hs_m.DA_DUYET, "ngan_hang": "NH964", "so_tai_khoan": "9990000964", "chu_tai_khoan": "KIEM THU"})
	goc = hs_m._ten_nh
	with patch.object(hs_m, "_la_chu", lambda d: True), patch.object(ls, "_bao", lambda *a: None), \
			patch.object(hs_m, "_ten_nh", lambda t: b.name if t == "NH964" else goc(t)):
		loi = ""
		try:
			ls.doi_tai_khoan(hs[0], json.dumps({"ngan_hang": b.name, "so_tai_khoan": "9990000964", "chu_tai_khoan": "KIEM THU"}))
		except frappe.ValidationError as e:
			loi = str(e)
		dung("báo đang dùng", "đang là tài khoản nhận lương" in loi)
		la("không tạo yêu cầu", frappe.db.count(ls.DT, {"ho_so": hs[0], "muc": "tai_khoan"}), 0)
		m = hs_m._cho_man(hs_m._doc_khoa(hs[0]))
		la("đủ ô của hai bên", (m["tu_sua"], m["tk_cho"], m["ho_so"]["ngan_hang"], "nhac" in m, "bo_sung" in m), (1, None, b.name, True, True))
		frappe.db.set_value(hs_m.DT, hs[0], "email", "")
		doc = hs_m._doc_khoa(hs[0])
		hs_m._bo_sung_email(doc, {"email": "gop964@example.com"})
	la("email bổ sung có lịch sử", frappe.get_all(ls.DT, filters={"ho_so": hs[0], "muc": "email"}, pluck="moi"), ["gop964@example.com"])


@ca("v944 đăng nhập trang nhân sự trên ERPNext thật: email không được cấp không có mã; đúng mã một lần thì vào; tắt tài khoản là phiên hết hiệu lực ngay; danh sách không lộ số kín")
def _dang_nhap():
	em = "pns-%s@example.com" % uuid.uuid4().hex[:6]
	la("chưa cấp thì không có mã", tr._phat_ma(em), None)
	with patch.object(tr, "_kiem_ke_toan", lambda: None), patch.object(tr, "quan_ly", lambda: {}):
		tr.cap(em, "Người Thử")
		ten = frappe.db.get_value(tr.DT, {"email": em}, "name")
		nen._DA_TAO.append((tr.DT, ten))
		ma = tr._phat_ma(em)
		sai = "000000" if ma != "000000" else "111111"
		vao = getattr(tr.xac_thuc, "__wrapped__", tr.xac_thuc)
		la("sai mã", vao(em, sai).get("ly_do"), "sai")
		kq = vao(em, ma)
		dung("đúng mã", kq["ok"] and len(kq["token"]) > 40)
		la("mã chỉ dùng một lần", vao(em, ma).get("ok"), 0)
		dung("không lưu mã phiên dạng thật", not frappe.db.exists(tr.DT_PHIEN, {"bam": kq["token"]}))
		la("phiên đúng người", tr._phien(kq["token"]).email, em)
		la("mã phiên lạ", tr._phien(kq["token"] + "x"), None)
		hs, nv, _bp, _ho = _nguoi("DN" + uuid.uuid4().hex[:5], 1)
		frappe.db.set_value(hs_m.DT, hs[0], {"so_cccd": "079000000944", "so_tai_khoan": "9990000944"})
		doc = hs_m._doc_khoa(hs[0])
		doc.ma_so_thue = "0790000944"
		hs_m._luu(doc)
		goc, goi = bang_ns.du_lieu, {}

		def cua_ca(thang, *a, **k):
			goi["thang"] = thang
			return goc(thang, chi_ma=[], chi_nv=nv)
		xem = getattr(tr.du_lieu, "__wrapped__", tr.du_lieu)
		mo = getattr(tr.chi_tiet, "__wrapped__", tr.chi_tiet)
		with patch.object(bang_ns, "du_lieu", cua_ca), patch.object(lk, "_ky", lambda t: None):
			d = xem(kq["token"])
			la("thấy người của ca", [n["nhan_vien"] for n in d["nguoi"]], nv)
			dung("danh sách không có số kín", "079000000944" not in json.dumps(d, default=str) and "9990000944" not in json.dumps(d, default=str))
			dung("có dòng đổi mã số thuế nhưng không có số", any(x["muc"] == "ma_so_thue" for x in d["thay_doi"]) and "0790000944" not in json.dumps(d, default=str))
			la("chưa đổi gì thì không tải lại", xem(kq["token"], moc=d["moc"]).get("khong_doi"), 1)
			la("mở từng người mới có", mo(kq["token"], nv[0])["nguoi"]["so_cccd"], "079000000944")
			la("có nhật ký mở", frappe.db.count(tr.DT_NK, {"doi_tac": ten, "viec": "Xem hồ sơ"}), 1)
			la("không có mã phiên", xem("").get("ly_do"), "chua_dang_nhap")
		tr.bat_tat(ten, 0)
		la("tắt là ra ngay", tr._phien(kq["token"]), None)
		la("tắt thì không phát mã", tr._phat_ma(em), None)


@ca("v944 bản chốt trên ERPNext thật: khoá kỳ là chụp số; hồ sơ đổi sau khi khoá thì tệp của bản đã khoá giữ nguyên; tệp mở được, đủ tám trang mẫu và bốn trang chi tiết")
def _chot():
	from openpyxl import load_workbook
	thang = "2001-07"
	hs, nv, _bp, _ho = _nguoi("CT" + uuid.uuid4().hex[:5], 1)
	frappe.db.set_value("Employee", nv[0], "date_of_joining", "2001-01-02")
	goc, goc_tep = bang_ns.du_lieu, lk.du_lieu_tep
	with patch.object(bang_ns, "du_lieu", lambda t, *a, **k: goc(t, chi_ma=[], chi_nv=nv)), \
			patch.object(lk, "du_lieu_tep", lambda t, *a, **k: goc_tep(t, chi_ma=[], chi_nv=nv)):
		lk.dat_khoa(thang, 1, frappe.session.user)
	la("một bản chụp", frappe.db.count(lk.DT_CHOT, {"thang": thang}), 1)
	la("chụp đúng người", [n["nhan_vien"] for n in lk.ban_chot(thang, 1)["ns"]["nguoi"]], nv)
	cu = frappe.db.get_value(hs_m.DT, hs[0], "ho_ten")
	frappe.db.set_value(hs_m.DT, hs[0], "ho_ten", "Tên Đổi Sau Khi Chốt")
	tep, _so = lk.lam_tep(thang, 1)
	wb = load_workbook(io.BytesIO(tep))
	la("trang", wb.sheetnames, ["Salary", "07 2001", "Overtime", "AL", "MTF", "PC khác", "Resigned", "Changed data", "Bang cong", "Nghi theo loai", "Bien dong trong thang", "Thuong"])
	la("tháng 31 ngày: cột ngày 31 có ngày và không ẩn", (str(wb["07 2001"].cell(9, 41).value)[:10],
		[d.min for d in wb["07 2001"].column_dimensions.values() if d.hidden and d.min <= 41 <= d.max]), ("2001-07-31", []))
	chu = " ".join(str(c.value) for hang in wb["Salary"].iter_rows() for c in hang if c.value)
	dung("giữ tên lúc chốt", cu in chu and "Tên Đổi Sau Khi Chốt" not in chu)


@ca("v944 người Kế toán ẩn thì vắng ở trang nhân sự và mọi trang của tệp tính lương, kể cả Biến động; hiện lại thì có; bộ phận Giám đốc ẩn sẵn")
def _an_nguoi():
	thang = "2001-08"
	hs, nv, _bp, _ho = _nguoi("AN" + uuid.uuid4().hex[:5], 2)
	for n in nv:
		frappe.db.set_value("Employee", n, "date_of_joining", "2001-08-05")
	with patch.object(tr, "_kiem_ke_toan", lambda: None), patch.object(tr, "quan_ly", lambda: {}):
		tr.hien_nguoi(hs[0], 0)
		la("trang", [n["nhan_vien"] for n in bang_ns.du_lieu(thang, chi_ma=[], chi_nv=nv)["nguoi"]], [nv[1]])
		bien = lk.du_lieu_tep(thang, chi_ma=[], chi_nv=nv)["bien"]
		la("biến động chỉ còn một người", [d[2] for d in bien[1:]], [frappe.db.get_value("Employee", nv[1], "employee_name")])
		ngoai_hs, ngoai_nv, _b, _h = _nguoi("NG" + uuid.uuid4().hex[:5], 1)
		doc_goc, da_doc = frappe.get_all, []

		def ghi(*a, **k):
			kq = doc_goc(*a, **k)
			da_doc.extend(x if isinstance(x, str) else x.get("name") for x in kq)
			return kq
		with patch.object(frappe, "get_all", ghi):
			ds = {x["ma"]: x["hien"] for x in bang_ns.chon_nguoi(chi_hs=hs)}
		la("danh sách cho Kế toán", ds, {hs[0]: 0, hs[1]: 1})
		la("chỉ đọc hồ sơ và nhân viên của ca", (set(da_doc), {ngoai_hs[0], ngoai_nv[0]} & set(da_doc)), (set(hs) | set(nv), set()))
		tr.hien_nguoi(hs[0], 1)
		la("hiện lại", bang_ns.an(nv), set())
	frappe.db.set_value(hs_m.DT, hs[1], "ten_bo_phan", "Giám đốc")
	la("Giám đốc ẩn sẵn", bang_ns.an(nv), {nv[1]})
