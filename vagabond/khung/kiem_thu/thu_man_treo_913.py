# -*- coding: utf-8 -*-
"""v913 (Test chấm công 20/12/2026): "bấm vào hiện lên như vậy không xem được đơn": màn Phiếu yêu cầu
sản xuất đứng mãi ở đồng hồ cát.

Màn async vẽ khung chờ rồi hỏi máy chủ. Lỗi (thiếu quyền, hết giờ, mất mạng) đã thành câu rõ ở
rawCall nhưng không ai bắt: render() trả promise ra, gần 300 hàm bọc go(function () { scrX(); })
bỏ đi, màn đứng ở khung chờ mãi mãi.

Ca chạy THẬT render, vgbManHong và màn scrMRList trong node (hanh_vi/man_treo_913.js):
- thiếu quyền: thẻ lỗi nói chưa có quyền xem mục này, nút Thử lại; mã cũ: còn đồng hồ cát;
- Thử lại khi máy chủ ổn: màn vẽ lại danh sách;
- hết giờ: câu lỗi thật, không nói nhầm thiếu quyền;
- đã sang màn khác: lỗi của màn cũ không vẽ đè màn mới;
- màn đã vẽ nội dung thật: lỗi phụ không che nội dung.
Ca chốt: không còn hàm bọc go(function () { scrX(...); }) bỏ promise của màn."""

import json
import re
import subprocess
from pathlib import Path

from vagabond.khung.kiem_thu.nen import ca, dung, la

GOC = Path(__file__).resolve().parents[3]
BEP = GOC / "vagabond" / "public" / "js" / "bep"


@ca("v913 màn đứng đồng hồ cát: lỗi máy chủ thành thẻ lỗi có câu và nút Thử lại, không vẽ đè màn mới, không che nội dung đã vẽ (chạy render, scrMRList thật)")
def _man_treo_node():
	r = subprocess.run(["node", "vagabond/khung/kiem_thu/hanh_vi/man_treo_913.js"], cwd=GOC, capture_output=True, text=True, timeout=60)
	la("node chạy được " + r.stderr[-600:], r.returncode, 0)
	k = json.loads(r.stdout)
	la("thiếu quyền: hết đồng hồ cát, có thẻ lỗi nói quyền, có nút Thử lại", k["thieu_quyen"],
		{"con_dong_ho": 0, "co_the_loi": 1, "noi_quyen": 1, "co_nut_thu_lai": 1})
	la("Thử lại khi máy chủ ổn: gọi lại một lần, vẽ danh sách", k["thu_lai"], {"goi_lai": 1, "het_the_loi": 1, "co_o_tim": 1})
	la("hết giờ: câu thật, không nói thiếu quyền", k["het_gio"], {"co_cau": 1, "khong_noi_quyen": 1})
	la("đã sang màn khác: giữ màn mới", k["da_sang_man_khac"], {"giu_man_moi": 1})
	la("đã vẽ nội dung thật: giữ nội dung", k["da_ve_that"], {"giu_noi_dung": 1})
	la("nhận khung chờ: chỉ đồng hồ cát, kèm dòng Đang...; không nhận dòng có nút hay nội dung thật", k["dang_cho"], "1100")


@ca("v913 ca chốt: mọi hàm bọc go(function () { scrX(...); }) trả promise của màn để render() bắt được lỗi")
def _khong_con_boc_bo_promise():
	mau = re.compile(r"go\(function \(\) \{ (?!return)scr\w+\([^;{}]*\); \}")
	sot = []
	for p in sorted(BEP.glob("*.js")):
		for i, d in enumerate(p.read_text(encoding="utf-8").splitlines(), 1):
			if mau.search(d):
				sot.append("%s:%d" % (p.name, i))
	la("không còn hàm bọc bỏ promise", sot[:10], [])
	dung("render() gắn lớp bắt lỗi", "vgbManHong(e, lan)" in (BEP / "01-khung-app.js").read_text(encoding="utf-8"))


@ca("v913 (Codex #883) NGUYÊN app_bep.js: bấm ô Phiếu yêu cầu sản xuất ở trang chủ, máy chủ trả 403 thiếu quyền qua fetch thật thì hiện thẻ lỗi, không còn đồng hồ cát; Thử lại khi đã có quyền thì vẽ danh sách")
def _man_treo_ca_app():
	"""Đi đúng đường người dùng: vgbGo('Manufacture') -> hàm bọc go(...) -> render() -> scrMRList, lỗi qua
	rawCall, srvErr, api thật (hanh_vi/man_treo_913_app.js). App trên main cũ: còn đồng hồ cát, không thẻ lỗi.
	Trả hàm bọc của ô này về dạng cũ (bỏ return): cũng đỏ."""
	r = subprocess.run(["node", "vagabond/khung/kiem_thu/hanh_vi/man_treo_913_app.js"], cwd=GOC, capture_output=True, text=True, timeout=120)
	la("node chạy được " + r.stderr[-600:], r.returncode, 0)
	k = json.loads(r.stdout)
	la("thiếu quyền: đã hỏi máy chủ, hết đồng hồ cát, thẻ lỗi nói quyền kèm câu máy chủ", k.get("thieu_quyen"),
		{"da_hoi_may_chu": 1, "con_dong_ho": 0, "co_the_loi": 1, "noi_quyen": 1, "cau_may_chu": 1})
	la("có nút Thử lại", k.get("co_nut_thu_lai"), 1)
	la("Thử lại khi đã có quyền: vẽ danh sách phiếu", k.get("thu_lai"), {"het_the_loi": 1, "co_phieu": 1})
