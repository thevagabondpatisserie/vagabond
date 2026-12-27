"""v1087 (anh Việt 27/12/2026): số ở MỌI ô điền phải có dấu ngăn cách, ghi vào lõi phần mềm.

Anh nhắc lần đầu 23/12/2026 (24000 cạnh 48.000), lần hai trên ảnh màn giá sỉ (26500 cạnh 25.000đ).
Lần đầu sửa từng màn nên màn khác vẫn sót. Nay làm ở lõi (osoGan, 00-nen.js) và ca này chặn ô số mới
chưa khai: khai data-oso, hoặc nói rõ đó là dãy chữ số bằng data-khong-ngan="lý do".
"""

import glob
import os
import re
import subprocess

from vagabond.khung.kiem_thu.nen import ca, dung, la

_DAY = os.path.dirname(os.path.abspath(__file__))
_BEP = os.path.join(os.path.dirname(os.path.dirname(_DAY)), "public", "js", "bep")
_DA_KHAI = re.compile(r"data-oso=|data-khong-ngan=|data-tien=|data-sl=\"(1|nguyen|' \+ \(nguyen)|class=\"[^\"]*\btien\b|=== 'tien'|laTien")
# Hàm vẽ ô nhận kiểu 'number' lúc chạy: máy theo dõi trang tự đổi thành ô số, không cần khai.
_KIEU_CHAY = re.compile(r"kieu(Nhap)? === 'number'|evONhap\([^\n]*'number'|type=\"' \+ \(kieu \|\| 'number'\)|kpiTkNam")


def o_so_chua_khai(ma):
	"""Các dòng có ô số mà chưa khai cách hiện: [(số dòng, đoạn đầu dòng)]."""
	ra = []
	# Bỏ khối ghi chú nhưng giữ số dòng, để câu giải thích có nhắc tên kiểu ô không bị bắt nhầm.
	ma = re.sub(r"(?m)^[ \t]*/\*[\s\S]*?\*/", lambda m: "\n" * m[0].count("\n"), ma)
	for i, dong in enumerate(ma.split("\n"), 1):
		if re.search(r'type="number"', dong) and "data-khong-ngan=" not in dong:
			ra.append((i, dong.strip()[:90]))
		elif re.search(r'inputmode="(numeric|decimal)"', dong) and not _DA_KHAI.search(dong) and not _KIEU_CHAY.search(dong):
			ra.append((i, dong.strip()[:90]))
	return ra


@ca("v1087 ô số: thấy 26.500 mà máy đọc 26500; gõ, xoá, dán, sửa giữa số, bộ gõ tiếng Việt đều đúng")
def _hanh_vi():
	r = subprocess.run(["node", os.path.join(_DAY, "hanh_vi", "o_so_1085.js")], capture_output=True, text=True, timeout=60)
	la("o_so_1085.js", (r.returncode, r.stdout.strip() or r.stderr[-500:]), (0, "OK"))


@ca("v1087 ô số, chạy nguyên app: chốt số dư âm, màn vẽ lại giữa lúc gõ, sửa giá khách sỉ đều gửi máy chủ đúng số")
def _qua_man():
	r = subprocess.run(["node", os.path.join(_DAY, "hanh_vi", "o_so_app_1085.js")], capture_output=True, text=True, timeout=120)
	la("o_so_app_1085.js", (r.returncode, r.stdout.strip() or r.stderr[-500:]), (0, "OK"))


@ca("v1087 ô số: không màn nào còn ô số chưa có dấu ngăn cách")
def _quet():
	sot = []
	for tep in sorted(glob.glob(os.path.join(_BEP, "*.js"))):
		ten = os.path.basename(tep)
		with open(tep, encoding="utf-8") as f:
			ma = f.read()
		if ten == "00-nen.js":
			# Câu tìm ô của chính lõi, không phải một ô trên màn.
			ma = ma.replace("""'input[data-oso],input[type="number"]'""", "''")
		sot += ["%s:%d %s" % (ten, d, chu) for d, chu in o_so_chua_khai(ma)]
	la("ô số chưa khai data-oso (hoặc data-khong-ngan nếu là điện thoại, mã, số tài khoản)", sot, [])


@ca("v1087 ô số: phép quét biết đỏ với ô số mới chưa khai, biết xanh với ô đã khai")
def _quet_biet_do():
	la("ô type number", len(o_so_chua_khai('<input type="number" id="x">')), 1)
	la("ô bàn phím số", len(o_so_chua_khai('<input class="nt" inputmode="numeric" id="bsiGia">')), 1)
	la("data-sl làm số thứ tự dòng không tính là đã khai", len(o_so_chua_khai("""<input data-sl="' + i + '" inputmode="decimal">""")), 1)
	for dung_kieu in ('data-oso="1"', 'data-oso="tien"', 'data-khong-ngan="số điện thoại"', 'data-sl="nguyen"', 'class="tin tien"'):
		la(dung_kieu, o_so_chua_khai('<input inputmode="numeric" %s>' % dung_kieu), [])


@ca("v1087 ô số: bản nháp phiếu không lấy cách hiện số làm khoá ô, không thì các ô đè số lên nhau")
def _ban_nhap():
	with open(os.path.join(_BEP, "48-ban-soan-do.js"), encoding="utf-8") as f:
		ma = f.read()
	dung("bỏ data-oso, data-khong-ngan khi tìm khoá", "/^data-(sl|oso|khong-ngan)$/" in ma)
