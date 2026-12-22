# -*- coding: utf-8 -*-
"""Mã đơn chat lên thẳng ERP: MỘT nguồn cho hình dạng mã (v778).

Anh Việt chọn 10/12/2026: mã mới VGB + yymm + D + 4 số chạy theo tháng, ví dụ
VGB2612D0123 (VGB là tên tiệm, khách đọc dễ hiểu hơn CHT). Chữ D chen giữa
giữ lại: một dãy tám chữ số liền nhau bị cửa gửi chung chặn như số tài khoản
(hop_thu_thuan.so_tai_khoan_trong), tin gửi QR sẽ không đi được.

Đơn cũ mang mã CHTyymmDnnnn (v747 tới v777) GIỮ NGUYÊN mã: khớp tiền sao kê,
trả thẻ OnePay, tin tự động vẫn đọc được cả hai dạng. Chỉ đơn MỚI ra mã VGB.

Không đụng mã bill bán lẻ VGBxxxxx (ma_bill): đuôi bill lấy từ bảng chữ không
có 0, 1, 2 (ma_bill.CHU_SINH), còn tháng của mã đơn chat luôn có chữ số 0 hoặc
1 (01 tới 12), nên một chuỗi không thể vừa là mã bill vừa là mã đơn chat.

Tệp THUẦN, không chạm Frappe: onepay.py, onepay_dat.py (phần thuần) và
don_chat_erp.py cùng đọc mẫu ở đây. Kiểm ở
vagabond/khung/kiem_thu/thu_ma_don_vgb_778.py.
"""

import re

TIEN_TO = "VGB"
# Tiền tố cũ, chỉ để ĐỌC (đơn đã lập trước v778).
TIEN_TO_CU = "CHT"
TIEN_TO_DOC = (TIEN_TO, TIEN_TO_CU)

# Mẫu không neo, không nhóm bắt: findall trả nguyên mã, ghép được vào mẫu khác.
# VGB: tháng 01-12 (chặn trùng mã bill). CHT: giữ đúng mẫu cũ v747.
MAU = r"VGB[0-9]{2}(?:0[1-9]|1[0-2])D[0-9]{4}|CHT[0-9]{4}D[0-9]{4}"
RE_MA = re.compile(MAU)

# v965: đơn của sổ đơn ERP (so_don_erp_thuan): chữ E thay chữ D, cùng luật tháng nên cũng
# không trùng mã bill và không trùng mã đơn chat.
MAU_SO_DON = r"VGB[0-9]{2}(?:0[1-9]|1[0-2])E[0-9]{4,6}"


def la_ma(ma):
	"""Chuỗi có đúng là một mã đơn chat (VGB mới hoặc CHT cũ) không. THUẦN."""
	return bool(RE_MA.fullmatch(str(ma or "").strip().upper()))


def dau_thang(hom_nay):
	"""Phần đầu mã của tháng: VGB + yymm + D. THUẦN. hom_nay 'YYYY-MM-DD'."""
	s = str(hom_nay or "")[:10]
	return "%s%s%sD" % (TIEN_TO, s[2:4], s[5:7])


def ma_tiep_theo(ma_cuoi, hom_nay):
	"""Mã đơn kế tiếp theo tháng: VGB + yymm + D + 4 số. THUẦN.

	Số chạy lại từ 0001 mỗi tháng, chỉ đếm mã VGB: mã CHT cũ không bao giờ
	trùng mã VGB nên không cần đếm nối."""
	dau = dau_thang(hom_nay)
	so = 0
	if ma_cuoi and str(ma_cuoi).startswith(dau) and str(ma_cuoi)[len(dau):].isdigit():
		so = int(str(ma_cuoi)[len(dau):])
	return "%s%04d" % (dau, so + 1)
