# -*- coding: utf-8 -*-
"""Đơn chưa ghi sổ: chia người nhận và soạn tin tối 23:55 (v1183, anh Việt chọn 29/12/2026).

Trước bản này bốn lượt tin (23:20, 23:45, 23:55, 07:30) do HAI hàm đếm hai kiểu: một hàm đếm một ngày cả
Sales lẫn quầy, một hàm đếm 14 ngày tới hôm qua chỉ đơn Sales. Nhân viên nhận bốn tin số khác nhau cho
cùng một việc. Nay mọi tin, màn Đơn còn treo và ô Trang chủ đọc chung `ban_hang._quet_don_treo`:
- 23:55 một tin cho Sales, Kế toán: phần hôm nay, phần ngày trước, theo lý do;
- đơn tặng nhắc riêng đúng người đang giữ việc, theo TRẠNG THÁI của đơn;
- 23:20, 23:45, 07:30 chỉ kêu khi MÁY kẹt (hddt_bu.soan_bao_dong).

Phép THUẦN, không chạm Frappe.
"""

from vagabond import ghi_so_dieu_kien as gsdk
from vagabond import hddt_bu

# Đơn đang ở tay ai. Mỗi đơn rơi đúng MỘT dòng.
TAY = {
	"dang_ghi": "Máy đang ghi",
	"may_ket": "Đủ điều kiện mà máy chưa ghi được",
	"nguoi": "Sales, Kế toán bổ sung",
	"tang_khai": "Đơn tặng chưa khai xong hoặc bị từ chối",
	"tang_ql": "Đơn tặng chờ quản lý duyệt",
	"tang_gd": "Đơn tặng chờ Giám đốc duyệt",
}
CUA_TIN_CHUNG = ("may_ket", "nguoi")
TANG = ("tang_khai", "tang_ql", "tang_gd")


def tay_cua(r, dang_ghi=()):
	"""Đơn này đang ở tay ai. r: dòng _quet_don_treo (có ly_do, và chang_tang với đơn tặng).
	dang_ghi: tên các đơn hàng đợi xác nhận đang chờ hoặc đang chạy ghi sổ."""
	if str(r.get("vgb_pt_thanh_toan") or "").strip() == gsdk.HANG_TANG and r.get("ly_do") != "san_sang":
		c = r.get("chang_tang")
		if c == "cho_quan_ly":
			return "tang_ql"
		return "tang_gd" if c == "cho_duyet" else "tang_khai"
	if r.get("ly_do") == "san_sang":
		return "dang_ghi" if r.get("name") in dang_ghi else "may_ket"
	return "nguoi"


def chia(rows, dang_ghi=()):
	"""{tay: [đơn]}. Tổng các dòng luôn bằng số đơn vào."""
	ra = {k: [] for k in TAY}
	for r in rows or []:
		ra[tay_cua(r, dang_ghi)].append(r)
	return ra


def _tong(ds):
	return sum(float(r.get("grand_total") or 0) for r in ds)


def ma_hien(r):
	m = str(r.get("custom_pancake_display_id") or "").strip()
	return "#" + m if m else str(r.get("name") or "")


def _dong_ly_do(ds, ten_ly_do):
	dem = {}
	for r in ds:
		dem.setdefault(r.get("ly_do"), []).append(r)
	return ["%d đơn: %s (%s đ)" % (len(x), ten_ly_do.get(ma, ma), hddt_bu._tien_vn(_tong(x)))
		for ma, x in sorted(dem.items(), key=lambda t: (-len(t[1]), str(t[0])))]


def soan_tin_toi(nhom, ten_ly_do, vi_sao=None, toi_da=8, cu=(0, 0), chua_lap=(), sot=()):
	"""Tin 23:55 cho Sales và Kế toán: (tiêu đề, dòng) hoặc None khi không còn việc của hai bộ phận này.

	Tiêu đề đếm MỌI đơn chưa ghi sổ, bằng đúng số trên màn mà link mở ra; đơn tặng và đơn máy đang ghi có dòng
	riêng nói rõ không phải việc của người đọc. vi_sao: {tên đơn: câu lỗi lần ghi sổ gần nhất} của đơn máy kẹt.
	cu: (số đơn, tiền) nháp đã quá 14 ngày, chỉ truyền vào thứ Hai.
	chua_lap: câu báo đơn đã giao mà máy chưa lập được hoá đơn, mỗi đơn một câu có mã và lý do.
	sot: các dòng của soat_tu_don.soan_tin, luôn đứng cuối tin; không còn việc nào khác thì tự thành một tin."""
	sot = list(sot or [])
	tin = _soan_tin_chinh(nhom, ten_ly_do, vi_sao, toi_da, cu, chua_lap)
	if not sot:
		return tin
	return (tin[0], tin[1] + sot) if tin else ("Còn đơn sót hoá đơn cần xem", [sot[0].replace("Ngoài danh sách trên còn", "Còn")] + sot[1:])


def _soan_tin_chinh(nhom, ten_ly_do, vi_sao, toi_da, cu, chua_lap):
	viec = [r for k in CUA_TIN_CHUNG for r in nhom[k]]
	dong_cu = ["Mở màn Đơn còn treo, chọn 90 ngày để xem. Máy không tự ghi các đơn này, Kế toán xem từng đơn."]
	hong = list(chua_lap or [])[:toi_da]
	if len(chua_lap or []) > toi_da:
		hong.append("... và %d đơn chưa lập được hoá đơn nữa" % (len(chua_lap) - toi_da))
	if not viec and hong:
		return "Còn %d đơn chưa lập được hoá đơn" % len(chua_lap), hong + (dong_cu if cu[0] else [])
	if not viec:
		return ("Còn %d đơn nháp đã quá 14 ngày, %s đ" % (cu[0], hddt_bu._tien_vn(cu[1])), dong_cu) if cu[0] else None
	tat_ca = [r for k in TAY for r in nhom[k]]
	dong = []
	for ten, hn in (("Hôm nay", 1), ("Ngày trước", 0)):
		ds = [r for r in viec if (1 if r.get("hom_nay") else 0) == hn]
		if ds:
			dong.append("%s, %d đơn:" % (ten, len(ds)))
			dong += _dong_ly_do(ds, ten_ly_do)
	for r in nhom["may_ket"][:toi_da]:
		cau = (vi_sao or {}).get(r.get("name"))
		dong.append("%s máy chưa ghi được%s" % (ma_hien(r), (": " + cau) if cau else ", mở đơn bấm Ghi sổ để xem vì sao"))
	if len(nhom["may_ket"]) > toi_da:
		dong.append("... và %d đơn máy kẹt nữa" % (len(nhom["may_ket"]) - toi_da))
	dong += hong
	tang = sum(len(nhom[k]) for k in TANG)
	if tang:
		dong.append("%d đơn tặng: máy đã nhắc riêng người đang giữ việc." % tang)
	if nhom["dang_ghi"]:
		dong.append("%d đơn máy đang ghi, không cần làm gì." % len(nhom["dang_ghi"]))
	if cu[0]:
		dong.append("Ngoài ra còn %d đơn nháp đã quá 14 ngày, %s đ. %s" % (cu[0], hddt_bu._tien_vn(cu[1]), dong_cu[0]))
	return "Còn %d đơn chưa ghi sổ, %s đ" % (len(tat_ca), hddt_bu._tien_vn(_tong(tat_ca))), dong


def gom_theo_nguoi(ds, o_nguoi):
	"""{người: [đơn]} theo ô người giữ. Không có người thì khoá rỗng, nơi gọi tự định người thay."""
	ra = {}
	for r in ds or []:
		ra.setdefault(str(r.get(o_nguoi) or "").strip(), []).append(r)
	return ra


def soan_tin_tang(tay, ds, ten_nguoi_lap=None, toi_da=8):
	"""Tin nhắc đơn tặng cho đúng người giữ việc. Không ghi số tiền: tin bộ phận Bán hàng cấm hiện tiền."""
	n = len(ds)
	tieu = {
		"tang_khai": ("Còn %d đơn tặng chưa khai xong" if ten_nguoi_lap else "Còn %d đơn tặng của bạn chưa khai xong") % n,
		"tang_ql": "Còn %d đơn tặng chờ bạn duyệt cho giao" % n,
		"tang_gd": "Còn %d đơn tặng chờ Giám đốc duyệt" % n,
	}[tay]
	dong = []
	for r in ds[:toi_da]:
		if tay == "tang_khai":
			if r.get("chang_tang") == "tu_choi":
				y = " ".join(str(r.get("vgb_tang_y_kien") or "").split())
				cau = "bị từ chối" + (": " + y[:120] if y else "")
			else:
				cau = "còn thiếu lý do tặng, ảnh chứng minh hoặc quản lý duyệt"
		else:
			cau = " ".join(str(r.get("vgb_tang_ly_do") or "chưa ghi lý do").split())[:120]
		ten = (ten_nguoi_lap or {}).get(r.get("name"))
		dong.append("%s: %s%s" % (ma_hien(r), cau, (". Người lập: " + ten) if ten else ""))
	if n > toi_da:
		dong.append("... và %d đơn nữa" % (n - toi_da))
	dong.append({
		"tang_khai": "Mở đơn, vào khối Hàng tặng, khai đủ rồi bấm Lưu và gửi duyệt. Khách có trả tiền thì đổi phương thức thanh toán.",
		"tang_ql": "Mở link, xem món và lý do rồi bấm Duyệt cho giao hoặc Từ chối.",
		"tang_gd": "Duyệt xong máy ghi sổ và xuất hoá đơn.",
	}[tay])
	return tieu, dong


def qua_mot_ngay(r, hom_nay):
	"""Đơn tặng chưa khai của ngày trước: thêm quản lý cửa hàng cùng nhận."""
	return str(r.get("vgb_ngay_ban") or r.get("posting_date") or "")[:10] < str(hom_nay)[:10]
