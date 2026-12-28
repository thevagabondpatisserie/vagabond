"""v1163: nút Bỏ lọc (dấu X) tắt hết bộ lọc ở mọi màn, dấu X xoá chữ trong mọi ô tìm (Sales xin, anh Việt giao 28/12/2026).

Chạy mã thật trên cây DOM giả (hanh_vi/bo_loc_1163.js). Màn Đơn hàng thử trên Chromium: cong_cu/ui_b/kich_ban_1163_bo_loc.cjs.
"""

import json
import os
import re
import subprocess

from vagabond.khung.kiem_thu.nen import ca, dung, la

_DAY = os.path.dirname(os.path.abspath(__file__))
_BEP = os.path.join(os.path.dirname(os.path.dirname(_DAY)), "public", "js", "bep")
_NHO = {}


def _chay():
	if not _NHO:
		r = subprocess.run(["node", os.path.join(_DAY, "hanh_vi", "bo_loc_1163.js")], capture_output=True, text=True, timeout=60)
		if r.returncode:
			raise AssertionError(r.stderr[-800:])
		_NHO.update(json.loads(r.stdout))
	return _NHO


def _doc(ten):
	with open(os.path.join(_BEP, ten), encoding="utf-8") as f:
		return f.read()


@ca("v1163 Bỏ lọc: chưa lọc gì thì không có nút; đang lọc thì nút đứng đầu hàng chip")
def _hien():
	k = _chay()
	la("chưa lọc", k["chua_loc"], [False, ["Trạng thái", "Điểm", "60 ngày", "Hạn", "Quầy 2"]])
	la("chỉ gõ tìm thì dùng dấu X của ô tìm", k["chi_tim"], False)
	la("đầu hàng", k["dau_hang"], True)


@ca("v1163 Bỏ lọc: một lần bấm tắt hết chip, khoảng ngày tự chọn, chip bật tắt và chữ tìm, màn chỉ vẽ một lần; bộ lọc bắt buộc chọn giữ nguyên")
def _mot_lan():
	k = _chay()["mot_lan"]
	la("biến lọc của màn", k["L"], {"tt": "", "diem": "", "ng": "60", "tu": "", "han": "", "ban": "q2", "gom": False, "tim": ""})
	la("số lần vẽ", k["ve"], 1)
	la("nút tự ẩn", k["con_x"], False)


@ca("v1163 Bỏ lọc: đang gõ dở trong ô tìm mà bấm nút thì cú bấm không bị rơi (nút không cướp tiêu điểm); chỗ khác giữ như cũ")
def _giu_o():
	la("chặn cướp tiêu điểm", _chay()["giu_o"], [True, False])


@ca("v1163 Bỏ lọc: màn tự hỏi máy chủ sau mỗi chip thì lần lượt chờ trả lời, câu trả lời cũ không đè bộ lọc vừa bỏ")
def _may_chu():
	k = _chay()["may_chu"]
	la("bộ lọc cuối", [k["M"], k["con_x"]], [{"tt": "", "diem": ""}, False])
	la("lượt hỏi", [json.loads(x) for x in k["goi"]], [{"tt": "", "diem": "a"}, {"tt": "", "diem": ""}])


@ca("v1163 Bỏ lọc: đang chờ mà người dùng sang màn khác thì dừng, không kéo về màn cũ, không khoá nút")
def _roi_man():
	la("kết quả", _chay()["roi_man"], {"khac": 1, "goi": 1, "khoa": 0, "gom": None})


@ca("v1163 Bỏ lọc: màn có cách bỏ lọc riêng dùng đúng một nút trên hàng chip, không còn nút thứ hai trong màn")
def _rieng():
	la("khai riêng", _chay()["rieng"], [True, True, True, True])
	for tep, ma in (("10-bill-quay.js", "pbo"), ("12-van-don.js", "vdxoa"), ("47-bang-sang.js", "bsbo"), ("60-tuyen-dung.js", "tdbo"), ("63-don-dat-truoc.js", "sddbo")):
		s = _doc(tep)
		dung(tep + " khai nút", f"bo: '{ma}'" in s)
		dung(tep + " có chỗ nghe", f"[data-{ma}]" in s)
		la(tep + " nút tự vẽ", len(re.findall(rf"data-{ma}(?:=\"1\"|\s)", s)), 0)


@ca("v1163 ô tìm: chạm dấu X cuối ô thì xoá chữ và báo cho màn; chạm giữa ô, ô ghi chú, ô số, ô trống thì không đụng")
def _o_tim():
	k = _chay()["o"]
	la("cuối ô", k["cuoi"], ["", "input: change:"])
	la("ô chỉ nghe Enter", k["enter"], ["", "input: change: keydownEnter:"])
	la("ô Gõ tên", k["go_ten"], ["", "input: change:"])
	for ten, gt in (("giua", "abc"), ("thuong", "abc"), ("so", "12"), ("trong", "")):
		la(ten, k[ten], [gt, ""])


@ca("v1163 ô tìm chỉ nghe phím Enter phải khai data-tim-enter, không thì bấm dấu X chữ mất mà danh sách vẫn lọc")
def _enter():
	thieu = []
	for tep in sorted(os.listdir(_BEP)):
		s = _doc(tep)
		for m in re.finditer(r"<input[^>]*? id=\"(\w*Tim\w*)\"(?! data-tim-enter)", s):
			i = s.find(f"getElementById('{m.group(1)}')")
			doan = s[i : i + 700] if i >= 0 else ""
			if "'Enter'" in doan and not re.search(r"oninput|onchange|'input'|'change'", doan):
				thieu.append(tep + " " + m.group(1))
	la("ô thiếu khai", thieu, [])
