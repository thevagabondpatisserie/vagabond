"""Tra hang va hoan tien cho khach.

Chot voi anh Viet va chi Dung 16/08/2026.

Vi sao boc lai nut Return cua ERPNext chu khong viet lai tu dau
--------------------------------------------------------------
ERPNext da co san hoa don tra hang (is_return, return_against) va no dung
ve ke toan. Viet lai tu dau la tu de ra mot he ke toan thu hai chay song
song, va hai he do se lech nhau vao mot ngay khong ai doan truoc.

Nhung de nguyen thi thieu ba thu ma nghiep vu banh can:
  1. No tra hang ve DUNG KHO DA XUAT. Nghia la cai banh khach tra vi di
     ung se nam trong kho ban va duoc ban lai cho nguoi tiep theo. Voi
     nganh banh day khong phai loi so sach, day la chuyen co the lam ai
     do nhap vien.
  2. No khong hoi ly do.
  3. No khong biet gi ve so diem.

Nen ham o day lam ba viec do, roi giao phan ke toan lai cho ERPNext.

Dong tien (chi Dung chot 16/08/2026)
------------------------------------
Tien hoan cho khach di THANG tu tai khoan ngan hang cong ty (MB Bank),
KHONG di qua quy tam ung OCB nua. Ly do: quy OCB tro vao tai khoan 1411
Tam ung ca nhan, nen hoan tien qua do thi moi lan tra khach mot cai banh
hong lai thanh "anh Viet tam ung them mot khoan", va sau mot nam so du
1411 phinh len bang nhung thu khong phai tam ung.

Phieu chi de o trang thai NHAP. May khong ghi so ho: luc do tien chua that
su chuyen di. Ke toan mo phieu, chuyen khoan that, dinh kem uy nhiem chi,
roi moi ghi so.
"""

import base64
import json
import re

import frappe
from frappe.utils import add_days, cint, flt, now_datetime, nowdate

from vagabond import ten_ho_so as ths
from vagabond import so_don_erp_thuan
from vagabond.lib import cfg, sdt

from vagabond.bo_loc_luu import dieu_kien

DT = "Vagabond Hoan Tien"
SI = "Sales Invoice"
PE = "Payment Entry"

TEN_KHO_HUY = "Kho Hàng Hủy"
# Cu phap noi dung chuyen khoan, anh Viet chot 16/08/2026.
#
# Doi tu "HT <ma>" sang chuoi day du: dong sao ke ngan hang chi co mot o
# noi dung, va do la thu duy nhat ke toan doc duoc sau ba thang. "HT" thi
# ngan gon nhung khong ai doan ra la gi; "THE VAGABOND HOAN TIEN" thi
# nhin phat biet ngay.
TIEN_TO_CK = "THE VAGABOND HOAN TIEN"

LY_DO = ("Khach doi y", "Banh hong", "Di ung", "Giao sai mon", "Giao tre", "Khac")

# Ly do nao thi hang chac chan KHONG dung lai duoc nua. Ca sau nay deu vao
# kho huy het, nhung ba ly do nay con dung de bao cao ty le hong cho bep.
LY_DO_HONG = {"Banh hong", "Di ung", "Giao sai mon"}

# --------------------------------------------------- tien nop thua
#
# Anh Viet 18/08/2026: *"anh nho em thiet ke luon 1 nut rieng ke ben nut
# Hoan tien do la nut Chuyen lai cho khach thanh toan du... cung co nhieu
# truong hop nhu vay, vi du khach chuyen bao gom ca tien ship nhung ma sau
# do doi y muon den tiem pickup, can chuyen lai cho khach phan tien ship bi
# du ra"*.
#
# VI SAO PHAI TACH RIENG KHOI LUONG HOAN TIEN
#
# Luong hoan tien hien co duoc dung cho TRA HANG: khach tra banh ve, minh
# tra tien lai, doanh thu phai khu di dung phan hang quay ve. Voi ca do thi
# lap hoa don tra hang la dung.
#
# Tien nop thua khong phai tra hang. Khach nhan du hang, gia dung, doanh
# thu dung. Khach chi chuyen du tien. Khoan du do la tien minh GIU HO khach
# va phai tra lai, khong phai doanh thu bi khu.
#
# Ca 91433 ngay 18/08/2026 la vi du: khach dat banh 18cm chuyen 1.100.000,
# bep thieu nguyen lieu nen xin doi xuong 16cm con 915.000, hoa don dien tu
# 10609 da xuat DUNG 915.000. Neu chay duong tra hang thi so ghi doanh thu
# 730.000 trong khi to hoa don ghi 915.000, lech dung 185.000, va tu do
# sinh ra ap luc di sua mot to hoa don DANG DUNG cho khop mot con so DANG
# SAI. Anh Viet da tu choi phieu do va chuyen sang duong nay.
LY_DO_DU = (
	"Doi size nho hon",
	"Khach tu den lay, khong giao",
	"Bo bot mon",
	"Chuyen du tien",
	"Khac",
)

LOAI_TRA_HANG = "Tra hang"
LOAI_TIEN_DU = "Tien nop thua"

# --------------------------------------------------- huy don chua ghi so
#
# Anh Viet 21/08/2026: khach chot banh, chuyen tien, hai ba tieng sau bao
# huy. Hoa don moi o dang nhap nen khong co gi de dinh vao phieu hoan tien.
#
# VI SAO PHAI CO CUA RIENG, KHONG DUNG LAI HAI CUA CU
#
# Ca hai luong cu deu neo vao mot hoa don DA GHI SO. `_kiem_tra_duoc` tu
# choi thang moi hoa don docstatus khac 1, va cau tu choi la "Bill chua ghi
# so thi sua hoac huy thang la duoc". Cau do dung khi chua co dong nao chay
# qua, nhung o day tien khach DA VE that. Huy thang thi con lai mot khoan
# tien vao khong chung tu va mot khoan tien ra khong chung tu.
#
# CAI BAY THAT SU KHONG NAM O KE TOAN, NO NAM O DONG HO
#
# `ban_hang.tu_ghi_so_cuoi_ngay` chay khoang 23:00 moi ngay, quet don
# Pancake con nhap va TU GHI SO nhung don da du dieu kien, roi phat hanh
# hoa don dien tu luon. "Du dieu kien" chinh la chuyen khoan va SePay da
# thay du tien - dung cai don nay. No chi chua ra don co co `vgb_huy`.
#
# Nen viec dau tien cua `tao_huy_nhap` khong phai lap phieu, ma la DANH DAU
# HUY cai don nhap do. Danh dau truoc, lap phieu sau. Lam nguoc lai ma buoc
# sau hong thi con lai mot don chua danh dau, va toi 23:00 no thanh mot to
# hoa don dien tu da gui co quan thue cho cai banh chua bao gio lam - dung
# vung cam anh Viet chot 13/08.
LOAI_HUY_NHAP = "Huy don chua ghi so"

# Don Pancake DA HUY ma chua bao gio ve ERPNext. Khac han LOAI_HUY_NHAP: ca
# kia con mot hoa don nhap de bam vao, ca nay khong co gi ca. Xem dau tep
# vagabond/don_huy.py.
LOAI_HUY_PANCAKE = "Huy don Pancake"

LY_DO_HUY = (
	"Khach doi y",
	"Khach dat nham ngay",
	"Bep khong kip lam",
	"Het nguyen lieu",
	"Trung don",
	"Khac",
)

# Chu tieng Viet cho hai o Select. Chi dung khi XUAT RA cho nguoi doc (tep
# Excel cua chi Dung); trong co so du lieu van la chuoi khong dau, vi doi
# gia tri Select la phai chay len toan bo du lieu cu.
NHAN_LOAI_HOAN = {
	"": "Trả hàng",
	LOAI_TRA_HANG: "Trả hàng",
	LOAI_TIEN_DU: "Tiền nộp thừa",
	LOAI_HUY_NHAP: "Huỷ đơn chưa ghi sổ",
	LOAI_HUY_PANCAKE: "Huỷ đơn Pancake",
}
NHAN_TRANG_THAI = {
	"Cho chi": "Chờ chi",
	"Da chi": "Đã chi",
	"Da doi soat": "Đã đối soát",
	"Hoan thanh": "Hoàn thành",
	"Da huy": "Đã huỷ / Từ chối",
}


def _tien_vn(v):
	"""So tien dang nguoi Viet doc duoc: 1234567 -> "1.234.567".

	Ham nay dang duoc goi o BA cho trong tep tu truoc ma CHUA BAO GIO duoc
	dinh nghia. Hai cho nam trong nhanh bao loi nen khong ai vap; cho thu
	ba nam giua luong sinh chung tu cua phieu tien nop thua, va no da no
	that ngay 19/08/2026 voi phieu HT-2026-00899:

	    NameError: name '_tien_vn' is not defined

	Hau qua khong dung o mot dong bao loi xau. Xem ghi chu trong doi_soat().
	"""
	try:
		return "{:,.0f}".format(float(v or 0)).replace(",", ".")
	except Exception:
		return str(v)


def tran_tien_du(da_nhan, tong_don):
	"""So tien du toi da duoc phep chuyen lai. THUAN.

	Tra ve (duoc, tran, cau_nhac). Tran chinh la phan khach chuyen VUOT
	tong don. Chan cung o may chu chu khong tin o nhap tren man (QT-19).

	Vi sao khong lay tran bang tong don nhu luong tra hang: tra hang thi
	toi da tra lai ca don, con tien du thi toi da chi bang dung phan du.
	Cho vuot qua la chi mot khoan chua bao gio nhan duoc.
	"""
	nhan, tong = flt(da_nhan), flt(tong_don)
	du = round(nhan - tong, 0)
	if tong <= 0:
		return False, 0.0, "Đơn này tổng tiền bằng 0 nên không tính được phần dư."
	if du <= 0.5:
		return False, 0.0, (
			"Đơn này chưa nhận dư đồng nào: đã nhận %s đ, đơn %s đ. Nếu khách "
			"trả hàng thì dùng nút Hoàn tiền, còn nếu tiền vừa về mà máy chưa "
			"thấy thì chờ đối soát rồi mở lại màn này."
			% (_tien_vn(nhan), _tien_vn(tong))
		)
	return True, du, ""


def tran_huy_nhap(da_nhan, tong_don):
	"""So tien toi da duoc tra lai khi huy mot don CHUA GHI SO. THUAN.

	Tra ve (duoc, tran, cau_nhac).

	Tran la so tien THAT SU DA NHAN, khong phai tong don. Hai con so nay
	khac nhau o ca khach dat coc mot phan: don 2.000.000 ma khach moi chuyen
	500.000 thi huy don chi duoc tra lai 500.000. Lay tong don lam tran o
	day la mo duong chi ra mot khoan chua bao gio nhan duoc.

	Chua thay dong nao ve thi KHONG lap phieu. Khong co tien vao thi khong
	co gi de tra, va cai can lam chi la bam Huy don.
	"""
	nhan, tong = flt(da_nhan), flt(tong_don)
	if nhan <= 0.5:
		return False, 0.0, (
			"Máy chưa thấy đồng nào về cho đơn này nên chưa có gì để hoàn. Nếu chỉ "
			"cần huỷ đơn thì bấm nút Huỷ đơn là đủ. Còn nếu chắc chắn khách đã "
			"chuyển thật mà máy không thấy, mở màn Đối soát kiểm lại trước, đừng "
			"lập phiếu chi khi chưa biết tiền có về hay không."
		)
	if tong > 0 and nhan > tong + 0.5:
		# Khach chuyen vuot roi huy: van tra lai DUNG so da nhan, ca phan
		# vuot. Ghi lai o day de nguoi doc sau khong tuong la bo sot.
		return True, round(nhan, 0), ""
	return True, round(nhan, 0), ""


# ------------------------------------- v667 tiền OnePay cho phiếu nộp thừa
#
# Loan Anh 17/11/2026, đơn Pancake 97790 (HDB-26-11-03188, 770.000 đ): khách
# trả OnePay 1.650.000 đ ở đơn cũ 97615 (2 bánh), huỷ 1 bánh thì bánh còn lại
# sang số đơn mới. Nút "Chuyển lại tiền dư" chỉ đếm chuyển khoản SePay nên
# thấy dư 0 đ. Anh Việt chốt: tiền OnePay chỉ tính khi BẢNG KÊ OnePay đã về
# (dòng đối soát), nối theo số đơn; đơn bị đổi số thì Sales chọn đơn cũ.

def so_don_hop_le(v):
	"""Số đơn Pancake người gõ: chỉ chữ số, bỏ số 0 đầu; khác thì rỗng. THUẦN."""
	x = re.sub(r"\s+", "", str(v or "")).lstrip("#")
	if so_don_erp_thuan.la_ma(x):
		return x.upper()
	return x.lstrip("0") if x.isdigit() and x.strip("0") else ""


# Dòng bảng kê OnePay tính vào tiền khách đã trả: mua và hoàn (hoàn mang số âm).
LOAI_ONEPAY = ("ban", "hoan")


def dong_hieu_luc(dong, nguon_tu_choi=()):
	"""Dòng bảng kê còn hiệu lực để tính tiền. THUẦN. Bỏ dòng "Đã thay" (bản
	đọc cũ vendor đã sửa, giữ làm vết; bản thay mang cùng giao dịch) và dòng
	của tệp giám đốc đã từ chối (Codex #580 vòng 2), để một giao dịch chỉ tính
	một lần, giống mọi truy vấn "đã dùng" của Đối soát."""
	from vagabond.doi_soat_khop import DA_THAY

	bo = {str(x) for x in nguon_tu_choi or () if x}
	return [d for d in dong or [] if d.get("trang_thai_khop") != DA_THAY
		and not (d.get("nguon") and str(d.get("nguon")) in bo)]


def tien_onepay_cua_don(cac_so, dong, si_name):
	"""Tiền OnePay đã về cho một hoá đơn, từ các dòng bảng kê. THUẦN.

	cac_so: các số đơn Pancake của hoá đơn (số của chính nó và số đơn cũ đã
	chọn). Dòng nào mang số đơn trong đó, hoặc kế toán đã nối vào chính hoá
	đơn này, thì tính; dòng đã nối vào hoá đơn KHÁC thì không (tiền của đơn
	khác). Trả (tổng, các mã giao dịch)."""
	from vagabond.doi_soat_khop import cac_dang_so_don, so_don_dong_onepay

	so = {y for x in cac_so or [] for y in cac_dang_so_don(x)}
	tong, ma = 0.0, []
	for d in dong_hieu_luc(dong):
		noi = str(d.get("sales_invoice") or "").strip()
		if noi and noi != si_name:
			continue
		if noi == si_name or so_don_dong_onepay(d) in so:
			tong += flt(d.get("tien_hang"))
			ma.append(str(d.get("ma_tham_chieu") or ""))
	return round(tong, 0), ma


def cung_khach(sdt_a, sdt_b):
	"""Hai số điện thoại là một khách (so 9 số cuối). Thiếu một bên thì KHÔNG. THUẦN."""
	a, b = re.sub(r"\D", "", str(sdt_a or "")), re.sub(r"\D", "", str(sdt_b or ""))
	return len(a) >= 9 and len(b) >= 9 and a[-9:] == b[-9:]


def _so_don_cua_si(si):
	from vagabond.doi_soat_khop import so_don_pancake

	return so_don_pancake(si.get("custom_pancake_display_id"), si.get("remarks"))


def _dong_onepay(cac_so, si_name, cong_ty=None):
	"""Dòng bảng kê OnePay mang các số đơn này hoặc đã nối vào hoá đơn này: cả
	giao dịch mua (loai "ban") lẫn hoàn qua OnePay (loai "hoan", số âm), để tiền
	còn giữ của khách là số RÒNG (Codex #580). Đọc đủ, không giới hạn số dòng."""
	from vagabond.doi_soat_khop import DA_THAY
	from vagabond.doi_soat_vendor import DT_DONG, DT_NGUON, gan_so_don_web, ma_onepay_don_web

	if not frappe.db.exists("DocType", DT_DONG):
		return []
	truong = ["name", "ma_tham_chieu", "tien_hang", "sales_invoice", "ngay", "trang_thai_khop", "nguon"]
	ra, thay = [], set()
	loc = [{"sales_invoice": si_name}] + [{"ma_tham_chieu": ["like", "%%O%sT%%" % s]} for s in cac_so if s]
	# v740 (Loan Anh 08/12/2026, đơn 99272): khách trả thẻ ngay trên web thì
	# bảng kê mang mã đơn web DW...-<lần>, không mang số đơn Pancake.
	loc += [{"ma_tham_chieu": ["like", t + "%"]} for t in ma_onepay_don_web(cac_so)]
	for f in loc:
		f.update({"vendor": "OnePay", "loai": ["in", list(LOAI_ONEPAY)], "trang_thai_khop": ["!=", DA_THAY]})
		if cong_ty is not None:
			f["company"] = cong_ty
		for r in frappe.get_all(DT_DONG, filters=f, fields=truong, limit_page_length=0):
			if r.name not in thay:
				thay.add(r.name)
				ra.append(r)
	nguon = sorted({str(r.get("nguon")) for r in ra if r.get("nguon")})
	if cong_ty is not None and nguon:
		hop = set(frappe.get_all(DT_NGUON, filters={"name": ["in", nguon], "company": cong_ty}, pluck="name", limit_page_length=0))
		ra = [r for r in ra if r.get("nguon") in hop]
		nguon = sorted(hop)
	tu_choi = frappe.get_all(DT_NGUON, filters={"name": ["in", nguon], "duong_vao": "Từ chối"},
		pluck="name", limit_page_length=0) if nguon else []
	return gan_so_don_web(dong_hieu_luc(ra, tu_choi))


def _onepay_da_ve(si, don_cu="", cong_ty=None):
	"""(tổng tiền OnePay đã về theo bảng kê, các mã) cho hoá đơn này."""
	cac_so = [x for x in (_so_don_cua_si(si), so_don_hop_le(don_cu)) if x]
	try:
		return tien_onepay_cua_don(cac_so, (_dong_onepay(cac_so, si.name, cong_ty=cong_ty) if cong_ty is not None else _dong_onepay(cac_so, si.name)), si.name)
	except Exception:
		frappe.log_error(frappe.get_traceback(), "hoan_tien: doc bang ke OnePay")
		return 0.0, []


def nguon_tien(si, don_cu="", cong_ty=None):
	"""Tiền khách đã trả cho đơn theo từng nguồn. MỘT nguồn cho màn xem, lúc lập phiếu, màn kế toán và phần soát phiếu:
	SePay, OnePay theo bảng kê, v1239 thêm quẹt thẻ theo báo cáo máy cà thẻ và tiền mặt quầy ghi (Sales báo
	30/12/2026: khách quẹt thẻ dư mà nút Chuyển lại tiền dư báo đã nhận 0 đ)."""
	from vagabond import soat_hoan_tien as soat

	kw = {"cong_ty": cong_ty} if cong_ty is not None else {}
	ra = {"sepay": flt(_tien_da_nhan(si, **kw)), "onepay": flt(_onepay_da_ve(si, don_cu, **kw)[0]), "the": flt(soat.tien_the(si, **kw))}
	ra["tien_mat"] = flt(soat.tien_mat(si, sum(ra.values())))
	return ra


def _tien_da_nhan_tien_du(si, don_cu="", cong_ty=None):
	"""Tổng tiền khách đã trả cho đơn, dùng cho phiếu NỘP THỪA (nguon_tien)."""
	return round(sum((nguon_tien(si, don_cu, cong_ty=cong_ty) if cong_ty is not None else nguon_tien(si, don_cu)).values()), 0)


def _sdt_don_pancake(ma_don):
	"""Số điện thoại khách của một đơn Pancake, đọc thẳng từ Pancake. Không đọc
	được thì ném lỗi (không đoán)."""
	from vagabond import thanh_toan
	from vagabond.lib import key

	c = cfg()
	k = key(c, "pancake_api_key")
	if not (k and c.pancake_shop_id):
		frappe.throw("Chưa điền khoá Pancake nên chưa kiểm được đơn cũ.")
	o = thanh_toan._don_pancake(c, k, ma_don)
	if not o:
		frappe.throw("Không tìm thấy đơn %s bên Pancake. Kiểm lại số đơn cũ." % ma_don)
	return (o.get("shipping_address") or {}).get("phone_number") or o.get("bill_phone_number") or ""


def _dmy_vn(v):
	m = re.match(r"^(\d{4})-(\d{2})-(\d{2})", str(v or ""))
	return "%s/%s/%s" % (m.group(3), m.group(2), m.group(1)) if m else ""


def cau_chinh_don(so, onepay, tong_don, ngay_moi=None):
	"""THUẦN (v728): câu cho Sales khi khách trả OnePay ngay trên đơn này (đổi món, đổi
	size trên cùng đơn) mà máy chưa thấy phần dư. Tiền OnePay chỉ tính khi bảng kê
	OnePay về (anh Việt chốt v667), nên chưa có bảng kê thì nói chờ, có rồi thì nói số."""
	if flt(onepay) > 0.5:
		return ("Bảng kê OnePay đã ghi %s đ cho đơn %s, không vượt tổng đơn %s đ nên không có phần dư. "
			"Khách đã được hoàn một phần qua OnePay thì không lập phiếu nữa; còn thấy lệch thì báo Kế toán kiểm bảng kê."
			% (_tien_vn(onepay), so, _tien_vn(tong_don)))
	moi = (" Bảng kê mới nhất máy đã đọc tới ngày %s." % _dmy_vn(ngay_moi)) if _dmy_vn(ngay_moi) else ""
	return ("Tiền OnePay của đơn %s chưa có trong bảng kê OnePay nên máy chưa tính được phần dư.%s "
		"Khách đổi món, đổi size ngay trên đơn này thì không cần gõ số đơn: khi bảng kê có đơn này về, "
		"mở lại Chuyển lại tiền dư là thấy phần dư." % (so, moi))


def _ngay_bang_ke_onepay():
	"""Ngày giao dịch mới nhất trong bảng kê OnePay máy đã đọc. Không đọc được thì None."""
	try:
		from vagabond.doi_soat_vendor import DT_DONG

		r = frappe.db.sql("select max(ngay) from `tab%s` where vendor='OnePay'" % DT_DONG)
		return str(r[0][0]) if r and r[0] and r[0][0] else None
	except Exception:
		frappe.log_error(frappe.get_traceback(), "hoan_tien: doc ngay bang ke OnePay")
		return None


def _kiem_don_cu(si, don_cu, khoa=False):
	"""Số đơn cũ Sales chọn có dùng được cho hoá đơn này không. Ném lỗi nói rõ."""
	so = so_don_hop_le(don_cu)
	if not so:
		frappe.throw("Số đơn cũ chỉ gồm chữ số, ví dụ 97615.")
	if so == _so_don_cua_si(si):
		# v728 (Loan Anh 07/12/2026): đổi size ngay trên đơn rồi chuyển lại tiền dư,
		# gõ số của chính đơn. Nói rõ vì sao máy chưa thấy dư và khi nào mở lại được.
		frappe.throw(cau_chinh_don(so, _onepay_da_ve(si)[0], flt(si.grand_total), _ngay_bang_ke_onepay()))
	# Đơn cũ còn hoá đơn của chính nó thì tiền thuộc về hoá đơn đó. Số đơn đọc
	# đúng một cách với đối soát (ô số đơn, hoá đơn cũ thì ghi chú), Codex #580.
	hd = _hoa_don_cua_don(so, si.name)
	if hd:
		frappe.throw("Đơn %s còn hoá đơn %s của chính nó, tiền OnePay của đơn đó thuộc hoá đơn ấy."
			% (so, hd[0]))
	# Một khoản OnePay chỉ được trả lại một lần. Lúc lập phiếu (khoa) thì đọc
	# khoá, thấy cả phiếu lần bấm khác vừa ghi.
	if co_o_don_tra_tien():
		cu = frappe.db.sql("select name, hoa_don from `tab%s` where don_tra_tien=%%s and trang_thai!='Da huy' "
			"limit 1%s" % (DT, " for update" if khoa else ""), (so,), as_dict=True)
		if cu:
			frappe.throw("Tiền OnePay của đơn %s đã dùng cho phiếu %s (hoá đơn %s)." % (so, cu[0].name, cu[0].hoa_don))
	# Đúng khách: số điện thoại đơn cũ bên Pancake khớp khách trên hoá đơn.
	sdt_hd = _khach_tren_don(si.name, si.get("customer")).get("sdt")
	if not cung_khach(sdt_hd, _sdt_don_pancake(so)):
		frappe.throw("Đơn %s bên Pancake không cùng số điện thoại với khách của hoá đơn này, "
			"không lấy tiền của đơn đó được." % so)
	return so


def _hoa_don_cua_don(so, tru):
	"""Hoá đơn còn hiệu lực (khác `tru`) mang số đơn Pancake `so`, đọc bằng
	doi_soat_khop.so_don_pancake: ô số đơn, thiếu thì ghi chú "Pancake #...".
	Đọc đủ, không giới hạn."""
	from vagabond.doi_soat_khop import so_don_pancake

	co_o = frappe.get_meta(SI).has_field("custom_pancake_display_id")
	truong = ["name", "remarks"] + (["custom_pancake_display_id"] if co_o else [])
	hoac = [["remarks", "like", "%%%s%%" % so]] + ([["custom_pancake_display_id", "=", so]] if co_o else [])
	f = {"docstatus": ["<", 2], "name": ["!=", tru]}
	if frappe.get_meta(SI).has_field("vgb_huy"):
		f["vgb_huy"] = 0
	ra = []
	for r in frappe.get_all(SI, filters=f, or_filters=hoac, fields=truong, limit_page_length=0):
		if so_don_pancake(r.get("custom_pancake_display_id"), r.get("remarks")) == so:
			ra.append(r.get("name"))
	return ra


def co_o_don_tra_tien():
	try:
		return frappe.get_meta(DT).has_field("don_tra_tien")
	except Exception:
		return True


def chon_goi_y(dong, don_cua_khach, so_cua_hd, tong_don, tu_ngay, toi_da=5):
	"""Gợi ý đơn cũ: CHỈ đơn Pancake của chính khách này (AGENTS 2b.16, Codex
	#580), khác đơn của hoá đơn, còn dòng OnePay chưa nối hoá đơn nào, tiền
	ròng (mua trừ hoàn) lớn hơn đơn này, từ `tu_ngay`. Lọc phạm vi TRƯỚC rồi
	mới cắt `toi_da`, đơn của khách khác không chiếm chỗ. THUẦN."""
	from vagabond.doi_soat_khop import cac_dang_so_don, so_don_dong_onepay

	cua_khach = {y for x in don_cua_khach or [] for y in cac_dang_so_don(x)} - set(cac_dang_so_don(so_cua_hd))
	gom = {}
	for d in dong_hieu_luc(dong):
		so = so_don_dong_onepay(d)
		if so not in cua_khach or str(d.get("sales_invoice") or "").strip():
			continue
		g = gom.setdefault(so, {"so": so, "tien": 0.0, "ngay": ""})
		g["tien"] += flt(d.get("tien_hang"))
		g["ngay"] = max(g["ngay"], str(d.get("ngay") or ""))
	ra = [g for g in gom.values() if g["tien"] > flt(tong_don) and g["ngay"] >= str(tu_ngay or "")]
	ra.sort(key=lambda g: g["ngay"], reverse=True)
	return [dict(g, tien=round(g["tien"], 0)) for g in ra[:toi_da]]


def _don_cua_khach(sdt):
	"""Số đơn Pancake của một số điện thoại, đọc thẳng Pancake (30 đơn gần nhất)."""
	from vagabond import dang_nhap
	from vagabond.lib import key

	c = cfg()
	k = key(c, "pancake_api_key")
	if not (k and c.pancake_shop_id and sdt):
		return []
	return [o.get("ma_don") for o in dang_nhap._don_pancake(c, k, sdt, gioi_han=30) if o.get("ma_don")]


def goi_y_don_cu(si, toi_da=5):
	"""Gợi ý số đơn cũ cho Sales chạm chọn (vẫn kiểm đủ khi lập): đơn của chính
	khách trên hoá đơn còn tiền OnePay chưa nối, trong 45 ngày trước ngày đơn."""
	try:
		sdt = _khach_tren_don(si.name, si.get("customer")).get("sdt")
		don = _don_cua_khach(sdt)
		so = _so_don_cua_si(si)
		cac = [d for d in don if d and d != so]
		if not cac:
			return []
		return chon_goi_y(_dong_onepay(cac, si.name), cac, so, flt(si.grand_total),
			str(add_days(si.get("posting_date"), -45)), toi_da)
	except Exception:
		frappe.log_error(frappe.get_traceback(), "hoan_tien: goi y don cu OnePay")
		return []


def _tien_da_nhan(si, cong_ty=None):
	"""Tien SePay da nhan cho mot hoa don. Khong doc duoc thi tra 0."""
	try:
		from vagabond.ban_hang import _sepay_theo_don, cfg

		ma = str(si.get("custom_pancake_display_id") or "").strip()
		if not ma:
			return 0.0
		g = (_sepay_theo_don(cfg().pancake_shop_id, [ma], cong_ty=cong_ty) if cong_ty is not None else _sepay_theo_don(cfg().pancake_shop_id, [ma])).get(ma)
		nhan = flt((g or {}).get("nhan"))
	except Exception:
		return 0.0
	# v628: bill quay gan tay bang nut Do tien giu SO THAM CHIEU ngan hang
	# o o Ma tham chieu, noi dung chuyen khoan khong mang ma bill. Hoi ca
	# duong do, khong thi bill da nhan du tien van doc ra 0 va nut Chuyen
	# lai tien du bao "khong co phan du".
	try:
		from vagabond import ban_hang as _bh

		tc = str(si.get("vgb_ma_tham_chieu") or "").strip().upper()
		if tc and hasattr(_bh, "_sepay_theo_tham_chieu") and not _bh.RE_MA_BILL.fullmatch(tc):
			t = (_bh._sepay_theo_tham_chieu(tc, cong_ty=cong_ty) if cong_ty is not None else _bh._sepay_theo_tham_chieu(tc)) or {}
			if flt(t.get("nhan")) > nhan:
				g, nhan = t, flt(t.get("nhan"))
	except Exception:
		frappe.log_error(frappe.get_traceback(), "hoan_tien: doc tien theo so tham chieu")
	# v628 (De bao 02/11/2026, TH3): khoan cua bill da huy co the da chuyen
	# sang bill lap lai o quay dung. Khoan do khong con la tien cua bill nay
	# nua: hoan lai lan nua la tra khach hai lan.
	try:
		from vagabond import ban_hang as _bh

		if hasattr(_bh, "tien_da_sang_bill_khac"):
			da_sang, _ds = _bh.tien_da_sang_bill_khac(si.get("name"), (g or {}).get("gd") or [])
			nhan = max(0.0, nhan - da_sang)
	except Exception:
		frappe.log_error(frappe.get_traceback(), "hoan_tien: tru tien da chuyen sang bill khac")
	return nhan


TRUONG_MOI = {
	# Tu choi hoan tien (anh Viet 18/08/2026): "phong truong hop khach doi y
	# hoac bang chung khong hop le". QT-20 cam xoa vinh vien, nen tu choi la
	# huy MEM co ghi vet: ai tu choi, luc nao, vi ly do gi. Ba truong nay
	# la ban ghi vet do.
	DT: [
		{
			# De trong doc la "Tra hang": moi phieu lap truoc 18/08/2026 deu
			# la phieu tra hang, va khong co lenh nao chay len du lieu cu.
			"fieldname": "loai_hoan", "label": "Loại phiếu",
			"fieldtype": "Select", "insert_after": "so_tien",
			"options": "\n".join(("", LOAI_TRA_HANG, LOAI_TIEN_DU, LOAI_HUY_NHAP, LOAI_HUY_PANCAKE)),
			"read_only": 1,
			"description": (
				"Trả hàng thì khử doanh thu bằng hoá đơn trả hàng. Tiền nộp thừa "
				"và Huỷ đơn chưa ghi sổ thì KHÔNG đụng doanh thu: một bên trả lại "
				"khoản khách chuyển dư, một bên trả lại tiền của đơn chưa từng "
				"được ghi nhận doanh thu."
			),
		},
		{
			# Don Pancake da huy khong co Sales Invoice de bam vao, nen ma
			# don phai co cho dung cua no. Chi Dung chot 21/08/2026 dieu 4:
			# theo doi 131 theo SO DON, vi don online do chung vao mot ma
			# khach "Khach le Online".
			"fieldname": "ma_don_pancake", "label": "Mã đơn Pancake",
			"fieldtype": "Data", "insert_after": "hoa_don", "read_only": 1,
			"description": (
				"Điền khi phiếu thuộc loại Huỷ đơn Pancake. Đơn đó chưa bao giờ "
				"có hoá đơn trong ERPNext nên không có gì để liên kết."
			),
		},
		{
			# Diem ban cua phieu. Suy tu quay tren hoa don goc luc lap, roi
			# GHI LAI, khong tinh lai moi lan mo man.
			#
			# Vi sao phai ghi chu khong suy moi lan doc: hoa don la thu co
			# the bi huy, bi thay the, hoac doi quay. Phieu hoan thi song
			# lau hon the: no la ban ghi mot lan tien ra khoi cong ty. Con
			# so cua mot cua hang khong duoc phep doi vi ai do dong vao to
			# hoa don ba thang sau.
			#
			# Phieu cu chua co o nay thi man tu dien dan khi doc, khong chay
			# lenh nao len du lieu qua khu (QT-11).
			"fieldname": "diem_ban", "label": "Điểm bán",
			"fieldtype": "Data", "insert_after": "ma_don_pancake",
			"read_only": 1,
			"description": (
				"Suy từ quầy trên hoá đơn gốc lúc lập phiếu. Phiếu huỷ đơn "
				"Pancake luôn thuộc Sales Online vì đơn Pancake không có quầy."
			),
		},
		{
			# v667 (Loan Anh 17/11/2026, đơn 97790): khách trả OnePay ở đơn
			# Pancake cũ 97615 (2 bánh), huỷ 1 bánh thì bánh còn lại sang số
			# đơn mới. Phiếu tiền nộp thừa ghi số đơn cũ đó: là căn cứ tiền về
			# (bảng kê OnePay) và là dấu đã dùng, một khoản không trả hai lần.
			"fieldname": "don_tra_tien", "label": "Đơn Pancake khách đã trả tiền",
			"fieldtype": "Data", "insert_after": "diem_ban", "read_only": 1,
			"description": (
				"Chỉ có khi khách trả OnePay ở một số đơn Pancake khác với đơn "
				"của hoá đơn này (đơn bị tách hoặc làm lại sau khi huỷ bớt món)."
			),
		},
		{
			# Phiếu thu của luồng huỷ đơn Pancake. Luồng đó sinh HAI chân:
			# một phiếu thu cho khoản khách đã chuyển vào, một phiếu chi trả
			# lại. Ô `phieu_chi` sẵn có giữ chân ra, còn chân vào trước đây
			# không có chỗ nào ghi, nên mở phiếu ra không lần được cặp bút
			# toán khớp nhau.
			"fieldname": "phieu_thu", "label": "Phiếu thu khoản khách chuyển",
			"fieldtype": "Link", "options": "Payment Entry",
			"insert_after": "phieu_chi", "read_only": 1,
			"description": (
				"Chỉ có ở phiếu thuộc loại Huỷ đơn Pancake. Đơn đó chưa từng ghi "
				"doanh thu nên khoản khách chuyển vào là tiền giữ hộ, phải ghi "
				"nhận trước khi trả lại."
			),
		},
		{
			"fieldname": "sec_tc", "label": "Từ chối hoàn tiền",
			"fieldtype": "Section Break", "insert_after": "noi_dung_ck",
		},
		{
			"fieldname": "ly_do_tu_choi", "label": "Lý do từ chối",
			"fieldtype": "Small Text", "insert_after": "sec_tc", "read_only": 1,
			"description": "Bắt buộc điền khi bấm Từ chối. In lại trên màn chi tiết.",
		},
		{
			"fieldname": "nguoi_tu_choi", "label": "Người từ chối",
			"fieldtype": "Data", "insert_after": "ly_do_tu_choi", "read_only": 1,
		},
		{
			"fieldname": "ngay_tu_choi", "label": "Ngày từ chối",
			"fieldtype": "Datetime", "insert_after": "nguoi_tu_choi", "read_only": 1,
		},
		# Doi chieu TAY khoan tien VAO (anh Viet 19/08/2026, ca Ms.Giang).
		#
		# Cach doi soat tu dong dua hoan toan vao noi dung chuyen khoan: no
		# tim mach S<shop>O<so don>T do Pancake sinh trong ma QR. Khach nao
		# tu go noi dung - "TRUONG LINH GIANG chuyen tien" - thi khong mach
		# nao de bam, va don trong nhu chua nhan dong nao du tien da nam
		# trong tai khoan cong ty. Truong nay giu dong Bank Transaction ma
		# NGUOI da nhin va xac nhan, de chi Dung quyet chi co can cu.
		{
			"fieldname": "loi_sinh_ct", "label": "Lỗi khi sinh chứng từ",
			"fieldtype": "Small Text", "insert_after": "ngay_tu_choi", "read_only": 1,
			"description": (
				"Tiền đã ra và đã khớp sao kê nhưng máy chưa sinh được hoá đơn trả "
				"hàng hoặc phiếu chi. Để trống là mọi thứ bình thường."
			),
		},
		{
			"fieldname": "sec_gd_vao", "label": "Giao dịch tiền vào đã đối chiếu",
			"fieldtype": "Section Break", "insert_after": "ngay_tu_choi",
		},
		{
			"fieldname": "gd_vao", "label": "Giao dịch tiền vào",
			"fieldtype": "Link", "options": "Bank Transaction",
			"insert_after": "sec_gd_vao", "read_only": 1,
			"description": (
				"Khoản khách đã chuyển vào, do người đối chiếu tay chọn khi nội "
				"dung chuyển khoản không mang mã đơn."
			),
		},
		{
			"fieldname": "nguoi_gan_gd_vao", "label": "Người đối chiếu",
			"fieldtype": "Data", "insert_after": "gd_vao", "read_only": 1,
		},
		# Khop SePay THU CONG cho dong tien RA (anh Viet 24/08/2026).
		#
		# Khac han hai truong `gd_vao` ngay tren: o do la tien khach chuyen
		# VAO, con o day la lenh chi da di RA. Nham hai chuyen nay la ghi so
		# nguoc chieu, nen chung phai co hai o rieng va hai cai ten noi ro.
		{
			"fieldname": "nguoi_khop_tay", "label": "Người khớp SePay thủ công",
			"fieldtype": "Data", "insert_after": "ngay_doi_soat", "read_only": 1,
			"description": (
				"Để trống nghĩa là máy tự khớp theo nội dung chuyển khoản. Có tên "
				"nghĩa là người này đã nhìn sao kê và tự chọn dòng tiền ra."
			),
		},
		{
			"fieldname": "ngay_khop_tay", "label": "Lúc khớp thủ công",
			"fieldtype": "Datetime", "insert_after": "nguoi_khop_tay", "read_only": 1,
		},
		# Luong KET THUC phieu hoan tien (anh Viet 19/08/2026): *"Thiet ke
		# nut de dinh kem uy nhiem chi cho phieu hoan tien sau khi da doi
		# soat -> chi Dung vao dinh kem file cho sales lay de gui khach ->
		# hoan thanh -> may tu ghi so. Hien chua co luong ket thuc cho cai
		# phieu nay."*
		#
		# Vi sao van giu HAI nhip chu khong ghi so ngay luc dinh tep: chi
		# Dung chot 16/08 rang nut ghi so phai nam trong tay ke toan. Dinh
		# tep la mot viec, quyet ghi so la mot viec khac - va giua hai nhip
		# do la khoang thoi gian Sales tai tep ve gui khach. Gop lam mot thi
		# mat dung cai khoang ay.
		#
		# Ban than TEP UNC khong luu o day. No dinh vao Payment Entry, vi
		# hook chan_thieu_uy_nhiem_chi dem tep tren Payment Entry chu khong
		# dem o day; va vi o hoa don nay con dinh anh bang chung cua Sales,
		# tron hai loai vao mot cho thi man hinh khong tach ra duoc nua.
		{
			"fieldname": "nguoi_dinh_unc", "label": "Người đính uỷ nhiệm chi",
			"fieldtype": "Data", "insert_after": "ngay_gan_gd_vao", "read_only": 1,
		},
		{
			"fieldname": "ngay_dinh_unc", "label": "Lúc đính uỷ nhiệm chi",
			"fieldtype": "Datetime", "insert_after": "nguoi_dinh_unc", "read_only": 1,
		},
		{
			"fieldname": "nguoi_hoan_thanh", "label": "Người kết thúc phiếu",
			"fieldtype": "Data", "insert_after": "ngay_dinh_unc", "read_only": 1,
		},
		{
			"fieldname": "ngay_hoan_thanh", "label": "Lúc kết thúc phiếu",
			"fieldtype": "Datetime", "insert_after": "nguoi_hoan_thanh", "read_only": 1,
		},
		{
			"fieldname": "ngay_gan_gd_vao", "label": "Lúc đối chiếu",
			"fieldtype": "Datetime", "insert_after": "nguoi_gan_gd_vao", "read_only": 1,
		},
		# NOI MA HOA DON THAY THE (anh Viet 20/08/2026).
		#
		# Chi Dung: *"khong can nut click vao m-invoice vi moi hoa don ben
		# m-invoice khong co link rieng. Chi ay se tu tim hoa don roi tu thay
		# the."* Anh Viet: *"vi du hoa don da thay the roi thi em viet luong
		# automation de noi ma hoa don da thay the do vao don hang truoc do
		# va vao phieu hoan tien luon duoc khong?"*
		#
		# Ba truong nay la cho ghi ma do. Viec THAY THE van do chi Dung lam
		# tay ben M-Invoice; he thong tuyet doi khong phat hanh, khong huy,
		# khong thay the mot to nao - anh Viet da dan 13/08/2026.
		{
			"fieldname": "sec_htt", "label": "Hoá đơn thay thế",
			"fieldtype": "Section Break", "insert_after": "ngay_gan_gd_vao",
		},
		{
			"fieldname": "so_hddt_thay_the", "label": "Số hoá đơn thay thế",
			"fieldtype": "Data", "insert_after": "sec_htt", "read_only": 1,
			"description": (
				"Số tờ hoá đơn đã thay thế tờ cũ bên M-Invoice. Ghi từ màn phiếu "
				"hoàn tiền, máy tự nối ngược lên đơn hàng gốc."
			),
		},
		{
			"fieldname": "ky_hieu_hddt_thay_the", "label": "Ký hiệu hoá đơn thay thế",
			"fieldtype": "Data", "insert_after": "so_hddt_thay_the", "read_only": 1,
		},
		{
			"fieldname": "nguoi_ghi_thay_the", "label": "Người ghi hoá đơn thay thế",
			"fieldtype": "Data", "insert_after": "ky_hieu_hddt_thay_the", "read_only": 1,
		},
		{
			"fieldname": "ngay_ghi_thay_the", "label": "Lúc ghi hoá đơn thay thế",
			"fieldtype": "Datetime", "insert_after": "nguoi_ghi_thay_the", "read_only": 1,
		},
	],
	# Doi ung tren DON HANG GOC. Ghi o ca hai noi chu khong chi mot: ke toan
	# tra tu don hang ra, sales tra tu phieu hoan tien ra, va hai duong do
	# khong bao gio gap nhau neu chi ghi mot ben.
	"Sales Invoice": [
		{
			"fieldname": "custom_hddt_thay_the", "label": "Hoá đơn thay thế",
			"fieldtype": "Data", "insert_after": "custom_hddt_so", "read_only": 1,
			"description": (
				"Tờ hoá đơn điện tử đã thay thế tờ ghi ở ô Số hoá đơn. Ghi từ màn "
				"phiếu hoàn tiền trên app. Máy KHÔNG tự phát hành hay huỷ tờ nào."
			),
		},
		{
			"fieldname": "custom_hddt_thay_the_luc", "label": "Lúc ghi hoá đơn thay thế",
			"fieldtype": "Datetime", "insert_after": "custom_hddt_thay_the", "read_only": 1,
		},
		{
			"fieldname": "custom_hddt_thay_the_phieu", "label": "Phiếu hoàn tiền ghi nhận",
			"fieldtype": "Data", "insert_after": "custom_hddt_thay_the_luc", "read_only": 1,
		},
	],
	"Payment Entry": [
		{
			"fieldname": "vgb_hoan_tien",
			"label": "Phiếu chi hoàn tiền khách",
			"fieldtype": "Link",
			"options": DT,
			"insert_after": "reference_no",
			"read_only": 1,
			"description": (
				"Phiếu chi sinh từ luồng hoàn tiền. Phiếu mang cờ này thì bắt buộc "
				"phải đính kèm uỷ nhiệm chi mới ghi sổ được."
			),
		}
	]
}


# ------------------------------------------------------------------ cai dat


def _diem_cua_si(si):
	"""Ma diem ban cua mot hoa don. Hong cau hinh thi tra rong chu khong doan.

	Doan sai mot diem ban la lam lech so lieu cua ca mot cua hang, nen tha
	de trong con hon dien bua mot ma nghe co ly.
	"""
	try:
		from vagabond import diem_ban

		return diem_ban.ma_theo_quay((si or {}).get("vgb_quay") or "")
	except Exception:
		frappe.log_error(frappe.get_traceback(), "hoan_tien: suy diem ban loi")
		return ""


def _cd():
	"""Kho huy va tai khoan chi. Roi ve mac dinh khi Cai dat chua khai."""
	try:
		c = cfg()
	except Exception:
		return {"kho_huy": "", "tk_chi": ""}
	return {
		"kho_huy": (c.get("kho_hang_huy") or "").strip(),
		"tk_chi": (c.get("tk_hoan_tien") or "").strip(),
	}


def _cong_ty(si=None):
	if si and si.get("company"):
		return si["company"]
	return frappe.defaults.get_global_default("company") or ""


def kho_huy(cong_ty=None):
	"""Kho Hang Huy dang dung. Tu tao neu chua co."""
	ten = _cd()["kho_huy"]
	if ten and frappe.db.exists("Warehouse", ten):
		return ten
	return dung_kho_huy(cong_ty)


def dung_kho_huy(cong_ty=None):
	"""Tao kho Hang Huy neu chua co. LAP LAI DUOC, goi bao nhieu lan cung duoc.

	Goi tu patch dong_bo_cau_truc nen moi lan Migrate deu duoc dung lai.

	Kho nam TRUC TIEP duoi All Warehouses chu khong duoi bep nao: hang huy
	khong thuoc bep nao ca, va de duoi mot bep thi bao cao ton kho cua bep
	do se mang theo hang da chet.
	"""
	cty = cong_ty or _cong_ty()
	if not cty:
		return ""
	viet_tat = frappe.db.get_value("Company", cty, "abbr") or ""
	ten_day_du = "%s - %s" % (TEN_KHO_HUY, viet_tat) if viet_tat else TEN_KHO_HUY
	if frappe.db.exists("Warehouse", ten_day_du):
		return ten_day_du
	# Co the ai do da tao tay voi ten khac hoa; tim theo warehouse_name truoc.
	cu = frappe.db.get_value("Warehouse", {"warehouse_name": TEN_KHO_HUY, "company": cty}, "name")
	if cu:
		return cu
	goc = frappe.db.get_value("Warehouse", {"company": cty, "is_group": 1, "parent_warehouse": ["is", "not set"]}, "name")
	doc = frappe.get_doc(
		{
			"doctype": "Warehouse",
			"warehouse_name": TEN_KHO_HUY,
			"company": cty,
			"is_group": 0,
			"parent_warehouse": goc,
			"disabled": 0,
		}
	)
	doc.flags.ignore_permissions = True
	doc.insert(ignore_permissions=True)
	frappe.db.commit()
	return doc.name


def tk_chi(cong_ty=None):
	"""Tai khoan ngan hang CONG TY dung de chi hoan tien.

	Chi Dung chot 16/08/2026: MB Bank, khong dung quy tam ung OCB.

	Neu Cai dat chua khai thi tu tim mot Bank Account cua cong ty. KHONG
	roi ve tai khoan bat ky: chi nham tai khoan la tien ra khoi mot noi
	khong ai theo doi.
	"""
	ten = _cd()["tk_chi"]
	if ten and frappe.db.exists("Bank Account", ten):
		return ten
	cty = cong_ty or _cong_ty()
	ds = frappe.get_all(
		"Bank Account",
		filters={"company": cty, "is_company_account": 1},
		fields=["name", "account"],
		limit_page_length=0,
	)
	# Uu tien tai khoan tro vao 112x (tien gui ngan hang) chu khong phai
	# 1411 (tam ung ca nhan) - day chinh la cho chi Dung vua be lai.
	for d in ds:
		if str(d.get("account") or "").strip().startswith("112"):
			return d["name"]
	return ds[0]["name"] if ds else ""


# --------------------------------------------------------------- phep tinh
#
# Hai ham THUAN, khong doc co so du lieu. Bo kiem thu chay duoc khong can site.


def noi_dung_ck(ma_hoa_don):
	"""Noi dung chuyen khoan ke toan go vao MB Biz. THUAN.

	Cu phap anh Viet chot 16/08/2026:

	    THE VAGABOND HOAN TIEN <ma hoa don goc>

	Vi sao mang ma HOA DON GOC chu khong mang ma phieu HT-: ke toan, khach,
	va ca nguoi doc sao ke sau nay deu tra cuu theo ma don. Mot dong sao ke
	ghi "HT-2026-00775" thi khong ai biet la cua don nao neu khong tra bang.

	Vi sao doi soat theo NOI DUNG chu khong theo SO TIEN: hai khach cung
	duoc hoan 250.000 d trong mot ngay la chuyen thuong, do theo so tien la
	khop nham.
	"""
	return "%s %s" % (TIEN_TO_CK, str(ma_hoa_don or "").strip())


# Ma hoa don tren he co HAI dang, va day la cho de sai nhat cua ca luong
# doi soat. Em dem 16/08/2026 tren 43.458 hoa don:
#
#     HDB-2026-01593     dang cu,  HAI nhom so   - chiem phan lon
#     HDB-26-08-00323    dang moi, BA nhom so
#
# Anh Viet dua regex HDB-\d+-\d+-\d+; regex do bat dung dang moi va BO SOT
# toan bo dang cu. Nen o day noi thanh 1 den 3 nhom so, va van chan hai dau
# de "HDB-2026-0160" khong an nham giao dich cua "HDB-2026-01604" - dung
# cai bay da gap voi ma WOO.
RX_MA_HD = re.compile(r"(?<![0-9A-Za-z])(HDB-[0-9]+(?:-[0-9]+){1,3})(?![0-9A-Za-z])", re.IGNORECASE)
# v680 (ma_chung_tu): HDB-261201-000123 viết "HDB 261201 000123" hay liền
# "HDB261201000123". Đuôi ít nhất sáu số nên mã tháng cũ viết liền (mười một
# số) không lọt vào đây.
RX_MA_HD_MOI = re.compile(r"(?<![0-9A-Za-z])HDB[\s.\-]*(\d{6})[\s.\-]*(\d{6,})(?![0-9])", re.IGNORECASE)


def _got(chu):
	"""Uỷ quyền cho `doi_soat_sepay.got`. Giữ tên cũ cho chỗ gọi cũ.

	Trước v294 tệp này giữ một bản chép riêng, và ba mô đun khác giữ ba bản
	chép nữa với ba cái tên khác (`_chuan_ma`, `_tran`, lambda `sach`). Bốn
	bản làm y hệt một việc là bốn cơ hội lệch nhau.
	"""
	from vagabond.khop_sao_ke import got

	return got(chu)


def tim_ma_hoa_don(mo_ta):
	"""Doc mot dong sao ke, tra ve ma hoa don nam trong do. THUAN.

	Tra chuoi rong neu khong thay. Dung cho duong SePay quet tien RA: doc
	dong tien roi tu tim xem no thuoc phieu nao, khong can biet truoc.
	"""
	m = RX_MA_HD.search(str(mo_ta or ""))
	if m:
		return m.group(1).upper()
	# v680: mã chuẩn chung HDB-yymmdd-nnnnnn mà ngân hàng tách bằng khoảng
	# trắng hoặc viết liền. Trả về dạng có gạch, đúng tên hoá đơn.
	m = RX_MA_HD_MOI.search(str(mo_ta or ""))
	return ("HDB-%s-%s" % (m.group(1), m.group(2))) if m else ""


def khop_giao_dich(mo_ta, ma_hoa_don):
	"""Một dòng sao kê có phải của phiếu mang mã này không. THUẦN.

	Từ v294 uỷ quyền cho `doi_soat_sepay.co_ma`, phép khớp DUY NHẤT của cả hệ.

	Khác bản cũ đúng một điểm, nhưng là điểm quyết định: bản cũ chỉ chặn chữ
	số ở phía SAU mã, bản chung chặn CẢ HAI ĐẦU. Nhờ vậy dò được theo mã đơn
	Pancake trần mà "92252" không dính vào một dòng chứa "192252".
	"""
	from vagabond.khop_sao_ke import co_ma

	return co_ma(mo_ta, ma_hoa_don)


def ma_do_soat(ho_so):
	"""Mã dùng để dò dòng sao kê cho một hồ sơ hoàn tiền. THUẦN.

	Nhận một dict hoặc doc có `hoa_don`, `loai_hoan`, `ma_don_pancake`.
	Trả chuỗi rỗng nghĩa là hồ sơ này chưa dò được, phải bỏ qua.

	Phiếu hoàn của luồng trả hàng luôn neo vào một hoá đơn, nên mã hoá đơn
	vừa là khoá vừa là thứ ghi trong nội dung chuyển khoản.

	Phiếu hoàn của đơn Pancake đã huỷ thì KHÔNG có hoá đơn nào - đó chính là
	lý do luồng đó tồn tại - nên khoá là MÃ ĐƠN.

	ĐỔI TỪ CẢ CÂU SANG MÃ TRẦN, v294 ngày 24/08/2026
	------------------------------------------------
	Bản v292 trả về cả câu nội dung chuyển khoản, vì `khop_giao_dich` lúc đó
	chỉ chặn chữ số phía sau nên dò "92252" sẽ dính vào một dòng chứa
	"192252". Cả câu thì không dính.

	Nhưng cả câu lại hỏng nặng hơn, và dữ liệu thật ngày 24/08 chứng minh:

	    app bao go : THE VAGABOND HOAN TIEN 92245
	    sao ke that: MBCT VAGABOND HOAN TIEN DON HANG 92245 D237BVMB/870581

	Chị Dung bỏ chữ THE, thêm hai chữ DON HANG, ngân hàng chèn MBCT ở đầu.
	Cả câu trượt, máy không khớp, và chị phải bấm nút thủ công lúc 14:31.

	Nay `doi_soat_sepay.co_ma` chặn chữ số CẢ HAI ĐẦU, nên dò mã trần vừa an
	toàn vừa bắt được mọi cách gõ. Đó là thứ DUY NHẤT ổn định trong sao kê.

	Trả về rỗng khi phiếu Pancake không có mã đơn. THÀ KHÔNG KHỚP CÒN HƠN
	KHỚP NHẦM một lần tiền ra: bản v292 trả về `noi_dung_ck`, mà phiếu bị lỗi
	cũ xoá mã thì chuỗi đó còn trơ lại "THE VAGABOND HOAN TIEN" - một chuỗi
	là con của MỌI dòng hoàn tiền, khớp bừa vào bất kỳ dòng nào.
	"""
	g = ho_so.get if hasattr(ho_so, "get") else (lambda k, d=None: getattr(ho_so, k, d))
	hd = str(g("hoa_don") or "").strip()
	if hd:
		return hd
	if str(g("loai_hoan") or "").strip() == LOAI_HUY_PANCAKE:
		return str(g("ma_don_pancake") or "").strip()
	return ""


def chon_ma_khop(mo_ta, ds_ma):
	"""Trong danh sách mã đang chờ, mã nào khớp dòng sao kê này. THUẦN.

	Từ v294 uỷ quyền cho `doi_soat_sepay.tim_ma`.

	Vì sao hàm này ra đời, ghi lại để không ai gỡ nó đi
	--------------------------------------------------
	Ngày 16/08/2026, phát hiện hai đường đối soát trong CÙNG mô đun này dùng
	hai phép khác nhau: `doi_soat()` đi qua `khop_giao_dich` có đường gọt nên
	bắt được dòng bị ngân hàng làm mất dấu gạch, còn `sepay_tien_ra()` đi qua
	`tim_ma_hoa_don` thì không. Cùng một dòng tiền, vào đường này thì khớp,
	vào đường kia thành mồ côi.

	Ngày 24/08/2026 mới thấy bài học đó chưa được mang sang sáu mô đun còn
	lại, và bảy phép khớp đang tồn tại song song. Nay cả bảy về một chỗ.
	"""
	from vagabond.khop_sao_ke import tim_ma

	return tim_ma(mo_ta, ds_ma)


def ty_le_ha_gia(tien_hoan, tong_truoc_ck, tong_don):
	"""Hoàn một phần: hạ đơn giá từng dòng theo tỷ lệ nào. THUẦN.

	Trả (ty_le, bo_chiet_khau_tong). Hoàn đủ đơn thì (1.0, False): tờ trả
	hàng chép nguyên đơn gốc, kể cả chiết khấu tổng.

	Hoàn một phần thì BỎ chiết khấu tổng và tính tỷ lệ trên TỔNG HÀNG (trước
	chiết khấu), để tờ trả hàng ra đúng số tiền hoàn. Ca thật HT-2026-02900
	ngày 17/09/2026: đơn HDB-26-09-03237 tổng hàng 570.000, chiết khấu tổng
	135.000, khách trả 435.000, hoàn 90.000. Bản cũ lấy tỷ lệ 90/435 trên
	đơn giá (hàng còn 117.931) mà vẫn chép chiết khấu 135.000, ERPNext từ
	chối "chiết khấu vượt tổng trước chiết khấu"."""
	tien, hang, don = flt(tien_hoan), flt(tong_truoc_ck), flt(tong_don)
	if don <= 0 or tien <= 0 or tien >= don - 0.0001:
		return 1.0, False
	goc = hang if hang > 0 else don
	return tien / goc, True


def ty_le_hop_le(so_tien_hoan, tong_don):
	"""So tien hoan nay co nam trong tong don khong. THUAN.

	Tra (duoc, cau_nhac). Chan cung o may chu chu khong tin o nhap tren man
	(QT-19). Cau nhac viet theo QT-24: noi ro nguoi dung lam gi tiep.
	"""
	tien, tong = flt(so_tien_hoan), flt(tong_don)
	if tong <= 0:
		return False, "Đơn này tổng tiền bằng 0 nên không có gì để hoàn."
	if tien <= 0:
		return False, "Số tiền hoàn phải lớn hơn 0. Vui lòng nhập lại."
	if tien > tong + 0.5:
		return False, (
			"Số tiền hoàn %s đ lớn hơn tổng đơn %s đ. Sửa lại số tiền cho nhỏ hơn "
			"hoặc bằng tổng đơn rồi gửi lại."
			% ("{:,.0f}".format(tien).replace(",", "."), "{:,.0f}".format(tong).replace(",", "."))
		)
	return True, ""


# --------------------------------------------------------------- viec chinh


@frappe.whitelist()
def tao(
	si_name=None,
	ly_do=None,
	dien_giai="",
	so_tien=0,
	ten_tk="",
	so_tk="",
	ngan_hang="",
	sdt_khach="",
	tep=None,
	otp=None,
):
	"""Sales gui YEU CAU hoan tien. Chua sinh chung tu, chua dong tien nao.

	Anh Viet chot 16/08/2026: doi tu luong "bam la xong" sang luong CO DUYET
	--------------------------------------------------------------------
	Truoc do mot cu bam la sinh ngay bon thu: hoa don tra, but diem, phieu
	kho, phieu chi. Doi lai bang mot ma PIN quan ly go tai quay.

	Nay tach lam hai nhip:
	  Nhip 1 (ham nay)  - Sales lap YEU CAU. Khong sinh chung tu nao het.
	  Nhip 2 (_sinh_chung_tu) - chi chay khi SePay bao TIEN DA RA THAT.

	Vi sao bo ma PIN: PIN o quay chan duoc mot nguoi go nham, nhung no khong
	chan duoc mot khoan chi sai - vi luc go PIN thi tien van chua di dau ca.
	Cua duyet that nam o ke toan, la nguoi cam tay chuyen khoan. Nen cai
	phai bat buoc khong phai ma PIN ma la BANG CHUNG: anh chup khach phan
	anh, anh banh hong. Khong co anh thi khong gui duoc yeu cau.

	Va vi sao chung tu doi den luc tien ra moi sinh: yeu cau bi tu choi giua
	chung la chuyen thuong. Sinh hoa don tra tu dau roi bi tu choi thi phai
	di huy mot to da ghi so, tuc la de lai vet trong so sach cho mot viec
	chua bao gio xay ra.
	"""
	from vagabond.ban_hang import _kiem_quyen_ban

	# KHONG con hoi ma PIN (anh Viet chot 16/08/2026). Tham so otp giu lai
	# de man cu goi vao khong vo, nhung khong dung den.
	_kiem_quyen_ban()
	si = frappe.get_doc(SI, si_name)
	_kiem_tra_duoc(si)

	ly_do = (ly_do or "").strip()
	if ly_do not in LY_DO:
		frappe.throw("Phải chọn lý do hoàn. Chọn một trong: %s." % ", ".join(LY_DO))
	if ly_do == "Khac" and not (dien_giai or "").strip():
		frappe.throw('Lý do "Khác" thì phải ghi rõ vì sao hoàn. Vui lòng gõ vào ô Diễn giải.')

	# TRAN SO TIEN TINH LAI O MAY CHU (QT-19). Man co chan roi, nhung con so
	# di qua duong mang thi khong tin duoc.
	tien = flt(so_tien) or flt(si.grand_total)
	duoc, nhac = ty_le_hop_le(tien, flt(si.grand_total))
	if not duoc:
		frappe.throw(nhac)

	tk = re.sub(r"\s+", "", str(so_tk or ""))
	if not tk or not (ten_tk or "").strip() or not (ngan_hang or "").strip():
		frappe.throw(
			"Còn thiếu thông tin tài khoản nhận tiền. Điền đủ tên ngân hàng, số tài "
			"khoản và tên chủ tài khoản của khách rồi gửi lại."
		)

	# BANG CHUNG BAT BUOC. Ke toan ngoi xa quay, khong nhin thay cai banh
	# hong, nen cai duy nhat ho co de quyet la anh chup.
	anh = _doc_tep(tep)
	if not anh:
		frappe.throw(
			"Phải đính kèm ít nhất một ảnh làm căn cứ (ảnh khách phản ánh, hoặc ảnh "
			"bánh hỏng). Bấm nút thêm ảnh ở ô Bằng chứng rồi gửi lại."
		)

	ho_so = frappe.get_doc(
		{
			"doctype": DT,
			"hoa_don": si.name,
			"diem_ban": _diem_cua_si(si),
			"khach": si.customer,
			"so_tien": tien,
			"ly_do": ly_do,
			"dien_giai": (dien_giai or "").strip(),
			"trang_thai": "Cho chi",
			"ten_tk": (ten_tk or "").strip(),
			"so_tk": tk,
			"ngan_hang": (ngan_hang or "").strip() or None,
			"sdt": sdt(sdt_khach) or "",
			"nguoi_duyet": frappe.session.user,
			"cach_duyet": "Gui duyet tu man Chi tiet don",
			"noi_dung_ck": noi_dung_ck(si.name),
		}
	)
	ho_so.flags.ignore_permissions = True
	ho_so.insert(ignore_permissions=True)

	dinh = _dinh_kem(ho_so.name, anh)
	frappe.db.commit()

	da_gui, nguoi_nhan = _bao_ke_toan(ho_so, si)

	return {
		"ok": 1,
		"ho_so": ho_so.name,
		"so_tien": tien,
		"tong_don": flt(si.grand_total),
		"mot_phan": 1 if tien < flt(si.grand_total) - 0.5 else 0,
		"so_anh": dinh,
		"noi_dung_ck": ho_so.noi_dung_ck,
		"da_bao_ke_toan": da_gui,
		"nguoi_nhan": nguoi_nhan,
		"canh_bao_hddt": (si.get("custom_hddt_so") or "").strip(),
	}


@frappe.whitelist()
def xem_tien_du(si_name=None, don_cu=None):
	"""Don nay dang du bao nhieu tien. Cho man hinh hoi TRUOC khi mo form.

	Tra ve du con so de man hinh giai thich cho sales hieu vi sao duoc hoac
	khong duoc, thay vi chi bao mot cau cut ngun.

	v667: tính cả OnePay theo bảng kê. don_cu: số đơn Pancake cũ khách đã trả
	(đơn bị tách hay làm lại); kiểm đúng khách, chưa dùng, không thuộc hoá
	đơn khác. Chưa có phần dư mà chưa chọn đơn cũ thì trả gợi ý đơn cũ.
	"""
	from vagabond.ban_hang import _kiem_quyen_ban

	_kiem_quyen_ban()
	si = frappe.get_doc(SI, si_name)
	don_cu = _kiem_don_cu(si, don_cu) if str(don_cu or "").strip() else ""
	nhan = _tien_da_nhan_tien_du(si, don_cu)
	duoc, tran, nhac = tran_tien_du(nhan, flt(si.grand_total))
	cu = frappe.db.get_value(
		DT, {"hoa_don": si.name, "trang_thai": ["!=", "Da huy"]},
		["name", "trang_thai", "so_tien", "loai_hoan"], as_dict=True,
	)
	# Chưa thấy phần dư, chưa chọn đơn cũ, mà đơn trả OnePay hoặc có khoản
	# OnePay chưa nối hợp với đơn này: cho Sales chọn đơn cũ.
	goi_y = goi_y_don_cu(si) if not (duoc or cu or don_cu) else []
	cho_chon = not (duoc or cu or don_cu) and (goi_y or str(si.get("vgb_pt_thanh_toan") or "") == "OnePay")
	# v728: lựa chọn "Khách trả ngay trên đơn này" trên màn chọn đơn cũ nói rõ vì sao chưa dư.
	so_minh = _so_don_cua_si(si)
	chinh_don = cau_chinh_don(so_minh, _onepay_da_ve(si)[0], flt(si.grand_total), _ngay_bang_ke_onepay()) \
		if cho_chon and so_minh else ""
	return {
		"duoc": 1 if duoc and not cu else 0,
		"tran": tran,
		"da_nhan": nhan,
		"tong_don": flt(si.grand_total),
		"ly_do": list(LY_DO_DU),
		"da_co": cu or None,
		"vi_sao": (
			("Đơn này đã có phiếu %s đang ở trạng thái \"%s\", xử lý xong phiếu đó rồi mới lập phiếu mới được."
			 % (cu["name"], cu["trang_thai"])) if cu else nhac
		),
		"canh_bao_hddt": (si.get("custom_hddt_so") or "").strip(),
		"don_cu": don_cu,
		"onepay": _onepay_da_ve(si, don_cu)[0],
		"goi_y_don_cu": goi_y,
		"cho_chon_don_cu": 1 if cho_chon else 0,
		"chinh_don": chinh_don,
	}


@frappe.whitelist()
def tao_tien_du(
	si_name=None,
	ly_do=None,
	dien_giai="",
	so_tien=0,
	ten_tk="",
	so_tk="",
	ngan_hang="",
	sdt_khach="",
	tep=None,
	don_cu=None,
):
	"""Sales lap yeu cau CHUYEN LAI TIEN KHACH NOP THUA.

	Anh Viet 18/08/2026 chot: chi Dung duyet nhu hoan tien. Nen phieu nay di
	dung mot cua duyet voi phieu tra hang, cung vao mot danh sach cho chi,
	cung ra tien tu tai khoan MB cong ty, cung doi soat SePay.

	KHAC phieu tra hang o hai cho.

	Mot, TRAN. Tra hang thi toi da tra lai ca don. Tien du thi toi da chi
	bang dung phan khach chuyen VUOT tong don, tinh lai o may chu.

	Hai, ANH KHONG BAT BUOC. Voi tra hang thi anh chup la bang chung duy
	nhat ke toan co de quyet, vi ho ngoi xa quay khong nhin thay cai banh
	hong. Voi tien du thi bang chung nam ngay trong so sach: sao ke bao da
	nhan bao nhieu, hoa don ghi bao nhieu, phan chenh la con so may tu tinh
	ra chu khong ai khai. Bat anh o day la bat mot thu khong noi them dieu gi.
	"""
	from vagabond.ban_hang import _kiem_quyen_ban

	_kiem_quyen_ban()
	# v667: khoá hoá đơn TRƯỚC khi đọc phiếu cũ và tiền đã nhận; hai lần bấm
	# chồng nhau thì lần sau đợi, đọc lại, gặp phiếu của lần trước và dừng.
	# Khoá cả số đơn cũ: hai hoá đơn không cùng lấy một khoản OnePay.
	frappe.db.sql("select name from `tabSales Invoice` where name=%s for update", (si_name,))
	don_cu = so_don_hop_le(don_cu) if str(don_cu or "").strip() else ""
	if not don_cu:
		return _tao_tien_du(si_name, ly_do, dien_giai, so_tien, ten_tk, so_tk, ngan_hang, sdt_khach, tep, "")
	khoa = "vgb_tien_du_don:%s" % don_cu
	r = frappe.db.sql("select get_lock(%s, 20)", (khoa,))
	if not (r and r[0] and r[0][0] == 1):
		frappe.throw("Đơn %s đang được người khác lập phiếu. Đợi vài giây rồi mở lại." % don_cu)
	try:
		return _tao_tien_du(si_name, ly_do, dien_giai, so_tien, ten_tk, so_tk, ngan_hang, sdt_khach, tep, don_cu)
	finally:
		frappe.db.sql("select release_lock(%s)", (khoa,))


def _tao_tien_du(si_name, ly_do, dien_giai, so_tien, ten_tk, so_tk, ngan_hang, sdt_khach, tep, don_cu):
	si = frappe.get_doc(SI, si_name)
	_kiem_tra_duoc(si)
	# Đọc SAU khoá bằng câu đọc khoá: câu đọc thường của MariaDB có thể thấy
	# ảnh chụp từ trước khi lần bấm kia ghi phiếu (H8 loại 1).
	cu = frappe.db.sql("select name, trang_thai from `tab%s` where hoa_don=%%s and trang_thai!='Da huy' "
		"limit 1 for update" % DT, (si.name,), as_dict=True)
	if cu:
		frappe.throw("Đơn %s đã có yêu cầu hoàn tiền %s đang ở trạng thái \"%s\", đừng gửi thêm yêu cầu thứ hai."
			% (si.name, cu[0].name, cu[0].trang_thai))
	if don_cu:
		don_cu = _kiem_don_cu(si, don_cu, khoa=True)

	ly_do = (ly_do or "").strip()
	if ly_do not in LY_DO_DU:
		frappe.throw("Phải chọn lý do. Chọn một trong: %s." % ", ".join(LY_DO_DU))
	if ly_do == "Khac" and not (dien_giai or "").strip():
		frappe.throw('Lý do "Khác" thì phải ghi rõ vì sao dư. Vui lòng gõ vào ô Diễn giải.')

	# TRAN TINH LAI O MAY CHU (QT-19), khong tin con so man hinh gui len.
	nhan = _tien_da_nhan_tien_du(si, don_cu)
	duoc, tran, nhac = tran_tien_du(nhan, flt(si.grand_total))
	if not duoc:
		frappe.throw(nhac)
	tien = flt(so_tien) or tran
	if tien > tran + 0.5:
		frappe.throw(
			"Số tiền chuyển lại (%s đ) lớn hơn phần khách nộp dư (%s đ). Đơn này "
			"đã nhận %s đ, giá trị đơn %s đ. Sửa lại số tiền cho đúng phần dư, "
			"hoặc nếu khách trả hàng thì dùng nút Hoàn tiền."
			% (_tien_vn(tien), _tien_vn(tran), _tien_vn(nhan), _tien_vn(si.grand_total))
		)

	tk = re.sub(r"\s+", "", str(so_tk or ""))
	if not tk or not (ten_tk or "").strip() or not (ngan_hang or "").strip():
		frappe.throw(
			"Còn thiếu thông tin tài khoản nhận tiền. Điền đủ tên ngân hàng, số tài "
			"khoản và tên chủ tài khoản của khách rồi gửi lại."
		)

	ho_so = frappe.get_doc({
		"doctype": DT,
		"hoa_don": si.name,
		"diem_ban": _diem_cua_si(si),
		"khach": si.customer,
		"so_tien": tien,
		"loai_hoan": LOAI_TIEN_DU,
		"don_tra_tien": (don_cu or None) if co_o_don_tra_tien() else None,
		"ly_do": "Khac",
		"dien_giai": ("[Tiền nộp thừa] %s. %s%s" % (ly_do, (dien_giai or "").strip(),
			(" Khách trả OnePay ở đơn Pancake %s." % don_cu) if don_cu else "")).strip(),
		"trang_thai": "Cho chi",
		"ten_tk": (ten_tk or "").strip(),
		"so_tk": tk,
		"ngan_hang": (ngan_hang or "").strip() or None,
		"sdt": sdt(sdt_khach) or "",
		"nguoi_duyet": frappe.session.user,
		"cach_duyet": "Gui duyet tu man Chi tiet don (tien nop thua)",
		"noi_dung_ck": noi_dung_ck(si.name),
	})
	ho_so.flags.ignore_permissions = True
	ho_so.insert(ignore_permissions=True)

	anh = _doc_tep(tep)
	dinh = _dinh_kem(ho_so.name, anh) if anh else 0
	frappe.db.commit()

	da_gui, nguoi_nhan = _bao_ke_toan(ho_so, si)
	return {
		"ok": 1,
		"ho_so": ho_so.name,
		"so_tien": tien,
		"tran": tran,
		"da_nhan": nhan,
		"tong_don": flt(si.grand_total),
		"so_anh": dinh,
		"noi_dung_ck": ho_so.noi_dung_ck,
		"da_bao_ke_toan": da_gui,
		"nguoi_nhan": nguoi_nhan,
	}


def _doc_tep(tep):
	"""Chuan hoa danh sach tep tu man gui len. Tra list rong neu khong co."""
	if not tep:
		return []
	if isinstance(tep, str):
		try:
			tep = json.loads(tep)
		except Exception:
			return []
	if isinstance(tep, dict):
		tep = [tep]
	ra = []
	for t in tep or []:
		if not isinstance(t, dict):
			continue
		if (t.get("noi_dung") or "").strip():
			ra.append({"ten": (t.get("ten") or "bang-chung.jpg").strip(), "noi_dung": t["noi_dung"]})
	return ra


def _dinh_kem(ma_ho_so, anh):
	"""Ghi anh bang chung vao ho so. Tra so tep dinh duoc.

	Loi mot tep khong duoc lam do ca yeu cau: ho so da lap roi, va Sales
	dinh bu duoc tep con thieu tren man danh sach.
	"""
	n = 0
	for a in anh:
		try:
			noi = a["noi_dung"]
			if "," in noi and noi[:5] in ("data:", "DATA:"):
				noi = noi.split(",", 1)[1]
			f = frappe.get_doc(
				{
					"doctype": "File",
					"file_name": a["ten"],
					"attached_to_doctype": DT,
					"attached_to_name": ma_ho_so,
					"content": noi,
					"decode": True,
					"is_private": 1,
				}
			)
			f.flags.ignore_permissions = True
			f.insert(ignore_permissions=True)
			n += 1
		except Exception:
			frappe.log_error(frappe.get_traceback(), "hoan_tien: dinh kem bang chung loi")
	return n


VAI_KE_TOAN = ("Accounts Manager", "Accounts User")


def _bao_ke_toan(ho_so, si):
	"""Bao nhom ke toan co yeu cau hoan tien moi. Tra (da_gui, danh_sach).

	Anh Viet chot 16/08/2026: gui cho MOI nguoi mang vai tro ke toan tren
	he, khong khai dia chi co dinh. v604: anh Việt 18/10/2026 bỏ email, báo
	Zalo (tin "Yêu cầu hoàn tiền chờ chi"): nhóm nào tích tin này thì nhận,
	không còn dò người theo vai. danh_sach trả rỗng (không còn email người nhận).
	Số tài khoản của khách không đưa vào nhóm chat: kế toán mở màn Hoàn tiền.

	Ham nay KHONG BAO GIO nem loi: ho so da lap xong roi, kenh bao hong
	thi ke toan van thay yeu cau tren man danh sach. Nem loi o day la lam
	hong mot viec da thanh cong.
	"""
	try:
		from urllib.parse import quote_plus

		from vagabond import kenh_zalo

		tien = "{:,.0f}".format(flt(ho_so.so_tien)).replace(",", ".")
		tong = "{:,.0f}".format(flt(si.grand_total)).replace(",", ".")
		phan = "toàn bộ đơn" if flt(ho_so.so_tien) >= flt(si.grand_total) - 0.5 else "một phần đơn"
		ly_do = (ho_so.ly_do or "") + ((": " + ho_so.dien_giai) if ho_so.dien_giai else "")
		# v1239: đính đoạn chat vào phiếu và nói luôn kết quả soát trong tin (không có số tài khoản, không có nội dung chat).
		from vagabond import soat_hoan_tien

		soat = soat_hoan_tien.luc_gui(ho_so.name)
		ten = kenh_zalo.bao_hoac_ghi_loi(
			"viec", "cong_no", "Yêu cầu hoàn tiền %s đ chờ chi: %s" % (tien, ho_so.name),
			["Hoá đơn gốc %s (tổng %s đ), hoàn %s" % (si.name, tong, phan),
				"Lý do: %s" % (ly_do or "chưa ghi")] + (["Hệ thống soát: %s" % soat] if soat else []) + [
				"Người gửi: %s" % (ho_so.nguoi_duyet or ""),
				"Nội dung CK: %s" % (ho_so.noi_dung_ck or ""),
				"Mở link bên dưới để xem tài khoản nhận, ảnh khách gửi và xuất thông tin chuyển khoản MB Biz.",
				"Tiền chỉ ghi sổ sau khi có Uỷ nhiệm chi từ e-banking đính kèm."],
			link=frappe.utils.get_url("/hoan-tien?mo=" + quote_plus(ho_so.name)), khoa="hoan-tien:" + ho_so.name,
			nguoi="Kế toán", nguon=ho_so.name, ma_tin="kt_hoan_tien")
		return (1 if ten else 0), []
	except Exception:
		frappe.log_error(frappe.get_traceback(), "hoan_tien: bao ke toan loi")
		return 0, []


def soan_da_hoan(ho_so, khach, hoa_don, ly_do):
	"""THUẦN (v613): tin cho Sales khi kế toán đã hoàn tiền xong. Tin bán hàng nên KHÔNG có số
	tiền (anh Việt 27/10/2026), không có số tài khoản khách."""
	return ("Đã hoàn tiền cho khách %s" % (khach or "").strip()).strip(), [
		"Phiếu hoàn %s của hoá đơn %s" % (ho_so, hoa_don or "chưa rõ"),
		"Lý do: %s" % ((ly_do or "").strip() or "chưa ghi"),
		"Sales báo khách đã chuyển tiền hoàn; khách chưa nhận thì báo kế toán kèm mã phiếu."]


def _bao_sales_da_hoan(ho_so):
	"""Báo nhóm bán hàng: không bao giờ ném lỗi trừ lỗi làm chết giao dịch."""
	try:
		from vagabond import kenh_zalo

		d = frappe.db.get_value(DT, ho_so, ["khach", "hoa_don", "ly_do"], as_dict=True) or {}
		tieu, dong = soan_da_hoan(ho_so, d.get("khach"), d.get("hoa_don"), d.get("ly_do"))
		kenh_zalo.bao_hoac_ghi_loi("thong_bao", "ban_hang", tieu, dong, link=frappe.utils.get_url("/hoan-tien"),
			khoa="hoan-tien-xong:%s" % ho_so, nguon=ho_so, ma_tin="bh_hoan_tien_xong")
	except Exception as e:
		from vagabond.loi_csdl import chet_giao_dich
		if chet_giao_dich(e):
			raise
		frappe.log_error(frappe.get_traceback(), "hoan_tien: bao sales da hoan loi")


def don_da_co_phieu(ds_ma):
	"""{mã đơn: hoá đơn} của các đơn đã có phiếu hoàn tiền hay chuyển lại tiền dư chưa huỷ."""
	si = {s.name: s.custom_pancake_id for s in frappe.get_all(SI, filters={"custom_pancake_id": ["in", list(ds_ma) or [""]],
		"docstatus": ["<", 2]}, fields=["name", "custom_pancake_id"], limit_page_length=0)}
	if not si:
		return {}
	return {si[h]: h for h in frappe.get_all(DT, filters={"hoa_don": ["in", list(si)], "trang_thai": ["!=", "Da huy"]},
		pluck="hoa_don", limit_page_length=0)}


def _kiem_tra_duoc(si):
	"""Hoa don nay con tra duoc khong. Nem loi theo QT-24 neu khong."""
	if cint(si.docstatus) != 1:
		frappe.throw(
			"Hoá đơn %s chưa ghi sổ nên không dùng luồng hoàn tiền. Bill chưa ghi sổ "
			"thì sửa hoặc huỷ thẳng là được." % si.name
		)
	if cint(si.get("vgb_huy")):
		frappe.throw("Hoá đơn %s đã mang dấu huỷ nên không hoàn tiền được." % si.name)
	cu = frappe.db.get_value(SI, {"return_against": si.name, "docstatus": 1}, "name")
	if cu:
		frappe.throw(
			"Hoá đơn %s đã có phiếu trả hàng %s rồi. Mở phiếu đó ra xem, đừng lập "
			"thêm phiếu thứ hai." % (si.name, cu)
		)
	# Yeu cau dang cho ke toan xu thi khong cho gui yeu cau thu hai. Khong
	# co chot nay thi Sales bam hai lan la ke toan nhan hai thu giong nhau
	# va chuyen tien hai lan.
	ho = frappe.db.get_value(
		DT, {"hoa_don": si.name, "trang_thai": ["!=", "Da huy"]}, ["name", "trang_thai"], as_dict=True
	)
	if ho:
		frappe.throw(
			"Đơn %s đã có yêu cầu hoàn tiền %s đang ở trạng thái \"%s\". Mở màn Hoàn "
			"tiền / Trả hàng để xem, đừng gửi thêm yêu cầu thứ hai."
			% (si.name, ho["name"], ho["trang_thai"])
		)


def _kiem_huy_nhap_duoc(si):
	"""Don nhap nay co lap phieu huy va hoan tien duoc khong.

	Nguoc han `_kiem_tra_duoc`: o kia doi docstatus PHAI bang 1, o day doi
	PHAI bang 0. Hai cua khong dung chung duoc mot phep kiem.
	"""
	if cint(si.docstatus) != 0:
		frappe.throw(
			"Hoá đơn %s đã ghi sổ rồi nên không dùng cửa này. Đơn đã ghi sổ thì "
			"dùng nút Hoàn tiền hoặc Chuyển lại tiền dư, vì lúc đó doanh thu đã "
			"ghi nhận và phải khử bằng một tờ ngược chiều." % si.name
		)
	if cint(si.get("vgb_tam_tinh") or 0):
		frappe.throw(
			"Phiếu %s là phiếu tạm tính, tức phiếu giữ món chứ khách chưa trả "
			"tiền. Không có khoản nào để hoàn." % si.name
		)
	# Don nhap thi khong the co hoa don dien tu. Neu co that thi du lieu dang
	# o trang thai khong ai luong truoc duoc, dung cho may tu quyet.
	so_hddt = (si.get("custom_hddt_so") or "").strip()
	if so_hddt:
		frappe.throw(
			"Đơn %s còn ở dạng nháp mà đã mang số hoá đơn điện tử %s. Đây là "
			"trạng thái bất thường, hệ thống không tự xử. Báo quản trị hệ thống trước khi làm "
			"gì tiếp." % (si.name, so_hddt)
		)
	ho = frappe.db.get_value(
		DT, {"hoa_don": si.name, "trang_thai": ["!=", "Da huy"]},
		["name", "trang_thai"], as_dict=True,
	)
	if ho:
		frappe.throw(
			"Đơn %s đã có phiếu hoàn tiền %s đang ở trạng thái \"%s\". Mở màn Hoàn "
			"tiền để xem, đừng gửi thêm phiếu thứ hai."
			% (si.name, ho["name"], ho["trang_thai"])
		)


@frappe.whitelist()
def xem_huy_nhap(si_name=None):
	"""Don nhap nay huy va hoan lai duoc bao nhieu. Man hinh hoi TRUOC khi mo form."""
	from vagabond.ban_hang import _kiem_quyen_ban

	_kiem_quyen_ban()
	si = frappe.get_doc(SI, si_name)
	nhan = _tien_da_nhan(si)
	duoc, tran, nhac = tran_huy_nhap(nhan, flt(si.grand_total))
	cu = frappe.db.get_value(
		DT, {"hoa_don": si.name, "trang_thai": ["!=", "Da huy"]},
		["name", "trang_thai", "so_tien", "loai_hoan"], as_dict=True,
	)
	da_huy = cint(si.get("vgb_huy") or 0)
	return {
		"duoc": 1 if duoc and not cu and cint(si.docstatus) == 0 else 0,
		"tran": tran,
		"da_nhan": nhan,
		"tong_don": flt(si.grand_total),
		"da_huy": da_huy,
		"ly_do": list(LY_DO_HUY),
		"da_co": cu or None,
		"vi_sao": (
			("Đơn này đã có phiếu %s đang ở trạng thái \"%s\", xử lý xong phiếu đó "
			 "rồi mới lập phiếu mới được." % (cu["name"], cu["trang_thai"])) if cu
			else ("Hoá đơn này đã ghi sổ rồi, dùng nút Hoàn tiền chứ không dùng cửa này."
			      if cint(si.docstatus) != 0 else nhac)
		),
	}


@frappe.whitelist()
def tao_huy_nhap(
	si_name=None,
	ly_do=None,
	dien_giai="",
	so_tien=0,
	ten_tk="",
	so_tk="",
	ngan_hang="",
	sdt_khach="",
	otp=None,
	tep=None,
):
	"""Huy mot don CHUA GHI SO va tra lai tien khach da chuyen.

	Anh Viet giao 21/08/2026.

	THU TU HAI BUOC KHONG DUOC DAO
	------------------------------
	Danh dau huy don TRUOC, lap phieu SAU.

	Lam nguoc lai ma buoc sau hong thi con lai mot don nhap chua danh dau,
	va chuoi cuoi ngay luc 23:00 se ghi so no roi phat hanh hoa don dien tu.
	Con lam dung thu tu ma buoc sau hong thi chi con mot don da huy khong co
	phieu hoan - kho chiu, nhung sua lai duoc bang cach bam lai, va khong to
	hoa don thue nao bi dinh vao.

	VE KE TOAN
	----------
	Tien khach chuyen vao khi chua giao hang va chua ghi so KHONG phai doanh
	thu. Do la tien khach ung truoc, minh giu ho va dang no khach dung bang
	so do. Huy don la tra lai khoan giu ho. Nen o day KHONG lap hoa don tra
	hang, khong khu doanh thu, khong dinh gi den hoa don dien tu - giong het
	luong Tien nop thua, chi khac ly do.

	OTP: dat co huy la thao tac da co san mot chot kiem soat la ma OTP quan
	ly. Cua moi nay dung lai dung chot do chu khong tu mo mot duong vong.
	"""
	from vagabond import chung_tu
	from vagabond.ban_hang import _ghi_vet, _kiem_quyen_ban, _otp_kiem

	_kiem_quyen_ban()
	si = frappe.get_doc(SI, si_name)
	_kiem_huy_nhap_duoc(si)

	ly_do = (ly_do or "").strip()
	if ly_do not in LY_DO_HUY:
		frappe.throw("Phải chọn lý do huỷ. Chọn một trong: %s." % ", ".join(LY_DO_HUY))
	if ly_do == "Khac" and not (dien_giai or "").strip():
		frappe.throw('Lý do "Khác" thì phải ghi rõ vì sao huỷ. Vui lòng gõ vào ô Diễn giải.')

	# TRAN TINH LAI O MAY CHU (QT-19), khong tin con so man hinh gui len.
	nhan = _tien_da_nhan(si)
	duoc, tran, nhac = tran_huy_nhap(nhan, flt(si.grand_total))
	if not duoc:
		frappe.throw(nhac)
	tien = flt(so_tien) or tran
	if tien > tran + 0.5:
		frappe.throw(
			"Số tiền hoàn (%s đ) lớn hơn số máy thấy đã nhận cho đơn này (%s đ). "
			"Chỉ trả lại được đúng phần đã thật sự nhận."
			% (_tien_vn(tien), _tien_vn(tran))
		)

	tk = re.sub(r"\s+", "", str(so_tk or ""))
	if not tk or not (ten_tk or "").strip() or not (ngan_hang or "").strip():
		frappe.throw(
			"Còn thiếu thông tin tài khoản nhận tiền. Điền đủ tên ngân hàng, số tài "
			"khoản và tên chủ tài khoản của khách rồi gửi lại."
		)

	cach = _otp_kiem(otp, "huỷ đơn chưa ghi sổ và hoàn tiền")

	ghi = ("[Huỷ đơn chưa ghi sổ] %s. %s" % (ly_do, (dien_giai or "").strip())).strip()

	# BUOC MOT: danh dau huy. Lam truoc de chuoi ghi so cuoi ngay khong bao
	# gio cham toi don nay nua, ke ca khi buoc hai o duoi hong.
	if not cint(si.get("vgb_huy") or 0):
		_ghi_vet(
			si.name,
			"Huỷ đơn chưa ghi sổ và hoàn %s đ cho khách. Lý do: %s"
			% (_tien_vn(tien), ly_do),
			cach,
		)
		chung_tu.danh_dau_huy(si, ghi, ghi_vet=False)
		frappe.db.commit()

	# BUOC HAI: lap phieu gui ke toan.
	ho_so = frappe.get_doc({
		"doctype": DT,
		"hoa_don": si.name,
		"diem_ban": _diem_cua_si(si),
		"khach": si.customer,
		"so_tien": tien,
		"loai_hoan": LOAI_HUY_NHAP,
		"ly_do": "Khac",
		"dien_giai": ghi,
		"trang_thai": "Cho chi",
		"ten_tk": (ten_tk or "").strip(),
		"so_tk": tk,
		"ngan_hang": (ngan_hang or "").strip() or None,
		"sdt": sdt(sdt_khach) or "",
		"nguoi_duyet": frappe.session.user,
		"cach_duyet": "Gui duyet tu man Chi tiet don (huy don chua ghi so)",
		"noi_dung_ck": noi_dung_ck(si.name),
	})
	ho_so.flags.ignore_permissions = True
	ho_so.insert(ignore_permissions=True)

	anh = _doc_tep(tep)
	dinh = _dinh_kem(ho_so.name, anh) if anh else 0
	frappe.db.commit()

	da_gui, nguoi_nhan = _bao_ke_toan(ho_so, si)
	return {
		"ok": 1,
		"ho_so": ho_so.name,
		"so_tien": tien,
		"tran": tran,
		"da_nhan": nhan,
		"tong_don": flt(si.grand_total),
		"da_huy_don": 1,
		"so_anh": dinh,
		"noi_dung_ck": ho_so.noi_dung_ck,
		"da_bao_ke_toan": da_gui,
		"nguoi_nhan": nguoi_nhan,
	}


def _sinh_chung_tu(ho_so):
	"""Nhip 2: TIEN DA RA THAT roi thi moi sinh chung tu.

	Chay tu duong doi soat SePay, khong ai goi tay. Sinh theo dung thu tu:
	  1. Hoa don tra hang  - khu doanh thu dung bang so tien da hoan
	  2. But diem hai chieu - thu hoi diem tang, tra lai diem khach da tieu
	  3. Phieu chuyen kho sang Kho Hang Huy, de NHAP - chi khi hoan TOAN BO
	  4. Phieu chi, de NHAP - ke toan dinh UNC roi moi ghi so

	Vi sao hoan MOT PHAN thi khong lap phieu kho: hoan mot phan nghia la
	khach giu lai banh va duoc bu mot phan tien. Khong co cai banh nao di
	ve kho ca. Lap phieu kho luc do la khai mot duong hang khong ton tai.

	Vi sao phieu chi van de NHAP du tien da di roi: chi Dung chot 16/08 -
	dong sao ke SePay KHONG phai giay bao No hop le, ho so lam viec voi Cuc
	Thue bat buoc co tep Uy nhiem chi tai tu e-banking. Nen may dien san moi
	o, con nut ghi so van nam trong tay ke toan sau khi dinh kem UNC.

	Ham nay chay mot lan cho moi ho so. Da co hoa don tra thi thoat ngay.
	"""
	if ho_so.get("hoa_don_tra"):
		return {"bo_qua": 1, "vi_sao": "Hồ sơ này đã sinh chứng từ rồi."}
	loai = (ho_so.get("loai_hoan") or "").strip()

	# HUỶ ĐƠN PANCAKE: không có hoá đơn nào để mở, nên nhánh này phải đứng
	# TRƯỚC dòng đọc Sales Invoice bên dưới, nếu không là nổ ngay tại đó.
	#
	# Cả cụm sinh ở đây chứ không sinh lúc Sales bấm gửi. Lý do đầy đủ nằm ở
	# đầu `_lap_cap_phieu_huy_don`.
	if loai == LOAI_HUY_PANCAKE:
		if ho_so.get("phieu_chi"):
			return {"bo_qua": 1, "vi_sao": "Hồ sơ này đã sinh chứng từ rồi."}
		thu, chi = _lap_cap_phieu_huy_don(ho_so)
		ho_so.phieu_chi = chi.name if chi else None
		if thu and ho_so.meta.has_field("phieu_thu"):
			ho_so.phieu_thu = thu.name
		ho_so.flags.ignore_permissions = True
		ho_so.save(ignore_permissions=True)
		return {
			"bo_qua": 0, "hoa_don_tra": "", "phieu_kho": "",
			"phieu_chi": ho_so.phieu_chi, "phieu_thu": thu.name if thu else "",
			"toan_bo": 0, "loai": loai,
		}

	si = frappe.get_doc(SI, ho_so.hoa_don)

	# HAI LOAI PHIEU KHONG DUNG TOI DOANH THU di chung mot duong: chi mot
	# phieu chi, khong hoa don tra hang, khong thu hoi diem, khong phieu kho.
	#
	# TIEN NOP THUA: khach nhan du hang, gia dung, doanh thu dung. Khoan du
	# la tien minh giu ho khach. Khu doanh thu de tra mot khoan nop thua la
	# ghi sai ban chat, va lam so lech voi to hoa don dien tu dang DUNG.
	#
	# HUY DON CHUA GHI SO: don chua bao gio duoc ghi nhan doanh thu, khong co
	# gi de khu. Tien khach chuyen vao khi chua giao hang la tien ung truoc,
	# minh giu ho. Lap hoa don tra hang o day la khu mot khoan doanh thu chua
	# ton tai, va de lam duoc dieu do thi truoc het phai ghi so mot to hoa
	# don khong co that.
	#
	# Nhanh nay dat TRUOC phep tim Kho Hang Huy la co y: hai loai phieu nay
	# khong dung den kho, nen mot cai kho chua dung xong khong duoc phep chan
	# duong tra tien cho khach.
	if loai in (LOAI_TIEN_DU, LOAI_HUY_NHAP):
		pe = _lap_phieu_chi_du(si, ho_so)
		ho_so.phieu_chi = pe.name if pe else None
		ho_so.dien_giai = (
			(ho_so.dien_giai or "").strip()
			+ ("\n" if ho_so.dien_giai else "")
			+ (
				("Trả lại tiền khách nộp thừa. KHÔNG lập hoá đơn trả hàng, doanh thu "
				 "của đơn giữ nguyên %s đ và hoá đơn điện tử không phải điều chỉnh."
				 % _tien_vn(si.grand_total))
				if loai == LOAI_TIEN_DU
				else
				("Trả lại tiền của đơn đã huỷ khi còn ở dạng nháp. Đơn chưa từng "
				 "được ghi sổ nên KHÔNG có doanh thu để khử, KHÔNG lập hoá đơn trả "
				 "hàng và KHÔNG có hoá đơn điện tử nào phải xử lý.")
			)
		).strip()
		ho_so.flags.ignore_permissions = True
		ho_so.save(ignore_permissions=True)
		return {
			"bo_qua": 0, "hoa_don_tra": "", "phieu_kho": "",
			"phieu_chi": ho_so.phieu_chi, "toan_bo": 0, "loai": loai,
		}

	kho = kho_huy(si.company)
	if not kho:
		frappe.log_error("Chua dung duoc Kho Hang Huy", "hoan_tien: sinh chung tu loi")
		return {"bo_qua": 1, "vi_sao": "Chưa dựng được Kho Hàng Hủy."}

	tien = flt(ho_so.so_tien)
	toan_bo = tien >= flt(si.grand_total) - 0.5

	tra = _lap_hoa_don_tra(si, kho, ho_so.ly_do, ho_so.name, tien)
	ho_so.hoa_don_tra = tra.name

	_thu_hoi_diem(si, tra.name, ho_so.ly_do)

	phieu_kho = ""
	if toan_bo:
		phieu_kho = _chuyen_kho_huy(si, tra, kho, ho_so.ly_do)
	else:
		ho_so.dien_giai = (
			(ho_so.dien_giai or "").strip()
			+ ("\n" if ho_so.dien_giai else "")
			+ "Hoàn một phần nên khách giữ lại hàng, không lập phiếu chuyển Kho Hàng Hủy."
		).strip()

	pe = _lap_phieu_chi(si, tra, ho_so)
	ho_so.phieu_chi = pe.name if pe else None
	ho_so.flags.ignore_permissions = True
	ho_so.save(ignore_permissions=True)
	return {
		"bo_qua": 0,
		"hoa_don_tra": tra.name,
		"phieu_kho": phieu_kho,
		"phieu_chi": ho_so.phieu_chi,
		"toan_bo": 1 if toan_bo else 0,
	}


def _lap_hoa_don_tra(si, kho, ly_do, ma_ho_so, so_tien=0):
	"""Hoa don tra hang, hang ve KHO HANG HUY chu khong ve kho ban.

	Hoan MOT PHAN (anh Viet mo muc 50% ngay 16/08/2026)
	---------------------------------------------------
	Hoan mot phan thi khach GIU LAI banh, chi duoc bu mot phan tien. Nen to
	tra hang phai mang dung so tien hoan chu khong phai ca don.

	Cach lam: ha don gia tung dong theo dung ty le, GIU NGUYEN so luong.
	Co y KHONG dung o chiet khau tong, vi dung chiet khau thi to nay dinh
	dung cai loi em vua tim ra sang nay - duong xuat hoa don dien tu doc
	so tien TRUOC chiet khau, va da lam 213 to xuat cao hon so thuc thu.
	Ha don gia thi moi duong doc ra deu ra cung mot con so.
	"""
	from erpnext.accounts.doctype.sales_invoice.sales_invoice import make_sales_return

	tra = make_sales_return(si.name)
	tong = flt(si.grand_total)
	tien = flt(so_tien) or tong
	# Tổng TRƯỚC chiết khấu tổng = tổng phải trả + chiết khấu tổng. Không
	# dùng si.total: giá chưa gồm thuế thì si.total thiếu phần thuế.
	ty_le, bo_ck = ty_le_ha_gia(tien, tong + flt(si.get("discount_amount")), tong)
	if any(d.get('vgb_combo_luong') for d in si.items):
		# Bồi hoàn tiền, khách giữ hàng: không được suy tiền từ lượng trả.
		# Cửa combo chia đúng tổng này từ tiền nguồn, kể cả bill có chiết khấu.
		tra.vgb_combo_hoan_tien = tien
	if bo_ck:
		_ha_theo_ty_le(tra, ty_le)
		for d in tra.items:
			d.discount_amount = 0
			d.discount_percentage = 0
		# Chiết khấu tổng của đơn gốc đã nằm sẵn trong tỷ lệ, chép sang nữa
		# là trừ hai lần (HT-2026-02900).
		tra.discount_amount = 0
		tra.additional_discount_percentage = 0
		# SOÁT LẠI BẰNG CHÍNH PHÉP TÍNH CỦA ERPNEXT (Codex #358): chiết khấu
		# đặt trên Tổng sau thuế hay Tổng trước thuế, thuế gồm trong giá hay
		# cộng thêm, mỗi kiểu ra một mẫu số khác. Thay vì đoán mẫu số, cho
		# ERPNext tính lại rồi nắn tỷ lệ cho tới khi tờ trả đúng số tiền hoàn.
		_nan_dung_tien(tra, tien, si)
	# update_stock = 0, GIONG HET moi hoa don khac cua he.
	#
	# Ban dau em dat 1 de hang tu chay thang vao kho huy. Chay thu that
	# ngay 16/08/2026 thi ERPNext tu choi:
	#
	#     'Cap nhat kho' khong the chon vi MH khong duoc giao qua HDB-...
	#
	# Doc lai moi hieu: CA HE nay chay update_stock = 0 co chu y - ghi chu
	# dau ban_hang.py noi ro "GIAI DOAN 1 KHONG cap nhat kho, chi ghi doanh
	# thu", kho do kiem banh lo rieng. Ban ra khong tru kho, nen tra ve ma
	# cong kho la CONG KHONG cua ai ca: ton kho phinh len bang so hang von
	# chua bao gio bi tru.
	#
	# Nen to tra hang theo dung nep cua he, con duong hang di vao kho huy
	# tach ra thanh mot phieu chuyen kho rieng - xem _chuyen_kho_huy.
	tra.update_stock = 0
	tra.set_posting_time = 1
	tra.posting_date = nowdate()
	for d in tra.items:
		# Van ghi kho huy len tung dong de doc to nay la biet hang di dau,
		# du dong nay khong sinh but kho nao.
		d.warehouse = kho
		d.target_warehouse = None
	# CHEP LAI CAC TRUONG TU THEM CUA HE.
	#
	# make_sales_return chi chep nhung truong ERPNext biet; cac truong do
	# minh tu them thi no khong biet, nen to tra hang ra doi TRONG khong.
	# Va hook kiem_truoc_khi_luu chan ngay: "Hoa don chua chon nguon don".
	# Bat duoc khi chay thu that 16/08/2026.
	#
	# Chep chu khong dat mac dinh: to tra hang phai doi soat ve dung cai san
	# va dung cai quay ma don goc da ban, khong thi cuoi thang so lieu tra
	# hang khong khop voi so lieu ban ra o bat ky kenh nao.
	for o in (
		"custom_nguon", "vgb_pt_thanh_toan", "vgb_quay", "vgb_khach_no",
		"vgb_so_ban", "vgb_xhd_ten", "vgb_ma_tham_chieu",
	):
		try:
			if si.get(o) is not None and tra.meta.has_field(o):
				tra.set(o, si.get(o))
		except Exception:
			pass
	tra.remarks = ("Trả hàng %s. Lý do: %s. Hồ sơ %s." % (si.name, ly_do, ma_ho_so))[:500]
	tra.flags.ignore_permissions = True
	# Nhip dong bo Pancake khoa mot ma don cho mot hoa don; to tra hang mang
	# cung ma se dinh chot do, nen bo ma di. To tra hang khong phai mot don
	# ban moi.
	tra.custom_pancake_id = None
	# Luồng này chi tiền lại cho khách nên tờ trả hàng giữ Có 131 (hach_toan_ban).
	tra.flags.vgb_hoan_tien_khach = True
	tra.insert(ignore_permissions=True)
	tra.submit()
	return tra


def _ha_theo_ty_le(tra, k):
	"""Hạ MỌI phần tiền của tờ trả hàng theo cùng một tỷ lệ.

	Một chỗ duy nhất làm việc này, để đường hạ lần đầu và đường nắn lại không
	bao giờ hạ hai bộ ô khác nhau: hạ đơn giá mà bỏ quên dòng thuế ghi thẳng
	số tiền là đảo đủ 100% thuế trong khi chỉ đảo một phần tiền hàng
	(Codex #358 vòng 19)."""
	for d in tra.items:
		d.rate = flt(d.rate) * k
		d.price_list_rate = flt(d.get("price_list_rate")) * k
	for t in tra.get("taxes") or []:
		o = o_thue_can_nan(t.get("charge_type"), t.get("dont_recompute_tax"))
		if o:
			setattr(t, o, flt(t.get(o)) * k)


def o_thue_can_nan(charge_type, dung_yen=0):
	"""Ô nào của dòng thuế phải hạ theo cùng tỷ lệ với đơn giá. THUẦN.

	Trả "" nghĩa là dòng đó TỰ co theo tiền hàng (thuế tính theo phần trăm),
	không được đụng vào.

	Codex #358 vòng 19: dòng "Actual" ghi thẳng số tiền nên ERPNext giữ
	nguyên khi đơn giá hạ; hoàn một nửa đơn mà vẫn đảo đủ 100% tiền thuế thì
	tổng vẫn đúng còn doanh thu và thuế thì sai. Dòng "On Item Quantity"
	cũng vậy vì số lượng trên tờ trả giữ nguyên, và dòng bật
	`dont_recompute_tax` thì ERPNext không tính lại dù kiểu gì."""
	if dung_yen:
		return "tax_amount"
	ct = str(charge_type or "").strip()
	if ct == "Actual":
		return "tax_amount"
	if ct == "On Item Quantity":
		return "rate"
	return ""


def thue_dung_ty_le(net_tra, thue_tra, net_goc, thue_goc, dung_sai=1.0):
	"""Tờ trả hàng có đảo thuế đúng tỷ lệ với tiền hàng không. THUẦN.

	Trả (đúng, tiền thuế mong đợi). Soát tỷ lệ chứ không soát tổng: tổng có
	thể đúng trong khi phần hàng và phần thuế chia sai (Codex #358 vòng 19)."""
	n_goc, t_goc = abs(flt(net_goc)), abs(flt(thue_goc))
	n_tra, t_tra = abs(flt(net_tra)), abs(flt(thue_tra))
	if n_goc <= 0:
		return True, t_tra
	mong = t_goc * n_tra / n_goc
	return abs(t_tra - mong) <= abs(flt(dung_sai)), mong


def _nan_dung_tien(tra, tien, goc=None, so_lan=4):
	"""Nắn đơn giá tờ trả hàng cho tổng bằng đúng số tiền hoàn.

	Dùng chính phép tính của ERPNext (`calculate_taxes_and_totals`) rồi chia
	lại tỷ lệ, nên không phụ thuộc chiết khấu đặt ở đâu hay thuế gồm trong
	giá hay không. Lệch quá 1 đồng sau `so_lan` lượt thì DỪNG, vì tờ trả sai
	số tiền là sai cả doanh thu lẫn hoá đơn điện tử.

	Dòng thuế ghi thẳng số tiền không tự co theo đơn giá nên phải hạ cùng tỷ
	lệ, xem `o_thue_can_nan`. Soát lại bằng cả TỶ LỆ giữa thuế và tiền hàng,
	không chỉ bằng tổng (Codex #358 vòng 19)."""
	tien = flt(tien)
	for _ in range(so_lan):
		tra.run_method("calculate_taxes_and_totals")
		hien = abs(flt(tra.get("grand_total")))
		if hien <= 0:
			break
		if abs(hien - tien) <= 1:
			break
		_ha_theo_ty_le(tra, tien / hien)
	tra.run_method("calculate_taxes_and_totals")
	if abs(abs(flt(tra.get("grand_total"))) - tien) > 1:
		frappe.throw(
			"Không nắn được tờ trả hàng về đúng số tiền hoàn %s đ (đang ra %s đ). "
			"Kiểm lại chiết khấu và thuế trên hoá đơn gốc rồi báo kỹ thuật."
			% (tien, abs(flt(tra.get("grand_total"))))
		)
	if goc is None:
		return
	# Mỗi dòng hàng làm tròn tới đồng nên cho phép lệch theo số dòng.
	dung, mong = thue_dung_ty_le(
		tra.get("net_total"), tra.get("total_taxes_and_charges"),
		goc.get("net_total"), goc.get("total_taxes_and_charges"),
		1 + len(tra.get("items") or []))
	if not dung:
		frappe.throw(
			"Tờ trả hàng đảo thuế không đúng tỷ lệ: tiền hàng %s đ thì thuế phải "
			"là %s đ, đang ra %s đ. Kiểm lại bảng thuế trên hoá đơn gốc rồi báo "
			"kỹ thuật, đừng ghi sổ tờ này."
			% (abs(flt(tra.get("net_total"))), round(mong),
				abs(flt(tra.get("total_taxes_and_charges"))))
		)


def _chuyen_kho_huy(si, tra, kho, ly_do):
	"""Phieu chuyen hang tu kho ban sang Kho Hang Huy. De o trang thai NHAP.

	Vi sao la mot phieu rieng chu khong nam trong hoa don tra
	---------------------------------------------------------
	He nay ban ra KHONG tru kho (update_stock = 0, xem ghi chu dau
	ban_hang.py). Nen neu to tra hang lai cong kho thi ton kho phinh len
	bang so hang von chua bao gio bi tru. Hang van dang nam o kho ban tren
	so sach, va viec dung la CHUYEN no sang kho huy - khong de ra so luong
	moi.

	Vi sao de NHAP: anh Viet viet "cho kiem ke tieu huy". Luc lap phieu thi
	banh con nam tren quay, chua ai dem va chua ai do bo. Kho bam ghi so khi
	that su nhan hang.

	Bo qua mat hang khong theo doi ton kho (ve workshop, phi giao...): ep
	chuyen kho nhung thu do la nem loi vo ich giua mot luong dang chay.
	"""
	if cint(si.get("update_stock")):
		# Codex #395 F2: tu v542 hoa don ban da TRU KHO (update_stock = 1) nen
		# hang khong con nam o kho ban. Chuyen tiep tu kho ban sang Kho Hang
		# Huy la tru kho ban them mot lan nua. Gia von cua hang khach tra da
		# nam o 632; ke toan xu ly phan tieu huy bang tay theo ban chat.
		return ""
	try:
		dong = []
		for d in tra.items:
			ma = (d.get("item_code") or "").strip()
			if not ma:
				continue
			if not cint(frappe.db.get_value("Item", ma, "is_stock_item")):
				continue
			nguon = _kho_nguon(si, ma)
			if not nguon or nguon == kho:
				continue
			dong.append(
				{
					"item_code": ma,
					"qty": abs(flt(d.get("qty"))),
					"s_warehouse": nguon,
					"t_warehouse": kho,
				}
			)
		if not dong:
			return ""
		pk = frappe.new_doc("Stock Entry")
		pk.stock_entry_type = "Material Transfer"
		pk.company = si.company
		pk.set_posting_time = 1
		pk.posting_date = nowdate()
		pk.remarks = "Hàng khách trả từ %s (%s), chuyển sang %s chờ kiểm kê tiêu huỷ." % (
			si.name, ly_do, kho,
		)
		for r in dong:
			pk.append("items", r)
		pk.flags.ignore_permissions = True
		pk.insert(ignore_permissions=True)
		return pk.name
	except Exception:
		# Hoa don tra da ghi so roi. Phieu kho hong thi kho lap tay duoc,
		# KHONG duoc nem loi lam hong ca luong hoan tien.
		frappe.log_error(frappe.get_traceback(), "hoan_tien: lap phieu chuyen kho huy loi")
		return ""


def _kho_nguon(si, ma_hang):
	"""Kho hang da nam truoc khi tra. Uu tien kho ghi tren chinh dong ban."""
	for d in si.get("items") or []:
		if (d.get("item_code") or "") == ma_hang and (d.get("warehouse") or ""):
			return d.get("warehouse")
	# Khong co thi lay kho dang con ton nhieu nhat cua mat hang do.
	r = frappe.db.sql(
		"""select warehouse from `tabBin` where item_code = %s and actual_qty > 0
		order by actual_qty desc limit 1""",
		(ma_hang,),
	)
	return r[0][0] if r else ""


def _thu_hoi_diem(si, ma_tra, ly_do):
	"""Rut ve diem quan da tang, va tra lai diem khach da tieu.

	Hai viec nguoc chieu nhau nen phai la hai buoc:
	  - diem quan TANG cho don do  -> rut ve (but am)
	  - diem khach da TIEU tren don -> tra lai (but duong)

	Bat loi rieng tung buoc: thu hoi diem hong khong duoc lam hong ca luong
	tra hang, vi luc do hoa don tra da ghi so roi.
	"""
	from vagabond import diem_otp
	from vagabond.khach_hang import SO_DIEM, _ghi_so_diem, _khach_that

	try:
		kh = _khach_that(si)
		if kh:
			da = frappe.db.sql(
				"select sum(diem) from `tab%s` where hoa_don = %%s and loai = %%s" % SO_DIEM,
				(si.name, "Tich tu hoa don"),
			)
			diem = flt((da or [[0]])[0][0])
			if diem > 0 and not frappe.db.exists(
				SO_DIEM, {"hoa_don": si.name, "loai": "Hoan lai khi huy hoa don"}
			):
				_ghi_so_diem(
					kh, -diem, "Hoan lai khi huy hoa don", si.name,
					"Khách trả hàng (%s), thu hồi điểm đã tích. Phiếu %s." % (ly_do, ma_tra),
				)
	except Exception:
		frappe.log_error(frappe.get_traceback(), "hoan_tien: thu hoi diem tich loi")

	try:
		diem_otp.hoan_diem_don(si.name, "Khách trả hàng (%s), trả lại điểm đã dùng" % ly_do)
	except Exception:
		frappe.log_error(frappe.get_traceback(), "hoan_tien: tra lai diem da dung loi")


def _lap_cap_phieu_huy_don(ho_so):
	"""HAI phiếu tiền cho một hồ sơ hoàn của đơn Pancake đã huỷ. Để NHÁP.

	VÌ SAO SINH Ở ĐÂY CHỨ KHÔNG SINH LÚC SALES BẤM GỬI
	---------------------------------------------------
	Trước 23/08/2026 hai phiếu này sinh ngay trong yêu cầu của Sales, ở
	`don_huy.tao_hoan`. Kết quả: luồng chưa từng chạy được một lần nào.
	Ngày 23/08 chị Loan Anh bấm Gửi kế toán duyệt và nhận:

	    Người dùng ntla.3008@gmail.com không có quyền truy cập doctype qua
	    quyền vai trò cho tài liệu Phiếu thu/chi

	Sales không có quyền trên Payment Entry, và ĐÚNG là không nên có. Cấp
	quyền kế toán cho Sales để chữa một màn là mở một cánh cửa rộng hơn
	nhiều so với chỗ đang vướng.

	`ignore_permissions` trên từng tài liệu KHÔNG cứu được. Đọc thẳng mã
	nguồn Frappe version-16, `frappe/__init__.py`:

	    def has_permission(doctype=None, ptype="read", doc=None, ...):
	        out = frappe.permissions.has_permission(doctype, ptype, doc=doc, ...)

	Hàm này không hề nhìn `frappe.flags.ignore_permissions`, cũng không nhìn
	cờ trên tài liệu. Cờ đó chỉ chặn được `doc.check_permission()` bên trong
	`Document.insert()`; mọi lời gọi `frappe.has_permission(...)` trần nằm
	rải trong ERPNext và trong tầng workflow thì nó không với tới.

	Nên anh Việt chốt 23/08/2026: Sales chỉ lập hồ sơ, hai phiếu sinh muộn
	hơn một nhịp, tại bước đối soát, dưới tay người vốn có quyền. Ý ban đầu
	của chị Dung giữ nguyên: hai phiếu vẫn ở dạng NHÁP, kế toán vẫn đính
	giấy báo Có và uỷ nhiệm chi rồi mới ghi sổ.

	Và đây cũng đúng nếp của chính luồng hoàn tiền chính, vốn sinh phiếu chi
	tại bước đối soát chứ không sinh sẵn từ lúc Sales gửi.

	HAI CHÂN, KHÔNG PHẢI MỘT
	-------------------------
	Chị Dung chốt 21/08/2026 điều 2. Chân thu ghi nhận khoản khách đã chuyển
	vào lúc đặt đơn; chân chi trả lại. Chỉ lập phiếu chi thì TK 131 của mã
	"Khách lẻ Online" dư Nợ, trông như khách còn nợ đúng bằng số vừa trả.

	Trả về (thu, chi). Cái nào không lập được thì trả None chỗ đó và ghi
	nhật ký - KHÔNG ném lỗi làm hỏng cả bước đối soát, vì lúc này tiền đã ra
	khỏi tài khoản thật rồi, dấu đối soát phải giữ được.
	"""
	from vagabond.chung_tu_tien import dat_dien_giai

	cong_ty = _cong_ty()
	tk = tk_chi(cong_ty)
	if not tk:
		frappe.log_error("Chua khai tai khoan ngan hang cong ty",
			"hoan_tien: khong lap duoc cap phieu huy don")
		return None, None
	tk_ke_toan = frappe.db.get_value("Bank Account", tk, "account")
	if not tk_ke_toan:
		return None, None

	ma_don = str(ho_so.get("ma_don_pancake") or "").strip()
	# Số khách đã chuyển vào nằm ở bảng đệm đơn huỷ. Không có thì lấy đúng
	# số đang hoàn, để chân thu và chân chi ít nhất vẫn cân nhau.
	da_nhan = flt(frappe.db.get_value("Vagabond Don Huy", {"ma_don": ma_don}, "da_nhan")) if ma_don else 0.0
	if da_nhan <= 0:
		da_nhan = flt(ho_so.so_tien)
	noi_dung = str(ho_so.get("noi_dung_ck") or "").strip()

	def _mot(loai, so_tien, dien_giai, tham_chieu):
		try:
			pe = frappe.new_doc(PE)
			pe.payment_type = loai
			pe.party_type = "Customer"
			pe.party = ho_so.khach
			pe.company = cong_ty
			pe.posting_date = nowdate()
			if loai == "Receive":
				pe.paid_to = tk_ke_toan
			else:
				pe.paid_from = tk_ke_toan
			pe.paid_amount = flt(so_tien)
			pe.received_amount = flt(so_tien)
			pe.reference_no = tham_chieu
			pe.reference_date = nowdate()
			pe.vgb_hoan_tien = ho_so.name
			dat_dien_giai(pe, dien_giai)
			pe.flags.ignore_permissions = True
			pe.insert(ignore_permissions=True)
			return pe
		except Exception:
			frappe.log_error(frappe.get_traceback(),
				"hoan_tien: lap phieu %s cho huy don loi" % loai)
			return None

	mo_ta = "đơn Pancake %s đã huỷ" % (ma_don or ho_so.name)
	thu = _mot("Receive", da_nhan,
		"Khách chuyển trước cho %s. Đơn đã huỷ, chưa từng ghi doanh thu nên khoản "
		"này là tiền công ty giữ hộ, KHÔNG phải doanh thu. Chứng từ gốc: giấy báo "
		"Có tải từ e-banking." % mo_ta,
		(ho_so.get("ma_gd") or "").strip() or noi_dung)
	chi = _mot("Pay", flt(ho_so.so_tien),
		"Trả lại tiền khách đã chuyển cho %s theo hồ sơ %s. Đơn huỷ trước khi về hệ "
		"nên KHÔNG có hoá đơn, KHÔNG có hoá đơn trả hàng, KHÔNG có hoá đơn điện tử. "
		"Nội dung chuyển khoản: %s. Chứng từ gốc: uỷ nhiệm chi tải từ e-banking."
		% (mo_ta, ho_so.name, noi_dung),
		noi_dung)
	if chi:
		_chep_bang_chung_sang_phieu(ho_so.name, chi.name)
	return thu, chi


def _bo_unc(ds):
	"""Bỏ tờ uỷ nhiệm chi khỏi danh sách tệp của phiếu. THUẦN. Tờ này do lô chi đính tạm vào
	phiếu khi chưa có phiếu chi, không phải ảnh bằng chứng của Sales."""
	return [f for f in ds if f.get(ths.O_LOAI) != "uy-nhiem-chi"]


def _chep_bang_chung_sang_phieu(ten_ho_so, ten_pe):
	"""Chép ảnh bằng chứng của hồ sơ sang phiếu chi, để chế độ riêng tư.

	Sales đính ảnh khung chat vào hồ sơ lúc lập. Kế toán thì làm việc trên
	chứng từ bên ERPNext, nên chép một bản sang đó để mở phiếu ra là thấy
	ngay căn cứ, không phải lần ngược sang màn khác.

	Là bản NHÂN ĐÔI chứ không phải chuyển chỗ: một tệp trong Frappe chỉ đính
	vào đúng một chứng từ, mà hồ sơ vẫn phải giữ ảnh cho Sales xem.

	Không ném lỗi: lúc gọi hàm này thì tiền đã ra khỏi tài khoản thật rồi,
	một cái ảnh không chép được không đáng làm hỏng bước đối soát.
	"""
	try:
		ds = frappe.get_all(
			"File",
			filters={"attached_to_doctype": DT, "attached_to_name": ten_ho_so},
			fields=["name", "file_name", "file_url"] + ths.cot(),
			limit_page_length=0,
		)
	except Exception:
		frappe.log_error(frappe.get_traceback(), "hoan_tien: doc bang chung cua ho so")
		return
	for f in _bo_unc(ds):
		try:
			ban = frappe.get_doc({
				"doctype": "File",
				"file_name": f.get("file_name"),
				"file_url": f.get("file_url"),
				"is_private": 1,
				"attached_to_doctype": PE,
				"attached_to_name": ten_pe,
			})
			ban.flags.ignore_permissions = True
			ban.insert(ignore_permissions=True, ignore_if_duplicate=True)
		except Exception:
			frappe.log_error(frappe.get_traceback(), "hoan_tien: chep bang chung sang phieu chi")


def _lap_phieu_chi_du(si, ho_so):
	"""Phieu chi cho hai loai KHONG dung toi doanh thu, de o trang thai NHAP.

	Dung chung cho phieu Tien nop thua va phieu Huy don chua ghi so. Ca hai
	deu tra lai mot khoan tien minh dang giu ho khach, khac nhau o ly do chu
	khong khac o but toan.

	Khac phieu chi cua luong tra hang o mot diem cot loi: KHONG tro vao mot
	hoa don nao ca. Khoan nay khong gan voi doanh thu cua to hoa don, no la
	tien minh giu ho khach.

	Sau khi ke toan ghi nhan phieu thu du so tien khach da chuyen, ba con so
	tu can: thu 1.100.000, hoa don 915.000, chi 185.000, con no bang 0. Nen
	ham nay khong dung toi doanh thu va khong dung toi to hoa don dien tu.

	De NHAP giong het luong tra hang: chi Dung chot 16/08 rang dong sao ke
	SePay khong phai giay bao No hop le, phai dinh kem uy nhiem chi roi ke
	toan moi bam ghi so.
	"""
	try:
		tk = tk_chi(si.company)
		if not tk:
			frappe.log_error(
				"Chua khai tai khoan ngan hang cong ty", "hoan_tien: khong lap duoc phieu chi du"
			)
			return None
		tk_ke_toan = frappe.db.get_value("Bank Account", tk, "account")
		if not tk_ke_toan:
			return None
		pe = frappe.new_doc(PE)
		pe.payment_type = "Pay"
		pe.party_type = "Customer"
		pe.party = si.customer
		pe.company = si.company
		pe.posting_date = nowdate()
		pe.paid_from = tk_ke_toan
		pe.paid_amount = flt(ho_so.so_tien)
		pe.received_amount = flt(ho_so.so_tien)
		pe.reference_no = ho_so.noi_dung_ck or noi_dung_ck(si.name)
		pe.reference_date = nowdate()
		pe.vgb_hoan_tien = ho_so.name
		from vagabond.chung_tu_tien import dat_dien_giai

		if (ho_so.get("loai_hoan") or "") == LOAI_HUY_NHAP:
			dat_dien_giai(pe, (
				"Trả lại tiền của đơn %s theo phiếu %s. Đơn đã huỷ khi còn ở dạng "
				"nháp, chưa từng ghi sổ nên KHÔNG có doanh thu, KHÔNG có hoá đơn "
				"trả hàng và KHÔNG có hoá đơn điện tử. Khoản này là tiền khách "
				"chuyển trước, công ty giữ hộ và nay trả lại. Nội dung chuyển "
				"khoản: %s" % (si.name, ho_so.name, ho_so.noi_dung_ck)
			))
		else:
			dat_dien_giai(pe, (
				"Trả lại tiền khách nộp thừa cho đơn %s theo phiếu %s. Khách đã chuyển "
				"dư so với giá trị đơn; doanh thu của đơn giữ nguyên, KHÔNG lập hoá đơn "
				"trả hàng và KHÔNG điều chỉnh hoá đơn điện tử. Nội dung chuyển khoản: %s"
				% (si.name, ho_so.name, ho_so.noi_dung_ck)
			))
		pe.flags.ignore_permissions = True
		pe.insert(ignore_permissions=True)
		return pe
	except Exception:
		# Khong duoc nem loi lam hong ca luong: ke toan lap tay duoc.
		frappe.log_error(frappe.get_traceback(), "hoan_tien: lap phieu chi tien du loi")
		return None


def _lap_phieu_chi(si, tra, ho_so):
	"""Phieu chi hoan tien, de o trang thai NHAP.

	Co y de nhap: luc nay tien chua that su chuyen di. May ghi so ho la so
	sach noi da tra tien trong khi tien con nam trong tai khoan.
	"""
	try:
		tk = tk_chi(si.company)
		if not tk:
			frappe.log_error("Chua khai tai khoan ngan hang cong ty", "hoan_tien: khong lap duoc phieu chi")
			return None
		tk_ke_toan = frappe.db.get_value("Bank Account", tk, "account")
		if not tk_ke_toan:
			return None
		# DUNG get_payment_entry CUA ERPNEXT chu khong tu dung tay.
		#
		# Ban dau em tu dung: dat total_amount, outstanding_amount va
		# allocated_amount deu bang so DUONG. Chay thu that 16/08/2026 thi
		# ERPNext tu choi:
		#
		#     Dong #1: So tien phan bo khong duoc lon hon so du no.
		#
		# Ly do: to TRA HANG mang grand_total AM (-60.000), nen so du no cua
		# no cung am. Doi chieu mot so duong voi mot so am thi con so nao
		# cung "lon hon". Dau cua tung o tren Payment Entry co luat rieng
		# cho hoa don tra hang, va do la luat cua ERPNext chu khong phai cua
		# minh - nen giao lai cho no dung.
		from erpnext.accounts.doctype.payment_entry.payment_entry import get_payment_entry

		pe = get_payment_entry(SI, tra.name)
		tien = abs(flt(pe.paid_amount)) or abs(flt(tra.grand_total))
		pe.payment_type = "Pay"
		pe.posting_date = nowdate()
		pe.paid_from = tk_ke_toan
		pe.reference_no = ho_so.noi_dung_ck or noi_dung_ck(tra.name)
		pe.reference_date = nowdate()
		pe.vgb_hoan_tien = ho_so.name
		from vagabond.chung_tu_tien import dat_dien_giai

		dat_dien_giai(pe, "Hoàn tiền khách theo phiếu %s cho hoá đơn trả hàng %s. "
			"Nội dung chuyển khoản: %s" % (ho_so.name, tra.name, ho_so.noi_dung_ck))
		pe.flags.ignore_permissions = True
		pe.insert(ignore_permissions=True)
		return pe
	except Exception:
		# Hoa don tra da ghi so roi; phieu chi hong thi ke toan lap tay
		# duoc. KHONG duoc nem loi lam hong ca luong.
		frappe.log_error(frappe.get_traceback(), "hoan_tien: lap phieu chi loi")
		return None


# ------------------------------------------------------- chan ghi so phieu chi


def chan_thieu_uy_nhiem_chi(doc, method=None):
	"""Hook before_submit cua Payment Entry.

	Phieu chi sinh tu luong hoan tien ma chua dinh kem uy nhiem chi thi
	khong ghi so duoc. Chan o BACKEND chu khong chi nhac tren man: nhac
	tren man thi bo qua duoc, ma day la chung tu goc de giai trinh.
	"""
	try:
		if not doc.get("vgb_hoan_tien"):
			return
		n = frappe.db.count(
			"File", {"attached_to_doctype": PE, "attached_to_name": doc.name}
		)
		if n:
			return
		from vagabond.chung_tu_tien import ten_chung_tu

		ten = ten_chung_tu(doc.get("payment_type"), doc.get("paid_from"))
		frappe.throw(
			"%s %s là chứng từ hoàn tiền cho khách nên bắt buộc phải có Uỷ nhiệm chi "
			"đính kèm mới ghi sổ được. Tải UNC từ e-banking về, bấm nút kẹp giấy ở góc "
			"phải để đính kèm, rồi ghi sổ lại." % (ten, doc.name)
		)
	except frappe.ValidationError:
		raise
	except Exception:
		frappe.log_error(frappe.get_traceback(), "hoan_tien: kiem uy nhiem chi loi")


def khi_ghi_so_phieu_chi(doc, method=None):
	"""Hook on_submit cua Payment Entry: danh dau ho so da chi."""
	try:
		if not doc.get("vgb_hoan_tien"):
			return
		frappe.db.set_value(DT, doc.vgb_hoan_tien, "trang_thai", "Da chi")
	except Exception:
		frappe.log_error(frappe.get_traceback(), "hoan_tien: danh dau da chi loi")


# ------------------------------------------------------------ doi soat SePay


def _gd_da_chiem(tru_ho_so=None):
	"""Cac ma giao dich ngan hang DA duoc mot phieu hoan tien khac chiem.

	Vi sao phai co: mot dong tien ra tren sao ke la MOT lan tien roi khoi
	tai khoan. Cho hai phieu cung tro vao no la khai hai lan chi cho mot lan
	chuyen, va vi moi phieu khop xong deu sinh mot phieu chi rieng nen so
	se phinh len dung bang so tien khong he ra khoi ngan hang.

	Duong nay khong phai gia thuyet. Vong quet trong doi_soat() lap NGOAI la
	ho so, TRONG la giao dich, va khong giu dau vet giao dich nao da dung.
	Hai phieu hoan cua CUNG mot hoa don goc, cung so tien - chuyen rat hay
	gap khi khach doi banh hai lan tren mot don - se cung bam vao dong tien
	ra dau tien tim thay.

	Cho phep mot phieu giu lai chinh giao dich cua no (tham so tru_ho_so),
	de ke toan bam lai nut Doi soat cho phieu dang vuong loi_sinh_ct thi
	khong bi chinh minh chan.

	Phieu DA HUY thi nha giao dich ra, vi tien do hoac chua ra, hoac da duoc
	thu lai bang mot phieu khac.
	"""
	loc = {"trang_thai": ["!=", "Da huy"], "ma_gd": ["!=", ""]}
	if tru_ho_so:
		loc["name"] = ["!=", tru_ho_so]
	ra = {}
	for r in frappe.get_all(DT, filters=loc, fields=["name", "ma_gd"], limit_page_length=0):
		ma = (r.get("ma_gd") or "").strip()
		if ma:
			ra.setdefault(ma, r["name"])
	return ra


@frappe.whitelist()
def doi_soat(ho_so=None, so_ngay=30):
	"""Khớp tiền ra cho hồ sơ chờ, rồi gỡ hồ sơ đã khớp mà kẹt chứng từ.

	Phần gỡ đặt ở ĐÂY chứ không trong vòng khớp, vì vòng khớp có hai lối
	thoát sớm ("không có phiếu nào chờ", "chưa đọc được sao kê") mà hồ sơ
	kẹt không liên quan gì tới cả hai. Trước v523 câu lỗi trên phiếu bảo kế
	toán "bấm lại nút Đối soát lệnh chi", nhưng nút đó chỉ chạy vòng khớp
	(lọc da_doi_soat = 0), nên bấm bao nhiêu lần cũng không gỡ: ca thật
	HT-2026-02900 kẹt từ 21/09 tới 23/09 dù phép tính đã sửa từ v518."""
	kq = _doi_soat_khop(ho_so, so_ngay)
	da_thu = set(kq.pop("_da_thu", None) or [])
	them = []
	for ten in _ho_so_ket(ho_so):
		if ten in da_thu:
			continue
		r = _sinh_va_ghi_loi(ten)
		if r:
			them.append(r)
	kq["da_go"] = [r.get("ho_so") for r in them]
	if them:
		kq["da_sinh"] = (kq.get("da_sinh") or []) + them
		# Vòng khớp thoát sớm để lại câu "Không có phiếu nào chờ đối soát",
		# và màn danh sách ưu tiên câu đó hơn mọi con số. Giữ nó là báo "không
		# có gì xảy ra" ngay sau khi máy vừa lập chứng từ (Codex #363 vòng 1).
		if kq.get("ghi_chu"):
			kq["ghi_chu"] = "Đã lập lại chứng từ cho %d phiếu kẹt: %s." % (
				len(them), ", ".join(kq["da_go"]))
	return kq


def _doi_soat_khop(ho_so=None, so_ngay=30):
	"""Tim giao dich CHI tren sao ke ngan hang khop voi phieu hoan tien.

	SePay day sao ke vao `Bank Transaction` cua ERPNext, va cot `withdrawal`
	la tien RA. Duong ong nay da co san tu truoc, o day chi them mach buoc
	giao dich vao dung mot phieu.
	"""
	from vagabond.ban_hang import _kiem_quyen_ban

	_kiem_quyen_ban()
	# Phieu da huy hoac bi tu choi KHONG duoc tu khop.
	#
	# Duong SePay goi thang (sepay_tien_ra) da loai "Da huy" tu 16/08, nhung
	# duong chay theo gio o day thi khong - nen mot phieu ke toan vua tu
	# choi ma ngan hang tinh co co dong tien ra trung so tien la may van
	# danh dau da doi soat va SINH LUON phieu chi. Hai duong phai giong
	# nhau, neu khong thi cai chat hon chi la trang tri.
	loc = {"da_doi_soat": 0, "trang_thai": ["!=", "Da huy"]}
	if ho_so:
		loc = {"name": ho_so, "trang_thai": ["!=", "Da huy"]}
	ds = frappe.get_all(
		DT,
		filters=loc,
		fields=["name", "hoa_don", "hoa_don_tra", "so_tien", "trang_thai",
			"loai_hoan", "noi_dung_ck", "ma_don_pancake"],
		limit_page_length=0,
	)
	# Do theo MA HOA DON GOC chu khong theo ma to tra hang.
	#
	# Doi tu 16/08/2026: truoc day noi dung chuyen khoan mang ma to tra hang,
	# nen phieu phai co to tra hang truoc thi moi doi soat duoc. Nay nguoc
	# lai - to tra hang chi sinh SAU khi tien ra - nen moc de do phai la thu
	# ton tai ngay tu luc Sales gui yeu cau, tuc ma hoa don goc.
	# Giữ lại hồ sơ nào DÒ ĐƯỢC, chứ không riêng hồ sơ có hoá đơn.
	#
	# Anh Việt chốt 23/08/2026: phiếu hoàn của đơn Pancake đã huỷ cũng về
	# chung màn Phiếu hoàn tiền để chị Dung xử lý một chỗ. Những phiếu đó
	# không có hoá đơn nào, nên nếu vẫn lọc theo `hoa_don` thì chúng bị gạt
	# ra khỏi vòng quét và mãi mãi nằm ở "Chờ chi".
	for d in ds:
		d["ma_do"] = ma_do_soat(d)
	ds = [d for d in ds if d.get("ma_do")]
	if not ds:
		return {"da_khop": 0, "xem_xet": [], "ghi_chu": "Không có phiếu nào chờ đối soát."}

	try:
		gds = frappe.db.sql(
			"""select name, description, withdrawal, date, reference_number, bank_account
			from `tabBank Transaction`
			where docstatus < 2 and ifnull(withdrawal, 0) > 0
			  and date >= DATE_SUB(CURDATE(), INTERVAL %s DAY)""",
			(cint(so_ngay) or 30,),
			as_dict=True,
		)
	except Exception:
		frappe.log_error(frappe.get_traceback(), "hoan_tien: doc sao ke loi")
		return {"da_khop": 0, "xem_xet": [], "ghi_chu": "Chưa đọc được sao kê ngân hàng."}

	# Khoa trung giao dich. Doc mot lan truoc vong quet, roi BOI THEM ngay
	# trong vong: hai ho so cung duoc khop trong CUNG mot lan chay thi ho so
	# thu hai phai thay dau ho so thu nhat vua dat, chu khong doc lai co so
	# du lieu (o thoi diem do ban ghi da co nhung doc lai moi dong la mot
	# cau truy van cho moi cap ho so - giao dich).
	da_chiem = _gd_da_chiem(tru_ho_so=ho_so)

	# Cùng phạm vi tài khoản với mọi đường ghi khác, điều 18. Đọc MỘT lần.
	from vagabond.doi_soat_sepay import ly_do_tai_khoan_sepay, tai_khoan_duoc_khop
	cho_phep_tk = tai_khoan_duoc_khop()

	da, xem, sinh, da_thu = 0, [], [], []
	for d in ds:
		from vagabond.bo_sao_ke_luong import tu_dong_mot
		bo = tu_dong_mot("hoan_tien",d["name"],gds)
		if bo is not None:
			if bo.get("ok"):
				da += 1
				da_thu.append(d["name"])
				if bo.get("loi"):xem.append({"ho_so":d["name"],"vi_sao":bo["loi"]})
			else:
				xem.append(dict(bo,ho_so=d["name"]))
			continue

	frappe.db.commit()
	return {"da_khop": da, "xem_xet": xem[:50], "so_phieu_quet": len(ds), "da_sinh": sinh,
		"_da_thu": da_thu}


def ket_chung_tu(ho):
	"""Hồ sơ đã khớp tiền ra mà chưa có chứng từ nào. THUẦN.

	Đủ bốn điều: đã đối soát, có mã giao dịch ngân hàng, chưa huỷ, và chưa
	có cả hoá đơn trả lẫn phiếu chi. Thiếu một điều là KHÔNG được sinh lại:
	đã có phiếu chi mà sinh nữa là chi hai lần trên sổ cho một lần tiền ra
	(nhánh tiền nộp thừa và huỷ đơn nháp không có hoá đơn trả để tự chặn).
	"""
	g = ho.get if hasattr(ho, "get") else (lambda k, m=None: getattr(ho, k, m))
	return bool(
		cint(g("da_doi_soat"))
		and str(g("ma_gd") or "").strip()
		and g("trang_thai") != "Da huy"
		and not str(g("hoa_don_tra") or "").strip()
		and not str(g("phieu_chi") or "").strip()
	)


def _ho_so_ket(ho_so=None):
	"""Tên các hồ sơ kẹt chứng từ cần sinh lại. Chỉ lấy hồ sơ ĐÃ ghi lỗi,
	để không đụng tới hồ sơ nào máy chưa từng thử."""
	loc = {"da_doi_soat": 1, "trang_thai": ["!=", "Da huy"], "loi_sinh_ct": ["!=", ""]}
	if ho_so:
		loc["name"] = ho_so
	ds = frappe.get_all(
		DT, filters=loc,
		fields=["name", "da_doi_soat", "ma_gd", "trang_thai", "hoa_don_tra", "phieu_chi"],
		limit_page_length=0,
	)
	return [d["name"] for d in ds if ket_chung_tu(d)]


def _sinh_va_ghi_loi(ten):
	"""Sinh chứng từ cho MỘT hồ sơ, hỏng thì ghi lỗi lên chính phiếu.

	Một chỗ duy nhất cho cả vòng khớp, vòng gỡ hồ sơ kẹt và nút Sinh lại
	chứng từ, để ba lối vào không bao giờ ghi lỗi hay dọn lỗi mỗi nơi một
	kiểu (điều 18).

	Bọc riêng từng hồ sơ: một hồ sơ hỏng không được kéo theo cả mẻ đang
	quét, vì các hồ sơ khác đã được đánh dấu đối soát rồi."""
	try:
		# KHOÁ DÒNG rồi SOÁT LẠI ngay trong giao dịch này (Codex #363 vòng 1).
		# Nhịp theo giờ và nút Sinh lại có thể cùng thấy hồ sơ còn trắng chứng
		# từ. Không khoá thì lượt đến sau vẫn lập thêm một tờ trả hàng và một
		# phiếu chi, rồi lần lưu cuối đè mất liên kết của lượt trước. Có khoá
		# thì lượt sau chờ lượt trước ghi xong, đọc lại thấy đã có chứng từ và
		# thôi. Danh sách hồ sơ kẹt đọc từ trước chỉ là gợi ý, không phải phép.
		moi = frappe.db.get_value(
			DT, ten, ["name", "da_doi_soat", "ma_gd", "trang_thai", "hoa_don_tra", "phieu_chi"],
			as_dict=True, for_update=True,
		)
		if not moi or not ket_chung_tu(moi):
			frappe.db.commit()
			return None
		ho = frappe.get_doc(DT, ten)
		kq = _sinh_chung_tu(ho)
		if kq.get("bo_qua") and ket_chung_tu(ho):
			# Bỏ qua mà hồ sơ vẫn trắng chứng từ (vd thiếu Kho Hàng Hủy) là
			# HỎNG, không phải "đã xong" (Codex #363 vòng 7). Ném để ghi lý do
			# lên phiếu; có câu lỗi thì nhịp theo giờ mới nhặt lại được.
			frappe.throw(kq.get("vi_sao") or "Máy chưa lập được chứng từ nào cho hồ sơ này.")
		if not kq.get("bo_qua") and not str(kq.get("phieu_chi") or "").strip():
			# _lap_phieu_chi nuốt lỗi của ERPNext và trả rỗng (Codex #363
			# vòng 3). Coi đó là thành công thì tờ trả hàng đã ghi sổ làm hồ
			# sơ hết "kẹt", nút Sinh lại biến mất, mà vẫn không có phiếu chi
			# nào để đính uỷ nhiệm chi. Ném để lùi CẢ lượt, hồ sơ còn nguyên
			# trạng thái kẹt, kế toán sửa xong tài khoản rồi bấm lại.
			frappe.throw(
				"Lập được tờ trả hàng nhưng chưa lập được phiếu chi (xem Error Log "
				"\"hoan_tien: lap phieu chi loi\"). Đã lùi lại cả lượt để bấm Sinh lại "
				"chứng từ sau khi kiểm tài khoản ngân hàng chi hoàn."
			)
		if not kq.get("bo_qua"):
			frappe.db.set_value(DT, ten, "loi_sinh_ct", "")
			kq["ho_so"] = ten
			# Uỷ nhiệm chi tải từ MB cho lô chi có thể về trước lúc có phiếu chi.
			from vagabond.lo_chi_hoan_tien import chuyen_unc

			chuyen_unc(ten, kq["phieu_chi"])
		frappe.db.commit()
		return None if kq.get("bo_qua") else kq
	except Exception as e:
		vet = str(frappe.get_traceback()).strip()
		frappe.db.rollback()
		frappe.log_error(vet, "hoan_tien: sinh chung tu sau doi soat loi %s" % ten)
		ly_do = (str(e) or "").strip() or vet.splitlines()[-1]
		# Ghi lỗi LÊN CHÍNH PHIẾU. Error Log chỉ kỹ thuật biết đường mở, mà
		# người ngồi trước phiếu mới là người cần biết vì sao chưa có phiếu chi.
		#
		# Nhưng chỉ ghi khi hồ sơ VẪN CÒN KẸT (Codex #363 vòng 2): lượt này
		# vừa lùi, một lượt khác đang chờ khoá có thể đã lập xong và dọn lỗi.
		# Ghi mù ở đây là đè câu lỗi cũ lên một hồ sơ đã đủ chứng từ. Khoá lại
		# và đọc lại rồi mới quyết.
		try:
			sau = frappe.db.get_value(
				DT, ten, ["name", "da_doi_soat", "ma_gd", "trang_thai", "hoa_don_tra", "phieu_chi"],
				as_dict=True, for_update=True,
			)
			if not sau or not ket_chung_tu(sau):
				frappe.db.commit()
				return None
			frappe.db.set_value(
				DT, ten, "loi_sinh_ct",
				("Tiền đã ra và đã khớp sao kê, nhưng máy chưa sinh được "
				 "chứng từ: %s. Nhờ kế toán bấm nút Sinh lại chứng từ trên phiếu "
				 "này, còn không được thì báo quản trị hệ thống."
				 % ly_do[:300]),
			)
			frappe.db.commit()
		except Exception:
			pass
		return None


def _da_xong(d):
	"""Hồ sơ đã khớp tiền ra và ĐÃ CÓ phiếu chi thì coi là xong. THUẦN.

	Mốc là phiếu chi chứ không phải tờ trả hàng: phiếu chi là chỗ đính uỷ
	nhiệm chi và ghi sổ, thiếu nó thì hồ sơ chưa đi tiếp được (vòng 3)."""
	d = d or {}
	if not cint(d.get("da_doi_soat")) or d.get("trang_thai") == "Da huy":
		return None
	pc = str(d.get("phieu_chi") or "").strip()
	if not pc:
		return None
	return {"ok": 1, "da_xong_truoc": 1, "hoa_don_tra": d.get("hoa_don_tra") or "", "phieu_chi": pc}


@frappe.whitelist()
def sinh_lai(ho_so=None):
	"""Nút Sinh lại chứng từ trên phiếu đã khớp tiền ra mà chứng từ hỏng.

	Không khớp sao kê lại: tiền ra đã là sự thật đã ghi. Chỉ chạy lại đúng
	bước sinh chứng từ, và chỉ khi phiếu còn trắng chứng từ."""
	from vagabond.ban_hang import _kiem_quyen_ban

	_kiem_quyen_ban()
	if not _duoc_tu_choi():
		frappe.throw("Chỉ kế toán được sinh lại chứng từ hoàn tiền.")
	if not ho_so or not frappe.db.exists(DT, ho_so):
		frappe.throw("Không tìm thấy phiếu hoàn tiền này.")
	d = frappe.db.get_value(
		DT, ho_so, ["name", "da_doi_soat", "ma_gd", "trang_thai", "hoa_don_tra", "phieu_chi"],
		as_dict=True,
	)
	# Nhịp theo giờ có thể lập xong SAU khi màn vẽ nút mà TRƯỚC lượt đọc này
	# (Codex #363 vòng 3). Đã có phiếu chi là xong, báo thành công.
	xong = _da_xong(d)
	if xong:
		return xong
	if not ket_chung_tu(d):
		frappe.throw(
			"Phiếu này không ở trạng thái chờ sinh lại: hoặc chưa khớp tiền ra, "
			"hoặc đã có chứng từ rồi. Tải lại màn để xem trạng thái mới."
		)
	kq = _sinh_va_ghi_loi(ho_so)
	if not kq:
		# Không lập được ở lượt này có hai nghĩa khác hẳn nhau (Codex #363
		# vòng 2): hoặc hỏng thật, hoặc nhịp theo giờ vừa lập xong trong lúc
		# nút này chờ khoá. Đọc lại hồ sơ rồi mới báo, đừng báo "chưa được"
		# cho một phiếu đã đủ chứng từ.
		d = frappe.db.get_value(
			DT, ho_so, ["da_doi_soat", "trang_thai", "hoa_don_tra", "phieu_chi", "loi_sinh_ct"],
			as_dict=True,
		) or {}
		return _da_xong(d) or {"ok": 0, "loi": d.get("loi_sinh_ct") or ""}
	return {"ok": 1, "hoa_don_tra": kq.get("hoa_don_tra") or "", "phieu_chi": kq.get("phieu_chi") or ""}


@frappe.whitelist()
def sepay_tien_ra(mo_ta="", so_tien=0, ma_gd=""):
	"""Duong SePay bao mot dong TIEN RA, may tu tim phieu hoan tien khop.

	Anh Viet 16/08/2026: "quet dong tien ra, neu noi dung chua ma hoa don
	thi tu map vao phieu HT- tuong ung".

	Ham nay lam dung viec do cho MOT dong, dung khi SePay goi thang vao.
	Con duong chay theo gio thi van la doi_soat() doc bang Bank Transaction.
	Hai duong dung chung mot phep khop va chung mot buoc sinh chung tu, nen
	khong the lech nhau.
	"""
	from vagabond.ban_hang import _kiem_quyen_ban

	_kiem_quyen_ban()
	# #327: endpoint trực tiếp cũng phải có dòng sao kê thật và mapping active.
	# Không dùng payload để tự tạo bằng chứng một lần tiền ra.
	from vagabond.doi_soat_sepay import ly_do_tai_khoan_sepay
	ma_gd = (ma_gd or "").strip()
	gd = frappe.db.get_value("Bank Transaction", ma_gd,
		["name", "bank_account", "description", "reference_number", "withdrawal", "docstatus"], as_dict=True) if ma_gd else None
	if not gd or cint(gd.get("docstatus")) == 2 or flt(gd.get("withdrawal")) <= 0:
		return {"khop": 0, "vi_sao": "Chưa có dòng tiền ra hợp lệ trong sao kê. Vui lòng nạp sao kê trước khi đối soát."}
	ly_do = ly_do_tai_khoan_sepay(gd.get("bank_account"))
	if ly_do:
		return {"khop": 0, "vi_sao": ly_do}
	mo_ta = " ".join(str(gd.get(k) or "") for k in ("description", "reference_number"))
	so_tien = gd["withdrawal"]

	# Doi chieu voi cac phieu DANG CHO, qua chon_ma_khop - dung phep ma
	# duong chay theo gio dung, khong de hai duong lech nhau.
	cho = frappe.get_all(
		DT, filters={"da_doi_soat": 0, "trang_thai": ["!=", "Da huy"]},
		fields=["name", "hoa_don", "so_tien", "trang_thai", "loai_hoan",
			"noi_dung_ck", "ma_don_pancake"],
		limit_page_length=0,
	)
	# Lệnh đi từ lô chi mang thêm mã phiếu: hai phiếu cùng hoá đơn thì theo đúng mã phiếu.
	from vagabond.lo_chi import ma_hoan
	rieng = ma_hoan(mo_ta)
	cho = [c for c in cho if not rieng or c["name"] in rieng]
	# Dò theo cùng một phép với đường chạy theo giờ. Xem ghi chú ở
	# `chon_ma_khop` về việc hai đường lệch nhau đã tốn của tiệm một ngày.
	for c in cho:
		c["ma_do"] = ma_do_soat(c)
	ma = chon_ma_khop(mo_ta, [c["ma_do"] for c in cho if c.get("ma_do")])
	if not ma:
		doc_duoc = tim_ma_hoa_don(mo_ta)
		return {
			"khop": 0,
			"ma": doc_duoc,
			"vi_sao": (
				"Không có phiếu hoàn tiền nào đang chờ cho đơn %s." % doc_duoc
				if doc_duoc
				else "Nội dung chuyển khoản không chứa mã hoá đơn nào."
			),
		}
	d = next((c for c in cho if str(c["ma_do"]).upper() == ma.upper()), None)
	if not d:
		return {"khop": 0, "ma": ma, "vi_sao": "Không có phiếu hoàn tiền nào đang chờ cho đơn %s." % ma}
	from vagabond import doi_soat_sepay as dss
	from vagabond.bo_sao_ke_luong import tu_dong_mot
	bo = tu_dong_mot("hoan_tien",d["name"],dss.dong_sao_ke(dss.RA,45))
	bo = bo or {}
	return dict(khop=int(bool(bo.get("ok"))),ma=ma,ho_so=d["name"],
		vi_sao=bo.get("vi_sao") or bo.get("loi") or "Chưa có bộ sao kê cùng mã hợp lệ.")


def doi_soat_tu_dong():
	"""Chay hang gio. Ham tu thoat neu khong co phieu nao cho."""
	try:
		frappe.set_user("Administrator")
		doi_soat()
	except Exception:
		frappe.log_error(frappe.get_traceback(), "hoan_tien: doi soat tu dong loi")


# --------------------------------------------------------------- doc cho man


def noi_dung_dung(loai_hoan, hoa_don, noi_dung_hien, da_doi_soat,
		noi_dung_pancake=""):
	"""Chuoi noi dung chuyen khoan DUNG cua mot phieu hoan tien. THUAN.

	MOT CHO DUY NHAT quyet dinh chuoi nay. Truoc v292 co hai duong: luc lap
	phieu thi don_huy dung `noi_dung_chuyen_khoan(ma_don, ma_hien_thi)`, con
	luc MO phieu thi `thong_tin_chuyen_khoan` dung `noi_dung_ck(hoa_don)`.
	Hai duong cho hai ket qua khac nhau tren cung mot phieu, va duong thu hai
	con GHI DE len duong thu nhat.

	LOI ANH VIET BAO 24/08/2026, va day la nguyen nhan that
	-------------------------------------------------------
	*"phieu hoan tien da thong nhat la hoan theo don huy thi noi dung se hoan
	theo ma don pancake nhung o noi dung chuyen khoan cua phieu thi khong
	thay de ma don. Ben ngoai co ma, ma ben trong thi khong co ma."*

	Phieu hoan cua don Pancake da huy KHONG co hoa don nao - do chinh la ly
	do luong do ton tai. Ma cau sua chua cu khong he hoi den chuyen do:

	    if not da_doi_soat and not khop_giao_dich(nd, hoa_don):
	            nd = noi_dung_ck(hoa_don)

	`hoa_don` rong nen `khop_giao_dich` tra False ngay dong dau, dieu kien
	thanh that, va may GHI DE chuoi dung "THE VAGABOND HOAN TIEN 92156" bang
	`noi_dung_ck("")` tuc "THE VAGABOND HOAN TIEN" tron - roi ghi luon xuong
	co so du lieu. Mo phieu mot lan la mat ma don vinh vien. Danh sach van
	con chip "don 92156" vi chip do doc o `ma_don_pancake`, mot o khac.

	Hong nay khong dung o cho mat mot dong chu: chuoi noi dung chinh la thu
	DUY NHAT `ma_do_soat` dem tim tren sao ke cho phieu Pancake, nen phieu bi
	xoa ma thi khong bao gio tu khop duoc nua, nam mai o "Cho chi".

	Cau sua chua cu van con, nhung nay chi ap cho phieu CO hoa don - dung
	pham vi no sinh ra de phuc vu: doi cu phap cu "HT <ma to tra hang>" cua
	truoc 16/08/2026 sang ma hoa don goc.

	KHONG dung vao phieu DA doi soat. Chuoi tren phieu do la thu ke toan da
	go vao ngan hang that; sua no la sua lai qua khu.

	`noi_dung_pancake` la chuoi dung phai, do noi goi doc lai tu ban ghi Don
	da huy. Rong thi giu nguyen chuoi dang co chu khong bia ra chuoi moi.
	"""
	nd = str(noi_dung_hien or "").strip()
	try:
		da = int(da_doi_soat or 0)
	except (TypeError, ValueError):
		da = 0
	if da:
		return nd
	if str(loai_hoan or "").strip() == LOAI_HUY_PANCAKE:
		return str(noi_dung_pancake or "").strip() or nd
	hd = str(hoa_don or "").strip()
	if hd and not khop_giao_dich(nd, hd):
		return noi_dung_ck(hd)
	return nd


def _noi_dung_pancake(ho_so):
	"""Chuoi noi dung chuyen khoan dung phai cua mot phieu hoan Pancake.

	Doc lai tu ban ghi Don da huy chu KHONG tu ghep chuoi tu `ma_don_pancake`:
	don Pancake co HAI ma, `ma_don` la ma he thong va `ma_hien_thi` la so don
	nhan vien doc, va noi dung chuyen khoan luc lap phieu lay `ma_hien_thi`
	truoc. Ghep tay o day thi co ngay mot chuoi khac chuoi da lap, ma khac
	mot ky tu la phep doi soat truot.
	"""
	ma = str(ho_so.get("ma_don_pancake") or "").strip()
	if not ma:
		return ""
	from vagabond.don_huy import DT as DH
	from vagabond.don_huy import noi_dung_chuyen_khoan

	r = frappe.db.get_value(DH, {"ma_don": ma}, ["ma_don", "ma_hien_thi"], as_dict=True)
	if not r:
		return ""
	return noi_dung_chuyen_khoan(r.get("ma_don"), r.get("ma_hien_thi"))


def _noi_dung_dung(d, chi_doc=False):
	"""Doc chuoi dung, tu sua xuong co so du lieu neu dang sai. Cham he."""
	cu = str(d.noi_dung_ck or "").strip()
	nd = noi_dung_dung(
		d.loai_hoan, d.hoa_don, cu, cint(d.da_doi_soat),
		_noi_dung_pancake(d) if str(d.loai_hoan or "").strip() == LOAI_HUY_PANCAKE else "",
	)
	if nd != cu and not chi_doc:
		frappe.db.set_value(DT, d.name, "noi_dung_ck", nd, update_modified=False)
		frappe.db.commit()
	return nd


@frappe.whitelist()
def thong_tin_chuyen_khoan(ho_so=None):
	"""Cuc chu de ke toan copy mot phat vao MB Biz, khoi go tay tung o.

	Go tay so tai khoan la duong de sai nhat trong ca luong: sai mot chu so
	la tien di vao mot tai khoan khong quen biet, va lay lai rat kho.

	Tra ba dang cua cung mot thong tin, vi ba dang phuc vu ba viec khac
	nhau (dung y het nep ho so thanh toan APP dang chay):
	  chu      - doc bang mat, kiem truoc khi bam
	  dong_tab - dan thang vao tep lo cua MB, moi cot mot o
	  noi_dung - chuoi rieng de bam chep cho o Noi dung tren MB Biz
	"""
	from vagabond.ban_hang import _kiem_quyen_ban
	from vagabond.ho_so_tt import _bo_dau

	_kiem_cua_doc_chung()
	_kiem_quyen_ban()
	d = frappe.get_doc(DT, ho_so)
	ten_nh = ""
	if d.ngan_hang:
		ten_nh = frappe.db.get_value("Bank", d.ngan_hang, "bank_name") or d.ngan_hang

	# Phieu lap TRUOC 16/08/2026 mang noi dung theo cu phap cu "HT <ma to tra
	# hang>". Duong doi soat moi do theo MA HOA DON GOC, nen noi dung cu se
	# khong bao gio khop, va phieu nam mai o Cho chi ma khong ai biet vi sao.
	#
	# Bat duoc khi kiem tren he ngay sau khi deploy v192: phieu cu tra ve
	# "HT HDB-26-08-00341" - do la ma TO TRA HANG, khong phai ma don.
	#
	# Chi dung lai cho phieu CHUA doi soat. Phieu da doi soat thi noi dung do
	# la thu ke toan da go vao ngan hang that, sua no la sua lai qua khu.
	nd = _noi_dung_dung(d)
	tien_so = "%d" % int(round(flt(d.so_tien)))
	tien_dep = "{:,.0f}".format(flt(d.so_tien)).replace(",", ".")
	# Ten chu tai khoan phai BO DAU VIET HOA: ngan hang khong nhan tieng
	# Viet co dau o o nguoi thu huong, va go lai tay la them mot cho sai.
	ten_ck = _bo_dau(d.ten_tk or "").upper()

	dong = [
		"Ngân hàng: %s" % (ten_nh or "(chưa khai)"),
		"Số tài khoản: %s" % (d.so_tk or "(chưa khai)"),
		"Tên chủ tài khoản: %s" % (ten_ck or "(chưa khai)"),
		"Số tiền: %s" % tien_dep,
		"Nội dung: %s" % nd,
	]
	# Cau truc cot cua tep lo do ngan_hang.tep_lo quyet, KHONG dung o day.
	# Anh Viet chot 17/08/2026: moi nut Xuat MB Biz tren app deu goi chung
	# mot ham backend, khong cho nao tu dung cot rieng.
	from vagabond.ngan_hang import tep_lo

	lo = tep_lo(
		json.dumps(
			[
				{
					"so_tk": d.so_tk,
					"ten_nhan": d.ten_tk,
					"ngan_hang": ten_nh,
					"so_tien": flt(d.so_tien),
					"noi_dung": nd,
				}
			]
		)
	)
	cot = lo["cot"]
	gia_tri = [str(x) for x in lo["bang"][0]]

	thieu = [x for x in ("so_tk", "ten_tk", "ngan_hang") if not d.get(x)]
	ten_thieu = {"so_tk": "số tài khoản", "ten_tk": "tên chủ tài khoản", "ngan_hang": "ngân hàng"}
	return {
		"ma": d.name,
		"hoa_don": d.hoa_don,
		"chu": "\n".join(dong),
		"cot": cot,
		"gia_tri": gia_tri,
		"dong_tab": "\t".join(gia_tri),
		"tieu_de_tab": "\t".join(cot),
		"so_tien": flt(d.so_tien),
		"ten_ck": ten_ck,
		"so_tk": (d.so_tk or "").strip(),
		"ngan_hang": ten_nh,
		"tsv": lo["tsv"],
		"nhac_lo": lo.get("nhac", []),
		"thieu": thieu,
		"nhac": (
			"Còn thiếu %s. Bổ sung vào phiếu rồi bấm lại thì mới chuyển được."
			% ", ".join(ten_thieu[x] for x in thieu)
			if thieu
			else ""
		),
		"noi_dung_ck": nd,
		"da_doi_soat": cint(d.da_doi_soat),
	}


@frappe.whitelist()
def ds_ngan_hang(tim=""):
	"""Danh sach ngan hang cho o chon tren app."""
	from vagabond import tim_kiem

	return frappe.get_all("Bank", filters=tim_kiem.them_loc({}, "Bank", tim, ["name"]),
		fields=["name"], limit_page_length=60, order_by="name")


@frappe.whitelist()
def tinh_trang(si_name=None):
	"""Man Chi tiet don hoi: don nay hoan tien duoc khong, da hoan chua."""
	from vagabond.ban_hang import _kiem_quyen_ban

	_kiem_quyen_ban()
	d = frappe.db.get_value(
		SI, si_name, ["name", "docstatus", "vgb_huy", "grand_total", "custom_hddt_so"], as_dict=True
	)
	if not d:
		return {"duoc": 0, "vi_sao": "Không có hoá đơn này."}
	# Phieu DA BI TU CHOI thi khong duoc chan don nay nua.
	#
	# Anh Viet bat duoc 19/08/2026 tren don 91433: phieu HT-2026-00871 anh da
	# tu choi, vay ma man Chi tiet don van bao "Đã hoàn tiền ... đã huỷ" va
	# van khong cho lap phieu moi. Sales ket cung, khong hoan duoc dong nao
	# cho khach.
	#
	# Cho nay la mot cho lech cua chinh tep nay: cac ham khac (dong 545, 813,
	# 1262, 1364) deu da loai "Da huy" ra tu lau, rieng tinh_trang thi khong.
	# Nen day khong phai doi luat, day la sua cho quen.
	CON_SONG = ["name", "trang_thai", "so_tien", "da_doi_soat"]
	song = frappe.db.get_value(
		DT, {"hoa_don": si_name, "trang_thai": ["!=", "Da huy"]}, CON_SONG, as_dict=True
	)
	if song:
		return {
			"duoc": 0,
			"da_hoan": song,
			"vi_sao": "Đơn này đã có yêu cầu hoàn tiền %s, đang ở trạng thái \"%s\"."
			% (song["name"], song["trang_thai"]),
		}
	# Khong con phieu song. Van tra ve phieu bi tu choi gan nhat de man hinh
	# noi ro cho sales biet da tung co mot phieu va no bi tu choi, chu khong
	# im lang nhu chua tung co gi.
	bi_tu_choi = frappe.db.get_value(
		DT, {"hoa_don": si_name, "trang_thai": "Da huy"}, CON_SONG,
		as_dict=True, order_by="creation desc",
	)
	if cint(d.docstatus) != 1:
		return {"duoc": 0, "bi_tu_choi": bi_tu_choi, "vi_sao": "Đơn chưa ghi sổ nên sửa hoặc huỷ thẳng được, không cần hoàn tiền."}
	if cint(d.get("vgb_huy")):
		return {"duoc": 0, "bi_tu_choi": bi_tu_choi, "vi_sao": "Đơn đã mang dấu huỷ."}
	# Goi y san tai khoan khach da dung o lan truoc, neu co. Doc tu chinh
	# ho so hoan tien cu cua khach nay chu khong doan.
	goi_y = {}
	kh = frappe.db.get_value(SI, si_name, "customer")
	from vagabond.khach_hang import la_khach_gop

	# v1239: "Khách lẻ Online" là giỏ dùng chung, tài khoản lần trước ở đó là của người khác.
	if kh and not la_khach_gop(kh):
		cu = frappe.db.get_value(
			DT, {"khach": kh, "so_tk": ["is", "set"]}, ["ten_tk", "so_tk", "ngan_hang"],
			as_dict=True, order_by="creation desc",
		)
		if cu:
			goi_y = {k: v for k, v in cu.items() if v}
	return {
		"duoc": 1,
		"bi_tu_choi": bi_tu_choi,
		"so_tien": flt(d.grand_total),
		"ly_do_co_the": list(LY_DO),
		"goi_y_tk": goi_y,
		# v1239: phần khách trả dư, để form Hoàn tiền nhắc dùng đúng nút Chuyển lại tiền dư.
		"tien_du": _phan_du(si_name),
		"khach": _khach_tren_don(si_name, kh),
		"canh_bao_hddt": (d.get("custom_hddt_so") or "").strip(),
	}


def _phan_du(si_name):
	"""Phần khách trả vượt tổng đơn, 0 khi không dư. Chỉ để nhắc: đọc hỏng thì coi như không có gì để nhắc."""
	try:
		si = frappe.get_doc(SI, si_name)
		return tran_tien_du(_tien_da_nhan_tien_du(si), flt(si.grand_total))[1]
	except Exception as e:
		from vagabond.loi_csdl import chet_giao_dich

		if chet_giao_dich(e):
			raise
		frappe.log_error(frappe.get_traceback(), "hoan_tien: doc phan du")
		return 0.0


KHACH_LE = "Khách lẻ Online"


def tach_ghi_chu_don(ghi_chu):
	"""Doc ten khach va so dien thoai tu o ghi chu cua hoa don. THUAN.

	ban_hang.tao_don_tay dung o remarks theo khuon:

	    <nguon> #<ma don> - <ten khach>[ - <so dien thoai>][ - Quay <ma>]

	Vi du that tren he:
	    "Pancake #91759 - Loan Anh - 0933751352"
	    "Mang về #TEST-HT-02 - Khách thử hoàn tiền 2 - Quầy TCV"

	Tra (ten, sdt), cai nao khong co thi la chuoi rong.

	Vi sao phai doc tu day chu khong doc mot o cho tu te: so dien thoai
	khach le KHONG duoc luu thanh truong rieng tren hoa don - kiem tren he
	17/08/2026 thi contact_mobile va contact_phone deu rong. Cho duy nhat
	con giu la o ghi chu. Doc no la hoi lai mot thu da co san, con hon bat
	nhan vien go lai mot so ma khach vua doc xong cach do ba phut.
	"""
	s = str(ghi_chu or "").strip()
	if " - " not in s:
		return "", ""
	# Bo phan dau "<nguon> #<ma don>", giu phan sau dau gach dau tien.
	phan = [x.strip() for x in s.split(" - ")]
	phan = phan[1:]
	# Bo duoi "Quay <ma>" neu co - do khong phai thong tin khach.
	phan = [x for x in phan if x and not x.lower().startswith("quầy") and not x.lower().startswith("quay")]
	ten, so = "", ""
	for x in phan:
		chi_so = re.sub(r"[^0-9]", "", x)
		# Mot manh toan chu so va dai bang mot so dien thoai thi la so.
		if chi_so and len(chi_so) >= 9 and len(chi_so) >= len(x) - 2:
			if not so:
				so = chi_so
		elif not ten:
			ten = x
	return ten, so


def _khach_tren_don(si_name, ma_khach=None):
	"""Ten va so dien thoai khach de dien san vao form. Tra dict.

	Anh Viet 17/08/2026: "nhan vien khong phai go lai".

	Doc theo thu tu tin cay giam dan:
	  1. Khach thanh vien tren don (vgb_khach_no) - chac nhat, co ho so
	  2. Ten khach tren don, neu khong phai ten khach le chung
	  3. O ghi chu cua don - noi duy nhat con giu so cua khach le

	KHONG tron nguon cho tung o: neu lay duoc ho so khach thanh vien thi
	lay ca ten lan so tu do. Tron ten cua nguoi nay voi so cua nguoi kia la
	dua ke toan mot dia chi nhan tien khong thuoc ve ai.
	"""
	ra = {"ten": "", "sdt": "", "nguon": ""}
	try:
		d = frappe.db.get_value(
			SI, si_name, ["customer_name", "vgb_khach_no", "remarks", "customer"], as_dict=True
		) or {}
		tv = d.get("vgb_khach_no") or (ma_khach if ma_khach and ma_khach != KHACH_LE else "")
		if tv:
			kh = frappe.db.get_value("Customer", tv, ["customer_name", "mobile_no"], as_dict=True) or {}
			if (kh.get("customer_name") or "").strip() and kh["customer_name"] != KHACH_LE:
				ra["ten"] = kh["customer_name"].strip()
				ra["sdt"] = sdt(kh.get("mobile_no") or "")
				ra["nguon"] = "hồ sơ khách thành viên"
		if not ra["ten"]:
			ten_don = (d.get("customer_name") or "").strip()
			if ten_don and ten_don != KHACH_LE:
				ra["ten"] = ten_don
				ra["nguon"] = "tên khách trên đơn"
		if not ra["ten"] or not ra["sdt"]:
			ten_gc, so_gc = tach_ghi_chu_don(d.get("remarks"))
			if not ra["ten"] and ten_gc:
				ra["ten"] = ten_gc
				ra["nguon"] = "ghi chú trên đơn"
			if not ra["sdt"] and so_gc:
				ra["sdt"] = sdt(so_gc) or so_gc
				if not ra["nguon"]:
					ra["nguon"] = "ghi chú trên đơn"
	except Exception:
		# Doc goi y hong thi form van mo duoc, nhan vien go tay. KHONG nem
		# loi lam chet ca man vi mot o dien san.
		frappe.log_error(frappe.get_traceback(), "hoan_tien: doc khach tren don loi")
	return ra


def dong_bo_so_hddt(ma_phieu, ma_don, dang_luu="", chi_doc=False):
	"""Lay so hoa don dien tu cua don goc, va va lai neu phieu dang giu so cu.

	KHONG whitelist: ham nay GHI vao co so du lieu va chi duoc goi tu ben
	trong. Ca kiem `thu_cua_ngo` chot dieu do. Dat ham nay ngay tren `ds` da
	tung lam decorator @frappe.whitelist() cua `ds` bam nham sang day va man
	Hoan tien tren app chet ngay, 19/08/2026.

	Chi Dung 19/08/2026: *"phieu hoan tien neu co them so hoa don dien tu thi
	nhanh hon do phai kiem a, thi c se thay the hoa don nhanh hon a"*.

	Vi sao khong de mac fetch_from lo het: Frappe chi keo lai gia tri fetch
	moi lan LUU phieu. Ma trinh tu that thi nguoc: phieu hoan tien duoc lap
	NGAY LUC khach doi tra, con hoa don dien tu thi phat hanh sau, co khi
	sang hom sau. Den luc so hoa don co that thi khong ai luu lai phieu nua,
	nen o do nam trong mai mai - dung cai o ma ke toan can nhat.

	Nen moi lan man hinh doc phieu, doc luon so tren don goc. Lech thi va
	lai vao phieu, khong doi modified de khong lam ban lich su sua doi.
	"""
	if not ma_don:
		return (dang_luu or "").strip()
	that = (frappe.db.get_value(SI, ma_don, "custom_hddt_so") or "").strip()
	if that and that != (dang_luu or "").strip():
		if not chi_doc:
			frappe.db.set_value(DT, ma_phieu, "so_hddt", that, update_modified=False)
		return that
	return (dang_luu or "").strip() or that


@frappe.whitelist()
def ds(trang_thai="", so_dong=100, tim=""):
	from vagabond.ban_hang import _kiem_quyen_ban
	from vagabond.quyen_vao import kiem_doc_o
	kiem_doc_o("HT", _kiem_quyen_ban)
	ct = _cong_ty_doc()
	return _doc_ds(trang_thai=trang_thai, so_dong=so_dong, tim=tim, cong_ty=ct, chi_doc=ct is not None)


def _doc_ds(trang_thai="", so_dong=100, tim="", cong_ty=None, chi_doc=False):
	"""Danh sach phieu hoan tien cho man Hoan tien tren app.

	Bo loc va o tim chay o MAY CHU (QT-19). Doanh so mot mua co the sinh vai
	tram phieu, keo het ve dien thoai roi loc bang JavaScript la treo may -
	va con sai, vi so tren chip se chi dem phan da keo ve.
	"""
	loc = {"name": ["in", _ma_doc_cong_ty(cong_ty) or [""]]} if chi_doc else {}
	tt = (trang_thai or "").strip()
	if tt and tt != "tat_ca":
		loc["trang_thai"] = dieu_kien(tt)
	tim = (tim or "").strip()
	hoac = None
	if tim:
		# Ba cho nguoi ta go vao o tim: ten khach, ma phieu, ma hoa don.
		# v583: tim theo tung tu, bo dau, bo dau cau qua tim_kiem.py.
		from vagabond import tim_kiem

		ma_kh_tim = tim_kiem.ten_khop("Customer", tim, ["name", "customer_name"], 200) or []
		# Phiếu của đơn Pancake đã huỷ không có mã hoá đơn nào, thứ kế
		# toán gõ vào ô tìm sẽ là mã đơn.
		ten = tim_kiem.ten_khop(DT, tim, (["name", "hoa_don", "ma_don_pancake"] if chi_doc else ["name", "hoa_don", "ma_don_pancake", "ten_tk", "so_tk"])) or []
		hoac = [["name", "in", ten or ["\x00khong-co"]]]
		if ma_kh_tim:
			hoac.append(["khach", "in", ma_kh_tim])

	ds_ = frappe.get_all(
		DT,
		filters=loc,
		or_filters=hoac,
		fields=[
			"name", "hoa_don", "ma_don_pancake", "hoa_don_tra", "phieu_chi", "khach", "so_tien",
			"ly_do", "trang_thai", "da_doi_soat", "noi_dung_ck", "creation",
			"ten_tk", "so_tk", "ngan_hang", "nguoi_duyet", "loai_hoan",
			# ma_gd la ma giao dich ngan hang da khop. Thieu no thi cot do
			# trong tep Excel cua chi Dung luon rong, ma do lai chinh la cot
			# ke toan dung de doi chieu voi sao ke.
			"so_hddt", "loi_sinh_ct", "ma_gd",
		],
		order_by="creation desc",
		limit_page_length=max(1, min(500, cint(so_dong) or 100)),
	)
	ma_kh = list({d["khach"] for d in ds_ if d.get("khach")})
	ten = {}
	if ma_kh:
		for c in frappe.get_all(
			"Customer", filters={"name": ["in", ma_kh]}, fields=["name", "customer_name"], limit_page_length=0
		):
			ten[c["name"]] = c["customer_name"]
	# Phieu chi da ghi so chua - de man hinh biet cai nao con cho ke toan.
	ma_pc = list({d["phieu_chi"] for d in ds_ if d.get("phieu_chi")})
	pc = {}
	if ma_pc:
		for p in frappe.get_all(
			PE, filters={"name": ["in", ma_pc]}, fields=["name", "docstatus"], limit_page_length=0
		):
			pc[p["name"]] = cint(p["docstatus"])
	# Da co uy nhiem chi chua - dem mot luot cho ca trang chu khong moi
	# dong mot cau. Chi Dung can nhin luot la biet phieu nao con cho minh
	# dinh giay to, khong phai mo tung phieu ra xem.
	unc = {}
	if ma_pc:
		for f in frappe.get_all(
			"File",
			filters={"attached_to_doctype": PE, "attached_to_name": ["in", ma_pc]},
			fields=["attached_to_name"],
			limit_page_length=0,
		):
			unc[f["attached_to_name"]] = unc.get(f["attached_to_name"], 0) + 1
	# Anh bang chung: ke toan ngoi xa quay, cai duy nhat ho co de quyet la
	# anh Sales chup. Tra thang duong dan de man ve thanh o anh bam xem to.
	anh = {}
	if ds_:
		for f in _bo_unc(frappe.get_all(
			"File",
			filters={"attached_to_doctype": DT, "attached_to_name": ["in", [d["name"] for d in ds_]]},
			fields=["name", "attached_to_name", "file_url", "file_name"] + ths.cot(),
			limit_page_length=0,
		)):
			anh.setdefault(f["attached_to_name"], []).append(
				{"url": f["file_url"], "ten": ths.ten_hien(f), "tep": f["name"]}
			)
	# So hoa don dien tu cua don goc: doc mot luot cho ca trang roi va lai o
	# nao con trong. Mot cau truy van cho ca danh sach, khong phai moi dong
	# mot cau.
	ma_don = list({d["hoa_don"] for d in ds_ if d.get("hoa_don")})
	so_hddt = {}
	if ma_don:
		for si in frappe.get_all(
			SI, filters={"name": ["in", ma_don]},
			fields=["name", "custom_hddt_so"], limit_page_length=0
		):
			so_hddt[si["name"]] = (si["custom_hddt_so"] or "").strip()
	for d in ds_:
		d["ten_khach"] = ten.get(d.get("khach") or "", d.get("khach") or "")
		d["phieu_chi_da_ghi"] = 1 if pc.get(d.get("phieu_chi") or "") == 1 else 0
		d["co_unc"] = 1 if unc.get(d.get("phieu_chi") or "") else 0
		d["anh"] = anh.get(d["name"], [])
		that = so_hddt.get(d.get("hoa_don") or "", "")
		if that and that != (d.get("so_hddt") or "").strip():
			if not chi_doc:
				frappe.db.set_value(DT, d["name"], "so_hddt", that, update_modified=False)
			d["so_hddt"] = that
	if chi_doc:
		_bo_anh_chat(ds_, "anh")
		for d in ds_:
			_che_doc(d)
			_tep_doc(d, "anh")
	# Con so tren chip la so THAT cua ca so, khong phai so dong dang hien.
	# Dem theo dung o tim dang go, neu khong thi go "Nhung" ra 3 dong ma
	# chip van bao 40, va ke toan khong biet tin cai nao.
	dem = {}
	for t in ("Cho chi", "Da chi", "Da doi soat", "Hoan thanh", "Da huy"):
		l2 = dict(loc)
		l2["trang_thai"] = t
		dem[t] = len(
			frappe.get_all(DT, filters=l2, or_filters=hoac, fields=["name"], limit_page_length=0)
		)
	dem["tat_ca"] = sum(dem.values())
	return {
		"ds": ds_,
		"dem": dem,
		"kho_huy": _cd()["kho_huy"],
		"tk_chi": "" if chi_doc else _cd()["tk_chi"],
		"duoc_tu_choi": 1 if _duoc_tu_choi() else 0, **({"chi_doc": 1} if chi_doc else {}),
	}


def _duoc_tu_choi(nguoi=None):
	"""Ai duoc bam Tu choi hoan tien. THUAN theo nghia khong ghi gi.

	Tu choi la chan MOT dong tien sap ra, nen dat cung mot cua voi nguoi
	quyet chi: ke toan va giam doc. Sales lap phieu duoc nhung khong tu
	quyet duoc phieu cua chinh minh.
	"""
	vai = set(frappe.get_roles(nguoi or frappe.session.user))
	return bool(vai & {"System Manager", "Accounts Manager", "Accounts User", "Giám đốc"})


@frappe.whitelist()
def dem_cho_chi():
	"""So phieu dang cho chi - de trang chu cham badge do tren o Ke toan.

	Anh Viet 18/08/2026: "neu co phieu o trang thai Cho chi, hien badge do
	bao so luong tren icon de chi Dung Ke toan truong de nhan biet".

	Ham nay co the bi goi moi lan mo trang chu nen phai re: mot phep dem,
	khong keo dong nao ve.
	"""
	from vagabond.ban_hang import _kiem_quyen_ban

	_kiem_quyen_ban()
	return {"cho_chi": frappe.db.count(DT, {"trang_thai": "Cho chi"})}


@frappe.whitelist()
def xuat_excel(trang_thai="", tim="", so_dong=500):
	from vagabond.ban_hang import _kiem_quyen_ban
	from vagabond.quyen_vao import kiem_doc_o
	kiem_doc_o("HT", _kiem_quyen_ban)
	ct = _cong_ty_doc()
	return _doc_xuat_excel(trang_thai=trang_thai, tim=tim, so_dong=so_dong, cong_ty=ct, chi_doc=ct is not None)


def _doc_xuat_excel(trang_thai="", tim="", so_dong=500, cong_ty=None, chi_doc=False):
	"""Danh sach phieu hoan tien ra Excel cho chi Dung theo doi.

	Chi Dung 19/08/2026, qua anh Viet: *"cho anh nut xuat duoc danh sach
	hoan tien nay ra excel"*.

	Xuat DUNG cai dang hien tren man: cung bo loc, cung o tim, cung thu tu.
	Tep Excel ma khac man hinh la mot ngay nao do hai ben cai nhau ve mot
	con so, nen o day goi thang ds() chu khong viet lai truy van.
	"""
	kq = _doc_ds(trang_thai=trang_thai, so_dong=so_dong, tim=tim, cong_ty=cong_ty, chi_doc=chi_doc)
	# ds() tra danh sach duoi khoa "ds", KHONG phai "rows".
	#
	# Ban dau em viet kq.get("rows") - doc theo tri nho tu ho_so_tt.danh_sach
	# von dung khoa "rows" - nen tep Excel dau tien xuat ra rong tron, 0 dong,
	# trong khi man hinh dang hien 8 phieu. Bo kiem luc do khong bat duoc vi
	# no chi soi chu trong ma nguon chu khong chay thu. Nay co ca kiem doi
	# chieu ten khoa that.
	rows = kq.get("ds") or []

	bang = [
		["PHIẾU HOÀN TIỀN (CASH-BACK)"],
		[
			"Xuất lúc", str(now_datetime())[:19],
			"Bộ lọc", NHAN_TRANG_THAI.get(trang_thai, "Tất cả") if trang_thai else "Tất cả",
			"Ô tìm", tim or "(không)",
		],
		["Số phiếu", len(rows), "Tổng tiền", sum(flt(r.get("so_tien")) for r in rows)],
		[],
		[
			"Mã phiếu", "Ngày lập", "Khách", "Loại phiếu", "Hoá đơn gốc",
			"Số tiền", "Trạng thái", "Đã đối soát", "Mã giao dịch ngân hàng",
			"Hoá đơn trả hàng", "Phiếu chi", "Uỷ nhiệm chi", "Số hoá đơn điện tử",
			"Chủ tài khoản", "Số tài khoản", "Ngân hàng", "Nội dung chuyển khoản",
			"Người duyệt", "Lý do", "Cảnh báo",
		],
	]
	for r in rows:
		bang.append([
			r.get("name") or "",
			str(r.get("creation") or "")[:10],
			r.get("ten_khach") or r.get("khach") or "",
			NHAN_LOAI_HOAN.get(r.get("loai_hoan") or "", "Trả hàng"),
			r.get("hoa_don") or "",
			flt(r.get("so_tien")),
			NHAN_TRANG_THAI.get(r.get("trang_thai"), r.get("trang_thai") or ""),
			"Rồi" if cint(r.get("da_doi_soat")) else "Chưa",
			r.get("ma_gd") or "",
			r.get("hoa_don_tra") or "",
			r.get("phieu_chi") or "",
			# Cot nay chinh la cai chi Dung dung de biet phieu nao con thieu
			# giay to goc. Thieu UNC thi ho so khong giai trinh duoc, du tien
			# da ra va sao ke da khop.
			"Đã đính" if cint(r.get("co_unc")) else "Chưa đính",
			r.get("so_hddt") or "",
			r.get("ten_tk") or "",
			# Ep chuoi: so tai khoan bat dau bang so 0 ma de dang so thi
			# Excel an mat so 0 dau, va ke toan chuyen nham tai khoan.
			"'" + str(r.get("so_tk") or ""),
			r.get("ngan_hang") or "",
			r.get("noi_dung_ck") or "",
			r.get("nguoi_duyet") or "",
			r.get("ly_do") or "",
			r.get("loi_sinh_ct") or "",
		])
	bang.append([])
	bang.append(["TỔNG", "", "", "", "", sum(flt(r.get("so_tien")) for r in rows)])

	from frappe.utils.xlsxutils import make_xlsx

	tep = make_xlsx(bang, "Phieu hoan tien")
	noi_dung = tep.getvalue() if hasattr(tep, "getvalue") else tep
	return {
		"ten_file": "phieu-hoan-tien-%s.xlsx" % nowdate(),
		"b64": base64.b64encode(noi_dung).decode(),
		"so_dong": len(rows),
	}


@frappe.whitelist()
def chi_tiet(ho_so):
	_kiem_cua_doc_chung()
	from vagabond.ban_hang import _kiem_quyen_ban
	_kiem_quyen_ban()
	return _doc_chi_tiet(ho_so=ho_so)


@frappe.whitelist()
def chi_tiet_ht(ho_so):
	from vagabond.ban_hang import _kiem_quyen_ban
	from vagabond.quyen_vao import kiem_doc_o
	kiem_doc_o("HT", _kiem_quyen_ban)
	ct = _cong_ty_doc()
	return _doc_chi_tiet(ho_so=ho_so, cong_ty=ct, chi_doc=ct is not None)


def _lo_cua(ho_so):
	from vagabond.lo_chi import _lo_khac

	return _lo_khac(ho_so) or ""


def _doc_chi_tiet(ho_so, cong_ty=None, chi_doc=False):
	"""Mot phieu hoan tien, du thu de ke toan quyet chi hay tu choi.

	Anh Viet 18/08/2026: "man danh sach khong click vao xem chi tiet duoc".
	Man danh sach chi bay duoc nhung gi nhin luot; con anh bang chung to,
	so tai khoan khach, hoa don goc gom nhung mon gi, ai lap luc nao thi
	phai co mot cho rieng.
	"""
	if chi_doc:
		_kiem_ho_so_doc(ho_so, cong_ty)
	if not frappe.db.exists(DT, ho_so):
		frappe.throw(
			"Không tìm thấy phiếu hoàn tiền %s. Có thể phiếu đã bị xoá trên Desk; anh chị vui lòng quay lại danh sách rồi mở phiếu khác." % ho_so
		)
	d = frappe.get_doc(DT, ho_so)
	ra = d.as_dict()
	from vagabond.bo_sao_ke_luong import duoc_bo
	ra["bo_sao_ke_duoc"] = 1 if duoc_bo("hoan_tien",d) else 0
	for k in list(ra.keys()):
		if k.startswith("_"):
			ra.pop(k, None)

	ra["ten_khach"] = (
		frappe.db.get_value("Customer", d.khach, "customer_name") if d.khach else ""
	) or (d.khach or "")
	# Noi dung chuyen khoan di qua DUNG mot cho voi man Chuyen khoan. Truoc
	# v292 man chi tiet doc thang o `noi_dung_ck` con man Chuyen khoan thi tu
	# sua chua, nen hai man noi hai chuoi khac nhau tren cung mot phieu.
	ra["noi_dung_ck"] = _noi_dung_dung(d, chi_doc=True) if chi_doc else _noi_dung_dung(d)
	# So hoa don dien tu cua don goc, doc lai tu don chu khong tin o dang
	# luu: hoa don thuong duoc phat hanh SAU luc lap phieu hoan tien.
	ra["so_hddt"] = dong_bo_so_hddt(d.name, d.hoa_don, d.get("so_hddt"), chi_doc=True) if chi_doc else dong_bo_so_hddt(d.name, d.hoa_don, d.get("so_hddt"))
	# Tra kem ma File (o "tep") de man hinh co khoa ma go dung tam anh. Duong
	# dan khong dung lam khoa duoc: hai tam cung ten tai len hai lan co the
	# tro ve cung mot duong.
	ra["anh"] = [
		{"url": f["file_url"], "ten": ths.ten_hien(f), "tep": f["name"]}
		for f in _bo_unc(frappe.get_all(
			"File",
			filters={"attached_to_doctype": DT, "attached_to_name": ho_so},
			fields=["name", "file_url", "file_name"] + ths.cot(),
			limit_page_length=0,
		))
	]

	# Hoa don goc: ke toan can biet don nay ban gi, bao nhieu tien, da thu
	# chua - de doi chieu voi so tien dang doi hoan.
	ra["don"] = None
	if d.hoa_don and frappe.db.exists(SI, d.hoa_don):
		si = frappe.get_doc(SI, d.hoa_don)
		nguon = nguon_tien(si, d.get("don_tra_tien") or "", cong_ty=cong_ty) if chi_doc else nguon_tien(si, d.get("don_tra_tien") or "")
		ra["don"] = {
			"name": si.name,
			"ngay": str(si.posting_date or ""),
			# Ke toan phai nhin thay CA HAI con so de quyet: tien SePay da
			# nhan va tong don. Voi phieu tien nop thua thi chenh lech giua
			# hai con so nay chinh la can cu duy nhat, khong co anh chup nao
			# thay the duoc.
			"da_nhan_sepay": nguon["sepay"],
			# v667: tiền OnePay theo bảng kê (cả đơn Pancake cũ ghi trên phiếu), v1239 quẹt thẻ, tiền mặt,
			# và phần nộp thừa, cùng một hàm với lúc Sales lập phiếu.
			"don_tra_tien": d.get("don_tra_tien") or "",
			"da_nhan_onepay": nguon["onepay"],
			"da_nhan_the": nguon["the"],
			"da_nhan_tien_mat": nguon["tien_mat"],
			"nop_thua": tran_tien_du(round(sum(nguon.values()), 0), flt(si.grand_total))[1],
			"tong": flt(si.grand_total),
			"da_thu": flt(si.grand_total) - flt(si.outstanding_amount),
			# Ma don Pancake (anh Viet 19/08/2026: *"bo sung luon truong ma
			# don hang Pancake tu keo ben hoa don HDB- ve, can truong do de
			# doi chieu"*). Day khong phai mot o trang tri: chinh chuoi nay
			# la thu duy nhat _sepay_theo_don dem tim trong noi dung chuyen
			# khoan. De trong nghia la dong "SePay da nhan" CHAC CHAN ra 0,
			# va nguoi doc can biet ngay do la vi sao chu khong doan.
			"ma_pancake": (si.get("custom_pancake_display_id") or "").strip(),
			"diem_ban": si.get("custom_diem_ban") or "",
			"mon": [
				{"ten": r.item_name, "sl": flt(r.qty), "tien": flt(r.amount)}
				for r in (si.items or [])
			][:40],
		}

	# Don Pancake da huy: phieu loai nay KHONG co hoa don nao, nen khoi
	# "don goc" o tren luon rong va man chi tiet truoc v292 khong he noi phieu
	# thuoc don nao. Danh sach thi co chip "don 92156" con phieu thi trong -
	# dung cho anh Viet bao 24/08/2026 la "ben ngoai co ma, ben trong khong".
	ra["don_huy"] = None
	if str(d.loai_hoan or "").strip() == LOAI_HUY_PANCAKE and d.get("ma_don_pancake"):
		from vagabond.don_huy import DT as DH

		r = frappe.db.get_value(
			DH, {"ma_don": str(d.get("ma_don_pancake") or "").strip()},
			["name", "ma_don", "ma_hien_thi", "ten_khach", "sdt", "tong_don",
			 "da_nhan", "ngay_dat", "ngay_giao", "trang_thai", "huy_luc"],
			as_dict=True,
		)
		ra["don_huy"] = r or {"ma_don": str(d.get("ma_don_pancake") or "").strip()}

	# Phieu chi: con so duy nhat noi len tien da that su ra khoi tai khoan.
	ra["phieu_chi_trang_thai"] = ""
	if d.phieu_chi and frappe.db.exists(PE, d.phieu_chi):
		ds_ = cint(frappe.db.get_value(PE, d.phieu_chi, "docstatus"))
		ra["phieu_chi_trang_thai"] = {0: "Bản nháp", 1: "Đã ghi sổ", 2: "Đã huỷ"}.get(ds_, "")

	ra["duoc_tu_choi"] = 1 if _duoc_tu_choi() else 0
	# Tien da ra roi thi khong con gi de tu choi nua, chi con duong lap
	# phieu thu lai. Tra thang co nay ra de man hinh khong bay nut vo nghia.
	ra["con_tu_choi_duoc"] = (
		1 if (d.trang_thai == "Cho chi" and not cint(d.da_doi_soat) and not d.phieu_chi) else 0
	)
	# Phiếu đang đi chung lô chi thì màn nói rõ, để không ai chuyển lẻ thêm một lần.
	ra["lo_chi"] = "" if chi_doc else _lo_cua(d.name)
	ra["kho_huy"] = _cd()["kho_huy"]
	ra["tk_chi"] = "" if chi_doc else _cd()["tk_chi"]

	# Giao dich tien vao da doi chieu tay, neu co.
	ra["gd_vao_ct"] = None
	if not chi_doc and d.get("gd_vao") and frappe.db.exists("Bank Transaction", d.get("gd_vao")):
		g = frappe.db.get_value(
			"Bank Transaction", d.get("gd_vao"),
			["name", "date", "deposit", "description", "reference_number", "bank_account"],
			as_dict=True,
		)
		ra["gd_vao_ct"] = g
	ra["duoc_doi_chieu"] = 1 if _duoc_tu_choi() else 0
	ra["hddt"] = _hddt_cua_don(d.hoa_don, chi_doc=True) if chi_doc else _hddt_cua_don(d.hoa_don)

	# Uy nhiem chi va luong ket thuc. Ba co duoi day quyet dinh man hinh ve
	# nut nao, va deu tinh o may chu chu khong de man tu suy (QT-19).
	ra["unc"] = _ds_unc(d.phieu_chi)
	ra["co_unc"] = 1 if ra["unc"] else 0
	# Duoc dinh UNC: da doi soat, co phieu chi con song, va nguoi dang xem
	# la ke toan. Thieu mot trong ba thi man khong ve nut, de khong ai bam
	# vao mot cai nut chi de nhan lai mot dong loi.
	ra["dinh_duoc_unc"] = 1 if (
		_duoc_tu_choi()
		and cint(d.da_doi_soat)
		and d.phieu_chi
		and ra["phieu_chi_trang_thai"] in ("Bản nháp", "Đã ghi sổ")
		and d.trang_thai != "Da huy"
	) else 0
	# Duoc bam Hoan thanh: nhu tren, cong them DA CO tep UNC va phieu chua
	# dong. Phieu chi da ghi so tu truoc van cho bam, vi luc do viec con lai
	# chi la dong ho so.
	ra["ket_thuc_duoc"] = 1 if (
		ra["dinh_duoc_unc"] and ra["co_unc"] and d.trang_thai != "Hoan thanh"
	) else 0
	# Tiền đã ra mà chưa có chứng từ: màn vẽ nút Sinh lại chứng từ thay cho
	# câu "bước còn lại là đính uỷ nhiệm chi", vì chưa có phiếu chi thì
	# không có chỗ nào để đính (v523, HT-2026-02900).
	ra["sinh_lai_duoc"] = 1 if (_duoc_tu_choi() and ket_chung_tu(d)) else 0
	if chi_doc:
		_bo_anh_chat([ra], "anh", "unc")
		_che_doc(ra)
		_tep_doc(ra, "anh")
		_tep_doc(ra, "unc")
		ra["chi_doc"] = 1
		ra["gd_vao_ct"] = None
	return ra


@frappe.whitelist()
def gan_gd_vao(ho_so=None, gd=None):
	"""Gan tay mot giao dich tien vao cho phieu hoan tien.

	Vi sao viec nay phai co nguoi bam chu khong de may tu doan: mot khoan
	650.000 d vao ngay 13/08 co the la cua bat ky don nao cung so tien do.
	May chi loc ra ung vien; chon ai la trach nhiem cua nguoi doi chieu, va
	ten nguoi do duoc ghi lai ngay canh giao dich.

	KHONG doi so tien cua phieu, khong sinh chung tu. Day thuan tuy la mot
	dau vet de chi Dung quyet chi.
	"""
	from vagabond.ban_hang import _kiem_quyen_ban

	_kiem_quyen_ban()
	if not _duoc_tu_choi():
		frappe.throw("Chỉ kế toán hoặc giám đốc mới đối chiếu giao dịch tiền vào được.")
	if not frappe.db.exists(DT, ho_so):
		frappe.throw("Không tìm thấy phiếu hoàn tiền %s. Vui lòng tải lại danh sách." % ho_so)
	d = frappe.get_doc(DT, ho_so)
	if d.trang_thai == "Da huy":
		frappe.throw("Phiếu %s đã huỷ nên không đối chiếu thêm được." % ho_so)

	gd = (gd or "").strip()
	if not gd:
		# Bo gan: van la mot thao tac co ghi vet, khong xoa vet cu di dau.
		frappe.db.set_value(DT, ho_so, {
			"gd_vao": None,
			"nguoi_gan_gd_vao": frappe.session.user,
			"ngay_gan_gd_vao": frappe.utils.now(),
		})
		frappe.db.commit()
		return {"ok": 1, "gd": ""}

	g = frappe.db.get_value(
		"Bank Transaction", gd,
		["name", "date", "deposit", "withdrawal", "docstatus", "description"], as_dict=True,
	)
	if not g:
		frappe.throw("Không có giao dịch ngân hàng %s. Vui lòng tìm lại." % gd)
	if cint(g["docstatus"]) >= 2:
		frappe.throw("Giao dịch %s đã bị huỷ nên không dùng làm căn cứ được." % gd)
	if flt(g["deposit"]) <= 0:
		frappe.throw(
			"Giao dịch %s là tiền RA khỏi tài khoản, không phải tiền khách nộp vào. Vui lòng chọn lại một dòng có cột tiền vào." % gd
		)

	# Mot giao dich chi lam can cu cho MOT phieu. Cho hai phieu cung tro vao
	# mot khoan la mo duong chi hai lan cho mot lan khach chuyen.
	khac = frappe.db.get_value(
		DT, {"gd_vao": gd, "name": ["!=", ho_so], "trang_thai": ["!=", "Da huy"]}, "name"
	)
	if khac:
		frappe.throw(
			"Giao dịch %s đã được gắn cho phiếu %s rồi. Một khoản tiền vào chỉ "
			"làm căn cứ cho một phiếu hoàn." % (gd, khac)
		)

	frappe.db.set_value(DT, ho_so, {
		"gd_vao": gd,
		"nguoi_gan_gd_vao": frappe.session.user,
		"ngay_gan_gd_vao": frappe.utils.now(),
	})
	frappe.db.commit()
	return {"ok": 1, "gd": gd, "so_tien": flt(g["deposit"]), "ngay": str(g["date"] or "")}


def _khi_khop_hoan_tien(doc, ma_gd):
	"""Việc phải làm sau khi một dòng tiền ra đã khớp vào phiếu hoàn tiền.

	Tầng chung đã ghi `ma_gd` và đã commit TRƯỚC khi gọi hàm này. Bài học của
	phiếu HT-2026-00899 ngày 19/08/2026: "tiền đã ra và đã khớp" với "chứng
	từ sinh được chưa" là hai sự thật khác hẳn nhau, gộp vào một giao dịch cơ
	sở dữ liệu thì một lỗi ở vế sau rollback xoá luôn vế trước.
	"""
	frappe.db.set_value(DT, doc.name, {
		"da_doi_soat": 1,
		"ngay_doi_soat": now_datetime(),
		"trang_thai": "Da doi soat",
		"loi_sinh_ct": "",
	})
	frappe.db.commit()
	# Đi qua đúng một cửa có khoá, soát lại và chặn thiếu phiếu chi (Codex
	# #363 vòng 5). Gọi thẳng _sinh_chung_tu ở đây là lối khớp tay lọt khỏi
	# mọi lớp bảo vệ của v523.
	kq = _sinh_va_ghi_loi(doc.name)
	if kq:
		return kq
	# Hỏng thì phải NÉM (Codex #363 vòng 6): tầng đối soát chung bỏ qua giá
	# trị trả về, chỉ bắt lỗi ném ra để bày cho người bấm. Không ném là màn
	# Khớp tay báo thành công trong khi chưa có phiếu chi nào. Câu lỗi đầy đủ
	# đã ghi lên phiếu và đã commit trong _sinh_va_ghi_loi, nên lượt lùi của
	# tầng chung không xoá được nó. Chỉ ném khi hồ sơ VẪN kẹt: đã có chứng từ
	# từ lượt trước thì không có gì hỏng.
	d = frappe.db.get_value(
		DT, doc.name, ["da_doi_soat", "ma_gd", "trang_thai", "hoa_don_tra", "phieu_chi"], as_dict=True
	)
	if d and ket_chung_tu(d):
		# LoiSauKhop: tầng chung bày NGUYÊN câu này, không nối thêm "bấm lại
		# Khớp SePay" (dấu khớp đã commit, nút đó không còn) (Codex #363 v7).
		from vagabond.doi_soat_sepay import LoiSauKhop
		raise LoiSauKhop("Chưa lập được chứng từ hoàn tiền. Xem lỗi trên phiếu rồi bấm Sinh lại chứng từ.")
	return None


def _quyen_xem_doi_soat():
	vai = set(frappe.get_roles())
	from vagabond.ban_hang import QUYEN_BAN_VA_KE_TOAN

	if not (QUYEN_BAN_VA_KE_TOAN | {"Giám đốc"}) & vai:
		frappe.throw("Tài khoản của bạn chưa được xem đối soát phiếu hoàn tiền.")


def _quyen_khop_doi_soat():
	if not _duoc_tu_choi():
		frappe.throw("Chỉ kế toán hoặc giám đốc mới khớp lệnh chi được.")


def _khai_doi_soat():
	"""Khai luồng hoàn tiền vào sổ đối soát SePay dùng chung."""
	from vagabond import doi_soat_sepay as dss

	dss.khai(
		loai="hoan_tien",
		doctype=DT,
		chieu=dss.RA,
		ma_do=ma_do_soat,
		so_tien=lambda d: flt(d.so_tien),
		dang_cho={"da_doi_soat": 0, "trang_thai": ["!=", "Da huy"]},
		khi_khop=_khi_khop_hoan_tien,
		ten_man="Phiếu hoàn tiền",
		loc_chiem={"trang_thai": ["!=", "Da huy"]},
		truong_nguoi="nguoi_khop_tay",
		truong_luc="ngay_khop_tay",
		# Codex #400 v5: cua ngo SePay chung kiem quyen theo luong nay. Xem ung
		# vien: Sales, ke toan, giam doc. Khop (ghi): chi ke toan, giam doc, dung
		# mot cua voi hoan_tien.khop_tay.
		quyen_doc=_quyen_xem_doi_soat,
		quyen_ghi=_quyen_khop_doi_soat,
	)


_khai_doi_soat()


@frappe.whitelist()
def tim_gd_ra(ho_so=None, so_ngay=45, tu_khoa=""):
	"""Các dòng tiền RA có thể là lệnh chi của phiếu này.

	Từ v294 uỷ quyền cho `doi_soat_sepay.ung_vien`, cửa ngõ dùng chung cho
	mọi màn. Giữ nguyên tên và hình dạng kết quả để màn hình không phải sửa.

	Vì sao cần bàn tay dù đã có đối soát tự động: phép tự động dò MÃ trong
	nội dung chuyển khoản. Kế toán chuyển tiền trên MB Biz và gõ nội dung
	tay, ngân hàng lại chèn thêm mã tham chiếu, nên vẫn có dòng máy không
	đọc ra. Ngày 24/08/2026 chị Dung đã phải dùng đúng đường này cho phiếu
	HT-2026-01211.
	"""
	from vagabond.doi_soat_sepay import ung_vien

	kq = ung_vien("hoan_tien", ho_so, so_ngay=so_ngay, tu_khoa=tu_khoa)
	# Doi ten cot cho khop voi man hinh dang chay, khoi phai sua JS.
	rows = []
	for r in kq.get("rows") or []:
		x = dict(r)
		x["withdrawal"] = r.get("tien")
		x["description"] = r.get("mo_ta")
		x["khop_noi_dung"] = r.get("khop_ma")
		rows.append(x)
	return {
		"rows": rows,
		"tai_khoan_sepay": kq.get("tai_khoan_sepay") or [],
		"so_tien": kq.get("so_tien"),
		"ma_do": kq.get("ma_do"),
		"noi_dung_ck": _noi_dung_dung(frappe.get_doc(DT, ho_so)),
		"ma_gd_dang_gan": kq.get("ma_gd_dang_gan"),
		"nhac": kq.get("nhac"),
	}


@frappe.whitelist()
def khop_tay(ho_so=None, gd=None):
	"""Khớp TAY một dòng tiền ra vào phiếu hoàn tiền, rồi sinh chứng từ.

	Từ v294 uỷ quyền cho `doi_soat_sepay.khop_tay`, cửa ngõ dùng chung. Giữ
	nguyên tên và hình dạng kết quả để màn hình không phải sửa.

	Hai phép kiểm riêng của luồng này vẫn giữ ở đây, vì tầng chung không biết
	đến chúng: phiếu đã bị từ chối, và phiếu đã đối soát rồi.
	"""
	from vagabond.doi_soat_sepay import khop_tay as chung

	if isinstance(gd,list) or (isinstance(gd,str) and gd.lstrip().startswith("[")):
		kq=chung("hoan_tien",ho_so,gd)
		return dict(kq,so_tien_chuyen=kq.get("so_tien_dong"))
	if not frappe.db.exists(DT, ho_so):
		frappe.throw("Không tìm thấy phiếu hoàn tiền %s. Vui lòng tải lại danh sách." % ho_so)
	d = frappe.get_doc(DT, ho_so)
	if not _duoc_tu_choi():
		frappe.throw("Chỉ kế toán hoặc giám đốc mới khớp lệnh chi được.")
	if d.trang_thai == "Da huy":
		frappe.throw("Phiếu %s đã bị từ chối nên không khớp lệnh chi được." % ho_so)
	if cint(d.da_doi_soat):
		frappe.throw(
			"Phiếu %s đã đối soát với giao dịch %s rồi. Khớp lại là ghi hai lần "
			"cho một lần tiền ra." % (ho_so, d.ma_gd or "(không rõ)")
		)

	kq = chung("hoan_tien", ho_so, gd)
	return {
		"ok": 1, "gd": kq.get("gd"),
		"so_tien_chuyen": kq.get("so_tien_dong"),
		"so_tien_phieu": kq.get("so_tien_phieu"),
		"lech": kq.get("lech"), "loi": kq.get("loi"),
		"nhac": kq.get("nhac"),
	}


@frappe.whitelist()
def tu_choi(ho_so, ly_do=None):
	"""Tu choi mot phieu hoan tien. Huy MEM, co ghi vet (QT-20).

	Anh Viet 18/08/2026: "bo sung nut Tu choi hoan tien kem form dien ly do
	bat buoc phong truong hop khach doi y hoac bang chung khong hop le".

	Ba cai chan o day, va deu chan o MAY CHU chu khong o man hinh:

	  ai bam    chi ke toan va giam doc, vi day la chan mot dong tien
	  luc nao   chi khi tien CHUA ra; da doi soat thi tu choi la noi doi so
	  ly do gi  bat buoc, va phai la mot cau chu khong phai mot dau cham
	"""
	from vagabond.ban_hang import _kiem_quyen_ban

	_kiem_quyen_ban()
	if not _duoc_tu_choi():
		frappe.throw(
			"Từ chối hoàn tiền là quyền của Kế toán và Giám đốc. Nhờ kế toán trưởng hoặc giám đốc bấm giúp, hoặc báo quản trị hệ thống cấp thêm chức vụ trong màn Quản lý người dùng."
		)
	ly_do = (ly_do or "").strip()
	if len(ly_do) < 5:
		frappe.throw(
			"Phải ghi rõ lý do từ chối, ít nhất 5 ký tự. Câu này sẽ nằm lại trong hồ sơ và là thứ duy nhất giải thích được vì sao khách không nhận được tiền, nên anh chị viết đủ ý."
		)
	if not frappe.db.exists(DT, ho_so):
		frappe.throw("Không tìm thấy phiếu hoàn tiền %s. Anh chị vui lòng mở lại danh sách." % ho_so)
	d = frappe.get_doc(DT, ho_so)
	if d.trang_thai == "Da huy":
		frappe.throw(
			"Phiếu này đã bị từ chối trước đó rồi%s. Không cần bấm lại."
			% ((" (lý do: %s)" % d.get("ly_do_tu_choi")) if d.get("ly_do_tu_choi") else "")
		)
	if cint(d.da_doi_soat) or d.phieu_chi:
		frappe.throw(
			"Tiền của phiếu này đã ra khỏi tài khoản công ty rồi, không từ "
			"chối được nữa. Muốn thu lại thì lập phiếu thu riêng và ghi rõ "
			"lý do, đừng sửa phiếu hoàn tiền cũ."
		)
	frappe.db.set_value(
		DT,
		ho_so,
		{
			"trang_thai": "Da huy",
			"ly_do_tu_choi": ly_do,
			"nguoi_tu_choi": frappe.session.user,
			"ngay_tu_choi": now_datetime(),
		},
	)
	# Ghi them mot dong vao so nhat ky cua chinh ho so, de nguoi doc sau
	# nay thay ca hai: truong da doi va mot dong ke chuyen.
	try:
		frappe.get_doc(DT, ho_so).add_comment(
			"Comment",
			"Từ chối hoàn tiền. Lý do: %s" % ly_do,
		)
	except Exception:
		frappe.log_error(frappe.get_traceback(), "hoan_tien: ghi vet tu choi")
	frappe.db.commit()
	lo = _lo_cua(ho_so)
	return {
		"ok": 1,
		"ho_so": ho_so,
		"lo_chi": lo,
		"ghi_chu": "Đã từ chối phiếu %s. Phiếu chuyển sang Đã huỷ và không "
		"còn được máy tự đối soát nữa.%s" % (ho_so, (" Phiếu đang nằm trong lô %s: mở lô bỏ phiếu này ra. "
			"Tệp lô đã tải lên MB thì huỷ lệnh này trên MB trước khi duyệt OTP." % lo) if lo else ""),
	}


# ------------------------------------------------- ket thuc phieu hoan tien
#
# Anh Viet 19/08/2026: *"Thiet ke nut de dinh kem uy nhiem chi cho phieu
# hoan tien sau khi da doi soat -> chi Dung vao dinh kem file cho sales lay
# de gui khach -> hoan thanh -> may tu ghi so. Hien chua co luong ket thuc
# cho cai phieu nay."*
#
# Truoc hom nay phieu hoan tien di den "Da doi soat" roi dung lai o do mai
# mai. Muon ghi so, ke toan phai roi man /bep, vao Desk, tim dung Payment
# Entry giua hang tram phieu, dinh tep vao do roi bam Submit. Khong ai lam
# duoc viec do neu khong thuoc duong di, nen tren thuc te chung tu nam nhap
# vo thoi han.
#
# Ba ham duoi day dung lai doan duong ay ngay tren man hoan tien.


def _pe_cua(ho_so):
	"""Payment Entry cua ho so, kem docstatus. Nem loi neu thieu.

	Tach rieng vi ca ba ham ket thuc deu can dung mot phep kiem, va thong
	bao loi phai chi duong ra chu khong chi bao hong (QT-24).
	"""
	d = frappe.get_doc(DT, ho_so)
	if d.trang_thai == "Da huy":
		frappe.throw(
			"Phiếu %s đã huỷ hoặc bị từ chối nên không kết thúc được. Nếu tiền "
			"đã lỡ chuyển đi thì lập phiếu thu lại, đừng mở lại phiếu này." % ho_so
		)
	# Hỏi PHIẾU CHI trước, đối soát sau. Thứ tự này có lý do.
	#
	# Luồng hoàn tiền thường sinh phiếu chi TẠI bước đối soát, nên chưa đối
	# soát thì đúng là chưa có gì để đính. Nhưng luồng huỷ đơn Pancake sinh
	# sẵn hai phiếu nháp ngay lúc lập hồ sơ, trước khi tiền ra. Hỏi đối soát
	# trước thì kế toán cầm uỷ nhiệm chi thật trong tay vẫn bị chặn, mà chặn
	# xong cũng không ai gỡ được vì phiếu chi thì đã có sẵn rồi.
	#
	# Nên phép kiểm thật là "có phiếu chi hay không". Đối soát chỉ còn là câu
	# giải thích cho trường hợp chưa có.
	if not d.phieu_chi:
		if not cint(d.da_doi_soat):
			frappe.throw(
				"Phiếu %s chưa đối soát được với sao kê ngân hàng nên chưa có phiếu "
				"chi để đính uỷ nhiệm chi. Vào thẻ Giao dịch ngân hàng bấm Đối soát, "
				"hoặc gắn tay giao dịch tiền ra, rồi quay lại đây." % ho_so
			)
		frappe.throw(
			'Phiếu %s đã đối soát nhưng máy chưa sinh được phiếu chi. Xem dòng "Lỗi khi sinh chứng từ" ngay trên màn này để biết vướng ở đâu, báo bộ phận kỹ thuật rồi hãy đính uỷ nhiệm chi.' % ho_so
		)
	if not frappe.db.exists(PE, d.phieu_chi):
		frappe.throw(
			"Phiếu chi %s ghi trên hồ sơ nhưng không còn trên hệ thống. Dừng lại ở đây và báo bộ phận kỹ thuật, đừng lập phiếu chi mới đè lên." % d.phieu_chi
		)
	return d, cint(frappe.db.get_value(PE, d.phieu_chi, "docstatus"))


def _dem_unc(ma_pe):
	"""So tep dang dinh tren mot Payment Entry. Dem THAT o may chu.

	QT-19: khong tin co unc_da_dinh nao tren man, cung khong tin truong
	ngay_dinh_unc. Tep co the bi go tren Desk sau khi da ghi vet, va luc do
	con so duy nhat dung la con so dem ngay luc hoi.
	"""
	try:
		return cint(
			frappe.db.count("File", {"attached_to_doctype": PE, "attached_to_name": ma_pe})
		)
	except Exception:
		return 0


DUOI_ANH = (".jpg", ".jpeg", ".png", ".gif", ".webp", ".bmp", ".heic")


def _la_anh(ten):
	t = str(ten or "").lower()
	return any(t.endswith(d) for d in DUOI_ANH)


def _ds_unc(ma_pe):
	"""Danh sach tep UNC de Sales xem va tai ve gui khach.

	Tra kem ma File (tep) va co la_anh: tu 20/08/2026 man hinh ve anh UNC
	thanh hinh nho thay vi mot dong ten tep IMG_xxx.jpg (anh Viet: "Dung
	the hinh anh de render anh duoi dang Thumbnail nho, click vao thi
	phong to"). Anh di qua duong tai_unc chu khong qua /private/files, vi
	tep dinh vao Payment Entry ma Sales khong co quyen doc doctype do.
	"""
	if not ma_pe:
		return []
	try:
		return [
			{
				"url": f["file_url"], "ten": ths.ten_hien(f),
				"luc": str(f["creation"]), "tep": f["name"],
				"la_anh": 1 if _la_anh(f["file_name"] or f["file_url"]) else 0,
				"co": cint(f["file_size"]),
			}
			for f in frappe.get_all(
				"File",
				filters={"attached_to_doctype": PE, "attached_to_name": ma_pe},
				fields=["name", "file_url", "file_name", "creation", "file_size"] + ths.cot(),
				order_by="creation asc",
				limit_page_length=0,
			)
		]
	except Exception:
		return []


@frappe.whitelist()
def tai_unc(ho_so=None, tep=None, co="lon"):
	"""Ruot mot tep UNC, tra ve base64 de man hinh ve hinh va tai ve.

	Vi sao khong dua thang duong /private/files: tep UNC dinh vao PAYMENT
	ENTRY, ma Sales khong co quyen doc Payment Entry nen Frappe tra 403.
	Duong nay kiem quyen theo PHIEU HOAN TIEN - ai xem duoc phieu thi xem
	duoc UNC cua phieu do - roi tu doc tep ho.

	Chong doc chui (IDOR): tep phai dang dinh vao dung phieu chi cua ho so
	nay. Dua ma File cua phieu khac la bi tu choi, du ma do co that.

	co="nho" tra ve hinh thu nho ~360px cho luoi anh; "lon" tra nguyen
	ruot tep de phong to va tai ve.
	"""
	from vagabond.ban_hang import _kiem_quyen_ban

	_kiem_cua_doc_chung()
	_kiem_quyen_ban()
	if not ho_so or not frappe.db.exists(DT, ho_so):
		frappe.throw("Không tìm thấy phiếu hoàn tiền %s. Vui lòng tải lại danh sách." % ho_so)
	ma_pe = frappe.db.get_value(DT, ho_so, "phieu_chi")
	if not ma_pe:
		frappe.throw("Phiếu này chưa có phiếu chi nên chưa có uỷ nhiệm chi nào.")
	f = frappe.db.get_value(
		"File", {"name": tep, "attached_to_doctype": PE, "attached_to_name": ma_pe},
		["name", "file_name", "file_url"], as_dict=True,
	)
	if not f:
		frappe.throw(
			"Tệp này không nằm trên phiếu chi của phiếu hoàn tiền %s. Vui lòng tải lại trang rồi bấm lại." % ho_so
		)
	return ruot_tep_b64(f, co)


def ruot_tep_b64(f, co="lon", ten_lui="uy-nhiem-chi"):
	"""Doc mot ban ghi File ra base64. Dung chung cho moi duong tai tep.

	`f` la dict co name, file_name, file_url - nguoi goi da tu kiem quyen VA
	kiem tep dung dinh vao dung chung tu roi. Ham nay khong kiem quyen gi
	them; dat ten khong gach dau de cho khac goi duoc, nhung TUYET DOI
	khong whitelist no: whitelist la mo cua doc moi tep trong he.
	"""
	doc_tep = frappe.get_doc("File", f["name"] if isinstance(f, dict) else f.name)
	ten_f = (f.get("file_name") if isinstance(f, dict) else f.file_name) or ""
	url_f = (f.get("file_url") if isinstance(f, dict) else f.file_url) or ""
	try:
		ruot = doc_tep.get_content()
	except Exception:
		frappe.log_error(frappe.get_traceback(), "hoan_tien: doc ruot tep")
		frappe.throw(
			"Tệp %s có trong sổ nhưng máy đọc không ra nội dung. Có thể tệp đã "
			"bị gỡ trên Desk; nhờ Kế toán đính lại giúp." % (ten_f or ten_lui)
		)
	if isinstance(ruot, str):
		ruot = ruot.encode("utf-8")

	mime = "application/octet-stream"
	ten_thap = str(ten_f or url_f).lower()
	if _la_anh(ten_thap):
		mime = "image/" + ("jpeg" if ten_thap.endswith((".jpg", ".jpeg")) else ten_thap.rsplit(".", 1)[-1])
	elif ten_thap.endswith(".pdf"):
		mime = "application/pdf"

	if (co or "") == "nho" and _la_anh(ten_thap):
		# Hinh thu nho cho luoi anh: giu payload nhe de mo phieu khong cho
		# ca chuc MB anh chup man hinh e-banking.
		try:
			from io import BytesIO

			from PIL import Image

			im = Image.open(BytesIO(ruot))
			im.thumbnail((360, 360))
			if im.mode not in ("RGB", "L"):
				im = im.convert("RGB")
			ra = BytesIO()
			im.save(ra, format="JPEG", quality=80)
			ruot = ra.getvalue()
			mime = "image/jpeg"
		except Exception:
			# Khong nen duoc thi tra nguyen ban, cham hon nhung van xem duoc.
			pass

	return {
		"ok": 1, "ten": ten_f or ten_lui,
		"mime": mime, "b64": base64.b64encode(ruot).decode("ascii"),
	}


@frappe.whitelist()
def dinh_unc(ho_so=None, ten=None, noi_dung=None):
	"""Chi Dung dinh uy nhiem chi vao phieu chi cua mot ho so hoan tien.

	KHONG ghi so o buoc nay. Dinh xong thi Sales tai tep ve gui khach, roi
	ke toan moi bam Hoan thanh. Xem ghi chu o dau muc nay ve vi sao hai
	nhip.

	Tep dinh vao PAYMENT ENTRY chu khong vao ho so, vi hook
	chan_thieu_uy_nhiem_chi dem tep tren Payment Entry, va vi ho so con
	dang giu anh bang chung cua Sales.
	"""
	from vagabond.ban_hang import _kiem_quyen_ban

	_kiem_quyen_ban()
	if not _duoc_tu_choi():
		frappe.throw(
			"Chỉ kế toán hoặc giám đốc mới đính uỷ nhiệm chi được. Nhờ Kế toán "
			"đính giúp rồi tải về gửi khách."
		)
	if not frappe.db.exists(DT, ho_so):
		frappe.throw("Không tìm thấy phiếu hoàn tiền %s. Vui lòng tải lại danh sách." % ho_so)

	d, ds_pe = _pe_cua(ho_so)
	if ds_pe >= 2:
		frappe.throw(
			"Phiếu chi %s đã bị huỷ nên đính thêm giấy tờ vào đó không còn ý nghĩa. Báo bộ phận kỹ thuật để dựng lại chứng từ." % d.phieu_chi
		)

	ten = (ten or "").strip() or "uy-nhiem-chi.pdf"
	noi = (noi_dung or "").strip()
	if not noi:
		frappe.throw(
			"Chưa chọn tệp uỷ nhiệm chi. Vui lòng tải UNC từ e-banking về máy rồi bấm Chọn tệp lại."
		)
	if "," in noi and noi[:5].lower() == "data:":
		noi = noi.split(",", 1)[1]

	# Kiem kich thuoc THAT sau khi giai ma, khong tin do dai chuoi tren man.
	try:
		so_byte = len(base64.b64decode(noi))
	except Exception:
		frappe.throw(
			"Tệp gửi lên bị hỏng giữa đường nên máy không đọc được. Vui lòng chọn lại tệp và thử lần nữa."
		)
	if so_byte <= 0:
		frappe.throw("Tệp uỷ nhiệm chi rỗng. Vui lòng kiểm lại tệp tải từ e-banking.")
	if so_byte > 12 * 1024 * 1024:
		frappe.throw(
			"Tệp uỷ nhiệm chi nặng %s MB, quá 12 MB nên máy không nhận. Vui lòng xuất lại bản PDF hoặc chụp nhỏ hơn."
			% ("{:.1f}".format(so_byte / 1024.0 / 1024.0))
		)

	f = frappe.get_doc({
		"doctype": "File",
		"file_name": ten,
		"attached_to_doctype": PE,
		"attached_to_name": d.phieu_chi,
		"content": noi,
		"decode": True,
		"is_private": 1,
		ths.O_LOAI: "uy-nhiem-chi",
	})
	f.flags.ignore_permissions = True
	f.insert(ignore_permissions=True)

	frappe.db.set_value(DT, ho_so, {
		"nguoi_dinh_unc": frappe.session.user,
		"ngay_dinh_unc": now_datetime(),
	})
	try:
		frappe.get_doc(DT, ho_so).add_comment(
			"Comment", "Đính uỷ nhiệm chi %s vào phiếu chi %s." % (ten, d.phieu_chi)
		)
	except Exception:
		frappe.log_error(frappe.get_traceback(), "hoan_tien: ghi vet dinh UNC")
	frappe.db.commit()
	return {
		"ok": 1,
		"ho_so": ho_so,
		"phieu_chi": d.phieu_chi,
		"unc": _ds_unc(d.phieu_chi),
		"ghi_chu": "Đã đính %s vào phiếu chi %s. Sales tải tệp này gửi khách, "
		"xong thì bấm Hoàn thành để máy ghi sổ." % (ten, d.phieu_chi),
	}



@frappe.whitelist()
def go_unc(ho_so=None, tep=None):
	"""Go mot uy nhiem chi dinh nham khoi phieu chi. KHONG xoa tep.

	Anh Viet 24/08/2026 yeu cau moi hinh thu nho phai co nut X. Truoc do
	man nay khong go duoc gi: dinh nham mot to la nam do vinh vien, va
	Sales van tai dung to nham do gui khach.

	Hai rang buoc, ca hai deu bat o day chu khong tin man hinh:
	  - Chi ke toan hoac giam doc, dung nguoi da dinh vao.
	  - Chi go duoc khi phieu CHUA ket thuc. Phieu da ghi so roi thi to UNC
	    la chung tu cua mot but toan da nam trong so, go ra la lam thung ho
	    so giai trinh thue (QT-20: khong xoa chung tu, va khong dung vao
	    du lieu qua khu).
	"""
	from vagabond.ban_hang import _kiem_quyen_ban

	_kiem_quyen_ban()
	if not _duoc_tu_choi():
		frappe.throw(
			"Chỉ kế toán hoặc giám đốc mới gỡ được uỷ nhiệm chi. Nhờ Kế toán gỡ giúp."
		)
	if not frappe.db.exists(DT, ho_so):
		frappe.throw("Không tìm thấy phiếu hoàn tiền %s. Vui lòng tải lại danh sách." % ho_so)

	d, _ds_pe = _pe_cua(ho_so)
	if (d.trang_thai or "") == "Hoan thanh":
		frappe.throw(
			"Phiếu %s đã kết thúc và phiếu chi đã ghi sổ, nên không gỡ uỷ nhiệm chi "
			"ra được nữa. Tờ này là chứng từ của bút toán đã nằm trong sổ. Đính nhầm "
			"thì đính thêm tờ đúng vào, và báo bộ phận kỹ thuật." % ho_so
		)

	f = frappe.db.get_value(
		"File",
		{"name": tep, "attached_to_doctype": PE, "attached_to_name": d.phieu_chi},
		["name", "file_name"],
		as_dict=True,
	)
	if not f:
		frappe.throw(
			"Tệp này không nằm trên phiếu chi của phiếu hoàn tiền %s. Vui lòng tải lại trang rồi bấm lại." % ho_so
		)
	frappe.db.set_value("File", f.name, {
		"attached_to_doctype": None, "attached_to_name": None,
	}, update_modified=False)
	ths.bo_ten(f.name)
	try:
		frappe.get_doc(DT, ho_so).add_comment(
			"Comment", "Gỡ uỷ nhiệm chi %s khỏi phiếu chi %s." % (f.file_name or f.name, d.phieu_chi)
		)
	except Exception:
		frappe.log_error(frappe.get_traceback(), "hoan_tien: ghi vet go UNC")
	frappe.db.commit()
	return {"ok": 1, "ho_so": ho_so, "unc": _ds_unc(d.phieu_chi)}


# Anh bang chung la can cu ke toan dung de QUYET CHI. Con o buoc cho chi thi
# go duoc; da chi roi thi tien da ra that va tam anh la can cu cua lan chi
# do, go ra la rut mat can cu cua mot viec da xay ra (QT-20, va luat khong
# dung vao du lieu qua khu anh Viet chot 13/08/2026).
TT_GO_DUOC_ANH = ("Cho chi",)


@frappe.whitelist()
def go_anh_bang_chung(ho_so=None, tep=None):
	"""Go mot anh bang chung dinh nham khoi phieu hoan tien. KHONG xoa tep.

	Anh Viet 24/08/2026 yeu cau moi hinh thu nho phai co nut X. Truoc do
	man nay chi dinh vao duoc chu khong go ra: Sales chup nham mot tam la
	no nam do va di theo ca ho so len ban ke toan.
	"""
	from vagabond.ban_hang import _kiem_quyen_ban

	_kiem_quyen_ban()
	if not frappe.db.exists(DT, ho_so):
		frappe.throw("Không tìm thấy phiếu hoàn tiền %s. Vui lòng tải lại danh sách." % ho_so)

	tt = frappe.db.get_value(DT, ho_so, "trang_thai") or ""
	if tt not in TT_GO_DUOC_ANH:
		frappe.throw(
			"Phiếu %s đang ở \"%s\" nên không gỡ ảnh bằng chứng ra được nữa. Tấm này "
			"là căn cứ kế toán đã dùng để quyết chi. Đính nhầm thì đính thêm tấm đúng "
			"vào, và ghi rõ trong ô diễn giải." % (ho_so, tt)
		)

	f = frappe.db.get_value(
		"File",
		{"name": tep, "attached_to_doctype": DT, "attached_to_name": ho_so},
		["name", "file_name"],
		as_dict=True,
	)
	if not f:
		frappe.throw(
			"Tệp này không nằm trên phiếu hoàn tiền %s. Vui lòng tải lại trang rồi bấm lại." % ho_so
		)
	frappe.db.set_value("File", f.name, {
		"attached_to_doctype": None, "attached_to_name": None,
	}, update_modified=False)
	try:
		frappe.get_doc(DT, ho_so).add_comment(
			"Comment", "Gỡ ảnh bằng chứng %s khỏi phiếu." % (f.file_name or f.name)
		)
	except Exception:
		frappe.log_error(frappe.get_traceback(), "hoan_tien: ghi vet go anh bang chung")
	frappe.db.commit()
	return {"ok": 1, "ho_so": ho_so}


@frappe.whitelist()
def hoan_thanh(ho_so=None):
	"""Ket thuc phieu: ghi so phieu chi va dong ho so.

	Day la cho DUY NHAT trong ca luong nay may tu bam Submit ho nguoi. Nen
	no chi chay khi ba dieu deu that o may chu: da doi soat, co phieu chi,
	va tren phieu chi co it nhat mot tep dinh kem. Ba dieu do deu doc lai
	tu co so du lieu chu khong nhan tu man hinh (QT-19).

	Lap lai duoc: phieu chi da ghi so roi thi khong ghi lan hai, chi dong
	ho so lai. Ke toan bam nham hai lan khong sinh ra hai but toan.
	"""
	from vagabond.ban_hang import _kiem_quyen_ban

	_kiem_quyen_ban()
	if not _duoc_tu_choi():
		frappe.throw("Chỉ kế toán hoặc giám đốc mới kết thúc phiếu hoàn tiền được.")
	if not frappe.db.exists(DT, ho_so):
		frappe.throw("Không tìm thấy phiếu hoàn tiền %s. Vui lòng tải lại danh sách." % ho_so)

	d, ds_pe = _pe_cua(ho_so)
	if ds_pe >= 2:
		frappe.throw(
			"Phiếu chi %s đã bị huỷ nên không ghi sổ được. Báo bộ phận kỹ thuật để dựng lại chứng từ trước khi kết thúc phiếu." % d.phieu_chi
		)

	if not _dem_unc(d.phieu_chi):
		frappe.throw(
			"Phiếu chi %s chưa có uỷ nhiệm chi nào đính kèm nên chưa ghi sổ "
			"được. Dòng sao kê SePay không thay được UNC khi giải trình với cơ "
			"quan thuế. Bấm Đính uỷ nhiệm chi ở ngay trên rồi quay lại."
			% d.phieu_chi
		)

	da_ghi_san = ds_pe == 1
	if not da_ghi_san:
		pe = frappe.get_doc(PE, d.phieu_chi)
		pe.flags.ignore_permissions = True
		# Hook chan_thieu_uy_nhiem_chi van chay o day va van la hang rao
		# that: co tinh KHONG tat no di, vi day dung la truong hop no sinh
		# ra de canh.
		pe.submit()

	frappe.db.set_value(DT, ho_so, {
		"trang_thai": "Hoan thanh",
		"nguoi_hoan_thanh": frappe.session.user,
		"ngay_hoan_thanh": now_datetime(),
	})
	_bao_sales_da_hoan(ho_so)
	try:
		frappe.get_doc(DT, ho_so).add_comment(
			"Comment",
			"Kết thúc phiếu hoàn tiền. Phiếu chi %s %s."
			% (d.phieu_chi, "đã ghi sổ từ trước" if da_ghi_san else "vừa được ghi sổ"),
		)
	except Exception:
		frappe.log_error(frappe.get_traceback(), "hoan_tien: ghi vet hoan thanh")
	frappe.db.commit()
	return {
		"ok": 1,
		"ho_so": ho_so,
		"phieu_chi": d.phieu_chi,
		"da_ghi_san": 1 if da_ghi_san else 0,
		"ghi_chu": (
			"Phiếu chi %s đã ghi sổ từ trước, hệ thống chỉ đóng hồ sơ lại." % d.phieu_chi
			if da_ghi_san
			else "Đã ghi sổ phiếu chi %s và đóng phiếu hoàn tiền %s."
			% (d.phieu_chi, ho_so)
		),
	}


# ---------------------------------------- hoá đơn điện tử của đơn gốc
#
# Anh Việt 20/08/2026: *"Hiển thị mã hóa đơn VAT: Truy xuất và hiển thị mã
# hóa đơn điện tử (M-Invoice) đã xuất cho đơn hàng gốc đó. Nút Liên kết trực
# tiếp: bấm vào sẽ mở thẳng tới chứng từ đó trên hệ thống M-invoice."*
#
# Khối này CHỈ ĐỌC và CHỈ mở liên kết. Tuyệt đối không phát hành, không ký,
# không huỷ, không sửa một tờ hoá đơn nào.
#
# Anh Việt dặn 13/08/2026 sau lần phải đi xoá tay hoá đơn bên m-invoice:
# *"những vấn đề liên quan đến hoá đơn điện tử gửi sang cơ quan thuế, rất
# nhạy cảm, khó sửa chữa"*. Nên ở đây chỉ có đường đọc, không có đường ghi.


def _mau_lien_ket_hddt():
	"""Mẫu đường dẫn tới một tờ hoá đơn bên M-Invoice.

	ĐỂ TRONG CÀI ĐẶT chứ không viết cứng, vì em KHÔNG biết chắc đường dẫn
	sâu của M-Invoice. Tra tài liệu của họ thì trang hướng dẫn lỗi máy chủ,
	còn trang tra cứu là ứng dụng JavaScript nên không đọc được đường dẫn từ
	mã nguồn. Đoán một đường dẫn rồi in ra nút bấm là đưa cho chị Dung một
	cái nút dẫn tới trang lỗi.

	Nên: chị Dung mở một tờ hoá đơn bên M-Invoice, chép đường dẫn trên thanh
	địa chỉ, dán vào Cài đặt và thay phần mã tờ hoá đơn bằng {id}. Từ đó nút
	này dẫn đúng tới từng tờ.

	Ba chỗ thay được: {host} {id} {so} {sobaomat}
	"""
	try:
		return (cfg().get("minvoice_mau_lien_ket") or "").strip()
	except Exception:
		return ""


@frappe.whitelist()
def ghi_hddt_thay_the(ma_phieu, so, ky_hieu=None):
	"""Nối mã hoá đơn THAY THẾ vào phiếu hoàn tiền VÀ vào đơn hàng gốc.

	Anh Việt 20/08/2026: *"ví dụ hoá đơn đã thay thế rồi thì em viết luồng
	automation để nối mã hoá đơn đã thay thế đó vào đơn hàng trước đó và vào
	phiếu hoàn tiền luôn được không?"*

	Ranh giới, cố ý và không thương lượng
	-------------------------------------
	Hàm này CHỈ GHI LẠI một con số người thật đã đọc bên M-Invoice. Nó không
	phát hành, không huỷ, không thay thế, không gửi gì sang cơ quan thuế.
	Anh Việt dặn 13/08/2026 sau lần phải đi xoá tay hoá đơn bên M-Invoice:
	*"những vấn đề liên quan đến hoá đơn điện tử gửi sang cơ quan thuế, rất
	nhạy cảm, khó sửa chữa"*. Việc thay thế vẫn nằm trong tay chị Dung.

	Automation ở đây là chỗ NỐI: ghi một lần trên phiếu hoàn tiền thì đơn
	hàng gốc, phiếu hoàn tiền và nhật ký đều có, thay vì chị Dung phải nhớ
	mở ba nơi. Đó đúng là phần máy làm được mà không đụng tới hoá đơn thật.
	"""
	# Import tai cho nhu cac ham khac trong tep: v295 quen dong nay o ba ham
	# nay, bam nut la NameError (bat duoc 03/09/2026 khi ra lai email).
	from vagabond.ban_hang import _kiem_quyen_ban

	_kiem_quyen_ban()
	so = (str(so or "")).strip()
	if not so:
		frappe.throw(
			"Chưa nhập số hoá đơn thay thế. Mở tờ hoá đơn mới bên M-Invoice, "
			"chép số hoá đơn rồi dán vào ô này."
		)
	if len(so) > 30:
		frappe.throw("Số hoá đơn dài bất thường (%d ký tự). Kiểm lại xem có dán nhầm cả dòng không." % len(so))
	kh = (str(ky_hieu or "")).strip()

	d = frappe.get_doc(DT, ma_phieu)
	if not d.hoa_don or not frappe.db.exists(SI, d.hoa_don):
		frappe.throw(
			"Phiếu này chưa gắn đơn hàng gốc nên không có tờ hoá đơn nào để "
			"thay thế. Gắn đơn hàng cho phiếu trước đã."
		)
	cu_so = (frappe.db.get_value(SI, d.hoa_don, "custom_hddt_so") or "").strip()
	if cu_so and so == cu_so:
		frappe.throw(
			"Số vừa nhập trùng đúng số hoá đơn cũ (%s). Tờ thay thế phải mang "
			"số khác. Kiểm lại bên M-Invoice xem đã chép đúng tờ mới chưa." % cu_so
		)

	luc = now_datetime()
	frappe.db.set_value(DT, d.name, {
		"so_hddt_thay_the": so,
		"ky_hieu_hddt_thay_the": kh,
		"nguoi_ghi_thay_the": frappe.session.user,
		"ngay_ghi_thay_the": luc,
	}, update_modified=False)
	# Đơn hàng gốc: ghi cả mã phiếu đã ghi nhận, để từ đơn hàng lần ngược ra
	# được phiếu hoàn tiền chứ không phải đi tìm.
	frappe.db.set_value(SI, d.hoa_don, {
		"custom_hddt_thay_the": ("%s %s" % (kh, so)).strip(),
		"custom_hddt_thay_the_luc": luc,
		"custom_hddt_thay_the_phieu": d.name,
	}, update_modified=False)
	# Dấu vết trên chính đơn hàng. QT-20: không xoá gì, và mọi lần ghi đè
	# đều còn lại một dòng để đối chiếu.
	try:
		frappe.get_doc({
			"doctype": "Comment", "comment_type": "Info",
			"reference_doctype": SI, "reference_name": d.hoa_don,
			"content": (
				"Ghi nhận hoá đơn thay thế %s (ký hiệu %s) cho tờ cũ %s, "
				"từ phiếu hoàn tiền %s."
				% (so, kh or "chưa ghi", cu_so or "chưa ghi", d.name)
			),
		}).insert(ignore_permissions=True)
	except Exception:
		frappe.log_error(frappe.get_traceback(), "hoan_tien: ghi vet hoa don thay the")
	frappe.db.commit()
	return {
		"ok": 1,
		"so": so,
		"ky_hieu": kh,
		"so_cu": cu_so,
		"don": d.hoa_don,
		"loi_nhan": "Đã nối %s vào đơn %s và vào phiếu %s." % (so, d.hoa_don, d.name),
		"hddt": _hddt_cua_don(d.hoa_don),
	}


@frappe.whitelist()
def go_hddt_thay_the(ma_phieu, ly_do):
	"""Gỡ mã hoá đơn thay thế đã ghi nhầm. Bắt buộc ghi lý do.

	Không xoá lặng lẽ: ô trống lại nhưng nhật ký vẫn giữ cả số cũ lẫn lý do
	gỡ, đúng QT-20.
	"""
	# Import tai cho nhu cac ham khac trong tep: v295 quen dong nay o ba ham
	# nay, bam nut la NameError (bat duoc 03/09/2026 khi ra lai email).
	from vagabond.ban_hang import _kiem_quyen_ban

	_kiem_quyen_ban()
	ly_do = (str(ly_do or "")).strip()
	if not ly_do:
		frappe.throw("Phải ghi lý do gỡ thì người sau mới hiểu vì sao ô này trống lại.")
	d = frappe.get_doc(DT, ma_phieu)
	cu = (d.get("so_hddt_thay_the") or "").strip()
	if not cu:
		frappe.throw("Phiếu này chưa ghi hoá đơn thay thế nào, không có gì để gỡ.")
	frappe.db.set_value(DT, d.name, {
		"so_hddt_thay_the": "", "ky_hieu_hddt_thay_the": "",
	}, update_modified=False)
	if d.hoa_don and frappe.db.exists(SI, d.hoa_don):
		frappe.db.set_value(SI, d.hoa_don, {
			"custom_hddt_thay_the": "", "custom_hddt_thay_the_phieu": "",
		}, update_modified=False)
		try:
			frappe.get_doc({
				"doctype": "Comment", "comment_type": "Info",
				"reference_doctype": SI, "reference_name": d.hoa_don,
				"content": "Gỡ hoá đơn thay thế %s (phiếu %s). Lý do: %s" % (cu, d.name, ly_do),
			}).insert(ignore_permissions=True)
		except Exception:
			frappe.log_error(frappe.get_traceback(), "hoan_tien: ghi vet go hoa don thay the")
	frappe.db.commit()
	return {"ok": 1, "loi_nhan": "Đã gỡ %s. Nhật ký trên đơn hàng vẫn giữ lại vết." % cu}


@frappe.whitelist()
def can_ghi_thay_the(so_ngay=90):
	"""Phiếu hoàn tiền có hoá đơn gốc mà CHƯA ghi tờ thay thế.

	Danh sách nhắc việc cho chị Dung: thay thế xong bên M-Invoice rồi thì
	còn một bước nối mã về đây, và bước đó rất dễ quên vì nó nằm ở phần mềm
	khác.
	"""
	# Import tai cho nhu cac ham khac trong tep: v295 quen dong nay o ba ham
	# nay, bam nut la NameError (bat duoc 03/09/2026 khi ra lai email).
	from vagabond.ban_hang import _kiem_quyen_ban

	_kiem_quyen_ban()
	tu = add_days(nowdate(), -int(so_ngay or 90))
	ra = []
	for d in frappe.get_all(
		DT,
		filters={"creation": [">=", tu]},
		fields=["name", "hoa_don", "so_hddt", "so_hddt_thay_the", "trang_thai", "creation"],
		order_by="creation desc",
		limit_page_length=200,
	):
		if (d.get("so_hddt_thay_the") or "").strip():
			continue
		if not (d.get("so_hddt") or "").strip():
			continue
		ra.append({
			"phieu": d["name"], "don": d.get("hoa_don") or "",
			"so_hddt": (d.get("so_hddt") or "").strip(),
			"trang_thai": d.get("trang_thai") or "",
			"ngay": str(d.get("creation") or "")[:10],
		})
	return {
		"dong": ra,
		"tong": len(ra),
		"ghi_chu": (
			"" if ra else
			"Không còn phiếu nào chờ nối mã hoá đơn thay thế trong %d ngày gần đây." % int(so_ngay or 90)
		),
	}


def _hddt_cua_don(ma_don, chi_doc=False):
	"""Thông tin hoá đơn điện tử của một đơn, để màn hình hiện và mở liên kết."""
	if not ma_don:
		return None
	if chi_doc:
		d = frappe.db.get_value(SI, ma_don, ["custom_hddt_ky_hieu", "custom_hddt_so", "custom_hddt_trang_thai"], as_dict=True) or {}
		return {"ky_hieu": d.get("custom_hddt_ky_hieu") or "", "so": d.get("custom_hddt_so") or "", "trang_thai": d.get("custom_hddt_trang_thai") or ""}
	try:
		d = frappe.db.get_value(
			SI, ma_don,
			["custom_hddt_ky_hieu", "custom_hddt_so", "custom_hddt_trang_thai",
			 "custom_hddt_id", "custom_hddt_sobaomat",
			 "custom_hddt_thay_the", "custom_hddt_thay_the_luc"],
			as_dict=True,
		) or {}
	except Exception:
		# Trường có thể chưa có trên site cũ. Thiếu hoá đơn điện tử không
		# được phép làm hỏng cả màn phiếu hoàn tiền.
		frappe.log_error(frappe.get_traceback(), "hoan_tien: doc hoa don dien tu loi")
		return None

	so = str(d.get("custom_hddt_so") or "").strip()
	kh = (d.get("custom_hddt_ky_hieu") or "").strip()
	if not (so or kh):
		return None

	host = ""
	try:
		host = (cfg().get("minvoice_host") or "").strip().rstrip("/")
		if host and not host.startswith("http"):
			host = "https://" + host
	except Exception:
		host = ""

	lien_ket = ""
	mau = _mau_lien_ket_hddt()
	if mau and host:
		lien_ket = (
			mau.replace("{host}", host)
			.replace("{id}", str(d.get("custom_hddt_id") or ""))
			.replace("{so}", so)
			.replace("{sobaomat}", str(d.get("custom_hddt_sobaomat") or ""))
		)
	return {
		"ky_hieu": kh,
		"so": so,
		"ma": ("%s %s" % (kh, so)).strip(),
		"trang_thai": (d.get("custom_hddt_trang_thai") or "").strip(),
		"id": str(d.get("custom_hddt_id") or ""),
		"so_bao_mat": str(d.get("custom_hddt_sobaomat") or ""),
		"host": host,
		"lien_ket": lien_ket,
		# Chưa khai mẫu đường dẫn thì màn hình mở trang chủ M-Invoice và chép
		# sẵn mã tra cứu, vẫn dùng được ngay chứ không đứng chờ.
		"da_khai_mau": 1 if lien_ket else 0,
		# Tờ đã thay thế tờ này, nếu có ai ghi nhận. Đọc từ ĐƠN HÀNG chứ
		# không từ phiếu hoàn tiền: một đơn có thể có nhiều phiếu, nhưng chỉ
		# có một tờ hoá đơn đang có hiệu lực.
		"thay_the": (d.get("custom_hddt_thay_the") or "").strip(),
		"thay_the_luc": str(d.get("custom_hddt_thay_the_luc") or ""),
	}


def _kiem_cua_doc_chung():
	from vagabond.quyen_vao import duoc_vao
	if all(duoc_vao(o) is False for o in ("HT", "PHHUY", "HDBAN", "DS")):
		frappe.throw("Bạn chưa được vào mục này.", frappe.PermissionError)


def _cong_ty_doc():
	from vagabond.ban_hang import QUYEN_BAN_VA_KE_TOAN
	if set(frappe.get_roles()) & QUYEN_BAN_VA_KE_TOAN:
		return None
	from vagabond.ncc import _cong_ty_doc as cong_ty
	return cong_ty()


def _ma_doc_cong_ty(cong_ty, ho_so=None):
	"""Hồ sơ không có company: ít nhất một chứng từ neo, mọi liên kết cùng công ty.

	Phiếu thiếu căn cứ công ty hoặc nối lẫn công ty không được cấp thêm quyền đọc.
	"""
	return frappe.db.sql_list("""select h.name from `tabVagabond Hoan Tien` h
		left join `tabSales Invoice` i on i.name=h.hoa_don
		left join `tabSales Invoice` r on r.name=h.hoa_don_tra
		left join `tabPayment Entry` c on c.name=h.phieu_chi
		left join `tabPayment Entry` t on t.name=h.phieu_thu
		where (i.company=%(ct)s or c.company=%(ct)s or t.company=%(ct)s)
		and (ifnull(h.hoa_don,'')='' or i.company=%(ct)s)
		and (ifnull(h.hoa_don_tra,'')='' or r.company=%(ct)s)
		and (ifnull(h.phieu_chi,'')='' or c.company=%(ct)s)
		and (ifnull(h.phieu_thu,'')='' or t.company=%(ct)s)""" +
		(" and h.name=%(name)s" if ho_so is not None else ""), {"ct": cong_ty, "name": ho_so})


def _kiem_ho_so_doc(ho_so, cong_ty):
	if ho_so not in _ma_doc_cong_ty(cong_ty, ho_so):
		frappe.throw("Phiếu hoàn tiền không thuộc công ty đang xem.", frappe.PermissionError)


def _che_doc(d):
	for k in ("so_tk", "ten_tk", "ngan_hang", "noi_dung_ck", "ma_gd", "gd_vao", "tk_chi", "loi_sinh_ct", "vgb_bo_sao_ke"):
		if k in d:
			d[k] = ""
	for k in ("bo_sao_ke_duoc", "duoc_tu_choi", "con_tu_choi_duoc", "duoc_doi_chieu", "dinh_duoc_unc", "ket_thuc_duoc", "sinh_lai_duoc"):
		if k in d:
			d[k] = 0


# Ảnh khung chat hệ thống chép vào phiếu (soat_hoan_tien.dinh_chat, huy_don.bang_chung_chat), nhận ra bằng đầu tên tệp.
DAU_ANH_CHAT = "khung-chat-"


def _bo_anh_chat(ds, *cot):
	"""v1239: người chỉ xem (số tài khoản đã che) không nhận ảnh khung chat, vì khách hay nhắn đủ số tài khoản trong đó.
	Áp cho cả bản chép sang phiếu chi. Đường tải tệp chặn ở _tep_ht."""
	tep = sorted({f["tep"] for d in ds for k in cot for f in d.get(k) or []})
	if not tep:
		return
	chat = {f.name for f in frappe.get_all("File", filters={"name": ["in", tep]}, fields=["name", "file_name"], limit_page_length=0)
		if str(f.file_name or "").startswith(DAU_ANH_CHAT)}
	for d in ds:
		for k in cot:
			if d.get(k):
				d[k] = [f for f in d[k] if f["tep"] not in chat]


def _tep_doc(d, cot):
	from urllib.parse import urlencode
	for f in d.get(cot) or []:
		f["url"] = "/api/method/vagabond.hoan_tien.anh_ht?" + urlencode({"ho_so": d["name"], "tep": f["tep"]})


def _tep_ht(ho_so, tep):
	"""Kiểm phiếu trước đọc metadata; File phải gắn phiếu hoặc phiếu chi liên kết."""
	ct = _cong_ty_doc()
	if ct is not None:
		_kiem_ho_so_doc(ho_so, ct)
	elif not frappe.db.exists(DT, ho_so):
		frappe.throw("Không tìm thấy phiếu hoàn tiền.")
	ma_pc = frappe.db.get_value(DT, ho_so, "phieu_chi")
	for dt, ma in [(DT, ho_so)] + ([(PE, ma_pc)] if ma_pc else []):
		f = frappe.db.get_value("File", {"name": tep, "attached_to_doctype": dt, "attached_to_name": ma},
			["name", "file_name", "file_url"], as_dict=True)
		if f:
			if ct is not None and str(f.file_name or "").startswith(DAU_ANH_CHAT):
				frappe.throw("Ảnh khung chat chỉ Sales và Kế toán xem được.", frappe.PermissionError)
			return f
	frappe.throw("Tệp không thuộc phiếu hoàn tiền đang xem.", frappe.PermissionError)


@frappe.whitelist()
def tai_tep_ht(ho_so, tep, co="lon"):
	from vagabond.quyen_vao import kiem_doc_o
	from vagabond.ban_hang import _kiem_quyen_ban
	kiem_doc_o("HT", _kiem_quyen_ban)
	return ruot_tep_b64(_tep_ht(ho_so, tep), co, "chung-tu")


@frappe.whitelist()
def anh_ht(ho_so, tep):
	from vagabond.quyen_vao import kiem_doc_o
	from vagabond.ban_hang import _kiem_quyen_ban
	kiem_doc_o("HT", _kiem_quyen_ban)
	f = _tep_ht(ho_so, tep)
	doc = frappe.get_doc("File", f["name"])
	frappe.local.response.update(type="download", filename=f["file_name"], filecontent=doc.get_content(),
		# Chỉ ảnh mới mở thẳng; tệp khác (html, svg) chạy được mã nên buộc tải về.
		display_content_as="inline" if str(f["file_name"] or "").lower().endswith((".png", ".jpg", ".jpeg", ".webp", ".gif")) else "attachment")
