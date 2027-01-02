"""Diem vao cua bo kiem thu.

    python3 vagabond/khung/kiem_thu/chay.py        chay het, in tung ca
    python3 vagabond/khung/kiem_thu/chay.py -im    chi in ca hong

Tra ve ma loi 0 neu dat het, khac 0 neu co ca hong - de sau nay ghep vao
buoc kiem truoc khi deploy.
"""

import os
import sys

# Cho phep chay tep nay tu bat ky thu muc nao.
GOC = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(
	os.path.abspath(__file__)))))
if GOC not in sys.path:
	sys.path.insert(0, GOC)

from vagabond.khung.kiem_thu import thu_cach_ly_243
from vagabond.khung.kiem_thu import thu_cach_ly_793  # noqa: F401
from vagabond.khung.kiem_thu import thu_tai_muon_793  # noqa: F401
from vagabond.khung.kiem_thu import nen  # noqa: E402

# Cai ban Frappe gia TRUOC khi nap bat ky mo dun nghiep vu nao. Neu doi thu
# tu nay thi mo dun nghiep vu se doi Frappe that va no ngay.
nen.gia_lap()
from vagabond.khung.kiem_thu import thu_tra_lai_app_339, thu_app_gui_fin

from vagabond.khung.kiem_thu import (  # noqa: E402,F401
	thu_tuyen_dung_622, thu_tuyen_dung_625, thu_anh_tuyen_dung_630, thu_hoan_ung_noi_bo_502, thu_nan_gia_dong_618, thu_the_flex_618, thu_dat_ban_301, thu_dat_ban_630, thu_thanh_vien_300, thu_noi_dung_web, thu_dat_ban_web, thu_ra_phantom_303,
	thu_combo_261, thu_can_tru_262, thu_ghi_so_266, thu_su_co_290, thu_luu_duyet_296,
	thu_doi_chieu_app_247, thu_doi_chieu_252, thu_gop_dong_742, thu_tach_dong_1012, thu_dong_bo_227, thu_dong_bo_thong_bao, thu_minvoice_352, thu_go_tay_358, thu_ht_unc_518, thu_gram_bom_252, thu_tk_dich_vu_252, thu_do_chinh_xac_mua_259,
	thu_bang_gia_nhap, thu_minvoice_227, thu_link_thue_227, thu_bao_ve_hddt_225, thu_cong_cu_tang_cloud,
	thu_hang_tang_so_cai, thu_mua_hddt_227, thu_quyen_cong_thuc_498, thu_thue_vnd, thu_tra_truoc_500, thu_cua_thue_243, thu_ton_sau_khoa_1269, thu_kho_tang_243,
	thu_bao_cao_don_nhap,
	thu_bo_doctype, thu_bom_note_va_nut_huong_dan, thu_bom_excel_lich_su_593, thu_bo_sao_ke_469, thu_phan_con_595,
	thu_bo_dem_nen_912,
	thu_bo_dem_giu_913,
	thu_bo_dem_tep_950,
	thu_khoa_van_don_1047,
	thu_toc_do_1053,
	thu_tach_marketing_1101,
	thu_tach_thu_ngan_1217,
	thu_xem_truoc_link_1226,
	thu_ghi_moc_1076, thu_bao_cham_cong_1079, thu_gio_thang_1252,
	thu_bang_mon_1077,
	thu_mo_bang_mon_1047,
	thu_man_treo_913,
	thu_tai_lai_1006,
	thu_goi_gdvh_914, thu_chan_leo_quyen_946,
	thu_giay_bep_929,
	thu_giay_bo_1095,
	thu_so_don_erp_965,
	thu_in_bep_948,
	thu_cham_vip_zalo_914,
	thu_ca_moi_diem, thu_cai_dat_web_va_in_store, thu_card_khong_la_flex, thu_chan_man, thu_chi_loi_qz, thu_chot_ca_tien_mat_296,
	thu_chon_pt_moi_man,
	thu_chon_ncc,
	thu_chon_luong,
	thu_man_danh_sach_hoso,
	thu_cua_ngo, thu_cuon_va_o_tim,
	thu_de_nghi_chi, thu_ttnb_317, thu_anh_chung_1037, thu_ttnb_may_1040, thu_luong_kin_1418, thu_tu_doi_1041, thu_duyet_chi_truoc_871, thu_meta_tru_the_890, thu_brief_thiet_ke_949, thu_kich_ban_video_1288, thu_dat_in_1200, thu_ke_hoach_marketing_954, thu_tim_khach_si_956, thu_giam_gia_app_958, thu_lich_ky_964, thu_dien_giai, thu_dinh_kem_go,
	thu_diem_ban_va_chiem,
	thu_dinh_tuyen_ngan_hang, thu_sepay_mb_247,
	thu_cuoc_ngoai_1340,
	thu_tai_xe_gsm_1369,
	thu_phi_book_app,
	thu_doi_soat_sepay, thu_don_du_lieu, thu_don_huy, thu_don_rac_tep,
	thu_don_dep_db_284,
	thu_don_vi_in_qz,
	thu_ds,
	thu_trang_dat_banh,
	thu_don_web_367,
	thu_giao_viec_609, thu_tin_kho_609,
	thu_ton_don_web_593, thu_giu_ton_web_476,
	thu_nhan_web_532, thu_chu_web_367, thu_web_vue, thu_web_597, thu_zalo_khong_nhom_597, thu_the_pancake_598, thu_nut_web_598, thu_bien_nhan_vue_484, thu_trao_vue_601, thu_trao_vue_603,
	thu_trang_www_532b,
	thu_buoc_hoa_don_mua,
	thu_nghiep_vu_tien,
	thu_chip_man_vagabond,
	thu_cot_huy_kiem_banh,
	thu_dung_lai_hddt,
	thu_duong_app,
	thu_duyet_ycmh,
	thu_dvt_mua,
	thu_dvt_trung_va_huong_dan,
	thu_gac_don_vi,
	thu_gac_thu_ncc,
	thu_duyet_chi,
	thu_ghep_hop_theo_ruot,
	thu_ghi_so_dieu_kien,
	thu_giam_doc_va_giao_dien,
	thu_giao_dien_xuat_huy_va_tro_ly,
	thu_goi_y_ycsx,
	thu_gui_thu,
	thu_hang_tang, thu_tang_tra_truoc_607, thu_uu_dai_hang_607, thu_kho_phu_trach_607, thu_hddt_bu, thu_hddt_cho_xuat, thu_hddt_dung_ngay_527, thu_doi_soat_hddt_ra_527, thu_ma_ke_toan_536, thu_lo_theo_ngay_phieu_540, thu_gsm_lam_tron_543, thu_hach_toan_kho_542, thu_tat_lo_545, thu_go_dat_hang_545, thu_tru_kho_bu_550, thu_gia_von_kiem_ke_547, thu_kiem_ke_472, thu_ngay_ban_573,
	thu_nguyen_tac_man_hinh,
	thu_kho_sap,
	thu_o_cai_dat,
	thu_hoa_don_am, thu_hoa_don_vat, thu_hoan_tien_noi_dung, thu_hoan_ung_v279, thu_hop_dong,
	thu_hop_dong_thu_tien, thu_hop_qua,
	thu_huy_don_nhap, thu_ke_toan_mua,
	thu_in_ngam_va_khong_quan_ton,
	thu_dia_chi_xhd,
	thu_ke_hoach_sx,
	thu_giam_doc_sua_huy,
	thu_kho_rut_tuot,
	thu_kpi,
	thu_khuon_thu_dien_tu,
	thu_khach_tren_don, thu_kho_san_xuat, thu_xuat_kho_them, thu_qr_chuyen_khoan_474, thu_qr_xhd_cfd_push, thu_khoa_va_tim_hang, thu_may_in_qz, thu_kiem_that, thu_lan_nhan, thu_lo_hang, thu_lo_het_han_v406, thu_luat, thu_luat_thanh_toan, thu_ma_bill_va_khop_tien, thu_ma_cap_so, thu_ma_vach, thu_mau_in, thu_mau_in_quay, thu_pnk_so_thuc_nhan_769, thu_ton_ngay_mai, thu_sau_chot_660, thu_refill_nhieu_dot_660,
	thu_loai_chung_tu_dung_chung,
	thu_lech_mot_dong_502,
	thu_minvoice_chung_tu,
	thu_mo_lai_ngay_va_gan_nguoi_ban,
	thu_mua_dich_vu, thu_mua_vu_ngay, thu_mua_vu_dem_1229, thu_dieu_hanh_sales_1229, thu_chay_lai_1099,
	thu_ngay_don_mua,
	thu_ngay_pancake, thu_nhip_pancake_va_tat_web,
	thu_nguoi_ban_va_kiem_kho,
	thu_nhan_banh, thu_nhan_nvl_chon_lo, thu_nha_cung_cap, thu_phantom, thu_phieu_chi_va_cuon,
	thu_nvl_thay_the,
	thu_phieu_hoan_huy,
	thu_phong_moi_to,
	thu_qua_tang_hoa_don,
	thu_quyen_ap, thu_tien_ca, thu_tim_ncc, thu_tinh,
	thu_san_xuat_v402, thu_san_xuat_206,
	thu_tai_khoan_chi_phi,
	thu_san_xuat_v409, thu_viec_can_lam_v410, thu_ho_so_tt_v413, thu_ho_so_tt_v416, thu_ho_so_tt_v445,
	thu_san_xuat_v403,
	thu_sdt_boc,
	thu_ho_so_bo_sung,
	thu_chip_ho_so_tt, thu_phan_bo_app,
	thu_siet_hoan_ung,
	thu_tang_qua,
	thu_ten_mon,
	thu_ten_nguoi_va_tu_khai,
	thu_tep_dinh_kem,
	thu_thanh_toan_nhieu,
	thu_tiec_b2b,
	thu_tk_kho_va_ghi_so,
	thu_tk_nhan_hoan_ung,
	thu_hoan_ung_sao_ke_642,
	thu_ton_chang,
	thu_tra_truoc,
	thu_tra_truoc_hien_tren_app,
	thu_trang_web,
	thu_tro_ly,
	thu_so_tay_554,
	thu_tro_ly_cho_556,
	thu_tem_lenh_560,
	thu_an_toan_mon_928,
	# v1403 chuẩn chung bảo quản, hạn dùng, dị ứng cho mọi bánh (anh Việt 02/01/2027).
	thu_chuan_bao_quan_1403,
	thu_chep_huong_dan_931,
	thu_to_huong_dan_989,
	thu_goi_y_tk_561,
	thu_gom_nhom_565,
	thu_gop_o_ban_hang_914,
	thu_trang_chu_nhanh_pr_b,
	thu_don_treo_mot_nguon,
	thu_thong_ke_ui_nghe_si,
	thu_giao_dien_ui_b,
	thu_cai_dat_568,
	thu_cai_dat_loi_570,
	thu_bo_ao_564,
	thu_mo_khoa_558,
	thu_unc_va_tk_chi, thu_thu_ncc,
	thu_xuat_phuc_vu_ban, thu_stk_ncc_509, thu_phi_giao_510, thu_sua_ma_332, thu_kho_dich_512, thu_tra_ton_513, thu_stk_tai_cho_515, thu_bang_sang_351,
	thu_ux_chi_dot_can_coc,
	thu_vai_cua_hang,
	thu_dat_banh,
	thu_quan_ly_nguoi_dung,
	thu_pickup,
	thu_noi_hoa_don_van_don,
	thu_dong_bo_237,
	thu_keo_chi_co_ma_519,
	thu_dem_that_520,
	thu_v523,
	thu_v524,
	thu_v526,
	thu_tra_truoc_528,
	thu_noi_hd_sau_530,
	thu_so_hd_that_531,
	thu_ban_soan_do_533,
	thu_cong_cu_ds_534, thu_cong_no_ncc, thu_tra_truoc_ncc_551, thu_but_toan_552, thu_thay_the_khong_lo_552, thu_kenh_zalo_562, thu_zalo_nhom_591,
	thu_tien_ich_528,
	thu_staging_257,
	thu_thu_tien,
	thu_cong_no_571,
	thu_gom_phap_nhan_575,
	thu_khop_tay_577,
	thu_goi_nhieu_582,
	thu_tim_kiem_583,
	thu_bien_tap_theo_the_586,
	thu_xhd_khong_mst_456, thu_xhd_dong_bo_khong_de_595,
	thu_uu_dai_web_589,
	thu_bo_phan_583,
	thu_van_don_dieu_chuyen,
	thu_van_don_man_ds,
	thu_viec_can_lam,
	thu_xung_ho,
	thu_tai_khoan_btp_307,
	thu_luoi_do_nhom_307,
	thu_doi_soat_nguon,
	thu_doi_soat_tep,
	thu_doi_soat_mau_579,
	thu_doi_soat_khop_579,
	thu_doi_soat_befood_765,
	thu_doi_soat_thu_641,
	thu_zalo_phat_hanh_585,
	thu_kho_quyen_585,
	thu_gia_von_tam,
	thu_chuoi_tung_don_602,
	thu_tin_zalo_604,
	thu_gom_tin_zalo_817, thu_ban_va_dang_ky_820, thu_mua_ngung_822, thu_hop_tet_1043, thu_qua_tang_1161, thu_so_qua_1179, thu_qua_qr_1218, thu_ho_chieu_1219, thu_hop_tet_vi_phi_1135,
	thu_ahamove_url_608,
	thu_doi_soat_ck_610,
	thu_ten_mien_605,
	thu_zalo_bot_hai_606,
	thu_len_web_606,
	thu_bao_cao_chu_606,
	thu_dat_ban_zalo_611, thu_tin_zalo_613,
	thu_crm_614, thu_crm_dot2_617, thu_crm_danh_sach_sdt_931,
	thu_greensm_612,
	thu_gon_version_619,
	thu_dong_mon_giu_ten_619,
	thu_lien_ket_app_619,
	thu_tin_hao_hut_619,
	thu_chuong_619,
	thu_fbc_620,
	thu_zalo_kich_ban_621,
	thu_thanh_vien_621,
	thu_voucher_tv_623,
	thu_tai_chinh_626,
	thu_tai_chinh_627,
	thu_tin_tai_chinh_628,
	thu_quy_tien_mat_628,
	thu_quy_chot_dau_635,
	thu_ba_ca_bill_quay_628,
	thu_tuyen_dung_631,
	thu_onboard_699,
	thu_onboard_728,
	thu_tien_du_chinh_don_728,
	thu_ho_so_nhan_su_701,
	thu_thu_viec_702,
	thu_chuyen_ho_so_703,
	thu_cham_cong_703,
	thu_nhan_su_706,
	# v997 chức danh trong từng bộ phận (anh Việt 22/12/2026).
	thu_chuc_danh_997,
	# v712 Nhân sự bổ sung: gom cài đặt, xuất Excel, mẫu lịch, báo cáo, phép còn, nhắc quên chấm (anh Việt 03/12/2026).
	thu_nhan_su_them_712,
	# v714 mở đúng màn hồ sơ thanh toán khi mã mới dùng chung dãy với phiếu chi (04/12/2026).
	thu_mo_ho_so_714,
	# v727 giám đốc duyệt hồ sơ APP đã chuyển tiền thì tự ghi nhận Đã thanh toán (anh Việt 07/12/2026).
	thu_tu_ghi_nhan_727,
	# v732 đề xuất món mới, Kế toán duyệt là máy cấp mã (anh Việt 07/12/2026).
	thu_de_xuat_mon_732,
	thu_mon_nhieu_size_1293,
	# v729 Chat tư vấn khách đa kênh (anh Việt duyệt 07/12/2026).
	thu_hop_thu_729,
	thu_tu_noi_771,
	# v745 Quản lý đơn hàng đặt trước (anh Việt 08/12/2026).
	thu_so_don_745,
	thu_don_ve_erp_964,
	thu_pancake_tin_964,
	# v1025 tin Pancake liên kết, story không còn [Tin khác]; danh sách không lặp Bạn:.
	thu_tin_khac_1025,
	thu_ho_so_tiktok_979,
	# v819 Quản lý đơn hàng đặt trước: chip cuộn ngang, hộp Điểm làm đơn web (anh Việt 15/12/2026).
	thu_so_don_chip_819,
	# v952 chip lọc gọn, mỗi bộ lọc một chip bấm mới sổ (anh Việt 22/12/2026).
	thu_loc_gon_952,
	thu_bo_loc_1163,
	thu_loc_nhieu_1168,
	# v1171 xác nhận nhận hàng đếm theo tổng của món (anh Việt chọn 28/12/2026).
	thu_dem_nhan_1171,
	thu_kho_nen_1172,
	thu_phieu_xin_1172,
	# v1184 món máy tính cho bếp nằm sẵn ở màn Lập phiếu điều chuyển (anh Việt 29/12/2026).
	thu_mon_may_tinh_1184,
	# v1032 vòng viền ô gõ nằm đúng khung, ô tìm màn Trợ lý trả lời khách (anh Việt 24/12/2026).
	thu_o_tim_1032,
	# v1087 mọi ô số có dấu ngăn cách, làm ở lõi (anh Việt 27/12/2026).
	thu_o_so_1085,
	# v1048 ô đang gõ không bị thay khi màn vẽ lại, gõ telex không đứt chữ (anh Việt 25/12/2026).
	thu_o_go_giu_1048,
	# v1042 chạy được trên cả nền đang dùng lẫn Frappe, ERPNext mới (25/12/2026).
	thu_nen_moi_1042,
	thu_so_don_sua_828,
	thu_so_don_con_lam_793,
	thu_mot_man_don_hang_1090,
	thu_chong_nham_1090,
	thu_si_van_don_1102,
	thu_si_cong_no_1253, thu_cong_no_cong_ty_1377,
	thu_don_event_gom_1254,
	thu_si_xuat_thieu_1255,
	# v1292 hoá đơn trả ngay một phần, còn lại công nợ, gom được vào phiếu đòi nợ.
	thu_gom_no_hon_hop_1292,
	thu_si_kho_tung_mon_1287,
	thu_khach_si_tach_1287,
	# v747 đơn chat lên thẳng ERP, phiếu đặt mã CHT (anh Việt duyệt 08/12/2026).
	thu_don_chat_erp_747,
	thu_ma_don_vgb_778,
	thu_don_chat_the_751, thu_logo_ngan_hang_794,
	# v749 tin Zalo OA không vào Chat tư vấn khách: chữ ký theo App ID trong tin (anh Việt 08/12/2026).
	thu_zalo_ky_748,
	# v751 thẻ Tạo đơn: ô thiếu viền đỏ, sổ địa chỉ tự gom và nhập từ Pancake, phường tách riêng (anh Việt 08/12/2026).
	thu_tao_don_751,
	# v754 nút Điền từ chat trên thẻ Tạo đơn, ô trợ lý điền viền vàng (anh Việt 08/12/2026).
	thu_dien_tu_chat_754,
	# v757 tin tự động gửi khách gom vào Cài đặt trợ lý, xưng anh/chị, mời đánh giá Google (anh Việt 09/12/2026).
	thu_tin_tu_dong_757,
	thu_tien_chat_757,
	# v759 Sổ địa chỉ giữ địa chỉ trợ lý điền (anh Việt 09/12/2026).
	thu_so_dia_chi_759,
	# v761 form đặt bánh gửi khách tự điền từ Chat tư vấn khách (anh Việt chọn 09/12/2026).
	thu_form_khach_761,
	# v764 Gửi món dạng thẻ có ảnh, hai nút Xem và đặt trên web, Đặt qua tin nhắn (anh Việt duyệt 09/12/2026).
	thu_gui_mon_766,
	thu_dem_nhom_769,
	thu_giam_sat_may_836,
	thu_loi_lap_872,
	# v904 lỗi lặp giãn theo bảng Error Log, kéo XML M-Invoice dừng sớm, sao lưu kho ngoài (anh Việt hỏi 18/12/2026).
	thu_loi_gian_904,
	thu_moi_nguon_xuat_988,
	thu_cache_ai_874,
	# v923 (#885) rà một lần mọi chỗ gọi AI: trần không miễn việc nào, bảng món vào cache, soạn theo nhịp hẹn.
	thu_chan_chi_ai_923,
	# v771 Hoá đơn chưa trừ kho đếm chip và Xuất Excel trên tập đủ (Khải 10/12/2026).
	thu_tru_kho_xuat_du_771,
	# v772 WhatsApp dự phòng cho tin xác nhận đơn web và tin chăm sóc (anh Việt chọn 10/12/2026).
	thu_wa_du_phong_772,
	thu_tang_qua_v714,
	# v914 đợt Món mới: Sales nhắn món mới cho khách VIP qua Zalo cá nhân của tiệm (anh Việt chọn A, 19/12/2026).
	thu_cham_vip_zalo_914,
	thu_tim_cai_dat_721,
	thu_diem_ban_631,
	thu_onepay_633,
	thu_onepay_634,
	thu_onepay_dat_637,
	thu_thiet_ke_rieng_630,
	thu_banh_si_630,
	thu_si_phi_giao_1255,
	thu_gia_si_890,
	thu_de_xuat_gia_si_1257,
	thu_si_ngung_ban_899,
	thu_gop_ma_si_1083,
	thu_them_quan_si_1099,
	thu_ma_ngung_ke_hoach_1133,
	thu_banh_si_thu_769,
	thu_si_lich_770,
	thu_si_ngay_lam_786,
	thu_si_tra_tre_794,
	thu_codex_531,
	thu_dau_trang_636,
	thu_zalo_oa_638,
	thu_thanh_toan_web_638,
	thu_gioi_thieu_638,
	thu_goi_mon_ban_638,
	thu_phieu_mon_1272,
	thu_bien_tap_menu_640,
	thu_so_do_web_643,
	thu_kiem_banh_dung_643,
	thu_zalo_phat_hanh_643,
	thu_uu_dai_ban_643,
	thu_doi_soat_643,
	thu_doi_soat_644,
	thu_banh_web_644,
	# v1092: ảnh món trong app theo ảnh bìa của thẻ Bánh (Hannari sai ảnh trong app).
	thu_anh_mon_theo_web_1092,
	thu_thanh_toan_the_645,
	thu_don_dau_web_645,
	thu_uu_dai_vue_645,
	thu_anh_menu_645,
	thu_don_dau_cai_dat_645,
	# v645 đợt 4: ưu đãi tự động qua Zalo, đền bù, mã của khách tại quầy.
	thu_zalo_uu_dai_645,
	# Codex PR 548 b4b18d5: câu SQL thật của zalo_kich_ban chạy trên sqlite.
	thu_zalo_645_sql,
	# v926: Zalo OA -214 đang xử lý ảnh không báo lỗi; báo cáo tuần có mua sau tin.
	thu_zalo_oa_926,
	# Anh Việt 08/11/2026: mỗi bản deploy phải kèm mục sổ tay.
	thu_so_tay_phien_ban_645,
	# v646 bếp Pastry: Đếm hôm nay chia lặp 10 món khi phiếu chờ duyệt.
	thu_kiem_ke_xoay_646,
	# v1085: phiếu Đếm hôm nay chốt là vào sổ, không chờ duyệt.
	thu_dem_ngay_vao_so_1085,
	thu_dem_chan_ra_ca_1146,
	thu_viec_he_thong_1163,
	thu_dem_banh_ra_ca_1334,
	thu_nut_khoa_1340,
	# v646 Cài đặt tự động hoá: việc máy soạn sẵn, nhịp 15 phút, quá hạn báo một lần.
	thu_viec_tu_dong_646,
	# v653 Dự chi công nợ: đợt trả nhà cung cấp 10 và 20, duyệt cả đợt, máy lập APP.
	thu_du_chi_653,
	# v653 Nhật ký BTP sẵn, Đủ decor (sự cố Tira 18cm), lưu một dòng có khoá.
	thu_nhat_ky_btp_653,
	# v653 WhatsApp đường phụ cho mã xác thực và ưu đãi (Zalo trước).
	thu_whatsapp_653,
	thu_hotline_1334,
	thu_kenh_ma_767,
	# v653 tin Zalo Bánh có sẵn hôm nay kèm ảnh bánh và số lượng.
	thu_banh_co_san_653,
	# v654 tin Bánh có sẵn chỉ gửi khi số bán được đổi (dấu nằm trong sổ tin).
	thu_banh_co_san_654,
	# v653 tự đính hoá đơn nhà cung cấp từ hộp thư hoadon@ (chỉ đọc).
	thu_hoa_don_thu_653,
	# v654 hoá đơn mua vào tự nhận XML, PDF: thư mới nhất trước, thư gửi lại, quét lại.
	thu_hoa_don_thu_654,
	# v654 gọi đúng tên bộ phận Thu mua thay cho tên người trên màn và tin.
	thu_thu_mua_654,
	# v654 Lịch dự chi: dự chi tay, tự xếp theo hạn, tiền khả dụng theo ngày, lịch hằng tháng.
	thu_lich_du_chi_654,
	thu_de_xuat_cong_thuc_656,
	# v662 Bài đăng mạng xã hội: kênh, khung ảnh, trùng giờ, bảng Kiểm, Duyệt có khoá.
	thu_bai_dang_662, thu_bai_dang_664, thu_bai_dang_666, thu_bai_dang_668, thu_bai_dang_670, thu_don_quay_670,
	# v672 Bài đăng: giọng viết, bài mẫu cho AI, Threads tách chuỗi, kênh Sonneto.
	thu_bai_dang_672,
	# v755 ảnh đầu bài lên kênh bị mờ: chặn ảnh hẹp theo từng kênh, gửi nguyên tệp JPEG.
	thu_anh_mo_755,
	# v773 người duyệt sửa nội dung gốc: chữ kênh lệch chặn duyệt, Chép xuống, báo người gửi.
	thu_bai_dang_773,
	# v774 AI soạn chữ bài đăng: kiến thức cùng món, bài mẫu theo bậc, sửa theo góp ý, giọng văn Marketing sửa.
	thu_ai_bai_dang_774,
	# v957 Bài đăng: tiêu đề riêng của bài, hệ thống đoán chủ đề, AI gợi ý tiêu đề.
	thu_goi_y_bai_957,
	# v672 Google: tệp Merchant và trang từng bánh, kênh Google Posts.
	thu_google_672,
	thu_chi_phi_242_674, thu_chi_phi_meta_674, thu_meta_don_that_762, thu_qc_meta_gio_762, thu_tien_chua_chung_tu_675,
	# v805 (#760) bản tin sáng Telegram trên máy chủ ERP, số hội thoại, lượt mua trong lượt 07:13.
	thu_bao_cao_sang_805,
	thu_meta_doc_bu_839,
	# v818 (#760 nền + M01 + M02) cơ hội bán hàng máy tự tìm, màn Hôm nay, chỉ mô phỏng.
	thu_co_hoi_818,
	# v1214 xử lỗi trên màn Hôm nay của giám đốc (anh Việt 29/12/2026).
	thu_loi_man_giam_doc_1214,
	# v1229 Sức khoẻ hệ thống chỉ đưa lên việc cần người làm; địa chỉ "12 Đ." không phải tiền; tên khách Meta.
	thu_suc_khoe_gon_1229,
	thu_grab_lai_829,
	# v830 (#760 M06b) phương án quảng cáo GrabFood dạng nháp, cổng chặn tạo, mô phỏng gửi lệnh.
	thu_grab_qc_830,
	thu_food_app_834,
	# v822 màn Hôm nay của giám đốc (phương án B) và chi phí AI theo việc có trần chi mỗi ngày.
	thu_hom_nay_gd_822,
	# v1310 khối Anh cần quyết chỉ giữ việc tới lượt giám đốc, mỗi việc kèm đề xuất nên làm gì.
	thu_viec_giam_doc_1306,
	# v1200 Kiểm bánh cuối ngày: đếm kín, bánh trong tủ của Sales, nối Nhận bánh, chỉ chỗ lệch.
	thu_kiem_cuoi_ngay_1200, thu_khay_banh_1316,
	# v1249 máy đọc giấy bếp, điền Bếp làm và BTP sẵn.
	thu_giay_bep_so_banh_1249,
	thu_giay_bep_zalo_1251,
	thu_can_ba_lan_1343,
	# v1268 đơn bánh mùa hiện ở Kiểm bánh ngày, BTP âm hiện 0.
	thu_don_mua_1268,
	# v1046 Bốn số lãi trên màn đó (anh Việt chọn cả bốn số 25/12/2026).
	thu_bon_so_lai_1046,
	thu_diem_sang_tuan_1264,
	# v828 Ghi chính thức hàng loạt người thử việc chuyển từ iPOS (anh Việt 16/12/2026).
	thu_tv_ipos_ct_828,
	# #793 Sức khoẻ hệ thống trên Hôm nay của giám đốc: trạng thái, vòng đời sự cố, lượt quét.
	thu_suc_khoe_793,
	# v779 một nguồn phiên bản Graph API của Meta (v21.0 hết hạn 21/01/2027).
	thu_meta_graph_779,
	# v718 gắn sao kê cho bút toán tay và màn Sao kê chưa có chứng từ (anh Việt 04/12/2026).
	thu_sao_ke_but_toan_718,
	# v728 duyệt một nút: tiền đối tác về, duyệt cả loạt, tiền khách trả trước (anh Việt 07/12/2026).
	thu_sao_ke_duyet_728, thu_tra_no_the_925,
	thu_the_banh_tru_giu_719,  # v719 thẻ bánh trừ đơn web đang giữ, đối chiếu đơn Pancake
	# 22/11/2026 chốt chặn tự động và luật ba tầng (#607).
	thu_chot_chan,
	# v689 điểm bán mới hoặc đang tắt chọn được ở mọi nghiệp vụ sau bán (anh Việt 23/11/2026).
	thu_diem_ban_689,
	# v692 bỏ "/banh#" trong mọi link trang đặt bánh: đường sạch /tuyen-dung, /dat-truoc...
	thu_duong_sach_692,
	thu_link_gon_1196,
	thu_dia_nia_theo_co_692,
	# v757 lịch tháng chọn ngày nhận ở Thông tin đơn hàng, mũi tên ở tab Đặt bánh trước.
	thu_lich_thang_757,
	thu_dung_cu_theo_banh_705,
	# v707 sửa lỗi lượt nghiệm thu giao diện mới 02/12/2026 (#631 UI107 chip dạng nút, UI108 tới UI114).
	thu_ui_b_sua_707, thu_cuon_ngang_727, thu_don_quay_727,
	# v708 SEO mùa Giáng sinh: /in-season đổi title theo mùa, sitemap, robots.txt, ba ô SEO ở thẻ Bánh (anh Việt 02/12/2026).
	thu_seo_mua_708,
	# v714 in sẵn nội dung màn In season cho máy tìm kiếm và trợ lý AI, có công tắc ở Cài đặt (anh Việt 04/12/2026).
	thu_in_san_714,
	# v715 in sẵn các màn còn lại của trang đặt bánh; H1, title, description riêng từng trang (anh Việt 04/12/2026).
	thu_in_san_715,
	# v716 IndexNow cho Bing và bộ tự kiểm SEO (anh Việt 04/12/2026).
	thu_indexnow_716,
	# v722 thanh Đang xem và bảng chọn mục thay Vành nghiêng; web không đưa số điện thoại, hỗ trợ qua Zalo OA (anh Việt 05/12/2026).
	thu_menu_muc_722,
	# v980 chia sẻ đúng bánh đang mở, bảng Tìm món toàn trang, bỏ nút Zalo cạnh Thêm vào giỏ (anh Việt 23/12/2026).
	thu_chia_se_tim_mon_980,
	thu_web_het_ban_cu_1171,
	# v725 SEO bánh Giáng sinh: trang /mon có mô tả thật, đường dẫn mục, bánh cùng nhóm; ItemList ở /in-season (06/12/2026).
	thu_seo_noel_725,
	# v784 nút Đặt bánh trên trang /mon mở thẳng đúng bánh (anh Việt 11/12/2026).
	thu_nut_dat_mon_784,
	thu_tang_qua_len_don_709,
	# v750 ô tìm khách trên màn Tính tiền và nút Lưu phiếu tặng quà ở giao diện mới (Felix 08/12/2026).
	thu_tim_khach_luu_tang_qua_750,
	thu_ho_so_khach_quay_989,
	# v991 một mã nhiều hãng: tên hàng nhà cung cấp trên đơn mua, nhận hàng, hoá đơn (anh Việt 23/12/2026).
	thu_ten_hang_ncc_991,
	# v992 chặn tạo mã hàng trùng ở mọi cửa (anh Việt 23/12/2026).
	thu_ma_trung_992,
	# v1004 mỗi loại mã một quy tắc, máy cấp số (anh Việt 24/12/2026).
	thu_quy_tac_ma_1004,
	thu_ma_theo_set_1361,
	thu_combo_tao_don_1365,
	# v1372 chỉ thu ngân, quản lý tính tiền; Ra ca thì màn Tính tiền đăng xuất (anh Việt 01/01/2027).
	thu_cua_tinh_tien_1369,
	# v1013 thông tin mua bao bì, lời dặn, vướng lúc nhận hàng, tổng kết mùa (anh Việt 24/12/2026).
	thu_bao_bi_1013, thu_nen_dat,
	# v1021 xin mua chỉ hiện mã chung; hãng được mua khi đặt, khi nhận (anh Việt 24/12/2026).
	thu_hang_duoc_mua_1017,
	thu_nhan_du_1053,
	# v1356 hoá đơn mua về thì máy nối ngay (anh Việt 01/01/2027).
	thu_tu_noi_1337,
	thu_ghi_so_kiem_ke_1375,
	# v1308 Kho ghi sổ phiếu nhập thì báo riêng người đặt hàng (anh Việt 31/12/2026).
	thu_bao_nguoi_dat_1298,
	# v1026 máy tự xin Kho tổng chuyển nguyên liệu kho bếp còn thiếu (anh Việt 24/12/2026).
	thu_nguyen_lieu_ke_hoach_1026,
	# v1069 phiếu máy xin chuyển chỉ còn món Kho tổng có, món hết sang Thu mua (anh Việt 26/12/2026).
	thu_chuyen_con_hang_1063,
	# v1035 tồn tối thiểu, trần tiền, từ chối trong Gom, xin mua thành chuyển kho (anh Việt 24/12/2026).
	thu_ton_toi_thieu_1019,
	# v994 thống nhất tên, bếp, kho mặc định mã bán thành phẩm (anh Việt 23/12/2026).
	thu_ten_btp_994,
	# v1009 Quầy D1, bếp và kho mặc định thành phẩm, chặn Kho tổng 307 (anh Việt 24/12/2026).
	thu_btp_thanh_pham_1009,
	# v1014 ô chọn mã hàng tìm theo từng chữ, nhận chính tả quen sai (Kế toán báo 24/12/2026).
	thu_tim_mon_1014,
	# v1015 bao bì trong công thức thành phẩm trừ ở kho nhận bánh (anh Việt 24/12/2026).
	thu_bao_bi_sx_1015,
	thu_mang_doi_chuong_1183,
	thu_don_chua_ghi_1183,
	thu_chung_cu_tang_1183,
	# v1134 máy tự ghi sản xuất bánh mỗi đêm (anh Việt 28/12/2026).
	thu_may_ghi_sx_1134, thu_tu_chuyen_nvl_1170, thu_chuyen_ve_quay_1230,
	# v1020 thuế 8% hay 10% và ký hiệu hoá đơn theo ngày (chị Dung 24/12/2026).
	thu_thue_ky_hieu_1020,
	# v1054 thuế đơn mua, phiếu nhập, Gom yêu cầu mua theo ngày (anh Việt 25/12/2026).
	thu_thue_mua_1054,
	# v1142 Gom yêu cầu mua: mỗi kho nhận một đơn mua (Thu mua báo 28/12/2026).
	thu_gom_theo_kho_1142,
	# v1143 đơn vị mua gợi ý, nhắc khi xin số quá nhỏ (anh Việt 28/12/2026).
	thu_don_vi_mua_1143,
	# v1147 phiếu nhập hàng về hai kho không bị đổi về một kho (Thu mua báo 28/12/2026).
	thu_pnk_kho_1147,
	# v1145 soạn sẵn đơn đặt trên sàn trong chi tiết đơn mua.
	thu_dat_san_1145,
	# v1148 hai phiếu xin cùng món cùng kho chung một dòng đơn mua (Thu mua xin 28/12/2026).
	thu_gop_dong_mua_1148,
	# v1164 tên, giá của hàng khác không chạy sang món này; sửa giá, tên hàng trên đơn mua (Thu mua báo 28/12/2026).
	thu_sai_hang_1164,
	# v1183 Nhãn hiệu, Xuất xứ, Quy cách dưới tên món trên đơn mua (anh Việt 29/12/2026).
	thu_dac_diem_hang_1183,
	thu_hang_moi_trung_ten_1193,
	thu_don_mua_1056,
	thu_bo_ho_so_1066,
	thu_thue_bao_gia_1055,
	# v693 đệm 30 giây hai hàm trang khách gọi theo nhịp (sự cố hết trần máy chủ 25/11/2026).
	thu_bo_dem_web_693,
	# v694 nhập kho: hỏi lại dòng chưa đánh dấu Đã đếm (giám đốc chốt 26/11/2026).
	thu_nhap_kho_chua_dem_694,
	# v696 tab In season cho Panettone và Bûche: gộp size, lịch theo loại, sốt chấm (anh Việt 26/11/2026).
	thu_mua_vu_web_693,
	# v697 Kèm theo mỗi bánh chọn ở trình biên tập, Túi Panettone hai ô ảnh, ảnh web nhẹ (anh Việt 27/11/2026).
	thu_kem_theo_697,
	# v697 trần số bánh mỗi ngày nhận và nút Ngưng nhận ngày này cho hàng mùa vụ trên web.
	thu_tran_ngay_697,
	thu_km_qr_698,
	# v687 làm mới token Zalo OA có khoá, nghỉ sau khi bị từ chối (sự cố 22/11/2026).
	thu_zalo_token_687,
	# v657 quy tắc chữ ERP: không gọi tên người, mốc BOM, NCC chỉ được giảm.
	thu_quy_tac_chu_657,
	# v657 máy mở app qua đêm vẫn chạy bản cũ: hỏi số bản máy chủ, tải lại.
	thu_ban_moi_657,
	thu_banner_647,
	# v647 đối soát ShopeeFood báo lệch sai: tiền đúng kỳ, dò lại mỗi giờ.
	thu_tien_ve_dung_ky_647,
	# v647 (anh Việt 10/11/2026): từng bill thẻ/sàn dò ngược trong báo cáo đối tác.
	thu_bill_doi_tac_647,
	# v648 (anh Việt chốt 11/11/2026, phương án C): Hoàn tất món chính, máy tự làm cấp 1, cấp 2 còn thiếu.
	thu_tu_lam_cap_duoi_648,
	thu_xin_kho_tong_655,
	thu_thieu_nvl_650,
	thu_thue_mua_650,
	# v650 (anh Việt cho phép 12/11/2026): dọn dòng 33311 tự thêm trên chứng từ mua cũ.
	thu_bo_thue_cu_650,
	# v648: bill sàn ghi khuyến mại hoặc thực nhận không còn bị báo Lệch tiền sai.
	thu_tien_bill_san_648,
	# v647 tên bàn theo khu (A1, B1, VIP1), in QR bàn đúng branding.
	thu_qr_ban_khu_647,
	# v646 (Minh Vũ 09/11/2026): tham số mẫu Zalo thật, ô Tiền tệ -1124.
	thu_zalo_mau_646,
	# v646 Refill (bếp báo sau vụ Roman 18 đặt xa ngày, anh Việt duyệt 09/11).
	thu_refill_646,
	# v649 đối soát GrabFood: phí quảng cáo không mã, đơn mã dài ngắt dòng (site thật 10/11).
	thu_doi_soat_grab_649,
	thu_doi_soat_grab_651,
	thu_doi_soat_lich_651,
	thu_doi_soat_arc_651,
	# v652 ảnh, mô tả bánh trên tủ ở Biên tập menu (Minh Vũ, anh Việt 12/11).
	thu_banh_menu_652,
	# v652 điểm thành viên trên web, nhân điểm, thể lệ, hoàn điểm (anh Việt 12/11).
	thu_diem_web_652,
	thu_club_658,
	# v658 Vé sự kiện (Tiệc nâng lên) và Vành nghiêng của trang đặt bánh.
	thu_ve_su_kien_658,
	# v667 Đặc biệt tuần này: đợt cuối tuần, luật ngày giao, giờ chốt, số lượng dưới khoá.
	thu_dac_biet_tuan_667, thu_dac_biet_tuan_671, thu_dat_truoc_mai_671, thu_refill_du_don_675, thu_web_don_675, thu_web_bo_refill_723,
	thu_tich_diem_ban_677,
	thu_doi_diem_bill_1114,
	# v678 Chuyển khoản - Shinhan, chuyển khoản ngay tại bàn, tự chốt bill khi tiền về.
	thu_shinhan_o2o_678,
	# v678 dĩa, nĩa tặng kèm chọn một lần cho cả đơn ở trang Thông tin đơn hàng.
	thu_dia_nia_678,
	# v680 mẫu in hoá đơn: bỏ (tiệm chịu ...), in mã GD-, lề ngang, QR nhỏ.
	thu_in_hoa_don_680,
	# v1394 mẫu bill in nhiệt mới: tên xếp ký tự, phông nhúng, các ca huỷ, tạm tính, làm món.
	thu_bill_nhiet_1319,
	# v680 mã chứng từ chung MÃ-yymmdd-nnnnnn từ 01/12/2026.
	thu_ma_chung_tu_680,
	# v681 lời chúc, cờ, thiệp theo từng chiếc bánh và ghi chú chọn nhanh của đơn web.
	thu_chiec_banh_681,
	# v684 ô Phường giao theo phường mới (Nghị quyết 1685, tên theo Pancake).
	thu_phuong_giao_684,
	# v684 biên nhận đơn web mới: thẻ Đơn hàng, Nhận bánh chốt từ ảnh chụp đơn.
	thu_bien_nhan_684,
	# v684 tin Zalo xác nhận đơn web, nút Xem trạng thái đơn hàng.
	thu_xac_nhan_don_684,
	# v668 Gợi ý mua thêm: luật tồn, ghép, xếp hạng, đo, mức giữ tại bếp, bản nháp.
	thu_goi_y_mua_668,
	# v659 tờ chia nhiều cách trả: chỉ đòi ngân hàng phần Chuyển khoản (Loan Anh 14/11, đơn 97492).
	thu_can_ck_dong_chia,
	# v649 màn Lệnh sản xuất: thẻ gọn, câu chặn kiểm kê ghi số phiếu (ảnh anh Việt 11/11).
	# v655 kho phương án B (bếp xin kho tổng, kho giao thực tế) và đối soát OnePay theo số đơn.
	thu_doi_soat_onepay_655,
	thu_lenh_sx_649,
	thu_tru_vo_btp_649,
	thu_dat_truoc_tu_mai_649,
	thu_giu_vo_da_lam_649,
	# v662 tách kênh Tại bàn và Giao, đơn giao của quầy (WEBORDER), khung mã đơn giao.
	thu_don_quay_662,
	# v664 Google Analytics 4 trên trang khách.
	thu_do_luong_ga_664,
	# v666 hoá đơn điều chỉnh của nhà cung cấp trên màn Đối chiếu mua.
	thu_hd_dieu_chinh_666,
	# v1182 hoá đơn mua bị thay thế: một nơi quyết định, xử cả bản nháp đã dựng từ trước.
	thu_hd_thay_the_1182,
	# v667 tiền nộp thừa trả OnePay ở đơn Pancake cũ (Loan Anh, đơn 97790).
	thu_tien_du_onepay_667,
	# v740 khoản OnePay trả thẻ trên web (mã DW...) cho Chuyển lại tiền dư và Đối soát (Loan Anh 08/12).
	thu_tien_du_don_web_740,
	# v673 (chị Dung 18/11/2026): chọn tiền về khi trùng số tiền; cấn trừ hoá đơn phí đối tác theo đối soát.
	thu_chon_tien_ve_673, thu_can_tru_phi_673, thu_hach_toan_ban_1266,
	# v726 tin Zalo Báo điểm Club đang có; mẫu nhắc điểm đủ tham số ma_khach.
	thu_zalo_bao_diem_726,
	# v888 tin Zalo Nhắc sinh nhật sắp tới, không voucher, chạy riêng tin chúc mừng (anh Việt 17/12/2026).
	thu_zalo_nhac_sinh_nhat_888,
	# v928 tin Zalo Đặt sớm hộp Tết Eau de Mùi, một tin mỗi mùa, ngừng từ mùng 1 (anh Việt 21/12/2026).
	thu_zalo_dat_som_tet_928,
	# v1147 tin Zalo Mời thêm ngày sinh nhận quà cho khách từ hạng Voyager, mỗi khách một tin (anh Việt 28/12/2026).
	thu_zalo_them_ngay_sinh_1147,
	# v1271 ba tin cuối có WhatsApp khi Zalo không gửi được (anh Việt 31/12/2026).
	thu_wa_ba_tin_1271,
	# v803 tin cảm ơn báo điểm chỉ gửi người đặt, không gửi số người nhận quà (anh Việt 13/12/2026).
	thu_cam_on_nguoi_dat_803,
	# v727 nhãn đã gỡ không chặn việc lưu ở Biên tập web (anh Việt 07/12/2026).
	thu_nhan_da_go_727,
	# v821 mời khách thêm ngày sinh, tích Zalo nhận quà sinh nhật Club: ô ngày sinh giỏ hàng, banner Mời vào Club (anh Việt 15/12/2026).
	thu_moi_club_821,
	# v879 khối Thông báo vẽ thành thẻ ảnh bánh + nút Đặt bánh có vệt sáng (anh Việt chọn kiểu A 16/12/2026).
	thu_thong_bao_the_879,
	# v731 màu bánh Candle trên web (máy chủ chốt dòng màu) và lịch sử đơn thành viên đọc từ hoá đơn.
	thu_mau_banh_731,
	# v728 in sẵn trang một bánh, một ưu đãi, một vị trí tuyển; chân trang; llms.txt (anh Việt 07/12/2026).
	thu_in_san_728,
	# v728 Blog chuẩn SEO, Marketing tự viết và đăng (anh Việt 07/12/2026).
	thu_blog_728,
	# Trợ lý hiểu "gởi" là "gửi", "mail" là "email" (anh Việt 08/12/2026, câu onboard).
	thu_tro_ly_bien_the,
	thu_moi_nhan_vien_741,
	# v891 nhân viên đăng nhập bằng số điện thoại + mã Zalo; lời mời luôn kèm link khi hồ sơ chưa duyệt (anh Việt 17/12/2026).
	thu_dang_nhap_nv_891,
	# v917 mời nhân viên chỉ bằng số điện thoại, người được mời tự điền Công việc ở tiệm (anh Việt 19/12/2026).
	thu_moi_nv_so_917,
	# v745 tên mô hình AI một nguồn; Sonnet 4.5 đã ngừng (anh Việt 08/12/2026, Hồ sơ ứng viên).
	thu_mo_hinh_ai_745,
	# v746 ô chọn mô hình AI, tự thay khi mô hình bị ngừng (anh Việt 08/12/2026).
	thu_chon_mo_hinh_746,
	# v750 mời nhân viên từ đề xuất onboard đã duyệt, chức vụ cấp quyền, nút Chấm công lớn (anh Việt 08/12/2026).
	thu_moi_nv_onboard_750,
	# v752 Công việc của ca, xong việc mới được Ra ca, điểm tháng (anh Việt 08/12/2026).
	thu_cong_viec_752,
	# v806 (#763) xem lại việc Đã hoàn thành: ai bấm, lúc nào, kể cả qua đêm, theo quyền (anh Việt 14/12/2026).
	thu_viec_da_xong_806,
	# v762 nút Đặt bàn, Khách sỉ, Thành viên không hiện vòng viền thứ hai khi rê chuột.
	thu_nut_dich_vu_762,
	# v764 ô Bếp làm trên màn Kiểm bánh chỉ bên Sales sửa (Loan Anh 09/12/2026).
	thu_quyen_bep_lam_764,
	# v768 chữ ký CQT trên hoá đơn mua, XML kéo từ M-Invoice (kế toán 10/12/2026).
	thu_chu_ky_cqt_768,
	# v777 Gợi ý cho Sales, loại chat, tự điền nháp đơn trong Chat tư vấn khách (anh Việt 10/12/2026).
	thu_goi_y_sales_777,
	# v1219 Nhắn lại khách hỏi dở trong Madeleine (anh Việt 29/12/2026).
	thu_nhac_khach_1215,
	# v780 Lô chi MB: máy kiểm hồ sơ APP, xuất tệp lô, đối chiếu sau chi (anh Việt 10/12/2026).
	thu_lo_chi_780,
	# v780 Sửa đơn ngay trong Chat tư vấn khách, giữ mã đơn (Loan Anh hỏi, anh Việt chọn 1A 10/12/2026).
	thu_sua_don_780,
	# v783 chat khách mới nhắn (chưa xếp loại) nằm đầu danh sách Chat tư vấn khách (anh Việt 11/12/2026).
	thu_thu_tu_chat_783,
	# v784 Lô chi MB phần 2: Gửi BGĐ, UNC cả lô, Chia sẻ UNC (anh Việt 11/12/2026).
	thu_lo_chi_784,
	thu_lo_chi_816,
	# v848 Lô chi: tên ngân hàng có chi nhánh tự khớp danh mục MB, khai tài khoản ngay trên lô (kế toán 16/12/2026).
	thu_lo_chi_848,
	thu_lo_chi_ho_so_976,
	# v1026 Lô chi nhận phiếu trả trước nhà cung cấp, một khoản không chi hai lần (kế toán 24/12/2026).
	thu_lo_chi_tra_truoc_1020,
	# v1303 Lô chi nhận phiếu hoàn tiền khách (kế toán hỏi 31/12/2026, anh Việt: "Lô cũng được").
	thu_lo_chi_hoan_tien_1303,
	# v886 Lô chi: ô UNC cả lô nhận tệp zip UNC của BIZ MBBank (anh Việt 17/12/2026).
	thu_lo_chi_886,
	# v787 Pancake huỷ đơn thì Chat, Quản lý đơn hàng đặt trước, mã QR cùng biết (kiểm thử Sales 11/12/2026).
	thu_huy_don_1149,
	thu_soat_hoan_tien_1239,
	thu_huy_don_chat_787,
	# v788 form khách không mất món, Gửi món không có mã bánh sỉ (kiểm thử Sales 11/12/2026, BL-15, BL-02).
	thu_form_mon_si_788,
	# v789 Gợi ý cho Sales và thẻ Tạo đơn hiểu đúng ý khách (kiểm thử Sales 11/12/2026, BL-01, 03, 04, 06, 07, 08, 12).
	thu_goi_y_dung_y_789,
	# v787 Kế toán duyệt hồ sơ nhân sự, máy tự kiểm hồ sơ lúc điền và tải ảnh (anh Việt 11/12/2026).
	thu_ho_so_tu_kiem_787,
	# v793 danh sách nhân sự theo iPOS: lọc địa điểm, chức vụ, loại; ngày chính thức từ iPOS; ảnh đại diện (anh Việt 12/12/2026).
	thu_nhan_su_ipos_793,
	# v794 nhân sự phần 2: khoá kỳ ngày 2 + tự gửi tệp tính lương, phép iPOS, biến động nhân sự, giám đốc tự duyệt hồ sơ (anh Việt 12/12/2026).
	thu_nhan_su_phan_2_794,
	# v1273 phiếu phạt chỉ ghi lỗi, không trừ tiền, không trừ phép (anh Việt 30/12/2026).
	thu_phieu_phat_1273,
	# v1329 danh sách lỗi và mức gợi ý phiếu phạt sửa ở Cài đặt nhân sự (anh Việt 31/12/2026).
	thu_cai_dat_phieu_phat_1329,
	# v823 Ca phát sinh chuẩn 8 tiếng, không chờ duyệt, nhật ký sửa giờ (anh Việt 15/12/2026).
	thu_cham_cong_823,
	# v876 mạng Wifi điểm làm đổi, ghim lệch, chip Wifi không doạ (Test chấm công 16/12/2026).
	thu_cham_cong_876,
	# v978 lý do chờ xác nhận lượt chấm ghi rõ, bật lại mục đồng ý lỡ tắt (anh Việt 23/12/2026).
	thu_cham_cong_978,
	# v797 đối soát nhà cung cấp: tải tay đã duyệt thôi báo thư chưa về; lượt mỗi giờ nối lại Chuyến đi (chị Dung 12/12/2026).
	thu_doi_soat_tai_tay_795,
	# v839 đối soát: dòng nguồn không nén chữ, ghi chú OnePay chưa có hoá đơn, Đọc lại tệp tải tay lỗi (chị Dung 16/12/2026).
	thu_doi_soat_giao_dien_836,
	thu_chi_the_khac_840,
	# v798 hồ sơ giám đốc không bắt buộc bằng THPT, sơ yếu lý lịch (anh Việt 12/12/2026).
	thu_ho_so_giam_doc_798,
	# v945 tài khoản nhận lương của hồ sơ iPOS báo "TPBank không có trong danh mục" (kế toán 22/12/2026).
	thu_ngan_hang_luong_945,
	# v800 vai riêng VGB - Cài đặt nhân sự (anh Việt 13/12/2026).
	thu_vai_cai_dat_ns_800,
	# v801 quầy thu hộ tiền đơn web cho Sales (anh Việt 13/12/2026).
	thu_thu_ho_quay_801,
	# v802 tin Zalo Việc cần làm, màn Việc được nhắc (anh Việt 13/12/2026, mục 2 Nhắc việc đã giao).
	thu_nhac_viec_802,
	# v807 BC18 Dữ liệu hao hụt nói đúng điều dữ liệu chứng minh (#766, anh Việt 14/12/2026).
	thu_bc18_chinh_xac_807,
	# v808 cà thẻ tại quầy (POS) cho bill còn nợ (#761, anh Việt 14/12/2026).
	thu_thu_no_quay_806,
	# v810 Trợ lý trả lời khách: lý do chờ duyệt, câu muốn đặt, hỏi anh/chị, thẻ món (#774, anh Việt 14/12/2026).
	thu_tro_ly_810,
	# v811 cách thanh toán Trả tại cửa hàng khi có mã giới thiệu nhân viên (anh Việt 14/12/2026).
	thu_tra_tai_cua_hang_808,
	# #762 Xếp lịch: chip Tất cả ở hàng Bộ phận, + Thêm người xem đủ người các bộ phận được phép (anh Việt 14/12/2026).
	thu_xep_lich_tat_ca_762,
	thu_xep_lich_ca_tuan_950,
	thu_tu_lo_lich_953,
	thu_lich_tu_chay_955,
	thu_so_nguoi_bo_phan_976,
	thu_de_xuat_lich_1234,
	thu_loc_chi_nhanh_1300,
	thu_bo_loc_bang_cong_1305,
	thu_bang_cong_ngay_1343,
	thu_lich_moi_quyen_1008,
	thu_tang_ca_957,
	# v1022 chấm công hỏi một câu khi bấm lệch, vào lại nối tiếp ca, 4G cho nhân viên giao hàng (anh Việt chọn 24/12/2026).
	thu_cham_hoi_1022,
	# v1057 nhắc Ra ca riêng trên điện thoại (anh Việt 25/12/2026).
	thu_nhac_ra_ca_1057,
	# v964 màn Mẫu tin Zalo: xem duyệt, gửi thử, tạo mẫu (anh Việt 22/12/2026).
	thu_mau_zalo_964,
	# v811 Trợ lý trả lời khách: tư liệu mới, câu mẫu, học từ Sales, sổ tay chia mục, bộ đề (#774 mục 7, anh Việt 14/12/2026).
	thu_tro_ly_811,
	thu_tro_ly_nho_1131,
	# v1335 skill trả lời khách nạp vào AI của Madeleine, câu gợi ý gọn, bỏ câu cũ (anh Việt 01/01/2027).
	thu_skill_tra_loi_1334,
	thu_skill_xa_xi_1384,
	thu_nguyen_lieu_mon_1384,
	# v1399 Cách nói với khách sửa trên app, rút ý từ tài liệu (anh Việt 02/01/2027).
	thu_cach_noi_1399,
	# v824 phiếu onboard: thời hạn hợp đồng, không thử việc là 100% lương (anh Việt 15/12/2026).
	thu_onboard_824,
	# v888 phiếu onboard: chức danh, giờ chuẩn theo bộ phận, BHXH, thoả thuận thực tập (#793, anh Việt 17/12/2026).
	thu_onboard_888,
	# v835 đơn web ghi khách đến từ đâu, báo cáo BC19 (anh Việt 16/12/2026: đo đơn từ Google).
	thu_nguon_den_835,
	# v838 quản lý duyệt hàng tặng tại quầy trước khi giao (anh Việt 16/12/2026).
	thu_tang_quan_ly_838,
	thu_go_hoa_don_830,
	# v837 phiếu chi trả trước theo khuôn hồ sơ APP (anh Việt duyệt ảnh 16/12/2026).
	thu_tra_truoc_app_837,
	thu_tra_truoc_mot_man_1187,
	thu_tra_truoc_tu_dong_1198,
	thu_ten_tep_phieu_chi_1211,
	thu_giay_de_nghi_tra_truoc_1300,
	# v1329 khuôn chung giấy A4 và chữ ký từng người (anh Việt chốt mẫu 3 ngày 31/12/2026).
	thu_mau_giay_1315,
	thu_ke_toan_loi_839,
	# v868 hoàn cọc khách vào TK cá nhân Giám đốc (anh Việt duyệt ảnh 16/12/2026).
	thu_hoan_coc_851,
	# v870 tin việc qua Zalo riêng từng người, chuông app dự phòng (anh Việt chọn A+B 16/12/2026).
	thu_zalo_rieng_870, thu_nguoi_giu_930, thu_tin_ke_toan_940,
	# v903 nối Zalo riêng bằng link bot gửi, không chép mã (anh Việt chọn 17/12/2026).
	thu_zalo_noi_link_903,
	# v1005 bot Zalo hết hạn mức tháng: tin nhóm sang thông báo đẩy và chuông app.
	thu_han_muc_bot_1005,
	# v858 hồ sơ APP trả trước NCC: gắn hoá đơn đến sau, ngày chi theo sao kê (chị Dung 16/12/2026).
	thu_app_hd_sau_851,
	# v859 Kế hoạch mua hàng bánh theo mùa, nhập công thức từ Excel (Thu mua đề xuất 16/12/2026).
	thu_ke_hoach_mua_859,
	# v880 Chụp trang sổ công thức thành phiếu đề xuất (anh Việt chọn 16/12/2026).
	thu_doc_so_cong_thuc_880,
	# v927 Một mẻ ra được bắt buộc, không tự cộng tổng gram (anh Việt 21/12/2026).
	thu_me_ra_927,
	# v930 Chặn đặt trùng khi nhà cung cấp chưa giao, bộ phận thấy món đã đặt chưa về (anh Việt họp Kho 21/12/2026).
	thu_dat_trung_ncc_930,
	# v916 Luật lõi: gợi ý công thức chỉ nguyên liệu, bán thành phẩm; chữ tắt Bếp; máy nhớ lựa chọn (anh Việt 19/12/2026).
	thu_goi_y_nguyen_lieu_916,
	# v881 Kế hoạch mua hàng: cộng hao sơ chế, nguyên liệu chỉ trừ tồn Kho tổng (giám đốc chốt 16/12/2026).
	thu_ke_hoach_mua_881,
	# v838 sổ Thiết bị và bảo trì: tủ đông, tủ mát, máy lạnh của Kho (anh Việt chọn hướng B 16/12/2026, #804).
	thu_bao_tri_838,
	# v930 Đơn event, tea break có chi tiết gói, Event sắp tới cho bếp (anh Việt chọn hướng A 21/12/2026).
	thu_don_event_930,
	# v1019 Đơn event đợt 2: bánh công ty làm từ món có sẵn, việc các bộ phận, tiền mọi cách trả (anh Việt 24/12/2026).
	thu_don_event_1019,
	thu_bao_tri_tem_889,
	# v926 chi tiết máy hiện đủ Thông tin máy, dòng trống ghi chưa có (anh Việt 21/12/2026).
	thu_thong_tin_may_926,
	thu_may_soan_1287,
	# v930 trái cây tươi (Hàng cân) xin, đặt, nhận, hoá đơn theo kí (anh Việt chọn A 21/12/2026).
	thu_hang_can_930,
	thu_tai_san_ban_giao_889,
	thu_huong_dan_may_1319,
	thu_so_xe_1337,
	# v839 Việc cần làm: người mới, onboard bị trả lại chỉ tới người đề xuất; hồ sơ của bạn (Thu mua báo 16/12/2026).
	thu_viec_dung_nguoi_839,
	# v854 bản tin Có gì mới trong app, việc theo bộ phận, cùng nguồn _phien-ban.md (anh Việt 16/12/2026).
	thu_ban_tin_847,
	# v874 Bạn đồng hành, Đậu tích phước trên màn Chấm công (anh Việt duyệt 16/12/2026, PR 808).
	thu_ban_dong_hanh_874,
	# v896 Pâtisserie University: chương trình học chung, 3 câu mỗi ca, chuỗi ngày (anh Việt chốt 17/12/2026).
	thu_dao_tao_896,
	# v898 quản lý nhập câu hỏi Pâtisserie University trên app; dấu ✓ ✕ một mình nằm giữa ô (anh Việt 18/12/2026).
	thu_pu_soan_898,
	# v877 món không theo dõi tồn có công thức (món nước D1) bán ra trừ thẳng nguyên liệu (Khải, anh Việt 16/12/2026).
	thu_tru_nvl_cong_thuc_877,
	# v883 nhận gộp theo nhà cung cấp, phiếu điều chuyển điền nhanh (anh Việt chọn A, B, C 16/12/2026).
	thu_kho_nhan_chuyen_838,
	# v884 một nguồn giá mua (Bảng giá nhập) và vai Thu mua gom một chỗ (anh Việt chốt 16/12/2026, #825).
	thu_gia_mua_884,
	# v889 Vagabond Atelier Core: app cá nhân bằng tiếng Việt, thử Thu mua (anh Việt giao 17/12/2026, #825).
	thu_atelier_889,
	thu_atelier_890,
	thu_atelier_tim_web_899,
	thu_atelier_900,
	thu_atelier_ai_917,
	thu_atelier_ai_941,
	# v898 Máy gợi ý cấp cho thành phần phiếu đề xuất công thức (anh Việt 18/12/2026).
	thu_goi_y_cap_898,
	# v923 phiếu đề xuất công thức: ghi công thức cho mã BTP có sẵn, chọn mã cấp, Bếp ghi một size (Linh báo 21/12/2026).
	thu_de_xuat_ma_co_san_923,
	# v900 mời nhân viên là máy tự xếp gói theo bộ phận; Quản lý người dùng hiện nhân viên chưa có gói (anh Việt 18/12/2026).
	thu_goi_theo_bo_phan_900,
	# v912 app chậm 15-20 giây: tab In store tính lại bằng việc nền, Pancake lỗi nhớ 10 phút (nhân viên 18/12/2026).
	thu_bo_dem_nen_912,
	thu_bo_dem_giu_913,
	thu_bo_dem_tep_950,
	thu_khoa_van_don_1047,
	thu_toc_do_1053,
	thu_ghi_moc_1076, thu_bao_cham_cong_1079, thu_gio_thang_1252,
	thu_bang_mon_1077,
	thu_mo_bang_mon_1047,
	# v913 màn đứng mãi ở đồng hồ cát khi máy chủ báo lỗi (Test chấm công 20/12/2026).
	thu_man_treo_913,
	# v1006 nút Tải lại trên đầu mọi màn (anh Việt 24/12/2026).
	thu_tai_lai_1006,
	# v914 gói Giám đốc vận hành: vận hành không tài chính, không duyệt chi (anh Việt 19/12/2026).
	thu_goi_gdvh_914,
	# v946 người quản lý người dùng không cấp được quyền giám đốc, không tự thêm quyền (anh Việt 22/12/2026).
	thu_chan_leo_quyen_946,
	# v930 trang theo dõi giao hàng cho khách delivery.thevagabondpatisserie.com (anh Việt 21/12/2026).
	thu_theo_doi_giao_930,
	thu_trang_nhan_su_944,
	# v942 nhân viên giao hàng chỉ mở được đơn của mình (anh Việt 22/12/2026).
	thu_shipper_don_minh_942,
	# v929 In giấy cho bếp: 5 mẫu A4 bếp ghi tay, in ngay từ app (anh Việt 21/12/2026).
	thu_giay_bep_929,
	thu_giay_bo_1095,
	# v965 bỏ hẳn Pancake, sổ đơn ERP (anh Việt 22/12/2026).
	thu_so_don_erp_965,
	# v943 mục hồ sơ Bổ sung trong 30 ngày, nhắc trên màn Chấm công (anh Việt 22/12/2026).
	thu_ho_so_30_ngay_943,
	# v951 trợ lý sổ tay: AI chọn mục, câu gợi ý có nhãn, câu sổ tay còn thiếu (anh Việt 22/12/2026).
	thu_tro_ly_951,
	# v952 mỗi loại thư gửi đi có banner chủ đề riêng (anh Việt duyệt 22/12/2026).
	thu_banner_email_952,
	# v976 rà hồ sơ chờ giám đốc duyệt, một nút duyệt nhóm Nên duyệt (anh Việt 22/12/2026).
	thu_ra_app_976,
	thu_ra_du_chi_1149,
	thu_lo_chi_nhieu_dot_1169,
	thu_lo_chi_tu_xep_1180,
	thu_lo_chi_tk_sao_ke_1181,
	# v1186 phiếu xuất huỷ ghi sổ ngay, bảng hàng huỷ mỗi tuần (anh Việt chọn 29/12/2026).
	thu_xuat_huy_ngay_1186,
	# v977 đối chiếu công nợ với nhà cung cấp, trang supplier (anh Việt 22/12/2026).
	thu_doi_chieu_ncc_977,
	# v1060 Cổng nhà cung cấp: đăng nhập bắt buộc, đơn mua, thanh toán, lịch nghỉ, quà (anh Việt 25/12/2026).
	thu_cong_ncc_1060,
	# v967 bot Zalo hỗ trợ nhân viên: đọc ảnh, trả lời theo sổ tay, chuyển giám đốc (anh Việt 22/12/2026).
	thu_zalo_tro_ly_967,
	thu_in_bep_948,
	# v1010 đơn Pancake cà thẻ tự điền theo mcc, miễn phí giao không cộng phí (anh Việt 24/12/2026).
	thu_the_pancake_1004,
	# v1010 quầy thu hộ đơn Sales lên tay trên Pancake (anh Việt 24/12/2026).
	thu_ho_pancake_1004,
	thu_tien_khach_lay_1024,
	# v1298 nút Khách đã lấy trên thẻ Thu tại quầy (anh Việt 31/12/2026).
	thu_khach_da_lay_1293,
	thu_nham_pt_1307,
	thu_doc_anh_quay_1311,
	thu_con_phai_thu_1004,
	# v1035 máy làm thay ba việc: đính UNC tự ghi nhận, một tin gộp cho giám đốc, đơn mua 0 đ (anh Việt 24/12/2026).
	thu_may_lam_thay_1035,
	# v1059 chat gửi nhanh, thông báo Chat khách cho vai Sales (anh Việt 25/12/2026).
	thu_chat_nhanh_1058,
	thu_nhac_mon_san_1074,
	thu_gop_kenh_1060,
	thu_tim_tin_1345,
	thu_tin_tu_bat_1372,
	thu_khong_sot_tin_1372,
	thu_form_quang_cao_1406,
	thu_zalo_ca_nhan_1066,
	# v1071 rút 6 loại tin máy khỏi nhóm Zalo nội bộ, giữ đơn web (anh Việt 26/12/2026).
	thu_bot_tin_nhom_1071,
	# v1382 nhóm Zalo thôi nhận nhật ký cuối ngày, tin vào chuông app (anh Việt 01/01/2027).
	thu_tat_nhat_ky_1381,
	# v1232 tin Marketing báo đúng người qua app, nhóm Zalo thôi nhận (anh Việt 30/12/2026).
	thu_tin_marketing_1232,
	# v1311 kho story, Dùng lại, đăng tay để gắn sticker (anh Việt 31/12/2026).
	thu_kho_story_1310,
	# v1251 hình designer: tin qua app, giám đốc duyệt trong chat (anh Việt 30/12/2026).
	thu_duyet_hinh_chat_1251,
	thu_chat_ban_phim_1072,
	thu_ten_facebook_1080,
	thu_ten_nguoi_dat_1082,
	thu_nhom_zalo_1082,
	thu_gui_menu_1082,
	thu_hanh_trinh_chat_1082,
	thu_toc_do_chat_1082,
	thu_chu_the_vagabond_1283,
	thu_mot_link_1085,
	thu_the_so_don_1085,
	thu_diem_don_1117,
	thu_khach_tu_lay_1134,
	thu_diem_lay_lich_su_1347,
	thu_lich_su_gan_1371,
	thu_bao_tien_quay_1190,
	thu_bao_ban_1405,
	thu_don_moi_1186,
	thu_can_phan_cong_1159,
	thu_bao_du_tien_1184,
	thu_goi_y_giao_1162,
	thu_trich_tin_1085,
	thu_tep_khach_1087,
	thu_ten_ham_that_1105,
	thu_da_xem_1072,
	# v1073 bánh làm để chụp hình trên Phiếu yêu cầu sản xuất (anh Việt 26/12/2026).
	thu_banh_chup_hinh_1073,
	# v1073 công thức hộp theo mùa ghi được bánh con đã khai ở Định mức (anh Việt chọn 26/12/2026).
	thu_cong_thuc_hop_1073,
	# v1091 in tem hộp bánh lúc nhận bánh (anh Việt chọn 27/12/2026).
	thu_tem_nhan_banh_1091,
	# v1136 hỏi số bằng ô số, dòng báo máy in ở Nhận bánh (anh Việt 28/12/2026).
	thu_hoi_so_1136,
	thu_dieu_chinh_cong_thuc_1086,
	thu_tim_theo_hang_1092,
	# v1101 tách phân hệ Khách hàng và Marketing (anh Việt 27/12/2026).
	thu_tach_marketing_1101,
	thu_tach_thu_ngan_1217,
	thu_phan_quyen_a_1113,
	thu_quyen_bo_phan_1128,
	thu_quyen_vao_b2a,
	thu_quyen_b2b1,
	thu_quyen_bang_gia_tai_san,
	thu_quyen_ncc_no,
	thu_quyen_cn_tang_quy,
	thu_quyen_chi_mua,
	thu_quyen_bon_o,
	thu_quyen_gvt_b2b1b,
	# v1096 web nhận bánh ổ đặt trước tới 31/01, có trần mỗi ngày (anh Việt chọn 27/12/2026).
	thu_dat_xa_web_1096,
	# v1100 menu đặt trước theo tháng, máy soạn, quản lý duyệt (anh Việt chọn 27/12/2026).
	thu_menu_dat_truoc_1100,
	thu_toc_do_1146,
	thu_gio_may_1329,
	# v1116 Chat tư vấn khách: đọc xong là rời Chưa trả lời (anh Việt chọn 27/12/2026).
	thu_doc_la_roi_1116,
	# v1121 xuất hoá đơn cho khách không có mã số thuế (anh Việt 27/12/2026).
	thu_hoa_don_khong_mst_1121,
	# v1127 Đánh giá Google trong phân hệ Khách hàng (anh Việt chọn 27/12/2026).
	thu_danh_gia_google_1124,
	thu_tin_giao_tu_gui_1136,
	thu_tin_giao_web_1141,
	# v1128 nối tiền chuyển khoản không mang mã vào đơn ERP (anh Việt 27/12/2026).
	thu_noi_tien_don_1124,
	thu_tk_rieng_1145,
	# v1132 máy tự ghi sổ đơn Sales hôm trước đã đủ điều kiện (anh Việt chọn 28/12/2026).
	thu_don_hom_truoc_1132,
	thu_bill_quay_cu_1229,
	thu_bill_cu_hom_nay_1271,
	# Hỏi khách xác nhận trước khi giao (anh Việt chọn 28/12/2026).
	thu_hoi_truoc_giao_1142,
	# v1297 Hàng tặng ngay ở màn Tạo đơn (anh Việt 31/12/2026).
	thu_hang_tang_tao_don_1296,
	# v1146 form Sales gửi: khách lên đơn như web, Sales xác nhận mới mời thanh toán (anh Việt 28/12/2026).
	thu_form_cho_xac_nhan_1145,
	thu_link_chi_the_1258,
	thu_bang_tin_1262,
	thu_thong_bao_viec_1330,
	thu_mon_moi_lan_1331,
	thu_mon_moi_web_1334,
	# v1271 logo app theo dịp, số thông báo ở góc biểu tượng app (anh Việt 31/12/2026).
	thu_logo_dip_1271,
	# v1144 Zalo riêng của một nhân viên, chỉ người đó xem được (anh Việt 28/12/2026).
	thu_chat_rieng_1144,
	thu_chuong_tin_1201,
	thu_sonneto_chat_1212,
	thu_chip_hieu_1289,
	# v1220 nhắc sinh nhật nhiều mốc, gợi ý bánh, dừng khi đã đặt (#760 mục 3).
	thu_nhac_sinh_nhat_1220,
	# v1143 ô Chat tư vấn khách tên Madeleine (anh Việt chốt 28/12/2026).
	thu_ten_madeleine_1143,
	# v1150 duyệt xong bấm lùi ra màn đăng nhập (anh Việt 28/12/2026).
	thu_doi_nguoi_1150,
	# v1154 hồ sơ nhà cung cấp chọn tài khoản chi, ví dụ thấu chi (anh Việt 28/12/2026).
	thu_tk_chi_1154,
	# v1186 đơn mua nhận ra hoá đơn nối qua phiếu nhập (Thu mua báo 29/12/2026).
	thu_don_mua_hoa_don_1186,
	# v1192 Zalo của giám đốc: đọc, soạn sẵn, bấm mới gửi, chỉ chủ thấy (anh Việt 29/12/2026).
	thu_zalo_gd_1192,
	# v1222 Zalo của giám đốc: máy tự trả lời nhân viên, gửi tin soạn sẵn (anh Việt 30/12/2026).
	thu_zalo_gd_hen_1222,
	# v1406 gọi người soạn ngay khi có tin nhân viên máy chưa trả lời được (anh Việt 02/01/2027).
	thu_zalo_gd_goi_1405,
	# v1213 Thư của giám đốc: chỉ chủ thấy, chỉ đọc, không lưu thư (anh Việt 29/12/2026).
	thu_thu_gd_1213,
	# v1196 nhắc duyệt đơn nhân sự trong 24 giờ, ghim app không báo đổi máy (anh Việt 29/12/2026).
	thu_nhac_duyet_1196,
	# v1198 in cờ bánh xếp A4 (anh Việt 29/12/2026).
	thu_co_banh_1198,
	# v1250 máy chăm kênh mạng xã hội: bình luận, link đo, số bài, đề xuất tuần (anh Việt chọn 30/12/2026).
	thu_cham_kenh_1240,
	# v1367 câu khách hỏi trong chat thành gợi ý bài (anh Việt chọn 01/01/2027).
	thu_khach_hoi_1364,
	# v1216 thẻ đơn không lặp tên bánh, lời chúc tách chip (anh Việt 30/12/2026).
	thu_the_don_1216,
	# v1227 bánh có sẵn từ Kiểm bánh trong Đơn hàng và Madeleine (anh Việt 30/12/2026).
	thu_tra_banh_1227,
	# v1230 máy soạn thêm cho Sao kê chưa có chứng từ (anh Việt 30/12/2026).
	thu_may_soan_sao_ke_1230,
	thu_may_nhan_tien_ra_1339,
	# v1390 tiền khách chuyển khoản khớp vào hoá đơn còn nợ (kế toán trưởng 02/01/2027).
	thu_khop_cong_no_1390,
	# v1398 máy tự ghi sổ mỗi sáng khoản giám đốc đã duyệt chi (anh Việt chọn 02/01/2027).
	thu_may_ghi_khoan_duyet_1397,
	# v1361 bước chờ Kế toán hiện ở Việc cần làm (anh Việt 01/01/2027).
	thu_viec_ke_toan_1348,
	thu_viec_da_duyet_1373,
	# v1268 đối chiếu sổ phụ ngân hàng (anh Việt 30/12/2026).
	thu_so_phu_1268,
	# #1120 sổ mẫu lỗi chạy được, Claude, Codex và CI cùng đọc.
	thu_mau_loi_1120,
	# #1120 bench báo ca đỏ sớm, vẫn đủ hai lượt mới xanh.
	thu_bench_som_1120,
	# v1296 trang QR bàn và màn Tính tiền ô ảnh (anh Việt 31/12/2026).
	thu_man_ban_hang_1296,
	thu_chong_nham_1309,
	thu_doi_cach_tra_1310,
	# v1331 huỷ tờ nháp thì nhịp sau không lập lại (anh Việt 31/12/2026).
	thu_huy_khong_lap_lai_1331,
	# v1343 món thử R&D đọc từ giấy bếp: lần thử, phiếu xuất nháp.
	thu_mon_thu_1334,
	thu_me_lon_1402,
	thu_app_ngung_1342,
	# v1350 gỡ hẳn Pancake (anh Việt 01/01/2027).
	thu_go_pancake_1338,
	# v1370 bàn tự tính tiền trên điện thoại, chỗ trợ giúp vẽ lại (anh Việt 01/01/2027).
	thu_tu_tinh_tien_1369,
	# v1383 đối soát đối tác: máy tự khớp, tự đọc lại, tự xác nhận (anh Việt 01/01/2027).
	thu_doi_soat_may_tu_lo_1378,
	# v1397 tin Kế toán buổi sáng: ngắn, mỗi việc một tin, nghỉ thứ Bảy, Chủ nhật, lễ (anh Việt 02/01/2027).
	thu_tin_ke_toan_gon_1393,
	# v1401 không phép kiểm nào được giữ hoá đơn lại (anh Việt 02/01/2027).
	thu_xuat_khong_chan_1391,
	# v1401 soát đơn sót hoá đơn đi từ đơn và từ tiền.
	thu_soat_tu_don_1391,
	thu_doi_soat_gmail_1390,
	# v1423 huỷ bán thành phẩm, giấy báo huỷ, chi phí huỷ (anh Việt 02/01/2027).
	thu_huy_btp_1411,
)


from vagabond.khung.kiem_thu import thu_ngung_cap_bu_1132
from vagabond.khung.kiem_thu import thu_quyen_man_1134
from vagabond.khung.kiem_thu import thu_quyen_hieu_luc_1132  # noqa: F401,E402
from vagabond.khung.kiem_thu import thu_man_khach_1367  # noqa: F401,E402
from vagabond.khung.kiem_thu import thu_hoa_hong_may_1380  # noqa: F401,E402
from vagabond.khung.kiem_thu import thu_tran_dong_hd_ban_1414  # noqa: F401,E402


def main():
	im = "-im" in sys.argv
	print("Bộ kiểm thử tầng khung Vagabond")
	print("Ngày cố định trong mọi ca: %s" % nen.HOM_NAY)
	print("")
	return 1 if nen.chay_het(im=im) else 0


if __name__ == "__main__":
	sys.exit(main())
