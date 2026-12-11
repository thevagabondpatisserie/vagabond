# -*- coding: utf-8 -*-
"""Máy tự kiểm hồ sơ nhân sự ngay lúc người dùng điền và tải ảnh (anh Việt chốt 11/12/2026).

Bối cảnh: Phòng Nhân sự bên ngoài (Adecco) chỉ nhận dữ liệu tính lương, không còn duyệt hồ sơ.
Kế toán hoặc giám đốc duyệt thay; máy kiểm trước để hồ sơ tới tay người duyệt đã sạch lỗi
thường gặp (kế hoạch docs/nhan-su/ke-hoach-tu-dong-thay-adecco-12-2026.md, mục 6.2).

Không gửi ảnh căn cước ra dịch vụ ngoài: mọi phép kiểm chạy trên máy chủ của tiệm.

Hai mức:
- "loi": chắc chắn sai, chặn Gửi duyệt (số căn cước lệch năm sinh hay giới tính, trùng số căn
  cước với hồ sơ khác, ngày cấp trước ngày sinh).
- "canh_bao": có thể sai, hiện cho người điền và người duyệt, không chặn (ảnh tối, mờ, nhỏ; tên
  chủ tài khoản khác họ tên; mã tỉnh lạ; ngày cấp trước 14 tuổi).

Số căn cước 12 số (số định danh cá nhân theo quy định của Bộ Công an): 3 số đầu là mã tỉnh nơi đăng ký khai sinh,
số thứ 4 là mã thế kỷ và giới tính (0 nam 1900, 1 nữ 1900, 2 nam 2000, 3 nữ 2000, 4 nam 2100,
5 nữ 2100...), số thứ 5 và 6 là hai số cuối năm sinh. Chứng minh nhân dân 9 số không có quy luật
này nên không kiểm.

Toàn bộ tệp là phép THUẦN (không chạm Frappe); ca kiểm ở khung/kiem_thu/thu_ho_so_tu_kiem_787.py.
"""

import re
import unicodedata
from datetime import date

# Mã tỉnh, thành nơi đăng ký khai sinh (63 tỉnh trước sắp xếp 2025). Mã lạ chỉ cảnh báo, không chặn.
MA_TINH = frozenset((
	"001", "002", "004", "006", "008", "010", "011", "012", "014", "015", "017", "019", "020", "022", "024",
	"025", "026", "027", "030", "031", "033", "034", "035", "036", "037", "038", "040", "042", "044", "045",
	"046", "048", "049", "051", "052", "054", "056", "058", "060", "062", "064", "066", "067", "068", "070",
	"072", "074", "075", "077", "079", "080", "082", "083", "084", "086", "087", "089", "091", "092", "093",
	"094", "095", "096",
))

# Ngưỡng ảnh căn cước (đo trên ảnh xám thu về cạnh dài 800 điểm).
ANH_CANH_NGAN_TOI_THIEU = 500   # điểm ảnh, đo trên ảnh GỐC trước khi nén
ANH_SANG_TOI_THIEU = 45         # độ sáng trung bình 0-255
ANH_SANG_TOI_DA = 235
ANH_NET_TOI_THIEU = 6.0         # độ lệch chuẩn ảnh biên; ảnh nhoè cả khung cho số rất nhỏ

KHE_CCCD = ("cccd_1", "cccd_2")
TEN_KHE = {"cccd_1": "Ảnh căn cước mặt trước", "cccd_2": "Ảnh căn cước mặt sau"}


def _ngay(v):
	if isinstance(v, date):
		return v
	s = str(v or "").strip()[:10]
	try:
		y, m, d = s.split("-")
		return date(int(y), int(m), int(d))
	except (ValueError, TypeError):
		return None


def khong_dau(s):
	s = unicodedata.normalize("NFD", str(s or ""))
	s = "".join(c for c in s if unicodedata.category(c) != "Mn")
	return s.replace("đ", "d").replace("Đ", "D")


def ten_chuan(s):
	"""THUẦN: họ tên so được với tên chủ tài khoản (in hoa, không dấu, một khoảng trắng)."""
	return re.sub(r"\s+", " ", khong_dau(s).upper()).strip()


def kiem_so_cccd(so, ngay_sinh, gioi_tinh):
	"""THUẦN: (lỗi, cảnh báo) của số căn cước so với ngày sinh, giới tính đã điền."""
	loi, cb = [], []
	so = re.sub(r"\s", "", str(so or ""))
	if len(so) != 12 or not so.isdigit():
		return loi, cb
	if so[:3] not in MA_TINH:
		cb.append("Ba số đầu của số căn cước (%s) không phải mã tỉnh nơi khai sinh. Xem lại số trên thẻ." % so[:3])
	ma = int(so[3])
	the_ky = 1900 + (ma // 2) * 100
	nu = ma % 2 == 1
	ns = _ngay(ngay_sinh)
	if ns:
		nam = the_ky + int(so[4:6])
		if nam != ns.year:
			loi.append("Số căn cước cho năm sinh %d, khác ngày sinh đã điền (%d). Sửa số căn cước hoặc ngày sinh cho khớp thẻ." % (nam, ns.year))
	if gioi_tinh in ("Nam", "Nữ") and nu != (gioi_tinh == "Nữ"):
		loi.append("Số căn cước là của người %s, khác giới tính đã điền (%s). Xem lại số căn cước hoặc giới tính." % (
			"nữ" if nu else "nam", gioi_tinh.lower()))
	return loi, cb


def kiem_ngay_cap(ngay_cap, ngay_sinh):
	"""THUẦN: (lỗi, cảnh báo) của ngày cấp so với ngày sinh. Căn cước cấp từ 14 tuổi (cấp
	sớm hơn chỉ khi cha mẹ làm cho con, hiếm ở người đi làm) nên trước 14 tuổi chỉ cảnh báo."""
	nc, ns = _ngay(ngay_cap), _ngay(ngay_sinh)
	if not nc or not ns:
		return [], []
	if nc <= ns:
		return ["Ngày cấp căn cước trước ngày sinh. Xem lại ngày cấp trên thẻ."], []
	try:
		du14 = ns.replace(year=ns.year + 14)
	except ValueError:  # sinh 29/02
		du14 = date(ns.year + 14, 3, 1)
	if nc < du14:
		return [], ["Ngày cấp căn cước trước khi đủ 14 tuổi. Xem lại ngày cấp trên thẻ."]
	return [], []


def kiem_chu_tai_khoan(chu, ho_ten):
	"""THUẦN: cảnh báo khi tên chủ tài khoản nhận lương khác họ tên người lao động."""
	if not chu or not ho_ten:
		return []
	if ten_chuan(chu) != ten_chuan(ho_ten):
		return ["Tên chủ tài khoản ngân hàng (%s) khác họ tên (%s). Lương chỉ chuyển vào tài khoản đứng tên chính mình." % (
			ten_chuan(chu), ten_chuan(ho_ten))]
	return []


def do_anh(anh):
	"""Đo ảnh (đối tượng PIL) cho kiem_anh: cạnh ngắn ảnh gốc, độ sáng, độ nét. Không THUẦN
	theo nghĩa không cần PIL, nhưng không chạm Frappe."""
	from PIL import ImageFilter, ImageStat
	ngan = min(anh.width, anh.height)
	x = anh.convert("L")
	lon = max(x.width, x.height)
	if lon > 800:
		t = 800.0 / lon
		x = x.resize((max(1, int(x.width * t)), max(1, int(x.height * t))))
	sang = ImageStat.Stat(x).mean[0]
	bien = x.filter(ImageFilter.FIND_EDGES)
	# Bỏ viền 2 điểm: bộ lọc biên coi mép ảnh là biên, ảnh phẳng cũng ra số lớn.
	if bien.width > 8 and bien.height > 8:
		bien = bien.crop((2, 2, bien.width - 2, bien.height - 2))
	net = ImageStat.Stat(bien).stddev[0]
	return {"ngan": int(ngan), "sang": round(float(sang), 1), "net": round(float(net), 1)}


def kiem_anh(khe, do):
	"""THUẦN: cảnh báo chất lượng ảnh căn cước từ số đo lúc tải (do_anh)."""
	if not isinstance(do, dict) or khe not in KHE_CCCD:
		return []
	ten = TEN_KHE[khe]
	cb = []
	if int(do.get("ngan") or 0) and int(do["ngan"]) < ANH_CANH_NGAN_TOI_THIEU:
		cb.append("%s nhỏ quá (%d điểm ảnh), chữ có thể không đọc được. Chụp gần hơn cho thẻ chiếm gần hết khung." % (ten, int(do["ngan"])))
	sang = do.get("sang")
	if sang is not None and float(sang) < ANH_SANG_TOI_THIEU:
		cb.append("%s tối quá. Chụp lại chỗ đủ sáng." % ten)
	elif sang is not None and float(sang) > ANH_SANG_TOI_DA:
		cb.append("%s cháy sáng, chữ có thể mất. Chụp lại tránh đèn chiếu thẳng." % ten)
	net = do.get("net")
	if net is not None and float(net) < ANH_NET_TOI_THIEU:
		cb.append("%s có vẻ bị mờ. Giữ máy yên, chạm vào thẻ cho máy lấy nét rồi chụp lại." % ten)
	return cb


def tong_hop(hs, ho_ten, trung=None, trung_cu=None):
	"""THUẦN: kết quả máy kiểm cho màn hồ sơ, màn duyệt và nút Gửi duyệt.

	hs: dict hồ sơ (ngay_sinh, gioi_tinh, so_cccd, ngay_cap, chu_tai_khoan, tep{khe: {kiem}}).
	trung: số hồ sơ khác cùng số căn cước còn hiệu lực (máy chủ đếm, xem chia_trung).
	trung_cu: mã hồ sơ cũ cùng số của người đã nghỉ việc (nhận lại người cũ): chỉ lưu ý để người
	duyệt đối chiếu, không chặn gửi (nghiệm thu #737).
	Trả {"tt": "dat"|"can_sua"|"luu_y"|"chua_du", "loi": [...], "canh_bao": [...], "muc": [...]}.
	"muc" là cùng các câu đó kèm phần hồ sơ liên quan ({"phan": [...], "loi": 0|1, "chu"}), để màn
	từng phần báo ngay lúc lưu (Codex #737).
	Kết quả tính lại mỗi lần đọc từ ô đang lưu, nên sửa ô hay tải lại ảnh là kết quả đổi
	theo, không có kết quả cũ đè kết quả mới."""
	hs = hs or {}
	muc = []

	def them(phan, ds, la_loi):
		for x in ds:
			muc.append({"phan": list(phan), "loi": 1 if la_loi else 0, "chu": x})

	l1, c1 = kiem_so_cccd(hs.get("so_cccd"), hs.get("ngay_sinh"), hs.get("gioi_tinh"))
	them(("cccd", "co_ban"), l1, True)
	them(("cccd", "co_ban"), c1, False)
	if trung:
		them(("cccd",), ["Số căn cước này đã có ở %d hồ sơ khác. Xem lại số; đúng là của mình thì báo Kế toán." % int(trung)], True)
	if trung_cu:
		them(("cccd",), ["Số căn cước trùng hồ sơ cũ của người đã nghỉ việc (%s). Người duyệt mở hồ sơ cũ đối chiếu đúng là người được nhận lại." % ", ".join(list(trung_cu)[:3])], False)
		muc[-1]["noi_bo"] = 1
	l2, c2 = kiem_ngay_cap(hs.get("ngay_cap"), hs.get("ngay_sinh"))
	them(("cccd", "co_ban"), l2, True)
	them(("cccd", "co_ban"), c2, False)
	them(("ngan_hang",), kiem_chu_tai_khoan(hs.get("chu_tai_khoan"), ho_ten), False)
	tep = hs.get("tep") or {}
	for khe in KHE_CCCD:
		m = tep.get(khe)
		if isinstance(m, dict):
			them(("cccd",), kiem_anh(khe, m.get("kiem")), False)
	loi = [m["chu"] for m in muc if m["loi"]]
	cb = [m["chu"] for m in muc if not m["loi"]]
	co_gi = bool(hs.get("so_cccd") or hs.get("ngay_sinh") or any(isinstance(tep.get(k), dict) for k in KHE_CCCD))
	if loi:
		tt = "can_sua"
	elif cb:
		tt = "luu_y"
	elif co_gi:
		tt = "dat"
	else:
		tt = "chua_du"
	return {"tt": tt, "loi": loi, "canh_bao": cb, "muc": muc}


def chia_trung(ds):
	"""THUẦN: chia các hồ sơ khác cùng số căn cước thành (số còn hiệu lực, mã hồ sơ cũ đã nghỉ).

	ds: [{"name", "nv_trang_thai"}] với nv_trang_thai là Status của hồ sơ Nhân viên gắn với hồ sơ
	đó (rỗng nếu chưa có). Chỉ hồ sơ đã có Nhân viên ở trạng thái Left (đã nghỉ việc) mới là "cũ";
	hồ sơ đang chờ, đang làm, tạm ngưng vẫn là trùng thật và chặn gửi (nghiệm thu #737)."""
	con, cu = 0, []
	for d in ds or ():
		if (d.get("nv_trang_thai") or "") == "Left":
			cu.append(d.get("name") or "")
		else:
			con += 1
	return con, sorted(x for x in cu if x)


CAU_NGUOI_NOP_DOI_CHIEU = "Cần đối chiếu thông tin. Người duyệt sẽ kiểm tra."


def ban_cho_nguoi_nop(kq):
	"""THUẦN: kết quả máy kiểm cho người nộp và người chỉ xem (nghiệm thu #737). Câu nội bộ (mã,
	trạng thái hồ sơ người khác) thay bằng câu chung, không trả mã hay trạng thái hồ sơ khác về máy
	người nộp; lỗi chặn và trạng thái chung giữ nguyên. Người duyệt nhận bản đủ."""
	kq = dict(kq or {})
	muc = []
	for m in kq.get("muc") or []:
		if m.get("noi_bo"):
			m = {"phan": list(m.get("phan") or []), "loi": m.get("loi") or 0, "chu": CAU_NGUOI_NOP_DOI_CHIEU}
		muc.append(m)
	kq["muc"] = muc
	kq["loi"] = [m["chu"] for m in muc if m["loi"]]
	kq["canh_bao"] = [m["chu"] for m in muc if not m["loi"]]
	return kq


def chan_gui(kq):
	"""THUẦN: câu chặn Gửi duyệt khi máy kiểm còn lỗi; rỗng là được gửi."""
	loi = (kq or {}).get("loi") or []
	if not loi:
		return ""
	return "Máy kiểm thấy hồ sơ cần sửa trước khi gửi: %s" % " ".join(loi[:3])
