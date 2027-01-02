"""Kiem thu XUNG HO trong thong bao gui nguoi dung (v293).

Vi sao co tep nay
-----------------
Anh Viet 24/08/2026: app Vagabond la he thong quan tri doanh nghiep, thong
bao loi khong duoc xung "em". Da ra soat va doi 267 cau (182 ben Python, 85
ben JS) sang "he thong", "vui long" hoac "bo phan ky thuat".

Doi mot lan thi de, giu cho no khong quay lai moi kho: moi man hinh moi deu
co nguoi go them mot cau toast, va "go giup em" la loi noi tu nhien cua
nguoi Viet. Ca kiem duoi day la hang rao: them cau moi co "em" thi cong
kiem truoc deploy do ngay, khong cho di tiep.

Ba vung duoc chua, va ly do:
  - vagabond/mau_chuan.py: chua don vi CSS "0.86em", khong phai xung ho.
  - LOI_NHAN_MAU / LOI_NHAN_HD_MAU trong bao_gia.py va nam cau tuong ung
    trong 11-khach-ca-hop-dong.js: day la cau SALES GUI KHACH, nguoi ban tu
    xung "ben em" voi khach la dung phep. Doi thanh "ben he thong da dinh
    kem bao gia" la cau vo nghia.
  - public/js/vendor/: thu vien ben ngoai.

Chu thich trong ma nguon cung duoc chua: chung chep NGUYEN VAN loi anh Viet
noi, sua vao do la lam sai loi trich dan, va khong ai nhin thay chung tren
man hinh.

Ca kiem chay bang doc tep tren dia, khong can Frappe, khong can site, khong
can thu vien mang - de con chay duoc tren may CI tay khong.
"""

import ast
import io
import os
import re

from vagabond.khung.kiem_thu.nen import ca, la

GOI = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
JS = os.path.join(GOI, "public", "js")

# Chan "em" dung mot minh. Khong tinh "0.86em" (don vi CSS), "them", "kem",
# "emp" (ten lop CSS): do la chu khac chu khong phai dai tu.
DAI_TU = re.compile(r"(?<![A-Za-zÀ-ỹ0-9._])[Ee]m(?![A-Za-zÀ-ỹ_])")

CHUA_TEP_PY = {"mau_chuan.py"}
# v729: LUAT_SALES_GUI_KHACH (hop_thu_tro_ly.py) là lời dặn trợ lý soạn câu SALES
# GỬI KHÁCH trong Chat tư vấn khách; tiệm tự xưng "em" với khách là đúng phép,
# không phải hệ thống xưng với người dùng.
# v777: LUAT_GOI_Y_THEM (goi_y_sales_thuan.py) dặn trợ lý soạn câu hỏi khách phần
# còn thiếu, cũng là câu Sales gửi khách, cùng lý do như trên.
# v811: LUAT_THEM (hop_thu_tro_ly.py) là luật thêm cho trợ lý soạn câu gửi khách, cùng lý do.
# v914: CAU_MON_MOI_MAU (tang_qua.py) là câu Sales nhắn khách VIP món mới qua Zalo của tiệm, cùng lý do;
# v967: CHU_DAP_LOI (zalo_tro_ly_thuan.py) là các chữ nhân viên nhắn để đáp lời, dùng để nhận ra, không hiện ra.
# v1192, v1222: LUAT_SOAN_ZALO, LUAT_TU_GUI (zalo_gd_thuan.py) dặn mô hình soạn câu giám đốc nhắn trên Zalo của mình, không phải hệ thống tự xưng.
# v1222: CHU_QUYET, LOI_XUNG, CAU_HEN, SAI_KHI_ANH, SAI_KHI_CHI, RE_GOI_CHI, RE_TU_ANH, RE_THUA_ANH, _KHONG_KEM (cùng tệp) là mẫu nhận chữ và câu giám đốc nhắn nhân viên.
# v1324: LUAT_DUNG_VIEC, _RE_CHO_DUYET, _RE_CHUNG (cùng tệp) cùng lý do. v1358: _TU_DEM (cùng tệp) là các chữ nhân viên nhắn kèm câu dạ.
# XUNG_HO_DAU_TEN là danh sách chữ xưng hô đứng đầu tên khách để không ghép trùng, không phải câu hiện ra.
# v1219: NHOM_NHAC_KHACH là câu Sales gửi khách hỏi dở (nhac_khach_thuan.py); CHU_TIEM_HEN_BAO, CHU_KHACH_THOI,
# CHU_KHACH_XEM_LAI là mẫu nhận ra câu khách, câu Sales đã nhắn, không hiện ra. Cùng lý do như trên.
# v1250: LUAT_TRA_BINH_LUAN, CHU_SUONG_SA (binh_luan_thuan.py) kể các chữ suồng sã để cấm trong câu trả lời khách, không hiện ra.
# v1335: RE_HEN_KHACH, RE_XIN_KHACH, RE_CHAO_KHACH, DAU_CAU_KHACH (skill_tra_loi.py) là mẫu nhận chữ trong câu Sales gửi khách.
# v1372: CHU_KHACH_KET (khach_bo_quen.py) là các chữ khách nhắn để kết thúc cuộc chat, dùng để nhận ra, không hiện ra.
# v1399: LUAT_RUT_CACH_NOI (cach_noi_thuan.py) dặn mô hình viết câu mẫu tiệm nhắn khách, không hiện ra.
# v1416: LUAT_HOI_XUNG (hop_thu_tro_ly.py) dặn trợ lý hỏi khách là anh hay chị; _KHONG_TU_XUNG (tin_tu_dong_thuan.py) là mẫu nhận chữ khách nhắn. Cùng lý do.
# v1422: CAU_GIAM_DOC_DUYET (bản vá) là 42 câu giám đốc duyệt để nói với khách trong chat.
CHUA_HANG = ("RE_HEN_KHACH", "RE_XIN_KHACH", "RE_CHAO_KHACH", "DAU_CAU_KHACH", "LUAT_TRA_BINH_LUAN", "CHU_SUONG_SA", "LOI_NHAN_MAU", "LOI_NHAN_HD_MAU", "LUAT_SALES_GUI_KHACH", "LUAT_GOI_Y_THEM", "LUAT_THEM",
	"CAU_MON_MOI_MAU", "XUNG_HO_DAU_TEN", "CHU_DAP_LOI", "LUAT_SOAN_ZALO", "NHOM_NHAC_KHACH", "CHU_TIEM_HEN_BAO", "CHU_KHACH_THOI", "CHU_KHACH_XEM_LAI", "LUAT_TU_GUI",
	"CHU_QUYET", "LOI_XUNG", "CAU_HEN", "SAI_KHI_ANH", "SAI_KHI_CHI", "RE_GOI_CHI", "RE_TU_ANH", "RE_THUA_ANH", "_KHONG_KEM", "LUAT_DUNG_VIEC", "_RE_CHO_DUYET",
	"_RE_CHUNG", "_TU_DEM", "CHU_KHACH_KET", "LUAT_RUT_CACH_NOI", "LUAT_HOI_XUNG", "_KHONG_TU_XUNG", "CAU_GIAM_DOC_DUYET")

CAU_SALES_GUI_KHACH = {
	"Anh chị xem giúp em phần Điều 2 rồi phản hồi trước thứ Sáu ạ.",
	"Anh chị ký đóng dấu rồi gửi lại bên em một bản scan giúp em ạ.",
	"Bên em đã đính kèm báo giá đã chốt làm Phụ lục 01 của Hợp đồng ạ.",
	"Sau khi nhận cọc đợt 1 bên em sẽ lên lịch sản xuất ngay ạ.",
	"Anh chị cần điều chỉnh chỗ nào thì báo em, bên em gửi lại bản mới ạ.",
	# v532: câu trên trang order nói với khách, nay là mặc định của nhãn
	# marketing trong noi_dung_web.NHAN. Giọng tiệm nói với khách, giữ nguyên.
	"Hôm nay đã hết khung giờ nhận. Anh chị đặt cho ngày mai giúp em nhé.",
}


def _xung_em(chu):
	# "Trẻ em" là danh từ nghiệp vụ đặt bàn, không phải hệ thống tự xưng.
	# Chỉ bỏ cụm này, vẫn bắt "trẻ em ... báo em" trong cùng câu.
	# v715: thẻ HTML <em> trong khuôn in sẵn của trang khách (in_san_web) là thẻ chữ nghiêng,
	# không phải hệ thống tự xưng. Chỉ bỏ đúng tên thẻ, chữ bên trong thẻ vẫn được soi.
	chu = re.sub(r"</?em(?=[\s>])", "<i", chu)
	return DAI_TU.search(re.sub(r"\btrẻ\s+em\b", "trẻ nhỏ", chu, flags=re.IGNORECASE))


def _vung_chua(cay):
	"""Khoang dong cua hai hang so cau mau gui khach."""
	ra = []
	for nut in cay.body:
		if isinstance(nut, ast.Assign):
			for d in nut.targets:
				if isinstance(d, ast.Name) and d.id in CHUA_HANG:
					ra.append((nut.lineno, getattr(nut, "end_lineno", nut.lineno)))
	return ra


def _soi_python():
	ra = []
	for goc, thu_muc, tep in os.walk(GOI):
		thu_muc[:] = [t for t in thu_muc if t not in ("kiem_thu", "__pycache__", "node_modules")]
		for t in sorted(tep):
			if not t.endswith(".py") or t in CHUA_TEP_PY:
				continue
			p = os.path.join(goc, t)
			try:
				cay = ast.parse(io.open(p, encoding="utf-8").read())
			except Exception:
				continue
			chua = _vung_chua(cay)
			# Chuoi dung mot minh lam mot cau lenh la loi ghi chu (docstring
			# hoac chu thich dai giua ham), khong ai nhin thay tren man hinh.
			ghi_chu = {
				id(n.value)
				for n in ast.walk(cay)
				if isinstance(n, ast.Expr)
				and isinstance(n.value, ast.Constant)
				and isinstance(n.value.value, str)
			}
			for nut in ast.walk(cay):
				if not (isinstance(nut, ast.Constant) and isinstance(nut.value, str)):
					continue
				if id(nut) in ghi_chu:
					continue
				if any(a <= nut.lineno <= b for a, b in chua):
					continue
				# HTML emphasis tag trong allowlist, không phải câu xưng hô.
				if (os.path.relpath(p, GOI) in ('web_vue.py', 'bang_tin_thuan.py') and nut.value == 'em'
					and any(isinstance(n, ast.Assign) and any(isinstance(t, ast.Name) and t.id == 'THE' for t in n.targets)
						and nut in list(ast.walk(n.value)) for n in ast.walk(cay))):
					continue
				if nut.value in CAU_SALES_GUI_KHACH:
					continue
				if _xung_em(nut.value):
					ra.append("%s:%d %s" % (os.path.relpath(p, GOI), nut.lineno,
											nut.value.replace("\n", " ")[:70]))
	return ra


MO_REGEX = set("(,=:[!&|?{};+-*%~^<>") | {"\n"}


def _chuoi_js(src):
	"""Cac chuoi trong tep JS. Bo chu thich va bieu thuc chinh quy.

	Khong dung regex de tim chuoi: chu thich trong repo nay chep nguyen van
	loi anh Viet noi, ma trong do co rat nhieu dau nhay va chu "em".
	"""
	ra = []
	i, n, truoc = 0, len(src), ""
	while i < n:
		c = src[i]
		if c == "/" and i + 1 < n and src[i + 1] == "/":
			j = src.find("\n", i)
			i = n if j < 0 else j
			continue
		if c == "/" and i + 1 < n and src[i + 1] == "*":
			j = src.find("*/", i + 2)
			i = n if j < 0 else j + 2
			continue
		if c == "/" and (truoc == "" or truoc in MO_REGEX):
			j, trong_lop = i + 1, False
			while j < n:
				d = src[j]
				if d == "\\":
					j += 2
					continue
				if d == "[":
					trong_lop = True
				elif d == "]":
					trong_lop = False
				elif d == "\n" or (d == "/" and not trong_lop):
					break
				j += 1
			i, truoc = j + 1, "/"
			continue
		if c in "\"'`":
			j = i + 1
			while j < n:
				d = src[j]
				if d == "\\":
					j += 2
					continue
				if d == c or (d == "\n" and c != "`"):
					break
				j += 1
			if j < n and src[j] == c:
				ra.append((src[:i].count("\n") + 1, src[i + 1:j]))
				i, truoc = j + 1, c
				continue
			i += 1
			continue
		if not c.isspace():
			truoc = c
		i += 1
	return ra


def _soi_js():
	ra = []
	for goc, thu_muc, tep in os.walk(JS):
		thu_muc[:] = [t for t in thu_muc if t != "vendor"]
		for t in sorted(tep):
			if not t.endswith(".js") or t == "app_bep.js":
				continue
			p = os.path.join(goc, t)
			for dong, than in _chuoi_js(io.open(p, encoding="utf-8").read()):
				if than in CAU_SALES_GUI_KHACH:
					continue
				if _xung_em(than):
					ra.append("%s:%d %s" % (os.path.relpath(p, GOI), dong, than[:70]))
	return ra


@ca("không thông báo Python nào còn xưng em")
def _():
	la("mọi chuỗi Python đã dùng giọng hệ thống", _soi_python(), [])


@ca("không thông báo JS nào còn xưng em")
def _():
	la("mọi chuỗi JS đã dùng giọng hệ thống", _soi_js(), [])


@ca("bộ soi thật sự đọc được mã nguồn chứ không quét trúng thư mục rỗng")
def _():
	# Mot ca kiem luon xanh vi khong tim thay tep nao thi te hon la khong co.
	so_py = sum(1 for g, _tm, ts in os.walk(GOI)
				if "kiem_thu" not in g and "__pycache__" not in g
				for t in ts if t.endswith(".py"))
	so_js = sum(1 for g, _tm, ts in os.walk(JS) if "vendor" not in g
				for t in ts if t.endswith(".js") and t != "app_bep.js")
	la("thấy đủ tệp nguồn hai bên", [so_py > 40, so_js > 20], [True, True])


@ca("#301 bộ soi phân biệt trẻ em, tên trường và đại từ trong cùng câu")
def tre_em():
	for chu in ("tre_em", "Số trẻ em từ 0 đến số khách", "2 trẻ em", "Trẻ em"):
		la(chu, bool(_xung_em(chu)), False)
	for chu in ("Báo em", "Trẻ em cần ghế, báo em nhé", "em sẽ xử lý"):
		la(chu, bool(_xung_em(chu)), True)
