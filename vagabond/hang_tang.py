# -*- coding: utf-8 -*-
"""Phương thức thanh toán "Hàng tặng" và luồng giám đốc duyệt.

Anh Việt đặt bài 31/08/2026:

    *"Anh đang muốn làm thêm 1 phương thức thanh toán nữa là 'Hàng tặng'.
    Máy sẽ cho ghi sổ mà không cần đối soát, xuất hoá đơn nguyên giá sản
    phẩm và ghi trên hoá đơn ở phần ghi chú khi xuất hoá đơn. Nhưng với
    những đơn chọn phương thức này thì em cho anh luồng gửi giám đốc duyệt
    đơn được không để tránh gian lận. Lập 1 màn duyệt đơn tặng bên phân hệ
    kế toán để anh vào duyệt thì đơn sẽ để đó chờ ghi sổ."*

KHÁC GÌ VỚI `qua_tang_hoa_don.py`
=================================
Hai đường tặng, khác nhau ở chỗ ai duyệt và duyệt lúc nào.

`qua_tang_hoa_don` là quà VIP có KẾ HOẠCH: đợt tặng quà đã lập từ trước,
đã duyệt từng khách từng món, hoá đơn chỉ là bước cuối. Duyệt xảy ra trước
khi bán.

Tệp này là hàng tặng PHÁT SINH tại quầy: khách phàn nàn nên tặng lại một
cái bánh, đối tác ghé chơi, KOL tới chụp hình. Không ai lập kế hoạch trước
được, nên duyệt phải xảy ra SAU khi đơn đã lập và TRƯỚC khi đơn vào sổ.

Hai đường dùng chung ba thứ, cố ý không chép lại: câu ghi chú trên từng
dòng hàng, hình dạng bút toán gạt công nợ, và ô Tài khoản chi phí biếu
tặng trong Cài đặt. Xem `qua_tang_hoa_don.them_ghi_chu`, `dong_but_toan`
và `_tk_chi_phi`.

BỐN HÀNG RÀO CHỐNG GIAN LẬN
===========================
1. Không ghi sổ được khi chưa duyệt. Chặn ở `before_submit`, tức là cửa
   thật, không phải chỉ giấu nút trên màn hình.
2. Bắt buộc khai LÝ DO tặng và LOẠI tặng ngay lúc lưu. Không có ô nào để
   trống cho qua, vì "tặng khách" không nói được gì khi rà lại cuối tháng.
3. DẤU VÂN ĐƠN. Duyệt xong mà sửa đơn - thêm món, đổi số lượng, đổi tiền -
   thì đơn tự rơi về Chờ duyệt. Không có hàng rào này thì xin duyệt một cái
   bánh mì rồi sửa thành một cái bánh kem là xong.
4. Giám đốc duyệt, không phải quản lý ca. Xem `VAI_DUYET`.

VÌ SAO KHÔNG CẦN ĐỐI SOÁT
=========================
Đối soát là việc so tiền đã về ngân hàng với tiền trên đơn. Đơn hàng tặng
không có đồng nào về, nên không có gì để soát. Phép "đơn này ghi sổ được
chưa" bên `ghi_so_dieu_kien` vốn chỉ đòi mã tham chiếu với phương thức có
bật cờ bắt buộc, và đòi tiền về với riêng Chuyển khoản, nên Hàng tặng đi
qua tự nhiên. Cái duy nhất phải thêm vào đó là câu "đang chờ giám đốc
duyệt".

TIỀN KHÔNG BAO GIỜ VỀ, KHÁC VỚI TIỀN CHƯA VỀ
=============================================
Màn Chốt ca chia phương thức theo lúc tiền vào két. Hàng tặng không thuộc
nhóm nào có sẵn: không phải tiền vào ngay, không phải bên thứ ba giữ rồi
trả sau, cũng không phải khách nợ phải đi đòi. Nên `pt_thanh_toan` có thêm
nhóm thứ tư `TIEN_KHONG_THU`. Xếp nhầm nó vào ba nhóm cũ thì thu ngân đếm
tiền xong sẽ thấy thiếu đúng bằng số hàng đã tặng, mà không hiểu vì sao.
"""

import hashlib

from vagabond.bo_loc_luu import khop_loc, tri_sach

# --------------------------------------------------------------- phần thuần
#
# Đặt trên `import frappe` để bộ kiểm thử tầng khung chạy được ở CI tay
# không. Ca kiểm ở khung/kiem_thu/thu_hang_tang.py.

PT_TANG = "Hàng tặng"

TT_CHO = "Chờ duyệt"
TT_DUYET = "Đã duyệt"
TT_TU_CHOI = "Từ chối"
TT_DS = (TT_CHO, TT_DUYET, TT_TU_CHOI)

# Loại tặng. Bắt chọn một cái ngay lúc lập, để cuối tháng còn cộng ra được
# tiệm đã tặng đi bao nhiêu cho việc gì. Khoá không dấu để lưu vào cơ sở dữ
# liệu, nhãn có dấu để hiện lên màn.
LOAI_TANG = (
	("vip", "Khách VIP, khách quen"),
	("den_bu", "Đền bù sự cố cho khách"),
	("marketing", "Marketing, KOL, chụp hình"),
	("doi_tac", "Đối tác, ngoại giao"),
	("noi_bo", "Nội bộ, thử món, đào tạo"),
	("khac", "Khác"),
)
NHAN_LOAI = dict(LOAI_TANG)

# Loại tặng BẮT BUỘC có ảnh chứng minh (anh Việt duyệt 31/08/2026).
#
# Chỉ đền bù sự cố. Lý do: ba loại kia có dấu vết ở nơi khác - khách VIP có
# phiếu tặng quà, marketing có kế hoạch, đối tác có lịch hẹn. Riêng "đền bù
# sự cố" thì bằng chứng duy nhất là cái bánh hỏng, mà cái đó chỉ còn lại
# trong một tấm ảnh. Không có ảnh thì bất kỳ ai cũng khai được là đền bù.
LOAI_CAN_ANH = ("den_bu",)

# Lý do tặng CHỌN SẴN (anh Việt duyệt 20/10/2026, v607).
#
# Ca gốc: đơn #95631, cửa hàng bảo đã ghi lý do mà đơn vẫn trống. Nguyên
# nhân là nút "Lưu phương thức thanh toán" chỉ lưu phương thức, bỏ qua ô
# lý do. Anh Việt: *"Cho liệt kê những lý do ra cho anh duyệt rồi map lên
# để chỉ việc chọn chứ không cần phải viết tay mất thời gian"*.
#
# Dựng từ 76 đơn tặng thật. Mỗi dòng: (mã, loại tặng, nhãn, cần thêm gì).
# "Cần thêm" là ô phải điền kèm theo lý do:
#   nguoi    tên người nhận (máy lấy sẵn tên khách trên đơn, sửa được)
#   kol      tên KOL hoặc tên chương trình
#   doi_tac  tên đối tác
#   tay      lý do gõ tay, ít nhất TOI_THIEU_TAY ký tự (chỉ có lý do Khác)
#   ""       không cần gì thêm
# Lý do lưu xuống ô vgb_tang_ly_do dạng "<nhãn>: <phần thêm>", mã lưu riêng
# ở vgb_tang_ma_ly_do để báo cáo cộng theo lý do mà không phải dò chữ.
LY_DO_SAN = (
	("V1", "vip", "Tặng sinh nhật khách", "nguoi"),
	("V2", "vip", "Quà lễ, Tết, Trung thu cho khách thân thiết", "nguoi"),
	("V3", "vip", "Quà cảm ơn khách quen", "nguoi"),
	("V4", "vip", "Đổi thẻ tích điểm (Croissant)", "nguoi"),
	("D1", "den_bu", "Giao trễ đơn", "nguoi"),
	("D2", "den_bu", "Sót món, sót đơn", "nguoi"),
	("D3", "den_bu", "Bánh hỏng, sai mẫu", "nguoi"),
	("D4", "den_bu", "Phục vụ nhầm tại quầy", "nguoi"),
	("M1", "marketing", "KOL, KOC đánh giá", "kol"),
	("M2", "marketing", "Giveaway, minigame", "kol"),
	("M3", "marketing", "Chụp hình, quay sản phẩm", "kol"),
	("T1", "doi_tac", "Quà doanh nghiệp, đối tác", "doi_tac"),
	("T2", "doi_tac", "Tài trợ sự kiện", "doi_tac"),
	("N1", "noi_bo", "Thử món, kiểm mẻ", ""),
	("N2", "noi_bo", "Sinh nhật, phúc lợi nhân viên", "nguoi"),
	("N3", "noi_bo", "Ban giám đốc dùng, biếu", "nguoi"),
	("K1", "khac", "Từ thiện, cúng dường", ""),
	("K2", "khac", "Khác", "tay"),
)

# Nhãn của ô "cần thêm", hiện ngay trên màn và trong câu báo thiếu.
NHAN_CAN = {
	"nguoi": "Người nhận",
	"kol": "Tên KOL hoặc chương trình",
	"doi_tac": "Tên đối tác",
	"tay": "Lý do cụ thể",
}
TOI_THIEU_TAY = 10
TOI_THIEU_THEM = 2

# Nhãn ngắn kèm biểu tượng cho chip Loại tặng trên điện thoại. Nhãn dài ở
# LOAI_TANG vẫn là nhãn chuẩn cho báo cáo và Desk.
CHIP_LOAI = {
	"vip": "⭐ Khách VIP",
	"den_bu": "🩹 Đền bù",
	"marketing": "📣 Marketing",
	"doi_tac": "🤝 Đối tác",
	"noi_bo": "🧑‍🍳 Nội bộ",
	"khac": "… Khác",
}

# Chờ duyệt quá bao nhiêu ngày thì kêu. Đơn tặng nằm chờ là đơn chưa vào
# sổ, mà cuối tháng chốt sổ thì nó thành lỗ hổng doanh thu.
CHO_NGAY = 1

# Chặng của một đơn tặng (v534, issue #380). Trạng thái duyệt chỉ có ba giá
# trị, nhưng "Đã duyệt" gộp hai việc khác hẳn nhau: đã duyệt mà CHƯA ghi sổ
# (còn việc phải làm) và đã ghi sổ xong (hoàn tất, chỉ còn để tra lại). Sales
# Manager hỏi 28/09/2026 chỗ xem lại các bill đã tặng thành công: đó chính là
# chặng Hoàn tất, nên phải tách ra thành chip riêng.
CHANG = (
	("chua_khai", "Chưa khai xong", "✏️"),
	("cho_quan_ly", "Chờ quản lý", "🙋"),
	("cho_duyet", "Chờ duyệt", "⏳"),
	("cho_ghi_so", "Chờ ghi sổ", "📝"),
	("hoan_tat", "Hoàn tất", "✅"),
	("tu_choi", "Từ chối", "✖️"),
)
KHOA_CHANG = tuple(k for k, _, _ in CHANG)

# QUẢN LÝ DUYỆT TẠI QUẦY (v838, anh Việt chốt 16/12/2026).
#
# Anh Việt: *"Mấy cái hàng tặng anh đang thấy nó bị khó kiểm soát"*. Giám đốc
# duyệt ở bước ghi sổ, lúc bánh đã ra khỏi quầy, nên duyệt chỉ còn là hợp thức
# hoá. Nay thêm một bậc TRƯỚC khi giao: người lập chọn một quản lý, quản lý mở
# app xem món, tiền, lý do rồi bấm Duyệt cho giao. Giám đốc vẫn duyệt lần cuối
# khi ghi sổ. Anh chọn nút duyệt trên app thay cho mã OTP: biết đúng ai duyệt,
# không đọc mã qua điện thoại cho nhau được, không chờ Zalo duyệt mẫu tin.
QL_CHO = "Chờ quản lý"
QL_DUYET = "Quản lý đã duyệt"
QL_TU_CHOI = "Quản lý từ chối"
# Không cần bậc quản lý: quà VIP theo đợt (đã duyệt cả đợt), đơn giám đốc tự
# lập, đơn tặng lập trước v838 (bản vá v838 đánh dấu).
QL_KHONG_CAN = "Không cần quản lý"
QL_DS = (QL_CHO, QL_DUYET, QL_TU_CHOI, QL_KHONG_CAN)


def ql_trang_thai_moi(ql_cu, la_tang, co_phieu_qua, dau_ql, dau_moi):
	"""Trạng thái bậc quản lý sau một lần lưu tờ. THUẦN.

	- Không còn là đơn tặng: xoá trắng, đổi lại sang Hàng tặng là xin mới.
	- Đơn tặng mới (ô trống): quà theo đợt thì Không cần, còn lại Chờ quản lý.
	- Đã duyệt mà ruột đơn đổi (món, số lượng, tiền): rơi về Chờ quản lý, cùng
	  hàng rào dấu vân đơn với bậc giám đốc.
	"""
	ql_cu = chuoi(ql_cu)
	if not la_tang:
		return ""
	if not ql_cu:
		return QL_KHONG_CAN if co_phieu_qua else QL_CHO
	if ql_cu == QL_DUYET and can_duyet_lai(dau_ql, dau_moi):
		return QL_CHO
	return ql_cu


def ql_chan(ql_tt):
	"""Câu chặn ghi sổ khi bậc quản lý chưa qua. THUẦN. Rỗng là qua."""
	ql_tt = chuoi(ql_tt)
	if ql_tt == QL_CHO:
		return ("Đơn tặng còn chờ quản lý duyệt tại quầy. Quản lý duyệt cho giao rồi "
			"mới ghi sổ được.")
	if ql_tt == QL_TU_CHOI:
		return ("Quản lý đã từ chối đơn tặng này. Người lập sửa lại và gửi quản lý "
			"duyệt lần nữa, hoặc đổi phương thức thanh toán.")
	return ""


def chua_khai_xong(don, so_anh=None):
	"""Đơn tặng còn NHÁP mà người lập chưa khai xong. THUẦN (v1183).

	Thiếu loại, lý do, ảnh bắt buộc, hoặc chưa chọn quản lý nào để xin duyệt. Đơn như vậy chưa phải việc của
	quản lý hay Giám đốc: không vào hàng chờ duyệt, không tính vào số chờ. `so_anh` None là chưa đếm ảnh."""
	d = don or {}
	if _so(d.get("docstatus")) or chuoi(d.get("vgb_tang_duyet")) in (TT_DUYET, TT_TU_CHOI):
		return False
	if thieu_gi(d, so_anh=so_anh):
		return True
	return chuoi(d.get("vgb_tang_ql_tt")) == QL_CHO and not chuoi(d.get("vgb_tang_ql"))


def chang_cua(tang_duyet, docstatus, ql_tt="", chua_khai=False):
	"""Đơn tặng đang ở chặng nào. THUẦN.

	Đã ghi sổ thì là Hoàn tất, bất kể ô duyệt: máy chủ chặn ghi sổ đơn chưa
	duyệt, nên đơn đã ghi sổ mà ô duyệt trống chỉ có thể là đơn cũ trước khi
	có luồng duyệt. Còn nháp thì đọc ô duyệt; ô trống là Chờ duyệt.
	v838: nháp còn chờ quản lý duyệt tại quầy là chặng Chờ quản lý, đứng trước
	Chờ duyệt (giám đốc).
	"""
	try:
		ds = int(docstatus or 0)
	except (TypeError, ValueError):
		ds = 0
	if ds == 1:
		return "hoan_tat"
	tt = (tang_duyet or "").strip()
	if tt == TT_TU_CHOI:
		return "tu_choi"
	if chua_khai and tt != TT_DUYET:
		return "chua_khai"
	if chuoi(ql_tt) == QL_CHO:
		return "cho_quan_ly"
	if tt == TT_DUYET:
		return "cho_ghi_so"
	return "cho_duyet"


def hop_trang_thai_cu(tt_cu, tang_duyet):
	"""Phép lọc theo ô duyệt của bản app trước v534. THUẦN.

	Chép đúng ds_don cũ (main 44399628): "Chờ duyệt" nhận cả ô trống, các
	trạng thái khác so bằng; không lọc thì nhận hết. Không quy về chặng, vì
	"Đã duyệt" cũ gồm cả đơn chờ ghi sổ lẫn đơn đã ghi sổ.
	"""
	tt_cu = (tt_cu or "").strip()
	if tt_cu not in TT_DS:
		return True
	o = (tang_duyet or "").strip()
	if tt_cu == TT_CHO:
		return o in (TT_CHO, "")
	return o == tt_cu


def cat_dong(ra, so_dong, day_du=0):
	"""Cắt danh sách cho MÀN HÌNH; xuất Excel thì không cắt. THUẦN.

	Codex #381 F5: nếu xuất Excel đi qua cùng trần 500 dòng của màn thì tệp
	kế toán tải về thiếu dòng mà không ai biết.
	"""
	ra = list(ra or [])
	if day_du:
		return ra
	try:
		tran = int(so_dong or 200)
	except (TypeError, ValueError):
		tran = 200
	return ra[:max(1, min(tran, 500))]

# Ô nào trên đơn phải khai trước khi lưu. Câu phải nói RÕ PHẢI LÀM GÌ.
THIEU = {
	"ly_do": (
		"Đơn hàng tặng phải ghi rõ LÝ DO tặng cho ai, vì việc gì. "
		"Ghi \"tặng khách\" là không đủ, cuối tháng rà lại không ai hiểu."
	),
	"loai": "Đơn hàng tặng phải chọn LOẠI tặng để cuối tháng còn cộng ra được.",
	"anh": (
		"Đơn tặng loại Đền bù sự cố phải đính ít nhất một ẢNH chứng minh "
		"(bánh hỏng, tin nhắn khách phàn nàn). Không có ảnh thì ai cũng khai "
		"được là đền bù."
	),
}


def chuoi(x):
	return str(x if x is not None else "").strip()


def _so(x):
	if x is None or x is False or x == "":
		return 0
	try:
		return 1 if int(x) else 0
	except (TypeError, ValueError):
		return 1 if chuoi(x) else 0


def la_don_tang(don):
	"""Tờ này có đi đường hàng tặng không. THUẦN."""
	return chuoi((don or {}).get("vgb_pt_thanh_toan")) == PT_TANG


def can_anh(loai):
	"""Loại tặng này có bắt buộc ảnh chứng minh không. THUẦN."""
	return chuoi(loai) in LOAI_CAN_ANH


def thieu_gi(don, so_anh=None):
	"""Những ô bắt buộc còn trống trên một đơn hàng tặng. THUẦN.

	Trả DANH SÁCH mã thiếu chứ không ném lỗi ngay: phần thuần không được
	chạm Frappe, và người dùng nên thấy hết mọi chỗ sai trong một lần.

	`so_anh` là số ảnh đang đính trên tờ. Truyền None nghĩa là NGƯỜI GỌI
	CHƯA ĐẾM, và khi đó phép kiểm ảnh được bỏ qua thay vì báo thiếu. Thà im
	còn hơn chặn oan một tờ chỉ vì nơi gọi chưa đọc tệp đính kèm.
	"""
	d = don or {}
	ra = []
	if len(chuoi(d.get("vgb_tang_ly_do"))) < 5:
		ra.append("ly_do")
	lo = chuoi(d.get("vgb_tang_loai"))
	if lo not in NHAN_LOAI:
		ra.append("loai")
	elif can_anh(lo) and so_anh is not None and int(so_anh or 0) <= 0:
		ra.append("anh")
	return ra


def ly_do_theo_ma(ma):
	"""Một dòng lý do chọn sẵn theo mã, dạng dict. Không có thì None. THUẦN."""
	m = chuoi(ma).upper()
	for k, lo, nhan, can in LY_DO_SAN:
		if k == m:
			return {"ma": k, "loai": lo, "nhan": nhan, "can": can}
	return None


def soan_ly_do(ma, them=""):
	"""Ghép lý do sẽ lưu từ mã chọn sẵn và phần điền thêm. THUẦN.

	Trả (loại tặng, câu lý do, câu lỗi). Có câu lỗi thì hai cái kia không
	dùng được, và câu lỗi nói rõ phải làm gì.
	"""
	r = ly_do_theo_ma(ma)
	if not r:
		return "", "", "Chọn một lý do tặng trong danh sách."
	t = " ".join(chuoi(them).split())
	can = r["can"]
	if can == "tay":
		if len(t) < TOI_THIEU_TAY:
			return r["loai"], "", (
				"Lý do Khác phải ghi rõ ít nhất %d ký tự: tặng cho ai, vì việc gì."
				% TOI_THIEU_TAY
			)
		return r["loai"], "%s: %s" % (r["nhan"], t), ""
	if can and len(t) < TOI_THIEU_THEM:
		return r["loai"], "", "Điền %s cho lý do \"%s\"." % (
			NHAN_CAN[can].lower(), r["nhan"])
	return r["loai"], ("%s: %s" % (r["nhan"], t)) if t else r["nhan"], ""


def ly_do_du(ma, ly_do):
	"""Lý do đã lưu có phải lý do chọn sẵn và đủ phần điền kèm không. THUẦN (v1183). Trả (đủ, câu)."""
	r = ly_do_theo_ma(ma)
	ly = chuoi(ly_do)
	if not r:
		return False, "Lý do gõ tay, chưa chọn trong danh sách" if ly else "Chưa ghi lý do tặng"
	them = ly[len(r["nhan"]) + 1:].strip() if ly.startswith(r["nhan"] + ":") else ""
	loi = soan_ly_do(ma, them)[2]
	return (False, loi) if loi else (True, ly)


# Câu chặn khi một cửa lưu phương thức cố đặt Hàng tặng mà đơn chưa có lý do.
CHAN_THIEU = (
	"Đơn Hàng tặng phải chọn loại và lý do tặng trước khi lưu. Bấm nút "
	"\"Lưu và gửi giám đốc duyệt\" trong khối Hàng tặng, máy lưu phương thức "
	"và lý do cùng một lần."
)


def thieu_khi_dat_tang(don):
	"""Đơn đang được đặt sang Hàng tặng còn thiếu loại hay lý do không. THUẦN.

	Chỉ xét loại và lý do. Ảnh chứng minh xét riêng ở cửa lưu đơn tặng, vì
	ảnh nằm ở bảng tệp đính kèm chứ không nằm trên tờ.
	"""
	if not la_don_tang(don):
		return []
	return [m for m in thieu_gi(don) if m in ("ly_do", "loai")]


# Ô vgb_tang_dau_van là Data (varchar 140).
DAU_VAN_TOI_DA = 140


def dau_van(tong, dong):
	"""Dấu vân của một đơn tặng: đổi ruột là đổi dấu. THUẦN.

	Vì sao phải có. Giám đốc duyệt một đơn 45.000 đ một cái bánh mì, xong
	người lập sửa thành một cái bánh kem 850.000 đ mà trạng thái vẫn Đã
	duyệt. Không hàng rào nào khác bắt được, vì đơn vẫn là đơn đó.

	Dấu gồm tổng tiền, và từng mã món kèm số lượng đã SẮP XẾP. Sắp xếp để
	đảo thứ tự hai dòng không bị coi là đổi ruột - đảo thứ tự thì đơn vẫn y
	nguyên, bắt duyệt lại là làm phiền vô cớ.
	"""
	cac = []
	for d in (dong or []):
		ma = chuoi((d or {}).get("ma"))
		if not ma:
			continue
		try:
			sl = float((d or {}).get("so_luong") or 0)
		except (TypeError, ValueError):
			sl = 0.0
		cac.append("%s:%s" % (ma, ("%.3f" % sl)))
	cac.sort()
	tho = "%.2f|%s" % (float(tong or 0), ",".join(cac))
	# v664 (16/11/2026, HDB-26-11-02846 chín dòng): ô lưu dấu là Data, tối đa
	# 140 ký tự. Đơn nhiều món làm dấu dài hơn, MariaDB báo "Data too long"
	# và nút Duyệt ra lỗi máy chủ 500. Dấu ngắn giữ nguyên chữ như cũ để các
	# đơn ĐÃ duyệt không bị coi là đổi ruột; dấu dài thì thu về mã băm cố định.
	if len(tho) <= DAU_VAN_TOI_DA:
		return tho
	return "h1:" + hashlib.sha1(tho.encode("utf-8")).hexdigest()


def can_duyet_lai(dau_cu, dau_moi):
	"""Đơn đã duyệt có bị sửa ruột sau đó không. THUẦN.

	Chưa có dấu cũ thì KHÔNG bắt duyệt lại: đó là đơn của trước khi có tính
	năng này, hoặc đơn vừa duyệt xong trong cùng một lần lưu. Bắt duyệt lại
	trong hai ca đó là chặn oan người đang làm đúng.
	"""
	cu = chuoi(dau_cu)
	if not cu:
		return False
	return cu != chuoi(dau_moi)


def trang_thai_moi(tt_cu, thieu, dau_cu, dau_moi):
	"""Trạng thái duyệt của đơn sau khi lưu. THUẦN.

	Một chỗ duy nhất quyết định, để màn hình, hook lưu và hook ghi sổ không
	bao giờ nói ba câu khác nhau về cùng một tờ.
	"""
	tt = chuoi(tt_cu)
	if tt not in TT_DS:
		return TT_CHO
	if tt == TT_DUYET and can_duyet_lai(dau_cu, dau_moi):
		return TT_CHO
	# Còn thiếu ô bắt buộc thì không thể đang ở trạng thái đã duyệt: giám đốc
	# duyệt cái gì khi lý do còn trống.
	if tt == TT_DUYET and thieu:
		return TT_CHO
	return tt


def ly_do_chua_ghi_so(don):
	"""Mã lý do đơn tặng chưa ghi sổ được. Rỗng nghĩa là ghi sổ được. THUẦN.

	Dùng chung với `ghi_so_dieu_kien` - xem hai mã `tang_cho_duyet` và
	`tang_tu_choi` khai bên đó. Để phép ở đây chứ không nhét hết sang bên
	kia vì bên kia là tệp phép chung cho MỌI phương thức, còn đây là luật
	riêng của một phương thức.
	"""
	if not la_don_tang(don):
		return ""
	tt = chuoi((don or {}).get("vgb_tang_duyet"))
	if tt == TT_TU_CHOI:
		return "tang_tu_choi"
	if tt != TT_DUYET:
		return "tang_cho_duyet"
	return ""


def cho_bao_lau(tt, lap_luc, hom_nay=None, nguong=CHO_NGAY):
	"""Đơn chờ duyệt đã nằm đó bao nhiêu ngày, và có quá hạn chưa. THUẦN.

	Chỉ tính đơn đang Chờ duyệt. Ngày hỏng hoặc ngày ở tương lai thì trả 0
	và không kêu: thà im còn hơn dựng một cảnh báo đỏ vì một ô ngày lỗi.
	"""
	if chuoi(tt) != TT_CHO:
		return (0, False)
	import datetime

	def _ngay(v):
		if isinstance(v, datetime.datetime):
			return v.date()
		if isinstance(v, datetime.date):
			return v
		s = chuoi(v)[:10]
		try:
			return datetime.date(int(s[0:4]), int(s[5:7]), int(s[8:10]))
		except (ValueError, IndexError):
			return None

	a = _ngay(lap_luc)
	b = _ngay(hom_nay) or datetime.date.today()
	if not a:
		return (0, False)
	so = (b - a).days
	if so < 0:
		return (0, False)
	return (so, so >= int(nguong or CHO_NGAY))


# ------------------------------------------------------------ phần chạm hệ

import frappe  # noqa: E402
from frappe.utils import cint, flt, now_datetime, nowdate  # noqa: E402

from vagabond import ten_ho_so as ths  # noqa: E402

SI = "Sales Invoice"

# Ai được duyệt. Giám đốc và quản trị hệ thống, hết. Cố ý KHÔNG mở cho
# Accounts Manager hay quản lý cửa hàng: cả hai vai đó đang ở ngay tại chỗ
# bán, mà hàng rào này sinh ra để tách người tặng khỏi người duyệt.
from vagabond.quyen_phan_he import ROLE_GIAM_DOC  # noqa: E402

from vagabond import ten_nguoi  # noqa: E402

VAI_DUYET = {"System Manager", ROLE_GIAM_DOC, "AP Giám đốc"}

TRUONG_TIM = (
	"name", "customer_name", "custom_pancake_display_id",
	"vgb_tang_ly_do", "vgb_ghi_chu", "vgb_ma_tham_chieu",
)

TRUONG_MOI = {
	SI: [
		{
			"fieldname": "sec_hang_tang",
			"label": "Hàng tặng không thu tiền",
			"fieldtype": "Section Break",
			"insert_after": "vgb_but_toan_qua",
			"collapsible": 1,
			"depends_on": "eval:doc.vgb_pt_thanh_toan=='%s'" % PT_TANG,
		},
		{
			"fieldname": "vgb_tang_loai",
			"label": "Loại tặng",
			"fieldtype": "Select",
			"insert_after": "sec_hang_tang",
			"options": "\n" + "\n".join(k for k, _t in LOAI_TANG),
			"description": "Bắt buộc với đơn trả bằng Hàng tặng.",
		},
		{
			"fieldname": "vgb_tang_ly_do",
			"label": "Lý do tặng",
			"fieldtype": "Small Text",
			"insert_after": "vgb_tang_loai",
			"description": (
				"Tặng cho ai, vì việc gì. Đây là thứ giám đốc đọc để duyệt, "
				"và là thứ kế toán đọc lại cuối tháng."
			),
		},
		{
			"fieldname": "vgb_tang_duyet",
			"label": "Duyệt đơn tặng",
			"fieldtype": "Select",
			"insert_after": "vgb_tang_ly_do",
			"options": "\n" + "\n".join(TT_DS),
			"read_only": 1,
			"description": (
				"Máy tự đặt. Chưa Đã duyệt thì đơn không ghi sổ được. Sửa ruột "
				"đơn sau khi đã duyệt thì đơn tự rơi về Chờ duyệt."
			),
		},
		{
			"fieldname": "vgb_tang_nguoi_duyet",
			"label": "Người duyệt",
			"fieldtype": "Link",
			"options": "User",
			"insert_after": "vgb_tang_duyet",
			"read_only": 1,
		},
		{
			"fieldname": "vgb_tang_luc_duyet",
			"label": "Duyệt lúc",
			"fieldtype": "Datetime",
			"insert_after": "vgb_tang_nguoi_duyet",
			"read_only": 1,
		},
		{
			"fieldname": "vgb_tang_y_kien",
			"label": "Ý kiến người duyệt",
			"fieldtype": "Small Text",
			"insert_after": "vgb_tang_luc_duyet",
			"read_only": 1,
		},
		{
			"fieldname": "vgb_tang_dau_van",
			"label": "Dấu vân đơn lúc duyệt",
			"fieldtype": "Data",
			"insert_after": "vgb_tang_y_kien",
			"read_only": 1,
			"hidden": 1,
			"description": (
				"Máy ghi lúc duyệt. Đơn bị sửa ruột sau đó thì dấu lệch và đơn "
				"phải xin duyệt lại."
			),
		},
		{
			"fieldname": "vgb_but_toan_tang",
			"label": "Bút toán gạt công nợ hàng tặng",
			"fieldtype": "Link",
			"options": "Journal Entry",
			"insert_after": "vgb_tang_dau_van",
			"read_only": 1,
		},
		{
			"fieldname": "vgb_tang_ma_ly_do",
			"label": "Mã lý do tặng",
			"fieldtype": "Data",
			"insert_after": "vgb_but_toan_tang",
			"read_only": 1,
			"hidden": 1,
			"description": "Mã lý do chọn sẵn, để báo cáo cộng theo lý do.",
		},
		# v1183: dấu chứng cứ lúc Giám đốc duyệt (chung_cu_tang.goi_dau).
		{
			"fieldname": "vgb_tang_dau_cc",
			"label": "Dấu chứng cứ lúc duyệt",
			"fieldtype": "Data",
			"insert_after": "vgb_tang_ql_dau",
			"read_only": 1,
			"hidden": 1,
			"no_copy": 1,
			"description": (
				"Máy ghi lúc Giám đốc duyệt: khách, lý do, ảnh, quản lý, giá món, tiền khách đã trả. "
				"Đổi một mục sau đó thì đơn phải xin duyệt lại."
			),
		},
		# v838: quản lý duyệt tại quầy, trước khi giao hàng tặng.
		{
			"fieldname": "vgb_tang_ql_tt",
			"label": "Quản lý duyệt tại quầy",
			"fieldtype": "Select",
			"insert_after": "vgb_tang_ma_ly_do",
			"options": "\n" + "\n".join(QL_DS),
			"read_only": 1,
			"description": (
				"Máy tự đặt. Chờ quản lý thì quầy chưa giao hàng tặng, giám đốc "
				"chưa duyệt được. Sửa ruột đơn sau khi quản lý duyệt thì phải xin lại."
			),
		},
		{
			"fieldname": "vgb_tang_ql",
			"label": "Quản lý được xin duyệt",
			"fieldtype": "Link",
			"options": "User",
			"insert_after": "vgb_tang_ql_tt",
			"read_only": 1,
		},
		{
			"fieldname": "vgb_tang_ql_nguoi_xin",
			"label": "Người xin duyệt tặng",
			"fieldtype": "Link",
			"options": "User",
			"insert_after": "vgb_tang_ql",
			"read_only": 1,
		},
		{
			"fieldname": "vgb_tang_ql_luc_xin",
			"label": "Xin duyệt lúc",
			"fieldtype": "Datetime",
			"insert_after": "vgb_tang_ql_nguoi_xin",
			"read_only": 1,
		},
		{
			"fieldname": "vgb_tang_ql_luc",
			"label": "Quản lý duyệt lúc",
			"fieldtype": "Datetime",
			"insert_after": "vgb_tang_ql_luc_xin",
			"read_only": 1,
		},
		{
			"fieldname": "vgb_tang_ql_dau",
			"label": "Dấu vân đơn lúc quản lý duyệt",
			"fieldtype": "Data",
			"insert_after": "vgb_tang_ql_luc",
			"read_only": 1,
			"hidden": 1,
		},
	],
}


# Đuôi tệp coi là ẢNH. Đính một tệp .pdf hay .docx rồi bảo đó là bằng chứng
# bánh hỏng thì không ai soi được trên điện thoại, nên chỉ nhận ảnh thật.
DUOI_ANH = (".jpg", ".jpeg", ".png", ".webp", ".heic", ".gif")


def la_anh(ten):
	"""Tên tệp này có phải ảnh không. THUẦN."""
	t = chuoi(ten).lower()
	return any(t.endswith(x) for x in DUOI_ANH)


def _anh_cua_to(name):
	"""Ảnh đang đính trên một tờ hoá đơn. Trả danh sách {url, ten}."""
	ra = []
	try:
		for f in frappe.get_all(
			"File",
			filters={"attached_to_doctype": SI, "attached_to_name": name},
			fields=["file_url", "file_name"] + ths.cot(),
			order_by="creation asc", limit_page_length=0,
		):
			if la_anh(f.get("file_name")) or la_anh(f.get("file_url")):
				ra.append({"url": f.get("file_url") or "", "ten": ths.ten_hien(f)})
	except Exception:
		frappe.log_error(frappe.get_traceback(), "hang_tang: doc anh dinh kem")
	return ra


def dem_anh(ten):
	"""{tên tờ: số ảnh đang đính}, đọc MỘT lượt cho cả danh sách. Đọc hỏng thì ném ra: nơi gọi quyết."""
	ten = [t for t in (ten or []) if t]
	ra = {t: 0 for t in ten}
	if not ten:
		return ra
	for f in frappe.get_all("File", filters={"attached_to_doctype": SI, "attached_to_name": ["in", ten]},
		fields=["attached_to_name", "file_url", "file_name"], limit_page_length=0):
		if la_anh(f.get("file_name")) or la_anh(f.get("file_url")):
			ra[f.get("attached_to_name")] = ra.get(f.get("attached_to_name"), 0) + 1
	return ra


def gan_chua_khai(dong):
	"""Gắn `chua_khai`, `con_thieu` và `chang_tang` cho các dòng đơn tặng. MỘT nguồn cho màn duyệt, số chờ duyệt, việc cần
	làm, màn Đơn còn treo và tin 23:55. Dòng cần đủ các ô thieu_gi, chua_khai_xong đọc. Chỉ đếm ảnh của đơn
	thuộc loại bắt buộc ảnh; đọc ảnh hỏng thì không báo oan là thiếu ảnh.
	`con_thieu` là các ô thiếu làm `duyet` từ chối: đơn chưa chọn quản lý vẫn là chua_khai nhưng con_thieu rỗng, Giám
	đốc duyệt được (bench #1190: thẻ thu gọn lẫn hai điều này nên mất nút Duyệt)."""
	can = [d.get("name") for d in dong if not _so(d.get("docstatus")) and can_anh(d.get("vgb_tang_loai"))]
	try:
		anh = dem_anh(can)
	except Exception:
		frappe.log_error(frappe.get_traceback(), "hang_tang: dem anh don tang")
		anh = {}
	for d in dong:
		d["con_thieu"] = thieu_gi(d, so_anh=anh.get(d.get("name")))
		d["chua_khai"] = 1 if chua_khai_xong(d, so_anh=anh.get(d.get("name"))) else 0
		d["chang_tang"] = chang_cua(d.get("vgb_tang_duyet"), d.get("docstatus"), d.get("vgb_tang_ql_tt"), d["chua_khai"])
	return dong


def _dong_cua_to(doc):
	"""Các dòng hàng của tờ, dạng phần thuần đọc được."""
	return [
		{"ma": (d.get("item_code") or ""), "so_luong": flt(d.get("qty"))}
		for d in (doc.get("items") or [])
	]


def _dau_van_cua_to(doc):
	return dau_van(flt(doc.get("grand_total")), _dong_cua_to(doc))


def _dau_cc_cua_to(doc, anh=None):
	from vagabond import chung_cu_tang

	if anh is None:
		anh = [a["url"] for a in _anh_cua_to(doc.name)] if doc.get("name") else []
	return chung_cu_tang.dau(doc.get("customer"), chuoi(doc.get("vgb_tang_loai")), chuoi(doc.get("vgb_tang_ma_ly_do")),
		chuoi(doc.get("vgb_tang_ly_do")), chuoi(doc.get("vgb_tang_ql")), anh,
		[(d.get("item_code"), d.get("qty"), d.get("rate")) for d in (doc.get("items") or [])])


def duoc_duyet(nguoi=None):
	return bool(VAI_DUYET & set(frappe.get_roles(nguoi)))


def _chan_neu_khong_duyet():
	if not duoc_duyet():
		frappe.throw(
			"Chỉ Giám đốc mới duyệt được đơn hàng tặng. Hàng rào này sinh ra "
			"để người tặng và người duyệt không phải là một. Cần duyệt thì "
			"nhờ giám đốc.",
			title="Không có quyền duyệt đơn tặng",
		)


# ------------------------------------------------------------------- hooks


def truoc_khi_cong_tong(doc, method=None):
	"""Hook before_validate (v1183): đơn tặng, quà theo đợt ghi ĐỦ giá bán ngay từ lần lưu đầu.

	Đúng luật hàng biếu tặng: giá tính thuế là giá bán của hàng cùng loại tại thời điểm tặng. ERPNext cộng tổng SAU
	bước này nên giảm giá phải bỏ ở đây. Đơn đang bán đổi sang tặng thì trả lại điểm, lượt, mã khách đã dùng.
	Giá từng món lấy từ bảng giá của điểm rồi giá chung; món chưa có giá, combo, khách sỉ giữ nguyên và màn duyệt
	báo Giá chưa xác minh. Đơn Giám đốc đã duyệt thì không đụng giá: đổi là phải duyệt lại."""
	if cint(doc.get("docstatus")) != 0 or cint(doc.get("vgb_huy")):
		return
	tang = la_don_tang(doc)
	if not tang and not chuoi(doc.get("vgb_phieu_qua")):
		return
	if tang and not doc.is_new():
		_tra_uu_dai(doc)
	for o in ("additional_discount_percentage", "discount_amount", "vgb_giam_diem", "vgb_giam_ud"):
		if flt(doc.get(o)):
			doc.set(o, 0)
	if chuoi(doc.get("vgb_ud_ban")):
		doc.set("vgb_ud_ban", "")
	if tang and not chuoi(doc.get("vgb_phieu_qua")) and chuoi(doc.get("vgb_tang_duyet")) != TT_DUYET:
		_dat_gia_ban(doc)
	elif tang and getattr(frappe.local, "vgb_dong_bo", False):
		_giu_gia_da_duyet(doc)


def _giu_gia_da_duyet(doc):
	"""Nhịp đồng bộ Pancake dựng lại dòng món theo giá Pancake. Đơn đã duyệt thì giữ đúng giá lúc duyệt cho món còn
	nguyên, không thì đơn tự rơi về Chờ duyệt mỗi 30 phút dù không ai sửa. Đổi món, đổi số lượng vẫn phải duyệt lại."""
	truoc = doc.get_doc_before_save()
	gia = {}
	for d in (truoc.get("items") or []) if truoc else []:
		gia.setdefault(chuoi(d.get("item_code")), []).append(flt(d.get("rate")))
	for d in doc.get("items") or []:
		cu = gia.get(chuoi(d.get("item_code")))
		if cu:
			_dat_gia_dong(d, cu.pop(0))


def _dat_gia_dong(d, gia):
	d.rate = gia
	for o in ("discount_percentage", "discount_amount", "margin_rate_or_amount"):
		d.set(o, 0)


def _tra_uu_dai(doc):
	"""Trả điểm, lượt khuyến mãi, mã của bill nháp vừa đổi sang Hàng tặng. Lưu lại lần hai không trả thêm."""
	if flt(doc.get("vgb_giam_diem")) > 0:
		from vagabond import diem_otp

		diem_otp._ha_diem(doc, lambda da_tru, ty_le: 0, "Đơn đổi sang Hàng tặng, trả lại điểm đã dùng")
	if chuoi(doc.get("vgb_km")) or chuoi(doc.get("vgb_ud_ban")):
		from vagabond import khuyen_mai

		khuyen_mai.tra_luot_hoa_don(doc.name)
		doc.set("vgb_km", "")


def _dat_gia_ban(doc):
	"""Đặt giá bảng giá cho từng món của đơn bán qua app (có nguồn đơn). Không đọc được bảng giá thì giữ nguyên."""
	from vagabond import chung_cu_tang
	from vagabond.ban_hang import DAU_COMBO
	from vagabond.phi_giao import MA_PHI_GIAO

	if not chuoi(doc.get("custom_nguon")):
		return
	dong = list(doc.get("items") or [])
	try:
		diem, chung, rieng = chung_cu_tang.gia_cua_don(doc, dong)
	except Exception:
		frappe.log_error(frappe.get_traceback(), "hang_tang: doc bang gia don tang")
		return
	if rieng:
		return
	for d in dong:
		ma = chuoi(d.get("item_code"))
		if ma == MA_PHI_GIAO or DAU_COMBO in chuoi(d.get("description")) or flt(d.get("conversion_factor") or 1) != 1:
			continue
		g = chung_cu_tang.gia_dung(ma, diem, chung)
		if g and abs(flt(d.get("rate")) - g) > 0.5:
			_dat_gia_dong(d, g)


def truoc_khi_luu(doc, method=None):
	"""Hook validate: đặt trạng thái duyệt. Giá và giảm giá đã xử ở `truoc_khi_cong_tong`.

	VÌ SAO KHÔNG CHẶN CỨNG Ở ĐÂY dù loại tặng và lý do là bắt buộc.

	Thu ngân chọn "Hàng tặng" trên màn tính tiền là một cú bấm, và chính cú
	bấm đó LƯU tờ hoá đơn. Nếu lúc lưu đã đòi lý do thì không bao giờ chọn
	được phương thức này: chưa lưu được thì chưa có ô nào để gõ lý do vào,
	mà muốn có ô thì phải lưu trước. Vòng luẩn quẩn, và người dùng chỉ thấy
	một câu lỗi lạ mỗi lần bấm.

	Nên chỗ chặn đặt ở hai cửa sau, cả hai đều muộn hơn nhưng đều đủ sớm:

	  * `duyet()` từ chối duyệt tờ còn thiếu ô. Giám đốc không duyệt được
	    một tờ trống lý do.
	  * `truoc_khi_ghi_so` từ chối ghi sổ tờ chưa duyệt.

	Nghĩa là tờ thiếu thông tin vẫn lưu được nhưng KHÔNG ĐI ĐƯỢC TỚI ĐÂU,
	và nó nằm ngay trên màn duyệt với nhãn "Chưa ghi lý do" cho ai cũng
	thấy.

	Đơn đã huỷ mềm thì bỏ qua hết: không đụng vào một tờ đã chết.
	"""
	if cint(doc.get("vgb_huy")):
		return
	_ql_khi_luu(doc)
	if not la_don_tang(doc):
		return

	thieu = thieu_gi(doc)

	moi = trang_thai_moi(
		doc.get("vgb_tang_duyet"), thieu,
		doc.get("vgb_tang_dau_van"), _dau_van_cua_to(doc),
	)
	# v1183: chứng cứ đổi sau khi duyệt thì cũng về Chờ duyệt. Lúc ghi sổ để truoc_khi_ghi_so nói đúng câu.
	if moi == TT_DUYET and getattr(doc, "_action", "save") != "submit" and _chung_cu_doi(doc)[0]:
		moi = TT_CHO
	if chuoi(doc.get("vgb_tang_duyet")) != moi:
		doc.vgb_tang_duyet = moi
		if moi == TT_CHO:
			# Rơi về Chờ duyệt thì XOÁ dấu cũ, không thì lần lưu sau dấu vẫn
			# lệch và đơn không bao giờ ra khỏi Chờ duyệt được nữa.
			doc.vgb_tang_dau_van = ""
			doc.vgb_tang_nguoi_duyet = None
			doc.vgb_tang_luc_duyet = None
			doc.vgb_tang_dau_cc = ""


def _chung_cu_doi(doc):
	"""(phải duyệt lại, câu) của đơn đã duyệt (v1183); câu rỗng là chứng cứ còn nguyên. Đơn duyệt trước v1183
	không có dấu chứng cứ thì luôn rỗng."""
	from vagabond import chung_cu_tang

	goi = chuoi(doc.get("vgb_tang_dau_cc"))
	if not goi or doc.is_new():
		return False, ""
	if chung_cu_tang.doi_tren_to(goi, _dau_cc_cua_to(doc)):
		return True, "Khách, lý do, ảnh, quản lý hoặc giá món đã đổi sau khi Giám đốc duyệt."
	return chung_cu_tang.doi_ngoai_to(goi, *chung_cu_tang.ngoai_to(doc.name))


def _ql_khi_luu(doc):
	"""v838: đặt bậc quản lý duyệt tại quầy mỗi lần lưu tờ.

	Chỉ ba đường của máy được đặt Quản lý đã duyệt hay Không cần quản lý (cờ
	`vgb_ql_may`): nút Duyệt cho giao, đơn quà VIP theo đợt, giám đốc tự lập.
	Ai sửa thẳng ô này bằng Desk hay API thì máy trả về giá trị cũ trong cơ sở
	dữ liệu, không để tự duyệt cho mình.
	"""
	cu = chuoi(doc.get("vgb_tang_ql_tt"))
	truoc = None if doc.is_new() else doc.get_doc_before_save()
	cu_db = chuoi(truoc.get("vgb_tang_ql_tt")) if truoc else ""
	if cu != cu_db and cu in (QL_DUYET, QL_KHONG_CAN) and not doc.flags.get("vgb_ql_may"):
		cu = cu_db
	moi = ql_trang_thai_moi(cu, la_don_tang(doc), bool(chuoi(doc.get("vgb_phieu_qua"))),
		doc.get("vgb_tang_ql_dau"), _dau_van_cua_to(doc))
	if not moi:
		for o in ("vgb_tang_ql", "vgb_tang_ql_nguoi_xin", "vgb_tang_ql_luc_xin", "vgb_tang_ql_luc"):
			doc.set(o, None)
		doc.vgb_tang_ql_dau = ""
	elif moi == QL_CHO and cu == QL_DUYET:
		# Ruột đơn đổi sau khi quản lý duyệt: phải xin lại.
		doc.vgb_tang_ql_luc = None
		doc.vgb_tang_ql_dau = ""
	doc.vgb_tang_ql_tt = moi


def truoc_khi_ghi_so(doc, method=None):
	"""Hook before_submit: cửa chặn thật của luồng duyệt.

	Ba việc, theo thứ tự: chặn đơn chưa duyệt, kiểm tài khoản chi phí, rồi
	mới nối ghi chú vào từng dòng. Kiểm tài khoản TRƯỚC khi đụng vào diễn
	giải để tờ bị chặn không bị sửa dở dang.
	"""
	if not la_don_tang(doc):
		return
	if cint(doc.get("vgb_huy")):
		return

	tt = chuoi(doc.get("vgb_tang_duyet"))
	if tt == TT_TU_CHOI:
		frappe.throw(
			"Đơn hàng tặng này đã bị từ chối%s. Sửa lại đơn để xin duyệt lần "
			"nữa, hoặc đổi sang phương thức thanh toán khác."
			% ((": " + chuoi(doc.get("vgb_tang_y_kien")))
			   if chuoi(doc.get("vgb_tang_y_kien")) else ""),
			title="Đơn tặng đã bị từ chối",
		)
	if tt != TT_DUYET:
		thieu = thieu_gi(doc)
		frappe.throw(
			"Đơn hàng tặng phải được Giám đốc duyệt rồi mới ghi sổ được. Đơn "
			"đang nằm ở màn <b>Duyệt đơn hàng tặng</b> trong phân hệ Kế toán."
			+ ("<br><br>Đơn còn thiếu, giám đốc chưa duyệt được:<br>"
			   + "<br>".join("- " + THIEU[m] for m in thieu) if thieu else ""),
			title="Đơn tặng chưa được duyệt",
		)
	if can_duyet_lai(doc.get("vgb_tang_dau_van"), _dau_van_cua_to(doc)):
		frappe.throw(
			"Đơn đã bị sửa sau khi duyệt nên phải xin duyệt lại. Lưu đơn lại "
			"một lần để nó quay về hàng chờ duyệt.",
			title="Đơn tặng đã đổi ruột sau khi duyệt",
		)
	phai, cau = _chung_cu_doi(doc)
	if phai:
		from vagabond.chung_cu_tang import DoiSauDuyet

		# Lệnh ghi sổ đang chạy sẽ bị lùi, nên việc đưa đơn về Chờ duyệt chạy riêng: đơn không kẹt mãi ở Đã duyệt.
		frappe.enqueue("vagabond.hang_tang.ve_cho_duyet", queue="short", name=doc.name)
		frappe.throw(cau + " Đơn quay về hàng chờ duyệt.", exc=DoiSauDuyet, title="Đơn tặng cần duyệt lại")
	if cau:
		frappe.throw(cau, title="Chưa kiểm lại được tiền của đơn tặng")
	# v838: lớp chặn thứ hai. Giám đốc duyệt thì `_ghi_duyet` đã ghi luôn bậc quản lý,
	# nên câu này chỉ hiện khi ô quản lý bị đặt lệch bằng đường khác.
	cau = ql_chan(doc.get("vgb_tang_ql_tt"))
	if cau:
		frappe.throw(cau, title="Quản lý chưa duyệt đơn tặng")

	from vagabond import qua_tang_hoa_don

	# Thiếu tài khoản mà để tờ vào sổ xong mới báo thì công nợ treo trên đầu
	# khách và có khi đã bắn sang hoá đơn điện tử.
	# Tài khoản VAT được kiểm ở hook hang_tang_so_cai cuối before_submit.

	for d in (doc.get("items") or []):
		try:
			d.description = qua_tang_hoa_don.them_ghi_chu(d.get("description"))
		except Exception:
			continue


def sau_khi_ghi_so(doc, method=None):
	"""Hook on_submit: gạt công nợ để khách trả 0 đồng.

	Hoá đơn giữ nguyên giá và thuế - tiệm vẫn kê khai và nộp thuế GTGT đầu
	ra như luật hàng biếu tặng đòi. Phần khách phải trả được gạt sang chi
	phí biếu tặng bằng một bút toán riêng, có trỏ ngược về số hoá đơn.
	"""
	if not la_don_tang(doc) or cint(doc.get("vgb_huy")):
		return
	# Tờ có gắn phiếu quà VIP thì đường kia đã gạt rồi, gạt lần nữa là ghi
	# đúp chi phí. Một tờ chỉ đi một đường.
	if chuoi(doc.get("vgb_phieu_qua")) or doc.get("vgb_tang_so_cai"):
		return
	try:
		_gat_cong_no(doc)
	except frappe.ValidationError:
		raise
	except Exception:
		frappe.log_error(frappe.get_traceback(), "hang_tang: gat cong no")
		frappe.msgprint(
			"Đơn hàng tặng %s đã ghi sổ nhưng bút toán gạt công nợ chưa lập "
			"được. Nhờ kế toán lập tay: Nợ chi phí biếu tặng, Có phải thu "
			"khách hàng, gắn đúng số hoá đơn này." % doc.name
		)


def _gat_cong_no(si):
	"""Lập và ghi sổ bút toán gạt công nợ của một đơn hàng tặng."""
	from vagabond import qua_tang_hoa_don

	con_no = flt(si.get("outstanding_amount"))
	if con_no <= 0:
		return None
	tk_chi_phi = qua_tang_hoa_don._tk_chi_phi()
	tk_cong_no = chuoi(si.get("debit_to"))
	if not tk_cong_no:
		frappe.throw("Hoá đơn %s chưa có tài khoản phải thu." % si.name)

	dong = qua_tang_hoa_don.dong_but_toan(
		tk_chi_phi, tk_cong_no, chuoi(si.get("customer")), con_no, si.name
	)
	if not dong:
		return None

	je = frappe.get_doc({
		"doctype": "Journal Entry",
		"voucher_type": "Journal Entry",
		"company": si.get("company"),
		"posting_date": si.get("posting_date") or nowdate(),
		"user_remark": (
			"Gạt công nợ hàng tặng, hoá đơn %s. Loại tặng %s. Lý do: %s. "
			"Giám đốc duyệt: %s."
			% (si.name, NHAN_LOAI.get(chuoi(si.get("vgb_tang_loai")), "?"),
			   chuoi(si.get("vgb_tang_ly_do")),
			   chuoi(si.get("vgb_tang_nguoi_duyet")) or "?")
		),
		"accounts": dong,
	})
	je.flags.ignore_permissions = True
	je.insert(ignore_permissions=True)
	je.submit()
	try:
		frappe.db.set_value(SI, si.name, "vgb_but_toan_tang", je.name,
			update_modified=False)
	except Exception:
		pass
	return je.name


def khi_huy(doc, method=None):
	"""Hook on_cancel: huỷ bút toán gạt công nợ.

	HUỶ chứ tuyệt đối không xoá (QT-20): đây là chứng từ đã vào sổ cái.
	"""
	je = chuoi(doc.get("vgb_but_toan_tang"))
	if not je:
		return
	try:
		d = frappe.get_doc("Journal Entry", je)
		if cint(d.docstatus) == 1:
			d.flags.ignore_permissions = True
			d.cancel()
	except Exception:
		frappe.log_error(frappe.get_traceback(), "hang_tang: huy but toan")


# ------------------------------------------------------------------ cửa ngõ


def _quyen():
	from vagabond.ban_hang import _kiem_quyen_ban

	_kiem_quyen_ban()


def _quyen_ql():
	"""Cổng của màn duyệt tại quầy (v838, Codex #802): người bán, kế toán, hoặc người có vai được chọn
	làm quản lý duyệt (VAI_QL, cùng tập `ds_quan_ly` dùng). Người được chọn thì mở được màn và bấm được."""
	if VAI_QL & set(frappe.get_roles()):
		return
	_quyen()


def _thieu_tai_khoan():
	"""Đã khai Tài khoản chi phí biếu tặng chưa. CHỈ ĐỌC, không ném lỗi.

	Màn hình gọi cái này để cảnh báo TRƯỚC, thay vì để người lập đơn tặng cả
	ngày rồi tới lúc ghi sổ mới biết cả luồng đang tắc vì một ô cấu hình.
	"""
	try:
		from vagabond.lib import cfg

		tk = chuoi((cfg() or {}).get("tk_chi_phi_qua_tang"))
	except Exception:
		return 1
	return 0 if tk else 1


@frappe.whitelist()
def cai_dat():
	"""Những gì màn tính tiền cần biết để vẽ khối Hàng tặng."""
	_quyen()
	return {
		"pt": PT_TANG,
		"loai": [{"k": k, "ten": t, "can_anh": 1 if can_anh(k) else 0}
			for k, t in LOAI_TANG],
		"trang_thai": list(TT_DS),
		"thieu_tai_khoan": _thieu_tai_khoan(),
		"duyet_duoc": 1 if duoc_duyet() else 0,
		"loai_can_anh": list(LOAI_CAN_ANH),
		# v607: chip loại và danh sách lý do chọn sẵn. Màn hình đọc từ đây,
		# không tự chép danh sách, để một nơi khai mọi nơi đọc lại.
		"chip_loai": [{"k": k, "ten": CHIP_LOAI.get(k, t)} for k, t in LOAI_TANG],
		"ly_do_san": [
			{"ma": m, "loai": lo, "nhan": nhan, "can": can,
				"nhan_can": NHAN_CAN.get(can, ""),
				"toi_thieu": TOI_THIEU_TAY if can == "tay" else (TOI_THIEU_THEM if can else 0)}
			for m, lo, nhan, can in LY_DO_SAN
		],
	}


def _dinh_anh(name, anh):
	"""Đính ảnh chứng minh vào tờ hoá đơn. Trả số tệp đính được.

	Cùng nếp với `hoan_tien._dinh_kem`: hỏng một tệp không được làm đổ cả
	yêu cầu, vì phần còn lại của việc đã xong rồi.

	Để `is_private = 1`: ảnh bánh hỏng của khách và tin nhắn khách phàn nàn
	không phải thứ để ai có đường dẫn cũng xem được.
	"""
	n = 0
	for a in (anh or []):
		try:
			ten = chuoi((a or {}).get("ten")) or "anh-hang-tang.jpg"
			if not la_anh(ten):
				continue
			noi = chuoi((a or {}).get("noi_dung"))
			if "," in noi and noi[:5].lower() == "data:":
				noi = noi.split(",", 1)[1]
			if not noi:
				continue
			f = frappe.get_doc({
				"doctype": "File", "file_name": ten,
				"attached_to_doctype": SI, "attached_to_name": name,
				"content": noi, "decode": True, "is_private": 1,
			})
			f.flags.ignore_permissions = True
			f.insert(ignore_permissions=True)
			n += 1
		except Exception:
			frappe.log_error(frappe.get_traceback(), "hang_tang: dinh anh chung minh")
	return n


@frappe.whitelist()
def luu_thong_tin(name, loai=None, ly_do=None, anh=None):
	"""Người lập khai loại tặng và lý do ngay trên màn bill.

	Chỉ đụng đơn CÒN NHÁP. Đơn đã ghi sổ mà đổi lý do tặng thì bút toán và
	hoá đơn điện tử đã đi rồi, sửa ô lý do lúc đó chỉ làm sai lệch dấu vết.
	"""
	_quyen()
	si = frappe.get_doc(SI, name)
	if cint(si.docstatus) != 0:
		frappe.throw("Đơn %s đã ghi sổ, không sửa thông tin hàng tặng được." % name)
	lo = chuoi(loai)
	if lo and lo not in NHAN_LOAI:
		frappe.throw("Loại tặng %s không có trong danh sách." % lo)
	if lo:
		si.vgb_tang_loai = lo
	if ly_do is not None:
		si.vgb_tang_ly_do = chuoi(ly_do)
	# Gửi lại là một yêu cầu duyệt mới, không mang ý kiến từ chối cũ.
	if chuoi(si.get("vgb_tang_duyet")) == TT_TU_CHOI:
		si.vgb_tang_duyet = TT_CHO
		si.vgb_tang_y_kien = ""
		si.vgb_tang_dau_van = ""
		si.vgb_tang_nguoi_duyet = None
		si.vgb_tang_luc_duyet = None

	si.flags.ignore_permissions = True
	si.save()
	if isinstance(anh, str):
		anh = frappe.parse_json(anh or "[]")
	them_anh = _dinh_anh(name, anh) if anh else 0
	frappe.db.commit()
	da_co = _anh_cua_to(name)
	return {
		"ok": 1,
		"trang_thai": chuoi(si.get("vgb_tang_duyet")),
		"loai": chuoi(si.get("vgb_tang_loai")),
		"ly_do": chuoi(si.get("vgb_tang_ly_do")),
		"anh_them": them_anh,
		"so_anh": len(da_co),
		"anh": da_co,
		# Nói ngay tại đây là còn thiếu gì, để màn hình khỏi phải tự đoán
		# luật. Một nơi khai luật, mọi nơi đọc lại.
		"thieu": thieu_gi(si, so_anh=len(da_co)),
		"cau_thieu": [THIEU[m] for m in thieu_gi(si, so_anh=len(da_co))],
	}


def _dem_anh_moi(anh):
	"""Số ảnh hợp lệ trong lô người dùng gửi kèm. THUẦN."""
	n = 0
	for a in (anh or []):
		if not isinstance(a, dict):
			continue
		if la_anh(a.get("ten")) and chuoi(a.get("noi_dung")):
			n += 1
	return n


def _gan_tang(si, loai, ly, ma_ly_do, ghi_chu=None, ql=None):
	"""Đặt phương thức Hàng tặng, loại, lý do lên tờ nháp rồi lưu. MỘT đường cho nút của Sales
	(`luu_tang`) và cho đơn tặng khách VIP tự gắn (`dat_hang_tang`). Không ghi sổ."""
	from vagabond.ban_hang import _kiem_pt
	from vagabond.tra_truoc_khach import chon_pt_ca_don

	pt = _kiem_pt(PT_TANG, si.get("custom_nguon"))
	# Chọn Hàng tặng luôn là lựa chọn cho cả đơn (khối riêng, nút riêng).
	chon_pt_ca_don(si, pt, doi_pt=True)
	si.vgb_tang_loai = loai
	si.vgb_tang_ly_do = ly
	si.vgb_tang_ma_ly_do = chuoi(ma_ly_do).upper()
	if ghi_chu is not None:
		si.vgb_ghi_chu = chuoi(ghi_chu)
	if cint(si.get("vgb_tam_tinh")):
		si.vgb_tam_tinh = 0
	# Gửi lại là một yêu cầu duyệt mới, không mang ý kiến từ chối cũ.
	if chuoi(si.get("vgb_tang_duyet")) == TT_TU_CHOI:
		si.vgb_tang_duyet = TT_CHO
		si.vgb_tang_y_kien = ""
		si.vgb_tang_dau_van = ""
		si.vgb_tang_nguoi_duyet = None
		si.vgb_tang_luc_duyet = None
	# v838: bậc quản lý duyệt tại quầy. `ql` None là giữ nguyên trạng thái đang có.
	if ql:
		for k, v in ql.items():
			si.set(k, v)
		si.flags.vgb_ql_may = True
	si.flags.ignore_permissions = True
	si.save()


def dat_hang_tang(si, ma_ly_do, them=""):
	"""Gắn Hàng tặng cho tờ nháp từ máy (đơn tặng khách VIP, v714). Chỉ lý do không cần ảnh.

	Người gọi lo khoá và lo lùi khi lỗi. Tờ vào hàng Chờ duyệt như khi Sales tự bấm, ghi sổ chỉ sau Duyệt.
	"""
	if cint(si.docstatus) != 0 or cint(si.get("vgb_huy")):
		frappe.throw("Đơn %s không còn ở dạng nháp." % si.name)
	loai, ly, loi = soan_ly_do(ma_ly_do, them)
	if loi:
		frappe.throw(loi)
	if can_anh(loai):
		frappe.throw("Lý do %s cần ảnh chứng minh, máy không tự gắn được." % ma_ly_do)
	# v838: quà VIP theo đợt đã duyệt cả đợt, không xin quản lý duyệt lại từng đơn.
	_gan_tang(si, loai, ly, ma_ly_do, ql={"vgb_tang_ql_tt": QL_KHONG_CAN})


VAI_QL = {"VGB - Quản lý cửa hàng", ROLE_GIAM_DOC, "AP Giám đốc"}


def ds_quan_ly(tru=None):
	"""v838: người được chọn để duyệt tặng tại quầy: tài khoản đang bật có vai Quản lý cửa
	hàng, Giám đốc hoặc AP Giám đốc. Bỏ người đang xin (không tự duyệt cho mình)."""
	dong = frappe.get_all("Has Role", filters={"parenttype": "User", "role": ["in", sorted(VAI_QL)]},
		fields=["parent", "role"], limit_page_length=0)
	vai = {}
	for r in dong:
		vai.setdefault(r["parent"], set()).add(r["role"])
	if not vai:
		return []
	bat = set(frappe.get_all("User", filters={"name": ["in", list(vai)], "enabled": 1}, pluck="name"))
	ra = []
	for u in sorted(bat):
		if u in ("Administrator", "Guest") or (tru and u == tru):
			continue
		gd = bool(vai[u] & {ROLE_GIAM_DOC, "AP Giám đốc"})
		ra.append({"u": u, "gd": 1 if gd else 0,
			"giai": "Giám đốc, duyệt được mọi đơn" if gd else "Quản lý cửa hàng"})
	ten_nguoi.gan(ra, "u")
	# Quản lý cửa hàng lên trước, giám đốc sau: việc tại quầy để quầy tự lo trước.
	ra.sort(key=lambda r: (r["gd"], chuoi(r.get("u_ten")) or r["u"]))
	return ra


def _xin_ql(si, quan_ly, ma_ly_do):
	"""v838: các ô bậc quản lý cho một lần bấm lưu. None là giữ nguyên.

	- Giám đốc tự lập: Không cần quản lý.
	- Quà VIP theo đợt: hook tự đặt Không cần, không đụng.
	- Quản lý đã duyệt, cùng lý do, ruột đơn không đổi (chỉ thêm ảnh): giữ.
	- Còn lại là một lần xin mới: phải chọn một quản lý khác người đang xin.
	"""
	nguoi = frappe.session.user
	if duoc_duyet(nguoi):
		return {"vgb_tang_ql_tt": QL_KHONG_CAN, "vgb_tang_ql": nguoi, "vgb_tang_ql_nguoi_xin": nguoi,
			"vgb_tang_ql_luc_xin": now_datetime(), "vgb_tang_ql_luc": now_datetime()}
	if chuoi(si.get("vgb_phieu_qua")):
		return None
	# Codex #802: đơn đã Không cần quản lý (đơn nháp cũ bản vá đánh dấu, quà VIP máy gắn) lưu lại
	# vẫn giữ miễn. Chỉ máy đặt được trạng thái này (hook trả lưu giả về giá trị cũ).
	if chuoi(si.get("vgb_tang_ql_tt")) == QL_KHONG_CAN:
		return None
	qm = chuoi(quan_ly)
	if (chuoi(si.get("vgb_tang_ql_tt")) == QL_DUYET
			and chuoi(si.get("vgb_tang_ma_ly_do")).upper() == chuoi(ma_ly_do).upper()
			and not can_duyet_lai(si.get("vgb_tang_ql_dau"), _dau_van_cua_to(si))
			and (not qm or qm == chuoi(si.get("vgb_tang_ql")))):
		return None
	if not qm:
		frappe.throw("Chọn một quản lý để xin duyệt tặng. Quản lý chưa duyệt thì chưa giao hàng tặng cho khách.",
			title="Chưa chọn quản lý duyệt")
	if qm == nguoi:
		frappe.throw("Không tự duyệt đơn tặng của mình được. Chọn một quản lý khác.",
			title="Chọn người duyệt khác")
	if qm not in {r["u"] for r in ds_quan_ly(tru=nguoi)}:
		frappe.throw("Người được chọn không có vai Quản lý cửa hàng hay Giám đốc, hoặc tài khoản đã tắt. "
			"Chọn lại trong danh sách.", title="Người duyệt không hợp lệ")
	return {"vgb_tang_ql_tt": QL_CHO, "vgb_tang_ql": qm, "vgb_tang_ql_nguoi_xin": nguoi,
		"vgb_tang_ql_luc_xin": now_datetime(), "vgb_tang_ql_luc": None, "vgb_tang_ql_dau": ""}


def soan_tin_ql(ma_hien, diem, so_mon, ly_do, nguoi_xin, ten_ql):
	"""Tin Zalo báo quản lý có đơn tặng chờ duyệt tại quầy. THUẦN. Trả (tiêu đề, dòng).

	Không ghi số tiền: tin nhóm Bán hàng bị cấm hiện tiền (kenh_zalo.BO_PHAN_DUOC_TIEN).
	Quản lý xem tiền trên app khi mở link."""
	try:
		n = int(float(so_mon or 0))
	except (TypeError, ValueError):
		n = 0
	tieu = "Quầy %s xin duyệt hàng tặng%s" % (chuoi(diem) or "?", (" %d món" % n) if n > 0 else "")
	dong = [
		"Lý do: %s" % (chuoi(ly_do) or "chưa ghi"),
		"Người xin: %s. Xin %s duyệt." % (chuoi(nguoi_xin) or "?", chuoi(ten_ql) or "quản lý"),
		"Đơn %s. Quầy đang chờ, chưa giao hàng cho khách." % chuoi(ma_hien),
	]
	return tieu, dong


def _bao_ql(name):
	"""Tin nhóm quầy: có đơn tặng chờ quản lý duyệt. Lỗi gửi không chặn lần lưu."""
	try:
		from vagabond import kenh_zalo
		from vagabond.lien_ket_app import goc_app

		d = frappe.db.get_value(SI, name, ["name", "custom_pancake_display_id", "vgb_quay", "total_qty",
			"vgb_tang_ly_do", "vgb_tang_ql", "vgb_tang_ql_nguoi_xin", "vgb_tang_ql_luc_xin"], as_dict=True)
		if not d:
			return
		ten_nguoi.gan(d, "vgb_tang_ql", "vgb_tang_ql_nguoi_xin")
		ma_hien = ("#" + d.custom_pancake_display_id) if d.get("custom_pancake_display_id") else d.name
		tieu, dong = soan_tin_ql(ma_hien, _diem_cua_don(d.get("vgb_quay")), d.get("total_qty"),
			d.get("vgb_tang_ly_do"), d.get("vgb_tang_ql_nguoi_xin_ten"), d.get("vgb_tang_ql_ten"))
		kenh_zalo.bao("viec", "ban_hang", tieu, dong, link=goc_app() + "/duyet-tang-tai-quay",
			khoa="tang-ql:%s:%s" % (name, str(d.get("vgb_tang_ql_luc_xin") or "")[:19]),
			nguoi=d.get("vgb_tang_ql_ten"), kiem="tang_cho_ql", nguon=name, ma_tin="bh_tang_cho_ql")
	except Exception:
		frappe.log_error(frappe.get_traceback(), "hang_tang: báo quản lý duyệt tặng lỗi")


def danh_dau_don_cu(chi=None):
	"""Bản vá v838: đơn tặng NHÁP lập trước v838 (ô quản lý trống) đã giao hàng từ trước,
	không bắt quay lại xin quản lý: đặt Không cần quản lý. Giám đốc vẫn duyệt như cũ.
	Chỉ đụng nháp, không đụng tờ đã ghi sổ. Chạy lại không đổi gì. Trả số đơn đã đánh dấu.
	chi: danh sách tên đơn được phép đụng (ca bench truyền đơn của ca, không đụng đơn thật)."""
	loc = {"vgb_pt_thanh_toan": PT_TANG, "docstatus": 0}
	if chi is not None:
		loc["name"] = ["in", list(chi) or ["__khong_co__"]]
	ds = frappe.get_all(SI, filters=loc,
		or_filters=[["vgb_tang_ql_tt", "is", "not set"], ["vgb_tang_ql_tt", "=", ""]],
		pluck="name", limit_page_length=0)
	for ten in ds:
		frappe.db.set_value(SI, ten, "vgb_tang_ql_tt", QL_KHONG_CAN, update_modified=False)
	return len(ds)


def con_cho_ql(ten):
	"""Kiểm lại trước khi gửi tin: đơn còn chờ quản lý duyệt không."""
	r = frappe.db.get_value(SI, ten, ["docstatus", "vgb_huy", "vgb_tang_ql_tt", "vgb_tang_duyet"], as_dict=True)
	return bool(r and cint(r.docstatus) == 0 and not cint(r.vgb_huy) and chuoi(r.vgb_tang_ql_tt) == QL_CHO
		and chuoi(r.vgb_tang_duyet) != TT_TU_CHOI)


@frappe.whitelist()
def luu_tang(name, ma_ly_do=None, them=None, anh=None, ghi_chu=None, quan_ly=None):
	"""MỘT nút lưu cho đơn Hàng tặng: phương thức, loại, lý do, ảnh cùng lúc.

	v607 (anh Việt duyệt 20/10/2026). Trước đây có hai nút: "Lưu phương
	thức thanh toán" chỉ lưu phương thức, "Lưu và gửi giám đốc duyệt" mới
	lưu lý do. Cửa hàng bấm nút đầu, lý do mất, đơn #95631 treo ở màn duyệt
	với câu "Không duyệt được". Nay chọn Hàng tặng thì chỉ còn nút này.

	Tất cả hoặc không gì: thiếu lý do, thiếu người nhận, đền bù mà không có
	ảnh thì KHÔNG lưu gì cả và nói rõ thiếu gì.
	"""
	_quyen()
	si = frappe.get_doc(SI, name)
	if cint(si.docstatus) != 0:
		frappe.throw("Đơn %s đã ghi sổ, không đổi sang Hàng tặng được nữa." % name)
	if cint(si.get("vgb_huy")):
		frappe.throw("Đơn %s đã huỷ, không lưu thông tin hàng tặng được." % name)
	loai, ly, loi = soan_ly_do(ma_ly_do, them)
	if loi:
		frappe.throw(loi, title="Chưa lưu đơn tặng")
	if isinstance(anh, str):
		anh = frappe.parse_json(anh or "[]") or []
	if can_anh(loai) and not (_anh_cua_to(name) or _dem_anh_moi(anh)):
		frappe.throw(THIEU["anh"], title="Chưa lưu đơn tặng")

	ql = _xin_ql(si, quan_ly, ma_ly_do)
	_gan_tang(si, loai, ly, ma_ly_do, ghi_chu, ql=ql)
	them_anh = _dinh_anh(name, anh) if anh else 0
	da_co = _anh_cua_to(name)
	# Codex #493 P1, cùng lỗi với phiếu nạp: `_dinh_anh` nuốt lỗi từng tệp.
	# Đền bù mà sau khi đính vẫn không có ảnh nào thì ném lỗi TRƯỚC commit
	# để cả lần lưu lùi theo, đúng hứa "thiếu là không lưu gì".
	if can_anh(loai) and not da_co:
		frappe.throw(
			"Không đính được ảnh chứng minh nên chưa lưu đơn tặng. Chụp lại ảnh "
			"(JPG hoặc PNG) rồi lưu lại.", title="Chưa lưu đơn tặng")
	if ql and ql.get("vgb_tang_ql_tt") == QL_CHO:
		_ghi_vet(name, "Xin quản lý duyệt hàng tặng %s đ" % "{:,.0f}".format(flt(si.grand_total)))
		_bao_ql(name)
	frappe.db.commit()
	thieu = thieu_gi(si, so_anh=len(da_co))
	return {
		"ok": 1,
		"ql_tt": chuoi(si.get("vgb_tang_ql_tt")),
		"trang_thai": chuoi(si.get("vgb_tang_duyet")),
		"loai": chuoi(si.get("vgb_tang_loai")),
		"ly_do": chuoi(si.get("vgb_tang_ly_do")),
		"anh_them": them_anh,
		"so_anh": len(da_co),
		"thieu": thieu,
		"cau_thieu": [THIEU[m] for m in thieu],
	}


@frappe.whitelist()
def goi_y(name):
	"""Gợi ý điền sẵn cho khối Hàng tặng: tên khách và ghi chú Pancake.

	Ghi chú Pancake CHỈ để người lập đọc và bấm chép (anh Việt chọn
	20/10/2026), máy không tự đổ vào ô lý do: ghi chú Pancake thường chỉ là
	"Bánh tặng", không nói được tặng ai vì việc gì.
	"""
	_quyen()
	d = frappe.db.get_value(SI, name, ["customer", "customer_name"], as_dict=True)
	if not d:
		frappe.throw("Không tìm thấy đơn %s." % name)
	ten = chuoi(d.get("customer_name"))
	try:
		from vagabond.khach_hang import la_khach_gop

		if la_khach_gop(d.get("customer")):
			ten = ""
	except Exception:
		pass
	gc = ""
	try:
		gc = chuoi(frappe.db.get_value("Van Don", {"hoa_don": name}, "ghi_chu"))
	except Exception:
		gc = ""
	ra = {"khach": ten, "ghi_chu_pancake": gc[:500], "so_anh": len(_anh_cua_to(name))}
	# v838: danh sách quản lý để chọn, và trạng thái bậc quản lý của đơn.
	ra.update(_ql_cua(name))
	return ra


def _ql_cua(name):
	d = frappe.db.get_value(SI, name, ["docstatus", "vgb_tang_ql_tt", "vgb_tang_ql", "vgb_tang_ql_nguoi_xin",
		"vgb_tang_ql_luc_xin", "vgb_tang_ql_luc", "vgb_tang_y_kien"], as_dict=True) or {}
	ten_nguoi.gan(d, "vgb_tang_ql")
	nguoi = frappe.session.user
	return {
		"ql_tt": chuoi(d.get("vgb_tang_ql_tt")),
		"ql": chuoi(d.get("vgb_tang_ql")),
		"ql_ten": chuoi(d.get("vgb_tang_ql_ten")) or chuoi(d.get("vgb_tang_ql")),
		"ql_luc_xin": str(d.get("vgb_tang_ql_luc_xin") or "")[11:16],
		"ql_luc": str(d.get("vgb_tang_ql_luc") or "")[11:16],
		"ql_y_kien": chuoi(d.get("vgb_tang_y_kien")) if chuoi(d.get("vgb_tang_ql_tt")) == QL_TU_CHOI else "",
		"tu_lap_khong_can": 1 if duoc_duyet(nguoi) else 0,
		"ds_ql": ds_quan_ly(tru=nguoi),
	}


@frappe.whitelist()
def ql_trang_thai(name):
	"""v838: quầy hỏi lại đơn tặng đã được quản lý duyệt chưa (màn quầy tự đổi màu)."""
	_quyen_ql()
	r = _ql_cua(name)
	r.pop("ds_ql", None)
	return r


def _kiem_ql_duoc(si):
	"""Người đang bấm có được quyết bậc quản lý cho đơn này không. Ném lỗi nếu không."""
	nguoi = frappe.session.user
	if not la_don_tang(si):
		frappe.throw("Đơn %s không trả bằng %s." % (si.name, PT_TANG))
	if cint(si.docstatus) != 0 or cint(si.get("vgb_huy")):
		frappe.throw("Đơn %s đã ghi sổ hoặc đã huỷ." % si.name)
	if nguoi == chuoi(si.get("vgb_tang_ql_nguoi_xin")):
		frappe.throw("Người xin duyệt không tự duyệt đơn tặng của mình được.", title="Không có quyền duyệt")
	if nguoi != chuoi(si.get("vgb_tang_ql")) and not duoc_duyet(nguoi):
		frappe.throw("Đơn này xin %s duyệt. Chỉ người đó hoặc giám đốc quyết được."
			% (ten_nguoi.ten(chuoi(si.get("vgb_tang_ql"))) or "quản lý khác"),
			title="Không có quyền duyệt")


@frappe.whitelist()
def ql_duyet(name):
	"""v838: quản lý duyệt cho giao một đơn tặng tại quầy. Ghi người, giờ, dấu vân đơn.

	Khoá tờ trước khi đọc trạng thái (hai người bấm cùng lúc). Bấm lại khi đã duyệt thì trả
	kết quả cũ, không ghi lần hai.
	"""
	_quyen_ql()
	frappe.db.get_value(SI, name, "name", for_update=True)
	si = frappe.get_doc(SI, name)
	if chuoi(si.get("vgb_tang_ql_tt")) == QL_DUYET:
		return {"ok": 1, "ql_tt": QL_DUYET, "da_co": 1}
	_kiem_ql_duoc(si)
	if chuoi(si.get("vgb_tang_ql_tt")) != QL_CHO:
		frappe.throw("Đơn %s không còn chờ quản lý duyệt." % name)
	thieu = thieu_gi(si, so_anh=len(_anh_cua_to(name)))
	if thieu:
		frappe.throw("<br>".join("- " + THIEU[m] for m in thieu), title="Đơn còn thiếu thông tin, chưa duyệt được")
	frappe.db.set_value(SI, name, {
		"vgb_tang_ql_tt": QL_DUYET,
		"vgb_tang_ql": frappe.session.user,
		"vgb_tang_ql_luc": now_datetime(),
		"vgb_tang_ql_dau": _dau_van_cua_to(si),
	}, update_modified=False)
	_ghi_vet(name, "Quản lý duyệt cho giao hàng tặng %s đ" % "{:,.0f}".format(flt(si.grand_total)))
	frappe.db.commit()
	return {"ok": 1, "ql_tt": QL_DUYET}


@frappe.whitelist()
def ql_tu_choi(name, ly_do=""):
	"""v838: quản lý từ chối đơn tặng tại quầy. Bắt buộc lý do, đơn về chặng Từ chối."""
	_quyen_ql()
	ly = chuoi(ly_do)
	if len(ly) < 5:
		frappe.throw("Từ chối thì ghi lý do để quầy biết đường sửa. Ví dụ: tặng sai đối tượng, quá nhiều món.",
			title="Thiếu lý do từ chối")
	frappe.db.get_value(SI, name, "name", for_update=True)
	si = frappe.get_doc(SI, name)
	_kiem_ql_duoc(si)
	if chuoi(si.get("vgb_tang_ql_tt")) != QL_CHO:
		frappe.throw("Đơn %s không còn chờ quản lý duyệt." % name)
	frappe.db.set_value(SI, name, {
		"vgb_tang_ql_tt": QL_TU_CHOI,
		"vgb_tang_ql": frappe.session.user,
		"vgb_tang_ql_luc": now_datetime(),
		"vgb_tang_duyet": TT_TU_CHOI,
		"vgb_tang_nguoi_duyet": frappe.session.user,
		"vgb_tang_luc_duyet": now_datetime(),
		"vgb_tang_y_kien": ly,
		"vgb_tang_dau_van": "",
		"vgb_tang_dau_cc": "",
	}, update_modified=False)
	_ghi_vet(name, "Quản lý từ chối hàng tặng: %s" % ly)
	frappe.db.commit()
	return {"ok": 1, "ql_tt": QL_TU_CHOI}


def nguoi_dat_tang(lich_su, chu_don):
	"""Ai đã đặt đơn sang Hàng tặng, từ lịch sử sửa mới nhất trước. THUẦN.

	`lich_su` là list {owner, data} với data là dict Version của Frappe.
	Không tìm thấy lượt đổi nào thì trả người lập đơn.
	"""
	for v in (lich_su or []):
		dl = (v or {}).get("data") or {}
		for c in (dl.get("changed") or []):
			if c and len(c) >= 3 and c[0] == "vgb_pt_thanh_toan" and chuoi(c[2]) == PT_TANG:
				return (v or {}).get("owner")
	return chu_don


def nguoi_lap(name, chu_don):
	"""Người đã đặt đơn sang Hàng tặng; đơn máy tự lập mà không ai đổi thì rỗng."""
	ls = []
	try:
		for v in frappe.get_all(
			"Version",
			filters={"ref_doctype": SI, "docname": name},
			fields=["owner", "data"], order_by="creation desc", limit_page_length=50,
		):
			ls.append({"owner": v.get("owner"), "data": frappe.parse_json(v.get("data") or "{}") or {}})
	except Exception:
		frappe.log_error(frappe.get_traceback(), "hang_tang: doc lich su don tang")
	ai = nguoi_dat_tang(ls, chu_don)
	return "" if ai in (None, "", "Administrator", "Guest") else ai


@frappe.whitelist()
def nhac_nguoi_lap(name):
	"""Giám đốc nhắc người lập khai nốt đơn tặng còn thiếu (v607).

	Tạo một việc cần làm giao cho người đã chọn Hàng tặng, kèm đúng câu còn
	thiếu. Không đụng gì vào tờ hoá đơn.
	"""
	_chan_neu_khong_duyet()
	si = frappe.get_doc(SI, name)
	if not la_don_tang(si):
		frappe.throw("Đơn %s không phải đơn Hàng tặng." % name)
	da_co = _anh_cua_to(name)
	thieu = thieu_gi(si, so_anh=len(da_co))
	if not thieu:
		frappe.throw("Đơn %s đã khai đủ thông tin, không cần nhắc." % name)
	ai = nguoi_lap(name, si.owner)
	if not ai:
		frappe.throw("Không tìm ra người lập đơn %s để nhắc." % name)
	ma = chuoi(si.get("custom_pancake_display_id")) or name
	frappe.get_doc({
		"doctype": "ToDo",
		"allocated_to": ai,
		"reference_type": SI,
		"reference_name": name,
		"priority": "High",
		"description": (
			"Khai nốt đơn hàng tặng %s để giám đốc duyệt. Còn thiếu: %s Mở bill, "
			"chọn lý do trong khối Hàng tặng rồi bấm Lưu và gửi giám đốc duyệt."
			% (ma, " ".join(THIEU[m] for m in thieu))
		),
	}).insert(ignore_permissions=True)
	_ghi_vet(name, "Nhắc %s khai nốt đơn tặng" % ai)
	frappe.db.commit()
	return {"ok": 1, "nguoi": ai, "ten": ten_nguoi.ten(ai)}


def don_cho_giam_doc(them=(), chi_don=None):
	"""Đơn tặng còn nháp đang Chờ duyệt mà người lập ĐÃ khai xong (v1183). Gồm cả đơn chờ quản lý: giám đốc
	duyệt thay được. Một nguồn cho số trên Trang chủ và Việc cần làm."""
	loc = {"docstatus": 0, "vgb_huy": 0, "vgb_pt_thanh_toan": PT_TANG, "vgb_tang_duyet": TT_CHO}
	if chi_don is not None:
		loc["name"] = ["in", list(chi_don) or [""]]
	ds = frappe.get_all(SI, filters=loc, fields=sorted({"name", "docstatus", "vgb_tang_duyet", "vgb_tang_loai",
		"vgb_tang_ly_do", "vgb_tang_ql_tt", "vgb_tang_ql", *them}), order_by="creation asc", limit_page_length=0)
	return [d for d in gan_chua_khai(ds) if not d["chua_khai"]]


@frappe.whitelist()
def dem_cho_duyet():
	"""Số đơn tặng đang chờ duyệt, và bao nhiêu cái chờ quá hạn.

	Trang chủ gọi để chấm số đỏ lên ô Duyệt đơn hàng tặng. Chỉ đếm, không
	trả nội dung đơn nào, nên ai vào trang chủ cũng gọi được.
	"""
	_quyen()
	try:
		ds = don_cho_giam_doc(["creation"])
	except Exception:
		frappe.log_error(frappe.get_traceback(), "hang_tang: dem cho duyet")
		return {"cho": 0, "qua_han": 0}
	hom_nay = nowdate()
	qua = 0
	for d in ds:
		_so_ngay, keu = cho_bao_lau(TT_CHO, d.get("creation"), hom_nay)
		if keu:
			qua += 1
	return {"cho": len(ds), "qua_han": qua, "nguong": CHO_NGAY}


def _diem_cua_don(quay):
	from vagabond import diem_ban

	try:
		return diem_ban.ma_theo_quay(chuoi(quay))
	except Exception:
		return ""


def _ten_diem():
	from vagabond import diem_ban

	try:
		return [{"k": d["ma"], "ten": d["ten"]} for d in diem_ban.ds()]
	except Exception:
		return []


def _tap(diem="", chang="", loai="", tim="", ky="", tu="", den="", trang_thai="", loc_doc=None, chi_doc=False):
	"""Tập đơn tặng đã lọc và các số đếm chip. Màn và Excel dùng CHUNG hàm này.

	BỐN HỌ CHIP: chặng, điểm bán, loại tặng, và ngày. Chặng, điểm, loại đếm
	trên tập đã lọc bởi hai họ kia, để bấm một chip xong thì số trên các chip
	còn lại vẫn nói đúng "bấm thêm cái này thì còn bao nhiêu". Ngày là nền
	chung, lọc ở cơ sở dữ liệu trước mọi phép đếm.

	Ô tìm chạy Ở MÁY CHỦ (QT-19): `or_filters` ở tầng cơ sở dữ liệu.

	`trang_thai` là tham số cũ (trước v534), vẫn nhận để bản app cũ còn
	trong máy người dùng không vỡ: đổi ra chặng tương ứng.
	"""
	from vagabond.khung.cong_cu_ds import khoang_ky

	loc = {"vgb_pt_thanh_toan": PT_TANG, "docstatus": ["<", 2], **(loc_doc or {})}
	ch = chuoi(chang)
	tt_cu = ""
	if not ch or tri_sach(ch, KHOA_CHANG) != ch:
		ch = ""
		# Bản app cũ lọc theo ô duyệt chứ không theo chặng. Giữ ĐÚNG phép
		# lọc cũ (Codex #382): "Đã duyệt" là cả đơn chờ ghi sổ lẫn đơn đã
		# ghi sổ, không có chặng mới nào khớp đúng tập đó.
		tt_cu = chuoi(trang_thai) if chuoi(trang_thai) in TT_DS else ""
	tu_ngay, den_ngay = khoang_ky(ky, nowdate(), tu, den)
	if tu_ngay and den_ngay:
		loc["posting_date"] = ["between", [tu_ngay, den_ngay]]
	elif tu_ngay:
		loc["posting_date"] = [">=", tu_ngay]
	elif den_ngay:
		loc["posting_date"] = ["<=", den_ngay]
	# v583: tìm theo từng từ, bỏ dấu, bỏ dấu câu, một nguồn ở tim_kiem.py.
	from vagabond import tim_kiem

	dong = frappe.get_all(
		SI,
		filters=tim_kiem.them_loc(loc, SI, tim, TRUONG_TIM),
		fields=[
			"name", "creation", "owner", "docstatus", "posting_date",
			"grand_total", "total_qty", "customer", "customer_name",
			"custom_nguon", "custom_pancake_display_id", "vgb_quay",
			"vgb_huy", "vgb_ghi_chu", "vgb_tang_loai", "vgb_tang_ly_do",
			"vgb_tang_duyet", "vgb_tang_nguoi_duyet", "vgb_tang_luc_duyet",
			"vgb_tang_y_kien", "vgb_but_toan_tang",
			# v838: bậc quản lý duyệt tại quầy.
			"vgb_tang_ql_tt", "vgb_tang_ql", "vgb_tang_ql_nguoi_xin", "vgb_tang_ql_luc",
			# So hoa don dien tu da xuat cho don nay. Anh Viet 02/09/2026:
			# duyet xong con phai doi chieu voi to hoa don that, ma di tra
			# cuu o man khac thi mat luot.
			"custom_hddt_so", "custom_hddt_trang_thai",
		],
		order_by="creation desc",
		limit_page_length=0,
	)

	hom_nay = nowdate()
	nguoi = frappe.session.user
	gd = duoc_duyet(nguoi)
	gan_chua_khai(dong)
	for d in dong:
		d["diem_ban"] = _diem_cua_don(d.get("vgb_quay"))
		d["nhan_loai"] = NHAN_LOAI.get(chuoi(d.get("vgb_tang_loai")), "Chưa chọn")
		d["da_ghi_so"] = 1 if cint(d.get("docstatus")) == 1 else 0
		d["chang"] = d["chang_tang"]
		# v838: người đang xem quyết được bậc quản lý của dòng này không (nút trên màn).
		d["ql_duoc"] = 1 if (not chi_doc and d["chang"] == "cho_quan_ly" and nguoi != chuoi(d.get("vgb_tang_ql_nguoi_xin"))
			and (nguoi == chuoi(d.get("vgb_tang_ql")) or gd)) else 0
		d["vgb_tang_ql_luc"] = str(d.get("vgb_tang_ql_luc") or "")[:16]
		so_ngay, keu = cho_bao_lau(d.get("vgb_tang_duyet"), d.get("creation"), hom_nay)
		# Đơn đã ghi sổ thì không còn "chờ" gì nữa, đừng tô đỏ nó.
		if d["da_ghi_so"]:
			so_ngay, keu = 0, False
		d["cho_ngay"] = so_ngay
		d["cho_lau"] = 1 if keu else 0
		d["creation"] = str(d.get("creation") or "")[:16]
		d["posting_date"] = str(d.get("posting_date") or "")[:10]
		d["vgb_tang_luc_duyet"] = str(d.get("vgb_tang_luc_duyet") or "")[:16]

	# Hien TEN nguoi chu khong hien dia chi thu, doi mot luot cho ca trang.
	# Anh Viet chot 02/09/2026, xem `vagabond/ten_nguoi.py`.
	ten_nguoi.gan(dong, "owner", "vgb_tang_nguoi_duyet")
	ten_nguoi.gan(dong, "vgb_tang_ql", "vgb_tang_ql_nguoi_xin")

	dm = chuoi(diem).upper()
	lo = chuoi(loai)
	hop_diem = lambda r: khop_loc(dm, r["diem_ban"])
	hop_loai = lambda r: khop_loc(lo, chuoi(r.get("vgb_tang_loai")))
	hop_chang = lambda r: khop_loc(ch, r["chang"]) and hop_trang_thai_cu(tt_cu, r.get("vgb_tang_duyet"))

	dem_diem, dem_chang, dem_loai, dem_tt = {}, {}, {}, {}
	# Tiền từng chặng cộng cùng phạm vi với số đơn, để ô số trên màn không ghép hai phạm vi (Codex #1190).
	tien_chang = {}
	for r in dong:
		if hop_loai(r) and hop_chang(r):
			k = r["diem_ban"] or "?"
			dem_diem[k] = dem_diem.get(k, 0) + 1
			dem_diem["tat_ca"] = dem_diem.get("tat_ca", 0) + 1
		if hop_diem(r) and hop_loai(r):
			dem_chang[r["chang"]] = dem_chang.get(r["chang"], 0) + 1
			dem_chang["tat_ca"] = dem_chang.get("tat_ca", 0) + 1
			tien_chang[r["chang"]] = tien_chang.get(r["chang"], 0) + flt(r.get("grand_total"))
			k = chuoi(r.get("vgb_tang_duyet")) or TT_CHO
			dem_tt[k] = dem_tt.get(k, 0) + 1
			dem_tt["tat_ca"] = dem_tt.get("tat_ca", 0) + 1
		if hop_diem(r) and hop_chang(r):
			k = chuoi(r.get("vgb_tang_loai")) or "khac"
			dem_loai[k] = dem_loai.get(k, 0) + 1
			dem_loai["tat_ca"] = dem_loai.get("tat_ca", 0) + 1

	ra = [r for r in dong if hop_diem(r) and hop_loai(r) and hop_chang(r)]
	# Đơn chờ quá hạn lên đầu: đó là thứ người mở màn cần thấy trước.
	ra.sort(key=lambda r: 0 if r["cho_lau"] else 1)
	return {
		"ra": ra, "chang": ch, "tu": tu_ngay or "", "den": den_ngay or "",
		"dem_diem": dem_diem, "dem_chang": dem_chang, "dem_loai": dem_loai, "dem": dem_tt,
		"tien_chang": tien_chang,
	}


@frappe.whitelist()
def ds_don(diem="", trang_thai="", loai="", tim="", so_dong=200, chang="", ky="", tu="", den=""):
	_quyen_ql()
	return _doc_ds_don(diem, trang_thai, loai, tim, so_dong, chang, ky, tu, den, loc_doc=_pham_vi_dtq())


def _doc_ds_don(diem="", trang_thai="", loai="", tim="", so_dong=200, chang="", ky="", tu="", den="", loc_doc=None, chi_doc=False, cua_anh=""):
	"""Danh sách đơn hàng tặng cho màn duyệt và sổ đơn tặng.

	Phép lọc và đếm nằm ở `_tap`, dùng chung với Excel (`xuat_ds`). Phép cắt
	dòng làm ở bước CUỐI, sau khi đã lọc và đã đếm xong.
	"""
	t = _tap(diem, chang, loai, tim, ky, tu, den, trang_thai, loc_doc, chi_doc)
	ra = t["ra"]
	duyet_duoc = not chi_doc and duoc_duyet()
	if duyet_duoc:
		_gan_chung_cu(cat_dong(ra, so_dong))
	return {
		"dong": cat_dong(ra, so_dong),
		"tong_dong": len(ra),
		"con_nua": 1 if len(ra) > len(cat_dong(ra, so_dong)) else 0,
		"diem": _ten_diem(),
		"loai": [{"k": k, "ten": t2} for k, t2 in LOAI_TANG],
		"loai_can_anh": list(LOAI_CAN_ANH),
		"trang_thai": list(TT_DS),
		"cac_chang": [{"k": k, "ten": ten, "ic": ic} for k, ten, ic in CHANG],
		"chang": t["chang"],
		"tu": t["tu"], "den": t["den"],
		"dem_diem": t["dem_diem"],
		"dem_chang": t["dem_chang"],
		"dem": t["dem"],
		"dem_loai": t["dem_loai"],
		"tien_cho": t["tien_chang"].get("cho_duyet", 0),
		"tien_cho_ql": t["tien_chang"].get("cho_quan_ly", 0),
		"tien_duyet": t["tien_chang"].get("cho_ghi_so", 0),
		"duyet_duoc": 1 if duyet_duoc else 0,
		"thieu_tai_khoan": _thieu_tai_khoan(),
		"nguong_cho": CHO_NGAY,
	}


def _gan_chung_cu(dong):
	"""v1183: gắn `chung_cu` cho các đơn đang chờ Giám đốc hoặc quản lý, để màn duyệt chia Đủ chứng cứ và Cần xem.
	Đọc hỏng cả lượt thì đơn nằm ở Cần xem, không bao giờ rơi vào Đủ."""
	from vagabond import chung_cu_tang

	cho = [r for r in dong if r.get("chang") in ("cho_duyet", "cho_quan_ly")]
	if not cho:
		return
	try:
		cc = chung_cu_tang.doc([r["name"] for r in cho])
	except Exception:
		frappe.log_error(frappe.get_traceback(), "hang_tang: doc chung cu")
		cc = {}
	for r in cho:
		r["chung_cu"] = cc.get(r["name"]) or {"du": 0, "can_xem": ["Chưa đọc được chứng cứ của đơn này"], "muc": []}


# Cột Excel của sổ đơn tặng. Khai MỘT lần, adapter đọc thẳng.
COT_XUAT = [
	{"k": "posting_date", "nhan": "Ngày", "kieu": "ngay"},
	{"k": "name", "nhan": "Mã đơn", "kieu": "chu"},
	{"k": "custom_pancake_display_id", "nhan": "Mã Pancake", "kieu": "chu"},
	{"k": "customer_name", "nhan": "Khách", "kieu": "chu"},
	{"k": "ten_diem", "nhan": "Điểm bán", "kieu": "chu"},
	{"k": "nhan_loai", "nhan": "Loại tặng", "kieu": "chu"},
	{"k": "vgb_tang_ly_do", "nhan": "Lý do", "kieu": "chu"},
	{"k": "grand_total", "nhan": "Giá trị (đ)", "kieu": "tien"},
	{"k": "ten_chang", "nhan": "Chặng", "kieu": "chu"},
	{"k": "owner_ten", "nhan": "Người lập", "kieu": "chu"},
	{"k": "vgb_tang_nguoi_duyet_ten", "nhan": "Người duyệt", "kieu": "chu"},
	{"k": "vgb_tang_luc_duyet", "nhan": "Duyệt lúc", "kieu": "chu"},
	{"k": "custom_hddt_so", "nhan": "Số HĐĐT", "kieu": "chu"},
]


def xuat_ds(diem="", chang="", loai="", tim="", ky="", tu="", den="", **khac):
	_quyen()
	return _doc_xuat_ds(diem, chang, loai, tim, ky, tu, den, loc_doc=_pham_vi_dtq())


def _doc_xuat_ds(diem="", chang="", loai="", tim="", ky="", tu="", den="", loc_doc=None, chi_doc=False, cua_anh=""):
	"""Adapter Excel của sổ đơn tặng (khung/cong_cu_ds.MAN_XUAT). ĐỦ dòng.

	Cùng cổng quyền với màn, cùng `_tap` với màn, nên tệp Excel và màn hình
	không bao giờ lệch nhau. Khoá lọc lạ bị bỏ qua.
	"""
	t = _tap(diem, chang, loai, tim, ky, tu, den, loc_doc=loc_doc, chi_doc=chi_doc)
	ten_diem = {x["k"]: x["ten"] for x in _ten_diem()}
	ten_chang = {k: ten for k, ten, _ in CHANG}
	for r in t["ra"]:
		r["ten_diem"] = ten_diem.get(r.get("diem_ban"), r.get("diem_ban") or "")
		r["ten_chang"] = ten_chang.get(r.get("chang"), "")
	return ("So-don-hang-tang", COT_XUAT, cat_dong(t["ra"], 0, day_du=1))

@frappe.whitelist()
def chi_tiet(name):
	_quyen_ql()
	return _doc_chi_tiet(name, loc_doc=_pham_vi_dtq())


def _gan_anh_mon(mon):
	"""v1185: ảnh món cho phần chi tiết. Đọc ảnh hỏng thì vẫn hiện món, chỉ thiếu ảnh."""
	from vagabond import phan_tich

	try:
		anh = phan_tich._anh_mon([m["item_code"] for m in mon if m.get("item_code")]) or {}
	except Exception:
		anh = {}
	return [dict(m, anh=anh.get(m.get("item_code")) or "") for m in mon]


def _doc_chi_tiet(name, loc_doc=None, chi_doc=False, cua_anh=""):
	"""Từng dòng hàng của một đơn tặng, để giám đốc biết mình đang duyệt gì.

	Duyệt mà không thấy món thì chỉ là bấm một cái nút. Đây là màn duyệt
	chứ không phải màn xác nhận.
	"""
	if loc_doc:
		_kiem_phieu_tang(name, loc_doc)
	d = frappe.db.get_value(
		SI, name,
		["name", "customer_name", "grand_total", "vgb_tang_loai",
		 "vgb_tang_ly_do", "vgb_tang_duyet", "vgb_tang_y_kien", "owner",
		 "vgb_quay", "custom_nguon", "custom_pancake_display_id", "creation",
		 "custom_hddt_so", "custom_hddt_trang_thai", "custom_hddt_sobaomat",
		 "vgb_tang_nguoi_duyet"],
		as_dict=True,
	)
	if not d:
		frappe.throw("Không tìm thấy đơn %s." % name)
	mon = frappe.get_all(
		"Sales Invoice Item",
		filters={"parent": name, "parenttype": SI},
		fields=["item_code", "item_name", "qty", "rate", "amount"],
		order_by="idx asc", limit_page_length=0,
	)
	d = dict(d)
	d["mon"] = _gan_anh_mon(mon)
	d["anh"] = _anh_doc_tang(name, cua_anh) if chi_doc else _anh_cua_to(name)
	d["can_anh"] = 1 if can_anh(d.get("vgb_tang_loai")) else 0
	d["nhan_loai"] = NHAN_LOAI.get(chuoi(d.get("vgb_tang_loai")), "Chưa chọn")
	# v607: nói ngay còn thiếu gì, để giám đốc khỏi bấm Duyệt rồi mới biết.
	d["thieu"] = thieu_gi(d, so_anh=len(d["anh"]))
	d["cau_thieu"] = [THIEU[m] for m in d["thieu"]]
	d["creation"] = str(d.get("creation") or "")[:16]
	# v1183: từng mục chứng cứ, chỉ đọc cho người duyệt và chỉ khi đơn còn chờ.
	if not chi_doc and duoc_duyet() and chuoi(d.get("vgb_tang_duyet")) not in (TT_DUYET, TT_TU_CHOI):
		mot = [{"name": name, "chang": "cho_duyet"}]
		_gan_chung_cu(mot)
		d["chung_cu"] = mot[0]["chung_cu"]
	# Người lập này đã tặng bao nhiêu trong tháng. Con số để giám đốc nhìn
	# trước khi bấm duyệt, không phải hàng rào cứng: đặt hạn mức bao nhiêu
	# là quyết định của anh Việt, máy không tự đặt hộ.
	d["thang_nay"] = _da_tang_thang(d.get("owner"), loc_doc) if loc_doc else _da_tang_thang(d.get("owner"))
	ten_nguoi.gan(d, "owner", "vgb_tang_nguoi_duyet")
	if chi_doc:
		d.pop("custom_hddt_sobaomat", None)
	return d

def _da_tang_thang(nguoi, loc_doc=None):
	"""Tổng tiền hàng tặng người này đã lập trong tháng, kể cả chưa duyệt."""
	nguoi = chuoi(nguoi)
	if not nguoi:
		return {"so": 0, "tien": 0.0}
	try:
		dau = nowdate()[:8] + "01"
		ds = frappe.get_all(
			SI,
			filters={
				"owner": nguoi, "vgb_pt_thanh_toan": PT_TANG,
				"posting_date": [">=", dau], "docstatus": ["<", 2],
				"vgb_huy": 0,
				**(loc_doc or {}),
			},
			fields=["grand_total"], limit_page_length=0,
		)
	except Exception:
		return {"so": 0, "tien": 0.0}
	return {"so": len(ds), "tien": sum(flt(r["grand_total"]) for r in ds)}


def khi_doi_cach_tra(doc, method=None):
	"""Hook on_update Hoá đơn bán: người đổi qua lại Hàng tặng ở Doanh số thì đơn trong sổ đơn ERP đổi theo (hang_tang_don.theo_hoa_don).
	Không bao giờ chặn lưu hoá đơn. Riêng lỗi khoá thì ném tiếp: máy chủ đã lùi cả lượt, nuốt đi là báo đã lưu mà mất hoá đơn."""
	from vagabond import cua_don

	ma = chuoi(doc.get("custom_pancake_id")).upper()
	if not cua_don.la_ma(ma) or cint(doc.docstatus) or cint(doc.get("vgb_pt_do_may")) or getattr(frappe.local, "vgb_dong_bo", False):
		return
	frappe.db.savepoint("tang_theo_hoa_don")
	try:
		_don_theo_hoa_don(ma, doc)
	except (frappe.QueryDeadlockError, frappe.QueryTimeoutError):
		raise
	except Exception:
		frappe.db.rollback(save_point="tang_theo_hoa_don")
		frappe.log_error(title="Hàng tặng: đơn chưa đổi theo hoá đơn", message=frappe.get_traceback())


def _don_theo_hoa_don(ma, doc):
	import json

	from vagabond import cua_don, hang_tang_don, hop_thu_don, van_don

	o = cua_don.doc(ma)
	if not o:
		return
	pt = chuoi(doc.get("vgb_pt_thanh_toan"))
	doi = hang_tang_don.theo_hoa_don(o, doc, bool(pt and pt != PT_TANG and van_don._pt_thu_tien_mat(pt)))
	if not doi:
		return
	cua_don.sua(ma, {"hang_tang": doi[0]})
	for d in frappe.get_all(hop_thu_don.DT, filters={"don_pancake": ma, "trang_thai": "Đã lên đơn"}, fields=["name", "du_lieu"]):
		p = json.loads(d.du_lieu or "{}") or {}
		frappe.db.set_value(hop_thu_don.DT, d.name, "du_lieu", json.dumps(dict(p, **doi[1]), ensure_ascii=False))


def _ghi_vet(si, viec):
	try:
		frappe.get_doc({
			"doctype": "Comment", "comment_type": "Info",
			"reference_doctype": SI, "reference_name": si,
			"content": "%s - %s" % (viec, frappe.session.user),
		}).insert(ignore_permissions=True)
	except Exception:
		pass


@frappe.whitelist()
def duyet(name, y_kien="", chi_khi_du=0):
	"""Giám đốc duyệt một đơn hàng tặng.

	chi_khi_du=1: nút duyệt nhiều đơn cùng lúc (v1183). Máy chủ xét lại chứng cứ, không còn đủ thì không duyệt.

	Ghi lại DẤU VÂN của đơn ngay lúc duyệt. Sửa ruột sau đó là đơn tự rơi
	về Chờ duyệt, xem `truoc_khi_luu`.
	"""
	_quyen()
	_chan_neu_khong_duyet()
	frappe.db.get_value(SI, name, "name", for_update=True)
	si = frappe.get_doc(SI, name)
	if not la_don_tang(si):
		frappe.throw("Đơn %s không trả bằng %s nên không nằm trong luồng duyệt."
			% (name, PT_TANG))
	if cint(si.docstatus) != 0:
		frappe.throw("Đơn %s đã ghi sổ hoặc đã huỷ, không duyệt lại được." % name)
	if cint(si.get("vgb_huy")):
		frappe.throw("Đơn %s đã huỷ." % name)
	thieu = thieu_gi(si, so_anh=len(_anh_cua_to(name)))
	if thieu:
		frappe.throw(
			"<br>".join("- " + THIEU[m] for m in thieu),
			title="Đơn còn thiếu thông tin, chưa duyệt được",
		)
	if cint(chi_khi_du):
		from vagabond import chung_cu_tang

		cc = chung_cu_tang.doc([name]).get(name) or {}
		if not cc.get("du"):
			frappe.throw("Đơn %s cần xem lại: %s." % (name, "; ".join(cc.get("can_xem") or ["chưa đọc được chứng cứ"])),
				title="Đơn không còn đủ chứng cứ")

	_ghi_duyet(si, y_kien)
	# Quyết định đã duyệt tồn tại kể cả khi kho hoặc phát hành đang kẹt.
	frappe.db.commit()
	return _ghi_so_sau_duyet(name)


def _ghi_duyet(si, y_kien=""):
	"""Ghi quyết định nội bộ; cửa duyet kiểm quyền và điều kiện trước khi gọi."""
	name = si.name
	gt = {
		"vgb_tang_duyet": TT_DUYET,
		"vgb_tang_nguoi_duyet": frappe.session.user,
		"vgb_tang_luc_duyet": now_datetime(),
		"vgb_tang_y_kien": chuoi(y_kien),
		"vgb_tang_dau_van": _dau_van_cua_to(si),
	}
	# v838: giám đốc là bậc trên quản lý. Đơn còn chờ (hay bị) quản lý thì giám đốc duyệt là
	# duyệt thay luôn bậc quản lý, ghi đúng tên giám đốc. Màn chỉ đưa nút này khi quản lý xong.
	if chuoi(si.get("vgb_tang_ql_tt")) not in (QL_DUYET, QL_KHONG_CAN):
		gt.update({"vgb_tang_ql_tt": QL_DUYET, "vgb_tang_ql": frappe.session.user,
			"vgb_tang_ql_luc": now_datetime(), "vgb_tang_ql_dau": _dau_van_cua_to(si)})
	# v1183: dấu chứng cứ, sau khi đã chốt ai là quản lý duyệt. Cùng hàm với lúc kiểm lại.
	from vagabond import chung_cu_tang

	si.vgb_tang_ql = gt.get("vgb_tang_ql", si.get("vgb_tang_ql"))
	gt["vgb_tang_dau_cc"] = chung_cu_tang.goi_dau(_dau_cc_cua_to(si), *chung_cu_tang.ngoai_to(name))
	frappe.db.set_value(SI, name, gt, update_modified=False)
	_ghi_vet(name, "Duyệt đơn hàng tặng %s đ%s" % (
		"{:,.0f}".format(flt(si.grand_total)),
		(", ý kiến: " + chuoi(y_kien)) if chuoi(y_kien) else ""))


def ve_cho_duyet(name):
	"""Đưa đơn nháp đã duyệt về Chờ duyệt vì chứng cứ đổi (v1183). Xét lại dưới khoá, còn nguyên thì thôi."""
	frappe.db.get_value(SI, name, "name", for_update=True)
	si = frappe.get_doc(SI, name)
	if cint(si.docstatus) != 0 or not la_don_tang(si) or chuoi(si.get("vgb_tang_duyet")) != TT_DUYET:
		return False
	phai, cau = _chung_cu_doi(si)
	if not phai:
		return False
	frappe.db.set_value(SI, name, {"vgb_tang_duyet": TT_CHO, "vgb_tang_dau_van": "", "vgb_tang_dau_cc": "",
		"vgb_tang_nguoi_duyet": None, "vgb_tang_luc_duyet": None}, update_modified=False)
	_ghi_vet(name, "Đơn tặng quay về Chờ duyệt: " + cau)
	return True


def _ghi_so_sau_duyet(name):
	"""Khoá lại chứng từ sau commit duyệt; một lỗi không để lại GL/SLE dở dang.

	Frappe document.py chạy validate/before_submit rồi on_submit; ERPNext
	sales_invoice.py:on_submit ghi kho trước GL. Điểm lưu bao trọn hai sổ.
	"""
	from vagabond import ban_hang
	ket = {"ok": 1, "trang_thai": TT_DUYET, "ghi_so": 0, "xuat_hddt": 0, "loi": "", "thong_bao": ""}
	frappe.db.savepoint("tang_sau_duyet")
	hang_doi = [(getattr(frappe.db, k), getattr(frappe.db, k)._functions.copy())
		for k in ("before_commit", "after_commit", "before_rollback", "after_rollback")]
	try:
		frappe.db.get_value(SI, name, "name", for_update=True)
		si = frappe.get_doc(SI, name)
		if cint(si.docstatus) == 1:
			# Lượt trước đã ghi sổ: không tự phát hành lại sau mất phản hồi.
			ket.update(ghi_so=1, loi="Đơn đã ghi sổ. Xem trạng thái HĐĐT trên đơn; không bấm phát hành lại.")
			return ket
		if si.get("vgb_tang_duyet") != TT_DUYET:
			frappe.throw("Đơn đã thay đổi sau khi duyệt. Mở lại đơn để kiểm tra và duyệt lại.")
		ban_hang._doi_ngay_ban_nhap(si, frappe.utils.nowdate(),
			"Tự đổi ngày khi duyệt hàng tặng", "Giám đốc duyệt hàng tặng")
		ban_hang._chuan_bi_ghi_so(si)
		si.flags.ignore_permissions = True
		co_cu = si.flags.get("vgb_hoan_phat_hanh")
		# Chỉ phát hành sau commit sổ, qua một cửa chung với đầy đủ công tắc.
		si.flags.vgb_hoan_phat_hanh = True
		try:
			si.submit()
		finally:
			si.flags.vgb_hoan_phat_hanh = co_cu
	except Exception as e:
		frappe.db.rollback(save_point="tang_sau_duyet")
		for bo, cu in hang_doi:
			bo._functions = cu
		frappe.local.message_log = []
		from vagabond.chung_cu_tang import DoiSauDuyet

		if isinstance(e, DoiSauDuyet):
			ket.update(trang_thai=TT_CHO, loi=ban_hang.giau_khoa(str(e))[:500])
			ve_cho_duyet(name)
			frappe.db.commit()
			return ket
		ket["loi"] = "Đã duyệt, đơn còn nháp. Chưa ghi sổ: %s" % ban_hang.giau_khoa(str(e))[:500]
		return ket
	frappe.db.commit()
	ket["ghi_so"] = 1
	try:
		xuat, loi = ban_hang._tu_xuat_hddt(name)
		ket["xuat_hddt"] = int(bool(xuat))
		if not xuat:
			if loi:
				ket["loi"] = "Đã duyệt và ghi sổ, chưa phát hành HĐĐT: " + loi
			else:
				ket["thong_bao"] = "Đã duyệt và ghi sổ. HĐĐT chưa phát hành vì công tắc tự xuất đang tắt hoặc chưa khai cấu hình. Kế toán kiểm trong Cài đặt."
	except Exception as e:
		ket["loi"] = "Đã duyệt và ghi sổ, chưa xác minh được phát hành HĐĐT: %s" % ban_hang.giau_khoa(str(e))[:500]
	return ket


@frappe.whitelist()
def tu_choi(name, ly_do=""):
	"""Giám đốc từ chối một đơn hàng tặng. BẮT BUỘC nêu lý do.

	Không cho từ chối trống: người lập đơn phải biết sửa gì, không thì họ
	lập lại y hệt và cả hai bên cùng mất thời gian.
	"""
	_quyen()
	_chan_neu_khong_duyet()
	ly = chuoi(ly_do)
	if len(ly) < 5:
		frappe.throw(
			"Từ chối thì phải ghi lý do, để người lập biết đường sửa. "
			"Ví dụ: đơn quá lớn, tặng sai đối tượng, chưa có ai đồng ý.",
			title="Thiếu lý do từ chối",
		)
	si = frappe.get_doc(SI, name)
	if not la_don_tang(si):
		frappe.throw("Đơn %s không trả bằng %s." % (name, PT_TANG))
	if cint(si.docstatus) != 0:
		frappe.throw("Đơn %s đã ghi sổ hoặc đã huỷ." % name)

	gt = {
		"vgb_tang_duyet": TT_TU_CHOI,
		"vgb_tang_nguoi_duyet": frappe.session.user,
		"vgb_tang_luc_duyet": now_datetime(),
		"vgb_tang_y_kien": ly,
		"vgb_tang_dau_van": "",
		"vgb_tang_dau_cc": "",
	}
	# v838: giám đốc từ chối đơn còn chờ quản lý thì bậc quản lý cũng là Từ chối (giám đốc nằm trong VAI_QL),
	# để quầy thấy hộp đỏ, chặng là Từ chối, và tin nhắc quản lý thôi gửi.
	if chuoi(si.get("vgb_tang_ql_tt")) == QL_CHO:
		gt.update({"vgb_tang_ql_tt": QL_TU_CHOI, "vgb_tang_ql": frappe.session.user, "vgb_tang_ql_luc": now_datetime()})
	frappe.db.set_value(SI, name, gt, update_modified=False)
	frappe.db.commit()
	_ghi_vet(name, "Từ chối đơn hàng tặng: %s" % ly)
	return {"ok": 1, "trang_thai": TT_TU_CHOI}


# ------------------------------------------------------------------ báo cáo


def gom_bao_cao(dong, ten_diem=None):
	"""Cộng hàng tặng theo tháng, theo điểm bán, theo loại tặng. THUẦN.

	`dong` là danh sách tự điển: {thang, diem, loai, tien, da_ghi_so}.

	Vì sao là phần thuần: đây là phép cộng, mà phép cộng sai thì không ai
	nhìn ra bằng mắt. Tách ra để kiểm thử được không cần site.

	CHỈ cộng đơn ĐÃ GHI SỔ. Đơn còn chờ duyệt chưa phải chi phí của tiệm,
	gộp vào là báo cáo phồng lên bằng những thứ có thể bị từ chối.
	"""
	thang, diem, loai = {}, {}, {}
	tong, so = 0.0, 0
	for d in (dong or []):
		if not int((d or {}).get("da_ghi_so") or 0):
			continue
		t = float((d or {}).get("tien") or 0)
		tong += t
		so += 1
		for bang, khoa in ((thang, "thang"), (diem, "diem"), (loai, "loai")):
			k = chuoi((d or {}).get(khoa)) or "?"
			o = bang.setdefault(k, {"k": k, "so": 0, "tien": 0.0})
			o["so"] += 1
			o["tien"] += t
	sap = lambda b, theo_khoa: sorted(
		b.values(), key=(lambda o: o["k"]) if theo_khoa else (lambda o: -o["tien"]))
	ra_loai = sap(loai, False)
	for o in ra_loai:
		o["ten"] = NHAN_LOAI.get(o["k"], o["k"])
	ra_diem = sap(diem, False)
	for o in ra_diem:
		o["ten"] = (ten_diem or {}).get(o["k"], o["k"] or "Chưa rõ điểm bán")
	return {
		"so": so, "tien": tong,
		"thang": sap(thang, True),
		"diem": ra_diem,
		"loai": ra_loai,
	}


@frappe.whitelist()
def bao_cao(tu_ngay=None, den_ngay=None):
	_quyen()
	return _doc_bao_cao(tu_ngay, den_ngay, loc_doc=_pham_vi_dtq())


def _doc_bao_cao(tu_ngay=None, den_ngay=None, loc_doc=None, chi_doc=False, cua_anh=""):
	"""Tiệm đã tặng đi bao nhiêu, cho việc gì, ở điểm bán nào.

	Anh Việt duyệt 31/08/2026. Mặc định lấy từ đầu năm tới hôm nay: hàng
	tặng là con số cả năm mới nói lên chuyện, xem theo tuần thì tháng nào
	cũng thấy nhỏ.
	"""
	den = chuoi(den_ngay) or nowdate()
	tu = chuoi(tu_ngay) or (den[:4] + "-01-01")
	ds = frappe.get_all(
		SI,
		filters={
			"vgb_pt_thanh_toan": PT_TANG,
			"posting_date": ["between", [tu, den]],
			"docstatus": ["<", 2],
			"vgb_huy": 0,
			**(loc_doc or {}),
		},
		fields=["name", "posting_date", "docstatus", "grand_total",
			"vgb_tang_loai", "vgb_quay"],
		limit_page_length=0,
	)
	dong = [{
		"thang": str(d.get("posting_date") or "")[:7],
		"diem": _diem_cua_don(d.get("vgb_quay")),
		"loai": chuoi(d.get("vgb_tang_loai")),
		"tien": flt(d.get("grand_total")),
		"da_ghi_so": 1 if cint(d.get("docstatus")) == 1 else 0,
	} for d in ds]
	ten = {x["k"]: x["ten"] for x in _ten_diem()}
	ra = gom_bao_cao(dong, ten)
	ra["tu_ngay"] = tu
	ra["den_ngay"] = den
	# Đơn chưa ghi sổ đếm riêng, không cộng vào báo cáo. Người đọc vẫn cần
	# biết còn bao nhiêu đang treo, nhưng không được lẫn vào con số chi phí.
	ra["cho_so"] = sum(1 for d in dong if not d["da_ghi_so"])
	ra["cho_tien"] = sum(d["tien"] for d in dong if not d["da_ghi_so"])
	return ra

def _pham_vi_dtq():
	"""API chung cũ còn phục vụ DTQ: thu sổ/duyệt thì chỉ còn đơn xin mình duyệt tại quầy."""
	from vagabond.quyen_vao import duoc_vao
	# None là chưa có trong bản quyền: giữ phạm vi cũ, chỉ False mới là bị thu.
	if duoc_vao("SOTANG") is not False and duoc_vao("DUYETTANG") is not False:
		return None
	return {"docstatus": 0, "vgb_huy": 0, "vgb_tang_ql_tt": QL_CHO,
		"vgb_tang_ql": frappe.session.user, "vgb_tang_ql_nguoi_xin": ["!=", frappe.session.user]}


def _chi_doc_tang():
	from vagabond.ban_hang import QUYEN_BAN_VA_KE_TOAN
	return not bool((QUYEN_BAN_VA_KE_TOAN | VAI_QL) & set(frappe.get_roles()))


def _loc_tang_them():
	if not _chi_doc_tang():
		return None
	from vagabond.ncc import _cong_ty_doc
	return {"company": _cong_ty_doc()}


def _kiem_phieu_tang(name, loc_doc):
	loc = {"name": name, "vgb_pt_thanh_toan": PT_TANG, "docstatus": ["<", 2], **(loc_doc or {})}
	if not frappe.db.exists(SI, loc):
		frappe.throw("Đơn không thuộc phạm vi hàng tặng đang xem.", frappe.PermissionError)


def _anh_doc_tang(name, cua):
	from urllib.parse import urlencode
	return [{"url": "/api/method/vagabond.hang_tang." + cua + "?" + urlencode({"name": name, "tep": f.name}),
		"ten": ths.ten_hien(f)} for f in frappe.get_all("File",
		filters={"attached_to_doctype": SI, "attached_to_name": name},
		fields=["name", "file_name", "file_url"] + ths.cot(), order_by="creation asc", limit_page_length=0)
		if la_anh(f.file_name) or la_anh(f.file_url)]


def _tai_anh_tang(name, tep, loc_doc):
	_kiem_phieu_tang(name, loc_doc)
	f = frappe.get_doc("File", tep)
	if f.attached_to_doctype != SI or f.attached_to_name != name or not (la_anh(f.file_name) or la_anh(f.file_url)):
		frappe.throw("Ảnh không thuộc đơn tặng đang xem.", frappe.PermissionError)
	frappe.local.response.filename = f.file_name
	frappe.local.response.filecontent = f.get_content()
	frappe.local.response.type = "download"
	frappe.local.response.display_content_as = "inline"


@frappe.whitelist()
def ds_so_tang(diem="", trang_thai="", loai="", tim="", so_dong=200, chang="", ky="", tu="", den=""):
	from vagabond.quyen_vao import kiem_doc_o
	kiem_doc_o("SOTANG", _quyen_ql)
	return _doc_ds_don(diem, trang_thai, loai, tim, so_dong, chang, ky, tu, den, loc_doc=_loc_tang_them(), chi_doc=_chi_doc_tang())


@frappe.whitelist()
def chi_tiet_so_tang(name):
	from vagabond.quyen_vao import kiem_doc_o
	kiem_doc_o("SOTANG", _quyen_ql)
	return _doc_chi_tiet(name, loc_doc=_loc_tang_them(), chi_doc=_chi_doc_tang(), cua_anh="tai_anh_so_tang")


@frappe.whitelist()
def bao_cao_so_tang(tu_ngay=None, den_ngay=None):
	from vagabond.quyen_vao import kiem_doc_o
	kiem_doc_o("SOTANG", _quyen)
	return _doc_bao_cao(tu_ngay, den_ngay, loc_doc=_loc_tang_them())


def xuat_so_tang(diem="", chang="", loai="", tim="", ky="", tu="", den="", **khac):
	from vagabond.quyen_vao import kiem_doc_o
	kiem_doc_o("SOTANG", _quyen)
	return _doc_xuat_ds(diem, chang, loai, tim, ky, tu, den, loc_doc=_loc_tang_them(), chi_doc=_chi_doc_tang())


@frappe.whitelist()
def tai_anh_so_tang(name, tep):
	from vagabond.quyen_vao import kiem_doc_o
	kiem_doc_o("SOTANG", _quyen_ql)
	return _tai_anh_tang(name, tep, _loc_tang_them())


@frappe.whitelist()
def ds_duyet_tang(diem="", trang_thai="", loai="", tim="", so_dong=200, chang="", ky="", tu="", den=""):
	from vagabond.quyen_vao import kiem_doc_o
	kiem_doc_o("DUYETTANG", _quyen_ql)
	return _doc_ds_don(diem, trang_thai, loai, tim, so_dong, chang, ky, tu, den, loc_doc=_loc_tang_them(), chi_doc=_chi_doc_tang())


@frappe.whitelist()
def chi_tiet_duyet_tang(name):
	from vagabond.quyen_vao import kiem_doc_o
	kiem_doc_o("DUYETTANG", _quyen_ql)
	return _doc_chi_tiet(name, loc_doc=_loc_tang_them(), chi_doc=_chi_doc_tang(), cua_anh="tai_anh_duyet_tang")


@frappe.whitelist()
def bao_cao_duyet_tang(tu_ngay=None, den_ngay=None):
	from vagabond.quyen_vao import kiem_doc_o
	kiem_doc_o("DUYETTANG", _quyen)
	return _doc_bao_cao(tu_ngay, den_ngay, loc_doc=_loc_tang_them())


def xuat_duyet_tang(diem="", chang="", loai="", tim="", ky="", tu="", den="", **khac):
	from vagabond.quyen_vao import kiem_doc_o
	kiem_doc_o("DUYETTANG", _quyen)
	return _doc_xuat_ds(diem, chang, loai, tim, ky, tu, den, loc_doc=_loc_tang_them(), chi_doc=_chi_doc_tang())


@frappe.whitelist()
def tai_anh_duyet_tang(name, tep):
	from vagabond.quyen_vao import kiem_doc_o
	kiem_doc_o("DUYETTANG", _quyen_ql)
	return _tai_anh_tang(name, tep, _loc_tang_them())
