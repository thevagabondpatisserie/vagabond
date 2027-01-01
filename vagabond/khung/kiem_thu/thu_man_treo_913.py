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


def _kq_cua_toi_moi(tb_tt="moi", ip="203.0.113.5"):
	"""Câu trả lời cua_toi tối thiểu, phần điều kiện và câu chặn dựng bằng phép thuần THẬT (như cua_toi)."""
	from vagabond import cham_cong as cc
	cd = {"kiem": "wifi_dinh_vi", "chi_thiet_bi": 1, "ngoai_vi_tri_cho_duyet": 0}
	d = [{"ma": "d1", "ten": "Điểm Giả", "ip": ["203.0.113.5"], "vi_do": 10.77, "kinh_do": 106.69, "ban_kinh": 100}]
	dy = {"anh": 0, "vi_tri": 1, "thiet_bi": 1, "phien_ban": cc.PHIEN_BAN_DONG_Y}
	dk = cc.kiem_dieu_kien(cd, d, ip, None, None, "dung" if tb_tt == "dau" else tb_tt, dy)
	cc.dk_luc_mo_man(dk["dk"])
	cm = cc.chan_luc_mo_man(dk["chan"], tb_tt)
	return {"co_ho_so": 1, "ho_ten": "Nhân Viên Giả", "bay_gio": "2026-12-20 07:55", "nut": {"viec": "vao", "chu": "Vào ca"},
		"ca": None, "dk": dk["dk"], "chan": cm["chan"], "gui_tb": cm["gui_tb"], "cho_duyet": dk["cho_duyet"],
		"dong_y": dy, "phien_ban_dong_y": cc.PHIEN_BAN_DONG_Y, "chup_anh": 0, "anh_dang_ky": "", "gan_day": [],
		"tb_tt": tb_tt, "kiem": cd["kiem"], "viec": None}


@ca("v913 (Codex #883 vòng 2) câu chặn lúc mở màn Chấm công: điện thoại mới chỉ vướng thiết bị thì không chặn ở app (bấm để gửi duyệt); đang chờ duyệt cũng không chặn (v1337); bị từ chối, sai mạng vẫn chặn")
def _chan_luc_mo_man():
	from vagabond import cham_cong as cc
	la("máy mới chỉ vướng thiết bị: không chặn, bấm sẽ gửi duyệt", cc.chan_luc_mo_man(cc.CAU_TB_MOI, "moi"), {"chan": "", "gui_tb": 1})
	tc = "Quản lý đã từ chối thiết bị này. Dùng điện thoại đã đăng ký."
	la("máy bị từ chối: vẫn chặn", cc.chan_luc_mo_man(tc, "tu_choi"), {"chan": tc, "gui_tb": 0})
	la("máy mới nhưng sai mạng: chặn theo mạng", cc.chan_luc_mo_man("Chưa kết nối Wifi công ty. Kết nối rồi bấm lại.", "moi")["gui_tb"], 0)
	la("không chặn gì", cc.chan_luc_mo_man("", "dung"), {"chan": "", "gui_tb": 0})
	k = _kq_cua_toi_moi()
	la("đủ đường cua_toi: máy mới, đúng Wifi", (k["chan"], k["gui_tb"]), ("", 1))
	k = _kq_cua_toi_moi("cho")
	la("v1337 máy chờ duyệt, đúng Wifi: không chặn, lượt chờ duyệt, nói rõ giờ vẫn ghi", (k["chan"], k["cho_duyet"], "vẫn được ghi" in k["dk"][-1]["cach"]), ("", 1, True))
	dung("v1337 máy chờ duyệt mà sai mạng: vẫn chặn theo mạng", "Wifi" in _kq_cua_toi_moi("cho", ip="198.51.100.1")["chan"])
	dung("máy bị từ chối, đúng Wifi: vẫn chặn", "từ chối" in _kq_cua_toi_moi("tu_choi")["chan"])


@ca("v913 (Codex #883 vòng 2) NGUYÊN app_bep.js: điện thoại mới bấm nút Vào ca thì app gọi máy chủ chấm (để gửi duyệt thiết bị) và báo đã gửi quản lý duyệt, không dừng ở câu chặn")
def _vao_ca_may_moi_app():
	"""Đi đúng đường người dùng: scrCc -> ccVe -> bấm nút chấm (ccBam thật), câu trả lời cua_toi dựng từ
	phép thuần thật. Trước v913: app hiện "Thiết bị mới..." rồi thôi, số lời gọi cham bằng 0."""
	import os
	env = dict(os.environ, KQ_CUA_TOI=json.dumps(_kq_cua_toi_moi(), ensure_ascii=False))
	r = subprocess.run(["node", "vagabond/khung/kiem_thu/hanh_vi/cham_tb_moi_913_app.js"], cwd=GOC, capture_output=True, text=True, timeout=120, env=env)
	la("node chạy được " + r.stderr[-600:], r.returncode, 0)
	k = json.loads(r.stdout)
	la("có nút chấm, màn nói bấm để gửi duyệt", (k.get("co_nut"), k.get("man_noi_bam_de_gui")), (1, 1))
	la("bấm Vào ca: gọi máy chủ chấm đúng một lần, kèm mã máy " + json.dumps(k.get("toast"), ensure_ascii=False),
		(k.get("so_lan_goi_cham"), k.get("gui_ma_may")), (1, 1))
	la("báo giờ đã ghi, chờ duyệt điện thoại", k.get("toast_da_ghi"), 1)
