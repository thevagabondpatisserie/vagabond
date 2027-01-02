# -*- coding: utf-8 -*-
"""Phieu thanh toan TRUOC cho nha cung cap, lap tu app Thu mua.

Ca that 21/08/2026: don in an phai tra truoc mot phan, moi co bao gia va
hop dong, nha in lam xong moi xuat hoa don. Bon luong cua man Ho so thanh
toan deu khong nhan: hai luong hoan ung la tra lai tien cho NGUOI da ung,
luong cong no doi phai co hoa don, con luong chi tu TK cong ty thi ghi
THANG vao tai khoan chi phi.

Tien tra truoc KHONG phai chi phi. No la khoan tra truoc cho nguoi ban,
nam ben No cua 331 cho toi khi hoa don ve thi can tru. Ghi vao chi phi la
sai ban chat, va don mua hang cung khong biet minh da duoc tra truoc bao
nhieu.

VI SAO KHONG TU DUNG BANG references
------------------------------------
Bang `references` cua Payment Entry khong phai mot bang phang: ERPNext con
tinh `outstanding_amount`, ty gia, va co `is_advance` de sau nay hoa don
biet ma keo khoan ung truoc ra can tru. Dung tay tung o la dung mot ban sao
cua logic do, va ban sao se lech khi ERPNext len phien ban.

Nen tep nay goi thang `get_payment_entry` cua ERPNext - dung ham ma nut
"Tao > Phieu thanh toan" tren Desk goi - roi chi doi nhung gi minh that su
can. Tinh nang can tru tu dong nho vay khong bao gio gay.

Import erpnext nam TRONG ham chu khong o dau tep: may chay CI khong co
erpnext, khong co Frappe, khong co site. De o dau tep la ca bo kiem thu
tang khung chet theo.

RANH GIOI VOI TIEN
------------------
Cua nay chi dung phieu o trang thai NHAP. No khong ghi so, khong chuyen mot
dong nao. Duong ghi so di qua workflow "Duyet phieu chi APP" da chay san:
Nhap -> Cho FIN kiem tra (chi Dung) -> Cho giam doc duyet -> Da duyet, da
ghi so. Hai cap duyet, dung nhu cac luong khac.
"""

import json
import re
import unicodedata

import frappe
from frappe.utils import cint, flt, nowdate

PO = "Purchase Order"
PE = "Payment Entry"

# Ai lap duoc phieu tra truoc. Thu mua lap vi ho la nguoi dam phan dieu
# khoan tra truoc; ke toan lap duoc de con lap ho khi Uyen nghi.
QUYEN_LAP = {
	"Purchase User", "Purchase Manager", "AP Officer",
	"Accounts User", "Accounts Manager", "System Manager",
}

# Vai nhan viec o buoc mot cua workflow. Doc dung ten trong workflow
# "Duyet phieu chi APP" chu khong tu dat ten moi.
VAI_FIN = {"AP Kiểm soát (FIN)", "Accounts Manager", "Accounts User", "System Manager"}

# Trang thai don mua khong con nhan tra truoc nua.
TT_DONG = {"Closed", "Completed", "Delivered"}

# Trang thai dau tien cua workflow. Phai TRUNG voi ten trong workflow that,
# lech mot dau la phieu roi ra ngoai luong duyet va nam mai o do.
TT_NHAP = "Nháp"

# Buoc HAI cua workflow, cung phai trung tung dau voi ten trong workflow that.
#
# VI SAO PHIEU MOI LAP VAO THANG BUOC NAY chu khong nam o "Nháp".
# Uyen bao 03/09/2026: *"cho nay khong co muc Tao phieu thanh toan truoc cho
# NCC, nen khi em tao TT thi ben app se khong hien len a, tren desktop thi co
# hien a"*. Ro ra hai chuyen cung sai mot luc.
#
# Mot, man Duyet phieu chi chia tab theo VAI: tab "Nháp" chi nguoi mang vai
# AP Officer moi thay. Uyen la thu mua, khong mang vai do, nen phieu vua lap
# xong la bien khoi mat co nguoi lap. Hai, chinh ham nay tra ve cau "dang cho
# ke toan kiem tra" trong khi phieu van nam o "Nháp" - ma ke toan khong he
# thay buoc "Nháp". Cau bao thi noi da gui, thuc te thi chua gui.
#
# Ket qua that: APP-26-08-713 lap ngay 28/08 nam nguyen o "Nháp" toi 03/09,
# khong ai o FIN nhin thay de kiem. Sau ay ToDo giao cho ke toan van tro vao
# mot phieu ho khong mo duoc tren app.
#
# Lap phieu tra truoc CHINH LA thao tac gui di: nguoi lap da dam phan xong
# dieu khoan, da dinh kem bao gia hoac hop dong, da chon nguon tien. Khong
# con gi de soan them o buoc nhap ca. Nen phieu vao thang hang doi cua ke
# toan, dung nhu cau ma app noi voi nguoi lap.
TT_CHO_FIN = "Chờ FIN kiểm tra"

# Ten NUT tren duong duyet, phai trung tung dau voi Workflow Transition that.
# Day la duong DUY NHAT dua phieu moi lap sang buoc ke. Xem `_gui_kiem_tra`.
NUT_GUI = "Gửi kiểm tra"

# Ten cac buoc con lai cua workflow "Duyet phieu chi APP", dung de dich sang
# ma trang thai cua man Ho so thanh toan.
TT_CHO_GD = "Chờ giám đốc duyệt"
TT_DA_GHI_SO = "Đã duyệt - Đã ghi sổ"
TT_TRA_LAI = "Bị trả lại"

CHUNG_TU = (
	"Bảng báo giá",
	"Hợp đồng mua bán hàng hóa giữa hai bên",
	"Đơn đặt hàng có điều khoản trả trước",
	"Biên bản thoả thuận",
	"Uỷ nhiệm chi đã chi tiền",
	"Khác",
)


# ------------------------------------------------------------ phep THUAN
#
# Bon ham duoi day khong cham Frappe, khong cham site, khong doc cau hinh.
# Chay duoc bang python tran nen kiem thu tang khung soi thang vao duoc.


def la_quy_tam_ung(so_hieu):
	"""Tai khoan nay co phai quy tam ung ca nhan khong. THUAN.

	Doc theo SO HIEU chu khong theo account_type cua ERPNext: tren he nay ca
	1411 lan 1412 deu duoc khai account_type "Bank" vi moi cai gan mot tai
	khoan ngan hang that, ma ban chat chung la tam ung ca nhan. Xet theo
	account_type thi chung thanh tien gui ngan hang cua cong ty.
	"""
	return str(so_hieu or "").strip().startswith("141")


def nhan_nguon(so_hieu, ten_tk=""):
	"""Ten hien tren app cho mot nguon tien. THUAN.

	Co y KHONG goi 1411 la "quy Purchasing". Tren he nay khong ton tai quy
	nao cua bo phan mua hang: 1411 va 1412 deu dung ten anh Viet. Goi sai
	ten thi nguoi dung tuong day la tien cua cong ty da giao cho bo phan, va
	quen mat rang chi phai hoan ung lai cho anh.
	"""
	ten = str(ten_tk or "").strip()
	if la_quy_tam_ung(so_hieu):
		return "Quỹ tạm ứng cá nhân · %s" % (ten or so_hieu)
	return "Tài khoản công ty · %s" % (ten or so_hieu)


def tran_tra_truoc(tong_don, da_tra_truoc, phan_tram_da_lap_hd=0):
	"""Duoc tra truoc bao nhieu nua cho don nay. THUAN.

	Tra ve (duoc_lap, tran, vi_sao). Tran la phan CON LAI, khong phai tong
	don: tra truoc hai lan ma lan nao cung lay tong don lam tran la ung
	vuot gia tri don, va luc hoa don ve thi ERPNext khong can tru het duoc,
	de lai mot khoan du No 331 khong ai giai thich noi.
	"""
	tong = flt(tong_don)
	da = flt(da_tra_truoc)
	if tong <= 0:
		return False, 0.0, (
			"Đơn mua này chưa có giá trị nào. Điền đơn giá trên đơn mua hàng "
			"trước rồi mới lập được phiếu trả trước."
		)
	if flt(phan_tram_da_lap_hd) >= 99.99:
		return False, 0.0, (
			"Đơn này đã có hoá đơn cho toàn bộ giá trị rồi. Trả tiền cho hoá "
			"đơn đó bằng luồng Công nợ nhà cung cấp, đừng lập phiếu trả trước."
		)
	con = round(tong - da, 0)
	if con <= 0.5:
		return False, 0.0, (
			"Đơn này đã trả trước đủ %s đ trên tổng %s đ, không còn phần nào "
			"để ứng thêm." % (tien_vn(da), tien_vn(tong))
		)
	return True, con, ""


def nhac_hoa_don(hd, phan_tram):
	"""Câu nhắc khi đơn đã có hoá đơn nhưng chưa tới mức chặn. THUẦN. Rỗng là không có gì để nhắc."""
	hd = hd or {}
	cau = []
	if 0 < flt(phan_tram) < 99.99:
		cau.append("Đơn đã có hoá đơn cho %d%% giá trị. Phần đó trả ở Công nợ nhà cung cấp, đừng cộng vào số trả trước."
			% max(1, int(flt(phan_tram))))
	nhap = hd.get("hoa_don_nhap") or []
	if nhap:
		cau.append("Đơn đang có %d hoá đơn chờ Kế toán ghi sổ. Kiểm hoá đơn trước khi trả, tránh trả hai lần." % len(nhap))
	return " ".join(cau)


def _hoa_don(cac_don):
	"""Hoá đơn của các đơn mua, đọc cả đường nối qua phiếu nhập (v1186). ERPNext tự nó báo 0% cho đường đó."""
	from vagabond import don_mua_hoa_don

	return don_mua_hoa_don.doc(cac_don)


def _da_lap_hd(d, hd):
	from vagabond import don_mua_hoa_don

	return don_mua_hoa_don.phan_tram(d.get("per_billed"), hd)


def kiem_so_tien(so_tien, tran):
	"""So tien nguoi nhap co hop le khong. THUAN. Tra ve (duoc, vi_sao)."""
	tien = flt(so_tien)
	if tien <= 0:
		return False, "Số tiền trả trước phải lớn hơn 0."
	if tien > flt(tran) + 0.5:
		return False, (
			"Số tiền vượt phần còn lại của đơn. Nhiều nhất được ứng %s đ."
			% tien_vn(tran)
		)
	return True, ""


def tien_vn(x):
	"""Dinh dang tien kieu Viet cho cau bao loi. THUAN."""
	try:
		return "{:,.0f}".format(flt(x)).replace(",", ".")
	except Exception:
		return str(x)


# ------------------------------------------------------------------ chan


def _chan():
	if frappe.session.user == "Guest":
		frappe.throw("Phải đăng nhập.")
	if not set(frappe.get_roles()) & QUYEN_LAP:
		frappe.throw("Tài khoản này không lập được phiếu trả trước. Báo quản lý cấp vai.")


def _cong_ty():
	from vagabond.lib import cfg

	c = cfg()
	return (c.get("cong_ty") if hasattr(c, "get") else None) or frappe.defaults.get_user_default("Company")


# ------------------------------------------------------------------ cua ngo


@frappe.whitelist()
def ds_don_mua(tu_khoa="", gioi_han=40):
	"""Don mua da duyet, chua dong, con phan chua tra truoc.

	Chi liet ke don DA GHI SO: don con nhap thi chua ai cam ket gi, ung tien
	cho mot to giay chua duyet la mo duong cho chuyen ung roi moi di xin
	duyet sau.
	"""
	_chan()
	loc = {"docstatus": 1, "status": ["not in", sorted(TT_DONG)]}
	tu_khoa = (tu_khoa or "").strip()
	# v583: tim theo tung tu, bo dau, bo dau cau (tim_kiem.py).
	from vagabond import tim_kiem

	ra = []
	ds = frappe.get_all(
		PO, filters=tim_kiem.them_loc(loc, PO, tu_khoa, ["name", "supplier", "supplier_name"]),
		fields=[
			"name", "supplier", "supplier_name", "transaction_date",
			"grand_total", "advance_paid", "per_billed", "status", "currency",
		],
		order_by="transaction_date desc",
		limit_page_length=cint(gioi_han) or 40,
	)
	hoa_don = _hoa_don([d["name"] for d in ds])
	for d in ds:
		hd = hoa_don.get(d["name"])
		da_lap_hd = _da_lap_hd(d, hd)
		duoc, tran, vi_sao = tran_tra_truoc(d.get("grand_total"), d.get("advance_paid"), da_lap_hd)
		ra.append({
			"don": d["name"],
			"ncc": d.get("supplier"),
			"ten_ncc": d.get("supplier_name") or d.get("supplier"),
			"ngay": str(d.get("transaction_date") or ""),
			"tong": flt(d.get("grand_total")),
			"da_tra_truoc": flt(d.get("advance_paid")),
			"da_lap_hd": da_lap_hd,
			"nhac_hd": nhac_hoa_don(hd, da_lap_hd) if duoc else "",
			"tien_te": d.get("currency") or "VND",
			"tran": tran,
			"lap_duoc": 1 if duoc else 0,
			"vi_sao": vi_sao,
		})
	return {"don": ra}


@frappe.whitelist()
def chi_tiet_don(don=None):
	"""Thong tin mot don mua kem ho so nha cung cap, de app bay ra cho nguoi soat.

	Ma so thue, dia chi va so tai khoan lay tu HO SO NHA CUNG CAP tren he,
	khong lay tu con nguoi go vao. Don da chot nha cung cap roi, hoi lai ma
	so thue de tu do suy ra nha cung cap la mo duong cho phieu tro vao mot
	nha cung cap khac voi don - ERPNext se tu choi, ma nguoi lap thi khong
	hieu vi sao.
	"""
	_chan()
	don = (don or "").strip()
	if not don or not frappe.db.exists(PO, don):
		frappe.throw("Không tìm thấy đơn mua hàng %s." % (don or ""))
	d = frappe.get_doc(PO, don)
	if cint(d.docstatus) != 1:
		frappe.throw(
			"Đơn %s chưa được duyệt gửi. Duyệt đơn trước rồi mới lập phiếu "
			"trả trước." % don)

	hd = _hoa_don([don]).get(don)
	da_lap_hd = _da_lap_hd(d, hd)
	duoc, tran, vi_sao = tran_tra_truoc(d.grand_total, d.get("advance_paid"), da_lap_hd)

	ncc = {}
	if d.supplier and frappe.db.exists("Supplier", d.supplier):
		s = frappe.db.get_value(
			"Supplier", d.supplier,
			["supplier_name", "tax_id", "supplier_group"], as_dict=True) or {}
		ncc = {
			"ma": d.supplier,
			"ten": s.get("supplier_name") or d.supplier,
			"mst": s.get("tax_id") or "",
			"nhom": s.get("supplier_group") or "",
			"dia_chi": _dia_chi_ncc(d.supplier),
			"tai_khoan": _tk_ncc(d.supplier),
			# v515: Uyen bi ket vi man nay chi bao "chua co so tai khoan" ma
			# khong co loi sua. Nguoi co quyen thi bay nut them ngay tai cho.
			"sua_tk": 1 if _ncc_mod().duoc_sua_tk(frappe.get_roles()) else 0,
		}

	return {
		"don": d.name,
		"ngay": str(d.transaction_date or ""),
		"tong": flt(d.grand_total),
		"da_tra_truoc": flt(d.get("advance_paid")),
		"da_lap_hd": da_lap_hd,
		"nhac_hd": nhac_hoa_don(hd, da_lap_hd) if duoc else "",
		"trang_thai": d.get("status"),
		"tien_te": d.get("currency") or "VND",
		"tran": tran,
		"lap_duoc": 1 if duoc else 0,
		"vi_sao": vi_sao,
		"ncc": ncc,
		"loai_chung_tu": list(CHUNG_TU),
	}


def _dia_chi_ncc(ma):
	try:
		lk = frappe.get_all(
			"Dynamic Link",
			filters={"link_doctype": "Supplier", "link_name": ma, "parenttype": "Address"},
			fields=["parent"], limit_page_length=3)
		for x in lk:
			a = frappe.db.get_value(
				"Address", x["parent"],
				["address_line1", "city", "state"], as_dict=True) or {}
			gom = ", ".join([v for v in (
				a.get("address_line1"), a.get("city"), a.get("state")) if v])
			if gom:
				return gom
	except Exception:
		pass
	return ""


def _ncc_mod():
	from vagabond import ncc
	return ncc


def _tk_ncc(ma):
	"""So tai khoan nhan tien cua nha cung cap, doc tu Bank Account cua ho.

	v515: truoc day tu doc Bank Account, lay dong dau tien khong theo mac
	dinh. Sau khi sua tai khoan da co phieu chi tro toi (ncc.luu_tai_khoan
	tao ban moi lam mac dinh, giu ban cu) man nay co the hien SO CU trong khi
	phieu lap ra gan SO MOI. Nay doc qua ncc._tai_khoan, cung nguon voi
	tk_mac_dinh ma phieu chi dung.
	"""
	try:
		tk = _ncc_mod()._tai_khoan(ma)
	except Exception:
		return {}
	if not tk.get("so_tk"):
		return {}
	return {"so_tk": tk["so_tk"], "ngan_hang": tk.get("ngan_hang") or "", "chu_tk": tk.get("chu_tk") or ""}


@frappe.whitelist()
def ds_nguon_tien():
	"""Cac tai khoan tien cua cong ty, tach hai nhom va goi dung ten.

	Nhom `cong_ty` la tien gui ngan hang that cua cong ty (112x). Nhom
	`tam_ung` la quy tam ung ca nhan (141x) - tra tu day nghia la ca nhan
	bo tien ra truoc va cong ty con no lai, phai di tiep duong hoan ung.
	"""
	_chan()
	ra = []
	for b in frappe.get_all(
		"Bank Account",
		filters={"is_company_account": 1},
		fields=["name", "account", "bank", "bank_account_no"],
		limit_page_length=0,
	):
		tk = b.get("account")
		if not tk:
			continue
		so_hieu = frappe.db.get_value("Account", tk, "account_number") or ""
		ra.append({
			"ma": b["name"],
			"tk_so_cai": tk,
			"so_hieu": so_hieu,
			"nhom": "tam_ung" if la_quy_tam_ung(so_hieu) else "cong_ty",
			"nhan": nhan_nguon(so_hieu, b.get("bank") or b["name"]),
			"so_tk": b.get("bank_account_no") or "",
		})
	ra.sort(key=lambda x: (x["nhom"] != "cong_ty", x["so_hieu"]))
	return {"nguon": ra}


@frappe.whitelist()
def tao_phieu(don=None, so_tien=None, nguon_tien=None, loai_chung_tu=None,
		tep=None, ghi_chu=""):
	"""Dung Payment Entry TRA TRUOC o trang thai nhap, roi giao cho ke toan.

	Khong ghi so, khong chuyen tien. Buoc ghi so nam trong workflow
	"Duyet phieu chi APP" da chay san.
	"""
	_chan()
	don = (don or "").strip()
	if not don or not frappe.db.exists(PO, don):
		frappe.throw("Chưa chọn đơn mua hàng, hoặc đơn không tồn tại.")

	d = frappe.get_doc(PO, don)
	if cint(d.docstatus) != 1:
		frappe.throw("Đơn %s chưa duyệt gửi, chưa lập phiếu trả trước được." % don)
	if (d.get("status") or "") in TT_DONG:
		frappe.throw(
			"Đơn %s đang ở trạng thái %s nên không nhận thêm khoản trả trước."
			% (don, d.get("status")))

	hd = _hoa_don([don]).get(don)
	da_lap_hd = _da_lap_hd(d, hd)
	duoc, tran, vi_sao = tran_tra_truoc(d.grand_total, d.get("advance_paid"), da_lap_hd)
	if not duoc:
		frappe.throw(vi_sao)
	hop_le, ly_do = kiem_so_tien(so_tien, tran)
	if not hop_le:
		frappe.throw(ly_do)
	tien = round(flt(so_tien), 0)

	# Nguon tien
	nguon_tien = (nguon_tien or "").strip()
	if not nguon_tien or not frappe.db.exists("Bank Account", nguon_tien):
		frappe.throw("Chưa chọn nguồn tiền để chi.")
	tk_so_cai = frappe.db.get_value("Bank Account", nguon_tien, "account")
	if not tk_so_cai:
		frappe.throw(
			"Tài khoản %s chưa gắn tài khoản sổ cái nên chưa hạch toán được. Vui lòng mở Bank Account bên Desk điền ô Account." % nguon_tien)

	# Ho so dinh kem: bat buoc, vi day la khoan tien di ra ma CHUA co hoa
	# don. Khong co bao gia hay hop dong thi khong co gi chung minh khoan
	# nay la tra truoc chu khong phai tien bien mat.
	loai_chung_tu = (loai_chung_tu or "").strip()
	if loai_chung_tu not in CHUNG_TU:
		frappe.throw(
			"Chưa chọn loại chứng từ. Chọn một trong: %s." % ", ".join(CHUNG_TU))
	if isinstance(tep, str):
		tep = frappe.parse_json(tep) if tep.strip() else []
	tep = tep or []
	if not tep:
		frappe.throw(
			"Chưa đính kèm chứng từ nào. Khoản trả trước chưa có hoá đơn nên "
			"bắt buộc phải có báo giá hoặc hợp đồng làm căn cứ.")

	pe = _dung_phieu(d, tien, tk_so_cai)
	_ghi_chu(pe, d, tien, nguon_tien, loai_chung_tu, ghi_chu)
	pe.flags.ignore_permissions = True
	pe.insert(ignore_permissions=True)

	_gan_tep(pe.name, tep)
	buoc, loi_buoc = _gui_kiem_tra(pe)
	_bao_ke_toan(pe.name, d, tien, VAI_FIN if buoc == TT_CHO_FIN else "AP Officer")

	# Cau bao phai noi DUNG buoc phieu dang nam. Ban truoc luon noi "dang cho
	# ke toan kiem tra" ke ca khi phieu con o Nháp, ma ke toan khong he thay
	# buoc Nháp - nguoi lap tuong da gui roi nen khong ai dong vao nua.
	if buoc == TT_CHO_FIN:
		nhan = ("Đã lập phiếu trả trước %s, đang chờ kế toán kiểm tra. "
			"Xem lại phiếu ở màn Hồ sơ thanh toán, chip Trả trước NCC." % pe.name)
	else:
		nhan = loi_buoc or (
			"Đã lập phiếu trả trước %s, phiếu đang ở bước %s. Nhờ người có vai "
			"AP Officer mở phiếu bấm Gửi kiểm tra." % (pe.name, buoc))

	return {
		"phieu": pe.name,
		"so_tien": tien,
		"tra_tu": pe.paid_from,
		"tra_vao": pe.paid_to,
		"don": don,
		"trang_thai": buoc,
		"da_gui": 1 if buoc == TT_CHO_FIN else 0,
		"nhan": nhan,
	}


def _gui_kiem_tra(pe):
	"""Day phieu vua lap sang buoc ke bang DUNG nut cua workflow.

	VI SAO KHONG GAN THANG `workflow_state` NUA
	-------------------------------------------
	Ban v408 (03/09/2026 19:00) dat `pe.workflow_state = TT_CHO_FIN` ngay
	truoc `insert`. Frappe soi duong duyet luc luu, va voi chung tu MOI thi
	no khong nhan bat ky buoc chuyen nao, nen nem loi:

	    "Không được phép chuyển trạng thái quy trình từ Nháp sang Chờ FIN kiểm tra"

	`tao_phieu` nem loi thi ca giao dich bi lui: khong co phieu, tep vua dinh
	cung mat. Do trung voi mo ta cua Uyen 16/09: bam "Đã hiểu" la man thoat
	ra, khong ghi nhan gi. Do tren site that: phieu CUOI CUNG lap duoc qua
	man nay la APP-26-09-050 luc 03/09 17:38, tuc mot tieng ruoi TRUOC ban
	v408. Tu do toi 16/09 khong lap duoc phieu nao.

	DAY KHONG DUOC THI GIU PHIEU, KHONG NEM LOI
	-------------------------------------------
	Phieu va chung tu dinh kem da luu xong roi. Huy sach vi mot cai nhan la
	mat viec that. `QUYEN_LAP` rong hon vai `AP Officer` cua nut nay (thu mua
	va ke toan deu lap duoc phieu), nen co that nguoi lap duoc ma khong day
	duoc. Truong hop do phieu nam o Nháp va may noi ro phai nho ai bam tiep.

	Tra ve (buoc phieu dang nam, cau can noi them neu chua day duoc).
	"""
	if not _co_o_workflow():
		return pe.get("workflow_state") or TT_NHAP, ""
	# Frappe16.27.1 frappe/model/workflow.py: apply_workflow parse_json,
	# nạp lại Document từ DB rồi trả Document MỚI. Không đọc object cũ.
	diem = "tra_truoc_gui_kiem"
	frappe.db.savepoint(diem)
	hang = {k: list(getattr(frappe.db, k)._functions) for k in
		("before_commit", "after_commit", "before_rollback", "after_rollback")}
	try:
		from frappe.model.workflow import apply_workflow

		apply_workflow(pe.as_json(), NUT_GUI)
		pe.reload()
		return pe.get("workflow_state") or TT_NHAP, ""
	except Exception:
		loi = frappe.get_traceback()
		# Chỉ lùi bước chuyển; phiếu Nháp và tệp trước điểm lưu vẫn còn.
		# Mất savepoint phải ném lỗi ra để request lùi toàn bộ, không báo đã lưu.
		frappe.db.rollback(save_point=diem)
		for k, cu in hang.items():
			getattr(frappe.db, k)._functions.clear()
			getattr(frappe.db, k)._functions.extend(cu)
		pe.reload()
		frappe.log_error(loi, "tra_truoc: gui kiem tra")
		buoc = pe.get("workflow_state") or TT_NHAP
		return buoc, (
			"Đã lập phiếu trả trước %s và đã lưu chứng từ đính kèm, nhưng máy "
			"chưa đẩy được phiếu sang bước kế. Phiếu đang ở %s. Nhờ người có "
			"vai AP Officer mở phiếu bấm Gửi kiểm tra, đừng lập lại phiếu mới."
			% (pe.name, buoc))


def _dung_phieu(d, tien, tk_so_cai):
	"""Goi dung ham ERPNext dung sau nut Tao > Phieu thanh toan tren Desk.

	`party_amount` la duong chinh thuc de ung MOT PHAN don: ERPNext tu tinh
	lai dong references, phan bo dung so tien, va giu nguyen co ung truoc.
	Tu tay dung dong references la tu viet lai doan logic nay.
	"""
	from erpnext.accounts.doctype.payment_entry.payment_entry import get_payment_entry

	# `party_amount` PHAI la so, khong duoc la chuoi. Thu that tren site
	# 21/08/2026: goi qua HTTP voi chuoi "300000" thi ERPNext no
	# `TypeError: bad operand type for abs(): 'str'` ngay trong ham cua no.
	# `tien` o tren da qua flt roi nen an toan, ghi lai de doi sau khong ai
	# nghich thanh chuoi.
	pe = get_payment_entry(
		PO, d.name, party_amount=tien, bank_account=tk_so_cai)

	# MOT NET DE BI TUONG LA LOI, DUNG "SUA":
	# ngay sau loi goi nay, dong tham chieu co total_amount BANG so tien
	# tra truoc chu khong bang gia tri don - do la cach `party_amount`
	# hoat dong. Nhung luc `insert`, `set_missing_ref_details` cua ERPNext
	# doc lai don that va dat lai dung con so.
	# Da kiem tren site that 21/08/2026, phieu APP-26-08-533: don 933.120
	# ung 300.000, sau khi luu dong tham chieu ghi total 933.120,
	# outstanding 933.120, allocated 300.000. Dung het.
	# Ket luan: KHONG dung tay vao ba o do. Cham vao la pha dung cho
	# ERPNext dang tu tinh.
	pe.posting_date = nowdate()
	pe.reference_date = nowdate()
	# Tai khoan nhan tien cua nha cung cap, doc tu MOT nguon (ncc.tk_mac_dinh)
	# de mau in Chung tu thanh toan co so tai khoan ma ke toan chuyen tien.
	if not pe.get("party_bank_account"):
		from vagabond import ncc as _ncc
		pe.party_bank_account = _ncc.tk_mac_dinh(d.supplier) or None
	# KHONG gan thang workflow_state o day. Phieu nay con MOI, ma Frappe soi
	# duong duyet ngay luc luu: chung tu moi thi no khong nhan bat ky buoc
	# chuyen nao, nen gan tay la hong ca luot lap. Phieu vao buoc ke bang
	# dung nut cua workflow, sau khi da luu. Xem `_gui_kiem_tra`.

	# Chot lai ba dieu truoc khi luu. Neu ERPNext doi cach dung phieu o phien
	# ban sau thi vo day chu khong vo lang le tren so.
	if (pe.get("payment_type") or "") != "Pay":
		frappe.throw("Máy dựng nhầm loại phiếu (%s), dừng lại." % pe.get("payment_type"))
	if (pe.get("party_type") or "") != "Supplier" or pe.get("party") != d.supplier:
		frappe.throw("Đối tác trên phiếu không khớp nhà cung cấp của đơn, dừng lại.")
	neo = [r for r in (pe.get("references") or [])
		if r.reference_doctype == PO and r.reference_name == d.name]
	if not neo:
		frappe.throw(
			"Máy không neo được phiếu vào đơn mua %s. Không lưu phiếu treo "
			"lơ lửng như vậy." % d.name)
	if flt(neo[0].allocated_amount) <= 0:
		frappe.throw("Số tiền phân bổ vào đơn bằng 0, dừng lại.")
	return pe


def _co_o_workflow():
	try:
		return bool(frappe.db.exists(
			"Workflow", {"document_type": PE, "is_active": 1}))
	except Exception:
		return False


def _ghi_chu(pe, d, tien, nguon_tien, loai_chung_tu, ghi_chu):
	"""Ghi ro tren phieu day la khoan tra truoc, va tra truoc cho cai gi."""
	them = (
		"Trả trước %s đ cho đơn mua %s (%s), tổng giá trị đơn %s đ. Khoản này "
		"KHÔNG phải chi phí: nó là tiền trả trước cho người bán, nằm bên Nợ "
		"331 cho tới khi hoá đơn về thì cấn trừ. Chứng từ kèm theo: %s. "
		"Nguồn tiền: %s."
		% (tien_vn(tien), d.name, d.get("supplier_name") or d.supplier,
			tien_vn(d.grand_total), loai_chung_tu, nguon_tien)
	)
	gc = (ghi_chu or "").strip()
	if gc:
		them += " Ghi chú người lập: %s" % gc
	# Đi qua chung_tu_tien chứ KHÔNG gán thẳng pe.remarks: ERPNext dựng lại ô
	# này trong validate và xoá mất câu của mình. Xem chung_tu_tien.dat_dien_giai.
	from vagabond.chung_tu_tien import them_dien_giai

	them_dien_giai(pe, them)


def _gan_tep(ten_phieu, tep):
	"""Gan tep da tai len vao phieu. Hong mot tep khong duoc lam hong ca phieu."""
	for t in tep:
		try:
			ma = (t or {}).get("ma")
			if not ma or not frappe.db.exists("File", ma):
				continue
			frappe.db.set_value("File", ma, {
				"attached_to_doctype": PE,
				"attached_to_name": ten_phieu,
			}, update_modified=False)
		except Exception:
			frappe.log_error(frappe.get_traceback(), "tra_truoc: gan tep loi")


def _bao_ke_toan(ten_phieu, d, tien, vai=VAI_FIN):
	"""Bao cho ke toan biet co phieu cho kiem, va giao viec dich danh.

	Khong bao gio nem loi: phieu da luu roi ma cai chuong lam hong ca thao
	tac thi mat mot viec that vi mot cai nhan.

	v604: anh Việt 18/10/2026 đưa tin nhắc việc nội bộ lên nhóm Zalo. Giữ việc
	giao (ToDo, chuông web), thêm tin Zalo "Phiếu trả trước chờ kiểm" khi phiếu
	đang chờ kế toán. Phiếu còn Nháp (giao lại thu mua) thì không báo nhóm.
	"""
	if vai != "AP Officer":
		try:
			from vagabond import kenh_zalo

			kenh_zalo.bao_hoac_ghi_loi(
				"viec", "cong_no", "Phiếu trả trước chờ kiểm: %s" % ten_phieu,
				["%s đ cho %s" % (tien_vn(tien), d.get("supplier_name") or d.supplier),
					"Theo đơn %s" % d.name],
				link=frappe.utils.get_url("/ho-so-thanh-toan"), khoa="tra-truoc-kiem:" + ten_phieu,
				nguoi="Kế toán", nguon=ten_phieu, ma_tin="kt_tra_truoc_kiem")
		except Exception as e:
			from vagabond.loi_csdl import chet_giao_dich
			if chet_giao_dich(e):
				raise
			frappe.log_error(frappe.get_traceback(), "tra_truoc: bao zalo loi")
	try:
		from vagabond import giao_viec

		nguoi = giao_viec.bo_giam_doc(giao_viec._nguoi_theo_vai({vai} if isinstance(vai, str) else vai))
		if not nguoi:
			return
		mo_ta = "%s: phiếu trả trước %s đ cho %s, đơn %s" % (
			ten_phieu, tien_vn(tien), d.get("supplier_name") or d.supplier, d.name)
		if vai == "AP Officer":
			mo_ta += "; phiếu còn Nháp, mở phiếu bấm Gửi kiểm tra; không lập lại."
		giao_viec.giao(PE, ten_phieu, nguoi, mo_ta)
	except Exception:
		frappe.log_error(frappe.get_traceback(), "tra_truoc: bao ke toan loi")


# ============================================================ NHIN THAY PHIEU
#
# Uyen 03/09/2026: lap xong phieu tra truoc thi tren app khong con thay no o
# dau nua, tren Desk thi thay. Ba chuyen chong len nhau lam ra ca do:
#
#   1. Phieu tra truoc la mot Payment Entry, khong phai mot Ho so thanh toan.
#      Man Ho so thanh toan doc DUNG mot bang la "Vagabond Ho So TT", nen no
#      khong bao gio cham toi phieu tra truoc.
#   2. Bang chip loc cua man do co nam luong luc lap (Cong no NCC, tra truoc,
#      hoan ung co HD, hoan ung khong HD, chi tu TK cong ty) nhung chi co BON
#      chip loc. Luong tra truoc lap duoc ma khong loc ra duoc.
#   3. Man Duyet phieu chi thi co thay phieu, nhung no chia tab theo VAI:
#      moi nguoi chi thay dung buoc minh phai lam. Nguoi LAP khong mang vai
#      duyet nao thi khong thay buoc nao ca.
#
# Nen phieu tra truoc phai quay ve dung cho nguoi ta di tim no: man Ho so
# thanh toan, chip rieng, nhin duoc bat ke dang o buoc nao. Duyet thi van
# duyet ben man Duyet phieu chi nhu cu, day chi la cua so nhin.

LOAI_TRA_TRUOC = "Tra truoc"

# Dich buoc cua workflow "Duyet phieu chi APP" sang ma trang thai cua man Ho
# so thanh toan, de hai loai chung tu nam chung mot danh sach ma bang chip
# trang thai van dung.
# Buoc giam doc da ky ma tien chua di. Them 03/09/2026, xem duyet_chi.py.
TT_DA_DUYET_CHI = "Đã duyệt chi - chờ chuyển tiền"

DICH_TRANG_THAI = {
	TT_NHAP: "Nhap",
	TT_CHO_FIN: "Cho ke toan",
	TT_CHO_GD: "Cho giam doc",
	# Giam doc ky xong thi phieu ve dung o "Da duyet, cho chuyen tien" cua
	# man Ho so thanh toan, KHONG con nhay thang sang "Da thanh toan".
	# Anh Viet 03/09/2026: *"giam doc duyet la moi duyet chi thoi"*.
	TT_DA_DUYET_CHI: "Da duyet",
	TT_DA_GHI_SO: "Da thanh toan",
	TT_TRA_LAI: "Tu choi",
}

# Buoc chua ket thuc: tien chua di ra, phieu con phai co nguoi dung tay vao.
TT_CON_TREO = (TT_NHAP, TT_CHO_FIN, TT_CHO_GD, TT_DA_DUYET_CHI, TT_TRA_LAI)


def dich_buoc(buoc):
	"""Buoc workflow cua phieu chi -> ma trang thai man Ho so thanh toan. THUAN.

	Buoc la khong biet thi tra "Nhap": tha xep nham vao nhom nhap con hon
	lam ro mot dong khong thuoc nhom nao roi no bien mat khoi moi chip.
	"""
	return DICH_TRANG_THAI.get(str(buoc or "").strip(), "Nhap")


def con_treo(buoc):
	"""Phieu nay con phai co nguoi xu ly khong. THUAN."""
	return str(buoc or "").strip() in TT_CON_TREO


def neo_don_mua(dong_tham_chieu):
	"""Gom dong tham chieu Payment Entry thanh don mua va hoa don da can tru. THUAN.

	Tra ve {phieu: {"don": [don mua], "hd": [hoa don mua da can tru]}}.

	Chi Dung bao 15/12/2026: phieu tra truoc noi hoa don xong thi mat khoi
	man Ho so thanh toan, ca chip Tra truoc NCC lan Tat ca. Ly do: khi hoa
	don mua keo khoan ung truoc vao can tru, ERPNext v16
	(`accounts.utils.update_reference_in_payment_entry`) tru het so phan bo
	cua dong tro vao DON MUA, xoa dong do (`clear_unallocated_reference_
	document_rows`), va them dong moi tro vao HOA DON MUA, ghi don goc o
	`advance_voucher_type`/`advance_voucher_no`. Truoc day ham nay chi doc
	dong `reference_doctype = Purchase Order` nen phieu da can tru het khong
	con neo nao va roi khoi danh sach.

	Nen don mua lay tu CA HAI cho: dong con tro thang vao don mua (chua can
	tru, hoac can tru mot phan) va dong da can tru mang dau don goc. Phieu
	khong co dong nao dinh toi don mua (phieu tra cong no thuong) van bi bo.
	"""
	ra = {}
	for r in dong_tham_chieu or []:
		g = r.get
		cha = g("parent")
		if not cha:
			continue
		muc = ra.setdefault(cha, {"don": [], "hd": []})
		don = None
		if g("reference_doctype") == PO:
			don = g("reference_name")
		elif g("advance_voucher_type") == PO:
			don = g("advance_voucher_no")
			hd = g("reference_name")
			if hd and hd not in muc["hd"]:
				muc["hd"].append(hd)
		if don and don not in muc["don"]:
			muc["don"].append(don)
	return {k: v for k, v in ra.items() if v["don"]}


# Dấu `_ghi_chu` ghi vào diễn giải mọi phiếu trả trước lập trên app:
# "Trả trước 3.650.000 đ cho đơn mua DMH-... (Tên NCC), ...".
DAU_DON_MUA = re.compile(r"Trả trước [\d.,]+ đ cho đơn mua (\S+) \(")


def don_mua_dien_giai(dien_giai):
	"""Đơn mua ghi trong diễn giải phiếu trả trước, không có thì None. THUẦN.

	Chị Dung báo 16/12/2026 (APP-261210-000219): gỡ hoá đơn khỏi phiếu trả
	trước (UnReconcile trên Desk, hay nút Gỡ của app, cùng đi qua
	`accounts.utils.remove_ref_doc_link_from_pe`) thì ERPNext v16 xoá dòng
	hoá đơn và CHỈ trả lại dòng đơn mua khi dòng đó có payment_request. Phiếu
	trả trước của app không đi qua payment request nên phiếu mất hết dòng
	tham chiếu, không còn neo nào vào đơn mua. Diễn giải thì giữ nguyên, nên
	đây là neo dự phòng. Chỉ là chữ người sửa được: nơi gọi phải kiểm đơn
	mua có thật, đã duyệt, đúng nhà cung cấp và công ty (`neo_du_phong`).
	"""
	chu = unicodedata.normalize("NFC", " ".join(str(dien_giai or "").split()))
	m = DAU_DON_MUA.search(chu)
	return m.group(1).rstrip(",.;") if m else None


def neo_du_phong(neo, phieu, don_hop_le, dong_tham_chieu):
	"""Thêm neo cho phiếu trả trước đã mất dòng đơn mua. THUẦN.

	`neo`: kết quả `neo_don_mua`. `phieu`: [{name, party, company, remarks}].
	`don_hop_le`: {tên đơn mua: (nhà cung cấp, công ty)} chỉ gồm đơn đã duyệt.
	`dong_tham_chieu`: dòng tham chiếu của các phiếu, như `neo_don_mua` nhận.
	Phiếu đã có neo thì giữ nguyên. Phiếu chưa có neo mà diễn giải trỏ tới một
	đơn hợp lệ cùng nhà cung cấp, cùng công ty thì nhận; hoá đơn đã nối là mọi
	dòng trỏ vào hoá đơn mua đang còn trên phiếu (nối lại sau khi gỡ thì ERPNext
	không ghi dấu đơn gốc nữa).
	"""
	ra = dict(neo or {})
	for p in phieu or []:
		g = p.get
		ten = g("name")
		if not ten or ra.get(ten):
			continue
		don = don_mua_dien_giai(g("remarks"))
		if not don or don not in (don_hop_le or {}):
			continue
		if tuple(don_hop_le[don]) != (g("party"), g("company")):
			continue
		hd = []
		for r in dong_tham_chieu or []:
			if (r.get("parent") == ten and r.get("reference_doctype") == "Purchase Invoice"
					and r.get("reference_name") and r.get("reference_name") not in hd):
				hd.append(r.get("reference_name"))
		ra[ten] = {"don": [don], "hd": hd, "du_phong": 1}
	return ra


def don_hop_le(ten_don):
	"""{đơn mua: (nhà cung cấp, công ty)} cho các đơn đã duyệt trong danh sách."""
	ten_don = sorted({x for x in ten_don or [] if x})
	if not ten_don:
		return {}
	return {r.name: (r.supplier, r.company) for r in frappe.get_all(
		PO, filters={"name": ["in", ten_don], "docstatus": 1},
		fields=["name", "supplier", "company"], limit_page_length=0)}


def neo_phieu(pe):
	"""Neo đơn mua của MỘT phiếu chi (doc). Trả {"don", "hd"} hoặc None.

	Một nguồn cho màn phiếu chi (coc_app.tra_truoc_xem) và đính UNC sau
	(duyet_chi.dinh_unc_sau), cùng luật với danh sách `gom_phieu`.
	"""
	if (pe.get("payment_type") or "") != "Pay" or (pe.get("party_type") or "") != "Supplier":
		return None
	dong = [{"parent": pe.name, "reference_doctype": r.get("reference_doctype"),
		"reference_name": r.get("reference_name"),
		"advance_voucher_type": r.get("advance_voucher_type"),
		"advance_voucher_no": r.get("advance_voucher_no")} for r in pe.get("references") or []]
	neo = neo_don_mua(dong)
	if not neo.get(pe.name):
		ph = [{"name": pe.name, "party": pe.get("party"), "company": pe.get("company"),
			"remarks": pe.get("remarks")}]
		neo = neo_du_phong(neo, ph, don_hop_le([don_mua_dien_giai(pe.get("remarks"))]), dong)
	return neo.get(pe.name)


@frappe.whitelist()
def ds_phieu(so_ngay=90, tu=None, den=None, tu_khoa=""):
	"""Cua ngo cho app goi thang. Quyen giong quyen lap phieu tra truoc."""
	_chan()
	return gom_phieu(so_ngay=so_ngay, tu=tu, den=den, tu_khoa=tu_khoa)


def gom_phieu(so_ngay=90, tu=None, den=None, tu_khoa="", cong_ty=None, chi_doc=False):
	"""Danh sach phieu TRA TRUOC cho nha cung cap, dang de man Ho so TT ghep vao.

	KHONG tu kiem quyen. Ham nay duoc `ho_so_tt.danh_sach` goi lai, ma man do
	mo cho ca ke toan lan giam doc - hai vai khong nam trong tap lap phieu
	tra truoc. Bat quyen lap o day thi ke toan mo man Ho so thanh toan la
	loi ngay, mat luon ca danh sach ho so that. Cho goi dat quyen truoc.

	Loc `party_type = "Supplier"` chu khong chi loc `payment_type = "Pay"`:
	phieu hoan tien cho KHACH cung la phieu chi, va no da tung lot vao man
	Duyet phieu chi mot lan roi (anh Viet 22/08/2026). Tra truoc thi luon
	tro vao nha cung cap.

	Neo vao don mua la dieu kien thu hai: chi phieu nao co dong tham chieu
	tro vao mot Purchase Order moi la tra truoc. Phieu tra cong no thuong tro
	vao hoa don mua.
	"""
	from frappe.utils import add_days, getdate

	if tu and den:
		loc_ngay = ["between", [str(tu), str(den)]]
	else:
		loc_ngay = [">=", add_days(nowdate(), -int(so_ngay or 90))]

	ds = frappe.get_all(
		PE,
		filters={
			"payment_type": "Pay",
			"party_type": "Supplier",
			"docstatus": ["<", 2],
			"posting_date": loc_ngay,
			**({"company": cong_ty} if cong_ty is not None else {}),
		},
		fields=[
			"name", "posting_date", "party", "party_name", "paid_amount",
			"workflow_state", "owner", "remarks", "creation", "company",
		],
		order_by="posting_date desc, creation desc",
		limit_page_length=0,
	)
	if not ds:
		return []

	# Chi giu phieu CO neo vao don mua hang. Mot truy van cho ca danh sach.
	# Doc ca dong da can tru hoa don (advance_voucher_*), xem `neo_don_mua`.
	dong = frappe.get_all(
		"Payment Entry Reference",
		filters={"parent": ["in", [x.name for x in ds]]},
		fields=[
			"parent", "reference_doctype", "reference_name",
			"advance_voucher_type", "advance_voucher_no",
		],
		order_by="idx asc",
		limit_page_length=0,
	)
	if cong_ty is not None:
		dong = [r for r in dong if
			(r.reference_doctype not in (PO, "Purchase Invoice") or frappe.db.get_value(r.reference_doctype, r.reference_name, "company") == cong_ty)
			and (r.advance_voucher_type != PO or frappe.db.get_value(PO, r.advance_voucher_no, "company") == cong_ty)]
	neo = neo_don_mua(dong)
	# Phiếu trả trước bị gỡ hoá đơn mất dòng đơn mua: nhận lại theo diễn giải,
	# đơn phải có thật và đúng nhà cung cấp (xem `don_mua_dien_giai`).
	mat_neo = [x for x in ds if not neo.get(x.name)]
	if mat_neo:
		neo = neo_du_phong(neo, mat_neo,
			don_hop_le([don_mua_dien_giai(x.remarks) for x in mat_neo]), dong)

	hom_nay = getdate(nowdate())
	q = (tu_khoa or "").strip().lower()
	ra = []
	for x in ds:
		n = neo.get(x.name)
		if not n or not n["don"]:
			continue
		don, hd = n["don"], n["hd"]
		if q and q not in ((x.name or "") + " " + (x.party_name or "") + " "
				+ " ".join(don + hd)).lower():
			continue
		ma_tt = dich_buoc(x.workflow_state)
		ra.append({
			"name": x.name,
			"ma": x.name,
			"la_phieu_chi": 1,
			"loai": LOAI_TRA_TRUOC,
			"ngay": str(x.posting_date or ""),
			"nha_cung_cap": x.party,
			"ten_ncc": x.party_name or x.party,
			"trang_thai": ma_tt,
			"buoc_phieu_chi": x.workflow_state or TT_NHAP,
			"tong_tien": flt(x.paid_amount),
			"da_tra": 0.0,
			"da_tam_ung": 0.0,
			"con_lai": flt(x.paid_amount),
			"so_hd": len(don),
			"don_mua": don,
			# Hoa don mua da can tru vao phieu nay: man bat chip "Da noi
			# hoa don" cho dong nay thay vi de no bien mat.
			"hoa_don_da_noi": hd,
			"so_da_noi_hoa_don": len(hd),
			"han_tra_som_nhat": None,
			"tre_ngay": 0,
			"co_unc": 0,
			"email_da_gui": 0,
			"nguoi_tao": x.owner,
			"ghi_chu": "" if chi_doc else (x.remarks or ""),
			# So ngay phieu nam cho, tinh tu ngay lap. Phieu tra truoc khong
			# co han tra nao ca - no la tien di truoc - nen cai dang lo la
			# nam cho bao lau chu khong phai tre han bao nhieu.
			"cho_ngay": (hom_nay - getdate(x.posting_date)).days
				if x.posting_date and con_treo(x.workflow_state) else 0,
		})
	return ra
