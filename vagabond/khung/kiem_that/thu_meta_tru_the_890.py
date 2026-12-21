"""v890: hồ sơ từng lần Meta trừ tiền thẻ trên Document THẬT.

Anh Việt chốt 16/12/2026: mỗi lần Meta trừ thẻ một hồ sơ, Marketing lập, chỉ
kế toán duyệt. Hồ sơ KHÔNG ghi sổ (bút toán tháng ở chi_phi_meta giữ một nguồn):
ca chốt lập, duyệt, trả lại không sinh Journal Entry, GL Entry nào.

Thư biên lai giả (người gửi facebookmail.com, ID giao dịch giả) đi qua đúng cửa
hoa_don_thu.xu_ly_thu: thành hồ sơ trừ tiền, KHÔNG thành dòng Hoá đơn thư của
Thu mua. Mọi bản ghi lùi về điểm lưu của nen.py; không đọc hay sửa bản ghi thật
(giao dịch thẻ trong ca là giao dịch giả, không đọc sao kê thẻ thật).
"""
import frappe

from vagabond import hoa_don_thu
from vagabond import meta_tru_the as M
from vagabond.khung.kiem_that.nen import _DA_TAO, ca, dung, la

MA = "89000000000000001-89000000000000002"
MA2 = "89000000000000003-89000000000000004"


def _thu(ma, tien="16.500.000 ₫"):
	html = ("<html><head><style>td{color:#000}</style></head><body><table>"
		"<tr><td>Biên lai cho tài khoản quảng cáo GIẢ (890000000000001)</td></tr>"
		"<tr><td>Số tiền đã lập hóa đơn</td><td>%s VND</td></tr>"
		"<tr><td>Phương thức thanh toán</td><td>Visa &middot;&middot;&middot;&middot; 8900</td></tr>"
		"<tr><td>Số tham chiếu: THU890ABCD</td></tr>"
		"<tr><td>ID giao dịch</td><td>%s</td></tr></table></body></html>") % (tien, ma)
	return {"nguoi_gui": "Meta for Business <advertise-noreply@support.facebookmail.com>",
		"tieu_de": "Biên lai cho tài khoản quảng cáo GIẢ", "gui_luc": "2026-12-16 07:10:00",
		"gui_goc": "Wed, 16 Dec 2026 07:10:00 +0000",
		"message_id": "<thu-890-%s@facebookmail.com>" % ma[-4:], "than": "", "than_html": html, "tep": []}


GD_GIA = [{"khoa": "the890:1", "ngay_gd": "2026-12-17", "dv": "FACEBK *THU890ABCD", "tien": 16500000,
	"phan_loai": "meta", "nguon": "thu890"}]


class _TheGia:
	"""Codex #850: mọi lời gọi lập, xem, danh sách trong ca chỉ thấy giao dịch thẻ
	giả của ca, không đọc sao kê thẻ hay bản ghi tháng trên site."""

	def __init__(self, gd=None):
		self.gd = GD_GIA if gd is None else gd

	def __enter__(self):
		self.goc = M._gd_the
		self.goi = []

		def gia(cac_ky, cty=None):
			self.goi.append(list(cac_ky))
			return [dict(x) for x in self.gd]
		M._gd_the = gia
		return self

	def __exit__(self, *a):
		M._gd_the = self.goc
		return False


def _pham_vi(fn):
	"""Codex #850: mọi phép đọc danh sách hồ sơ Meta trong ca chỉ thấy hồ sơ do ca
	tạo (M._PHAM_VI lọc theo tên TRƯỚC khi truy vấn), không đọc hồ sơ thật trên site."""
	import functools

	@functools.wraps(fn)
	def boc(*a, **k):
		cu = M._PHAM_VI
		M._PHAM_VI = lambda: [n for dt, n in _DA_TAO if dt == M.DT]
		try:
			return fn(*a, **k)
		finally:
			M._PHAM_VI = cu
	return boc


def _dem(dt):
	return frappe.db.count(dt)


def _ten(ma):
	return frappe.db.get_value(M.DT, {"ma_gd": ma}, "name")


@ca("v890 thư biên lai Meta qua cửa thư hoá đơn: thành hồ sơ trừ tiền, không thành dòng của Thu mua")
@_pham_vi
def _thu_vao():
	truoc = _dem(hoa_don_thu.DT)
	la("xu_ly_thu không tạo dòng hoá đơn thư", hoa_don_thu.xu_ly_thu(_thu(MA), "890001"), 0)
	la("số dòng Hoá đơn thư giữ nguyên", _dem(hoa_don_thu.DT), truoc)
	ten = _ten(MA)
	dung("có hồ sơ", bool(ten))
	if not ten:
		return
	_DA_TAO.append((M.DT, ten))
	d = frappe.get_doc(M.DT, ten)
	la("trạng thái", d.trang_thai, M.TT_CHUA)
	la("tiền", int(d.so_tien), 16500000)
	la("tham chiếu", d.tham_chieu, "THU890ABCD")
	la("thẻ", d.the, "...8900")
	la("giờ trừ theo giờ Việt Nam từ trường Date của thư (07:10 UTC)", str(d.luc_tru), "2026-12-16 14:10:00")
	dung("đính thân thư làm biên lai", bool(d.bien_lai))
	tep = frappe.db.get_value("File", {"attached_to_doctype": M.DT, "attached_to_name": ten}, ["is_private", "file_name"], as_dict=True)
	la("tệp riêng tư", (tep or {}).get("is_private"), 1)
	# Đọc lại cùng thư (quét lại) và nhật ký Meta cùng ID: không thêm hồ sơ, không thêm tệp.
	hoa_don_thu.xu_ly_thu(_thu(MA), "890001")
	M._ghi_lan(M.doc_hoat_dong({"event_type": "ad_account_billing_charge", "event_time": "2026-12-16T07:05:00+0000",
		"extra_data": '{"currency": "VND", "new_value": 16500000, "transaction_id": "%s"}' % MA}), "act_890000000000001")
	la("một hồ sơ", frappe.db.count(M.DT, {"ma_gd": MA}), 1)
	la("một tệp", frappe.db.count("File", {"attached_to_doctype": M.DT, "attached_to_name": ten}), 1)
	d.reload()
	la("nguồn cộng", d.nguon, M.NGUON_THU + ", " + M.NGUON_API)
	la("tài khoản điền thêm", d.tai_khoan_qc, "act_890000000000001")
	# Nhật ký báo số tiền khác thư: giữ số cũ, ghi cảnh báo cho kế toán.
	M._ghi_lan({"ma_gd": MA, "so_tien": 15000000, "tien_te": "VND", "nguon": M.NGUON_API})
	d.reload()
	la("giữ số tiền thư", int(d.so_tien), 16500000)
	dung("cảnh báo lệch", "khác nhau" in (d.canh_bao or ""))


@ca("v890 Marketing gửi, kế toán duyệt hay trả lại: không sinh bút toán, không nhảy bước")
@_pham_vi
def _luong():
	with _TheGia() as tg:
		hoa_don_thu.xu_ly_thu(_thu(MA2, "2.000.000 ₫"), "890002")
		ten = _ten(MA2)
		dung("có hồ sơ", bool(ten))
		if not ten:
			return
		_DA_TAO.append((M.DT, ten))
		je, gl = _dem("Journal Entry"), _dem("GL Entry")
		# v925 (anh Việt 21/12/2026): kế toán duyệt được ngay từ Chưa lập khi máy đã soát (ca riêng
		# trong thu_meta_tru_the_890 tầng khung); ở đây đi đường Marketing gửi rồi kế toán quyết.
		la("gửi", M.lap_ho_so(ten, "Chiến dịch thử 890")["trang_thai"], M.TT_CHO)
		d = frappe.get_doc(M.DT, ten)
		la("người lập", d.nguoi_lap, frappe.session.user)
		la("ghi chú", d.ghi_chu, "Chiến dịch thử 890")
		try:
			M.tra_lai(ten, "")
			dung("trả lại phải có lý do", False)
		except frappe.ValidationError:
			pass
		la("trả lại", M.tra_lai(ten, "Thiếu biên lai PDF")["trang_thai"], M.TT_TRA)
		la("gửi lại", M.lap_ho_so(ten)["trang_thai"], M.TT_CHO)
		d.reload()
		la("gửi lại giữ ghi chú cũ", d.ghi_chu, "Chiến dịch thử 890")
		la("gửi lại xoá lý do trả", d.ly_do_tra or "", "")
		la("duyệt", M.duyet(ten)["trang_thai"], M.TT_DUYET)
		try:
			M.tra_lai(ten, "muộn")
			dung("đã duyệt thì không trả lại", False)
		except frappe.ValidationError:
			pass
		la("không sinh Journal Entry", _dem("Journal Entry"), je)
		la("không sinh GL Entry", _dem("GL Entry"), gl)
		dung("lập, duyệt chỉ đọc giao dịch thẻ giả của ca", bool(tg.goi))


@ca("v890 Việc cần làm và màn danh sách thấy đúng hồ sơ của ca")
@_pham_vi
def _viec_va_man():
	hoa_don_thu.xu_ly_thu(_thu(MA), "890003")
	ten = _ten(MA)
	if not ten:
		dung("có hồ sơ", False)
		return
	_DA_TAO.append((M.DT, ten))
	v = [x for x in M.viec({"Marketing"}) if x["ma"] == ten]
	# v925: thư đã đính biên lai nên Marketing không còn việc; hồ sơ chỉ chờ sao kê thẻ thì chưa ai phải làm.
	la("Marketing không có việc khi biên lai đã tự đính", len(v), 0)
	la("kế toán chưa thấy", [x for x in M.viec({"Accounts Manager"}) if x["ma"] == ten], [])
	with _TheGia():
		M.lap_ho_so(ten)
		la("máy soát đủ: kế toán thấy việc duyệt", len([x for x in M.viec({"Accounts Manager"}) if x["ma"] == ten]), 1)
	la("Marketing đã gửi mà chưa thấy sao kê thẻ: kế toán thấy việc xem", len([x for x in M.viec({"Accounts Manager"}) if x["ma"] == ten]), 1)
	with _TheGia():
		ds = M.danh_sach("2026-12-01", "2026-12-31")
		x = M.xem(ten)
	r = [x for x in ds["rows"] if x["name"] == ten]
	la("màn có dòng của ca", len(r), 1)
	la("khớp giao dịch thẻ giả theo số tham chiếu", r and r[0]["khoa_the"], "the890:1")
	la("chữ sao kê thẻ", r and r[0]["the_khop"], "Khớp sao kê thẻ 17/12")
	dung("đường mở Meta theo tài khoản", "asset_id=" in x["link_meta"])


@ca("v890 Codex #850: khoá tạm của nhật ký và ID thật của thư cùng một lần trừ tiền thành MỘT hồ sơ, theo cả hai thứ tự")
@_pham_vi
def _hop_nhat():
	ma3, ma4 = "89000000000000005-89000000000000006", "89000000000000007-89000000000000008"
	nk = lambda tien, gio: M.doc_hoat_dong({"event_type": "ad_account_billing_charge", "event_time": gio,
		"extra_data": '{"currency": "VND", "new_value": %d}' % tien}, "act_890000000000001")
	# Nhật ký (khoá tạm) tới trước, thư (ID thật) tới sau.
	t1, moi = M._ghi_lan(nk(8912345, "2026-12-15T03:00:00+0000"), "act_890000000000001")
	dung("tạo hồ sơ tạm", moi and M.la_ma_tam(frappe.db.get_value(M.DT, t1, "ma_gd")))
	_DA_TAO.append((M.DT, t1))
	hoa_don_thu.xu_ly_thu(_thu(ma3, "8.912.345 ₫"), "890004")
	la("thư bổ sung vào hồ sơ tạm", _ten(ma3), t1)
	d = frappe.get_doc(M.DT, t1)
	dung("giữ khoá tạm", M.la_ma_tam(d.ma_tam))
	dung("biên lai đính vào hồ sơ tạm", bool(d.bien_lai))
	# Lượt mỗi giờ đọc lại đúng sự kiện: vẫn một hồ sơ.
	t1b, moi = M._ghi_lan(nk(8912345, "2026-12-15T03:00:00+0000"), "act_890000000000001")
	la("đọc lại khoá tạm về đúng hồ sơ", (t1b, moi), (t1, False))
	# Thư (ID thật) tới trước, nhật ký (khoá tạm) tới sau.
	hoa_don_thu.xu_ly_thu(_thu(ma4, "7.123.456 ₫"), "890005")
	t2 = _ten(ma4)
	_DA_TAO.append((M.DT, t2))
	t2b, moi = M._ghi_lan(nk(7123456, "2026-12-16T07:05:00+0000"), "act_890000000000001")
	la("nhật ký bổ sung vào hồ sơ của thư", (t2b, moi), (t2, False))
	t2c, moi = M._ghi_lan(nk(7123456, "2026-12-16T07:05:00+0000"), "act_890000000000001")
	la("đọc lại lần nữa vẫn đúng hồ sơ", (t2c, moi), (t2, False))
	la("đúng hai hồ sơ", frappe.db.count(M.DT, {"name": ["in", [t1, t2]]}), 2)
	la("không có hồ sơ thừa cùng tiền (chỉ đếm tài khoản giả của ca)",
		frappe.db.count(M.DT, {"so_tien": ["in", [8912345, 7123456]], "tai_khoan_qc": "act_890000000000001"}), 2)


@ca("v890 Codex #850: đọc bù từ ngày bắt đầu theo từng tài khoản, kể cả khi thư đã tạo hồ sơ trước; tài khoản lỗi lượt sau vẫn bù")
@_pham_vi
def _doc_bu():
	from vagabond import quang_cao_meta as Q

	hoa_don_thu.xu_ly_thu(_thu(MA2, "2.000.000 ₫"), "890006")
	ten = _ten(MA2)
	if ten:
		_DA_TAO.append((M.DT, ten))
	ta, tb = "act_890000000000011", "act_890000000000012"
	goi = []
	loi = {"b": 1}

	def doc(tk, ma, phien, tu, den):
		goi.append((tk, str(tu)))
		if tk == tb and loi["b"]:
			raise Q.LoiMeta(Q.LOI_DU_LIEU, "giả lỗi")
		return []
	cu = (Q._cau_hinh, Q._ma, Q._phien_ban, M.doc_nhat_ky, frappe.db.commit, frappe.db.rollback, frappe.log_error)
	Q._cau_hinh = lambda: ({"bat": 1, "tai_khoan": [ta, tb], "tu_ngay": "2026-06-01"}, None)
	Q._ma = lambda: "ma-gia"
	Q._phien_ban = lambda: "v25.0"
	M.doc_nhat_ky = doc
	# Không chốt giao dịch trong ca: mọi ghi lùi về điểm lưu của nen.py.
	frappe.db.commit = lambda *a, **k: None
	frappe.db.rollback = lambda *a, **k: None
	frappe.log_error = lambda *a, **k: None
	try:
		M.dong_bo()
		la("lượt đầu: cả hai đọc từ ngày bắt đầu dù đã có hồ sơ", goi, [(ta, "2026-06-01"), (tb, "2026-06-01")])
		goi[:] = []
		loi["b"] = 0
		M.dong_bo()
		dung("lượt sau: tài khoản đã bù chỉ đọc gần đây", goi[0][0] == ta and goi[0][1] > "2026-06-01")
		la("lượt sau: tài khoản lỗi vẫn bù", goi[1], (tb, "2026-06-01"))
	finally:
		Q._cau_hinh, Q._ma, Q._phien_ban, M.doc_nhat_ky, frappe.db.commit, frappe.db.rollback, frappe.log_error = cu


@ca("v890 Codex #850: hai tài khoản trừ cùng giờ cùng tiền, không có ID thật: hai hồ sơ, kể cả khi hồ sơ đầu đã nhận ID thật từ thư")
@_pham_vi
def _hai_tai_khoan():
	ma5 = "89000000000000009-89000000000000010"
	gio = "2026-12-14T02:00:00+0000"
	nk = lambda tk: M.doc_hoat_dong({"event_type": "ad_account_billing_charge", "event_time": gio,
		"extra_data": '{"currency": "VND", "new_value": 6543210}'}, tk)
	t1, _ = M._ghi_lan(nk("act_890000000000001"), "act_890000000000001")
	_DA_TAO.append((M.DT, t1))
	thu = _thu(ma5, "6.543.210 ₫")
	thu["gui_goc"] = "Mon, 14 Dec 2026 02:05:00 +0000"
	hoa_don_thu.xu_ly_thu(thu, "890007")
	la("thư nhận vào hồ sơ tài khoản 1", _ten(ma5), t1)
	t2, moi = M._ghi_lan(nk("act_890000000000013"), "act_890000000000013")
	_DA_TAO.append((M.DT, t2))
	dung("tài khoản 2 có hồ sơ riêng", moi and t2 != t1)
	la("hồ sơ 2 đúng tài khoản", frappe.db.get_value(M.DT, t2, "tai_khoan_qc"), "act_890000000000013")
	t1b, moi = M._ghi_lan(nk("act_890000000000001"), "act_890000000000001")
	la("đọc lại tài khoản 1 về đúng hồ sơ đã nhận ID thật", (t1b, moi), (t1, False))
	t2b, moi = M._ghi_lan(nk("act_890000000000013"), "act_890000000000013")
	la("đọc lại tài khoản 2 về đúng hồ sơ của nó", (t2b, moi), (t2, False))
