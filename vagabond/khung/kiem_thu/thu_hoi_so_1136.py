# -*- coding: utf-8 -*-
"""v1136: hỏi số thì dùng ô số, không dùng hộp văn bản; màn Nhận bánh báo máy in (anh Việt 28/12/2026)."""

import glob
import json
import os
import re
import subprocess

from vagabond.khung.kiem_thu.nen import ca, dung, la

GOI = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
HOI_SO = re.compile(r"(?i)số (tem|lượng|nhận|bánh|cái|món)|tồn đầu|bao nhiêu|OTP|nhập \d* ?số|nn/tt")


def hoi_so_bang_o_chu(ma):
	"""Các lời gọi promptSheet hỏi con số mà vẫn mở ô văn bản. THUẦN."""
	ra = []
	for d in ma.split("\n"):
		i = d.find("promptSheet(")
		if i < 0 or "function promptSheet" in d:
			continue
		if HOI_SO.search(d[i:]) and not re.search(r"(?i)lý do|vì sao", d[i:]) and not re.search(r", '(so|ma)'[,)]", d[i:]):
			ra.append(d.strip()[:90])
	return ra


@ca("v1136 không màn nào hỏi số lượng, mã OTP hay ngày bằng hộp văn bản nhiều dòng")
def _quet():
	la("bắt được kiểu cũ", len(hoi_so_bang_o_chu("await promptSheet('Số tem cần in cho món này', 'Nhập 0 nếu không cần tem');")), 1)
	la("hỏi lý do thì vẫn là ô chữ", hoi_so_bang_o_chu("await promptSheet('Lý do trả lại', 'Nhập lý do');"), [])
	sot = []
	for t in sorted(glob.glob(os.path.join(GOI, "public", "js", "bep", "*.js"))):
		sot += [os.path.basename(t) + ": " + x for x in hoi_so_bang_o_chu(open(t, encoding="utf-8").read())]
	la("không còn chỗ nào", sot, [])


@ca("v1136 hộp hỏi số và dòng báo máy in chạy thật (hanh_vi/hoi_so_1136.js)")
def _chay():
	r = subprocess.run(["node", os.path.join(GOI, "khung", "kiem_thu", "hanh_vi", "hoi_so_1136.js")],
		capture_output=True, text=True, timeout=60)
	la("node chạy được " + r.stderr[-600:], r.returncode, 0)
	k = json.loads(r.stdout)
	la("ô số một dòng, điền sẵn 1, chọn sẵn để gõ đè", k["so"], [False, True, "1", 1])
	la("Enter là xác nhận", k["enter"], ["12", 1])
	la("số 0 điền sẵn không bị mất, Huỷ trả null", [k["so_0"], k["huy"]], ["0", None])
	la("mã OTP không chấm hàng nghìn, giữ số 0 đầu", [k["ma"], k["ma_tra"]], [[True, False], "012345"])
	la("lý do vẫn là ô nhiều dòng, Enter xuống dòng", k["chu"], [True, False])
	la("đúng máy của điểm", k["san_sang"], ["xanh", "Máy in tem sẵn sàng: HPRT", "", 0])
	dung("đang dò thì chưa kết luận", "Đang tìm" in k["dang_do"][1])
	la("máy của nơi khác: mời đổi đúng nơi đó", [k["nham_diem"][0], k["nham_diem"][2]], ["vang", "Kho B - TV"])
	dung("nói rõ nơi đang nối và nơi đang chọn", "của Kho B, chưa phải của Kho A" in k["nham_diem"][1])
	dung("không thấy máy", "Không thấy máy in tem của Kho A" in k["khong_thay"][1] and not k["khong_thay"][2])
	dung("không có QZ Tray: in bằng hộp của trình duyệt, nói rõ máy và khổ, có lối cài", "hộp in của trình duyệt" in k["khong_qz"][1]
		and "HPRT, khổ 40 x 30mm" in k["khong_qz"][1] and k["khong_qz"][3] == 1)
	la("QZ đã tắt thì không tin danh sách máy cũ", k["qz_tat_con_ten_cu"], k["khong_qz"])
	dung("điện thoại", "Ghi trước, in sau" in k["dien_thoai"][1])
	dung("chưa khai máy", "chưa khai máy in tem" in k["chua_khai"][1])
	a = k["app"]
	la("nguyên app: dòng món có hai ô số điền sẵn, bánh đóng hộp chỉ có ô bánh, không ô văn bản", [a["dau"], a["hop_van_ban"]], [["8", "1", False], False])
	la("gõ 1200 thấy 1.200; để bánh về 0 thì tem về 0; nút đếm đủ tem", a["thay"], ["1.200", "1.500", "", "Đã nhận, in 1.503 tem"])
	la("bộ gõ tiếng Việt", a["bo_go"], "2")
	la("máy chủ nhận đúng số bánh, số tem; tem 0 là ý người gõ; món để 0 không gửi", [[d["ma_hang"], d["so_luong"], d["so_tem"]] for d in a["gui"]],
		[["A", 1200, 1500], ["B", 6, 0], ["C", 3, 3]])
	la("sửa đợt: ô số điền sẵn số cũ, gửi 1200, gõ 0 để xoá đợt", [a["dot_san"], a["dot"], a["dot_0"]], [["INPUT", "7"], [["D", "1", 1200]], 0])
	la("mã OTP giữ số 0 đầu, không chấm", [a["otp_thay"], a["otp"]], ["012345", "012345"])


@ca("v1136 máy in tem của nơi khác: bỏ chính điểm này, máy không gắn điểm, máy không in tem")
def _noi_khac():
	from vagabond.nhan_banh import noi_khac

	diem = [{"ma": "A", "kho_tang": "Kho A"}, {"ma": "B", "kho_tang": "Kho B"}, {"ma": "C", "kho_tang": ""}]
	may = [{"diem": d, "vai_tro": v, "qz": q, "bat": 1} for d, v, q in (("A", ["tem"], "HPRT"), ("B", ["tem"], " Brother "),
		("B", ["hoa_don"], "EPSON"), ("C", ["tem"], "XP"), ("", ["tem"], "YY"), ("B", ["tem"], ""))]
	may.append({"diem": "B", "vai_tro": ["tem"], "qz": "Máy đã tắt", "bat": 0})
	la("đứng ở A", noi_khac("A", diem, may), [{"kho": "Kho B", "manh": "Brother"}])
	la("kho không thuộc điểm nào", [x["kho"] for x in noi_khac("", diem, may)], ["Kho A", "Kho B"])
