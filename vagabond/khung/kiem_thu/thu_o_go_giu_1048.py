"""v1048 (anh Việt 25/12/2026): gõ telex ở ô tìm, chữ w thành ư thì gõ tiếp không được, bàn phím giật.

Nguyên nhân: gõ một nhịp là cả màn vẽ lại, ô đang gõ bị thay bằng ô mới rồi đặt con trỏ vào. Bàn phím điện
thoại quên chữ đang ghép. Nay frame() giữ nguyên ô đang gõ (vgbVeGiuO, 01-khung-app.js).

Đo bằng trình duyệt có bàn phím: cong_cu/ui_b/kich_ban_1048_go_telex.cjs.
"""

import glob
import json
import os
import re
import subprocess

from vagabond.khung.kiem_thu.nen import ca, dung, la

_DAY = os.path.dirname(os.path.abspath(__file__))
_BEP = os.path.join(os.path.dirname(os.path.dirname(_DAY)), "public", "js", "bep")

# Chỗ được đặt lại con trỏ: khung app (đường dự phòng của vgbVeGiuO), dòng số lượng Kế hoạch mua hàng chỉ
# đặt khi ô đã bị thay, nút chèn chữ vào ô (bài đăng, tin nhắn khách), và thẻ đơn cạnh khung chat khi lượt
# tải nền đã thay ô. Màn Tính tiền hai cột: ô tìm món là CHÍNH ô cũ gắn lại vào màn mới, chỉ trả con trỏ khi đang gõ dở.
_DUOC_DAT_TRO = {"01-khung-app.js": 1, "09-tinh-tien-quay.js": 1, "70-gom-mua.js": 1, "75-bai-dang.js": 1, "97-hop-thu.js": 2}


def dat_lai_tro(ma):
	"""Số chỗ focus lại một ô rồi đặt con trỏ: dấu vết của màn tự chữa sau khi ô đang gõ bị thay."""
	return len(re.findall(r"\.focus\([^)]*\)[^\n]{0,120}\n?[^\n]{0,40}\.setSelectionRange\(", ma))


@ca("v1048 ô đang gõ: màn vẽ lại vẫn là ô đó, đủ chữ, không đặt lại con trỏ, không gắn chồng lượt nghe")
def _giu_o():
	r = subprocess.run(["node", os.path.join(_DAY, "hanh_vi", "o_go_giu_1048.js")], capture_output=True, text=True, timeout=60)
	dung(r.stderr[-400:] or "chạy được", r.returncode == 0)
	k = json.loads(r.stdout)
	dung("giữ được ô", k["giu"])
	dung("đúng ô cũ còn trên trang", k["cungNut"])
	la("chữ người gõ thắng chữ của bản vẽ", k["chu"], "wh")
	la("không focus lại", k["focusLai"], 0)
	la("danh sách là bản mới", k["dong"], "BC")
	la("quanh ô không nhân đôi", k["quanh"], [1, 1, 1, 1])
	la("đúng thứ tự", k["thuTu"], "P DIV DIV U")
	la("lượt nghe của bản vẽ trước đã gỡ", k["ngheCu"], 0)
	la("vừa bấm chip thì vẽ mới", k["bamChip"], [False, False, ""])
	la("Enter, màn chỉ cắt khoảng trắng: giữ chữ", k["enterGiu"], "wh ")
	la("Enter, màn nhận chữ rồi xoá ô: ô trống", k["enterXoa"], "")
	la("sang màn khác thì vẽ mới", k["manKhac"], [False, False])
	la("khung quanh ô đổi hẳn: giữ chữ, đặt con trỏ một lần", k["doiKhung"], [False, "whip", 1])
	la("cuộn sau khi gõ tìm vẫn được ghi, một lượt nghe (Codex #1020)", k["cuon"], [100, True, 250, 1])
	la("hai ô trùng khoá thì không đoán", k["trung"], False)
	la("nhận ra khung chờ, không nhầm khung có nút", k["cho"], [True, True, False, False])


@ca("v1048 ô đang gõ: frame() vẽ qua vgbVeGiuO, không màn nào tự đặt lại con trỏ sau khi vẽ")
def _mot_noi():
	with open(os.path.join(_BEP, "01-khung-app.js"), encoding="utf-8") as f:
		khung = f.read()
	than = khung[khung.index("\nfunction frame("):]
	than = than[:than.index("\n}\n")]
	dung("frame vẽ qua vgbVeGiuO", "vgbVeGiuO(root, " in than)
	la("frame không tự gán innerHTML cho cả màn", than.count("root.innerHTML ="), 0)
	thua = {}
	for tep in sorted(glob.glob(os.path.join(_BEP, "*.js"))):
		ten = os.path.basename(tep)
		with open(tep, encoding="utf-8") as f:
			so = dat_lai_tro(f.read())
		if so > _DUOC_DAT_TRO.get(ten, 0):
			thua[ten] = so
	la("màn tự đặt lại con trỏ (dùng vgbVeGiuO thay vào)", thua, {})
	la("phép dò biết đỏ", dat_lai_tro("i.focus(); var n = 1; i.setSelectionRange(n, n);"), 1)
