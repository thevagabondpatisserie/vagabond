# -*- coding: utf-8 -*-
"""v759: Điền từ chat, góp ý anh Việt 09/12/2026: Sổ địa chỉ giữ địa chỉ trợ lý điền; món khách nhắc tên chung.

Ô trợ lý điền đổi viền xanh dương kèm biểu tượng AI (ca chạy thật ở hanh_vi/tao_don_754.js); món khách nhắc
tên chung (vd. Panettone) tìm trong món đang bán: một món thì thêm, nhiều cỡ thì Sales chọn ở mục Món.

Bấm Điền từ chat, trợ lý điền đúng địa chỉ mới từ tin khách. Mở Sổ địa chỉ để sửa thì sổ chỉ hiện địa chỉ
cũ của khách; bấm vào là địa chỉ cũ thay luôn địa chỉ mới. Ca chốt (chạy thật hàm màn hình trong node):
  - địa chỉ đơn đang có mà chưa có trong sổ đứng đầu sổ, chip Đang chọn, AI điền, Chưa có trong sổ;
  - bấm dòng đó giữ nguyên địa chỉ và viền AI; bấm bút mở form điền sẵn địa chỉ, người nhận, lưu vào sổ;
  - địa chỉ trùng một dòng sổ (khác hoa thường, dấu cách) thì không hiện dòng riêng, dòng sổ có chip Đang chọn;
  - đơn chưa có địa chỉ thì sổ như cũ.

Mọi tên, số điện thoại, địa chỉ trong ca là dữ liệu giả.
"""

import json
import os
import subprocess

from vagabond.khung.kiem_thu.nen import ca, la

AI_DC = "Toà Nhà Thử, 32A Đường Mới, Phường Thử Hai"


@ca("v759 Sổ địa chỉ giữ địa chỉ trợ lý điền: hiện đầu sổ, bấm để giữ, bút để sửa và lưu vào sổ; trùng sổ thì chip Đang chọn")
def _so_dia_chi():
	tep = os.path.join(os.path.dirname(os.path.abspath(__file__)), "hanh_vi", "so_dia_chi_759.js")
	r = subprocess.run(["node", tep], capture_output=True, text=True, timeout=60)
	try:
		kq = json.loads(r.stdout.strip().splitlines()[-1])
	except Exception:
		kq = {"loi": (r.stdout + r.stderr)[-800:]}
	la("không lỗi", kq.get("loi"), None)
	la("đầu sổ: địa chỉ trợ lý điền, chip, sổ cũ vẫn còn", kq.get("dau_so"),
		{"co_dia_chi": 1, "chip": ["Đang chọn", "AI điền", "Chưa có trong sổ"], "so_dong_so": 1})
	la("bấm giữ: địa chỉ giữ nguyên, viền AI còn, không gọi lại, sổ đóng", kq.get("giu"), [1, 1, 0, 0])
	la("bút: form điền sẵn từ đơn", kq.get("form"), {"dia_chi": AI_DC, "nguoi_nhan": "Người Nhận Thử", "sdt_nhan": "0900000009"})
	la("lưu vào sổ đúng địa chỉ trợ lý điền", kq.get("luu"), [[AI_DC, "Người Nhận Thử", "KH-1"]])
	la("sau lưu: đơn trỏ dòng sổ mới, địa chỉ giữ", kq.get("sau_luu"), ["DC-2", 1, 1])
	la("trùng dòng sổ: không hiện dòng riêng, chip Đang chọn", kq.get("trung"), {"giu": 0, "chip": ["Đang chọn", "Đã giao 1 lần"]})
	la("đơn chưa có địa chỉ: sổ như cũ", kq.get("rong"), {"giu": 0, "chip": ["Đã giao 1 lần"]})
	la("phép thuần", kq.get("thuan"), [True, False, False])
	DAN = "Người nhận: Thử Duyên - 0900000002, Số nhà 9 Đường Mẫu"
	don, dc = [0, "Thử Duyên", "0900000002"], "Số nhà 9 Đường Mẫu"
	la("v1292 dán địa chỉ kèm người nhận: vào đơn; vào sổ đúng ô riêng; Sales đã chọn người đặt nhận thì giữ", kq.get("dan"), [
		{"don": don, "dc": dc, "so": []}, {"don": don, "dc": dc, "so": [[dc, "Thử Duyên", "0900000002"]]},
		{"don": [1, "", ""], "dc": "Người nhận: Thử Duyên - 0900000002, Số nhà 9 Đường Mẫu", "so": []},
		# Codex #1342: đơn đã có người nhận riêng thì tên máy tách chỉ vào sổ.
		{"don": [0, "Đã Chọn", "0900000009"], "dc": dc, "so": [[dc, "Thử Duyên", "0900000002"]]},
		# Lưu lỗi mạng rồi bấm lại: vẫn giữ người nhận của đơn; đơn chưa có người nhận thì vẫn điền.
		{"don": [0, "Đã Chọn", "0900000009"], "dc": dc, "so": [[dc, "Thử Duyên", "0900000002"]]},
		{"don": don, "dc": dc, "so": [[dc, "Thử Duyên", "0900000002"]]},
		# Sales tự sửa số trước khi bấm lại: đó là người Sales chọn, đơn theo sổ.
		{"don": [0, "Thử Duyên", "0900000007"], "dc": dc, "so": [[dc, "Thử Duyên", "0900000007"]]},
		# Codex #1342: có sổ địa chỉ mà Sales đã chốt người đặt nhận (kể cả mở lại đơn) thì không tách, đơn giữ nguyên.
		{"don": [1, "", ""], "dc": DAN, "so": [[DAN, "", ""]]}])


@ca("v759 món khách nhắc mà trợ lý chưa chọn mã: một món khớp thì thêm luôn, nhiều món thì gợi ý để Sales chọn, không món nào thì báo chưa khớp")
def _mon_chua_khop():
	from vagabond import hop_thu_thuan as t

	m1 = {"ma": "M1", "ten": "Panettone Một Cỡ", "gia": 100000, "anh": ""}
	m2 = {"ma": "M2", "ten": "Panettone Cỡ Khác", "gia": 50000, "anh": ""}
	la("một món khớp: thêm", t.xep_mon_chua_khop("Panettone", 2, [m1]), ("them", {"ma": "M1", "sl": 2}))
	la("nhiều món: gợi ý tối đa 4", t.xep_mon_chua_khop("Panettone", 1, [m1, m2] * 3)[1]["ds"], [m1, m2, m1, m2])
	la("không món nào: chưa khớp", t.xep_mon_chua_khop("Bánh Lạ", 1, []), ("khong", "Bánh Lạ"))
	la("dòng hỏng bị bỏ", t.xep_mon_chua_khop("X", 1, [None, {"ten": "không mã"}]), ("khong", "X"))
	sl = []
	t.doc_ai_dien('{"mon": [{"ma": "", "ten": "Panettone", "sl": 3}]}', {"M1"}, ["13h - 15h"], "2026-12-09", chua_sl=sl)
	la("doc_ai_dien ghi tên kèm số lượng", sl, [("Panettone", 3)])


@ca("v759 cửa Điền từ chat: tên món chung tìm trong món đang bán (một nguồn với ô Thêm món), cộng dồn với món trợ lý đã khớp")
def _cua_mon():
	import unittest.mock as um

	from vagabond import hop_thu_don as hd
	from vagabond.khung.kiem_thu import thu_dien_tu_chat_754 as c754

	tim = {"Panettone": [{"ma": "M1", "ten": "Tên M1", "gia": 100000, "anh": ""}],
		"Bánh Thử": [{"ma": "M1", "ten": "Tên M1", "gia": 100000, "anh": ""}, {"ma": "M3", "ten": "Tên M3", "gia": 1, "anh": ""}]}
	hoi = []

	def tim_mon(q, n):
		hoi.append((q, n))
		return tim.get(q, [])

	tra = c754._json(mon=[{"ma": "M1", "sl": 1}, {"ma": "", "ten": "Panettone", "sl": 2}, {"ma": "", "ten": "Bánh Thử", "sl": 1},
		{"ma": "", "ten": "Bánh Lạ", "sl": 1}])
	with um.patch.object(hd, "_tim_mon", tim_mon):
		kq, _ = c754._chay(tra=tra)
	la("cộng dồn món khớp tên vào món trợ lý đã khớp", kq["dien"]["mon"], [{"ma": "M1", "sl": 3, "ten": "Tên M1", "gia": 100000, "anh": ""}])
	la("nhiều món: gợi ý", [(g["ten"], g["sl"], [m["ma"] for m in g["ds"]]) for g in kq["goi_y_mon"]], [("Bánh Thử", 1, ["M1", "M3"])])
	la("không món nào: chưa khớp", kq["chua_khop"], ["Bánh Lạ"])
	la("tìm từng tên, tối đa 5 món", hoi, [("Panettone", 5), ("Bánh Thử", 5), ("Bánh Lạ", 5)])
