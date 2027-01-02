"""v944 Tệp Excel theo đúng cấu trúc bảng lương Phòng Nhân sự đang dùng. THUẦN, không chạm Frappe.

Anh Việt 22/12/2026: tệp xuất ra theo cấu trúc của bảng lương Phòng Nhân sự gửi. Tên trang tính, hàng
tiêu đề, thứ tự cột nằm ở du_lieu/mau_bang_luong.json (rút từ bảng lương tháng 11/2026, chỉ tiêu đề,
không có số liệu của ai). Ô nào app không có số thì để TRỐNG, không điền 0: thuế, bảo hiểm, phí dịch vụ
do Phòng Nhân sự tính; app chưa có số làm thêm giờ nên trang Overtime chỉ có tiêu đề.

du: kết quả bang_ns.du_lieu (nguoi, cham, thay_doi). Bản gửi qua email (kin=True) không mang số căn
cước, mã số thuế, số tài khoản; ba số đó chỉ có khi tải ở trang nhân sự sau khi đăng nhập.
"""
import calendar
import datetime
import json
import os

DUONG = os.path.join(os.path.dirname(os.path.abspath(__file__)), "du_lieu", "mau_bang_luong.json")
KIN = ("so_cccd", "ma_so_thue", "ngan_hang", "so_tai_khoan", "chu_tai_khoan")

# Cột (số thứ tự từ 1) -> ô của người. Có ca kiểm đối chiếu với chữ tiêu đề trong mẫu.
COT_LUONG = {2: "ma", 4: "ho_ten", 5: "so_cccd", 6: "ma_so_thue", 7: "luong", 8: "tinh_trang", 9: "loai", 10: "ngay_chinh_thuc",
	12: "cach_luong", 20: "cong", 63: "phu_cap_so", 76: "thuong"}
COT_CHAM = {3: "ma", 4: "ho_ten", 5: "chuc_vu", 6: "bo_phan", 8: "dia_diem", 9: "tinh_trang", 10: "loai", 42: "cong", 46: "phep_thang",
	59: "ngay_vao", 60: "ngay_nghi", 62: "cach_luong", 63: "phep_con", 65: "gio"}
# v1352 nút Xuất Excel: quản lý bộ phận cũng tải được nên bỏ hình thức trả lương; thêm ba cột công app tính được.
COT_XUAT = {**{c: o for c, o in COT_CHAM.items() if o != "cach_luong"}, 43: "cong_thu_viec", 44: "cong_chinh_thuc", 45: "cong_chuan"}
COT_PHEP = {2: "ma", 3: "ho_ten", 4: "chuc_vu", 5: "ngay_sinh", 6: "email", 7: "ngay_vao", 8: "ngay_nghi", 11: "phep_nam", 17: "phep_con"}
COT_HO_SO = {3: "ma", 4: "tinh_trang", 5: "ho_ten", 6: "ngay_sinh", 7: "hon_nhan", 8: "gioi_tinh", 10: "so_cccd", 11: "ngay_cap",
	13: "ngay_vao", 14: "ngay_nghi", 15: "phep_nam", 16: "thuong_tru", 17: "noi_o", 18: "sdt", 19: "email", 24: "nguoi_phu_thuoc",
	28: "ma_so_thue", 29: "chu_tai_khoan", 30: "so_tai_khoan", 31: "ngan_hang", 33: "chuc_vu", 37: "bo_phan", 38: "dia_diem", 39: "luong",
	45: "phu_cap_so", 47: "luong_gio", 52: "het_thu_viec", 54: "han_hd", 70: "bo_phan", 72: "loai", 75: "cach_luong"}
COT_NGHI = {2: "ma", 3: "ho_ten", 4: "chuc_vu", 5: "ngay_nghi", 6: "ly_do_nghi"}
# Trang Changed data: mục của lịch sử -> cột ghi giá trị mới.
COT_DOI = {"ho_ten": 4, "gioi_tinh": 6, "ngay_sinh": 7, "thuong_tru": 8, "email": 9, "ma_so_thue": 12, "sdt": 14, "tai_khoan": 17,
	"nguoi_phu_thuoc": 20, "so_cccd": 26, "ngay_cap": 28, "loai_nv": 43, "chuc_danh": 41, "chuc_vu": 68, "ten_bo_phan": 42, "chi_nhanh": 44,
	"luong": 70, "phu_cap": 102, "noi_o": 68}
COT_GHI_CHU = 68
GHI_CHU = {"noi_o": "Nơi ở hiện tại", "chuc_vu": "Cấp quản lý"}
O_NGAY = ("ngay_sinh", "ngay_cap", "ngay_vao", "ngay_nghi", "het_thu_viec", "ngay_chinh_thuc")
COT_NGAY_1 = 11   # cột K: ngày 1 của trang chấm công
MAU_O = {"cuoi_tuan": "F8CBAD", "nghi": "92D050", "quen": "FF9999", "khong_phep": "FFE699", "cho_duyet": "D9C3F0"}
MAU_DAU = {"?": "quen", "KP": "khong_phep", "CD": "cho_duyet"}   # dấu của bang_cong_ngay.dau_ngay
CHU_GIAI = "Ô ngày là số giờ làm. AL phép năm, SL ốm, UL không lương, PL nghỉ có lương khác, ML thai sản, WL cưới, FL tang, CL nghỉ bù."
CHU_GIAI_XUAT = (" MC khám thai, PA vợ sinh, BL sinh nhật, PH nghỉ lễ. Dấu - là ngày không có giờ làm. Ô đỏ (?) là quên chấm vào hoặc ra, cần sửa giờ "
	"trước khi khoá kỳ. Ô vàng (KP) là có ca mà không đi làm, chưa có đơn nghỉ. Ô tím (CD) là lượt chấm "
	"công chờ duyệt, số còn có thể đổi. Ngày làm nhiều ca có một ca như vậy thì ô ghi số giờ đã làm, nền vẫn đỏ, vàng, tím. Nền cam là Thứ Bảy, Chủ Nhật; nền xanh là ngày lễ, ngày nghỉ có đơn.")


def mau():
	with open(DUONG, encoding="utf-8") as f:
		return json.load(f)


def an_toan(v):
	"""Chữ do nhân viên tự gõ bắt đầu bằng = + - @ thì Excel có thể chạy như công thức: thêm dấu nháy."""
	if isinstance(v, str) and v[:1] in ("=", "+", "-", "@", "\t", "\r"):
		return "'" + v
	return v


def ngay_o(v):
	try:
		return datetime.date.fromisoformat(str(v or "")[:10])
	except ValueError:
		return None


def ma_nghi(ten, co_luong=True):
	"""Ký hiệu nghỉ của bảng chấm công Phòng Nhân sự theo tên loại nghỉ khai trên app."""
	t = " %s " % str(ten or "").lower()
	for tu, ma in (("không lương", "UL"), ("khám thai", "MC"), ("thai sản", "ML"), ("vợ sinh", "PA"), ("ốm", "SL"), ("cưới", "WL"),
			("kết hôn", "WL"), ("tang", "FL"), ("sinh nhật", "BL"), ("nghỉ bù", "CL"), ("lễ", "PH"), ("phép năm", "AL"),
			("nghỉ phép", "AL")):
		if tu in t:
			return ma
	return "PL" if co_luong else "UL"


def _gia_tri(n, o, kin):
	if kin and o in KIN:
		return None
	v = n.get(o)
	if o in O_NGAY:
		return ngay_o(v)
	return None if v in ("", None) else an_toan(v)


def dong_doi(thay_doi, kin=False):
	"""Mỗi (người, ngày hiệu lực) một dòng của trang Changed data. Phiếu biến động ghi ngày hiệu lực của phiếu dù
	duyệt muộn; sửa hồ sơ thường thì là ngày sửa. Hai lần đổi cùng mục trong ngày giữ lần sau.
	thay_doi: mới trước, như lich_su_ns.ds."""
	gom = {}
	for d in reversed(thay_doi or []):
		cot = COT_DOI.get(d.get("muc"))
		if not cot or (kin and d.get("muc") in KIN + ("tai_khoan",)):
			continue
		k = (str(d.get("hieu_luc") or d.get("luc") or "")[:10], d.get("ma") or "", d.get("ho_ten") or "")
		o = gom.setdefault(k, {})
		if cot == COT_GHI_CHU:   # mẫu không có cột riêng cho mục này, ghi ở cột Remark
			o.setdefault(cot, {})[GHI_CHU[d.get("muc")]] = d.get("moi") or ""
		else:
			o[cot] = d.get("moi") or ""
	for x in gom.values():
		chu = ["%s: %s" % c for c in (x.pop(COT_GHI_CHU, None) or {}).items() if c[1]]
		if chu:
			x[COT_GHI_CHU] = "; ".join(chu)
	return [(k, gom[k]) for k in sorted(gom)]


def dung_cham(wb, du, ghi_chu):
	"""v1352: riêng trang chấm công, cho nút Xuất Excel của Bảng chấm công. du thêm ngay_ds (các ngày của kỳ, tuần thì bảy ngày),
	le, dau, hom_nay (bang_cong_ngay.so_lieu). ghi_chu: kỳ, tình trạng khoá và bộ lọc, ghi ngay dưới tên bảng."""
	return dung(wb, du, True, ghi_chu)


def dung(wb, du, kin=False, chi_cham=None):
	"""Thêm tám trang của mẫu vào sổ wb. wb là openpyxl.Workbook, đã bỏ trang trống mặc định. chi_cham: chỉ trang chấm công,
	kèm ghi chú này (dung_cham)."""
	from openpyxl.styles import Alignment, Font, PatternFill
	from openpyxl.utils import get_column_letter
	thang = str(du["thang"])
	nam, th = int(thang[:4]), int(thang[5:7])
	so_ngay = calendar.monthrange(nam, th)[1]
	if chi_cham is not None:
		so_ngay = len(du["ngay_ds"])
	cuoi = du["ngay_ds"][-1] if chi_cham is not None else datetime.date(nam, th, so_ngay)
	nguoi = du["nguoi"]
	dam, nen = Font(bold=True), PatternFill("solid", fgColor="DDEFF3")
	giua = Alignment(horizontal="center", vertical="center", wrap_text=True)

	for m in mau():
		if chi_cham is not None and m["sheet"] != "CHAM_CONG":
			continue
		ten = "%02d %d" % (th, nam) if m["sheet"] == "CHAM_CONG" else m["sheet"]
		ws = wb.create_sheet(ten)

		co_so = set()   # cột app có ghi số: luôn hiện, kể cả khi mẫu tháng 11 đang ẩn

		def ghi(r, c, v, ws=ws, co_so=co_so):
			if v is None:
				return
			co_so.add(c)
			o = ws.cell(r, c, v)
			if isinstance(v, datetime.date):
				o.number_format = "dd/mm/yyyy"
			elif isinstance(v, (int, float)) and abs(v) >= 1000:
				o.number_format = "#,##0"

		def tieu(r, c, v, ws=ws):
			o = ws.cell(r, c, v)
			o.font, o.fill, o.alignment = dam, nen, giua

		for r, c, chu in m["o"]:
			if m["sheet"] == "AL" and r == 2 and c >= 18:
				chu = nam
			elif m["sheet"] in ("AL", "CHAM_CONG") and "2026" in str(chu):
				chu = str(chu).replace("30/11/2026", cuoi.strftime("%d/%m/%Y")).replace("2026", str(nam))
			elif m["sheet"] == "PC khác":
				chu = str(chu).replace("Công tháng 11", "Công tháng %d" % th)
			tieu(r, c, int(chu) if str(chu).isdigit() else chu)
		for g in m["gop"]:
			ws.merge_cells(g)
		d0 = m["cuoi"] + 1

		if m["sheet"] == "Salary":
			ws["D6"] = "BẢNG LƯƠNG / PAYROLL %02d/%d" % (th, nam)
			ws["D7"] = "Cột để trống do Phòng Nhân sự tính (thuế, bảo hiểm, phí dịch vụ, làm thêm giờ)."
			_nguoi(ghi, nguoi, COT_LUONG, d0, kin)
		elif m["sheet"] == "CHAM_CONG":
			d0 = 13 if chi_cham is None else 11
			_cham(ws, ghi, tieu, du, chi_cham, d0, kin)
		elif m["sheet"] == "AL":
			tieu(2, 17, "AL Balance %d - Số ngày AL còn lại tính tới ngày %s" % (nam, cuoi.strftime("%d/%m/%Y")))
			ws["R1"] = "AL RECORDING %d (DATA FROM TIMESHEET)" % nam
			d0 = 6
			co_phep = [n for n in nguoi if n.get("phep_nam") is not None]
			_nguoi(ghi, co_phep, COT_PHEP, d0, kin)
			for i, n in enumerate(co_phep):
				for t, v in enumerate(n.get("phep_theo_thang") or []):
					ghi(d0 + i, 18 + t, v)
		elif m["sheet"] == "MTF":
			_nguoi(ghi, nguoi, COT_HO_SO, d0, kin)
		elif m["sheet"] == "PC khác":
			for i, n in enumerate([x for x in nguoi if x.get("phu_cap_so")]):
				for c, v in ((1, n["ma"]), (2, an_toan(n["ho_ten"])), (7, "%s: %s đ" % (n.get("ten_phu_cap") or "Phụ cấp",
						"{:,}".format(int(n["phu_cap_so"])).replace(",", "."))), (11, n.get("cong"))):
					ghi(d0 + i, c, v)
		elif m["sheet"] == "Resigned":
			ws["A2"], ws["A7"], ws["D7"] = "RESIGNED STAFF LIST", "Tháng/ Month:", "%02d/%d" % (th, nam)
			nghi = [n for n in nguoi if str(n.get("ngay_nghi") or "")[:7] == thang]
			_nguoi(ghi, nghi, COT_NGHI, d0, kin)
			for i in range(len(nghi)):
				ghi(d0 + i, 9, th)
				ghi(d0 + i, 10, nam)
		elif m["sheet"] == "Changed data":
			ws["A2"], ws["A7"], ws["C7"] = "MONTHLY PAYROLL UPDATE", "Tháng/ Month:", "%02d/%d" % (th, nam)
			for i, ((ngay, ma, ho_ten), cot) in enumerate(dong_doi(du.get("thay_doi"), kin)):
				for c, v in ((1, i + 1), (2, ma), (3, an_toan(ho_ten)), (69, ngay_o(ngay)), (120, th), (121, nam)):
					ghi(d0 + i, c, v)
				for c, v in cot.items():
					ghi(d0 + i, c, an_toan(v))
		for c in range(1, ws.max_column + 1):
			ws.column_dimensions[get_column_letter(c)].width = 6.5 if m["sheet"] == "CHAM_CONG" and COT_NGAY_1 <= c < COT_NGAY_1 + 31 else \
				18 if chi_cham is None else {1: 6, 4: 26, 5: 18, 6: 18}.get(c, 13)
			la_ngay = m["sheet"] == "CHAM_CONG" and COT_NGAY_1 <= c < COT_NGAY_1 + 31
			ws.column_dimensions[get_column_letter(c)].hidden = c >= COT_NGAY_1 + so_ngay if la_ngay else c in m["an"] and c not in co_so
		ws.freeze_panes = ws.cell(d0, 5)
	return wb


def _cham(ws, ghi, tieu, du, ghi_chu, d0, kin):
	"""Trang chấm công. ghi_chu None là trang của tệp tính lương; có chữ là tệp của nút Xuất Excel (dung_cham)."""
	from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
	from openpyxl.utils import get_column_letter
	from openpyxl.worksheet.properties import PageSetupProperties
	nam, th = int(du["thang"][:4]), int(du["thang"][5:7])
	xuat = ghi_chu is not None
	ngay_ds = du["ngay_ds"] if xuat else [datetime.date(nam, th, i + 1) for i in range(calendar.monthrange(nam, th)[1])]
	cot_ngay = {d.day: COT_NGAY_1 + i for i, d in enumerate(ngay_ds)}
	nen = {k: PatternFill("solid", fgColor=m) for k, m in MAU_O.items()}
	le = du.get("le") or ()
	ws["A2"] = "BẢNG CHẤM CÔNG HÀNG THÁNG / MONTHLY ATTENDANCE RECORD" if not xuat or len(ngay_ds) > 7 else "BẢNG CHẤM CÔNG TUẦN / WEEKLY ATTENDANCE RECORD"
	ws["A6"], ws["D6"] = "Tháng/ Month:", "%02d/%d" % (th, nam)
	ws["K2"] = CHU_GIAI + (CHU_GIAI_XUAT if xuat else "")
	if xuat:
		ws["A3"] = ghi_chu
		for vung in ("A3:D5", "K2:AO5"):
			ws.merge_cells(vung)
			ws[vung.split(":")[0]].alignment = Alignment(wrap_text=True, vertical="top")
		for r in (3, 4, 5):
			ws.row_dimensions[r].height = 32
	for d in ngay_ds:
		c, nghi_tuan = cot_ngay[d.day], d.weekday() > 4
		tieu(9, c, d)
		ws.cell(9, c).number_format = "dd/mm"
		tieu(10, c, ("T2", "T3", "T4", "T5", "T6", "T7", "CN")[d.weekday()])
		if nghi_tuan or d.day in le:
			ws.cell(9, c).fill = ws.cell(10, c).fill = nen["nghi" if d.day in le else "cuoi_tuan"]
	ds = du["nguoi"] if xuat else [n for n in du["nguoi"] if n["nhan_vien"] in du["cham"] or not n.get("ngay_nghi")]
	_nguoi(ghi, ds, COT_XUAT if xuat else COT_CHAM, d0, kin)
	giua = Alignment(horizontal="center")
	for i, n in enumerate(ds):
		r = d0 + i
		ghi(r, 55, th)
		ghi(r, 56, nam)
		ws.cell(r, 56).number_format = "0"   # năm, không phải số tiền: 2027 chứ không 2,027
		cham = {int(k): v for k, v in (du["cham"].get(n["nhan_vien"]) or {}).items()}
		dau = (du.get("dau") or {}).get(n["nhan_vien"]) or {}
		for d in ngay_ds:
			v, o = cham.get(d.day), ws.cell(r, cot_ngay[d.day])
			if v is None:
				v = dau.get(d.day)
			if v is None and xuat and d < du["hom_nay"]:
				v = "-"
			ghi(r, o.column, v)
			o.alignment = giua
			if isinstance(v, (int, float)):
				o.number_format = "0.00"
			mau_o = MAU_DAU[dau[d.day]] if d.day in dau else "nghi" if isinstance(v, str) and v != "-" else \
				"cuoi_tuan" if d.weekday() > 4 else ""
			if mau_o:
				o.fill = nen[mau_o]
	if xuat:
		ke = Side(style="thin", color="BFBFBF")
		for hang in ws.iter_rows(min_row=9, max_row=d0 + len(ds) - 1, max_col=max(COT_XUAT)):
			for o in hang:
				o.border = Border(left=ke, right=ke, top=ke, bottom=ke)
		ws["A2"].font = Font(bold=True, size=14)
		# In một trang ngang khổ A3, lặp hàng tiêu đề.
		ws.page_setup.orientation, ws.page_setup.paperSize, ws.page_setup.fitToHeight = "landscape", 8, 0
		ws.sheet_properties.pageSetUpPr = PageSetupProperties(fitToPage=True)
		ws.print_title_rows = "9:10"
		ws.auto_filter.ref = "A%d:%s%d" % (d0 - 1, get_column_letter(max(COT_XUAT)), d0 + max(len(ds), 1) - 1)


def _nguoi(ghi, ds, cot, d0, kin):
	for i, n in enumerate(ds):
		ghi(d0 + i, 1, i + 1)
		for c, o in cot.items():
			ghi(d0 + i, c, _gia_tri(n, o, kin))
