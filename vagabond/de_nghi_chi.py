# -*- coding: utf-8 -*-
"""Đề nghị chi nội bộ: cổng vào cho nhân viên thường, nối vào luồng AP đã có.

Anh Việt đặt bài 19/08/2026: nhân viên xin tạm ứng, xin hoàn tiền khi mua
lặt vặt (đồ cúng, nước đá), hoặc đề nghị chi thẳng cho người bán nằm ngoài
luồng mua hàng định kỳ.

Vì sao mô đun này MỎNG, và cố ý mỏng
------------------------------------
Hệ đã có ba đường tiền ra: `Vagabond Ho So TT` cho công nợ nhà cung cấp và
hoàn ứng, `Payment Entry` có workflow ba cấp, `Vagabond Hoan Tien` cho khách.
Riêng Hồ sơ TT đã có sẵn loại "Hoàn ứng" đúng cho khoản lẻ không hoá đơn, đã
có tài khoản người thụ hưởng, cờ có hoá đơn VAT từng dòng, TK Nợ TK Có từng
dòng, dò SePay khớp giao dịch và sinh Payment Entry.

Nếu mô đun này tự sinh bút toán riêng thì thành đường tiền ra THỨ TƯ. Bốn
đường song song thì sớm muộn cũng lệch nhau, và không còn ai trả lời được
câu "tháng này công ty chi ra bao nhiêu" bằng một chỗ duy nhất.

Nên ở đây chỉ làm đúng khúc đang thiếu: cái form nhẹ để bạn bếp, bạn quầy
lập được, và đường dẫn từ đó sang Hồ sơ TT. Toàn bộ phần kế toán giao lại
cho `ho_so_tt.py` như hiện nay.

Vì sao đặt trong repo chứ không làm Client Script
------------------------------------------------
Client Script và Workflow dựng tay đều nằm trong cơ sở dữ liệu: git không
thấy, kiểm thử không chạm tới, phiên Cowork khác không nhìn thấy để tránh,
và không lùi lại được bằng một lần deploy. Dự án này đã mất code thật hai
lần vì đúng loại vấn đề đó.

Bốn điểm anh Việt chốt 19/08/2026
---------------------------------
1. Ngưỡng 2.000.000đ: trên ngưỡng thì thêm một cấp giám đốc duyệt.
2. Tách tạm ứng khỏi chi phí: "Ứng lương" và "Tạm ứng cash back" không phải
   chi phí mà là khoản phải thu, nên ra một trường riêng.
3. Chặn trùng số hoá đơn.
4. Chặn phân loại tài sản cố định, chỉ sang luồng mua hàng.
"""

import re

import frappe
from frappe.utils import cint, flt, getdate, now_datetime, nowdate

from vagabond import ten_ho_so as ths
from vagabond import giam_doc_sua_huy, luong_kin, tep_dinh_kem

from vagabond.bo_loc_luu import tri

DT = "Vagabond De Nghi Chi"
# Ô mà mọi tệp đính kèm của phiếu này nằm vào. Ghi rõ một chỗ để nhịp dọn
# rác và các phép đếm sau này đều hỏi được câu "tệp nằm ở ô nào".
O_TEP = "cac_khoan"
HO_SO_TT = "Vagabond Ho So TT"
PI = "Purchase Invoice"

# --------------------------------------------------------------- vai duyệt
#
# Theo VAI chứ không theo tên người. Kiểm trên site 19/08/2026: Uyên đang giữ
# "AP Officer", chị Dung giữ "AP Kiểm soát (FIN)", anh Việt và Dễ giữ "AP
# Giám đốc". Ba vai này đã có sẵn và đang chạy workflow của Payment Entry.
#
# Viết cứng tên người vào đây thì Uyên nghỉ phép là cả tiệm tắc, và người
# mới vào không duyệt được cho tới khi có người sửa mã. Gán vai thì xong.
VAI_DUYET = {"AP Officer", "Purchase Manager", "System Manager"}
VAI_GIAM_DOC = {"AP Giám đốc", "System Manager"}
VAI_KE_TOAN = {"AP Kiểm soát (FIN)", "Accounts Manager", "System Manager"}

# ------------------------------------------------------------ loại nghiệp vụ
#
# Anh Việt chốt tách 19/08/2026. Danh sách 33 phân loại ban đầu có lẫn "Ứng
# lương" và "Tạm ứng cash back". Hai khoản đó KHÔNG phải chi phí, chúng là
# khoản công ty phải thu lại của người nhận. Để chung một danh sách thì chị
# Dung phải tự nhớ mà định khoản khác đi cho hai dòng đó, mỗi phiếu một lần
# nhớ, và quên một lần là chi phí bị khai khống.
NV_CHI_PHI = "Chi phí"
NV_TAM_UNG = "Tạm ứng"
NV_HOAN_UNG = "Hoàn ứng"
# v871 (anh Việt 16/12/2026): Marketing đề nghị nạp tiền trước rồi mới có hoá
# đơn (ZBS, ShopeeFood, Google, TikTok). Bản chất là duyệt chi TRƯỚC: chỉ kế
# toán duyệt, không qua Thu mua và giám đốc, không chặn 500.000 đ, không bắt
# đính biên nhận lúc đề nghị. Kế toán duyệt xong máy soạn hồ sơ chi thẳng
# (trả trước nhà cung cấp chờ hoá đơn), xem ho_so_tt.lap_tu_duyet_chi_truoc.
NV_DUYET_TRUOC = "Duyệt chi trước"
# v1041 (anh Việt chọn 25/12/2026): thưởng không chuyển lẻ mà cộng vào kỳ lương, xem ttnb_thuong.py.
NV_THUONG = "Thưởng nhân viên"
LOAI_NGHIEP_VU = (NV_CHI_PHI, NV_TAM_UNG, NV_HOAN_UNG, NV_DUYET_TRUOC, NV_THUONG)
# Loại chứng từ đặt sẵn cho khoản Duyệt chi trước: lúc đề nghị chưa có giấy
# tờ gì, hoá đơn về sau thì nối vào hồ sơ chi.
CT_DUYET_TRUOC = "Không có chứng từ"

# Phân loại tạm ứng, tách ra từ danh sách gốc.
PL_TAM_UNG = ("Ứng lương", "Tạm ứng cash back")

# ------------------------------------------------- phân loại và tài khoản
#
# Ánh xạ phân loại sang tài khoản kế toán, khai một lần ở đây thay vì để chị
# Dung quyết lại mỗi phiếu. Hai phiếu giống nhau mà vào hai tài khoản khác
# nhau là chuyện đã từng xảy ra khi không có bảng này.
#
# Số tài khoản chứ không phải tên: tên thì ai đổi cũng được, còn số hiệu là
# thứ đã chốt theo Thông tư 99/2025.
#
# Đây là GỢI Ý, không phải quyết định. Chị Dung sửa được trên từng phiếu, và
# ba dòng đánh dấu (*) dưới đây thì chị nên xem lại vì bản chất còn tuỳ ca.
TK_THEO_PHAN_LOAI = {
	"Mua đồ cúng": "6428",
	"Mua nguyên vật liệu": "621",          # (*) nhập kho thì phải qua 152
	"Mua công cụ dụng cụ": "6423",
	"Mua đồng phục nhân viên": "6423",
	"Phí giặt ủi": "6427",
	"Phí in ấn": "6427",
	"Phí sửa chữa bảo trì": "6427",
	"Mua máy móc-tài sản cố định": None,   # chặn, xem CHAN_TSCD
	"Vận chuyển": "6417",
	"Nộp thuế": "6425",
	"Phí công tác": "6428",
	"Quảng cáo-marketing": "6418",
	"Tiếp khách-quà cáp": "6428",
	"Tiền thuê nhà": "6427",
	"Phí an ninh": "6427",
	"Phí ngân hàng": "635",
	"Trả lãi vay": "635",
	"Tiền bảo hiểm": "6427",               # (*) bảo hiểm xã hội thì về 6421
	"Tiền điện": "6427",
	"Tiền nước": "6427",
	"Tiền điện thoại": "6427",
	"Tiền internet": "6427",
	"Tiền lương": "6421",                  # (*) lương thật phải đi qua 334
	"Tiền rác-vệ sinh môi trường": "6427",
	"Chi cho event": "6418",
	"Tiền hoa hồng-môi giới": "6418",
	"Phí phần mềm-bản quyền": "6427",
	"Khảo sát thị trường": "6418",
	"Tiền thưởng-phúc lợi nhân viên": "6421",
	"Chi phí quản lý doanh nghiệp": "6428",
	"Thuê thiết bị máy móc": "6427",
}

PHAN_LOAI = tuple(TK_THEO_PHAN_LOAI.keys())


def loai_chi_ho_so(phan_loai):
	"""Đổi phân loại của đề nghị sang ô Loại chi của dòng hồ sơ thanh toán.

	Ô Loại chi trên hồ sơ chỉ nhận "Hang hoa", "Chi phi"... (v871, bench bắt:
	chép thẳng "Quảng cáo-marketing" thì ERPNext từ chối lưu hồ sơ)."""
	return "Hang hoa" if (phan_loai or "").strip() == "Mua nguyên vật liệu" else "Chi phi"

# Phân loại không được đi đường chi lặt vặt. Tài sản cố định cần đơn mua
# hàng, cần theo dõi khấu hao, cần hồ sơ tài sản; nhét nó vào một phiếu hoàn
# tiền là mất cả ba thứ đó.
CHAN_TSCD = {"Mua máy móc-tài sản cố định"}

# Khoản không có hoá đơn GTGT thì không được trừ khi quyết toán thuế TNDN.
# Cây tài khoản đã có sẵn một chỗ đúng cho việc này, dùng luôn thay vì để
# lẫn vào chi phí thường rồi cuối năm ngồi bóc tách lại.
TK_KHONG_HOA_DON = "6429"

# ------------------------------------------------------------ chứng từ thuế
CT_CO_VAT = "Có hoá đơn VAT"
CT_KHONG_VAT = "Không hoá đơn VAT"

# ---------------------------------------------------------- hình thức chi
HT_NHAN_VIEN = "Hoàn tiền cho nhân viên"
HT_NCC = "Thanh toán cho nhà cung cấp"

PT_TIEN_MAT = "Tiền mặt"
PT_CHUYEN_KHOAN = "Chuyển khoản"

# ------------------------------------------------------------- trạng thái
TT_NHAP = "Nhap"
TT_CHO_DUYET = "Cho duyet"
TT_CHO_GIAM_DOC = "Cho giam doc"
TT_CHO_KE_TOAN = "Cho ke toan"
TT_HOAN_TAT = "Hoan tat"
TT_TRA_LAI = "Bi tra lai"
# Da chi: TIEN DA RA THAT khoi tai khoan, do doi soat SePay xac nhan chu
# khong do ai bam. Them 20/08/2026 cung lan noi webhook OCB.
TT_DA_CHI = "Da chi"
# Huy MEM cua cap giam doc, them 04/09/2026. Phieu huy van nam nguyen trong
# co so du lieu, chi khong con di tiep duoc trong chuoi duyet. Xem
# `vagabond/giam_doc_sua_huy.py` de biet vi sao huy chu khong xoa.
TT_HUY = "Da huy"
# Phiếu thưởng đã duyệt, nằm trong tháng lương `thang_luong`. Không phải Hoàn tất: không có tiền ra riêng
# nên không được vào danh sách chờ chi, đối soát sao kê hay nối hồ sơ thanh toán.
TT_VAO_LUONG = "Vao luong"

NHAN_TRANG_THAI = {
	TT_NHAP: "Nháp",
	TT_CHO_DUYET: "Chờ mua hàng duyệt",
	TT_CHO_GIAM_DOC: "Chờ giám đốc duyệt",
	TT_CHO_KE_TOAN: "Chờ kế toán hạch toán",
	TT_HOAN_TAT: "Hoàn tất",
	TT_DA_CHI: "Đã chi",
	TT_TRA_LAI: "Bị trả lại",
	TT_HUY: "Đã huỷ",
	TT_VAO_LUONG: "Cộng vào lương",
}

# Chip tren man Danh sach. Anh Viet 20/08/2026 goi ten nam chip: Nhap, Cho
# duyet, Cho chi, Da chi, Da huy.
#
# Vi sao GOM chu khong doi ten trang thai: chuoi duyet ba cap (mua hang,
# giam doc tu 2 trieu, ke toan) la thu anh Viet chot hom 19/08 va dang chay
# dung. Doi trang thai la doi ca chuoi do. Nen giu nguyen ben duoi, con
# chip chi la cach GOM lai cho de nhin.
CHIP_TRANG_THAI = (
	("tat_ca", "Tất cả", None),
	("nhap", "Nháp", (TT_NHAP,)),
	("cho_duyet", "Chờ duyệt", (TT_CHO_DUYET, TT_CHO_GIAM_DOC)),
	("cho_chi", "Chờ chi", (TT_CHO_KE_TOAN, TT_HOAN_TAT)),
	("da_chi", "Đã chi", (TT_DA_CHI,)),
	("vao_luong", "Cộng vào lương", (TT_VAO_LUONG,)),
	# Nhãn phải đúng thứ nó chứa. Doctype này không có trạng thái huỷ nào
	# cả, nhóm này chỉ chứa phiếu BỊ TRẢ LẠI - mà phiếu bị trả lại là phiếu
	# người lập còn phải sửa rồi gửi lại (chỉ hai bước Nháp và Bị trả lại mới
	# gửi lại được). Gọi nó là "Đã huỷ" là bảo người ta rằng việc của họ chết
	# rồi, trong khi đúng ra là việc đang chờ chính họ.
	("da_huy", "Bị trả lại", (TT_TRA_LAI,)),
	# Chip huy that su, them 04/09/2026 cung lan mo cua huy cho giam doc.
	# Khoa chip la "huy" chu khong phai "da_huy": khoa "da_huy" da co nguoi
	# dung tu 20/08 va dang tro toi nhom BI TRA LAI, doi y nghia cua no la
	# doi cai ma nguoi ta da quen bam.
	("huy", "Đã huỷ", (TT_HUY,)),
)

# Chip loc thoi gian.
CHIP_THOI_GIAN = (
	("30", "30 ngày"),
	("7", "7 ngày"),
	("90", "90 ngày"),
	("0", "Tất cả"),
)


def trang_thai_theo_chip(chip):
	"""Chip nay ung voi nhung trang thai nao. THUAN.

	Tra ve None nghia la khong loc (chip Tat ca). Danh sach rong nghia la
	loai tru het moi trang thai: khong phieu nao, KHONG phai khong loc.
	"""
	tru, chon = tri((chip or "").strip())
	bang = {k: ds for k, _ten, ds in CHIP_TRANG_THAI if ds}
	co = [t for k in chon for t in bang.get(k, ())]
	if not co:
		return None
	# Loại trừ: mọi trạng thái đã khai trừ các trạng thái của chip được chọn.
	return [t for t in NHAN_TRANG_THAI if t not in co] if tru else co


def gan_loc_chip(loc, chip):
	"""Them dieu kien trang thai vao bo loc, mot cho cho ca man Danh sach lan tep Excel. THUAN."""
	tt = trang_thai_theo_chip(chip)
	if tt is not None:
		loc["trang_thai"] = ["in", tt or [""]]
	return loc


# Anh Việt chốt 19/08/2026. Từ ngưỡng này trở lên thì thêm một cấp giám đốc.
# Một phiếu 50 nghìn tiền đá và một phiếu 50 triệu mua máy không nên đi cùng
# một đường.
NGUONG_GIAM_DOC = 2000000.0
NGUONG_MUA_VAT = 500000.0


# ============================================================ phép THUẦN
#
# Các hàm dưới đây không chạm vào Frappe, nên kiểm thử được không cần site.


def la_tam_ung(loai_nghiep_vu):
	"""Phiếu này là tạm ứng hay là chi phí. THUẦN."""
	return (loai_nghiep_vu or "").strip() == NV_TAM_UNG


def can_giam_doc_duyet(so_tien, nguong=NGUONG_GIAM_DOC):
	"""Số tiền này có phải qua cấp giám đốc không. THUẦN.

	Lấy mốc là LỚN HƠN HOẶC BẰNG ngưỡng. Đúng 2 triệu chẵn thì vẫn phải lên
	giám đốc: mốc tròn là mốc người ta hay bám vào để lách, nên để mốc nằm
	trong phần bị kiểm chứ không nằm ngoài.
	"""
	return flt(so_tien) >= flt(nguong)


def la_duyet_truoc(loai_nghiep_vu):
	"""Phiếu Duyệt chi trước (v871). THUẦN."""
	return (loai_nghiep_vu or "").strip() == NV_DUYET_TRUOC


def la_thuong(loai_nghiep_vu):
	"""Phiếu Thưởng nhân viên (v1041). THUẦN."""
	return (loai_nghiep_vu or "").strip() == NV_THUONG


def buoc_khi_gui(loai_nghiep_vu):
	"""Gửi duyệt thì phiếu rơi vào bước nào. THUẦN.

	Duyệt chi trước đi thẳng tới kế toán (anh Việt chốt 16/12/2026: chỉ kế
	toán duyệt). Thưởng nhân viên đi thẳng tới giám đốc (25/12/2026). Mọi loại khác qua mua hàng như cũ."""
	if la_thuong(loai_nghiep_vu):
		return TT_CHO_GIAM_DOC
	return TT_CHO_KE_TOAN if la_duyet_truoc(loai_nghiep_vu) else TT_CHO_DUYET


def ly_do_chan_duyet_truoc(phieu):
	"""Phiếu Duyệt chi trước có hợp lệ không. THUẦN. Trả câu chặn hoặc None.

	Máy soạn hồ sơ chi thẳng cho MỘT nhà cung cấp, chuyển khoản, nên phiếu
	phải nói rõ trả cho ai. Khoản đã có hoá đơn VAT thì không còn là chi trước."""
	p = phieu or {}
	if (p.get("hinh_thuc") or "").strip() != HT_NCC or not (p.get("nha_cung_cap") or "").strip():
		return "Duyệt chi trước là công ty trả thẳng cho nhà cung cấp: chọn Thanh toán cho nhà cung cấp và chọn nhà cung cấp (ví dụ Zalo, Shopee, Google)."
	if (p.get("phuong_thuc") or "").strip() != PT_CHUYEN_KHOAN:
		return "Duyệt chi trước chỉ đi chuyển khoản từ tài khoản công ty."
	if (p.get("thuoc_tam_ung") or "").strip() or (p.get("yeu_cau_phat_sinh") or "").strip():
		return "Duyệt chi trước không gắn tạm ứng hay YCPS. Bỏ hai ô đó đi."
	if co_hoa_don_vat(p):
		return "Khoản đã có hoá đơn VAT thì không phải chi trước. Đổi Loại nghiệp vụ sang Chi phí."
	return None


def mau_tu_phieu(phieu):
	"""Rút phần dùng lại được của một phiếu để làm mẫu (v871). THUẦN.

	Không giữ ngày, tệp, số hoá đơn hay số tài khoản: số tài khoản đọc lại từ
	nhà cung cấp mỗi lần lập, mẫu cũ không được giữ một số tài khoản đã đổi."""
	p = phieu or {}
	return {
		"loai_nghiep_vu": (p.get("loai_nghiep_vu") or "").strip() or NV_CHI_PHI,
		"hinh_thuc": (p.get("hinh_thuc") or "").strip(),
		"nha_cung_cap": (p.get("nha_cung_cap") or "").strip(),
		"phuong_thuc": (p.get("phuong_thuc") or "").strip(),
		"dien_giai": (p.get("dien_giai") or "").strip(),
		"cac_khoan": [{
			"noi_dung": (d.get("noi_dung") or "").strip(),
			"so_tien": flt(d.get("so_tien")),
			"phan_loai": (d.get("phan_loai") or "").strip(),
			"loai_chung_tu": (d.get("loai_chung_tu") or "").strip(),
		} for d in cac_dong(p)][:50],
	}


def buoc_ke_tiep(so_tien, loai_nghiep_vu=None, nguong=NGUONG_GIAM_DOC):
	"""Duyệt xong ở bước mua hàng thì rơi vào đâu. THUẦN."""
	return TT_CHO_GIAM_DOC if (loai_nghiep_vu or "").strip() == "Tạm ứng" and can_giam_doc_duyet(so_tien, nguong) else TT_CHO_KE_TOAN


def tien_phieu(phieu):
	"""Số tiền thật của một phiếu, dù là phiếu cũ hay phiếu mới. THUẦN.

	Vì sao phải có hàm này chứ không đọc thẳng một trường
	------------------------------------------------------
	Đổi sang bảng kê nhiều dòng đẻ ra một cái bẫy im lặng: `so_tien` trên
	phiếu cha vẫn còn đó, nhưng phiếu lập từ 20/08/2026 để nó bằng 0 vì tiền
	đã nằm ở các dòng. Bất kỳ chỗ nào còn đọc `so_tien` sẽ thấy 0.

	Chỗ nguy nhất là `buoc_ke_tiep`: đọc 0 thì MỌI phiếu mới, dù 50 triệu,
	đều rơi thẳng xuống kế toán và không bao giờ qua tay giám đốc. Không báo
	lỗi gì cả, phiếu vẫn chạy trơn tru, và cấp duyệt biến mất trong im lặng.

	Nên gom về một hàm: có bảng kê thì cộng bảng kê, không có thì mới đọc
	trường cũ.
	"""
	tong = cong_bang_ke(phieu)
	if tong > 0:
		return tong
	p = phieu or {}
	return flt(p.get("tong_tien")) or flt(p.get("so_tien"))


def tk_goi_y(phan_loai, chung_tu_thue):
	"""Tài khoản chi phí gợi ý cho phiếu này. THUẦN.

	Trả về số hiệu tài khoản, hoặc None nếu không gợi ý được.

	Không có hoá đơn GTGT thì khoản đó không được trừ khi quyết toán thuế
	TNDN, nên gợi ý thẳng 6429 bất kể phân loại là gì. Chị Dung sửa được:
	có những khoản mua của hộ kinh doanh dưới ngưỡng vẫn được trừ nếu lập
	bảng kê, nên đây là gợi ý chứ không phải luật.
	"""
	if (chung_tu_thue or "").strip() == CT_KHONG_VAT:
		return TK_KHONG_HOA_DON
	return TK_THEO_PHAN_LOAI.get((phan_loai or "").strip())


def can_chon_ncc(hinh_thuc, chung_tu_thue):
	"""Phiếu này có bắt buộc chọn nhà cung cấp không. THUẦN.

	Đây là chỗ bản mô tả ban đầu hở. Mô tả chỉ mở ô chọn nhà cung cấp ở
	nhánh "Thanh toán cho nhà cung cấp". Nhưng khi bạn nhân viên bỏ tiền túi
	mua VÀ lấy hoá đơn VAT mang tên Vagabond, thì hoá đơn đó là của NGƯỜI
	BÁN còn tiền thì trả lại cho NHÂN VIÊN: hai đối tượng khác nhau trên
	cùng một phiếu.

	Thiếu nhà cung cấp thì không lập được hoá đơn mua hàng, mà không có hoá
	đơn mua hàng thì khoản đó không lên bảng kê mua vào 01-2/GTGT và thuế
	đầu vào không khấu trừ được.
	"""
	return (
		(hinh_thuc or "").strip() == HT_NCC
		or (chung_tu_thue or "").strip() == CT_CO_VAT
	)


# ==================================================== bảng kê nhiều dòng
#
# Anh Việt 19/08/2026: *"Hiện tại hệ thống đang là 1 phiếu = 1 khoản chi.
# Việc này quá mất thời gian. Em hãy cấu trúc lại theo dạng Master-Detail
# (1 phiếu = Nhiều khoản chi)."*
#
# Bộ phận mua hàng đi chợ một buổi về có mười mấy hoá đơn lẻ. Trước hôm nay
# đó là mười mấy phiếu, mỗi phiếu gõ lại đúng một bộ tên tài khoản, số tài
# khoản, ngân hàng giống hệt nhau, rồi Uyên duyệt mười mấy lần.


def cac_dong(phieu):
	"""Bảng kê của phiếu, luôn trả về list. THUẦN.

	Nhận cả dict lẫn Document, và cả trường hợp chưa có dòng nào.
	"""
	p = phieu or {}
	ds = p.get("cac_khoan") if hasattr(p, "get") else None
	if not ds:
		return []
	ra = []
	for d in ds:
		ra.append(d if isinstance(d, dict) else (d.as_dict() if hasattr(d, "as_dict") else dict(d)))
	return ra


def cong_bang_ke(phieu):
	"""Tổng tiền của phiếu, cộng từ bảng kê. THUẦN.

	Đây là con số DUY NHẤT được dùng để so với ngưỡng giám đốc duyệt. Màn
	hình có tự cộng để hiện cho người gõ thấy ngay, nhưng số đó không bao giờ
	được tin (QT-19): sửa một dòng trong công cụ nhà phát triển của trình
	duyệt là hạ được một phiếu 50 triệu xuống dưới ngưỡng 2 triệu và đi thẳng
	qua mặt giám đốc.
	"""
	return sum(flt(d.get("so_tien")) for d in cac_dong(phieu))


def thieu_gi_dong(dong, so_thu_tu, la_hd_vat=False, phai_co_tep=False, co_tep=True):
	"""Một dòng bảng kê còn thiếu gì. THUẦN.

	`la_hd_vat` và `phai_co_tep` đọc từ Danh mục loại chứng từ chứ không so
	chuỗi với chữ "Hoá đơn VAT", vì đổi tên một dòng danh mục thì không được
	phép làm im lặng tắt mất ba ô hoá đơn. Xem `vagabond_loai_chung_tu.py`.
	"""
	d = dong or {}
	stt = "Khoản %s" % so_thu_tu
	thieu = []

	if not (d.get("noi_dung") or "").strip():
		thieu.append("%s: chưa ghi nội dung chi" % stt)
	if flt(d.get("so_tien")) <= 0:
		thieu.append("%s: số tiền phải lớn hơn 0" % stt)

	pl = (d.get("phan_loai") or "").strip()
	if not pl:
		thieu.append("%s: chưa chọn phân loại chi phí" % stt)
	elif pl not in TK_THEO_PHAN_LOAI and pl not in PL_TAM_UNG:
		thieu.append("%s: phân loại \"%s\" không nằm trong danh mục" % (stt, pl))

	if not (d.get("loai_chung_tu") or "").strip():
		thieu.append("%s: chưa chọn loại chứng từ" % stt)

	if la_hd_vat:
		if not (d.get("so_hoa_don") or "").strip():
			thieu.append("%s: hoá đơn VAT thì phải có số hoá đơn" % stt)
		if not d.get("ngay_hoa_don"):
			thieu.append("%s: hoá đơn VAT thì phải có ngày hoá đơn" % stt)
		if not (d.get("mst") or "").strip():
			thieu.append("%s: hoá đơn VAT thì phải có mã số thuế người bán" % stt)

	if phai_co_tep and not co_tep:
		thieu.append("%s: loại chứng từ này bắt buộc đính kèm tệp" % stt)

	return thieu


def can_tru_tam_ung(tien_tam_ung, da_hoan_ung):
	"""Còn nợ bao nhiêu sau khi cấn trừ. THUẦN.

	Trả về (con_no, cong_ty_no_lai, cau_nhac).

	CỐ Ý KHÔNG chặn khi hoàn ứng vượt tạm ứng. Nhân viên ứng 2 triệu rồi
	tiêu 2 triệu 3 là chuyện bình thường ngoài đời, và lúc đó công ty nợ lại
	họ 300 nghìn. Chặn ở đây là bắt người ta khai gian cho khớp con số, mà
	một khi đã khai gian một lần thì cả bảng cấn trừ không còn dùng được.
	"""
	ung = flt(tien_tam_ung)
	hoan = flt(da_hoan_ung)
	con = ung - hoan
	if con > 0.5:
		return con, 0.0, "Còn %s đ chưa hoàn ứng." % _tien(con)
	if con < -0.5:
		return 0.0, -con, "Đã tiêu vượt tạm ứng %s đ, công ty trả lại phần này." % _tien(-con)
	return 0.0, 0.0, "Đã hoàn ứng đủ."


def _tien(v):
	"""Số tiền cho người Việt đọc. THUẦN."""
	try:
		return "{:,.0f}".format(flt(v)).replace(",", ".")
	except Exception:
		return str(v)


def thieu_gi(phieu):
	"""Phiếu còn thiếu những gì trước khi gửi đi duyệt. THUẦN.

	`phieu` là dict. Trả về danh sách câu tiếng Việt, rỗng nghĩa là đủ.

	Gom hết vào một hàm thuần thay vì rải `frappe.throw` khắp nơi: như vậy
	màn hình nhắc được CẢ danh sách còn thiếu trong một lần, thay vì người
	lập sửa một cái rồi bấm lại mới biết còn thiếu cái nữa.
	"""
	p = phieu or {}
	if la_thuong(p.get("loai_nghiep_vu")):
		from vagabond import ttnb_thuong
		return ttnb_thuong.thieu(dict(p, cac_khoan=cac_dong(p)))
	thieu = []
	dm = p.get("_dm_chung_tu") or {}

	if not p.get("ngay_can_tt"):
		thieu.append("Ngày cần thanh toán")

	nv = (p.get("loai_nghiep_vu") or "").strip()
	if nv not in LOAI_NGHIEP_VU:
		thieu.append("Loại nghiệp vụ")

	# Bảng kê. Từ 20/08/2026 đây mới là chỗ chứa nội dung, số tiền, phân loại
	# và hoá đơn; các trường cùng tên trên phiếu cha chỉ còn để đọc phiếu cũ.
	ds = cac_dong(p)
	if not ds:
		thieu.append("Bảng kê chưa có khoản chi nào, vui lòng bấm Thêm khoản chi")
	for i, d in enumerate(ds, 1):
		mo = dm.get((d.get("loai_chung_tu") or "").strip()) or {}
		thieu.extend(
			thieu_gi_dong(
				d, i,
				la_hd_vat=bool(mo.get("la_hoa_don_vat")),
				phai_co_tep=bool(mo.get("bat_buoc_tep")),
				co_tep=bool(d.get("_co_tep")),
			)
		)

	ht = (p.get("hinh_thuc") or "").strip()
	if ht not in (HT_NHAN_VIEN, HT_NCC):
		thieu.append("Hình thức thụ hưởng")

	# Có hoá đơn VAT thì phải gắn được người bán, nếu không thì tờ hoá đơn
	# không lên bảng kê mua vào được. Trước đây đọc cờ trên phiếu; nay đọc
	# từ CÁC DÒNG, vì một phiếu giờ có thể vừa có dòng có hoá đơn vừa không.
	if co_hoa_don_vat(p) and ht == HT_NCC and not (p.get("nha_cung_cap") or "").strip():
		thieu.append(
			"Nhà cung cấp (hoá đơn VAT phải gắn người bán thì mới lên được "
			"bảng kê mua vào)"
		)

	if (p.get("phuong_thuc") or "").strip() == PT_CHUYEN_KHOAN:
		for o, ten in (
			("ten_tk", "Tên chủ tài khoản"),
			("so_tk", "Số tài khoản"),
			("ngan_hang", "Ngân hàng"),
		):
			if not (p.get(o) or "").strip():
				thieu.append(ten)

	return thieu


def co_hoa_don_vat(phieu):
	"""Phiếu có ít nhất một dòng mang hoá đơn VAT không. THUẦN.

	Đọc theo CỜ của Danh mục loại chứng từ, truyền vào qua `_dm_chung_tu`.
	Không so chuỗi với chữ "Hoá đơn VAT": xem lý do trong
	`vagabond_loai_chung_tu.py`.
	"""
	p = phieu or {}
	dm = p.get("_dm_chung_tu") or {}
	for d in cac_dong(p):
		if (dm.get((d.get("loai_chung_tu") or "").strip()) or {}).get("la_hoa_don_vat"):
			return True
	return False


def ly_do_chan_vat(phieu):
	"""#317: một chứng từ một phiếu, tổng từ bảng kê, không tin tổng gửi lên."""
	p = phieu or {}
	nv = (p.get("loai_nghiep_vu") or "").strip()
	if la_duyet_truoc(nv):
		# v871: anh Việt chọn miễn trần 500.000 đ; chưa có biên nhận lúc đề nghị.
		return None
	tien = tien_phieu(p)
	if la_tam_ung(nv):
		if tien > NGUONG_MUA_VAT and not p.get("_ycps_hop_le"):
			return "Tạm ứng trên 500.000 phải chọn Yêu cầu mua hàng phát sinh (YCPS) hợp lệ."
		return None
	if nv not in (NV_CHI_PHI, NV_HOAN_UNG):
		return None
	if tien > NGUONG_MUA_VAT and not (nv == NV_HOAN_UNG and (p.get("_ycps_ke_thua") or p.get("_hoan_ung_cu"))):
		return "Hoá đơn trên 500.000 không đi thanh toán nội bộ. Lập Yêu cầu mua hàng phát sinh (YCPS) rồi thanh toán qua phiếu chi APP."
	dong = cac_dong(p)
	# Cùng số nhưng khác người bán/ngày vẫn là hai chứng từ khác nhau.
	chung_tu = {(str(d.get("so_hoa_don") or "").strip(),
		str(d.get("mst") or "").strip(), str(d.get("ngay_hoa_don") or "")[:10]) for d in dong}
	if len(chung_tu) > 1:
		return "Mỗi hoá đơn một phiếu, tách phiếu ra."
	if not co_hoa_don_vat(p) and (p.get("_so_tep_phieu") or 0) < 1:
		return "Mỗi phiếu không hoá đơn VAT phải đính kèm biên nhận (có thể gồm nhiều ảnh của cùng một biên nhận). Mỗi hoá đơn một phiếu, tách phiếu ra."
	return None


def ly_do_chan(phieu):
	"""Phiếu này có bị chặn thẳng không, và vì sao. THUẦN.

	Khác `thieu_gi` ở chỗ: thiếu thì bổ sung là xong, còn bị chặn thì phải
	đi đường khác. Trả về câu giải thích, hoặc None nếu không chặn.
	"""
	p = phieu or {}
	if la_duyet_truoc(p.get("loai_nghiep_vu")):
		chan = ly_do_chan_duyet_truoc(p)
		if chan:
			return chan
	if p.get("_ap_quy_tac_317"):
		chan = ly_do_chan_vat(p)
		if chan:
			return chan
	# Soi TỪNG DÒNG, không soi trường phan_loai trên phiếu cha nữa. Một phiếu
	# mười dòng mà dòng thứ bảy là cái máy đánh trứng thì vẫn phải chặn, chứ
	# không phải chỉ chặn khi cả phiếu là tài sản cố định.
	for i, d in enumerate(cac_dong(p), 1):
		if (d.get("phan_loai") or "").strip() in CHAN_TSCD:
			return (
				"Khoản %s là tài sản cố định nên không đi đường đề nghị chi lặt vặt được. Tài sản cố định cần đơn mua hàng, cần theo dõi khấu hao và cần hồ sơ tài sản, nhét vào một phiếu hoàn tiền là mất cả ba. Anh chị vui lòng tách khoản đó ra và lập Đơn mua hàng, hoặc nhắn Thu mua để Thu mua lập." % i
			)
	if la_tam_ung((p.get("loai_nghiep_vu") or "")) and co_hoa_don_vat(p):
		return (
			"Tạm ứng thì chưa phát sinh chi phí nên chưa có hoá đơn VAT. Nếu đã có hoá đơn rồi thì đây là khoản hoàn ứng chứ không phải tạm ứng, anh chị vui lòng đổi Loại nghiệp vụ."
		)
	# Hoàn ứng thì phải nói rõ hoàn cho lần tạm ứng nào, nếu không thì bảng
	# cấn trừ không bao giờ khớp và không ai biết nhân viên còn nợ bao nhiêu.
	nv = (p.get("loai_nghiep_vu") or "").strip()
	if nv == NV_HOAN_UNG and not (p.get("thuoc_tam_ung") or "").strip():
		return (
			'Phiếu hoàn ứng phải chỉ rõ nó hoàn cho lần tạm ứng nào. Vui lòng bấm ô "Thuộc mã Tạm ứng" rồi chọn phiếu tạm ứng của anh chị. Nếu khoản này không phải hoàn ứng thì đổi Loại nghiệp vụ sang Chi phí.'
		)
	if nv != NV_HOAN_UNG and (p.get("thuoc_tam_ung") or "").strip():
		return (
			"Chỉ phiếu Hoàn ứng mới gắn được vào một mã tạm ứng. Anh chị đổi Loại nghiệp vụ sang Hoàn ứng, hoặc bỏ ô Thuộc mã Tạm ứng đi."
		)
	return None


def khoa_trung_hoa_don(mst, so_hoa_don, ngay_hoa_don):
	"""Khoá nhận dạng một tờ hoá đơn. THUẦN.

	Ba yếu tố: mã số thuế người bán, số hoá đơn, ngày hoá đơn. Cùng bộ ba
	này là cùng một tờ.

	Bỏ dấu cách và đưa về chữ hoa để "HD 0123" và "hd0123" không lọt thành
	hai tờ khác nhau.
	"""
	if not (so_hoa_don or "").strip():
		return None
	sach = lambda x: "".join((x or "").split()).upper()
	return "%s|%s|%s" % (sach(mst), sach(so_hoa_don), getdate(ngay_hoa_don) if ngay_hoa_don else "")


def duoc_duyet_khong(trang_thai, vai_nguoi_bam, la_nguoi_lap, kin=False):
	"""Người này có được bấm duyệt ở bước hiện tại không. THUẦN.

	Trả về (được, lý do nếu không được).

	Hai luật cứng, lấy nguyên từ `ho_so_tt.py` vì chúng đã đúng ở đó:
	duyệt phải đúng thứ tự không nhảy cóc, và người lập không tự duyệt phiếu
	của chính mình. kin: phiếu lương, thưởng thì chỉ giám đốc và kế toán trưởng giữ bước (luong_kin).
	"""
	vai = set(vai_nguoi_bam or [])
	can = {
		TT_CHO_DUYET: VAI_DUYET,
		TT_CHO_GIAM_DOC: VAI_GIAM_DOC,
		TT_CHO_KE_TOAN: VAI_KE_TOAN,
	}.get(trang_thai)
	if kin and can:
		can = luong_kin.vai_buoc(can, trang_thai)

	if not can:
		return False, "Phiếu đang ở trạng thái %s nên không có gì để duyệt." % (
			NHAN_TRANG_THAI.get(trang_thai) or trang_thai
		)
	if not (vai & can):
		return False, "Bước này cần vai %s." % " hoặc ".join(sorted(can))
	# System Manager là anh Việt, cho tự duyệt vì không còn ai trên nữa.
	if la_nguoi_lap and "System Manager" not in vai:
		return False, "Người lập phiếu không tự duyệt phiếu của chính mình được."
	return True, ""


def loai_ho_so_tt(hinh_thuc, chung_tu_thue):
	"""Đề nghị này đổ sang Hồ sơ thanh toán loại nào. THUẦN.

	Ba loại của `ho_so_tt.py`, chép lại đúng ý nghĩa gốc ở đó:
	    NCC         công ty nợ nhà cung cấp, trả thẳng cho họ
	    Hoan ung HD nhân viên đã ứng tiền mua hàng CÓ hoá đơn
	    Hoan ung    khoản lẻ KHÔNG hoá đơn
	"""
	if (hinh_thuc or "").strip() == HT_NCC:
		return "NCC"
	if (chung_tu_thue or "").strip() == CT_CO_VAT:
		return "Hoan ung HD"
	return "Hoan ung"


# ========================================================= chạm vào hệ


def _vai(nguoi=None):
	"""Tập vai của một người."""
	return set(frappe.get_roles(nguoi or frappe.session.user))


def _so_tep(ma_phieu):
	"""Đếm tệp đã đính vào phiếu.

	Đếm thẳng bảng File chứ không tin vào trường Attach trên phiếu: trường
	Attach thì người lập đính rồi gỡ ra vẫn lưu được. Cách này lấy nguyên từ
	`hoan_tien.chan_thieu_uy_nhiem_chi`, đã chạy đúng ở đó.
	"""
	return frappe.db.count("File", {"attached_to_doctype": DT, "attached_to_name": ma_phieu})


def _tk_lan_truoc(nguoi):
	"""Tài khoản ngân hàng người này khai ở phiếu gần nhất.

	Anh Việt chốt 19/08/2026 dùng cách này thay vì hồ sơ Employee, vì site
	chưa cài HRMS nên doctype Employee đang có 0 bản ghi, không có số tài
	khoản nhân viên nào để mà lấy.

	Lần đầu gõ tay, từ lần sau máy tự điền. Cùng cơ chế với gợi ý tài khoản
	trong luồng hoàn tiền khách.
	"""
	cu = frappe.db.get_value(
		DT,
		{"nguoi_tao": nguoi, "so_tk": ["is", "set"]},
		["ten_tk", "so_tk", "ngan_hang"],
		as_dict=True,
		order_by="creation desc",
	)
	return {k: v for k, v in (cu or {}).items() if v}


def _tk_nha_cung_cap(ma_ncc):
	"""Tài khoản ngân hàng của nhà cung cấp.

	ERPNext để tài khoản ngân hàng ở doctype riêng là `Bank Account`, KHÔNG
	để trên hồ sơ Supplier. Site đang có 132 bản ghi gắn với nhà cung cấp.
	Vì vậy `fetch_from` thuần của Frappe không lấy được, phải đọc bằng mã.
	"""
	if not ma_ncc:
		return {}
	tk = frappe.db.get_value(
		"Bank Account",
		{"party_type": "Supplier", "party": ma_ncc},
		["account_name", "bank_account_no", "bank"],
		as_dict=True,
		order_by="is_default desc, modified desc",
	)
	if not tk:
		return {}
	return {
		"ten_tk": tk.get("account_name") or "",
		"so_tk": tk.get("bank_account_no") or "",
		"ngan_hang": tk.get("bank") or "",
	}


def _ma_tk_theo_so_hieu(so_hieu, cong_ty=None):
	"""Đổi số hiệu tài khoản thành mã Account thật trên site.

	Bảng ánh xạ ghi số hiệu (6427) chứ không ghi mã đầy đủ ("6427 - Chi phí
	dịch vụ mua ngoài - TV): tên và hậu tố công ty thì ai đổi cũng được, còn
	số hiệu là thứ đã chốt theo Thông tư 99/2025.
	"""
	if not so_hieu:
		return None
	loc = {"account_number": so_hieu, "is_group": 0, "disabled": 0}
	if cong_ty:
		loc["company"] = cong_ty
	return frappe.db.get_value("Account", loc, "name")


DM_CT = "Vagabond Loai Chung Tu"

# Bộ khởi tạo danh mục loại chứng từ. Chỉ tạo khi thiếu, KHÔNG đè lên dòng
# kế toán đã sửa: danh mục này chị Dung tự thêm bớt được, và một lần deploy
# không được phép xoá công sức đó.
DM_CT_MAC_DINH = (
	# (tên, là hoá đơn VAT, bắt buộc tệp, thứ tự)
	("Hoá đơn VAT", 1, 1, 10),
	("Hoá đơn bán lẻ", 0, 1, 20),
	("Phiếu thu của người bán", 0, 1, 30),
	("Báo giá", 0, 1, 40),
	("Hợp đồng", 0, 1, 50),
	("Biên bản", 0, 1, 60),
	("Bảng kê không hoá đơn", 0, 0, 70),
	("Không có chứng từ", 0, 0, 80),
)


def dung_danh_muc_chung_tu():
	"""Tạo các dòng danh mục còn thiếu. LẶP LẠI ĐƯỢC, gọi bao nhiêu lần cũng được."""
	for ten, vat, tep, tt in DM_CT_MAC_DINH:
		if frappe.db.exists(DM_CT, ten):
			continue
		d = frappe.get_doc({
			"doctype": DM_CT, "ten": ten, "la_hoa_don_vat": vat,
			"bat_buoc_tep": tep, "dang_dung": 1, "thu_tu": tt,
		})
		d.flags.ignore_permissions = True
		d.insert(ignore_permissions=True)


def _dm_chung_tu():
	"""Ánh xạ tên loại chứng từ sang hai cờ của nó.

	Đọc một lần rồi truyền vào các hàm THUẦN qua khoá `_dm_chung_tu`, để
	`thieu_gi` và `ly_do_chan` vẫn kiểm thử được mà không cần site.
	"""
	ra = {}
	try:
		for r in frappe.get_all(
			DM_CT, fields=["name", "la_hoa_don_vat", "bat_buoc_tep"], limit_page_length=0
		):
			ra[r["name"]] = {
				"la_hoa_don_vat": cint(r.get("la_hoa_don_vat")),
				"bat_buoc_tep": cint(r.get("bat_buoc_tep")),
			}
	except Exception:
		frappe.log_error(frappe.get_traceback(), "de_nghi_chi: doc danh muc chung tu loi")
	return ra


def _kem_dm(doc):
	"""Bản dict của phiếu, có kèm danh mục chứng từ để các hàm THUẦN dùng."""
	d = doc.as_dict() if hasattr(doc, "as_dict") else dict(doc or {})
	d["_dm_chung_tu"] = _dm_chung_tu()
	return d


def trung_hoa_don(doc):
	"""Tờ hoá đơn này đã nằm ở phiếu khác hoặc hoá đơn mua nào chưa.

	Hai bạn cùng chụp một tờ bill, hoặc một người nộp lại lần hai sau khi bị
	trả lại. Trả về danh sách mã chứng từ đã có, rỗng nghĩa là chưa trùng.
	"""
	ma_minh = doc.get("name") or ""
	ds = cac_dong(doc)
	# Phiếu một dòng lập trước 20/08/2026 vẫn giữ hoá đơn trên phiếu cha, nên
	# vẫn phải soi. Bỏ nhánh này là mở lại đúng cái cửa mà hàm này sinh ra để
	# đóng, chỉ cho những tờ hoá đơn cũ.
	if not ds and (doc.get("so_hoa_don") or "").strip():
		ds = [{
			"mst": doc.get("mst"), "so_hoa_don": doc.get("so_hoa_don"),
			"ngay_hoa_don": doc.get("ngay_hoa_don"),
		}]

	da_co = []
	# Trùng NGAY TRONG một phiếu: hai bạn cùng chụp một tờ bill rồi cùng dán
	# vào một phiếu. Đây là ca mới sinh ra do đổi sang nhiều dòng, và không
	# một phép kiểm nào tra cơ sở dữ liệu bắt được nó.
	trong_phieu = {}
	for i, d in enumerate(ds, 1):
		khoa = khoa_trung_hoa_don(d.get("mst"), d.get("so_hoa_don"), d.get("ngay_hoa_don"))
		if not khoa:
			continue
		if khoa in trong_phieu:
			da_co.append("chính phiếu này, khoản %s và khoản %s" % (trong_phieu[khoa], i))
			continue
		trong_phieu[khoa] = i

		# Phiếu khác trên hệ.
		for k in frappe.get_all(
			"Vagabond De Nghi Chi Dong",
			filters={"so_hoa_don": d.get("so_hoa_don"), "parent": ["!=", ma_minh]},
			fields=["parent", "mst", "ngay_hoa_don"],
			limit_page_length=0,
		):
			if khoa_trung_hoa_don(k.get("mst"), d.get("so_hoa_don"), k.get("ngay_hoa_don")) != khoa:
				continue
			if frappe.db.get_value(DT, k["parent"], "trang_thai") == TT_TRA_LAI:
				continue
			da_co.append(k["parent"])

		# Phiếu cũ một dòng, hoá đơn còn nằm trên phiếu cha.
		for k in frappe.get_all(
			DT,
			filters={
				"so_hoa_don": d.get("so_hoa_don"),
				"trang_thai": ["!=", TT_TRA_LAI],
				"name": ["!=", ma_minh],
			},
			fields=["name", "mst", "ngay_hoa_don"],
			limit_page_length=0,
		):
			if khoa_trung_hoa_don(k.get("mst"), d.get("so_hoa_don"), k.get("ngay_hoa_don")) == khoa:
				da_co.append(k["name"])

		# Hoá đơn mua đã vào sổ.
		if doc.get("nha_cung_cap"):
			da_co += [
				h["name"]
				for h in frappe.get_all(
					PI,
					filters={
						"bill_no": d.get("so_hoa_don"),
						"supplier": doc.get("nha_cung_cap"),
						"docstatus": ["<", 2],
					},
					fields=["name"],
					limit_page_length=0,
				)
			]
	# Giữ thứ tự nhìn thấy, bỏ trùng lặp: một phiếu bị nhắc hai lần trong câu
	# báo lỗi thì người đọc tưởng là hai phiếu khác nhau.
	ra, thay = [], set()
	for x in da_co:
		if x not in thay:
			thay.add(x)
			ra.append(x)
	return ra


def _doc_ycps_317(ma):
	"""Thiếu DocType/phiếu trả None; không che module hỏng của phiếu còn tồn tại."""
	if not ma or not frappe.db.exists("DocType", "RnD Purchase Request"):
		return None
	try:
		if not frappe.db.exists("RnD Purchase Request", ma):
			return None
		return frappe.get_doc("RnD Purchase Request", ma)
	except frappe.DoesNotExistError:
		return None


def _trang_thai_ycps_317(ma):
	"""Đọc nhẹ cho danh sách tạm ứng, không nạp controller và bảng con."""
	if not ma or not frappe.db.exists("DocType", "RnD Purchase Request"):
		return None
	try:
		return frappe.db.get_value("RnD Purchase Request", ma,
			["trang_thai", "docstatus"], as_dict=True)
	except frappe.DoesNotExistError:
		return None


def _ycps_hop_le_317(yc):
	return bool(yc and yc.get("docstatus") != 2 and yc.get("trang_thai") not in ("Huỷ", "Hủy"))


def _phieu_kiem_317(doc, gui=False, chi_xem=False):
	"""Context từ DB, không nhận cờ miễn trần/phiếu cũ từ máy khách.

	chi_xem: mở phiếu ra đọc thì không soát biên nhận. Biên nhận hỏng vẫn phải
	xem được phiếu để biết mà trả lại hoặc huỷ.
	"""
	p = _kem_dm(doc)
	cu = None if doc.is_new() else frappe.db.get_value(DT, doc.name,
		["quy_tac_317", "trang_thai"], as_dict=True)
	ap = doc.is_new() or gui or bool((cu or {}).get("quy_tac_317"))
	if cu and cu.get("trang_thai") in (TT_NHAP, TT_TRA_LAI) and doc.trang_thai != cu.get("trang_thai"):
		ap = True
	p["_ycps_hop_le"] = False
	p["_ycps_ke_thua"] = False
	p["_hoan_ung_cu"] = False
	p["_ap_quy_tac_317"] = ap
	doc.quy_tac_317 = 1 if ap else 0
	if not ap:
		return p
	ma = str(doc.get("yeu_cau_phat_sinh") or "").strip()
	if doc.get("loai_nghiep_vu") == NV_HOAN_UNG:
		tu = frappe.db.get_value(DT, doc.get("thuoc_tam_ung"),
			["nguoi_tao", "loai_nghiep_vu", "trang_thai", "yeu_cau_phat_sinh", "quy_tac_317"], as_dict=True) or {}
		ma = tu.get("yeu_cau_phat_sinh") if (tu.get("nguoi_tao") == doc.nguoi_tao
			and la_tam_ung(tu.get("loai_nghiep_vu")) and tu.get("trang_thai") == TT_DA_CHI) else None
		p["_hoan_ung_cu"] = bool(tu and tu.get("nguoi_tao") == doc.nguoi_tao
			and la_tam_ung(tu.get("loai_nghiep_vu")) and tu.get("trang_thai") == TT_DA_CHI
			and not tu.get("yeu_cau_phat_sinh")
			and (not tu.get("quy_tac_317") or tien_phieu(frappe.get_doc(DT, doc.get("thuoc_tam_ung"))) <= NGUONG_MUA_VAT))
		if ma and not _ycps_hop_le_317(_doc_ycps_317(ma)):
			ma = str(doc.get("yeu_cau_phat_sinh") or "").strip() or None
		doc.yeu_cau_phat_sinh = ma
	elif not la_tam_ung(doc.get("loai_nghiep_vu")):
		ma = None
		doc.yeu_cau_phat_sinh = None
	if ma:
		yc = _doc_ycps_317(ma)
		if yc and yc.owner != doc.nguoi_tao and yc.get("nguoi_yeu_cau") != doc.nguoi_tao and not frappe.has_permission("RnD Purchase Request", "read", doc=yc, user=doc.nguoi_tao):
			frappe.throw("Chỉ được chọn YCPS của mình hoặc YCPS đã được cấp quyền đọc.", frappe.PermissionError)
		p["_ycps_hop_le"] = _ycps_hop_le_317(yc)
		p["_ycps_ke_thua"] = bool(p["_ycps_hop_le"] and doc.get("loai_nghiep_vu") == NV_HOAN_UNG)
	tep_cu = set()
	if not doc.is_new():
		for dong_cu in cac_dong(frappe.get_doc(DT, doc.name)):
			tep_cu.update(tep_dinh_kem.doc_ds(dong_cu.get("tep")))
	tep = set()
	for d in cac_dong(doc):
		tep.update(tep_dinh_kem.doc_ds(d.get("tep")))
	if not doc.is_new():
		tep.update(frappe.get_all("File", filters={"attached_to_doctype": DT,
			"attached_to_name": doc.name}, pluck="file_url", limit_page_length=0))
	# Trả lại và huỷ là đường ra của phiếu có biên nhận hỏng, không soát lại biên
	# nhận đã nằm sẵn trong phiếu. Gửi duyệt lại (gui) thì soát đủ.
	dung_lai = not gui and doc.get("trang_thai") in (TT_TRA_LAI, TT_HUY)
	for url in tep:
		if chi_xem or (dung_lai and url in tep_cu):
			continue
		f = tep_dinh_kem.dong_tep(url, DT, None if doc.is_new() else doc.name)
		if not f or (f.attached_to_name and (f.attached_to_name != doc.name or f.attached_to_doctype != DT)):
			frappe.throw("Biên nhận không tồn tại hoặc thuộc chứng từ khác. Chọn lại tệp.")
		if url not in tep_cu and not f.attached_to_name and f.owner != frappe.session.user and "System Manager" not in _vai():
			frappe.throw("Chỉ người tải biên nhận được dùng tệp này.")
	p["_so_tep_phieu"] = len(tep)
	return p


_LE_GIAY = re.compile(r"^(\d{4}-\d\d-\d\d \d\d:\d\d:\d\d)\.\d+$")
# Ô chỉ các bước trong app (gửi, duyệt, trả lại, huỷ, đối soát) được ghi.
O_MAY = (
	"trang_thai", "nguoi_tao", "gui_luc", "duyet_boi", "duyet_luc", "gd_boi", "gd_luc", "kt_boi", "kt_luc",
	"tra_lai_boi", "tra_lai_luc", "ly_do_tra_lai", "ma_gd", "ngay_da_chi", "ho_so_tt", "noi_dung_ck",
	"huy_boi", "ten_nguoi_huy", "huy_luc", "ly_do_huy", "thang_luong",
)
# Ô người duyệt đã xem khi duyệt: tiền gì, bao nhiêu, trả cho ai.
O_DA_DUYET = (
	"loai_nghiep_vu", "company", "hinh_thuc", "phuong_thuc", "nha_cung_cap", "ten_tk", "so_tk", "ngan_hang",
	"thuoc_tam_ung", "yeu_cau_phat_sinh", "ngay_su_kien", "dien_giai",
)
O_DONG_DA_DUYET = (
	"nhan_vien", "noi_dung", "so_tien", "phan_loai", "loai_chung_tu", "so_hoa_don", "ngay_hoa_don", "mst", "tep",
)


def _dau_o(v):
	"""Giá trị một ô để so cũ với mới. THUẦN. Màn Desk gửi lại ngày giờ dạng chữ, có khi rụng phần lẻ của giây."""
	return _LE_GIAY.sub(r"\1", str("" if v is None else v).strip())


def o_bi_doi(cu, moi, o):
	"""Những ô khác nhau giữa bản đã lưu và bản sắp lưu. THUẦN."""
	return [k for k in o if _dau_o(cu.get(k)) != _dau_o(moi.get(k))]


def _dau_dong(phieu):
	return [[_dau_o(flt(d.get(k)) if k == "so_tien" else d.get(k)) for k in O_DONG_DA_DUYET]
		for d in phieu.get("cac_khoan") or []]


def ly_do_chan_sua_thang(cu, moi, nguoi, vai):
	"""Vì sao không cho lưu thẳng phiếu này, "" nếu được. THUẦN.

	Quyền doctype cho người lập ghi phiếu của mình, để phiếu Nháp và phiếu bị trả lại sửa được. Cờ "chỉ đọc"
	trên ô chỉ có tác dụng ở màn hình: gọi thẳng API thì người lập tự đặt được phiếu thành đã duyệt, hoặc nâng
	số tiền sau khi đã duyệt. cu là None khi phiếu mới."""
	if cu is None:
		if (moi.get("trang_thai") or TT_NHAP) != TT_NHAP:
			return "Phiếu mới phải là Nháp. Lập phiếu rồi bấm Gửi duyệt."
		if (moi.get("nguoi_tao") or nguoi) != nguoi:
			return "Người lập phiếu phải là người đang đăng nhập."
		if o_bi_doi({}, moi, [k for k in O_MAY if k not in ("trang_thai", "nguoi_tao")]):
			return "Phiếu mới chưa thể có dấu duyệt, trả lại, huỷ hoặc đã chi."
		return ""
	if o_bi_doi(cu, moi, O_MAY):
		return "Trạng thái và dấu duyệt của phiếu chỉ đổi bằng nút trên màn Thanh toán nội bộ."
	if (cu.get("trang_thai") or TT_NHAP) in (TT_NHAP, TT_TRA_LAI):
		return ""
	if cu.get("nguoi_tao") != nguoi and set(vai or []) & (VAI_DUYET | VAI_GIAM_DOC | VAI_KE_TOAN):
		return ""
	if o_bi_doi(cu, moi, O_DA_DUYET) or _dau_dong(cu) != _dau_dong(moi):
		if cu.get("trang_thai") in (TT_CHO_DUYET, TT_CHO_GIAM_DOC, TT_CHO_KE_TOAN):
			return "Phiếu đã gửi duyệt nên không sửa được. Nhờ người duyệt bấm Trả lại rồi sửa."
		return "Phiếu đã xong nên không sửa được. Cần đổi thì nhờ giám đốc huỷ rồi lập phiếu mới."
	return ""


def truoc_khi_luu(doc, method=None):
	"""Điền hộ những gì điền được, và chặn những gì phải chặn. Gọi từ before_validate."""
	if not doc.get("nguoi_tao"):
		doc.nguoi_tao = frappe.session.user
	if not doc.get("trang_thai"):
		doc.trang_thai = TT_NHAP
	# Soát TRƯỚC khi máy điền hộ ô nào, để so đúng cái người gửi lên với cái đã lưu.
	if not doc.flags.vgb_buoc_ttnb:
		chan = ly_do_chan_sua_thang(None if doc.is_new() else frappe.get_doc(DT, doc.name), doc,
			frappe.session.user, _vai())
		if chan:
			frappe.throw(chan, frappe.PermissionError)
	cu = None if doc.is_new() else frappe.db.get_value(DT, doc.name, ["loai_nghiep_vu", "may_doc"], as_dict=True)
	thuong = la_thuong(doc.get("loai_nghiep_vu"))
	if thuong or la_thuong((cu or {}).get("loai_nghiep_vu")):
		from vagabond import ttnb_thuong
		ttnb_thuong.truoc_khi_luu(doc)
	# Kết quả đọc chứng từ là căn cứ máy soát đạt: chỉ máy chủ ghi.
	if not doc.flags.vgb_may_doc:
		doc.may_doc = (cu or {}).get("may_doc")

	chan = ly_do_chan(_phieu_kiem_317(doc))
	if chan:
		frappe.throw(chan)

	# TỔNG TIỀN CỘNG LẠI Ở ĐÂY, mỗi lần lưu, không nhận số từ màn hình.
	#
	# Đây là con số quyết định phiếu có phải lên giám đốc duyệt hay không.
	# Nhận số của máy khách thì sửa một dòng trong công cụ nhà phát triển của
	# trình duyệt là hạ được phiếu 50 triệu xuống dưới ngưỡng 2 triệu và đi
	# thẳng qua mặt giám đốc. Đúng tinh thần QT-19.
	doc.tong_tien = cong_bang_ke(doc)
	# Soi guong sang truong `so_tien` cu.
	#
	# Hai ly do, va ly do thu hai moi la ly do that. Mot: truong do dang la
	# bat buoc trong doctype, khong dien thi khong luu duoc phieu nao ca - da
	# vap that tren site ngay 20/08/2026 voi MandatoryError. Hai: van con the
	# co doan ma nao do doc `so_tien` ma em chua tim ra het; de no bang 0 thi
	# doan ay doc ra 0 va im lang tinh sai. Ghi dung so vao day thi du co bo
	# sot cho nao, cho do van doc ra con so dung.
	#
	# Van KHONG duoc dung `so_tien` de quyet dinh gi ca: moi phep quyet dinh
	# di qua `tien_phieu()`. Day chi la ban sao cho an toan.
	if doc.tong_tien:
		doc.so_tien = doc.tong_tien

	dm = _dm_chung_tu()
	dct = la_duyet_truoc(doc.get("loai_nghiep_vu"))
	for d in doc.get("cac_khoan") or []:
		if dct and not (d.get("loai_chung_tu") or "").strip() and CT_DUYET_TRUOC in dm:
			d.loai_chung_tu = CT_DUYET_TRUOC
		mo = dm.get((d.get("loai_chung_tu") or "").strip()) or {}
		# Tài khoản chi phí của TỪNG DÒNG. Chỉ điền khi kế toán chưa tự chọn:
		# đè lên lựa chọn của chị Dung là lỗi nặng hơn hẳn việc để trống.
		if not d.get("tk_chi_phi"):
			ma = _ma_tk_theo_so_hieu(
				tk_goi_y(
					d.get("phan_loai"),
					CT_CO_VAT if mo.get("la_hoa_don_vat") else CT_KHONG_VAT,
				),
				doc.get("company"),
			)
			if ma:
				d.tk_chi_phi = ma
		# Dòng không phải hoá đơn VAT thì ba ô hoá đơn phải sạch. Người lập
		# gõ số hoá đơn rồi đổi loại chứng từ sang Báo giá, số cũ nằm lại và
		# sẽ đi khoá trùng của một tờ hoá đơn không tồn tại.
		if not mo.get("la_hoa_don_vat"):
			d.so_hoa_don = None
			d.ngay_hoa_don = None
			d.mst = None
			d.ten_ban = None
			d.dia_chi_ban = None

	# Tạm ứng thì không có phân loại chi phí, xoá đi cho khỏi lẫn vào báo cáo.
	if la_tam_ung(doc.get("loai_nghiep_vu")):
		doc.phan_loai = None

	# Nội dung chuyển khoản: sinh từ mã phiếu, và chỉ sinh khi phiếu ĐÃ có
	# mã (lần lưu đầu tiên thì chưa). Đây là thứ duy nhất phép đối soát bám
	# vào, nên nó phải luôn khớp với mã phiếu chứ không ai gõ tay.
	if doc.get("name") and not (doc.get("noi_dung_ck") or "").strip():
		doc.noi_dung_ck = noi_dung_ck(doc.name)

	# Tài khoản nhận tiền: lấy của nhà cung cấp, hoặc của chính người lập.
	if not thuong and not (doc.get("so_tk") or "").strip():
		goi_y = (
			_tk_nha_cung_cap(doc.get("nha_cung_cap"))
			if (doc.get("hinh_thuc") or "") == HT_NCC
			else _tk_lan_truoc(doc.get("nguoi_tao"))
		)
		for k, v in (goi_y or {}).items():
			if not doc.get(k):
				doc.set(k, v)


@frappe.whitelist()
def goi_y_tai_khoan(hinh_thuc=None, nha_cung_cap=None):
	"""Màn hình hỏi tài khoản nhận tiền nên điền sẵn gì."""
	if (hinh_thuc or "") == HT_NCC:
		return _tk_nha_cung_cap(nha_cung_cap)
	return _tk_lan_truoc(frappe.session.user)


@frappe.whitelist()
def gui_duyet(ma_phieu):
	"""Nhân viên bấm Gửi duyệt."""
	frappe.db.sql("select name from `tab%s` where name = %%s for update" % DT, (ma_phieu,))
	doc = frappe.get_doc(DT, ma_phieu)
	luong_kin.chan_xem(doc)
	if doc.trang_thai not in (TT_NHAP, TT_TRA_LAI):
		frappe.throw(
			"Phiếu đang ở trạng thái %s nên không gửi duyệt lại được."
			% (NHAN_TRANG_THAI.get(doc.trang_thai) or doc.trang_thai)
		)
	if doc.nguoi_tao != frappe.session.user and "System Manager" not in _vai():
		frappe.throw("Chỉ người lập phiếu mới gửi phiếu này đi duyệt được.")

	# Tệp đính kèm ĐỌC THEO TỪNG DÒNG từ 01/09/2026. Trước đó đếm chung cho
	# cả phiếu, nên một phiếu năm khoản mà chỉ có ảnh của khoản đầu thì bốn
	# khoản sau vẫn coi như đủ chứng từ - đúng cái mà cờ "bắt buộc tệp" trên
	# danh mục chứng từ sinh ra để chặn.
	#
	# Vẫn chấp nhận tệp đính ở cấp PHIẾU cho phiếu lập trước ngày đó và cho
	# phiếu đính thêm trên Desk: dòng nào tự có tệp thì tính tệp của nó,
	# dòng nào không có thì mượn cờ chung của phiếu.
	d_dict = _phieu_kiem_317(doc, gui=True)
	chan = ly_do_chan(d_dict)
	if chan:
		frappe.throw(chan)
	co_tep_phieu = bool(_so_tep(ma_phieu))
	for d in d_dict.get("cac_khoan") or []:
		rieng = tep_dinh_kem.doc_ds(d.get("tep"))
		d["_co_tep"] = bool(rieng) or co_tep_phieu

	thieu = thieu_gi(d_dict)
	if thieu:
		frappe.throw("Còn thiếu: %s." % "; ".join(thieu))

	# Ảnh bill hoặc hoá đơn: bắt buộc trước khi gửi đi duyệt. Uyên ngồi xa
	# quầy, cái duy nhất chị có để quyết là tấm ảnh người lập chụp.
	# Không tấm ảnh nào trên cả phiếu thì chặn. Uyên ngồi xa quầy, cái duy
	# nhất chị có để quyết là tấm ảnh người lập chụp.
	#
	# Câu nhắc cũ chỉ đường tới nút đính kèm trên Desk, mà người lập phiếu là
	# bạn bếp cầm điện thoại, cả đời không mở Desk. Từ 01/09/2026 màn app có
	# ô đính kèm ngay trong từng khoản chi nên nhắc đúng chỗ đó.
	thuong = la_thuong(doc.get("loai_nghiep_vu"))
	if not thuong and not la_duyet_truoc(doc.get("loai_nghiep_vu")) and not (co_tep_phieu or any(
		tep_dinh_kem.doc_ds(d.get("tep")) for d in (d_dict.get("cac_khoan") or [])
	)):
		frappe.throw(
			"Phải đính kèm ảnh bill, hoá đơn hoặc ảnh hàng hoá trước khi gửi "
			"duyệt. Trên app, ô đính kèm nằm ngay trong từng khoản chi."
		)

	trung = trung_hoa_don(doc.as_dict())
	if trung:
		frappe.throw(
			"Có hoá đơn trong bảng kê đã nằm ở %s rồi. Nếu đây là tờ khác thì anh chị kiểm lại số hoá đơn và ngày." % ", ".join(trung)
		)

	doc.trang_thai = buoc_khi_gui(doc.get("loai_nghiep_vu"))
	doc.gui_luc = now_datetime()
	doc.flags.vgb_buoc_ttnb = True
	if thuong and _vai() & VAI_GIAM_DOC:
		# Giám đốc lập và gửi là đã duyệt (anh Việt 25/12/2026).
		from vagabond import ttnb_thuong
		ttnb_thuong.vao_luong(doc)
	doc.save(ignore_permissions=True)
	_bao_buoc_ke_tiep(doc)
	if (doc.get("loai_nghiep_vu") or "") == NV_CHI_PHI:
		from vagabond import ttnb_may_soat
		if ttnb_may_soat.soat([doc.name])[doc.name]["can_doc"]:
			ttnb_may_soat.xep_doc(doc.name)
	return {"ok": 1, "trang_thai": doc.trang_thai}


@frappe.whitelist()
def duyet(ma_phieu, ghi_chu=None, tk_chi=None):
	"""Duyệt một bước. Ai bấm thì hệ tự biết đang ở bước nào.

	tk_chi: chỉ dùng cho phiếu Duyệt chi trước ở bước kế toán (v871), là tài
	khoản ngân hàng công ty sẽ chi; máy soạn hồ sơ chi thẳng từ tài khoản đó.
	Khoá dòng phiếu trước khi đọc trạng thái: hai người bấm cùng lúc thì người
	sau thấy trạng thái mới và bị chặn, không lập hai hồ sơ chi."""
	frappe.db.sql("select name from `tab%s` where name = %%s for update" % DT, (ma_phieu,))
	doc = frappe.get_doc(DT, ma_phieu)
	duoc, vi_sao = duoc_duyet_khong(
		doc.trang_thai, _vai(), doc.nguoi_tao == frappe.session.user, luong_kin.phieu_la_kin(doc)
	)
	if not duoc:
		frappe.throw(vi_sao)

	ngoai_le = _phieu_kiem_317(doc).get("_hoan_ung_cu") if doc.trang_thai == TT_CHO_KE_TOAN else False
	if ngoai_le and not (ghi_chu or "").strip():
		frappe.throw("Hoàn ứng thiếu YCPS: kế toán kiểm chứng từ và nhập lý do chấp nhận ngoại lệ.")
	nguoi, luc = frappe.session.user, now_datetime()
	doc.flags.vgb_buoc_ttnb = True

	if doc.trang_thai == TT_CHO_DUYET:
		# Uyên chi tiền thật ở bước này, nên uỷ nhiệm chi phải có trước khi
		# chuyển sang kế toán. Đếm tệp lần hai chứ không tin lần đếm lúc gửi:
		# giữa hai lần đó phiếu đã đi qua tay người khác.
		if ((doc.get("hinh_thuc") or "") == HT_NCC
				and (doc.get("phuong_thuc") or "") == PT_CHUYEN_KHOAN
				and _so_tep(ma_phieu) < 2):
			frappe.throw(
				"Chuyển sang kế toán thì phải có uỷ nhiệm chi hoặc biên lai chuyển khoản đính kèm. Vui lòng đính thêm rồi bấm lại."
			)
		doc.duyet_boi, doc.duyet_luc = nguoi, luc
		doc.trang_thai = buoc_ke_tiep(tien_phieu(doc), doc.get("loai_nghiep_vu"))
	elif doc.trang_thai == TT_CHO_GIAM_DOC and la_thuong(doc.get("loai_nghiep_vu")):
		from vagabond import ttnb_thuong
		ttnb_thuong.vao_luong(doc)
	elif doc.trang_thai == TT_CHO_GIAM_DOC:
		doc.gd_boi, doc.gd_luc = nguoi, luc
		doc.trang_thai = TT_CHO_KE_TOAN
	else:
		if la_duyet_truoc(doc.get("loai_nghiep_vu")):
			chan = ly_do_chan_duyet_truoc(_kem_dm(doc))
			if chan:
				frappe.throw(chan)
			if not (tk_chi or "").strip():
				frappe.throw("Chọn tài khoản công ty sẽ chi rồi bấm duyệt lại.")
			from vagabond import ho_so_tt
			doc.ho_so_tt = ho_so_tt.lap_tu_duyet_chi_truoc(doc, tk_chi.strip())
		doc.kt_boi, doc.kt_luc = nguoi, luc
		doc.trang_thai = TT_HOAN_TAT

	if (ghi_chu or "").strip():
		doc.ghi_chu = ((doc.ghi_chu or "") + "\n" + ghi_chu).strip()
	doc.save(ignore_permissions=True)
	if doc.trang_thai == TT_HOAN_TAT and doc.get("loai_nghiep_vu") == NV_HOAN_UNG and doc.get("yeu_cau_phat_sinh"):
		goc = frappe.db.get_value(DT, doc.get("thuoc_tam_ung"), "yeu_cau_phat_sinh")
		if goc and goc != doc.yeu_cau_phat_sinh:
			doc.add_comment("Info", "YCPS nguồn %s không còn hợp lệ; hoàn ứng dùng YCPS thay thế %s, đã kiểm quyền người lập." % (goc, doc.yeu_cau_phat_sinh))
	if ngoai_le:
		doc.add_comment("Info", "Kế toán đã kiểm chứng từ hoàn ứng tạm ứng %s thiếu YCPS. Lý do: %s" % (doc.thuoc_tam_ung, ghi_chu.strip()))
	_bao_buoc_ke_tiep(doc)
	return {
		"ok": 1, "trang_thai": doc.trang_thai,
		"nhan_trang_thai": NHAN_TRANG_THAI.get(doc.trang_thai) or doc.trang_thai,
		"ho_so_tt": doc.get("ho_so_tt") or "",
	}


@frappe.whitelist()
def huy(ma_phieu, ly_do):
	"""Giam doc huy MEM mot phieu de nghi chi. Khong xoa, chi doi trang thai.

	Vi sao phieu de nghi chi can cua nay
	------------------------------------
	Truoc 04/09/2026 doctype nay khong co mot trang thai huy nao. Phieu lap
	nham chi co duong "Bi tra lai", ma bi tra lai la viec dang cho CHINH
	nguoi lap sua roi gui lai, khong phai la bo. Nen mot phieu nham nam lai
	trong hop viec cua nguoi ta mai mai.

	Ba cua chan
	-----------
	1. Phieu DA CHI thi khong huy: tien da roi khoi tai khoan that, do doi
	   soat SePay xac nhan. Gio chi con duong hoan tien, khong con duong bo
	   phieu. Bo phieu luc do la so mat dau vet cua mot lan tien di ra.
	2. Phieu da duoc noi vao mot ho so thanh toan thi khong huy: huy la de
	   lai mot o `de_nghi_chi` tro toi phieu khong con hieu luc trong ho so
	   do. Go khoi ho so truoc da.
	3. Phai co ly do, va ly do phai ra hon.
	"""
	giam_doc_sua_huy.chan("huỷ phiếu thanh toán nội bộ")
	ly_do = giam_doc_sua_huy.doc_ly_do(ly_do)
	doc = frappe.get_doc(DT, ma_phieu)
	luong_kin.chan_xem(doc)
	giam_doc_sua_huy.da_huy(doc, TT_HUY)

	if doc.trang_thai == TT_DA_CHI:
		frappe.throw(
			"Phiếu %s đã chi tiền thật, đối soát ngân hàng đã khớp. Không huỷ "
			"được nữa. Nếu chi nhầm thì đi đường hoàn tiền, đừng bỏ phiếu, vì "
			"bỏ phiếu là mất dấu vết một lần tiền đi ra." % doc.name)

	noi = frappe.db.sql(
		"""select parent from `tabVagabond Ho So TT Dong`
		where parenttype = 'Vagabond Ho So TT'
		and ifnull(de_nghi_chi, '') = %s limit 1""",
		(doc.name,),
	)
	if noi:
		frappe.throw(
			"Phiếu %s đang được nối vào hồ sơ thanh toán %s. Gỡ khỏi hồ sơ đó "
			"trước rồi mới huỷ, không thì hồ sơ còn trỏ tới một phiếu không "
			"còn hiệu lực." % (doc.name, noi[0][0]))

	tt_cu = doc.trang_thai
	nhac = ""
	if tt_cu == TT_VAO_LUONG:
		from vagabond import luong_ky, ttnb_thuong
		if int(luong_ky._ky_khoa_dong(doc.thang_luong).khoa or 0):
			nhac = ("Tháng lương %s đã chốt nên tệp tính lương đã gửi vẫn còn khoản này. "
				"Kế toán mở lại kỳ công rồi khoá lại để gửi bản thay thế.") % ttnb_thuong.nhan_thang(doc.thang_luong)
	doc.flags.vgb_buoc_ttnb = True
	doc.trang_thai = TT_HUY
	giam_doc_sua_huy.dong_dau_huy(doc, ly_do)
	doc.save(ignore_permissions=True)
	_het_viec(doc.name)
	giam_doc_sua_huy.ghi_vet(DT, doc.name, giam_doc_sua_huy.cau_vet(
		"Huỷ phiếu thanh toán nội bộ (đang ở %s)" % tt_cu,
		frappe.session.user, ly_do))
	frappe.db.commit()
	return {
		"ok": 1, "trang_thai": doc.trang_thai, "tt_cu": tt_cu, "nhac": nhac,
		"nhan_trang_thai": NHAN_TRANG_THAI.get(doc.trang_thai) or doc.trang_thai,
	}


VAI_BUOC = {
	TT_CHO_DUYET: VAI_DUYET,
	TT_CHO_GIAM_DOC: VAI_GIAM_DOC,
	TT_CHO_KE_TOAN: VAI_KE_TOAN,
}


def _het_viec(ma_phieu):
	"""Phiếu đã chi xong: gỡ khỏi hộp việc của mọi người. Nuốt lỗi."""
	try:
		from vagabond import giao_viec

		giao_viec.go_giao(DT, ma_phieu)
	except Exception:
		frappe.log_error(frappe.get_traceback(), "de_nghi_chi: go viec loi")


def _bao_buoc_ke_tiep(doc):
	"""GIAO phiếu cho người phải duyệt ở BƯỚC KẾ TIẾP, rồi bắn thông báo.

	Anh Việt 20/08/2026: *"Khi có một phiếu mới chuyển sang trạng thái chờ
	duyệt của đúng User đó, hệ thống phải bắn notification."* Và 21/08/2026:
	*"gắn Assignee thật vào từng phiếu lúc sinh phiếu"*.

	Giao theo VAI chứ không theo tên người, cùng lý do đã ghi ở đầu tệp: viết
	cứng tên thì ai nghỉ phép là tắc.

	Việc giao đi qua giao_viec.giao_vai, và chính hàm đó bắn chuông - nên ở
	đây KHÔNG gọi thong_bao nữa, gọi nữa là mỗi bước rung hai lần.

	KHÔNG BAO GIỜ ném lỗi: phiếu đã duyệt xong và đã lưu rồi, một cái chuông
	hỏng không được phép cuốn theo thao tác duyệt thật.

	v604: anh Việt 18/10/2026 đưa mọi tin nhắc việc nội bộ lên nhóm Zalo. Giữ
	nguyên việc giao (ToDo) và chuông web, thêm tin Zalo "Đề nghị chi chờ duyệt
	hoặc bị trả lại" cho nhóm đã tích tin đó.
	"""
	kin = luong_kin.phieu_la_kin(doc)
	vai = VAI_BUOC.get(doc.trang_thai)
	if vai and kin:
		vai = luong_kin.vai_buoc(vai, doc.trang_thai)
	if vai:
		nhan = NHAN_TRANG_THAI.get(doc.trang_thai) or doc.trang_thai
		_bao_zalo(doc, "%s %s %s" % (_ten_tin(doc), doc.name, nhan[:1].lower() + nhan[1:]))
	try:
		from vagabond import giao_viec

		if not vai:
			# Phiếu đã xong hoặc đã huỷ: gỡ việc để nó rời hộp của mọi người.
			giao_viec.go_giao(DT, doc.name)
			return
		tien = tien_phieu(doc.as_dict() if hasattr(doc, "as_dict") else doc)
		giao_viec.giao_vai(
			DT,
			doc.name,
			sorted(vai),
			"%s · %s" % (doc.name, _ten_tin(doc).lower()) if kin else "%s · %s đ · %s" % (
				doc.name, _tien(tien),
				(doc.get("ten_khoan_chi") or "").strip() or "đề nghị chi",
			),
			tru_giam_doc=doc.trang_thai != TT_CHO_GIAM_DOC,
		)
	except Exception:
		frappe.log_error(frappe.get_traceback(), "de_nghi_chi: bao buoc ke tiep loi")


def _ten_tin(doc):
	"""Tên phiếu trong tin nhắn, chuông. Phiếu lương, thưởng không mang nội dung hay số tiền ra khỏi app."""
	if la_thuong(doc.get("loai_nghiep_vu")):
		return "Phiếu thưởng"
	return "Phiếu chi lương" if luong_kin.phieu_la_kin(doc) else "Đề nghị chi"


DUONG_TTNB = "/danh-sach-thanh-toan-noi-bo"


def duong_mo(ma):
	"""THUẦN: link mở thẳng một phiếu trên màn Thanh toán nội bộ (16-mua-hang.js ttnbMoTuDiaChi)."""
	from urllib.parse import quote_plus

	return "%s?mo=%s" % (DUONG_TTNB, quote_plus(str(ma or "")))


# Người duyệt mỗi bước, bỏ System Manager: quản trị hệ thống không phải người giữ việc duyệt chi.
VAI_GIU_BUOC = {
	TT_CHO_DUYET: VAI_DUYET - {"System Manager"},
	TT_CHO_GIAM_DOC: VAI_GIAM_DOC - {"System Manager"},
}


def giu_cua_buoc(trang_thai, nguoi_tao, kin=False):
	"""THUẦN (B1, B2 bộ tin Kế toán trưởng): ai giữ việc khi phiếu tới bước này.
	Trả dict: vai_buoc (vai cần tìm người), mang, nguoi_giu, vai_giu, tru_giu. {} là bước không báo ai riêng.
	- Chờ mua hàng duyệt, chờ giám đốc: đúng người có vai duyệt bước đó, trừ người lập.
	- Chờ kế toán hạch toán: người giữ mảng Tiền, còn vai kế toán, trừ người lập.
	- Bị trả lại: đúng người lập."""
	lap = [nguoi_tao] if nguoi_tao else []
	if kin and trang_thai in VAI_BUOC:
		vai = luong_kin.vai_buoc(VAI_BUOC[trang_thai], trang_thai)
		return {"vai_buoc": sorted(vai - {"System Manager"}), "vai_giu": sorted(vai), "tru_giu": lap}
	if trang_thai in VAI_GIU_BUOC:
		return {"vai_buoc": sorted(VAI_GIU_BUOC[trang_thai]), "vai_giu": sorted(VAI_BUOC[trang_thai]), "tru_giu": lap}
	if trang_thai == TT_CHO_KE_TOAN:
		return {"mang": "kt_tien", "vai_giu": sorted(VAI_KE_TOAN), "tru_giu": lap}
	if trang_thai == TT_TRA_LAI:
		return {"nguoi_giu": [lap]} if lap else {}
	return {}


def _giu(doc):
	"""Đổi `vai_buoc` của giu_cua_buoc thành danh sách người có vai đó (một bậc)."""
	kin = luong_kin.phieu_la_kin(doc)
	g = dict(giu_cua_buoc(doc.trang_thai, doc.get("nguoi_tao"), kin))
	vai = g.pop("vai_buoc", None)
	if vai:
		g["nguoi_giu"] = [sorted(set(frappe.get_all("Has Role", filters={"role": ["in", vai], "parenttype": "User"},
			pluck="parent")))]
		if kin and doc.trang_thai == TT_CHO_KE_TOAN:
			from vagabond import giao_viec
			g["nguoi_giu"] = [giao_viec.bo_giam_doc(g["nguoi_giu"][0])]
	return g


def _bao_zalo(doc, tieu_de, them=None):
	"""v604: tin Zalo cho đề nghị chi chuyển bước hoặc bị trả lại. Nuốt lỗi lẻ.

	Khoá theo phiếu, trạng thái và mốc sửa: hook chạy lặp không gửi hai lần,
	còn phiếu bị trả lại rồi gửi lại thì vẫn có tin mới.
	v940: gửi Zalo riêng đúng người giữ bước (giu_cua_buoc), link mở thẳng phiếu. Chuông app đã do
	giao_viec rung khi giao phiếu, nên tin này không rung thêm (chuong_giu=0)."""
	try:
		from vagabond import kenh_zalo

		tien = tien_phieu(doc.as_dict() if hasattr(doc, "as_dict") else doc)
		dong = ["%s đ · %s" % (_tien(tien), (doc.get("ten_khoan_chi") or "").strip() or "đề nghị chi")]
		dong += list(them or [])
		if luong_kin.phieu_la_kin(doc):
			dong = [luong_kin.CAU_TIN]
		kenh_zalo.bao_hoac_ghi_loi(
			"viec", "cong_no", tieu_de, dong,
			link=frappe.utils.get_url(duong_mo(doc.name)),
			khoa="de-nghi-chi:%s:%s:%s" % (doc.name, doc.trang_thai, str(doc.get("modified") or "")[:19]),
			nguon=doc.name, ma_tin="kt_de_nghi_chi", chuong_giu=0, **_giu(doc))
	except Exception as e:
		from vagabond.loi_csdl import chet_giao_dich
		if chet_giao_dich(e):
			raise
		frappe.log_error(frappe.get_traceback(), "de_nghi_chi: bao zalo loi")


@frappe.whitelist()
def tra_lai(ma_phieu, ly_do):
	"""Trả phiếu về cho người lập, bắt buộc ghi lý do."""
	if not (ly_do or "").strip():
		frappe.throw("Phải ghi lý do trả lại thì người lập mới biết đường sửa.")
	doc = frappe.get_doc(DT, ma_phieu)
	duoc, vi_sao = duoc_duyet_khong(
		doc.trang_thai, _vai(), doc.nguoi_tao == frappe.session.user, luong_kin.phieu_la_kin(doc)
	)
	if not duoc:
		frappe.throw(vi_sao)
	doc.flags.vgb_buoc_ttnb = True
	doc.trang_thai = TT_TRA_LAI
	doc.ly_do_tra_lai = ly_do.strip()
	doc.tra_lai_boi = frappe.session.user
	doc.tra_lai_luc = now_datetime()
	doc.save(ignore_permissions=True)
	# v604: báo nhóm Zalo phiếu bị trả lại (giữ việc giao đích danh bên dưới).
	_bao_zalo(doc, "%s bị trả lại: %s" % (_ten_tin(doc), doc.name), ["Lý do: %s" % doc.ly_do_tra_lai[:200]])
	# Trả lại thì việc thuộc về NGƯỜI LẬP, không còn thuộc người duyệt. Giao
	# đích danh chứ không giao theo vai: chỉ một người sửa được phiếu này.
	try:
		from vagabond import giao_viec

		if doc.nguoi_tao:
			giao_viec.giao(
				DT, doc.name, [doc.nguoi_tao],
				"%s bị trả lại: %s" % (doc.name, "mở phiếu để xem lý do" if luong_kin.phieu_la_kin(doc) else doc.ly_do_tra_lai[:120]),
			)
		else:
			giao_viec.go_giao(DT, doc.name)
	except Exception:
		frappe.log_error(frappe.get_traceback(), "de_nghi_chi: giao lai nguoi lap loi")
	return {"ok": 1, "trang_thai": doc.trang_thai}


@frappe.whitelist()
def ds_man(chip="tat_ca", so_ngay=30, tim="", so_dong=100, nguoi_lap=""):
	from vagabond.ban_hang import _kiem_quyen

	from vagabond.quyen_vao import kiem_doc_o
	kiem_doc_o("DSTTNB", lambda: None)
	_kiem_quyen()
	return _doc_ds_man(chip=chip, so_ngay=so_ngay, tim=tim, so_dong=so_dong, nguoi_lap=nguoi_lap)


def _doc_ds_man(chip="tat_ca", so_ngay=30, tim="", so_dong=100, nguoi_lap="", cong_ty=None, chi_doc=False):
	"""Danh sách phiếu cho MÀN DANH SÁCH, kèm số đếm từng chip.

	Anh Việt 20/08/2026: *"Bất kỳ phân hệ nào có nút Tạo phiếu thì bắt buộc
	phải có màn hình Danh sách để xem lại."*

	Con số trên chip là số THẬT của cả sổ trong khoảng thời gian đang chọn,
	không phải số dòng đang hiện. Đếm theo đúng ô tìm đang gõ, nếu không thì
	gõ "Nước" ra 3 dòng mà chip vẫn báo 40 và người đọc không biết tin cái
	nào (bài học từ màn Hoàn tiền).
	"""

	# Phiếu thưởng nằm ở Biến động nhân sự, không hiện ở đây với bất kỳ ai. Phiếu chi lương chỉ người lập,
	# kế toán trưởng và giám đốc thấy. Giấu ngay ở bộ lọc gốc để số trên chip, tổng, tìm kiếm cũng không lộ.
	goc = luong_kin.bo_kin({"company": cong_ty} if cong_ty is not None else {}, man_chi=True)
	# Người thường chỉ thấy phiếu của mình. Mua hàng, giám đốc, kế toán thấy
	# hết, vì họ là người duyệt và người chi.
	if not chi_doc and not (_vai() & (VAI_DUYET | VAI_GIAM_DOC | VAI_KE_TOAN)):
		goc["nguoi_tao"] = frappe.session.user
	sn = cint(so_ngay)
	if sn > 0:
		goc["creation"] = [">=", frappe.utils.add_days(nowdate(), -sn)]

	hoac = None
	tim = (tim or "").strip()
	if tim:
		# v583: tim theo tung tu, bo dau, bo dau cau (tim_kiem.py). Mot dieu
		# kien "name in" duy nhat trong or_filters, cac cho dung chung giu nguyen.
		from vagabond import tim_kiem

		hoac = [tim_kiem.loc_ten(DT, tim, ["name", "ten_khoan_chi"])]

	nguoi = frappe.get_all(DT, filters=goc, fields=["nguoi_tao"], distinct=True, limit_page_length=0)
	if nguoi_lap and (_vai() & (VAI_DUYET | VAI_KE_TOAN | VAI_GIAM_DOC)):
		goc["nguoi_tao"] = nguoi_lap
	loc = dict(goc)
	gan_loc_chip(loc, chip)

	ds = frappe.get_all(
		DT, filters=loc, or_filters=hoac,
		fields=[
			"name", "ten_khoan_chi", "loai_nghiep_vu", "so_tien", "tong_tien",
			"trang_thai", "nguoi_tao", "creation", "ngay_can_tt", "phuong_thuc",
			"hinh_thuc", "nha_cung_cap", "ma_gd", "ngay_da_chi", "thuoc_tam_ung", "thang_luong",
		],
		order_by="creation desc",
		limit_page_length=max(1, min(500, cint(so_dong) or 100)),
	)
	ten_nguoi = {u.name: u.full_name for u in frappe.get_all("User", filters={"name": ["in", list({d.get("nguoi_tao") for d in nguoi if d.get("nguoi_tao")}) or [""]]}, fields=["name", "full_name"], limit_page_length=0)}
	tong_loc = sum(tien_phieu(d) for d in frappe.get_all(DT, filters=loc, or_filters=hoac, fields=["tong_tien", "so_tien"], limit_page_length=0))
	dem_dong = {}
	if ds:
		for r in frappe.get_all(
			"Vagabond De Nghi Chi Dong",
			filters={"parent": ["in", [d["name"] for d in ds]]},
			fields=["parent"], limit_page_length=0,
		):
			dem_dong[r["parent"]] = dem_dong.get(r["parent"], 0) + 1
	for d in ds:
		if chi_doc:
			d["ma_gd"] = ""
			if d.get("thuoc_tam_ung") and frappe.db.get_value(DT, d["thuoc_tam_ung"], "company") != cong_ty:
				d["thuoc_tam_ung"] = ""
		d["ten_nguoi_tao"] = ten_nguoi.get(d.get("nguoi_tao")) or "Chưa có họ tên"
		d["qua_han"] = bool(d.get("ngay_can_tt") and str(d["ngay_can_tt"])[:10] < nowdate() and d.get("trang_thai") in (TT_CHO_KE_TOAN, TT_HOAN_TAT))
		d["nhan_trang_thai"] = NHAN_TRANG_THAI.get(d["trang_thai"]) or d["trang_thai"]
		d["tien"] = tien_phieu(d)
		d["so_khoan"] = dem_dong.get(d["name"], 0)
		d["tieu_de"] = d.get("ten_khoan_chi") or "(chưa đặt tên)"
		if d["so_khoan"] > 1:
			d["tieu_de"] += " và %s khoản khác" % (d["so_khoan"] - 1)

	# v1041: máy soát phiếu đang chờ và nhóm duyệt gộp theo vai người xem.
	from vagabond import ttnb_may_soat, ttnb_thuong

	may, gop = ({}, []) if chi_doc else ttnb_may_soat.cho_man()
	for d in ds:
		d["soat"] = may.get(d["name"])
		if d.get("thang_luong"):
			d["nhan_trang_thai"] = "Cộng lương " + ttnb_thuong.nhan_thang(d["thang_luong"])

	# Đếm chip: một truy vấn cho mỗi chip, trên cùng bộ lọc gốc.
	dem = {}
	for k, _ten, nhom in CHIP_TRANG_THAI:
		l2 = dict(goc)
		if nhom:
			l2["trang_thai"] = ["in", list(nhom)]
		dem[k] = len(frappe.get_all(
			DT, filters=l2, or_filters=hoac, fields=["name"], limit_page_length=0
		))
	return {
		"ds": ds, **({"chi_doc": 1} if chi_doc else {}), "gop": gop, "dem": dem, "chip": chip, "so_ngay": sn, "tim": tim,
		"tong_loc": tong_loc, "nguoi_lap": [{"value": k, "label": v or "Chưa có họ tên"} for k, v in ten_nguoi.items()],
		# Cộng vào lương chỉ có ở phiếu thưởng, mà phiếu thưởng không nằm ở màn này nữa.
		"chip_trang_thai": [{"k": k, "ten": t} for k, t, _n in CHIP_TRANG_THAI if k != "vao_luong"],
		"chip_thoi_gian": [{"k": k, "ten": t} for k, t in CHIP_THOI_GIAN],
		"duoc_duyet": 0 if chi_doc else 1 if (_vai() & (VAI_DUYET | VAI_GIAM_DOC | VAI_KE_TOAN)) else 0,
		"nguong_giam_doc": NGUONG_GIAM_DOC,
	}


@frappe.whitelist()
def danh_sach(trang_thai="", so_dong=100):
	"""Danh sách phiếu cho màn hình.

	Nhân viên thường chỉ thấy phiếu của chính mình. Ba vai duyệt thấy hết.
	Lọc ở MÁY CHỦ chứ không lọc trên màn: lọc trên màn thì số đếm sẽ chỉ đếm
	phần đã kéo về, và người khéo tay vẫn xem được phiếu của người khác.
	"""
	loc = luong_kin.bo_kin({}, man_chi=True)
	if (trang_thai or "").strip() and trang_thai != "tat_ca":
		loc["trang_thai"] = trang_thai
	if not (_vai() & (VAI_DUYET | VAI_GIAM_DOC | VAI_KE_TOAN)):
		loc["nguoi_tao"] = frappe.session.user

	ds = frappe.get_all(
		DT,
		filters=loc,
		fields=[
			"name", "ten_khoan_chi", "loai_nghiep_vu", "phan_loai", "so_tien",
			"tong_tien", "thuoc_tam_ung",
			"ngay_can_tt", "hinh_thuc", "nha_cung_cap", "chung_tu_thue",
			"phuong_thuc", "trang_thai", "nguoi_tao", "creation", "ho_so_tt",
		],
		order_by="creation desc",
		limit_page_length=max(1, min(500, cint(so_dong) or 100)),
	)
	# Số dòng và tiêu đề rút gọn: danh sách phải nói được "phiếu này có mấy
	# khoản" mà không phải mở từng phiếu ra.
	ten_nguoi = {u.name: u.full_name for u in frappe.get_all("User",
		filters={"name": ["in", list({d.get("nguoi_tao") for d in ds if d.get("nguoi_tao")}) or [""]]},
		fields=["name", "full_name"], limit_page_length=0)}
	dem, dau = {}, {}
	if ds:
		for r in frappe.get_all(
			"Vagabond De Nghi Chi Dong",
			filters={"parent": ["in", [d["name"] for d in ds]]},
			fields=["parent", "noi_dung", "idx"],
			order_by="parent asc, idx asc",
			limit_page_length=0,
		):
			dem[r["parent"]] = dem.get(r["parent"], 0) + 1
			dau.setdefault(r["parent"], r.get("noi_dung") or "")
	for d in ds:
		d["ten_nguoi_tao"] = ten_nguoi.get(d.get("nguoi_tao")) or "Chưa có họ tên"
		d["qua_han"] = bool(d.get("ngay_can_tt") and str(d.get("ngay_can_tt"))[:10] < nowdate()
			and d.get("trang_thai") in (TT_CHO_KE_TOAN, TT_HOAN_TAT))
		d["nhan_trang_thai"] = NHAN_TRANG_THAI.get(d["trang_thai"]) or d["trang_thai"]
		d["so_khoan"] = dem.get(d["name"], 0)
		d["tien"] = tien_phieu(d)
		d["can_giam_doc"] = 1 if buoc_ke_tiep(d["tien"], d.get("loai_nghiep_vu")) == TT_CHO_GIAM_DOC else 0
		# Tiêu đề: phiếu mới lấy nội dung khoản đầu, phiếu cũ lấy trường cũ.
		d["tieu_de"] = dau.get(d["name"]) or d.get("ten_khoan_chi") or "(chưa đặt tên)"
		if d["so_khoan"] > 1:
			d["tieu_de"] += " và %s khoản khác" % (d["so_khoan"] - 1)
	return {"ds": ds, "nguong_giam_doc": NGUONG_GIAM_DOC}


@frappe.whitelist()
def danh_muc():
	"""Danh mục cho màn hình đổ vào các ô chọn."""
	return {
		# Phiếu thưởng lập từ Biến động nhân sự (anh Việt 02/01/2027), không còn là một loại ở màn này.
		"loai_nghiep_vu": [x for x in LOAI_NGHIEP_VU if x != NV_THUONG],
		"gui_la_duyet": 1 if _vai() & VAI_GIAM_DOC else 0,
		"phan_loai": list(PHAN_LOAI),
		"phan_loai_tam_ung": list(PL_TAM_UNG),
		"hinh_thuc": [HT_NHAN_VIEN, HT_NCC],
		"chung_tu_thue": [CT_CO_VAT, CT_KHONG_VAT],
		"phuong_thuc": [PT_TIEN_MAT, PT_CHUYEN_KHOAN],
		# Danh mục loại chứng từ, kèm hai cờ. Màn hình bật ba ô hoá đơn theo
		# cờ `la_hoa_don_vat` chứ không so tên, để đổi tên dòng danh mục
		# không làm im lặng tắt mất ba ô đó.
		"loai_chung_tu": _ds_chung_tu(),
		"nguong_giam_doc": NGUONG_GIAM_DOC,
		"nhac_ncc": "Nếu chưa có nhà cung cấp trong danh mục, anh chị liên hệ Thu mua để tạo mã giúp.",
		"duyet_truoc": NV_DUYET_TRUOC,
	}


# ================================================== mẫu lặp hàng tháng (v871)
#
# Anh Việt 16/12/2026: nạp ZBS, ShopeeFood, Google... lặp lại mỗi tháng, cho
# Minh Vũ lưu làm mẫu. Mẫu là của RIÊNG người lập: mỗi người chỉ thấy, chỉ
# xoá mẫu mình lưu.

DT_MAU = "Vagabond Mau De Nghi Chi"
TOI_DA_MAU = 30


@frappe.whitelist()
def luu_mau(ma_phieu, ten_mau=None):
	"""Lưu một phiếu của chính mình làm mẫu. Cùng tên thì ghi đè mẫu cũ."""
	import json

	doc = frappe.get_doc(DT, ma_phieu)
	luong_kin.chan_xem(doc)
	toi = frappe.session.user
	if doc.nguoi_tao != toi and "System Manager" not in _vai():
		frappe.throw("Chỉ lưu mẫu từ phiếu của chính mình.")
	mau = mau_tu_phieu(doc.as_dict())
	ten = (ten_mau or "").strip() or (doc.get("ten_khoan_chi") or doc.name)
	ten = ten[:80]
	cu = frappe.db.get_value(DT_MAU, {"nguoi_tao": toi, "ten_mau": ten}, "name")
	if not cu and frappe.db.count(DT_MAU, {"nguoi_tao": toi}) >= TOI_DA_MAU:
		frappe.throw("Mỗi người lưu tối đa %d mẫu. Xoá bớt mẫu cũ ở Lấy từ mẫu rồi lưu lại." % TOI_DA_MAU)
	m = frappe.get_doc(DT_MAU, cu) if cu else frappe.new_doc(DT_MAU)
	m.ten_mau = ten
	m.nguoi_tao = toi
	m.loai_nghiep_vu = mau["loai_nghiep_vu"]
	m.tong_tien = sum(flt(k.get("so_tien")) for k in mau["cac_khoan"])
	m.du_lieu = json.dumps(mau, ensure_ascii=False)
	m.flags.ignore_permissions = True
	m.save(ignore_permissions=True) if cu else m.insert(ignore_permissions=True)
	return {"ok": 1, "ma": m.name, "ten_mau": ten, "ghi_de": 1 if cu else 0}


@frappe.whitelist()
def ds_mau():
	"""Mẫu của người đang mở màn, mới dùng gần nhất trước."""
	import json

	ra = []
	for r in frappe.get_all(DT_MAU, filters={"nguoi_tao": frappe.session.user},
			fields=["name", "ten_mau", "loai_nghiep_vu", "tong_tien", "du_lieu", "modified"],
			order_by="modified desc", limit_page_length=TOI_DA_MAU):
		try:
			du = json.loads(r.du_lieu or "{}")
		except ValueError:
			continue
		ncc = (du.get("nha_cung_cap") or "").strip()
		ra.append({
			"ma": r.name, "ten_mau": r.ten_mau, "loai_nghiep_vu": r.loai_nghiep_vu or "",
			"tong_tien": flt(r.tong_tien), "so_khoan": len(du.get("cac_khoan") or []),
			"ten_ncc": (frappe.db.get_value("Supplier", ncc, "supplier_name") or ncc) if ncc else "",
			"du_lieu": du,
		})
	return {"mau": ra}


@frappe.whitelist()
def xoa_mau(ma):
	"""Xoá một mẫu của chính mình."""
	r = frappe.db.get_value(DT_MAU, ma, ["nguoi_tao"], as_dict=True)
	if not r:
		return {"ok": 1}
	if r.nguoi_tao != frappe.session.user and "System Manager" not in _vai():
		frappe.throw("Chỉ xoá được mẫu của chính mình.")
	frappe.delete_doc(DT_MAU, ma, ignore_permissions=True)
	return {"ok": 1}


@frappe.whitelist()
def ds_ncc():
	"""Nhà cung cấp cho ô chọn có tìm (v871). Ai lập phiếu cũng cần chọn được
	người nhận tiền, nên trả tên và mã, không trả số tài khoản. Ô tìm lọc ngay
	trên máy (hoiChon), nên trả cả danh mục đang dùng."""
	ds = frappe.get_all("Supplier", filters={"disabled": 0},
		fields=["name", "supplier_name", "supplier_group"], order_by="supplier_name asc",
		limit_page_length=3000)
	return {"ncc": [{"ma": r.name, "ten": r.supplier_name or r.name, "nhom": r.supplier_group or ""} for r in ds]}



def lap_phieu(du_lieu):
	"""Dựng và lưu phiếu nháp, KHÔNG commit: nơi gọi cần ghi thêm dấu của mình trong cùng một lượt ghi thì gọi hàm này (v1262)."""
	d = frappe.parse_json(du_lieu) if isinstance(du_lieu, str) else (du_lieu or {})
	if not isinstance(d, dict):
		frappe.throw("Dữ liệu gửi lên không đúng định dạng.")

	dong = d.get("cac_khoan") or []
	if isinstance(dong, str):
		dong = frappe.parse_json(dong) or []
	if not isinstance(dong, list) or not dong:
		frappe.throw(
			'Bảng kê chưa có khoản chi nào. Vui lòng bấm "+ Thêm khoản chi" rồi ghi ít nhất một khoản.'
		)
	# Chặn phiếu khổng lồ ngay tại cổng. 200 dòng là đã quá xa mọi nhu cầu
	# thật của một buổi đi chợ, mà lại đủ để làm nghẽn cả lần lưu.
	if len(dong) > 200:
		frappe.throw(
			"Một phiếu tối đa 200 khoản, phiếu này có %s. Anh chị vui lòng tách ra làm nhiều phiếu." % len(dong)
		)

	doc = frappe.new_doc(DT)
	for f in (
		"loai_nghiep_vu", "dien_giai", "hinh_thuc", "nha_cung_cap",
		"phuong_thuc", "ten_tk", "so_tk", "ngan_hang", "thuoc_tam_ung",
		"ghi_chu", "yeu_cau_phat_sinh",
	):
		v = d.get(f)
		doc.set(f, (str(v).strip() if isinstance(v, str) else v) or None)
	doc.ngay_can_tt = d.get("ngay_can_tt") or None
	doc.ngay_su_kien = d.get("ngay_su_kien") or None
	doc.nguoi_tao = frappe.session.user

	for k in dong:
		if not isinstance(k, dict):
			continue
		doc.append("cac_khoan", {
			"nhan_vien": str(k.get("nhan_vien") or "").strip() or None,
			"noi_dung": str(k.get("noi_dung") or "").strip() or None,
			"so_tien": flt(k.get("so_tien")),
			"phan_loai": str(k.get("phan_loai") or "").strip() or None,
			"loai_chung_tu": str(k.get("loai_chung_tu") or "").strip() or None,
			"so_hoa_don": str(k.get("so_hoa_don") or "").strip() or None,
			"ngay_hoa_don": k.get("ngay_hoa_don") or None,
			"mst": str(k.get("mst") or "").strip() or None,
			"ten_ban": str(k.get("ten_ban") or "").strip() or None,
			"dia_chi_ban": str(k.get("dia_chi_ban") or "").strip() or None,
			"ghi_chu": str(k.get("ghi_chu") or "").strip() or None,
			# Tệp của RIÊNG khoản này. Lưu đường dẫn ở đây, còn việc buộc
			# tệp vào phiếu thì làm sau khi phiếu có mã - lúc này phiếu còn
			# chưa được lưu nên chưa có gì để buộc vào.
			"tep": tep_dinh_kem.ghi_ds(tep_dinh_kem.doc_ds(k.get("tep"))),
		})
	# Tên phiếu cho dễ tìm trên Desk. KHÔNG dùng làm số liệu: mọi con số đọc
	# từ bảng kê.
	doc.ten_khoan_chi = (
		str((dong[0] or {}).get("noi_dung") or "").strip() or "Đề nghị chi"
	)[:130]
	doc.trang_thai = TT_NHAP
	if doc.get("loai_nghiep_vu") == NV_CHI_PHI:
		from vagabond import ttnb_may_soat
		doc.may_doc = frappe.as_json({"tep": ttnb_may_soat.lay_san(
			[u for k in doc.cac_khoan for u in tep_dinh_kem.doc_ds(k.get("tep"))]), "lan": 0})
		doc.flags.vgb_may_doc = True
	doc.flags.ignore_permissions = True
	doc.insert(ignore_permissions=True)
	# Nội dung chuyển khoản chỉ dựng được SAU khi phiếu có mã: doctype này
	# đánh mã theo format nên lúc before_validate chạy thì `name` còn trống.
	if not (doc.get("noi_dung_ck") or "").strip():
		doc.noi_dung_ck = noi_dung_ck(doc.name)
		frappe.db.set_value(DT, doc.name, "noi_dung_ck", doc.noi_dung_ck, update_modified=False)

	# Buộc tệp vào phiếu. Làm SAU khi phiếu có mã, và làm qua đúng một cổng
	# (tep_dinh_kem.gan_vao) chứ không tự sửa bảng File ở đây: cổng đó giữ
	# luật ai được buộc tệp nào vào đâu, viết lại luật ở đây là mở đường cho
	# hai bộ luật lệch nhau.
	for k in doc.cac_khoan or []:
		tep_dinh_kem.gan_vao(DT, doc.name, O_TEP, k.get("tep"))
	return doc


@frappe.whitelist()
def tao(du_lieu=None, gui_luon=0):
	"""Lập một đề nghị chi từ APP. Ai cũng lập được.

	Anh Việt 19/08/2026: *"nút Tạo yêu cầu thanh toán nội bộ em cho vào phân
	hệ đặt hàng dùm anh và cho mọi nhân viên đều nhìn thấy để làm khi các bạn
	mua hàng"*.

	Trước hàm này, phiếu chỉ lập được trên Desk. Mà anh Việt đã chốt từ
	13/08: *"anh thấy thao tác trên desktop bị rối quá nên mình làm trên
	app"*. Bạn bếp và bạn quầy mua chai nước mắm thì không ai mở Desk.

	Hàm này CỐ Ý mỏng: nó chỉ đổ dữ liệu vào doctype rồi lưu. Mọi luật
	nghiệp vụ - tài khoản hạch toán theo phân loại, chặn tài sản cố định,
	bắt buộc số hoá đơn khi có VAT - đều nằm ở `truoc_khi_luu` và chạy qua
	hook before_validate. Viết lại luật ở đây là mở đường cho hai bộ luật
	lệch nhau, mà một trong hai sẽ sai vào một ngày không ai để ý.
	"""
	doc = lap_phieu(du_lieu)
	frappe.db.commit()

	# Gửi duyệt luôn thì đi qua ĐÚNG hàm gui_duyet, không tự đặt trạng thái.
	# Hàm đó giữ luật ai duyệt trước ai duyệt sau và mốc 2 triệu; đặt tay ở
	# đây là lách mất cả hai.
	if cint(gui_luon):
		gui_duyet(doc.name)
		doc.reload()
	return {
		"ok": 1, "ma": doc.name, "trang_thai": doc.trang_thai,
		"nhan_trang_thai": NHAN_TRANG_THAI.get(doc.trang_thai) or doc.trang_thai,
	}


def _ds_chung_tu():
	"""Danh mục loại chứng từ cho màn hình, kèm hai cờ.

	Tự dựng danh mục nếu site còn trống, để lần deploy đầu tiên không rơi vào
	cảnh màn hình có ô chọn mà trong ô không có gì.
	"""
	try:
		if not frappe.db.count(DM_CT):
			dung_danh_muc_chung_tu()
			frappe.db.commit()
		return [
			{
				"ten": r["name"],
				"la_hoa_don_vat": cint(r.get("la_hoa_don_vat")),
				"bat_buoc_tep": cint(r.get("bat_buoc_tep")),
			}
			for r in frappe.get_all(
				DM_CT,
				filters={"dang_dung": 1},
				fields=["name", "la_hoa_don_vat", "bat_buoc_tep", "thu_tu"],
				order_by="thu_tu asc, name asc",
				limit_page_length=0,
			)
		]
	except Exception:
		frappe.log_error(frappe.get_traceback(), "de_nghi_chi: doc danh muc chung tu loi")
		return []


# ------------------------------------------------------ cấn trừ hoàn ứng


def _tong_hoan_ung(ma_tam_ung, cong_ty=None):
	"""Đã hoàn ứng bao nhiêu cho một phiếu tạm ứng.

	CHỈ tính phiếu chưa bị trả lại. Một phiếu hoàn ứng bị Uyên trả về để sửa
	thì chưa phải là tiền đã quyết toán, mà tính nó vào là bảng cấn trừ báo
	nhân viên đã trả xong trong khi thực tế chưa.
	"""
	if not ma_tam_ung:
		return 0.0
	tong = 0.0
	for r in frappe.get_all(
		DT,
		filters={
			"thuoc_tam_ung": ma_tam_ung,
			**({"company": cong_ty} if cong_ty is not None else {}),
			"trang_thai": ["!=", TT_TRA_LAI],
		},
		fields=["name", "tong_tien", "so_tien"],
		limit_page_length=0,
	):
		tong += flt(r.get("tong_tien")) or flt(r.get("so_tien"))
	return tong


@frappe.whitelist()
def tam_ung_cua_toi(nguoi=None):
	"""Các phiếu tạm ứng còn dư nợ của một người, để chọn khi lập hoàn ứng.

	Anh Việt 19/08/2026 đặt ô "Thuộc mã Tạm ứng" để *"sau này làm luồng cấn
	trừ hoàn ứng"*. Hàm này là mặt đọc của ô đó.

	Chỉ liệt kê phiếu ĐÃ HOÀN TẤT: tạm ứng chưa chi thì chưa có tiền trong
	tay ai, hoàn ứng cho nó là hoàn một khoản chưa tồn tại.
	"""
	from vagabond.ban_hang import _kiem_quyen

	_kiem_quyen()
	nguoi = (nguoi or "").strip() or frappe.session.user
	# Người thường chỉ thấy tạm ứng của chính mình. Mua hàng và kế toán thấy
	# của mọi người, vì họ là người lập hộ và người đối chiếu.
	if nguoi != frappe.session.user and not (
		_vai() & (VAI_DUYET | VAI_GIAM_DOC | VAI_KE_TOAN)
	):
		nguoi = frappe.session.user

	ra = []
	for r in frappe.get_all(
		DT,
		filters=luong_kin.bo_kin({
			"loai_nghiep_vu": NV_TAM_UNG,
			"nguoi_tao": nguoi,
			"trang_thai": TT_DA_CHI,
		}),
		fields=["name", "ten_khoan_chi", "tong_tien", "so_tien", "creation", "ngay_can_tt", "yeu_cau_phat_sinh"],
		order_by="creation desc",
		limit_page_length=0,
	):
		ung = flt(r.get("tong_tien")) or flt(r.get("so_tien"))
		hoan = _tong_hoan_ung(r["name"])
		con, cong_ty_no, nhac = can_tru_tam_ung(ung, hoan)
		ra.append({
			"ma": r["name"],
			"ten": r.get("ten_khoan_chi") or "",
			"ngay": str(r.get("creation") or "")[:10],
			"ycps_can_thay": bool(r.get("yeu_cau_phat_sinh") and not _ycps_hop_le_317(_trang_thai_ycps_317(r.get("yeu_cau_phat_sinh")))),
			"da_ung": ung,
			"da_hoan_ung": hoan,
			"con_no": con,
			"cong_ty_no_lai": cong_ty_no,
			"nhac": nhac,
		})
	return {"ds": ra, "nguoi": nguoi}


def _phieu_chung_anh(doc, cong_ty=None):
	"""Phiếu khác còn hiệu lực đang dùng đúng ảnh của phiếu này. Chỉ để nhắc.

	Dùng chung ảnh có thể đúng (một bảng phân công, mỗi người một phiếu thưởng)
	hoặc là lập trùng. Máy không đoán, chỉ bày ra cho người duyệt so.
	"""
	urls = {u for d in cac_dong(doc) for u in tep_dinh_kem.doc_ds(d.get("tep"))}
	if not urls:
		return []
	ma = set(frappe.get_all("File", filters={"file_url": ["in", list(urls)], "attached_to_doctype": DT,
		"attached_to_name": ["!=", doc.name]}, pluck="attached_to_name", limit_page_length=0))
	if not ma:
		return []
	loc = {**({"company": cong_ty} if cong_ty is not None else {}), "name": ["in", list(ma - set(luong_kin.ma_an())) or [""]], "trang_thai": ["!=", TT_HUY]}
	if cong_ty is None and not _vai() & (VAI_DUYET | VAI_GIAM_DOC | VAI_KE_TOAN):
		loc["nguoi_tao"] = frappe.session.user
	return [{
		"ma": r.name, "ten": r.ten_khoan_chi or "", "tien": tien_phieu(r),
		"nhan_trang_thai": NHAN_TRANG_THAI.get(r.trang_thai) or r.trang_thai,
	} for r in frappe.get_all(DT, filters=loc, fields=["name", "ten_khoan_chi", "tong_tien", "so_tien", "trang_thai"],
		order_by="creation desc", limit_page_length=0)]


@frappe.whitelist()
def chi_tiet(ma_phieu=None):
	from vagabond.ban_hang import _kiem_quyen

	_kiem_cua_chi_tiet_cu()
	_kiem_quyen()
	return _doc_chi_tiet(ma_phieu=ma_phieu)


def _doc_chi_tiet(ma_phieu=None, cong_ty=None, chi_doc=False):
	"""Một phiếu đầy đủ, kèm bảng kê và tình trạng cấn trừ."""

	if cong_ty is not None and frappe.db.get_value(DT, ma_phieu, "company") != cong_ty:
		frappe.throw("Phiếu không thuộc công ty đang xem.", frappe.PermissionError)
	if not frappe.db.exists(DT, ma_phieu):
		frappe.throw(
			"Không tìm thấy phiếu %s. Vui lòng quay lại danh sách rồi mở phiếu khác." % ma_phieu
		)
	doc = frappe.get_doc(DT, ma_phieu)
	if not chi_doc and doc.nguoi_tao != frappe.session.user and not (
		_vai() & (VAI_DUYET | VAI_GIAM_DOC | VAI_KE_TOAN)
	):
		frappe.throw("Phiếu này của người khác nên không mở được.")
	luong_kin.chan_xem(doc)

	ra = doc.as_dict()
	from vagabond.bo_sao_ke_luong import duoc_bo
	ra["bo_sao_ke_duoc"] = 1 if duoc_bo("ttnb",doc) else 0
	for k in list(ra.keys()):
		if k.startswith("_"):
			ra.pop(k, None)
	ra["nhan_trang_thai"] = NHAN_TRANG_THAI.get(doc.trang_thai) or doc.trang_thai
	# Bù cho phiếu lập thẳng trên Desk, hoặc phiếu cũ lập trước 20/08/2026.
	if not chi_doc and not (ra.get("noi_dung_ck") or "").strip():
		ra["noi_dung_ck"] = noi_dung_ck(doc.name)
		frappe.db.set_value(DT, doc.name, "noi_dung_ck", ra["noi_dung_ck"], update_modified=False)
	# Tính lại ở máy chủ chứ không trả trường đã lưu: nếu vì lý do gì đó
	# trường `tong_tien` lệch với bảng kê thì màn hình phải thấy số ĐÚNG.
	ra["tien"] = tien_phieu(ra)
	ra["hoan_ung_cu"] = 0 if chi_doc else 1 if _phieu_kiem_317(doc, chi_xem=True).get("_hoan_ung_cu") else 0
	ra["can_giam_doc"] = 1 if can_giam_doc_duyet(ra["tien"]) else 0
	ra["so_tep"] = _so_tep(ma_phieu)
	# v871: phiếu Duyệt chi trước chi qua hồ sơ máy soạn, nên người lập xem
	# trạng thái chuyển tiền ở hồ sơ đó.
	ra["la_duyet_truoc"] = 1 if la_duyet_truoc(doc.get("loai_nghiep_vu")) else 0
	if doc.get("nha_cung_cap"):
		ra["ten_ncc"] = frappe.db.get_value("Supplier", doc.nha_cung_cap, "supplier_name") or doc.nha_cung_cap
	if chi_doc and doc.get("ho_so_tt"):
		from vagabond.ho_so_tt import _ma_doc_cong_ty
		if doc.ho_so_tt not in _ma_doc_cong_ty(cong_ty, [doc.ho_so_tt]):
			ra["ho_so_tt"] = ""
	if ra["la_duyet_truoc"] and ra.get("ho_so_tt"):
		from vagabond.ho_so_tt import NHAN as NHAN_HS
		tt_hs = frappe.db.get_value(HO_SO_TT, doc.ho_so_tt, "trang_thai")
		ra["nhan_ho_so_tt"] = NHAN_HS.get(tt_hs) or tt_hs or ""
	# Nút Duyệt chỉ vẽ khi MÁY CHỦ nói người đang xem duyệt được ở BƯỚC HIỆN
	# TẠI. Không để màn hình tự suy theo vai: luật thật còn có "người lập
	# không tự duyệt phiếu của chính mình", mà màn hình thì không biết ai lập.
	duoc, vi_sao = duoc_duyet_khong(
		doc.trang_thai, _vai(), doc.nguoi_tao == frappe.session.user, luong_kin.phieu_la_kin(doc)
	)
	ra["duoc_duyet_buoc_nay"] = 1 if duoc else 0
	ra["gui_duoc"] = 1 if doc.trang_thai == TT_NHAP and doc.nguoi_tao == frappe.session.user else 0
	ra["vi_sao_khong_duyet"] = "" if duoc else vi_sao
	# Nut Huy chi ve ra khi may chu bao nguoi nay du vai giam doc, VA phieu
	# con huy duoc. May chu con chan lai lan nua trong `huy`.
	ra["duoc_sua_huy"] = 1 if giam_doc_sua_huy.duoc_sua_huy(frappe.get_roles()) else 0
	ra["huy_duoc"] = 1 if (
		ra["duoc_sua_huy"] and doc.trang_thai not in (TT_HUY, TT_DA_CHI)
	) else 0
	# Khop lenh chi duoc chua (v294). Phieu phai qua het chuoi duyet va chua
	# co giao dich nao gan vao. Tinh o may chu chu khong de man tu suy, y het
	# nep cua man Phieu hoan tien.
	ra["khop_duoc"] = 1 if (
		doc.trang_thai == TT_HOAN_TAT and not (doc.get("ma_gd") or "").strip()
	) else 0
	tep_doc = _tep_doc(ma_phieu) if chi_doc else None
	ra["tep"] = list(tep_doc.values()) if chi_doc else [
		{
			"url": f["file_url"],
			"ten": ths.ten_hien(f),
			"anh": 1 if tep_dinh_kem.la_anh(f["file_name"]) else 0,
			"duoi": tep_dinh_kem.nhan_duoi(f["file_name"]),
		}
		for f in frappe.get_all(
			"File",
			filters={"attached_to_doctype": DT, "attached_to_name": ma_phieu},
			fields=["file_url", "file_name"] + ths.cot(),
			limit_page_length=0,
		)
	]
	# Tệp của RIÊNG từng khoản chi, để màn hình vẽ hình thu nhỏ ngay dưới
	# khoản đó chứ không dồn hết xuống chân phiếu. Kế toán soi một khoản thì
	# cần đúng tờ chứng từ của khoản ấy.
	for d in ra.get("cac_khoan") or []:
		if chi_doc:
			d["tep_hien"] = [tep_doc[u] for u in tep_dinh_kem.doc_ds(d.get("tep")) if u in tep_doc]
			d["tep"] = [dict(t) for t in d["tep_hien"]]
		else:
			d["tep_hien"] = tep_dinh_kem.hien(d.get("tep"), DT, ma_phieu)
	kw = {"cong_ty": cong_ty} if cong_ty is not None else {}
	ra["trung_anh"] = _phieu_chung_anh(doc, **kw)
	# v1041: kết quả máy soát cho người duyệt, và tháng lương của phiếu thưởng.
	ra.pop("may_doc", None)
	ra["soat"] = None
	if doc.trang_thai in (TT_CHO_DUYET, TT_CHO_KE_TOAN) and _vai() & (VAI_DUYET | VAI_GIAM_DOC | VAI_KE_TOAN):
		from vagabond import ttnb_may_soat
		ra["soat"] = ttnb_may_soat.soat([doc.name])[doc.name]
	ra["la_thuong"] = 1 if la_thuong(doc.get("loai_nghiep_vu")) else 0
	if ra["la_thuong"]:
		from vagabond import ttnb_thuong
		ra["nhan_thang_luong"] = ttnb_thuong.nhan_thang(doc.get("thang_luong"))
		ra["nhac_thuong"] = ttnb_thuong.nhac(doc)

	# Cấn trừ. Phiếu tạm ứng thì nhìn xuống, phiếu hoàn ứng thì nhìn lên.
	ra["can_tru"] = None
	if (doc.loai_nghiep_vu or "") == NV_TAM_UNG:
		hoan = _tong_hoan_ung(ma_phieu, **kw)
		con, cong_ty_no, nhac = can_tru_tam_ung(ra["tien"], hoan)
		ra["can_tru"] = {
			"vai": "tam_ung", "da_ung": ra["tien"], "da_hoan_ung": hoan,
			"con_no": con, "cong_ty_no_lai": cong_ty_no, "nhac": nhac,
			"phieu_hoan": frappe.get_all(
				DT,
				filters={"thuoc_tam_ung": ma_phieu, "trang_thai": ["!=", TT_TRA_LAI], **({"company": cong_ty} if cong_ty is not None else {})},
				fields=["name", "tong_tien", "so_tien", "trang_thai"],
				limit_page_length=0,
			),
		}
	elif doc.get("thuoc_tam_ung") and (cong_ty is None or frappe.db.get_value(DT, doc.thuoc_tam_ung, "company") == cong_ty):
		g = frappe.db.get_value(
			DT, doc.thuoc_tam_ung, ["name", "tong_tien", "so_tien"], as_dict=True
		) or {}
		ung = flt(g.get("tong_tien")) or flt(g.get("so_tien"))
		hoan = _tong_hoan_ung(doc.thuoc_tam_ung, **kw)
		con, cong_ty_no, nhac = can_tru_tam_ung(ung, hoan)
		ra["can_tru"] = {
			"vai": "hoan_ung", "ma_tam_ung": doc.thuoc_tam_ung, "da_ung": ung,
			"da_hoan_ung": hoan, "con_no": con, "cong_ty_no_lai": cong_ty_no,
			"nhac": nhac,
		}
	if chi_doc:
		from vagabond.bo_sao_ke_db import O_BO
		ra["chi_doc"] = 1
		for key in ("so_tk", "ten_tk", "ngan_hang", "noi_dung_ck", "ma_gd", "tk_chi", "tai_khoan_chi", O_BO):
			ra[key] = ""
		for key in ("gui_duoc", "khop_duoc", "bo_sao_ke_duoc", "duoc_duyet_buoc_nay", "huy_duoc", "duoc_sua_huy"):
			ra[key] = 0
		if doc.get("thuoc_tam_ung") and not ra["can_tru"]:
			ra["thuoc_tam_ung"] = ""
	return ra


# ------------------------------------------- chuyển phiếu cũ sang bảng kê


def chuyen_phieu_mot_dong():
	"""Hàm chuyển phiếu một dòng của bản vá cũ, giữ để đối chiếu lịch sử.

	Từ v1123 không gọi khi migrate: bảng kê trống có thể do người dùng đã
	xoá, không phải bằng chứng phiếu chưa được chuyển.

	QT-20 cấm xoá vĩnh viễn, nên hàm này KHÔNG xoá gì cả: các trường cũ trên
	phiếu cha vẫn nằm nguyên đó, chỉ thêm một dòng bảng kê chép lại đúng nội
	dung ấy. Phiếu cũ mở ra vẫn đọc được, và từ nay đọc được bằng cùng một
	màn hình với phiếu mới.

	Phiếu đang có dòng thì bỏ qua. Điều kiện này không bảo vệ được phiếu
	đã bị xoá hết bảng kê, nên không được dùng làm bước cập nhật lặp lại.

	Ánh xạ loại chứng từ: cờ cũ chỉ có hai giá trị, có VAT và không VAT. Có
	VAT thì về dòng "Hoá đơn VAT", không VAT thì về "Bảng kê không hoá đơn"
	chứ KHÔNG về "Không có chứng từ" - phiếu cũ nào cũng đã bắt buộc đính
	kèm ảnh bill rồi, nên nói là không có chứng từ thì sai với thực tế.
	"""
	da_co = set()
	for r in frappe.get_all(
		"Vagabond De Nghi Chi Dong", fields=["parent"], limit_page_length=0
	):
		da_co.add(r["parent"])

	chuyen, bo_qua = 0, 0
	for r in frappe.get_all(
		DT,
		fields=[
			"name", "ten_khoan_chi", "so_tien", "phan_loai", "chung_tu_thue",
			"so_hoa_don", "ngay_hoa_don", "mst", "tk_chi_phi",
		],
		limit_page_length=0,
	):
		if r["name"] in da_co:
			bo_qua += 1
			continue
		co_vat = (r.get("chung_tu_thue") or "").strip() == CT_CO_VAT
		loai = "Hoá đơn VAT" if co_vat else "Bảng kê không hoá đơn"
		if not frappe.db.exists(DM_CT, loai):
			loai = None
		try:
			# Ghi thẳng vào bảng con, KHÔNG qua doc.save(): save sẽ chạy
			# before_validate, mà hàm đó có thể chặn phiếu cũ vì luật nay đã
			# khác luật lúc phiếu được lập. Đây là cách chuyển của bản vá cũ;
			# từ v1123 hàm không còn được gọi trong migrate.
			dong = frappe.get_doc({
				"doctype": "Vagabond De Nghi Chi Dong",
				"parent": r["name"],
				"parenttype": DT,
				"parentfield": "cac_khoan",
				"idx": 1,
				"noi_dung": r.get("ten_khoan_chi") or "Khoản chi",
				"so_tien": flt(r.get("so_tien")),
				"phan_loai": r.get("phan_loai") or None,
				"loai_chung_tu": loai,
				"tk_chi_phi": r.get("tk_chi_phi") or None,
				"so_hoa_don": r.get("so_hoa_don") if co_vat else None,
				"ngay_hoa_don": r.get("ngay_hoa_don") if co_vat else None,
				"mst": r.get("mst") if co_vat else None,
				"ghi_chu": "Chuyển tự động từ phiếu một dòng ngày 20/08/2026.",
			})
			dong.flags.ignore_permissions = True
			dong.db_insert()
			frappe.db.set_value(
				DT, r["name"], "tong_tien", flt(r.get("so_tien")), update_modified=False
			)
			chuyen += 1
		except Exception:
			frappe.log_error(
				frappe.get_traceback(), "de_nghi_chi: chuyen phieu %s loi" % r["name"]
			)
	if chuyen:
		frappe.db.commit()
	return {"chuyen": chuyen, "bo_qua": bo_qua}


# ================================ đối soát ngân hàng cho phiếu TTNB
#
# Anh Việt 20/08/2026: *"Khi phiếu đã được duyệt và kế toán đi tiền từ ngân
# hàng OCB, em hãy nối logic Webhook SePay (tương tự luồng hoàn tiền MB) vào
# phiếu TTNB này. Khi dòng tiền ra khớp, hệ thống tự động đổi trạng thái
# phiếu thành 'Đã chi'."*
#
# Cùng một cơ chế với luồng hoàn tiền, và cố ý dùng lại đúng bài học của nó:
# một dòng tiền ra chỉ khớp cho MỘT phiếu (xem v238), và tiền đã ra là SỰ
# THẬT nên ghi xuống ngay chứ không gộp vào một giao dịch cơ sở dữ liệu với
# việc khác (xem v234).

BT = "Bank Transaction"


def noi_dung_ck(ma_phieu):
	"""Nội dung chuyển khoản cho một phiếu. THUẦN.

	Chính chuỗi này là thứ duy nhất phép đối soát bám vào, nên nó phải chứa
	nguyên mã phiếu và không được có dấu tiếng Việt: nhiều ngân hàng bỏ dấu
	hoặc cắt bớt nội dung, và một mã bị cắt là một phiếu không bao giờ tự
	khớp được.
	"""
	return ("THE VAGABOND %s" % str(ma_phieu or "").replace("-", "")).strip()


def khop_noi_dung(mo_ta, ma_phieu):
	"""Nội dung chuyển khoản này có mang mã phiếu kia không. THUẦN.

	Từ v294 uỷ quyền cho `doi_soat_sepay.co_ma`, phép khớp DUY NHẤT của cả hệ.

	Bản cũ ở đây là bản LỎNG NHẤT trong repo: nó chỉ hỏi "chuỗi đã gọt có
	chứa mã đã gọt không", không chặn chữ số đầu nào. Nên "TTNB2608001" dính
	vào một dòng chứa "TTNB26080012", tức phiếu số 1 ăn nhầm tiền của phiếu
	số 12.

	Chỗ này nguy hơn mọi chỗ khác vì đây là đường DUY NHẤT webhook SePay gọi
	thẳng: `sepay._webhook` gọi `khi_co_giao_dich` ngay khi tiền về, và phiếu
	tự nhảy sang "Đã chi" mà không ai bấm nút nào. Bản chung chặn chữ số cả
	hai đầu nên hết cửa ăn nhầm.
	"""
	from vagabond.khop_sao_ke import co_ma

	return co_ma(mo_ta, ma_phieu)


def _gd_da_chiem_ttnb(tru_phieu=None):
	"""Giao dịch nào đã được một phiếu TTNB khác chiếm.

	Bài học v238 của luồng hoàn tiền, mang nguyên sang đây: một dòng tiền ra
	trên sao kê là MỘT lần tiền rời khỏi tài khoản. Cho hai phiếu cùng trỏ
	vào nó là ghi nhận hai lần chi cho một lần chuyển.
	"""
	loc = {"trang_thai": ["!=", TT_TRA_LAI], "ma_gd": ["!=", ""]}
	if tru_phieu:
		loc["name"] = ["!=", tru_phieu]
	ra = {}
	for r in frappe.get_all(DT, filters=loc, fields=["name", "ma_gd"], limit_page_length=0):
		ma = (r.get("ma_gd") or "").strip()
		if ma:
			ra.setdefault(ma, r["name"])
	return ra


LOI_DCT_DOI_SOAT = "Phiếu Duyệt chi trước chi qua hồ sơ chi máy soạn; khớp sao kê ở hồ sơ đó, không khớp ở phiếu."


def _loi_phieu_chua_duyet(doc):
	if la_duyet_truoc(doc.get("loai_nghiep_vu")):
		return LOI_DCT_DOI_SOAT
	if doc.get("trang_thai") != TT_HOAN_TAT:
		return "Kế toán chưa duyệt phiếu. Kiểm chứng từ và duyệt trước khi đối soát tiền ra."
	return None


def _phieu_cho_chi():
	"""Các phiếu đã duyệt xong, đang chờ tiền ra.

	CHỈ những phiếu đã qua hết chuỗi duyệt. Phiếu còn ở Nháp hoặc còn chờ
	duyệt mà tự nhảy sang Đã chi vì ngân hàng tình cờ có một khoản trùng nội
	dung là chuyện không được phép xảy ra.
	"""
	return frappe.get_all(
		DT,
		# v871: phiếu Duyệt chi trước chi qua hồ sơ chi máy soạn, đối soát ở hồ
		# sơ đó; khớp thêm ở đây là một lần tiền ra ghi hai nơi.
		filters={"trang_thai": TT_HOAN_TAT, "loai_nghiep_vu": ["!=", NV_DUYET_TRUOC]},
		fields=["name", "tong_tien", "so_tien", "trang_thai"],
		limit_page_length=0,
	)


def _khi_khop_ttnb(doc, ma_gd):
	"""Việc phải làm sau khi một dòng tiền ra đã khớp vào phiếu TTNB.

	Tầng chung đã ghi `ma_gd` và commit TRƯỚC khi gọi hàm này, nên một lỗi ở
	đây không xoá mất dấu "tiền đã ra và đã khớp".
	"""
	frappe.db.set_value(DT, doc.name, {
		"trang_thai": TT_DA_CHI,
		"ngay_da_chi": now_datetime(),
	})
	frappe.db.commit()
	_het_viec(doc.name)
	_bao_da_chi(doc, ma_gd)
	return None


def _bao_da_chi(doc, ma_gd=""):
	"""v613 (anh Việt 27/10/2026): khoản chi đã khớp sao kê thì báo Zalo cho kế toán và người lập.
	Chạy SAU commit của bước khớp; lỗi lẻ không đụng tới dấu đã chi."""
	try:
		from vagabond import kenh_zalo

		tien = tien_phieu(doc.as_dict() if hasattr(doc, "as_dict") else doc)
		dong = ["%s đ · %s" % (_tien(tien), (doc.get("ten_khoan_chi") or "").strip() or "đề nghị chi"),
			"Người lập: %s" % (frappe.utils.get_fullname(doc.get("nguoi_tao")) if doc.get("nguoi_tao") else "chưa rõ")]
		if luong_kin.phieu_la_kin(doc):
			dong = [luong_kin.CAU_TIN]
		elif ma_gd:
			dong.append("Đã khớp giao dịch ngân hàng %s" % ma_gd)
		# v940 (B3): tiền đã đi thì người LẬP là người cần biết; chưa nối Zalo thì cả phòng như cũ.
		lap = doc.get("nguoi_tao")
		kenh_zalo.bao_hoac_ghi_loi("thong_bao", "cong_no", "%s %s đã chi xong" % (_ten_tin(doc), doc.name), dong,
			link=frappe.utils.get_url(duong_mo(doc.name)), khoa="de-nghi-chi-da-chi:%s" % doc.name,
			nguon=doc.name, ma_tin="kt_de_nghi_chi_da_chi", nguoi_giu=[[lap]] if lap else None)
		frappe.db.commit()
	except Exception as e:
		from vagabond.loi_csdl import chet_giao_dich
		if chet_giao_dich(e):
			raise
		frappe.log_error(frappe.get_traceback(), "de_nghi_chi: bao zalo da chi loi")


def _loi_nguon_chi_ttnb(g):
	"""TTNB xác nhận nhân viên đã nhận tiền, không xác nhận công ty đã hoàn ứng.

	Anh Việt 16/09/2026: người ứng trả nhân viên từ tài khoản 141 cá nhân,
	rồi nối chính khoản đó vào APP để công ty hoàn. Không đổi cờ tài khoản.
	"""
	from vagabond.hoan_ung_noi_bo import nguon_chi
	b = nguon_chi((g or {}).get("bank_account"))
	if b.get("cong_ty") or b.get("tam_ung"):
		return ""
	return ("Tài khoản chưa được khai là nguồn chi công ty hoặc quỹ tạm ứng 141 "
		"của người ứng. Nhờ kế toán kiểm Bank Account: tài khoản sổ cái, Party "
		"và trạng thái hoạt động; không đổi tài khoản cá nhân thành tài khoản công ty.")


def _quyen_phieu_ttnb(ma):
	"""Phiếu lương, thưởng: cửa đối soát dùng chung cũng chỉ mở cho người được xem phiếu (Codex PR 1517)."""
	if frappe.db.exists(DT, ma):
		luong_kin.chan_xem(frappe.get_doc(DT, ma))


def _khai_doi_soat():
	"""Khai luồng thanh toán nội bộ vào sổ đối soát SePay dùng chung.

	VÌ SAO LUỒNG NÀY CẦN NÚT THỦ CÔNG NHẤT TRONG CẢ HỆ (anh Việt 24/08/2026)
	----------------------------------------------------------------------
	Đây là đường DUY NHẤT webhook SePay gọi thẳng: tiền về là phiếu tự nhảy
	sang "Đã chi", không ai bấm nút nào. Mà trước v294 nó KHÔNG có đường lui.
	Kế toán gõ nội dung thiếu một chữ là phiếu nằm mãi ở "Chờ kế toán", và
	không có nút nào để người nhìn sao kê rồi chỉ đúng dòng.

	Trạng thái "Bi tra lai" phải nhả giao dịch ra, vì tiền đó hoặc chưa ra,
	hoặc đã được thu lại bằng một phiếu khác.
	"""
	from vagabond import doi_soat_sepay as dss

	dss.khai(
		loai="ttnb",
		doctype=DT,
		chieu=dss.RA,
		ma_do=lambda d: d.name,
		so_tien=lambda d: flt(d.get("tong_tien")) or flt(d.get("so_tien")),
		dang_cho={"trang_thai": TT_HOAN_TAT, "loai_nghiep_vu": ["!=", NV_DUYET_TRUOC]},
		khi_khop=_khi_khop_ttnb,
		ten_man="Thanh toán nội bộ",
		loc_chiem={"trang_thai": ["!=", TT_TRA_LAI]},
		loi_giao_dich=_loi_nguon_chi_ttnb,
		loi_phieu=_loi_phieu_chua_duyet,
		quyen_phieu=_quyen_phieu_ttnb,
	)


_khai_doi_soat()


@frappe.whitelist()
def tim_gd_ra(phieu=None, so_ngay=45, tu_khoa=""):
	"""Các dòng tiền RA có thể là lệnh chi của phiếu TTNB này.

	Uỷ quyền cho `doi_soat_sepay.ung_vien`. Mã dò chính là mã phiếu, ví dụ
	`TTNB-26-08-00001`, và nội dung chuyển khoản do `noi_dung_ck` sinh ra đã
	mang sẵn mã đó.
	"""
	from vagabond.doi_soat_sepay import ung_vien

	if phieu and frappe.db.exists(DT, phieu):
		luong_kin.chan_xem(frappe.get_doc(DT, phieu))
	return ung_vien("ttnb", phieu, so_ngay=so_ngay, tu_khoa=tu_khoa)


@frappe.whitelist()
def khop_tay(phieu=None, gd=None):
	"""Gắn tay một dòng tiền ra vào phiếu TTNB, rồi chuyển phiếu sang Đã chi.

	Uỷ quyền cho `doi_soat_sepay.khop_tay`. Doctype này chưa có ô riêng ghi
	tên người khớp tay, nên tầng chung ghi vào nhật ký tài liệu.
	"""
	from vagabond.doi_soat_sepay import khop_tay as chung

	if phieu and frappe.db.exists(DT, phieu):
		luong_kin.chan_xem(frappe.get_doc(DT, phieu))
	if isinstance(gd,list) or (isinstance(gd,str) and gd.lstrip().startswith("[")):
		return chung("ttnb",phieu,gd)
	if not frappe.db.exists(DT, phieu):
		frappe.throw("Không tìm thấy phiếu %s. Vui lòng tải lại danh sách." % phieu)
	d = frappe.get_doc(DT, phieu)
	if la_duyet_truoc(d.get("loai_nghiep_vu")):
		frappe.throw(LOI_DCT_DOI_SOAT)
	if d.trang_thai == TT_DA_CHI:
		frappe.throw(
			"Phiếu %s đã ở trạng thái Đã chi với giao dịch %s rồi. Khớp lại là "
			"ghi hai lần cho một lần tiền ra." % (phieu, d.get("ma_gd") or "(không rõ)")
		)
	if d.trang_thai != TT_HOAN_TAT:
		frappe.throw(
			"Phiếu %s đang ở trạng thái %s, chưa qua hết chuỗi duyệt nên chưa "
			"khớp lệnh chi được." % (phieu, d.trang_thai)
		)
	return chung("ttnb", phieu, gd)


@frappe.whitelist()
def doi_soat(so_ngay=30):
	"""Tìm dòng tiền RA trên sao kê khớp với phiếu TTNB đang chờ chi.

	Chạy được bằng tay từ màn Danh sách, và chạy theo giờ qua
	`doi_soat_tu_dong`.
	"""
	from vagabond.ban_hang import _kiem_quyen

	_kiem_quyen()
	ds = _phieu_cho_chi()
	if not ds:
		return {"da_khop": 0, "xem_xet": [], "ghi_chu": "Không có phiếu nào đang chờ chi."}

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
		frappe.log_error(frappe.get_traceback(), "de_nghi_chi: doc sao ke loi")
		return {"da_khop": 0, "xem_xet": [], "ghi_chu": "Chưa đọc được sao kê ngân hàng."}
	gds = [g for g in gds if not _loi_nguon_chi_ttnb(g)]

	da_chiem = _gd_da_chiem_ttnb()
	from vagabond.doi_soat_sepay import ly_do_tai_khoan_sepay, nhan_tai_khoan, tai_khoan_duoc_khop
	nhan, _, _ = nhan_tai_khoan()
	# Cùng phạm vi với hai cửa ghi kia. Đọc MỘT lần cho cả mẻ quét.
	cho_phep_tk = tai_khoan_duoc_khop()
	da, xem, da_khop_rows = 0, [], []
	for d in ds:
		from vagabond.bo_sao_ke_luong import tu_dong_mot
		bo = tu_dong_mot("ttnb",d["name"],gds)
		if bo is not None:
			if bo.get("ok"):
				da += 1
				da_khop_rows.append({"phieu":d["name"],"giao_dich":bo.get("gd")})
			else:
				xem.append(bo)
			continue

	da_khop_rows, xem = luong_kin.bo_ket_qua_khop(da_khop_rows, xem)
	return {
		"da_khop": da, "da_khop_rows": da_khop_rows[:5], "xem_xet": xem, "so_phieu_quet": len(ds),
		"ghi_chu": "" if da or xem else "Chưa có dòng tiền ra nào khớp phiếu đang chờ chi.",
	}


def doi_soat_tu_dong():
	"""Chạy theo giờ. Tự thoát nếu không có phiếu nào chờ."""
	try:
		frappe.set_user("Administrator")
		doi_soat()
	except Exception:
		frappe.log_error(frappe.get_traceback(), "de_nghi_chi: doi soat tu dong loi")


def khi_co_giao_dich(ma_bt):
	"""Gọi ngay sau khi webhook SePay ghi một dòng sao kê mới.

	Nhờ vậy phiếu chuyển sang Đã chi trong vài giây thay vì chờ tới nhịp
	chạy theo giờ. Hàm này KHÔNG BAO GIỜ được nem lỗi ra ngoài: webhook đã
	ghi xong dòng tiền rồi, làm hỏng phản hồi trả về cho SePay là khiến họ
	gửi lại mãi.
	"""
	try:
		g = frappe.db.get_value(
			BT, ma_bt,
			["name", "withdrawal", "description", "reference_number", "bank_account"],
			as_dict=True,
		)
		if not g or flt(g.get("withdrawal")) <= 0:
			return
		if _loi_nguon_chi_ttnb(g):
			return
		from vagabond.doi_soat_sepay import ly_do_tai_khoan_sepay
		if ly_do_tai_khoan_sepay(g.get("bank_account")):
			# Cùng luật với mọi đường ghi khác. Không ghi thì cũng không im:
			# dòng vẫn nằm trong sao kê, người mở màn khớp tay sẽ thấy nó mờ
			# kèm lý do.
			return
		mo_ta = "%s %s" % (g.get("description") or "", g.get("reference_number") or "")
		da_chiem = _gd_da_chiem_ttnb()
		if da_chiem.get(g["name"]):
			return
		for d in _phieu_cho_chi():
			if not khop_noi_dung(mo_ta, d["name"]):
				continue
			from vagabond import doi_soat_sepay as dss
			from vagabond.bo_sao_ke_luong import tu_dong_mot
			bo = tu_dong_mot("ttnb",d["name"],dss.dong_sao_ke(dss.RA,45))
			return

	except Exception:
		frappe.log_error(frappe.get_traceback(), "de_nghi_chi: khop ngay sau webhook loi")


@frappe.whitelist()
def xuat_excel(chip="tat_ca", so_ngay=30, tim="", nguoi_lap=""):
	from vagabond.ban_hang import _kiem_quyen
	from vagabond.quyen_vao import kiem_doc_o
	kiem_doc_o("DSTTNB", lambda: None)
	_kiem_quyen()
	return _doc_xuat_excel(chip=chip, so_ngay=so_ngay, tim=tim, nguoi_lap=nguoi_lap)


def _doc_xuat_excel(chip="tat_ca", so_ngay=30, tim="", nguoi_lap="", cong_ty=None, chi_doc=False):
	"""Xuất đúng phạm vi người dùng được xem, mọi dòng của bộ lọc."""
	import base64
	from frappe.utils.xlsxutils import make_xlsx

	loc = luong_kin.bo_kin({"company": cong_ty} if cong_ty is not None else {}, man_chi=True)
	if not chi_doc and not (_vai() & (VAI_DUYET | VAI_GIAM_DOC | VAI_KE_TOAN)):
		loc["nguoi_tao"] = frappe.session.user
	elif nguoi_lap and (_vai() & (VAI_DUYET | VAI_KE_TOAN | VAI_GIAM_DOC)):
		loc["nguoi_tao"] = nguoi_lap
	if cint(so_ngay) > 0:
		loc["creation"] = [">=", frappe.utils.add_days(nowdate(), -cint(so_ngay))]
	gan_loc_chip(loc, chip)
	from vagabond import tim_kiem

	hoac = [tim_kiem.loc_ten(DT, tim, ["name", "ten_khoan_chi"])] if tim else None
	ten = frappe.get_all(DT, filters=loc, or_filters=hoac, pluck="name", order_by="creation desc", limit_page_length=0)
	bang = [["Mã phiếu", "Ngày lập", "Người lập", "Loại nghiệp vụ", "Phân loại", "Tên khoản chi", "Số hoá đơn", "Ngày hoá đơn", "MST người bán", "Hoá đơn VAT", "Tiền khoản", "Tổng phiếu", "Trạng thái", "Người duyệt", "Ngày duyệt", "Mã giao dịch", "Ngày đã chi", "Mã tạm ứng", "Mã YCPS"]]
	for ma in ten:
		d = frappe.get_doc(DT, ma)
		for i, k in enumerate(cac_dong(d) or [{}]):
			bang.append([d.name, str(d.creation), frappe.get_cached_value("User", d.nguoi_tao, "full_name") or "", d.loai_nghiep_vu, k.get("phan_loai"), k.get("noi_dung") or d.ten_khoan_chi, k.get("so_hoa_don"), str(k.get("ngay_hoa_don") or ""), k.get("mst"), "Có" if k.get("so_hoa_don") else "Không", flt(k.get("so_tien")), tien_phieu(d) if i == 0 else None, NHAN_TRANG_THAI.get(d.trang_thai), d.get("duyet_boi") or "", str(d.get("duyet_luc") or ""), ("" if chi_doc else d.ma_gd), str(d.ngay_da_chi or ""), (d.thuoc_tam_ung if cong_ty is None or not d.thuoc_tam_ung or frappe.db.get_value(DT, d.thuoc_tam_ung, "company") == cong_ty else ""), d.yeu_cau_phat_sinh])
	# Nội dung do người dùng nhập phải là chữ, không thành công thức Excel.
	bang = [[("\'" + v if isinstance(v, str) and v.lstrip().startswith(("=", "+", "-", "@")) else v) for v in row] for row in bang]
	tep = make_xlsx(bang, "Thanh toan noi bo")
	return {"ten_file": "thanh-toan-noi-bo-%s.xlsx" % nowdate(), "b64": base64.b64encode(tep.getvalue()).decode()}


@frappe.whitelist()
def ycps_cua_toi():
	"""Chỉ trả mã/mục đích YCPS liên quan, không mở quyền toàn DocType."""
	if frappe.session.user == "Guest":
		frappe.throw("Cần đăng nhập để chọn YCPS.", frappe.PermissionError)
	if not frappe.db.exists("DocType", "RnD Purchase Request"):
		frappe.throw("Chưa có phân hệ YCPS. Nhờ quản trị kiểm cấu hình yêu cầu mua hàng.")
	duoc_chia = frappe.get_all("DocShare", filters={"share_doctype": "RnD Purchase Request",
		"user": frappe.session.user, "read": 1}, pluck="share_name", limit_page_length=0)
	lien_quan = {"owner": frappe.session.user, "name": ["in", duoc_chia]}
	if frappe.get_meta("RnD Purchase Request").has_field("nguoi_yeu_cau"):
		lien_quan["nguoi_yeu_cau"] = frappe.session.user
	return {"ds": frappe.get_all("RnD Purchase Request", filters={
		"trang_thai": ["not in", ["Huỷ", "Hủy"]], "docstatus": ["!=", 2]}, or_filters=lien_quan,
		fields=["name", "muc_dich"], limit_page_length=0)}


def _cong_ty_doc_dsttnb():
	from vagabond.ban_hang import QUYEN_BAN_HANG
	from vagabond.ncc import _cong_ty_doc
	return None if set(frappe.get_roles()) & QUYEN_BAN_HANG else _cong_ty_doc()


def _tep_doc(ma_phieu):
	from urllib.parse import urlencode
	ra = {}
	for f in frappe.get_all("File", filters={"attached_to_doctype": DT, "attached_to_name": ma_phieu},
			fields=["name", "file_url", "file_name"] + ths.cot(), limit_page_length=0):
		ra[f.file_url] = {"url": "/api/method/vagabond.de_nghi_chi.tai_tep_dsttnb?" + urlencode({"ma_phieu": ma_phieu, "tep": f.name}),
			"ten": ths.ten_hien(f), "anh": 1 if tep_dinh_kem.la_anh(f.file_name) else 0, "duoi": tep_dinh_kem.nhan_duoi(f.file_name)}
	return ra


@frappe.whitelist()
def tai_tep_dsttnb(ma_phieu, tep):
	from vagabond.quyen_vao import kiem_doc_o
	kiem_doc_o("DSTTNB", _kiem_quyen_doc_cu)
	ct = _cong_ty_doc_dsttnb()
	_doc_chi_tiet(ma_phieu, cong_ty=ct, chi_doc=ct is not None)
	if not frappe.db.exists("File", {"name": tep, "attached_to_doctype": DT, "attached_to_name": ma_phieu}):
		frappe.throw("Tệp không thuộc phiếu đang xem.", frappe.PermissionError)
	f = frappe.get_doc("File", tep)
	frappe.local.response.update({"filename": f.file_name, "filecontent": f.get_content(), "type": "download"})


@frappe.whitelist()
def chi_tiet_dsttnb(ma_phieu=None):
	from vagabond.quyen_vao import kiem_doc_o
	kiem_doc_o("DSTTNB", _kiem_quyen_doc_cu)
	ct = _cong_ty_doc_dsttnb()
	return _doc_chi_tiet(ma_phieu=ma_phieu, cong_ty=ct, chi_doc=ct is not None)


@frappe.whitelist()
def ds_man_dsttnb(chip="tat_ca", so_ngay=30, tim="", so_dong=100, nguoi_lap=""):
	from vagabond.quyen_vao import kiem_doc_o
	kiem_doc_o("DSTTNB", _kiem_quyen_doc_cu)
	ct = _cong_ty_doc_dsttnb()
	return _doc_ds_man(chip=chip, so_ngay=so_ngay, tim=tim, so_dong=so_dong, nguoi_lap=nguoi_lap, cong_ty=ct, chi_doc=ct is not None)


@frappe.whitelist()
def xuat_excel_dsttnb(chip="tat_ca", so_ngay=30, tim="", nguoi_lap=""):
	from vagabond.quyen_vao import kiem_doc_o
	kiem_doc_o("DSTTNB", _kiem_quyen_doc_cu)
	ct = _cong_ty_doc_dsttnb()
	return _doc_xuat_excel(chip=chip, so_ngay=so_ngay, tim=tim, nguoi_lap=nguoi_lap, cong_ty=ct, chi_doc=ct is not None)


def _kiem_quyen_doc_cu():
	from vagabond.ban_hang import _kiem_quyen
	return _kiem_quyen()


def _kiem_cua_chi_tiet_cu():
	"""Chi tiết sau lập DNC và từ Việc cần làm giữ vai/phạm vi phiếu cũ."""
	from vagabond.quyen_vao import duoc_vao
	if all(duoc_vao(o) is False for o in ("APPTT", "DUCHI", "DSTTNB", "DNC")):
		frappe.throw("Bạn chưa được vào mục này.", frappe.PermissionError)
