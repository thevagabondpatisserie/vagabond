"""Trang từng bánh /mon/<mã hàng> (v672): trang đích của bánh đưa lên Google
Merchant Center. Máy chủ dựng sẵn tên, ảnh, giá, tình trạng và dữ liệu có cấu
trúc Product để Google đọc được mà không cần chạy JavaScript.

Chỉ bánh đang có trong tệp /google-merchant.xml mới có trang (cùng một nguồn
google_merchant.mon_dua_google); mã khác trả 404, không lộ hàng nội bộ.
"""
import frappe

from vagabond import don_web, google_merchant as gm, in_san_web, noi_dung_web, trang_khach


def _nhan():
	"""Sổ nhãn đã xuất bản; đọc hỏng thì mặc định, trang vẫn dựng (v725)."""
	try:
		return noi_dung_web.nhan_cong_khai()
	except Exception:
		frappe.log_error(title="Trang /mon: không đọc được sổ nhãn", message=frappe.get_traceback())
		return {}

no_cache = 1


def get_context(context):
	frappe.local.no_cache = 1
	context.no_cache = 1
	ma = frappe.form_dict.get("ma")
	# v708: bánh mở được bằng link Marketing đặt ở Biên tập web; link theo mã của
	# bánh đã có link riêng thì chuyển hẳn (301) sang link riêng, không mất khách bấm link cũ.
	ds = gm.mon_dua_google()
	m, chuyen = gm.tim_trang(ds, ma)
	if not m:
		raise frappe.PageDoesNotExistError
	if chuyen:
		frappe.local.flags.redirect_location = gm.duong_cua(m, goc="")
		raise frappe.Redirect
	e = trang_khach._e
	nhan = _nhan()
	# Tên trong ngoặc kép là một cụm, xuống dòng thì xuống cả cụm.
	context.ten = e(gm.giu_cum(m["ten"]))
	context.mo_ta = e(m["mo_ta"])
	# v708: title sửa "Buche" thành "Bûche"; mô tả cho Google lấy ô riêng nếu đã điền.
	context.tieu_de = e(gm.tieu_de_trang(m))
	context.mo_ta_ngan = e(gm.mo_ta_trang(m))
	context.anh = e(m["anh"])
	context.gia = e(gm.chu_gia(m["gia"]))
	context.tinh_trang = e(gm.chu_tinh_trang(m, nhan))
	context.con = m["con"]
	context.nhom = e(gm.chu(nhan, gm.KHOA_CHIP[m["nguon"]])) if m.get("nguon") in gm.KHOA_CHIP else ""
	context.duong = e(gm.duong_cua(m))
	context.json_ld = gm.json_ld(m)
	# 06/12/2026: đường dẫn mục và các bánh cùng nhóm, để trang bánh có liên kết nội bộ.
	context.json_ld_duong = gm.json_ld_duong_dan(m, nhan=nhan)
	ten_nhom, duong_nhom = gm.nhom_cua(m, nhan)
	context.ten_nhom = e(ten_nhom)
	context.ten_nhom_cha = e(ten_nhom) if duong_nhom != "/" else ""
	context.duong_nhom_cha = e(duong_nhom)
	context.chu_trang_chu = e(gm.chu(nhan, "mon725_trang_chu"))
	context.chu_duong_dan = e(gm.chu(nhan, "mon725_duong_dan"))
	context.chu_nut_dat = e(gm.chu(nhan, "mon725_nut_dat"))
	# v784: nút mở thẳng đúng bánh trên trang đặt bánh (trước: luôn về trang chủ /banh).
	# Codex #726 vòng 3: đường sạch (luật v692, link khách không còn /banh#); /mon chỉ phát ở tên miền khách.
	context.duong_dat = e(gm.duong_sach(gm.duong_dat(m)))
	context.cung_nhom = [{"ten": e(x["ten"]), "duong": e(x["duong"]), "anh": e(x["anh"]), "gia": e(x["gia"])} for x in gm.cung_nhom(ds, m)]
	# v784 (anh Việt 11/12/2026): trang vẽ lại theo giao diện trang đặt bánh: đầu trang có nút
	# Đặt bàn, Khách sỉ, Thành viên (cùng nhãn trang đặt bánh), chip chọn cỡ, thẻ bánh cùng nhóm có giá.
	context.cac_co = [{"gia": e(x["gia"]), "nhan": e(x["nhan"]), "duong": e(x["duong"]), "on": x["on"]} for x in gm.cac_co(ds, m)]
	context.chu_chon_co = e(gm.chu(nhan, "mon784_chon_co"))
	context.chu_dich_vu = e(gm.chu(nhan, "dat_banh_2c5093996"))
	context.chu_dat_ban = e(gm.chu(nhan, "nut_dat_ban"))
	context.chu_khach_si = e(gm.chu(nhan, "nut_khach_si"))
	context.chu_thanh_vien = e(gm.chu(nhan, "nut_thanh_vien"))
	# 01/01/2027 (anh Việt): trang Google dẫn khách tới có đủ ảnh, thẻ vị, ngày nhận và mức miễn phí giao như
	# trang đặt bánh, cùng hàm vẽ với bản in sẵn của trang đó.
	for o, v in in_san_web.khoi_trang_mon(m, nhan).items():
		setattr(context, o, v)
	context.chan_trang = trang_khach.chan_trang_html(
		don_web.PHAP_NHAN, don_web.lien_he(), noi_dung_web.chinh_sach_dang_hien())
	return context
