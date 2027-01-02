"""Cac truong tu them do MA NGUON khai, dung lai sau moi lan deploy.

Vi sao co file nay
------------------
Toan bo truong tu them cua he tu truoc toi nay deu bam tay tren Desk. Hai
cai gia phai tra: site thu va site that lech nhau ma khong ai biet, va doc
ma nguon khong bao gio hieu duoc vi sao co truong do.

Tu 15/08/2026 truong moi khai o day. Ham dung() chay trong after_migrate
nen moi lan deploy la Frappe tu dung lai; khai lai lan hai khong sao vi
create_custom_fields la thao tac lap lai duoc.

KHONG dua cac truong cu vao day. Chung dang chay that, khai lai chi de ra
rui ro ghi de nham. File nay chi giu truong sinh ra tu hom nay tro di.
"""

import frappe
from frappe.utils import cint


def dung():
	"""Dung moi truong tu them do ma nguon khai. Goi tu after_migrate."""
	# Vai "Quan ly cua hang" dung TRUOC moi thu khac: cac bo QUYEN_* ben
	# duoi tham chieu toi no, ma vai chua ton tai thi phep kiem im lang
	# cho khong ai vao duoc.
	from vagabond import vai_cua_hang

	from vagabond.quyen_hieu_luc import khoi_tao_dau
	khoi_tao_dau()
	vai_cua_hang.dung()
	from vagabond import quyen_cap_ban_dau
	_dung_nhom(quyen_cap_ban_dau.TRUONG_MOI, "quyen_cap_ban_dau")
	from vagabond import bo_sao_ke_db
	_dung_nhom(bo_sao_ke_db.TRUONG_MOI, "bo_sao_ke_db")
	from vagabond import bo_sao_ke_cap
	_dung_nhom(bo_sao_ke_cap.TRUONG_MOI, "bo_sao_ke_cap")
	from vagabond import bo_sao_ke_thu
	_dung_nhom(bo_sao_ke_thu.TRUONG_MOI, "bo_sao_ke_thu")
	from vagabond import combo_mon
	_dung_nhom(combo_mon.TRUONG_MOI, "combo_mon")
	from vagabond import hach_toan_kho
	_dung_nhom(hach_toan_kho.TRUONG_MOI, "hach_toan_kho")
	# v668 Gợi ý mua thêm: ô Mức giữ tại bếp, cài đặt gợi ý, bản nháp Món đi kèm.
	from vagabond import goi_y_mua
	goi_y_mua.dung()
	# v550: ô Trừ bù kho trên hoá đơn bán, ô Hoá đơn được trừ bù trên phiếu
	# kho. Dựng SAU hach_toan_kho vì ô mới chèn sau ô Lý do chưa trừ kho.
	from vagabond import tru_kho_bu
	_dung_nhom(tru_kho_bu.TRUONG_MOI, "tru_kho_bu")
	# v1134: ngày bật máy tự ghi sản xuất, dấu phiếu máy ghi. SAU tru_kho_bu (chèn sau ô của nó).
	from vagabond import may_ghi_sx
	_dung_nhom(may_ghi_sx.TRUONG_MOI, "may_ghi_sx")
	# v1266: tách doanh thu, phải thu theo kênh. SAU may_ghi_sx (chèn sau ô của nó).
	from vagabond import hach_toan_ban
	_dung_nhom(hach_toan_ban.TRUONG_MOI, "hach_toan_ban")
	from vagabond import can_tru_san
	_dung_nhom(can_tru_san.TRUONG_MOI, "can_tru_san")
	from vagabond import tam_ung_app
	_dung_nhom(tam_ung_app.TRUONG_MOI, "tam_ung_app")
	# v573: ngày bán gốc của bill đổi ngày (duyệt hàng tặng, OTP kế toán),
	# để Kiểm kho, Kiểm bánh không đếm một cái bánh hai ngày.
	from vagabond import ngay_ban
	_dung_nhom(ngay_ban.TRUONG_MOI, "ngay_ban")
	# v889: ô Nhóm Zalo nhận tin trên Department (bo_phan_chung, anh Việt 17/12/2026).
	from vagabond import bo_phan_chung
	_dung_nhom(bo_phan_chung.TRUONG_MOI, "bo_phan_chung")
	# v928: nhãn dị ứng nguyên liệu, hạn dùng theo chặng trên Món (an_toan_mon).
	from vagabond import an_toan_mon
	_dung_nhom(an_toan_mon.TRUONG_MOI, "an_toan_mon")
	# v930: ô Hẹn giao lại trên đơn mua (chặn đặt trùng khi NCC chưa giao, don_mua_cho.py).
	from vagabond import don_mua_cho
	_dung_nhom(don_mua_cho.TRUONG_MOI, "don_mua_cho")
	# v991: tên hàng nhà cung cấp (hãng, quy cách) trên dòng đơn mua và phiếu nhập.
	from vagabond import ten_hang_ncc
	_dung_nhom(ten_hang_ncc.TRUONG_MOI, "ten_hang_ncc")
	# v1183: nhãn hiệu, xuất xứ, quy cách. SAU ten_hang_ncc (chèn sau ô của nó).
	from vagabond import dac_diem_hang
	dac_diem_hang.dung()
	# v1148: hai phiếu xin cùng món cùng kho chung một dòng đơn mua.
	from vagabond import gop_dong_mua
	_dung_nhom(gop_dong_mua.TRUONG_MOI, "gop_dong_mua")
	# v992: ô Vì sao cần mã riêng trên Món (chặn tạo mã trùng).
	from vagabond import ma_trung
	_dung_nhom(ma_trung.TRUONG_MOI, "ma_trung")
	# v1013: thông tin mua bao bì trên Món, lời dặn trên dòng đơn mua, vướng trên phiếu nhập.
	from vagabond import bao_bi
	_dung_nhom(bao_bi.TRUONG_MOI, "bao_bi")
	# 30/12/2026: số nên đặt, lý do đặt vượt trên đơn mua; hộp đang đựng bánh trên phiếu đếm. SAU bao_bi.
	from vagabond import nen_dat
	_dung_nhom(nen_dat.TRUONG_MOI, "nen_dat")
	# v1021: ô Đã gom vào mã trên Món (ẩn mã theo hãng khi xin mua).
	from vagabond import hang_duoc_mua
	_dung_nhom(hang_duoc_mua.TRUONG_MOI, "hang_duoc_mua")
	# v1053: đơn mua phần giao dư, dấu máy tự nối hoá đơn, số đọc từ phiếu giao hàng.
	from vagabond import chon_phieu_nhap, lech_phieu_giao, nhan_du, phieu_xin
	_dung_nhom(nhan_du.TRUONG_MOI, "nhan_du")
	_dung_nhom(phieu_xin.TRUONG_MOI, "phieu_xin")
	# 02/01/2027: bán thành phẩm gốc trên dòng xuất huỷ, phần huỷ chưa trừ kho.
	from vagabond import huy_btp
	_dung_nhom(huy_btp.TRUONG_MOI, "huy_btp")
	_dung_nhom(chon_phieu_nhap.TRUONG_MOI, "chon_phieu_nhap")
	_dung_nhom(lech_phieu_giao.TRUONG_MOI, "lech_phieu_giao")
	# v1182: dấu hoá đơn mua đã bị thay thế. SAU lech_phieu_giao (chèn sau ô của nó).
	from vagabond import hd_thay_the
	_dung_nhom(hd_thay_the.TRUONG_MOI, "hd_thay_the")

	# Hien HO TEN thay cho dia chi thu o moi o Link tro toi User, trong toan
	# bo ERPNext ban may tinh. Anh Viet chot 02/09/2026. Mot dong, va moi o
	# them sau nay cung tu dung, khong phai nho.
	from vagabond import ten_nguoi

	try:
		ten_nguoi.dung()
	except Exception:
		frappe.log_error(frappe.get_traceback(), "truong_tu_them: hien ten nguoi")

	# Dong bo TEN mon luu san trong cong thuc voi ten trong danh muc, chi cho
	# nhung ma anh Viet chi dich danh. Chay lai nhieu lan khong sao. Doc dau
	# tep vagabond/dong_bo_ten_bom.py de biet vi sao KHONG dong bo tat ca.
	from vagabond import dong_bo_ten_bom

	dong_bo_ten_bom.dung()

	# Ban in Huong dan che bien: tao ban ghi Print Format lan dau neu chua
	# co. Dat sau vai vi ban ghi do co khai quyen theo vai.
	from vagabond import huong_dan_che_bien

	huong_dan_che_bien.dung_mau_in()

	# Danh muc phan he CRM. O Phan loai khach la o BAT BUOC tren phieu tang
	# qua, nen danh muc rong nghia la Sales mo form ra khong luu duoc mot
	# dong nao. Nap CHI THEM, khong bao gio sua va khong bao gio xoa.
	from vagabond import tang_qua

	try:
		tang_qua.nap_danh_muc()
	except Exception:
		frappe.log_error(frappe.get_traceback(), "truong_tu_them: nap danh muc CRM")

	# Mã phiếu kế hoạch sản xuất theo tháng KHSX-26-09-0001. Lệnh sản xuất
	# LSX-060926-000057 và lô LO-260906-000751: phần ngày là ngày tạo, đuôi
	# sáu số tăng LIÊN TỤC qua ngày (anh Việt chốt 06/09/2026, #206). Bước
	# này đặt chuỗi đặt tên làm ĐƯỜNG LÙI và dựng sẵn dòng đếm; tên thật do
	# hai hook autoname đặt. Chỉ ảnh hưởng chứng từ SINH RA TỪ ĐÂY VỀ SAU;
	# lệnh và lô cũ giữ nguyên mã cũ, xem đầu tệp ma_phieu_sx.py.
	from vagabond import ma_phieu_sx

	try:
		ma_phieu_sx.dung()
	except Exception:
		frappe.log_error(frappe.get_traceback(), "truong_tu_them: ma phieu san xuat")

	from vagabond import (
		ban_hang, bao_gia, buoc_hoa_don_mua, chung_tu_tien, diem_otp,
		duyet_ycmh, hoan_tien, mua_dich_vu, nghiep_vu_tien, noi_bo, sepay,
	)

	_dung_nhom(duyet_ycmh.TRUONG_MOI, "duyet_ycmh")
	# v646: dấu Máy soạn trên phiếu yêu cầu mua (Codex 549).
	from vagabond import viec_tu_dong

	_dung_nhom(viec_tu_dong.TRUONG_MOI, "viec_tu_dong")
	# v653 (#555): số ngày được nợ trên hồ sơ nhà cung cấp (du_chi.py).
	from vagabond import du_chi

	_dung_nhom(du_chi.TRUONG_MOI, "du_chi")
	# v768: ô Chữ ký CQT trên hoá đơn mua (XML kéo từ M-Invoice, chu_ky_cqt.py).
	from vagabond import chu_ky_cqt

	_dung_nhom(chu_ky_cqt.TRUONG_MOI, "chu_ky_cqt")
	_dung_nhom(ban_hang.TRUONG_MOI, "ban_hang")
	_dung_nhom(diem_otp.TRUONG_MOI, "diem_otp")
	_dung_nhom(noi_bo.TRUONG_MOI, "noi_bo")
	# v643: ưu đãi khách chọn tại bàn, neo sau vgb_noi_bo nên dựng sau noi_bo.
	from vagabond import uu_dai_ban

	_dung_nhom(uu_dai_ban.TRUONG_MOI, "uu_dai_ban")
	_dung_nhom(hoan_tien.TRUONG_MOI, "hoan_tien")
	_dung_nhom(chung_tu_tien.TRUONG_MOI, "chung_tu_tien")
	# O nghiep vu cua phieu thu chi. PHAI dung SAU chung_tu_tien vi no
	# chen ngay duoi o `vgb_loai_ct` do nhom kia dung, va sau hoan_tien vi
	# o `vgb_ho_so_tt` chen ngay duoi o `vgb_hoan_tien`.
	_dung_nhom(nghiep_vu_tien.TRUONG_MOI, "nghiep_vu_tien")
	_dung_nhom(bao_gia.TRUONG_MOI, "bao_gia")
	_dung_nhom(bao_gia.TRUONG_CAI_DAT, "bao_gia_cai_dat")
	_dung_nhom(bao_gia.TRUONG_MAU, "bao_gia_mau_in")
	_dung_nhom(mua_dich_vu.TRUONG_MOI, "mua_dich_vu")
	# v525: o tick "Di 242" tren ho so mon (CCDC dung ngay).
	from vagabond import ccdc_dung_ngay
	_dung_nhom(ccdc_dung_ngay.TRUONG_MOI, "ccdc_dung_ngay")
	_dung_nhom(buoc_hoa_don_mua.TRUONG_MOI, "buoc_hoa_don_mua")
	_dung_nhom(sepay.TRUONG_MOI, "sepay")
	# v536: ô Mã khách kế toán (mã Fast) trên hoá đơn bán.
	from vagabond import ma_ke_toan
	_dung_nhom(ma_ke_toan.TRUONG_MOI, "ma_ke_toan")
	# O nguoi ban tren hoa don (them 02/09/2026). Doc dau tep
	# vagabond/nguoi_ban.py de biet vi sao may CO Y de trong voi don dong bo.
	from vagabond import nguoi_ban

	_dung_nhom(nguoi_ban.TRUONG_MOI, "nguoi_ban")
	# M-Invoice: cau hinh keo PDF ban the hien (them 20/08/2026).
	from vagabond import minvoice_tep

	_dung_nhom(minvoice_tep.TRUONG_MOI, "minvoice_tep")
	# Cong no: o ghi dong sao ke da gach cho phieu, va vet nguoi khop tay
	# (them 24/08/2026, dot 2 cua tang doi soat dung chung).
	from vagabond import cong_no

	_dung_nhom(cong_no.TRUONG_MOI, "cong_no")
	# Tiec va B2B: neo but toan gia von ve hop dong (them 25/08/2026).
	from vagabond import tiec

	_dung_nhom(tiec.TRUONG_MOI, "tiec")
	# Nha cung cap: o "Email phu can CC" (them 21/08/2026).
	from vagabond import nha_cung_cap

	_dung_nhom(nha_cung_cap.TRUONG_MOI, "nha_cung_cap")
	# v528: mẫu đầu dòng sao kê của khoản trả tiện ích, trên Supplier. Đặt
	# sau nha_cung_cap vì ô chèn ngay sau "Email phụ cần CC".
	from vagabond import doi_chieu_app

	_dung_nhom(doi_chieu_app.TRUONG_MOI, "doi_chieu_app")
	# Danh muc cong thuc: o "Ban truoc" tren BOM (them 21/08/2026).
	from vagabond import cong_thuc

	_dung_nhom(cong_thuc.TRUONG_MOI, "cong_thuc")
	# Cay kho bon chang: nguoi phu trach, chang, kho nguon (them 21/08/2026).
	from vagabond import kho_san_xuat

	_dung_nhom(kho_san_xuat.TRUONG_MOI, "kho_san_xuat")
	# #307: ô Tài khoản tồn kho (điền tay) ngay dưới ô Chặng, và cột đó hiện
	# trong lưới Item Default. Phải đứng SAU kho_san_xuat vì insert_after
	# trỏ vào custom_chang_btp.
	from vagabond import tai_khoan_btp

	try:
		tai_khoan_btp.dung()
	except Exception:
		frappe.log_error(frappe.get_traceback(), "truong_tu_them: tai_khoan_btp")
	from vagabond import san_xuat_desktop
	_dung_nhom(san_xuat_desktop.TRUONG_MOI, "san_xuat_desktop")
	# Ô "Chặng bán thành phẩm" đổi từ mã máy sang chữ (06/09/2026, #206).
	# KHÔNG có bước tự đổi hồ sơ món cũ ở đây, và đừng thêm lại. Migrate chỉ
	# dựng lại danh sách lựa chọn của ô, không ghi vào hồ sơ nào. Muốn biết
	# còn bao nhiêu hồ sơ mang mã cũ thì gọi `kho_san_xuat.soat_ma_chang_cu`,
	# hàm đó chỉ đếm. AGENTS.md điều 11: dữ liệu cũ thì liệt kê cho anh Việt,
	# máy không tự sửa.
	# Tuy bien ruot hop qua tren dong bao gia (them 21/08/2026).
	from vagabond import hop_qua

	_dung_nhom(hop_qua.TRUONG_MOI, "hop_qua")
	# Hoa don hang bieu tang khach VIP (them 26/08/2026): o gan phieu qua tren
	# Sales Invoice, o hoa don tren phieu qua, va o tai khoan chi phi bieu
	# tang trong Cai dat.
	from vagabond import qua_tang_hoa_don

	_dung_nhom(qua_tang_hoa_don.TRUONG_MOI, "qua_tang_hoa_don")
	# O dem so lan da thu dung chung tu tu hoa don dien tu (them 26/08/2026).
	# Khong co o nay thi to hong hoac chiem cho mai trong hang doi, hoac bi
	# dong dau "xong roi" nhu ban cu - ca hai deu la mat hoa don.
	from vagabond import minvoice_chung_tu

	_dung_nhom(minvoice_chung_tu.TRUONG_MOI, "minvoice_chung_tu")
	# v527: o noi tay to lap thang tren m-invoice vao don (BC17).
	from vagabond import doi_soat_hddt_ra

	_dung_nhom(doi_soat_hddt_ra.TRUONG_MOI, "doi_soat_hddt_ra")
	# Cong tac tam ngung ban mot ma tren web dat banh (them 27/08/2026).
	# Luu NGAY tat den het chu khong phai o co / khong - xem ly do trong
	# vagabond/tat_ban_web.py.
	from vagabond import tat_ban_web

	_dung_nhom(tat_ban_web.TRUONG_MOI, "tat_ban_web")
	# Bang Nguyen lieu thay the: cot ten, cot dem cong thuc, chip canh bao
	# (Khai de nghi 28/08/2026). Toan truong may dien, khong ai go tay.
	from vagabond import nvl_thay_the

	_dung_nhom(nvl_thay_the.TRUONG_MOI, "nvl_thay_the")
	# Ke hoach san xuat trong ngay (anh Viet giao 28/08/2026). Ba o them vao
	# Production Plan CO SAN cua ERPNext, khong de them doctype nao.
	from vagabond import ke_hoach_sx

	_dung_nhom(ke_hoach_sx.TRUONG_MOI, "ke_hoach_sx")
	# Hang tang khong thu tien va luong giam doc duyet (anh Viet 31/08/2026).
	from vagabond import minvoice_an_toan

	_dung_nhom(minvoice_an_toan.TRUONG_MOI, "minvoice_an_toan")
	# #266: ngay lap HDDT keo sang hom nay cho to da ghi so ngay cu.
	from vagabond import hddt_cho_xuat

	_dung_nhom(hddt_cho_xuat.TRUONG_MOI, "hddt_cho_xuat")
	# v1020: hạn thuế 8% và dấu vết đổi mức thuế theo ngày bán.
	from vagabond import thue_ban_ra

	_dung_nhom(thue_ban_ra.TRUONG_MOI, "thue_ban_ra")
	# v1056: ô chọn thuế suất trên đơn mua, phiếu nhập kho.
	from vagabond import thue_don_mua
	_dung_nhom(thue_don_mua.TRUONG_MOI, "thue_don_mua")
	# v1294: số tháng bảo hành theo báo giá.
	from vagabond import bao_gia_mua
	_dung_nhom(bao_gia_mua.TRUONG_MOI, "bao_gia_mua")
	# v1056: tên hồ sơ của tệp đính kèm, một quy ước cho cả app.
	from vagabond import ten_ho_so
	_dung_nhom(ten_ho_so.TRUONG_MOI, "ten_ho_so")
	from vagabond import hang_tang_so_cai
	_dung_nhom(hang_tang_so_cai.TRUONG_MOI, "hang_tang_so_cai")
	from vagabond import hang_tang

	_dung_nhom(hang_tang.TRUONG_MOI, "hang_tang")
	# Bang cac dong thanh toan: mot don tra bang nhieu duong (anh Viet
	# 01/09/2026). O `vgb_pt_thanh_toan` cu VAN GIU va van la o chinh, xem
	# dau tep thanh_toan_nhieu.py.
	from vagabond import thanh_toan_nhieu

	_dung_nhom(thanh_toan_nhieu.TRUONG_MOI, "thanh_toan_nhieu")
	# O quay thu tien va o phieu dat tren chung tu thu (anh Viet 05/09/2026,
	# issue #195). Khong co o quay thi man Chot ca khong biet khoan tien
	# khach tra truoc roi vao quay nao, va ca ba diem cung nhan hoac cung
	# khong nhan - hai kieu sai deu bat thu ngan bia ly do lech.
	from vagabond import dat_banh

	_dung_nhom(dat_banh.TRUONG_MOI, "dat_banh")
	# Số dư khách trả trước, trừ dần (anh Việt duyệt 20/10/2026, v607). Sau
	# dat_banh vì cờ nạp neo vào ô Phiếu đặt bánh trên phiếu thu.
	from vagabond import tra_truoc_khach

	_dung_nhom(tra_truoc_khach.TRUONG_MOI, "tra_truoc_khach")
	# v729: Payment Entry nhớ phiếu thanh toán hợp đồng (ghi tiền khách trả trước từ sao kê).
	# Sau tra_truoc_khach vì ô chèn sau ô Mã lần gửi phiếu nạp.
	from vagabond import sao_ke_duyet

	_dung_nhom(sao_ke_duyet.TRUONG_MOI, "sao_ke_duyet")
	# v808 (#761): tờ hoá đơn giữ MỘT lượt cà thẻ tại quầy đang xử lý.
	from vagabond import thu_no_quay

	_dung_nhom(thu_no_quay.TRUONG_MOI, "thu_no_quay")
	# v630: đơn thiết kế riêng trên web (mã đơn, cọc, bảng kê trên phiếu đặt;
	# dòng sao kê đã chiếm trên phiếu thu). Sau dat_banh vì neo vào vgb_phieu_dat.
	from vagabond import thiet_ke_rieng

	_dung_nhom(thiet_ke_rieng.TRUONG_MOI, "thiet_ke_rieng")
	# v638: thanh toán ngay trên web cho đơn đặt bánh (ô thu online, nhật ký thẻ
	# trên Vagabond Don Web; cờ tạm không ghi Pancake trong Cài đặt).
	from vagabond import thanh_toan_web

	_dung_nhom(thanh_toan_web.TRUONG_MOI, "thanh_toan_web")
	# v638: mã giới thiệu và hoa hồng giới thiệu (ô trên Cài đặt, hoá đơn,
	# Don Web, phiếu KPI). Sau thanh_toan_web vì ô Don Web neo vào vgb_onepay_gd.
	# Gieo mặc định ba ô Cài đặt để lần Lưu đầu tiên không ghi 0 đè lên.
	from vagabond import gioi_thieu

	_dung_nhom(gioi_thieu.TRUONG_MOI, "gioi_thieu")
	# v662: đơn giao của quầy (WEBORDER) trên Don Web, neo sau nhật ký thẻ OnePay;
	# ô Miễn phí giao WEBORDER trong Cài đặt neo sau ô Miễn phí giao của đơn web.
	from vagabond import don_quay

	_dung_nhom(don_quay.TRUONG_MOI, "don_quay")
	# v684: tin Zalo xác nhận đơn web (ô trạng thái tin trên Don Web neo sau ô
	# cước GreenSM của nhóm don_quay; mã mẫu trong Cài đặt neo sau mã mẫu OTP).
	from vagabond import tin_xac_nhan_don

	_dung_nhom(tin_xac_nhan_don.TRUONG_MOI, "tin_xac_nhan_don")
	# v801: quầy thu hộ tiền đơn đặt bánh web cho Sales (ô trên Don Web neo sau
	# ô lý do của nhóm tin_xac_nhan_don nên phải đứng sau nhóm đó).
	from vagabond import thu_ho_quay

	_dung_nhom(thu_ho_quay.TRUONG_MOI, "thu_ho_quay")
	# v1141: tin Zalo đang giao cho đơn web (neo sau ô cuối của nhóm thu_ho_quay).
	from vagabond import tin_giao_web

	_dung_nhom(tin_giao_web.TRUONG_MOI, "tin_giao_web")
	# Mã mẫu hỏi khách trước khi giao neo sau mã mẫu của tin_giao_web nên đứng sau nhóm đó.
	from vagabond import hoi_truoc_giao_thuan

	_dung_nhom(hoi_truoc_giao_thuan.TRUONG_MOI, "hoi_truoc_giao_thuan")
	# v664: ô Google Analytics ID ngay dưới ô Meta Pixel ID trong Cài đặt.
	from vagabond import do_luong_ga

	_dung_nhom(do_luong_ga.TRUONG_MOI, "do_luong_ga")
	try:
		gioi_thieu.gieo_mac_dinh()
	except Exception:
		frappe.log_error(frappe.get_traceback(), "truong_tu_them: mặc định hoa hồng giới thiệu")
	try:
		from vagabond import noi_dung_web

		noi_dung_web.gieo_thiet_ke_rieng()
	except Exception:
		frappe.log_error(frappe.get_traceback(), "truong_tu_them: gieo tác phẩm thiết kế riêng")
	# v630 bánh sỉ: ba ô khách sỉ web trên Customer, mã đơn sỉ trên phiếu đặt
	# (neo sau ô thiết kế riêng nên phải đứng sau nhóm đó), bảng giá riêng
	# từng khách sỉ và nhóm Khách sỉ B2B nếu site chưa có.
	from vagabond import banh_si

	_dung_nhom(banh_si.TRUONG_MOI, "banh_si")
	try:
		banh_si.dam_bao()
	except Exception:
		frappe.log_error(frappe.get_traceback(), "truong_tu_them: bảng giá sỉ theo khách")
	# v890 giá sỉ ba tầng: ô "Bảng giá sỉ của quán" trên Customer (neo sau ô số Zalo
	# của nhóm banh_si), gieo ba bảng trống Sỉ chung, Sỉ thường, Sỉ lớn một lần.
	from vagabond import gia_si

	_dung_nhom(gia_si.TRUONG_MOI, "gia_si")
	try:
		gia_si.dam_bao()
	except Exception:
		frappe.log_error(frappe.get_traceback(), "truong_tu_them: bảng giá sỉ ba tầng")
	# v747 đơn chat lên thẳng ERP: mã CHT trên phiếu đặt (neo sau ô đơn sỉ nên
	# đứng sau nhóm banh_si), tên ngân hàng nhận trên yêu cầu thanh toán.
	from vagabond import don_chat_erp

	_dung_nhom(don_chat_erp.TRUONG_MOI, "don_chat_erp")
	from vagabond import noi_tien_don

	_dung_nhom(noi_tien_don.TRUONG_MOI, "noi_tien_don")
	# v964 mọi đơn thành đơn đặt trước ERP: mã Pancake trên phiếu đặt (neo sau nhóm đơn chat),
	# dấu Đã lên YCSX trên dòng món, danh sách đơn trên phiếu yêu cầu.
	from vagabond import don_ve_erp

	_dung_nhom(don_ve_erp.TRUONG_MOI, "don_ve_erp")
	# v1271: lúc gửi phiếu Yêu cầu sản xuất. SAU don_ve_erp (chèn sau ô của nó).
	from vagabond import giay_nop
	_dung_nhom(giay_nop.TRUONG_MOI, "giay_nop")
	# Nhet phuong thuc thanh toan moi cua ma nguon vao cau hinh DA LUU tren
	# site. Khong co buoc nay thi them mot dong vao MAC_DINH chi co tac dung
	# tren site trong - xem `pt_thanh_toan.bo_sung_mac_dinh`.
	try:
		from vagabond import pt_thanh_toan

		pt_thanh_toan.bo_sung_mac_dinh()
	except Exception:
		frappe.log_error(frappe.get_traceback(), "truong_tu_them: bo sung phuong thuc")
	# v678: dòng tài khoản 11212 cho Chuyển khoản - Shinhan, khi kế toán chưa khai.
	try:
		from vagabond import pt_thanh_toan

		pt_thanh_toan.khai_tk_shinhan()
	except Exception:
		frappe.log_error(frappe.get_traceback(), "truong_tu_them: khai tài khoản Shinhan")
	try:
		ke_hoach_sx.dung_mau_in()
	except Exception:
		frappe.log_error(frappe.get_traceback(), "truong_tu_them: mau in ke hoach")
	# Kho Hang Huy: dung lai moi lan Migrate, lap lai duoc.
	try:
		hoan_tien.dung_kho_huy()
	except Exception:
		frappe.log_error(frappe.get_traceback(), "truong_tu_them: kho hang huy")
	try:
		from vagabond import hop_thu

		hop_thu.dung()
	except Exception:
		frappe.log_error(frappe.get_traceback(), "truong_tu_them: hop thu")
	# Cot trang thai gui email: CHEN THEM lua chon "Dang cho gui" vao truong
	# cu, khong khai lai ca truong. Xem tai lieu trong trang_thai_thu.dung.
	try:
		from vagabond import trang_thai_thu

		trang_thai_thu.dung()
	except Exception:
		frappe.log_error(frappe.get_traceback(), "truong_tu_them: trang thai thu")
	try:
		duyet_ycmh._them_trang_thai_tu_choi()
	except Exception:
		frappe.log_error(frappe.get_traceback(), "truong_tu_them: trang thai tu choi")

	# Phan he Xuat kho day du (anh Viet chot 02/09/2026). Bon man moi, va
	# cay bo phan de biet chi phi thuoc ve ai.
	#
	# CAY BO PHAN DUNG TRUOC: man Xuat dung noi bo bat buoc chon bo phan,
	# ma cay chua co thi o chon rong va khong ai luu duoc mot phieu nao.
	from vagabond import bo_phan

	try:
		bo_phan.dung()
	except Exception:
		frappe.log_error(frappe.get_traceback(), "truong_tu_them: cay bo phan")
	# O muc dich xuat dung noi bo tren Stock Entry. Chinh o nay phan biet
	# phieu noi bo voi phieu xuat huy - hai thu cung la Material Issue.
	from vagabond import xuat_noi_bo

	_dung_nhom(xuat_noi_bo.TRUONG_MOI, "xuat_noi_bo")
	# v1073: mục đích làm bánh trên Phiếu yêu cầu sản xuất (chụp hình thì không bán).
	from vagabond import banh_chup_hinh

	_dung_nhom(banh_chup_hinh.TRUONG_MOI, "banh_chup_hinh")
	# v674: số tháng phân bổ trên phiếu xuất CCDC (chèn sau ô mục đích ở trên),
	# ô khoản 242 trên dòng bút toán, khoá bút toán máy lập theo tháng, ô Cài
	# đặt đọc chi phí quảng cáo Meta.
	from vagabond import but_toan_nhap, chi_phi_242, quang_cao_meta

	_dung_nhom(chi_phi_242.TRUONG_MOI, "chi_phi_242")
	_dung_nhom(but_toan_nhap.TRUONG_MOI, "but_toan_nhap")
	_dung_nhom(quang_cao_meta.TRUONG_MOI, "quang_cao_meta")
	# v762: công tắc gửi đơn thật về Meta, ô giờ đã báo trên hoá đơn. Đặt SAU
	# nhóm quang_cao_meta vì ô đầu đứng ngay sau meta_ads_trang_thai.
	from vagabond import meta_don_that

	_dung_nhom(meta_don_that.TRUONG_MOI, "meta_don_that")
	# v762: mã sửa ngân sách cho nút Áp dụng, đứng SAU nhóm meta_don_that.
	from vagabond import quang_cao_meta_gio

	_dung_nhom(quang_cao_meta_gio.TRUONG_MOI, "quang_cao_meta_gio")
	# v805 (#760): ô bản tin sáng Telegram, đứng SAU nhóm quang_cao_meta_gio.
	from vagabond import bao_cao_sang_meta

	_dung_nhom(bao_cao_sang_meta.TRUONG_MOI, "bao_cao_sang_meta")
	# v818 (#760 nền + M01 + M02): chế độ quy tắc cơ hội bán hàng, đứng SAU nhóm bản tin sáng.
	from vagabond import co_hoi

	_dung_nhom(co_hoi.TRUONG_MOI, "co_hoi")
	# v1127: ô hệ thống ghi lượt đọc đánh giá Google, đứng SAU nhóm cơ hội bán hàng.
	from vagabond import danh_gia_google

	_dung_nhom(danh_gia_google.TRUONG_MOI, "danh_gia_google")
	# v1250: đề xuất bài của tuần, rồi trạng thái đọc bình luận mạng xã hội, đứng SAU nhóm đánh giá Google.
	from vagabond import binh_luan, de_xuat_tuan

	_dung_nhom(de_xuat_tuan.TRUONG_MOI, "de_xuat_tuan")
	_dung_nhom(binh_luan.TRUONG_MOI, "binh_luan")
	# O ly do tra va anh hang loi tren phieu nhap mua tra lai.
	from vagabond import tra_ncc

	_dung_nhom(tra_ncc.TRUONG_MOI, "tra_ncc")
	# O nguoi nhan va hop dong tren phieu giao hang ban si.
	from vagabond import xuat_ban

	_dung_nhom(xuat_ban.TRUONG_MOI, "xuat_ban")
	# Cac o ghi vet xac nhan nhan hang dieu chuyen. TOAN o ghi vet, khong o
	# nao dung toi so kho - xem doan dai o dau nhan_dieu_chuyen.py.
	from vagabond import nhan_dieu_chuyen

	_dung_nhom(nhan_dieu_chuyen.TRUONG_MOI, "nhan_dieu_chuyen")
	# O "Ma lan nhan tren app" tren Stock Entry, RANG BUOC DUY NHAT o co so
	# du lieu: bam lai sau khi mang rot khong tao them phieu chuyen. Doc dau
	# lan_nhan.py (Codex P1 tren PR #222, 07/09/2026).
	from vagabond import lan_nhan

	_dung_nhom(lan_nhan.TRUONG_MOI, "lan_nhan")
	# v1172: mã lần gửi cho mọi cửa lập phiếu kho (chong_gui_hai.py).
	from vagabond import chong_gui_hai
	_dung_nhom(chong_gui_hai.TRUONG_MOI, "chong_gui_hai")
	from vagabond import coc_app
	_dung_nhom(coc_app.TRUONG_MOI, "coc_app")
	# O chua cau hinh tai khoan nhan chuyen khoan theo diem ban. Doc dau
	# tai_khoan.TRUONG_MOI de biet vi sao o nay tung mat hai lan.
	from vagabond import tai_khoan

	_dung_nhom(tai_khoan.TRUONG_MOI, "tai_khoan")
	# Bay o Cai dat cu, truoc day bam tay tren Desk. Doc dau o_cai_dat.py.
	from vagabond import o_cai_dat

	_dung_nhom(o_cai_dat.TRUONG_MOI, "o_cai_dat")
	# So ngay han dung toi thieu khi nhan hang, khai theo tung mon.
	from vagabond import kho_cai_dat

	_dung_nhom(kho_cai_dat.TRUONG_MOI, "kho_cai_dat")
	# v930: dấu "Hàng cân (mua theo kí)" trên danh mục Món.
	from vagabond import hang_can

	_dung_nhom(hang_can.TRUONG_MOI, "hang_can")
	# O chup ton so tren phieu kiem va o ly do chenh lech tren tung dong.
	from vagabond import kiem_ke

	_dung_nhom(kiem_ke.TRUONG_MOI, "kiem_ke")
	from vagabond import hach_toan_kiem_ke

	_dung_nhom(hach_toan_kiem_ke.TRUONG_MOI, "hach_toan_kiem_ke")
	from vagabond import viec_he_thong

	_dung_nhom(viec_he_thong.TRUONG_MOI, "viec_he_thong")
	# Viec giao tu man Viec hom nay (#351): o can cu, khoa chong trung tren Task.
	from vagabond import phan_tich

	_dung_nhom(phan_tich.TRUONG_MOI, "phan_tich")
	# Loi vao tren Desk cho man Viec hom nay: sidebar Ban hang. Tu nuot loi.
	phan_tich.dung_sidebar()
	# Nhật ký BOM dùng Version sẵn có, chỉ cần dựng một lối vào trên Desk.
	from vagabond import cong_thuc
	cong_thuc.dung_sidebar()
	# #482: lối vào màn Giá vốn tạm tính trên sidebar Hoá đơn và Sản xuất.
	from vagabond import gia_von_tam
	gia_von_tam.dung_sidebar()

	# Phieu chi: o ghi vet nguoi xac nhan da chuyen tien va to uy nhiem chi
	# cua rieng phieu. Doc dau tep duyet_chi.py.
	from vagabond import duyet_chi

	_dung_nhom(duyet_chi.TRUONG_MOI, "duyet_chi")
	# Phieu thu: o uy nhiem chi khach gui (v534, issue #380). Dat SAU nhom
	# duyet_chi vi o nay dung ngay sau o vgb_chi_unc.
	from vagabond import thu_tien

	_dung_nhom(thu_tien.TRUONG_MOI, "thu_tien")
	# v881 Kế hoạch mua hàng: ô Hao sơ chế (%) trên mã hàng.
	from vagabond import ke_hoach_mua

	_dung_nhom(ke_hoach_mua.TRUONG_MOI, "ke_hoach_mua")
	# v1329: ô chữ ký của tài khoản từng tạo tay trên Desk (07/2026), nay mã nguồn khai.
	from vagabond import chu_ky_nguoi

	_dung_nhom(chu_ky_nguoi.TRUONG_MOI, "chu_ky_nguoi")
	# Duong duyet phieu chi: tach buoc duyet ra khoi buoc ghi so.
	try:
		duyet_chi.dung_workflow()
	except Exception:
		frappe.log_error(frappe.get_traceback(), "truong_tu_them: dung duong duyet chi")


# Ô KHÔNG có cột trong bảng cha: ô chia màn hình, và cả ô bảng con (Table,
# Table MultiSelect) vì Frappe cất dòng ở doctype con. Soát cột mà không chừa
# mấy loại này ra là báo thiếu oan rồi chặn cả lần Migrate (bench 22/09/2026:
# `sec_duyet_mua` của Material Request Item, rồi `vgb_thanh_toan_nhieu` của
# Sales Invoice). Lấy thẳng danh sách của Frappe, thiếu thì dùng bản chép tay.
def _khong_co_cot():
	ban_tay = {
		"Section Break", "Column Break", "Tab Break", "HTML", "Heading",
		"Button", "Fold", "Image", "Table", "Table MultiSelect",
	}
	try:
		from frappe.model import no_value_fields, table_fields

		return set(no_value_fields) | set(table_fields) | ban_tay
	except Exception:
		return ban_tay


KHONG_CO_COT = _khong_co_cot()


def _dung_nhom(khai, ten_nhom):
	"""Dung mot nhom truong. Hong nhom nay khong duoc keo do ca lan deploy."""
	from frappe.custom.doctype.custom_field.custom_field import create_custom_fields

	try:
		create_custom_fields(khai, update=True)
	except Exception:
		frappe.log_error(frappe.get_traceback(), "truong_tu_them: %s" % ten_nhom)
	# DỰNG LUÔN CỘT TRONG BẢNG. Ô khai lúc after_migrate thì lượt đồng bộ
	# cấu trúc của Migrate đã chạy xong, nên bản ghi Custom Field có mà cột
	# trong bảng thì chưa: mọi lần lưu chứng từ đó sau đó nổ "Unknown column"
	# (bench CI 22/09/2026, 84 ca hỏng vì ô mới trên Purchase Invoice Item).
	# updatedb là phép lặp lại được, khai lại lần thứ mười cũng không đổi gì.
	for dt in khai:
		try:
			frappe.db.updatedb(dt)
		except Exception:
			frappe.log_error(frappe.get_traceback(), "truong_tu_them: cot %s" % dt)
		# Ô có bản ghi mà bảng thiếu cột thì MỌI lần lưu doctype đó nổ
		# "Unknown column", tức là cả một phân hệ chết. Thà để Migrate đỏ
		# ngay còn hơn site lên bản mới rồi hỏng lặng lẽ (Codex #358).
		# DocType kiểu Single (Vagabond Settings, Bao Gia Cai Dat) cất giá trị
		# trong bảng `tabSingles`, không có cột riêng, soát cột là báo thiếu
		# oan rồi chặn Migrate (Codex #358).
		# Codex #358 vòng 19: HỎI KHÔNG RA khác với TRẢ LỜI LÀ KHÔNG. Đọc hồ sơ
		# DocType mà nổ (khoá bảng, mất kết nối) thì không biết gì cả, bỏ soát
		# lúc đó là để site lên bản mới với một bảng có thể đang thiếu cột.
		try:
			la_single = cint(frappe.db.get_value("DocType", dt, "issingle"))
		except Exception:
			frappe.log_error(frappe.get_traceback(), "truong_tu_them: doc DocType %s" % dt)
			frappe.throw("Không đọc được hồ sơ DocType %s nên không soát được cột. "
				"Migrate dừng ở đây; chạy lại khi cơ sở dữ liệu trả lời được." % dt)
		if la_single:
			continue
		# DocType KHÔNG CÓ trên site này thì không có bảng nào để soát. Ca thật
		# bench CI 22/09/2026: "Phieu Kiem Ke" là doctype tự tạo trên Desk
		# (custom, nằm trong cơ sở dữ liệu chứ không trong git) nên site mới
		# dựng không có nó, soát cột báo thiếu oan và chặn cả lượt Migrate.
		# Doctype ảo cũng vậy, nó không có bảng.
		try:
			co_bang = frappe.db.table_exists(dt)
		except Exception:
			frappe.log_error(frappe.get_traceback(), "truong_tu_them: doc bang %s" % dt)
			frappe.throw("Không hỏi được bảng của %s có tồn tại không nên không soát được cột. "
				"Migrate dừng ở đây; chạy lại khi cơ sở dữ liệu trả lời được." % dt)
		if not co_bang:
			continue
		thieu = []
		for o in khai[dt] or []:
			o = o or {}
			ten_o = str(o.get("fieldname") or "").strip()
			if not ten_o or str(o.get("fieldtype") or "") in KHONG_CO_COT:
				continue
			try:
				co = frappe.db.has_column(dt, ten_o)
			except Exception:
				# Soát không xong thì coi như CHƯA chắc có cột: thà dừng còn
				# hơn báo xong rồi để site chạy với bảng hỏng (Codex #358).
				frappe.log_error(frappe.get_traceback(), "truong_tu_them: soat cot %s" % dt)
				co = False
			if not co:
				thieu.append(ten_o)
		if thieu:
			frappe.throw("Thiếu cột %s trên bảng %s sau khi khai ô. Migrate dừng ở đây để "
				"không đưa site lên bản mới với một bảng hỏng." % (", ".join(thieu), dt))
