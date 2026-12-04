"""v714: Tặng quà khách VIP gọn thao tác (anh Việt 04/12/2026).

Nguyên văn anh Việt:
- "Màn tặng cần thêm những nút "Lên đơn Pancake" và nút "Huỷ tặng"".
- "những thông tin điền ở trong cho việc lên đơn tặng khách em làm lại hết nhìn cho nó giống thông tin
  bên website lúc checkout".
- "ở màn danh sách tặng có thêm các chip "đã lên đơn", chip "đã nhận" (đồng bộ tự động từ bên màn vận
  đơn sang)". "Hoá đơn bán thì tự đồng bộ hàng tặng, nối tham chiếu với đơn tặng làm bằng chứng".
- "thêm một nút nữa ở mỗi phiếu tặng là nút "Sao chép đơn tặng"".
- "không cần nút bắt đầu đợt đâu em, cứ tạo thì đợt nó sẽ lên luôn".

Dữ liệu trong ca là giả.
"""

import json
import os
import subprocess

from vagabond.khung.kiem_thu.nen import ca, gia_lap, la

GOI = os.path.normpath(os.path.join(os.path.dirname(__file__), "..", ".."))


def _node():
	r = subprocess.run(["node", os.path.join(GOI, "khung", "kiem_thu", "hanh_vi", "tang_qua_714.js")], capture_output=True)
	la("node chạy được: " + r.stderr.decode("utf-8")[:300], r.returncode, 0)
	return json.loads(r.stdout.decode("utf-8"))


@ca("v714: nạp nguyên app, mở danh sách tặng quà: ba nút trên từng thẻ đúng điều kiện, chip đơn trên từng dòng, dòng chữ xám bị cắt thay bằng chip ngắn")
def _danh_sach():
	k = _node()
	d = k["ds"]
	la("không nổ ngầm", k["no_nen"], [])
	la("Lên đơn Pancake chỉ ở phiếu chưa có đơn và chưa huỷ, chưa nhận", d["len"], [True, False, False, False])
	la("Sao chép đơn tặng có ở mọi thẻ", d["sao"], [True, True, True, True])
	la("Huỷ tặng ẩn khi khách đã nhận hoặc phiếu đã huỷ", d["huy"], [True, True, False, False])
	la("chip từng dòng: Chờ lên đơn và Chưa có SĐT riêng; Đã lên đơn kèm mã; Đã nhận; Đã huỷ",
		[[c.rstrip("<") for c in x] for x in d["chip"]],
		[["Chờ lên đơn", "Chưa có SĐT riêng"], ["Đã lên đơn 90002"], ["Đã nhận"], ["Đã huỷ"]])
	la("chip dưới 16 ký tự, trừ chip mang mã đơn", all(len(c.rstrip("<")) <= 17 for x in d["chip"] for c in x if "90002" not in c), True)
	la("không còn dòng chữ xám hai dòng bị cắt", d["cat_nua"], False)


@ca("v714: Sao chép đơn tặng mở màn Lên đơn tặng, chép quà, ngày giờ, lời chúc, nhóm khách; không chép người nhận, số, địa chỉ, đơn; màn xếp theo trang đặt bánh")
def _sao_chep():
	k = _node()
	s = k["sao_chep"]
	la("mở màn Lên đơn tặng, đọc phiếu gốc", (s["man"], s["goi"][0], s["che_do"]), ("Lên đơn tặng", "tang_qua.chi_tiet", "len_don"))
	la("chép: số lượng, ngày, khung giờ, mẫu, lời chúc sửa tay, nhóm khách, đợt",
		s["chep"], [2, "2026-12-21", "9h - 11h", "LC-GIA", "Chúc mừng Giáng sinh", 1, "Nhóm Giả", "GIANGSINH-GIA"])
	la("không chép: mã phiếu, tên, khách, hai số, địa chỉ, phường, đơn; liên hệ về Chưa liên hệ",
		s["khong_chep"], ["", "", "", "", "", "", "", "", "Chua lien he"])
	la("sáu mục đúng thứ tự trang đặt bánh, có ô Phường giao, có nút Lên đơn Pancake",
		(s["muc_dung_thu_tu"], s["co_phuong"], s["nut_len_don"]), (True, True, True))
	la("Codex #650 P1: màn Lên đơn tặng đăng ký tự lưu bản nháp", s["ban_nhap"], ["tang_qua_len_don", True])
	m = k["mo_lai"]
	la("Codex #650 P1: đóng trang rồi mở lại: bản nháp còn, mở đúng màn Lên đơn tặng với chữ đã điền và món đã chép",
		(m["so_nhap"], m["loai"], m["man"], m["ten"], m["dia_chi"], m["mon"]),
		(1, "tang_qua_len_don", "Lên đơn tặng", "Khách Giả Nháp", "9 Đường Nháp", 1))
	t = k["thieu"]
	la("còn thiếu thì không gọi máy chủ, nói đủ chỗ thiếu một lần",
		(t["goi"], t["bao"]), ([], "Chưa lên đơn được, còn thiếu: địa chỉ giao, tên khách, số điện thoại."))
	l = k["len_don"]
	la("điền xong: lưu phiếu MỚI rồi lên đơn đúng mã vừa lưu, về danh sách",
		(l["goi"][:2], l["ma_luu"], l["len_ma"], l["man_cuoi"], l["che_do"]),
		(["tang_qua.luu", "tang_qua_don.len_don"], "", "TQV-GIA-MOI", "Đợt Giả", ""))
	la("gói lưu mang đợt, người nhận mới, phường, địa chỉ, ngày giờ và món đã chép",
		l["du_lieu"], ["GIANGSINH-GIA", "Khách Giả Năm", "84_VN129GIA", "5 Đường Giả", "2026-12-21", "9h - 11h", 1])
	la("báo đúng câu của máy chủ", l["bao"], "Đã lên đơn 90099 trên Pancake.")
	ld = k["len_dong"]
	la("nút Lên đơn Pancake trên dòng mở màn Lên đơn tặng của đúng phiếu", (ld["man"], ld["goi"], ld["ten"]),
		("Lên đơn tặng", ["TQV-GIA-1"], "Khách Giả Một"))


@ca("v714: Huỷ tặng hỏi lý do rồi gọi máy chủ, vẽ lại danh sách; bấm Thôi thì không gọi gì")
def _huy_man():
	k = _node()
	la("hỏi lý do, gọi huy_tang đúng phiếu và lý do, vẽ lại danh sách",
		(k["huy"]["hoi"], k["huy"]["goi"], k["huy"]["ve_lai"]), (["Huỷ tặng"], ["TQV-GIA-2", "Khách đi nước ngoài"], True))
	la("bấm Thôi: không gọi máy chủ", k["huy_thoi"], [])


@ca("v714: luật thuần: đợt chỉ dừng khi Đã đóng, địa chỉ nối phường như trang đặt bánh, Đã nhận theo vận đơn, câu chặn Huỷ tặng, lý do Hàng tặng mang mã phiếu")
def _thuan():
	gia_lap()
	from vagabond import hang_tang, phuong_giao
	from vagabond import tang_qua_don as d

	la("đợt chạy", [d.dot_dang_chay(x) for x in ("Dang chay", "Nhap", "", None, "Da dong")], [True, True, True, True, False])
	ph = phuong_giao.danh_sach()[0]
	ten = ph["ten"]
	la("chưa chọn phường: giữ nguyên địa chỉ", d.dia_chi_giao({"dia_chi": " 12 Đường Giả "}), "12 Đường Giả")
	la("chọn phường: nối tên phường vào cuối", d.dia_chi_giao({"dia_chi": "12 Đường Giả", "phuong": ph["ma"]}).endswith(ten), True)
	la("địa chỉ đã ghi phường: không nhân đôi",
		d.dia_chi_giao({"dia_chi": "12 Đường Giả, " + ten, "phuong": ph["ma"]}).count(ten.split(" ", 1)[1]), 1)
	b = d.than_don({"ten_khach": "Khách Giả", "sdt_nhan": "0900000001", "dia_chi": "12 Đường Giả", "phuong": ph["ma"]},
		[{"variation_id": "u", "quantity": 1}], 1, "Đợt Giả")
	la("thân đơn Pancake mang địa chỉ có phường", b["shipping_address"]["address"].endswith(ten), True)
	la("chỉ chọn phường, ô địa chỉ rỗng: vẫn thiếu địa chỉ",
		any("Địa chỉ" in x for x in d.thieu_de_len_don({"phuong": ph["ma"]}, "Dang chay", "2026-12-01")), True)
	la("Đã nhận chỉ khi vận đơn Đã giao", [d.da_nhan(x) for x in ("Đã giao", "Đang giao", "Chờ giao", "", None)],
		[True, False, False, False, False])
	la("lý do điền thêm mang mã phiếu và tên khách", d.ly_do_them("TQV-GIA-1", "  Khách   Giả "), "Phiếu tặng quà TQV-GIA-1, Khách Giả")
	loai, ly, loi = hang_tang.soan_ly_do(d.MA_LY_DO_TANG, d.ly_do_them("TQV-GIA-1", "Khách Giả"))
	la("lý do V2 hợp lệ, loại VIP, không cần ảnh, câu lý do mang mã phiếu",
		(loi, loai, hang_tang.can_anh(loai), "TQV-GIA-1" in ly), ("", "vip", False, True))
	p = {"name": "P", "huy": 0, "tt_tang": "Dang xu ly", "don_pancake": "90001", "don_trang_thai": "Da len"}
	la("huỷ được khi chưa giao, chưa có hoá đơn", d.loi_huy_tang(p, "Đang giao", ""), "")
	la("phiếu đã huỷ", d.loi_huy_tang(dict(p, huy=1)), "Phiếu này đã huỷ rồi.")
	la("vận đơn Đã giao thì không huỷ", "đã nhận" in d.loi_huy_tang(p, "Đã giao"), True)
	la("phiếu Đã tặng thì không huỷ", "đã nhận" in d.loi_huy_tang(dict(p, tt_tang="Da tang")), True)
	la("đơn đã về hoá đơn thì chỉ đường huỷ ở Bán hàng", "HDB-GIA-1" in d.loi_huy_tang(p, "", "HDB-GIA-1"), True)
	la("lần gửi trước chưa rõ thì phải kiểm lại trước",
		"Kiểm lại" in d.loi_huy_tang(dict(p, don_pancake="", don_trang_thai="Dang gui")), True)


class _Phieu(dict):
	luu = 0

	def __getattr__(self, k):
		return self.get(k)

	def __setattr__(self, k, v):
		if k == "luu":
			dict.__setattr__(self, k, v)
		else:
			self[k] = v

	def save(self, ignore_permissions=False):
		self.luu += 1

	def as_dict(self):
		return dict(self)


class _Db:
	def __init__(self, nhat_ky, gia_tri=None):
		self.nk, self.gt = nhat_ky, gia_tri or {}

	def sql(self, cau, *a):
		self.nk.append("khoa:" + (a[0] if a and isinstance(a[0], str) else str(a[0][0] if a else "")))

	def commit(self):
		self.nk.append("commit")

	def exists(self, dt, ten):
		return True

	def get_value(self, dt, loc, truong):
		return self.gt.get(dt, "")


@ca("v714: cập nhật đợt theo sổ giả: vận đơn Đã giao thì phiếu sang Đã tặng; hoá đơn nháp chưa Hàng tặng thì được gắn, đã gắn hay đã ghi sổ thì không; đơn huỷ không kéo lùi phiếu đã nhận")
def _cap_nhat():
	gia_lap()
	from vagabond import tang_qua_don as d

	ds = [
		{"name": "P1", "ten_khach": "Khách Giả Một", "tt_tang": "Dang xu ly", "don_pancake": "90001", "don_pancake_id": "id-1"},
		{"name": "P2", "ten_khach": "Khách Giả Hai", "tt_tang": "Dang xu ly", "don_pancake": "90002", "don_pancake_id": "id-2"},
		{"name": "P3", "ten_khach": "Khách Giả Ba", "tt_tang": "Dang xu ly", "don_pancake": "90003", "don_pancake_id": "id-3"},
		{"name": "P4", "ten_khach": "Khách Giả Bốn", "tt_tang": "Dang xu ly", "don_pancake": "90004", "don_pancake_id": "id-4"},
		{"name": "P5", "ten_khach": "Khách Giả Năm", "tt_tang": "Da tang", "don_pancake": "90005", "don_pancake_id": "id-5"},
	]
	kho = {x["name"]: _Phieu(x, don_trang_thai="Da len", huy=0, ghi_chu="") for x in ds}
	si = [
		{"name": "HDB-GIA-1", "custom_pancake_display_id": "90001", "docstatus": 0, "vgb_huy": 0, "vgb_pt_thanh_toan": "Tiền mặt"},
		{"name": "HDB-GIA-3", "custom_pancake_display_id": "90003", "docstatus": 0, "vgb_huy": 0, "vgb_pt_thanh_toan": "Hàng tặng"},
		{"name": "HDB-GIA-4", "custom_pancake_display_id": "90004", "docstatus": 1, "vgb_huy": 0, "vgb_pt_thanh_toan": "Tiền mặt"},
		{"name": "HDB-GIA-5", "custom_pancake_display_id": "90005", "docstatus": 2, "vgb_huy": 0, "vgb_pt_thanh_toan": ""},
	]
	vd = [{"pancake_id": "id-2", "trang_thai": "Đã giao"}, {"pancake_id": "id-1", "trang_thai": "Đang giao"}]
	nhat_ky, gan = [], []

	def get_all(dt, **kw):
		return [dict(x) for x in {d.DT: ds, "Sales Invoice": si, "Van Don": vd}.get(dt, [])]

	cu = (d.frappe.get_all, d.frappe.db, d.frappe.get_doc, d._hoi_don_huy, d._gan_hang_tang)
	d.frappe.get_all, d.frappe.db = get_all, _Db(nhat_ky)
	d.frappe.get_doc = lambda dt, ten: kho[ten]
	d._hoi_don_huy = lambda phieu, co: set()
	d._gan_hang_tang = lambda ten_si, doc: gan.append((ten_si, doc.name)) or True
	try:
		kq = d._cap_nhat_dot("DOT-GIA")
	finally:
		d.frappe.get_all, d.frappe.db, d.frappe.get_doc, d._hoi_don_huy, d._gan_hang_tang = cu
	la("kết quả: một phiếu đổi, một hoá đơn được gắn", kq, {"doi": 1, "gan_tang": 1})
	la("vận đơn Đã giao: P2 sang Đã tặng; P1 đang giao giữ nguyên", (kho["P2"]["tt_tang"], kho["P1"]["tt_tang"]), ("Da tang", "Dang xu ly"))
	la("chỉ hoá đơn nháp chưa Hàng tặng được gắn, kèm đúng phiếu", gan, [("HDB-GIA-1", "P1")])
	la("P5 đã nhận mà hoá đơn huỷ: không kéo về chờ lên đơn", (kho["P5"]["tt_tang"], kho["P5"]["don_pancake"], kho["P5"].luu), ("Da tang", "90005", 0))
	la("khoá từng phiếu trước khi sửa, commit một lần", (nhat_ky.count("commit"), [x for x in nhat_ky if x.startswith("khoa:")]), (1, ["khoa:P1", "khoa:P2"]))


@ca("v714: Huỷ tặng theo sổ giả: không đơn thì huỷ phiếu; có đơn thì huỷ trên Pancake TRƯỚC rồi mới đánh dấu; Pancake không huỷ thì phiếu giữ nguyên; thiếu lý do hay đã giao thì chặn")
def _huy_tang():
	gia_lap()
	from vagabond import tang_qua
	from vagabond import tang_qua_don as d

	def chay(phieu, vd_tt="", huy_loi=False, ly_do="Khách đi nước ngoài"):
		kho = {"P": _Phieu(dict({"name": "P", "dot": "DOT-GIA", "huy": 0, "tt_tang": "Dang xu ly", "ghi_chu": "",
			"don_pancake": "", "don_pancake_id": "", "don_trang_thai": "", "ngay_giao": "", "mon": []}, **phieu))}
		nk = []

		def huy_pk(pid, ma):
			nk.append("pancake:" + pid)
			if huy_loi:
				d.frappe.throw("Chưa huỷ được đơn %s trên Pancake." % ma)

		cu = (d.frappe.db, d.frappe.get_doc, d._huy_don_pancake, tang_qua._kiem_quyen)
		d.frappe.db = _Db(nk, {"Van Don": vd_tt})
		d.frappe.get_doc = lambda dt, ten: kho[ten]
		d._huy_don_pancake = huy_pk
		tang_qua._kiem_quyen = lambda *a: None
		loi = ""
		try:
			kq = d.huy_tang("P", ly_do)
		except Exception as e:
			kq, loi = None, str(e)
		finally:
			d.frappe.db, d.frappe.get_doc, d._huy_don_pancake, tang_qua._kiem_quyen = cu
		p = kho["P"]
		return kq, loi, nk, (p["huy"], p.get("ly_do_huy"), p["don_pancake"], p.luu)

	kq, loi, nk, p = chay({})
	la("không đơn: huỷ phiếu, không gọi Pancake", (kq["loi_nhan"], [x for x in nk if x.startswith("pancake")], p),
		("Đã huỷ tặng.", [], (1, "Khách đi nước ngoài", "", 1)))
	kq, loi, nk, p = chay({"don_pancake": "90001", "don_pancake_id": "id-1", "don_trang_thai": "Da len"}, "Đang giao")
	la("có đơn chưa giao: khoá phiếu, huỷ Pancake, rồi mới lưu phiếu huỷ và gỡ đơn",
		(nk[0], nk[1], nk[-1], p), ("khoa:P", "pancake:id-1", "commit", (1, "Khách đi nước ngoài", "", 1)))
	la("câu báo nói đơn nào đã huỷ", kq["loi_nhan"], "Đã huỷ tặng và huỷ đơn 90001 trên Pancake.")
	kq, loi, nk, p = chay({"don_pancake": "90001", "don_pancake_id": "id-1", "don_trang_thai": "Da len"}, "Đang giao", huy_loi=True)
	la("Pancake không huỷ: phiếu giữ nguyên, không lưu", (kq, p), (None, (0, None, "90001", 0)))
	kq, loi, nk, p = chay({"don_pancake": "90001", "don_pancake_id": "id-1", "don_trang_thai": "Da len"}, "Đã giao")
	la("vận đơn Đã giao: chặn, không gọi Pancake", ("đã nhận" in loi, [x for x in nk if x.startswith("pancake")], p[0]), (True, [], 0))
	kq, loi, nk, p = chay({}, ly_do=" ")
	la("thiếu lý do: chặn", ("lý do" in loi, p[0]), (True, 0))


@ca("v714 (sổ mẫu lỗi 12): Phường giao ngoài bảng phường bị chặn ở hook lưu phiếu, mọi đường ghi; mã đúng hoặc để trống thì qua")
def _phuong_hook():
	gia_lap()
	from vagabond import phuong_giao, tang_qua

	class Doc(dict):
		def get(self, k, d=None):
			return dict.get(self, k, d)

		def __getattr__(self, k):
			return self.get(k)

	cu = (tang_qua._ap_boc_sdt, tang_qua._ap_loi_chuc, tang_qua.tang_qua_don.chan_sua_sau_don)
	tang_qua._ap_boc_sdt = tang_qua._ap_loi_chuc = tang_qua.tang_qua_don.chan_sua_sau_don = lambda doc: None
	kq = []
	try:
		for ma in ("84_VN129KHONGCO", phuong_giao.danh_sach()[0]["ma"], ""):
			try:
				tang_qua.truoc_khi_luu(Doc(phuong=ma, tt_lien_he="Chua lien he", tt_tang="Chua tang"))
				kq.append("qua")
			except Exception as e:
				kq.append("chan" if "bảng phường" in str(e) else "khac:" + str(e)[:80])
	finally:
		tang_qua._ap_boc_sdt, tang_qua._ap_loi_chuc, tang_qua.tang_qua_don.chan_sua_sau_don = cu
	la("mã lạ bị chặn, mã đúng và trống qua", kq, ["chan", "qua", "qua"])


@ca("v715 Codex #650 P2 (sổ mẫu lỗi 4): phiếu đã lên đơn hoặc đang gửi thì đổi Phường giao cũng bị khoá như đổi địa chỉ")
def _khoa_phuong():
	gia_lap()
	from vagabond import phuong_giao
	from vagabond import tang_qua_don as d

	ds = phuong_giao.danh_sach()
	cu = {"don_pancake": "90001", "don_trang_thai": "Da len", "dia_chi": "12 Đường Giả", "phuong": ds[0]["ma"], "mon": []}
	moi = dict(cu, phuong=ds[1]["ma"])
	la("đã lên đơn: đổi phường bị khoá", d.doi_sau_len_don(cu, moi), ["Phường giao"])
	g = dict(cu, don_pancake="", don_trang_thai="Dang gui")
	la("đang gửi: đổi phường bị khoá", d.doi_khi_dang_gui(g, dict(g, phuong=ds[1]["ma"])), ["Phường giao"])
	la("giữ nguyên phường: không khoá", d.doi_sau_len_don(cu, dict(cu)), [])
