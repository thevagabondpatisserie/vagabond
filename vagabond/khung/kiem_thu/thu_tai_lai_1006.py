# -*- coding: utf-8 -*-
"""v1006 (anh Việt 24/12/2026): "ở trên đầu bên cái nút home của tất cả mọi màn thì nên làm thêm một nút
refresh để tải lại màn đang nhìn".

Ca chạy NGUYÊN app_bep.js trong node (hanh_vi/tai_lai_1006.js), bấm đúng nút #vgbTai, máy chủ giả ở tầng
fetch. Chỗ giữ vị trí cuộn cần trình duyệt thật: cong_cu/ui_b/kich_ban_1006_tai_lai.cjs."""

import json
import re
import subprocess
from pathlib import Path

from vagabond.khung.kiem_thu.nen import ca, dung, la

GOC = Path(__file__).resolve().parents[3]
BEP = GOC / "vagabond" / "public" / "js" / "bep"


def _chay():
	r = subprocess.run(["node", "vagabond/khung/kiem_thu/hanh_vi/tai_lai_1006.js"], cwd=GOC, capture_output=True, text=True, timeout=120)
	la("node chạy được " + r.stderr[-600:], r.returncode, 0)
	k = json.loads(r.stdout)
	la("không lỗi", k.get("loi"), None)
	return k


@ca("v1006 nút Tải lại: hỏi lại máy chủ cho đúng màn đang đứng, một nút cạnh Trang chủ ở mọi màn, không mất phần đang nhập, không im lặng khi hỏng (chạy nguyên app)")
def _tai_lai_ca_app():
	k = _chay()
	la("có số mới, ở nguyên màn, không tải cả app", k["tai_lai"],
		{"goi": 1, "hoi": 0, "cau": "", "so_moi": "2", "chong_nhu_cu": 1, "tai_ca_app": 0, "dang_quay": "true"})
	la("bấm đúp không hỏi thêm, xong thì hết quay và bấm lại được", [k["bam_dup"], k["het_quay"], k["bam_lai_sau"]], [1, "false", 2])
	la("trang chủ và màn trong, giao diện cũ và mới: đúng một nút, ngay sau Trang chủ", k["vi_tri"], ["Tai / Home,Tai,Act"] * 2)
	la("đang gõ, bấm Huỷ: không tải, chữ còn", k["go_do_huy"], {"goi": 0, "hoi": 1, "cau": "", "con_chu": "đang gõ"})
	la("đang gõ, đồng ý: tải", k["go_do_dong_y"]["goi"], 1)
	la("tải xong thì không hỏi nữa", k["tai_xong_khong_hoi_nua"], {"goi": 1, "hoi": 0, "cau": ""})
	la("ô tìm không phải nhập liệu", k["o_tim"], {"goi": 1, "hoi": 0, "cau": ""})
	for x in ("chua_luu", "dang_do"):
		la(x + ": không tải", k[x]["goi"], 0)
		dung(x + ": báo lưu trước", "chưa lưu" in k[x]["cau"])
	la("màn có cách tải riêng thì chạy cách đó", k["rieng"], {"goi": 0, "hoi": 0, "cau": "", "rieng": 1})
	la("mất mạng: có câu báo, nội dung cũ còn", k["mat_mang"], {"cau": 1, "con_noi_dung": 1})
	la("màn không hỏi máy chủ: nói thật", k["khong_hoi_may_chu"], 1)
	la("Chi tiết máy đọc lại từ máy chủ", k["chi_tiet_may"], {"goi": 1, "ten": "Máy giả mới"})
	la("Tính tiền: đọc lại giá, giữ khách đang gõ và giỏ hàng", k["tinh_tien"], {"co_o": 1, "goi": 1, "hoi": 0, "ten": "Khách giả", "mon": 1})
	la("Tính tiền mất mạng: báo, quầy vẫn bán được bằng bản cũ", k["tinh_tien_mat_mang"], {"bao": 1, "con_cau_hinh": 1, "mon": 1})
	la("Codex #986: đã sang màn khác thì câu trả lời về muộn không vẽ đè (Việc hôm nay, Dự chi, bảng Việc hôm nay, Cài đặt tự động hoá, Gom yêu cầu mua, danh sách Dự chi)", k["muon"], ["1 Màn khác"] * 6)
	la("Codex #986: Biên tập menu sửa và tự lưu xong trong lúc chờ thì bản cũ về muộn không đè lên", k["bien_tap"], "mới")


@ca("v1006 ca chốt: không màn nào tự đặt nút tải lại thứ hai trên đầu màn; cách riêng khai bằng taiLai")
def _mot_nut():
	mau = re.compile(r"action:[^,}\n]*(&#8635;|↻|rotate-cw)")
	sot = ["%s:%d" % (p.name, i) for p in sorted(BEP.glob("*.js"))
		for i, d in enumerate(p.read_text(encoding="utf-8").splitlines(), 1) if mau.search(d)]
	la("không còn action hình tải lại", sot, [])
