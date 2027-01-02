# -*- coding: utf-8 -*-
"""Tên kênh Form quảng cáo. THUẦN, tách khỏi form_quang_cao.py để hop_thu_thuan nạp được mà không kéo Frappe."""

KENH, TEN = "form_qc", "Form quảng cáo"
O_BAT = "fqc_nhan"
# Lọc ngay trong câu đọc, TRƯỚC giới hạn số dòng: lọc sau thì một phiếu chiếm chỗ của tin khách cũ nhất trong lượt đọc.
# Tin chưa có ma_tin (câu đang gửi, câu Sales) phải được giữ.
LOC_KHONG_PHIEU = [["ma_tin", "is", "not set"], ["ma_tin", "not like", KENH + ":%"]]


def la_phieu(ma_tin):
	"""THUẦN: tin này là phiếu form, kể cả khi đã nằm trong chat Facebook, Instagram của khách."""
	return str(ma_tin or "").startswith(KENH + ":")


def bo_phieu(tin):
	"""THUẦN: tin đưa cho trợ lý đọc, bỏ phiếu form (chỉ Sales đọc). MỘT nơi cho mọi chỗ gọi mô hình.
	Chỗ gọi phải lọc bằng LOC_KHONG_PHIEU trong câu đọc và đọc kèm cột ma_tin, ca 1406 trên bench giữ điều này."""
	return [x for x in tin if not la_phieu(x.get("ma_tin"))]
