# -*- coding: utf-8 -*-
"""v926: màn chi tiết máy (Thiết bị và bảo trì) luôn có khung Thông tin máy đủ dòng.

Anh Việt 21/12/2026: "bấm vào máy thì không xem được thông tin của máy, số series". Trước đây ô trống bị giấu
nên máy chỉ có hãng thì chỉ thấy một dòng, nút Sửa máy nằm cuối màn sau Nhật ký. Nay: Hãng, Model, Số seri,
Công suất, Bảo hành, Giá trị luôn hiện, dòng trống ghi "chưa có", Kho có nút Chụp tem để bổ sung ngay dưới khung.

Dữ liệu giả.
"""
import json
import os
import subprocess

from vagabond.khung.kiem_thu.nen import ca, la


@ca("v926 chi tiết máy: khung Thông tin máy đủ 6 dòng, dòng trống ghi chưa có, nút chụp tem bổ sung mở form sửa")
def _thong_tin_may():
	goi = os.path.normpath(os.path.join(os.path.dirname(__file__), "hanh_vi", "thong_tin_may_926.js"))
	r = subprocess.run(["node", goi], capture_output=True)
	la("node chạy được: " + r.stderr.decode("utf-8")[:300], r.returncode, 0)
	k = json.loads(r.stdout.decode("utf-8") or "{}")
	la("không nổ ngầm", k.get("no_nen"), [])
	la("máy chỉ có hãng: đủ khung, 5 dòng chưa có, có nút chụp tem", k.get("chi_hang"),
		{"khung": True, "chua_co": 5, "hang": True, "nut": True})
	la("bấm Chụp tem để bổ sung mở form sửa, giữ ô đã có", k.get("bam_bo_sung"), {"mo_form": True, "hang_giu": "HÃNG GIẢ"})
	la("máy đủ thông tin: hiện từng giá trị, ảnh tem bấm xem, không còn nút", k.get("du"),
		{"chua_co": 0, "seri": True, "model": True, "cs": True, "bh": True, "gt": True, "anh_tem": True, "nut": False, "thieu": False})
	la("người không sửa được: chưa có + câu nhắc Kho, không nút", k.get("khong_sua"), {"chua_co": 6, "nut": False, "nhac": True})
	la("có ảnh tem mà còn thiếu: nút Bổ sung thông tin", k.get("co_tem_thieu"), True)
	la("mã TB hiện trên màn chi tiết và mọi dòng danh sách (anh Việt 21/12)", k.get("ma_tb"), {"ct": True, "ds": True})
	la("phép thuần: giá trị 0 là thiếu, bảo hành hết hạn vẫn hiện", k.get("thuan"),
		"Hãng:H|Model:-|Số seri:-|Công suất:-|Bảo hành:Hết bảo hành từ 15/12/2026|Giá trị:-")
