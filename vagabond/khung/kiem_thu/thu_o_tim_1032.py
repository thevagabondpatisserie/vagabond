"""v1032 (anh Việt 24/12/2026): bấm vào ô tìm thì vòng viền ôm ô chữ bên trong, lệch khung bo tròn; và ô tìm trên màn
Trợ lý trả lời khách.

Vị trí vòng thật đo bằng trình duyệt: cong_cu/ui_b/chup.cjs và quet_man.cjs (phép đo "vòng ô gõ lệch khung").
Ca ở đây canh để khung mới có ô gõ không viền không bị bỏ sót.
"""

import glob
import json
import os
import re
import subprocess

from vagabond.khung.kiem_thu.nen import ca, dung, la

_DAY = os.path.dirname(os.path.abspath(__file__))
_BEP = os.path.join(os.path.dirname(os.path.dirname(_DAY)), "public", "js", "bep")


def _doc(ten):
	with open(os.path.join(_BEP, ten), encoding="utf-8") as f:
		return f.read()


@ca("v1032 ô gõ: mọi khung có ô gõ không viền bên trong đều khai trong UIB_KHUNG_GO, vòng vẽ trên khung")
def _khung_go():
	ui = _doc("81-ui-b.js")
	khai = re.search(r"var UIB_KHUNG_GO = ':is\(([^)]*)\)'", ui).group(1).split(",")
	thay = set()
	for tep in glob.glob(os.path.join(_BEP, "*.js")):
		with open(tep, encoding="utf-8") as f:
			for chon, than in re.findall(r"([.#][\w\-. ]+) input\{([^}]*)\}", f.read()):
				if re.search(r"(^|;)border:\s*(0|none)\b", than):
					thay.add(chon.strip())
	dung("có tìm thấy khung", len(thay) >= 4)
	la("khung chưa khai", sorted(thay - set(khai)), [])
	dung("vòng trên khung", "UIB_KHUNG_GO + ':has(input:focus-visible){outline:2px" in ui)
	dung("ô chữ bên trong không vẽ vòng", "UIB_KHUNG_GO + ':has(input:focus-visible) input:focus-visible{outline:0}'" in ui)


@ca("v1032 ô tìm cài đặt trợ lý: ra đúng dòng, cả mục khi khớp tên mục, lựa chọn cùng câu hỏi hiện cùng nhau, nút Lưu kết nối luôn theo dòng của thẻ")
def _tim_cai_dat():
	r = subprocess.run(["node", os.path.join(_DAY, "hanh_vi", "o_tim_1032.js")], capture_output=True, text=True, timeout=60)
	dung(r.stderr[-400:] or "chạy được", r.returncode == 0)
	k = json.loads(r.stdout)
	la("ô trống hiện tất cả", k["trong"], "bat cd1 cd2 ig zl phuIg chonIg luu")
	la("tên kênh", k["ig"], "ig phuIg chonIg luu")
	la("chữ hoa", k["zalo"], "zl luu")
	la("tên mục, không dấu", k["muc"], "ig zl phuIg chonIg luu")
	la("một lựa chọn", k["chon"], "cd1 cd2")
	la("không khớp", k["khong"], "")
	la("nhãn trong nút chip, các nút không dính chữ vào nhau (Codex #1007)", k["chip"], [True, True])
	dung("chữ trong ô gõ", "Giao hàng" in k["o_go"])
	la("nguồn tin chỉ so tên lựa chọn", k["nguon"], "Meta Pancake")
