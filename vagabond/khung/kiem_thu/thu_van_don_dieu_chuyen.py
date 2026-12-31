"""Ca kiểm cho vận đơn điều chuyển kho nội bộ, làm ngày 04/09/2026.

Anh Việt: *"Phần PĐC và YCĐC khi tạo bên màn Vận Đơn bị thiếu các trường thông
tin, điều chuyển từ kho nào đến kho nào, hàng hoá là gì, nối file phiếu điều
chuyển sang vận đơn để in ấn ra"*.

Trước bản này không hề có đường nối nào giữa phiếu điều chuyển và vận đơn.
Người ta mở màn Vận đơn, bấm dấu cộng, GÕ TAY số phiếu vào ô "Số đơn" và gõ
tên kho vào ô "Khách". Đo trên dữ liệu thật ngày 04/09: 146 vận đơn điều
chuyển, tất cả đều "Chờ giao", không tờ nào có shipper; hai tờ trỏ vào phiếu
đã bị huỷ; ô Khách và ô Địa chỉ cùng mang tên kho NHẬN nên kho XUẤT không nằm
ở đâu cả; bảng hàng rỗng nên tờ in ra trống phần hàng.

Anh Việt chốt 04/09/2026: chỉ phiếu điều chuyển mới sinh vận đơn, yêu cầu điều
chuyển thì không; 146 tờ cũ bỏ qua, chỉ làm cho tương lai.

v1102, anh Việt chốt 27/12/2026: phiếu điều chuyển không qua Sales, không sinh vận đơn nữa. Các ca
lập vận đơn từ phiếu đã gỡ cùng phần mã đó; ca còn lại giữ phần xem, in, đóng tờ cũ.

Mọi ca chạy trên phép THUẦN và trên văn bản tệp: không cần Frappe thật, không
cần site, không cần mạng, không cần thư viện requests.
"""

import io
import json
import os

from vagabond.khung.kiem_thu.nen import ca, dung, la

GOI = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
BEP = os.path.join(GOI, "public", "js", "bep")


def _doc(ten):
	with io.open(os.path.join(GOI, ten), encoding="utf-8") as f:
		return f.read()


def _js(ten):
	with io.open(os.path.join(BEP, ten), encoding="utf-8") as f:
		return f.read()


# ------------------------------------------------------ Địa chỉ thật của kho


@ca("dieu chuyen: ten kho ngan bo duoi cong ty, hai ben JS va may chu giong nhau")
def _ten_kho_ngan():
	from vagabond import van_don as vd

	la("bo duoi TV", vd._ten_kho_ngan("Kho tổng 307 - TV"), "Kho tổng 307")
	la("bo duoi TVD", vd._ten_kho_ngan("Stores - TVD"), "Stores")
	la("khong co duoi thi giu nguyen", vd._ten_kho_ngan("Kho Lab"), "Kho Lab")
	la("rong van an toan", vd._ten_kho_ngan(None), "")
	js = _js("12-van-don.js")
	dung("ben JS co ham cung luat", "function vdKhoNgan(t)" in js)
	dung("JS dung dung hai duoi TVD va TV", "(TVD|TV)$" in js)


# ------------------------------------------------------ Đoán điều kiện bảo quản


@ca("dieu chuyen: tran thoi gian ngoai lanh khai du ca ba kieu")
def _tran_thoi_gian():
	from vagabond import van_don as vd

	for k in vd.DC_BAO_QUAN:
		dung("co tran cho %s" % k, k in vd.DC_PHUT_NGOAI_LANH)
	dung("hang thuong khong co tran", vd.DC_PHUT_NGOAI_LANH["Thường"] == 0)
	dung("hang dong khat khe hon hang mat",
		vd.DC_PHUT_NGOAI_LANH["Đông"] < vd.DC_PHUT_NGOAI_LANH["Mát"])


# ------------------------------------------------------ Chặn giao nhầm


@ca("dieu chuyen: chan gan shipper khi phieu goc da huy")
def _chan_gan_shipper():
	s = _doc("van_don.py")
	i = s.index("def gan_shipper(")
	than = s[i:i + 2600]
	dung("co doc lai phieu goc", 'frappe.db.get_value("Stock Entry", doc.chung_tu_goc, "docstatus")' in than)
	dung("bat ca truong hop phieu bien mat", "ds_goc is None" in than)
	dung("nem loi ro rang", "đã bị huỷ nên không phân công giao được" in than)
	dung("ghi lai trang thai vao van don", 'set_value("Van Don", doc.name, "tt_chung_tu"' in than)


@ca("dieu chuyen: huy phieu kho thi van don tu dong")
def _huy_phieu_thi_dong_van_don():
	s = _doc("van_don.py")
	dung("co ham dong", "def dong_van_don_khi_huy_phieu(" in s)
	i = s.index("def dong_van_don_khi_huy_phieu(")
	than = s[i:]
	dung("chi dong to con song", '"trang_thai": ["in", ["Chờ giao", "Đang giao"]]' in than)
	dung("ghi ly do de sau con truy", "đã bị huỷ nên vận đơn tự đóng" in than)
	dung("khong bao gio nem loi ra ngoai", "except Exception" in than)
	h = _doc("hooks.py")
	dung("hook dat dung doctype Stock Entry", '"vagabond.van_don.dong_van_don_khi_huy_phieu"' in h)
	dung("hook dat o on_cancel", '"on_cancel": "vagabond.van_don.dong_van_don_khi_huy_phieu"' in h)


# ------------------------------------------------------ Màn hình và tờ in


@ca("man van don: dong danh sach bay CA HAI dau, khong chi noi giao")
def _dong_danh_sach_du_hai_dau():
	js = _js("12-van-don.js")
	dung("co nhanh rieng cho don dieu chuyen", "r.la_dieu_chuyen" in js)
	dung("bay noi lay", "📤 Lấy: " in js)
	dung("bay noi giao", "📥 Giao: " in js)
	dung("huy hieu canh bao phieu goc da huy", "⛔ Phiếu gốc đã huỷ" in js)


def _to_noi_bo(**them):
	"""Từ v1322 tờ in do máy chủ dựng: kiểm trên chính tờ giấy, không dò chữ trong tệp JS."""
	from vagabond.giay_ban_hang import phieu_giao

	d = {"name": "VD-GIA", "la_dieu_chuyen": 1, "chung_tu_goc": "DC-GIA", "ten_kho_xuat": "Kho Xuất Giả", "dia_chi_lay": "1 Đường Lấy", "ten_kho_nhan": "Kho Nhận Giả",
		"dia_chi": "2 Đường Giao", "ma_vach": "<svg id='mv'></svg>", "tien_thu_ho": 777000, "mon": [{"item_name": "Bơ Giả", "qty": 2.5, "ghi_chu": "Kg", "amount": 888000}]}
	return phieu_giao(dict(d, **them), lambda x: str(x or ""))


@ca("to in: gop phieu dieu chuyen vao chinh to van don")
def _to_in_gop_phieu():
	h = _to_noi_bo()
	for x in ("nội bộ", "Phiếu điều chuyển", "DC-GIA", "nơi lấy hàng", "Kho Xuất Giả", "1 Đường Lấy", "nơi giao hàng", "Kho Nhận Giả", "2 Đường Giao", "id='mv'"):
		dung("tờ in có " + x, x in h)
	dung("bo khoi COD khoi to dieu chuyen", "Tiền thu hộ" not in h and "777" not in h)
	la("hai dong ky deu co gio", h.count("Giờ ......."), 2)


@ca("to in: don dieu chuyen KHONG in gia tien")
def _to_in_khong_in_gia():
	# Hang di trong noi bo. In tien ra chi lam nguoi cam to giay tuong day la
	# don ban, va lo mat gia von noi bo ra ngoai neu to giay di lac.
	h = _to_noi_bo()
	dung("cot cuoi la don vi, khong phai tien", "Đơn vị, nhận đủ" in h and "Thành tiền" not in h and "888" not in h)
	dung("don cho khach thi co tien", "888.000" in _to_noi_bo(la_dieu_chuyen=0))


@ca("may chu: keo du cac o dieu chuyen ra danh sach va to in")
def _keo_du_o():
	s = _doc("van_don.py")
	i = s.index("TRUONG_DS = [")
	khoi = s[i:i + 1400]
	for o in ("la_dieu_chuyen", "chung_tu_goc", "tt_chung_tu", "kho_xuat",
			"kho_nhan", "dia_chi_lay", "so_kien", "bao_quan", "phut_ngoai_lanh"):
		dung("TRUONG_DS co o %s" % o, '"%s"' % o in khoi)


@ca("doctype: da khai du cac o moi cua van don dieu chuyen")
def _doctype_du_o():
	p = os.path.join(GOI, "vagabond", "doctype", "van_don", "van_don.json")
	with io.open(p, encoding="utf-8") as f:
		d = json.load(f)
	ten = {x["fieldname"]: x for x in d["fields"]}
	for o in ("la_dieu_chuyen", "chung_tu_goc", "tt_chung_tu", "kho_xuat",
			"kho_nhan", "dia_chi_lay", "nguoi_giao", "sdt_giao", "so_kien",
			"bao_quan", "phut_ngoai_lanh"):
		dung("doctype co o %s" % o, o in ten)
		dung("o %s nam trong field_order" % o, o in d["field_order"])
	la("chung tu goc tro vao Stock Entry", ten["chung_tu_goc"]["options"], "Stock Entry")
	la("kho xuat tro vao Warehouse", ten["kho_xuat"]["options"], "Warehouse")
	la("kho nhan tro vao Warehouse", ten["kho_nhan"]["options"], "Warehouse")
	la("bao quan du ba lua chon", ten["bao_quan"]["options"], "Thường\nMát\nĐông")
	la("so o bang so dong field_order", len(d["fields"]), len(d["field_order"]))


@ca("cua ngo: con ham sua to dieu chuyen cu, khong con cua lap to moi (v1102)")
def _cua_ngo_du_ten():
	s = _doc(os.path.join("khung", "kiem_thu", "thu_cua_ngo.py"))
	dung("con luu_dieu_chuyen", '"luu_dieu_chuyen"' in s)
	from vagabond import van_don as vd
	for t in ("tao_van_don_dieu_chuyen", "phieu_dieu_chuyen_lap_duoc"):
		dung("cua ngo het %s" % t, '"%s"' % t not in s and not hasattr(vd, t))


@ca("sua tay: nguoi lap luon doi duoc thu may doan sai")
def _sua_tay_duoc():
	s = _doc("van_don.py")
	i = s.index("def luu_dieu_chuyen(")
	than = s[i:]
	dung("chan doi to da giao hoac da huy", 'doc.trang_thai in ("Đã giao", "Huỷ")' in than)
	dung("chan gia tri bao quan la", "phải là một trong" in than)
	dung("go tay so phut thi giu so nguoi go", "if phut_ngoai_lanh is None:" in than)
	dung("so kien khong am", "max(0, cint(so_kien))" in than)
	js = _js("12-van-don.js")
	dung("man hinh co nut sua", "data-va=\"suadc\"" in js)
	dung("co ham sua", "async function vdSuaDieuChuyen(d)" in js)


@ca("sua tay: khong dung o xo danh sach, va tran thoi gian hai ben trung nhau")
def _chip_va_tran_trung_nhau():
	from vagabond import van_don as vd

	js = _js("12-van-don.js")
	dung("dung hang chip chu khong phai o xo", "data-dcbq=" in js)
	dung("khong khai o xo trong man sua", "'<select class=\"hin\" id=\"dcBq\"" not in js)
	# Man hinh hua mot dang ma to in ghi mot dang khac la loi kho thay nhat:
	# khong ai bao loi, chi co lo hang hong. Chot cung hai ben.
	import re as _re

	m = _re.search(r"var VD_PHUT_LANH = \{([^}]*)\}", js)
	dung("JS co khai tran thoi gian", bool(m))
	for k, v in vd.DC_PHUT_NGOAI_LANH.items():
		dung("JS khai dung tran cua %s" % k, "'%s': %d" % (k, v) in m.group(1))
