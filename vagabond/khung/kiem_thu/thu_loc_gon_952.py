"""v952: hàng chip lọc gọn. Mỗi bộ lọc một chip trên một hàng, bấm mới sổ lựa chọn (anh Việt chọn hướng B 22/12/2026).

Phép đọc chip và thao tác sổ, thu, chọn chạy bằng mã thật trên cây DOM giả (hanh_vi/loc_gon_952.js).
"""

import glob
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
		r = subprocess.run(["node", os.path.join(_DAY, "hanh_vi", "loc_gon_952.js")], capture_output=True, text=True, timeout=60)
		if r.returncode:
			raise AssertionError(r.stderr[-800:])
		_NHO.update(json.loads(r.stdout))
	return _NHO


def _doc(ten):
	with open(os.path.join(_BEP, ten), encoding="utf-8") as f:
		return f.read()


@ca("v952 chip lọc gọn: chưa lọc ghi tên bộ lọc, khoảng ngày ghi khoảng đang xem; Trạng thái đứng đầu; bộ lọc rỗng không hiện; mọi ô ẩn sẵn")
def _chua_loc():
	k = _chay()
	la("chip", k["chua_loc"], ["Trạng thái", "Hôm nay", "Điểm"])
	la("ô ẩn", k["dau_an"], 3)


@ca("v952 chip lọc gọn: đang lọc thì tô đậm, ghi giá trị và lên đầu hàng; Mọi ngày không tô đậm")
def _dang_loc():
	k = _chay()
	la("đang lọc", k["dang_loc"], ["Chờ giao 3*", "7 ngày", "Điểm"])
	la("mọi ngày", k["moi_ngay"], ["Trạng thái", "Khoảng ngày", "Điểm"])
	la("bộ lọc đang dùng đứng trước cả Trạng thái", k["dang_dau"], ["Điểm giả 3*", "Trạng thái", "Khoảng ngày"])


@ca("v952 chip lọc gọn: bấm chip nào sổ đúng bộ lọc đó, mở bộ lọc khác thì cái trước thu, bấm lại thì thu")
def _so_thu():
	k = _chay()
	la("sổ", [k["mo_1"], k["mo_1_ao"], k["mo_2"], k["bam_lai"]], [["Trạng thái"], "true", ["Khoảng ngày"], []])


@ca("v952 chip lọc gọn: màn chỉ đổi lớp chip tại chỗ thì bộ nghe của chip vẫn chạy một lần, chữ chip gọn theo và ô tự thu")
def _tai_cho():
	la("kết quả", _chay()["tai_cho"], {"bam": [["tt", "cho"]], "gon": ["Chờ giao 3*", "Hôm nay", "Điểm"], "mo": []})


@ca("v952 chip lọc gọn: màn Atelier (Codex #939): chip đổi lớp tại chỗ mà aria-pressed còn cũ thì chip gọn vẫn ghi đúng giá trị, aria-pressed theo kịp; chọn lại Tất cả thì về tên bộ lọc")
def _atelier():
	mong = [["Chờ duyệt 2*", 0, 1, "true"], ["Đã bỏ 1*", 0, 1, "true"], ["Trạng thái", 0, 1, "true"]]
	la("nguồn tìm trên mạng và danh sách báo giá", _chay()["atl"], {"atlNLoc": mong, "atlLoc": mong})


@ca("v952 chip lọc gọn: quá 8 lựa chọn mở bảng có ô tìm, đánh dấu cái đang chọn, chọn thì chạy đúng chip gốc")
def _nhieu():
	la("kết quả", _chay()["nhieu"], {"mo": [], "ten": "Điểm", "so": 10, "chon": "2", "kieu": "tim", "nhan": "Điểm giả 2", "bam": [["diem", "d4"]]})


@ca("v952 chip lọc gọn: chọn nhiều ghi số đang chọn; hàng bật tắt; hàng luôn phải chọn một; khoảng ngày tự điền; chip dùng aria-pressed")
def _tom():
	t = _chay()["tom"]
	la("chọn nhiều", t["nhieu"], ["Đặc điểm <b>2</b>", True])
	la("bật tắt", [t["chon"], t["chon_khong"]], [["Của tôi", True], ["Xem", False]])
	la("phải chọn", t["phai"], ["Cũ nhất", False])
	la("khoảng", t["khoang"], ["01/12 đến 15/12", True])
	la("aria-pressed", t["pressed"], ["Bánh", True])
	la("tên bộ lọc", t["ten_ho"], ["Trạng thái", "Điểm", "Nguồn", "Mọi ngày"])
	la("câu khoảng", _chay()["khoang"], ["Từ 01/12", "Đến 15/12", "01/12", ""])


@ca("v952 chip lọc gọn: không có bộ lọc thì không vẽ thẻ trống; nút lạ không bị nuốt mất; tên bộ lọc được thoát HTML")
def _bien():
	k = _chay()
	la("rỗng", k["rong"], ["", ""])
	dung("nút lạ còn", k["la"])
	dung("thoát HTML", k["thoat"])


@ca("v952 không còn thẻ hàng chip lọc xổ sẵn: thẻ chỉ có một hàng chip chỉ còn là chip chuyển màn, cách xem hoặc chip thông tin đã liệt kê")
def _chot():
	# Tệp: số chỗ. Thêm hàng chip LỌC mới thì dùng locGon, locGonThe hoặc dsCongCu, đừng tăng số ở đây.
	# 17, 18, 30, 55 là màn khai báo, form: chip ở đó để điền.
	cho_phep = {
		"11-khach-ca-hop-dong.js": 1, "13-khuyen-mai.js": 1, "14-bao-cao.js": 1, "15-khuon-danh-sach.js": 1, "16-mua-hang.js": 1,
		"17-cai-dat.js": 16, "18-doi-chieu-may-in.js": 4, "19-ho-so-tt.js": 3, "30-tra-truoc.js": 1, "35-tro-ly.js": 1,
		"55-so-du-tra-truoc.js": 2, "60-tuyen-dung.js": 1,
	}
	thay = {}
	for tep in sorted(glob.glob(os.path.join(_BEP, "*.js"))):
		so = len(re.findall(r"""padding:1[01]px 12px">'\s*\+\s*(?:kmHangChip|cp2HangChip|dsccHang|dsChips)\(""", _doc(os.path.basename(tep))))
		if so:
			thay[os.path.basename(tep)] = so
	la("thẻ một hàng chip", thay, cho_phep)
	dung("khuôn chung đi qua locGon", "locGon(" in _doc("15-khuon-danh-sach.js").split("function dsCongCu(")[1][:4000])
