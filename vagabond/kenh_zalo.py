# -*- coding: utf-8 -*-
"""Bắn tin ERP vào nhóm Zalo qua Zalo Bot (#410, bản thử v562).

Anh Việt 02/10/2026: muốn ERP tự bắn tin vào nhóm của từng bộ phận, có chỗ
điền nhóm, tin chia loại. Ban đầu bàn Lark, sau chọn Zalo vì nhân viên quen
dùng. Codex góp ý thiết kế trên #410; tệp này làm phần lõi theo góp ý đó:

  - MỘT hàm `bao()` cho mọi nơi trong app gọi; gửi SAU commit qua hàng đợi,
    Zalo lỗi không bao giờ làm hỏng chứng từ (khuôn của dat_ban.py).
  - Năm loại tin, mỗi loại một biểu tượng đầu tin (Zalo Bot chỉ gửi chữ).
  - Giờ im theo từng nhóm: chỉ Cảnh báo vượt giờ im; tin khác hoãn, hết giờ
    im thì gửi MỘT tin tổng hợp còn tồn, không xả từng tin cũ.
  - Chống trùng: khoá = sự kiện + nhóm, ghi vào "Vagabond Tin Kenh" với tên
    bản ghi CHÍNH LÀ khoá, nên hai worker cùng claim thì một bên vấp khoá
    chính và bỏ qua. Timeout ghi "Chưa rõ", không hứa tuyệt đối không trùng
    vì Zalo không có khoá idempotency.
  - Token bot nằm ở ô Password; không đưa token, nội dung tin hay chat_id
    vào Error Log.

Zalo Bot API (bot.zaloplatforms.com): gọi `https://bot-api.zaloplatforms.com
/bot<token>/<method>`, trả {ok, result | error_code, description}. Nhận cập
nhật qua webhook có header `X-Bot-Api-Secret-Token`. Đối chiếu tài liệu chính
thức 03/10/2026 (docs.zaloplatforms.com/docs/BOT/apis/...): sendMessage nhận
chat_id của người hoặc cuộc trò chuyện, chữ 1 đến 2.000 ký tự; setWebhook lưu
URL kể cả khi gọi thử thất bại, kết quả gọi thử ở result.verification;
testWebhook trả kết quả gọi thử ở result. Nhóm: thêm bot vào nhóm, ai đó
@nhắc bot một lần để máy biết mã nhóm; điểm này cần kiểm bằng gửi thử.
"""

import hmac
import json
import re
import secrets

import frappe
from frappe.utils import cint, get_url, now_datetime

from vagabond import han_muc_bot, tin_gop

API = "https://bot-api.zaloplatforms.com"
TIMEOUT = 10
TOI_DA_KY_TU = 2000
GIU_CHAT_MOI = 20
TOI_DA_DONG_GOP = 600
LO_GOP = 200

# Mã loại -> (biểu tượng, tên). Thứ tự là thứ tự hiện trong Cài đặt.
LOAI = {
	"thong_bao": ("ℹ️", "Thông báo"),
	"viec": ("✅", "Việc cần làm"),
	"canh_bao": ("🚨", "Cảnh báo"),
	"ban_tin": ("📊", "Bản tin"),
	"phat_hanh": ("🚀", "Phát hành"),
}
# v597: "he_thong" cho còi báo động thư hỏng (thay webhook Lark nhóm quản trị).
# v602: "hoa_don" tách khỏi "ban_hang" để chuông kẹt ghi sổ, kẹt hoá đơn điện tử
# vào đúng nhóm kế toán chọn, không đổ hết vào nhóm Sales (anh Việt 18/10/2026).
# v622: "tuyen_dung" cho tin hồ sơ ứng tuyển (tuyen_dung.py).
CHU_DE = ("kho", "san_xuat", "cong_no", "ban_hang", "hoa_don", "don_web", "dat_ban", "tuyen_dung", "phat_hanh", "he_thong")
# Tên có dấu của chủ đề, khớp hộp chọn ở Cài đặt lõi (cai_dat_loi_chung.js).
TEN_CHU_DE = {"kho": "Kho", "san_xuat": "Sản xuất", "cong_no": "Công nợ", "ban_hang": "Bán hàng",
	"hoa_don": "Hoá đơn", "don_web": "Đơn web", "dat_ban": "Đặt bàn", "tuyen_dung": "Tuyển dụng", "phat_hanh": "Phát hành app",
	"he_thong": "Hệ thống"}

# v604: anh Việt 18/10/2026 bỏ hẳn thư cảnh báo nội bộ, mọi tin nhắc việc và báo sự
# cố cho nhân viên đi qua nhóm Zalo. Mỗi nhóm trong Cài đặt có ô "Tin nhận": anh
# tích đúng những tin nhóm đó cần, không phải đoán qua Loại tin và Chủ đề. Bảng
# dưới là danh mục DUY NHẤT của các tin đó; mỗi nơi gọi bao() phải truyền ma_tin
# có trong bảng (ca thu_tin_zalo_604 dò mã nguồn để chốt), và bản JS VGB_ZALO_TIN
# trong cai_dat_loi_chung.js phải trùng từng chữ.
# Mã -> (bộ phận, tên, giải thích một dòng, loại, chủ đề). Loại và chủ đề giữ cho
# nhóm chưa chọn Tin nhận (lọc kiểu cũ) và cho giờ im (chỉ Cảnh báo vượt giờ im).
# v609: thêm "Thu mua" và "Kho" (anh Việt duyệt mẫu tin 22/10/2026).
# v622: thêm "Nhân sự" (tin tuyển dụng, anh Việt 30/10/2026).
# v644: thêm "Marketing" (bánh chờ ảnh trên web, banh_web.py).
BO_PHAN = ("Ban giám đốc", "Hoá đơn, kế toán", "Bán hàng, cửa hàng", "Bếp", "Thu mua", "Kho", "Nhân sự", "Marketing", "Hệ thống")
TIN = {
	"bgd_bao_cao_ngay": ("Ban giám đốc", "Báo cáo cuối ngày (23:30)",
		"23:30 mỗi tối: doanh thu, giảm giá, sửa huỷ, điểm cần để ý. Nhóm nhận đừng đặt giờ im lúc 23:30.", "ban_tin", "ban_hang"),
	# v613 (anh Việt 27/10/2026): báo từng bước duyệt phiếu chi APP.
	"bgd_app_cho_duyet": ("Ban giám đốc", "Phiếu chi chờ giám đốc duyệt",
		"Kế toán đã kiểm phiếu chi trả nhà cung cấp, chờ giám đốc duyệt.", "viec", "cong_no"),
	# v930 (anh Việt chốt 21/12/2026, #892 #894 #895): Hồ sơ thanh toán trên app báo đúng người giữ ở
	# mọi bước (tin_ho_so_tt.py), gửi Zalo riêng đích danh (nguoi_giu.py), link mở đúng hồ sơ.
	"bgd_hstt_cho_duyet": ("Ban giám đốc", "Hồ sơ thanh toán chờ giám đốc duyệt",
		"Mỗi ngày 17:00 một tin gộp hồ sơ chờ duyệt. Hồ sơ đã duyệt mà đổi tài khoản nhận thì báo ngay.", "viec", "cong_no"),
	# v949 (anh Việt 22/12/2026): bao bì, video Marketing đã duyệt, chờ giám đốc duyệt cuối.
	"bgd_brief_cho_duyet": ("Ban giám đốc", "Thiết kế chờ giám đốc duyệt",
		"Marketing đã duyệt bản thiết kế bao bì hoặc video, chờ giám đốc duyệt cuối.", "viec", "don_web"),
	# v954: kế hoạch marketing có ngân sách (ke_hoach_marketing.py).
	# v958: đợt giảm giá trên GrabFood, ShopeeFood (giam_gia_app.py), đợt nào cũng chờ giám đốc.
	"bgd_giam_gia_app": ("Ban giám đốc", "Giảm giá Food App chờ giám đốc duyệt",
		"Marketing gửi đợt giảm giá trên GrabFood, ShopeeFood: món, mức giảm, lãi còn lại.", "viec", "don_web"),
	"bgd_ke_hoach_cho_duyet": ("Ban giám đốc", "Ngân sách marketing chờ giám đốc duyệt",
		"Marketing lập kế hoạch có ngân sách, hoặc tăng ngân sách đã duyệt.", "viec", "don_web"),
	# v784 (anh Việt duyệt 11/12/2026): nút Gửi BGĐ trên lô chi (lo_chi.gui_bgd).
	"bgd_lo_chi": ("Ban giám đốc", "Lô chi chờ duyệt lệnh trên MB",
		"Kế toán bấm Gửi BGĐ trên lô chi đã duyệt: tổng tiền theo nhóm nhà cung cấp, chờ giám đốc duyệt lệnh trên MB.", "viec", "cong_no"),
	# v628 (anh Việt duyệt mẫu 02/11/2026): tin Tài chính, kiểm kê sáng (tin_tai_chinh.py).
	"bgd_tien_cuoi_ngay": ("Ban giám đốc", "Tiền cuối ngày (23:35)",
		"23:35 mỗi tối: số dư từng tài khoản, từng két, tiền vào ra trong ngày, khoản chi lớn nhất.", "ban_tin", "cong_no"),
	"bgd_ket_lech": ("Ban giám đốc", "Két lệch tiền mặt khi chốt ca",
		"Ngay khi chốt ca: tiền mặt lệch từ 50.000 đ, hoặc ca mở quá 24 giờ mới chốt.", "canh_bao", "ban_hang"),
	# Quỹ tiền mặt công ty (v628, quy_tien_mat.py).
	"bgd_kiem_quy_lech": ("Ban giám đốc", "Kiểm quỹ lệch quá 2 triệu, chờ giám đốc duyệt",
		"Ngay khi kế toán kiểm quỹ tiền mặt công ty mà lệch quá 2.000.000 đ: số máy, số đếm, lý do.", "viec", "cong_no"),
	"bgd_tien_tuan": ("Ban giám đốc", "Bản tin tiền tuần (thứ Hai 08:00)",
		"Thứ Hai 08:00: dòng tiền tuần trước, hàng huỷ, công nợ, phiếu chi chờ, tiền khách gửi trước, dự báo 30 ngày.", "ban_tin", "cong_no"),
	# v1270 (anh Việt 30/12/2026): Điểm sáng trong tuần vào nhóm Ban giám đốc mỗi thứ Sáu (diem_sang_tuan.py).
	"bgd_diem_sang_tuan": ("Ban giám đốc", "Điểm sáng trong tuần (thứ Sáu 08:00)",
		"Doanh thu bảy ngày, bánh tăng mạnh, lời khách khen, đơn đã giao, việc đội làm được.", "ban_tin", "ban_hang"),
	"bgd_lai_lo_thang": ("Ban giám đốc", "Lãi lỗ tháng (ngày 05, 08:00)",
		"Ngày 05 hằng tháng: doanh thu, giá vốn, chi phí, lãi ròng tháng trước, so với tháng liền trước.", "ban_tin", "cong_no"),
	# v641 (anh Việt duyệt 06/11/2026): đối soát qua hộp thư doisoat@ (doi_soat_thu.py).
	"bgd_ds_tai_tay": ("Ban giám đốc", "Tệp đối soát tải tay chờ giám đốc duyệt",
		"Ngay khi có người tải tay tệp đối soát, hoặc thư đối tác không chữ ký số đang chờ duyệt.", "viec", "cong_no"),
	# v1183 (anh Việt 29/12/2026): đơn tặng đã khai đủ, quản lý đã duyệt, còn chờ Giám đốc. Mỗi ngày một tin.
	"bgd_tang_cho_duyet": ("Ban giám đốc", "Đơn tặng chờ Giám đốc duyệt",
		"23:55 mỗi ngày một tin: đơn hàng tặng đã khai đủ mà chưa duyệt nên chưa ghi sổ, xuất hoá đơn được.", "viec", "cong_no"),
	# v646 Cài đặt tự động hoá (viec_tu_dong.py): việc máy soạn sẵn, quá hạn mới báo.
	# 18/12/2026 (kế toán phải hỏi "hoàn cọc xong chưa"): hoan_coc.py báo kế toán khi đã ghi sổ (mã kt_hoan_coc_xong bên dưới).
	"bgd_kiem_ke_qua_han": ("Ban giám đốc", "Phiếu kiểm kê chờ duyệt quá lâu (bậc 2)",
		"Phiếu kiểm kê Chờ duyệt quá bậc hai (mặc định 72 giờ, tức 3 ngày) mà quản lý kho chưa ghi sổ.", "viec", "kho"),
	# v817 (anh Việt chốt bậc nhắc 14/12/2026: tới hạn nhắc người làm, sau 1 ngày lên quản lý,
	# sau 3 ngày lên giám đốc): hồ sơ ứng tuyển 3 ngày chưa ai gọi thì báo Ban giám đốc.
	"bgd_ung_vien_qua_han": ("Ban giám đốc", "Hồ sơ ứng tuyển quá 3 ngày chưa ai gọi (lên giám đốc)",
		"Mỗi giờ: hồ sơ còn Mới nhận đã nộp quá 3 ngày mà chưa ai liên hệ, mỗi hồ sơ báo một lần.", "viec", "tuyen_dung"),
	# v838 (anh Việt chọn hướng B 16/12/2026): sổ Thiết bị và bảo trì (bao_tri.py), bậc nhắc 14/12.
	"bgd_bao_tri_qua_han": ("Ban giám đốc", "Máy quá hạn vệ sinh quá lâu (bậc 2)",
		"Tủ, máy lạnh quá hạn vệ sinh quá 72 giờ (sửa được), mỗi máy mỗi hạn báo một lần.", "canh_bao", "kho"),
	"hd_ket_ghi_so": ("Hoá đơn, kế toán", "Kẹt ghi sổ, kẹt hoá đơn cuối ngày",
		"20 và 45 phút sau giờ chạy cuối ngày, và 07:30 sáng hôm sau, còn đơn đủ điều kiện mà máy chưa ghi sổ xong.", "canh_bao", "hoa_don"),
	"hd_don_chua_ghi_so": ("Hoá đơn, kế toán", "Đơn chưa ghi sổ còn sót lúc 23:55",
		"23:55 mỗi ngày một tin: đơn chưa ghi sổ được của hôm nay và ngày trước, theo từng lý do.", "canh_bao", "hoa_don"),
	"hd_hddt_sot": ("Hoá đơn, kế toán", "Đã ghi sổ mà chưa xuất hoá đơn điện tử",
		"23:55 mỗi ngày, còn tờ đã ghi sổ mà chưa có hoá đơn điện tử.", "canh_bao", "hoa_don"),
	"hd_giu_ngay_cu": ("Hoá đơn, kế toán", "Hoá đơn ngày cũ bị giữ lại, không phát hành",
		"Khi chuỗi cuối ngày giữ hoá đơn lại vì còn nợ ngày cũ chưa đối soát.", "canh_bao", "hoa_don"),
	"hd_trung": ("Hoá đơn, kế toán", "Đơn có hoá đơn trùng (doanh thu tính đôi)",
		"02:00 mỗi đêm, có đơn mang từ hai hoá đơn bán hàng trở lên.", "canh_bao", "hoa_don"),
	"hd_dau_vao": ("Hoá đơn, kế toán", "Hoá đơn đầu vào m-invoice tắc nhịp hoặc trùng",
		"08:25 mỗi sáng, hoá đơn mua vào chưa dựng được chứng từ hoặc có chứng từ trùng.", "canh_bao", "hoa_don"),
	"kt_tra_truoc_erp": ("Hoá đơn, kế toán", "Khoản trả trước chờ duyệt",
		"Thu mua gửi một khoản đã trả trước khi lên ERP, chờ kế toán duyệt.", "viec", "cong_no"),
	"kt_cong_thuc_cho": ("Hoá đơn, kế toán", "Phiếu đề xuất công thức chờ lên mã",
		"Bếp gửi phiếu đề xuất công thức (bánh mới hoặc điều chỉnh), chờ Kế toán tạo mã và công thức.", "viec", "san_xuat"),
	# v732 (anh Việt 07/12/2026): đề xuất món mới thay nhóm Zalo tạo code (de_xuat_mon.py).
	"kt_mon_moi_cho": ("Hoá đơn, kế toán", "Đề xuất món mới chờ tạo mã",
		"Một nhân viên gửi đề xuất món mới (tên, nhóm, giá, thành phần), chờ Kế toán duyệt và tạo mã.", "viec", "ban_hang"),
	# v890: giá sỉ ba tầng (gia_si.py). Giá hợp đồng thấp hơn mức sàn chờ Kế toán duyệt.
	"kt_gia_hd_si_cho": ("Hoá đơn, kế toán", "Giá hợp đồng sỉ chờ duyệt",
		"Sales gửi giá hợp đồng thấp hơn bảng mức sàn cho một quán sỉ, chờ Kế toán duyệt hoặc trả lại.", "viec", "cong_no"),
	"kt_hoan_tien": ("Hoá đơn, kế toán", "Yêu cầu hoàn tiền chờ chi",
		"Sales gửi yêu cầu hoàn tiền cho khách, chờ kế toán chuyển khoản.", "viec", "cong_no"),
	"kt_hoan_coc_xong": ("Hoá đơn, kế toán", "Đã hoàn cọc cho khách, đã ghi sổ",
		"Giám đốc đã chuyển trả cọc từ TK cá nhân, máy hoặc kế toán đã ghi sổ phiếu hoàn cọc.", "thong_bao", "cong_no"),
	"kt_de_nghi_chi": ("Hoá đơn, kế toán", "Đề nghị chi chờ duyệt hoặc bị trả lại",
		"Đề nghị chi chuyển sang bước duyệt kế tiếp, hoặc bị trả về người lập.", "viec", "cong_no"),
	"kt_tra_truoc_kiem": ("Hoá đơn, kế toán", "Phiếu trả trước chờ kiểm",
		"Có phiếu trả trước nhà cung cấp chờ kế toán kiểm tra.", "viec", "cong_no"),
	"kt_diem_het_han": ("Hoá đơn, kế toán", "Điểm khách hết hạn: máy tự dừng vì chạm trần",
		"05:00 sáng, số khách tới hạn đốt điểm vượt mức an toàn nên máy chưa đốt.", "viec", "ban_hang"),
	"kt_hop_dong_dc": ("Hoá đơn, kế toán", "Hợp đồng vừa điều chỉnh",
		"Sales vừa chốt một lần điều chỉnh hợp đồng so với bản gốc.", "thong_bao", "ban_hang"),
	"kt_don_hom_truoc": ("Hoá đơn, kế toán", "Đơn hôm trước máy đã tự chuyển sang hôm nay để ghi sổ",
		"Đơn Sales, bill quầy hôm trước nay đã đủ điều kiện: máy tự ghi sổ và xuất hoá đơn ngày mới. Chỉ để biết.", "thong_bao", "hoa_don"),
	"kt_xuat_huy_gia_von": ("Hoá đơn, kế toán", "Xuất huỷ đã ghi sổ, kèm giá vốn",
		"Phiếu xuất huỷ vừa ghi sổ: kho, lý do, tên hàng và giá vốn đã trừ.", "thong_bao", "kho"),
	# v1183: phiếu hoàn tất bị xoá dòng hộp, đế, túi thì kho và giá vốn thiếu (bao_bi_sx.py).
	"kt_sx_thieu_bao_bi": ("Hoá đơn, kế toán", "Phiếu sản xuất thiếu bao bì so với công thức",
		"Phiếu hoàn tất đã ghi sổ mà không có dòng hộp, đế, túi công thức cần. Vào chuông của Kế toán kho.", "viec", "kho"),
	"kt_kiem_ke_lech": ("Hoá đơn, kế toán", "Kiểm kê đã ghi sổ, kèm giá trị chênh lệch",
		"Kiểm kê vừa điều chỉnh tồn: tên hàng lệch và giá trị chênh lệch đã vào sổ.", "thong_bao", "kho"),
	# v1182 (hd_thay_the.py): tờ gốc đã ghi sổ hoặc đang làm chứng từ, máy không tự huỷ.
	"kt_hd_mua_thay_the": ("Hoá đơn, kế toán", "Hoá đơn mua đã ghi sổ mà hết hiệu lực",
		"Hoá đơn nhà cung cấp đã thay hoặc huỷ, bên mình đã ghi sổ hay dùng chi tiền.", "viec", "hoa_don"),
	"kt_tien_chua_gan": ("Hoá đơn, kế toán", "Tiền vào tài khoản công ty chưa gắn chứng từ (08:00)",
		"08:00 mỗi sáng: khoản tiền vào tài khoản chính công ty quá 24 giờ mà chưa thuộc đơn hay phiếu nào.", "viec", "cong_no"),
	# v628 (anh Việt duyệt mẫu 02/11/2026): tin Tài chính, kiểm kê sáng (tin_tai_chinh.py).
	"kt_tien_ra_chua_gan": ("Hoá đơn, kế toán", "Tiền ra khỏi tài khoản công ty chưa có chứng từ (08:00)",
		"08:00 mỗi sáng: khoản tiền ra khỏi tài khoản chính công ty quá 24 giờ mà chưa thuộc phiếu chi, bút toán nào.", "viec", "cong_no"),
	"kt_nop_nh_chua_khop": ("Hoá đơn, kế toán", "Tiền mặt đã nộp ngân hàng chưa thấy về (08:10)",
		"08:10 mỗi sáng: phiếu nộp tiền mặt vào ngân hàng quá 2 ngày mà SePay chưa báo tiền về tài khoản.", "viec", "cong_no"),
	"kt_hstt_cho_kiem": ("Hoá đơn, kế toán", "Hồ sơ thanh toán chờ kế toán kiểm",
		"Thu mua gửi hồ sơ thanh toán, gửi người giữ mảng Công nợ (trống thì cả phòng).", "viec", "cong_no"),
	"kt_hstt_da_duyet": ("Hoá đơn, kế toán", "Hồ sơ thanh toán giám đốc đã duyệt, chờ chuyển tiền",
		"Giám đốc duyệt hồ sơ, gửi đúng kế toán đã kiểm hồ sơ đó.", "viec", "cong_no"),
	"kt_app_da_duyet": ("Hoá đơn, kế toán", "Phiếu chi giám đốc đã duyệt, chờ chuyển tiền",
		"Giám đốc vừa duyệt phiếu chi; kế toán chuyển khoản rồi xác nhận đã chuyển.", "viec", "cong_no"),
	"kt_app_tra_lai": ("Hoá đơn, kế toán", "Phiếu chi bị trả lại",
		"Phiếu chi bị trả về người lập, kèm người trả và lý do.", "viec", "cong_no"),
	"kt_app_da_chi": ("Hoá đơn, kế toán", "Phiếu chi đã chuyển tiền và ghi sổ",
		"Kế toán xác nhận đã chuyển tiền, phiếu chi đã ghi sổ.", "thong_bao", "cong_no"),
	"kt_de_nghi_chi_da_chi": ("Hoá đơn, kế toán", "Đề nghị chi đã chi xong",
		"Khoản chi của đề nghị chi đã khớp sao kê ngân hàng, người lập biết tiền đã đi.", "thong_bao", "cong_no"),
	# v619 (anh Việt duyệt mẫu 28/10/2026): dữ liệu còn thiếu để tính hao hụt (tin_hao_hut.py).
	"kt_du_lieu_hao_hut": ("Hoá đơn, kế toán", "Dữ liệu để tính hao hụt (thứ Hai 08:00)",
		"Thứ Hai 08:00: lệnh thiếu, tiêu hao chưa xác minh, dấu hiệu số cân, kiểm kê, giá lệch.", "ban_tin", "kho"),
	# v633 (anh Việt 03/11/2026): khách trả phiếu đề nghị thanh toán bằng thẻ OnePay.
	"kt_the_onepay": ("Hoá đơn, kế toán", "Khách trả thẻ OnePay cho phiếu đề nghị thanh toán",
		"Khách quét mã trên phiếu và trả thẻ thành công; máy đã ghi sổ phiếu thu. Trả dư thì tin ghi số cần hoàn.", "thong_bao", "cong_no"),
	# v816 (anh Việt 14/12/2026): quầy cà thẻ cho hoá đơn đang nằm trong phiếu đòi nợ (thu_no_quay.py).
	"kt_tnq_phieu": ("Hoá đơn, kế toán", "Quầy cà thẻ cho hoá đơn trong phiếu đòi nợ",
		"Quầy cà thẻ POS cho hoá đơn đang nằm trong phiếu đòi nợ; máy đã trừ số đã cà vào phiếu.", "thong_bao", "cong_no"),
	# v641 (anh Việt duyệt 06/11/2026): đối soát qua hộp thư doisoat@ (doi_soat_thu.py).
	"kt_ds_thu_gia_danh": ("Hoá đơn, kế toán", "Thư đối soát giả danh đối tác bị chặn",
		"Ngay khi hộp thư doisoat@ nhận thư tự xưng đối tác mà không có chữ ký số đúng tên miền: không nhận số liệu.", "canh_bao", "cong_no"),
	"kt_ds_thieu_thu": ("Hoá đơn, kế toán", "Báo cáo đối tác quá hạn chưa về (08:30)",
		"08:30 mỗi sáng: báo cáo quá 2 tới 3 ngày làm việc chưa về. Mỗi báo cáo nhắc một lần.", "viec", "cong_no"),
	# v678: "kt_ds_tep_loi" (tệp đối soát đọc lỗi gửi Kế toán) bỏ, thay bằng ht_ds_tep_loi.
	"kt_ds_lech_tien": ("Hoá đơn, kế toán", "Tiền về lệch số đối tác báo chuyển (08:30)",
		"08:30 mỗi sáng: tiền về lệch từ ngưỡng trong Cài đặt mà máy không tìm ra lý do. Mỗi đợt nhắc một lần.", "viec", "cong_no"),
	"kt_ds_chua_thay_tien": ("Hoá đơn, kế toán", "Chưa thấy tiền đối tác chuyển về (08:30)",
		"08:30 mỗi sáng: đối tác báo đã chuyển quá 2 ngày làm việc mà chưa thấy tiền. Mỗi đợt nhắc một lần.", "viec", "cong_no"),
	"kt_ds_phi_cao": ("Hoá đơn, kế toán", "Đối tác thu phí cao hơn biểu phí hợp đồng",
		"Ngay khi báo cáo Shinhan POS có giao dịch bị thu phí cao hơn biểu phí khai trong Cài đặt.", "canh_bao", "cong_no"),
	"kt_ds_don_thieu_erp": ("Hoá đơn, kế toán", "Giao dịch đối tác đã thu mà ERP chưa có đơn (08:30)",
		"08:30 mỗi sáng: giao dịch bán trong báo cáo đối tác ngày hôm qua chưa nối được với đơn hay bill nào.", "viec", "cong_no"),
	# v647 (anh Việt 10/11/2026): chiều ngược, bill thu ngân chọn thẻ/sàn mà báo cáo đối tác không khớp.
	"kt_ds_bill_lech": ("Hoá đơn, kế toán", "Bill thẻ, sàn không khớp báo cáo đối tác (08:30)",
		"08:30 mỗi sáng: bill chọn thẻ, sàn mà báo cáo đối tác không có, sai mã chuẩn chi hoặc lệch tiền.", "viec", "cong_no"),
	"bh_don_web_treo": ("Bán hàng, cửa hàng", "Đơn web treo quá 30 phút chưa vào Đơn hàng Madeleine",
		"Đơn đặt bánh trên web quá 30 phút mà chưa tạo được trong sổ đơn.", "viec", "don_web"),
	# v638 (anh Việt 04/11/2026): khách trả ngay trên web; không mang số tiền (luật v613).
	"bh_don_web_da_tra": ("Bán hàng, cửa hàng", "Đơn web khách đã thanh toán online",
		"Khách trả web xong (chuyển khoản hoặc thẻ): mã đơn, cách trả, COD trong sổ đơn đã giảm chưa.", "thong_bao", "don_web"),
	"bh_ton_web_loi": ("Bán hàng, cửa hàng", "Lỗi kiểm tồn khi khách đặt web",
		"Phép kiểm tồn bánh lỗi lúc khách đặt; Sales kiểm lại tồn trước khi xác nhận.", "canh_bao", "don_web"),
	"bh_ahamove_huy": ("Bán hàng, cửa hàng", "Tài xế Ahamove huỷ hoặc giao thất bại",
		"Tài xế huỷ hoặc giao không được, vận đơn về Chờ giao để phân công lại.", "viec", "ban_hang"),
	# v638 (anh Việt 04/11/2026): khách gọi món tại bàn qua QR (goi_mon_ban.py).
	"bh_goi_mon_tai_ban": ("Bán hàng, cửa hàng", "Khách gọi món tại bàn qua QR",
		"Chỉ báo điện thoại người trong ca và chuông trong app, không vào nhóm Zalo dù có tích.", "viec", "ban_hang"),
	# v662 (anh Việt 15/11/2026): đơn đặt qua tab Tại quầy trên trang chủ, khách đã trả trước.
	"bh_weborder_moi": ("Bán hàng, cửa hàng", "Đơn giao của quầy đã trả tiền, chờ xác nhận",
		"Khách đặt qua tab Tại quầy trên web và đã trả online; quầy xác nhận ở màn Đơn giao của quầy.", "viec", "ban_hang"),
	# v727 (Felix 07/12/2026): tài xế GreenSM huỷ chuyến đơn giao của quầy.
	"bh_weborder_tx_huy": ("Bán hàng, cửa hàng", "Tài xế GreenSM huỷ đơn giao của quầy",
		"Tài xế huỷ chuyến sau khi nhận; đơn về Đã xác nhận, quầy bấm Tìm tài xế mới ở màn Đơn giao của quầy.", "viec", "ban_hang"),
	# v639 (anh Việt duyệt mẫu 05/11/2026): khách bấm chuông Gọi nhân viên trên trang bàn.
	# v678 (anh Việt 20/11/2026): tiền chuyển khoản về đủ, máy tự chốt bill tạm tính.
	"bh_ban_da_chuyen_khoan": ("Bán hàng, cửa hàng", "Bàn đã chuyển khoản, bill tự chốt",
		"Khách chuyển khoản đủ tiền bill tạm tính (tại bàn hoặc quầy); hệ thống tự chốt bill, quầy không thu nữa.", "thong_bao", "ban_hang"),
	"bh_khach_can_tro_giup": ("Bán hàng, cửa hàng", "Khách cần trợ giúp tại bàn",
		"Chỉ báo điện thoại người trong ca và chuông trong app, không vào nhóm Zalo dù có tích.", "viec", "ban_hang"),
	# v838 (anh Việt 16/12/2026): quầy xin quản lý duyệt hàng tặng trước khi giao.
	"bh_tang_cho_ql": ("Bán hàng, cửa hàng", "Hàng tặng chờ quản lý duyệt tại quầy",
		"Quầy chọn Hàng tặng và xin một quản lý duyệt; quản lý mở link, xem món, tiền, lý do rồi bấm Duyệt cho giao.", "viec", "ban_hang"),
	# v1183 (anh Việt 29/12/2026): 23:55 nhắc đúng người lập, không vào nhóm Zalo.
	"bh_tang_can_khai": ("Bán hàng, cửa hàng", "Đơn tặng chưa khai xong hoặc bị từ chối",
		"23:55: nhắc riêng người lập đơn tặng còn thiếu hoặc bị từ chối; qua một ngày thêm quản lý cửa hàng.", "viec", "ban_hang"),
	"bh_dat_ban": ("Bán hàng, cửa hàng", "Đặt bàn mới",
		"Khách vừa gửi yêu cầu đặt bàn, chờ cửa hàng xác nhận.", "viec", "dat_ban"),
	"bh_dat_ban_xac_nhan": ("Bán hàng, cửa hàng", "Đặt bàn đã xác nhận",
		"Quản lý vừa xác nhận một đặt bàn: ngày giờ, tên, số điện thoại, số khách.", "thong_bao", "dat_ban"),
	"bh_dat_ban_huy": ("Bán hàng, cửa hàng", "Đặt bàn đã huỷ",
		"Quản lý vừa huỷ một đặt bàn, kèm lý do đã báo khách.", "thong_bao", "dat_ban"),
	"bh_dat_ban_sap_toi": ("Bán hàng, cửa hàng", "Đặt bàn còn 3 giờ mà chưa xác nhận",
		"Mỗi 15 phút: yêu cầu đặt bàn còn chờ xác nhận khi chỉ còn 3 giờ tới giờ khách đến.", "viec", "dat_ban"),
	"bh_thong_tin_hd_sai": ("Bán hàng, cửa hàng", "Thông tin xuất hoá đơn sai, đơn chưa ghi sổ",
		"m-invoice từ chối thông tin người mua (email, mã số thuế, tên): đơn nào, sai chỗ nào để Sales sửa.", "canh_bao", "hoa_don"),
	"bh_tiec": ("Bán hàng, cửa hàng", "Đăng ký tiệc mới",
		"Khách vừa đăng ký vé tiệc, chờ cửa hàng xác nhận.", "viec", "dat_ban"),
	# v630: đơn bánh thiết kế riêng trên web (thiet_ke_rieng.py). Không mang số tiền.
	"bh_tkr_moi": ("Bán hàng, cửa hàng", "Đơn thiết kế riêng mới, chờ cọc",
		"Khách vừa đặt bánh thiết kế riêng trên web: mã đơn, tác phẩm, size, ngày cần, khách.", "viec", "don_web"),
	"bh_tkr_da_coc": ("Bán hàng, cửa hàng", "Đơn thiết kế riêng đã nhận cọc",
		"Tiền cọc đã về tài khoản, máy lập phiếu thu chờ kế toán ghi sổ; Sales gọi xác nhận với khách.", "viec", "don_web"),
	"bh_tkr_tu_van": ("Bán hàng, cửa hàng", "Khách nhờ tư vấn bánh thiết kế riêng",
		"Khách để lại tên, số điện thoại và tác phẩm quan tâm, chờ Sales gọi tư vấn.", "viec", "don_web"),
	# v630: bánh sỉ trên web (banh_si.py). Không mang số tiền.
	"bh_si_dang_ky": ("Bán hàng, cửa hàng", "Quán đăng ký đặt bánh sỉ",
		"Quán cà phê, khách sạn, nhà hàng đăng ký trên trang Bánh sỉ: tên, loại hình, lượng mỗi tuần, số Zalo.", "viec", "don_web"),
	"bh_si_don_moi": ("Bán hàng, cửa hàng", "Đơn sỉ web mới",
		"Khách sỉ vừa đặt trên web: mã đơn, ngày giao, món và số lượng; trả cuối kỳ hay chờ chuyển khoản.", "viec", "don_web"),
	"bh_si_da_tt": ("Bán hàng, cửa hàng", "Đơn sỉ web đã nhận tiền",
		"Tiền đơn sỉ trả trước đã về, máy lập phiếu thu chờ kế toán ghi sổ; Sales xác nhận ngày giao.", "viec", "don_web"),
	# v890: kết quả duyệt giá hợp đồng và nhắc hợp đồng sắp hết hạn (không mang số tiền).
	"bh_si_gia_hd": ("Bán hàng, cửa hàng", "Giá hợp đồng sỉ đã duyệt hoặc bị trả lại",
		"Kế toán đã duyệt hoặc trả lại giá hợp đồng Sales gửi cho một quán sỉ.", "viec", "don_web"),
	"bh_si_hd_het_han": ("Bán hàng, cửa hàng", "Giá hợp đồng sỉ sắp hết hạn",
		"15 ngày trước khi giá hợp đồng của quán hết hạn; hết hạn thì quán trả giá bảng được gán.", "viec", "don_web"),
	"bh_pancake_lech_tong": ("Bán hàng, cửa hàng", "Đơn web lệch tổng tiền trong sổ đơn",
		"Tổng tiền trong sổ đơn khác số máy chủ chốt; Sales kiểm trước khi gửi mã QR.", "canh_bao", "don_web"),
	"bh_ahamove_phi": ("Bán hàng, cửa hàng", "Không lấy được phí giao Ahamove",
		"Trang đặt bánh không tính được phí giao vì Ahamove không trả lời.", "canh_bao", "don_web"),
	"bh_don_web_moi": ("Bán hàng, cửa hàng", "Đơn web mới đã vào Đơn hàng Madeleine",
		"Khách vừa đặt trên web: giờ nhận, món, tổng tiền, miễn phí giao hay không.", "thong_bao", "don_web"),
	"bh_hoan_tien_xong": ("Bán hàng, cửa hàng", "Đã hoàn tiền cho khách",
		"Kế toán đã chuyển xong tiền hoàn, Sales báo khách.", "thong_bao", "ban_hang"),
	"bh_banh_thieu_ngay_mai": ("Bán hàng, cửa hàng", "Bánh khách đặt ngày mai còn thiếu",
		"17:00 và 21:00 (sửa được): món khách đặt ngày mai mà tồn và bếp đã lên chưa đủ.", "viec", "san_xuat"),
	# v653 (anh Việt 12/11/2026): ảnh bánh và số còn bán, mỗi khi bảng Kiểm bánh đổi.
	# v732: món mới đã có mã, hoặc đề xuất của Bán hàng bị trả lại (de_xuat_mon.py).
	"bh_mon_moi": ("Bán hàng, cửa hàng", "Đề xuất món mới: đã có mã hoặc bị trả lại",
		"Kế toán tạo mã cho món mới, hoặc trả lại đề xuất kèm lý do: tên món, mã, người đề xuất. Giá bán xem trên app.", "thong_bao", "ban_hang"),
	# v1100: menu đặt trước theo tháng (menu_dat_truoc.py), gửi riêng người giữ mảng, không vào nhóm.
	"bh_menu_dat_truoc": ("Bán hàng, cửa hàng", "Menu đặt trước trên web chờ duyệt",
		"08:40, trước mỗi nửa tháng 7 ngày, 3 ngày một lần: menu bánh khách đặt trước của nửa tháng tới chưa duyệt.", "viec", "ban_hang"),
	"bh_banh_co_san": ("Bán hàng, cửa hàng", "Bánh có sẵn hôm nay, kèm ảnh bánh",
		"Nhiều nhất 2 tin mỗi ngày, từ 09:00 và từ 15:00, khi số bán được đổi: ảnh từng bánh, số còn.", "ban_tin", "ban_hang"),
	# v838: máy của cửa hàng báo hỏng, hoặc quá hạn vệ sinh quá bậc một (bao_tri.py).
	"bh_bao_tri": ("Bán hàng, cửa hàng", "Máy ở cửa hàng hỏng hoặc quá hạn vệ sinh",
		"Ngay khi có người báo hỏng tủ, máy lạnh của cửa hàng; hoặc máy quá hạn vệ sinh quá 24 giờ (sửa được).", "canh_bao", "kho"),
	# v930: 08:00 bộ phận đã xin biết món mình xin đã đặt mà trễ hẹn (don_mua_cho.py).
	"bh_hang_cho_ve": ("Bán hàng, cửa hàng", "Hàng cửa hàng xin đã đặt mà trễ hẹn (08:00)",
		"08:00 mỗi sáng: món cửa hàng đã xin, Thu mua đã đặt nhà cung cấp mà quá ngày hẹn chưa về.", "viec", "kho"),
	# v656 (anh Việt 13/11): phiếu đề xuất công thức (de_xuat_cong_thuc.py).
	"bep_cong_thuc_tra_lai": ("Bếp", "Kế toán trả lại phiếu đề xuất công thức",
		"Kế toán trả phiếu đề xuất công thức về bếp kèm câu hỏi: tên bánh, câu kế toán hỏi.", "viec", "san_xuat"),
	"bep_mon_moi": ("Bếp", "Đề xuất món mới: đã có mã hoặc bị trả lại",
		"Kế toán tạo mã cho món Bếp đề xuất, hoặc trả lại kèm lý do: tên món, mã, người đề xuất.", "viec", "ban_hang"),
	"bep_ke_hoach_sx": ("Bếp", "Kế hoạch sản xuất hôm nay (05:00)",
		"05:00 sáng, kế hoạch sản xuất trong ngày đã sẵn, bếp đọc rồi chốt.", "viec", "san_xuat"),
	"bep_tkr_da_coc": ("Bếp", "Đơn thiết kế riêng đã cọc, lên lịch bếp",
		"Khách đã cọc bánh thiết kế riêng: tác phẩm, size, trang trí, ngày giờ cần bánh, ghi chú cho bếp.", "thong_bao", "san_xuat"),
	# v930 (anh Việt chọn A 21/12/2026): đơn event có chi tiết gói lên trên app (don_event.py).
	"bep_event": ("Bếp", "Đơn event mới, đổi món, huỷ; đơn đặt trước huỷ",
		"Đơn event mới, khách đổi món, huỷ. Đơn đặt trước huỷ khi đã vào yêu cầu sản xuất: món, ngày giao, lý do.", "thong_bao", "san_xuat"),
	"bep_si_don": ("Bếp", "Đơn sỉ web cần làm",
		"Đơn sỉ đã chắc chắn làm (khách trả cuối kỳ, hoặc trả trước đã xong): mã đơn, ngày giao, món và số lượng.", "thong_bao", "san_xuat"),
	"bep_lenh_sx_xuat_nvl": ("Bếp", "Lệnh sản xuất đã xuất nguyên liệu",
		"Phiếu sản xuất vừa ghi sổ: thành phẩm và nguyên liệu đã trừ kho.", "thong_bao", "san_xuat"),
	# v639 (anh Việt chọn 05/11/2026): kho nhận khai thiếu thì máy trả phần thiếu về kho bếp.
	"bep_hang_tra_thieu": ("Bếp", "Hàng chuyển đi bị nhận thiếu, đã trả lại kho bếp",
		"Cửa hàng khai nhận thiếu, máy đã lập phiếu trả phần thiếu về kho bếp; bếp kiểm lại, hỏng thì lập phiếu huỷ.", "canh_bao", "san_xuat"),
	"bep_ycsx_moi": ("Bếp", "Yêu cầu sản xuất mới",
		"Nhóm nhận ngay yêu cầu GẤP (cần hôm nay) hoặc gửi sau 20:30; yêu cầu khác xem ở chuông app và tin tổng 20:30.", "viec", "san_xuat"),
	"bep_ycsx_huy": ("Bếp", "Yêu cầu sản xuất bị huỷ",
		"Yêu cầu sản xuất đã gửi bếp vừa bị huỷ, bếp bỏ khỏi kế hoạch.", "thong_bao", "san_xuat"),
	"bep_ycsx_ngay_mai": ("Bếp", "Tổng yêu cầu sản xuất cho ngày mai (20:30)",
		"20:30 mỗi tối, một tin mỗi bếp: cộng món và số lượng của các yêu cầu cần ngày mai.", "viec", "san_xuat"),
	"bep_thieu_nvl_ngay_mai": ("Bếp", "Thiếu nguyên liệu cho yêu cầu ngày mai (20:45)",
		"20:45 mỗi tối, một tin mỗi bếp: nguyên liệu trong kho bếp không đủ làm theo công thức.", "viec", "san_xuat"),
	"bep_san_luong_ngay": ("Bếp", "Sản lượng cuối ngày từng bếp, kèm ảnh bảng (21:00)",
		"21:00 mỗi tối, một ảnh mỗi bếp: yêu cầu hôm nay, số đã làm, món còn thiếu.", "ban_tin", "san_xuat"),
	"bep_lenh_chua_xong": ("Bếp", "Lệnh sản xuất quá ngày chưa ghi hoàn tất (08:00)",
		"08:00 mỗi sáng: lệnh sản xuất từ hôm qua trở về trước chưa ghi làm xong, kho chưa có hàng.", "viec", "san_xuat"),
	# v619 (anh Việt chọn 28/10/2026): mỗi bếp một tin việc cần làm cho dữ liệu hao hụt (tin_hao_hut.py).
	"bep_du_lieu_hao_hut": ("Bếp", "Dữ liệu sản xuất cần ghi đủ (thứ Hai 08:00)",
		"Thứ Hai 08:00, từng bếp: bánh bán chưa có lệnh, lệnh không ghi số cân thật, kho bếp lâu chưa kiểm kê.", "viec", "san_xuat"),
	# v628 (anh Việt duyệt mẫu 02/11/2026): tin Tài chính, kiểm kê sáng (tin_tai_chinh.py).
	"bep_kiem_ke_sang": ("Bếp", "Kiểm kê sáng: 10 món cần đếm (07:30)",
		"07:30 mỗi sáng, một tin mỗi kho bếp: tên các món máy chia đếm hôm nay, hạn 11:00.", "viec", "kho"),
	"bep_chua_chot_ke_hoach": ("Bếp", "Kế hoạch sản xuất quá giờ chưa chốt",
		"Quá 07:00 (sửa được) mà kế hoạch hôm nay chưa ra lệnh nào.", "viec", "san_xuat"),
	"bep_chua_ghi_nhan": ("Bếp", "Lệnh hôm nay chưa ghi nhận sản lượng",
		"Quá 22:00 (sửa được) còn lệnh hôm nay chưa ghi số làm ra, một tin mỗi bếp.", "viec", "san_xuat"),
	# v838: máy của bếp báo hỏng, hoặc quá hạn vệ sinh quá bậc một (bao_tri.py).
	"bep_bao_tri": ("Bếp", "Máy ở bếp hỏng hoặc quá hạn vệ sinh",
		"Ngay khi có người báo hỏng tủ, máy lạnh của bếp; hoặc máy quá hạn vệ sinh quá 24 giờ (sửa được).", "canh_bao", "kho"),
	# v930: 08:00 bộ phận đã xin biết món mình xin đã đặt mà trễ hẹn (don_mua_cho.py).
	"bep_hang_cho_ve": ("Bếp", "Hàng bếp xin đã đặt mà trễ hẹn (08:00)",
		"08:00 mỗi sáng: món bếp đã xin, Thu mua đã đặt nhà cung cấp mà quá ngày hẹn chưa về.", "viec", "kho"),
	"tm_yeu_cau_mua": ("Thu mua", "Yêu cầu mua hàng mới",
		"Bộ phận vừa lập yêu cầu mua: tên hàng, số lượng, ngày cần.", "viec", "kho"),
	"tm_don_mua_moi": ("Thu mua", "Đơn mua hàng vừa đặt",
		"Đơn mua vừa ghi sổ: nhà cung cấp, ngày hẹn về, tên hàng, tổng tiền.", "thong_bao", "kho"),
	"tm_don_mua_tre_hen": ("Thu mua", "Đơn mua trễ hẹn chưa về đủ (08:00)",
		"08:00 mỗi sáng, chỉ báo trên app: đơn mua đã qua ngày hẹn mà hàng chưa về đủ.", "viec", "kho"),
	"tm_gia_in": ("Thu mua", "Báo giá in chờ duyệt",
		"Có báo giá của nhà in cho bao bì, ấn phẩm: gửi riêng Thu mua để duyệt giá.", "viec", "cong_no"),
	"tm_gom_mua": ("Thu mua", "Yêu cầu mua chờ gom thành đơn mua",
		"09:00 và 15:00 (sửa được): còn yêu cầu mua các bộ phận đã gửi mà thu mua chưa gom.", "viec", "kho"),
	"tm_hstt_tra_lai": ("Thu mua", "Hồ sơ thanh toán của bạn bị từ chối",
		"Kế toán hoặc giám đốc từ chối hồ sơ thanh toán, gửi đúng người lập kèm lý do.", "viec", "cong_no"),
	"tm_hstt_thu_loi": ("Thu mua", "Hồ sơ đã chuyển tiền nhưng thư báo chưa gửi",
		"Máy chưa gửi được thư báo thanh toán cho nhà cung cấp, người lập gửi lại thư.", "viec", "cong_no"),
	# v977 (anh Việt 22/12/2026, doi_chieu_ncc.py): nhà cung cấp trả lời trên trang supplier.
	"tm_ncc_doi_chieu": ("Thu mua", "Nhà cung cấp trả lời đối chiếu công nợ",
		"Nhà cung cấp xác nhận, báo lệch hoặc gửi tệp trên trang đối chiếu, gửi đúng người đã gửi thư.", "viec", "cong_no"),
	# v1060 (ncc_tra_loi.py): trả lời đơn mua trên Cổng nhà cung cấp.
	"tm_ncc_don_mua": ("Thu mua", "Nhà cung cấp trả lời đơn mua, báo lịch nghỉ",
		"Nhà cung cấp xin đổi ngày giao, báo thiếu món, báo lịch nghỉ.", "viec", "cong_no"),
	"tm_hstt_da_chi": ("Thu mua", "Hồ sơ thanh toán của bạn đã chuyển tiền",
		"Hồ sơ người lập đã chuyển tiền xong, vào nhật ký cuối ngày 22:00.", "thong_bao", "cong_no"),
	# v930 (anh Việt họp Kho 21/12/2026, don_mua_cho.py): bộ phận bấm Nhắc Thu mua
	# trên phiếu xin mua (tin Bếp, Bán hàng cùng bản ở nhóm bộ phận đó).
	"tm_bo_phan_hoi_hang": ("Thu mua", "Bộ phận hỏi hàng đã đặt chưa về",
		"Ngay khi bộ phận bấm Nhắc Thu mua trên phiếu xin mua: món, đơn đã đặt, nhà cung cấp, ngày hẹn.", "viec", "kho"),
	"tm_du_chi": ("Thu mua", "Dự chi công nợ đợt 10 và 20 đã soạn",
		"Ngày 7 và 17 (giờ sửa được): máy soạn sẵn đợt trả nhà cung cấp, thu mua thương lượng rồi gửi duyệt.", "viec", "kho"),
	"tm_hang_giao_du": ("Thu mua", "Nhà cung cấp giao dư, chờ duyệt",
		"Kho nhận hàng dư quá mức cho phép: món, số dư. Chọn nhập kho phần dư hoặc trả lại.", "viec", "kho"),
	# v1308 (anh Việt 31/12/2026, tin_kho.py): chỉ thông báo điện thoại và chuông app, không vào nhóm Zalo.
	"tm_hang_da_nhap": ("Thu mua", "Hàng bạn đặt đã nhập kho",
		"Ngay khi Kho ghi sổ phiếu nhập, báo riêng người đặt trong app: số nhận, phần còn thiếu, ảnh phiếu giao.", "thong_bao", "kho"),
	"tm_lech_phieu_giao": ("Thu mua", "Hoá đơn mua lệch hàng đã nhận (08:50)",
		"08:50 mỗi sáng, chỉ món lệch: phiếu giao, kho nhận, hoá đơn. Mỗi hoá đơn báo một lần.", "viec", "kho"),
	"kho_nhap_cho_kiem": ("Kho", "Phiếu nhập chờ kho đếm và ghi sổ",
		"Hàng của phiếu nhập đã về, chờ kho đếm rồi ghi sổ. Có hoá đơn thì báo riêng người giữ kho trên app.", "viec", "kho"),
	"kho_da_nhap": ("Kho", "Đã nhập hàng vào kho",
		"Phiếu nhập vừa ghi sổ: tên hàng, số lượng, lệch so với đơn mua, hạn lô.", "thong_bao", "kho"),
	"kho_da_chuyen": ("Kho", "Đã chuyển hàng giữa kho",
		"Phiếu điều chuyển vừa ghi sổ: kho đi, kho đến, tên hàng, số lượng.", "thong_bao", "kho"),
	"kho_da_nhan_chuyen": ("Kho", "Kho nhận đã xác nhận hàng điều chuyển",
		"Kho nhận vừa xác nhận số thực nhận; nhận thiếu thì báo kèm dòng lệch.", "thong_bao", "kho"),
	# v802: gộp một tin mỗi kho nhận (tối đa 8 phiếu), mỗi phiếu nhắc một lần, link mở đúng tập phiếu.
	"kho_chuyen_chua_nhan": ("Kho", "Hàng chuyển tới quá 2 giờ chưa xác nhận",
		"Quá 2 giờ kho nhận chưa xác nhận: báo người giữ kho, chỉ trong app, mỗi phiếu một lần.", "viec", "kho"),
	"kho_ycdc_moi": ("Kho", "Yêu cầu điều chuyển mới",
		"Bộ phận vừa gửi yêu cầu chuyển hàng giữa kho: kho đi, kho đến, tên hàng, ngày cần.", "viec", "kho"),
	"kho_ycdc_treo": ("Kho", "Yêu cầu điều chuyển treo quá 2 ngày (08:00)",
		"08:00 mỗi sáng: yêu cầu điều chuyển đã gửi quá 2 ngày mà chưa chuyển xong.", "viec", "kho"),
	"kho_nhan_thieu_ton": ("Kho", "Nhận hàng không được vì kho xuất chưa đủ hàng",
		"Kho nhận bấm xác nhận mà kho xuất chưa đủ hàng trên máy: tên hàng, kho, số lượng còn thiếu.", "canh_bao", "kho"),
	"kho_huy_cho_ghi_so": ("Kho", "Phiếu xuất huỷ chờ ghi sổ",
		"Có phiếu xuất huỷ còn nháp chờ người có quyền ghi sổ.", "viec", "kho"),
	"kho_tra_hang_du": ("Kho", "Trả nhà cung cấp phần giao dư",
		"Thu mua không giữ phần giao dư: món, số lượng, lý do, Kho để riêng chờ giao trả.", "viec", "kho"),
	"kho_da_huy": ("Kho", "Đã xuất huỷ",
		"Phiếu xuất huỷ vừa ghi sổ: kho, lý do, tên hàng, số lượng.", "thong_bao", "kho"),
	"kho_xuat_noi_bo": ("Kho", "Đã xuất dùng nội bộ",
		"Phiếu xuất nội bộ vừa ghi sổ: mục đích, tên hàng, số lượng.", "thong_bao", "kho"),
	"kho_giao_si": ("Kho", "Đã xuất giao khách sỉ",
		"Phiếu giao hàng sỉ vừa ghi sổ: khách, kho, tên hàng, số lượng.", "thong_bao", "kho"),
	"kho_kiem_ke_cho_duyet": ("Kho", "Phiếu kiểm kê chờ duyệt",
		"Phiếu kiểm kê vừa chuyển sang Chờ duyệt, kèm các dòng lệch, chỉ trong app.", "viec", "kho"),
	"kho_kiem_ke_da_ghi_so": ("Kho", "Kiểm kê đã ghi sổ",
		"Phiếu kiểm kê đã ghi sổ điều chỉnh tồn, kèm các dòng lệch.", "thong_bao", "kho"),
	"kho_kiem_ke_qua_han": ("Kho", "Phiếu kiểm kê chờ duyệt quá hạn",
		"Phiếu kiểm kê Chờ duyệt quá 24 giờ (sửa được), nhắc ghi sổ, chỉ trong app.", "viec", "kho"),
	"kho_chuyen_nvl_may_soan": ("Kho", "Phiếu chuyển nguyên liệu máy soạn cho kế hoạch",
		"00:15 (sửa được): máy gửi phiếu chuyển nguyên liệu từ Kho tổng 307 sang kho bếp.", "viec", "kho"),
	"kho_chuyen_nvl_chua_soan": ("Kho", "Phiếu chuyển nguyên liệu quá giờ chưa soạn",
		"Quá 05:00 (sửa được) phiếu chuyển nguyên liệu máy gửi hôm nay chưa chuyển hàng.", "viec", "kho"),
	"kho_lo_sap_het_han": ("Kho", "Lô sắp hết hạn trong 3 ngày (07:00)",
		"07:00 mỗi sáng, một tin mỗi kho: lô còn tồn mà hết hạn trong 3 ngày.", "viec", "kho"),
	"kho_ton_duoi_muc": ("Kho", "Tồn kho dưới mức tối thiểu (07:00)",
		"07:00 mỗi sáng, một tin mỗi kho: món có tồn thấp hơn mức tối thiểu đã khai.", "viec", "kho"),
	"kho_ton_quay_cuoi_ngay": ("Kho", "Tồn bánh cuối ngày từng chi nhánh, kèm ảnh bảng (23:00)",
		"23:00 mỗi tối, một ảnh mỗi chi nhánh: đầu ngày, nhập, bán, hỏng, còn lại của từng bánh.", "ban_tin", "kho"),
	"kho_ton_am": ("Kho", "Tồn âm trên máy (08:00)",
		"08:00 mỗi sáng: món đang âm kho, tức còn phiếu nhập hay sản xuất chưa ghi.", "viec", "kho"),
	# v1085 (anh Việt 26/12/2026): Kho tổng 307 có phiếu 10 món mỗi sáng như bếp (tin_tai_chinh.py).
	"kho_kiem_ke_sang": ("Kho", "Kiểm kê sáng Kho tổng: 10 món cần đếm (07:30)",
		"07:30 mỗi sáng: tên các món máy chia cho Kho tổng 307 đếm hôm nay, hạn 11:00.", "viec", "kho"),
	"kho_hang_nam_im": ("Kho", "Hàng nằm im 30 ngày (Thứ Hai 08:05)",
		"Thứ Hai hằng tuần: nguyên liệu, bao bì còn tồn mà 30 ngày không xuất lần nào.", "thong_bao", "kho"),
	# v838 (anh Việt chọn hướng B 16/12/2026): sổ Thiết bị và bảo trì (bao_tri.py).
	"kho_bao_tri_sang": ("Kho", "Máy cần vệ sinh, sửa hôm nay (06:00)",
		"06:00 (sửa được) khi việc bảo trì máy đang bật: máy hỏng, quá hạn, còn 7 ngày tới hạn.", "viec", "kho"),
	"kho_bao_tri": ("Kho", "Máy báo hỏng, máy của kho quá hạn vệ sinh",
		"Ngay khi có người báo hỏng bất kỳ tủ, máy lạnh nào; hoặc máy của kho quá hạn vệ sinh quá 24 giờ (sửa được).", "canh_bao", "kho"),
	# v1344 (anh Việt 01/01/2027, so_xe.py): chỉ người đang giữ xe nhận, không vào nhóm.
	"kho_xe_giao": ("Kho", "Xe giao hàng tới hạn thay nhớt, kiểm tra, giấy tờ (07:40)",
		"07:40 mỗi sáng, nhắn riêng người đang giữ xe: sắp tới hạn nhắc một lần, trễ thì mỗi tuần một lần.", "viec", "kho"),
	# v622 (anh Việt 30/10/2026): phân hệ Tuyển dụng (tuyen_dung.py). Người tốt nộp nhiều
	# nơi cùng lúc, nên tin quan trọng nhất là hồ sơ quá 24 giờ chưa ai gọi.
	"ns_ung_vien_moi": ("Nhân sự", "Hồ sơ ứng tuyển mới",
		"Có người vừa nộp hồ sơ (web, mã QR hoặc quản lý thêm tay): tên, số điện thoại, vị trí, ca rảnh.", "viec", "tuyen_dung"),
	"ns_ung_vien_qua_han": ("Nhân sự", "Hồ sơ quá 24 giờ chưa ai gọi",
		"Mỗi giờ: hồ sơ còn Mới nhận đã nộp quá 24 giờ, mỗi hồ sơ nhắc một lần.", "viec", "tuyen_dung"),
	# v712 (anh Việt 03/12/2026): nhắc quên chấm công (cham_cong.nhac_quen_cham), bật ở Cài đặt chấm công.
	"ns_quen_cham": ("Nhân sự", "Nhắc quên chấm công",
		"Tới giờ ca mà chưa chấm vào, hoặc hết ca chưa chấm ra: tên người và ca, mỗi ca nhắc một lần cho mỗi đầu.", "viec", "tuyen_dung"),
	# v752 (anh Việt duyệt 08/12/2026): Công việc của ca (cong_viec.py).
	"ns_viec_nhac": ("Nhân sự", "Nhắc việc của ca sắp hết hạn",
		"Trước hạn 15 hoặc 30 phút: việc còn Chưa làm, ai làm, ở đâu, trước mấy giờ, link mở đúng việc.", "viec", "tuyen_dung"),
	"ns_viec_khong": ("Nhân sự", "Việc của ca không làm được",
		"Nhân viên bấm Không làm được kèm lý do: tên việc, người báo, ca, lý do để quản lý xét.", "viec", "tuyen_dung"),
	"ns_viec_danh_gia": ("Nhân sự", "Điểm hoàn thành việc dưới mức",
		"Quản lý bấm Đưa vào đánh giá trên màn Điểm hoàn thành việc: danh sách người dưới mức điểm tháng.", "viec", "tuyen_dung"),
	# v876 (Test chấm công 16/12/2026): nhà mạng đổi địa chỉ, ghim điểm làm lệch (cham_cong.bao_soat_diem).
	"ns_diem_lech": ("Nhân sự", "Điểm làm cần sửa mạng hoặc vị trí (08:15)",
		"08:15 mỗi sáng: Wifi điểm làm đổi địa chỉ, hoặc ghim vị trí lệch chỗ nhân viên chấm. Mỗi vấn đề báo một lần.", "viec", "tuyen_dung"),
	# v794 (anh Việt chốt 11/12/2026): tự khoá kỳ công, gửi tệp tính lương, phiếu biến động nhân sự.
	"ns_khoa_ky": ("Nhân sự", "Kỳ công chưa tự khoá được",
		"Tới ngày tự khoá mà còn dòng Cần sửa, yêu cầu chờ duyệt: tên người, mỗi ngày một tin tới khi khoá.", "viec", "tuyen_dung"),
	"ns_gui_luong": ("Nhân sự", "Gửi tệp tính lương cho Phòng Nhân sự",
		"Khoá kỳ xong: đã gửi tệp tính lương (người nhận, số người), hoặc lỗi kèm lý do để Kế toán bấm Gửi lại.", "viec", "tuyen_dung"),
	"ns_bien_dong": ("Nhân sự", "Phiếu biến động nhân sự chờ duyệt",
		"Quản lý đề xuất nghỉ việc, đổi lương, phụ cấp, cấp quản lý của một người: chờ Kế toán hoặc giám đốc duyệt.", "viec", "tuyen_dung"),
	# anh Việt 29/12/2026: nhac_duyet_ns._zalo.
	"ns_don_cho_duyet": ("Nhân sự", "Đơn nhân sự chờ bạn duyệt",
		"Zalo riêng cho người duyệt chưa bật thông báo trên app: ai gửi, loại đơn, hạn 24 giờ.", "viec", "tuyen_dung"),
	# v943 (anh Việt 22/12/2026): ho_so_qua_han.bao_ke_toan.
	"ns_ho_so_qua_han": ("Nhân sự", "Nhân viên quá hạn bổ sung hồ sơ (08:20)",
		"Nhân viên quá hạn 30 ngày mà hồ sơ còn thiếu, nhắc lại mỗi 7 ngày: tên người, link mở đúng hồ sơ.", "viec", "tuyen_dung"),
	# v644 (anh Việt duyệt 07/11/2026): bánh đưa lên web chờ Marketing thêm ảnh (banh_web.py).
	"mkt_banh_cho_anh": ("Marketing", "Bánh mới chờ ảnh trên web",
		"Ngay khi có người bấm Đưa lên web, và 08:41 mỗi sáng còn bánh chưa có ảnh: khách chưa thấy các bánh này.", "viec", "don_web"),
	# v645 (anh Việt duyệt 08/11/2026): tổng kết ưu đãi gửi khách qua Zalo (zalo_kich_ban.bao_cao_tuan).
	# v732: món mới đã có mã, hoặc đề xuất của Marketing bị trả lại (de_xuat_mon.py).
	"mkt_mon_moi": ("Marketing", "Đề xuất món mới: đã có mã hoặc bị trả lại",
		"Kế toán tạo mã cho món mới, hoặc trả lại đề xuất của Marketing kèm lý do: tên món, mã, người đề xuất.", "thong_bao", "ban_hang"),
	"mkt_bao_cao_uu_dai": ("Marketing", "Báo cáo ưu đãi Zalo (Thứ Hai 09:07)",
		"Thứ Hai hằng tuần: tin đã gửi khách, mã đã phát và đã dùng, doanh thu từ mã, hiệu quả so với nhóm đối chứng.", "ban_tin", "ban_hang"),
	# v646 (Minh Vũ báo 09/11/2026): Zalo từ chối tin cho khách vì dữ liệu không khớp mẫu.
	"mkt_zalo_mau_loi": ("Marketing", "Tin Zalo cho khách đang dừng vì lệch mẫu",
		"Zalo từ chối tin của một kịch bản vì dữ liệu lệch mẫu đã duyệt; tin để chờ, báo một lần mỗi ngày.", "canh_bao", "ban_hang"),
	# v662 (anh Việt 15/11/2026): bài đăng mạng xã hội (bai_dang.py).
	"mkt_bai_cho_duyet": ("Marketing", "Bài đăng chờ Marketing duyệt",
		"Người soạn không có quyền duyệt vừa gửi một bài đăng mạng xã hội cho Marketing duyệt.", "viec", "don_web"),
	"mkt_bai_dang_den_gio": ("Marketing", "Đến giờ đăng tay bài đăng",
		"Bài đã duyệt và hẹn giờ tới giờ đăng: các kênh chưa tự đăng được chờ Marketing đăng tay.", "viec", "don_web"),
	# v666 (anh Việt 17/11/2026): Marketing gửi giám đốc duyệt; giám đốc duyệt, đồng ý nội dung hay trả lại.
	"mkt_bai_gd_duyet": ("Marketing", "Giám đốc duyệt hoặc trả lại bài đăng",
		"Giám đốc vừa duyệt, đồng ý nội dung hoặc trả lại kèm góp ý một bài đăng gửi giám đốc duyệt.", "viec", "don_web"),
	# v949 (anh Việt 22/12/2026): brief thiết kế (brief_thiet_ke.py), gửi riêng đúng người tới lượt.
	"mkt_brief": ("Marketing", "Brief thiết kế tới lượt bạn",
		"Brief mới, đổi yêu cầu, chờ duyệt, cần sửa, đã duyệt, tới hạn (08:20), giá in: gửi riêng đúng người giữ.", "viec", "don_web"),
	# v1073 (anh Việt chọn 26/12/2026): bánh làm để chụp hình (banh_chup_hinh.py), gửi riêng người xin.
	"mkt_banh_chup_xong": ("Marketing", "Bánh chụp hình đã xong",
		"Bếp vừa làm xong bánh xin để chụp hình, quay phim: gửi riêng người xin, kèm phiếu xuất dùng đã soạn sẵn.", "viec", "don_web"),
	# v954: việc trong kế hoạch marketing, gửi riêng đúng người được giao.
	"mkt_ke_hoach": ("Marketing", "Việc kế hoạch marketing của bạn",
		"Việc mới giao, việc tới hạn (08:20, gom một tin), ngân sách duyệt hay trả lại: gửi riêng đúng người.", "viec", "don_web"),
	# v956: quán đang chào bánh sỉ (tim_khach_si.py), gửi riêng người phụ trách.
	# v958: đợt giảm giá Food App được duyệt hay trả lại, gửi riêng người lập.
	"mkt_giam_gia_app": ("Marketing", "Giảm giá Food App tới lượt bạn",
		"Đợt giảm giá được duyệt (cần cài trên sàn) hay bị trả lại: gửi riêng đúng người lập.", "viec", "don_web"),
	"mkt_khach_si_hen": ("Marketing", "Quán sỉ tới hẹn liên hệ",
		"Quán mới giao cho bạn theo, quán tới ngày hẹn gọi lại (08:20, gom một tin): gửi riêng đúng người phụ trách.", "viec", "don_web"),
	# v674 (anh Việt 18/11/2026): đọc chi phí quảng cáo Meta (quang_cao_meta.py) bị dừng.
	"mkt_meta_loi": ("Marketing", "Đọc chi phí quảng cáo Meta bị dừng",
		"Mã Meta hết hạn, thiếu quyền hoặc bị từ chối: số chi quảng cáo ngừng cập nhật. Mỗi lỗi báo một lần mỗi ngày.", "canh_bao", "he_thong"),
	# v762 (anh Việt 09/12/2026): gợi ý quảng cáo Meta tuần (quang_cao_meta_gio.py).
	"mkt_meta_goi_y": ("Marketing", "Gợi ý quảng cáo Meta (Thứ Hai 08:17)",
		"Thứ Hai: tối đa 3 gợi ý từ số 14 ngày (ngân sách chiến dịch, khung giờ tốn tiền, khung giờ tốt).", "ban_tin", "ban_hang"),
	"ht_email_loi": ("Hệ thống", "Email của tiệm không gửi được",
		"Trong một giờ có từ 5 thư lỗi; báo lại sau 3 giờ nếu còn lỗi.", "canh_bao", "he_thong"),
	"ht_phat_hanh": ("Hệ thống", "Bản tin cập nhật app sau mỗi deploy",
		"App vừa lên bản mới: thêm gì, bộ phận cần làm gì.", "phat_hanh", "phat_hanh"),
	# v641 (anh Việt duyệt 06/11/2026): đối soát qua hộp thư doisoat@ (doi_soat_thu.py).
	"ht_ds_hop_thu_loi": ("Hệ thống", "Không đọc được hộp thư đối soát doisoat@",
		"Đọc hộp thư đối soát lỗi 2 lần liên tiếp (sai mật khẩu, hộp thư đầy, mất kết nối).", "canh_bao", "he_thong"),
	# v678 (anh Việt 20/11/2026): tệp đối soát đọc lỗi là việc sửa mẫu đọc, chuyển từ
	# nhóm Kế toán (kt_ds_tep_loi, đã bỏ) sang nhóm Hệ thống.
	"ht_ds_tep_loi": ("Hệ thống", "Tệp đối soát đọc lỗi, cần sửa mẫu đọc",
		"Ngay khi tệp trong thư đối tác đọc lỗi hoặc thư báo cáo không có tệp đọc được.", "canh_bao", "he_thong"),
}

# v817 (anh Việt 13/12/2026: "138 loại tin nhiều quá lại còn trùng nhau"): người dùng
# tích ở ô Tin nhận theo danh mục GOM (34 loại, tách theo bộ phận), không theo 138 mã
# nguồn ở trên. Mã nguồn vẫn là mã ghi trên từng tin (chuông, chống trùng, kiểm lại).
# TIN_GOP: mã gom -> (bộ phận, tên, giải thích, nhóm hiển thị, [mã nguồn]); GOP: mã nguồn -> mã gom.
TIN_GOP, GOP = tin_gop.dung_danh_muc(TIN, BO_PHAN)

# Codex #413 P2: tin "việc cần làm" phải kiểm lại việc còn mở ngay trước khi
# gửi. Mã kiểm -> hàm(nguon) trả True nếu việc vẫn cần làm. Chỉ tra trong bảng
# này, không gọi hàm theo tên tuỳ ý.
DIEU_KIEN = {
	# v1100: menu tháng đó đã duyệt thì bỏ tin nhắc.
	"menu_dat_truoc_con_cho": "vagabond.menu_dat_truoc.con_cho",
	# v1071: phiếu nhập đã ghi sổ hoặc đã xoá trước giờ gom thì bỏ tin chờ đếm.
	"pnk_cho_dem": "vagabond.tin_kho.con_cho_dem",
	# v949: brief thiết kế đã sang bước khác thì bỏ tin của bước cũ.
	"brief_con_mo": "vagabond.brief_thiet_ke.con_mo",
	# v954: kế hoạch marketing đã qua bước đó, hoặc hết việc tới hạn, thì bỏ tin.
	"ke_hoach_mkt_con_mo": "vagabond.ke_hoach_marketing.con_mo",
	# v956: quán đã đổi người, đã đóng hoặc hết quán tới hẹn thì bỏ tin.
	# v958: đợt giảm giá đã qua bước đó thì bỏ tin.
	"giam_gia_app_con_mo": "vagabond.giam_gia_app.con_mo",
	"tim_khach_si_con_mo": "vagabond.tim_khach_si.con_mo",
	# v712: tin nhắc quên chấm công bị giữ qua giờ im; mọi người trong tin đã chấm hoặc ca đã qua thì bỏ.
	"quen_cham": "vagabond.cham_cong.con_quen_cham",
	# v752: nhắc việc của ca đã xong, đã báo không làm được hoặc đã quá hạn thì bỏ.
	"viec_chua_xong": "vagabond.cong_viec.con_viec_chua_xong",
	"cho_duyet_truoc_erp": "vagabond.cong_no_ncc.con_cho_duyet_truoc_erp",
	# v597: đặt bàn, đăng ký tiệc đã có người xác nhận hoặc huỷ thì không nhắc nữa.
	"dat_ban_cho": "vagabond.dat_ban.con_cho_xac_nhan",
	"tiec_cho": "vagabond.tiec_web.con_cho_xac_nhan",
	# v622: hồ sơ đã có người liên hệ thì không nhắc nữa.
	"ung_vien_moi": "vagabond.tuyen_dung.con_moi_nhan",
	# v638: đơn gọi món tại bàn đã có quầy nhận, từ chối hay hết hạn thì thôi.
	"goi_mon_cho": "vagabond.goi_mon_ban.con_cho_nhan",
	# v662: đơn giao của quầy đã có người xác nhận hay từ chối thì thôi.
	"weborder_cho": "vagabond.don_quay.con_cho_xac_nhan",
	# v639: lời gọi nhân viên đã có người tới bàn hay quá 30 phút thì thôi.
	"tro_giup_cho": "vagabond.goi_mon_ban.con_tro_giup",
	"tang_cho_ql": "vagabond.hang_tang.con_cho_ql",
	# v641: thư đối soát về muộn trong giờ im thì không nhắc nữa.
	"ds_thieu_thu": "vagabond.doi_soat_thu.con_thieu_thu",
	# v644: Marketing đã thêm ảnh (hết Chờ ảnh) thì không nhắc nữa.
	"banh_cho_anh": "vagabond.banh_web.con_cho_anh",
	# v802: phiếu điều chuyển trong tin đã được kho nhận xác nhận hết (hoặc huỷ) thì bỏ.
	"dc_chua_nhan": "vagabond.tin_kho.con_chua_nhan",
	# v943: nhân viên đã bổ sung đủ hồ sơ thì bỏ tin.
	"ho_so_qua_han": "vagabond.ho_so_qua_han.con_qua_han",
	# v930: hồ sơ thanh toán đã sang bước khác thì bỏ tin của bước cũ.
	"hstt_cho_ke_toan": "vagabond.tin_ho_so_tt.con_cho_ke_toan",
	"hstt_cho_giam_doc": "vagabond.tin_ho_so_tt.con_cho_giam_doc",
	"hstt_con_cho_gd": "vagabond.tin_ho_so_tt.con_ho_so_cho_gd",
	"hstt_da_duyet": "vagabond.tin_ho_so_tt.con_da_duyet",
	"hstt_tu_choi": "vagabond.tin_ho_so_tt.con_tu_choi",
	# v1198: máy vừa ghi sổ ngay sau chữ ký giám đốc thì bỏ tin nhờ kế toán chuyển tiền.
	"app_da_duyet": "vagabond.duyet_chi.con_cho_chuyen_tien",
	"hstt_thu_chua_gui": "vagabond.tin_ho_so_tt.con_thu_chua_gui",
}

# v802 (anh Việt 13/12/2026): tin Việc cần làm đến lúc gửi chỉ nhắc phần CHƯA xong. Mã kiểm -> hàm
# (nguon) trả nội dung soạn lại với trạng thái hiện tại (None: giữ tin cũ). Gọi ngay trước khi gửi,
# sau bước kiểm lại, cả khi gửi lại sau lỗi mạng và khi xả giờ im. Chỉ tra trong bảng này.
SOAN_LAI = {
	"viec_chua_xong": "vagabond.cong_viec.soan_lai_nhac",
	"dc_chua_nhan": "vagabond.tin_kho.soan_lai_chua_nhan",
	"ho_so_qua_han": "vagabond.ho_so_qua_han.soan_lai",
}
BO_QUA = "Bỏ qua (đã xử lý)"
CHO_GUI = "Chờ gửi"
DANG_GUI = "Đang gửi"
CHUA_RO = "Chưa rõ"
# v817: tin giữ lại tới giờ gom (tin_gop.GIO_GOM), rồi mỗi nhóm nhận một tin gộp.
HOAN_GOM = "Hoãn gom"
# v1071: dòng sổ không gửi Zalo, chỉ để chuông trong app đọc (tin_gop.VAN_VAO_CHUONG).
TRONG_APP = "Trong app"
# Dòng nằm "Đang gửi" quá chừng này phút là worker đã chết TRƯỚC khi gọi Zalo
# (trước khi gọi máy luôn đổi sang "Chưa rõ"), nên trả về Chờ gửi là an toàn.
KET_PHUT = 10
NHOM_TAT = "Nhóm đã tắt hoặc bị gỡ khỏi bảng."
# v870: người nối Zalo riêng đã tắt loại tin này hoặc đổi bộ phận sau khi tin xếp hàng.
RIENG_THOI_NHAN = "Người nhận riêng không còn nhận loại tin này."
# Codex #425 vòng 11: kết quả nội bộ của _goi khi lỗi mạng xảy ra TRƯỚC khi gửi
# được gì tới Zalo (DNS, không mở được kết nối). Không ghi vào sổ: dòng được trả
# về trạng thái chờ để gửi lại. Lỗi mạng không rõ đã gửi hay chưa thì là Chưa rõ.
MANG_LOI = "Chưa kết nối được Zalo"
LOI_CHUA_GUI = ("ConnectTimeout", "ConnectTimeoutError", "NewConnectionError", "NameResolutionError",
	"gaierror", "ConnectionRefusedError", "ProxyError")


# ------------------------------------------------------------------ THUẦN

def tach_tin(chu):
	"""THUẦN: tin nhiều dòng soạn sẵn (khuôn tin Lark cũ) -> (tiêu đề, các dòng).

	v597: các nơi từng bắn Lark giữ nguyên hàm soạn chữ (đã có ca kiểm nội dung),
	chỉ đổi đường gửi sang bao(). Dòng đầu là tiêu đề, bỏ dòng trống."""
	ds = [x.strip() for x in str(chu or "").splitlines() if x.strip()]
	return (ds[0] if ds else ""), ds[1:]


def chu_chua_nhom(loai, chu_de, nguon=None, ma_tin=None):
	"""THUẦN: (tiêu đề, lời) Error Log khi bao() không ghi được dòng tin nào.

	v597 Codex #481: Zalo tắt hoặc chưa có nhóm bật nhận đúng loại và chủ đề thì
	bao() trả rỗng mà không ném lỗi; người trực phải biết để gán nhóm và báo tay.
	v604: tin có mã thì gọi đúng tên tin (người trực tìm đúng ô cần tích)."""
	ten_tin = TIN.get(ma_tin, (None, None))[1] if ma_tin else None
	if ten_tin:
		tieu_de = "Zalo: chưa có nhóm nhận tin %s" % ten_tin
		loi = ("Tin \"%s\" không ghi được cho nhóm Zalo nào: Zalo đang tắt hoặc chưa nhóm nào bật nhận "
			"tin này. Vào Cài đặt lõi, mục Thông báo, mở nhóm cần nhận, tích tin này ở phần Tin nhận." % ten_tin)
		if nguon:
			loi += " Chứng từ %s chưa được báo, cần báo tay." % nguon
		return tieu_de[:140], loi
	ten_loai = LOAI.get(loai, ("", loai))[1]
	ten_cd = TEN_CHU_DE.get(chu_de, chu_de)
	tieu_de = "Zalo: chưa có nhóm nhận %s, chủ đề %s" % (ten_loai, ten_cd)
	loi = ("Tin %s, chủ đề %s không ghi được cho nhóm Zalo nào: Zalo đang tắt hoặc chưa có nhóm bật "
		"nhận đúng loại và chủ đề. Vào Cài đặt lõi, mục Thông báo, gán nhóm." % (ten_loai, ten_cd))
	if nguon:
		loi += " Chứng từ %s chưa được báo, cần báo tay." % nguon
	return tieu_de[:140], loi


# v670 (Minh Vũ 17/11: nhóm cửa hàng không nhận tin đơn giao vì nhóm đã tích danh
# sách Tin nhận từ trước, tin mới ra không tự vào). Mỗi mã tin MỚI mà nhóm đã chọn
# lọc cần nhận thì khai ở đây một mã MỐC đã có: nhóm nào đang nhận mã mốc thì bản
# vá của bản đó tích thêm mã mới (tich_theo_moc). Nhóm để trống Tin nhận vẫn nhận tất.
TIN_MOC = {
	"mkt_brief": "mkt_bai_cho_duyet",
	"tm_gia_in": "tm_yeu_cau_mua",
	"bgd_brief_cho_duyet": "bgd_app_cho_duyet",
	"mkt_ke_hoach": "mkt_bai_cho_duyet",
	"mkt_khach_si_hen": "mkt_bai_cho_duyet",
	"mkt_giam_gia_app": "mkt_bai_cho_duyet",
	"bgd_giam_gia_app": "bgd_app_cho_duyet",
	"bgd_ke_hoach_cho_duyet": "bgd_app_cho_duyet",
	"mkt_bai_gd_duyet": "mkt_bai_cho_duyet",
	"bh_weborder_moi": "bh_goi_mon_tai_ban",
	# v727: nhóm đang nhận tin đơn giao mới nhận thêm tin tài xế GreenSM huỷ.
	"bh_weborder_tx_huy": "bh_weborder_moi",
	# v678: nhóm quầy đang nhận tin gọi món tại bàn nhận thêm tin bàn đã chuyển khoản.
	"bh_ban_da_chuyen_khoan": "bh_goi_mon_tai_ban",
	# v678: nhóm đang nhận tin hộp thư đối soát lỗi nhận thêm tin tệp đối soát đọc lỗi.
	"ht_ds_tep_loi": "ht_ds_hop_thu_loi",
	# v838: tin bảo trì máy tới nhóm đang nhận tin cùng kiểu của bộ phận đó.
	"kho_bao_tri_sang": "kho_ton_am",
	# v1085: phiếu 10 món mỗi sáng của Kho tổng.
	"kho_kiem_ke_sang": "kho_ton_am",
	"kho_bao_tri": "kho_nhan_thieu_ton",
	"bh_bao_tri": "bh_weborder_moi",
	"bep_bao_tri": "bep_ycsx_moi",
	# v930: nhóm bếp đang nhận tin đơn thiết kế riêng đã cọc nhận thêm tin đơn event.
	"bep_event": "bep_tkr_da_coc",
	"bgd_bao_tri_qua_han": "bgd_kiem_ke_qua_han",
	# v930: hàng đã đặt chưa về (don_mua_cho.py) tới nhóm đang nhận tin cùng bộ phận.
	# v1053: nhà cung cấp giao dư, hoá đơn lệch hàng đã nhận (nhan_du.py, lech_phieu_giao.py).
	"tm_hang_giao_du": "tm_yeu_cau_mua",
	"tm_lech_phieu_giao": "tm_yeu_cau_mua",
	"kho_tra_hang_du": "kho_nhap_cho_kiem",
	"kt_hd_mua_thay_the": "kt_tien_chua_gan",
	"tm_bo_phan_hoi_hang": "tm_yeu_cau_mua",
	"bep_hang_cho_ve": "bep_ycsx_moi",
	"bh_hang_cho_ve": "bh_weborder_moi",
}

# Rà trước phát hành #779 (15/12/2026): tin có thể mang thông tin người ngoài (hồ sơ ứng
# viên) chỉ tới nhóm đã TÍCH RÕ mã nguồn hoặc mã gom của nó. Không tự tích theo mốc, nhóm
# để trống Tin nhận (nhận theo Loại tin, Chủ đề) không nhận. Chưa nhóm nào chọn thì không
# gửi Zalo, việc nằm lại trong app (màn Ứng viên).
# v1382: nhật ký cuối ngày cũng vậy, nhóm để trống Tin nhận không nhận, tin nằm ở chuông app.
CHI_KHI_TICH = frozenset({"bgd_ung_vien_qua_han"} | set(tin_gop.NHAT_KY))


def tin_them_theo_moc(tin_nhan, moi, moc):
	"""THUẦN (v670): chuỗi Tin nhận mới của một nhóm khi tích thêm `moi` cho nhóm
	đang nhận `moc`; None nếu không đổi (nhóm nhận tất cả, chưa nhận mốc, đã có)."""
	cu = [m.strip() for m in str(tin_nhan or "").replace(";", ",").split(",") if m.strip()]
	# v817: nhóm đã đổi sang mã gom thì mốc tính theo mã gom của mốc, và tích mã gom
	# của tin mới (đã có thì thôi: tin mới tự tới nhóm qua mã gom).
	dang_nhan_moc = moc in cu or GOP.get(moc) in cu
	moi = GOP.get(moi, moi) if GOP.get(moc) in cu else moi
	if not cu or not dang_nhan_moc or moi in cu or GOP.get(moi) in cu:
		return None
	return ", ".join(cu + [moi])


def tich_theo_moc(cac_ma):
	"""v670: tích các mã tin mới (khoá trong TIN_MOC) cho nhóm đang nhận mã mốc của
	nó. Bản vá của từng bản gọi với đúng các mã mới của bản đó, một lần; nhóm đã
	bỏ tích sau đó không bị tích lại ở bản sau. Trả số nhóm đã đổi."""
	for ma in cac_ma:
		if ma not in TIN or ma not in TIN_MOC or TIN_MOC[ma] not in TIN:
			raise Exception("kenh_zalo.tich_theo_moc: mã tin %s chưa khai trong TIN hoặc TIN_MOC" % ma)
	if not frappe.db.has_column("Vagabond Kenh Zalo", "tin_nhan"):
		return 0
	rows = frappe.get_all("Vagabond Kenh Zalo", filters={"parenttype": "Vagabond Settings", "parentfield": "zalo_nhom"},
		fields=["name", "tin_nhan"], order_by="idx asc", limit_page_length=0)
	doi = 0
	for r in rows:
		tn, moi = r.get("tin_nhan"), None
		for ma in cac_ma:
			moi = tin_them_theo_moc(tn, ma, TIN_MOC[ma]) or moi
			tn = moi or tn
		if moi:
			frappe.db.set_value("Vagabond Kenh Zalo", r["name"], "tin_nhan", moi, update_modified=False)
			doi += 1
	frappe.clear_cache(doctype="Vagabond Settings")
	return doi


def rut_tin_khoi_nhom():
	"""v1071 (anh Việt chọn 26/12/2026 "Rút 6 loại, giữ đơn web"): bỏ khỏi ô Tin nhận của các nhóm
	Zalo những tin không còn báo nhóm (tin_gop.RUT_KHOI_NHOM), và để kẹt ghi sổ, đơn chưa ghi sổ
	(tin_gop.CHI_KE_TOAN) cho riêng nhóm Kế toán. Mã gom có chứa tin bị rút được tách thành các mã
	nguồn còn lại, nhóm không nhận thêm tin nào. Không commit. Trả số nhóm đã đổi."""
	if not frappe.db.has_column("Vagabond Kenh Zalo", "tin_nhan"):
		return 0
	rows = frappe.get_all("Vagabond Kenh Zalo", filters={"parenttype": "Vagabond Settings", "parentfield": "zalo_nhom"},
		fields=["name", "tin_nhan", "bat", "chat_id"], order_by="idx asc", limit_page_length=0)
	doi = tin_gop.rut_khoi_cac_nhom(rows, TIN_GOP)
	for ten, moi in doi.items():
		frappe.db.set_value("Vagabond Kenh Zalo", ten, "tin_nhan", moi, update_modified=False)
	if doi:
		frappe.clear_cache(doctype="Vagabond Settings")
	return len(doi)


def rut_nhat_ky_khoi_nhom():
	"""v1382 (anh Việt 01/01/2027): nhóm Zalo thôi nhận nhật ký cuối ngày (tin_gop.NHAT_KY). Tin đang
	giữ chờ 22:00 của các nhóm chuyển sang chuông app, không gửi thêm một lượt sau khi lên bản.
	Người nối Zalo riêng không đụng tới. Không commit. Trả (số nhóm đã đổi, số tin đã chuyển)."""
	if not frappe.db.has_column("Vagabond Kenh Zalo", "tin_nhan"):
		return 0, 0
	rows = frappe.get_all("Vagabond Kenh Zalo", filters={"parenttype": "Vagabond Settings", "parentfield": "zalo_nhom"},
		fields=["name", "tin_nhan", "bat", "chat_id"], order_by="idx asc", limit_page_length=0)
	doi = tin_gop.rut_nhat_ky(rows, TIN_GOP)
	for ten, o in doi.items():
		frappe.db.set_value("Vagabond Kenh Zalo", ten, o, update_modified=False)
	if doi:
		frappe.clear_cache(doctype="Vagabond Settings")
	chat = sorted({str(r.get("chat_id") or "").strip() for r in rows} - {""})
	giu = frappe.get_all("Vagabond Tin Kenh", filters={"chat_id": ["in", chat], "ma_tin": ["in", list(tin_gop.NHAT_KY)],
		"trang_thai": ["in", [CHO_GUI, HOAN_GOM, "Hoãn giờ im"]]}, pluck="name", limit_page_length=0) if chat else []
	for ten in giu:
		frappe.db.set_value("Vagabond Tin Kenh", ten, {"trang_thai": TRONG_APP, "luc_gui": now_datetime(), "ma_lo": None},
			update_modified=False)
	return len(doi), len(giu)


def doi_sang_tin_gop():
	"""v817: đổi ô Tin nhận của mọi nhóm Zalo từ mã nguồn sang mã gom (TIN_GOP).

	Nhóm nhận ĐÚNG các tin như trước (tin_gop.doi_tin_nhan: tích đủ cả loại mới đổi sang
	mã gom, tích một phần giữ mã nguồn), không nhận thêm tin nào. Nhóm để trống giữ
	nguyên. Tin mới bgd_ung_vien_qua_han không tự tích (CHI_KHI_TICH). Chạy lại không đổi.
	Không commit (bản vá chạy giữa lượt cập nhật site). Trả số nhóm đã đổi."""
	if not frappe.db.has_column("Vagabond Kenh Zalo", "tin_nhan"):
		return 0
	rows = frappe.get_all("Vagabond Kenh Zalo", filters={"parenttype": "Vagabond Settings", "parentfield": "zalo_nhom"},
		fields=["name", "tin_nhan"], order_by="idx asc", limit_page_length=0)
	doi = 0
	for r in rows:
		moi = tin_gop.doi_tin_nhan(r.get("tin_nhan"), GOP, TIN_GOP)
		if moi:
			frappe.db.set_value("Vagabond Kenh Zalo", r["name"], "tin_nhan", moi, update_modified=False)
			doi += 1
	if doi:
		frappe.clear_cache(doctype="Vagabond Settings")
	return doi


def tach_ds(s):
	"""THUẦN: "viec, canh_bao" -> {"viec", "canh_bao"}; rỗng -> set()."""
	return {x.strip() for x in str(s or "").replace(";", ",").split(",") if x.strip()}


def soan_tin(loai, tieu_de, dong=None, link=None, nguoi=None, han=None):
	"""THUẦN: một tin chữ cho Zalo, không quá TOI_DA_KY_TU ký tự.

	Codex #410: tin nói rõ việc gì, ai phụ trách, hạn, một đường mở đúng màn."""
	bt, ten = LOAI.get(loai, ("ℹ️", "Thông báo"))
	ra = ["%s %s: %s" % (bt, ten.upper(), (tieu_de or "").strip())]
	for d in (dong or []):
		d = str(d or "").strip()
		if d:
			ra.append("- " + d)
	if nguoi:
		ra.append("Phụ trách: %s" % nguoi)
	if han:
		ra.append("Hạn: %s" % han)
	if link:
		ra.append("Mở: %s" % link)
	tin = "\n".join(ra)
	if len(tin) > TOI_DA_KY_TU:
		duoi = ("\nMở: %s" % link) if link else ""
		tin = tin[:TOI_DA_KY_TU - len(duoi) - 2].rstrip() + "…" + duoi
	return tin


# v613 (anh Việt 27/10/2026): tin đơn hàng không hiện tổng tiền. Luật gom về MỘT chỗ:
# tin của các bộ phận ngoài danh sách dưới đây không được mang số tiền. Nơi phát đã soạn
# không tiền; cửa ghi sổ tin vẫn lọc lần cuối để một chỗ quên không lọt ra nhóm.
BO_PHAN_DUOC_TIEN = ("Ban giám đốc", "Hoá đơn, kế toán", "Hệ thống")
# v1229: "12 Đ. Lê Lợi" (Đ. là Đường) từng bị coi là 12 đồng, cả dòng địa chỉ giao rơi khỏi tin Đơn web mới của Sales
# (site 29/12/2026: hai đơn). Số nhà là số ngắn, không có dấu tách nghìn, theo sau là "Đ." hoặc "Đ" rồi tới tên đường.
_SO_NHA_DUONG = r"(?<![\d.,])\d{1,4}\s*đ(?:\.\s*\w|\s+(?:số\b|(?-i:[A-ZĐÀÁÂÃÈÉÊÌÍÒÓÔÕÙÚÝĂĨŨƠƯẤẦẨẪẬẮẰẲẴẶẢẠẾỀỂỄỆẺẼẸỈỊỐỒỔỖỘỚỜỞỠỢỎỌỨỪỬỮỰỦỤỲỶỸỴ])))"
MAU_TIEN = re.compile(r"(?<!\d)(?!%s)\d[\d.,]*\s*(?:đ|₫|vnđ|vnd)(?!\w)" % _SO_NHA_DUONG, re.I)


def khong_duoc_tien(ma_tin):
	"""THUẦN: tin mang mã này có bị cấm hiện số tiền không (theo bộ phận của tin)."""
	v = TIN.get(ma_tin or "")
	return bool(v) and v[0] not in BO_PHAN_DUOC_TIEN


def bo_dong_tien(noi_dung):
	"""THUẦN: bỏ số tiền khỏi một tin. Dòng đầu (tiêu đề) chỉ xoá con số; dòng sau có
	số tiền thì bỏ cả dòng. Trả (tin sạch, số chỗ đã bỏ)."""
	ds = str(noi_dung or "").split("\n")
	ra, bo = [], 0
	for i, d in enumerate(ds):
		if not MAU_TIEN.search(d):
			ra.append(d)
			continue
		bo += 1
		if i == 0:
			ra.append(re.sub(r"\s{2,}", " ", MAU_TIEN.sub("", d)).strip())
	return "\n".join(ra), bo


def tin_soan_san(noi_dung):
	"""THUẦN (v606): tin soạn sẵn, bỏ khoảng trắng đầu cuối, không quá TOI_DA_KY_TU ký tự."""
	t = str(noi_dung or "").strip()
	if len(t) > TOI_DA_KY_TU:
		t = t[:TOI_DA_KY_TU - 1].rstrip() + "…"
	return t


def trong_gio_im(gio, im_tu, im_den):
	"""THUẦN: gio "HH:MM" có nằm trong [im_tu, im_den) không; qua nửa đêm được."""
	a, b, g = gio_hop_le(im_tu), gio_hop_le(im_den), gio_hop_le(gio)
	if a is None or b is None or g is None or a == b:
		return False
	return a <= g < b if a < b else (g >= a or g < b)


def chon_nhom(ds, loai, chu_de, ma_tin=None):
	"""THUẦN: các dòng nhóm nhận tin (loai, chu_de, ma_tin). Dòng là dict.

	Thiếu mã chat hoặc tắt thì bỏ. v604: nhóm đã tích Tin nhận thì CHỈ nhận đúng
	các tin đã tích, không xét Loại tin và Chủ đề nữa; tin không mang mã không bao
	giờ tới nhóm đó. Nhóm chưa tích tin nào giữ luật cũ: loại hoặc chủ đề để trống
	là nhận tất (để nhóm cũ không mất tin ngay sau khi cập nhật)."""
	ra = []
	for r in ds or []:
		if not cint(r.get("bat")) or not str(r.get("chat_id") or "").strip():
			continue
		tn = tach_ds(r.get("tin_nhan"))
		if tn:
			# v817: nhóm tích mã gom thì nhận mọi mã nguồn gộp vào đó; mã nguồn đã tích
			# (nhóm chưa qua bản vá đổi tick) vẫn nhận như cũ.
			if ma_tin and (ma_tin in tn or GOP.get(ma_tin) in tn):
				ra.append(r)
			continue
		if ma_tin in CHI_KHI_TICH:
			continue
		lt, cd = tach_ds(r.get("loai_tin")), tach_ds(r.get("chu_de"))
		if lt and loai not in lt:
			continue
		if cd and chu_de and chu_de not in cd:
			continue
		ra.append(r)
	return ra


def rieng_con_nhan(n, ma_tin, nguoi_giu=None):
	"""THUẦN, v870 (Codex #822): dòng tin xếp hàng tới một người nối Zalo riêng chỉ còn được
	gửi nếu NGAY LÚC GỬI người đó vẫn nhận mã tin này (chưa tắt loại tin, chưa đổi bộ phận).
	Dòng nhóm không xét (giữ luật cũ).
	v930: dòng gửi ĐÍCH DANH người giữ việc (nguoi_giu, có thể khác bộ phận của tin, vd hồ sơ
	trả về người lập bên Thu mua) thì kiểm theo người: Zalo đó vẫn là của đúng người giữ và
	người đó chưa tắt loại tin này; không đòi bộ phận khớp."""
	if not (n or {}).get("rieng"):
		return True
	if nguoi_giu:
		from vagabond import nguoi_giu as ng

		return n.get("user") == nguoi_giu and ng.nhan_ca_nhan(n, ma_tin, GOP)
	return bool(chon_nhom([n], None, None, ma_tin or None))


def khoa_tin(khoa_su_kien, chat_id):
	"""THUẦN: tên bản ghi chống trùng, gọn trong 140 ký tự.

	Codex #417: khoá theo MÃ CHAT (người nhận thật), không theo tên nhóm sửa
	được. Hai dòng trùng tên khác mã chat trước đây vấp chung một khoá nên
	một nhóm mất tin; đổi tên nhóm cũng không làm mất tin đang hoãn."""
	import hashlib
	tho = "%s|%s" % (khoa_su_kien or "", str(chat_id or "").strip())
	return "ZL-" + hashlib.sha1(tho.encode("utf-8")).hexdigest()[:24]


def doc_ket_qua(goi):
	"""THUẦN: (trạng thái, lỗi) từ JSON Zalo trả về."""
	if isinstance(goi, dict) and goi.get("ok") is True:
		return "Đã gửi", ""
	if isinstance(goi, dict):
		return "Lỗi", ("Zalo báo lỗi %s: %s" % (goi.get("error_code", "?"), goi.get("description", "")))[:300]
	return "Chưa rõ", "Zalo trả về dữ liệu lạ."


def kiem_nhom_trung(ds):
	"""THUẦN: lỗi nếu bảng Nhóm nhận tin có hai dòng trùng tên hoặc trùng mã chat."""
	loi, ten, ma = [], {}, {}
	for i, r in enumerate(ds or [], 1):
		t = str(r.get("ten_nhom") or "").strip().lower()
		c = str(r.get("chat_id") or "").strip()
		if t and t in ten:
			loi.append("dòng %s và %s cùng tên nhóm \"%s\"" % (ten[t], i, r.get("ten_nhom")))
		if c and c in ma:
			loi.append("dòng %s và %s cùng mã chat" % (ma[c], i))
		ten.setdefault(t, i)
		if c:
			ma.setdefault(c, i)
	return ("Bảng Nhóm nhận tin Zalo: " + "; ".join(loi) + ". Mỗi nhóm một dòng.") if loi else ""


def kiem_bo_loc(ds):
	"""THUẦN: lỗi nếu ô Loại tin / Chủ đề của một dòng có mã ngoài danh mục.

	Codex #417: hai ô này là chữ tự do; gõ sai (ví dụ "việc" thay vì "viec")
	thì chon_nhom lặng lẽ bỏ nhóm đó và tin cần gửi biến mất. Chặn ngay lúc lưu."""
	loi, la_tin = [], []
	for i, r in enumerate(ds or [], 1):
		la_loai = sorted(tach_ds(r.get("loai_tin")) - set(LOAI))
		la_cd = sorted(tach_ds(r.get("chu_de")) - set(CHU_DE))
		if la_loai:
			loi.append("dòng %s Loại tin không có: %s" % (i, ", ".join(la_loai)))
		if la_cd:
			loi.append("dòng %s Chủ đề không có: %s" % (i, ", ".join(la_cd)))
		# v604: mã tin lạ (gõ tay, hoặc tin đã bỏ khỏi danh mục) thì nhóm lặng lẽ
		# không nhận gì; chặn lúc lưu, nói tên nhóm để người sửa biết mở nhóm nào.
		la = sorted(tach_ds(r.get("tin_nhan")) - set(TIN) - set(TIN_GOP))
		if la:
			la_tin.append("nhóm %s có %d tin không còn trong danh mục (%s)" % (
				str(r.get("ten_nhom") or "").strip() or ("dòng %s" % i), len(la), ", ".join(la)))
	if not loi and not la_tin:
		return ""
	ra = []
	if loi:
		ra.append("Bảng Nhóm nhận tin Zalo: %s. Loại tin chỉ nhận: %s. Chủ đề chỉ nhận: %s. Để trống là nhận tất."
			% ("; ".join(loi), ", ".join(LOAI), ", ".join(CHU_DE)))
	if la_tin:
		ra.append("Bảng Nhóm nhận tin Zalo: %s. Mở nhóm, bấm Chọn tin nhận, tích lại các tin cần nhận rồi lưu."
			% "; ".join(la_tin))
	return " ".join(ra)


def gio_hop_le(s):
	"""THUẦN: "HH:MM" đúng 00:00 đến 23:59 thì trả số phút, sai thì None."""
	m = __import__("re").fullmatch(r"(\d{2}):(\d{2})", str(s or "").strip())
	if not m or int(m.group(1)) > 23 or int(m.group(2)) > 59:
		return None
	return int(m.group(1)) * 60 + int(m.group(2))


def kiem_gio_im(ds):
	"""THUẦN: lỗi nếu giờ im của một dòng gõ sai, thiếu một đầu, hoặc hai đầu trùng nhau.

	Codex #423: "22h", "24:00", "07:99" hay chỉ điền một đầu trước đây được lưu,
	trong_gio_im coi như không im và tin thường bắn cả đêm. Chặn ngay lúc lưu."""
	loi = []
	for i, r in enumerate(ds or [], 1):
		tu, den = str(r.get("im_tu") or "").strip(), str(r.get("im_den") or "").strip()
		if not tu and not den:
			continue
		if not tu or not den:
			loi.append("dòng %s phải điền đủ Giờ im từ và Giờ im đến" % i)
			continue
		sai = [ten for ten, v in (("Giờ im từ", tu), ("Giờ im đến", den)) if gio_hop_le(v) is None]
		if sai:
			loi.append("dòng %s %s phải dạng HH:MM từ 00:00 đến 23:59" % (i, " và ".join(sai)))
		elif gio_hop_le(tu) == gio_hop_le(den):
			loi.append("dòng %s Giờ im từ và đến trùng nhau" % i)
	return ("Bảng Nhóm nhận tin Zalo: " + "; ".join(loi) + ".") if loi else ""


def kiem_bot(toi):
	"""THUẦN: lỗi nếu getMe báo bot không được vào nhóm (can_join_groups = false).

	Codex #425: bot loại này vẫn nối webhook được nên trông như đã xong, nhưng
	không vào nhóm được, không bao giờ có mã nhóm. Thiếu trường thì không chặn."""
	if isinstance(toi, dict) and toi.get("can_join_groups") is False:
		return ("Bot Zalo này chưa được phép vào nhóm (can_join_groups = false). Vào bot.zaloplatforms.com "
			"bật quyền tham gia nhóm cho bot (hoặc nâng loại bot), rồi bấm Nối Zalo Bot lại.")
	return ""


def kiem_ma_chat(ds, cu, chat_moi):
	"""THUẦN: mã chat mới thêm phải là NHÓM đã nhắn bot (có trong Chat vừa nhắn bot).

	Codex #425: ô mã chat gõ tự do thì gõ nhầm hoặc dán nhầm mã chat riêng
	vẫn lưu được, tin việc đi sai chỗ. Dòng đã lưu từ trước (cu) giữ nguyên,
	không bắt kiểm lại vì danh sách Chat vừa nhắn bot chỉ giữ 20 chat gần nhất."""
	da_co = {str(x or "").strip() for x in (cu or [])}
	biet = {str(x.get("chat_id") or "").strip(): x for x in (chat_moi or []) if isinstance(x, dict)}
	loi = []
	for i, r in enumerate(ds or [], 1):
		c = str(r.get("chat_id") or "").strip()
		if not c or c in da_co:
			continue
		x = biet.get(c)
		if not x:
			loi.append("dòng %s mã chat chưa thấy trong Chat vừa nhắn bot (thêm bot vào nhóm, @nhắc bot rồi chọn lại)" % i)
		elif str(x.get("loai") or "").upper() != "GROUP":
			loi.append("dòng %s là chat riêng của %s, không phải nhóm" % (i, x.get("ten") or x.get("nguoi") or "một người"))
	return ("Bảng Nhóm nhận tin Zalo: " + "; ".join(loi) + ".") if loi else ""


def kiem_bang_nhom(ds):
	"""THUẦN: mọi lỗi của bảng Nhóm nhận tin (trùng, mã ngoài danh mục, giờ im sai), rỗng là hợp lệ."""
	return " ".join(x for x in (kiem_nhom_trung(ds), kiem_bo_loc(ds), kiem_gio_im(ds)) if x)


def doc_xac_minh(kq):
	"""THUẦN: đọc kết quả xác minh đường nhận Zalo -> ("ok" | "loi" | "chua_ro", gợi ý).

	Codex #413: setWebhook trả ok:true ở ngoài kể cả khi Zalo gọi thử đường
	nhận thất bại (URL vẫn được lưu). Kết quả thật nằm ở result.verification
	(setWebhook) hoặc chính result (testWebhook). Thiếu thì là chưa rõ."""
	v = kq if isinstance(kq, dict) else {}
	if isinstance(v.get("verification"), dict):
		v = v["verification"]
	if "ok" not in v:
		return "chua_ro", "Zalo không trả kết quả xác minh."
	goi_y = str(v.get("hint") or v.get("outcome") or "")[:200]
	return ("ok" if v.get("ok") is True else "loi"), goi_y


def dong_gop(noi_dung):
	"""THUẦN: một dòng của tin gộp từ nội dung tin gốc: dòng đầu + đường mở."""
	ds = [x.strip() for x in str(noi_dung or "").split("\n") if x.strip()]
	if not ds:
		return ""
	d = ds[0]
	mo = next((x for x in ds[1:] if x.startswith("Mở: ")), "")
	if mo:
		d += " | " + mo
	return d[:TOI_DA_DONG_GOP]


def dong_gom(noi_dung):
	"""THUẦN (v817, Codex #779 P2): một dòng của tin gộp theo giờ, GIỮ đủ chi tiết.

	Khác dong_gop (giờ im, chỉ dòng đầu): tin gốc thường để tên kho, mặt hàng, số tồn,
	mã phiếu, số tiền ở các dòng "- ...", nên dòng gom giữ tiêu đề (bỏ biểu tượng và
	loại tin), mọi dòng chi tiết nối bằng "; ", rồi đường mở. Dài quá TOI_DA_DONG_GOP
	thì trả None để người gọi gửi nguyên văn, không cắt mất chữ."""
	ds = [x.strip() for x in str(noi_dung or "").split("\n") if x.strip()]
	if not ds:
		return ""
	dau = ds[0]
	for bt, ten in LOAI.values():
		tien_to = "%s %s: " % (bt, ten.upper())
		if dau.startswith(tien_to):
			dau = dau[len(tien_to):]
			break
	mo = [x for x in ds[1:] if x.startswith("Mở")]
	than = [x[2:].strip() if x.startswith("- ") else x for x in ds[1:] if not x.startswith("Mở")]
	d = dau + ((": " + "; ".join(than)) if than else "")
	if mo:
		d += " | " + mo[0]
	return d if len(d) <= TOI_DA_DONG_GOP else None


def chia_lo_gop(dong, tieu_de="Tin trong giờ im", loai="ban_tin"):
	"""THUẦN: chia các dòng tin gộp thành nhiều tin, mỗi tin <= TOI_DA_KY_TU.

	Codex #413 P1: trước đây gộp hết vào MỘT tin rồi cắt ở 2.000 ký tự, việc
	sau điểm cắt mất mà vẫn bị đánh dấu đã gửi. Giờ mỗi dòng nằm trọn trong
	đúng một tin; trả [(nội dung, [chỉ số dòng trong tin đó])]. Không dòng nào
	bị cắt giữa chừng, không dòng nào bị bỏ."""
	nhom, cur, dai = [], [], 0
	chua = TOI_DA_KY_TU - 120  # chừa dòng đầu "📊 BẢN TIN: ... (phần i/k, n tin)"
	for i, d in enumerate(dong):
		them = len(d) + 3  # "\n- "
		if cur and dai + them > chua:
			nhom.append(cur)
			cur, dai = [], 0
		cur.append(i)
		dai += them
	if cur:
		nhom.append(cur)
	ra, k = [], len(nhom)
	for j, idx in enumerate(nhom):
		tieu = "%s (%s tin%s)" % (tieu_de, len(idx), (", phần %s/%s" % (j + 1, k)) if k > 1 else "")
		ra.append((soan_tin(loai, tieu, [dong[i] for i in idx]), idx))
	return ra


def chia_lo_gui(con):
	"""THUẦN (Codex #504 P2): chia các tin hoãn giờ im thành những lần gửi.

	con: [{"noi_dung", "anh"}] theo thứ tự tạo. Tin có ảnh gửi riêng, nguyên văn, kèm
	ảnh (gộp vào tin chữ thì mất ảnh mà vẫn ghi đã gửi); tin chữ gộp bằng chia_lo_gop.
	Trả [(nội dung, [chỉ số trong con], ảnh hoặc None)]; tin có ảnh đứng sau phần gộp."""
	chu = [i for i, r in enumerate(con) if not str(r.get("anh") or "").strip()]
	ra = [(tin, [chu[j] for j in idx], None) for tin, idx in chia_lo_gop([dong_gop(con[i].get("noi_dung")) for i in chu])]
	for i, r in enumerate(con):
		anh = str(r.get("anh") or "").strip()
		if anh:
			ra.append((r.get("noi_dung") or "", [i], anh))
	return ra


def dong_ten_viec(noi_dung):
	"""THUẦN: một dòng chỉ tên việc và đường mở, bỏ biểu tượng và loại tin. Cho tin "Còn N việc nữa"."""
	d = dong_gop(noi_dung)
	for bt, ten in LOAI.values():
		if d.startswith("%s %s: " % (bt, ten.upper())):
			return d[len("%s %s: " % (bt, ten.upper())):]
	return d


def lo_tung_viec(con, chu):
	"""THUẦN (v1397): mỗi việc một tin nguyên văn, ký tên kế toán AI; quá TOI_DA_TIN_RIENG + 1 việc thì phần sau chung một tin.

	Cảnh báo đứng trước việc thường. Trả [(nội dung, [chỉ số trong con], None)], không việc nào bị bỏ."""
	xep = sorted(chu, key=lambda i: 0 if str(con[i].get("noi_dung") or "").startswith(LOAI["canh_bao"][0]) else 1)
	rieng = len(xep) if len(xep) <= tin_gop.TOI_DA_TIN_RIENG + 1 else tin_gop.TOI_DA_TIN_RIENG
	ra = [(con[i].get("noi_dung") or "", [i], None) for i in xep[:rieng]]
	con_lai = xep[rieng:]
	if con_lai:
		ra += [(tin, [con_lai[k] for k in j], None) for tin, j in chia_lo_gop(
			[dong_ten_viec(con[i].get("noi_dung")) for i in con_lai], "Còn việc nữa, mở Việc cần làm để xem", "viec")]
	ky = "\n" + tin_gop.KE_TOAN_AI
	return [(t + ky if len(t) + len(ky) <= TOI_DA_KY_TU else t, j, a) for t, j, a in ra]


def soan_lo_gom(con, ngay=""):
	"""THUẦN (v817): các tin giữ tới giờ gom của MỘT nhóm thành những lần gửi.

	con: [{"ma_tin", "noi_dung", "anh"}] theo thứ tự tạo. Mỗi dòng gom (TIN_GOP) một tin
	tiêu đề là tên dòng gom và ngày; dòng gom bản tin dài (tin_gop.GOM_NGUYEN_VAN) nối
	nguyên văn, dòng gom khác mỗi tin một dòng (dong_gom: tiêu đề, chi tiết, đường mở;
	tin quá dài gửi nguyên văn riêng). Tin có ảnh gửi
	riêng kèm ảnh. Trả [(nội dung, [chỉ số trong con], ảnh hoặc None)]."""
	ra, anh = [], []
	for (g, tieu_rieng), idx in tin_gop.chia_theo_dong_gom(con, GOP):
		chu = [i for i in idx if not str(con[i].get("anh") or "").strip()]
		anh += [i for i in idx if str(con[i].get("anh") or "").strip()]
		if not chu:
			continue
		loai_gom = g.split("_")[0]
		if loai_gom in tin_gop.GOM_NGUYEN_VAN:
			for tin, j in tin_gop.noi_nguyen_van([con[i].get("noi_dung") for i in chu], TOI_DA_KY_TU):
				ra.append((tin, [chu[k] for k in j], None))
			continue
		if loai_gom in tin_gop.GOM_TUNG_VIEC:
			ra += lo_tung_viec(con, chu)
			continue
		ten = TIN_GOP[g][1] if g in TIN_GOP else "Tin gộp"
		loai = "viec" if loai_gom[:1] == "v" else ("canh_bao" if loai_gom[:1] == "c" else "ban_tin")
		tieu = ("%s %s" % (tieu_rieng or ten, ngay)).strip()
		dong = [dong_gom(con[i].get("noi_dung")) for i in chu]
		dai = [chu[k] for k, d in enumerate(dong) if d is None]
		gon = [(chu[k], d) for k, d in enumerate(dong) if d is not None]
		if gon:
			for tin, j in chia_lo_gop([d for _, d in gon], tieu, loai):
				ra.append((tin, [gon[k][0] for k in j], None))
		for i in dai:
			ra.append((con[i].get("noi_dung") or "", [i], None))
	for i in sorted(anh):
		ra.append((con[i].get("noi_dung") or "", [i], str(con[i].get("anh")).strip()))
	return ra


def con_can_lam(kiem, nguon, ham):
	"""THUẦN: tin còn cần gửi không. kiem rỗng là tin không gắn việc nào.

	ham(nguon) do bên chạm hệ cấp; ném lỗi thì vẫn gửi (thà nhắc thừa còn hơn
	mất việc) và để người gọi ghi log."""
	if not kiem:
		return True
	return bool(ham(nguon))


def ghi_chat_moi(ds, cap_nhat, luc, bot=None):
	"""THUẦN: thêm cuộc chat vừa nhắn bot vào đầu danh sách, bỏ trùng, giữ 20.

	v606: bot là số bot nhận cập nhật ("1" bot chính, "2", "3"... bot thêm); ghi
	kèm để biết gửi tin vào nhóm này bằng bot nào.

	v591: giữ mốc "chao" (lần cuối bot trả lời mã nhóm) của dòng cũ, để không
	trả lời nhóm mỗi lần có người @nhắc bot."""
	msg = (cap_nhat or {}).get("message") or (cap_nhat or {}).get("result", {}).get("message") or {}
	chat = msg.get("chat") or {}
	cid = str(chat.get("id") or "").strip()
	if not cid:
		return ds or [], None
	nguoi = (msg.get("from") or {}).get("display_name") or ""
	moi = {"chat_id": cid, "loai": chat.get("chat_type") or chat.get("type") or "",
		"ten": chat.get("title") or chat.get("display_name") or nguoi, "nguoi": nguoi, "luc": str(luc)[:16]}
	if bot is not None:
		moi["bot"] = ma_bot(bot)
	cu = [x for x in (ds or []) if x.get("chat_id") == cid]
	if cu and cu[0].get("chao"):
		moi["chao"] = cu[0]["chao"]
	con = [x for x in (ds or []) if x.get("chat_id") != cid]
	return ([moi] + con)[:GIU_CHAT_MOI], moi


# v591: anh Việt 12/10/2026 nối nhóm thứ hai không được. Zalo không gửi tên nhóm
# trong cập nhật (chỉ có tên người nhắn), nên hai nhóm cùng hiện "Viet Nguyen" và
# không phân biệt được. Cách gỡ: mỗi nhóm có một MÃ NGẮN (4 ký tự cuối mã chat);
# bot trả lời mã đó ngay trong nhóm, và hộp chọn trong ERP hiện đúng mã đó.
CHAO_PHUT = 60


def ma_ngan(chat_id):
	"""THUẦN: 4 ký tự cuối của mã chat, viết hoa, để đối chiếu giữa nhóm Zalo và ERP."""
	c = str(chat_id or "").strip()
	if c.lower().startswith("zgr-"):
		c = c[4:]
	return c[-4:].upper()


def can_chao(ds_cu, chat_id, luc, phut=CHAO_PHUT):
	"""THUẦN: bot có nên trả lời mã nhóm không. Lần đầu nhóm nhắc bot thì có; đã trả
	lời trong `phut` phút gần đây thì không (tránh trả lời mỗi lần có người @nhắc)."""
	from datetime import datetime
	cid = str(chat_id or "").strip()
	cu = [x for x in (ds_cu or []) if isinstance(x, dict) and str(x.get("chat_id") or "").strip() == cid]
	moc = (cu[0].get("chao") if cu else "") or ""
	if not moc:
		return True
	try:
		a = datetime.strptime(str(moc)[:16], "%Y-%m-%d %H:%M")
		b = datetime.strptime(str(luc)[:16], "%Y-%m-%d %H:%M")
	except Exception:
		return True
	return (b - a).total_seconds() >= phut * 60


def soan_chao(ma):
	"""THUẦN: tin bot trả lời trong nhóm vừa @nhắc bot."""
	return ("✅ ERP Vagabond đã nhận nhóm Zalo này. Mã nhóm: %s\n"
		"Để nhóm nhận tin từ ERP: vào app ERP > Cài đặt > Zalo bắn tin nhóm, mở hoặc thêm dòng của nhóm, "
		"bấm \"Chọn nhóm đã nhắn bot\" rồi chọn dòng \"Nhóm Zalo mã %s\".\n"
		"Không cần trả lời tin này." % (ma, ma))


def ds_nhom_chon(chat_moi, bang):
	"""THUẦN: danh sách NHÓM đã @nhắc bot cho hộp chọn, mới nhất trước, kèm mã ngắn và
	dòng nào trong bảng đang dùng nhóm đó. Chat riêng không bao giờ vào danh sách."""
	gan = {}
	for r in bang or []:
		c = str(r.get("chat_id") or "").strip()
		if c:
			gan.setdefault(c, []).append(str(r.get("ten_nhom") or "").strip() or "dòng chưa đặt tên")
	ra = []
	for x in chat_moi or []:
		if not isinstance(x, dict) or str(x.get("loai") or "").upper() != "GROUP":
			continue
		c = str(x.get("chat_id") or "").strip()
		if not c:
			continue
		ra.append({"chat_id": c, "ma": ma_ngan(c), "luc": str(x.get("luc") or ""), "nguoi": x.get("nguoi") or "",
			"dang_gan": gan.get(c, [])})
	ra.sort(key=lambda r: r["luc"], reverse=True)
	return ra


# ------------------------------------------------------- NHIỀU BOT (v606)
# Anh Việt 19/10/2026: thêm bot vào nhóm thứ ba thì Zalo báo "Bot đã vượt quá số
# lượng nhóm có thể tham gia". Mỗi bot Zalo chỉ vào được một số nhóm giới hạn
# (tài liệu bot.zaloplatforms.com không ghi con số; thực tế bot chính đứng ở hai
# nhóm thì bị chặn). Anh chốt 20/10: thêm được NHIỀU bot, không chỉ hai. Mỗi
# nhóm gửi bằng bot đang ở trong nhóm đó.
#
# Bot chính là số "1" (giữ nguyên ba ô cũ của Cài đặt). Bot thêm nằm ở bảng
# "Bot thêm" (Vagabond Bot Zalo), mỗi dòng một số "2", "3"... máy cấp, KHÔNG
# BAO GIỜ cấp lại số đã dùng (ô zalo_bot_ma_cuoi), để nhóm đang trỏ vào một bot
# đã xoá không vô tình sang bot mới. Token và khoá bí mật của bot thêm cất mã
# hoá trong kho mật khẩu của Frappe dưới tên ô có đuôi số bot, không nằm trong
# bảng, nên không lộ ra lưới hay API đọc bảng.
BOT_CHINH = "1"


def ma_bot(x):
	"""THUẦN: số bot dạng chữ ("1", "2"...). Trống, lạ, nhỏ hơn 1 thì là bot chính."""
	s = str(x if x is not None else "").strip()
	try:
		n = int(s)
	except (TypeError, ValueError):
		return BOT_CHINH
	return str(n) if n >= 1 else BOT_CHINH


def cac_bot(bot_them):
	"""THUẦN: danh sách số bot đang có: bot chính rồi các dòng bảng Bot thêm đã có số."""
	ra = [BOT_CHINH]
	for r in bot_them or []:
		m = str((r or {}).get("ma_bot") or "").strip()
		if m and ma_bot(m) == m and m not in ra:
			ra.append(m)
	return ra


def ma_bot_moi(cac, ma_cuoi):
	"""THUẦN: số cho bot thêm mới: lớn hơn mọi số đang có VÀ mọi số từng cấp."""
	try:
		cuoi = int(ma_cuoi or 1)
	except (TypeError, ValueError):
		cuoi = 1
	return str(max([int(ma_bot(x)) for x in (cac or [])] + [cuoi, 1]) + 1)


def gan_ma_bot(bot_them, ma_cuoi):
	"""THUẦN: dòng Bot thêm chưa có số (thêm tay ở lưới) thì cấp số. Trả
	([(chỉ số dòng, số)], số cuối mới)."""
	cac = cac_bot(bot_them)
	ra = []
	for i, r in enumerate(bot_them or []):
		if not str((r or {}).get("ma_bot") or "").strip():
			m = ma_bot_moi(cac, ma_cuoi)
			cac.append(m)
			ma_cuoi = int(m)
			ra.append((i, m))
	try:
		ma_cuoi = max(int(ma_cuoi or 1), max(int(x) for x in cac))
	except (TypeError, ValueError):
		pass
	return ra, ma_cuoi


def o_mat(loai, ma):
	"""THUẦN: tên ô trong kho mật khẩu: bot chính dùng ô cũ ("zalo_bot_token",
	"zalo_bi_mat"), bot thêm thêm đuôi số ("zalo_bot_token_3")."""
	m = ma_bot(ma)
	return loai if m == BOT_CHINH else "%s_%s" % (loai, m)


def ten_cua_bot(ma, bot_them):
	"""THUẦN: tên đọc được của bot cho lời báo và thẻ nhóm."""
	m = ma_bot(ma)
	if m == BOT_CHINH:
		return "bot chính"
	for r in bot_them or []:
		if str((r or {}).get("ma_bot") or "").strip() == m:
			return str((r or {}).get("ten_bot") or "").strip() or "bot số %s" % m
	return "bot số %s" % m


def bot_cua_chat(chat_id, nhom, chat_moi, cac=None):
	"""THUẦN, NGUỒN DUY NHẤT: gửi vào chat này bằng bot nào.

	Dòng Nhóm nhận tin có ô bot thì theo ô đó (Cài đặt tự điền khi lưu, xem
	dien_bot); chat chưa có dòng (gửi thử, trả lời mã nhóm) thì theo bot đã nhận
	cập nhật của chat đó; không biết, hoặc bot đó đã bị xoá khỏi bảng, thì bot chính."""
	cac = cac or [BOT_CHINH]
	c = str(chat_id or "").strip()
	for r in nhom or []:
		if isinstance(r, dict) and str(r.get("chat_id") or "").strip() == c and str(r.get("bot") or "").strip():
			m = ma_bot(r.get("bot"))
			return m if m in cac else BOT_CHINH
	for x in chat_moi or []:
		if isinstance(x, dict) and str(x.get("chat_id") or "").strip() == c and x.get("bot") is not None:
			m = ma_bot(x.get("bot"))
			return m if m in cac else BOT_CHINH
	return BOT_CHINH


def dien_bot(ds, chat_moi):
	"""THUẦN: [(chỉ số dòng, số bot)] cần ghi vào ô bot của bảng Nhóm nhận tin.

	Bằng chứng là bot đã nhận cập nhật của nhóm (Chat vừa nhắn bot). Dòng không
	còn trong danh sách đó (chỉ giữ 20 chat) thì giữ nguyên; ô trống thì về bot chính."""
	biet = {}
	for x in chat_moi or []:
		if isinstance(x, dict) and x.get("bot") is not None:
			biet.setdefault(str(x.get("chat_id") or "").strip(), ma_bot(x.get("bot")))
	ra = []
	for i, r in enumerate(ds or []):
		c = str((r or {}).get("chat_id") or "").strip()
		cu = str((r or {}).get("bot") or "").strip()
		moi = biet.get(c) if c in biet else (ma_bot(cu) if cu else BOT_CHINH)
		if cu != moi:
			ra.append((i, moi))
	return ra


def bot_theo_bi_mat(gui_len, bi_mat):
	"""THUẦN: số bot có khoá bí mật trùng header Zalo gửi lên, None nếu không bot nào.

	bi_mat: {số bot: khoá}. So bằng compare_digest với MỌI khoá (không dừng sớm),
	khoá rỗng hay quá ngắn bỏ qua."""
	g = str(gui_len or "")
	trung = None
	for b in sorted((bi_mat or {}), key=lambda x: int(ma_bot(x))):
		k = str((bi_mat or {}).get(b) or "")
		if len(k) >= 16 and hmac.compare_digest(g, k) and trung is None:
			trung = ma_bot(b)
	return trung


# --------------------------------------------------------------- CHẠM HỆ

def _bot_them():
	"""Dòng bảng Bot thêm. Lỗi đọc thì để lỗi đi lên (Codex #492): đoán bừa bot
	chính là gửi bằng một bot không ở trong nhóm, Zalo từ chối và tin mất."""
	return [r.as_dict() for r in (frappe.get_single("Vagabond Settings").get("zalo_bot_phu") or [])]


def _mat(loai, bot=BOT_CHINH):
	"""Đọc token hay khoá bí mật của một bot từ kho mật khẩu. Không ghi ra đâu.

	Chưa khai thì trả rỗng. Codex #492 (P2, 4324386326): ĐỌC LỖI (kho mật khẩu,
	cơ sở dữ liệu, giải mã) thì để lỗi đi lên, không đổi thành rỗng: rỗng là "chưa
	điền token", tin ghi Lỗi và mất, trong khi lỗi đọc chỉ là tạm thời."""
	if ma_bot(bot) == BOT_CHINH:
		return frappe.get_single("Vagabond Settings").get_password(loai, raise_exception=False) or ""
	from frappe.utils.password import get_decrypted_password
	return get_decrypted_password("Vagabond Settings", "Vagabond Settings", o_mat(loai, bot), raise_exception=False) or ""


def _token(bot=BOT_CHINH):
	return _mat("zalo_bot_token", bot)


def _doc_chat_moi():
	"""Đọc thẳng bảng (không qua bộ nhớ đệm) danh sách Chat vừa nhắn bot. Lỗi đọc
	thì để lỗi đi lên, xem _bot_chat."""
	v = frappe.db.sql("select value from `tabSingles` where doctype='Vagabond Settings' and field='zalo_chat_moi'")
	ds = json.loads((v[0][0] if v else None) or "[]")
	return ds if isinstance(ds, list) else []


def _bot_chat(chat_id):
	"""Bot gửi vào chat này. Codex #492 (P2): KHÔNG nuốt lỗi đọc Cài đặt rồi đoán
	bot chính; lỗi đi lên để _gui_zalo dừng trước khi gọi Zalo và trả về gửi lại."""
	return bot_cua_chat(chat_id, _cac_nhom(), _doc_chat_moi(), cac_bot(_bot_them()))


def _bat():
	return cint(frappe.db.get_single_value("Vagabond Settings", "zalo_bot_bat"))


def _chi_nhom():
	"""Chỉ các dòng nhóm Zalo trong Cài đặt (hộp chọn nhóm, kiểm nhóm trùng)."""
	return [r.as_dict() for r in (frappe.get_single("Vagabond Settings").get("zalo_nhom") or [])]


def _cac_nhom():
	"""Mọi NƠI NHẬN tin: các nhóm Zalo trong Cài đặt, rồi (v870) mỗi người đã nối Zalo riêng
	là một dòng cùng dạng (zalo_rieng.dong_noi_nhan). Mọi đường gửi đọc qua đây nên tin riêng
	đi đúng đường của tin nhóm: sổ tin, chống trùng theo mã chat, giờ im, gom giờ, gửi bù.
	Đọc người nối lỗi thì vẫn trả các nhóm (tin nhóm không được mất vì phần mới)."""
	ra = _chi_nhom()
	try:
		from vagabond import zalo_rieng
		ra += zalo_rieng.noi_nhan()
	except Exception as e:
		if chet_giao_dich(e):
			raise
		frappe.log_error(frappe.get_traceback(), "kenh_zalo: doc nguoi noi rieng loi")
	return ra


def _goi(method, body, bot=BOT_CHINH, token=None):
	"""Gọi Zalo Bot API. Trả (trạng thái, lỗi, kết quả). Không ghi token ra đâu.

	Codex #423: mọi đường ra Zalo (gửi ngay, xả giờ im, gửi thử, nối bot) đi
	qua đây, nên chặn chế độ kiểm thử ngay tại cửa này. Tin đã gửi không rút
	lại được, ca bench quên giả lập cũng không được bắn vào nhóm thật.

	v606: bot là số bot gửi; token chỉ truyền khi kiểm một token vừa dán, chưa lưu."""
	if getattr(frappe.flags, "vagabond_kiem_that", False):
		return "Lỗi", "Đang chạy kiểm thử trên site: không gọi Zalo.", None
	try:
		tk = token or _token(bot)
	except Exception as e:
		# Codex #492 (P2): đọc token lỗi tạm thời thì chưa gửi gì, trả MANG_LOI để
		# hàng đợi gửi lại; lỗi chết giao dịch vẫn đi lên.
		if chet_giao_dich(e):
			raise
		return MANG_LOI, "Chưa đọc được token bot (%s), máy sẽ gửi lại." % type(e).__name__, None
	if not tk:
		return "Lỗi", ("Chưa điền token Zalo Bot trong Cài đặt." if ma_bot(bot) == BOT_CHINH
			else "Chưa có token của bot số %s trong Cài đặt." % ma_bot(bot)), None
	try:
		import requests
	except Exception:
		return "Lỗi", "Máy chủ thiếu thư viện gọi mạng.", None
	try:
		r = requests.post("%s/bot%s/%s" % (API, tk, method), json=body, timeout=TIMEOUT)
		if (getattr(r, "status_code", 200) or 200) >= 500:
			# Codex #428 vòng 13: cổng trung gian lỗi (502, 504) kể cả khi thân là JSON hợp
			# lệ: Zalo có thể đã nhận tin trước đó, nên không rõ, không phải bị từ chối.
			return "Chưa rõ", "Zalo trả HTTP %s, không rõ tin đã tới chưa." % r.status_code, None
		try:
			goi = r.json()
		except Exception:
			# Codex #428 vòng 12: Zalo có thể đã nhận tin rồi trả trang lỗi (502, 504) hoặc
			# bị cắt giữa chừng: không rõ đã tới chưa.
			return "Chưa rõ", "Zalo trả HTTP %s không đọc được, không rõ tin đã tới chưa." % r.status_code, None
		tt, loi = doc_ket_qua(goi)
		return tt, loi, (goi.get("result") if isinstance(goi, dict) else None)
	except Exception as e:
		# Codex #425 vòng 11: chưa mở được kết nối thì chắc chắn chưa gửi, trả về để gửi
		# lại. Mọi lỗi khác (hết giờ chờ trả lời, đứt giữa chừng) thì tin có thể đã tới:
		# ghi Chưa rõ để người đối chiếu, không gửi lại tự động.
		if chua_gui_di(e):
			return MANG_LOI, "Chưa kết nối được Zalo (%s), máy sẽ gửi lại." % type(e).__name__, None
		if "Timeout" in type(e).__name__:
			return "Chưa rõ", "Zalo không trả lời trong %s giây." % TIMEOUT, None
		return "Chưa rõ", "Đứt kết nối với Zalo (%s), không rõ tin đã tới chưa." % type(e).__name__, None


# Codex #428 vòng 12: lỗi làm chết cả giao dịch (MariaDB đã tự rollback hết, kể cả
# savepoint). Không được nuốt: chứng từ phải báo lỗi chứ không được báo thành công.
# v577 (Codex #444 vòng 5): dời sang vagabond/loi_csdl.py để phiếu thu dùng chung.
from vagabond.loi_csdl import LOI_CHET_GIAO_DICH, MA_CHET_GIAO_DICH, chet_giao_dich  # noqa: E402,F401


def loi_get_me(tt, loi):
	"""THUẦN: câu báo cho quản trị sau khi gọi getMe, rỗng là token dùng được.

	Codex #428 vòng 14: Zalo trục trặc tạm thời (hết giờ, 5xx, chưa kết nối được)
	không có nghĩa token sai; báo thử lại sau, đừng bảo người ta đổi token đúng."""
	if tt == "Đã gửi":
		return ""
	if tt in ("Chưa rõ", MANG_LOI):
		return ("Chưa kiểm được token vì Zalo đang không trả lời ổn định (%s). Token CHƯA bị coi là sai, "
			"đừng đổi token; bấm Nối Zalo Bot lại sau ít phút." % loi)
	return "Token Zalo Bot chưa đúng. %s" % loi


def chua_gui_di(e):
	"""THUẦN: True nếu lỗi xảy ra trước khi gửi được gì tới Zalo (DNS, không mở được
	kết nối, proxy từ chối). Dò cả chuỗi lỗi bọc nhau của requests và urllib3."""
	thay, hang = set(), [e]
	while hang:
		x = hang.pop()
		if not isinstance(x, BaseException) or id(x) in thay:
			continue
		thay.add(id(x))
		if type(x).__name__ in LOI_CHUA_GUI:
			return True
		hang += [x.__cause__, x.__context__, getattr(x, "reason", None)] + list(getattr(x, "args", ()) or ())
	return False


def goi_gui(chat_id, tin, anh=None):
	"""THUẦN (v613): (method, body) cho Zalo Bot API. Có ảnh thì sendPhoto, chữ thành
	chú thích (tối đa 2.000 ký tự, đúng giới hạn sendPhoto); không thì sendMessage."""
	anh = str(anh or "").strip()
	if anh:
		return "sendPhoto", {"chat_id": str(chat_id), "photo": anh, "caption": tin_soan_san(tin)}
	return "sendMessage", {"chat_id": str(chat_id), "text": tin}


def _gui_zalo(chat_id, tin, anh=None, bot=None):
	# v903 (Codex #854): tin trả lời ngay trong chat riêng (link nối, mã sai, đã nối) truyền
	# thẳng bot vừa nhận tin. Chat chưa nối không có dòng nơi nhận và có thể đã rời danh
	# sách 20 chat mới, khi đó _bot_chat đoán bot chính, mà người đó chưa từng nhắn bot chính.
	# v606: mọi đường gửi (gửi ngay, xả giờ im, trả lời mã nhóm, gửi thử) đi qua
	# đây, nên chọn bot ở đây theo một nguồn duy nhất bot_cua_chat.
	# Codex #492 (P2): chưa đọc được bot của nhóm thì chưa gửi gì, trả MANG_LOI để
	# hàng đợi gửi lại sau, không gửi bằng bot khác (bot không ở trong nhóm thì Zalo
	# từ chối, tin ghi Lỗi và mất). Lỗi làm chết giao dịch vẫn đi lên như mọi chỗ khác.
	try:
		bot = ma_bot(bot) if bot is not None and str(bot).strip() else _bot_chat(chat_id)
	except Exception as e:
		if chet_giao_dich(e):
			raise
		return MANG_LOI, "Chưa đọc được bot gửi của nhóm (%s), máy sẽ gửi lại." % type(e).__name__
	method, body = goi_gui(chat_id, tin, anh)
	tt, loi, _ = _goi(method, body, bot)
	return tt, loi


def cat_dong(ds, toi_da=12, don_vi="đơn"):
	"""THUẦN: tối đa toi_da dòng chi tiết, phần còn lại gom thành "... và N đơn nữa".

	v604: thư cũ kê hết danh sách; tin Zalo chỉ có 2.000 ký tự và đọc trên điện
	thoại, nên chỉ kê vài dòng đầu rồi chỉ màn có đủ danh sách."""
	ds = [str(x) for x in (ds or []) if str(x or "").strip()]
	if len(ds) <= toi_da:
		return ds
	return ds[:toi_da] + ["... và %d %s nữa" % (len(ds) - toi_da, don_vi)]


def bao(loai, chu_de, tieu_de, dong=None, link=None, khoa=None, nguoi=None, han=None, kiem=None, nguon=None,
		ma_tin=None, noi_dung=None, anh=None, dau=None, chi_chat=None, nguoi_giu=None, mang=None, vai_giu=None,
		tru_giu=None, chuong_giu=1, vao_nhom=1, chuong_rieng=None, vet=None, chi_giu=0, chi_app=0,
		day=None):
	"""Điểm gọi DUY NHẤT cho mọi nơi trong app. Không ném lỗi ra ngoài, TRỪ lỗi làm chết
	cả giao dịch (deadlock, chờ khoá quá hạn): khi đó chứng từ phải dừng, không được báo
	thành công trong khi cơ sở dữ liệu đã rollback (Codex #428 vòng 12).

	khoa: mã sự kiện để chống trùng (ví dụ "cho_duyet:PKT-2026-00067").
	Thiếu khoa thì không chống trùng (chỉ dùng cho tin một lần).
	kiem, nguon: mã trong DIEU_KIEN và tên chứng từ; trước khi gửi (kể cả sau
	giờ im) máy hỏi lại việc còn mở không, hết việc thì bỏ, không nhắc thừa.
	ma_tin: mã trong TIN (v604); nhóm đã tích Tin nhận chỉ nhận tin có mã khớp.
	noi_dung: tin đã soạn sẵn theo mẫu riêng (v606, báo cáo cuối ngày); có thì
	dùng nguyên văn (cắt ở TOI_DA_KY_TU) thay cho khuôn soan_tin.
	anh: đường dẫn công khai của một ảnh (v613, bảng tồn, sản lượng); có thì gửi
	ảnh, chữ của tin thành chú thích ảnh. Zalo tự tải ảnh từ đường dẫn này.
	dau: dấu nội dung (v654, tin Bánh có sẵn hôm nay) ghi kèm dòng hộp thư, để
	nơi phát đọc lại từ sổ xem lần trước đã báo trạng thái nào.
	chi_chat: mã chat (v802); có thì chỉ ghi cho nhóm đó, cho nơi phát tự xét "đã nhắc" theo từng
	nhóm (tin_kho.nhac_chuyen_chua_nhan).
	nguoi_giu, mang, vai_giu, tru_giu (v930, nguoi_giu.py): gửi Zalo riêng ĐÚNG người giữ việc thay
	vì cả bộ phận. nguoi_giu: user, danh sách user (một bậc) hay danh sách bậc; mang: mã mảng
	(nguoi_giu.MANG) làm bậc sau cùng; vai_giu: vai phải còn có; tru_giu: user không được nhận.
	chuong_giu=0 (v940): nơi phát đã giao việc kèm chuông app thì người giữ chưa nối Zalo không bị rung lần hai.
	Không bậc nào có người hợp lệ nhận Zalo thì gửi cả bộ phận như cũ.
	vao_nhom=0 (v1071): không gửi vào nhóm Zalo nào, chỉ Zalo riêng và chuông app.
	chi_giu=1 (v1183): tin viết cho đúng người giữ ("đơn của bạn"): người giữ hợp lệ mà chưa nối Zalo thì chỉ nhận
	chuông app, KHÔNG gửi sang Zalo riêng của người khác cùng bộ phận. Không ai hợp lệ thì vẫn về bộ phận.
	chi_app=1 (v1251): không gửi Zalo dưới mọi hình thức, kể cả Zalo riêng của người giữ: chỉ thông báo điện thoại và chuông app.
	day=(tiêu đề, thân) (v1308): chữ riêng của thông báo điện thoại cho người giữ, thay câu "Việc tới lượt bạn" khi tin chỉ để biết.
	chuong_rieng (v1183): hàm trả {tài khoản: {"tieu_de", "dong", "noi_dung", "link"}}, chỉ gọi khi KHÔNG
	nhóm Zalo nào nhận: tin vào chuông và thông báo điện thoại của đúng người đó. Tin không khai thì vào chuông của
	bộ phận (chuong.py). Trước đây tin không nhóm nào nhận chỉ nằm ở Error Log, 29/12/2026 mạng Bếp đổi mà
	không ai biết. vet: dict nơi gọi đưa vào, máy ghi vet["chuong"] = 1 khi tin đã có chỗ đọc trong app.
	Giá trị trả về vẫn chỉ là các dòng GỬI ZALO.

	Codex #425: ghi tin vào sổ ("Chờ gửi") NGAY TRONG giao dịch của chứng từ,
	rồi mới xếp hàng đợi sau commit. Chứng từ rollback thì tin cũng mất theo;
	Redis hỏng lúc xếp hàng thì tin vẫn nằm trong sổ, nhịp quet_cho_gui gửi bù."""
	try:
		# v1308 (Codex #1351): công tắc bắn tin Zalo không tắt tin chỉ nằm trong app.
		if getattr(frappe.flags, "vagabond_kiem_that", False) or not (chi_app or _bat()):
			return
		tin = {"loai": loai, "chu_de": chu_de, "tieu_de": tieu_de, "dong": list(dong or []),
			"link": link, "khoa": khoa, "nguoi": nguoi, "han": han, "kiem": kiem, "nguon": nguon,
			"ma_tin": ma_tin, "noi_dung": noi_dung, "anh": anh, "dau": dau, "chi_chat": chi_chat, "vao_nhom": vao_nhom,
			"chuong_rieng": chuong_rieng, "chi_giu": chi_giu, "chi_app": chi_app, "day": day}
		if not nguoi_giu and not mang and not chi_chat:
			# v940: tin kế toán chưa có người giữ riêng thì đi theo người giữ mảng (một nguồn
			# nguoi_giu.MANG_CUA_MA); mảng trống thì cả phòng như cũ.
			from vagabond import nguoi_giu as ng

			mang = ng.mang_cua(ma_tin)
		if nguoi_giu or mang:
			from vagabond import nguoi_giu as ng

			tin["bac"] = ng.bac_hop_le(nguoi_giu, mang, vai_giu, tru_giu)
			if not chuong_giu:
				# v940: nơi phát đã tự giao việc kèm chuông (giao_viec) thì không rung lần hai.
				tin["khong_chuong"] = 1
		ten = _ghi_hop_thu(tin)
		if vet is not None and tin.get("co_chuong"):
			vet["chuong"] = 1
		if ten:
			frappe.db.after_commit.add(lambda: _xep(ten))
		return ten
	except Exception as e:
		if chet_giao_dich(e):
			raise
		frappe.log_error("Chưa ghi được tin Zalo loại %s." % loai, "kenh_zalo: bao loi")


def co_nhom_nhan(loai, chu_de, ma_tin=None):
	"""Kênh đang bật và có ít nhất một nhóm nhận loại tin này. Đọc cài đặt hỏng thì coi như chưa có
	nhóm. Nơi gọi dùng để phân biệt "bao() trả rỗng vì không ai nhận" với "ghi tin hỏng" (v712)."""
	try:
		return bool(_bat()) and bool(chon_nhom(_cac_nhom(), loai, chu_de, ma_tin))
	except Exception:
		return False


def bao_hoac_ghi_loi(loai, chu_de, tieu_de, dong=None, **kw):
	"""Như bao(), cho tin chỉ có MỘT dịp báo (hook lúc tạo phiếu, nhịp lịch): không
	nhóm nào nhận thì để lại Error Log hành động được, nêu tên tin và chứng từ
	(v597 Codex #481, v604). Trả tên các dòng như bao()."""
	vet = {}
	ten = bao(loai, chu_de, tieu_de, dong, vet=vet, **kw)
	# v1183: không nhóm Zalo nào nhận nhưng tin đã vào chuông đúng người thì không phải lỗi.
	if not ten and not vet.get("chuong") and not getattr(frappe.flags, "vagabond_kiem_that", False):
		# v604: nhịp lặp (23:55, 2h, 8h25) gọi lại cùng khoá thì bao() trả rỗng vì tin
		# đã nằm trong sổ, không phải vì thiếu nhóm. Chỉ ghi lỗi khi thật sự không có
		# nhóm nào nhận; đọc cài đặt hỏng thì coi như chưa có nhóm (thà báo thừa).
		if co_nhom_nhan(loai, chu_de, kw.get("ma_tin")):
			return ten
		t, loi = chu_chua_nhom(loai, chu_de, kw.get("nguon"), kw.get("ma_tin"))
		# v904: cùng một tin chưa có nhóm nhận thì 6 giờ một dòng (site 18/12: 60 dòng/ngày
		# cho cùng tin Dự chi công nợ); việc cần làm là tích tin cho nhóm, không phải đọc từng dòng.
		from vagabond import loi_gian

		loi_gian.ghi(t, loi, fr=frappe)
	return ten


def _ghi_hop_thu(tin):
	"""Ghi mỗi nhóm khớp một dòng "Chờ gửi" trong giao dịch hiện tại. Trả tên các dòng mới.

	Mỗi dòng có savepoint riêng: trùng khoá (sự kiện đã ghi) hay lỗi lẻ thì lùi
	đúng dòng đó, không đụng tới chứng từ đang lưu."""
	# v619 (anh Việt 28/10/2026): mọi đường mở trong tin đi vào APP, không vào Desk.
	# Đổi TRƯỚC khi soạn để phần cắt độ dài tính trên đường đã đổi.
	from vagabond import lien_ket_app

	link = lien_ket_app.doi_mot_link(tin.get("link")) if tin.get("link") else tin.get("link")
	dong = [lien_ket_app.doi_tin(x) if isinstance(x, str) else x for x in (tin.get("dong") or [])]
	noi_dung = tin_soan_san(lien_ket_app.doi_tin(tin.get("noi_dung"))) or soan_tin(tin.get("loai"),
		tin.get("tieu_de"), dong, link, tin.get("nguoi"), tin.get("han"))
	if khong_duoc_tien(tin.get("ma_tin")):
		noi_dung, bo = bo_dong_tien(noi_dung)
		if bo:
			# Nơi phát soạn lọt số tiền: tin vẫn đi (đã lọc), kỹ thuật biết để sửa nơi phát.
			# v904: giãn 6 giờ (site 18/12: 60 dòng/ngày cho cùng tin tm_du_chi). Tiêu đề giữ nguyên
			# để nhóm lỗi lặp đúng mô-đun; mã tin nằm trong lời.
			from vagabond import loi_gian

			loi_gian.ghi("kenh_zalo: tin don hang lot tien",
				"Tin %s mang số tiền, đã bỏ %s chỗ trước khi gửi." % (tin.get("ma_tin"), bo), fr=frappe)
	ra = []
	chi = str(tin.get("chi_chat") or "").strip()
	tat_ca = _cac_nhom()
	nhan = chon_nhom(tat_ca, tin.get("loai"), tin.get("chu_de"), tin.get("ma_tin"))
	chuong = []
	if tin.get("bac") is not None:
		# v930: đúng người giữ việc (nguoi_giu.chon). Người hợp lệ chưa nối Zalo nhận chuông
		# app SAU commit: chứng từ rollback thì không ai bị gọi vì một việc không có thật.
		from vagabond import nguoi_giu as ng

		nhan, chuong, bac = ng.chon(nhan, [n for n in tat_ca if n.get("rieng") and not tin.get("chi_app")], tin["bac"], tin.get("ma_tin"), GOP)
		if tin.get("chi_giu") and bac is None and chuong:
			nhan = []
	if not tin.get("vao_nhom", 1):
		nhan = [n for n in nhan if n.get("rieng")]
	if tin.get("chi_app"):
		nhan = []
	khoa = tin.get("khoa") or frappe.generate_hash(length=12)
	trong_app = tin_gop.can_dong_trong_app(tin.get("ma_tin"), nhan)
	if not trong_app and not nhan and not chuong and not chi and tin.get("ma_tin") in TIN:
		# v1183: không ai nhận thì tin vào chuông trong app, không để mất.
		rieng = tin["chuong_rieng"]() if tin.get("chuong_rieng") else None
		if rieng:
			_chuong_tung_nguoi(tin, rieng, khoa, link)
			tin["co_chuong"] = 1
		else:
			trong_app = True
	if chuong or trong_app:
		tin["co_chuong"] = 1
	rung = list(chuong) if chi else []
	for u in chuong if not chi and not tin.get("khong_chuong") else []:
		# v1183: thông báo điện thoại tắt là mất, nên người giữ chưa nối Zalo luôn có dòng chuông của riêng họ.
		# Cùng chữ với dòng của bộ phận thì chuong.gop_tin gộp làm một.
		# v1420 (Codex #1475): chỉ rung điện thoại khi dòng chuông là dòng MỚI. Nhịp nền gọi lại cùng khoá thì dòng đã có, không rung nữa.
		if _them_dong(tin, noi_dung, {"ten_nhom": tin_gop.CHUONG_RIENG, "nguoi_giu": u}, khoa_tin(khoa, "app:" + u), TRONG_APP):
			rung.append(u)
	if rung and not tin.get("khong_chuong"):
		from vagabond import nguoi_giu as ng

		lk, td, kh = link, tin.get("tieu_de"), tin.get("khoa")
		them = {"day": tin["day"]} if tin.get("day") else {}
		frappe.db.after_commit.add(lambda: ng.bao_chuong(rung, td, lk, kh, **them))
	if trong_app:
		# v1071: tin đã rút khỏi nhóm vẫn hiện ở chuông. Dòng này không gửi đi đâu nên không
		# nằm trong kết quả trả về (nơi gọi dùng kết quả để biết có ai nhận Zalo không).
		_them_dong(tin, noi_dung, {"ten_nhom": "Chuông trong app"}, khoa_tin(khoa, "app"), TRONG_APP)
	for n in nhan:
		if chi and str(n.get("chat_id") or "").strip() != chi:
			continue
		ten = _them_dong(tin, noi_dung, n, khoa_tin(khoa, n.get("chat_id")), CHO_GUI, trong_app)
		if ten:
			ra.append(ten)
	return ra


def _chuong_tung_nguoi(tin, rieng, khoa, link_chung):
	"""v1183: mỗi người một dòng chuông của riêng họ (chuong.py lọc theo nguoi_giu), kèm thông báo điện thoại
	SAU commit. Cùng khoá thì dòng đã có, không báo lần hai.

	Bản riêng không đổi chữ nào ({} hay chỉ có link) thì đọc nguyên nội dung chung. Đã có tiêu đề hay dòng riêng thì
	KHÔNG lấy dòng chung: dòng chung có thể kê tên người khác."""
	from vagabond import lien_ket_app
	from vagabond import nguoi_giu as ng

	for u, x in sorted(rieng.items()):
		link = lien_ket_app.doi_mot_link(x["link"]) if x.get("link") else link_chung
		td = x.get("tieu_de") or tin.get("tieu_de")
		dong = (x if "dong" in x or x.get("tieu_de") else tin).get("dong") or []
		nd = tin_soan_san(lien_ket_app.doi_tin(x.get("noi_dung"))) or soan_tin(tin.get("loai"), td, dong,
			link, tin.get("nguoi"), tin.get("han"))
		if khong_duoc_tien(tin.get("ma_tin")):
			nd, _bo = bo_dong_tien(nd)
		if _them_dong(tin, nd, {"ten_nhom": tin_gop.CHUONG_RIENG, "nguoi_giu": u}, khoa_tin(khoa, "app:" + u), TRONG_APP):
			frappe.db.after_commit.add(lambda u=u, td=td, link=link: ng.bao_chuong([u], td, link, khoa))


def _them_dong(tin, noi_dung, n, ten, trang_thai, an_chuong=False):
	"""Ghi một dòng sổ tin trong điểm lưu riêng. Trả tên dòng, None nếu trùng khoá hay lỗi lẻ.
	an_chuong: chuông đã có dòng "Trong app" của cùng tin, không hiện dòng này lần nữa."""
	sp = "zl_" + frappe.generate_hash(length=8)
	frappe.db.savepoint(sp)
	try:
		frappe.get_doc({"doctype": "Vagabond Tin Kenh", "name": ten, "khoa": ten,
			"nhom": n.get("ten_nhom"), "chat_id": str(n.get("chat_id") or "").strip(), "loai": tin.get("loai"),
			"chu_de": tin.get("chu_de"), "noi_dung": noi_dung,
			"kiem": tin.get("kiem") or "", "nguon": tin.get("nguon") or "",
			"ma_tin": tin.get("ma_tin") or "", "anh": tin.get("anh") or "", "dau": tin.get("dau") or "",
			"nguoi_giu": n.get("nguoi_giu") or "", "an_chuong": 1 if an_chuong else 0,
			"luc_gui": now_datetime() if trang_thai == TRONG_APP else None,
			"trang_thai": trang_thai}).insert(ignore_permissions=True)
		return ten
	except frappe.DuplicateEntryError:
		frappe.db.rollback(save_point=sp)
	except Exception as e:
		if chet_giao_dich(e):
			raise
		frappe.db.rollback(save_point=sp)
		frappe.log_error("Chưa ghi được một dòng tin Zalo loại %s." % tin.get("loai"), "kenh_zalo: ghi tin loi")
	return None


def _xep(ten):
	try:
		frappe.enqueue("vagabond.kenh_zalo.gui_hang_doi", queue="short", ten=list(ten))
	except Exception:
		# Dòng đã nằm trong sổ ở trạng thái Chờ gửi; quet_cho_gui sẽ gửi bù.
		frappe.log_error("Chưa xếp được %s tin Zalo vào hàng đợi, sẽ gửi bù." % len(ten), "kenh_zalo: hang doi loi")


def _ham_kiem(kiem):
	def ham(nguon):
		return frappe.get_attr(DIEU_KIEN[kiem])(nguon)
	return ham


def _con_can(kiem, nguon):
	"""Hỏi lại việc còn mở không. Mã lạ hoặc hàm lỗi: vẫn gửi, có log không lộ nội dung."""
	if kiem and kiem not in DIEU_KIEN:
		frappe.log_error("Mã kiểm tin Zalo lạ: %s" % kiem, "kenh_zalo: ma kiem la")
		return True
	try:
		return con_can_lam(kiem, nguon, _ham_kiem(kiem) if kiem else None)
	except Exception:
		frappe.log_error("Không kiểm lại được việc của tin Zalo (%s)." % kiem, "kenh_zalo: kiem lai loi")
		return True


def soan_lai(kiem, nguon, noi_dung, ham):
	"""THUẦN: (nội dung sẽ gửi, đổi). ham(nguon) trả tin mới; trả None nghĩa là KHÔNG còn gì phải nhắc
	(Codex #755: ca huỷ hết người trước giờ gửi), khi đó trả (None, True) để nơi gửi bỏ tin. Lỗi thì giữ
	tin cũ (không chặn gửi), đổi = None để ghi Error Log."""
	if not kiem or not ham:
		return noi_dung, False
	try:
		moi = ham(nguon)
	except Exception:
		return noi_dung, None
	if moi is None:
		return None, True
	moi = tin_soan_san(moi) if moi else ""
	if not moi or moi == noi_dung:
		return noi_dung, False
	return moi, True


def _soan_lai(ten, r):
	"""Soạn lại một dòng sắp gửi (SOAN_LAI); đổi thì ghi lại noi_dung để sổ đúng tin đã gửi.
	Trả None khi không còn gì phải nhắc: nơi gọi bỏ tin (Bỏ qua), không gửi."""
	kiem = r.get("kiem")
	ham = (lambda nguon: frappe.get_attr(SOAN_LAI[kiem])(nguon)) if kiem in SOAN_LAI else None
	tin, doi = soan_lai(kiem, r.get("nguon"), r.get("noi_dung"), ham)
	if doi is None:
		frappe.log_error("Không soạn lại được tin Zalo (%s); gửi tin cũ." % kiem, "kenh_zalo: soan lai loi")
	elif doi and tin is not None:
		frappe.db.set_value("Vagabond Tin Kenh", ten, "noi_dung", tin, update_modified=False)
	return tin


def gui_hang_doi(ten):
	"""Chạy trong worker: gửi các dòng Chờ gửi theo tên. Mỗi dòng claim nguyên tử."""
	if not _bat():
		return
	gio = now_datetime().strftime("%H:%M")
	theo_chat = {str(n.get("chat_id") or "").strip(): n for n in _cac_nhom()}
	for t in ten or []:
		_gui_mot(t, theo_chat, gio)


def _nhan_mot(ten):
	"""Claim một dòng Chờ gửi bằng UPDATE có điều kiện; trả dòng nếu lượt này nhận được."""
	ma = frappe.generate_hash(length=20)
	frappe.db.sql("""update `tabVagabond Tin Kenh` set trang_thai='Đang gửi', ma_lo=%s, modified=%s
		where name=%s and trang_thai=%s""", (ma, now_datetime(), ten, CHO_GUI))
	frappe.db.commit()
	r = frappe.db.get_value("Vagabond Tin Kenh", ten, ["name", "chat_id", "loai", "noi_dung", "kiem", "nguon", "ma_lo", "anh",
		"ma_tin", "nguoi_giu"], as_dict=True)
	return r if r and r.get("ma_lo") == ma else None


def _gui_mot(ten, theo_chat, gio):
	r = _nhan_mot(ten)
	if not r:
		return
	n = theo_chat.get(str(r.get("chat_id") or "").strip())
	if not n or not cint(n.get("bat")):
		frappe.db.set_value("Vagabond Tin Kenh", ten, {"trang_thai": BO_QUA, "loi": NHOM_TAT,
			"luc_gui": now_datetime()})
		frappe.db.commit()
		return
	if not rieng_con_nhan(n, r.get("ma_tin"), r.get("nguoi_giu")):
		frappe.db.set_value("Vagabond Tin Kenh", ten, {"trang_thai": BO_QUA, "loi": RIENG_THOI_NHAN,
			"luc_gui": now_datetime()})
		frappe.db.commit()
		return
	# v817: tin thuộc lượt gom (việc buổi sáng, nhật ký cuối ngày) giữ lại, xa_tin_gom gửi
	# một tin gộp tới giờ gom. Đứng TRƯỚC giờ im: tới giờ gom mà nhóm đang im thì chờ hết im.
	if r.get("ma_tin") in tin_gop.GIO_GOM:
		frappe.db.set_value("Vagabond Tin Kenh", ten, {"trang_thai": HOAN_GOM, "ma_lo": None})
		frappe.db.commit()
		return
	if r.get("loai") != "canh_bao" and trong_gio_im(gio, n.get("im_tu"), n.get("im_den")):
		frappe.db.set_value("Vagabond Tin Kenh", ten, {"trang_thai": "Hoãn giờ im"})
		frappe.db.commit()
		return
	# Codex #413 P2: hỏi lại ngay trước HTTP, không tin ảnh chụp lúc tạo tin.
	if not _con_can(r.get("kiem"), r.get("nguon")):
		frappe.db.set_value("Vagabond Tin Kenh", ten, {"trang_thai": BO_QUA, "luc_gui": now_datetime()})
		frappe.db.commit()
		return
	# v802: chỉ nhắc phần chưa xong, đúng người hiện tại; không còn gì thì bỏ tin.
	r["noi_dung"] = _soan_lai(ten, r)
	if r["noi_dung"] is None:
		frappe.db.set_value("Vagabond Tin Kenh", ten, {"trang_thai": BO_QUA, "luc_gui": now_datetime()})
		frappe.db.commit()
		return
	# Codex #425 vòng 9: đổi sang "Chưa rõ" và commit NGAY TRƯỚC khi gọi Zalo, có
	# điều kiện theo mã lô. Nhờ vậy dòng kẹt "Đang gửi" chắc chắn chưa gọi Zalo
	# (quet_cho_gui trả nó về Chờ gửi), còn dòng kẹt "Chưa rõ" thì không tự gửi lại.
	# Lượt đã bị trả về Chờ gửi (mất mã lô) thì dừng, không gửi trùng.
	frappe.db.sql("""update `tabVagabond Tin Kenh` set trang_thai=%s, modified=%s
		where name=%s and ma_lo=%s and trang_thai=%s""", (CHUA_RO, now_datetime(), ten, r.get("ma_lo"), DANG_GUI))
	frappe.db.commit()
	if (frappe.db.get_value("Vagabond Tin Kenh", ten, ["trang_thai", "ma_lo"], as_dict=True) or {}).get("ma_lo") != r.get("ma_lo"):
		return
	tt, loi = _gui_zalo(r.get("chat_id"), r.get("noi_dung"), r.get("anh"))
	if tt == MANG_LOI:
		# Chưa gửi được gì: về Chờ gửi, nhịp quet_cho_gui gửi lại.
		frappe.db.set_value("Vagabond Tin Kenh", ten, {"trang_thai": CHO_GUI, "ma_lo": None, "loi": loi})
	else:
		frappe.db.set_value("Vagabond Tin Kenh", ten, {"trang_thai": tt, "loi": loi, "luc_gui": now_datetime()})
	frappe.db.commit()
	_sau_gui_rieng(n, tt, loi, r.get("noi_dung"))
	han_muc_bot.sau_gui(n, tt, loi, r.get("noi_dung"), [r.get("ma_tin")])


def _sau_gui_rieng(n, tt, loi, noi_dung):
	"""v870 hướng B: tin gửi riêng một người mà Zalo từ chối (người đó chặn bot, xoá chat) thì
	bắn thông báo đẩy của app cho người đó; gửi được thì xoá dấu lỗi cũ. Tin nhóm không đi đây.
	"Chưa rõ" không bắn: tin có thể đã tới."""
	if not (n or {}).get("rieng") or not n.get("user"):
		return
	from vagabond import zalo_rieng
	if tt == "Lỗi":
		zalo_rieng.bao_du_phong(n["user"], noi_dung, loi)
		frappe.db.commit()
	elif tt == "Đã gửi":
		zalo_rieng.da_gui_duoc(n["user"])
		frappe.db.commit()


def quet_cho_gui():
	"""5 phút một lần: gửi bù các dòng còn Chờ gửi quá 2 phút (hàng đợi hỏng, worker
	chưa chạy). Claim trong _gui_mot nên chạy chồng với worker thường vẫn chỉ gửi một lần."""
	if not _bat():
		return
	from frappe.utils import add_to_date
	# Codex #425 vòng 9: worker chết sau khi nhận mà trước khi gọi Zalo thì dòng kẹt
	# "Đang gửi"; quá KET_PHUT phút thì trả về Chờ gửi, xoá mã lô để lượt cũ (nếu
	# còn sống) không gửi được nữa.
	han = add_to_date(now_datetime(), minutes=-KET_PHUT)
	# v817: dòng gộp kẹt của lượt gom về lại Hoãn gom (không thành tin giờ im).
	ma_gom = sorted(tin_gop.GIO_GOM)
	frappe.db.sql("""update `tabVagabond Tin Kenh` set trang_thai=%s, ma_lo=null, modified=%s
		where trang_thai='Đang gửi gộp' and modified < %s and ma_tin in (""" + ", ".join(["%s"] * len(ma_gom)) + ")",
		tuple([HOAN_GOM, now_datetime(), han] + ma_gom))
	for cu, moi in ((DANG_GUI, CHO_GUI), ("Đang gửi gộp", "Hoãn giờ im")):
		# Vòng 10: dòng gộp kẹt cũng chưa gọi Zalo (có mốc Chưa rõ), trả về Hoãn giờ im
		# để lượt xả sau gửi lại.
		frappe.db.sql("""update `tabVagabond Tin Kenh` set trang_thai=%s, ma_lo=null, modified=%s
			where trang_thai=%s and modified < %s""", (moi, now_datetime(), cu, han))
	frappe.db.commit()
	ds = frappe.get_all("Vagabond Tin Kenh", filters={"trang_thai": CHO_GUI,
		"creation": ["<", add_to_date(now_datetime(), minutes=-2)]}, pluck="name", order_by="creation asc",
		limit_page_length=100)
	if ds:
		gui_hang_doi(ds)


def _nhan_lo(chat_id, ma_lo):
	"""Claim NGUYÊN TỬ các tin hoãn của một nhóm bằng một câu UPDATE có điều kiện.

	Codex #413 P2: hai lượt xả chạy chồng thì mỗi dòng chỉ đổi được trạng thái
	một lần (khoá dòng của MariaDB), lượt sau đọc theo ma_lo của chính mình nên
	không thấy dòng của lượt trước. Commit TRƯỚC khi gọi Zalo.
	Codex #417: nhận theo mã chat, đổi tên nhóm không làm kẹt tin hoãn."""
	frappe.db.sql("""update `tabVagabond Tin Kenh` set trang_thai='Đang gửi gộp', ma_lo=%s, modified=%s
		where chat_id=%s and trang_thai='Hoãn giờ im' order by creation limit %s""", (ma_lo, now_datetime(), chat_id, LO_GOP))
	frappe.db.commit()
	return frappe.get_all("Vagabond Tin Kenh", filters={"ma_lo": ma_lo},
		fields=["name", "noi_dung", "kiem", "nguon", "anh", "ma_tin", "nguoi_giu"], order_by="creation asc", limit_page_length=LO_GOP)


def _moc_chua_ro(ten_ds, ma_lo):
	"""Codex #425 vòng 10: đổi đúng các dòng của MỘT phần gộp sang "Chưa rõ" và commit
	ngay trước lời gọi Zalo. Trả True nếu lượt này còn giữ các dòng đó.

	Các dòng một phần được nhận cùng lúc nên bị trả về Hoãn giờ im cùng lúc: hoặc
	còn giữ đủ, hoặc mất hết. Mất thì lượt này dừng, lượt khác đã gửi."""
	frappe.db.sql("update `tabVagabond Tin Kenh` set trang_thai=%s, modified=%s where ma_lo=%s and trang_thai='Đang gửi gộp'"
		" and name in (" + ", ".join(["%s"] * len(ten_ds)) + ")", tuple([CHUA_RO, now_datetime(), ma_lo] + list(ten_ds)))
	frappe.db.commit()
	return all((frappe.db.get_value("Vagabond Tin Kenh", t, ["trang_thai", "ma_lo"], as_dict=True) or {}).get("ma_lo") == ma_lo
		for t in ten_ds)


def _bo_hoan_nhom_tat(dang_bat):
	"""Codex #425 vòng 9: tin hoãn của nhóm đã tắt hoặc bị gỡ khỏi bảng thì ghi Bỏ qua,
	để bật lại nhóm sau này không bắn ra tin cũ."""
	# Giờ lấy từ máy chủ ứng dụng (múi giờ của site), không lấy giờ của MariaDB
	# vì múi giờ cơ sở dữ liệu có thể khác.
	q = "update `tabVagabond Tin Kenh` set trang_thai=%s, loi=%s, luc_gui=%s where trang_thai in ('Hoãn giờ im', 'Hoãn gom')"
	if dang_bat:
		q += " and chat_id not in (" + ", ".join(["%s"] * len(dang_bat)) + ")"
	frappe.db.sql(q, tuple([BO_QUA, NHOM_TAT, now_datetime()] + list(dang_bat)))
	frappe.db.commit()


def xa_gio_im():
	"""Mỗi giờ: nhóm nào hết giờ im mà còn tin hoãn thì gửi tin tổng hợp.

	Codex #413: chia theo độ dài thật, mỗi việc nằm trọn trong một tin và chỉ
	việc nằm trong tin đã gửi mới được ghi "Đã gửi gộp".
	Codex #425 vòng 10: ngay trước mỗi lời gọi Zalo, đúng các dòng của phần đó đổi
	sang "Chưa rõ". Worker chết thì dòng kẹt "Đang gửi gộp" chắc chắn chưa gọi Zalo
	(quet_cho_gui trả về Hoãn giờ im để gửi lại), dòng "Chưa rõ" thì không tự gửi lại."""
	if not _bat():
		return
	gio = now_datetime().strftime("%H:%M")
	nhom = _cac_nhom()
	_bo_hoan_nhom_tat([str(n.get("chat_id") or "").strip() for n in nhom if cint(n.get("bat")) and str(n.get("chat_id") or "").strip()])
	for n in nhom:
		chat = str(n.get("chat_id") or "").strip()
		if not cint(n.get("bat")) or not chat or trong_gio_im(gio, n.get("im_tu"), n.get("im_den")):
			continue
		ma = frappe.generate_hash(length=20)
		ds = _nhan_lo(chat, ma)
		con = []
		for r in ds:
			tin = _soan_lai(r.name, r) if rieng_con_nhan(n, r.get("ma_tin"), r.get("nguoi_giu")) and _con_can(r.get("kiem"), r.get("nguon")) else None
			if tin is not None:
				r["noi_dung"] = tin
				con.append(r)
			else:
				frappe.db.set_value("Vagabond Tin Kenh", r.name, {"trang_thai": BO_QUA, "luc_gui": now_datetime()})
		frappe.db.commit()
		if not con:
			continue
		# Codex #504 P2: tin có ảnh bảng (tồn cuối ngày, sản lượng) không gộp được vào tin
		# chữ, nên gửi riêng từng tin kèm ảnh, theo đúng thứ tự; tin chữ gộp như cũ.
		_gui_cac_phan(chat, con, chia_lo_gui(con), ma, "Hoãn giờ im", n)


def _gui_cac_phan(chat, con, cac_phan, ma, giu, n=None):
	"""Gửi từng phần của một lô đã nhận (ma_lo=ma). Mạng hỏng thì phần này và mọi phần
	chưa gọi về trạng thái giữ `giu` để lượt sau gửi lại. Dùng chung cho xả giờ im và gom.
	v870 (Codex #822): `n` là dòng nơi nhận; dòng người nối riêng thì kết quả từng phần đi
	qua _sau_gui_rieng như tin gửi ngay (Zalo từ chối thì chuông app, gửi được thì xoá lỗi)."""
	for tin, idx, anh in cac_phan:
		if not _moc_chua_ro([con[i].name for i in idx], ma):
			break
		tt, loi = _gui_zalo(chat, tin, anh)
		if tt == MANG_LOI:
			for i in idx:
				frappe.db.set_value("Vagabond Tin Kenh", con[i].name, {"trang_thai": giu, "ma_lo": None, "loi": loi})
			frappe.db.sql("""update `tabVagabond Tin Kenh` set trang_thai=%s, ma_lo=null, modified=%s
				where ma_lo=%s and trang_thai='Đang gửi gộp'""", (giu, now_datetime(), ma))
			frappe.db.commit()
			break
		for i in idx:
			frappe.db.set_value("Vagabond Tin Kenh", con[i].name, {
				"trang_thai": "Đã gửi gộp" if tt == "Đã gửi" else tt, "loi": loi, "luc_gui": now_datetime()})
		frappe.db.commit()
		_sau_gui_rieng(n, tt, loi, tin)
		han_muc_bot.sau_gui(n or {"chat_id": chat}, tt, loi, tin, [con[i].get("ma_tin") for i in idx])


def _nhan_lo_gom(chat_id, ma_lo, bay_gio):
	"""v817: nhận NGUYÊN TỬ các tin Hoãn gom đã tới giờ gom của một nhóm (UPDATE có điều
	kiện theo tên và trạng thái, hai lượt chạy chồng thì mỗi dòng chỉ một lượt nhận)."""
	# Codex #779 P2: lọc tới giờ TRƯỚC khi cắt lô. Đọc theo trang các dòng đang giữ (chỉ
	# tên, mã, giờ tạo), gom đủ LO_GOP dòng đã tới giờ; dòng chưa tới giờ (vd. nhật ký
	# 22:00) đứng trước không chắn dòng tới giờ (vd. việc kho 06:00) phía sau.
	from vagabond import nhip_nhac

	ten, dau, la_nghi = [], 0, None
	while len(ten) < LO_GOP:
		ds = frappe.get_all("Vagabond Tin Kenh", filters={"chat_id": chat_id, "trang_thai": HOAN_GOM},
			fields=["name", "ma_tin", "creation"], order_by="creation asc, name asc",
			limit_start=dau, limit_page_length=LO_GOP)
		if la_nghi is None and any(tin_gop.LOAI_CUA_MA.get(r.get("ma_tin")) in tin_gop.NGHI_CUOI_TUAN for r in ds):
			la_nghi = nhip_nhac.ham_nghi()
		ten += [r.name for r in ds if tin_gop.den_luot_gom(r.get("ma_tin"), r.get("creation"), bay_gio, la_nghi)]
		if len(ds) < LO_GOP:
			break
		dau += LO_GOP
	ten = ten[:LO_GOP]
	if not ten:
		return []
	frappe.db.sql("update `tabVagabond Tin Kenh` set trang_thai='Đang gửi gộp', ma_lo=%s, modified=%s where trang_thai=%s"
		" and name in (" + ", ".join(["%s"] * len(ten)) + ")", tuple([ma_lo, now_datetime(), HOAN_GOM] + ten))
	frappe.db.commit()
	return frappe.get_all("Vagabond Tin Kenh", filters={"ma_lo": ma_lo},
		fields=["name", "noi_dung", "kiem", "nguon", "anh", "ma_tin", "nguoi_giu"], order_by="creation asc", limit_page_length=LO_GOP)


def xa_tin_gom():
	"""v817, 5 phút một lần: nhóm nào có tin giữ đã tới giờ gom (tin_gop.GIO_GOM) thì gửi
	mỗi dòng gom một tin. Nhóm đang giờ im thì chờ hết im (tin gom không phải cảnh báo).
	Trước khi gửi vẫn hỏi lại việc còn mở và soạn lại như tin thường."""
	if not _bat():
		return
	bay_gio = now_datetime()
	gio = bay_gio.strftime("%H:%M")
	for n in _cac_nhom():
		chat = str(n.get("chat_id") or "").strip()
		if not cint(n.get("bat")) or not chat or trong_gio_im(gio, n.get("im_tu"), n.get("im_den")):
			continue
		ma = frappe.generate_hash(length=20)
		con = []
		for r in _nhan_lo_gom(chat, ma, bay_gio):
			tin = _soan_lai(r.name, r) if rieng_con_nhan(n, r.get("ma_tin"), r.get("nguoi_giu")) and _con_can(r.get("kiem"), r.get("nguon")) else None
			if tin is not None:
				r["noi_dung"] = tin
				con.append(r)
			else:
				frappe.db.set_value("Vagabond Tin Kenh", r.name, {"trang_thai": BO_QUA, "luc_gui": now_datetime()})
		frappe.db.commit()
		if con:
			_gui_cac_phan(chat, con, soan_lo_gom(con, bay_gio.strftime("%d/%m")), ma, HOAN_GOM, n)


# ------------------------------------------------------------ CỬA NGÕ

def _chi_quan_tri():
	if "System Manager" not in frappe.get_roles():
		frappe.throw("Chỉ quản trị được cài kênh Zalo.", frappe.PermissionError)


@frappe.whitelist(allow_guest=True, methods=["POST"])
def nhan():
	"""Zalo gọi khi có người nhắn hoặc @nhắc bot. Ghi lại mã chat để quản trị gán
	vào nhóm. v967: công tắc bot trả lời nhân viên bật thì tin của người đã nối
	được chuyển cho zalo_tro_ly (câu hỏi có lưu nhật ký); tắt thì không đọc nội dung."""
	bi_mat = {}
	try:
		bi_mat[BOT_CHINH] = _mat("zalo_bi_mat", BOT_CHINH)
	except Exception:
		pass
	try:
		# Đọc bảng Bot thêm lỗi thì chỉ bot thêm không vào được lượt này (401, Zalo gọi
		# lại sau); bot chính vẫn nhận như trước v606.
		for b in cac_bot(_bot_them())[1:]:
			bi_mat[b] = _mat("zalo_bi_mat", b)
	except Exception:
		pass
	gui_len = (frappe.get_request_header("X-Bot-Api-Secret-Token") or "") if frappe.request else ""
	# v606: mỗi bot một khoá bí mật; khoá khớp cho biết cập nhật đến từ bot nào. Bot
	# đã xoá khỏi bảng Bot thêm thì khoá của nó không còn được nhận.
	bot = bot_theo_bi_mat(gui_len, bi_mat)
	if not bot:
		frappe.local.response["http_status_code"] = 401
		return {"ok": False}
	try:
		goi = json.loads(frappe.request.data or b"{}")
	except Exception:
		goi = {}
	# Codex #425: hai nhóm nhắn cùng lúc thì hai yêu cầu cùng đọc danh sách cũ rồi
	# ghi đè nhau. Khoá các dòng Cài đặt trước khi đọc, đọc thẳng từ bảng (không
	# qua bộ nhớ đệm), ghi xong commit mới nhả khoá.
	frappe.db.sql("select field from `tabSingles` where doctype='Vagabond Settings' for update")
	cu = []
	try:
		v = frappe.db.sql("select value from `tabSingles` where doctype='Vagabond Settings' and field='zalo_chat_moi'")
		cu = json.loads((v[0][0] if v else None) or "[]")
	except Exception:
		cu = []
	ds, moi = ghi_chat_moi(cu, goi, now_datetime(), bot)
	chao = False
	# v870: chat RIÊNG gửi đúng mã 4 số lấy trong app thì nối người đó (zalo_rieng). Chỉ đọc
	# tin khớp mẫu mã, không lưu nội dung tin. Nối hay không, bot đều trả lời trong chat riêng.
	noi = None
	gui_link = None
	if moi and str(moi.get("loai") or "").upper() == "PRIVATE":
		from vagabond import zalo_rieng
		cid, ma = zalo_rieng.doc_ma(goi)
		if ma:
			noi = (cid, zalo_rieng.noi_bang_ma(cid, ma, bot)[0])
		else:
			# v903: Zalo chưa nối nhắn bot bất kỳ chữ gì thì bot gửi lại link nối (không chép mã).
			# Lỗi ở phần mới không được chặn điểm nhận (nhóm, mã nhóm vẫn chạy).
			try:
				if zalo_rieng.can_gui_link(cid):
					gui_link = (cid, moi.get("nguoi") or "")
			except Exception as e:
				if chet_giao_dich(e):
					raise
				frappe.log_error("Chưa xét được gửi link nối Zalo riêng %s." % ma_ngan(cid), "kenh_zalo: link rieng loi")
	# v967: người đã nối Zalo hỏi bot thì trả lời (zalo_tro_ly). Nhóm chưa khai trong Cài đặt vẫn
	# được trả lời mã nhóm như cũ. Lỗi ở phần này không được chặn điểm nhận.
	hoi = None
	if moi and not noi and not gui_link:
		try:
			from vagabond import zalo_tro_ly
			nhom = str(moi.get("loai") or "").upper() == "GROUP"
			if zalo_tro_ly.dang_bat() and (not nhom or moi["chat_id"] in [str(x.get("chat_id") or "").strip() for x in _chi_nhom()]):
				hoi = zalo_tro_ly.nhan_tin(goi, bot)
		except Exception as e:
			if chet_giao_dich(e):
				raise
			frappe.log_error(frappe.get_traceback(), "kenh_zalo: tro ly loi")
	if moi:
		# v591: nhóm nhắc bot lần đầu (hoặc lâu rồi chưa được trả lời) thì bot trả lời
		# mã nhóm ngay trong nhóm. Ghi mốc trước khi commit để hai lần nhắc liền nhau
		# không cùng trả lời (đã khoá dòng Cài đặt ở trên).
		if str(moi.get("loai") or "").upper() == "GROUP" and not hoi and can_chao(cu, moi["chat_id"], moi["luc"]):
			moi["chao"] = moi["luc"]
			chao = True
		frappe.db.set_single_value("Vagabond Settings", "zalo_chat_moi", json.dumps(ds, ensure_ascii=False))
		frappe.db.commit()
	if noi:
		try:
			frappe.enqueue("vagabond.zalo_rieng.tra_loi", queue="short", chat_id=noi[0], user=noi[1], bot=bot)
		except Exception:
			frappe.log_error("Chưa xếp được tin trả lời nối Zalo riêng %s." % ma_ngan(noi[0]), "kenh_zalo: noi rieng loi")
	if gui_link:
		try:
			frappe.enqueue("vagabond.zalo_rieng.gui_link", queue="short", chat_id=gui_link[0], bot=bot, ten_zalo=gui_link[1])
		except Exception:
			frappe.log_error("Chưa xếp được link nối Zalo riêng %s." % ma_ngan(gui_link[0]), "kenh_zalo: link rieng loi")
	if hoi:
		try:
			frappe.enqueue("vagabond.zalo_tro_ly.tra_loi", queue="short", **hoi)
		except Exception:
			frappe.log_error("Chưa xếp được câu hỏi trên Zalo %s." % ma_ngan(moi["chat_id"]), "kenh_zalo: tro ly loi")
	if chao:
		try:
			frappe.enqueue("vagabond.kenh_zalo.chao_nhom", queue="short", chat_id=moi["chat_id"], bot=bot)
		except Exception:
			frappe.log_error("Chưa xếp được tin trả lời mã nhóm Zalo %s." % ma_ngan(moi["chat_id"]), "kenh_zalo: chao loi")
	return {"ok": True}


def chao_nhom(chat_id, bot=None):
	"""Worker (v591): trả lời nhóm vừa @nhắc bot bằng mã nhóm. Lỗi chỉ ghi mã ngắn,
	không ghi mã chat đầy đủ hay token."""
	# v903 (Codex #854, cùng loại): trả lời bằng đúng bot vừa được @nhắc trong nhóm.
	tt, loi = _gui_zalo(chat_id, soan_chao(ma_ngan(chat_id)), bot=bot)
	if tt != "Đã gửi":
		frappe.log_error("Chưa gửi được tin trả lời mã nhóm Zalo %s: %s" % (ma_ngan(chat_id), loi), "kenh_zalo: chao loi")


@frappe.whitelist()
def nhom_da_nhan_bot():
	"""v591: hộp chọn nhóm trong Cài đặt đọc danh sách MỚI từ máy chủ mỗi lần mở,
	không dùng bản tải lúc mở màn (nhóm vừa nhắc bot sau đó sẽ không hiện)."""
	_chi_quan_tri()
	v = frappe.db.sql("select value from `tabSingles` where doctype='Vagabond Settings' and field='zalo_chat_moi'")
	try:
		cm = json.loads((v[0][0] if v else None) or "[]")
	except Exception:
		cm = []
	return ds_nhom_chon(cm, _chi_nhom())


def _ghi_noi(tt, goi_y, bot=BOT_CHINH):
	"""Ghi kết quả xác minh đường nhận vào Cài đặt để quản trị xem lại: bot chính
	ở ô cũ, bot thêm ở cột Kết quả nối của dòng bot đó."""
	nhan = {"ok": "Đã xác minh", "loi": "Xác minh THẤT BẠI", "chua_ro": "Chưa rõ"}.get(tt, tt)
	chu = "%s lúc %s. %s" % (nhan, str(now_datetime())[:16], goi_y or "")
	if ma_bot(bot) == BOT_CHINH:
		frappe.db.set_single_value("Vagabond Settings", "zalo_noi_trang_thai", chu)
	else:
		frappe.db.set_value("Vagabond Bot Zalo", {"parent": "Vagabond Settings", "ma_bot": ma_bot(bot)}, "trang_thai", chu)
	frappe.db.commit()


def _bao_noi(tt, goi_y, ten_bot="", bot=BOT_CHINH):
	if tt == "ok":
		if ma_bot(bot) != BOT_CHINH:
			return {"ok": 1, "xac_minh": tt, "bot": ten_bot, "ma_bot": ma_bot(bot),
				"loi_nhan": "Đã nối bot số %s (%s) và Zalo đã gọi thử đường nhận thành công. Thêm bot này vào nhóm Zalo mới (nhóm mà bot khác không vào được nữa) rồi @nhắc bot một lần; khi chọn nhóm đó trong Nhóm nhận tin, ERP tự gửi tin bằng bot này." % (ma_bot(bot), ten_bot)}
		return {"ok": 1, "xac_minh": tt, "bot": ten_bot,
			"loi_nhan": "Đã nối bot %s và Zalo đã gọi thử đường nhận thành công. Thêm bot vào nhóm Zalo rồi @nhắc bot một lần, mã nhóm sẽ hiện trong ô Chat vừa nhắn bot." % ten_bot}
	if tt == "loi":
		return {"ok": 0, "xac_minh": tt, "bot": ten_bot,
			"loi_nhan": "Zalo đã lưu đường nhận nhưng gọi thử THẤT BẠI (%s). Chưa dùng được. Kiểm tên miền site rồi bấm Zalo > Kiểm lại đường nhận." % (goi_y or "không rõ lý do")}
	return {"ok": 0, "xac_minh": tt, "bot": ten_bot,
		"loi_nhan": "Chưa biết Zalo có gọi được đường nhận không (%s). Bấm Zalo > Kiểm lại đường nhận sau ít phút." % (goi_y or "chưa rõ")}


def _bot_co_that(bot):
	"""Số bot quản trị bấm phải là bot đang có (bot chính hoặc một dòng Bot thêm)."""
	m = ma_bot(bot)
	if m == BOT_CHINH:
		return m
	if m not in cac_bot(_bot_them()):
		frappe.throw("Không thấy bot số %s trong bảng Bot thêm. Tải lại trang rồi thử lại." % m)
	return m


def _cat_mat(loai, bot, gia_tri):
	"""Cất token hay khoá bí mật của bot thêm vào kho mật khẩu (mã hoá)."""
	from frappe.utils.password import set_encrypted_password
	set_encrypted_password("Vagabond Settings", "Vagabond Settings", gia_tri, o_mat(loai, bot))


@frappe.whitelist(methods=["POST"])
def luu_bot(ma="", ten="", token=""):
	"""v606: thêm một bot (ma trống) hoặc đổi token, tên của bot thêm đã có.

	Kiểm token với Zalo (getMe) TRƯỚC khi lưu, nên token sai không vào được bảng.
	Không nhận token trùng bot khác: hai dòng cùng một bot thì không biết nhóm nào
	gửi bằng dòng nào. Trả số bot để Desk bấm Nối ngay sau đó."""
	_chi_quan_tri()
	token = str(token or "").strip()
	ten = str(ten or "").strip()[:60]
	s = frappe.get_single("Vagabond Settings")
	dong = s.get("zalo_bot_phu") or []
	ma = str(ma or "").strip()
	if ma:
		ma = _bot_co_that(ma)
		if ma == BOT_CHINH:
			frappe.throw("Token bot chính sửa ở ô Token Zalo Bot.")
	elif not token:
		frappe.throw("Dán token của bot mới (Zalo Bot Manager > bot > Token).")
	ten_zalo = ""
	if token:
		tt, loi, toi = _goi("getMe", {}, token=token)
		bao_loi = loi_get_me(tt, loi)
		if bao_loi:
			frappe.throw(bao_loi)
		loi_bot = kiem_bot(toi)
		if loi_bot:
			frappe.throw(loi_bot)
		ten_zalo = (toi or {}).get("account_name") or (toi or {}).get("display_name") or ""
		for m in cac_bot([r.as_dict() for r in dong]):
			if m != ma and hmac.compare_digest(_mat("zalo_bot_token", m), token):
				frappe.throw("Token này đang là của %s. Mỗi bot chỉ khai một lần." % ten_cua_bot(m, [r.as_dict() for r in dong]))
	if not ma:
		ma = ma_bot_moi(cac_bot([r.as_dict() for r in dong]), s.get("zalo_bot_ma_cuoi"))
		s.append("zalo_bot_phu", {"ma_bot": ma, "ten_bot": ten or ten_zalo or "Bot số %s" % ma, "co_token": 1})
		s.zalo_bot_ma_cuoi = int(ma)
	else:
		for r in dong:
			if str(r.ma_bot or "").strip() == ma:
				if ten:
					r.ten_bot = ten
				if token:
					r.co_token = 1
					r.trang_thai = ""
	s.flags.ignore_permissions = True
	s.save(ignore_permissions=True)
	if token:
		_cat_mat("zalo_bot_token", ma, token)
	frappe.db.commit()
	return {"ma_bot": ma, "ten": ten_cua_bot(ma, [r.as_dict() for r in (s.get("zalo_bot_phu") or [])])}


@frappe.whitelist(methods=["POST"])
def dang_ky_webhook(bot=BOT_CHINH):
	"""Quản trị bấm một lần: kiểm token, sinh khoá bí mật, đăng ký đường nhận.

	Codex #413 P1: khoá bí mật mới phải COMMIT trước khi gọi setWebhook, vì
	Zalo gọi thử đường nhận ngay lúc đăng ký từ một yêu cầu khác; và phải đọc
	result.verification chứ không tin ok:true ở ngoài."""
	_chi_quan_tri()
	bot = _bot_co_that(bot)
	tt, loi, toi = _goi("getMe", {}, bot)
	bao_loi = loi_get_me(tt, loi)
	if bao_loi:
		frappe.throw(bao_loi)
	loi_bot = kiem_bot(toi)
	if loi_bot:
		frappe.throw(loi_bot)
	ten_bot = (toi or {}).get("account_name") or (toi or {}).get("display_name") or ""
	bi_mat = _mat("zalo_bi_mat", bot)
	if len(bi_mat) < 16:
		bi_mat = secrets.token_urlsafe(32)
		if bot == BOT_CHINH:
			s = frappe.get_single("Vagabond Settings")
			s.zalo_bi_mat = bi_mat
			s.flags.ignore_permissions = True
			s.save(ignore_permissions=True)
		else:
			_cat_mat("zalo_bi_mat", bot, bi_mat)
	frappe.db.commit()
	duong = get_url("/api/method/vagabond.kenh_zalo.nhan")
	tt, loi, kq = _goi("setWebhook", {"url": duong, "secret_token": bi_mat}, bot)
	if tt != "Đã gửi":
		frappe.throw("Chưa đăng ký được đường nhận. %s" % loi)
	xm, goi_y = doc_xac_minh(kq)
	if xm == "chua_ro":
		tt2, _, kq2 = _goi("testWebhook", {}, bot)
		if tt2 == "Đã gửi":
			xm, goi_y = doc_xac_minh(kq2)
	_ghi_noi(xm, goi_y, bot)
	return dict(_bao_noi(xm, goi_y, ten_bot, bot), duong=duong)


@frappe.whitelist(methods=["POST"])
def kiem_webhook(bot=BOT_CHINH):
	"""Quản trị bấm để Zalo gọi thử lại đường nhận (testWebhook)."""
	_chi_quan_tri()
	bot = _bot_co_that(bot)
	tt, loi, kq = _goi("testWebhook", {}, bot)
	if tt != "Đã gửi":
		xm, goi_y = ("chua_ro", loi) if tt == "Chưa rõ" else ("loi", loi)
	else:
		xm, goi_y = doc_xac_minh(kq)
	_ghi_noi(xm, goi_y, bot)
	return _bao_noi(xm, goi_y, bot=bot)


@frappe.whitelist(methods=["POST"])
def gui_thu(chat_id, loai="thong_bao"):
	"""Gửi một tin mẫu tới đúng một mã chat; không chống trùng, không ghi sổ."""
	_chi_quan_tri()
	if loai not in LOAI:
		loai = "thong_bao"
	tin = soan_tin(loai, "Tin thử từ ERP Vagabond", ["Nếu nhóm thấy tin này là kênh đã nối đúng."],
		get_url("/bep"))
	tt, loi = _gui_zalo(chat_id, tin)
	if tt != "Đã gửi":
		frappe.throw("Gửi thử chưa được (%s). %s" % (tt, loi))
	return {"ok": 1, "loi_nhan": "Đã gửi tin thử."}


@frappe.whitelist()
def xem_truoc(loai="viec"):
	"""Xem trước nội dung một tin mẫu, KHÔNG gửi (Codex #410: tách xem trước với gửi thử)."""
	_chi_quan_tri()
	return {"tin": soan_tin(loai if loai in LOAI else "viec", "Khoản trả trước ERP chờ duyệt: PKT-2026-00000",
		["HĐ 8 của Công ty mẫu, 37.584.000 đ", "Gửi bởi Thu mua lúc 09:30"],
		get_url("/cong-no-phai-tra"), nguoi="Kế toán", han="Trong ngày")}


# v687 (anh Việt 23/11/2026): bản v678 bỏ mã tin "kt_ds_tep_loi" nhưng nhóm
# Kế toán trên site còn tích mã đó. kiem_bo_loc chặn lưu, nên CẢ trang Cài đặt
# không lưu được; token Zalo vừa làm mới cũng không ghi được, tin Zalo ngừng
# từ 22/11. Từ nay mỗi lần cập nhật app (after_migrate) máy tự gỡ các mã tin
# không còn trong danh mục khỏi ô Tin nhận của mọi nhóm. Chặn lúc lưu vẫn giữ
# cho mã gõ sai mới. Chỉ đụng ô tin_nhan, không đụng Loại tin, Chủ đề.
def go_ma_da_bo(tin_nhan, danh_muc=None):
	"""THUẦN: (chuỗi Tin nhận mới, [mã đã gỡ]). Giữ thứ tự và các mã còn trong
	danh mục; không có mã nào bị gỡ thì trả nguyên chuỗi cũ."""
	# Codex #779 P1: từ v817 ô Tin nhận lưu mã GOM (TIN_GOP), mã nguồn (TIN) vẫn hợp lệ.
	dm = (set(TIN) | set(TIN_GOP)) if danh_muc is None else set(danh_muc)
	ma = [x.strip() for x in str(tin_nhan or "").replace(";", ",").split(",") if x.strip()]
	bo = [x for x in ma if x not in dm]
	if not bo:
		return (tin_nhan, [])
	giu = []
	for x in ma:
		if x in dm and x not in giu:
			giu.append(x)
	return (", ".join(giu), bo)


def don_tin_da_bo(cha="Vagabond Settings"):
	"""after_migrate: gỡ mã tin đã bỏ khỏi danh mục ra khỏi ô Tin nhận của các
	nhóm Zalo. Ghi thẳng từng dòng con, không qua lưu cả trang Cài đặt (chính
	lần lưu đó đang bị mã cũ chặn). Chạy lại được: lần sau không còn gì để gỡ.
	`cha` để ca bench chỉ đụng dòng của chính ca."""
	ra = []
	try:
		if not frappe.db.has_column("Vagabond Kenh Zalo", "tin_nhan"):
			return ra
		# limit_page_length=0: get_all mặc định chỉ trả 20 dòng (loại 2, đọc thiếu).
		hang = frappe.get_all("Vagabond Kenh Zalo", filters={
			"parent": cha, "parenttype": "Vagabond Settings", "parentfield": "zalo_nhom"},
			fields=["name", "ten_nhom", "tin_nhan"], order_by="idx asc", limit_page_length=0)
		for r in hang:
			moi, bo = go_ma_da_bo(r.get("tin_nhan"))
			if not bo:
				continue
			frappe.db.set_value("Vagabond Kenh Zalo", r["name"], "tin_nhan", moi, update_modified=False)
			ra.append({"nhom": r.get("ten_nhom") or r["name"], "bo": bo})
		if ra:
			frappe.clear_cache(doctype="Vagabond Settings")
			frappe.logger().info("kenh_zalo.don_tin_da_bo: %s" % json.dumps(ra, ensure_ascii=False))
	except Exception:
		# Cập nhật app không được ngã vì bước dọn này.
		frappe.log_error(frappe.get_traceback(), "kenh_zalo: gỡ mã tin đã bỏ")
	return ra
