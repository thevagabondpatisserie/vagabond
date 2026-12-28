"""v1168: bộ lọc kiểu Pancake cho mọi màn (anh Việt chọn "Cả hai đợt" và nhắc "mọi màn" 28/12/2026).

Chọn nhiều, loại trừ, dấu X từng bộ lọc, lưu và áp bộ lọc chạy mã thật trên cây DOM giả (hanh_vi/loc_nhieu_1168.js).
Phần máy chủ (quyền, bảng thật, SQL) ở kiem_that/thu_loc_nhieu_1168.py. Thao tác trên Chromium:
cong_cu/ui_b/kich_ban_1168_loc_nhieu.cjs. Dữ liệu giả.
"""

import json
import os
import re
import subprocess

from vagabond.khung.kiem_thu.nen import ca, dung, la, nem

from vagabond import bo_loc_luu as b
from vagabond import hop_thu_thuan as t
from vagabond import so_don_thuan as sd

_DAY = os.path.dirname(os.path.abspath(__file__))
_BEP = os.path.join(os.path.dirname(os.path.dirname(_DAY)), "public", "js", "bep")
_NHO = {}


def _chay():
	if not _NHO:
		r = subprocess.run(["node", os.path.join(_DAY, "hanh_vi", "loc_nhieu_1168.js")], capture_output=True, text=True, timeout=60)
		if r.returncode:
			raise AssertionError(r.stderr[-800:])
		_NHO.update(json.loads(r.stdout))
	return _NHO


@ca("v1168 bộ lọc: màn và máy chủ hiểu chuỗi chọn nhiều, loại trừ giống nhau")
def _hai_dau():
	k = _chay()["thuan"]
	la("màn", k["khop"], [True, True, True, False, False, True, True, True, False])
	la("máy chủ", [b.khop_loc("", "a"), b.khop_loc("a", "a"), b.khop_loc("a|b", "b"), b.khop_loc("a|b", "c"), b.khop_loc("!a|b", "b"),
		b.khop_loc("!a|b", "c"), b.khop_loc("!a", None)], [True, True, True, False, False, True, True])
	la("chữ trên chip", k["chu"], ["a", "Trừ a, b", "mot muc rat dai và 2 mục"])
	la("chữ trong tệp xuất", b.chu_loc("!x|y", {"x": "Đã giao"}), "Trừ Đã giao, y")
	la("ghép", k["ghep"], ["", "!a|b", "a"])
	la("locTim bỏ giá trị lạ, không còn gì thì về Tất cả", k["tim"], ["cho", "", "Trừ Chờ, Đã giao", "Đang giao"])
	la("máy chủ bỏ giá trị lạ", [b.tri_sach("!a|la", ("a",)), b.tri_sach("la", ("a",)), b.tri_sach("a|b", ("a", "b"))], ["!a", "", "a|b"])


@ca("v1168 bộ lọc: hàng chip màn tự vẽ có bảng Chọn nhiều, loại trừ; đưa giá trị qua đúng bộ nghe của màn")
def _bang():
	k = _chay()
	la("chưa lọc: có chip Đã lưu, chưa chip nào đậm", [k["dau"]["gon"], k["dau"]["luu"], k["dau"]["nhieu"]], [[], "Đã lưu", 2])
	la("bảng có đủ mục, có Chọn tất cả", k["bang"], {"muc": ["Chờ1", "Đang giao1", "Đã giao2", "Đã huỷ1"], "tc": "Chọn tất cả"})
	la("nút nói rõ sắp loại trừ", k["nut"], "Loại trừ 2 mục")
	la("loại trừ hai trạng thái", [k["tru"]["tt"], k["tru"]["ra"], k["tru"]["gon"], k["tru"]["bang"]], ["!xong|huy", 2, ["Trừ Đã giao, Đã huỷ"], False])
	la("chip mượn để đưa giá trị trở lại như cũ", k["tru"]["chip"], ["", "cho", "dang", "xong", "huy"])


@ca("v1168 bộ lọc: dấu X từng bộ lọc chỉ bỏ bộ đó, Bỏ lọc bỏ hết")
def _x():
	k = _chay()
	la("đang hai bộ lọc", k["hai"]["gon"], ["Trừ Đã giao, Đã huỷ", "Kênh A 2"])
	la("X Kênh", k["x"], {"L": {"tt": "!xong|huy", "k": ""}, "ra": 2})
	la("Bỏ lọc", k["bo"], {"tt": "", "k": ""})


@ca("v1168 bộ lọc đã lưu: lưu đúng các chip đang chọn; áp lại ra đúng danh sách, kể cả mục đang 0 dòng; mục không còn thì báo")
def _luu():
	k = _chay()
	la("gửi lên", k["luu"], ["luu", "/thu:tt", "Bộ thử", {"Trạng thái": ["tt=!xong|huy"], "Kênh": ["ke=A"]}, 1])
	la("áp lại", [k["ap"]["L"], k["ap"]["ra"], k["ap"]["ten"]], [{"tt": "!xong|huy", "k": "A"}, 2, "Bộ thử"])
	la("mục 0 dòng vẫn áp, bộ lọc khác về mặc định", k["ap_an"], {"L": {"tt": "treo", "k": ""}, "ra": 0, "ten": "Treo"})
	la("mục không còn trên màn: có câu báo", k["ap_la"], 1)
	la("màn dùng dsCongCu", [k["cc"]["M"], k["cc"]["ten"], k["cc"]["man"]], [{"diem": "D3", "gio": "chieu"}, "Ba chiều", "cc-thu"])
	la("hàng dưới ba lựa chọn không bày Chọn nhiều", k["cc_nhieu"], ["diem|"])
	la("chọn thêm từ một thành hai", k["cc2"]["diem"], "D1|D3")


@ca("v1168 bộ lọc đã lưu: dữ liệu lạ bị từ chối; riêng thì chủ sửa, dùng chung thì quản lý sửa")
def _sach():
	la("đọc được", b.loc_sach('{"Điểm": ["dscc=diem|X"]}'), {"Điểm": ["dscc=diem|X"]})
	for x in ("[]", "{}", '{"a": "x"}', '{"a": []}', '{"a": [1]}', "hỏng", json.dumps({"a": ["x" * 401]})):
		nem("loc " + x[:20], lambda x=x: b.loc_sach(x), ValueError)
	for x in ("", "a b", "x';--", "a" * 141):
		nem("man", lambda x=x: b.man_sach(x), ValueError)
	r, c = {"owner": "a", "chung": 0}, {"owner": "a", "chung": 1}
	la("quyền sửa", [b.duoc_sua(r, "a", False), b.duoc_sua(r, "b", True), b.duoc_sua(c, "a", False), b.duoc_sua(c, "b", True)], [True, False, False, True])


@ca("v1168 Chat: lọc nhiều kênh, loại trừ, số điện thoại, nhân viên; Đợi lâu nhất dùng chung câu với Khách chờ tiếp theo")
def _chat():
	def dk(**k):
		w, p = t.dk_loc("", k.get("kenh", ""), 0, "", "", "2026-12-28 10:00:00", "", k.get("loai", ""), k.get("sdt", ""), k.get("sales", ""))
		return w, list(p)
	k1, k2 = list(t.KENH)[:2]
	w, p = dk(kenh=k1)
	dung("một kênh giữ câu cũ", "h.kenh = %s" in w and k1 in p)
	w, p = dk(kenh="!%s|%s" % (k1, k2))
	dung("loại trừ", "ifnull(h.kenh, '') not in %s" in w and (k1, k2) in p)
	nem("kênh lạ", lambda: dk(kenh=k1 + "|la"), ValueError)
	nem("số điện thoại lạ", lambda: dk(sdt="la"), ValueError)
	w, p = dk(sales="a@vi-du.test|" + t.CHUA_CO_NGUOI)
	dung("chưa có người là ô trống", ("a@vi-du.test", "") in p)
	dung("không có số", "not (ifnull(h.sdt, '')" in dk(sdt="khong")[0])
	la("mặc định tin mới nhất", t.thu_tu("", "Bang"), (t.THU_TU_DS, 0))
	w, n = t.thu_tu("doi", "Bang")
	la("đủ tham số", [n, w.count("%s")], [2, 2])
	nguon = open(os.path.join(os.path.dirname(os.path.dirname(_DAY)), "khach_cho.py"), encoding="utf-8").read()
	dung("một nguồn", "CHO_TU" in nguon and "min(m.luc)" not in nguon)


@ca("v1168 Đơn hàng: khách cũ là đã mua trước ngày lên đơn; mua lần đầu đúng ngày lên đơn vẫn là mới; không có số thì để trống")
def _khach_cu():
	rows = [{"khoa": "1", "tao": "2026-12-20 09:00"}, {"khoa": "2", "tao": "2026-12-20 09:00"}, {"khoa": "3", "ngay": "2026-12-22"}, {"khoa": "4"}]
	sd.gan_khach_cu(rows, {"1": "0900000001", "2": "0900000002", "3": "0900000003", "4": ""}, {"0900000001": "2026-12-19", "0900000002": "2026-12-20", "0900000003": "2026-12-21"})
	la("cờ", [r.get("khach_cu") for r in rows], [1, 0, 1, None])


@ca("v1168 mọi màn khai chọn nhiều thì không còn so bằng dấu bằng với biến lọc đó")
def _khong_so_bang():
	loi = []
	for ten in sorted(os.listdir(_BEP)):
		if not ten.endswith(".js"):
			continue
		s = open(os.path.join(_BEP, ten), encoding="utf-8").read()
		for m in re.finditer(r"\{ k: '\w+', nhieu: 1,[^\n]*?\bchon: ([\w.]+)", s):
			bien = re.escape(m.group(1))
			if re.search(r"\br\.\w+ (?:===|!==) %s\b" % bien, s):
				loi.append(ten + " " + m.group(1))
	la("còn so bằng", loi, [])
