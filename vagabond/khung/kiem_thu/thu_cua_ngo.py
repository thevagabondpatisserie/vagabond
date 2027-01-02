"""Canh cua vao cua may chu: ham nao dang duoc goi tu ngoai.

Vi sao co tep nay
-----------------
Ngay 19/08/2026, khi them ham `dong_bo_so_hddt` vao `hoan_tien.py`, em chen
no vao ngay TRUOC dong `def ds(...)`. Ma phia tren `def ds` la dong
`@frappe.whitelist()`. Ket qua: cai decorator do bam vao ham moi, con `ds`
thi mat quyen goi.

Python khong bao gi ca. Kiem thu cung khong bao, vi khong ca nao goi `ds`.
Cong tam cong doan van tra ve 0. Chi den luc mo man Hoan tien tren app moi
ra loi "Ham vagabond.hoan_tien.ds chua duoc whitelist" - tuc la sales va ke
toan chiu tran.

Day la kieu loi khong the bat bang cach doc lai code cho ky hon, vi no vo
hinh: hai dong dung canh nhau, doi cho la hong, ma nhin thi van rat hop ly.
Nen phai chot bang mot danh sach viet ro ra.

Cach dung khi them ham moi
--------------------------
Them ham CO whitelist thi them ten vao danh sach duoi day. Ca kiem se do.
Neu ca kiem bao thua hoac thieu mot ten ma minh khong co y dinh doi, thi
gan nhu chac chan la mot decorator vua bam nham ham.
"""

import ast
import io
import os

from vagabond.khung.kiem_thu.nen import ca, dung, la

# Ba lan dirname tu tep nay ra dung thu muc goi `vagabond/`, tuc cho dat
# hoan_tien.py, mua_dich_vu.py va cac mo dun nghiep vu khac.
GOI = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Danh sach cua ngo tung mo dun. Chot ngay 19/08/2026.
CUA_NGO = {
	# v1154: khai cả mô đun hồ sơ thanh toán, gồm hai cửa chọn tài khoản chi.
	# `_buoc_ke_tiep_khi_gui` là hàm nội bộ, từng bị dính nhầm decorator.
	"ho_so_tt.py": [
		"hoa_don_cho_tra",
		"ds_ncc_chon",
		"ly_do_thieu_hd",
		"ds_ncc_con_no",
		"tao",
		"tao_hoan_ung",
		"tao_chi_cong_ty",
		"sepay_ocb",
		"ds_nguoi_ung",
		"ds_tk_cong_ty",
		"ds_tai_khoan",
		"danh_sach",
		"chi_tiet",
		"dinh_tep",
		"go_tep",
		"duyet",
		"kiem_sepay",
		"danh_dau_da_tra",
		"gui_email_ncc",
		"noi_dung_chuyen_khoan",
		"sua_tk_nhan",
		"doi_tk_nhan",
		"ds_tk_chi",
		"chon_tk_chi",
		"xuat_ho_so",
		"xem_to_app",
		"xuat_excel",
		"tim_giao_dich",
		"gan_giao_dich",
		"ds_loai_chung_tu",
		"ds_phieu_noi_bo",
		"xem_phieu_noi_bo",
		"dinh_tep_dong",
		"go_tep_dong",
		"xoa_dong",
		"soat_chung_tu",
		"tk_quy_tam_ung",
		"ds_tk_hoan_ung",
		"dinh_tep_hoa_don",
		"go_tep_hoa_don",
		"dem_tep_hoa_don",
		# B2b.1b: cửa đọc theo ô, mỗi cửa gác đúng một ô.
		"chi_tiet_duchi",
		"xuat_ho_so_duchi",
		"xem_to_app_duchi",
		"tai_tep_duchi",
		"danh_sach_apptt",
		"xuat_excel_apptt",
		"chi_tiet_apptt",
		"xuat_ho_so_apptt",
		"xem_to_app_apptt",
		"tai_tep_apptt",
		"phieu_tra_truoc_apptt",
		"tep_tra_truoc_apptt",
	],
	"ke_toan.py": ["ds_hoa_don_ban", "ds_hoa_don_mua", "tai_tep_hdmua"],
	"quyen_bo_phan.py": ["xem", "soan_de_xuat", "xem_truoc", "luu_bo_phan", "xem_nguoi", "luu_nguoi"],
	"nhan_su.py": ['xem_truoc_thu_moi', 'moi_nhan_su', 'ds_nhan_su_theo_vai', 'khoi_dong', 'o_duoc_vao'],
	# v1047: bảng ảnh món nhỏ, chỉ người đọc được Item.
	"anh_nho.py": ["ds"],
	"blog.py": ["ds_bien_tap", "luu_bai", "xoa_bai", "luu_chu_de", "xoa_chu_de"],
	# v684: phí giao theo địa chỉ của trang đặt bánh (chốt danh sách cửa ngõ của mô đun).
	"giao_hang.py": ["phi_giao"],
	# v930: trang theo dõi giao hàng cho khách (trang_thai cho khách vãng lai, có giới hạn lượt).
	# Xác nhận trước khi giao: tra_loi cho khách vãng lai (mã ngẫu nhiên, có giới hạn lượt), da_sap_xep kiểm vai Sales.
	"hoi_truoc_giao.py": ["da_sap_xep", "tra_loi"],
	"theo_doi_giao.py": ["bao_vi_tri", "bat_dau_giao", "lay_link", "trang_thai"],
	# v716 IndexNow cho Bing: hai nút ở Cài đặt Vagabond, máy chủ kiểm vai Quản trị hệ thống.
	"indexnow.py": ["gui_toan_bo", "tao_khoa_moi"],
	"bo_sao_ke_cap.py": ["ung_vien"],
	"bo_sao_ke_luong.py": ["bo"],
	# #367: don dat banh tu website. tao_don va cau_hinh_web mo cho khach
	# vang lai; cac ham con lai cua don_web la noi bo (hook, nhip, hang doi).
	"don_hang.py": ["tao_don", "xem_uu_dai"],
	"don_quay.py": ["danh_sach", "goi_xe", "gsm_bao_gia", "tai_xe_huy", "tao_don", "tu_choi", "xac_nhan", "xem_gia", "xong"],
	"don_web.py": ["cau_hinh_web"],
	# v586: trình biên tập theo thẻ (lưu từng mục, khách thấy ngay) và đăng ký tiệc.
	"noi_dung_web.py": ["cong_khai", "doc_bang", "tai_anh", "luu", "san_pham_bien_tap",
		"bang_moi", "luu_muc", "xoa_muc_web", "luu_thong_tin", "luu_lien_he", "luu_nhan",
		# v625: câu hỏi ứng tuyển (Marketing sửa, kiem_quyen như các hàm lưu khác).
		"luu_form_tuyen_dung",
		# v630: Marketing đổi ảnh thẻ một vị trí tuyển dụng (kiem_quyen Marketing).
		"doi_anh_tuyen_dung"],
	# v658 Vé sự kiện: ds_su_kien, khach_su_kien, vao_cua cho màn Khách sự kiện trên app (kiểm vai QUYEN_SK).
	"tiec_web.py": ["dang_ky", "ds_su_kien", "khach_su_kien", "vao_cua"],
	# v630 bánh sỉ: san_sang, gui_ma, xac_thuc, thoat, toi, dat, trang_thai_don,
	# qr_no, dang_ky mở cho khách vãng lai (trần lượt; mọi hàm sau đăng nhập đọc
	# khách từ số đã xác thực, không nhận mã khách từ trình duyệt). Các hàm màn
	# app kiểm vai ở máy chủ: QUYEN_SALES_SI (duyệt, giá), QUYEN_GIAO_SI (giao,
	# tiền về, huỷ), QUYEN_XEM_SI (danh sách, bếp không thấy tiền).
	# Codex #531 f4: qr_don mở lại QR một đơn trả trước của chính khách phiên.
	"banh_si.py": ["san_sang", "gui_ma", "xac_thuc", "thoat", "toi", "dat", "trang_thai_don", "qr_no", "qr_don", "dang_ky",
		"ds_dang_ky", "them_quan", "tim_khach", "duyet", "tu_choi", "ds_khach", "luu_khach", "luu_gpkd", "luu_nguoi_dat", "bang_gia", "tim_mon", "luu_gia",
		"bo_gia", "ds_don", "xem_don", "kiem_tien_ve", "ghi_so_phieu", "giao_hang", "huy_don",
		# v770: xep_lich (Sales chốt ngày giao, QUYEN_SALES_SI); dong_y_lich mở cho
		# khách (trần lượt, chỉ đơn của khách phiên, đúng ngày đang đề xuất).
		"xep_lich", "dong_y_lich",
		# v786: xep_ngay_lam (Bếp xếp ngày làm trên Kiểm bánh, QUYEN_XEM_SI).
		"xep_ngay_lam",
		# v899: ngung_ban, ban_lai (Sales ngừng hay bán lại một món cho quán, QUYEN_SALES_SI).
		"ngung_ban", "ban_lai"],
	# v630 bánh thiết kế riêng: dat, tai_anh_mau, trang_thai_don, nho_tu_van mở
	# cho khách vãng lai (có trần lượt, trang_thai_don cần khoá riêng của đơn);
	# sáu hàm màn Đơn đặt trước chặn vai QUYEN_TKR ở máy chủ, ghi_so_phieu
	# thêm cổng kế toán.
	"thiet_ke_rieng.py": ["tai_anh_mau", "dat", "trang_thai_don", "nho_tu_van", "ds_don", "xem",
		"thu_tien_mat", "kiem_tien_ve", "ghi_so_phieu", "giao_banh", "huy"],
	# v611: đặt bàn web. cau_hinh và gửi yêu cầu mở cho khách; năm hàm của màn
	# Thông tin đặt bàn chặn quyền ở máy chủ (QUYEN_DAT_BAN).
	"dat_ban.py": ["cau_hinh", "gui", "ds_dat_ban", "dem_cho_xac_nhan", "xac_nhan", "huy", "da_den"],
	# v657: số bản app trên máy chủ, trang app hỏi để biết mà tải lại (cần đăng nhập).
	"phien_ban_app.py": ["hien_tai", "ban_tin", "cac_ban"],
	# v622 phân hệ Tuyển dụng: vi_tri_cong_khai và ung_tuyen mở cho khách vãng lai
	# (form /ung-tuyen); tám hàm của màn Tuyển dụng chặn quyền QUYEN_TUYEN_DUNG.
	# v699: onboard nhân viên mới và Cài đặt nhân sự (nhân sự đợt 1a, #632).
	"onboard.py": ["xem", "luu", "duyet", "tra_lai", "gui", "pns_duyet", "pns_tra_lai", "cai_dat_xem", "cai_dat_luu"],
	# v701: hồ sơ nhân sự người mới tự hoàn thiện (nhân sự đợt 1b).
	"ho_so_nhan_su.py": ["cua_toi", "xem", "dong_y", "luu_phan", "luu_cong_viec", "tai_tep", "xoa_tep", "mo_lai_tep", "xem_tep", "gui", "duyet", "tra_lai",
		"ngan_hang_chon", "gui_lai_thu_moi"],
	# v702: đánh giá thử việc, báo Phòng Nhân sự ký hợp đồng và ô Nhân viên (nhân sự đợt 1c).
	"thu_viec.py": ["mo", "xem", "luu", "duyet", "tra_lai", "gui", "pns_xong", "pns_tra_lai", "nhan_vien", "ghi_nhan_tv", "chay_thu_ct", "ghi_ct"],
	"chuyen_ho_so.py": ["chay_thu", "chuyen_that", "moi_tai_khoan", "chay_thu_tv", "nhap_tv", "chay_thu_duyet", "duyet_ipos",
		"loai_phep", "chay_thu_phep", "nhap_phep"],
	"anh_dai_dien.py": ["doi_anh", "anh_toi"],
	"chu_ky_nguoi.py": ["cua_toi", "tach_anh", "luu"],
	"moi_nhan_vien.py": ["danh_sach", "moi", "gui_lai", "chep_zalo", "huy"],
	# v891 nhân viên đăng nhập bằng số điện thoại + mã Zalo (allow_guest, rate_limit, chặn tài
	# khoản quản trị và tài khoản tắt; mã đối bằng dang_nhap.kiem_ma).
	"dang_nhap_nv.py": ["gui_ma", "dang_nhap"],
	# v802 màn Việc được nhắc: mở tập việc trong tin Zalo Việc cần làm, chỉ đọc, lọc quyền ở máy chủ.
	"nhac_viec.py": ["tap"],
	"cong_viec.py": ["danh_dau", "danh_sach", "chi_tiet", "xem_tep", "cham_diem", "diem_hoan_thanh", "xuat_diem", "dua_vao_danh_gia",
		"cai_dat_xem", "cai_dat_luu"],
	"bo_phan_ns.py": ["ds", "luu"],
	"ban_dong_hanh.py": ["chon"],
	"dau_tich_phuoc.py": ["gui", "hu_dau", "da_moi"],
	# v896 Pâtisserie University: đề hôm nay, trả lời, tổng quan (chỉ đọc hoặc ghi của chính mình).
	"dao_tao.py": ["luot_hom_nay", "tra_loi", "tong_quan"],
	"dao_tao_soan.py": ["danh_sach", "luu", "doi_trang_thai", "nhap_nhieu"],
	"lich_tu_chay.py": ["nguoi_cho", "xep_vao"],
	"de_xuat_lich.py": ["bao_ban", "de_xuat"],
	"tang_ca.py": ["gui", "khong"],
	"nghi_tuan_ns.py": ["luu"],
	"cham_hoi.py": ["bu_gio"],
	"tu_lo_lich.py": ["nhan_ca", "nhuong_ca", "thoi_nhuong", "nhan_nhuong"],
	"cham_cong.py": ["cai_dat_xem", "cai_dat_luu", "ap_goi_y_diem", "cua_toi", "dong_y", "dong_y_them", "cham", "xem_anh", "anh_dang_ky", "lich_toi", "dong_nghiep",
		"ds_nguoi", "xep_lich_xem", "xep_them", "xep_bo", "xep_doi", "chep_tuan_truoc", "gui_lich", "bang_cong", "sua_gio", "chi_tiet_ca", "khoa_ky", "xuat", "dang_ky_xem", "dang_ky_gui", "xep_nhan", "xep_nhan_het",
		"luu_mau_lich", "xoa_mau_lich", "xep_theo_mau"],
	# v712: tình trạng nhóm cài đặt, báo cáo nhân sự tổng quan, một cửa xuất Excel của Nhân sự.
	"bao_cao_ns.py": ["cai_dat_tong_quan", "bao_cao_tong_quan", "xuat_excel"],
	"yeu_cau_ns.py": ["gui", "ds_duyet", "xu_ly"],
	# v794: tệp tính lương, khoá kỳ tự động; phiếu biến động nhân sự.
	"lich_su_ns.py": ["tu_sua", "doi_tai_khoan", "xu_ly_tai_khoan"],
	# v977 đối chiếu công nợ: màn Thu mua và trang supplier (khách không đăng nhập, theo mã link).
	"doi_chieu_ncc.py": ["danh_sach", "chi_tiet", "gui", "chep_link", "gui_loat", "doi_link", "tai_tep", "tai_bien_ban"],
	"xac_minh_ncc.py": ["de_nghi", "duyet", "ds_cho"],
	"cong_ncc.py": ["du_lieu", "gui_ma", "xac_nhan", "khong_phai_toi", "bao_lech", "nop_tep", "tai_bien_ban", "gui_ma_vao", "vao", "dang_xuat"],
	"cong_ncc_muc.py": ["tong", "don", "tra_loi", "tai_don", "thanh_toan", "luu_lich"],
	"ncc_tra_loi.py": ["xu"],
	"trang_doi_tac_ns.py": ["gui_ma", "xac_thuc", "thoat", "du_lieu", "chi_tiet", "tai_excel", "quan_ly", "cap", "bat_tat", "hien_nguoi"],
	"luong_ky.py": ["tinh_trang", "gui_lai", "tai_tep"],
	"bien_dong_ns.py": ["ds", "nguoi_chon", "cu_cua", "tao", "xu_ly"],
	"phieu_phat_ns.py": ["cai_dat_xem", "cai_dat_luu", "chon", "goi_y", "tao", "xu_ly", "phan_hoi"],
	"tuyen_dung.py": ["vi_tri_cong_khai", "ung_tuyen", "tong_quan", "dem_cho_goi", "luu_vi_tri", "bat_tat_vi_tri",
		"them_ho_so", "cap_nhat", "loai", "cham", "ghi_cong_thu", "ghi_lien_he",
		# v625: tai_cv mở cho khách vãng lai (tải CV trước khi gửi, có trần lượt);
		# năm hàm AI và tệp CV chặn quyền QUYEN_TUYEN_DUNG ở máy chủ (_uv_xem).
		"tai_cv", "xem_cv", "anh_ung_vien", "ho_so_ai", "cham_lai", "tai_cv_app",
		# v630: tải ảnh thẻ web ở màn sửa vị trí, chặn quyền QUYEN_TUYEN_DUNG.
		"tai_anh_web"],
	# v617 Zalo OA: nhan_su_kien là điểm nhận sự kiện của Zalo (allow_guest, tự xác
	# thực bằng chữ ký X-ZEvent-Signature); hai hàm gửi chặn vai CRM_LAP ở máy chủ.
	"zalo_oa.py": ["nhan_su_kien", "gui_thu_oa", "gui_chien_dich_oa"],
	# v621 Tin Zalo tự động: năm cửa của màn, chặn vai CRM ở máy chủ. Nhịp
	# chay_tu_dong và các hàm quét, gửi KHÔNG được mở ra ngoài.
	# v662 (anh Việt 15/11): bài đăng mạng xã hội, Marketing soạn, duyệt, đăng tay.
	# v668 Gợi ý mua thêm: hai cửa cho trang khách, các cửa màn Món đi kèm.
	"goi_y_mua.py": ["bao_cao_goi_y", "cap_quay", "danh_muc", "dat_muc_giu", "doi_nhieu", "duoi_muc_giu", "goi_y_dat_truoc", "luu_cai_dat", "luu_cap", "man_hinh"],
	# v949 Brief thiết kế: quyền theo brief_thiet_ke.quyen ở máy chủ (người soạn, người duyệt, đúng người được giao).
	"brief_thiet_ke.py": ["bo_goc", "cai_dat", "chi_tiet", "danh_dau", "danh_sach", "duyet", "gop_y", "huy", "nhan", "nop", "nop_goc", "sua", "tai_video", "tao", "tao_bai", "tra_lai", "xoa_gop_y"],
	# v1200 Đặt in: quyền theo dat_in.quyen ở máy chủ (người làm, người giao, Thu mua, giám đốc).
	"dat_in.py": ["bo_gia", "chua_dong_y", "da_dat", "doc_gia", "doi_gia", "duyet_gia", "gan_ma", "gui_nha_in", "in_lai", "ket_qua_doc", "khong_in", "soan_don", "sua_mau", "tat_link", "tep_soan_don", "them_gia"],
	# Link gửi nhà in: khách vãng lai, mã 12 ký tự ngẫu nhiên, chỉ tên miền supplier, 20 lượt một giờ.
	"trang_nha_in.py": ["gui_gia"],
	# v954 Kế hoạch marketing: quyền theo ke_hoach_marketing.quyen ở máy chủ (người lập, đúng người được giao việc, giám đốc).
	"ke_hoach_marketing.py": ["banh_con", "cai_dat", "chi_tiet", "danh_dau", "danh_sach", "duyet", "ghi_chi", "huy", "lich", "lich_ky", "luu_viec", "soan_bai_banh", "sua", "tao", "tao_bai", "tra_lai", "xoa_chi", "xoa_viec"],
	# v958 Giảm giá Food App: xem như Lãi và quảng cáo Food App, lập Marketing, duyệt giám đốc.
	"giam_gia_app.py": ["chi_tiet", "da_cai", "danh_sach", "de_xuat", "dung_som", "duyet", "gui", "huy", "tra_lai"],
	# v956 Tìm khách sỉ: Marketing, Sales, quản lý, giám đốc (tim_khach_si._kiem).
	"tim_khach_si.py": ["cai_dat", "chi_tiet", "danh_sach", "lien_he", "sua", "tao"],
	"chu_len_hinh.py": ["goi_y"],
	"kich_ban_video.py": ["goi_y", "ghi_quay", "gui_goc"],
	"y_tuong_marketing.py": ["bo", "danh_sach", "luu", "viet_bai"],
	"bai_dang.py": ["cai_dat", "da_dang", "doi_moc", "dong_bo_goc", "duyet", "gio_trong", "gui_duyet", "huy", "lich", "luu", "nhap_tep", "soan_ai",
		"tao", "them_anh", "thu_lai", "tra_ve", "xem", "xoa_anh",
		# v666 Sổ chủ đề, gắn sao, gửi giám đốc duyệt.
		# v957 AI gợi ý tiêu đề, chủ đề (chỉ trả lựa chọn, không ghi).
		"goi_y_ai",
		# v957 Điền giúp cả bài: chỉ điền ô còn trống của bài đang soạn, không duyệt, không đăng.
		"dien_giup",
		"gui_giam_doc", "gd_dong_y", "gd_tra_lai", "gan_sao", "chu_de_ds", "chu_de_luu",
		# v774 AI sửa theo góp ý, câu mở bài, giọng văn AI Marketing tự sửa.
		"viet_lai_ai", "dung_mo_bai", "giong_ai", "luu_giong_ai"],
	# v1311 Kho story: ghi món, hạn dùng; tạo bản nháp mới từ story đã đăng (vẫn phải duyệt).
	"kho_story.py": ["dung_lai", "ghi"],
	# v672 Google Posts: nút Kết nối Google và đường Google trả về (cả hai chỉ
	# quản trị hệ thống, đường trả về đòi mã trạng thái gắn với người bấm).
	"mxh.py": ["gg_bat_dau", "gg_ket_noi_xong"],
	"zalo_kich_ban.py": ["ds_kich_ban", "luu_kich_ban", "kiem_mau_zalo", "ds_tin", "gui_thu"],
	# v964 màn Mẫu tin Zalo: xem mở cho CRM_XEM, gửi thử và soạn mẫu chỉ CRM_LAP.
	"mau_zalo.py": ["doc_ban", "ds", "xem", "gui_thu", "mo_ban", "luu_ban", "xoa_ban", "hoi_lai", "gui_duyet"],
	# v621: trang thành viên. Mọi hàm mở cho khách vãng lai, tự xác thực bằng
	# cookie phiên OTP; luu_ho_so, doi_anh, nhan_qua chỉ sửa hồ sơ của số đã xác thực.
	"ho_chieu.py": ["chon_qua"],
	"qua_qr.py": ["xem", "nhan", "chon", "qua_cho_quay", "so_lieu"],
	"thanh_vien.py": ["san_sang", "gui_ma", "xac_thuc", "thoat", "toi", "don_them", "the_le", "luu_ho_so", "doi_anh", "nhan_qua", "cap_vi_tv", "goi_y_sinh_nhat", "them_ngay_nhac", "bo_ngay_nhac"],
	# v614 phân hệ Khách hàng (CRM), 58-crm.js.
	"quyen_hieu_luc.py": ["xem_truoc", "ap_dung", "quay_lai", "tat", "trang_thai", "lich_su"],
	"crm.py": ["dong_y_cua", "ghi_dong_y", "dat_khong_quang_cao", "so_dong_y", "ho_so_crm", "ghi_lien_he", "nhom_khach", "ds_khach_loc", "luu_bo_loc", "an_bo_loc", "ds_chien_dich", "doc_chien_dich", "luu_chien_dich", "duyet_kich_ban", "chot_chien_dich", "ket_thuc_chien_dich", "ds_sales", "ds_ctkm_ma", "tong_quan", "ds_goi_cua_toi", "ghi_ket_qua", "hieu_qua_chien_dich", "bo_loc_cho_chien_dich", "ds_chien_dich_hieu_qua", "ho_so_goi", "ho_so_nhom", "ho_so_dong_y", "ho_so_tin"],
	# #296: chốt cả danh sách để cửa Lưu đơn không mất whitelist.
	"ban_hang.py": [
		"otp_hien_tai", "pos_anh_quay_luu", "cau_hinh_ban_hang", "dong_bo_doanh_so",
		"bang_doanh_so", "chot_doanh_so", "ds_don_trung", "go_don_trung",
		"ra_trung_toan_bo", "luu_thanh_toan", "luu_khach_no", "chot_mot_don",
		"luu_xhd", "doi_ngay_hoa_don", "don_treo", "dem_don_treo", "keo_va_ghi_so",
		"cai_dat_cuoi_ngay", "kiem_ky_hieu_hddt", "luu_cai_dat_cuoi_ngay", "chay_cuoi_ngay_ngay_bay_gio", "bu_email_xhd",
		"tao_don_tay", "pos_bill_them", "ai_lam_gi", "xuat_hoa_don_dien_tu",
		"xuat_hddt_con_thieu", "pos_kiem_sepay", "pos_do_tien", "pos_gan_tien", "pos_tien_bill", "pos_chuyen_tien",
		"pos_ds_bill", "pos_chot", "pos_xoa", "pos_sua_don", "soi_nham",
		"pos_luu_don", "pos_ghi_so", "pos_ds_tuy_chon", "pos_ds_khuyen_mai",
		"pos_chot_ca", "pos_link_xhd", "xhd_khach_xem", "xhd_khach_luu",
		"xhd_khach_tra_mst", "ghi_hoa_don_thay_the", "go_hoa_don_thay_the", "bien_ban_thay_the",
		"dinh_bien_ban_thay_the", "go_bien_ban_thay_the", "tai_bien_ban_thay_the", "tim_don",
	],
	# v1401 đơn sót hoá đơn: danh_sach đọc như màn Đơn còn treo, danh_dau chỉ Kế toán.
	"soat_tu_don.py": ["danh_dau", "danh_sach"],
	"can_tru_san.py": ["diem_ban", "doi_chieu", "thu_lai"],
	# v673 cấn trừ hoá đơn phí đối tác theo đối soát (chị Dung 18/11/2026).
	"can_tru_phi.py": ["de_xuat", "lap", "xac_nhan"],
	# v565: ghim nghiep vu hay dung tren trang chu, cat theo tung nguoi.
	# `chuan` va `doc_chuoi` la phep thuan, KHONG mo ra ngoai.
	"ghim.py": ["lay", "luu"],
	# v570: trang Cài đặt lõi và API trên app. Phép thuần (bo_cuc, gia_tri,
	# ep_kieu, kiem_thay_doi, kiem_dong_bang) KHÔNG mở ra ngoài.
	"doi_soat_vendor.py": ["bill_doi_tac", "bo_chon_tien_ve", "chi_tiet", "chon_tien_ve", "cua_hoa_don", "doc_hop_thu_ngay", "doc_lai_tep", "doc_lai_thu", "doi_chieu_lai", "ds", "ds_thu", "dung_ban_sua", "duyet_nguon", "hop_thu", "nhan", "quet_email", "suc_khoe", "tai_len", "tai_thu_goc", "tai_thu_nguon", "tai_tep_nguon", "thu_ket_noi", "tu_choi_nguon", "ung_vien_tien_ve", "xac_nhan_noi", "xac_nhan_nguon", "xem_truoc"],
	# v866: chứng từ chi thẻ tín dụng không thuộc Meta (kế toán chọn tài khoản).
	"chi_the_khac.py": ["ghi_so_chi_the", "lap_chi_the", "quyet_trung_the", "soan_chi_the", "tim_tk_chi"],
	"cai_dat_loi.py": ["lay", "luu", "tim_lien_ket"],
	# v550: trừ kho từng món và trừ bù. tru_bu, tru_bu_kho, xuat_ds là nội bộ
	# (hook, việc nền, adapter Excel), không mở ra ngoài.
	"may_ghi_sx.py": ["xem_truoc"],
	"tru_kho_bu.py": ["ds_chua_tru_kho", "tt_hoa_don", "dem_chua_tru_kho", "tru_bu_hd", "tru_bu_diem"],
	# v528: `nho_mau` nhớ mẫu sao kê khoản trả tiện ích cho NCC. `chon`,
	# `goi_y_khong_ma`, `de_nghi_nho_mau` là hàm nội bộ, không mở ra ngoài.
	"doi_chieu_app.py": ["danh_sach", "bo", "gan", "nho_mau"],
	"minvoice_an_toan.py": ["kiem_goi", "mo_lai", "phan_loai_phan_hoi"],
	# Them 10/09/2026 (#266): xu to da ghi so cua mot ngay chua co HDDT, giu
	# dung ngay ban khi cua m-invoice con mo, khong thi keo sang hom nay.
	# `chay_nen`, `xuat_ngay_cu_truoc`, `phat_hanh`, `ky` la ham noi bo cua
	# hang doi va chuoi cuoi ngay, khong mo ra ngoai.
	"hddt_cho_xuat.py": ["xu_ly_ngay_cu"],
	# v527: noi tay to lap thang tren m-invoice vao don, tu bang phu BC17.
	"doi_soat_hddt_ra.py": ["ung_vien_don", "noi_to_vao_don", "go_to_khoi_don"],
	"ma_ke_toan.py": ["nap_danh_muc_fast"],
	# Them 12/09/2026 (#284): don ba bang nhat ky. `don_dep_hang_ngay` KHONG
	# mo ra ngoai, no la nhip dem cua scheduler. Hai cua duoi day deu tu kiem
	# System Manager o dong dau.
	"don_dep_db.py": ["do_dung_luong", "don_dep_ngay_bay_gio"],
	# Them 23/08/2026 cung lan dua Web Page va Mau in ra git. `soi_lech` chi
	# DOC va so sanh, khong ghi gi, nen mo ra ngoai duoc. `dong_bo` thi KHONG:
	# no ghi de mau in tren site, chi duoc chay trong after_migrate.
	"cong_cu_tang_cu.py": ["xem", "thay"],
	"mau_in/__init__.py": ["soi_lech"],
	# Them 26/08/2026 cung lan dua phan he Cau hinh mau in an ra man Cai dat.
	# Ba ham deu la cua man hinh. `het`, `theo_diem` va nhom ham thuan
	# `chuan_*` la ham noi bo, khong duoc mo ra ngoai.
	"mau_in_quay.py": ["danh_sach", "luu", "tra_mac_dinh"],
	# v631: diem ban tu nhan theo tai khoan, bang gia rieng theo diem.
	"diem_don.py": ["gui_ma", "xac_thuc", "dung", "bo"],
	"diem_ban.py": ["danh_sach", "luu", "bang_gia_diem", "luu_gia", "xuat_excel_gia", "nap_excel_gia"],
	# v890 giá sỉ ba tầng: mọi hàm kiểm vai ở máy chủ (xem: giám đốc, Sales, Kế toán; sửa
	# bảng: giám đốc; gán bảng, gửi giá hợp đồng: Sales; duyệt, trả lại: Kế toán).
	"gia_si.py": ["ds_bang", "xem_bang", "luu_bang", "tao_bang", "doi_bang", "xuat_excel_bang", "nap_excel_bang",
		"gan_bac", "gui_gia_hd", "duyet_hd", "tra_lai_hd", "ds_hd", "danh_gia_cho", "tai_tep_hd"],
	# v633: thanh toán thẻ OnePay. `tao_gd` là cửa của trang khách /tra-the
	# (allow_guest, đòi khoá riêng của phiếu); `ipn` là điểm OnePay gọi về
	# (allow_guest, tự kiểm chữ ký HMAC). Còn lại là hàm nội bộ.
	"onepay.py": ["tao_gd", "ipn"],
	# v637: màn quầy, Thu phần còn lại cách Thẻ OnePay (quyền kiểm trong hàm).
	"onepay_dat.py": ["con_lai", "ma_the"],
	# v638: biên nhận đặt bánh hỏi lại trạng thái thanh toán (allow_guest, đòi
	# token biên nhận, rate_limit). Mọi hàm khác của tệp là nội bộ.
	"thanh_toan_web.py": ["trang_thai"],
	# v801: màn quầy Thu tiền đơn web (quyền bán hàng kiểm trong hàm, gỡ chỉ quản lý).
	"thu_ho_quay.py": ["danh_sach", "thu", "huy"],
	"thu_no_quay.py": ["xem_truoc", "bat_dau", "kiem_lan_thu", "thu", "bo_cho"],
	# Them 27/08/2026: cong tac tam ngung ban mot ma tren web dat banh. Chi
	# `dat` duoc mo ra ngoai; `bang` va `dang_tat` la ham noi bo, hai man kiem
	# banh goi qua cua rieng cua chung.
	"tat_ban_web.py": ["dat"],
	"nvl_thay_the.py": ["tinh_lai"],
	# Them 10/09/2026 cung lan bo sung hoa don den sau cho ho so APP (#247).
	# Ba cua deu la cua man hinh: nen ban the hien vua tai len, tim hoa don
	# cung NCC de noi, va noi hoa don vao mot khoan chi.
	# `nen_pdf`, `loi_giu_lien_ket` va `kiem_bo_sung` CO Y khong nam trong danh
	# sach: do la phep noi bo, Document goi qua validate chu khong mo ra ngoai.
	# v526: khoan_cho_hoa_don cho nút nối hoá đơn đến sau trên màn Hoá đơn mua.
	"ho_so_bo_sung.py": ["nen_tep", "danh_sach_hoa_don", "noi_hoa_don", "khoan_cho_hoa_don", "danh_dau_cho_hoa_don",
		"ung_vien_hoa_don", "noi_nhieu", "go_noi"],
	# v526: màn hạch toán trước khi ghi sổ thẳng (chị Dung 24/09/2026).
	"hach_toan_thang.py": ["xem"],
	# Them 01/09/2026 cung lan mo phan he Nhan su, man Duyet KPI va hoa hong.
	# Muoi hai cua ngo deu la cua man hinh: dung phieu, cham diem, duyet, tra
	# lai, gop y, day sang de nghi chi, xem danh sach, xem chi tiet, xem phieu
	# cua chinh minh, doc va luu bang chi tieu, tra danh sach nguoi dung.
	#
	# `tinh_lai` va `so_lieu_tu_dong` CO Y khong nam trong danh sach. Hai ham
	# do tinh ra tien hoa hong; mo ra ngoai la cho trinh duyet tu quyet so
	# tien. Man hinh chi duoc XEM so may chu da tinh, khong duoc tu tinh.
	"kpi.py": [
		"bo_app", "cai_dat", "cham", "chi_tiet", "cua_toi", "cong_luong", "danh_sach",
		"dung_phieu", "duyet", "luu_cai_dat", "luu_may", "nguoi_dung", "thu_may", "tra_lai",
		# Them 02/09/2026: nhan vien tu lap phieu duyet KPI va hoa hong cho
		# nhung ky may chua co so lieu.
		"tu_khai",
		"y_kien",
	],
	# Them 01/09/2026: cong tai tep dung chung cho moi man. Ba cua ngo:
	# `nap_tam` nhan mot tep luc chung tu chua co ma, `go_ra` go tep con treo,
	# `cai_dat` chi doc luat de man hinh va may chu khong noi khac nhau.
	#
	# `gan_vao` va `don_rac` CO Y khong nam trong danh sach. `gan_vao` buoc tep
	# vao chung tu - mo ra ngoai la cho bat ky ai buoc tep bat ky vao chung tu
	# bat ky. `don_rac` xoa tep that - mo ra ngoai la cho goi mot nhip xoa tu
	# trinh duyet.
	"tep_dinh_kem.py": ["cai_dat", "go_ra", "nap_tam"],
	# Them 02/09/2026: o Nguoi ban tren hoa don. Mot cua ngo duy nhat la `gan`
	# - quan ly gan tay nguoi ban cho nhung to hoa don may dong bo ve khong co
	# ai dang dang nhap. `truoc_khi_luu` la HOOK, chay tren duong luu cua moi
	# to hoa don, tuyet doi khong duoc mo ra ngoai. `ai_ban` va `_dang_chay_nen`
	# la ham thuan va ham noi bo.
	"nguoi_ban.py": ["gan"],
	# v638 mã giới thiệu: `kiem` mở cho khách vãng lai (POST, giới hạn lượt,
	# chỉ trả tên gọi). Còn lại cho nhân viên và quản lý. `gan_cho_hoa_don`,
	# `gan_cho_don_web`, `tinh_cho_hoa_don` và các hook CO Y không mở ra ngoài:
	# mở là cho bất kỳ ai tự gắn mình vào đơn của người khác.
	"gioi_thieu.py": ["cua_toi", "doi_nguoi", "dua_vao_kpi", "kiem", "nhan_vien", "toan_tiem"],
	# Them 02/09/2026: dong bo ten mon luu san trong cong thuc. Mot cua ngo
	# duy nhat la `soat`, va no CHI DOC - liet ke cho anh Viet xem cho nao
	# lech roi quyet.
	#
	# `dong_bo` va `dung` CO Y khong nam trong danh sach. Hai ham do GHI vao
	# dong cong thuc; mo ra ngoai la cho trinh duyet goi mot nhip ghi hang
	# loat len cong thuc cua ca tiem.
	"dong_bo_ten_bom.py": ["soat"],
	# Them 02/09/2026: bang kiem kho theo diem ban, dung cho quay TCV va NVHTN.
	# Tam cua ngo deu la cua man hinh: danh sach tab, doc bang, sua mot o, them
	# dong, xoa dong, tim ma, chot ngay, va `con_lai` cho man tinh tien doc so
	# con lai cua tung mon.
	#
	# `da_ban` CO Y khong nam trong danh sach. No dem tu hoa don ban ra; mo ra
	# ngoai la cho trinh duyet hoi thang so ban hang cua mot quay theo ngay ma
	# khong qua lop quyen nao. Man hinh doc so do qua `bang`.
	# `mo_lai` them 03/09/2026: quay TCV bam Chot ngay giua ngay, bang khoa
	# cung, khong con duong nao mo lai. Xem `vagabond/kiem_kho.py`.
	# `con_tren_quay_web` them 03/09/2026: cua cho KHACH VANG LAI (allow_guest)
	# nuoi tab In store cua trang dat banh. Chi doc, chi tra ten-anh-gia-so con.
	# v1200 Kiểm bánh cuối ngày: đọc danh sách đếm (không kèm số máy của món chưa đếm), ghi số đếm,
	# ghi lý do lệch, trả lời đợt Nhận bánh cùng chuyến hay không, xem chỗ lệch, đọc ảnh phiếu.
	"dem_khay_banh.py": ["doc"],
	"kiem_cuoi_ngay.py": ["phieu_dem", "luu_dem", "bo_giu", "luu_ly_do", "tra_loi_chuyen", "cho_lech", "doc_phieu"],
	# v1249 máy đọc giấy bếp: đọc ảnh (không ghi), ghi món người xem đã tích.
	"giay_bep_so_banh.py": ["doc", "ghi"],
	# v1262 Bảng thông báo: đọc tờ của người xem, ghim và gỡ trong phạm vi mình; giấy bếp phải nộp; thưởng chỉ giám đốc, chỉ ra phiếu nháp.
	"bang_tin.py": ["lay", "khung_ghim", "ghim", "xem", "tra", "theo_doi", "nhac", "dap", "viet_gon", "go"],
	"mon_moi_buoc.py": ["dua_web", "luu_an_toan", "soan_bai"],
	"mon_moi.py": ["bao_ca_cong_ty", "the", "can_hoc", "hoi", "tra_loi", "lam", "nguoi_giao", "giao", "doi_ngay"],
	"can_ba_lan.py": ["tien_do", "ghi_tay", "can_lai"],
	"giay_nop.py": ["danh_dau", "thuong", "luu_thuong", "soan_phieu"],
	"thu_mon.py": ["ds_mon", "cac_lan", "mot_lan", "cho_xem", "anh", "xac_dong", "tim_ma", "ds_kho", "chon_kho", "soan_lai", "xep_to", "bo_to", "doc_lai", "in_to", "in_me_lon"],
	"giay_bep_zalo.py": ["khung", "luu_nhom", "cho", "anh"],
	"giay_huy.py": ["cho", "mo", "anh", "bo"],
	"kiem_kho.py": [
		"bang", "chot", "con_lai", "diem_ds", "them_dong", "tim_mon",
		"luu_o", "xoa_dong", "mo_lai", "con_tren_quay_web",
		# v638: công tắc Bán trên web của mục Đồ uống (quyền sửa bảng).
		"ban_web_do_uong",
	],
	# v638 gọi món tại bàn qua QR. Ba cửa khách (allow_guest, rate_limit):
	# `mo_ban` kiểm link, `goi` gọi món, `trang_thai` hỏi đơn bằng khoá khách.
	# Ba cửa quầy (_kiem_quyen_ban): `dem_cho`, `nhan`, `tu_choi`. Hai cửa màn In
	# QR tại bàn (quản lý cửa hàng, Giám đốc): `diem_in_qr`, `to_qr`. Hàm còn
	# lại (`quet_het_han` lịch, `con_cho_nhan` hỏi lại tin Zalo) là nội bộ.
	"phieu_mon.py": ["lay", "khong_ra", "tinh_trang"],
	"goi_mon_ban.py": ["mo_ban", "goi", "trang_thai", "goi_nhan_vien", "xong_tro_giup", "dem_cho", "nhan", "tu_choi", "diem_in_qr", "to_qr", "luu_so_do_ban"],
	# v643: ưu đãi khách tự chọn tại bàn. Ba cửa khách (allow_guest, rate_limit,
	# kiểm link bàn + phiên Thành viên): `ds`, `chon`, `bo`. Một cửa quầy
	# (_kiem_quyen_ban): `bo_quay`. truoc_chot, sau_chot, tinh_lai là nội bộ.
	"uu_dai_ban.py": ["ds", "chon", "bo", "bo_quay", "ds_quay", "ap_quay"],
	"tich_diem_ban.py": ["gan", "gan_quay", "dung_diem", "bo_diem"],
	# v678: khách chuyển khoản ngay tại bàn. Hai cửa khách (allow_guest, rate_limit,
	# đòi link bàn ký). tu_chot_ck không mở cửa nào: chỉ webhook SePay và ck_ban gọi.
	"ck_ban.py": ["thong_tin", "trang_thai"],
	# v644: bánh trên web (nút Đưa lên web ở app, thẻ Bánh của trình biên tập).
	# Quảng cáo cho màn hình khách ở quầy (_kiem_quyen_ban), chỉ đọc.
	"man_khach.py": ["quang_cao"],
	"banh_web.py": ["dua_len_web", "ds_bien_tap", "them_anh", "luu"],
	# v640: Biên tập menu theo điểm bán (chỉ quản lý cửa hàng).
	"bien_tap_menu.py": ["mo", "luu_nhap", "xuat_ban", "bo_nhap", "khoi_phuc"],
	# Them 28/08/2026 cung lan dat hang rao tai khoan kho. Chi `soat_kho` la
	# cua man hinh; `chan_nhap_vao_thanh_pham` la HOOK, chay tren duong ghi
	# so cua Frappe chu khong ai goi tu ngoai, nen KHONG mo ra ngoai. Ba ham
	# thuan `so_hieu`, `la_tk_thanh_pham`, `soi_dong` cung vay.
	"gac_tk_kho.py": ["soat_kho"],
	# Them 28/08/2026: uy nhiem chi cho ho so thanh toan tren app. Bon cua
	# ngo, ba cai dau la nut tren man ho so, cai cuoi chi doc de xem may
	# dang dinh chi tien ra tu tai khoan nao. Cac ham con lai (`chep_unc`,
	# `tk_tien_chi`, `dem_unc`, `ds_unc_tho`) la ham noi bo, ho_so_tt goi
	# thang chu khong di qua mang.
	"tra_tien_app.py": ["dinh_unc", "ds_unc", "go_unc", "soat_tk_chi"],
	# Them 10/09/2026 cung lan tra APP tung dot va can coc NCC (#247). Bon cua
	# ngo deu la cua man tao APP: xem danh sach coc con tien, can coc vao hoa
	# don, tim dong sao ke cua khoan coc, va noi sao ke vao phieu coc.
	#
	# `_phieu`, `_doi_chieu` va `_kiem_snapshot_pe` CO Y khong nam trong danh
	# sach: do la phep noi bo doc va khoa chung tu. `chan_sua_lich_su` la HOOK
	# tren duong luu cua MOI Payment Entry, mo ra ngoai la cho trinh duyet goi
	# thang vao duong chan.
	"coc_app.py": ["can_coc", "danh_sach", "go_duoc", "go_hoa_don_da_noi", "noi_sao_ke_coc", "sao_ke_coc", "tra_truoc_xem"],
	# `phan_bo_app.py` KHONG co ham nao mo ra ngoai: toan bo la phep thuan va
	# phep kiem, ho_so_tt va doctype goi thang. Chot danh sach rong de mot
	# decorator bam nham vao day se bi ca kiem bat ngay.
	"phan_bo_app.py": [],
	# Them 28/08/2026: thu tien va xuat hoa don cho hop dong da ky, va
	# bang doi ruot hop mua vu. Ba nhom cua ngo:
	#   thu_hop_dong  - lap phieu, xem, xuat PDF, gui khach
	#   hop_dong_hoa_don - doc dong hang tu bao gia, roi ghi so
	# `mua_vu.py` khong nam trong bang nay (tep lon, nhieu phien lam song
	# song), nen hai cua ngo doi ruot cua no khong ghi o day.
	"thu_hop_dong.py": [
		"muc_goi_y", "tao_phieu", "ds_phieu", "xem_phieu", "huy_phieu",
		"kiem_sepay", "ghi_da_thu", "xem_truoc", "xuat_pdf", "gui_email",
	],
	"hop_dong_hoa_don.py": ["dong_tu_hop_dong", "ghi_so"],
	# Them 26/08/2026 cung lan vá phép so đơn vị giữa hoá đơn mua và phiếu
	# nhập. `_noi`, `_goi_y`, `_vuot_lech_gia_duoc` deu la ham noi bo, chi
	# bon ham man hinh goi truc tiep moi duoc mo ra ngoai.
	# Them 26/08/2026: dung lai hoa don mua theo ban hoa don dien tu goc.
	# `dong_bo_luc_luu` va `tk_theo_mon` la HOOK, chay tren duong luu cua moi
	# hoa don mua, tuyet doi khong duoc mo ra ngoai. Hai ham hang loat va sua
	# to da ghi so chi cho ke toan truong, kiem quyen ben trong.
	"dung_lai_hddt.py": [
		"dung_lai", "dung_lai_tat_ca",
		# dung_lai_lech_don_vi va soat_do_tam them 27/08/2026: nhom to lech
		# DON VI ma tien van dung khong nam trong danh sach cua `soat`, nen
		# `dung_lai_tat_ca` khong bao gio cham toi. Phai co duong rieng.
		"dung_lai_lech_don_vi", "soat", "soat_do_tam", "soat_don_vi",
		"sua_to_da_ghi_so",
	],
	# Bang ra thu gui nha cung cap, them 28/08/2026 cung lan dat hang rao.
	"gac_thu_ncc.py": ["soat_thu_ncc"],
	# ncc.py them 18/09/2026 (v509) khi mo luu_tai_khoan: ke du de ai chen
	# ham moi giua decorator va def cua ham cu la cong nay do.
	"ncc.py": ["bo_gan", "chi_tiet", "danh_sach", "gan", "gan_hang_loat", "luu_tai_khoan", "mon_chua_gan", "tai_khoan", "xuat_excel"],
	"sua_ma_hoa_don.py": ["lien_quan", "lua_chon", "sua"],
	# khai_don_vi them 31/08/2026. Anh Viet: "cai vu don vi tinh cu suot ngay
	# bi lech anh chang hieu anh phai lam gi de no khong lech". Truoc do
	# `sua_don_vi` tu choi khi mon chua khai don vi va bao "nho thu mua khai
	# truoc", nhung khong co man nao de khai - phai mo Desk. Day la cai cho do.
	# gan_ma_hang va goi_y_mon them 31/08/2026. Ngay do he co 9.985 tren
	# 11.351 dong hoa don khong co ma hang, tren 2.612 to - va man hinh bao
	# nham thanh "hang chua duoc nhap kho". `_mst_cua_to` va `_phieu_ung_vien`
	# la ham noi bo, KHONG mo ra ngoai.
	"doi_chieu_mua.py": [
		# `bo_noi` them 10/09/2026 (issue #252): go dau noi phieu nhap tren
		# to con nhap, khi luong cua phieu da bi hoa don khac ghi so lay mat.
		"bo_noi",
		# `ghi_so_dieu_chinh` them v666: ghi so to hoa don dieu chinh vao to goc.
		"danh_sach", "don_vi_cua_mon", "gan_ma_hang", "ghi_so_dieu_chinh", "ghi_so_thang", "goi_y_mon",
		"khai_don_vi", "noi_phieu", "so_sanh", "sua_don_vi", "xem",
	],
	# Bang gia nhap duoi theo gia tren hoa don, them 31/08/2026. `can_khai_don_vi`
	# chi DOC, dua ra danh sach don vi cua nha cung cap ma Mon chua khai.
	# `cap_nhat_tu_hoa_don` va `_chay` la moc doc_events, KHONG mo ra ngoai.
	"bang_gia_nhap.py": ["can_khai_don_vi"],
	# v1041: máy đọc bill, duyệt gộp phiếu máy soát đạt, thưởng cộng vào kỳ lương.
	"ttnb_may_soat.py": ["doc_bill", "duyet_gop"],
	"ttnb_thuong.py": ["nguoi_lam"],
	"de_nghi_chi.py": ["tai_tep_dsttnb", "chi_tiet_dsttnb", "ds_man_dsttnb", "xuat_excel_dsttnb", "xuat_excel", "ycps_cua_toi",
		"danh_muc", "danh_sach",
		# v871: mẫu lặp hàng tháng của riêng người lập, ô chọn nhà cung cấp.
		"luu_mau", "ds_mau", "xoa_mau", "ds_ncc",
		# doi_soat va ds_man them 20/08/2026: man Danh sach TTNB co chip
		# trang thai va chip thoi gian, va doi soat dong tien ra tu OCB.
		"doi_soat", "ds_man",
		"duyet", "goi_y_tai_khoan", "gui_duyet",
		# huy them 04/09/2026: cua huy MEM cua cap giam doc. Truoc do doctype
		# nay khong co trang thai huy nao, phieu lap nham nam mai trong hop
		# viec cua nguoi lap. Chan vai o may chu qua `giam_doc_sua_huy.chan`.
		"huy",
		# chi_tiet va tam_ung_cua_toi them ngay 20/08/2026 cung lan doi sang
		# bang ke nhieu dong: mot phieu gio co nhieu khoan nen phai co cua
		# doc ca phieu, va o "Thuoc ma Tam ung" phai co cai de do vao.
		"chi_tiet",
		# tao them ngay 19/08/2026: cong lap phieu tu APP cho moi nhan vien,
		# truoc do phieu chi lap duoc tren Desk.
		"tam_ung_cua_toi", "tao", "tra_lai",
		# tim_gd_ra va khop_tay them 24/08/2026: man nay la duong DUY NHAT
		# webhook SePay goi thang, phieu tu nhay sang "Da chi" khong ai bam
		# nut nao, ma truoc do KHONG co duong lui khi noi dung go sai.
		"tim_gd_ra", "khop_tay",
	],
	# Duong thu di, them 21/08/2026 sau su co ca tiem khong gui duoc email.
	# `bu_nguoi_gui` va `canh_bao_email_loi` KHONG duoc co mat o day: mot cai
	# la hook nam tren duong di cua MOI email trong he, mot cai la nhip lap
	# lich. Ho ra thi la decorator vua bam nham.
	"gui_thu.py": ["cuu_su_co_1608", "gui_bo_thu_mau", "suc_khoe", "va_hang_doi_ket"],
	# Luong dong tien, them 21/08/2026: ca lam viec tai quay va phieu nop
	# quy. Cac ham _doanh_thu_he_thong, _ca_dang_mo la noi bo, khong mo.
	# v1372: màn Tính tiền hỏi còn được đứng quầy không (chỉ thu ngân, quản lý; đã Ra ca thì đăng xuất).
	"cua_tinh_tien.py": ["hoi"],
	"ca_quay.py": ["chi_tiet", "chot_ca", "danh_sach", "mo_ca", "tinh_trang"],
	# `huy` va `sua` them 04/09/2026: cua sua/huy cua cap giam doc. Ca hai
	# deu chan vai o may chu qua `giam_doc_sua_huy.chan`, khong tin nut an.
	"nop_quy.py": ["danh_sach_bntm", "chi_tiet_bntm", "xuat_excel_bntm", "xuat_pdf_bntm",
		"tai_anh_bntm", "tai_anh_nq", "diem_bntm", "diem_nq", "xem_de_sua", "ca_cho_nop", "chi_tiet", "danh_sach", "doanh_thu_diem",
		"huy", "ky_giao", "ky_nhan", "sua", "tao", "tao_theo_ngay",
		"tim_nguoi_nhan", "xuat_excel", "xuat_pdf"],
	# Trang thai gui thu tren chung tu. `danh_dau_cho_gui` la hook va
	# `soat_tu_dong` la nhip lap lich, ca hai chay tu ben trong.
	"trang_thai_thu.py": ["soat_lai", "tinh_trang"],
	# Chuyen BTP cap 1 sang Phantom, them 21/08/2026. `chuyen` mac dinh chi
	# chay thu; phai truyen chay_that=1 moi ghi.
	"phantom.py": ["chung_tu_thu", "chuyen", "dong_lenh", "trang_thai",
		"xem_truoc", "soat_lam_tuoi"],
	# Bo don du lieu san xuat mot lan, them 21/08/2026. Moi cua deu
	# chay_that=0 mac dinh, goi trong chi tra ke hoach.
	"don_du_lieu.py": ["dat_tran_vuot_lenh", "doi_ten", "don_kho_do_dang",
		"ma_thay_the", "nap_bom_thu_vien", "nuoc_het_ton"],
	# Danh muc cong thuc BOM cho bep truong, them 21/08/2026.
	# #482: màn Giá vốn tạm tính cho kế toán giá thành.
	"gia_von_tam.py": ["bo_thu", "chi_tiet", "chot", "ds_thu", "luu_he_so", "luu_thu", "tim_nl", "tinh", "tinh_thu"],
	"cong_thuc.py": ["banh_trong_hop", "bo_nhap", "chi_tiet", "danh_sach", "dieu_chinh",
		"ghi_so", "lich_su", "nhat_ky", "ban_da_xoa", "sua_nhap", "tao_moi", "xuat_excel"],
	# v656 (anh Việt 13/11): phiếu đề xuất công thức, bếp gửi, Khải lên mã.
	# v732 (anh Việt 07/12): đề xuất món mới, mọi tài khoản gửi, Kế toán duyệt là máy cấp mã.
	"de_xuat_mon.py": ["cai_dat", "chi_tiet", "danh_sach", "duyet", "goi_y", "gui", "huy", "ma_du_kien", "tra_lai", "thanh_phan_goi_y"],
	# v838 sổ Thiết bị và bảo trì (hướng B #804): ghi, luu_may kiểm vai trong hàm, Báo hỏng mở cho mọi nhân viên.
	"so_xe.py": ["doc_anh", "xem_anh"],
	"bao_tri.py": ["cai_dat", "chi_tiet", "danh_sach", "ds_de_nghi_chi", "ds_tho", "doc_tem", "ghi", "luu_huong_dan", "luu_may"],
	"don_event.py": ["bep_da_xem", "bep_duyet_doi", "bo_phan_bam", "chi_tiet", "danh_sach", "huy", "luu", "tim_hop", "tim_khach", "tim_mon", "tinh_mon", "tra_sau"],
	# #825 Vagabond Atelier: app cá nhân, máy chủ kiểm quyền chủ app và phân hệ ở mọi cửa.
	"atelier.py": ["bo_nguon", "chia_se", "cua_toi", "ds_app", "gui_email", "hieu_cau", "luu", "mo", "nguon", "nhan_nguon", "soan_email", "tat", "tim_nguon", "xem_truoc"],
	"atelier_ai.py": ["chay", "lan_chay", "luu", "mo_app", "xem_truoc"],
	# v889 bàn giao tài sản cho nhân viên (anh Việt 17/12/2026).
	"tai_san_ban_giao.py": ["ban_giao", "bien_ban", "cua_toi", "ds_nhan_vien", "huy", "nhan", "thu_ve", "xu_ly_thieu"],
	"de_xuat_cong_thuc.py": ["chi_tiet", "danh_sach", "duyet_dieu_chinh", "ghi_so_tat_ca", "gia_ma", "goi_y_ma", "goi_y_size_dong",
		"gui", "huy", "luu", "tao_nhap", "tra_lai", "tu_cong_thuc"],
	# Loi ke toan mua hang, them 21/08/2026. `giu_tk_theo_phieu_nhap` la hook
	# nen KHONG whitelist, chi hai cua nay mo cho ke toan truong.
	"ke_toan_mua.py": ["dat_tk_hang_chua_hoa_don", "kiem_tra", "so_chi_tiet_ncc"],
	# Bo kiem thu tich hop, them 21/08/2026 sau su co Kien khong nhap kho
	# duoc. Chay tren site that nen phai co cua, `nen.py` va cac tep `thu_`
	# la noi bo, KHONG duoc mo ra ngoai.
	"khung/kiem_that/cua.py": ["chay"],
	# Danh muc ngan hang Napas, them 23/08/2026 cung dot QT-31.
	# `khop_ten` va `chuan_hoa_hoac_bao` la phep noi bo: `khop_ten` thuan nen
	# vo hai, con `chuan_hoa_hoac_bao` co quyen TAO ban ghi Bank moi nen tuyet
	# doi khong mo ra ngoai.
	"ngan_hang.py": ["chuan_hoa", "tep_lo", "tim"],
	# Don Pancake da huy cho hoan tien, them 21/08/2026. `don_ban_dem`,
	# `_keo_don_huy`, `_doc_don` la ham noi bo, KHONG mo ra ngoai.
	# `_phieu` da go 23/08/2026: luong nay khong con dung chung tu ke toan
	# trong yeu cau cua Sales nua, hai phieu sinh o buoc doi soat ben
	# hoan_tien. Xem `hoan_tien._lap_cap_phieu_huy_don`.
	# `ds_phieu` va `xuat_excel_phieu`: man Phieu hoan don huy cho Sales,
	# them 31/08/2026. Chi DOC ho so ben ke toan, khong sua gi.
	# `dem_phieu_cho` cham do tren o Ban hang, `tim_don_de_hoan` man chon
	# don de lap phieu hoan, them 31/08/2026. `tim_don_de_hoan` CHI TIM,
	# viec lap van di qua ba cua cu cua hoan_tien.
	# `tai_tep` them 01/09/2026: ruot mot tep cua phieu hoan tien, di duong
	# co kiem quyen thay cho /private/files (Sales khong doc duoc Payment
	# Entry nen tep uy nhiem chi tra 403).
	# Mot don tra bang nhieu phuong thuc, them 01/09/2026. Cac phep thuan
	# (gom_dong, chinh_cua, tach_theo_pt...) va hai hook (dat_pt_chinh,
	# kiem_truoc_ghi_so) TUYET DOI khong mo ra ngoai.
	"thanh_toan_nhieu.py": ["luu", "xem"],
	# Thu tien hoa don ban, them 04/09/2026. `tom_tat` cho man hinh doc bon
	# con so; `soat_thieu_chung_tu` la bang LIET KE cho ke toan truong, chi
	# doc, khong sinh chung tu nao (dieu 11).
	# v534 (#380): ghi so phieu thu kem uy nhiem chi khach gui, va chan doan chi doc.
	# v558: anh Viet chot 03/10/2026 nut mo/dong khoa tren app va Desk.
	"chung_tu.py": [
		"huy_phieu_nhap", "bo_danh_dau_huy", "pham_vi_khoa", "cai_dat_khoa_so",
		"luu_khoa_so", "khoa_cua_to", "ds_to_dang_mo", "mo_khoa_mot_to",
		"dong_khoa_mot_to", "xem_truoc_huy_ghi_so", "huy_ghi_so_hang_loat",
	],
	# v560: tem HACCP khong can lo, trang HTML in cho ca trinh duyet lan QZ.
	"tem_lenh.py": ["trang", "xem_tem"],
	# v564: bo ao mot ma hang tren app va Desk.
	"bo_ao.py": ["chay", "xem"],
	"thu_tien.py": ["chan_doan_ghi_so", "ghi_so_phieu_thu", "nhan_tien_ve", "soat_hinh_thuc_chua_khai", "soat_thieu_chung_tu", "tom_tat", "ung_vien_tien_ve"],
	"don_huy.py": ["bo_qua", "dem_cho_hoan", "dem_phieu_cho", "dong_bo", "ds",
		"ds_phieu", "ds_phieu_ht", "tai_tep", "tao_hoan", "tim_don_de_hoan", "xem_hoan",
		"xong_tra_khac", "xuat_excel", "xuat_excel_phieu"],
	# Cay kho bon chang, them 21/08/2026. `gan_kho_nguon` la hook validate
	# cua Work Order nen KHONG whitelist.
	# `hoan_tat_phieu` them 03/09/2026: ghi phieu kho hoan tat lenh trong MOT
	# yeu cau, thay cho insert roi submit roi o app.
	# `soat_ma_chang_cu` them 06/09/2026 (#206): CHI DEM ho so mon con mang
	# ma may cu, khong sua gi. Thay cho ham tu doi da go.
	"san_xuat_desktop.py": ["chi_tiet"],
	"kho_san_xuat.py": ["dung_cay_kho", "gan_chang_theo_ten",
		"gan_nguoi_phu_trach", "hoan_tat_phieu", "mon_tu_lam", "soat_chang",
		"soat_ma_chang_cu", "tat_kho_trung_gian", "thay_the_cho_thieu",
		# v655 phương án B: bếp gửi phiếu xin Kho tổng đúng phần thiếu.
		"xin_kho_tong"],
	# Gom nam nhan chang ve hai ten, va man Ton kho theo chang, 28/08/2026.
	# `chang_cua_nhan`, `gop_dong`, `loc_theo_chang`, `cau_tom_tat` va
	# `kho_cua_bep` la phep thuan hoac ham noi bo, KHONG mo ra ngoai.
	"ton_chang.py": ["gom_chang", "tao_phieu_ve_dung_kho", "ton_theo_chang"],
	# v513: man Tra ton kho doc qua may chu (anh Viet 20/09/2026).
	"tra_ton.py": ["chi_tiet_ma", "ton_kho"],
	"phan_tich.py": ["bang_sang", "bo_qua", "bo_qua_viec", "cap_nhat_viec", "chuyen", "dem_trang_chu", "giao", "hien_lai", "nguoi_de_giao", "tinh_lai", "viec"],
	# Ban thanh pham tren mon, chot 04/09/2026. Bay ham nay da chay tren app
	# tu truoc ma chua ai chot danh sach, nen mot decorator bam nham la khong
	# ai biet. `quyen_btp` chi DOC quyen, van phai co ten o day.
	"menu_dat_truoc.py": ["duyet", "xem"],
	"btp.py": ["bang_btp", "gieo_tu_kiem_banh", "lich_su_btp", "luu_btp", "luu_decor", "luu_refill", "luu_web_nhan_xa",
		"quyen_btp", "them_ma_btp", "xoa_ma_btp"],
	# Ke hoach san xuat trong ngay, 28/08/2026. `tu_lap_nua_dem`,
	# `nhac_bep_sang` va `dung_mau_in` la nhip lap lich va after_migrate,
	# KHONG mo ra ngoai. Cac phep thuan cung khong.
	"ke_hoach_sx.py": ["chot", "dat_ton", "ds_lenh", "ds_phieu", "huy_lenh",
		"huy_phieu", "lap", "sua_so_lenh", "tao_lenh", "tim_lenh", "tinh_hinh_giu_cho",
		"ton_dong", "xem", "xin_chuyen_nvl"],
	# Ma phieu san xuat, them 30/08/2026. `soat_ma_cu` chi DEM phieu con
	# mang ma kieu cu, khong doi ten phieu nao.
	"ma_phieu_sx.py": ["soat_ma_cu", "soat_bo_dem"],
	# Tuy bien ruot hop qua, them 21/08/2026.
	"hop_qua.py": ["mon_thay_the", "ruot_goc", "xem_tuy_bien"],
	# Ham don o email: `don` va `ghi_vet` la hook, chi `kiem` mo ra ngoai.
	"email_sach.py": ["kiem"],
	# Phan he CRM, luong Tang qua khach VIP, them 25/08/2026.
	# `truoc_khi_luu` va `_kiem_mau` la hook validate, `quet_dem` va
	# `quet_dem_tu_dong` la nhip lap lich - ca bon deu chay tu ben trong nen
	# TUYET DOI khong mo ra ngoai. Rieng `quet_dem` mac dinh chay thu.
	#
	# Ba cua them 26/08/2026 cho Chien dich qua tang: `nhan_ban_dot` chep mot
	# dot sang mua sau, `khach_co_hang` doc danh sach khach da xep hang de
	# tick, `them_hang_loat` them nhieu khach vao dot mot lan bam.
	#
	# Bon cua nua them 26/08/2026, cung lan dua viec lap dot len app:
	# `danh_muc_dot` va `luu_dot` cho man lap dot, `xem_truoc_dan` va
	# `nap_dan` cho man dan danh sach tu bang tinh.
	# v583: mot cua tim cho moi o tim tren app (tach tung tu, bo dau).
	"tim_kiem.py": ["hang_theo_ma", "tim"],
	# v583: dat_bo_phan sua bo phan tung nguoi tren app; chot ca mo dun.
	"nguoi_dung.py": [
		"danh_sach", "danh_sach_goi", "chi_tiet", "dat_goi", "sua_quyen_le",
		"bat_tat", "dat_bo_phan", "dat_kho_phu_trach", "moi", "gui_lai_thu",
	],
	"tang_qua.py": ["chi_tiet", "danh_muc", "danh_muc_dot", "danh_sach",
		"doi_trang_thai", "ds_dot", "khach_co_hang", "luu", "luu_dot", "luu_mau",
		"nap_dan", "nhan_ban_dot", "them_hang_loat", "thu_boc_sdt",
		# v914: tin_zalo chỉ đọc, soạn câu chào và ảnh món để Sales nhắn khách qua Zalo cá nhân của tiệm.
		# da_nhan_zalo: Đã nhắn xong, chỉ đổi phiếu còn Chưa liên hệ (khoá, đọc sau khoá).
		"da_nhan_zalo", "tin_zalo", "xem_truoc_dan", "xem_truoc_loi_chuc"],
	# v709 (#644): nút Lên đơn tặng. `len_don` tạo đơn Pancake cho một phiếu,
	# `cap_nhat_tu_don` đưa phiếu về chờ lên đơn khi đơn bị huỷ.
	"tang_qua_don.py": ["cap_nhat_tu_don", "huy_tang", "len_don"],
	# Hoa don hang bieu tang, them 26/08/2026. Chi HAI cua mo ra ngoai:
	# `kiem_phieu` chi doc, `xuat_hoa_don` lap to nhap. Bon ham hook
	# (truoc_khi_luu, truoc_khi_ghi_so, sau_khi_ghi_so, khi_huy) chay tu ben
	# trong Frappe nen TUYET DOI khong duoc whitelist: mo ra la ai cung goi
	# duoc ham dong dau "Da tang" len phieu ma khong can hoa don nao.
	"qua_tang_hoa_don.py": ["kiem_phieu", "xuat_hoa_don"],
	# Them 31/08/2026: phuong thuc "Hang tang" va luong giam doc duyet. Cac
	# ham hook (truoc_khi_luu, truoc_khi_ghi_so, sau_khi_ghi_so, khi_huy) do
	# hooks.py goi, KHONG duoc mo ra ngoai; `bo_sung_mac_dinh` ben
	# pt_thanh_toan cung vay, no chi chay trong after_migrate.
	"hang_tang.py": ["ds_so_tang", "chi_tiet_so_tang", "bao_cao_so_tang", "tai_anh_so_tang",
		"ds_duyet_tang", "chi_tiet_duyet_tang", "bao_cao_duyet_tang", "tai_anh_duyet_tang", "cai_dat", "luu_thong_tin", "dem_cho_duyet", "ds_don",
		"chi_tiet", "duyet", "tu_choi", "bao_cao",
		# v607: một nút lưu đơn tặng, gợi ý tên khách và ghi chú Pancake,
		# giám đốc nhắc người lập khai nốt.
		"luu_tang", "goi_y", "nhac_nguoi_lap",
		# v838: quản lý duyệt hàng tặng tại quầy.
		"ql_trang_thai", "ql_duyet", "ql_tu_choi"],
	# Hoa don dien tu thanh chung tu, them 26/08/2026 sau khi phat hien 125
	# to bi nuot. `con_sot` chi DOC, `mo_lai` chi doi co, `chay_bu` dung
	# chung tu that. `chay_tu_dong` la nhip lap lich, `_chay`, `_mot_to`,
	# `dung_hoa_don_mua` chay tu ben trong nen KHONG duoc whitelist.
	# `dong_bo_ngay` them 31/08/2026: ruot cua nut "Dong bo M-Invoice" tren
	# man danh sach Desk. Keo roi dung trong mot nhip bam.
	"minvoice_chung_tu.py": [
		"chay_bu", "cho_dung_phieu_mua", "con_sot", "dong_bo_ngay", "lanh_vo_ruot", "mo_lai",
	],
	# Man Viec can lam, them 20/08/2026: gom viec va LOC THEO VAI o may chu.
	# Truoc do man nay gom viec ngay tren may khach va phan lon khong loc vai.
	"viec_can_lam.py": ["danh_sach", "dem"],
	# v646 Cài đặt tự động hoá: đọc danh sách việc, lưu bật tắt và giờ một việc.
	"viec_he_thong.py": ["hang_chua_ve"],
	"viec_tu_dong.py": ["ds", "luu"],
	# v646 Thu mua: gom yêu cầu mua theo nhà cung cấp, chốt một nhóm thành đơn mua.
	"gom_mua.py": ["ds", "tim_ncc", "chot", "tu_choi", "lay_phieu_moi"],
	# 30/12/2026: hỏi số bao bì bánh mùa nên đặt trước khi đặt; chan_neu_khong_thu_mua, chỉ đọc.
	"nen_dat.py": ["xem"],
	# v1143 đơn vị mua gợi ý cho màn tạo Yêu cầu mua hàng, chỉ đọc.
	"don_vi_mua.py": ["goi_y"],
	"bo_ho_so.py": ["tai"],
	"dat_san.py": ["luu_link"],
	"sua_don_mua.py": ["xem", "sua"],
	"dac_diem_hang.py": ["luu", "luu_quy_cach"],
	"soan_ma.py": ["tao"],
	"thiet_bi_mua.py": ["ds_ma_hang", "noi_ma"],
	"bao_gia_mua.py": ["doc_bao_gia", "ket_qua", "tim_mon", "mon_da_chon", "xem_thu", "luu", "doi_thue", "xac_nhan", "them_ho_so", "tai_bo"],
	"ten_ho_so.py": ["mo"],
	# v930: chặn đặt trùng khi nhà cung cấp chưa giao (anh Việt họp Kho 21/12/2026).
	"don_mua_cho.py": ["hen_lai", "huy_phan_chua_giao", "mon_da_dat", "nhac_thu_mua", "tinh_trang"],
	# v859 Kế hoạch mua hàng bánh theo mùa: xem, lưu dự bán, tạo yêu cầu mua, xuất và nhập Excel.
	"ke_hoach_mua.py": ["luu_du_ban", "luu_hao", "nhap_excel", "tao_yeu_cau_mua", "xem", "xuat_excel"],
	# v859 phiếu Đề xuất công thức: tải tệp mẫu, đọc tệp Excel thành dữ liệu phiếu (không lưu).
	"de_xuat_cong_thuc_excel.py": ["doc_excel", "mau_excel"],
	"giay_bep.py": ["danh_sach_btp", "danh_sach_thanh_pham", "danh_sach_mon_huong_dan", "tep_in", "tom_tat_ycsx", "tep_ycsx", "tep_can_me_chon", "tep_bo_banh"],
	# v1073 bánh chụp hình: tinh_trang chỉ đọc (kiểm quyền đọc phiếu), soan kiểm vai xuất kho, chỉ ra nháp.
	"banh_chup_hinh.py": ["soan", "tinh_trang"],
	"in_bep.py": ["lay", "bao", "danh_sach", "in_lai", "luu_may", "in_thu", "tao_khoa"],
	# v880 chụp trang sổ công thức: lưu ảnh vào phiếu nháp rồi máy đọc nền; đọc lại khi lỗi.
	"doc_so_cong_thuc.py": ["doc_anh", "doc_lai"],
	# v916 Ký hiệu viết tắt của Bếp (anh Việt 19/12/2026): cả ba cửa kiểm vai lập phiếu đề xuất.
	"ky_hieu_bep.py": ["danh_sach", "doi_tat", "them"],
	# v653: Dự chi công nợ, đợt trả nhà cung cấp ngày 10 và 20.
	# v653: WhatsApp đường phụ cho mã xác thực và ưu đãi.
	# v653: hộp thư hoá đơn nhà cung cấp hoadon@.
	"hoa_don_thu.py": ["doc_ngay", "quet_lai", "xem", "dong"],
	# v768: nút Tải XML từ M-Invoice trên Hoá đơn mua vào.
	"chu_ky_cqt.py": ["tai_xml"],
	"whatsapp.py": ["dang_ky_su_kien", "gui_thu", "kich_hoat", "trang_thai", "webhook"],
	"du_chi.py": ["chi_tiet", "chot", "ds", "ds_chuyen_khoan", "duyet", "gui", "luu", "luu_so_ngay_no", "soan_lai"],
	# v780: Lô chi MB: máy kiểm hồ sơ APP, xuất tệp lô, đối chiếu sau chi.
	"lo_chi.py": ["bo_dong", "chap_nhan", "chi_tiet", "da_chia_se", "dinh_unc_lo", "ds", "gd_duyet", "ghi_nhan_khop", "gui_bgd", "huy", "ke_toan_duyet", "khai_tk_ncc", "kiem_lai", "nap_ket_qua_mb", "nap_tep_mb", "tao", "ung_vien", "xem_bgd", "xuat_tep"],
	# v976: rà hồ sơ chờ giám đốc duyệt; duyet đi qua ho_so_tt.duyet, chỉ vai giám đốc.
	"ra_app.py": ["ds", "duyet", "mot"],
	"soat_hoan_tien.py": ["mot", "nhieu"],
	"ra_du_chi.py": ["dot"],
	"lich_du_chi.py": ["chi_tiet_muc", "chon_app", "chon_hoa_don", "chon_ncc", "goi_y_lich", "lich", "luu_lich", "luu_muc", "noi_app", "xoa_muc"],
	# v619: chuông thông báo trong app.
	"chuong.py": ["da_xem", "dem", "thong_bao"],
	"chuong_chat.py": ["cua_toi", "dat"],
	"bao_cham_cong.py": ["cua_toi", "dat"],
	"nhac_duyet_ns.py": ["cua_toi"],
	"nhac_mon_san.py": ["bang", "danh_dau"],
	"cong_ty_khach.py": ["bo", "luu"],
	# Gan Assignee that, them 21/08/2026. Chi mot duong DOC, va no chi doc
	# viec cua CHINH nguoi dang dang nhap - khong co tham so nguoi nhan.
	"giao_viec.py": ["cua_toi"],
	# Nhap tep sao ke ngan hang, them 21/08/2026. Bu nhung khoan SePay khong
	# day ve. Ba duong deu chan bang _chan(): chi Ke toan, Thu mua, Giam doc.
	"nhap_sao_ke.py": ["danh_sach_tai_khoan", "tai_len", "xem_truoc", "nap", "chot_so_du", "bang_so_du"],
	# Thuong thao va dieu chinh hop dong, them 21/08/2026 (bai cua Loan Anh).
	#
	# `ban_chot_cua` CO Y khong nam trong danh sach: no la cong noi bo cho
	# hop_dong_pdf.py hoi truoc khi dung to, khong phai duong app goi. Neu
	# no loi ra day nghia la mot decorator vua bam nham ham.
	"hop_dong_dieu_chinh.py": [
		"chot_dieu_chinh", "cap_nhat_so_lieu", "go_ban_chot", "huy_thuong_thao",
		"lich_su", "mo_thuong_thao", "tai_ban_chot", "tai_ve_ban_chot",
	],
	# Thong bao day, them 20/08/2026.
	# Phieu thanh toan TRUOC cho nha cung cap, them 21/08/2026. Bon cua:
	# ba cua DOC de app bay man hinh, mot cua GHI dung phieu o trang thai
	# nhap. Khong cua nao ghi so, khong cua nao chuyen tien.
	"tra_truoc.py": ["chi_tiet_don", "ds_don_mua", "ds_nguon_tien", "ds_phieu", "tao_phieu"],
	# v607: số dư khách trả trước, trừ dần.
	# v615: kế toán chọn tài khoản phải thu Giám đốc thu hộ ngay trên màn nạp (kiểm quyền trong hàm).
	"tra_truoc_khach.py": ["xem_hoan_coc", "ap_dung", "cai_dat", "ds", "ghi_so_phieu_nap", "luu_tk_gd", "so_du", "so_khach", "tao_phieu_nap",
		"tim_tk_gd"],
	# v851: hoàn cọc khách vào TK cá nhân Giám đốc. tao, huy, do_tien_ra, mo_form, chi_tiet,
	# cac_ngan_hang kiểm vai bán hàng; ghi_so kiểm vai kế toán trong hàm.
	"hoan_coc.py": ["bo_noi_sao_ke", "cac_ngan_hang", "cac_tk_gd", "luu_tk_gd", "chi_tiet", "do_tien_ra", "ghi_so", "huy", "mo_form",
		"noi_sao_ke", "tao", "ung_vien_sao_ke"],
	"thong_bao.py": ["dang_ky", "khoa_cong_khai", "tinh_hinh", "thu_gui"],
	# v870: nhân viên nối Zalo riêng nhận tin việc; quản lý xem ai đã nối (kiểm quyền trong hàm).
	"zalo_rieng.py": ["cua_toi", "danh_sach", "gui_thu", "lay_ma", "luu", "luu_link", "ngung", "nhac_chua_noi", "noi_bang_link", "xem_link"],
	# v930: người giữ việc theo mảng (màn Ai đã nhận tin Zalo).
	"nguoi_giu.py": ["danh_sach_mang", "luu_mang"],
	# Tang doi soat SePay dung chung, them 24/08/2026. Ba cua ngo nay phuc vu
	# MOI man co doi soat, nen thieu mot ten la mot man mat nut.
	"doi_soat_sepay.py": ["tu_dong", "ung_vien", "khop_tay"],
	# v610: màn Đối soát chuyển khoản (chỉ QLCH và kế toán, kiểm trong hàm).
	"doi_soat_ck.py": ["ds_bill_ck"],
	# v626: phân hệ Tài chính (Giám đốc và người Giám đốc chọn, kiểm trong hàm).
	"tai_chinh.py": ["cai_dat", "dong_tien", "du_bao_30", "lai_lo_thang", "luu_moc", "luu_nguoi_xem",
		"ti_le_thang", "tien_hien_co", "tong_quan"],
	# v628: Quỹ tiền mặt công ty (kế toán, Giám đốc; kiểm trong hàm).
	"quy_tien_mat.py": ["chot_dau", "duyet_kiem_quy", "huy_phieu", "kiem_quy", "luu_tai_khoan", "man_quy", "nop_ngan_hang",
		"tim_tai_khoan"],

	"hoan_tien.py": [
		"chi_tiet", "chi_tiet_ht", "tai_tep_ht", "anh_ht", "dem_cho_chi",
		# dinh_unc va hoan_thanh them ngay 19/08/2026: luong KET THUC phieu
		# hoan tien. Truoc do phieu di den "Da doi soat" roi dung mai o do,
		# vi buoc ghi so nam tren Desk chu khong tren man /bep.
		"dinh_unc", "doi_soat", "ds", "ds_ngan_hang",
		# gan_gd_vao them ngay 19/08/2026: gan tay mot khoan tien VAO cho
		# phieu hoan, dung cho ca khach tu go noi dung chuyen khoan nen may
		# khong tu khop duoc (ca Ms.Giang, HT-2026-00912).
		"gan_gd_vao", "hoan_thanh",
		# sinh_lai them v523 (23/09/2026): nut Sinh lai chung tu cho ho so
		# da khop tien ra ma chung tu hong (HT-2026-02900).
		"sinh_lai",
		# go_unc them 24/08/2026: nut X tren tung hinh UNC. Chi go duoc khi
		# phieu CHUA ket thuc - ghi so roi thi to do la chung tu cua but
		# toan da nam trong so.
		"go_unc",
		# go_anh_bang_chung them 24/08/2026: nut X tren anh Sales chup. Chi
		# go duoc khi phieu con o "Cho chi" - da chi roi thi tam anh la can
		# cu cua mot lan chi tien that.
		"go_anh_bang_chung",
		# tim_gd_ra va khop_tay them 24/08/2026: khop SePay THU CONG cho
		# dong tien RA. Khac han gan_gd_vao ngay tren, cai do la tien VAO.
		# Ke toan go noi dung tay tren MB Biz nen chi can lech mot chu la
		# phep tu dong khong khop, va phieu nam mai o "Cho chi".
		"tim_gd_ra", "khop_tay",
		# tai_unc them 20/08/2026: Sales xem va tai UNC lam bang chung gui
		# khach. Tep dinh vao Payment Entry ma Sales khong doc duoc doctype
		# do, nen phai co cua rieng kiem quyen theo phieu hoan tien.
		"tai_unc",
		# Noi ma hoa don THAY THE, them 21/08/2026. Ba duong nay chi GHI LAI
		# mot con so nguoi that da doc ben M-Invoice; khong duong nao phat
		# hanh, huy hay thay the mot to hoa don nao.
		"ghi_hddt_thay_the", "go_hddt_thay_the", "can_ghi_thay_the",
		"sepay_tien_ra", "tao",
		# tao_huy_nhap va xem_huy_nhap them 21/08/2026: khach chot banh,
		# chuyen tien, roi huy khi hoa don con nhap. Hai cua nay la loai
		# phieu thu ba, khong khu doanh thu vi don chua tung ghi so.
		"tao_huy_nhap", "tao_tien_du", "thong_tin_chuyen_khoan",
		"tinh_trang", "tu_choi",
		# xuat_excel them ngay 19/08/2026: chi Dung can danh sach hoan tien
		# ra tep de theo doi.
		"xem_huy_nhap", "xem_tien_du", "xuat_excel",
	],
	# M-Invoice trong ma nguon, them 20/08/2026 sau vu sot hoa don dau vao
	# tu 14/08. `dong_bo_tu_dong` va `tu_lanh_hang_dem` la nhip lap lich,
	# khong duoc mo ra ngoai.
	"minvoice_dong_bo.py": ["keo"],
	# `keo_pdf_thieu`, `don_dep_pdf` la nhip lap lich; `dinh_vao_ho_so` la
	# ham noi bo goi tu ho_so_tt. Chi `lay_pdf` mo ra ngoai.
	"minvoice_tep.py": ["lay_pdf"],
	# Tai cau truc BOM bep, them 20/08/2026. Sau cua, cua nao cung co
	# _chan() chi cho quan ly he thong va giam doc.
	"don_bep.py": [
		"lam_tuoi_xem_truoc", "lam_tuoi_thuc_hien",
		"so_che_xem_truoc", "so_che_thuc_hien",
		"trung_xem_truoc", "trung_thuc_hien",
	],
	# SePay, chot danh sach 20/08/2026 khi them duong ACB. `webhook` la
	# diem nhan cua SePay (allow_guest, tu xac thuc bang khoa); cac duong
	# con lai deu qua _kiem_quyen.
	"sepay.py": [
		"dat_hmac", "dat_khoa", "nap_bu", "soi_khoa", "them_tai_khoan",
		"tim_gd_vao", "tinh_trang", "webhook",
	],
	# Ho so nha cung cap, them 21/08/2026 sau khi Uyen khong tao duoc NCC
	# tren app. `tao` ghi mot lan xuong bon bang; cac ham `_gan_*` la ham noi
	# bo, ho ra day nghia la mot decorator vua bam nham.
	"nha_cung_cap.py": ["chi_tiet", "danh_muc", "tao"],
	# Khung danh sach dung chung. Duong `tao_moi` them 21/08/2026 khi anh
	# Viet mo nut Tao moi cho ca 16 danh muc: mot duong ghi duy nhat cho ca
	# khung, va no chi ghi duoc dung nhung truong da khai trong tao()["o"].
	"khung/ds.py": ["chay", "danh_ba", "tao_moi", "tim_lien_ket"],
	# v534 (#380): man Cong no them tab Tien da ve (ds_tien_da_ve).
	# v548 (#402) + v549: cong no NCC, them luong tra truoc khi len ERP.
	# v562 (#410): ban tin Zalo. `nhan` la diem nhan cua Zalo Bot (allow_guest,
	# tu xac thuc bang header X-Bot-Api-Secret-Token); ba ham con lai chi quan tri.
	"bao_cao_chu.py": ["xem_truoc"],
	"kenh_zalo.py": ["dang_ky_webhook", "gui_thu", "kiem_webhook", "luu_bot", "nhan", "nhom_da_nhan_bot", "xem_truoc"],
	# v552: man But toan them doi_tai_khoan (chi Dung doi ve Co tren nhap).
	"but_toan.py": ["xem_bt", "danh_sach_mau_bt", "danh_sach", "danh_sach_mau", "doi_tai_khoan", "ghi_so", "huy", "tao", "tim_ncc", "tim_tai_khoan", "xem"],
	# v718 Gắn sao kê cho bút toán và màn Sao kê chưa có chứng từ (kế toán).
	"but_toan_sao_ke.py": ["bo_gan", "gan", "ung_vien"],
	"sao_ke_cho.py": ["but_toan_cho", "danh_sach"],
	"sao_ke_duyet.py": ["duyet_doi_tac", "duyet_loat", "ghi_tra_truoc", "goi_y_tra_truoc", "hoa_don_cho", "lap_thu_hoa_don"],
	"cong_no_ncc.py": ["tai_unc", "bo_truoc_erp", "danh_sach", "duyet_truoc_erp", "khoan_da_tra", "lap_truoc_erp",
		"luu_unc", "xem_truoc_erp"],
	"cong_no.py": ["tai_unc", "ds_khach_no", "ds_phieu", "ds_tien_da_ve", "gui_thu_da_nhan", "huy_phieu",
		"khop_tay", "kiem_sepay", "tao_phieu", "thong_tin_xhd", "tim_giao_dich_thu", "tim_khach",
		"xem_phieu", "xem_truoc_phieu", "xem_truoc_thu", "xuat_phieu"],
	# v534 (#380): cua xuat Excel dung chung cho moi man danh sach.
	"khung/cong_cu_ds.py": ["xuat_excel"],
	# Kiem banh theo mua, khai 21/08/2026 khi them tab San luong theo ngay.
	# Ba duong them_san_luong, sua_san_luong, xoa_san_luong nam ngay canh
	# nhau va ngay tren mot ham cu, tuc dung cho de mot decorator bam nham.
	# v274 them "bang_ngay" va "dat_san_luong" cho tab Co the ban theo ngay.
	# "dat_san_luong" nam ngay canh "danh_dau_dot_ve" trong tep nen day dung
	# la cho de mot decorator bam nham.
	"mua_vu.py": [
		"bang", "bang_ngay", "canh_bao", "danh_dau_dot_ve", "danh_sach",
		"dat_san_luong", "dat_ton_dau", "doi_tinh_trang", "dong_bo",
		"hang_theo_mua", "kiem_truoc_khi_ban", "luu_o", "sua_san_luong", "tao_mua",
		"them_dinh_muc", "them_dong", "them_dot", "them_san_luong", "tim_san_pham",
		"xin_dong_bo", "xoa_dinh_muc", "xoa_dong", "xoa_dot", "xoa_san_luong",
		# Them 28/08/2026: bang doi ruot hop, sua cho may dem sai
		# nhung hop khach xin doi banh ben trong.
		"them_doi_ruot", "xoa_doi_ruot",
		# v697: nút Ngưng nhận ngày này (tắt cả ngày nhận trên web).
		"ngung_ngay",
	],
	# Goi y so cho phieu YCSX, them 23/08/2026. Mo dun nay CHI DOC, mot cua
	# duy nhat. Them cua thu hai vao day thi phai hoi lai: mot man goi y ma
	# ghi duoc vao he la sai thiet ke.
	"goi_y_ycsx.py": ["goi_y"],
	"mua_vu_dem.py": ["nhac_xin"],
	"dieu_hanh_sales.py": ["bao_cao", "dat_che_do"],
	# So nhan banh dau ngay cua cua hang, them 23/08/2026. Mo dun nay ghi vao
	# SO RIENG, khong dung ton kho ERPNext va khong sinh but toan nao. Them
	# cua moi vao day thi phai tu hoi: cua do co lo dong vao Stock Entry
	# khong. Neu co thi dung lai va hoi anh Viet, vi but toan doi ung cua
	# nhap kho khong nguon di thang vao 632 Gia von hang ban.
	"nhan_banh.py": [
		"bang", "chot_ngay", "dat_ton_dau", "diem_nhan", "ghi_nhan",
		"in_tem", "mon_hay_nhan", "sua_so", "tim_mon", "xoa_mon"
	],
	# Ba mo dun duoi day CHUA duoc chot cho toi 24/08/2026, va do la mot
	# lo hong that: v294 mo bon cua go anh tren chinh chung (go_anh,
	# go_anh_nhan, go_anh_xuat_huy) ma khong co hang rao nao canh. Chen
	# mot ham moi vao giua dong @frappe.whitelist() va dong def cua mot
	# trong cac ham nay se lam ham cu mat quyen goi, Python khong bao,
	# kiem thu khong bao, cong tra ve 0, chi lo khi co nguoi bam nut.
	#
	# van_don.py la mo dun to nhat trong ba: 32 cua, gom ca duong shipper
	# bam va duong webhook cua Aha goi vao.
	# v612: nút thử kết nối GreenSM trên Cài đặt (chỉ System Manager, chỉ môi trường thử).
	"greensm.py": ["thu_ket_noi"],
	# v645: công tắc ưu đãi đơn đầu tiên trên web trong màn Khuyến mãi.
	"don_dau_web.py": ["doc_cai_dat", "luu_cai_dat"],
	# v645: quản lý cấp mã đền bù cho đơn gặp sự cố (màn Khuyến mãi).
	"den_bu.py": ["cap_ma", "xem_don"],
	"van_don.py": [
		"aha_bao_gia", "aha_dich_vu", "aha_webhook", "luu_phi_book",
		# v612: màn gọi xe GreenSM (xem giá giữ ở máy chủ rồi mới gọi xe).
		"gsm_bao_gia", "gsm_dich_vu",
		"bo_loc", "book_xe", "canh_bao_thanh_toan",
		"chi_phi_danh_sach", "chi_phi_xuat_excel",
		"chuyen_cua_toi", "chuyen_dang_chay",
		"da_bao_doi", "da_kiem_tien", "hen_giao_lai", "nho_kiem_tien", "danh_sach", "dau_chong_nham", "doi_soat_cod", "dong_bo_pancake", "ds_diem_pickup", "ds_shipper",
		"duyet_chi_phi", "gan_anh", "gan_shipper", "giao_loi", "giao_xong",
		# go_anh them 24/08/2026 (v294): nut X tren anh giao va chu ky.
		# Chu ky chan chat hon anh giao, xem TT_GO_DUOC_ANH trong van_don.
		"go_anh",
		# Man "Phi giao hang book app" (anh Viet 03/10/2026).
		"phi_book_app", "phi_book_app_xuat_excel",
		"gop_chuyen", "huy_van_don", "khach_khong_ky", "kiem_hop", "luu_chu_ky",
		"luu_dieu_chuyen",
		"mon_van_don", "nap_mon_thieu", "nhan_don",
		# Dieu chuyen kho noi bo, them 04/09/2026: nut "Tao van don" tren man
		# phieu dieu chuyen, va danh sach phieu chua co van don de bay ra cho
		# nguoi ta bam khoi phai nho so phieu.
		"phieu_in",
		"tao_chi_phi", "tao_van_don", "xac_nhan_cod",
	],
	# Nhan hang tu nha cung cap. `go_anh_nhan` them 24/08/2026 (v294): anh
	# Viet chot chi chan khi phieu da huy, vi anh chup hang thuong phai
	# chup lai sau khi phat hien chup thieu.
	# v1053: Thu mua duyệt phần giao dư, máy đọc ảnh phiếu giao.
	"nhan_du.py": ["duyet", "tra_ncc"],
	"doc_phieu_giao.py": ["doc"],
	# v1323: nút Chụp ở màn Tính tiền, chỉ đọc ảnh, không ghi gì.
	"doc_anh_quay.py": ["doc"],
	# v1360: ghi cuốc xe đặt ở app của hãng. doc chỉ đọc ảnh, không ghi gì.
	"cuoc_ngoai.py": ["mo", "doc_link", "doc", "luu"],
	"nhan_hang.py": [
		"phieu_cho_nhan",
		"chi_tiet", "danh_sach", "dong_con_lai", "go_anh_nhan",
		"mo_lai", "tao_phieu", "ghi_phieu_nhap",
		# v838: nhận một chuyến nhiều phiếu nháp, xác nhận một lần.
		"ghi_nhieu_phieu",
	],
	# v838: điền nhanh phiếu điều chuyển (theo yêu cầu cửa hàng, món hay chuyển).
	# v1013: thông tin mua bao bì trên mã, tổng kết mùa.
	"bao_bi.py": ["xem", "luu", "tong_ket"],
	# v1023: app đọc lệnh sản xuất qua đây, dòng bao bì lệnh cũ theo kho nhận bánh.
	"bao_bi_sx.py": ["doc_lenh", "doc_lenh_nhom", "phieu_tu_lenh"],
	"chuyen_nhanh.py": ["goi_y", "dien_yeu_cau", "dien_hay_chuyen", "mon_may_tinh"],
	# Kiem ke xoay vong. Bon cua them 03/09/2026 cung dot nam nut hoc tu SAP.
	# `chan_khi_dang_kiem`, `soat_truoc_khi_chot` va `chup_ton_so` la HOOK,
	# phai nam NGOAI danh sach: mo ra ngoai la cho phep goi thang tu trinh
	# duyet vao dung cho dang khoa so kho.
	"kiem_ke.py": ["ghi_so",
		"ghi_ly_do", "lich_hom_nay", "ly_do_ds", "mo_phieu",
		"phieu_cho_duyet", "phieu_dang_khoa", "tao_phieu_hom_nay",
		# v561: goi y va nho tai khoan chenh lech ke toan da chon.
		"tk_goi_y", "nho_tk",
		# v628: nut "Dem hom nay" cua bep (10 mon may chia moi sang).
		"ds_dem_hom_nay", "mo_phieu_hom_nay",
		# v1085: chot phieu Dem hom nay la vao so luon, khong cho duyet.
		"chot_dem_hang_ngay",
	],
	# v547: goi y gia von cho man Ghi so kiem ke. `dien_gia` la HOOK, nam NGOAI.
	"gia_von_kiem_ke.py": ["goi_y_gia"],
	# Nguong kho: dung sai giao nhan va han dung toi thieu chung.
	"kho_cai_dat.py": ["danh_sach", "luu"],
	# Tach buoc duyet chi khoi buoc ghi so (03/09/2026). `chan_ghi_so_som`
	# la HOOK va `dung_workflow` dung lai duong duyet, ca hai phai nam NGOAI
	# danh sach: mo ra ngoai la cho phep goi thang tu trinh duyet vao dung
	# cho quyet dinh tien co roi khoi tai khoan hay khong.
	# v1187: phiếu trả trước dùng chung màn Hồ sơ thanh toán. Các cửa ghi khác đi qua
	# cửa cũ của hồ sơ rồi chuyển vào, nên không được mở thêm ở đây.
	"phieu_tra_truoc_app.py": ["ds_tk_nhan", "duyet"],
	"duyet_chi.py": ["chuoi_duyet", "them_chung_tu", "tinh_hinh", "xac_nhan_da_chuyen", "dinh_unc_sau"],
	# Xuat kho: dieu chuyen va xuat huy. `go_anh_xuat_huy` them 24/08/2026
	# (v294), chan khi da ghi so hoac da huy - luc do anh la chung tu.
	"xuat_kho.py": [
		"chi_tiet", "dong_cua_yeu_cau", "ds_phieu", "ghi_so_xuat_huy",
		"go_anh_xuat_huy", "hang_chuyen_ve", "khoi_dong",
		"luu_dieu_chuyen", "luu_xuat_huy", "tim_hang", "xem_xuat_huy", "xoa_ban_nhap",
		"yeu_cau_cho_chuyen",
	],
	# v1172 yêu cầu điều chuyển: hai hàm đọc; ba hàm ghi chỉ đổi phần còn chờ của phiếu xin, tự
	# kiểm người lập, kho nhận hoặc kho xuất, không ghi sổ kho.
	"phieu_xin.py": ["dang_cho", "khong_giao", "thu_lai", "tinh_trang", "xin_kho_khac"],
	# Doi don vi tinh TRUNG trong BOM sang Qua (them 25/08/2026, v301).
	# `doi_het` GHI VAO BOM that nen chot ky: chi ba cua, khong hon.
	"doi_dvt_bom.py": ["doi_het", "soi_ghi_nham", "sua_ghi_nham", "xem_truoc"],
	"ten_mon.py": ["doi_ten", "xem_truoc"],
	# Tro ly huong dan dung app (26/08/2026). Chi hai cua, va ca hai deu
	# KHONG cham du lieu nghiep vu: `hoi` doc so tay sinh ra tu ma nguon,
	# `bao_loi` chi cam co vao dong nhat ky cua chinh cau tra loi do.
	# `tro_ly_so_tay.py` truoc v554 KHONG mo cua nao. Tu v554 mo dung MOT cua
	# `doc_so_tay` cho man So tay: chi doc tep .md trong thu muc so_tay, khong
	# cham du lieu nghiep vu, ai dang nhap cung xem duoc.
	"tro_ly.py": ["bao_loi", "cai_dat", "cau_thieu", "danh_dau_bo_sung", "danh_sach_mo_hinh", "hoi", "luu_cai_dat"],
	"tro_ly_ai_thuan.py": [],
	"zalo_tro_ly.py": [],
	"zalo_tro_ly_thuan.py": [],
	"tro_ly_so_tay.py": ["doc_so_tay"],
	# Huong dan che bien di kem moi BOM (them 25/08/2026, v301).
	"huong_dan_che_bien.py": [
		"chi_tiet", "danh_sach", "lay_ban_chep", "luu", "luu_nhan_nl", "nap_cong_thuc", "nguon_chep",
		"nhap_tu_giay", "soat_cong_thuc_da_doi",
	],
	# Mang B2B va Tiec, lam theo don khong dinh muc (them 25/08/2026).
	# `xuat_nvl` va `huy_xuat_nvl` GHI THANG vao so kho va so cai, nen
	# danh sach nay chot ky: khong cua nao khac duoc lo ra ngoai.
	"tiec.py": [
		"chi_tiet_tiec", "don_tiec", "huy_xuat_nvl", "lai_lo", "xuat_nvl",
	],
	# Phan he Xuat kho day du (anh Viet chot 02/09/2026). Bon mo dun moi,
	# ba trong bon deu GHI THANG vao so kho va so cai nen chot ky.
	#
	# `bo_phan.py` chi mo mot cua doc: `dung()` chay trong after_migrate,
	# KHONG duoc whitelist - mo cua do ra ngoai la cho ai cung dung duoc
	# them trung tam chi phi.
	"bo_phan.py": ["danh_sach"],
	"xuat_noi_bo.py": [
		"bo_phieu", "chi_tiet", "ds_phieu", "ghi_so", "khoi_dong", "luu",
	],
	# v674 Bảng kê 242 (kế toán khai, lập và ghi sổ bút toán phân bổ tháng; phân bổ tay,
	# gắn khoản cho dòng Có 242 lập tay). quet, quet_tu_dong, khi_ghi_so_xuat, kiem_je
	# là nhịp nền và hook: KHÔNG mở ra ngoài.
	"chi_phi_242.py": [
		"bo_nhap_thang", "chi_tiet", "danh_muc", "danh_sach", "gan_khoan", "ghi_so_thang",
		"khai", "lap_thang", "ngung", "phan_bo_tay", "xem_thang",
	],
	# v674 Đối soát chi phí Meta theo sao kê thẻ (kế toán). tinh_thang là hàm nội bộ.
	"chi_phi_meta.py": ["bo_nhap", "chi_tiet_thang", "ds_thang", "ghi_so", "lap", "quyet"],
	# v674 Chi phí quảng cáo Meta theo ngày (Marketing). dong_bo_tu_dong chạy theo lịch,
	# dong_bo_tai_khoan đọc mã bí mật: KHÔNG mở ra ngoài.
	"quang_cao_meta.py": ["chi_tiet_ngay", "doc_lai_ngay", "tong_quan"],
	"quang_cao_meta_gio.py": ["ap_dung", "danh_dau", "tong_hop"],
	"meta_tru_the.py": ["danh_sach_qc", "xem_qc", "tai_bien_lai_qc", "danh_sach", "doc_lai", "duyet", "gan_bien_lai", "duyet_may_soat_du", "lap_ca_loat", "lap_ho_so", "tai_bien_lai", "tra_lai", "xem"],
	# v805 (#760): bản tin sáng. `nhip` là điểm nhịp công khai (allow_guest, chỉ trả
	# ngày và trạng thái) cho máy giám sát ngoài; còn lại đòi quyền xem.
	"bao_cao_sang_meta.py": ["nhip", "tai_bang", "xem_truoc"],
	# v836: cửa đọc tóm tắt đã làm sạch cho GitHub Actions (tài khoản máy, vai Giám sát máy).
	"giam_sat_may.py": ["bao_cao"],
	# v818 (#760 nền + M01 + M02): màn Hôm nay; đổi chế độ, dừng khẩn chỉ giám đốc.
	"binh_luan.py": ["danh_sach", "dem", "xem", "soan", "luu_nhap", "gui", "khong_can", "dat_muc"],
	"danh_gia_google.py": ["danh_sach", "dem", "xem", "doc_lai", "soan", "luu_nhap", "gui", "dat_tu_gui"],
	"co_hoi.py": ["hom_nay", "xu_ly", "bo_qua", "dat_che_do", "dung_khan"],
	"grab_lai.py": ["lai_grab"],
	"grab_qc.py": ["lap_nhap", "ds_nhap"],
	# v822 màn Hôm nay của giám đốc (chỉ đọc) và trần chi AI (chỉ Giám đốc, AP Giám đốc đặt).
	"hom_nay_gd.py": ["tong_hop"],
	# v1192 Zalo của giám đốc: chỉ chủ số Zalo gọi được, không cửa nào tự gửi tin.
	"thu_gd.py": ["cho_man", "luu", "tat", "doc_lai", "tim", "xem"],
	"zalo_gd.py": ["cho_man", "luu", "thu", "gui", "bo_qua", "doc_lai"],
	# v1222 tin hẹn: them, tinh_trang cho vai soạn; còn lại chỉ chủ số Zalo.
	"zalo_gd_hen.py": ["them", "tinh_trang", "cau_hoi", "tong_hop", "tra_loi", "khung", "luu_nhan_vien", "duyet", "bo"],
	# v1251 đưa hình designer nộp cho giám đốc duyệt trong chat: chỉ vai duyet_hinh_chat.VAI_DUA.
	"duyet_hinh_chat.py": ["cho_xem", "hinh", "da_gui", "tra_loi"],
	"chi_phi_ai.py": ["hom_nay", "luu_tran"],
	"suc_khoe.py": ["da_xem"],
	# v674 khuôn bút toán nháp theo tháng: chỉ gọi từ hai mô đun trên.
	"but_toan_nhap.py": [],
	# v507: chot kho diem ban. Cung de ra Material Issue nhu hai man tren,
	# phan biet bang `vgb_muc_dich_xuat` = xuat_kho.MA_PHUC_VU_BAN.
	"xuat_phuc_vu_ban.py": [
		"bang_dem", "bo_phieu", "chi_tiet", "ds_phieu", "ghi_so", "khoi_dong",
		"luu",
	],
	"tra_ncc.py": [
		"chi_tiet", "dong_cua_phieu", "ds_phieu", "khoi_dong", "luu",
		"phieu_cua_ncc",
	],
	# `xac_nhan` KHONG dung toi so kho, no chi ghi loi khai cua nguoi nhan.
	# `da_doi_chieu` chi quan ly kho goi duoc.
	"nhan_dieu_chuyen.py": [
		"da_doi_chieu", "dong_de_nhan", "phieu_lech_cho_xu_ly", "xac_nhan",
	],
	# Nhan hang theo phieu yeu cau voi MA LAN NHAN chong trung (07/09/2026,
	# Codex P1 tren PR #222). Dung MOT cua: no insert + submit Stock Entry
	# that, khong mo them cua nao khac.
	# `tra_lan_nhan` CHI DOC: man hinh hoi lan nhan dang cho da thanh phieu
	# chua (vong 4). Khong mo them cua ghi nao khac.
	"lan_nhan.py": ["nhan_theo_phieu", "tra_lan_nhan"],
	# O chon don vi tinh (standard_queries cho UOM), v520/v521. BAT BUOC mo
	# ra ngoai: Frappe tu choi goi ham standard_queries chua whitelist va tra
	# "Invalid Method" cho moi lan tim. Ngay 23/09/2026 v520 len site thieu
	# decorator nay, o chon UOM chet toan he khoang mot tieng.
	"tim_don_vi.py": ["tim_uom"],
	# v729 Chat tư vấn khách đa kênh. meta là webhook Meta (khách vãng lai, kiểm chữ ký
	# X-Hub-Signature-256); mọi hàm còn lại kiểm vai Sales ở máy chủ.
	# v964: nút Thử kết nối Pancake, chỉ System Manager; chỉ đọc hội thoại một ngày, không ghi.
	"pancake_tin.py": ["thu_ket_noi"],
	# v1093: Sales gửi ảnh, video, tài liệu cho khách; kiểm vai Sales (hop_thu_khach._kiem).
	"tep_khach.py": ["gui"],
	# v964: Đã báo bếp, cùng nhóm người với màn Quản lý đơn hàng đặt trước (so_don._kiem_quyen); chỉ chốt dấu YCSX.
	"don_ve_erp.py": ["da_bao_bep"],
	"hop_thu_khach.py": ["bo_du_thao", "bo_noi_khach", "cai_dat", "dang_ky_trang", "danh_dau_chua_doc", "danh_sach", "dem", "doi_giai_doan", "doi_sales", "ds_khong_phai_khach", "ds_sales", "ghi_chu", "giai_doan", "gui", "gui_mon", "hua_nhan_lai", "khong_phai_khach", "luu_cai_dat", "luu_ket_noi", "luu_tru", "meta", "mo", "nhip", "noi_khach", "thong_tin", "tim_khach"],
	# v780 Sửa đơn đã lên (anh Việt chọn 1A, 10/12/2026).
	"sua_don.py": ["cap_nhat_don", "doi_tu_lay", "mo_sua_don", "xem_sua"],
	"hop_thu_don.py": ["bo_dia_chi", "dien_tu_chat", "gui_qr", "gui_xac_nhan", "len_don", "luu_dia_chi", "luu_nhap", "menu_dang_co", "mo_tao_don", "mon_de_gui", "so_dia_chi", "tim_mon", "tra_phi", "xem_tong", "xac_nhan_don"],
	"hop_thu_tro_ly.py": ["soan_lai"],
	# v1060 Gộp các kênh của cùng khách: Sales bấm Gộp hay Không phải ở đầu khung chat; cả hai kiểm vai Sales.
	"gop_kenh.py": ["gop", "khong_gop"],
	"tim_tin.py": ["trong_chat"],
	"khach_cho.py": ["tiep"],
	# v772 Gợi ý cho Sales: doi_loai (Sales chọn loại chat), ai_cho (thẻ Tạo đơn hỏi phần tự điền); cả hai kiểm vai Sales. v777 #716: don_truoc (nút Dùng lại đơn trước).
	# v1227 nút Bánh có sẵn ở màn Đơn hàng: chỉ đọc Kiểm bánh, cùng nhóm người với Đơn hàng (so_don._kiem_quyen).
	"tra_banh.py": ["bang_tra"],
	"hop_thu_goi_y.py": ["ai_cho", "doi_loai", "don_truoc"],
	"goi_y_sales_thuan.py": [],
	"hop_thu_thuan.py": [],
	# v745 Quản lý đơn hàng đặt trước: danh_sach chỉ đọc, kiểm vai Sales, cửa hàng, kế toán,
	# giám đốc; luu_diem_giao_web chỉ giám đốc, trưởng Sales, quản trị hệ thống.
	# v1186 da_mo: chỉ ghi một dòng View Log "đã mở đơn", kiểm quyền màn, chỉ Sales mới được tính.
	"so_don.py": ["da_mo", "danh_sach", "luu_diem_giao_web"],
	# v1198: In cờ bánh, cùng nhóm người với màn Đơn hàng (so_don._kiem_quyen); nho_mau chỉ ghi màu cờ của một bánh.
	"co_banh.py": ["chon_banh", "da_in", "lay", "nho_mau", "tao_nhanh"],
	"co_banh_thuan.py": [],
	# v1168: bộ lọc đã lưu của mọi màn. Chỉ nhân viên (System User); của ai người đó sửa, bộ dùng chung chỉ quản lý.
	"bo_loc_luu.py": ["ds", "luu", "an"],
	# v1102: lap (lập hoặc mở lại vận đơn của đơn sỉ), dat_dia_chi (chọn nơi giao từ sổ địa chỉ của
	# đúng quán). Cả hai kiểm QUYEN_SALES_SI ở máy chủ, khoá phiếu đặt trước khi đọc.
	"si_van_don.py": ["lap", "dat_dia_chi"],
	"event_van_don.py": ["lap"],
	# v1255 phí giao đơn sỉ: bao_phi mở cho khách sỉ (kiểm phiên khách, trần lượt, chỉ trả số phí); goi_y và
	# dat_phi kiểm QUYEN_SALES_SI, dat_phi khoá phiếu đặt trước khi đọc.
	"si_phi_giao.py": ["bao_phi", "goi_y", "dat_phi"],
	# v965 màn Đơn đặt bánh của sổ đơn ERP: mo kiểm quyền xem, các hàm ghi kiểm vai Sales.
	"don_erp.py": ["mo", "doi_trang_thai", "ghi_da_tra", "doi_cach", "lay_qr"],
	# v1128 gỡ khoản tiền máy nối nhầm khỏi đơn ERP: kiểm vai Sales, quản lý cửa hàng, kế toán ở máy chủ.
	"noi_tien_don.py": ["go"],
	# v787 kiểm thử Sales 11/12: đối soát huỷ một đơn Pancake (xem trước, ghi có nhật ký).
	"huy_don_chat.py": ["doi_soat_mot_don"],
	"huy_don.py": ["bang_chung_chat", "huy", "xem"],
	"so_don_thuan.py": [],
	# v1134: chỉ đọc, cùng nhóm người với màn Đơn hàng (so_don._kiem_quyen).
	"tim_ma_don.py": ["tim"],
	# v757 Tin tự động gửi khách: mọi hàm kiểm vai Sales (hop_thu_khach._kiem). xem_thu chỉ điền
	# dữ liệu giả; moi_danh_gia gửi qua cửa gửi chung, máy chủ xét lại điều kiện mời.
	"tin_tu_dong.py": ["luu_xung_ho", "moi_danh_gia", "xem_thu"],
	"tin_tu_dong_thuan.py": [],
	# v1411: Sales bấm Đã gọi cho khách điền form quảng cáo; kiểm vai Sales (hop_thu_khach._kiem), chỉ kênh Form quảng cáo.
	"form_quang_cao.py": ["da_goi"],
	# v761 Form đặt bánh gửi khách tự điền: tao_form kiểm vai Sales (hop_thu_khach._kiem);
	# mo_form là cửa khách (allow_guest, rate_limit), chìa khoá là mã ngẫu nhiên trong link,
	# máy chủ chỉ giữ mã băm, link hết hạn và dùng một lần.
	"form_khach.py": ["mo_form", "tao_form"],
	"form_khach_thuan.py": [],
	# v811 (#774 mục 7) Trợ lý học: Sales lưu câu mẫu, đánh giá (vai Sales); duyệt, rút, mở chủ đề
	# (quản lý Sales, Giám đốc). Bộ đề: chạy (quản lý Sales, Giám đốc), khoá Meta (Giám đốc, quản trị).
	"tro_ly_hoc.py": ["bao_cao", "danh_gia", "dat_chu_de_tu_gui", "ds_cau_mau", "duyet_cau_mau", "luu_cau_mau", "rut_cau_mau"],
	"tro_ly_bo_de.py": ["chay", "ket_qua", "luu_khoa_meta"],
	"tro_ly_tu_lieu.py": [],
	# v1399 Cách nói với khách: xem (vai Sales); lưu, duyệt, quay bản cũ, tải tài liệu (quản lý Sales, Giám đốc).
	"cach_noi.py": ["lich_su", "luu", "tai_tai_lieu", "ve_ban", "xem", "xu_ly"],
	"cach_noi_thuan.py": [],
	"tro_ly_tu_lieu_thuan.py": [],
}


def _ten_whitelist(duong_dan):
	"""Doc thang tu MA NGUON, khong nap mo dun. THUAN theo nghia khong chay code.

	Doc bang ast chu khong import: import thi keo theo ca Frappe that, va
	quan trong hon, ham nao bi bam nham decorator thi khi import van chay
	binh thuong nen khong lo ra.
	"""
	cay = ast.parse(io.open(duong_dan, encoding="utf-8").read())
	ten = []
	for nut in cay.body:
		if not isinstance(nut, ast.FunctionDef):
			continue
		for d in nut.decorator_list:
			la_wl = (
				isinstance(d, ast.Call) and getattr(d.func, "attr", "") == "whitelist"
			) or getattr(d, "attr", "") == "whitelist"
			if la_wl:
				ten.append(nut.name)
				break
	return sorted(ten)


@ca("cửa ngõ: từng mô đun mở đúng danh sách hàm đã chốt, không thừa không thiếu")
def _():
	# Ham `dong_bo_so_hddt` PHAI KHONG co trong danh sach: no ghi vao co so
	# du lieu va chi duoc goi tu ben trong. Neu no loi ra day nghia la
	# decorator lai bam nham lan nua.
	for tep, mong in CUA_NGO.items():
		duoc = _ten_whitelist(os.path.join(GOI, tep))
		la("số hàm mở ra ngoài của %s" % tep, len(duoc), len(mong))
		la("đúng danh sách của %s" % tep, duoc, sorted(mong))


@ca("cửa ngõ: hook và nhịp lập lịch của đường thư không được mở ra ngoài")
def _():
	duoc = _ten_whitelist(os.path.join(GOI, "gui_thu.py"))
	# `va_hang_doi_ket` sua du lieu that cua hang doi thu, `bu_nguoi_gui`
	# nam tren duong di cua MOI email trong he. Mo cai thu hai ra ngoai la
	# cho phep goi tu trinh duyet vao dung cho nhay cam nhat.
	dung("bu_nguoi_gui phải nằm ngoài danh sách", "bu_nguoi_gui" not in duoc)
	dung("canh_bao_email_loi phải nằm ngoài danh sách",
		"canh_bao_email_loi" not in duoc)
	dung("ban_webhook phải nằm ngoài danh sách", "ban_webhook" not in duoc)
	dung("va_hang_doi_ket phải nằm trong danh sách", "va_hang_doi_ket" in duoc)
	tt = _ten_whitelist(os.path.join(GOI, "trang_thai_thu.py"))
	dung("danh_dau_cho_gui phải nằm ngoài danh sách", "danh_dau_cho_gui" not in tt)
	dung("soat_tu_dong phải nằm ngoài danh sách", "soat_tu_dong" not in tt)


@ca("cửa ngõ: hàm nội bộ đồng bộ số hoá đơn không được mở ra ngoài")
def _():
	duoc = _ten_whitelist(os.path.join(GOI, "hoan_tien.py"))
	dung("dong_bo_so_hddt phải nằm ngoài danh sách",
		"dong_bo_so_hddt" not in duoc)
	dung("ds phải nằm trong danh sách", "ds" in duoc)


@ca("cửa ngõ: mọi hàm khai trong standard_queries của hooks.py đều phải whitelist")
def _():
	# Sự cố 23/09/2026 (v520): hooks.py trỏ standard_queries UOM vào
	# tim_don_vi.tim_uom mà hàm đó thiếu @frappe.whitelist(). Frappe chạy
	# is_whitelisted trước khi gọi, nên mọi lần gõ vào ô chọn đơn vị đều ra
	# "Invalid Method" 404. Ca này đọc thẳng hooks.py và mã nguồn, không nạp
	# Frappe, để bắt cả nhóm lỗi này chứ không riêng UOM.
	cay = ast.parse(io.open(os.path.join(GOI, "hooks.py"), encoding="utf-8").read())
	sq = None
	for nut in cay.body:
		if isinstance(nut, ast.Assign) and any(getattr(t, "id", "") == "standard_queries" for t in nut.targets):
			sq = ast.literal_eval(nut.value)
	dung("hooks.py có khai standard_queries", isinstance(sq, dict) and sq)
	for dt, duong in (sq or {}).items():
		for d in (duong if isinstance(duong, (list, tuple)) else [duong]):
			phan = d.split(".")
			dung("%s trỏ vào mô đun của app" % dt, phan[0] == "vagabond")
			tep = os.path.join(GOI, *phan[1:-1]) + ".py"
			la("hàm %s được whitelist" % d, phan[-1] in _ten_whitelist(tep), True)


@ca('#471 route Vue thử chỉ cho các trang khách đã nêu, không chuyển trang ngoài phạm vi')
def _web_vue_route():
    from vagabond.ten_mien import dich_chuyen_huong, MIEN_KHACH
    for path in ('/web_moi/banh', '/web_moi/banh/xong/token', '/web_moi/chinh-sach-bao-mat',
                 '/web_moi/dieu-khoan', '/web_moi/giao-hang-doi-tra', '/dat-ban', '/thanh-vien', '/tt', '/xhd'):
        la(path + ' giữ nguyên trên miền khách', dich_chuyen_huong(MIEN_KHACH, path), '')
    la('Desk vẫn không lộ', dich_chuyen_huong(MIEN_KHACH, '/desk'), '/')
