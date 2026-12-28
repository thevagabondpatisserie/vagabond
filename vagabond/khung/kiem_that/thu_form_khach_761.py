"""v761: form đặt bánh gửi khách tự điền, chạy trọn đường trên ERPNext thật trong điểm lưu.

Tầng khung đã chạy phép thuần và kho trang khách trong node. Tầng này hỏi điều tầng khung không
trả lời được: doctype Vagabond Form Khach THẬT (ô unique mã băm, đặt tên FKH-), đơn web thật đi qua
don_hang.tao_don với mã form, và đơn ghi vào hội thoại thật (Don Hop Thu, tin nội bộ, giai đoạn).

Dữ liệu giả, riêng của ca: khách, hội thoại, sổ địa chỉ do ca tạo; Pancake, phí giao, cửa gửi
tin kênh đều bị thay bằng patch. Ca không đọc hay sửa hội thoại, đơn thật nào.
"""

import json
import re
from unittest.mock import patch

import frappe

from vagabond import don_hang, don_web, form_khach, onepay, qr_chuyen_khoan, thanh_toan_web, thanh_toan_web_thuan as ttt, tin_tu_dong, tin_xac_nhan_don, form_khach_thuan as F, hop_thu_don, hop_thu_khach
from vagabond.khung.kiem_that.nen import _DA_TAO, ca, dung, la
from vagabond.khung.kiem_that.thu_don_web_367 import _mot_mon, _Tra

NONCE_1 = "KiemThat761" + "y" * 13
NONCE_2 = "KiemThat761" + "z" * 13
ZNS = []


def _luu(d):
	d.insert(ignore_permissions=True)
	_DA_TAO.append((d.doctype, d.name))
	return d


def _goi(don, pancake):
	vet, phi = [], []

	def post(url, **k):
		vet.append(k.get("json"))
		return pancake()

	def phi_giao(**k):
		phi.append(k)
		return {"ok": 1, "total_fee": 36000}

	with patch.object(don_hang, "phi_giao", phi_giao), \
			patch.object(don_hang, "_uuid_tu_ma", lambda c, k, ma: "00000000-0000-0000-0000-000000000760"), \
			patch.object(don_hang, "key", lambda c, f: "khoa-thu"), \
			patch.object(don_hang.requests, "post", post), \
			patch.object(tin_xac_nhan_don, "xep", lambda *a, **k: ZNS.append(a[0])), \
			patch.object(don_web, "nguong_mien_phi", lambda: 100000000):
		c = frappe.get_cached_doc("Vagabond Settings")
		cu = c.pancake_shop_id
		c.pancake_shop_id = c.pancake_shop_id or "67355"
		try:
			r = don_hang.tao_don(json.dumps(don))
		finally:
			c.pancake_shop_id = cu
	return r, vet, phi


def _don(ma_mon, nonce, ma_form, dc):
	return {"ho_ten": "Khách Kiểm Bảy Sáu", "dien_thoai": "0900000760", "tu_lay": False, "dia_chi": dc.dia_chi,
		"ngay_nhan": "2026-12-01T13:00:00", "items": [{"variation_id": ma_mon, "quantity": 1}], "nonce": nonce,
		"dong_y": True, "thanh_toan": "bank", "form": ma_form, "ma_dia_chi": dc.name,
		"nguoi_nhan": {"ho_ten": "Người Nhận Kiểm", "dien_thoai": F.che_sdt(dc.sdt_nhan)}}


def _cho_xac_nhan(ht, ma, dw, r1, form, link):
	"""v1146 (anh Việt 28/12/2026): đơn khách gửi nằm ở trạng thái Tạm, chưa có đường trả nào; Sales bấm Xác nhận đơn
	thì biên nhận mời trả đúng số tiền, khách nhận đúng một tin. Không có bút toán nào sinh ra ở cả đoạn này."""
	so = lambda: (frappe.db.count("GL Entry"), frappe.db.count("Payment Entry"))  # noqa: E731
	truoc, xep = so(), []
	tk = {"bank": "MB", "stk": "0000000000", "ten": "CONG TY GIA"}
	khoi = lambda: thanh_toan_web.khoi_thanh_toan(thanh_toan_web._doc(dw))  # noqa: E731
	giai_doan = lambda: frappe.db.get_value(hop_thu_khach.DT_HT, ht.name, "giai_doan")  # noqa: E731
	with patch.object(thanh_toan_web, "_tk", lambda: tk), patch.object(qr_chuyen_khoan, "anh_qr", lambda *a, **k: "QR"), \
			patch.object(thanh_toan_web, "_onepay_dung", lambda: True), patch.object(onepay, "dung_duoc", lambda c=None: True), \
			patch.object(thanh_toan_web, "tim_don", lambda m, k: dw), \
			patch.object(tin_tu_dong, "xep", lambda *a, **k: xep.append((a, k)) or 1), \
			patch.object(hop_thu_don, "day_da_chot", lambda pid: 1):
		la("đơn Tạm, đơn web chờ xác nhận", (frappe.db.get_value(hop_thu_don.DT, ma, "tam"),
			frappe.db.get_value(don_web.DOCTYPE, dw, "vgb_cho_xn")), (1, ttt.CHO_XN))
		la("chưa sang Thanh toán", giai_doan() == "Thanh toán", False)
		la("chưa nhắn Zalo xác nhận", ZNS, [])
		k = khoi()
		la("biên nhận chưa mời trả", (k["trang_thai"], "ck" in k, "the" in k), ("cho_xn", False, False))
		for ten, ham in (("nút thẻ", lambda: thanh_toan_web.tao_gd("DW", "k")), ("Gửi QR", lambda: hop_thu_don.gui_qr(ma))):
			try:
				ham()
				loi = ""
			except frappe.ValidationError as e:
				loi = str(e)
			dung(ten + " bị chặn khi chưa xác nhận", "xác nhận" in loi.lower())
		la("đã ghi rồi thì nhịp bù không ghi thêm", form_khach.quet_sot([form]), 0)
		la("xác nhận được", hop_thu_don.xac_nhan_don(ma).get("ok"), 1)
		la("bấm lần hai", hop_thu_don.xac_nhan_don(ma).get("lap"), 1)
		la("đúng một tin Xác nhận đơn, của đúng đơn", [(a[0], a[1], k.get("don")) for a, k in xep], [("xac_nhan", ht.name, ma)])
		d = frappe.get_doc(hop_thu_don.DT, ma)
		la("link trong tin là biên nhận khách đang mở", hop_thu_don.link_tra(d, json.loads(d.du_lieu)), link)
		k = khoi()
		la("biên nhận mời trả đúng số tiền của đơn, đủ hai cách", (k["trang_thai"], int(k["con"]), "ck" in k, "the" in k, k.get("da_xn")),
			("cho", int(d.tong), True, True, 1))
		dung("biên nhận đúng đơn", link.endswith(r1["duong_dan"]))
	la("không bút toán, không phiếu thu", so(), truoc)


@ca("761 form khách tự điền: link mở đúng sổ địa chỉ, đơn đi đường đơn web, ghi vào hội thoại, link dùng một lần")
def _():
	mon = _mot_mon()
	if not mon:
		dung("site có ít nhất một bánh có giá", False)
		return
	kh = _luu(frappe.get_doc({"doctype": "Customer", "customer_name": "Khách kiểm 761 " + frappe.generate_hash(length=6),
		"customer_type": "Individual", "customer_group": frappe.db.get_value("Customer Group", {"is_group": 0}, "name"),
		"territory": frappe.db.get_value("Territory", {"is_group": 0}, "name")})).name
	ht = _luu(frappe.get_doc({"doctype": hop_thu_khach.DT_HT, "kenh": "zalo", "khoa": "kiem761-" + frappe.generate_hash(length=10),
		"khach": kh, "sdt": "0900000760", "ten_hien": "Khách Kiểm Bảy Sáu", "giai_doan": "Tư vấn"}))
	dc = _luu(frappe.get_doc({"doctype": hop_thu_khach.DT_DC, "khach": kh, "ten_goi": "Nhà", "dia_chi": "7 Đường Thử 761, Phường Kiểm",
		"nguoi_nhan": "Người Nhận Kiểm", "sdt_nhan": "0900000761", "lat": 10.77, "lng": 106.69, "mac_dinh": 1, "so_lan": 0}))
	nhap = _luu(frappe.get_doc({"doctype": hop_thu_don.DT, "hoi_thoai": ht.name, "khach": kh, "trang_thai": "Nháp",
		"du_lieu": json.dumps({"ten": "Khách Kiểm Bảy Sáu", "sdt": "0900000760", "mon": [{"ma": mon.item_code, "sl": 1}],
			"sales": "Administrator"})}))

	gui = []
	with patch.object(hop_thu_khach, "gui_trong_khoa", lambda ht_, chu, *a, **k: gui.append(chu) or {"ok": 1}), \
			patch("vagabond.trang_banh_vue.cong_tac_bat", lambda: True), \
			patch.object(form_khach, "_ma_dat_qua_form", lambda: {mon.item_code}):
		# Codex #739: danh mục web của ca là danh mục giả có đúng món của ca, không đọc Kiểm bánh, mùa vụ thật.
		r = form_khach.tao_form(ht.name, "kiem761")
	_DA_TAO.append((form_khach.DT, r["form"]))
	# v788 BL-15: trang đặt bánh dùng danh mục mà món không có trong đó thì không gửi link, báo tên món.
	gui_chan = []
	with patch.object(hop_thu_khach, "gui_trong_khoa", lambda ht_, chu, *a, **k: gui_chan.append(chu) or {"ok": 1}), \
			patch("vagabond.trang_banh_vue.cong_tac_bat", lambda: True), patch.object(form_khach, "_ma_dat_qua_form", lambda: set()):
		try:
			form_khach.tao_form(ht.name, "kiem761-chan")
			loi_chan = ""
		except frappe.ValidationError as e:
			loi_chan = str(e)
	dung("món ngoài danh mục: chặn gửi form, nêu tên món", "Form chưa đặt được" in loi_chan
		and (frappe.db.get_value("Item", mon.item_code, "item_name") or mon.item_code) in loi_chan)
	la("món ngoài danh mục: không gửi tin", gui_chan, [])
	la("gửi một tin", len(gui), 1)
	ma = re.search(r"/dat-banh/([a-z0-9]{8})(?![a-z0-9])", gui[0]).group(1)
	f = frappe.get_doc(form_khach.DT, r["form"])
	dung("tên FKH-", f.name.startswith("FKH-"))
	dung("CSDL giữ mã băm, không giữ mã", f.ma_bam == F.bam(ma) and ma not in (f.du_lieu or ""))
	la("trạng thái, Sales, bản nháp", (f.trang_thai, f.sales, f.nhap), (F.TRANG_THAI_CHO, "Administrator", nhap.name))

	mo = form_khach.mo_form(ma)
	la("mở được", mo.get("ok"), 1)
	# v788 BL-15: món mang thêm tên (Item item_name) để trang báo món chưa đặt được.
	la("v1146 bánh Sales chọn sẵn: trang khoá giỏ", mo.get("khoa_gio"), 1)
	la("món điền sẵn", mo["mon"], [{"id": mon.item_code, "qty": 1,
		"ten": frappe.db.get_value("Item", mon.item_code, "item_name") or mon.item_code}])
	la("sổ địa chỉ của khách", [(d["ma"], d["sdt_nhan"]) for d in mo["dia_chi"]], [(dc.name, "0900 *** 761")])
	dung("không lộ số người nhận", "0900000761" not in json.dumps(mo))
	la("mã sai", form_khach.mo_form("b" * 43).get("ly_do"), "form_khong_co")

	# v1146: lần đầu ghi vào hội thoại hỏng (rollback thật sẽ lùi cả điểm lưu của ca nên thay bằng rỗng).
	def hong(*a):
		raise RuntimeError("giả lập ghi hội thoại hỏng")

	with patch.object(form_khach, "_ghi_vao_hoi_thoai", hong), patch.object(frappe.db, "rollback", lambda *a, **k: None):
		r1, vet, phi = _goi(_don(mon.item_code, NONCE_1, ma, dc), lambda: _Tra(200, {"success": True, "data": {"id": "9076001"}}))
	la("hội thoại chưa có đơn", frappe.db.get_value(hop_thu_don.DT, nhap.name, "trang_thai"), "Nháp")
	la("vừa gửi trong 2 phút thì nhịp bù chưa đụng", form_khach.quet_sot([f.name]), 0)
	frappe.db.set_value(form_khach.DT, f.name, "gui_luc", frappe.utils.add_to_date(frappe.utils.now_datetime(), minutes=-10))
	la("nhịp 5 phút ghi bù một đơn", form_khach.quet_sot([f.name]), 1)
	la("đơn qua", r1.get("ok"), 1)
	_DA_TAO.append((don_web.DOCTYPE, r1.get("ma_yeu_cau")))
	la("phí giao theo toạ độ trong sổ", (phi[0].get("lat"), phi[0].get("lng")), (10.77, 106.69))
	la("số người nhận thật gửi Pancake", vet[0]["shipping_address"]["phone_number"], "0900000761")
	dung("ghi chú nội bộ Pancake nói đơn khách tự điền form", "Khách tự điền form" in vet[0]["note"])
	f.reload()
	la("form đã gửi kèm đơn web", (f.trang_thai, f.don_web), (F.TRANG_THAI_DA_GUI, r1["ma_yeu_cau"]))

	ds = frappe.get_all(hop_thu_don.DT, filters={"hoi_thoai": ht.name, "trang_thai": "Đã lên đơn"},
		fields=["name", "ma_don", "tong", "link_tt", "du_lieu", "gui_boi"])
	la("một đơn trong hội thoại, dùng lại bản nháp", [x.name for x in ds], [nhap.name])
	p = json.loads(ds[0].du_lieu)
	la("đơn web, mã đơn Pancake, Sales", (p["don_web"], ds[0].ma_don, ds[0].gui_boi), (r1["ma_yeu_cau"], "9076001", "Administrator"))
	dung("link biên nhận", "/banh/xong/" in (ds[0].link_tt or ""))
	bg = frappe.get_doc(don_web.DOCTYPE, r1["ma_yeu_cau"])
	la("tổng bằng số phải trả online của đơn web", int(ds[0].tong), int(bg.tien_banh) + 36000)
	dung("tin nội bộ cho Sales", frappe.db.exists(hop_thu_khach.DT_TIN, {"hoi_thoai": ht.name, "chieu": "Nội bộ",
		"noi_dung": ["like", "Khách tự điền form%"]}))
	_cho_xac_nhan(ht, nhap.name, bg.name, r1, f.name, ds[0].link_tt)
	la("sổ địa chỉ cộng một lần giao, không thêm dòng", (frappe.db.get_value(hop_thu_khach.DT_DC, dc.name, "so_lan"),
		frappe.db.count(hop_thu_khach.DT_DC, {"khach": kh})), (1, 1))

	x = frappe._dict(ds[0], _p=p)
	la("chip tiền: chờ khách trả", hop_thu_don.tien_cac_don([x])[x.name]["ma"], "cho_tra")
	frappe.db.set_value(don_web.DOCTYPE, bg.name, "vgb_tt_trang_thai", "Da thu", update_modified=False)
	la("chip tiền: đã trả khi đơn web đã thu", hop_thu_don.tien_cac_don([x])[x.name]["ma"], "da_tra")

	r2, vet2, _ = _goi(_don(mon.item_code, NONCE_2, ma, dc), lambda: _Tra(200, {"data": {"id": "khong-duoc-goi"}}))
	la("gửi lần hai cùng link bị chặn", (r2.get("ok"), r2.get("ly_do")), (0, "form_da_gui"))
	la("không gọi Pancake lần hai", len(vet2), 0)
	r3, vet3, _ = _goi(_don(mon.item_code, NONCE_1, ma, dc), lambda: _Tra(200, {"data": {"id": "khong-duoc-goi"}}))
	la("gửi lại cùng lượt (mất phản hồi) nhận biên nhận cũ", (r3.get("trung"), r3.get("ma_yeu_cau")), (1, r1["ma_yeu_cau"]))
	lai = form_khach.mo_form(ma)
	la("mở lại link: dẫn tới đúng biên nhận của đơn", (lai.get("ly_do"), lai.get("den")), ("form_da_gui", r1["duong_dan"]))
