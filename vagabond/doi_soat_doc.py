# -*- coding: utf-8 -*-
"""#420 v579: đọc tệp báo cáo vendor thành bảng ô thô, chưa hiểu nghiệp vụ.

Anh Việt 06/10/2026 giao Claude cầm đầu đối soát vendor, "làm trọn một lần":
mười nguồn (Payoo, OnePay, Shinhan POS, ShopeeFood, Xanh SM Ngon, GrabFood,
Be, Grab for Business, Xanh SM Taxi, thẻ tín dụng Shinhan). Mỗi nguồn gửi
một kiểu tệp: CSV (Payoo), xlsx (OnePay, Xanh SM, Be, Grab), xls (Shinhan),
PDF (GrabFood, sao kê thẻ), có khi gói trong zip.

Tệp này chỉ làm một việc: biến byte của tệp thành các trang, mỗi trang là
lưới ô (danh sách dòng, mỗi dòng danh sách ô), hoặc các dòng chữ của PDF.
Không đổi tiền, không đoán cột. Phần hiểu từng mẫu nằm ở doi_soat_mau.py.

Vì sao tách: bộ kiểm thử trên máy CI không có openpyxl, xlrd hay PyMuPDF.
Mẫu được kiểm bằng lưới ô dựng sẵn; ở đây chỉ còn lớp mỏng gọi thư viện,
và mỗi thư viện chỉ nạp khi gặp đúng loại tệp.
"""

# phần thuần
import csv
import hashlib
import io
import zipfile
import zlib

TOI_DA_BYTE = 20 * 1024 * 1024
TOI_DA_TEP_ZIP = 20
# Codex #446: tổng dung lượng sau giải nén của một gói, đếm theo byte đọc
# thật (không tin kích thước khai trong đầu zip).
TOI_DA_GIAI_NEN = 40 * 1024 * 1024
TOI_DA_DONG = 20000
# Codex #450: PDF cũng có trần như CSV/Excel. Báo cáo vendor thật dưới 30 trang.
TOI_DA_TRANG_PDF = 300
TOI_DA_COT = 200


class LoiTep(ValueError):
	"""Tệp không đọc được; câu lỗi nói người dùng làm gì tiếp."""


def bam(noi_dung):
	return hashlib.sha256(noi_dung).hexdigest()


def loai_tep(ten, noi_dung):
	"""Nhận loại theo chữ ký byte trước, đuôi tên sau.

	Tệp tải từ email hay bị đổi đuôi (ví dụ .xls mà thật ra là xlsx), nên
	không tin đuôi tên khi byte nói khác.
	"""
	dau = noi_dung[:8]
	ten = (ten or "").lower()
	if dau.startswith(b"%PDF"):
		return "pdf"
	if dau.startswith(b"PK\x03\x04"):
		# xlsx cũng là zip; phân biệt bằng tệp [Content_Types].xml bên trong.
		try:
			with zipfile.ZipFile(io.BytesIO(noi_dung)) as z:
				ds = z.namelist()
		except zipfile.BadZipFile:
			raise LoiTep("Tệp nén bị hỏng; tải lại tệp gốc từ email.") from None
		if "[Content_Types].xml" in ds and any(n.startswith("xl/") for n in ds):
			return "xlsx"
		return "zip"
	if dau.startswith(b"\xd0\xcf\x11\xe0"):
		return "xls"
	if ten.endswith((".html", ".htm")) or (_giong_chu(noi_dung) and la_html(noi_dung)):
		return "html"
	if ten.endswith((".csv", ".txt", ".tsv")) or _giong_chu(noi_dung):
		return "csv"
	raise LoiTep("Chưa đọc được loại tệp này; gửi tệp gốc dạng CSV, Excel hoặc PDF.")


def la_html(noi_dung):
	"""THUẦN. Thân thư dạng HTML (v797: sao kê thẻ Shinhan nằm trong thân thư)."""
	dau = noi_dung[:2048].lstrip(b"\xef\xbb\xbf \t\r\n").lower()
	return dau.startswith((b"<!doctype html", b"<html")) or (dau.startswith(b"<") and b"<table" in noi_dung[:200000].lower())


def doc_html(noi_dung):
	"""THUẦN. Bảng trong HTML thành lưới ô: mỗi <tr> có ô chữ là một hàng.
	Chữ thuộc về ô trong cùng đang mở, nên ô chứa bảng lồng chỉ giữ chữ riêng
	của nó và bố cục thư nhiều tầng bảng không làm lặp chữ."""
	from html.parser import HTMLParser

	chu = noi_dung.decode("utf-8", errors="replace")

	class Doc(HTMLParser):
		def __init__(self):
			super().__init__(convert_charrefs=True)
			self.hang, self.o, self.ra = [], [], []

		def handle_starttag(self, tag, attrs):
			if tag == "tr":
				self.hang.append([])
			elif tag in ("td", "th"):
				self.o.append([])
			elif tag == "br" and self.o:
				self.o[-1].append(" ")

		def handle_endtag(self, tag):
			if tag in ("td", "th") and self.o:
				phan = self.o.pop()
				if self.hang:
					self.hang[-1].append(" ".join("".join(phan).split()))
			elif tag == "tr" and self.hang:
				h = self.hang.pop()
				if any(h):
					self.ra.append(h)

		def handle_data(self, data):
			if self.o:
				self.o[-1].append(data)

	d = Doc()
	d.feed(chu)
	d.close()
	return [dict(ten="HTML", o=d.ra)]


def _giong_chu(noi_dung):
	mau = noi_dung[:4096]
	if mau.startswith((b"\xef\xbb\xbf", b"\xff\xfe", b"\xfe\xff")):
		return True
	try:
		mau.decode("utf-8")
	except UnicodeDecodeError:
		return False
	return b"\x00" not in mau


# v1408: dấu đầu tệp UTF-16 (FF FE) khi bị đọc nhầm là cp1250 rồi lưu lại UTF-8.
DAU_1250 = "\u02d9\u0163".encode("utf-8")


def go_ma_1250(noi_dung):
	"""THUẦN. Tệp UTF-16 từng bị lưu nhầm qua cp1250 (một tệp Payoo tháng 3/2026) thì
	trả lại byte gốc; mỗi byte gốc là đúng một ký tự nên gỡ ra không mất gì. Tệp khác,
	hay có chữ lạ, thì giữ nguyên để báo lỗi như thường."""
	if not noi_dung.startswith(DAU_1250):
		return noi_dung
	# Năm byte cp1250 không có chữ được giữ thành ký tự điều khiển cùng số.
	nguoc = {bytes([i]).decode("cp1250", errors="ignore") or chr(i): i for i in range(256)}
	try:
		return bytes(nguoc[c] for c in noi_dung.decode("utf-8"))
	except (KeyError, UnicodeDecodeError):
		return noi_dung


def doc_csv(noi_dung):
	"""CSV/TAB thành một trang. Thử UTF-8 (có/không BOM) rồi UTF-16.

	Dấu phân cách chọn theo dòng đầu có nhiều ô nhất trong ba ứng viên; không
	dùng csv.Sniffer vì nó hay nhận nhầm dấu chấm trong số tiền.
	"""
	noi_dung = go_ma_1250(noi_dung)
	chu = None
	for ma in ("utf-8-sig", "utf-16"):
		try:
			chu = noi_dung.decode(ma)
			if ma == "utf-16" and not noi_dung.startswith((b"\xff\xfe", b"\xfe\xff")):
				chu = None
				continue
			break
		except UnicodeDecodeError:
			chu = None
	if chu is None:
		raise LoiTep("Tệp CSV không phải UTF-8; mở bằng Excel rồi lưu lại dạng CSV UTF-8.")
	if "\x00" in chu:
		raise LoiTep("Tệp có ký tự rỗng; kiểm tra lại tệp gốc.")
	dong_dau = chu.splitlines()[0] if chu.strip() else ""
	dau = max((",", ";", "\t"), key=lambda d: dong_dau.count(d))
	try:
		o = [hang for hang in csv.reader(io.StringIO(chu, newline=""), delimiter=dau, strict=True)]
	except csv.Error:
		raise LoiTep("CSV lỗi cấu trúc (dấu ngoặc kép lệch); tải lại tệp gốc.") from None
	_kiem_co(o)
	return [dict(ten="CSV", o=o)]


def _kiem_co(o):
	if len(o) > TOI_DA_DONG:
		raise LoiTep("Tệp quá %s dòng; chia theo kỳ rồi tải từng phần." % TOI_DA_DONG)
	if any(len(h) > TOI_DA_COT for h in o):
		raise LoiTep("Tệp có dòng quá %s cột; kiểm lại tệp gốc." % TOI_DA_COT)


def doc_xlsx(noi_dung):
	import openpyxl

	try:
		sach = openpyxl.load_workbook(io.BytesIO(noi_dung), read_only=True, data_only=True)
	except Exception:
		raise LoiTep("Không mở được tệp Excel; tệp có thể có mật khẩu hoặc bị hỏng.") from None
	trang = []
	for ws in sach.worksheets:
		# #457 (chị Dung 08/10): tệp Xanh SM và Excel gõ tay từ công cụ ngoài
		# Excel ghi <dimension ref="A1"/> sai, read_only tin vào đó nên mỗi
		# trang chỉ còn một ô, máy báo "chưa nhận ra mẫu" dù tiêu đề đúng.
		# Bỏ kích thước khai báo, đếm lại theo dữ liệu thật.
		try:
			ws.reset_dimensions()
		except Exception:
			pass
		o = []
		for hang in ws.iter_rows(values_only=True):
			o.append(list(hang))
			if len(o) > TOI_DA_DONG:
				break
		# read_only giữ cột rỗng cuối dòng; cắt cho gọn để so cột dễ.
		while o and all(v in (None, "") for v in o[-1]):
			o.pop()
		_kiem_co(o)
		trang.append(dict(ten=ws.title, o=o))
	sach.close()
	return trang


def doc_xls(noi_dung):
	try:
		import xlrd
	except ImportError:
		raise LoiTep("Máy chủ chưa có bộ đọc tệp .xls; mở tệp bằng Excel, lưu dạng .xlsx rồi tải lại.") from None
	try:
		sach = xlrd.open_workbook(file_contents=noi_dung)
	except Exception:
		raise LoiTep("Không mở được tệp .xls; tệp có thể có mật khẩu hoặc bị hỏng.") from None
	trang = []
	for ws in sach.sheets():
		o = []
		for r in range(min(ws.nrows, TOI_DA_DONG + 1)):
			hang = []
			for c in range(ws.ncols):
				o_ = ws.cell(r, c)
				if o_.ctype == xlrd.XL_CELL_DATE:
					hang.append(xlrd.xldate.xldate_as_datetime(o_.value, sach.datemode))
				elif o_.ctype == xlrd.XL_CELL_EMPTY:
					hang.append(None)
				else:
					hang.append(o_.value)
			o.append(hang)
		_kiem_co(o)
		trang.append(dict(ten=ws.name, o=o))
	return trang


def doc_pdf(noi_dung, mat_khau=()):
	"""PDF thành dòng chữ theo từng trang, giữ thứ tự đọc của PyMuPDF.

	PDF bị khoá mật khẩu: v641 thử đúng các mật khẩu anh tự khai trong Cài đặt
	(sao kê thẻ Shinhan gửi qua thư thường khoá); không thử đoán mật khẩu nào khác.
	"""
	try:
		import pymupdf as fitz
	except ImportError:
		try:
			import fitz
		except ImportError:
			raise LoiTep("Máy chủ chưa có bộ đọc PDF; báo quản trị cài PyMuPDF.") from None
	try:
		tl = fitz.open(stream=noi_dung, filetype="pdf")
	except Exception:
		raise LoiTep("Không mở được PDF; tải lại tệp gốc.") from None
	if tl.needs_pass and not any(m and tl.authenticate(m) for m in mat_khau or ()):
		tl.close()
		raise LoiTep("PDF có mật khẩu; khai mật khẩu mở PDF ở Cài đặt lõi (mục Hộp thư đối soát), hoặc mở bằng mật khẩu "
			"rồi in lại thành PDF không khoá.")
	if tl.page_count > TOI_DA_TRANG_PDF:
		tl.close()
		raise LoiTep("PDF quá %s trang; tải bản CSV hoặc Excel của báo cáo, hoặc chia theo kỳ." % TOI_DA_TRANG_PDF)
	trang, tong_dong = [], 0
	for so, tr in enumerate(tl, 1):
		dong = [d.rstrip() for d in tr.get_text("text", sort=True).splitlines()]
		dong = [d for d in dong if d.strip()]
		tong_dong += len(dong)
		if tong_dong > TOI_DA_DONG:
			tl.close()
			raise LoiTep("PDF quá %s dòng chữ; tải bản CSV hoặc Excel của báo cáo, hoặc chia theo kỳ." % TOI_DA_DONG)
		trang.append(dict(ten="Trang %s" % so, dong=dong))
	tl.close()
	return trang


# Lỗi khi giải nén MỘT tệp con: sai CRC, dữ liệu nén hỏng, cụt giữa chừng,
# kiểu nén không hỗ trợ. Không bắt LoiTep (trần dung lượng vẫn dừng cả gói).
LOI_GIAI_NEN = (zipfile.BadZipFile, zlib.error, EOFError, NotImplementedError)


def doc_zip(noi_dung, sau=0, mat_khau=()):
	"""Trả [(tên, byte, lỗi, mã băm lỗi)]; tệp con hỏng có byte None và lý do.
	Tệp con có mật khẩu (ZipCrypto) thì thử các mật khẩu anh tự khai (v641)."""
	if sau > 0:
		raise LoiTep("Tệp nén lồng trong tệp nén; giải nén rồi tải từng tệp.")
	ra = []
	con_lai = TOI_DA_GIAI_NEN
	with zipfile.ZipFile(io.BytesIO(noi_dung)) as z:
		ds = [i for i in z.infolist() if not i.is_dir() and not i.filename.startswith("__MACOSX")]
		if len(ds) > TOI_DA_TEP_ZIP:
			raise LoiTep("Tệp nén có quá %s tệp; tải từng tệp." % TOI_DA_TEP_ZIP)
		for i in ds:
			pwd = None
			if i.flag_bits & 0x1:
				pwd = _mat_khau_zip(z, i, mat_khau)
				if pwd is None:
					raise LoiTep("Tệp nén có mật khẩu; khai mật khẩu ở Cài đặt lõi (mục Hộp thư đối soát), hoặc giải nén "
						"bằng mật khẩu rồi tải tệp bên trong.")
			if i.file_size > TOI_DA_BYTE:
				raise LoiTep("Tệp trong gói nén quá 20 MB; tải riêng tệp đó.")
			ten_con = i.filename.rsplit("/", 1)[-1]
			# Đọc từng khúc, dừng ngay khi vượt trần từng tệp hoặc trần cả gói.
			khuc, da_doc = [], 0
			try:
				with z.open(i, pwd=pwd) as f:
					while True:
						b = f.read(1024 * 1024)
						if not b:
							break
						da_doc += len(b)
						if da_doc > TOI_DA_BYTE:
							raise LoiTep("Tệp trong gói nén quá 20 MB; tải riêng tệp đó.")
						if da_doc > con_lai:
							raise LoiTep("Gói nén giải ra quá 40 MB; tải từng tệp hoặc chia gói nhỏ hơn.")
						khuc.append(b)
			except LOI_GIAI_NEN:
				# Codex #450: một tệp con sai CRC hay dữ liệu nén hỏng không làm
				# mất các tệp tốt bên cạnh. Tệp hỏng thành mục lỗi riêng; mã băm
				# lấy từ gói gốc và tên tệp con nên tải lại cùng gói vẫn khớp.
				con_lai -= da_doc
				ra.append((ten_con, None, "Tệp trong gói nén bị hỏng (sai CRC hoặc dữ liệu nén lỗi); tải lại tệp gốc từ email.",
					bam(noi_dung + b"\0" + i.filename.encode("utf-8"))))
				continue
			con_lai -= da_doc
			ra.append((ten_con, b"".join(khuc), None, None))
	return ra


def _mat_khau_zip(z, i, mat_khau):
	"""Mật khẩu đúng của một tệp con trong ZIP (thử đọc vài byte), hoặc None."""
	for m in mat_khau or ():
		if not m:
			continue
		b = m.encode("utf-8") if isinstance(m, str) else m
		try:
			with z.open(i, pwd=b) as f:
				f.read(1)
			return b
		except (RuntimeError, NotImplementedError, zipfile.BadZipFile, zlib.error):
			continue
	return None


def doc_tep(ten, noi_dung, sau=0, mat_khau=()):
	"""Trả danh sách tệp đã đọc: [{ten, loai, sha256, trang}].

	Zip trả nhiều phần tử (mỗi tệp bên trong một bản), tệp đơn trả một.
	"""
	if not isinstance(noi_dung, (bytes, bytearray)) or not noi_dung:
		raise LoiTep("Tệp trống; chọn lại tệp.")
	if len(noi_dung) > TOI_DA_BYTE:
		raise LoiTep("Tệp quá 20 MB; chia theo kỳ rồi tải từng phần.")
	noi_dung = bytes(noi_dung)
	loai = loai_tep(ten, noi_dung)
	if loai == "zip":
		ra = []
		for ten_con, byte_con, loi_con, sha_con in doc_zip(noi_dung, sau, mat_khau):
			# Codex #446 H3: một tệp con hỏng không chặn các tệp con còn lại.
			# Tệp con hỏng thành một phần tử loai="loi" mang lý do và mã băm
			# riêng, để màn nhận hiện đúng tệp nào hỏng.
			if loi_con:
				ra.append(dict(ten=ten_con, loai="loi", sha256=sha_con, trang=[], loi=loi_con))
				continue
			try:
				ra.extend(doc_tep(ten_con, byte_con, sau + 1, mat_khau))
			except LoiTep as e:
				ra.append(dict(ten=ten_con, loai="loi", sha256=bam(byte_con), trang=[], loi=str(e)))
		return ra
	if loai == "pdf":
		return [dict(ten=ten, loai=loai, sha256=bam(noi_dung), trang=doc_pdf(noi_dung, mat_khau))]
	doc = {"csv": doc_csv, "xlsx": doc_xlsx, "xls": doc_xls, "html": doc_html}[loai]
	return [dict(ten=ten, loai=loai, sha256=bam(noi_dung), trang=doc(noi_dung))]
