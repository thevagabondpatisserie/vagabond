# -*- coding: utf-8 -*-
"""v789: Gợi ý cho Sales và thẻ Tạo đơn hiểu đúng ý khách (kiểm thử Sales qua Zalo 11/12/2026).

Ca chốt:
  - BL-03: "không giao địa chỉ cũ", "đừng lấy như lần trước" là phủ định, không gợi ý Dùng lại đơn trước;
  - BL-12: hội thoại Khiếu nại không gợi ý việc bán (dùng lại đơn, mở Tạo đơn, gửi món, form, QR);
  - BL-07: khách vừa nhắn thêm thì việc theo tin cũ tạm khoá, quá 10 phút thì mở lại;
  - BL-01, BL-04, BL-06, BL-07, BL-08 phần màn hình chạy thật trong node (hanh_vi/goi_y_dung_y_789.js).

Mọi tên, mã món trong ca là dữ liệu giả.
"""

import datetime
import json
import os
import subprocess
import unittest.mock as um

from vagabond.khung.kiem_thu.nen import ca, dung, gia_lap, la

gia_lap()

from vagabond import goi_y_sales_thuan as G  # noqa: E402


@ca("v789 BL-03 câu phủ định không thành Dùng lại đơn trước; câu khẳng định vẫn nhận")
def _phu_dinh():
	khong = ["Không giao địa chỉ cũ nha em", "em ko giao về địa chỉ cũ", "đừng lấy như lần trước nha", "chị chẳng lấy như lần trước đâu",
		"k giao dia chi cu"]
	co = ["giao địa chỉ cũ nha", "lấy như lần trước", "cho chị như cũ", "không cần đổi gì, giao địa chỉ cũ", "Không sao em. Lấy như lần trước nhé",
		# Codex #736: bỏ dấu thì "dùng", "đúng" trùng "đừng"; phải vẫn là khẳng định.
		"dùng địa chỉ cũ nha em", "đúng như lần trước", "dung dia chi cu nha",
		# Phủ định ở vế trước (dấu câu ngắt vế) không tính.
		"Không, lấy như lần trước nha"]
	la("phủ định", {c: G.muon_lap_lai(c) for c in khong}, {c: False for c in khong})
	la("khẳng định", {c: G.muon_lap_lai(c) for c in co}, {c: True for c in co})


@ca("v789 BL-12 hội thoại Khiếu nại: không gợi ý dùng lại đơn, mở Tạo đơn, gửi món, form, QR")
def _khieu_nai():
	gy = {"viec": [{"ma": "gui_mon", "mon": ["BAWC00901"]}, {"ma": "cau_mau", "cau": "x"}, {"ma": "gui_qr"}, {"ma": "hoi_thieu"}]}
	du = {"ten": "Chị Giả", "sdt": "0900000111", "mon": [{"ma": "BAWC00901"}], "ngay": "2026-12-20", "tai_quay": 1}
	la("Khiếu nại", [v["ma"] for v in G.viec_cuoi(gy, du, True, True, "Khiếu nại")], ["cau_mau"])
	la("Khiếu nại chưa đủ ô: còn câu hỏi", [v["ma"] for v in G.viec_cuoi(gy, {}, False, False, "Khiếu nại")], ["cau_mau", "hoi_thieu"])
	la("loại khác giữ như cũ", [v["ma"] for v in G.viec_cuoi(gy, du, True, True, "Hỏi mua")], ["lap_lai", "mo_tao_don", "gui_mon"])
	la("không truyền loại: như cũ", [v["ma"] for v in G.viec_cuoi(gy, du, True, True)], ["lap_lai", "mo_tao_don", "gui_mon"])


@ca("v789 BL-12 màn hội thoại truyền loại chat (Sales chọn tay trước, trợ lý đoán sau) vào việc gợi ý")
def _truyen_loai():
	from vagabond import hop_thu_goi_y as HG

	gy = {"viec": [{"ma": "gui_qr"}], "dien": {}, "lap_lai": 1, "luc": "2026-08-15 10:00:00", "loai": "Khiếu nại", "tom_tat": "Khách phàn nàn"}
	h = {"name": "HT-1", "loai_chat": "", "loai_chat_tay": 0, "goi_y": json.dumps(gy), "goi_y_cho": None}
	with um.patch.object(HG.hop_thu, "cd", lambda: {}), um.patch.object(HG, "bat", lambda c: 1), um.patch.object(HG, "tu_dien_bat", lambda c: 0), \
			um.patch.object(HG, "_moc_don", lambda ht: None), um.patch.object(HG, "_nhap_du", lambda ht: False), \
			um.patch.object(HG, "_tin_khach_cuoi", lambda ht: None):
		la("trợ lý đoán Khiếu nại", [v["ma"] for v in HG.cho_hoi_thoai(dict(h))["viec"]], [])
		la("Sales chọn Hỏi mua thắng", [v["ma"] for v in HG.cho_hoi_thoai(dict(h, loai_chat="Hỏi mua", loai_chat_tay=1))["viec"]], ["lap_lai", "gui_qr"])


@ca("v789 BL-07 đang đọc tin mới: khoá việc cũ tới khi có gợi ý mới, quá 10 phút sau hẹn đọc thì mở")
def _dang_doc():
	nay = datetime.datetime(2026, 8, 15, 10, 0, 0)
	la("chưa hẹn", G.dang_doc(None, nay), 0)
	la("hẹn sắp tới", G.dang_doc(nay + datetime.timedelta(seconds=20), nay), 1)
	la("trễ 5 phút vẫn khoá", G.dang_doc(nay - datetime.timedelta(minutes=5), nay), 1)
	la("trễ 11 phút mở", G.dang_doc(nay - datetime.timedelta(minutes=11), nay), 0)
	# Codex #736 vòng 2: lượt quét đã xoá hẹn (goi_y_cho trống) mà việc nền chưa ghi gợi ý mới.
	cu, moi = "2026-08-15 09:50:00", nay - datetime.timedelta(seconds=40)
	la("hẹn đã xoá, tin khách mới hơn gợi ý: vẫn khoá", G.dang_doc(None, nay, moi, cu), 1)
	la("tin khách mới hơn, chưa có gợi ý nào: khoá", G.dang_doc(None, nay, moi, None), 1)
	la("gợi ý đã theo tin mới nhất: mở", G.dang_doc(None, nay, moi, str(moi)), 0)
	la("gợi ý mới hơn tin (tin bị bỏ): mở", G.dang_doc(None, nay, moi, str(nay)), 0)
	la("việc nền hỏng, quá 10 phút sau tin: mở", G.dang_doc(None, nay, nay - datetime.timedelta(minutes=11), "2026-08-15 09:30:00"), 0)
	la("chưa có tin khách: mở", G.dang_doc(None, nay, None, cu), 0)


@ca("v789 BL-07 màn hội thoại: sau khi lượt quét nhận việc (xoá hẹn), nút việc cũ vẫn khoá tới khi ghi gợi ý mới")
def _dang_doc_sau_nhan_luot():
	from vagabond import hop_thu_goi_y as HG

	nay = datetime.datetime.now().replace(microsecond=0)
	moi = nay - datetime.timedelta(seconds=30)
	gy = {"viec": [{"ma": "gui_qr"}], "dien": {}, "luc": str(nay - datetime.timedelta(minutes=5)), "loai": "Hỏi mua", "tom_tat": "x"}
	h = {"name": "HT-1", "loai_chat": "", "loai_chat_tay": 0, "goi_y": json.dumps(gy), "goi_y_cho": None}
	with um.patch.object(HG.hop_thu, "cd", lambda: {}), um.patch.object(HG, "bat", lambda c: 1), um.patch.object(HG, "tu_dien_bat", lambda c: 0), \
			um.patch.object(HG, "_moc_don", lambda ht: None), um.patch.object(HG, "_nhap_du", lambda ht: False), \
			um.patch.object(HG, "now_datetime", lambda: nay), um.patch.object(HG, "_tin_khach_cuoi", lambda ht: moi):
		la("hẹn trống, tin khách mới hơn gợi ý: khoá", HG.cho_hoi_thoai(dict(h))["dang_doc"], 1)
		la("đã ghi gợi ý theo tin mới: mở", HG.cho_hoi_thoai(dict(h, goi_y=json.dumps(dict(gy, luc=str(moi)))))["dang_doc"], 0)


@ca("v789 màn hình chạy thật trong node: Đổi món thay món cũ, gợi ý món cũ mất, câu Gửi món theo số mới, Sau 2 giờ giữ phút, nút việc khoá lúc đang đọc")
def _hanh_vi():
	tep = os.path.join(os.path.dirname(os.path.abspath(__file__)), "hanh_vi", "goi_y_dung_y_789.js")
	r = subprocess.run(["node", tep], capture_output=True, text=True, timeout=90)
	try:
		kq = json.loads(r.stdout.strip().splitlines()[-1])
	except Exception:
		kq = {"loi": (r.stdout + r.stderr)[-1200:]}
	la("không lỗi", kq.get("loi"), None)
	for k, v in sorted((kq.get("kq") or {}).items()):
		la(k, v[0], v[1])
	dung("có đủ ca hành vi", len(kq.get("kq") or {}) >= 14)
