"""Ca kiểm v801 #749 phần 2: màn duyệt theo lượt, tên nơi làm, đổi đồng thời, chữ đen ở hộp chọn, giờ ca lệch tên.

Dữ liệu trong ca là dữ liệu giả. Ca hành vi màn hình chạy ở hanh_vi/ns_phan2_749.js.
"""

import datetime as dt
import re
import subprocess
from pathlib import Path

from vagabond.khung.kiem_thu.nen import ca, dung, la
from vagabond import the_duyet_ns as tdn
from vagabond import yeu_cau_ns as yc

GOC = Path(__file__).resolve().parents[3]
BEP = GOC / "vagabond" / "public" / "js" / "bep"


def _t(h, m=0, s=0, ngay=1):
	return dt.datetime(2026, 12, ngay, h, m, s)


@ca("v801 #749 tên nơi làm: bộ phận bỏ đuôi công ty, điểm theo danh mục, mã không còn thì ghi chưa xác định, không lộ mã thô")
def _ten_noi():
	co = {"Marketing - TV", "Thu ngân - TV", "Bếp Lab - R&D"}
	diem = {"btong": "Bếp Tổng", "d1": "D1"}
	la("Marketing · Bếp Tổng", tdn.nhan_noi("Marketing - TV", "btong", co, diem), "Marketing · Bếp Tổng")
	la("Thu ngân · D1", tdn.nhan_noi("Thu ngân - TV", "d1", co, diem), "Thu ngân · D1")
	la("tên thật có gạch giữ nguyên", tdn.ten_bo_phan("Bếp Lab - R&D", co), "Bếp Lab - R&D")
	la("bộ phận không còn", tdn.nhan_noi("Cũ - TV", "d1", co, diem), "Bộ phận chưa xác định · D1")
	la("điểm không còn", tdn.nhan_noi("Marketing - TV", "dxx", co, diem), "Marketing · Điểm chưa xác định")
	la("trống", tdn.nhan_noi("", "", co, diem), "")


@ca("v801 #749 NS03 một lượt: giờ dùng tính công, giờ chấm thật, câu giờ sửa, thời lượng; đang làm và thiếu giờ ra tách riêng")
def _luot():
	l = {"vao_luc": _t(13), "ra_luc": _t(17, 20), "sua_ra": _t(17, 15)}
	x = tdn.luot_tu_lich(l, _t(20))
	la("đã ra, giờ sửa đè", (x["tt"], x["vao"], x["ra"], x["giay"], x["sua"]), (tdn.DA_RA, _t(13), _t(17, 15), 15300, "ra 17:20 sửa thành 17:15"))
	x = tdn.luot_tu_lich(l, _t(20), dung_gio_sua=False)
	la("tắt dùng giờ sửa thì theo giờ chấm", x["giay"], 15600)
	x = tdn.luot_tu_lich({"vao_luc": _t(8)}, _t(11, 30))
	la("đang làm", (x["tt"], x["giay"], x["ra"]), (tdn.DANG_LAM, 12600, None))
	x = tdn.luot_tu_lich({"vao_luc": _t(8)}, _t(9, ngay=2))
	la("quá 16 giờ là thiếu giờ ra", (x["tt"], x["giay"]), (tdn.THIEU_RA, 0))
	la("thời lượng cắt xuống phút", (tdn.do_dai(14399), tdn.do_dai(14400), tdn.do_dai(2700)), ("3 giờ 59 phút", "4 giờ", "45 phút"))
	la("chữ công", (tdn.chu_cong(0.5), tdn.chu_cong(1), tdn.chu_cong(0.531)), ("0,5 công", "1 công", "0,531 công"))


def _l(ma, vao, ra, nv="E1", ngay="2026-12-01", tt=tdn.DA_RA):
	return {"ma": ma, "nhan_vien": nv, "ngay": ngay, "vao": vao, "ra": ra, "tt": tt}


@ca("v801 #749 NS03, NS05 gom lượt theo người và ngày: lượt mấy trên mấy theo giờ vào, tổng ngày không cộng phần chồng, không tính khoảng trống")
def _gom():
	ds = [_l("PM", _t(12, 2), _t(16, 19)), _l("AM", _t(8), _t(12)), _l("K", _t(9), _t(10), nv="E2")]
	tong = tdn.gom_luot(ds)
	theo = {x["ma"]: x for x in ds}
	la("thứ tự lượt", [(theo[m]["luot_so"], theo[m]["luot_tong"]) for m in ("AM", "PM", "K")], [(1, 2), (2, 2), (1, 1)])
	la("08:00-12:00 và 12:02-16:19 là 497 phút", tong["E1|2026-12-01"], 497 * 60)
	la("ca rời không có dấu hiệu", (theo["AM"]["dau_hieu"], theo["PM"]["dau_hieu"]), ([], []))
	ds = [_l("A", _t(8), _t(12)), _l("B", _t(11), _t(15))]
	tong = tdn.gom_luot(ds)
	la("chồng giờ cả hai lượt", [x["dau_hieu"] for x in ds], [["Chồng giờ"], ["Chồng giờ"]])
	la("phần chồng tính một lần", tong["E1|2026-12-01"], 7 * 3600)
	ds = [_l("A", _t(8), _t(12)), _l("B", _t(8, 0, 30), _t(12))]
	tdn.gom_luot(ds)
	la("lượt lặp (bấm hai lần)", [x["dau_hieu"] for x in ds], [["Lượt lặp"], ["Lượt lặp"]])
	ds = [_l("A", _t(8), None, tt=tdn.THIEU_RA), _l("B", _t(13), _t(17))]
	tong = tdn.gom_luot(ds)
	la("thiếu giờ ra không vào tổng, có dấu hiệu", (ds[0]["dau_hieu"], tong["E1|2026-12-01"]), (["Thiếu giờ ra"], 4 * 3600))
	ds = [_l("A", _t(8), _t(16)), _l("B", _t(8), _t(16), ngay="2026-12-02")]
	tdn.gom_luot(ds)
	la("khác ngày không gom", [(x["luot_so"], x["luot_tong"]) for x in ds], [(1, 1), (1, 1)])
	x = dict(_l("PM", _t(13), _t(17, 15)), giay=15300, luot_so=2, luot_tong=2)
	la("dòng tóm tắt lượt", tdn.tom_tat_luot(x), "Lượt 2/2 · 13:00 - 17:15 · 4 giờ 15 phút")


@ca("v801 #749 NS05 đổi đồng thời: đơn hoặc giờ lượt đã đổi từ lúc mở danh sách thì không ghi; màn cũ không gửi số thì giữ như trước")
def _doi():
	la("không đổi", yc.doi_tu_luc_xem("2", 2, "3", 3), "")
	dung("đơn đã đổi", "Tải lại" in yc.doi_tu_luc_xem("1", 2, None, None))
	dung("giờ lượt đã sửa", "Giờ của lượt này vừa được sửa" in yc.doi_tu_luc_xem("2", 2, "3", 4))
	la("màn cũ không gửi số", yc.doi_tu_luc_xem(None, 5, None, None), "")
	la("đơn không gắn lịch", yc.doi_tu_luc_xem("0", 0, "3", None), "")


def _luat_ui_b():
	"""Các luật CSS dạng html.ui-b ... trong 81-ui-b.js, tách thành (bộ chọn, khối khai báo)."""
	src = (BEP / "81-ui-b.js").read_text(encoding="utf-8")
	chuoi = "".join(re.findall(r"'((?:[^'\\]|\\.)*)'\s*\+", src))
	return re.findall(r"([^{}]+)\{([^{}]*)\}", chuoi)


def _tach(bo_chon):
	"""Tách bộ chọn ghép theo dấu phẩy ở tầng ngoài (bỏ qua dấu phẩy trong :is(...), :not(...) và trong ngoặc kép)."""
	ra, sau, cu, ngoac = [], 0, "", False
	for c in bo_chon:
		if c == '"':
			ngoac = not ngoac
		elif not ngoac and c == "(":
			sau += 1
		elif not ngoac and c == ")":
			sau -= 1
		if c == "," and not sau and not ngoac:
			ra.append(cu)
			cu = ""
		else:
			cu += c
	return ra + [cu]


def _trung(bo_chon, the, style):
	"""Mô phỏng tối giản: một bộ chọn ghép (một phần tử, không có con cháu sau cùng) có trúng phần tử hay không, chỉ
	xét các điều kiện [role=button], [style*="..."], :not([style*="..."]) ở phần tử cuối."""
	cuoi, sau, ngoac = "", 0, False
	for c in bo_chon.strip():
		if c == '"':
			ngoac = not ngoac
		elif not ngoac and c in "([":
			sau += 1
		elif not ngoac and c in ")]":
			sau -= 1
		cuoi = "" if (c == " " and not sau and not ngoac) else cuoi + c
	if "[role=button]" not in cuoi and the != "role_button":
		return False
	co = re.findall(r'(?<!:not\()\[style\*="([^"]+)"\]', cuoi)
	khong = re.findall(r':not\(\[style\*="([^"]+)"\]\)', cuoi)
	return all(c in style for c in co) and not any(k in style for k in khong)


@ca("v801 #749 chữ đen ở hộp chọn: luật dò màu của giao diện mới không còn trúng giá trị dự phòng trong var(); dòng chọn có luật theo data-chon")
def _chu_den():
	luat = _luat_ui_b()
	to_mau = [(b, k) for b, k in luat if re.search(r"(?<![-\w])color:var\(--ui-ink\)", k.replace(" ", "")) and "[style*=" in b]
	dung("có luật dò màu chữ để kiểm", len(to_mau) >= 1)
	# Dòng đang chọn của hoiChonNhieu sau khi hcnTo gán style (chuỗi giống trình duyệt ghi lại).
	chon = "display:flex;background: var(--ui-hc-chon,#0f766e); color: rgb(255, 255, 255);"
	trung = [b for b, k in to_mau for p in _tach(b) if _trung(p, "role_button", chon)]
	la("không luật tô chữ màu mực nào trúng dòng đang chọn", trung, [])
	# Phép kiểm biết đỏ: nút viền xanh thật (màu viết thẳng) vẫn phải được đổi màu như trước.
	that = "border:1px solid #0f766e;color:#0f766e"
	dung("nút màu thẳng vẫn được đổi", any(_trung(p, "role_button", that) for b, k in to_mau for p in _tach(b)))
	ro = [b for b, k in luat if 'data-chon="1"' in b]
	dung("có luật dòng chọn theo data-chon", any("color:#fff" in k.replace(" ", "") for b, k in luat if 'data-chon="1"' in b and "[data-hcn-m]" not in b))
	dung("mô tả dòng chọn có màu riêng", any("[data-hcn-m]" in b for b in ro))


@ca("v801 #749 phần 2 chạy thật trong DOM giả (hanh_vi/ns_phan2_749.js): giờ ca lệch tên, thẻ duyệt theo lượt, Thôi giữ lựa chọn")
def _hanh_vi():
	r = subprocess.run(["node", "vagabond/khung/kiem_thu/hanh_vi/ns_phan2_749.js"], cwd=GOC, capture_output=True, text=True, timeout=180)
	la("node xanh", (r.returncode, r.stderr[-600:], r.stdout[-1500:] if r.returncode else ""), (0, "", ""))
	so = re.search(r"(\d+) ca dat, 0 ca hong", r.stdout)
	dung("đủ số ca", so and int(so.group(1)) >= 10)
