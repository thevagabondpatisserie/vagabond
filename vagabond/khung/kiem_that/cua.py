"""Cửa chạy bộ kiểm thử tích hợp trên site THỬ (site_config vagabond_bench_thu=1, #793).

	bench --site <site> execute vagabond.khung.kiem_that.cua.chay

hoặc gọi qua API từ Desk. Chỉ giám đốc và System Manager mở được: bộ này
ghi chứng từ thật xuống cơ sở dữ liệu (rồi lùi lại), không phải thứ để mở
cho cả tiệm bấm.

Đọc `nen.py` trước khi thêm ca kiểm mới. Ba lớp bảo vệ dữ liệu thật nằm ở
đó, và ca kiểm nào tự ý gọi `frappe.db.commit` là phá cả ba lớp.
"""

import frappe

from vagabond.khung.kiem_that import nen
from vagabond.khung.kiem_that import cach_ly_thuan as clt

# Nạp các mô đun ca kiểm. Thêm bộ ca mới thì thêm tên vào đây, giống cách
# `khung/kiem_thu/chay.py` làm.
from vagabond.khung.kiem_that import thu_cong_no_ncc
from vagabond.khung.kiem_that import thu_luu_duyet_296
from vagabond.khung.kiem_that import thu_thu_ncc
from vagabond.khung.kiem_that import thu_su_co_290
from vagabond.khung.kiem_that import thu_chot_ca_296
from vagabond.khung.kiem_that import thu_combo_261  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_can_tru_262  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_bo_sao_ke_595
from vagabond.khung.kiem_that import thu_doi_chieu_app_247  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_sepay_mb_247  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_chip_app_263  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_hang_tang_kho_243  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_cua_thue_243  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_thue_vnd_225  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_dong_bo_237  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_don_huy  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_sinh_lai_523  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_ccdc_dung_ngay_524  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_hach_toan_526  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_noi_hd_sau_530  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_so_hd_that_531  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_tra_truoc_ncc_551  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_thay_the_khong_lo_552  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_kenh_zalo_562  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_ghim_565  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_ma_ke_toan_389  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_phieu_thu_unc_534  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_khop_tay_gop_571  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_gom_phap_nhan_576  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_khop_tay_577  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_doi_soat_vendor_579  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_tim_kiem_583  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_bo_phan_583  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_kho_quyen_585  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_bao_ve_hddt_225  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_link_thue_227  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_mua_hddt_227  # noqa: F401,E402
from vagabond.khung.kiem_that import he_so_252  # noqa: F401,E402
from vagabond.khung.kiem_that import he_so_nguon_252  # noqa: F401,E402
from vagabond.khung.kiem_that import gram_bom_252  # noqa: F401,E402
from vagabond.khung.kiem_that import dong_bo_227  # noqa: F401,E402
from vagabond.khung.kiem_that import tai_khoan_dich_vu_252  # noqa: F401,E402
from vagabond.khung.kiem_that import do_chinh_xac_mua_259  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_chia_phieu_618  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_gop_dong_742  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_tach_dong_1012  # noqa: F401,E402
from vagabond.khung.kiem_that import quy_cach_252  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_hang_tang_227  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_tang_qua_v714  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_tra_truoc_khach_607  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_hoan_coc_851  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_crm_614  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_crm_dot2_617  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_dong_mon_619  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_the_pancake_1004  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_ho_pancake_1004  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_con_phai_thu_1004  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_ho_so_tt_v445  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_san_xuat_206  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_tai_khoan_chi_phi  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_ma_cap_so  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_ma_chung_tu_680  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_mau_in  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_nhan_nvl  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_kiem_banh_document  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_ton_don_web_593  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_nhap_kho  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_lo_theo_ngay_540  # noqa: F401,E402
from vagabond.khung.kiem_that import gsm_lam_tron_543  # noqa: F401,E402
from vagabond.khung.kiem_that import tat_lo_545  # noqa: F401,E402
from vagabond.khung.kiem_that import kiem_ke_472  # noqa: F401,E402
from vagabond.khung.kiem_that import gia_von_kiem_ke_547  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_ngay_ban_573  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_hach_toan_kho_542  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_hach_toan_ban_1266  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_tru_kho_bu_550  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_tru_nvl_cong_thuc_877  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_tai_chinh_626  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_quy_tien_mat_628  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_dem_hang_ngay_628  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_tra_thieu_639  # noqa: F401,E402

QUYEN = ("System Manager", "Giám đốc", "AP Giám đốc")


def _chan():
	if not set(frappe.get_roles()) & set(QUYEN):
		frappe.throw("Chỉ giám đốc hoặc quản trị hệ thống mới chạy được bộ "
			"kiểm thử tích hợp, vì nó ghi chứng từ thử xuống cơ sở dữ liệu.")
	# #793 P0 (anh Việt 15/12/2026): chỉ chạy trên môi trường thử với dữ liệu giả.
	# Chặn TRƯỚC lần ghi đầu tiên khi site chưa được đánh dấu là site thử.
	duoc, ly_do = clt.moi_truong_thu(frappe.conf)
	if not duoc:
		frappe.throw(ly_do)


@frappe.whitelist()
def chay(im=1):
	"""Chạy hết ca kiểm tích hợp. Trả về bảng kết quả, không sửa gì lâu dài.

	`im=1` chỉ trả về ca hỏng. `im=0` trả về cả ca đạt.

	Đọc kỹ hai khoá `chung_tu_con_sot` và `so_luong_lech` trong kết quả:
	chúng phải RỖNG. Không rỗng nghĩa là điểm lưu đã không lùi hết và có
	chứng từ thử nằm lại trong sổ thật, phải đi dọn ngay.
	"""
	_chan()
	kq = nen.chay_het(im=int(im or 0))
	if not kq["sach"]:
		# Frappe app.sync_database tự commit khi POST kết thúc bình thường.
		# Báo lỗi ra ngoài để request rollback, không trả sach=0 rồi commit
		# phần chứng từ thử còn sống khi điểm lưu đã hỏng.
		frappe.throw("Khung kiểm không hoàn nguyên được dữ liệu; dừng lượt kiểm. "
			+ frappe.as_json(kq))
	return kq

from vagabond.khung.kiem_that import thu_phan_bo_app  # noqa: F401,E402

from vagabond.khung.kiem_that import thu_phantom_303  # noqa: F401,E402

from vagabond.khung.kiem_that import thu_tai_khoan_btp_307  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_ttnb_317  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_anh_chung_1037  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_ttnb_may_1040  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_luong_kin_1418  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_tu_doi_1041  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_xuat_phuc_vu_ban_507  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_kho_dich_512  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_bang_sang_351  # noqa: F401,E402

from vagabond.khung.kiem_that import thu_tra_lai_app_339
from vagabond.khung.kiem_that import thu_chu_web_367  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_don_web_367  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_chuoi_tung_don_602  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_thiet_ke_rieng_630  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_banh_si_630  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_don_chat_erp_747  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_ma_don_vgb_778  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_don_chat_the_751  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_sua_don_780  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_form_khach_761  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_goi_y_sales_777  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_nhac_khach_1215  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_thu_tu_chat_783  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_onepay_633  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_onepay_dat_637  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_thanh_toan_web_638  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_gioi_thieu_638  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_goi_mon_ban_638  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_phieu_mon_1272  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_cua_tinh_tien_1369  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_so_do_web_643  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_uu_dai_ban_643  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_doi_soat_643  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_doi_soat_644  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_banh_web_644  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_tu_lam_cap_duoi_648  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_tru_vo_btp_649  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_quyen_bep_lam_764  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_thue_mua_hai_lan_650  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_hd_dieu_chinh_666  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_hd_thay_the_1182  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_tien_du_onepay_667  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_tien_du_don_web_740  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_zalo_tin_da_bo_687  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_don_quay_670  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_tin_tai_xe_huy_727  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_dac_biet_tuan_671  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_chi_phi_674  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_chi_the_khac_840  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_can_tru_phi_673  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_noi_sao_ke_675  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_lich_du_chi_654  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_du_chi_711  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_ra_du_chi_1149  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_de_xuat_cong_thuc_656  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_doc_so_cong_thuc_880  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_goi_y_nguyen_lieu_916  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_an_toan_mon_928  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_chuan_bao_quan_1403  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_goi_y_cap_898  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_giay_bep_929  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_in_bep_948  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_de_xuat_ma_co_san_923  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_de_xuat_mon_732  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_mon_nhieu_size_1293  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_onboard_699  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_ho_so_nhan_su_701  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_moi_nhan_vien_741  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_goi_gdvh_914  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_chan_leo_quyen_946  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_phan_quyen_a_1113  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_quyen_hieu_luc  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_quyen_bo_phan_1128  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_moi_nv_onboard_750  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_thu_viec_702  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_cham_cong_703  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_chu_ky_cqt_768  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_viec_dung_nguoi_839  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_dem_nhom_769  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_giam_sat_may_836  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_tu_noi_771  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_hang_can_930  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_cong_viec_752  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_viec_da_xong_806  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_nhan_su_them_712  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_mua_vu_web_693  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_qua_tang_1161  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_so_qua_1179  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_qua_qr_1218  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_ho_chieu_1219  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_seo_mua_708  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_in_san_714  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_indexnow_716  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_in_san_728  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_blog_728  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_goi_y_bai_957  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_link_gon_1196  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_bao_cao_sang_808  # noqa: F401,E402
# v818 (#760 nền + M01 + M02): quét cơ hội bán hàng trên doctype thật, chống trùng, tự đóng.
from vagabond.khung.kiem_that import thu_co_hoi_818  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_grab_lai_829  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_grab_qc_830  # noqa: F401,E402
# v822 sổ chi phí AI trên doctype thật, quyền màn Hôm nay của giám đốc với vai thật.
from vagabond.khung.kiem_that import thu_hom_nay_gd_822  # noqa: F401,E402
# v923 (#885) bản vá bật Trần chi AI mặc định, cổng trần đọc Cài đặt thật.
from vagabond.khung.kiem_that import thu_tran_ai_923  # noqa: F401,E402
# #793 Sức khoẻ hệ thống: sự cố trên doctype thật, nguồn đọc bảng thật, quyền Đã xem.
from vagabond.khung.kiem_that import thu_suc_khoe_793  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_sao_ke_but_toan_718  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_the_banh_tru_giu_719  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_tu_ghi_nhan_727  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_sao_ke_duyet_728  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_tra_no_the_925  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_may_soan_sao_ke_1230  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_may_nhan_tien_ra_1339  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_khop_cong_no_1390  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_viec_ke_toan_1348  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_may_ghi_khoan_duyet_1397  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_viec_da_duyet_1373  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_lich_su_don_731  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_meta_don_that_762  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_lo_chi_780  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_lo_chi_816  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_lo_chi_848  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_lo_chi_886  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_lo_chi_tra_truoc_1020  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_lo_chi_hoan_tien_1303  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_nhan_su_ipos_793  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_nhan_su_phan_2_794  # noqa: F401,E402
# v1273 phiếu phạt chỉ ghi lỗi: quyền theo bộ phận, nhân viên xem của mình.
from vagabond.khung.kiem_that import thu_phieu_phat_1273  # noqa: F401,E402
# v1329 cài đặt phiếu phạt: lưu, khoá bản, quyền.
from vagabond.khung.kiem_that import thu_cai_dat_phieu_phat_1329  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_cham_cong_823  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_vai_cai_dat_ns_800  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_thu_ho_quay_801  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_nhac_viec_802  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_thu_no_quay_806  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_xep_lich_tat_ca_762  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_xep_lich_ca_tuan_950  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_tu_lo_lich_953  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_lich_tu_chay_955  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_de_xuat_lich_1234  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_so_nguoi_bo_phan_976  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_tang_ca_957  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_cham_hoi_1022  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_nhac_ra_ca_1057  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_mau_zalo_964  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_cau_mau_tro_ly_816  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_gom_tin_zalo_817  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_han_muc_bot_1005  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_tv_ipos_ct_828  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_tang_quan_ly_838  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_chung_cu_tang_1183  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_cham_vip_zalo_914  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_ke_hoach_mua_859  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_ke_hoach_mua_881  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_bao_tri_838  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_bao_tri_tem_889  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_tai_san_ban_giao_889  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_so_xe_1337  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_duyet_chi_truoc_871  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_meta_tru_the_890  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_brief_thiet_ke_949  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_kich_ban_video_1288  # noqa: F401,E402
# v1251 giám đốc duyệt hình trong chat: vai máy, đúng bản, khoá quyền.
from vagabond.khung.kiem_that import thu_duyet_hinh_chat_1251  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_ke_hoach_marketing_954  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_lich_ky_964  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_tim_khach_si_956  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_giam_gia_app_958  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_don_event_930  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_don_event_1019  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_ban_dong_hanh_874  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_dao_tao_896  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_kho_nhan_chuyen_838  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_nhan_du_1053  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_bao_nguoi_dat_1298  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_tu_noi_1337  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_ghi_so_kiem_ke_1375  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_gia_mua_884  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_atelier_889  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_atelier_ai_917  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_atelier_ai_941  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_gia_si_890  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_de_xuat_gia_si_1257  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_si_ngung_ban_899  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_dang_nhap_nv_891  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_banner_email_952  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_moi_nv_so_917  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_dat_trung_930  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_trang_nhan_su_944  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_shipper_don_minh_942  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_don_hang_van_don_1090  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_chong_nham_1090  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_cuoc_ngoai_1340  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_tai_xe_gsm_1369  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_si_van_don_1102  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_si_cong_no_1253  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_cong_no_cong_ty_1377  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_may_lo_nhap_kho_1385  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_kiem_ke_cua_hang_1421  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_don_event_gom_1254  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_si_xuat_thieu_1255  # noqa: F401,E402
# v1287 đơn sỉ mỗi món trừ đúng kho của nó, hoá đơn đứng tên công ty trong sổ của khách.
from vagabond.khung.kiem_that import thu_si_kho_tung_mon_1287  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_khach_si_tach_1287  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_si_phi_giao_1255  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_dieu_chuyen_1102  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_ho_so_30_ngay_943  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_tro_ly_951  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_don_ve_erp_964  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_ra_app_976  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_doi_chieu_ncc_977  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_cong_ncc_1060  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_so_don_erp_965  # noqa: F401,E402
# v1350 gỡ hẳn Pancake: bản vá, chép đơn cũ, bàn giao.
from vagabond.khung.kiem_that import thu_go_pancake_1338  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_noi_tien_don_1124  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_tk_rieng_1145  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_huy_don_1149  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_soat_hoan_tien_1239  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_zalo_tro_ly_967  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_ho_so_khach_quay_989  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_ten_hang_ncc_991  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_sai_hang_1164  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_dac_diem_hang_1183  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_hang_moi_trung_ten_1193  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_ma_trung_992  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_quy_tac_ma_1004  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_ma_theo_set_1361  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_combo_tao_don_1365  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_bao_bi_1013  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_nen_dat  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_hang_duoc_mua_1017  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_tu_chuyen_nvl_1026  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_ton_toi_thieu_1019  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_ten_btp_994  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_btp_thanh_pham_1009  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_tim_mon_1014  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_bao_bi_sx_1015  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_thue_ky_hieu_1020  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_thue_mua_1054  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_don_mua_1056  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_bo_ho_so_1066  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_chuc_danh_997  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_may_lam_thay_1035  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_huy_mua_lai_1045  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_gom_theo_kho_1142  # noqa: F401,E402
# v1143 đơn vị mua gợi ý, đơn từ Gom ghi theo quy cách.
from vagabond.khung.kiem_that import thu_don_vi_mua_1143  # noqa: F401,E402
# v1147 bản vá tắt đoạn tự điền kho trên phiếu nhập.
from vagabond.khung.kiem_that import thu_pnk_kho_1147  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_dat_san_1145  # noqa: F401,E402
# v1148 một dòng đơn mua cho hai phiếu xin: đã đặt, đã nhận của từng phiếu.
from vagabond.khung.kiem_that import thu_gop_dong_mua_1148  # noqa: F401,E402
# v1046 Bốn số lãi: hoá đơn bán, công thức, hoá đơn lương, sổ cái thấu chi thật.
from vagabond.khung.kiem_that import thu_bon_so_lai_1046  # noqa: F401,E402
# Điểm sáng trong tuần: hoá đơn, khách quen, phiếu giao, tin Sales, việc ca, đánh giá trên bảng thật.
from vagabond.khung.kiem_that import thu_diem_sang_tuan_1264  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_khoa_van_don_1047  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_ghi_moc_1076  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_thue_bao_gia_1055  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_chuyen_con_hang_1063  # noqa: F401,E402
# v1059 chuông Chat khách, công ty hay xuất hoá đơn của khách.
from vagabond.khung.kiem_that import thu_chat_cong_ty_1058  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_gop_kenh_1060  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_tim_tin_1345  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_tin_tu_bat_1372  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_khong_sot_tin_1372  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_form_quang_cao_1406  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_zalo_ca_nhan_1066  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_bot_tin_nhom_1071  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_tat_nhat_ky_1381  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_chuong_rieng_1183  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_da_xem_1072  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_banh_chup_hinh_1073  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_cong_thuc_hop_1073  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_dieu_chinh_cong_thuc_1086  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_tim_theo_hang_1092  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_nhac_mon_san_1074  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_bao_cham_cong_1079  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_gio_thang_1252  # noqa: F401,E402
# v1082 nhóm chat Zalo, tên người đặt, menu bánh đang có.
from vagabond.khung.kiem_that import thu_chat_1082  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_dem_ngay_vao_so_1085  # noqa: F401,E402
# v1146 chưa đếm 10 món thì chưa Ra ca.
from vagabond.khung.kiem_that import thu_dem_chan_ra_ca_1146  # noqa: F401,E402
# v1163 việc trên hệ thống trước khi Ra ca.
from vagabond.khung.kiem_that import thu_viec_he_thong_1163  # noqa: F401,E402
# v1334 đếm bánh cuối ngày giữ Ra ca.
from vagabond.khung.kiem_that import thu_dem_banh_ra_ca_1334  # noqa: F401,E402
# v1351 việc nào cũng có nút Khoá Ra ca, Chỉ nhắc, Tắt; gửi giấy bếp.
from vagabond.khung.kiem_that import thu_nut_khoa_1340  # noqa: F401,E402
# v1083 gộp mã bánh sỉ về mã bánh lẻ.
from vagabond.khung.kiem_that import thu_gop_ma_si_1083  # noqa: F401,E402
# v1091 nhận bánh và in tem hộp.
from vagabond.khung.kiem_that import thu_tem_nhan_banh_1091  # noqa: F401,E402
# v1085 trả thẻ OnePay cho đơn trong sổ đơn ERP, một link cho cả đơn.
from vagabond.khung.kiem_that import thu_the_so_don_1085  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_diem_don_1117  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_khach_tu_lay_1134  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_diem_lay_lich_su_1347  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_trich_tin_1085  # noqa: F401,E402
# v1093 gửi ảnh, video, tài liệu cho khách; app xoá sau 30 ngày.
from vagabond.khung.kiem_that import thu_tep_khach_1087  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_dat_xa_web_1096  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_menu_dat_truoc_1100  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_don_hom_truoc_1132  # noqa: F401,E402
# v1229 bill quầy ngày cũ đủ điều kiện máy tự ghi sổ, sổ cái và tiền mặt nộp quỹ.
from vagabond.khung.kiem_that import thu_bill_quay_cu_1229  # noqa: F401,E402
# v1144 Zalo riêng chỉ chủ số Zalo xem: hook quyền, mã hoá, cửa màn chat trên bảng thật.
from vagabond.khung.kiem_that import thu_chat_rieng_1144  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_toc_do_1146  # noqa: F401,E402
# v1114 đổi điểm tích lũy trên bill Tạm tính (Order QR), bill tạm tính ngày trước.
from vagabond.khung.kiem_that import thu_doi_diem_bill_1114  # noqa: F401,E402
# v1110 nút Thêm quán sỉ, giấy phép kinh doanh của quán: quyền thật, hook phiếu đăng ký.
from vagabond.khung.kiem_that import thu_them_quan_si_1099  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_chay_lai_1099  # noqa: F401,E402
# v1127 đánh giá Google: doctype thật, đọc nhiều trang, gửi không đè, mã kết nối không mất.
from vagabond.khung.kiem_that import thu_danh_gia_google_1124  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_hinh_xem_truoc_cu_1334  # noqa: F401,E402
# v1250 bình luận mạng xã hội, số của bài, đề xuất tuần trên bảng thật.
from vagabond.khung.kiem_that import thu_binh_luan_1240  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_khach_hoi_1364  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_quyen_vao_b2a  # noqa: F401,E402
# v1133 kế hoạch sản xuất: mã đã gộp, đã tắt trên phiếu yêu cầu cũ không làm hỏng cả phiếu.
from vagabond.khung.kiem_that import thu_ma_ngung_ke_hoach_1133  # noqa: F401,E402
# v1134 máy tự ghi sản xuất bánh mỗi đêm.
from vagabond.khung.kiem_that import thu_may_ghi_sx_1134  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_tu_chuyen_nvl_1170  # noqa: F401,E402
# v1135 hộp Tết: phí giao từ 5 hộp qua đúng cửa tạo đơn, thẻ vị có hình, bản vá chạy thật.
from vagabond.khung.kiem_that import thu_hop_tet_vi_phi_1135  # noqa: F401,E402
# B2b.1 cửa đọc theo bảng cho Báo cáo, Danh mục.
from vagabond.khung.kiem_that import thu_quyen_b2b1  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_tin_giao_tu_gui_1136  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_tin_giao_web_1141  # noqa: F401,E402
# Xác nhận trước khi giao: lịch hỏi, khách bấm, hai màn cùng đọc một nguồn.
from vagabond.khung.kiem_that import thu_hoi_truoc_giao_1142  # noqa: F401,E402
# v1150 đổi tạm người trong lượt gọi không làm văng phiên đăng nhập.
from vagabond.khung.kiem_that import thu_doi_nguoi_1150  # noqa: F401,E402
# v1154 hồ sơ nhà cung cấp chi từ tài khoản kế toán chọn (thấu chi): Có đúng tài khoản đã chọn.
from vagabond.khung.kiem_that import thu_tk_chi_1154  # noqa: F401,E402
# v1187 phiếu trả trước trên màn hồ sơ: đính UNC trước duyệt, đổi tài khoản chi, nhận, ký lại, ghi sổ đúng Nợ/Có.
from vagabond.khung.kiem_that import thu_tra_truoc_mot_man_1187  # noqa: F401,E402
# v1198 phiếu trả trước tự ghi sổ khi giám đốc duyệt, thư báo nhà cung cấp: đúng Nợ/Có, cổng chặn, lùi khi không nối được.
from vagabond.khung.kiem_that import thu_tra_truoc_tu_dong_1198  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_can_phan_cong_1159  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_bao_tien_quay_1190  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_hai_ma_bill_1190  # noqa: F401,E402
# v1408 bàn gọi báo điện thoại người trong ca, không vào nhóm Zalo.
from vagabond.khung.kiem_that import thu_bao_ban_1405  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_bao_du_tien_1184  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_goi_y_giao_1162  # noqa: F401,E402
# v1168 bộ lọc đã lưu (riêng, dùng chung), bản vá gieo bộ chung, bộ lọc mới của Chat tư vấn khách.
from vagabond.khung.kiem_that import thu_loc_nhieu_1168  # noqa: F401,E402
# v1172 nhập, xuất, điều chuyển kho: yêu cầu giao một phần, giao bù, gửi hai lần, hàng đã kiểm kê.
from vagabond.khung.kiem_that import thu_kho_nen_1172  # noqa: F401,E402
# v1184 món máy tính cho bếp nằm sẵn ở màn Lập phiếu điều chuyển, ghi sổ tự nối phiếu.
from vagabond.khung.kiem_that import thu_mon_may_tinh_1184  # noqa: F401,E402
# v1186 đơn mới không bị sót: giờ đặt, nhãn Chưa xem, tìm nhiều mã.
from vagabond.khung.kiem_that import thu_don_moi_1186  # noqa: F401,E402
# v1186 đơn mua nhận ra hoá đơn nối qua phiếu nhập.
from vagabond.khung.kiem_that import thu_don_mua_hoa_don_1186  # noqa: F401,E402
# v1192 Zalo của giám đốc: bảng thật, quyền, mã hoá, đọc tới gửi.
from vagabond.khung.kiem_that import thu_zalo_gd_1192  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_zalo_gd_hen_1222  # noqa: F401,E402
# v1406 gọi người soạn ngay: ô mới, mã mã hoá, gọi một lần.
from vagabond.khung.kiem_that import thu_zalo_gd_goi_1405  # noqa: F401,E402
# v1213 Thư của giám đốc: Cài đặt thật, mật khẩu mã hoá, quyền.
from vagabond.khung.kiem_that import thu_thu_gd_1213  # noqa: F401,E402
# v1200 đặt in: báo giá, Thu mua duyệt giá, in lại, nối đơn mua, chỉ xem hoá đơn.
from vagabond.khung.kiem_that import thu_dat_in_1200  # noqa: F401,E402
# v1200 Kiểm bánh cuối ngày: đếm quầy và tủ Sales, nối Nhận bánh, chốt sang ngày mai.
from vagabond.khung.kiem_that import thu_kiem_cuoi_ngay_1200  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_khay_banh_1316  # noqa: F401,E402
# v1249 máy đọc giấy bếp: ghi Bếp làm, cộng BTP sẵn một lần, quyền từng ô.
from vagabond.khung.kiem_that import thu_giay_bep_so_banh_1249  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_giay_bep_zalo_1251  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_don_mua_1268  # noqa: F401,E402
# v1196 nhắc duyệt đơn nhân sự, nhận lại máy sau khi ghim app.
from vagabond.khung.kiem_that import thu_nhac_duyet_1196  # noqa: F401,E402
# v1198 in cờ bánh: đọc vận đơn, nhớ màu, chặn người ngoài Bán hàng.
from vagabond.khung.kiem_that import thu_co_banh_1198  # noqa: F401,E402
# v1212 tin Facebook, Instagram của Sonneto về Madeleine.
from vagabond.khung.kiem_that import thu_sonneto_chat_1212  # noqa: F401,E402
# v1220 nhắc sinh nhật: dừng khi đã đặt qua mọi kênh, mô phỏng không gửi, gợi ý bánh.
from vagabond.khung.kiem_that import thu_nhac_sinh_nhat_1220  # noqa: F401,E402
# v1211 tên tệp phiếu chi, ngày ghi sổ phiếu trả trước, việc chờ chuyển tiền.
from vagabond.khung.kiem_that import thu_ten_tep_phieu_chi_1211  # noqa: F401,E402
# v1300 giấy đề nghị thanh toán của phiếu trả trước.
from vagabond.khung.kiem_that import thu_giay_de_nghi_tra_truoc_1300  # noqa: F401,E402
# v1329 khuôn chung giấy A4 và chữ ký từng người.
from vagabond.khung.kiem_that import thu_mau_giay_1315  # noqa: F401,E402
# v1227 tra bánh có sẵn từ Kiểm bánh cho Đơn hàng, Madeleine.
from vagabond.khung.kiem_that import thu_tra_banh_1227  # noqa: F401,E402
# v1230 máy tự chuyển nguyên liệu món pha tại quầy về kho quầy mỗi đêm.
from vagabond.khung.kiem_that import thu_chuyen_ve_quay_1230  # noqa: F401,E402
# v1229 Trưởng phòng Sales ảo: đếm bánh mùa đổi số cả mùa, quản lý nhận số lệch; máy giao, chuyển việc bằng Task thật.
from vagabond.khung.kiem_that import thu_truong_phong_sales_1229  # noqa: F401,E402
# v1262 Bảng thông báo, giấy bếp phải nộp, phiếu thưởng nháp không vượt trần.
from vagabond.khung.kiem_that import thu_bang_tin_1262  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_thong_bao_viec_1330  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_mon_moi_lan_1331  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_mon_moi_web_1334  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_loc_chi_nhanh_1300  # noqa: F401,E402
# v1268 đối chiếu sổ phụ ngân hàng với sao kê và sổ cái.
from vagabond.khung.kiem_that import thu_so_phu_1268  # noqa: F401,E402
# v1271 logo app theo dịp, số thông báo ở góc biểu tượng app.
from vagabond.khung.kiem_that import thu_logo_dip_1271  # noqa: F401,E402
# v1271 bill quầy ngày cũ không nằm trong Hôm nay; khoản chuyển khoản gắn tay, bill giữ dư nhả khoản.
from vagabond.khung.kiem_that import thu_bill_cu_hom_nay_1271  # noqa: F401,E402
# v1294 mở mã từ báo giá, hàng về tự có dòng thiết bị nối đơn mua.
from vagabond.khung.kiem_that import thu_may_soan_1287  # noqa: F401,E402
# v1298 quầy bấm Khách đã lấy, màn Đơn hàng thấy ngay.
from vagabond.khung.kiem_that import thu_khach_da_lay_1293  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_nham_pt_1307  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_doc_anh_quay_1311  # noqa: F401,E402
# v1306 chip Vagabond, Sonneto trong Madeleine: số chip bằng số dòng khi lọc.
from vagabond.khung.kiem_that import thu_chip_hieu_1289  # noqa: F401,E402
# v1292 hoá đơn trả ngay một phần, còn lại công nợ: gom phiếu đòi nợ, thu tiền, sổ cái.
from vagabond.khung.kiem_that import thu_gom_no_hon_hop_1292  # noqa: F401,E402
# v1311 kho story: Dùng lại ra một nháp có hình riêng, bản cũ mất hình vẫn còn; đăng tay không tự đăng.
from vagabond.khung.kiem_that import thu_kho_story_1310  # noqa: F401,E402
# v1312 hẹn giao lại đơn không giao được qua một nhịp đồng bộ, nhờ Sales kiểm lại tiền, chuông cho Sales.
from vagabond.khung.kiem_that import thu_giao_lai_1309  # noqa: F401,E402
# v1313 đổi cách trả của đơn đã lên: link, số phải thu, tiền thẻ về muộn, đơn đã trả hay đã giao thì khoá.
from vagabond.khung.kiem_that import thu_doi_cach_tra_1310  # noqa: F401,E402
# v1331 người bấm Huỷ hoá đơn nháp, phiếu thu nháp thì nhịp chạy sau không lập lại.
from vagabond.khung.kiem_that import thu_huy_khong_lap_lai_1331  # noqa: F401,E402

# v1340 giảm giờ máy: tra đường dẫn bằng bảng giữ sẵn ra đúng như Frappe, đọc bộ sao kê của phiếu thu theo lô.
from vagabond.khung.kiem_that import thu_gio_may_1329  # noqa: F401,E402

# v1343 món thử R&D đọc từ giấy: lần thử, phiếu xuất nháp, quyền, sổ kho và sổ cái khi kho ghi sổ.
from vagabond.khung.kiem_that import thu_mon_thu_1334  # noqa: F401,E402

# v1346 bán thành phẩm cân đủ 3 lần thì thôi in phiếu, thôi đòi giấy.
from vagabond.khung.kiem_that import thu_can_ba_lan_1343  # noqa: F401,E402

# v1349 app ngưng đúng giờ vào ca thì tính đúng giờ.
from vagabond.khung.kiem_that import thu_app_ngung_1342  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_man_khach_1367  # noqa: F401,E402


# v1370 bàn tự tính tiền: khách khai hoá đơn công ty, chốt xong lời xin tính tiền tự xong.
from vagabond.khung.kiem_that import thu_tu_tinh_tien_1369  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_kpi_tu_khai_1379  # noqa: F401,E402


# v1383 đối soát đối tác: máy tự khớp tiền, tự đọc lại tệp, tự xác nhận; không ghi sổ.
from vagabond.khung.kiem_that import thu_doi_soat_may_tu_lo_1378  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_hoa_hong_may_1380  # noqa: F401,E402

from vagabond.khung.kiem_that import thu_nguyen_lieu_mon_1384  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_cach_noi_1399  # noqa: F401,E402

# v1401 hết ngày thiếu gì cũng ghi sổ: sổ cái đúng, không tự sinh phiếu thu; soát đơn sót từ đơn và từ tiền.
from vagabond.khung.kiem_that import thu_xuat_khong_chan_1391  # noqa: F401,E402
from vagabond.khung.kiem_that import thu_soat_tu_don_1391  # noqa: F401,E402
