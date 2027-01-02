# -*- coding: utf-8 -*-
"""Màn Việc cần làm: gom việc đang chờ MỘT người, lọc theo vai ở MÁY CHỦ.

Anh Việt đặt bài 20/08/2026: *"Hiện tại màn hình này đang hiển thị sai đối
tượng (Kế toán đang phải nhìn thấy cả Phiếu nhập kho của Bếp/Kho). Em hãy
viết lại logic query để phiếu chỉ hiển thị đúng người, đúng bước."*

Vì sao chuyển hẳn về máy chủ
----------------------------
Bản cũ gom việc ngay trên máy khách bằng một loạt lời gọi `getList`, và phần
lớn KHÔNG lọc theo vai chút nào. Dòng lấy Phiếu nhập kho nháp chỉ có điều
kiện `docstatus: 0`, không một chữ nào về vai, nên chị Dung mở màn ra là
thấy nguyên phiếu kho của bếp.

Lọc theo vai mà đặt ở máy khách thì không phải là lọc, đó là trang trí: sửa
vài dòng trong công cụ nhà phát triển của trình duyệt là xem được việc của
người khác. Nên toàn bộ ma trận nằm ở đây, và màn hình chỉ vẽ lại thứ máy
chủ đã lọc.

Lớp Assignee (v243)
-------------------
Anh Việt còn yêu cầu *"mỗi phiếu sinh ra phải được gắn cho đúng một/một nhóm
Assignee cụ thể"*. Việc đó nằm ở `vagabond/giao_viec.py`, làm sau và deploy
riêng đúng như đã hẹn. Hai tệp phải nói CÙNG một câu: luật "ai phải làm"
bên đó soi đúng vào các bộ lọc dưới đây. Sửa một bên mà quên bên kia là để
màn Việc cần làm và ô Assigned To của Desk cãi nhau, và lúc đó không ai tin
cái nào nữa.
"""

import frappe
from frappe.utils import getdate, nowdate

from vagabond.bo_loc_luu import khop_loc

# ------------------------------------------------------------------ vai
#
# Tên vai lấy từ site thật, không bịa: kiểm ngày 19/08/2026 thì Uyên giữ
# "AP Officer", chị Dung giữ "AP Kiểm soát (FIN)", anh Việt và Dễ giữ
# "AP Giám đốc".
VAI_KE_TOAN = {"AP Kiểm soát (FIN)", "Accounts Manager", "Accounts User"}
# #825 (16/12/2026): người làm thu mua lấy từ MỘT nơi (quyen_phan_he). Bản cũ
# tự giữ một tập có "Bộ phận đặt hàng" (vai lập yêu cầu mua, bếp và kho đều có)
# và thiếu vai "Thu mua". "AP Officer" giữ lại: đó là vai Thu mua trên luồng
# chi (người làm thu mua giữ nó từ 19/08), như danh_muc_nen.VAI_THU_MUA_DM.
from vagabond.quyen_phan_he import VAI_LAM_THU_MUA

VAI_THU_MUA = set(VAI_LAM_THU_MUA) | {"AP Officer"}
VAI_KHO = {"Stock User", "Stock Manager", "Kiểm kê viên", "Nhan hang dieu chuyen"}
VAI_GIAM_DOC = {"AP Giám đốc", "System Manager"}
from vagabond.vai_cua_hang import VAI_QLCH

VAI_QUAN_LY = {"Sales Manager", VAI_QLCH}

# Hai tập vai thêm 25/08/2026 cho luồng Tặng quà khách VIP.
#
# `VAI_SALES` lấy đúng bộ đã dùng nhất quán khắp repo (ban_hang.QUYEN_BAN_HANG,
# van_don.QUYEN_SALES, khuyen_mai.QUYEN_KM), không tự chế bộ mới: hai danh
# sách cho cùng một việc thì sớm muộn cũng lệch nhau, và người chịu là Sales.
VAI_SALES = {"Sales User", "Sales Manager"}  # 01/10: gỡ Bộ phận đặt hàng (vai thu mua)

# Vai Marketing do MÃ NGUỒN dựng, xem vai_cua_hang.BANG_VAI. Trước 25/08/2026
# cả hệ KHÔNG có vai nào mang nghĩa Marketing, mà cột "Phụ trách" trong bảng
# tặng quà thì chỉ nhận đúng hai giá trị Sales và Marketing. Không có vai thì
# cả nhóm Marketing mở màn này ra sẽ thấy trống trơn mà không ai hiểu vì sao.
from vagabond.vai_cua_hang import VAI_MARKETING
from vagabond import kho_san_xuat as ksx

VAI_MKT = {VAI_MARKETING}

# Loại phiếu. Khoá dùng cho chip, nhãn dùng để hiện.
#
# Thứ tự ở đây CHÍNH LÀ thứ tự chip trên màn: việc gấp và việc tiền đứng
# trước, việc giấy tờ đứng sau.
LOAI_PHIEU = (
	# v1329: người lập, duyệt giấy tờ chưa có chữ ký (chu_ky_nguoi.viec, tự lọc theo người).
	("chu_ky", "Chữ ký của bạn", "✍️"),
	("lich_tuan", "Lịch làm việc", "📅"),
	("chuyen_kho", "Chuyển kho", "📦"),
	("san_xuat", "Yêu cầu sản xuất", "🎂"),
	("nhap_kho", "Nhập kho", "📥"),
	("xuat_kho", "Xuất kho", "📤"),
	("kiem_ke", "Kiểm kê", "🧮"),
	("sai_kho", "Hàng nằm sai kho", "⚠️"),
	("tang_qua", "Tặng quà khách VIP", "🎁"),
	("de_nghi_chi", "Đề nghị chi", "🧾"),
	("hoan_tien", "Hoàn tiền", "💸"),
	("ho_so_tt", "Hồ sơ thanh toán", "🏦"),
	("nop_quy", "Nộp quỹ tiền mặt", "💵"),
	("hang_tang", "Đơn hàng tặng", "🎁"),
	("doi_soat_duyet", "Tệp đối soát chờ duyệt", "📨"),
	("don_mua", "Đơn mua quá hẹn, giao dư", "⚠️"),
	("goi_y", "Việc được giao", "📌"),
	# v646 Cài đặt tự động hoá: việc máy soạn sẵn (viec_tu_dong.py).
	("ke_hoach_sx", "Chốt kế hoạch sản xuất", "📋"),
	("ghi_nhan_sx", "Ghi nhận sản lượng", "✅"),
	("ycsx_thieu", "Bánh thiếu ngày mai", "🎂"),
	("gom_mua", "Gom yêu cầu mua", "🧺"),
	# v653 (#555): đợt dự chi công nợ 10 và 20 (du_chi.py).
	("du_chi", "Dự chi công nợ", "💸"),
	("hoa_don_thu", "Hoá đơn nhà cung cấp trong hộp thư", "📧"),
	# v656 (anh Việt 13/11): phiếu đề xuất công thức, bếp gửi, Khải lên mã.
	("de_xuat_ct", "Đề xuất công thức", "📝"),
	# v732 (anh Việt 07/12): đề xuất món mới, mọi tài khoản gửi, Kế toán duyệt là máy cấp mã.
	("de_xuat_mon", "Món mới", "🆕"),
	# v890 (anh Việt 17/12): giá hợp đồng sỉ thấp hơn bảng mức sàn chờ Kế toán duyệt (gia_si.viec).
	("gia_hd_si", "Giá hợp đồng sỉ chờ duyệt", "🤝"),
	# v666 (anh Việt 17/11): bài đăng gửi giám đốc duyệt; bài giám đốc trả lại cho Marketing.
	("bai_dang", "Bài đăng mạng xã hội", "📣"),
	# v949 (anh Việt 22/12/2026): brief thiết kế giao cho mình, bản chờ mình duyệt (brief_thiet_ke.viec, tự lọc theo người).
	("brief", "Brief thiết kế", "🎨"),
	# v954: việc kế hoạch marketing tới hạn, ngân sách chờ duyệt (ke_hoach_marketing.viec, tự lọc theo người).
	("ke_hoach_mkt", "Kế hoạch marketing", "🗓️"),
	# v956: quán sỉ tới hẹn liên hệ (tim_khach_si.viec, tự lọc theo người phụ trách).
	("tim_khach_si", "Tìm khách sỉ", "📞"),
	# v958: đợt giảm giá Food App (giam_gia_app.viec, tự lọc theo vai và người lập).
	("giam_gia_app", "Giảm giá Food App", "🏷️"),
	# v699 (nhân sự đợt 1a, #632): onboard nhân viên mới (onboard.viec).
	("onboard", "Onboard nhân viên mới", "🧑‍💼"),
	# v701 (nhân sự đợt 1b): hồ sơ nhân sự người mới tự hoàn thiện (ho_so_nhan_su.viec).
	("ho_so_nv", "Hồ sơ nhân sự", "🪪"),
	# v702 (nhân sự đợt 1c): đánh giá thử việc, báo Phòng Nhân sự ký hợp đồng (thu_viec.viec).
	("thu_viec", "Đánh giá thử việc", "⭐"),
	# v703 (nhân sự đợt 2): yêu cầu nghỉ, đi muộn, đổi ca, bổ sung công, ca phát sinh,
	# thiết bị chấm công chờ duyệt hoặc chờ mình đồng ý (yeu_cau_ns.viec).
	("yeu_cau_ns", "Yêu cầu nhân sự", "🗓️"),
	# v838 (anh Việt chọn hướng B 16/12/2026): máy đang hỏng, quá hạn, sắp tới hạn vệ sinh
	# (bao_tri.viec). Chỉ có dòng khi việc "bao_tri_thiet_bi" ở Cài đặt tự động hoá đang bật.
	("bao_tri", "Bảo trì máy", "🧊"),
	# v889 (anh Việt 17/12/2026): tài sản giao cho mình chờ bấm nhận; Kế toán, giám đốc thấy lần trả
	# thiếu món chưa xử lý (tai_san_ban_giao.viec, tự lọc theo người).
	("tai_san", "Tài sản bàn giao", "📷"),
	# v1344 (anh Việt 01/01/2027): nhớt, giấy tờ xe mình đang giữ; khoản xăng, sửa xe cần nhìn lại trước khi duyệt (so_xe.viec).
	("xe_giao", "Xe giao hàng", "🛵"),
	# v890: từng lần Meta trừ tiền thẻ: Marketing lập hồ sơ, kế toán duyệt (meta_tru_the.viec).
	("meta_tru_the", "Hồ sơ trừ tiền Meta", "🧾"),
	# v1019 (anh Việt 24/12/2026): phần việc Thu mua, Kế toán, Marketing trên đơn event (don_event.viec).
	("don_event", "Đơn event", "🎉"),
	# v1171 (anh Việt 28/12/2026): đánh giá Google 1 tới 3 sao chưa trả lời, vào việc của Marketing (danh_gia_google.viec).
	("danh_gia_google", "Đánh giá Google", "⭐"),
	# v1361 (anh Việt 01/01/2027: "tới bước nào của người nào thì nó phải hiện vào đúng màn cần làm của
	# người đó"): các bước chờ Kế toán, mỗi nhóm một dòng (viec_ke_toan.py).
	("kt_sao_ke", "Sao kê chưa có chứng từ", "🏧"),
	("kt_hoa_don", "Hoá đơn mua chờ ghi sổ", "🔗"),
	("kt_don_treo", "Đơn bán chờ ghi sổ", "⏳"),
	("kt_soat_tien", "Đơn cần soát tiền", "💰"),
	("kt_but_toan", "Bút toán tháng", "📒"),
)

# ====================================================== CHẾ ĐỘ GIÁM ĐỐC
#
# Anh Việt 31/08/2026: *"hiện 2 anh giám đốc đang có rất nhiều phiếu cần làm
# từ kho, thu mua,... em dọn hết dùm anh. Anh và anh Sơn chỉ có nhu cầu xem
# phiếu duyệt APP, duyệt phiếu nộp quỹ tiền mặt, duyệt hàng tặng,... những
# việc hệ trọng thôi."*
#
# Vì sao phải là một hàng rào RIÊNG chứ không phải sửa ma trận ở dưới. Vai
# cộng dồn: một người vừa là Giám đốc vừa mang vai Sales Manager hay Accounts
# Manager thì gỡ Giám đốc khỏi từng dòng ma trận vẫn không đủ, họ vẫn thấy
# việc kho qua vai kia. Nên siết ở đầu ra: ai mang vai giám đốc thì CHỈ thấy
# đúng danh sách dưới đây, bất kể còn mang vai gì.
#
# System Manager KHÔNG nằm trong tập siết. Đó là vai kỹ thuật, người giữ nó
# có thể đang cần nhìn toàn bộ để dò lỗi; siết luôn cả họ là tự bịt mắt mình.
VAI_GIAM_DOC_SIET = {"AP Giám đốc", "Giám đốc"}

# v699: vai Tuyển dụng lấy thẳng từ tuyen_dung (một nguồn; tuyen_dung không nạp
# viec_can_lam nên không vòng).
from vagabond.tuyen_dung import QUYEN_TUYEN_DUNG as QUYEN_TUYEN_DUNG_VCL  # noqa: E402
from vagabond.onboard import VAI_PNS, VAI_DUYET as VAI_DUYET_ONBOARD  # noqa: E402

# Ba việc anh Việt nêu đích danh. Thêm loại thứ tư thì thêm đúng một dòng ở
# đây, và phải là việc mà giám đốc THẬT SỰ là người quyết, không phải việc
# chỉ để xem cho biết.
VIEC_HE_TRONG = ("ho_so_tt", "nop_quy", "hang_tang", "doi_soat_duyet", "du_chi", "bai_dang", "onboard")

# Việc giao ĐÍCH DANH từ màn Việc hôm nay (#351). Không lọc theo vai mà theo
# ToDo của chính người đang đăng nhập, nên ai được giao thì người đó thấy, kể
# cả giám đốc: việc người khác giao tận tay mình là việc của mình.
VIEC_DICH_DANH = ("goi_y",)

# v701: loại việc tự lọc theo đúng người đang đăng nhập (hồ sơ của chính mình, hồ sơ
# mình là người duyệt), không theo ma trận vai. Ai cũng "thấy được" loại này; hàm gom
# chỉ trả đúng dòng của người đó.
VIEC_THEO_NGUOI = ("chu_ky", "lich_tuan", "ho_so_nv", "thu_viec", "yeu_cau_ns", "de_xuat_mon", "tai_san", "xe_giao", "brief", "ke_hoach_mkt", "tim_khach_si", "giam_gia_app")

# v701: hai loại nhân sự không cần cổng bán hàng. Tài khoản Phòng Nhân sự (người ngoài
# công ty) và người mới chưa có gói chức vụ không mang vai bán hàng, trước đây bị cổng
# chặn hoặc chỉ thấy việc giao đích danh nên không thấy việc onboard, hồ sơ của mình.
VIEC_KHONG_CAN_BAN_HANG = ("chu_ky", "lich_tuan", "onboard", "ho_so_nv", "thu_viec", "yeu_cau_ns", "de_xuat_mon", "bao_tri", "tai_san", "xe_giao", "meta_tru_the", "brief", "ke_hoach_mkt", "tim_khach_si", "giam_gia_app", "don_event", "danh_gia_google", "kt_sao_ke", "kt_hoa_don", "kt_don_treo", "kt_soat_tien", "kt_but_toan")
# v732: de_xuat_mon cũng tự lọc theo người (de_xuat_mon.viec): Kế toán thấy đề xuất chờ
# tạo mã, người đề xuất thấy phiếu của mình bị trả lại. Mọi tài khoản gửi đề xuất được
# (anh Việt 07/12/2026), nên người không mang vai bán hàng cũng phải thấy phiếu bị trả.


def la_giam_doc(vai):
	"""Người này có đang ở chế độ giám đốc không. THUẦN."""
	return bool(set(vai or []) & VAI_GIAM_DOC_SIET)

# ==================================================== MA TRẬN PHÂN LUỒNG
#
# Anh Việt chốt 20/08/2026. Mỗi loại phiếu khai rõ nhóm vai nào được thấy.
# Ai không thuộc nhóm nào thì không thấy loại đó, chấm hết.
#
# Đọc bảng này là đọc được cả chính sách, không phải lần mò trong mã.
MA_TRAN = {
	# Kho và bếp: việc hàng hoá.
	"chuyen_kho": VAI_KHO | VAI_QUAN_LY | VAI_GIAM_DOC,
	"san_xuat": VAI_KHO | VAI_GIAM_DOC,
	"nhap_kho": VAI_KHO | VAI_THU_MUA | VAI_GIAM_DOC,
	"xuat_kho": VAI_KHO | VAI_GIAM_DOC,
	# Kiểm kê chờ CHỐT SỔ là bước giá trị, nên kế toán có phần ở đây. Đây là
	# ngoại lệ DUY NHẤT cho phép kế toán thấy phiếu kho, đúng như anh Việt
	# dặn: "trừ khi có bước chờ Kế toán duyệt giá trị".
	"kiem_ke": VAI_KHO | VAI_KE_TOAN | VAI_GIAM_DOC,
	# v512: hàng nằm sai kho theo chặng (Khải 18/09/2026). Việc của bếp và
	# quản lý sản xuất, mỗi mã một dòng, mở ra màn Tồn kho theo chặng.
	# VAI_GIAM_DOC ở đây chỉ có tác dụng cho System Manager (kỹ thuật). Hai
	# vai giám đốc thật bị VAI_GIAM_DOC_SIET chặn trước ma trận, và đó là chủ
	# ý: anh Việt 31/08 chỉ muốn thấy ba việc hệ trọng. Muốn giám đốc thấy
	# việc này thì thêm "sai_kho" vào VIEC_HE_TRONG, không sửa dòng này
	# (Codex #349, 2ef823d).
	"sai_kho": VAI_KHO | {"Manufacturing Manager", "Manufacturing User"} | VAI_GIAM_DOC,
	# CRM. Tặng quà khách VIP là việc của Sales và Marketing, kho và bếp
	# KHÔNG thấy: danh sách này có số điện thoại riêng của khách VIP.
	"tang_qua": VAI_SALES | VAI_MKT | VAI_QUAN_LY | VAI_GIAM_DOC,
	# Thu mua.
	"don_mua": VAI_THU_MUA | VAI_GIAM_DOC,
	# Tiền. Kho và bếp KHÔNG thấy.
	"de_nghi_chi": VAI_THU_MUA | VAI_KE_TOAN | VAI_GIAM_DOC,
	"hoan_tien": VAI_KE_TOAN | VAI_GIAM_DOC,
	"ho_so_tt": VAI_KE_TOAN | VAI_THU_MUA | VAI_GIAM_DOC,
	# Nộp quỹ tiền mặt: người nhận tiền là kế toán hoặc giám đốc. Điểm bán
	# lập phiếu ở màn riêng của họ, không cần thấy ở đây.
	"nop_quy": VAI_KE_TOAN | VAI_GIAM_DOC,
	# Đơn hàng tặng: CHỈ giám đốc, vì cả hàng rào sinh ra để tách người tặng
	# khỏi người duyệt. Xem vagabond/hang_tang.py.
	"hang_tang": VAI_GIAM_DOC,
	# v641 (anh Việt 06/11/2026): "tệp tải tay có duyệt, đưa vào mục việc cần
	# làm của giám đốc". Tệp tải tay và thư đối tác không chữ ký số chờ giám
	# đốc duyệt mới tính là đã đối soát (doi_soat_thu.viec_duyet).
	"doi_soat_duyet": VAI_GIAM_DOC,
	# v646 Cài đặt tự động hoá (viec_tu_dong.py). Chốt kế hoạch là việc của
	# người được ra lệnh (ke_hoach_sx.QUYEN_SUA không kể giám đốc, đã siết ở
	# trên); ghi nhận sản lượng là việc của cả tổ bếp; bánh thiếu là của Sales.
	"ke_hoach_sx": {"Manufacturing Manager"} | VAI_GIAM_DOC,
	"ghi_nhan_sx": {"Manufacturing Manager", "Manufacturing User", "Bếp phó"} | VAI_GIAM_DOC,
	"ycsx_thieu": VAI_SALES | VAI_GIAM_DOC,
	# v646 Thu mua (anh Việt 09/11/2026): gom yêu cầu mua là việc của thu mua;
	"gom_mua": VAI_THU_MUA | VAI_GIAM_DOC,
	# v653 (#555): thu mua thương lượng, kế toán soát, giám đốc duyệt cả đợt.
	"du_chi": VAI_THU_MUA | VAI_KE_TOAN | VAI_GIAM_DOC,
	"hoa_don_thu": VAI_THU_MUA | VAI_KE_TOAN,
	# v656: Khải (quản lý công thức) và bếp trưởng lên mã; người lập thấy phiếu bị trả lại.
	"de_xuat_ct": {"Manufacturing Manager", "Manufacturing User", "Bếp phó", "Quầy Bar", "VGB - Quản lý công thức"} | VAI_GIAM_DOC,
	# v890: Kế toán duyệt giá hợp đồng sỉ thấp hơn mức sàn; giám đốc không duyệt (anh Việt 17/12/2026).
	"gia_hd_si": set(VAI_KE_TOAN),
	# v666: giám đốc thấy bài chờ mình duyệt; Marketing thấy bài giám đốc trả lại (bai_dang.viec).
	"bai_dang": VAI_MKT | VAI_GIAM_DOC | {"Giám đốc", "AP Giám đốc"},
	# v699: Kế toán, giám đốc duyệt và gửi; Phòng Nhân sự duyệt; quản lý tuyển dụng
	# thấy phiếu bị trả lại. onboard.viec lọc tiếp theo đúng bước của người xem.
	"onboard": set(VAI_DUYET_ONBOARD) | {VAI_PNS} | set(QUYEN_TUYEN_DUNG_VCL),
	# v838: Kho vệ sinh, gọi thợ; quản lý cửa hàng, quản lý bếp đôn đốc máy ở chỗ mình.
	# Hai vai giám đốc không thấy (chế độ giám đốc): quá lâu thì tin Zalo bậc 2 lên Ban giám đốc.
	"bao_tri": VAI_KHO | VAI_QUAN_LY | {"Manufacturing Manager"} | VAI_GIAM_DOC,
	# v890: Marketing lập, kế toán duyệt (anh Việt 16/12/2026: không cần giám đốc).
	"meta_tru_the": VAI_MKT | {"AP Kiểm soát (FIN)", "Accounts Manager", "System Manager"},
	# v1019: đơn event tự lọc theo bộ phận của người xem (don_event.viec).
	"don_event": VAI_THU_MUA | VAI_KE_TOAN | VAI_MKT,
	# v1171: quản lý cửa hàng, giám đốc đã có chuông; việc trả lời là của Marketing.
	"danh_gia_google": set(VAI_MKT),
	# v1361: đúng người GHI SỔ. Chỉ vai Kiểm soát, không dùng cả VAI_KE_TOAN: quản lý bếp cũng mang
	# Accounts Manager để xem giá vốn, việc ghi sổ không phải của họ.
	"kt_sao_ke": {"AP Kiểm soát (FIN)"},
	"kt_hoa_don": {"AP Kiểm soát (FIN)"},
	"kt_don_treo": {"AP Kiểm soát (FIN)"},
	"kt_soat_tien": {"AP Kiểm soát (FIN)"},
	"kt_but_toan": {"AP Kiểm soát (FIN)"},
}


def vai_cua(nguoi=None):
	return set(frappe.get_roles(nguoi or frappe.session.user))


def thay_duoc(loai, vai):
	"""Người mang bộ vai này có thấy loại phiếu kia không. THUẦN.

	Vai không nằm trong ma trận thì KHÔNG thấy. Mặc định là đóng chứ không
	phải mở: thêm một loại phiếu mới mà quên khai vai thì nó ẩn với mọi
	người, chứ không hiện ra với cả tiệm.
	"""
	if loai in VIEC_DICH_DANH or loai in VIEC_THEO_NGUOI:
		return True
	can = MA_TRAN.get(loai)
	if not can:
		return False
	# Chế độ giám đốc: siết trước cả ma trận. Xem VIEC_HE_TRONG ở trên.
	if la_giam_doc(vai) and loai not in VIEC_HE_TRONG:
		return False
	return bool(set(vai or []) & can)


def _tre(ngay):
	"""Quá hẹn chưa. THUẦN."""
	if not ngay:
		return False
	try:
		return getdate(ngay) < getdate(nowdate())
	except Exception:
		return False


# ------------------------------------------------------- người này giữ kho nào
def _kho_cua(nguoi=None):
	"""Kho mà người này phụ trách. Rỗng nghĩa là không giữ kho nào.

	Đọc từ ĐÚNG trường màn hình cũ đã đọc (`custom_kho_phu_trach` trên User,
	là chuỗi các kho cách nhau bằng dấu phẩy), để không đẻ ra luật thứ hai.
	"""
	try:
		v = frappe.db.get_value("User", nguoi or frappe.session.user, "custom_kho_phu_trach")
		return [x.strip() for x in str(v or "").split(",") if x.strip()]
	except Exception:
		return []


def _bo_phan(nguoi=None):
	"""Bộ phận của người này, cũng đọc đúng trường màn hình cũ đọc."""
	try:
		u = frappe.db.get_value(
			"User", nguoi or frappe.session.user,
			["custom_phong_ban", "custom_bo_phan"], as_dict=True,
		) or {}
		return (u.get("custom_phong_ban") or u.get("custom_bo_phan") or "").strip()
	except Exception:
		return ""


# ======================================================== các nguồn việc
#
# Mỗi hàm trả về danh sách việc của MỘT loại phiếu. Hàm nào lỗi thì bỏ qua
# loại đó chứ không làm sập cả màn: người ta mở màn Việc cần làm là để làm
# việc, mất một nhóm còn hơn trắng màn hình.


def _viec_chuyen_kho(vai, kho):
	from vagabond import phieu_xin

	return phieu_xin.viec(kho, frappe.session.user)


def _viec_san_xuat(vai, bo_phan):
	if not bo_phan or not bo_phan.startswith("Bếp"):
		return []
	ra = []
	for x in frappe.get_all(
		"Material Request",
		filters={
			"material_request_type": "Manufacture", "docstatus": 1,
			"status": ["in", ["Pending", "Partially Ordered"]],
			"custom_bep_nhan": bo_phan,
		},
		fields=["name", "schedule_date", "bo_phan_yeu_cau"],
		order_by="schedule_date asc", limit_page_length=60,
	):
		ra.append({
			"loai": "san_xuat", "ma": x["name"], "nhom": "Bếp bạn phải làm",
			"phu": x.get("bo_phan_yeu_cau") or "", "ngay": str(x.get("schedule_date") or ""),
			"tt": "tre_hen" if _tre(x.get("schedule_date")) else "cho_lam",
		})
	return ra


def dong_sai_kho(x, vai, kho):
	"""Một dòng việc "sai kho" từ một dòng của ton_theo_chang. THUẦN.

	Codex #349 vòng 5: người giữ kho (VAI_KHO, không phải thu mua hay giám
	đốc) chỉ thấy các kho sai thuộc kho mình phụ trách, cùng luật với phiếu
	nhập kho; và mỗi kho sai ghi kèm kho đích CỦA NÓ, không lấy kho đích của
	kho đầu tiên cho cả dòng. Không còn kho sai nào thuộc mình thì trả None.
	"""
	cac = [k for k in x.get("kho") or [] if k.get("sai")]
	# Codex vong 6: nguoi giu kho ma CHUA khai kho nao thi khong co viec sai
	# kho, khong phai thay het (kho rong van loc).
	if (vai & VAI_KHO) and not (vai & (VAI_THU_MUA | VAI_GIAM_DOC)):
		cac = [k for k in cac if k.get("kho") in (kho or [])]
	if not cac:
		return None
	cap = "; ".join("%s -> %s" % (k.get("kho"), k.get("kho_dung") or x.get("kho_dung") or "?") for k in cac)
	return {
		"loai": "sai_kho", "ma": x["ma"], "nhom": "Chuyển về đúng kho",
		"phu": "%s · %s" % (x.get("ten") or x["ma"], cap),
		"ngay": "", "tt": "cho_lam", "ten": x.get("ten") or "",
	}


def _viec_sai_kho(vai, bo_phan, kho=None):
	"""Mỗi mã đang nằm sai kho theo chặng là một việc (v512)."""
	from vagabond import ton_chang

	bep = None
	if bo_phan and bo_phan.startswith("Bếp"):
		bep = ksx.bep_tu_chuoi(bo_phan)
	# Codex vong 7: lay du danh sach sai kho roi moi loc theo kho minh giu,
	# khong cat 60 dong truoc khi loc keo dong cua kho minh bi rot. Hang sai
	# kho chi vai chuc ma, 1000 la du rong; cat 60 SAU khi loc.
	d = ton_chang.ton_theo_chang(bep=bep, chang=ton_chang.SAI_KHO, gioi_han=1000)
	ra = []
	for x in d.get("ds") or []:
		r = dong_sai_kho(x, set(vai or []), kho or [])
		if r:
			ra.append(r)
	return ra[:60]


def _viec_nhap_kho(vai, kho):
	from vagabond import nhan_du

	ra = []
	ds = frappe.get_all(
		"Purchase Receipt", filters=dict({"docstatus": 0}, **({"vgb_huy": ["!=", 1]} if nhan_du.co_o("Purchase Receipt", "vgb_huy") else {})),
		fields=["name", "supplier_name", "posting_date", "set_warehouse"],
		order_by="posting_date asc", limit_page_length=0,
	)
	het = nhan_du.phieu_het_don([x["name"] for x in ds])
	for x in ds:
		if x["name"] in het:
			continue
		# Lọc theo kho mình giữ. Bản cũ KHÔNG có dòng này, nên ai mở màn
		# cũng thấy toàn bộ phiếu nhập nháp của cả tiệm - đúng chỗ anh Việt
		# kêu. Người giữ kho thì thấy kho mình; thu mua và giám đốc thấy hết.
		if kho and (vai & VAI_KHO) and not (vai & (VAI_THU_MUA | VAI_GIAM_DOC)):
			if x.get("set_warehouse") and x["set_warehouse"] not in kho:
				continue
		ra.append({
			"loai": "nhap_kho", "ma": x["name"], "nhom": "Phiếu nhập kho chờ đếm hàng",
			"phu": x.get("supplier_name") or "", "ngay": str(x.get("posting_date") or ""),
			"tt": "cho_nhan",
		})
	return ra


def _viec_xuat_kho(vai, kho, nguoi):
	ra = []
	# v1171: lọc phiếu của mình NGAY trong câu đọc, bỏ phiếu đã huỷ. Trước đây cắt 60 phiếu mới nhất
	# của cả tiệm rồi mới lọc, nên phiếu chờ lâu rơi khỏi việc của mọi người.
	for x in frappe.get_all(
		"Stock Entry",
		filters={"docstatus": 0, "vgb_huy": 0, "purpose": ["in", ["Material Transfer", "Material Issue"]]},
		or_filters=[["owner", "=", nguoi]] + ([["from_warehouse", "in", list(kho)]] if kho else []),
		fields=["name", "from_warehouse", "to_warehouse", "posting_date", "owner"],
		order_by="creation asc", limit_page_length=0,
	):
		ra.append({
			"loai": "xuat_kho", "ma": x["name"], "nhom": "Phiếu xuất nháp chờ ghi sổ",
			"phu": "%s → %s" % (x.get("from_warehouse") or "", x.get("to_warehouse") or ""),
			"ngay": str(x.get("posting_date") or ""), "tt": "ban_nhap",
		})
	return ra


def _viec_kiem_ke(vai):
	ra = []
	for x in frappe.get_all(
		"Phieu Kiem Ke", filters={"trang_thai": "Chờ duyệt"},
		fields=["name", "kho", "ngay_kiem"], order_by="ngay_kiem asc", limit_page_length=40,
	):
		ra.append({
			"loai": "kiem_ke", "ma": x["name"], "nhom": "Phiếu kiểm kê chờ chốt sổ",
			"phu": x.get("kho") or "", "ngay": str(x.get("ngay_kiem") or ""), "tt": "cho_duyet",
		})
	return ra


def _viec_de_nghi_chi(vai):
	"""Đề nghị chi, CHỈ những bước đúng vai người đang xem.

	Thu mua thấy bước chờ mua hàng duyệt. Kế toán thấy bước chờ kế toán.
	Giám đốc thấy bước chờ giám đốc. Không ai phải lội qua bước của người
	khác.
	"""
	from vagabond import de_nghi_chi as dn, luong_kin

	buoc = []
	if vai & VAI_THU_MUA or vai & VAI_GIAM_DOC:
		buoc.append(dn.TT_CHO_DUYET)
	if vai & VAI_GIAM_DOC:
		buoc.append(dn.TT_CHO_GIAM_DOC)
	if vai & VAI_KE_TOAN or vai & VAI_GIAM_DOC:
		buoc.append(dn.TT_CHO_KE_TOAN)
	if not buoc:
		return []
	ra = []
	for x in frappe.get_all(
		dn.DT, filters=luong_kin.bo_kin({"trang_thai": ["in", buoc]}, ca_cua_minh=True),
		fields=["name", "ten_khoan_chi", "tong_tien", "so_tien", "trang_thai", "ngay_can_tt"],
		order_by="ngay_can_tt asc", limit_page_length=60,
	):
		ra.append({
			"loai": "de_nghi_chi", "ma": x["name"],
			"nhom": dn.NHAN_TRANG_THAI.get(x["trang_thai"]) or x["trang_thai"],
			"phu": x.get("ten_khoan_chi") or "",
			"tien": float(x.get("tong_tien") or x.get("so_tien") or 0),
			"ngay": str(x.get("ngay_can_tt") or ""),
			# v1361: khoản chi không gắn "trễ hẹn" (anh Việt 01/01/2027: trả trước trả sau tuỳ tiền, kế toán sắp xếp).
			"tt": "cho_duyet",
		})
	return ra


def _viec_hoan_tien(vai):
	from vagabond import hoan_tien as ht

	ra = []
	for x in frappe.get_all(
		ht.DT, filters={"trang_thai": ["in", ["Cho chi", "Da doi soat"]]},
		fields=["name", "khach", "so_tien", "trang_thai", "creation"],
		order_by="creation asc", limit_page_length=60,
	):
		ra.append({
			"loai": "hoan_tien", "ma": x["name"],
			"nhom": "Phiếu hoàn tiền chờ chi" if x["trang_thai"] == "Cho chi"
			else "Phiếu hoàn tiền chờ kết thúc",
			"phu": x.get("khach") or "", "tien": float(x.get("so_tien") or 0),
			"ngay": str(x.get("creation") or "")[:10],
			"tt": "cho_chi" if x["trang_thai"] == "Cho chi" else "cho_ket_thuc",
		})
	return ra


def _viec_don_mua(vai):
	ra = []
	for x in frappe.get_all(
		"Purchase Order",
		filters={
			"docstatus": 1, "status": ["not in", ["Closed", "Completed"]],
			"schedule_date": ["<", nowdate()],
		},
		fields=["name", "supplier_name", "schedule_date", "trang_thai_pnk"],
		order_by="schedule_date asc", limit_page_length=30,
	):
		if (x.get("trang_thai_pnk") or "") == "Đã nhập đủ":
			continue
		ra.append({
			"loai": "don_mua", "ma": x["name"], "nhom": "Đơn mua quá hẹn chưa nhập đủ",
			"phu": x.get("supplier_name") or "", "ngay": str(x.get("schedule_date") or ""),
			"tt": "qua_han",
		})
	# v1053: phần nhà cung cấp giao dư, Thu mua bấm nhập kho hoặc trả lại.
	from vagabond import nhan_du

	for x in nhan_du.cho_duyet():
		ra.append({
			"loai": "don_mua", "ma": x["name"], "nhom": "Hàng giao dư chờ duyệt",
			"phu": x.get("supplier_name") or "", "ngay": str(x.get("transaction_date") or ""),
			"tt": "cho_duyet",
		})
	return ra


def _viec_tang_qua(vai, nguoi):
	"""Phiếu tặng quà khách VIP đang chờ người này.

	Gom theo ĐÚNG hai trục trạng thái, thành hai nhóm việc riêng: chưa ai
	gọi, và đã gọi rồi mà quà chưa đi. Hai trục chạy độc lập nên KHÔNG có
	luật "phải liên hệ xong mới được tặng" - dữ liệu thật đã có dòng tặng
	rồi mà chưa từng liên hệ, và ngược lại.

	Chỉ lấy phiếu của đợt ĐANG CHẠY. Đợt đã đóng mà còn hiện lên là mỗi mùa
	sau lại đội thêm một lớp việc chết không ai dọn. v839: đợt quên đóng,
	quá ngày kết thúc hơn 7 ngày, chỉ còn một dòng nhắc đóng đợt
	(viec_tang_qua_thuan.gom).
	"""
	from vagabond.tang_qua import DT, DT_DOT
	from vagabond import viec_tang_qua_thuan as vtq

	dang_chay = frappe.get_all(
		DT_DOT, filters={"trang_thai_dot": ["!=", "Da dong"]},
		fields=["name", "ten_dot", "den_ngay"], limit_page_length=0)
	if not dang_chay:
		return []
	dot = {d["name"]: {"ten_dot": d["ten_dot"], "den_ngay": d["den_ngay"]} for d in dang_chay}

	# Ai thấy được gì. Theo quyết định anh Việt chốt 25/08/2026 cho câu hỏi
	# khách lẻ không gán người phụ trách: phiếu VÔ CHỦ dồn về Sales Manager
	# chứ không rơi vào khoảng không.
	rong_tam_mat = bool(vai & (VAI_QUAN_LY | VAI_GIAM_DOC))

	# v839 (H8 loại 2): đọc HẾT phiếu của các đợt chưa đóng. Trần 200 cũ cắt mất phiếu khi
	# đợt lớn, và đợt quên đóng chiếm chỗ của đợt đang chạy.
	phieu = frappe.get_all(
		DT,
		filters={"dot": ["in", list(dot)], "huy": 0},
		fields=["name", "dot", "ten_khach", "don_vi", "phan_loai",
			"khach_cua", "nguoi_lam", "bo_phan_lam",
			"tt_tang", "tt_lien_he", "canh_bao_sdt"],
		order_by="modified asc", limit_page_length=0,
	)
	return vtq.gom(phieu, dot, nowdate(), nguoi, rong_tam_mat)


# v1310 (anh Việt 31/12/2026: "Kế toán duyệt mà cũng báo anh làm gì"): dòng nào đang tới lượt người KHÁC bấm thì nơi
# sinh dòng ghi ô `ben_cho` là tên bên đó; không có ô này là việc của chính người xem. Khối Anh cần quyết của Hôm nay của
# giám đốc đọc ô này (hom_nay_gd_thuan.tach_luot), từ v1374 màn Việc cần làm của giám đốc cũng đọc (tach_cho_giam_doc).
KE_TOAN, THU_MUA = "Kế toán", "Thu mua"


def tach_cho_giam_doc(ds, vai):
	"""(việc hiện ra, việc đang chờ bên khác) của người đang xem.

	Anh Việt 01/01/2027: "Mấy phiếu này là anh đã duyệt hết rồi mà sao nó vẫn nằm ở trong cái màn việc cần làm của anh".
	Giám đốc mang cả vai kế toán nên thấy luôn bước chờ kế toán kiểm, chờ chuyển tiền. Ở chế độ giám đốc chỉ giữ việc tới
	lượt giám đốc, cùng một luật với khối Anh cần quyết. Người khác giữ nguyên."""
	if not la_giam_doc(vai):
		return ds, []
	from vagabond import hom_nay_gd as G
	from vagabond import hom_nay_gd_thuan as T

	ds = T.don_nhan_su(ds, G._dem_don_ns(ds))
	return T.tach_luot(ds)[0], [x for x in ds if str(x.get("ben_cho") or "").strip()]


def ben_cho_ho_so(trang_thai, nguoi_tao="", nguoi=""):
	"""THUẦN: hồ sơ thanh toán ở bước này đang chờ bên nào. Rỗng: chờ giám đốc, hoặc bản nháp của chính người xem."""
	from vagabond import ho_so_tt as hs

	if trang_thai == hs.TT_NHAP:
		return "" if nguoi_tao and nguoi_tao == nguoi else THU_MUA
	return KE_TOAN if trang_thai in (hs.TT_CHO_FIN, hs.TT_DA_DUYET) else ""


def _viec_ho_so_tt(vai):
	"""Hồ sơ thanh toán, CHỈ những bước đúng vai người đang xem.

	TRẢ NỢ (20/08/2026). Cách chia bước chép nguyên nếp
	`_viec_de_nghi_chi`: thu mua thấy bản nháp mình còn treo, kế toán thấy
	bước chờ kế toán và bước đã duyệt chờ chuyển tiền, giám đốc thấy bước
	chờ giám đốc. Không ai phải lội qua bước của người khác.
	"""
	from vagabond import ho_so_tt as hs

	buoc = []
	if vai & VAI_THU_MUA or vai & VAI_GIAM_DOC:
		buoc.append(hs.TT_NHAP)
	if vai & VAI_KE_TOAN or vai & VAI_GIAM_DOC:
		buoc.append(hs.TT_CHO_FIN)
		buoc.append(hs.TT_DA_DUYET)
	if vai & VAI_GIAM_DOC:
		buoc.append(hs.TT_CHO_GD)
	if not buoc:
		return []

	ra = []
	for x in frappe.get_all(
		"Vagabond Ho So TT",
		filters={"trang_thai": ["in", buoc]},
		fields=[
			"name", "trang_thai", "ten_ncc", "ten_nguoi_ung",
			"tong_tien", "con_lai", "han_tra_som_nhat", "nguoi_tao",
		],
		order_by="han_tra_som_nhat asc", limit_page_length=0,  # v1310: khối của giám đốc báo hết việc theo danh sách này
	):
		# HAI o khac nhau, dung lan.
		#
		# `buoc` la viec dang nam o khau nao, thuan tuy theo trang thai.
		# `tt` la mau bay tren man Viec can lam. v1361: khoan chi khong con mang
		# `tre_hen` (anh Viet 01/01/2027), qua han chi con la ngay ghi tren dong.
		#
		# Truoc 03/09/2026 chi co mot o `tt`, va o rong cua man Duyet phieu
		# chi dem "co bao nhieu ho so cho toi" bang cach loc `tt == cho_duyet`.
		# He qua: ho so nao qua han la mang nhan `tre_hen` va bi dem SOT.
		# Chi Dung mo man Duyet phieu chi thay dau tich xanh "khong co phieu
		# nao can xu ly", trong khi ben man Ho so thanh toan dang co tam bo
		# cho chi chuyen tien, trong do vai bo qua han tu 12/08. Viec cang
		# tre thi cang de bi giau di - dung nguoc.
		buoc = (
			"cho_chi" if x["trang_thai"] == hs.TT_DA_DUYET
			else ("ban_nhap" if x["trang_thai"] == hs.TT_NHAP else "cho_duyet")
		)
		ra.append({
			# v714: nói rõ đây KHÔNG phải phiếu chi. Từ 01/12/2026 hồ sơ và phiếu chi dùng chung
			# dãy mã APP-yymmdd-nnnnnn, app không còn đoán được loại theo dạng mã.
			"phieu_chi": 0,
			"loai": "ho_so_tt", "ma": x["name"],
			"nhom": hs.NHAN.get(x["trang_thai"]) or x["trang_thai"],
			"phu": x.get("ten_ncc") or x.get("ten_nguoi_ung") or "",
			"tien": float(x.get("con_lai") if x.get("con_lai") is not None else (x.get("tong_tien") or 0)),
			"ngay": str(x.get("han_tra_som_nhat") or ""),
			"buoc": buoc,
			"tt": buoc,
			"ben_cho": ben_cho_ho_so(x["trang_thai"], x.get("nguoi_tao"), frappe.session.user),
		})

	# PHIEU TRA TRUOC cung nam o hang doi nay.
	#
	# No la Payment Entry chu khong phai ho so thanh toan, nhung nguoi phai
	# dung tay vao thi van la ke toan roi giam doc, dung hai buoc ay. De no
	# ngoai danh sach viec can lam thi phieu nam cho khong ai biet: phieu
	# APP-26-08-713 lap 28/08 nam khong ai cham toi 03/09.
	ra.extend(_viec_tra_truoc(vai))
	if vai & VAI_KE_TOAN:
		ra.extend(_viec_lo_thieu_unc())
	return ra


def _viec_lo_thieu_unc():
	"""Lô chi MB tiền đã ra mà thiếu UNC (anh Việt 29/12/2026). Mở thẳng lô; đủ UNC thì tự mất.
	`lo_chi` 1: `ma` là mã lô, không phải mã hồ sơ, app đọc ô này trước khi chọn màn."""
	from vagabond import lo_chi

	return [{
		"phieu_chi": 0, "lo_chi": 1, "loai": "ho_so_tt", "ma": x["ma"], "nhom": "Lô chi MB thiếu UNC", "ben_cho": KE_TOAN,
		"phu": "Thiếu %d/%d tờ UNC, tải tệp zip từ BIZ MBBank" % (x["thieu"], x["so_dong"]),
		"tien": x["tien"], "ngay": x["ngay"], "buoc": "cho_chi", "tt": "cho_chi",
	} for x in lo_chi.viec_thieu_unc()]


def _viec_tra_truoc(vai):
	"""Phiếu trả trước cho nhà cung cấp đang chờ đúng bước của người xem."""
	from vagabond import tra_truoc as tt

	buoc = []
	if vai & VAI_KE_TOAN or vai & VAI_GIAM_DOC:
		buoc.append(tt.TT_CHO_FIN)
		# v1211: giám đốc duyệt xong thì còn việc chuyển tiền, đính uỷ nhiệm chi, xác nhận. Hồ sơ
		# thanh toán ở bước này vẫn nằm trong danh sách, phiếu trả trước thì biến mất.
		buoc.append(tt.TT_DA_DUYET_CHI)
	if vai & VAI_GIAM_DOC:
		buoc.append(tt.TT_CHO_GD)
	if not buoc:
		return []

	ra = []
	for o in tt.gom_phieu(so_ngay=180):
		if o.get("buoc_phieu_chi") not in buoc:
			continue
		b = "cho_chi" if o.get("buoc_phieu_chi") == tt.TT_DA_DUYET_CHI else "cho_duyet"
		ra.append({
			# `phieu_chi` la o SONG CON, khong phai o trang tri.
			#
			# Dong nay mang `loai` la "ho_so_tt" de nam dung nhom tren man
			# Viec can lam, nhung `ma` cua no la ten mot PAYMENT ENTRY
			# (APP-26-08-534, dau GACH), khong phai ma mot Ho so TT
			# (APP.26.08.027, dau CHAM). Hai doctype khac nhau, hai man
			# chi tiet khac nhau. Bam mo bang man Ho so TT thi may chu tra
			# "Khong tim thay Vagabond Ho So TT APP-26-08-534" - anh Viet
			# gap dung cau do ngay 04/09/2026 khi vao duyet.
			#
			# Man Ho so thanh toan da co o tuong duong (`data-hspc`) tu
			# v408 va mo dung, chi rieng man Viec can lam la chua co. Nen
			# o nay phai di kem, va app phai doc no truoc khi chon man.
			"phieu_chi": 1,
			"loai": "ho_so_tt", "ma": o["name"],
			"nhom": "Trả trước NCC · %s" % o.get("buoc_phieu_chi"),
			"phu": o.get("ten_ncc") or "",
			"tien": float(o.get("tong_tien") or 0),
			"ngay": str(o.get("ngay") or ""),
			"buoc": b,
			"ben_cho": "" if o.get("buoc_phieu_chi") == tt.TT_CHO_GD else KE_TOAN,
			"tt": b,
		})
	return ra


def _viec_nop_quy(vai):
	"""Phiếu nộp quỹ tiền mặt đang chờ người nhận ký.

	Điểm bán đã đếm tiền, đã ký bên giao, và tiền đang nằm chờ. Bên nhận
	chưa ký thì tiền chưa vào quỹ trên sổ, mà thực tế nó đã rời quầy - đó là
	khoảng hở duy nhất của cả luồng, nên nó phải nằm ngay trên màn này.
	"""
	from vagabond import nop_quy as nq

	ra = []
	for x in frappe.get_all(
		"Vagabond Nop Quy",
		filters={"trang_thai": nq.TT_CHO_KY},
		fields=["name", "ngay", "ten_diem_ban", "tong_thuc_nhan",
			"ten_nguoi_giao", "lech", "nguoi_nhan_du_kien"],
		order_by="ngay asc", limit_page_length=0,
	):
		ra.append({
			"loai": "nop_quy", "ma": x["name"],
			# Điểm bán đã ghi giao cho ai thì chờ đúng người đó ký; bỏ trống thì Kế toán nhận.
			"ben_cho": "" if x.get("nguoi_nhan_du_kien") == frappe.session.user else "Người nhận tiền" if x.get("nguoi_nhan_du_kien") else KE_TOAN,
			"nhom": "Chờ ký nhận tiền",
			"phu": "%s · %s giao" % (x.get("ten_diem_ban") or "",
				x.get("ten_nguoi_giao") or ""),
			"tien": float(x.get("tong_thuc_nhan") or 0),
			"ngay": str(x.get("ngay") or ""),
			"tt": "tre_hen" if _tre(x.get("ngay")) else "cho_nhan",
		})
	return ra


def _viec_hang_tang(vai):
	"""Đơn hàng tặng đang chờ giám đốc duyệt.

	Đơn chưa duyệt là đơn CHƯA VÀO SỔ. Để lâu thì cuối tháng chốt sổ thiếu,
	nên phiếu treo quá hạn được đánh dấu trễ hẹn như mọi việc khác.
	"""
	from vagabond import hang_tang as ht

	ra = []
	# v1183: đơn người lập chưa khai xong chưa phải việc của giám đốc.
	for x in ht.don_cho_giam_doc(["creation", "posting_date", "customer_name", "grand_total",
			"custom_pancake_display_id"]):
		so_ngay, keu = ht.cho_bao_lau(ht.TT_CHO, x.get("creation"))
		ra.append({
			"loai": "hang_tang", "ma": x["name"],
			"nhom": "Chờ giám đốc duyệt",
			# Còn ở bậc quản lý duyệt tại quầy thì chưa tới lượt giám đốc, trừ khi chính người xem là quản lý được xin.
			"ben_cho": "Quản lý tại quầy" if ht.chuoi(x.get("vgb_tang_ql_tt")) == ht.QL_CHO and x.get("vgb_tang_ql") != frappe.session.user else "",
			"phu": "%s · %s" % (
				x.get("customer_name") or "Khách lẻ",
				ht.NHAN_LOAI.get((x.get("vgb_tang_loai") or "").strip(), "Chưa chọn loại"),
			),
			"tien": float(x.get("grand_total") or 0),
			"ngay": str(x.get("posting_date") or ""),
			"tt": "qua_han" if keu else "cho_duyet",
		})
	return ra


def _viec_doi_soat_duyet():
	"""Tệp đối soát tải tay hay thư không chữ ký chờ giám đốc duyệt (v641)."""
	from vagabond import doi_soat_thu

	return doi_soat_thu.viec_duyet()


def _vtd():
	"""v646: nguồn việc máy soạn sẵn nằm ở viec_tu_dong.py, nạp trong thân hàm."""
	from vagabond import viec_tu_dong

	return viec_tu_dong


def _viec_ke_hoach_sx():
	"""v646: kế hoạch hôm nay còn món chưa có lệnh, việc Chốt kế hoạch của bếp trưởng."""
	return _vtd().viec_ke_hoach()


def _viec_ghi_nhan_sx(bo_phan):
	"""v646: từ giờ chạy, lệnh hôm nay chưa ghi số làm ra (lọc theo bếp của người xem)."""
	return _vtd().viec_ghi_nhan(bo_phan)


def _viec_ycsx_thieu():
	"""v646: từ giờ chạy, món khách đặt ngày mai còn thiếu, việc của Sales."""
	return _vtd().viec_ycsx_thieu()


def _viec_gom_mua():
	"""v646: từ giờ chạy, yêu cầu mua các bộ phận đã gửi mà thu mua chưa gom."""
	return _vtd().viec_gom_mua()


def _viec_hoa_don_thu(vai):
	"""v653 (#555 phần E): hoá đơn trong hộp thư hoadon@ máy chưa tự đính được."""
	from vagabond import hoa_don_thu

	return hoa_don_thu.viec(set(vai))


def _viec_de_xuat_ct(vai):
	"""v656: phiếu đề xuất công thức đúng bước của người xem (de_xuat_cong_thuc.viec)."""
	from vagabond import de_xuat_cong_thuc
	return de_xuat_cong_thuc.viec(set(vai))


def _viec_de_xuat_mon(nguoi, vai):
	"""v732: đề xuất món mới đúng bước của người xem (de_xuat_mon.viec)."""
	from vagabond import de_xuat_mon
	return de_xuat_mon.viec(set(vai), nguoi)


def _viec_gia_hd_si(vai):
	"""v890: giá hợp đồng sỉ chờ Kế toán duyệt (gia_si.viec)."""
	from vagabond import gia_si
	return gia_si.viec(set(vai))


def _viec_onboard(vai):
	"""v699: phiếu onboard đúng bước của người xem (onboard.viec)."""
	from vagabond import onboard
	return onboard.viec(set(vai))


def _viec_ho_so_nv(nguoi, vai):
	"""v701: hồ sơ nhân sự của chính người xem, hoặc hồ sơ họ duyệt (ho_so_nhan_su.viec)."""
	from vagabond import ho_so_nhan_su
	return ho_so_nhan_su.viec(nguoi, set(vai))


def _viec_thu_viec(nguoi, vai):
	"""v702: phiếu đánh giá thử việc đúng bước của người xem (thu_viec.viec)."""
	from vagabond import thu_viec
	return thu_viec.viec(nguoi, set(vai))


def _viec_yeu_cau_ns(nguoi, vai):
	"""v703: yêu cầu nhân sự chờ mình duyệt hoặc chờ mình đồng ý (yeu_cau_ns.viec)."""
	from vagabond import yeu_cau_ns
	return yeu_cau_ns.viec(nguoi, set(vai))


def _viec_lich_tuan():
	"""v1008: lịch tuần đã gửi mà mình chưa mở xem (cham_cong.viec_lich_moi)."""
	from vagabond import cham_cong
	return cham_cong.viec_lich_moi()


def _viec_meta_tru_the(vai):
	"""v890: lần Meta trừ tiền chưa lập hồ sơ, hồ sơ bị trả lại, hồ sơ chờ kế toán duyệt."""
	from vagabond import meta_tru_the
	return meta_tru_the.viec(set(vai))


def _viec_don_event(nguoi, vai):
	"""v1019: đơn event còn phần việc của bộ phận người xem (don_event.viec)."""
	from vagabond import don_event
	return don_event.viec(nguoi, set(vai))


def _viec_chu_ky(nguoi):
	"""v1329: người lập, duyệt giấy tờ chưa có chữ ký trên app (chu_ky_nguoi.viec)."""
	from vagabond import chu_ky_nguoi
	return chu_ky_nguoi.viec(nguoi)


def _viec_bao_tri(vai):
	"""v838: máy đang hỏng, quá hạn, sắp tới hạn vệ sinh (bao_tri.viec)."""
	from vagabond import bao_tri
	return bao_tri.viec(set(vai))


def _viec_tai_san(nguoi, vai):
	"""v889: tài sản chờ mình bấm nhận; lần trả thiếu món chờ Kế toán, giám đốc (tai_san_ban_giao.viec)."""
	from vagabond import tai_san_ban_giao
	return tai_san_ban_giao.viec(nguoi, set(vai))


def _viec_xe_giao(nguoi, vai):
	"""v1344: hạn nhớt, giấy tờ của xe mình giữ; khoản khai cần nhìn lại của Thu mua, Kế toán (so_xe.viec)."""
	from vagabond import so_xe
	return so_xe.viec(nguoi, set(vai))


def _co_viec_xe(nguoi):
	from vagabond import so_xe
	return so_xe.co_viec(nguoi)


def _co_viec_tai_san(nguoi, vai):
	"""v889: người không mang vai bán hàng (Marketing nhận máy ảnh) vẫn vào Việc cần làm để bấm nhận."""
	try:
		from vagabond import tai_san_ban_giao as ts
		return bool(frappe.db.exists(ts.DT, {"nguoi_nhan": nguoi, "trang_thai": ts.CHO})) or ts.la_kt_gd(set(vai))
	except Exception:
		frappe.log_error(frappe.get_traceback(), "viec_can_lam: co viec tai san")
		return False


def _co_viec_nhan_su(nguoi, vai):
	"""v701: người không mang vai bán hàng vẫn vào được khi có việc nhân sự (THUẦN phần vai,
	phần hồ sơ đọc một dòng)."""
	if thay_duoc("onboard", vai):
		return True
	try:
		from vagabond import ho_so_nhan_su as hs
		if hs.xem_duoc(vai, False) or frappe.db.exists(hs.DT, {"nguoi_dung": nguoi}):
			return True
		# v702: trưởng bộ phận có phiếu đánh giá thử việc của mình.
		from vagabond import thu_viec
		if thu_viec.co_viec(nguoi, vai):
			return True
		# v732: Kế toán nhận đề xuất món mới, hoặc người đề xuất có phiếu bị trả lại.
		from vagabond import de_xuat_mon
		if de_xuat_mon.co_viec(nguoi, vai):
			return True
		# v703: người phụ trách bộ phận, phụ trách quầy duyệt yêu cầu nhân sự.
		from vagabond import cham_cong
		return cham_cong.la_quan_ly(set(vai), nguoi)
	except Exception:
		frappe.log_error(frappe.get_traceback(), "viec_can_lam: co viec nhan su")
		return False


def _viec_bai_dang(vai):
	"""v666: bài đăng chờ giám đốc duyệt, bài giám đốc trả lại (bai_dang.viec)."""
	from vagabond import bai_dang
	return bai_dang.viec(set(vai))


def _viec_brief(nguoi, vai):
	"""v949: brief thiết kế tới lượt người này (brief_thiet_ke.viec)."""
	from vagabond import brief_thiet_ke
	return brief_thiet_ke.viec(nguoi, set(vai))


def _viec_ke_hoach_mkt(nguoi, vai):
	"""v954: việc kế hoạch marketing tới lượt người này (ke_hoach_marketing.viec)."""
	from vagabond import ke_hoach_marketing
	return ke_hoach_marketing.viec(nguoi, set(vai))


def _viec_giam_gia_app(nguoi, vai):
	"""v958: đợt giảm giá Food App chờ duyệt, bị trả lại, chờ cài (giam_gia_app.viec)."""
	from vagabond import giam_gia_app
	return giam_gia_app.viec(nguoi, set(vai))


def _viec_tim_khach_si(nguoi, vai):
	"""v956: quán sỉ tới hẹn của người này (tim_khach_si.viec)."""
	from vagabond import tim_khach_si
	return tim_khach_si.viec(nguoi, set(vai))


def _viec_danh_gia_google():
	"""v1171: đánh giá Google cần người trả lời (danh_gia_google.viec)."""
	from vagabond import danh_gia_google
	return danh_gia_google.viec()


def _viec_du_chi(vai):
	"""v653 (#555): đợt dự chi đúng bước của người xem (du_chi.viec)."""
	from vagabond import du_chi
	return du_chi.viec(set(vai))


def _viec_ke_toan(loai):
	from vagabond import viec_ke_toan

	return viec_ke_toan.viec(loai)


def _viec_kt_sao_ke():
	"""v1361: khoản sao kê máy soạn sẵn chờ Duyệt, khoản phải tự lập."""
	return _viec_ke_toan("kt_sao_ke")


def _viec_kt_hoa_don():
	"""v1361: hoá đơn mua chờ ghi sổ, lệch tiền, chờ đối chiếu, không thấy phiếu nhập."""
	return _viec_ke_toan("kt_hoa_don")


def _viec_kt_don_treo():
	"""v1361: đơn bán ngày cũ đã đủ điều kiện, chờ ghi sổ."""
	return _viec_ke_toan("kt_don_treo")


def _viec_kt_soat_tien():
	"""v1389: đơn thời Pancake còn nợ, tiền về không rõ là cọc cũ hay khách trả thêm."""
	return _viec_ke_toan("kt_soat_tien")


def _viec_kt_but_toan():
	"""v1361: khoản 242 chờ khai, bút toán 242 và Meta chờ ghi sổ."""
	return _viec_ke_toan("kt_but_toan")


def _viec_goi_y(nguoi):
	"""Việc từ màn Việc hôm nay đang giao cho đích danh người này."""
	from vagabond import phan_tich

	return phan_tich.viec_can_lam_cua(nguoi)


NHAN_TT = {
	"cho_nhan": "chờ nhận", "cho_soan": "chờ soạn", "tre_hen": "trễ hẹn",
	"cho_lam": "chờ làm", "ban_nhap": "bản nháp", "cho_duyet": "chờ duyệt",
	"cho_chi": "chờ chi", "cho_ket_thuc": "chờ kết thúc", "qua_han": "quá hẹn",
	"chua_lien_he": "chưa liên hệ", "chua_tang": "chưa tặng",
	# v701: trạng thái riêng của onboard (v699 hiện mã thô "cho_gui", "cho_pns" trên chip)
	# và hồ sơ nhân sự.
	"cho_gui": "chờ gửi", "cho_pns": "chờ Nhân sự", "tra_lai": "bị trả lại", "sap_han": "sắp tới hạn",
	# v838: máy báo hỏng chưa ghi Đã sửa (bao_tri.viec).
	"dang_hong": "đang hỏng", "cho_tem": "chờ chụp tem",
	"chua_xem": "chưa xem",
	# v1171: đánh giá Google.
	"cho_tra_loi": "chờ trả lời", "gg_tu_choi": "Google từ chối",
}
MAU_TT = {
	"tre_hen": "#c0392b", "qua_han": "#c0392b", "cho_soan": "#c77700",
	"cho_duyet": "#c77700", "cho_nhan": "#0a8f9e", "cho_lam": "#7a4bbf",
	"ban_nhap": "#8a8f98", "cho_chi": "#b3261e", "cho_ket_thuc": "#0a8a4a",
	"chua_lien_he": "#c77700", "chua_tang": "#7a4bbf",
	"cho_gui": "#0a8f9e", "cho_pns": "#c77700", "tra_lai": "#c0392b", "sap_han": "#c77700",
	"dang_hong": "#c0392b", "cho_tem": "#c77700", "chua_xem": "#c77700",
	"cho_tra_loi": "#c77700", "gg_tu_choi": "#c0392b",
}


MAN_VCL = "man:viec-can-lam"


def _ghi_mo(nguoi):
	"""Ghi người này hôm nay có mở màn Việc cần làm (anh Việt 02/01/2027: "chả ai check cái ô đấy cả"). Mỗi người mỗi ngày
	một dòng View Log, như Đơn hàng Madeleine ghi ai đã mở đơn. Ghi hỏng thì màn vẫn mở."""
	try:
		loc = {"reference_doctype": "Vagabond Settings", "reference_name": MAN_VCL, "viewed_by": nguoi}
		if not frappe.db.exists("View Log", dict(loc, creation=[">=", nowdate()])):
			d = frappe.get_doc(dict(loc, doctype="View Log"))
			d.flags.ignore_links = True  # tên màn không phải một chứng từ: để Frappe kiểm liên kết thì nó đổi thành tên Cài đặt
			d.insert(ignore_permissions=True)
	except Exception:
		frappe.log_error(frappe.get_traceback(), "viec_can_lam: ghi luot mo loi")


@frappe.whitelist()
def danh_sach(loai="", trang_thai="", mo=0):
	"""Việc đang chờ NGƯỜI ĐANG ĐĂNG NHẬP, đã lọc theo ma trận phân luồng. mo=1: chính màn Việc cần làm vừa được mở."""
	from vagabond.ban_hang import QUYEN_BAN_HANG, _kiem_quyen

	nguoi = frappe.session.user
	vai = vai_cua(nguoi)
	# Codex #353 vòng 4: việc từ màn Việc hôm nay giao đích danh cho cả bếp
	# trưởng, thủ kho, là người KHÔNG có vai bán hàng. Chuông gửi họ về đây,
	# nên người có việc giao đích danh vào được, nhưng CHỈ thấy việc giao cho
	# chính họ; các loại phiếu khác vẫn giữ cổng bán hàng như cũ.
	chi_viec_giao = False
	if not (QUYEN_BAN_HANG & set(vai)):
		# v838: người giữ kho không mang vai bán hàng vẫn vào được để thấy việc bảo trì máy.
		if not (_viec_goi_y(nguoi) or _co_viec_nhan_su(nguoi, vai) or thay_duoc("bao_tri", vai) or _co_viec_tai_san(nguoi, vai) or _co_viec_xe(nguoi) or thay_duoc("meta_tru_the", vai) or thay_duoc("danh_gia_google", vai) or _viec_brief(nguoi, vai) or _viec_ke_hoach_mkt(nguoi, vai) or _viec_tim_khach_si(nguoi, vai) or _viec_giam_gia_app(nguoi, vai) or _viec_chu_ky(nguoi)):
			_kiem_quyen()
		chi_viec_giao = True
	if str(mo) == "1":
		_ghi_mo(nguoi)
	kho = _kho_cua(nguoi)
	bp = _bo_phan(nguoi)

	nguon = [
		("chu_ky", lambda: _viec_chu_ky(nguoi)),
		("lich_tuan", lambda: _viec_lich_tuan()),
		("chuyen_kho", lambda: _viec_chuyen_kho(vai, kho)),
		("san_xuat", lambda: _viec_san_xuat(vai, bp)),
		("nhap_kho", lambda: _viec_nhap_kho(vai, kho)),
		("xuat_kho", lambda: _viec_xuat_kho(vai, kho, nguoi)),
		("kiem_ke", lambda: _viec_kiem_ke(vai)),
		("sai_kho", lambda: _viec_sai_kho(vai, bp, kho)),
		("de_nghi_chi", lambda: _viec_de_nghi_chi(vai)),
		("hoan_tien", lambda: _viec_hoan_tien(vai)),
		("don_mua", lambda: _viec_don_mua(vai)),
		("tang_qua", lambda: _viec_tang_qua(vai, nguoi)),
		("ho_so_tt", lambda: _viec_ho_so_tt(vai)),
		("nop_quy", lambda: _viec_nop_quy(vai)),
		("hang_tang", lambda: _viec_hang_tang(vai)),
		("doi_soat_duyet", lambda: _viec_doi_soat_duyet()),
		("goi_y", lambda: _viec_goi_y(nguoi)),
		("ke_hoach_sx", lambda: _viec_ke_hoach_sx()),
		("ghi_nhan_sx", lambda: _viec_ghi_nhan_sx(bp)),
		("ycsx_thieu", lambda: _viec_ycsx_thieu()),
		("gom_mua", lambda: _viec_gom_mua()),
		("du_chi", lambda: _viec_du_chi(vai)),
		("hoa_don_thu", lambda: _viec_hoa_don_thu(vai)),
		("de_xuat_ct", lambda: _viec_de_xuat_ct(vai)),
		("de_xuat_mon", lambda: _viec_de_xuat_mon(nguoi, vai)),
		("gia_hd_si", lambda: _viec_gia_hd_si(vai)),
		("bai_dang", lambda: _viec_bai_dang(vai)),
		("brief", lambda: _viec_brief(nguoi, vai)),
		("ke_hoach_mkt", lambda: _viec_ke_hoach_mkt(nguoi, vai)),
		("tim_khach_si", lambda: _viec_tim_khach_si(nguoi, vai)),
		("giam_gia_app", lambda: _viec_giam_gia_app(nguoi, vai)),
		("onboard", lambda: _viec_onboard(vai)),
		("ho_so_nv", lambda: _viec_ho_so_nv(nguoi, vai)),
		("thu_viec", lambda: _viec_thu_viec(nguoi, vai)),
		("yeu_cau_ns", lambda: _viec_yeu_cau_ns(nguoi, vai)),
		("bao_tri", lambda: _viec_bao_tri(vai)),
		("tai_san", lambda: _viec_tai_san(nguoi, vai)),
		("xe_giao", lambda: _viec_xe_giao(nguoi, vai)),
		("meta_tru_the", lambda: _viec_meta_tru_the(vai)),
		("don_event", lambda: _viec_don_event(nguoi, vai)),
		("danh_gia_google", lambda: _viec_danh_gia_google()),
		("kt_sao_ke", lambda: _viec_kt_sao_ke()),
		("kt_hoa_don", lambda: _viec_kt_hoa_don()),
		("kt_don_treo", lambda: _viec_kt_don_treo()),
		("kt_soat_tien", lambda: _viec_kt_soat_tien()),
		("kt_but_toan", lambda: _viec_kt_but_toan()),
	]

	if chi_viec_giao:
		nguon = [x for x in nguon if x[0] in VIEC_DICH_DANH or x[0] in VIEC_KHONG_CAN_BAN_HANG]

	tat_ca = []
	for ma_loai, fn in nguon:
		# CỔNG DUY NHẤT. Không thấy loại này thì không chạy luôn truy vấn,
		# vừa đúng vừa đỡ tốn.
		if not thay_duoc(ma_loai, vai):
			continue
		try:
			tat_ca.extend(fn() or [])
		except Exception:
			frappe.log_error(frappe.get_traceback(), "viec_can_lam: gom %s loi" % ma_loai)

	tat_ca, cho_ben_khac = tach_cho_giam_doc(tat_ca, vai)
	dich_danh = _giao_dich_danh(nguoi)
	for v in tat_ca:
		v["nhan_tt"] = NHAN_TT.get(v.get("tt"), v.get("tt") or "")
		v["mau"] = MAU_TT.get(v.get("tt"), "#8a8f98")
		# Dòng nào máy đã GIAO đích danh cho người này thì đánh dấu, để tách
		# khỏi những dòng chỉ hiện ra vì họ có vai đó. Hai chuyện khác nhau:
		# "việc của bộ phận tôi" và "việc giao cho tôi".
		v["cua_toi"] = 1 if v.get("ma") in dich_danh else 0

	# Đếm chip TRƯỚC khi lọc, để con số trên chip là số thật của cả sổ chứ
	# không phải số dòng đang hiện.
	dem_loai, dem_tt = {}, {}
	for v in tat_ca:
		dem_loai[v["loai"]] = dem_loai.get(v["loai"], 0) + 1
	loai = (loai or "").strip()
	trong_loai = [v for v in tat_ca if khop_loc(loai, v["loai"])]
	for v in trong_loai:
		dem_tt[v["tt"]] = dem_tt.get(v["tt"], 0) + 1

	tt = (trang_thai or "").strip()
	hien = [v for v in trong_loai if khop_loc(tt, v["tt"])]
	# Việc trễ hẹn lên đầu, rồi tới hạn gần nhất.
	hien.sort(key=lambda v: (0 if v.get("tt") in ("tre_hen", "qua_han") else 1, v.get("ngay") or "9"))

	return {
		"ds": hien,
		# Việc đang chờ bên khác bấm: màn này không bày, khối Anh cần quyết của Hôm nay đếm lại một dòng.
		"cho_ben_khac": cho_ben_khac,
		"tong": len(tat_ca),
		"dem_loai": dem_loai,
		"dem_trang_thai": dem_tt,
		"loai": loai,
		"trang_thai": tt,
		# Chỉ trả về chip của loại người này ĐƯỢC THẤY. Bày ra chip rồi bấm
		# vào không có gì là một cách nói dối nhẹ nhàng.
		"chip_loai": [
			{"k": k, "ten": t, "ic": i}
			for k, t, i in LOAI_PHIEU if thay_duoc(k, vai) and dem_loai.get(k)
		],
		"chip_trang_thai": [
			{"k": k, "ten": NHAN_TT.get(k, k)} for k in
			sorted(dem_tt.keys(), key=lambda x: (0 if x in ("tre_hen", "qua_han") else 1, x))
		],
		"vai_chinh": _ten_vai(vai),
		"so_dich_danh": sum(1 for v in tat_ca if v.get("cua_toi")),
	}


def _giao_dich_danh(nguoi):
	"""Mã phiếu đang được GIAO đích danh cho người này (ToDo còn mở).

	Một truy vấn cho cả màn, không phải một truy vấn cho mỗi dòng.
	"""
	try:
		return {
			t["reference_name"]
			for t in frappe.get_all(
				"ToDo",
				filters={"allocated_to": nguoi, "status": "Open"},
				fields=["reference_name"],
				limit_page_length=0,
			)
			if t.get("reference_name")
		}
	except Exception:
		return set()


def _ten_vai(vai):
	"""Một chữ mô tả người này đang đứng ở vai nào, để màn hình nói cho họ biết."""
	if vai & VAI_GIAM_DOC:
		return "Giám đốc"
	if vai & VAI_KE_TOAN:
		return "Kế toán"
	if vai & VAI_THU_MUA:
		return "Thu mua"
	if vai & VAI_KHO:
		return "Kho và bếp"
	if vai & VAI_QUAN_LY:
		return "Quản lý cửa hàng"
	return "Nhân viên"


# ------------------------------------------------------------- con so cho o
#
# Anh Viet 27/08/2026: ke toan gui ba ho so len cho giam doc duyet, tren app
# cua anh "chang co gi de duyet ca".
#
# Khong phai loi dong bo, cung khong phai loi quyen. Ba ho so nam dung o buoc
# "Cho giam doc", va man Viec can lam CO tra ve du cho tai khoan cua anh. Cai
# sai la o TRANG CHU: o "Viec can lam" la o DUY NHAT khong deo con so, moi o
# khac deu co. Nhin vao mot o trong tron thi khong ai bam, va nguoi ta di
# sang man "Duyet phieu chi" - man do doc Payment Entry, mot loai chung tu
# khac han, nen no rong that.
#
# Mot o khong deo so la mot o noi doi bang cach im lang. Duong nay sinh ra de
# o do deo duoc con so that.


@frappe.whitelist()
def dem():
	"""CHI DOC: bao nhieu viec dang cho nguoi dang dang nhap.

	Tra ve dung hai con so nen man trang chu goi duoc ma khong phai keo ve
	ca danh sach.
	"""
	# v1361: con số này được hỏi mỗi lần mở trang chủ, nên việc Kế toán đọc bản nhớ vài phút; mở màn thì đọc tươi.
	frappe.flags.vcl_chi_dem = 1
	try:
		kq = danh_sach()
	finally:
		frappe.flags.vcl_chi_dem = None
	return {
		"tong": kq.get("tong") or 0,
		"dich_danh": kq.get("so_dich_danh") or 0,
		"vai_chinh": kq.get("vai_chinh") or "",
	}
