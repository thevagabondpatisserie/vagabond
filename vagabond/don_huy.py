"""Đơn Pancake ĐÃ HUỶ mà tiền khách vẫn còn nằm ở công ty.

Việc thật, anh Việt giao 21/08/2026 kèm ảnh ba đơn: 92252 (705.000 đ,
Ms.Như Duyên), 92245 (920.000 đ, Mr.Khoa Lê), 92156 (750.000 đ, Ms.Vi Aibi).

VÌ SAO PHẢI CÓ MÀN RIÊNG, KHÔNG DÙNG LẠI MÀN CŨ
-----------------------------------------------
Nút "Huỷ đơn và hoàn tiền" của v259 treo trên THẺ ĐƠN NHÁP, nên nó chỉ với
tới đúng một ca hẹp: đơn giao trong ngày, đã đồng bộ thành hoá đơn nháp, rồi
khách mới huỷ. Ba đơn anh Việt gửi không thuộc ca đó.

Lý do nằm ở hai tầng lọc của luồng đồng bộ, ghi trong
`claude/lo-hong-huy-don-khong-ve-he.md`:

- `ban_hang.TT_DOANH_SO = {3, 16}`: chỉ đơn đã nhận hoặc đã thu tiền mới
  thành Sales Invoice. Đơn huỷ mang trạng thái 6, không bao giờ lọt.
- Khung quét là NGÀY GIAO chứ không phải ngày đặt. Khách đặt hôm nay giao
  thứ Bảy rồi huỷ ngay chiều nay thì hôm nay đơn còn chưa vào khung quét.

Ghép lại: **những đơn này chưa bao giờ có hoá đơn trong ERPNext, và sẽ không
bao giờ có.** Không phải hoá đơn nháp, là không có gì cả. Nên phải đi tìm
chúng ở chính Pancake, và phải dò tiền bằng đường khác.

CÁCH DÒ TIỀN KHI KHÔNG CÓ HOÁ ĐƠN NÀO ĐỂ BÁM
--------------------------------------------
`ban_hang._sepay_theo_don` buộc một giao dịch vào đúng một đơn bằng cách đọc
`tabBank Transaction` và dò mạch `S<shop>O<id>T` mà Pancake sinh trong mã QR,
dò cả mã hiển thị kiểu WOO2749. Phép đó KHÔNG cần Sales Invoice nào, nên
dùng lại được nguyên vẹn ở đây.

BÚT TOÁN, CHỊ DUNG CHỐT 21/08/2026
----------------------------------
1. Mọi tiền vào lập phiếu thu ngay: Nợ 112 / Có 131, theo đơn.
2. Hoàn thì đủ HAI CHÂN. Máy sinh sẵn cả phiếu thu (lúc tiền vào) lẫn phiếu
   chi (lúc hoàn), cả hai ở dạng NHÁP.
3. Chứng từ gốc hai chiều đều lấy từ e-banking: giấy báo Có cho chiều vào,
   uỷ nhiệm chi cho chiều ra. SePay KHÔNG đủ. Khoản nhỏ dùng sao kê chính
   thức theo kỳ.
4. Theo dõi 131 theo SỐ ĐƠN ghi trong diễn giải, trên mã dùng chung
   "Khách lẻ Online". Số dư của mã bằng tổng đơn đã thu chưa giao chưa hoàn.

Điều 2 là lý do máy không được tự ghi sổ: phiếu nháp chờ kế toán đính chứng
từ e-banking rồi mới ghi. Đúng luật chị Dung chốt 16/08 và giữ nguyên từ đó.

BẢNG ĐỆM TỰ DỌN SAU 30 NGÀY
---------------------------
Anh Việt chốt: giữ 30 ngày rồi tự xoá. Chỗ này phải cẩn thận vì QT-20 cấm
xoá vĩnh viễn dữ liệu nghiệp vụ. Nên cái bị dọn CHỈ LÀ BẢN SAO đọc từ
Pancake của những đơn chưa phát sinh phiếu hoàn. Đơn đã sinh phiếu hoàn thì
giữ vĩnh viễn, vì lúc đó bản ghi là một mắt xích tra cứu. Và dù có dọn thì
nguồn sự thật vẫn nằm ở Pancake, đồng bộ lại là có ngay.
"""

import re
from datetime import datetime, timedelta

import frappe
from frappe.utils import add_days, flt, now_datetime

from vagabond import ten_ho_so as ths

from vagabond.bo_loc_luu import dieu_kien, khop_loc, tri_sach

# Trạng thái Pancake 6 là đã huỷ, 7 là đã xoá. Chỉ lấy 6: đơn bị XOÁ là đơn
# nhập nhầm, không có khách nào chuyển tiền cho nó.
TT_HUY = 6

DT = "Vagabond Don Huy"

# Số ngày giữ bản đệm của đơn CHƯA phát sinh phiếu hoàn.
NGAY_GIU = 30

CHO_HOAN = "Cho hoan"
DANG_HOAN = "Dang hoan"
DA_HOAN = "Da hoan"
KHONG_PHAI = "Khong phai hoan"
BO_QUA = "Bo qua"

NHAN_TT = {
	CHO_HOAN: "Chờ hoàn",
	DANG_HOAN: "Đang hoàn",
	DA_HOAN: "Đã hoàn",
	KHONG_PHAI: "Không phải hoàn",
	BO_QUA: "Bỏ qua",
}

# Trạng thái hồ sơ hoàn tiền nào thì coi là xong. Đọc từ hoan_tien để không
# đẻ ra danh sách thứ hai (bài học 21/08/2026: hop_qua tự chế danh sách vai
# riêng và bỏ sót Sales User, Loan Anh không tuỳ biến hộp được).
TT_XONG = ("Hoan thanh",)
TT_HUY_HO_SO = ("Da huy",)

# Lý do huỷ đơn. KHOÁ không dấu, NHÃN có dấu.
#
# Vì sao hai phần chứ không phải một: khoá đi vào diễn giải chứng từ và vào
# nhật ký, nên phải là chuỗi ASCII ổn định, không đổi theo cách viết. Nhãn là
# thứ người ta đọc, nên phải có dấu tiếng Việt tử tế.
#
# Ngày 22/08/2026 anh Việt chụp màn hình chỉ ra sáu con chip đang hiện nguyên
# khoá: "Khach dat nham ngay", "Bep khong kip lam". Gốc là màn hình tự dựng
# danh sách chip bằng chính chuỗi khoá. Nên bảng này đặt ở MÁY CHỦ và màn
# hình đọc xuống, không màn nào được tự chế bảng thứ hai.
LY_DO_HUY = (
	("Khach doi y", "Khách đổi ý"),
	("Khach dat nham ngay", "Khách đặt nhầm ngày"),
	("Bep khong kip lam", "Bếp không kịp làm"),
	("Het nguyen lieu", "Hết nguyên liệu"),
	("Trung don", "Trùng đơn"),
	("Khong lien he duoc", "Không liên hệ được khách"),
	("Khac", "Khác"),
)


def nhan_ly_do(khoa):
	"""Khoá lý do huỷ -> nhãn có dấu. THUẦN. Khoá lạ thì trả lại nguyên văn."""
	k = str(khoa or "").strip()
	for a, b in LY_DO_HUY:
		if a == k:
			return b
	return k


def khoa_ly_do(nhan):
	"""Nhãn lý do đã ghi trên đơn -> khoá. THUẦN. Chữ Sales tự gõ là "Khac", trống thì trống."""
	s = str(nhan or "").strip()
	return next((a for a, b in LY_DO_HUY if s in (a, b)), "Khac" if s else "")


def ly_do_chon():
	"""Bảng chip lý do cho mọi màn huỷ đơn và hoàn tiền."""
	return [{"k": a, "ten": b} for a, b in LY_DO_HUY]


# ---------------------------------------------------------------- phép thuần


def la_don_huy(don):
	"""Đơn Pancake này có phải đơn đã huỷ không."""
	try:
		return int((don or {}).get("status")) == TT_HUY
	except (TypeError, ValueError):
		return False


def trang_thai_don(da_nhan, ho_so_trang_thai=None, bo_qua=0):
	"""Chip trạng thái của một đơn huỷ. Đây là phép quyết định cả màn hình.

	Thứ tự các nhánh là cố ý:

	- Người đã bấm Bỏ qua thì tôn trọng, không lôi ra nữa dù có tiền.
	- Chưa thấy đồng nào thì KHÔNG PHẢI HOÀN. Khách huỷ trước khi chuyển
	  tiền là ca thường gặp nhất, lôi vào danh sách chờ hoàn thì Sales phải
	  lọc tay mỗi ngày và sẽ bỏ sót ca thật.
	- Có hồ sơ hoàn rồi thì trạng thái đọc theo hồ sơ đó, không tự đoán.
	"""
	if int(bo_qua or 0):
		return BO_QUA
	if flt(da_nhan) <= 0:
		return KHONG_PHAI
	tt = (ho_so_trang_thai or "").strip()
	if not tt:
		return CHO_HOAN
	if tt in TT_HUY_HO_SO:
		# Hồ sơ bị huỷ hoặc bị từ chối thì tiền vẫn còn ở mình, việc quay
		# lại hàng chờ chứ không được coi là xong.
		return CHO_HOAN
	if tt in TT_XONG:
		return DA_HOAN
	return DANG_HOAN


def ck_con_hoan(da_nhan, tra_khac=0, tra_khac_xong=0):
	"""Phần chuyển khoản còn phải hoàn. Khoản Sales ghi tay đã hoàn xong rồi sao kê mới thấy thì trừ ra, không hoàn hai lần."""
	return max(0.0, flt(da_nhan) - max(0.0, flt(tra_khac_xong) - flt(tra_khac)))


def tinh_hoan(da_nhan, tra_khac=0, tra_khac_xong=0, ho_so_trang_thai=None, bo_qua=0):
	"""(trạng thái cả đơn, phần chuyển khoản xong chưa). Hai phần tiền hoàn hai đường nên theo dõi riêng (Codex #1148):
	chuyển khoản theo hồ sơ hoàn, thẻ và tiền mặt theo `tra_khac_xong`. Còn phần nào chưa hoàn thì đơn chưa rời danh sách."""
	hs = (ho_so_trang_thai or "").strip()
	ck = flt(da_nhan) if hs and hs not in TT_HUY_HO_SO else ck_con_hoan(da_nhan, tra_khac, tra_khac_xong)
	tt = trang_thai_don(ck, ho_so_trang_thai, bo_qua)
	if tt == BO_QUA:
		return tt, 0
	xong = 1 if tt in (DA_HOAN, KHONG_PHAI) else 0
	if xong and flt(tra_khac) > flt(tra_khac_xong):
		return CHO_HOAN, 1
	if tt == KHONG_PHAI and flt(tra_khac_xong) > 0:
		return DA_HOAN, 1
	return tt, xong


def khac_con(d):
	"""Phần trả bằng thẻ, tiền mặt chưa hoàn của một dòng."""
	return max(0.0, flt(d.get("tra_khac")) - flt(d.get("tra_khac_xong")))


def con_giu(d):
	"""Tiền của khách còn ở công ty trên một dòng: phần chuyển khoản chưa hoàn cộng phần cách khác chưa hoàn."""
	if (d.get("trang_thai") or "") not in (CHO_HOAN, DANG_HOAN):
		return 0.0
	ck = 0.0 if int(d.get("ck_xong") or 0) else ck_con_hoan(d.get("da_nhan"), d.get("tra_khac"), d.get("tra_khac_xong"))
	return ck + khac_con(d)


def muc_hoan(da_nhan):
	"""Số tiền máy điền sẵn vào form hoàn.

	Anh Việt chốt 21/08/2026: hoàn 100% số khách đã chuyển, để số sửa được.
	Phần giữ lại (nếu có thoả thuận trừ tiền nguyên liệu) là DOANH THU và
	phải xuất hoá đơn riêng, nên KHÔNG gộp vào đây. Xem mục "Chỗ nên có
	chính sách thành văn" trong claude/hoan-tien-khi-hoa-don-con-nhap.md.
	"""
	return flt(da_nhan) if flt(da_nhan) > 0 else 0.0


def dem_theo_chip(cac_dong):
	"""Đếm số đơn theo từng chip, để chip hiện số mà không phải gọi lại."""
	dem = {k: 0 for k in NHAN_TT}
	for d in cac_dong or ():
		tt = (d.get("trang_thai") or "").strip()
		if tt in dem:
			dem[tt] += 1
	dem["tat_ca"] = len(cac_dong or ())
	return dem


def tien_cho_hoan(cac_dong):
	"""Tổng tiền đang giữ hộ khách, chỉ tính đơn còn phải hoàn. Gồm cả phần trả bằng thẻ, tiền mặt (v1149)."""
	return sum(con_giu(d) for d in cac_dong or ())


def dien_giai_don(ma_don, ma_hien_thi=None, ten_khach=None):
	"""Câu diễn giải đi vào phiếu thu và phiếu chi.

	Chị Dung chốt điều 4: theo dõi 131 theo SỐ ĐƠN ghi trong diễn giải, vì
	đơn online đổ chung vào mã "Khách lẻ Online". Nên số đơn phải nằm trong
	câu này, không được để nó chỉ nằm ở một trường phụ nào đó.
	"""
	ma = str(ma_don or "").strip()
	hien = str(ma_hien_thi or "").strip()
	ten = str(ten_khach or "").strip()
	phan = ["Don %s" % (hien or ma)]
	if hien and ma and hien != ma:
		phan.append("(ID %s)" % ma)
	if ten:
		phan.append("- %s" % ten)
	return " ".join(phan)


def noi_dung_chuyen_khoan(ma_don, ma_hien_thi=None):
	"""Nội dung chuyển khoản lúc trả tiền lại, theo cú pháp chốt 16/08/2026.

	Dòng sao kê chỉ có một ô nội dung, và ba tháng sau đó là thứ duy nhất kế
	toán đọc được.
	"""
	ma = str(ma_hien_thi or ma_don or "").strip()
	return ("THE VAGABOND HOAN TIEN %s" % ma).strip()


# --------------------------------------- dây chuyền phiếu hoàn, cho Sales
#
# Anh Việt 31/08/2026: *"thêm dùm anh nút để xem lại danh sách các phiếu
# hoàn cho đơn đã huỷ của pancake để sales theo dõi, nối các trạng thái, hồ
# sơ, uỷ nhiệm chi,... bên chỗ kế toán làm lên để tự động cập nhật sang cho
# bên sales theo dõi, tải UNC gửi khách"*.
#
# Sales lập phiếu xong là mất dấu: phần còn lại (chi tiền, đính uỷ nhiệm
# chi, ghi sổ, đối soát sao kê) đều nằm bên kế toán, mà phân hệ Kế toán thì
# v355 đã khoá lại không cho nhân viên vào. Nên phải có một cửa sổ RIÊNG mở
# về phía Sales, chỉ ĐỌC, không sửa được gì của kế toán.
#
# Không đẻ bảng thứ hai và không có nhịp đồng bộ nào: màn đọc thẳng hồ sơ
# hoàn tiền và phiếu chi mà kế toán đang làm, nên kế toán bấm xong là Sales
# thấy ngay ở lần mở màn kế tiếp.

# Bốn bước của một phiếu, theo đúng thứ tự đời thật. Khoá không dấu vì nó đi
# vào tên chip và vào tệp Excel; nhãn có dấu vì người ta đọc.
BUOC = (
	("lap", "Sales đã lập phiếu"),
	("unc", "Kế toán chuyển tiền và đính uỷ nhiệm chi"),
	("ghi", "Kế toán ghi sổ phiếu chi"),
	("soat", "Đối soát với sao kê ngân hàng"),
)

# Trạng thái hồ sơ hoàn tiền. Đọc lại y nguyên chuỗi bên hoan_tien để không
# đẻ ra danh sách thứ hai (bài học 22/08/2026: màn tự chế bảng chip rồi hiện
# nguyên khoá không dấu ra cho người dùng đọc).
TT_PHIEU = ("Cho chi", "Da chi", "Da doi soat", "Hoan thanh", "Da huy")

NHAN_TT_PHIEU = {
	"Cho chi": "Chờ kế toán chi",
	"Da chi": "Đã chi",
	"Da doi soat": "Đã đối soát",
	"Hoan thanh": "Hoàn thành",
	"Da huy": "Đã huỷ / Từ chối",
}

# Bốn loại phiếu hoàn. Khoá đọc từ hoan_tien, KHÔNG chép chuỗi sang đây: đó
# là cách sinh ra hai bảng rồi lệch nhau (bài học ba bảng điểm bán 12/08).
# Chuỗi rỗng là phiếu lập trước 18/08/2026, khi chưa có ô "Loại phiếu"; theo
# mô tả của chính ô đó thì mọi phiếu cũ đều là phiếu trả hàng. Hôm nay còn
# 10 trên 16 phiếu ở dạng rỗng, nên bỏ sót nhóm này là mất hơn nửa danh sách.
LOAI_RONG_LA = "Tra hang"


def cac_loai_hoan():
	"""Danh sách (khoá, nhãn) các loại phiếu, theo đúng thứ tự hiện trên chip."""
	from vagabond.hoan_tien import (
		LOAI_HUY_NHAP, LOAI_HUY_PANCAKE, LOAI_TIEN_DU, LOAI_TRA_HANG,
		NHAN_LOAI_HOAN,
	)

	return [(k, NHAN_LOAI_HOAN.get(k, k)) for k in (
		LOAI_HUY_PANCAKE, LOAI_TRA_HANG, LOAI_TIEN_DU, LOAI_HUY_NHAP)]


def loai_thuc(loai):
	"""Loại thật của một phiếu. THUẦN. Rỗng thì là phiếu trả hàng."""
	return str(loai or "").strip() or LOAI_RONG_LA


def diem_cua_phieu(loai, quay=None):
	"""Điểm bán của một phiếu hoàn. THUẦN.

	Hồ sơ hoàn tiền không mang sẵn ô điểm bán, nên phải suy ra:

	- Phiếu huỷ đơn Pancake thì chưa bao giờ có hoá đơn nào, và đơn Pancake
	  luôn thuộc Sales Online. Suy thẳng, không cần hỏi hoá đơn.
	- Còn lại thì đọc mã quầy trên hoá đơn gốc. Quầy để trống nghĩa là đơn
	  online, tức Sales Online.
	- Không có hoá đơn mà cũng không phải phiếu Pancake thì chịu, trả rỗng
	  chứ KHÔNG đoán bừa là Sales Online: đoán sai một điểm bán là làm lệch
	  số liệu của cả một cửa hàng.
	"""
	from vagabond.hoan_tien import LOAI_HUY_PANCAKE

	if loai_thuc(loai) == LOAI_HUY_PANCAKE:
		return "SALES"
	if quay is None:
		return ""
	from vagabond import diem_ban

	return diem_ban.ma_theo_quay(quay)


# Phiếu ở trạng thái chờ chi quá bao nhiêu ngày thì kêu lên. Tiền của khách
# vẫn nằm ở tiệm suốt thời gian đó.
#
# Ba ngày, đặt theo đúng bài học 31/08/2026: nhịp kéo đơn huỷ đứng mười ngày
# mà không ai biết, vì không ai làm sai cả, chỉ là không ai nhìn. Con số nhỏ
# thì phiền, con số to thì vô dụng; ba ngày là quá một cuối tuần.
TREO_NGAY = 3


def treo_bao_lau(trang_thai, lap_luc, hom_nay=None, nguong=TREO_NGAY):
	"""Phiếu treo mấy ngày rồi, và có phải kêu lên chưa. THUẦN.

	Chỉ tính phiếu CHƯA chi. Phiếu đã chi thì tiền đã ra khỏi công ty, còn
	chờ đối soát là việc của kế toán với ngân hàng, không phải việc khách
	đang đợi tiền.

	Trả (số ngày, có kêu không). Đọc không ra ngày thì trả (0, False) chứ
	không nổ: một cái ngày hỏng không được phép làm chết cả màn hình.
	"""
	if str(trang_thai or "").strip() != "Cho chi":
		return (0, False)
	d = _ngay(lap_luc)
	if not d:
		return (0, False)
	hn = _ngay(hom_nay) or datetime.now().date()
	so = (hn - d).days
	if so < 0:
		so = 0
	return (so, so >= int(nguong or TREO_NGAY))

# Những ô người ta thật sự gõ vào ô tìm khi đi tìm một phiếu hoàn: mã đơn
# Pancake, số tài khoản khách đọc trong khung chat, tên chủ tài khoản, số
# điện thoại, mã phiếu, mã giao dịch ngân hàng.
TRUONG_TIM_PHIEU = (
	"name", "ma_don_pancake", "ten_tk", "so_tk", "sdt", "phieu_chi", "ma_gd",
)

# Ô tìm của chính màn Đơn đã huỷ.
TRUONG_TIM_DON = ("ma_don", "ma_hien_thi", "ten_khach", "sdt", "ma_gd")


def buoc_cua_phieu(trang_thai, co_unc=0, da_ghi_so=0, da_doi_soat=0):
	"""Phiếu đang đứng ở bước nào. THUẦN.

	Trả về (số bước đã xong trên bốn, khoá bước đang chờ, câu nói cho Sales).
	Phiếu đã huỷ thì không còn bước nào để chờ.

	Vì sao đọc bốn cờ chứ không đọc mỗi `trang_thai`: trạng thái nhảy sang
	"Da chi" ngay lúc kế toán ghi sổ phiếu chi, nhưng thứ khách hỏi Sales là
	*"đã chuyển chưa, cho em xin cái uỷ nhiệm chi"*. Cờ uỷ nhiệm chi trả lời
	được câu đó, còn trạng thái thì không.
	"""
	tt = str(trang_thai or "").strip()
	if tt in ("Da huy",):
		return (0, "", "Phiếu đã huỷ, không hoàn nữa.")
	if tt in ("Hoan thanh",) or int(da_doi_soat or 0):
		return (4, "", "Xong. Tiền đã ra và đã khớp sao kê ngân hàng.")
	if int(da_ghi_so or 0) or tt in ("Da chi", "Da doi soat"):
		return (3, "soat", "Tiền đã ra và đã ghi sổ, đang chờ khớp sao kê.")
	if int(co_unc or 0):
		return (2, "ghi", "Đã có uỷ nhiệm chi, đang chờ kế toán ghi sổ.")
	return (1, "unc", "Đang chờ kế toán chuyển tiền và đính uỷ nhiệm chi.")


def dem_theo_tt_phieu(cac_dong):
	"""Đếm phiếu theo từng chip trạng thái. THUẦN."""
	dem = {k: 0 for k in TT_PHIEU}
	for d in cac_dong or ():
		tt = str(d.get("trang_thai") or "").strip()
		if tt in dem:
			dem[tt] += 1
	dem["tat_ca"] = len(cac_dong or ())
	return dem


def _ngay(v):
	"""Đọc ngày từ chuỗi hoặc từ đối tượng ngày giờ. Trả None nếu không đọc được.

	Tự phân tích bằng `datetime` chuẩn chứ KHÔNG gọi `frappe.utils`: hàm này
	là phép thuần, phải chạy được ở máy chạy CI nơi không có Frappe. Bản giả
	lập Frappe của bộ kiểm thử không có `get_datetime`, và ca kiểm đã đỏ
	đúng vì chuyện đó (21/08/2026).
	"""
	if not v:
		return None
	if hasattr(v, "date") and not isinstance(v, str):
		try:
			return v.date()
		except Exception:
			return None
	s = str(v).strip().replace("T", " ")[:10]
	try:
		return datetime.strptime(s, "%Y-%m-%d").date()
	except ValueError:
		return None


def qua_han_don_dep(huy_luc, hom_nay, ngay_giu=NGAY_GIU):
	"""Bản đệm này đã quá hạn giữ chưa. Chỉ tính NGÀY, không tính giờ.

	Tính theo ngày để câu trả lời không đổi tuỳ giờ chạy: một bản ghi không
	thể còn hạn lúc 9 giờ sáng rồi hết hạn lúc 5 giờ chiều cùng ngày.
	"""
	moc, nay = _ngay(huy_luc), _ngay(hom_nay)
	if not (moc and nay):
		return False
	return (nay - moc).days > int(ngay_giu or NGAY_GIU)


# ------------------------------------------------------- phần chạm hệ thống


def _quyen():
	from vagabond.ban_hang import _kiem_quyen_ban

	_kiem_quyen_ban()


# Man danh sach phieu hoan tien la man CHI DOC: khong ham nao o day sua duoc
# ho so hay phieu chi. Nen cua no rong hon cua ghi nhan doanh so.
#
# Anh Viet 01/09/2026: "cap quyen cho cac ban Sales, thu ngan, quan ly vao
# duoc xem de con tai UNC ve gui khach". Quan ly cua hang va ke toan truoc
# day khong co vai Sales User nen bi chan ngay tu cua, du ho chinh la nguoi
# hay phai tra loi khach ve tien hoan.
def _vai_xem_phieu():
	from vagabond.ban_hang import QUYEN_BAN_HANG_THAT
	from vagabond.hoan_tien import VAI_KE_TOAN
	from vagabond.vai_cua_hang import VAI_QLCH

	return set(QUYEN_BAN_HANG_THAT) | set(VAI_KE_TOAN) | {VAI_QLCH, "Giám đốc", "AP Giám đốc"}


def _quyen_xem_phieu():
	if not _vai_xem_phieu() & set(frappe.get_roles()):
		frappe.throw("Tài khoản của bạn chưa được cấp quyền xem phiếu hoàn tiền.")


def _shop():
	from vagabond.lib import cfg

	c = cfg()
	return c, (c.pancake_shop_id or "").strip()


def khoang_quet(so_ngay=NGAY_GIU, moc_cuoi=None):
	"""Khoảng thời gian quét Pancake, trả về UNIX GIÂY chứ không phải chuỗi.

	Pancake nhận startDateTime và endDateTime là UNIX giây. Truyền chuỗi ISO
	thì nó trả về DANH SÁCH RỖNG và không báo lỗi gì cả: HTTP vẫn 200, "data"
	vẫn có, chỉ là không có phần tử nào. Nhìn từ ngoài y hệt "shop không có
	đơn huỷ nào", nên rất khó ngờ.

	Đã ngã đúng chỗ này hai lần. Lần một ở kiem_banh, đã ghi cảnh báo ngay
	đầu tệp đó. Lần hai ở chính màn này ngày 21/08/2026: deploy v264 xong,
	dong_bo chạy sạch không lỗi, trả về quet 0 trong khi Pancake đang có ba
	đơn huỷ 92252, 92245, 92156 mà anh Việt chụp màn hình gửi sang.

	Tham số `moc_cuoi` chỉ để ca kiểm thử đóng cứng thời điểm, chạy thật thì
	để trống.
	"""
	from zoneinfo import ZoneInfo

	tz = ZoneInfo("Asia/Ho_Chi_Minh")
	cuoi = moc_cuoi or datetime.now(tz)
	if cuoi.tzinfo is None:
		cuoi = cuoi.replace(tzinfo=tz)
	dau = cuoi - timedelta(days=int(so_ngay or NGAY_GIU))
	return int(dau.timestamp()), int(cuoi.timestamp())


def _keo_don_huy(so_ngay=NGAY_GIU):
	"""Kéo đơn Pancake bị huỷ trong khoảng ngày, quét theo NGÀY CẬP NHẬT.

	Quét theo `updated_at` chứ không theo ngày giao là mấu chốt: đơn đặt hôm
	nay giao thứ Bảy mà huỷ chiều nay thì ngày giao còn nằm ở tương lai, quét
	theo ngày giao là không bao giờ thấy nó. Chính chỗ này làm luồng đồng bộ
	cũ bỏ sót toàn bộ đơn huỷ.
	"""
	import requests

	from vagabond import cua_don, huy_don_chat
	from vagabond.lib import PANCAKE, TIMEOUT, key

	c, shop = _shop()
	if not shop:
		frappe.throw("Chưa khai mã shop Pancake trong Vagabond Settings.")
	k = key(c, "pancake_api_key")
	if not k:
		frappe.throw("Chưa khai khoá API Pancake trong Vagabond Settings.")
	dau, cuoi = khoang_quet(so_ngay)
	ra = []
	for trang in range(1, 11):
		r = cua_don.qua(requests).get(
			"%s/shops/%s/orders" % (PANCAKE, shop),
			params={
				"api_key": k,
				"updateStatus": "updated_at",
				"startDateTime": dau,
				"endDateTime": cuoi,
				"page_size": 100,
				"page_number": trang,
			},
			timeout=TIMEOUT,
		)
		r.raise_for_status()
		ds_trang = (r.json() or {}).get("data") or []
		# Codex #734: giữ cả đơn bị XOÁ (trạng thái 7) cho đơn chat và mã QR; bảng hoàn tiền vẫn chỉ lấy
		# đơn huỷ (trạng thái 6), lọc ở dong_bo.
		ra.extend([o for o in ds_trang if la_don_huy(o) or huy_don_chat.la_huy(o)])
		if len(ds_trang) < 100:
			break
	return ra


def _doc_don(o):
	"""Lấy đúng các trường mình cần từ một đơn Pancake, không ôm cả cục."""
	ma = str(o.get("id") or "").strip()
	return {
		"ma_don": ma,
		"ma_hien_thi": str(o.get("system_id") or o.get("display_id") or ma).strip(),
		"ten_khach": (o.get("bill_full_name")
			or ((o.get("customer") or {}).get("name")) or "").strip(),
		"sdt": (o.get("bill_phone_number")
			or ((o.get("shipping_address") or {}).get("phone_number")) or "").strip(),
		"tong_don": flt(o.get("total_price")),
		"ngay_dat": (o.get("inserted_at") or "")[:19] or None,
		"ngay_giao": (o.get("estimate_delivery_date") or "")[:19] or None,
		"huy_luc": (o.get("updated_at") or o.get("inserted_at") or "")[:19] or None,
		"ghi_chu_don": (o.get("note") or o.get("note_print") or "")[:500],
	}


def _tt_ho_so(ho_so):
	if not ho_so:
		return None
	return frappe.db.get_value("Vagabond Hoan Tien", ho_so, "trang_thai")


def tien_ve(cac_ma):
	"""Sao kê thấy bao nhiêu tiền cho từng mã đơn. Dò cả ID nội bộ lẫn mã hiển thị, y như bảng doanh số."""
	from vagabond.ban_hang import _sepay_theo_don

	return _sepay_theo_don(_shop()[1] or "0", sorted({str(m) for m in cac_ma if m})) or {}


def _xep(doc, bo_qua=0):
	doc.trang_thai, doc.ck_xong = tinh_hoan(doc.da_nhan, doc.tra_khac, doc.tra_khac_xong, _tt_ho_so(doc.ho_so_hoan), bo_qua)


def _nap(o, d, tien):
	"""Ghi một đơn huỷ vào bảng đệm. Trả True khi là dòng mới. KHÔNG đụng dòng người ta đã bấm Bỏ qua.

	v1149: tiền khách trả bằng thẻ, tiền mặt không có trên sao kê nên `da_nhan` bằng 0. Trước đây đơn đó
	hiện "Không phải hoàn" rồi tự dọn sau 30 ngày. Nay phần đó nằm ở `tra_khac`, đơn đứng ở Chờ hoàn.
	`da_nhan` giữ nguyên nghĩa (đúng số vào tài khoản ngân hàng) vì phiếu thu Nợ 112 lấy theo nó."""
	from vagabond import cua_don
	from vagabond import huy_don_thuan as hd

	t = tien.get(d["ma_don"]) or tien.get((d["ma_hien_thi"] or "").upper()) or {}
	d["da_nhan"] = flt(t.get("nhan"))
	d["ma_gd"] = (t.get("ma") or "")[:140]
	khac = hd.tra_khac(o, d["da_nhan"]) if cua_don.la_ma(d["ma_don"]) else []
	d["tra_khac"] = sum(x[1] for x in khac)
	d["tra_khac_chu"] = hd.chu_tra_khac(khac)[:140]
	ten = frappe.db.exists(DT, {"ma_don": d["ma_don"]})
	doc = frappe.get_doc(DT, ten) if ten else frappe.new_doc(DT)
	cu = (doc.trang_thai or "").strip() if ten else ""
	if cu == BO_QUA:
		# Ghi chú mang vết ai bỏ qua, ai báo đã hoàn xong: nhịp đồng bộ không được đè.
		d = {k: v for k, v in d.items() if k != "ghi_chu_don"}
	doc.update(d)
	doc.dong_bo_luc = now_datetime()
	_xep(doc, 1 if cu == BO_QUA else 0)
	if ten:
		doc.save(ignore_permissions=True)
	else:
		doc.insert(ignore_permissions=True)
	return not ten


def ghi_mot(o):
	"""v1149: đơn vừa huỷ trong app vào bảng này ngay, không chờ nhịp 30 phút. Hỏng thì ghi nhật ký, nhịp sẽ bù."""
	frappe.db.savepoint("don_huy_mot")
	try:
		d = _doc_don(o)
		_nap(o, d, tien_ve([d["ma_don"]]))
	except Exception as e:
		from vagabond.loi_csdl import chet_giao_dich

		if chet_giao_dich(e):
			raise
		frappe.db.rollback(save_point="don_huy_mot")
		frappe.log_error(frappe.get_traceback(), "don_huy: ghi don %s" % o.get("id"))


@frappe.whitelist()
def dong_bo(so_ngay=NGAY_GIU):
	"""Kéo đơn huỷ từ Pancake về bảng đệm và dò tiền cho từng đơn.

	Chạy lại bao nhiêu lần cũng không đổi gì thêm: đơn đã có thì cập nhật,
	chưa có thì tạo. KHÔNG bao giờ đụng vào trạng thái của bản ghi mà người
	ta đã bấm Bỏ qua.
	"""
	# Nhip tu dong chay duoi Administrator, khong co phien nguoi dung. Kiem
	# quyen chi ap cho nguoi bam nut.
	if frappe.session.user != "Administrator":
		_quyen()
	goc = _keo_don_huy(so_ngay)
	# Kiểm thử Sales 11/12 (BL-13, BL-14): huỷ phải tới đơn chat và mã QR chưa thu của
	# đúng đơn, kể cả đơn tự lấy chưa có vận đơn. Một nguồn: huy_don_chat.ap_huy_pancake.
	from vagabond import huy_don_chat

	for o in goc:
		huy_don_chat.ap_huy_an_toan(o, "don_huy")
	dons = [(o, _doc_don(o)) for o in goc if la_don_huy(o)]
	dons = [(o, d) for o, d in dons if d["ma_don"]]
	if not dons:
		return {"quet": 0, "moi": 0, "cap_nhat": 0, "don_dep": don_ban_dem()}

	tien = tien_ve([m for _o, d in dons for m in (d["ma_don"], d["ma_hien_thi"])])
	moi = cap_nhat = 0
	for o, d in dons:
		if _nap(o, d, tien):
			moi += 1
		else:
			cap_nhat += 1
	return {
		"quet": len(dons), "moi": moi, "cap_nhat": cap_nhat,
		"don_dep": don_ban_dem(),
	}


# Cua so quet cua NHIP TU DONG. Ngan hon cua nut bam tay (30 ngay) vi
# nhip nay chay nua tieng mot lan: quet ba ngay la du bat moi don vua huy,
# va con thua slack cho vai lan nhip hong lien tiep.
NGAY_TU_DONG = 3


def dong_bo_tu_dong():
	"""Scheduler gọi 30 phút một lần: kéo đơn huỷ mới từ Pancake.

	Vì sao phải có nhịp này, ghi lại ngày 31/08/2026
	------------------------------------------------
	Trước hôm nay mô đun này KHÔNG có nhịp tự động nào. Cách duy nhất để đơn
	huỷ về hệ là có người bấm nút Đồng bộ trên màn. Mà chính cái nút đó lại
	nằm ở chân màn và chưa bao giờ bấm được (xem ghi chú ở
	`29-don-huy.js`). Hai cái hỏng chồng lên nhau nên lần đồng bộ cuối cùng
	là 21/08/2026, mười ngày không một đơn huỷ nào về hệ.

	Tiền của khách đang nằm ở mình thì không được chờ ai bấm nút. Nên nhịp
	này là hàng rào thứ hai, và nút bấm tay vẫn giữ để kéo cửa sổ 30 ngày
	khi cần dò lại.

	Hỏng thì ghi nhật ký rồi thôi, không bao giờ ném ra ngoài: nhịp này
	chung slot với các nhịp khác, ném ra là kéo chết cả slot.
	"""
	try:
		dong_bo(so_ngay=NGAY_TU_DONG)
	except Exception:
		frappe.log_error(frappe.get_traceback(), "don_huy: dong bo tu dong")


def don_ban_dem(ngay_giu=NGAY_GIU):
	"""Dọn bản đệm quá hạn. CHỈ dọn đơn chưa hề phát sinh phiếu hoàn.

	Đơn đã có hồ sơ hoàn thì giữ vĩnh viễn: lúc đó bản ghi là một mắt xích
	tra cứu chứ không còn là bản sao đọc chơi, và QT-20 cấm xoá vết. Đơn còn
	Chờ hoàn hoặc Đang hoàn cũng không dọn dù quá hạn, vì tiền của khách vẫn
	đang nằm ở mình.
	"""
	moc = add_days(now_datetime(), -int(ngay_giu or NGAY_GIU))
	cac = frappe.get_all(DT, filters={
		"huy_luc": ["<", moc],
		"ho_so_hoan": ["in", ["", None]],
		"trang_thai": ["in", [KHONG_PHAI, BO_QUA]],
	}, pluck="name")
	for ten in cac:
		frappe.delete_doc(DT, ten, ignore_permissions=True, force=1)
	return len(cac)


@frappe.whitelist()
def ds(trang_thai="", tim="", so_dong=200):
	"""Danh sách đơn huỷ cho màn hình, kèm số đếm từng chip.

	Số đếm tính trên TOÀN BỘ bảng chứ không phải trên trang đang xem, để chip
	"Chờ hoàn 3" nói đúng số việc còn tồn.
	"""
	_quyen()
	loc = {}
	tt = tri_sach(trang_thai, NHAN_TT)
	if tt:
		loc["trang_thai"] = dieu_kien(tt)
	truong = ["name", "ma_don", "ma_hien_thi", "ten_khach", "sdt", "tong_don",
		"da_nhan", "tra_khac", "tra_khac_chu", "tra_khac_xong", "tra_khac_vet", "ck_xong", "ngay_dat", "ngay_giao", "huy_luc", "trang_thai",
		"ho_so_hoan", "hoa_don", "ghi_chu_don", "ma_gd"]
	# Ô tìm chạy Ở MÁY CHỦ, không lọc lại bằng Python sau khi đã cắt dòng.
	# Trước 31/08/2026 chỗ này cắt 200 dòng mới nhất rồi mới lọc, nên gõ mã
	# một đơn huỷ từ tháng trước là ra danh sách rỗng dù đơn vẫn còn nguyên.
	# v583: tìm theo từng từ, bỏ dấu, bỏ dấu câu, một nguồn ở tim_kiem.py.
	from vagabond import tim_kiem

	dong = frappe.get_all(DT, filters=tim_kiem.them_loc(loc, DT, tim, TRUONG_TIM_DON), fields=truong,
		order_by="huy_luc desc", limit_page_length=int(so_dong or 200))
	# Số trên chip đếm theo ĐÚNG ô tìm đang gõ. Nếu không thì gõ một cái tên
	# ra 2 dòng mà chip vẫn báo 40, và người đọc không biết tin con số nào.
	tat_ca = frappe.get_all(DT, filters=tim_kiem.them_loc({}, DT, tim, TRUONG_TIM_DON),
		fields=["trang_thai", "da_nhan", "tra_khac", "tra_khac_xong", "ck_xong"], limit_page_length=0)
	for d in dong:
		d["nhan_trang_thai"] = NHAN_TT.get(d["trang_thai"], d["trang_thai"])
		d["muc_hoan"] = muc_hoan(ck_con_hoan(d["da_nhan"], d["tra_khac"], d["tra_khac_xong"]))
		d["con_giu"] = con_giu(d)
	return {
		"dong": dong,
		"dem": dem_theo_chip(tat_ca),
		"tien_cho_hoan": tien_cho_hoan(tat_ca),
		"nhan": dict(NHAN_TT),
		"ngay_giu": NGAY_GIU,
	}


@frappe.whitelist()
def dem_cho_hoan():
	"""Số việc còn tồn, cho huy hiệu trên chip và mục Việc cần làm."""
	return frappe.db.count(DT, {"trang_thai": ["in", [CHO_HOAN, DANG_HOAN]]})


@frappe.whitelist()
def bo_qua(ma_don, ly_do=""):
	"""Đánh dấu một đơn không cần hoàn nữa. Huỷ mềm, giữ nguyên vết (QT-20)."""
	_quyen()
	ten = frappe.db.exists(DT, {"ma_don": str(ma_don or "").strip()})
	if not ten:
		frappe.throw("Không tìm thấy đơn %s trong danh sách đã huỷ." % ma_don)
	doc = frappe.get_doc(DT, ten)
	if doc.ho_so_hoan:
		frappe.throw("Đơn này đã có hồ sơ hoàn tiền %s, xử lý hồ sơ đó chứ "
			"không bỏ qua ở đây." % doc.ho_so_hoan)
	doc.trang_thai = BO_QUA
	# Ghi AI bỏ qua và VÌ SAO ngay trong ghi chú: ba tháng sau chỉ còn dòng
	# này trả lời được câu "sao đơn 750 nghìn này không ai hoàn".
	cu = (doc.ghi_chu_don or "").strip()
	doc.ghi_chu_don = ("%s [Bỏ qua %s bởi %s] %s" % (
		cu, str(now_datetime())[:16], frappe.session.user,
		(ly_do or "").strip())).strip()[:500]
	doc.save(ignore_permissions=True)
	return {"ma_don": doc.ma_don, "trang_thai": doc.trang_thai}


@frappe.whitelist()
def xong_tra_khac(ma_don):
	"""Kế toán đã hoàn phần khách trả bằng thẻ, tiền mặt. Chỉ ghi nhận, không sinh bút toán. Phần chuyển khoản vẫn đi
	theo hồ sơ hoàn riêng, chưa xong thì đơn còn đứng ở danh sách. Bấm lại không đổi gì."""
	_quyen()
	ten = frappe.db.exists(DT, {"ma_don": str(ma_don or "").strip()})
	if not ten:
		frappe.throw("Không tìm thấy đơn %s trong danh sách đã huỷ." % ma_don)
	doc = frappe.get_doc(DT, ten, for_update=True)
	con = khac_con(doc)
	if doc.trang_thai != BO_QUA and con > 0:
		doc.tra_khac_xong = flt(doc.tra_khac)
		doc.tra_khac_vet = ("%s [%s] %s ghi đã hoàn %s đ (%s)" % (doc.tra_khac_vet or "", str(now_datetime())[:16],
			frappe.session.user, "{:,.0f}".format(con).replace(",", "."), doc.tra_khac_chu)).strip()[-500:]
		_xep(doc)
		doc.save(ignore_permissions=True)
	return {"ma_don": doc.ma_don, "trang_thai": doc.trang_thai, "nhan": NHAN_TT.get(doc.trang_thai, ""), "con_giu": con_giu(doc)}


@frappe.whitelist()
def xuat_excel(trang_thai="", tim=""):
	"""Xuất danh sách ra Excel cho kế toán đối chiếu."""
	_quyen()
	kq = ds(trang_thai=trang_thai, tim=tim, so_dong=2000)
	cot = [
		("ma_hien_thi", "Ma don"),
		("ma_don", "ID Pancake"),
		("ten_khach", "Khach hang"),
		("sdt", "So dien thoai"),
		("tong_don", "Tong tien don"),
		("da_nhan", "Khach da chuyen"),
		("tra_khac", "Tra cach khac"),
		("tra_khac_chu", "Cach tra khac"),
		("tra_khac_xong", "Da hoan phan tra cach khac"),
		("con_giu", "Con giu cua khach"),
		("muc_hoan", "Phai hoan"),
		("nhan_trang_thai", "Trang thai"),
		("ho_so_hoan", "Ho so hoan tien"),
		("ngay_dat", "Ngay dat"),
		("ngay_giao", "Ngay giao du kien"),
		("huy_luc", "Huy luc"),
		("ma_gd", "Ma giao dich"),
	]
	return {
		"ten_tep": "don-huy-cho-hoan-%s.csv" % str(now_datetime())[:10],
		"cot": [n for _f, n in cot],
		"hang": [[d.get(f) for f, _n in cot] for d in kq["dong"]],
		"tong_dong": len(kq["dong"]),
		"tien_cho_hoan": kq["tien_cho_hoan"],
	}


# ------------------------------------- màn Phiếu hoàn đơn huỷ, phía Sales


# Đuôi tệp coi là ảnh, để màn hình biết cái nào vẽ được hình thu nhỏ.
DUOI_ANH = (".jpg", ".jpeg", ".png", ".webp", ".heic", ".gif", ".bmp")


def la_anh(ten):
	"""Tên tệp này có phải ảnh không. THUẦN."""
	t = str(ten or "").strip().lower()
	return any(t.endswith(x) for x in DUOI_ANH)


def duoi_tep(ten):
	"""Đuôi tệp viết hoa, để hiện lên ô tài liệu. THUẦN. Không có thì TỆP."""
	t = str(ten or "").strip()
	i = t.rfind(".")
	if i <= 0 or i == len(t) - 1:
		return "TỆP"
	d = t[i + 1:].upper()
	return d[:5] if len(d) <= 5 else "TỆP"


def _tep_dinh_kem(doctype, ma_cac):
	"""Mọi tệp đã đính vào một nhóm chứng từ. Một câu cho cả trang.

	VÌ SAO VIẾT LẠI HÀM NÀY (anh Việt 31/08/2026)
	---------------------------------------------
	Bản cũ tên là `_unc_theo_phieu_chi` và màn hình vẽ MỌI tệp nó trả về
	thành một nút mang chữ "Tải uỷ nhiệm chi". Nhưng nó đọc TẤT CẢ tệp đính
	trên phiếu chi, mà kế toán còn đính cả ảnh chụp màn hình đơn hàng, ảnh
	bằng chứng, giấy tờ khác. Kết quả đúng như anh Việt bắt được: ba cái nút
	giống hệt nhau đều ghi "tải uỷ nhiệm chi", bấm vào ra ba thứ khác nhau.

	Nay trả về ĐÚNG TÊN TỆP và cờ có phải ảnh không, để màn hình vẽ hình thu
	nhỏ cho ảnh và ô tài liệu mang tên thật cho tệp khác. Không đoán hộ tệp
	nào là uỷ nhiệm chi: máy không biết, và đoán sai thì người đọc tin nhầm.
	"""
	ra = {}
	if not ma_cac:
		return ra
	for f in frappe.get_all(
		"File",
		filters={"attached_to_doctype": doctype,
			"attached_to_name": ["in", list(ma_cac)]},
		fields=["name", "attached_to_name", "file_url", "file_name"] + ths.cot(),
		order_by="creation asc", limit_page_length=0,
	):
		ten = ths.ten_hien(f)
		url = f.get("file_url") or ""
		ra.setdefault(f["attached_to_name"], []).append({
			# `tep` la ma ban ghi File. Man hinh PHAI tai qua ma nay chu
			# khong duoc dua thang `url`: tep dinh tren Payment Entry, ma
			# Sales khong co quyen doc doctype do nen /private/files tra
			# 403 Forbidden - dung loi anh Viet chup lai 01/09/2026.
			"tep": f["name"],
			"url": url, "ten": ten,
			"anh": 1 if (la_anh(ten) or la_anh(url)) else 0,
			"duoi": duoi_tep(ten or url),
		})
	return ra


@frappe.whitelist()
def tai_tep(ho_so=None, tep=None, co="lon"):
	"""Ruot mot tep cua phieu hoan tien, tra base64 cho man hinh diem ban.

	VI SAO CAN CUA NAY (anh Viet 01/09/2026)
	----------------------------------------
	Man danh sach phieu hoan tien ve tep bang the <img src="/private/files/...">
	va <a href="..."> tro thang vao duong tep. Anh Viet bam vao mot uy nhiem
	chi thi Frappe tra "403 Forbidden - Ban khong co quyen truy cap tep nay".

	Ly do: uy nhiem chi dinh tren PAYMENT ENTRY. Frappe cho doc tep rieng khi
	nguoi doc co quyen doc chung tu ma tep dang dinh vao; Sales, thu ngan,
	quan ly deu khong co quyen doc Payment Entry nen bi chan.

	Cach dung: KHONG mo quyen doc Payment Entry cho ho - lam vay la mo ca so
	phieu chi cua tiem cho nhan vien ban hang. Thay vao do di duong nay:
	kiem quyen theo PHIEU HOAN TIEN, ai xem duoc phieu thi tai duoc tep cua
	phieu do, roi may tu doc tep ho.

	Chong doc chui (IDOR): tep phai dang dinh vao DUNG ho so nay, hoac vao
	dung phieu chi cua no. Dua ma File cua phieu khac la bi tu choi, du ma
	do co that trong he.
	"""
	from vagabond.quyen_vao import kiem_doc_o
	kiem_doc_o("PHHUY", _quyen_xem_phieu)
	ct = _cong_ty_phieu()
	return _doc_tai_tep(ho_so, tep, co, cong_ty=ct, chi_doc=ct is not None)


def _doc_tai_tep(ho_so=None, tep=None, co="lon", cong_ty=None, chi_doc=False):
	from vagabond.hoan_tien import DT as HT_DT
	from vagabond.hoan_tien import PE as HT_PE
	from vagabond.hoan_tien import ruot_tep_b64

	if not chi_doc:
		_quyen_xem_phieu()
	else:
		from vagabond.hoan_tien import _kiem_ho_so_doc
		_kiem_ho_so_doc((ho_so or "").strip(), cong_ty)
	ho_so = (ho_so or "").strip()
	tep = (tep or "").strip()
	if not ho_so or not frappe.db.exists(HT_DT, ho_so):
		frappe.throw("Không tìm thấy phiếu hoàn tiền %s. Vui lòng tải lại danh sách." % ho_so)
	if not tep:
		frappe.throw("Chưa biết cần tải tệp nào.")

	cho_phep = [{"attached_to_doctype": HT_DT, "attached_to_name": ho_so}]
	# Chứng từ trên phiếu chi in số tài khoản của khách: người chỉ xem không mở được.
	ma_pc = frappe.db.get_value(HT_DT, ho_so, "phieu_chi") if not chi_doc else None
	if ma_pc:
		cho_phep.append({"attached_to_doctype": HT_PE, "attached_to_name": ma_pc})

	f = None
	for dk in cho_phep:
		dk = dict(dk)
		dk["name"] = tep
		f = frappe.db.get_value("File", dk, ["name", "file_name", "file_url"], as_dict=True)
		if f:
			break
	if not f:
		frappe.throw(
			"Tệp này không nằm trên phiếu hoàn tiền %s hay phiếu chi của nó. "
			"Vui lòng tải lại trang rồi bấm lại." % ho_so)
	return ruot_tep_b64(f, co, "chung-tu")


def _cong_ty_phieu():
	if _vai_xem_phieu() & set(frappe.get_roles()):
		return None
	from vagabond.ncc import _cong_ty_doc
	return _cong_ty_doc()


@frappe.whitelist()
def ds_phieu(diem="", loai="", trang_thai="", tim="", so_dong=200):
	from vagabond.quyen_vao import kiem_doc_o
	kiem_doc_o("PHHUY", _quyen_xem_phieu)
	ct = _cong_ty_phieu()
	return _doc_ds_phieu(diem, loai, trang_thai, tim, so_dong, cong_ty=ct, chi_doc=ct is not None)


def _doc_ds_phieu(diem="", loai="", trang_thai="", tim="", so_dong=200, cong_ty=None, chi_doc=False):
	"""Danh sách phiếu hoàn tiền, dựng cho các điểm bán theo dõi.

	Anh Việt 31/08/2026: màn danh mục phiếu hoàn tiền trước giờ chỉ có bên
	phân hệ Kế toán, mà phân hệ đó v355 đã khoá lại không cho nhân viên vào.
	Nên gộp cả bốn loại phiếu vào đây, mở về phía các điểm bán.

	CHỈ ĐỌC. Không hàm nào ở đây sửa được hồ sơ hay phiếu chi của kế toán;
	các điểm bán nhìn thấy việc chạy tới đâu, thế thôi.

	BA HỌ CHIP: điểm bán, loại phiếu, trạng thái. Mỗi họ đếm trên tập đã lọc
	bởi HAI họ kia, để bấm một chip xong thì số trên các chip còn lại vẫn nói
	đúng "bấm thêm cái này thì còn bao nhiêu". Đếm trên toàn sổ mà không nhìn
	các chip khác thì con số to hơn danh sách, người đọc mất tin.

	Vì sao lọc điểm bán bằng Python chứ không bằng câu truy vấn: hồ sơ hoàn
	tiền không mang sẵn ô điểm bán, nó nằm trên hoá đơn gốc. Nhưng phép đọc ở
	đây KHÔNG cắt dòng trước (`limit_page_length=0`), nên đây không phải cái
	bẫy mà `thu_phieu_hoan_huy.py` canh: cắt dòng làm ở bước CUỐI, sau khi đã
	lọc xong và đã đếm xong. Cùng cách tầng khung dựng danh sách vẫn làm.
	"""
	from vagabond.hoan_tien import DT as HT

	from vagabond.hoan_tien import _ma_doc_cong_ty, _che_doc
	loc = {"name": ["in", _ma_doc_cong_ty(cong_ty) or [""]]} if chi_doc else {}
	tt = tri_sach(trang_thai, TT_PHIEU)
	if tt:
		loc["trang_thai"] = dieu_kien(tt)
	# v583: tìm theo từng từ, bỏ dấu, bỏ dấu câu, một nguồn ở tim_kiem.py.
	from vagabond import tim_kiem

	loc = tim_kiem.them_loc(loc, HT, tim, [k for k in TRUONG_TIM_PHIEU if k not in ("so_tk", "ten_tk", "sdt", "ma_gd")] if chi_doc else TRUONG_TIM_PHIEU)

	truong = ["name", "loai_hoan", "hoa_don", "ma_don_pancake", "diem_ban",
		"so_tien",
		"trang_thai", "ly_do", "dien_giai", "ten_tk", "so_tk", "ngan_hang",
		"sdt", "phieu_chi", "phieu_thu", "da_doi_soat", "ma_gd",
		"ngay_doi_soat", "noi_dung_ck", "nguoi_duyet", "creation", "so_hddt",
		"ly_do_tu_choi", "nguoi_tu_choi"]
	dong = frappe.get_all(HT, filters=loc, fields=truong,
		order_by="creation desc", limit_page_length=0)

	# Quầy của hoá đơn gốc, một câu cho cả trang. Từ quầy mới ra điểm bán.
	ma_hd = list({d["hoa_don"] for d in dong if d.get("hoa_don")})
	quay = {}
	if ma_hd:
		for r in frappe.get_all("Sales Invoice",
				filters={"name": ["in", ma_hd]},
				fields=["name", "vgb_quay"], limit_page_length=0):
			quay[r["name"]] = r.get("vgb_quay") or ""

	ma_pc = [d["phieu_chi"] for d in dong if d.get("phieu_chi")]
	da_ghi = {}
	if ma_pc:
		for r in frappe.get_all("Payment Entry",
				filters={"name": ["in", ma_pc]},
				fields=["name", "docstatus"], limit_page_length=0):
			da_ghi[r["name"]] = r
	# Hai nguồn tệp KHÁC NHAU, không trộn: tệp kế toán đính trên phiếu chi
	# (uỷ nhiệm chi, sao kê) và ảnh bằng chứng người lập đính trên chính hồ
	# sơ hoàn tiền. Trộn vào một rổ là quay lại đúng cái lỗi vừa sửa.
	unc = _tep_dinh_kem("Payment Entry", ma_pc)
	bang_chung = _tep_dinh_kem(HT, [d["name"] for d in dong])

	# Tên khách. Phiếu Pancake lấy từ bảng đệm đơn huỷ vì hồ sơ treo vào mã
	# khách chung; phiếu có hoá đơn thì lấy tên khách trên hoá đơn.
	ma_don = [d["ma_don_pancake"] for d in dong if d.get("ma_don_pancake")]
	don = {}
	if ma_don:
		for r in frappe.get_all(DT, filters={"ma_don": ["in", ma_don]},
				fields=["ma_don", "ma_hien_thi", "ten_khach", "huy_luc"],
				limit_page_length=0):
			don[r["ma_don"]] = r
	ten_hd = {}
	if ma_hd:
		for r in frappe.get_all("Sales Invoice",
				filters={"name": ["in", ma_hd]},
				fields=["name", "customer_name"], limit_page_length=0):
			ten_hd[r["name"]] = r.get("customer_name") or ""

	from vagabond.hoan_tien import NHAN_LOAI_HOAN

	for d in dong:
		pc = da_ghi.get(d.get("phieu_chi") or "") or {}
		tep = unc.get(d.get("phieu_chi") or "") or []
		d["co_unc"] = 1 if tep else 0
		d["unc"] = tep
		d["bang_chung"] = bang_chung.get(d["name"]) or []
		d["phieu_chi_da_ghi"] = 1 if int(pc.get("docstatus") or 0) == 1 else 0
		xong, cho, cau = buoc_cua_phieu(
			d.get("trang_thai"), d["co_unc"], d["phieu_chi_da_ghi"],
			d.get("da_doi_soat"))
		d["buoc_xong"] = xong
		d["buoc_cho"] = cho
		d["cau_tinh_hinh"] = cau
		d["nhan_trang_thai"] = NHAN_TT_PHIEU.get(
			d.get("trang_thai"), d.get("trang_thai"))
		d["loai"] = loai_thuc(d.get("loai_hoan"))
		d["nhan_loai"] = NHAN_LOAI_HOAN.get(d.get("loai_hoan") or "", d["loai"])
		hd = d.get("hoa_don") or ""
		# Ô điểm bán được ghi lúc lập phiếu. Phiếu cũ chưa có thì suy ra rồi
		# VÁ LẠI vào phiếu, một lần duy nhất, không đổi ngày sửa đổi. Cùng
		# cách ô số hoá đơn điện tử đang tự vá. Không chạy lệnh nào lên dữ
		# liệu quá khứ (QT-11): phiếu nào có người mở mới được vá.
		if not (d.get("diem_ban") or "").strip():
			suy = diem_cua_phieu(d.get("loai_hoan"), quay.get(hd) if hd else None)
			if suy and not chi_doc:
				frappe.db.set_value(HT, d["name"], "diem_ban", suy,
					update_modified=False)
			d["diem_ban"] = suy
		so_ngay, keu = treo_bao_lau(d.get("trang_thai"), d.get("creation"))
		d["treo_ngay"] = so_ngay
		d["treo_lau"] = 1 if keu else 0
		g = don.get(d.get("ma_don_pancake") or "") or {}
		d["ma_hien_thi"] = (g.get("ma_hien_thi") or d.get("ma_don_pancake")
			or hd or "")
		d["ten_khach"] = g.get("ten_khach") or ten_hd.get(hd, "")
		d["huy_luc"] = g.get("huy_luc")
		d["nhan_ly_do"] = nhan_ly_do(d.get("ly_do"))
		d["creation"] = str(d.get("creation") or "")[:16]
		d["ngay_doi_soat"] = str(d.get("ngay_doi_soat") or "")[:16]

	if chi_doc:
		for d in dong:
			_che_doc(d)
			d["chi_doc"], d["so_unc"], d["unc"] = 1, len(d.get("unc") or []), []
			for tep in d.get("bang_chung") or []:
				tep["url"] = ""  # Màn lấy ruột qua tai_tep, không dùng URL riêng.
	dm = str(diem or "").strip().upper()
	lo = str(loai or "").strip()
	hop = lambda r: khop_loc(dm, r["diem_ban"]) and khop_loc(lo, r["loai"])

	ten_diem = _ten_diem()
	dem_diem, dem_loai, dem_tt = {}, {}, {}
	for r in dong:
		# Mỗi họ chip đếm trên tập đã lọc bởi HAI họ kia.
		if khop_loc(lo, r["loai"]):
			dem_diem[r["diem_ban"]] = dem_diem.get(r["diem_ban"], 0) + 1
		if khop_loc(dm, r["diem_ban"]):
			dem_loai[r["loai"]] = dem_loai.get(r["loai"], 0) + 1
		if hop(r):
			dem_tt[r["trang_thai"]] = dem_tt.get(r["trang_thai"], 0) + 1
	dem_diem["tat_ca"] = len([r for r in dong if khop_loc(lo, r["loai"])])
	dem_loai["tat_ca"] = len([r for r in dong if khop_loc(dm, r["diem_ban"])])
	dem_tt["tat_ca"] = len([r for r in dong if hop(r)])

	ra = [r for r in dong if hop(r)]
	# Phiếu treo lâu lên ĐẦU danh sách. Tiền của khách đang nằm ở tiệm, đó là
	# việc gấp nhất trên màn này; để nó chìm dưới trang hai là mất tác dụng.
	ra.sort(key=lambda r: (0 if r["treo_lau"] else 1, -int(r["treo_ngay"] or 0)))
	tran = max(1, min(1000, int(so_dong or 200)))
	# CẮT DÒNG Ở BƯỚC CUỐI, sau khi đã lọc và đã đếm xong.
	return {
		"dong": ra[:tran],
		"tong_dong": len(ra),
		"con_nua": 1 if len(ra) > tran else 0,
		"dem": dem_tt,
		"dem_diem": dem_diem,
		"dem_loai": dem_loai,
		"nhan": dict(NHAN_TT_PHIEU),
		"buoc": [{"k": k, "ten": t} for k, t in BUOC],
		"diem": [{"k": k, "ten": v} for k, v in ten_diem.items()],
		"loai": [{"k": k, "ten": t} for k, t in cac_loai_hoan()],
		"cho_unc": len([r for r in ra if r["buoc_cho"] == "unc"]),
		"treo_lau": len([r for r in ra if r["treo_lau"]]),
		"treo_ngay": TREO_NGAY,
		"tien_dang_chay": sum(flt(r.get("so_tien")) for r in ra
			if r["buoc_xong"] < 4 and r.get("trang_thai") != "Da huy"),
	}


def _ten_diem():
	"""Bảng mã điểm bán -> tên ngắn, cho chip. Hỏng cấu hình thì vẫn chạy."""
	try:
		from vagabond import diem_ban

		return diem_ban.ten_diem()
	except Exception:
		frappe.log_error(frappe.get_traceback(), "don_huy: doc diem ban loi")
		return {"SALES": "Sales Online"}


@frappe.whitelist()
def dem_phieu_cho():
	"""Số phiếu hoàn đang chờ, cho chấm đỏ trên ô Bán hàng ở trang chủ.

	Trang chủ gọi hàm này mỗi lần mở nên nó phải RẺ: hai phép đếm, không kéo
	dòng nào về. `treo` phải đếm bằng ngày lập chứ không đọc từng phiếu.

	Anh Việt 31/08/2026: "hiện muốn biết có phiếu treo thì phải mở màn ra
	xem, mà tiền của khách đang nằm ở mình thì không nên chờ ai nhớ".
	"""
	_quyen_xem_phieu()
	from vagabond.hoan_tien import DT as HT

	moc = add_days(now_datetime(), -TREO_NGAY)
	return {
		"cho_chi": frappe.db.count(HT, {"trang_thai": "Cho chi"}),
		"treo": frappe.db.count(HT, {"trang_thai": "Cho chi",
			"creation": ["<", moc]}),
		"treo_ngay": TREO_NGAY,
	}


# Ô tìm của màn chọn đơn để lập phiếu hoàn.
TRUONG_TIM_DON_HD = ("name", "customer_name", "custom_hddt_so",
	"custom_pancake_display_id")


@frappe.whitelist()
def tim_don_de_hoan(diem="", tim="", so_dong=40):
	"""Tìm hoá đơn của một điểm bán để lập phiếu hoàn.

	Anh Việt 31/08/2026 duyệt: các điểm bán phải TỰ LẬP được phiếu hoàn chứ
	không chỉ ngồi xem. Trước đây muốn lập thì phải đi qua màn hoá đơn hoặc
	nhờ kế toán.

	Hàm này CHỈ TÌM, không lập gì cả. Việc lập vẫn đi qua đúng ba cửa cũ của
	hoan_tien, nơi đã có đủ hàng rào: trần số tiền, bắt buộc ảnh bằng chứng,
	chặn hoàn quá số khách đã chuyển. Không mở cửa thứ hai cho tiền ra.

	Ô tìm chạy ở MÁY CHỦ (QT-19).
	"""
	_quyen()
	loc = {"docstatus": ["<", 2]}
	dm = str(diem or "").strip().upper()
	if dm:
		from vagabond import diem_ban

		d = diem_ban.theo_ma(dm)
		q = (d or {}).get("quay") or ""
		# Sales Online khong mang ma quay, nen loc bang "quay de trong".
		loc["vgb_quay"] = q if q else ["in", ["", None]]
	# v583: tìm theo từng từ, bỏ dấu, bỏ dấu câu, một nguồn ở tim_kiem.py.
	from vagabond import tim_kiem

	dong = frappe.get_all("Sales Invoice",
		filters=tim_kiem.them_loc(loc, "Sales Invoice", tim, TRUONG_TIM_DON_HD),
		fields=["name", "customer_name", "grand_total", "posting_date",
			"docstatus", "custom_hddt_so", "vgb_quay", "vgb_huy",
			# Ten that cua khach le nam trong ghi chu. Thieu ba o nay thi moi
			# dong deu ra chu "Khach le Online" va nguoi lap phieu hoan khong
			# biet minh dang chon don cua ai (anh Viet 01/09/2026).
			"remarks", "customer", "vgb_khach_no"],
		order_by="posting_date desc, creation desc",
		limit_page_length=max(1, min(100, int(so_dong or 40))))
	# Phieu hoan da co cho don nao roi thi noi thang tren dong, de nguoi ta
	# khong lap trung mot phieu thu hai cho cung mot don.
	from vagabond.hoan_tien import DT as HT

	da_co = set()
	if dong:
		for r in frappe.get_all(HT,
				filters={"hoa_don": ["in", [d["name"] for d in dong]],
					"trang_thai": ["!=", "Da huy"]},
				fields=["hoa_don"], limit_page_length=0):
			da_co.add(r["hoa_don"])
	from vagabond import ban_hang as _bh

	_bh.gan_khach_vao_dong(dong)
	for d in dong:
		d["da_co_phieu"] = 1 if d["name"] in da_co else 0
		d["da_ghi_so"] = 1 if int(d.get("docstatus") or 0) == 1 else 0
		d["posting_date"] = str(d.get("posting_date") or "")[:10]
	return {"dong": dong, "tong_dong": len(dong)}


@frappe.whitelist()
def xuat_excel_phieu(diem="", loai="", trang_thai="", tim=""):
	"""Xuất đúng cái đang hiện trên màn: cùng ba họ chip, cùng ô tìm."""
	from vagabond.quyen_vao import kiem_doc_o
	kiem_doc_o("PHHUY", _quyen_xem_phieu)
	ct = _cong_ty_phieu()
	return _doc_xuat_excel_phieu(diem, loai, trang_thai, tim, cong_ty=ct, chi_doc=ct is not None)


def _doc_xuat_excel_phieu(diem="", loai="", trang_thai="", tim="", cong_ty=None, chi_doc=False):
	kq = _doc_ds_phieu(diem=diem, loai=loai, trang_thai=trang_thai, tim=tim,
		so_dong=1000, cong_ty=cong_ty, chi_doc=chi_doc)

	ten_diem = _ten_diem()
	for d in kq["dong"]:
		d["ten_diem_ban"] = ten_diem.get(d.get("diem_ban") or "", "(chua ro)")
	cot = [
		("ma_hien_thi", "Ma don hoac hoa don"),
		("ma_don_pancake", "ID Pancake"),
		("hoa_don", "Hoa don goc"),
		("ten_diem_ban", "Diem ban"),
		("nhan_loai", "Loai phieu"),
		("ten_khach", "Khach hang"),
		("so_tien", "So tien hoan"),
		("nhan_trang_thai", "Trang thai"),
		("cau_tinh_hinh", "Dang cho gi"),
		("name", "Ma phieu hoan"),
		("phieu_chi", "Phieu chi"),
		("co_unc", "Co uy nhiem chi"),
		("phieu_chi_da_ghi", "Phieu chi da ghi so"),
		("ma_gd", "Ma giao dich"),
		("ngay_doi_soat", "Ngay doi soat"),
		("ten_tk", "Ten chu tai khoan"),
		("so_tk", "So tai khoan"),
		("ngan_hang", "Ngan hang"),
		("nguoi_duyet", "Nguoi lap"),
		("creation", "Lap luc"),
	]
	return {
		"ten_tep": "phieu-hoan-tien-%s.csv" % str(now_datetime())[:10],
		"cot": [n for _f, n in cot],
		"hang": [[d.get(f) for f, _n in cot] for d in kq["dong"]],
		"tong_dong": len(kq["dong"]),
	}


# --------------------------------------------- sinh chứng từ, đủ HAI CHÂN


def _cong_ty():
	return (frappe.defaults.get_user_default("Company")
		or frappe.db.get_value("Company", {"name": ["!=", ""]}, "name"))


def _khach_le_online():
	"""Mã khách dùng chung cho đơn online, chị Dung chốt điều 4.

	Không dựng mã riêng cho từng người: chị Dung chốt theo dõi 131 bằng SỐ
	ĐƠN ghi trong diễn giải. Nên chỗ này chỉ đi tìm đúng mã đang dùng, và
	nếu không thấy thì DỪNG chứ không tự tạo khách mới - tạo bừa một mã
	khách là đẻ ra một dòng công nợ không ai đối chiếu được.
	"""
	for ten in ("Khách lẻ Online", "Khach le Online"):
		if frappe.db.exists("Customer", ten):
			return ten
	ten = frappe.db.get_value("Customer", {"customer_name": ["like", "%lẻ Online%"]}, "name")
	if ten:
		return ten
	frappe.throw("Chưa tìm thấy mã khách \"Khách lẻ Online\" để treo khoản này. "
		"Nhờ kế toán kiểm lại danh mục khách rồi thử lại.")


def _tk_ngan_hang(cong_ty):
	from vagabond.hoan_tien import tk_chi

	tk = tk_chi(cong_ty)
	if not tk:
		frappe.throw("Chưa khai tài khoản ngân hàng của công ty trong Vagabond Settings.")
	tk_ke_toan = frappe.db.get_value("Bank Account", tk, "account")
	if not tk_ke_toan:
		frappe.throw("Tài khoản ngân hàng %s chưa gắn tài khoản kế toán." % tk)
	return tk_ke_toan


@frappe.whitelist()
def xem_hoan(ma_don):
	"""Màn hỏi TRƯỚC khi mở form: đơn này hoàn được bao nhiêu, vì sao."""
	_quyen()
	ten = frappe.db.exists(DT, {"ma_don": str(ma_don or "").strip()})
	if not ten:
		frappe.throw("Chưa có đơn %s trong danh sách. Bấm Đồng bộ rồi thử lại."
			% ma_don)
	d = frappe.get_doc(DT, ten)
	cu = d.ho_so_hoan and frappe.db.get_value(
		"Vagabond Hoan Tien", d.ho_so_hoan,
		["name", "trang_thai", "so_tien"], as_dict=True)
	muc = muc_hoan(ck_con_hoan(d.da_nhan, d.tra_khac, d.tra_khac_xong))
	duoc = 1 if (muc > 0 and not d.ho_so_hoan) else 0
	from vagabond import huy_don

	return {
		# v1149: tài khoản khách nhắn trong chat và lý do lúc huỷ, máy điền sẵn, người lập đọc lại.
		"dien": huy_don.dien_hoan(d.ma_don) if duoc else {},
		"tra_khac": flt(d.tra_khac), "tra_khac_chu": d.tra_khac_chu or "", "khac_con": khac_con(d),
		"ma_don": d.ma_don,
		"ma_hien_thi": d.ma_hien_thi,
		"ten_khach": d.ten_khach,
		"sdt": d.sdt,
		"tong_don": flt(d.tong_don),
		"da_nhan": flt(d.da_nhan),
		"muc_hoan": muc,
		"trang_thai": d.trang_thai,
		"duoc": duoc,
		"da_co": cu or None,
		"noi_dung_ck": noi_dung_chuyen_khoan(d.ma_don, d.ma_hien_thi),
		# Màn hình vẽ chip từ bảng này chứ không tự chế danh sách. Xem ghi
		# chú ở LY_DO_HUY về vì sao.
		"ly_do_chon": ly_do_chon(),
		"goi_y_bang_chung": (
			"Chụp hình khung chat với khách, khung chat bếp không làm kịp,..."
		),
		"vi_sao": (
			("Đơn này đã có hồ sơ %s đang ở trạng thái \"%s\"." % (
				cu["name"], cu["trang_thai"])) if cu
			else ("Khách trả bằng %s, không qua sao kê ngân hàng. Kế toán hoàn theo đúng cách khách đã trả." % d.tra_khac_chu)
			if flt(d.da_nhan) <= 0 and khac_con(d) > 0
			else "Khoản khách trả đã hoàn xong rồi." if d.trang_thai == DA_HOAN
			else ("Chưa thấy đồng nào của đơn này về tài khoản công ty. Nếu khách "
			      "có chuyển thật thì đối chiếu sao kê rồi bấm Đồng bộ lại."
			      if flt(d.da_nhan) <= 0 else "")
		),
	}


def _bang_chung_hop_le(tep):
	"""Lọc danh sách ảnh bằng chứng, chỉ giữ mã tệp còn thật trên máy chủ.

	Nhận rộng ở cửa vào - chuỗi JSON, danh sách mã, danh sách {ma: ...} - vì
	màn hình có thể gửi theo cả ba dạng, nhưng ra khỏi hàm này thì chỉ còn
	một dạng duy nhất là danh sách mã File.

	Lọc theo `frappe.db.exists` chứ không tin danh sách màn gửi lên: gửi mã
	bịa thì phiếu sẽ mang một danh sách ảnh không mở được, mà vẫn qua được
	phép kiểm "đã có bằng chứng".
	"""
	if isinstance(tep, str):
		try:
			tep = frappe.parse_json(tep)
		except Exception:
			tep = [x.strip() for x in tep.replace(",", "\n").split("\n") if x.strip()]
	if isinstance(tep, dict):
		tep = [tep]
	ra = []
	for t in (tep or []):
		ma = (t.get("ma") or t.get("file") or t.get("name")) if isinstance(t, dict) else t
		ma = str(ma or "").strip()
		if not ma or ma in ra:
			continue
		try:
			if frappe.db.exists("File", ma):
				ra.append(ma)
		except Exception:
			continue
	return ra


def _gan_bang_chung(tep_bc, ten_ho_so, ten_phieu_chi=None):
	"""Trỏ ảnh bằng chứng về hồ sơ hoàn tiền, để chế độ riêng tư.

	Riêng tư là bắt buộc chứ không phải tuỳ chọn: ảnh khung chat có tên và số
	điện thoại khách, để công khai thì ai có đường dẫn cũng mở được.

	Một tệp chỉ đính vào ĐÚNG MỘT chứng từ trong Frappe, nên bản trên phiếu
	chi là bản NHÂN ĐÔI chứ không phải chuyển chỗ. Làm vậy để hồ sơ vẫn giữ
	ảnh cho Sales xem, mà kế toán mở Payment Entry bên ERPNext cũng thấy ngay
	căn cứ, không phải lần ngược sang màn khác.
	"""
	from vagabond.hoan_tien import DT as HT_DT

	for ma in (tep_bc or []):
		try:
			frappe.db.set_value("File", ma, {
				"attached_to_doctype": HT_DT,
				"attached_to_name": ten_ho_so,
				"is_private": 1,
			}, update_modified=False)
		except Exception:
			frappe.log_error(frappe.get_traceback(), "don_huy: gan bang chung ve ho so")
		if not ten_phieu_chi:
			continue
		try:
			goc = frappe.get_doc("File", ma)
			ban = frappe.get_doc({
				"doctype": "File",
				"file_name": goc.file_name,
				"file_url": goc.file_url,
				"is_private": 1,
				"attached_to_doctype": "Payment Entry",
				"attached_to_name": ten_phieu_chi,
			})
			ban.flags.ignore_permissions = True
			# Hai bản ghi File cùng trỏ một tệp trên đĩa. Không cho Frappe nhân
			# đôi tệp thật, vừa tốn chỗ vừa làm hai bản lệch nhau khi gỡ một bên.
			ban.insert(ignore_permissions=True, ignore_if_duplicate=True)
		except Exception:
			frappe.log_error(frappe.get_traceback(), "don_huy: chep bang chung sang phieu chi")


@frappe.whitelist()
def tao_hoan(ma_don, so_tien=0, ly_do="", ten_tk="", so_tk="", ngan_hang="",
		sdt_khach="", dien_giai="", otp=None, bang_chung=None):
	"""Lập hồ sơ hoàn tiền cho một đơn Pancake CHƯA BAO GIỜ về ERPNext.

	Sinh đủ HAI CHÂN như chị Dung chốt 21/08/2026 điều 2:

	  1. Phiếu thu (Receive), Nợ 112 / Có 131, ghi nhận khoản khách đã chuyển
	     vào lúc đặt đơn. Không gán vào hoá đơn nào vì không có hoá đơn nào.
	  2. Phiếu chi (Pay), cùng khách cùng số tiền, trả lại khoản giữ hộ.

	Cả hai để NHÁP. Số dư 131 của mã "Khách lẻ Online" sau khi kế toán ghi
	cả hai phiếu sẽ về đúng như trước, và tra theo số đơn trong diễn giải
	thì thấy được cặp bút toán khớp nhau.

	KHÔNG ghi sổ hộ, KHÔNG xuất hoá đơn nào. Đơn này chưa từng có doanh thu
	nên không có gì để khử.
	"""
	_quyen()
	from vagabond.ban_hang import _otp_kiem
	from vagabond.hoan_tien import DT as HT
	from vagabond.hoan_tien import LOAI_HUY_PANCAKE

	ten = frappe.db.exists(DT, {"ma_don": str(ma_don or "").strip()})
	if not ten:
		frappe.throw("Chưa có đơn %s trong danh sách. Bấm Đồng bộ rồi thử lại."
			% ma_don)
	d = frappe.get_doc(DT, ten)
	if d.ho_so_hoan:
		frappe.throw("Đơn %s đã có hồ sơ hoàn tiền %s rồi." % (d.ma_don, d.ho_so_hoan))
	if flt(d.da_nhan) <= 0:
		frappe.throw("Chưa thấy tiền của đơn %s về tài khoản công ty. Không lập "
			"phiếu hoàn cho một khoản chưa vào." % d.ma_don)

	muc = muc_hoan(ck_con_hoan(d.da_nhan, d.tra_khac, d.tra_khac_xong))
	tien = flt(so_tien) or muc
	if tien <= 0:
		frappe.throw("Số tiền hoàn phải lớn hơn 0.")
	if tien > muc + 0.5:
		frappe.throw("Không hoàn quá số khách đã chuyển. Còn phải hoàn %s đ."
			% "{:,.0f}".format(muc))
	tk = re.sub(r"[^0-9]", "", str(so_tk or ""))
	if not (tk and (ten_tk or "").strip() and (ngan_hang or "").strip()):
		frappe.throw("Còn thiếu thông tin tài khoản nhận tiền. Điền đủ tên ngân "
			"hàng, số tài khoản và tên chủ tài khoản của khách rồi gửi lại.")

	# SKILL_BANK_ROUTING / QT-31: đổi về tên chuẩn TRƯỚC khi ghi, vì `ngan_hang`
	# là ô Link trỏ vào doctype Bank. Gõ tay "VietinBank" rồi ghi thẳng thì
	# Frappe ném "Không tìm thấy Ngan hang: VietinBank" - đúng lỗi 22/08/2026.
	from vagabond import ngan_hang as nh

	ngan_hang = nh.chuan_hoa_hoac_bao(ngan_hang, "Ngân hàng nhận tiền")

	# Bằng chứng BẮT BUỘC (anh Việt chốt 23/08/2026). Tiền ra thật và người
	# bấm nút thường là Sales, nên phải có ảnh khung chat làm căn cứ. Chặn ở
	# máy chủ chứ không chỉ làm mờ nút trên màn: làm mờ nút thì ai gọi thẳng
	# cửa vẫn lập được phiếu trắng bằng chứng.
	#
	# Cả hai phép kiểm này đứng TRƯỚC _otp_kiem, để người dùng không bị tiêu
	# mất một mã OTP rồi mới biết là thiếu ảnh.
	tep_bc = _bang_chung_hop_le(bang_chung)
	if not tep_bc:
		frappe.throw(
			"Chưa có ảnh bằng chứng. Chụp khung chat khách xin huỷ, hoặc khung "
			"chat bếp báo không làm kịp, rồi tải lên ô Tải lên bằng chứng."
		)

	# Cùng một lớp khoá với luồng hoàn tiền đang chạy: tiền ra thật, và
	# người bấm ở đây thường là Sales chứ không phải kế toán. Sếp tự thao
	# tác thì khỏi nhập mã.
	cach = _otp_kiem(otp, "hoàn tiền đơn Pancake đã huỷ")

	khach = _khach_le_online()
	# Kiểm SỚM, dù ở đây không dựng phiếu tiền nữa: tài khoản ngân hàng công
	# ty chưa khai thì bước đối soát sau này mới hỏng, mà lúc đó người ngồi
	# trước màn là kế toán chứ không phải người vừa bấm. Nói ngay lúc gửi thì
	# Sales còn biết đường báo, chứ không phải chờ một phiếu mãi không nhúc
	# nhích rồi mới đi hỏi.
	_tk_ngan_hang(_cong_ty())
	mo_ta = dien_giai_don(d.ma_don, d.ma_hien_thi, d.ten_khach)
	noi_dung = noi_dung_chuyen_khoan(d.ma_don, d.ma_hien_thi)
	ghi = ("[Huỷ đơn Pancake] %s. Lý do: %s. %s" % (
		mo_ta, nhan_ly_do(ly_do) or "không ghi", (dien_giai or "").strip())).strip()
	if khac_con(d) > 0:
		ghi += " Khách còn trả %s, phần này hoàn riêng theo đúng cách đã trả." % d.tra_khac_chu

	ho_so = frappe.get_doc({
		"doctype": HT,
		"ma_don_pancake": d.ma_don,
		# Don Pancake khong co quay nen luon thuoc Sales Online. Ghi lai
		# ngay luc lap chu khong suy moi lan mo man.
		"diem_ban": "SALES",
		"khach": khach,
		"so_tien": tien,
		"loai_hoan": LOAI_HUY_PANCAKE,
		"ly_do": "Khac",
		"dien_giai": ghi,
		"trang_thai": "Cho chi",
		"ten_tk": (ten_tk or "").strip(),
		"so_tk": tk,
		"ngan_hang": (ngan_hang or "").strip() or None,
		"sdt": (sdt_khach or "").strip(),
		"nguoi_duyet": frappe.session.user,
		"cach_duyet": "Gui duyet tu man Don da huy (Pancake), duyet bang %s" % cach,
		"noi_dung_ck": noi_dung,
	})
	ho_so.flags.ignore_permissions = True
	ho_so.insert(ignore_permissions=True)

	# KHÔNG sinh phiếu tiền ở đây nữa (anh Việt chốt 23/08/2026).
	#
	# Trước đây chỗ này dựng luôn hai Payment Entry. Người bấm nút là Sales,
	# mà Sales không có quyền trên Payment Entry - và đúng là không nên có.
	# Kết quả: luồng chưa từng chạy được một lần nào kể từ khi dựng 21/08.
	# Ngày 23/08 chị Loan Anh bấm Gửi kế toán duyệt và nhận "không có quyền
	# truy cập doctype qua quyền vai trò cho tài liệu Phiếu thu/chi".
	#
	# Nay hai phiếu sinh muộn hơn một nhịp, tại bước đối soát bên màn Phiếu
	# hoàn tiền, dưới tay kế toán - người vốn có quyền. Xem đầy đủ ở
	# `hoan_tien._lap_cap_phieu_huy_don`.
	#
	# Ý của chị Dung chốt 21/08 giữ nguyên: vẫn đủ hai chân thu và chi, vẫn
	# ở dạng nháp, kế toán vẫn đính giấy báo Có và uỷ nhiệm chi rồi mới ghi
	# sổ. Chỉ khác thời điểm máy dựng ra chúng.

	# Ảnh bằng chứng đi theo hồ sơ. Phần chép sang phiếu chi để bên ERPNext
	# nhìn thấy ngay căn cứ thì làm lúc phiếu chi ra đời, không làm ở đây.
	_gan_bang_chung(tep_bc, ho_so.name)

	d.ho_so_hoan = ho_so.name
	d.trang_thai = DANG_HOAN
	d.save(ignore_permissions=True)
	frappe.db.commit()

	return {
		"ok": 1,
		"ho_so": ho_so.name,
		"so_tien": tien,
		"da_nhan": flt(d.da_nhan),
		"noi_dung_ck": noi_dung,
		"khach": khach,
		"ngan_hang": ngan_hang,
		"so_anh": len(tep_bc),
		"nhac": ("Hồ sơ đã nằm ở màn Phiếu hoàn tiền của kế toán. Kế toán "
			"chuyển tiền, bấm Đối soát lệnh chi, máy sinh hai phiếu nháp rồi "
			"chị đính uỷ nhiệm chi và ghi sổ."),
	}
