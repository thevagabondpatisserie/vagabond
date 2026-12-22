# -*- coding: utf-8 -*-
"""Tin Zalo loại "Việc cần làm" gắn với việc thật trong app, và màn Việc được nhắc (v802).

Anh Việt 13/12/2026 (trả lời câu hỏi bài trợ lý 13:02, mục 2 "Nhắc việc đã giao"): quy hoạch lại
tin Zalo nội bộ, thêm loại "Việc cần làm" mà nhân viên đọc một lần là biết ai phụ trách, phải làm
gì, ở đâu, khi nào cần xong, và có một đường dẫn mở đúng chỗ làm. Câu ngắn, bình tĩnh, động từ cụ
thể. Ví dụ anh đưa (dữ liệu giả):

    VIỆC CẦN LÀM | Kho D1. Trước 15:00 hôm nay, đếm hàng trên phiếu nhập PN-MẪU và ghi số thực
    nhận. Mở phiếu để đếm hàng: [link app]

Luật của tệp này:
- Chỉ ghi hạn khi có căn cứ (hạn của việc giao). Không có căn cứ thì không bịa hạn.
- Một việc mở đúng phiếu, đúng bước. Nhiều việc mở danh sách ĐÚNG TẬP đã báo
  (/viec-duoc-nhac?loai=..&ds=..), lọc theo quyền của người đang mở ở MÁY CHỦ, theo trạng thái
  hiện tại. Mở link chỉ để xem: không tạo phiếu, không duyệt, không tự đánh dấu xong.
- Mã trong đường dẫn chỉ là mã chứng từ nội bộ (VC-26-12-00001, PDC-2026-00602), không tên
  khách, không số tiền, không số điện thoại. Người cầm link chuyển tiếp mà không có quyền thì máy
  chủ không trả gì ngoài con số "N việc bạn không xem được".
- Chống trùng theo việc, bước, đối tượng nhận và mốc nhắc: khoá sự kiện ghép loại, bước, mốc và
  tập mã; kenh_zalo.khoa_tin ghép thêm mã chat của nhóm nhận.
- Ô nguon của "Vagabond Tin Kenh" là Data 140 ký tự: một tin chứa tối đa TOI_DA_TAP mã, ghép
  không quá NGUON_TOI_DA ký tự (ghep_nguon ném lỗi nếu vượt, không cắt ngầm).

Phần THUẦN ở trên (không chạm Frappe), phần chạm hệ ở dưới.
"""

import hashlib
import re

import frappe

DUONG = "/viec-duoc-nhac"
# Loại tập -> tên hiện trên màn. Thêm loại mới: thêm ở đây, thêm nhánh trong tap().
LOAI = {
	"cv": "Việc của ca",
	"dc": "Hàng chuyển tới chưa xác nhận",
	"hs": "Nhân viên quá hạn bổ sung hồ sơ",
}
TOI_DA_TAP = 8
NGUON_TOI_DA = 140
RE_MA = re.compile(r"^[A-Za-z0-9][A-Za-z0-9-]{2,39}$")
TOI_DA_KY_TU = 2000


# ------------------------------------------------------------------ thuần

def chu_han(han, bay_gio):
	"""THUẦN: "Trước 15:00 hôm nay" / "Trước 07:00 ngày mai" / "Trước 15:00 20/12"; không hạn thì rỗng."""
	if not han or not bay_gio:
		return ""
	gio = "%02d:%02d" % (han.hour, han.minute)
	cach = (han.date() - bay_gio.date()).days
	if cach == 0:
		return "Trước %s hôm nay" % gio
	if cach == 1:
		return "Trước %s ngày mai" % gio
	return "Trước %s %02d/%02d" % (gio, han.day, han.month)


def _thuong_dau(s):
	s = str(s or "").strip()
	return s[:1].lower() + s[1:] if s else s


def soan(noi, cau, mo_chu, link, han_chu="", giu_hoa=False):
	"""THUẦN: một tin Việc cần làm theo mẫu anh Việt duyệt.

	noi: ở đâu (kho, điểm làm, ca); cau: việc cần làm, bắt đầu bằng động từ; mo_chu: chữ trước
	đường dẫn ("Mở phiếu để đếm hàng"); han_chu: từ chu_han, rỗng khi không có căn cứ.
	giu_hoa: câu mở đầu bằng tên người thì giữ chữ hoa sau dấu phẩy của hạn."""
	noi = str(noi or "").strip().rstrip(".")
	than = str(cau or "").strip().rstrip(".")
	if han_chu:
		than = "%s, %s" % (han_chu, than if giu_hoa else _thuong_dau(than))
	dau = "VIỆC CẦN LÀM | %s. %s." % (noi, than) if noi else "VIỆC CẦN LÀM | %s." % than
	duoi = "\n%s: %s" % (str(mo_chu or "Mở trên app").strip(), link) if link else ""
	if len(dau) + len(duoi) > TOI_DA_KY_TU:
		dau = dau[:TOI_DA_KY_TU - len(duoi) - 1].rstrip() + "…"
	return dau + duoi


def ke_ten(ds, toi_da=5, don_vi="việc"):
	"""THUẦN: "A, B, C và 2 việc nữa"."""
	ds = [str(x).strip() for x in (ds or []) if str(x or "").strip()]
	if len(ds) <= toi_da:
		return ", ".join(ds)
	return ", ".join(ds[:toi_da]) + " và %d %s nữa" % (len(ds) - toi_da, don_vi)


def kiem_ma(ds):
	"""THUẦN: danh sách mã hợp lệ, giữ thứ tự, bỏ trùng; mã lạ (chữ ngoài A-Z, 0-9, gạch) thì bỏ."""
	if isinstance(ds, str):
		ds = ds.split(",")
	ra = []
	for x in ds or []:
		x = str(x or "").strip()
		if RE_MA.match(x) and x not in ra:
			ra.append(x)
	return ra


def ghep_nguon(ds):
	"""THUẦN: ô nguon của tin (mã cách nhau dấu phẩy). Vượt 140 ký tự thì ném lỗi, không cắt ngầm."""
	s = ",".join(kiem_ma(ds))
	if len(s) > NGUON_TOI_DA:
		raise ValueError("Tập nhắc dài %d ký tự, quá %d: chia nhỏ bằng chia_lo trước khi gửi." % (len(s), NGUON_TOI_DA))
	return s


def tach_nguon(s):
	return kiem_ma(str(s or "").split(","))


def chia_lo(ds, toi_da=TOI_DA_TAP, ma=None):
	"""THUẦN: chia danh sách thành các lô tối đa toi_da phần tử, giữ thứ tự. Thêm giới hạn ô nguon:
	chuỗi mã của một lô (ma(x) lấy mã; mặc định x.name hay x) không vượt NGUON_TOI_DA ký tự, để mã
	dài (vd MAT-STE-2026-00001) không làm ghep_nguon nổ."""
	def _ma(x):
		if ma:
			return str(ma(x))
		return str(x.get("name") if isinstance(x, dict) else getattr(x, "name", x))
	ra, lo, dai = [], [], 0
	for x in list(ds or []):
		n = len(_ma(x))
		if lo and (len(lo) >= toi_da or dai + 1 + n > NGUON_TOI_DA):
			ra.append(lo); lo, dai = [], 0
		dai = n if not lo else dai + 1 + n
		lo.append(x)
	if lo:
		ra.append(lo)
	return ra


def duong_tap(loai, ds):
	"""THUẦN: đường app của màn Việc được nhắc cho một tập."""
	if loai not in LOAI:
		raise ValueError("Loại tập lạ: %s" % loai)
	return "%s?loai=%s&ds=%s" % (DUONG, loai, ",".join(kiem_ma(ds)))


def kiem_tap(loai, ds):
	"""THUẦN: (loai, [mã]) từ tham số đường dẫn; lỗi thì trả câu lỗi thay cho tập."""
	loai = str(loai or "").strip()
	if loai not in LOAI:
		return "Đường dẫn này không còn đúng loại việc. Mở app từ trang chủ.", None
	ma = kiem_ma(ds)
	if not ma:
		return "Đường dẫn này không có mã việc nào.", None
	if len(ma) > 30:
		ma = ma[:30]
	return "", ma


def khoa(loai, buoc, ds, moc=""):
	"""THUẦN: khoá sự kiện chống trùng theo loại, bước, mốc nhắc và tập mã (không phụ thuộc thứ tự).
	kenh_zalo.khoa_tin ghép thêm mã chat nhóm nhận, nên mỗi nhóm nhận đúng một tin cho mỗi khoá."""
	tap = ",".join(sorted(kiem_ma(ds)))
	return "nhac:%s:%s:%s:%s" % (loai, buoc, str(moc or "")[:16], hashlib.sha1(tap.encode("utf-8")).hexdigest()[:16])


def da_nhac(nguon_ds):
	"""THUẦN: tập mã đã có trong các tin nhắc trước (đọc từ ô nguon)."""
	ra = set()
	for s in nguon_ds or []:
		ra.update(tach_nguon(s))
	return ra


# ------------------------------------------------------------------ chạm hệ

def link(loai, ds):
	"""Đường app tuyệt đối trên tên miền app cho một tập."""
	from vagabond import lien_ket_app

	return lien_ket_app.link(duong_tap(loai, ds))


@frappe.whitelist()
def tap(loai=None, ds=None):
	"""Màn Việc được nhắc: các việc trong tập, theo quyền người đang mở và trạng thái HIỆN TẠI.
	Chỉ đọc. Mã người này không có quyền xem thì chỉ đếm (an), không trả tên hay trạng thái."""
	loi, ma = kiem_tap(loai, ds)
	if loi:
		frappe.throw(loi)
	if loai == "cv":
		from vagabond import cong_viec

		kq = cong_viec.tap_nhac(ma)
	elif loai == "hs":
		from vagabond import ho_so_qua_han

		kq = ho_so_qua_han.tap(ma)
	else:
		from vagabond import tin_kho

		kq = tin_kho.tap_chua_nhan(ma)
	kq.update({"loai": loai, "ten": LOAI[loai], "tong": len(ma)})
	return kq

