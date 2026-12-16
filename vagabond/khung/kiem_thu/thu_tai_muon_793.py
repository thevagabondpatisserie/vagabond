"""#793 P1: lời đáp muộn của màn cũ không được vẽ đè màn mới.

Hai lớp:
1. Ca hành vi `hanh_vi/ho_so_tt_tai_muon_793.js` nạp thật 01-khung-app.js và 19-ho-so-tt.js,
   bấm Trang chủ, đổi lọc, sang màn thứ ba, quay lại, ở MỌI chặng chờ máy chủ của mọi màn tải
   trong Hồ sơ thanh toán và Lô chi.
2. Rà toàn app: màn `async function scr...` có chờ máy chủ rồi mới vẽ mà không hỏi
   `vgbManNay` là màn có thể bị vẽ đè. Danh sách màn cũ còn nợ nằm ở
   `du_lieu/man_chua_chan_tai_muon_793.txt`; màn MỚI phải dùng vgbManNay ngay, không được
   vào danh sách. Màn trong danh sách đã sửa thì xoá dòng của nó.
"""
import re
import subprocess
from pathlib import Path

from vagabond.khung.kiem_thu.nen import ca, dung, la

GOC = Path(__file__).resolve().parents[3]
BEP = GOC / "vagabond" / "public" / "js" / "bep"
NO = Path(__file__).resolve().parent / "du_lieu" / "man_chua_chan_tai_muon_793.txt"


def _than(s, i):
	"""Thân hàm từ dấu { ở vị trí i-1, bỏ qua chuỗi và chú thích."""
	d, j, n = 1, i, len(s)
	while d and j < n:
		c = s[j]
		if c in "\"'`":
			j += 1
			while j < n and s[j] != c:
				j += 2 if s[j] == "\\" else 1
		elif c == "/" and s[j + 1:j + 2] == "/":
			j = s.find("\n", j)
			if j < 0:
				break
		elif c == "/" and s[j + 1:j + 2] == "*":
			j = s.find("*/", j) + 1
		elif c == "{":
			d += 1
		elif c == "}":
			d -= 1
		j += 1
	return s[i:j]


def _bo_chu(b):
	"""Thay nội dung chuỗi và chú thích bằng khoảng trắng: chữ "await" trong chuỗi không tính."""
	ra, j, n = [], 0, len(b)
	while j < n:
		c = b[j]
		if c in "\"'`":
			k = j + 1
			while k < n and b[k] != c:
				k += 2 if b[k] == "\\" else 1
			ra.append(c + " " * max(0, k - j - 1) + (c if k < n else ""))
			j = k + 1
		elif b.startswith("//", j):
			k = b.find("\n", j)
			k = n if k < 0 else k
			ra.append(" " * (k - j))
			j = k
		elif b.startswith("/*", j):
			k = b.find("*/", j)
			k = n if k < 0 else k + 2
			ra.append(" " * (k - j))
			j = k
		else:
			ra.append(c)
			j += 1
	return "".join(ra)


def man_chua_chan(nguon):
	"""THUẦN: [(tệp, màn)] async scr có `await` rồi vẽ (frame hoặc hàm ...Ve...) mà không vgbManNay."""
	ra = []
	for tep, s in nguon:
		for m in re.finditer(r"async function (scr\w*)\s*\([^)]*\)\s*\{", s):
			b = _bo_chu(_than(s, m.end()))
			a = b.find("await ")
			if a < 0 or "vgbManNay" in b:
				continue
			if "frame(" in b[a:] or re.search(r"\b\w+Ve\w*\(", b[a:]):
				ra.append((tep, m.group(1)))
	return ra


def _nguon():
	return [(p.name, p.read_text(encoding="utf-8")) for p in sorted(BEP.glob("*.js"))]


@ca("#793 hành vi: Hồ sơ thanh toán, Lô chi: bấm Trang chủ, đổi lọc, sang màn thứ ba, quay lại khi đang tải; lời đáp cũ (kể cả lỗi) không vẽ đè, không hỏi tiếp máy chủ (hanh_vi/ho_so_tt_tai_muon_793.js)")
def _hanh_vi():
	r = subprocess.run(["node", "vagabond/khung/kiem_thu/hanh_vi/ho_so_tt_tai_muon_793.js"], cwd=GOC,
		capture_output=True, text=True, timeout=180)
	la(r.stdout[-2000:] + r.stderr[-1500:], r.returncode, 0)
	so = re.search(r"(\d+) ca dat, 0 ca hong", r.stdout)
	dung("đủ số ca", so and int(so.group(1)) >= 70)


@ca("Codex #813 hành vi: Lãi Food App đổi cửa hàng hay rời màn khi đang tải phương án, Ghi chính thức rời màn khi đang chạy thử hay đang ghi: lời đáp cũ không ghi đè, không vẽ (hanh_vi/tai_muon_gop_813.js)")
def _hanh_vi_813():
	r = subprocess.run(["node", "vagabond/khung/kiem_thu/hanh_vi/tai_muon_gop_813.js"], cwd=GOC,
		capture_output=True, text=True, timeout=60)
	la(r.stdout[-2000:] + r.stderr[-1500:], r.returncode, 0)
	so = re.search(r"(\d+) ca đạt, 0 ca hỏng", r.stdout)
	dung("đủ số ca", so and int(so.group(1)) >= 19)

@ca("#793 rà toàn app: màn tải MỚI phải hỏi vgbManNay; màn Hồ sơ thanh toán, Lô chi không còn trong danh sách nợ")
def _ra_toan_app():
	no = {tuple(d.split()) for d in NO.read_text(encoding="utf-8").splitlines() if d.strip() and not d.startswith("#")}
	hien = set(man_chua_chan(_nguon()))
	la("màn tải mới chưa chặn lời đáp muộn", sorted(hien - no), [])
	la("Hồ sơ thanh toán và Lô chi đã chặn hết", sorted(x for x in hien if x[0] == "19-ho-so-tt.js"), [])
	dung("danh sách nợ không có màn đã sửa (xoá dòng khi sửa)", not any(x[0] == "19-ho-so-tt.js" for x in no))


@ca("#793 bộ rà nhận đúng màn chưa chặn: có await rồi frame mà thiếu vgbManNay thì bắt; có vgbManNay, không await, hay chỉ chuỗi giống thì bỏ qua")
def _bo_ra():
	nguon = [("x.js", "\n".join([
		"async function scrA() { frame('A', 'cho'); var k = await api('a'); frame('A', k); }",
		"async function scrB() { var c = vgbManNay(scrB); var k = await api('b'); if (!c()) return; frame('B', k); }",
		"async function scrC() { frame('C', 'khong cho'); }",
		"async function scrD() { var s = 'await frame(' ; return s; }",
		"async function scrE() { var k = await api('e'); xyVeDanhSach(k); }",
		"function scrF() { return 1; }",
	]))]
	la("chỉ A và E chưa chặn", man_chua_chan(nguon), [("x.js", "scrA"), ("x.js", "scrE")])
