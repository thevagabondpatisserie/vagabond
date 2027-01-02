"""v1097 ca TÍCH HỢP: tám việc chống nhầm đơn ghi thật trên ERPNext.

Vận đơn GIẢ ở ngày xa, đăng nhập Sales và nhân viên giao hàng rồi gọi đúng cửa app gọi. Không đụng vận đơn thật,
không gọi hãng xe, mọi thứ lùi về điểm lưu.
"""

import json

import frappe
from frappe.utils import add_days, nowdate

from vagabond import chong_nham, so_don, van_don, xep_tuyen
from vagabond.khung.kiem_that.nen import ca, dung, khong_nem, la
from vagabond.khung.kiem_that.thu_shipper_don_minh_942 import _bi_chan, _don, _la_nguoi, _nguoi

NGAY_XA = 3720
MON = [{"ma_hang": "", "ten": "Bánh giả", "so_luong": 2}]


def _o(ten, *o):
	r = frappe.db.get_value("Van Don", ten, list(o), as_dict=True)
	return tuple(r[k] or "" for k in o)


def _thay(ten):
	return chong_nham.thay_cua(frappe.db.get_value("Van Don", ten, list(chong_nham.O_THAY), as_dict=True))


def _tep(ten, truong):
	# Nội dung phải khác nhau: File của Frappe trùng nội dung thì dùng chung một file_url.
	ma = frappe.generate_hash(length=8)
	return frappe.get_doc({"doctype": "File", "file_name": "kt1090-%s.txt" % ma, "content": "anh gia %s %s" % (ten, ma),
		"is_private": 1, "attached_to_doctype": "Van Don", "attached_to_name": ten, "attached_to_field": truong}).insert(ignore_permissions=True)


@ca("v1097 thật T1: người sau phân công khi người trước vừa đổi thì chưa ghi gì, nói rõ ai; gửi lại giá trị mới thì ghi; gộp và xếp tuyến cũng vậy")
def _de():
	ngay = str(add_days(nowdate(), NGAY_XA))
	g1, g2, sales = _nguoi("Shipper"), _nguoi("Shipper"), _nguoi("Sales User")
	x, y = _don("N1", ngay, trang_thai="Chờ giao"), _don("N2", ngay, trang_thai="Chờ giao")

	def lam():
		cu, cu_y = _thay(x), _thay(y)
		dung("người đầu ghi được", not van_don.gan_shipper(x, g1, thay=json.dumps(cu)).get("xung_dot"))
		kq = van_don.gan_shipper(x, g2, thay=json.dumps(cu))
		dung("nói đang ở tay ai, ai phân công", "Đang giao cho Người thử giao (Người thử giao phân công lúc" in kq["xung_dot"][0]["nay"])
		la("chưa ghi đè", _o(x, "shipper"), (g1,))
		gop = van_don.gop_chuyen(json.dumps([y, x]), g2, thay=json.dumps({x: cu, y: cu_y}))
		la("gộp: một đơn đổi thì không đơn nào bị ghi", (len(gop["xung_dot"]), _o(x, "shipper"), _o(y, "shipper", "chuyen")), (1, (g1,), ("", "")))
		tuyen = [{"shipper": g2, "diem": [{"name": y, "thu_tu": 1, "thay": cu_y}, {"name": x, "thu_tu": 2, "thay": cu}]}]
		dung("xếp tuyến cũng hỏi", xep_tuyen.chot_tuyen(json.dumps(tuyen)).get("xung_dot"))
		la("xếp tuyến chưa ghi", _o(y, "shipper"), ("",))
		la("gọi xe cũng hỏi, chưa đặt", (bool(van_don.book_xe(x, "BE", thay=json.dumps(cu)).get("xung_dot")), _o(x, "kenh", "booking_id")), (True, ("Shipper nội bộ", "")))
		van_don.gan_shipper(x, g2, thay=json.dumps(kq["thay"]))
		la("đồng ý vẫn đổi thì ghi", _o(x, "shipper"), (g2,))
		van_don.gan_shipper(x, g1)
		la("màn cũ không gửi thì ghi như trước", _o(x, "shipper"), (g1,))
		khong_nem("gộp khi không ai đổi", lambda: van_don.gop_chuyen(json.dumps([y, x]), g2, thay=json.dumps(gop["thay"] | {x: _thay(x)})))
		la("gộp đủ hai đơn", (_o(x, "shipper"), _o(y, "shipper")), ((g2,), (g2,)))

	_la_nguoi(sales, lam)


@ca("v1097 thật T4: đổi địa chỉ, món sau phân công thì màn Đơn hàng Madeleine có dấu; Đã báo thì hết; nhân viên giao hàng thấy dấu đơn mình nhưng không bấm được Đã báo")
def _doi():
	ngay = str(add_days(nowdate(), NGAY_XA + 1))
	giao, la_mat, sales = _nguoi("Shipper"), _nguoi("Shipper"), _nguoi("Sales User")
	x = _don("N3", ngay, trang_thai="Chờ giao", mon=MON)

	def dau():
		return [r for r in so_don.danh_sach(ngay, ngay)["rows"] if r.get("vd") == x][0]["vdo"].get("doi")

	def gan():
		van_don.gan_shipper(x, giao)
		la("vừa phân công thì chưa có dấu", dau(), None)

	_la_nguoi(sales, gan)
	doc = frappe.get_doc("Van Don", x)
	doc.save(ignore_permissions=True)
	_la_nguoi(sales, lambda: la("ghi lại cùng giá trị thì không báo nhầm", dau(), None))
	doc.reload()
	doc.dia_chi = "9 Đường Khác"
	doc.mon[0].so_luong = 3
	doc.save(ignore_permissions=True)

	def bao():
		d = dau()
		la("đúng hai ô đổi", (d["viec"], [i["k"] for i in d["ds"]]), ("phân công", ["dia_chi", "mon"]))
		la("bấm với dấu cũ thì chưa ghi", (van_don.da_bao_doi(x, "dau-cu"), bool(dau())), ({"doi_tiep": 1}, True))
		la("đã báo", (van_don.da_bao_doi(x, d["dau"]), dau()), ({"ok": 1}, None))

	def nhan_vien():
		la("thấy dấu của đơn mình", [i["k"] for i in van_don.dau_chong_nham(x)["doi"]["ds"]], ["dia_chi", "mon"])
		try:
			van_don.da_bao_doi(x, "bat-ky")
			dung("nhân viên giao hàng bấm Đã báo: phải bị chặn", False)
		except frappe.ValidationError:
			frappe.local.message_log = []

	_la_nguoi(giao, nhan_vien)
	_la_nguoi(la_mat, lambda: _bi_chan("người khác đọc dấu đơn không phải của mình", lambda: van_don.dau_chong_nham(x)))
	_la_nguoi(sales, bao)
	# Đơn đổi địa chỉ đúng lúc đang dựng phiếu: phiếu in địa chỉ cũ thì bản chụp cũng phải là địa chỉ cũ.
	qr = van_don._qr_svg

	def doi_giua_chung(link):
		frappe.db.set_value("Van Don", x, "dia_chi", "10 Đường Vừa Đổi")
		return qr(link)

	try:
		van_don._qr_svg = doi_giua_chung
		phieu = khong_nem("in phiếu", lambda: _la_nguoi(sales, lambda: van_don.phieu_in(json.dumps([x]))))
	finally:
		van_don._qr_svg = qr
	la("bản chụp khớp tờ phiếu", (phieu[0]["dia_chi"], chong_nham.doc_chup(_o(x, "ban_chup")[0])["in"]["anh"]["dia_chi"]), ("9 Đường Khác", "9 Đường Khác"))
	_la_nguoi(sales, lambda: dung("phiếu sai địa chỉ thì có dấu", "dia_chi" in [i["k"] for i in dau()["ds"]]))


@ca("v1097 thật T8: kiểm hộp chỉ nhận ảnh hộp của đúng đơn; đổi món thì phải kiểm lại; gỡ ảnh thì về chưa kiểm")
def _hop():
	ngay = str(add_days(nowdate(), NGAY_XA + 2))
	giao = _nguoi("Shipper")
	x, y = _don("N4", ngay, shipper=giao, mon=MON), _don("N5", ngay, shipper=giao)
	dung_anh, nham_don, nham_o = _tep(x, "anh_kiem_hop"), _tep(y, "anh_kiem_hop"), _tep(x, "anh_giao")

	def dau():
		return van_don.dau_chong_nham(x)["dau_hop"]

	def lam():
		for f in (nham_don, nham_o):
			try:
				van_don.kiem_hop(x, f.file_url, dau())
				dung("ảnh không đúng: phải bị chặn", False)
			except frappe.ValidationError:
				frappe.local.message_log = []
		la("chưa kiểm", van_don.dau_chong_nham(x)["hop"], 0)
		# Bảng đang hiện 2 bánh, đơn đổi thành 4 trước lúc lưu: không được ghi là đã kiểm.
		cu = dau()
		frappe.db.set_value("Van Don Mon", {"parent": x}, "so_luong", 4)
		la("món đổi lúc đang kiểm", (van_don.kiem_hop(x, dung_anh.file_url, cu), van_don.dau_chong_nham(x)["hop"], _o(x, "anh_kiem_hop")),
			({"doi_tiep": 1}, 0, ("",)))
		la("thiếu dấu cũng không ghi", van_don.kiem_hop(x, dung_anh.file_url), {"doi_tiep": 1})
		khong_nem("kiểm hộp", lambda: van_don.kiem_hop(x, dung_anh.file_url, dau()))
		la("đã kiểm, ghi người kiểm", (van_don.dau_chong_nham(x)["hop"], _o(x, "kiem_hop_boi", "anh_kiem_hop")), (1, (giao, dung_anh.file_url)))

	_la_nguoi(giao, lam)
	doc = frappe.get_doc("Van Don", x)
	doc.mon[0].so_luong = 5
	doc.save(ignore_permissions=True)
	_la_nguoi(giao, lambda: la("đổi món", van_don.dau_chong_nham(x)["hop"], 2))
	_la_nguoi(giao, lambda: khong_nem("gỡ ảnh kiểm hộp", lambda: van_don.go_anh(x, "anh_kiem_hop")))
	la("gỡ ảnh thì về chưa kiểm", (van_don.dau_chong_nham(x)["hop"], _o(x, "anh_kiem_hop", "kiem_hop_boi", "kiem_hop_luc")), (0, ("", "", "")))
