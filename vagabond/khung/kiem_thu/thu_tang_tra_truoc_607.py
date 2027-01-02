# -*- coding: utf-8 -*-
"""Kiểm thử v607: lý do tặng chọn sẵn, một nút lưu đơn tặng, số dư khách trả trước.

Ca gốc 20/10/2026:
  * Đơn #95631: cửa hàng chọn Hàng tặng, gõ lý do, bấm "Lưu phương thức thanh
    toán". Nút đó chỉ lưu phương thức, lý do mất, giám đốc bấm Duyệt thì bật
    "Không duyệt được". Các ca dưới chốt: mọi cửa lưu phương thức gặp đơn Hàng
    tặng thiếu lý do thì DỪNG, và cửa mới luu_tang lưu tất cả hoặc không gì.
  * Khách trả trước 50 triệu rồi trừ dần, các đơn bị ghi nhầm Hàng tặng. Các
    ca dưới chốt phép chia, phép cấn cũ trước, phép tính số dư, và hai hook.

Không ca nào ở đây import ban_hang (kéo requests, CI tay không không có).
Hàm của ban_hang được nạp riêng bằng cây cú pháp, cùng cách thu_su_co_290.
"""

import ast
import sys
import types
from pathlib import Path
from types import SimpleNamespace as NS
from unittest.mock import patch

from vagabond.khung.kiem_thu.nen import ca, dung, la
from vagabond import hang_tang as ht
from vagabond import tra_truoc_khach as tk
from vagabond import pt_thanh_toan, thu_tien, xuat_khong_chan

GOC = Path(__file__).resolve().parents[2]


class D(dict):
	__getattr__ = dict.get

	def __setattr__(self, k, v):
		self[k] = v


class Chan(Exception):
	pass


def _nem(msg, *a, **k):
	raise Chan(msg)


def nap(tep, ten, g):
	cay = ast.parse((GOC / tep).read_text(encoding="utf-8"))
	ham = next(n for n in cay.body if isinstance(n, ast.FunctionDef) and n.name == ten)
	ham.decorator_list = []
	g.setdefault("xuat_khong_chan", xuat_khong_chan)  # v1394
	exec(compile(ast.Module(body=[ham], type_ignores=[]), tep, "exec"), g)
	return g[ten]


# ------------------------------------------------------- A. lý do chọn sẵn


@ca("v607 lý do tặng: bảng chọn sẵn đúng danh sách anh Việt duyệt, mỗi loại có lý do")
def _():
	la("mười tám lý do", len(ht.LY_DO_SAN), 18)
	ma = [r[0] for r in ht.LY_DO_SAN]
	la("mã không trùng", len(set(ma)), len(ma))
	for m, lo, nhan, can in ht.LY_DO_SAN:
		dung("%s thuộc loại có thật" % m, lo in ht.NHAN_LOAI)
		dung("%s cần thêm hợp lệ" % m, can in ("", "nguoi", "kol", "doi_tac", "tay"))
		dung("%s có nhãn tiếng Việt" % m, len(nhan) >= 4)
	for k, _t in ht.LOAI_TANG:
		dung("loại %s có ít nhất một lý do" % k, any(r[1] == k for r in ht.LY_DO_SAN))
		dung("loại %s có chip" % k, k in ht.CHIP_LOAI)
	la("đền bù cần người nhận", sorted({r[3] for r in ht.LY_DO_SAN if r[1] == "den_bu"}), ["nguoi"])
	la("chỉ K2 gõ tay", [r[0] for r in ht.LY_DO_SAN if r[3] == "tay"], ["K2"])
	la("không cần thêm gì", sorted(r[0] for r in ht.LY_DO_SAN if not r[3]), ["K1", "N1"])


@ca("v607 lý do tặng: bảng của bộ kiểm hành vi trùng tuyệt đối bảng máy chủ")
def _():
	src = (GOC / "khung" / "kiem_thu" / "hanh_vi" / "tang_tra_truoc_607.js").read_text(encoding="utf-8")
	for m, lo, nhan, can in ht.LY_DO_SAN:
		dung("bộ kiểm có dòng %s" % m, "['%s', '%s', '%s', '%s']" % (m, lo, nhan, can) in src)


@ca("v607 soan_ly_do: ghép nhãn với người nhận, chặn thiếu, không nhận mã lạ")
def _():
	la("V1 có người nhận", ht.soan_ly_do("V1", "Nguyễn Hoàng Việt"),
		("vip", "Tặng sinh nhật khách: Nguyễn Hoàng Việt", ""))
	la("gom khoảng trắng", ht.soan_ly_do("v1", "  Chị   Mai ")[1], "Tặng sinh nhật khách: Chị Mai")
	lo, ly, loi = ht.soan_ly_do("V1", "")
	la("thiếu người nhận thì không có câu lưu", ly, "")
	dung("câu lỗi nói rõ người nhận", "người nhận" in loi)
	la("N1 không cần thêm", ht.soan_ly_do("N1", ""), ("noi_bo", "Thử món, kiểm mẻ", ""))
	la("K1 không cần thêm", ht.soan_ly_do("K1", None)[1:], ("Từ thiện, cúng dường", ""))
	dung("K2 gõ chín ký tự bị chặn", ht.soan_ly_do("K2", "123456789")[2])
	la("K2 đủ mười ký tự", ht.soan_ly_do("K2", "Tặng chủ nhà")[:2], ("khac", "Khác: Tặng chủ nhà"))
	dung("mã lạ bị chặn", ht.soan_ly_do("Z9", "x")[2])
	dung("mã rỗng bị chặn", ht.soan_ly_do("", "x")[2])
	for m, lo, nhan, can in ht.LY_DO_SAN:
		them = "Tặng chủ nhà mặt bằng" if can else ""
		l2, ly2, loi2 = ht.soan_ly_do(m, them)
		la("%s hợp lệ" % m, loi2, "")
		la("%s không còn thiếu gì theo luật cũ" % m,
			ht.thieu_gi({"vgb_pt_thanh_toan": ht.PT_TANG, "vgb_tang_loai": l2, "vgb_tang_ly_do": ly2}), [])


@ca("v607 thieu_khi_dat_tang: chỉ xét đơn Hàng tặng, chỉ xét loại và lý do")
def _():
	la("Hàng tặng trống", ht.thieu_khi_dat_tang({"vgb_pt_thanh_toan": ht.PT_TANG}), ["ly_do", "loai"])
	la("đơn tiền mặt không xét", ht.thieu_khi_dat_tang({"vgb_pt_thanh_toan": "Tiền mặt"}), [])
	la("đủ thì không thiếu", ht.thieu_khi_dat_tang({"vgb_pt_thanh_toan": ht.PT_TANG,
		"vgb_tang_loai": "den_bu", "vgb_tang_ly_do": "Bánh hỏng, sai mẫu: Chị Mai"}), [])


@ca("v607 nguoi_dat_tang: người đổi sang Hàng tặng gần nhất, không có thì người lập")
def _():
	ls = [
		{"owner": "b@x", "data": {"changed": [["vgb_ghi_chu", "", "x"]]}},
		{"owner": "a@x", "data": {"changed": [["vgb_pt_thanh_toan", "Tiền mặt", "Hàng tặng"]]}},
	]
	la("lấy người đổi phương thức", ht.nguoi_dat_tang(ls, "chu@x"), "a@x")
	la("không có lượt đổi thì người lập", ht.nguoi_dat_tang(ls[:1], "chu@x"), "chu@x")


def _don_si(**o):
	d = D(name="SI-95631", docstatus=0, vgb_huy=0, custom_nguon="Pancake", vgb_pt_thanh_toan="Tiền mặt",
		vgb_tang_duyet="", flags=NS(), grand_total=750000)
	d.update(o)
	d.luu = []
	d.save = lambda **k: d.luu.append(dict(d))
	d.get = lambda k, mac=None: dict.get(d, k, mac)
	return d


def _goi_luu_tang(d, anh_cu=(), **kw):
	# Ảnh đính được phải hiện ra ở `_anh_cua_to` như File thật, vì từ vòng 2
	# (Codex #493 P1) `luu_tang` đếm lại ảnh SAU khi đính. Bản giả cũ trả danh
	# sách cố định nên ca "ảnh gửi kèm thì lưu" đỏ dù code đúng.
	dinh = []
	co = list(anh_cu)

	def _dinh(n, a):
		dinh.append(a)
		co.extend({"url": "/f/%s" % x.get("ten")} for x in a)
		return len(a)
	fr = NS(get_doc=lambda *a: d, throw=_nem, parse_json=lambda s: __import__("json").loads(s),
		db=NS(commit=lambda: None))
	bh = types.ModuleType("vagabond.ban_hang")
	bh._kiem_pt = lambda pt, nguon: pt
	with patch.object(ht, "frappe", fr), patch.object(ht, "_quyen", lambda: None), \
			patch.object(ht, "_anh_cua_to", lambda n: list(co)), \
			patch.object(ht, "_dinh_anh", _dinh), \
			patch.object(ht, "_xin_ql", lambda *a: None), \
			patch.dict(sys.modules, {"vagabond.ban_hang": bh}):
		# v838: bậc quản lý tại quầy có ca riêng (thu_tang_quan_ly_838); ở đây giữ nguyên trạng thái.
		return ht.luu_tang("SI-95631", **kw), dinh


@ca("v607 luu_tang: một lần lưu cả phương thức, loại, lý do, mã lý do")
def _():
	d = _don_si()
	kq, _dinh = _goi_luu_tang(d, ma_ly_do="V1", them="Chị Mai", ghi_chu="ghi chú")
	la("lưu đúng một lần", len(d.luu), 1)
	s = d.luu[0]
	la("bốn ô cùng một lần lưu",
		[s["vgb_pt_thanh_toan"], s["vgb_tang_loai"], s["vgb_tang_ly_do"], s["vgb_tang_ma_ly_do"], s["vgb_ghi_chu"]],
		["Hàng tặng", "vip", "Tặng sinh nhật khách: Chị Mai", "V1", "ghi chú"])
	la("không còn thiếu", kq["thieu"], [])


@ca("v607 luu_tang: thiếu thì KHÔNG lưu gì, kể cả phương thức")
def _():
	for kw, tim in (({"ma_ly_do": "V1", "them": ""}, "người nhận"),
			({"ma_ly_do": "", "them": "x"}, "lý do"),
			({"ma_ly_do": "K2", "them": "ngắn"}, "10 ký tự")):
		d = _don_si()
		try:
			_goi_luu_tang(d, **kw)
		except Chan as e:
			dung("câu lỗi nói rõ %s" % tim, tim in str(e))
		else:
			dung("phải chặn %r" % kw, False)
		la("không lưu %r" % kw, d.luu, [])
		la("phương thức giữ nguyên %r" % kw, d.vgb_pt_thanh_toan, "Tiền mặt")


@ca("v607 luu_tang: đền bù phải có ảnh, ảnh cũ trên đơn hay ảnh gửi kèm đều được")
def _():
	d = _don_si()
	try:
		_goi_luu_tang(d, ma_ly_do="D3", them="Chị Mai")
	except Chan as e:
		dung("báo thiếu ảnh", "ẢNH" in str(e))
	else:
		dung("phải chặn đền bù không ảnh", False)
	la("không lưu", d.luu, [])
	d = _don_si()
	_goi_luu_tang(d, anh_cu=[{"url": "/a.jpg"}], ma_ly_do="D3", them="Chị Mai")
	la("có ảnh cũ thì lưu", len(d.luu), 1)
	d = _don_si()
	_kq, dinh = _goi_luu_tang(d, ma_ly_do="D3", them="Chị Mai",
		anh='[{"ten": "banh.jpg", "noi_dung": "data:image/jpeg;base64,AAA"}]')
	la("ảnh gửi kèm thì lưu và đính", (len(d.luu), len(dinh)), (1, 1))


@ca("v607 luu_tang: đơn bị từ chối lưu lại là xin duyệt mới; đơn đã ghi sổ không đụng")
def _():
	d = _don_si(vgb_tang_duyet=ht.TT_TU_CHOI, vgb_tang_y_kien="thiếu", vgb_tang_dau_van="x")
	_goi_luu_tang(d, ma_ly_do="N1")
	la("về Chờ duyệt, xoá ý kiến cũ", [d.vgb_tang_duyet, d.vgb_tang_y_kien, d.vgb_tang_dau_van], [ht.TT_CHO, "", ""])
	d = _don_si(docstatus=1)
	try:
		_goi_luu_tang(d, ma_ly_do="N1")
	except Chan:
		pass
	else:
		dung("đơn đã ghi sổ phải chặn", False)
	la("không lưu đơn đã ghi sổ", d.luu, [])


def _g_ban_hang(d, ghi):
	"""Bộ toàn cục tối thiểu để chạy THẬT bốn cửa lưu phương thức của ban_hang."""
	g = dict(
		frappe=NS(throw=_nem, db=NS(commit=lambda: ghi.append("commit"),
			get_value=lambda *a, **k: d, set_value=lambda *a, **k: ghi.append("set")),
			get_doc=lambda *a: d),
		cua_tinh_tien=types.SimpleNamespace(kiem=lambda *a, **k: None, kiem_bill=lambda *a, **k: None, ma_quay=lambda q: q), _kiem_quyen_ban=lambda: None, _kiem_quyen_doc_luu_don=lambda: None,
		_pos_lay=lambda n: d, _kiem_pt=lambda p, n: p,
		quyen_quay=NS(them_giam_gia=lambda *a: False),
		luat_thanh_toan=NS(ma_can_ghi=lambda *a: ""),
		_chuan_ma_tham_chieu=lambda *a, **k: "", _kiem_trung_ma=lambda *a, **k: None,
		_nan_pt_tai_cho=lambda si: None, _giam_tu_diem=lambda si: 0, _giam_rieng=lambda si: 0,
		_chuan_bi_ghi_so=lambda *a, **k: None,
		# Như frappe.utils.cint: None, chuỗi rỗng ra 0 (vòng 5 gọi cint(doi_pt)).
		flt=float, cint=lambda x: int(float(x or 0)),
	)
	# Hàng rào THẬT của ban_hang, không phải bản giả: ca kiểm phải chạy đúng
	# cái cửa hàng chặn ngoài site.
	nap("ban_hang.py", "_chan_tang_thieu", g)
	nap("ban_hang.py", "_la_so_du", g)
	return g


@ca("v607 ca #95631: nút Lưu phương thức (pos_chot) gặp Hàng tặng thiếu lý do thì dừng, không lưu")
def _():
	for ten, goi in (
		("pos_chot", lambda f: f("SI-95631", pt="Hàng tặng")),
		("pos_luu_don", lambda f: f("SI-95631", pt="Hàng tặng")),
		("luu_thanh_toan", lambda f: f("SI-95631", pt="Hàng tặng")),
	):
		ghi = []
		d = _don_si()
		d.save = lambda **k: ghi.append("save")
		g = _g_ban_hang(d, ghi)
		f = nap("ban_hang.py", ten, g)
		try:
			goi(f)
		except Chan as e:
			dung("%s chỉ đúng nút cần bấm" % ten, "Lưu và gửi giám đốc duyệt" in str(e))
		else:
			dung("%s phải chặn" % ten, False)
		la("%s không lưu, không commit" % ten, ghi, [])


@ca("v607 ca #95631: đơn Hàng tặng ĐÃ có lý do thì các cửa cũ vẫn lưu bình thường")
def _():
	for ten in ("pos_chot", "pos_luu_don", "luu_thanh_toan"):
		ghi = []
		d = _don_si(vgb_tang_loai="vip", vgb_tang_ly_do="Tặng sinh nhật khách: Chị Mai")
		d.save = lambda **k: ghi.append("save")
		f = nap("ban_hang.py", ten, _g_ban_hang(d, ghi))
		f("SI-95631", pt="Hàng tặng")
		dung("%s lưu" % ten, "save" in ghi)
	ghi = []
	d = _don_si()
	d.save = lambda **k: ghi.append("save")
	nap("ban_hang.py", "pos_chot", _g_ban_hang(d, ghi))("SI-95631", pt="Tiền mặt")
	dung("phương thức khác không bị chặn", "save" in ghi)


# --------------------------------------------------- B. số dư trả trước


@ca("v607 số dư: phương thức mới khai đúng nhóm tiền về ngày khác, không sinh phiếu thu")
def _():
	d = [x for x in pt_thanh_toan.MAC_DINH if x["ten"] == tk.PT_SO_DU]
	la("có đúng một dòng", len(d), 1)
	la("nhóm tiền về ngày khác", d[0]["tien_ve"], pt_thanh_toan.TIEN_NGAY_KHAC)
	la("hiện ở quầy và online", (d[0]["quay"], d[0]["online"]), (1, 1))
	dung("tên bị khoá", tk.PT_SO_DU in pt_thanh_toan.TEN_KHOA)
	dung("không sinh phiếu thu", thu_tien.khong_sinh_phieu(tk.PT_SO_DU))
	dung("không phải công nợ", not thu_tien.la_cong_no(tk.PT_SO_DU))
	dung("khác tên với Trả trước của đặt bánh", tk.PT_SO_DU != "Trả trước")


@ca("v607 số dư: phần trả bằng số dư theo bảng dòng hoặc theo phương thức chính")
def _():
	la("cả đơn", tk.phan_tra_truoc(tk.PT_SO_DU, [], 1250000), 1250000.0)
	la("phương thức khác", tk.phan_tra_truoc("Tiền mặt", [], 1250000), 0.0)
	dong = [{"pt": tk.PT_SO_DU, "so_tien": 300000}, {"pt": "Chuyển khoản", "so_tien": 950000}]
	la("chỉ dòng số dư", tk.phan_tra_truoc("Chuyển khoản", dong, 1250000), 300000.0)
	la("bảng dòng thắng phương thức chính", tk.phan_tra_truoc(tk.PT_SO_DU, [{"pt": "Tiền mặt", "so_tien": 1}], 1), 0.0)


@ca("v607 số dư: cấn khoản nạp cũ trước, thiếu thì báo đúng số thiếu")
def _():
	nguon = [{"loai": "PE", "ten": "B", "con": 300000, "ngay": "2026-10-02"},
		{"loai": "JE", "ten": "A", "con": 500000, "ngay": "2026-09-12"},
		{"loai": "PE", "ten": "C", "con": 0, "ngay": "2026-09-01"}]
	la("cũ trước, bỏ khoản hết tiền", tk.phan_bo(600000, nguon),
		([{"loai": "JE", "ten": "A", "so": 500000.0}, {"loai": "PE", "ten": "B", "so": 100000.0}], 0.0))
	la("thiếu", tk.phan_bo(900000, nguon)[1], 100000.0)
	la("không cần gì", tk.phan_bo(0, nguon), ([], 0.0))


@ca("v607 số dư: dùng được = chưa cấn trừ giữ chỗ; tạm tính thêm phiếu chờ ghi sổ")
def _():
	nap_ = [{"docstatus": 1, "tong": 50000000, "con": 48987500}, {"docstatus": 0, "tong": 2000000, "con": 2000000}]
	s = tk.tong_so(nap_, 1012500)
	la("bảng số", [s["da_nap"], s["da_tru"], s["con_chua_can"], s["cho_ghi_so"], s["giu_cho"], s["kha_dung"], s["kha_dung_tam"]],
		[50000000, 1012500, 48987500, 2000000, 1012500, 47975000, 49975000])
	la("không âm", tk.tong_so([], 5)["kha_dung"], 0.0)


@ca("v607 số dư: chia đơn khi thiếu, bắt chọn phương thức phần còn lại")
def _():
	la("đủ", tk.chia_don(1250000, 5000000, ""), ([{"pt": tk.PT_SO_DU, "so_tien": 1250000.0}], ""))
	la("thiếu có chọn", tk.chia_don(1250000, 300000, "Chuyển khoản")[0],
		[{"pt": tk.PT_SO_DU, "so_tien": 300000.0}, {"pt": "Chuyển khoản", "so_tien": 950000.0}])
	dung("thiếu không chọn thì lỗi", tk.chia_don(1250000, 300000, "")[1])
	dung("không cho phần còn lại cũng là số dư", tk.chia_don(1250000, 300000, tk.PT_SO_DU)[1])
	dung("hết số dư thì lỗi", tk.chia_don(1250000, 0, "Tiền mặt")[1])


@ca("v607 nạp: bắt ảnh với nguồn qua tài khoản, bắt quầy với tiền mặt và thẻ")
def _():
	la("chuyển khoản không ảnh", bool(tk.kiem_nap(1000000, "ck_cty", 0, "")), True)
	la("chuyển khoản có ảnh", tk.kiem_nap(1000000, "ck_cty", 1, ""), "")
	la("tiền mặt không quầy", bool(tk.kiem_nap(1000000, "tien_mat", 0, "")), True)
	la("tiền mặt có quầy", tk.kiem_nap(1000000, "tien_mat", 0, "TCV"), "")
	la("thẻ cần ảnh bill và quầy", [bool(tk.kiem_nap(1000000, "the_payoo", 0, "TCV")),
		bool(tk.kiem_nap(1000000, "the_payoo", 1, "")), tk.kiem_nap(1000000, "the_payoo", 1, "TCV")], [True, True, ""])
	la("Giám đốc thu hộ cần ảnh", bool(tk.kiem_nap(50000000, "gd_thu_ho", 0, "")), True)
	la("số tiền quá nhỏ", bool(tk.kiem_nap(5000, "tien_mat", 0, "TCV")), True)
	la("nguồn lạ", bool(tk.kiem_nap(1000000, "zzz", 1, "TCV")), True)


def _si_tt(**o):
	d = D(name="SI-1", docstatus=0, vgb_huy=0, customer="KL040476", customer_name="Mỹ Dung",
		vgb_pt_thanh_toan=tk.PT_SO_DU, grand_total=1250000, vgb_thanh_toan_nhieu=[], posting_date="2026-10-20")
	d.update(o)
	d.get = lambda k, mac=None: dict.get(d, k, mac)
	return d


@ca("v607 hook lưu: chặn khách lẻ và chặn thiếu số dư, bỏ qua lượt lưu lại không đổi gì")
def _():
	kh = types.ModuleType("vagabond.khach_hang")
	kh.la_khach_gop = lambda c: str(c).startswith("Khách lẻ")
	fr = NS(throw=_nem)

	def chay(d, so_du, cu=None):
		d.get_doc_before_save = lambda: cu
		with patch.object(tk, "frappe", fr), patch.object(tk, "so_du_khach", lambda k, tru=None, cty=None: so_du), \
				patch.dict(sys.modules, {"vagabond.khach_hang": kh}):
			tk.kiem_khi_luu(d)

	du = tk.tong_so([{"docstatus": 1, "tong": 5000000, "con": 5000000}], 0)
	chay(_si_tt(), du)
	for d, tim in ((_si_tt(customer="Khách lẻ Online"), "đúng khách"),
			(_si_tt(grand_total=9000000), "chỉ còn")):
		try:
			chay(d, du)
		except Chan as e:
			dung("chặn: %s" % tim, tim in str(e))
		else:
			dung("phải chặn: %s" % tim, False)
	# Nhịp đồng bộ lưu lại đơn không đổi gì: KHÔNG chặn dù số dư đã hết.
	cu = _si_tt(grand_total=9000000)
	chay(_si_tt(grand_total=9000000), tk.tong_so([], 0), cu=cu)
	# Đơn không trả bằng số dư: không đụng gì.
	chay(_si_tt(vgb_pt_thanh_toan="Tiền mặt", customer="Khách lẻ Online"), tk.tong_so([], 0))


@ca("v607 hook ghi sổ: chỉ cấn phiếu nạp mang cờ, cũ trước, đủ số; thiếu thì chặn")
def _():
	adv = [
		D(reference_type="Payment Entry", reference_name="PE-COC", reference_row=None, amount=900000, paid_to="131"),
		D(reference_type="Payment Entry", reference_name="PE-NAP2", reference_row=None, amount=800000, paid_to="131"),
		D(reference_type="Journal Entry", reference_name="JE-NAP1", reference_row="r1", amount=500000),
	]
	ngay = {"PE-COC": "2026-09-01", "PE-NAP2": "2026-10-02", "JE-NAP1": "2026-09-12"}
	nap_ = [{"loai": "Payment Entry", "name": "PE-NAP2", "docstatus": 1},
		{"loai": "Journal Entry", "name": "JE-NAP1", "docstatus": 1},
		{"loai": "Payment Entry", "name": "PE-CHO", "docstatus": 0}]
	fr = NS(throw=_nem, db=NS(get_value=lambda dt, n, f: ngay[n]))

	def chay(d):
		d.get_advance_entries = lambda include_unallocated=True: adv
		d.advances = []
		d.set = lambda k, v: d.__setitem__(k, list(v))
		d.append = lambda k, v: d[k].append(v)
		d.tinh = 0
		d.calculate_taxes_and_totals = lambda: d.__setitem__("tinh", d.tinh + 1)
		with patch.object(tk, "frappe", fr), patch.object(tk, "cac_phieu_nap", lambda k, cty=None: nap_), \
				patch.object(tk, "so_du_khach", lambda k, tru=None, cty=None: tk.tong_so([], 0)), \
				patch.object(tk, "_hoan", lambda *a, **k: ({}, {})):
			tk.can_tru_khi_ghi_so(d)
		return d

	d = chay(_si_tt())
	la("cấn JE cũ trước rồi PE, bỏ phiếu cọc không mang cờ",
		[(a["reference_name"], a["allocated_amount"]) for a in d.advances],
		[("JE-NAP1", 500000.0), ("PE-NAP2", 750000.0)])
	la("tính lại tổng một lần", d.tinh, 1)
	try:
		chay(_si_tt(grand_total=2000000))
	except Chan as e:
		dung("báo thiếu", "Chưa đủ" in str(e) or "cần trừ" in str(e))
	else:
		dung("thiếu phải chặn", False)
	d = chay(_si_tt(vgb_pt_thanh_toan="Tiền mặt"))
	la("đơn không trả bằng số dư thì không đụng", (d.advances, d.tinh), ([], 0))


@ca("v607 chốt ca: tiền nạp tại quầy vào két, tính cả phiếu chờ ghi sổ")
def _():
	loc = {}

	def ga(dt, filters=None, fields=None, limit_page_length=None):
		loc.update(filters)
		return [D(mode_of_payment="Tiền mặt", paid_amount=2000000), D(mode_of_payment="Tiền mặt", paid_amount=500000),
			D(mode_of_payment="Thẻ - Payoo", paid_amount=1000000)]

	with patch.object(tk, "frappe", NS(get_all=ga)):
		r = tk.thu_nap_tai_quay("tcv", "2026-10-20 07:00:00", "2026-10-20 22:00:00")
	la("cộng theo phương thức", r, {"Tiền mặt": 2500000.0, "Thẻ - Payoo": 1000000.0})
	la("lọc đúng quầy, cờ nạp, chưa huỷ", [loc["vgb_quay"], loc[tk.CO], loc["docstatus"]], ["TCV", 1, ["<", 2]])
	with patch.object(tk, "frappe", NS(get_all=ga)):
		la("không có quầy thì không đọc", tk.thu_nap_tai_quay("", "a", "b"), {})


@ca("v607 hook đăng ký đúng chỗ: kiểm khi lưu sau phương thức chính, cấn khi ghi sổ")
def _():
	from vagabond import hooks

	si = hooks.doc_events["Sales Invoice"]
	v = si["validate"]
	dung("có hook lưu", "vagabond.tra_truoc_khach.kiem_khi_luu" in v)
	dung("sau dat_pt_chinh", v.index("vagabond.tra_truoc_khach.kiem_khi_luu") > v.index("vagabond.thanh_toan_nhieu.dat_pt_chinh"))
	b = si["before_submit"]
	dung("có hook ghi sổ", "vagabond.tra_truoc_khach.can_tru_khi_ghi_so" in b)
	dung("sau kiểm dòng thanh toán", b.index("vagabond.tra_truoc_khach.can_tru_khi_ghi_so") > b.index("vagabond.thanh_toan_nhieu.kiem_truoc_ghi_so"))


# ------------------------------------------- Codex #493 P1: ảnh đính hỏng


MA_LAN_P1 = "0d6c1b9a-5e4f-4a3b-8c7d-6e5f4a3b2c1d"


def _goi_nap(nguon, so_dinh, anh='[{"ten": "ck.jpg", "noi_dung": "data:image/jpeg;base64,AAA"}]'):
	"""Chạy THẬT tao_phieu_nap, chỉ thay phần chạm Frappe; trả (lỗi, các lần commit)."""
	ghi = []

	class Phieu(D):
		def append(self, k, v):
			self.setdefault(k, []).append(v)

		def set(self, k, v):
			self[k] = v

	def moi(dt):
		p = Phieu(doctype=dt, name="NAP-1", flags=NS())
		p.insert = lambda **k: ghi.append("insert")
		p.setup_party_account_field = lambda: None
		p.set_missing_values = lambda: None
		return p

	fr = NS(throw=_nem, new_doc=moi, generate_hash=lambda length=6: "abc",
		parse_json=lambda s: __import__("json").loads(s),
		db=NS(exists=lambda *a: True, commit=lambda: ghi.append("commit"),
			get_value=lambda *a, **k: None, sql=lambda *a, **k: ((1,),)))
	kh = types.ModuleType("vagabond.khach_hang")
	kh.la_khach_gop = lambda c: False

	class Nang:
		def __enter__(self):
			return "nv@x"

		def __exit__(self, *a):
			return False

	from vagabond import thu_tien as tt_mod
	lib = types.ModuleType("vagabond.lib")
	lib.cfg = lambda: {"tk_gd_thu_ho": "1388 - GD"}
	pa = types.ModuleType("erpnext.accounts.party")
	pa.get_party_account = lambda *a: "131 - KH"
	with patch.object(tk, "frappe", fr), patch.object(tk, "_quyen", lambda: None), \
			patch.object(tk, "_cong_ty", lambda: "CTY"), patch.object(tk, "nowdate", lambda: "2026-10-20"), \
			patch.object(tk, "_dinh_tep", lambda dt, n, a: so_dinh), \
			patch.object(tt_mod, "nang_quyen_lap_phieu", Nang), patch.object(tt_mod, "_giu_chu", lambda *a: None), \
			patch.object(tt_mod, "tk_tien_thu", lambda c, p: ("1111 - TM", None)), \
			patch.dict(sys.modules, {"vagabond.khach_hang": kh, "vagabond.lib": lib, "erpnext.accounts.party": pa}):
		fr.db.exists = lambda *a: True
		tk.frappe.db.exists = lambda *a: True
		try:
			kq = tk.tao_phieu_nap("KL040476", 50000000, nguon, anh=anh, quay="TCV", ma_lan=MA_LAN_P1)
		except Chan as e:
			return str(e), ghi
	return kq, ghi


@ca("v607 Codex #493 P1: nạp bắt ảnh mà không đính được ảnh nào thì không commit, báo lập lại")
def _():
	# Từ vòng 3, tao_phieu_nap commit MỘT lần ngay sau khi lấy khoá mã lần gửi
	# (mở ảnh dữ liệu mới, chưa ghi gì). Điều cần chốt ở đây là không có
	# commit nào SAU khi đã insert phiếu.
	def sau_insert(ghi):
		return ghi[ghi.index("insert"):] if "insert" in ghi else []

	for nguon in ("ck_cty", "gd_thu_ho", "the_payoo"):
		kq, ghi = _goi_nap(nguon, 0)
		dung("%s báo lỗi" % nguon, isinstance(kq, str) and "Không đính được ảnh" in kq)
		dung("%s không commit sau khi insert" % nguon, "commit" not in sau_insert(ghi))
		kq, ghi = _goi_nap(nguon, 1)
		dung("%s đính được thì lập" % nguon, isinstance(kq, dict) and kq.get("ok") == 1)
		dung("%s đính được thì commit sau insert" % nguon, "commit" in sau_insert(ghi))
	kq, ghi = _goi_nap("tien_mat", 0, anh="")
	dung("tiền mặt không bắt ảnh vẫn lập", isinstance(kq, dict) and "commit" in sau_insert(ghi))


@ca("v607 Codex #493 P1: đơn đền bù gửi ảnh mà đính hỏng thì không commit")
def _():
	d = _don_si()
	ghi = []
	fr = NS(get_doc=lambda *a: d, throw=_nem, parse_json=lambda s: __import__("json").loads(s),
		db=NS(commit=lambda: ghi.append("commit")))
	bh = types.ModuleType("vagabond.ban_hang")
	bh._kiem_pt = lambda pt, nguon: pt
	with patch.object(ht, "frappe", fr), patch.object(ht, "_quyen", lambda: None), \
			patch.object(ht, "_anh_cua_to", lambda n: []), patch.object(ht, "_dinh_anh", lambda n, a: 0), \
			patch.object(ht, "_xin_ql", lambda *a: None), \
			patch.dict(sys.modules, {"vagabond.ban_hang": bh}):
		try:
			ht.luu_tang("SI-95631", ma_ly_do="D3", them="Chị Mai",
				anh='[{"ten": "banh.jpg", "noi_dung": "data:image/jpeg;base64,AAA"}]')
		except Chan as e:
			dung("báo không đính được ảnh", "Không đính được ảnh" in str(e))
		else:
			dung("phải chặn", False)
	la("không commit", ghi, [])


# ------------------------------------------- Codex #493 vòng 3 (SHA 52e319de1)


@ca("v607 Codex #493 vòng 3 công ty: phiếu nạp lập đúng công ty của hoá đơn app (Global Defaults), không theo mặc định người dùng")
def _():
	fr = NS(defaults=NS(get_user_default=lambda k: "CTY-NGUOI-DUNG"),
		db=NS(get_single_value=lambda dt, f: "CTY-CHUNG"))
	with patch.object(tk, "frappe", fr):
		cty = tk._cong_ty()
	ban = nap("ban_hang.py", "_cong_ty", {"frappe": fr})()
	la("phiếu nạp cùng công ty với hoá đơn app", cty, ban)


def _loc_khi_doc(goi_ham, dt_tra=None):
	"""Chạy THẬT hàm đọc số dư, chỉ ghi lại bộ lọc của từng lần get_all."""
	loc = {}

	def ga(dt, filters=None, fields=None, order_by=None, limit_page_length=None, pluck=None):
		loc.setdefault(dt, []).append(dict(filters or {}))
		return (dt_tra or {}).get(dt, [])

	fr = NS(get_all=ga, throw=_nem, db=NS(get_value=lambda *a, **k: None))
	with patch.object(tk, "frappe", fr):
		try:
			goi_ham()
		except Chan:
			pass  # đơn 1.000 đ mà không có phiếu nạp nào thì bị chặn; ca chỉ đọc bộ lọc.
	return loc


@ca("v607 Codex #493 vòng 3 công ty: số dư chỉ đọc phiếu nạp và đơn giữ chỗ của ĐÚNG công ty hoá đơn")
def _():
	kh = types.ModuleType("vagabond.khach_hang")
	kh.la_khach_gop = lambda c: False
	d = _si_tt(company="CTY-B", grand_total=1000)
	d.get_doc_before_save = lambda: None
	with patch.dict(sys.modules, {"vagabond.khach_hang": kh}):
		loc = _loc_khi_doc(lambda: tk.kiem_khi_luu(d))
	for dt in (tk.PE, tk.JE, tk.SI):
		cac = [x for x in loc.get(dt, []) if x.get(tk.CO) or dt == tk.SI]
		dung("%s có đọc" % dt, bool(cac))
		la("%s lọc đúng công ty của đơn" % dt, sorted({x.get("company") for x in cac}, key=str), ["CTY-B"])


@ca("v607 Codex #493 vòng 3 công ty: ghi sổ chỉ nhận phiếu nạp cùng công ty với đơn")
def _():
	seen = {}

	def cac(khach, cty=None):
		seen["cty"] = cty
		return []

	d = _si_tt(company="CTY-B")
	d.get_advance_entries = lambda include_unallocated=True: []
	with patch.object(tk, "frappe", NS(throw=_nem, db=NS(get_value=lambda *a: None))), \
			patch.object(tk, "cac_phieu_nap", cac), \
			patch.object(tk, "so_du_khach", lambda k, tru=None, cty=None: tk.tong_so([], 0)):
		try:
			tk.can_tru_khi_ghi_so(d)
		except Chan:
			pass
	la("đọc phiếu nạp theo công ty của đơn", seen.get("cty"), "CTY-B")


def _may_nap():
	"""Chạy THẬT tao_phieu_nap nhiều lần trên cùng một 'cơ sở dữ liệu' giả.

	Ghi lại mọi lần insert; tra lại theo mã lần gửi như truy vấn thật. Khoá
	có tên trả 1 (lấy được), ghi lại lần lấy và nhả để ca kiểm đọc thứ tự.
	"""
	kho, vet = [], []

	class Phieu(D):
		def append(self, k, v):
			self.setdefault(k, []).append(v)

		def set(self, k, v):
			self[k] = v

	def moi(dt):
		p = Phieu(doctype=dt, name="", flags=NS())

		def chen(**k):
			p.name = "%s-%d" % ("PE" if dt == tk.PE else "JE", len(kho) + 1)
			kho.append(p)
			vet.append("insert")
		p.insert = chen
		p.setup_party_account_field = lambda: None
		p.set_missing_values = lambda: None
		return p

	def gv(dt, loc, f=None, as_dict=False, **k):
		for p in kho:
			if p.doctype == dt and all(p.get(a) == b for a, b in loc.items() if a != "docstatus"):
				return D({x: p.get(x) for x in f}, name=p.name)
		return None

	def ga(dt, filters=None, fields=None, limit_page_length=None):
		ra = []
		for p in kho:
			if p.name == filters["parent"]:
				ra += [D(party=x.get("party"), credit_in_account_currency=x.get("credit_in_account_currency"))
					for x in p.get("accounts") or [] if x.get("party_type") == "Customer"]
		return ra

	def sql(q, a=None, **k):
		vet.append(q.split("(")[0].strip())
		return ((1,),)

	fr = NS(throw=_nem, new_doc=moi, generate_hash=lambda length=6: "abc",
		parse_json=lambda s: __import__("json").loads(s),
		get_all=ga,
		db=NS(exists=lambda *a: True, commit=lambda: vet.append("commit"), get_value=gv, sql=sql))
	kh = types.ModuleType("vagabond.khach_hang")
	kh.la_khach_gop = lambda c: False

	class Nang:
		def __enter__(self):
			return "nv@x"

		def __exit__(self, *a):
			return False

	from vagabond import thu_tien as tt_mod
	lib = types.ModuleType("vagabond.lib")
	lib.cfg = lambda: {"tk_gd_thu_ho": "1388 - GD"}
	pa = types.ModuleType("erpnext.accounts.party")
	pa.get_party_account = lambda *a: "131 - KH"

	def goi(**kw):
		with patch.object(tk, "frappe", fr), patch.object(tk, "_quyen", lambda: None), \
				patch.object(tk, "_cong_ty", lambda: "CTY"), patch.object(tk, "nowdate", lambda: "2026-10-20"), \
				patch.object(tk, "_dinh_tep", lambda dt, n, a: 1), \
				patch.object(tt_mod, "nang_quyen_lap_phieu", Nang), patch.object(tt_mod, "_giu_chu", lambda *a: None), \
				patch.object(tt_mod, "tk_tien_thu", lambda c, p: ("1111 - TM", None)), \
				patch.dict(sys.modules, {"vagabond.khach_hang": kh, "vagabond.lib": lib, "erpnext.accounts.party": pa}):
			try:
				return tk.tao_phieu_nap(**kw)
			except Chan as e:
				return str(e)
			except TypeError as e:
				return "TypeError: %s" % e
	return goi, kho, vet


MA_LAN = "3f2a9c1e-7b4d-4e8a-9c2f-1a2b3c4d5e6f"


@ca("v607 Codex #493 vòng 3 gửi lại: cùng mã lần gửi thì chỉ MỘT phiếu nạp, lần sau trả lại đúng phiếu cũ")
def _():
	goi, kho, vet = _may_nap()
	tham = dict(khach="KL040476", so_tien=2000000, nguon="tien_mat", quay="TCV", ma_lan=MA_LAN)
	a = goi(**tham)
	b = goi(**tham)
	la("chỉ một lần insert", vet.count("insert"), 1)
	dung("lần đầu lập được: %r" % (a,), isinstance(a, dict) and a.get("name") == "PE-1")
	dung("lần gửi lại trả đúng phiếu cũ: %r" % (b,), isinstance(b, dict) and b.get("name") == "PE-1" and b.get("trung") == 1)
	# Giám đốc thu hộ (Journal Entry) cũng vậy.
	goi, kho, vet = _may_nap()
	anh = '[{"ten": "ck.jpg", "noi_dung": "data:image/jpeg;base64,AAA"}]'
	tham = dict(khach="KL040476", so_tien=50000000, nguon="gd_thu_ho", anh=anh, ma_lan=MA_LAN)
	goi(**tham)
	b = goi(**tham)
	la("JE chỉ một lần insert", vet.count("insert"), 1)
	dung("JE gửi lại trả đúng phiếu cũ: %r" % (b,), isinstance(b, dict) and b.get("name") == "JE-1")


@ca("v607 Codex #493 vòng 3 gửi lại: thiếu mã lần gửi thì không lập; cùng mã mà khác khách hay số tiền thì chặn")
def _():
	goi, kho, vet = _may_nap()
	a = goi(khach="KL040476", so_tien=2000000, nguon="tien_mat", quay="TCV")
	dung("thiếu mã lần gửi bị chặn: %r" % (a,), isinstance(a, str) and "Tải lại" in a)
	la("không insert", vet.count("insert"), 0)
	goi(khach="KL040476", so_tien=2000000, nguon="tien_mat", quay="TCV", ma_lan=MA_LAN)
	b = goi(khach="KL040476", so_tien=3000000, nguon="tien_mat", quay="TCV", ma_lan=MA_LAN)
	dung("khác số tiền bị chặn: %r" % (b,), isinstance(b, str) and "đã lập" in b)
	la("vẫn chỉ một phiếu", vet.count("insert"), 1)


@ca("v607 Codex #493 vòng 3 gửi lại: lấy khoá theo mã lần gửi TRƯỚC khi tra và insert, nhả khoá sau commit")
def _():
	goi, kho, vet = _may_nap()
	goi(khach="KL040476", so_tien=2000000, nguon="tien_mat", quay="TCV", ma_lan=MA_LAN)
	thu_tu = [v for v in vet if v in ("select get_lock", "insert", "commit", "select release_lock")]
	la("thứ tự khoá", [thu_tu[0], thu_tu[-1]], ["select get_lock", "select release_lock"])
	dung("insert nằm giữa lấy khoá và nhả khoá", thu_tu.index("insert") > 0 and thu_tu.index("insert") < len(thu_tu) - 1)
	dung("commit trước khi nhả khoá", thu_tu[-2] == "commit")


def _chay_validate(d, con=9e9):
	"""Chạy các hook validate của hoá đơn bán liên quan, ĐÚNG thứ tự trong hooks.py.
	`con`: số dư khả dụng của khách (vòng 6 cần khách chỉ còn 100.000)."""
	from vagabond import hooks, thanh_toan_nhieu as ttn

	can = {"vagabond.thanh_toan_nhieu.dat_pt_chinh": ttn.dat_pt_chinh}
	for ten in dir(tk):
		if not ten.startswith("_"):
			can["vagabond.tra_truoc_khach." + ten] = getattr(tk, ten)
	kh = types.ModuleType("vagabond.khach_hang")
	kh.la_khach_gop = lambda c: False
	tt = types.ModuleType("vagabond.thu_tien")
	tt.la_cong_no = lambda pt: pt == "Công nợ"
	with patch.object(tk, "frappe", NS(throw=_nem)), patch.object(ttn, "frappe", NS(throw=_nem)), \
			patch.object(tk, "so_du_khach", lambda *a, **k: tk.tong_so([{"docstatus": 1, "tong": con, "con": con}], 0)), \
			patch.dict(sys.modules, {"vagabond.khach_hang": kh, "vagabond.thu_tien": tt}):
		for ten in hooks.doc_events["Sales Invoice"]["validate"]:
			if ten in can:
				can[ten](d)
	return d


def _si_tach(pt, chon=True):
	"""Đơn tách 600.000 số dư + 100.000 tiền mặt. `chon`: người dùng vừa chọn
	`pt` cho cả đơn qua cửa chung `chon_pt_ca_don` (như pos_chot)."""
	d = _si_tt(vgb_pt_thanh_toan=tk.PT_SO_DU, grand_total=700000, flags=NS(), vgb_thanh_toan_nhieu=[
		D(pt=tk.PT_SO_DU, so_tien=600000, do_may=0), D(pt="Tiền mặt", so_tien=100000, do_may=0)])
	d.set = lambda k, v: d.__setitem__(k, list(v))
	d.get_doc_before_save = lambda: None
	if chon:
		tk.chon_pt_ca_don(d, pt, doi_pt=True)
	else:
		d.vgb_pt_thanh_toan = pt
	return d


@ca("v607 Codex #493 vòng 3 dòng tách: Bill quầy đổi sang phương thức khác thì bỏ dòng tách số dư, không tự quay lại")
def _():
	for pt in ("Chuyển khoản", "Tiền mặt"):
		d = _chay_validate(_si_tach(pt))
		la("%s: giữ phương thức người chọn" % pt, d.vgb_pt_thanh_toan, pt)
		la("%s: bỏ dòng tách cũ" % pt, list(d.vgb_thanh_toan_nhieu), [])
	# Lưu lại không qua cửa chọn phương thức: giữ nguyên bảng tách.
	d = _chay_validate(_si_tach(tk.PT_SO_DU, chon=False))
	la("giữ phương thức số dư", d.vgb_pt_thanh_toan, tk.PT_SO_DU)
	la("giữ hai dòng tách", [(x.pt, x.so_tien) for x in d.vgb_thanh_toan_nhieu], [(tk.PT_SO_DU, 600000), ("Tiền mặt", 100000)])
	# Bảng tách không có dòng số dư: không đụng (luật cũ của bảng nhiều phương thức).
	d = _si_tt(vgb_pt_thanh_toan="Tiền mặt", grand_total=700000, flags=NS(), vgb_thanh_toan_nhieu=[
		D(pt="Tiền mặt", so_tien=600000, do_may=0), D(pt="Chuyển khoản", so_tien=100000, do_may=0)])
	d.set = lambda k, v: d.__setitem__(k, list(v))
	d.get_doc_before_save = lambda: None
	tk.chon_pt_ca_don(d, "Chuyển khoản", doi_pt=True)
	d = _chay_validate(d)
	la("bảng không có số dư giữ nguyên", len(d.vgb_thanh_toan_nhieu), 2)


@ca("v607 Codex #493 vòng 4 dòng tách: Desk sửa tay ô chính KHÔNG qua cửa chọn phương thức thì không xoá bảng tách của họ")
def _():
	d = _chay_validate(_si_tach("Chuyển khoản", chon=False))
	la("giữ hai dòng tách", [(x.pt, x.so_tien) for x in d.vgb_thanh_toan_nhieu], [(tk.PT_SO_DU, 600000), ("Tiền mặt", 100000)])
	la("ô chính theo dòng lớn nhất như luật cũ", d.vgb_pt_thanh_toan, tk.PT_SO_DU)


@ca("v607 Codex #493 vòng 3 dòng tách: chọn Hàng tặng trên đơn đã tách số dư thì bỏ dòng tách, không vấp chặn dòng tay")
def _():
	d = _si_tach("Hàng tặng")
	d = _chay_validate(d)
	la("Hàng tặng, không còn dòng tách", (d.vgb_pt_thanh_toan, list(d.vgb_thanh_toan_nhieu)), ("Hàng tặng", []))


# ------------------------------------------- Codex #493 vòng 4 (SHA 18128bc24)


def _si_tach_nho():
	"""Ca Codex 4330524517: số dư là phần NHỎ, ô chính đã là Tiền mặt."""
	d = _don_si(vgb_pt_thanh_toan="Tiền mặt", grand_total=700000, customer="KL040476",
		vgb_thanh_toan_nhieu=[D(pt=tk.PT_SO_DU, so_tien=100000, do_may=0), D(pt="Tiền mặt", so_tien=600000, do_may=0)])
	d.set = lambda k, v: d.__setitem__(k, list(v))
	d.get_doc_before_save = lambda: None
	return d


@ca("v607 Codex #493 vòng 4: Bill quầy chọn Tiền mặt cho cả đơn khi Tiền mặt ĐÃ là dòng lớn nhất thì vẫn bỏ dòng số dư")
def _():
	for ten in ("pos_chot", "pos_luu_don"):
		ghi = []
		d = _si_tach_nho()
		d.save = lambda **k: (_chay_validate(d), ghi.append("save"))
		f = nap("ban_hang.py", ten, _g_ban_hang(d, ghi))
		f("SI-95631", pt="Tiền mặt", doi_pt=1)
		dung("%s lưu" % ten, "save" in ghi)
		la("%s giữ Tiền mặt" % ten, d.vgb_pt_thanh_toan, "Tiền mặt")
		la("%s bỏ bảng tách, không còn trừ số dư" % ten, list(d.vgb_thanh_toan_nhieu), [])


@ca("v607 Codex #493 vòng 4: Doanh thu Sales chọn một phương thức trên đơn đang tách số dư thì đi đường Document, bỏ bảng tách")
def _():
	ghi = []
	d = _si_tach_nho()
	d.save = lambda **k: (_chay_validate(d), ghi.append("save"))
	g = _g_ban_hang(d, ghi)
	g["_co_dong_so_du"] = lambda n: True
	nap("ban_hang.py", "luu_thanh_toan", g)("SI-95631", pt="Tiền mặt", doi_pt=1)
	la("không đi set_value bỏ qua validate", ghi.count("set"), 0)
	la("bỏ bảng tách", list(d.vgb_thanh_toan_nhieu), [])
	# Đơn không tách số dư: giữ đường cũ (set_value), không đổi hành vi.
	ghi = []
	d = _si_tach_nho()
	g = _g_ban_hang(d, ghi)
	g["_co_dong_so_du"] = lambda n: False
	nap("ban_hang.py", "luu_thanh_toan", g)("SI-95631", pt="Tiền mặt", doi_pt=1)
	la("đơn thường vẫn set_value", ghi.count("set"), 1)


@ca("v607 Codex #493 vòng 4: lưu lại KHÔNG qua nút chọn phương thức (nhịp Pancake) thì giữ nguyên bảng tách")
def _():
	d = _chay_validate(_si_tach_nho())
	la("giữ hai dòng", [(x.pt, x.so_tien) for x in d.vgb_thanh_toan_nhieu], [(tk.PT_SO_DU, 100000), ("Tiền mặt", 600000)])


@ca("v607 Codex #493 vòng 4: không cửa người dùng nào tự gán ô phương thức, mọi cửa đi qua chon_pt_ca_don")
def _():
	for tep in ("ban_hang.py", "hang_tang.py"):
		cay = ast.parse((GOC / tep).read_text(encoding="utf-8"))
		for ham in [n for n in cay.body if isinstance(n, ast.FunctionDef)]:
			mo = any("whitelist" in ast.unparse(x) for x in ham.decorator_list)
			if not mo:
				continue
			gan = [n.lineno for n in ast.walk(ham) if isinstance(n, ast.Assign)
				for t in n.targets if isinstance(t, ast.Attribute) and t.attr == "vgb_pt_thanh_toan"]
			la("%s:%s không tự gán ô phương thức" % (tep, ham.name), gan, [])
			sv = [n.lineno for n in ast.walk(ham) if isinstance(n, ast.Call) and ast.unparse(n.func).endswith("db.set_value")
				and "vgb_pt_thanh_toan" in ast.unparse(n)]
			if sv:
				dung("%s:%s set_value phương thức phải có rào đơn tách số dư" % (tep, ham.name),
					ham.name == "luu_thanh_toan" and "_co_dong_so_du(" in ast.unparse(ham))
	ten = {n.name for n in ast.walk(ast.parse((GOC / "ban_hang.py").read_text(encoding="utf-8")))
		if isinstance(n, ast.FunctionDef) and "chon_pt_ca_don(" in ast.unparse(n)}
	la("năm cửa của ban_hang đi qua chon_pt_ca_don", sorted(ten & {"pos_chot", "pos_luu_don", "pos_sua_don", "luu_thanh_toan", "chot_mot_don"}),
		["chot_mot_don", "luu_thanh_toan", "pos_chot", "pos_luu_don", "pos_sua_don"])



# ------------------------------------------- Codex #493 vòng 5 (SHA 72271dd80)


def _g_chot(d, ghi):
	g = _g_ban_hang(d, ghi)
	g.update(_kiem_quyen_ghi_so=lambda: None, _tu_xuat_hddt=lambda n: (0, None))
	return g


@ca("v607 Codex #493 vòng 5: Ghi sổ, Lưu đơn, Chốt chỉ GỬI KÈM phương thức đang hiện thì giữ phần trừ số dư")
def _():
	# Đơn 100.000 số dư + 600.000 tiền mặt, ô chính Tiền mặt. Màn gửi kèm pt
	# đang hiện (DSV_PT, PB_PT) trong mọi lần bấm, không bấm chip nào.
	for ten in ("pos_chot", "pos_luu_don", "chot_mot_don"):
		ghi = []
		d = _si_tach_nho()
		d.custom_pancake_id = "P-95631"
		d.save = lambda **k: (_chay_validate(d), ghi.append("save"))
		d.submit = lambda: (_chay_validate(d), ghi.append("submit"))
		f = nap("ban_hang.py", ten, _g_chot(d, ghi))
		f("SI-95631", pt="Tiền mặt")
		dung("%s chạy tới lưu hoặc ghi sổ: %r" % (ten, ghi), "save" in ghi or "submit" in ghi)
		la("%s giữ hai dòng tách, số dư vẫn được trừ" % ten,
			[(x.pt, x.so_tien) for x in d.vgb_thanh_toan_nhieu], [(tk.PT_SO_DU, 100000), ("Tiền mặt", 600000)])
	# Doanh thu Sales bấm Lưu (luu_thanh_toan) mà không bấm chip: giữ đường set_value cũ, bảng không đụng.
	ghi = []
	d = _si_tach_nho()
	g = _g_ban_hang(d, ghi)
	g["_co_dong_so_du"] = lambda n: True
	nap("ban_hang.py", "luu_thanh_toan", g)("SI-95631", pt="Tiền mặt")
	la("luu_thanh_toan không bấm chip: set_value, không đi Document", ghi.count("set"), 1)
	la("bảng tách còn nguyên", len(d.vgb_thanh_toan_nhieu), 2)


@ca("v607 Codex #493 vòng 5: chot_mot_don có bấm chip (doi_pt=1) thì bỏ phần trừ số dư như lựa chọn cho cả đơn")
def _():
	ghi = []
	d = _si_tach_nho()
	d.custom_pancake_id = "P-95631"
	d.submit = lambda: (_chay_validate(d), ghi.append("submit"))
	nap("ban_hang.py", "chot_mot_don", _g_chot(d, ghi))("SI-95631", pt="Tiền mặt", doi_pt=1)
	la("bỏ bảng tách", list(d.vgb_thanh_toan_nhieu), [])


@ca("v607 Codex #493 vòng 5: năm cửa của ban_hang nhận doi_pt và chỉ truyền đúng doi_pt vào chon_pt_ca_don")
def _():
	cay = ast.parse((GOC / "ban_hang.py").read_text(encoding="utf-8"))
	for ham in [n for n in cay.body if isinstance(n, ast.FunctionDef)
			and n.name in ("pos_chot", "pos_luu_don", "pos_sua_don", "luu_thanh_toan", "chot_mot_don")]:
		dung("%s có tham số doi_pt" % ham.name, "doi_pt" in [a.arg for a in ham.args.args])
		goi = [n for n in ast.walk(ham) if isinstance(n, ast.Call) and ast.unparse(n.func) == "chon_pt_ca_don"]
		dung("%s gọi chon_pt_ca_don" % ham.name, bool(goi))
		for c in goi:
			kw = {k.arg: ast.unparse(k.value) for k in c.keywords}
			dung("%s: doi_pt lấy từ tham số hoặc đã có rào doi_pt (%s)" % (ham.name, kw.get("doi_pt")),
				kw.get("doi_pt") in ("cint(doi_pt)", "True") and (kw.get("doi_pt") != "True" or ham.name == "luu_thanh_toan"))



# ------------------------------------------- Codex #493 vòng 6 (SHA 4cf9ceae9)


def _g_luu_tt(d, ghi):
	"""luu_thanh_toan THẬT với hai hàm phụ THẬT `_la_so_du`, `_co_dong_so_du`
	(bảng dòng đọc từ chính đơn giả, như frappe.db.exists trên site)."""
	g = _g_ban_hang(d, ghi)
	g["frappe"].db.exists = lambda dt, f: any(
		x.pt == f["pt"] for x in (d.get(tk.DT_BANG) or []))
	nap("ban_hang.py", "_co_dong_so_du", g)
	return g


@ca("v607 Codex #493 vòng 6: Doanh thu Sales chọn Số dư trả trước cho đơn chưa tách rồi Lưu thì máy kiểm khách và số dư, không ghi thẳng")
def _():
	# Đơn 700.000 tiền mặt, chưa tách; khách chỉ còn 100.000 số dư.
	for con, mong in ((100000, "chặn"), (9e9, "lưu")):
		ghi = []
		d = _si_tt(vgb_pt_thanh_toan="Tiền mặt", grand_total=700000, flags=NS(), vgb_thanh_toan_nhieu=[])
		d.set = lambda k, v: d.__setitem__(k, list(v))
		cu = dict(d)
		d.get_doc_before_save = lambda: NS(get=cu.get)
		d.save = lambda **k: (_chay_validate(d, con=con), ghi.append("save"))
		f = nap("ban_hang.py", "luu_thanh_toan", _g_luu_tt(d, ghi))
		loi = None
		try:
			f("SI-1", pt=tk.PT_SO_DU, doi_pt=1)
		except Chan as e:
			loi = str(e)
		# Trước vòng 6: đi set_value, không validate, không lỗi: đơn thành trả trước cả tờ.
		la("số dư %s: không ghi thẳng bằng set_value" % con, ghi.count("set"), 0)
		if mong == "chặn":
			dung("khách thiếu số dư thì báo: %r" % loi, bool(loi) and "chỉ còn" in loi)
			dung("không lưu", "save" not in ghi)
		else:
			la("đủ số dư thì lưu qua Document", (loi, ghi.count("save")), (None, 1))
			la("trả trước cả đơn", d.vgb_pt_thanh_toan, tk.PT_SO_DU)


@ca("v607 Codex #493 vòng 6: đơn tách mà số dư là dòng lớn nhất, Sales bấm Lưu không bấm chip thì giữ bảng tách")
def _():
	# Màn gửi kèm phương thức đang hiện ("Số dư trả trước") và doi_pt=0.
	ghi = []
	d = _si_tach(tk.PT_SO_DU, chon=False)
	cu = dict(d)
	d.get_doc_before_save = lambda: NS(get=cu.get)
	d.save = lambda **k: (_chay_validate(d), ghi.append("save"))
	nap("ban_hang.py", "luu_thanh_toan", _g_luu_tt(d, ghi))("SI-1", pt=tk.PT_SO_DU, doi_pt=0)
	la("lưu qua Document", ghi.count("save"), 1)
	la("giữ hai dòng tách", [(x.pt, x.so_tien) for x in d.vgb_thanh_toan_nhieu], [(tk.PT_SO_DU, 600000), ("Tiền mặt", 100000)])
	# Bấm chip Số dư trả trước (doi_pt=1): chọn cả đơn, bỏ bảng tách.
	ghi = []
	d = _si_tach(tk.PT_SO_DU, chon=False)
	d.save = lambda **k: (_chay_validate(d), ghi.append("save"))
	nap("ban_hang.py", "luu_thanh_toan", _g_luu_tt(d, ghi))("SI-1", pt=tk.PT_SO_DU, doi_pt=1)
	la("bấm chip thì bỏ bảng tách", list(d.vgb_thanh_toan_nhieu), [])


# ------------------------------------------- Codex #493 vòng 7 (SHA 71a01c4b1), vòng 8 (SHA 99afe996d)


def _luu_lai_voi_tong(d, tong):
	"""Như `pos_sua_don` lưu món hoặc giảm giá mới: ERPNext tính lại tổng đơn
	rồi chạy các hook validate THẬT theo hooks.py. Trả lỗi ghi sổ (hoặc None)
	của `thanh_toan_nhieu.kiem_truoc_ghi_so` THẬT trên đơn sau khi lưu."""
	from vagabond import thanh_toan_nhieu as ttn

	cu = dict(d)
	d.get_doc_before_save = lambda: NS(get=cu.get)
	d.grand_total = tong
	_chay_validate(d)
	with patch.object(ttn, "frappe", NS(throw=_nem)):
		try:
			ttn.kiem_truoc_ghi_so(d)
		except Chan as e:
			return str(e)
	return None


def _si_ap_dung():
	"""Đơn 700.000 vừa qua `ap_dung` THẬT: 100.000 số dư + 600.000 tiền mặt,
	bảng dòng và dấu `vgb_ky_tach_so_du` đúng như ap_dung ghi."""
	d = _si_tt(name="SI-95631", customer="", vgb_pt_thanh_toan="Tiền mặt", grand_total=700000,
		company="Vagabond", custom_nguon="Tại quầy", flags=NS(), vgb_thanh_toan_nhieu=[])
	d.set = lambda k, v: d.__setitem__(k, list(v) if isinstance(v, list) else v)
	d.append = lambda k, r: d[k].append(D(r))
	d.save = lambda **k: None
	_ap_dung_that(d, so_du=100000, pt_con_lai="Tiền mặt")
	return d


def _ap_dung_that(d, so_du, pt_con_lai):
	"""Chạy THẬT `tra_truoc_khach.ap_dung` trên đơn giả, không kéo ban_hang (requests)."""
	bh = types.ModuleType("vagabond.ban_hang")
	bh._kiem_pt = lambda p, n: p
	bh._kiem_quyen_ban = lambda: None
	kh = types.ModuleType("vagabond.khach_hang")
	kh.la_khach_gop = lambda c: False
	gia = NS(throw=_nem, get_doc=lambda *a: d, db=NS(exists=lambda *a: True, commit=lambda: None))
	with patch.object(tk, "frappe", gia), \
			patch.object(tk, "so_du_khach", lambda *a, **k: {"kha_dung_tam": so_du}), \
			patch.dict(sys.modules, {"vagabond.ban_hang": bh, "vagabond.khach_hang": kh}):
		tk.ap_dung("SI-95631", "KL040476", pt_con_lai=pt_con_lai)


@ca("v607 Codex #493 vòng 8: ap_dung THẬT ghi bảng tách kèm dấu máy dựng")
def _():
	d = _si_ap_dung()
	la("bảng tách", [(x.pt, x.so_tien) for x in d.vgb_thanh_toan_nhieu], [(tk.PT_SO_DU, 100000.0), ("Tiền mặt", 600000.0)])
	la("dấu máy dựng", d.get(tk.O_KY_TACH), "100000|Tiền mặt|600000")


@ca("v607 Codex #493 vòng 7: áp số dư một phần rồi sửa món làm tổng đơn đổi thì phần còn lại theo tổng mới, ghi sổ được")
def _():
	# Đơn 700.000 đã áp 100.000 số dư + 600.000 tiền mặt; Lưu thay đổi món lên 800.000.
	d = _si_ap_dung()
	loi = _luu_lai_voi_tong(d, 800000)
	la("ghi sổ không bị chặn lệch tổng", loi, None)
	la("giữ phần trừ số dư, phần còn lại theo tổng mới",
		[(x.pt, x.so_tien) for x in d.vgb_thanh_toan_nhieu], [(tk.PT_SO_DU, 100000.0), ("Tiền mặt", 700000.0)])
	la("ô chính là dòng lớn nhất", d.vgb_pt_thanh_toan, "Tiền mặt")
	la("dấu theo bảng mới, lần sửa sau vẫn chỉnh được", d.get(tk.O_KY_TACH), "100000|Tiền mặt|700000")
	la("sửa lần hai xuống 650.000", _luu_lai_voi_tong(d, 650000), None)
	la("bảng sau lần hai", [x.so_tien for x in d.vgb_thanh_toan_nhieu], [100000.0, 550000.0])
	# Bớt món còn 50.000: không vượt phần số dư nên cả đơn trả bằng số dư.
	d = _si_ap_dung()
	loi = _luu_lai_voi_tong(d, 50000)
	la("tổng nhỏ hơn phần số dư: ghi sổ được", loi, None)
	la("cả đơn trả bằng số dư, bỏ bảng tách, bỏ dấu",
		(d.vgb_pt_thanh_toan, list(d.vgb_thanh_toan_nhieu), d.get(tk.O_KY_TACH)), (tk.PT_SO_DU, [], ""))


@ca("v607 Codex #493 vòng 8: bảng kế toán nhập tay hai dòng có số dư thì KHÔNG chỉnh khi tổng đổi, vẫn chặn lúc ghi sổ")
def _():
	# Kế toán nhập 100.000 số dư + 600.000 tiền mặt thật đã thu, không qua ap_dung (không có dấu).
	d = _si_tt(vgb_pt_thanh_toan="Tiền mặt", grand_total=700000, flags=NS(), vgb_thanh_toan_nhieu=[
		D(pt=tk.PT_SO_DU, so_tien=100000, do_may=0), D(pt="Tiền mặt", so_tien=600000, do_may=0)])
	d.set = lambda k, v: d.__setitem__(k, list(v) if isinstance(v, list) else v)
	loi = _luu_lai_voi_tong(d, 800000)
	# Trước vòng 8: bảng bị viết lại 100.000 + 700.000, ghi sổ thu 700.000 tiền mặt chưa hề thu.
	la("giữ nguyên số kế toán nhập", [x.so_tien for x in d.vgb_thanh_toan_nhieu], [100000, 600000])
	dung("vẫn chặn lệch tổng lúc ghi sổ: %r" % loi, bool(loi) and "thiếu 100.000" in loi)
	# Bảng máy dựng nhưng sau đó có người sửa tay (Desk) dòng tiền mặt: dấu không còn khớp, để nguyên.
	d = _si_ap_dung()
	d.vgb_thanh_toan_nhieu[1].so_tien = 550000
	d.vgb_thanh_toan_nhieu.append(D(pt="Chuyển khoản", so_tien=50000, do_may=0))
	loi = _luu_lai_voi_tong(d, 800000)
	la("bảng đã sửa tay giữ nguyên", [x.so_tien for x in d.vgb_thanh_toan_nhieu], [100000.0, 550000, 50000])
	dung("bảng đã sửa tay vẫn bị chặn", bool(loi))
	d = _si_ap_dung()
	d.vgb_thanh_toan_nhieu[1].so_tien = 650000
	_luu_lai_voi_tong(d, 800000)
	la("hai dòng nhưng số đã sửa tay: giữ nguyên", [x.so_tien for x in d.vgb_thanh_toan_nhieu], [100000.0, 650000])


@ca("v607 Codex #493 vòng 8: thanh_toan_nhieu.luu THẬT (kế toán nhập tay) xoá dấu máy dựng")
def _():
	from vagabond import thanh_toan_nhieu as ttn

	d = _si_ap_dung()
	d.docstatus = 0
	d.save = lambda **k: None
	bh = types.ModuleType("vagabond.ban_hang")
	bh._kiem_quyen_ban = lambda: None
	bh._chuan_ma_tham_chieu = lambda pt, ma, bat: ma or ""
	gia = NS(throw=_nem, get_doc=lambda *a: d, db=NS(exists=lambda *a: True, commit=lambda: None))
	tt = types.ModuleType("vagabond.thu_tien")
	tt.la_cong_no = lambda pt: pt == "Công nợ"
	with patch.object(ttn, "frappe", gia), patch.object(ttn, "xem", lambda si: {}), \
			patch.dict(sys.modules, {"vagabond.ban_hang": bh, "vagabond.thu_tien": tt}):
		# Cùng đúng hai số như máy dựng: vẫn là số kế toán xác nhận, không còn là của máy.
		ttn.luu("SI-95631", '[{"pt": "Số dư trả trước", "so_tien": 100000}, {"pt": "Tiền mặt", "so_tien": 600000}]')
	la("dấu bị xoá", d.get(tk.O_KY_TACH), "")
	_luu_lai_voi_tong(d, 800000)
	la("tổng đổi sau đó: giữ số kế toán nhập", [x.so_tien for x in d.vgb_thanh_toan_nhieu], [100000.0, 600000.0])


@ca("v607 Codex #493 vòng 7: tổng không đổi hoặc bảng tay nhiều dòng thì để nguyên")
def _():
	d = _si_ap_dung()
	_luu_lai_voi_tong(d, 700000)
	la("tổng không đổi: giữ nguyên", [(x.pt, x.so_tien) for x in d.vgb_thanh_toan_nhieu], [(tk.PT_SO_DU, 100000.0), ("Tiền mặt", 600000.0)])
	d = _si_tt(vgb_pt_thanh_toan="Tiền mặt", grand_total=700000, flags=NS(), vgb_thanh_toan_nhieu=[
		D(pt=tk.PT_SO_DU, so_tien=100000, do_may=0), D(pt="Tiền mặt", so_tien=300000, do_may=0),
		D(pt="Chuyển khoản", so_tien=300000, do_may=0)])
	d.set = lambda k, v: d.__setitem__(k, list(v) if isinstance(v, list) else v)
	loi = _luu_lai_voi_tong(d, 800000)
	dung("bảng tay ba dòng vẫn bị chặn lệch tổng như cũ: %r" % loi, bool(loi) and "thiếu" in loi)
	la("bảng tay ba dòng giữ nguyên", [x.so_tien for x in d.vgb_thanh_toan_nhieu], [100000, 300000, 300000])


@ca("v607 Codex #493 vòng 7, 8: hàm thuần ky_tach, khop_tach_so_du")
def _():
	S = tk.PT_SO_DU
	f = tk.khop_tach_so_du
	k = tk.ky_tach
	hai = [{"pt": S, "so_tien": 100000}, {"pt": "Tiền mặt", "so_tien": 600000}]
	la("dấu", k(hai), "100000|Tiền mặt|600000")
	la("dấu thứ tự ngược", k(list(reversed(hai))), "100000|Tiền mặt|600000")
	la("dấu một dòng", k(hai[:1]), "")
	la("dấu ba dòng", k(hai + [{"pt": "Chuyển khoản", "so_tien": 1}]), "")
	la("dấu hai dòng đều số dư", k([{"pt": S, "so_tien": 1}, {"pt": S, "so_tien": 2}]), "")
	la("dấu bỏ dòng 0 đồng", k(hai + [{"pt": "Chuyển khoản", "so_tien": 0}]), "100000|Tiền mặt|600000")
	la("không dấu: không đổi", f(hai, 800000), None)
	la("dấu lệch bảng: không đổi", f(hai, 800000, "100000|Tiền mặt|500000"), None)
	ky = k(hai)
	la("tăng tổng", f(hai, 800000, ky), [{"pt": S, "so_tien": 100000.0}, {"pt": "Tiền mặt", "so_tien": 700000.0}])
	nguoc = [{"pt": "Chuyển khoản", "so_tien": 600000}, {"pt": S, "so_tien": 100000}]
	la("thứ tự dòng ngược vẫn đúng", f(nguoc, 650000, k(nguoc)),
		[{"pt": S, "so_tien": 100000.0}, {"pt": "Chuyển khoản", "so_tien": 550000.0}])
	la("tổng bằng phần số dư: cả đơn số dư", f(hai, 100000, ky), [])
	thue = [{"pt": S, "so_tien": 100000}, {"pt": "Tiền mặt", "so_tien": 2125000}]
	la("khớp tổng (lệch thuế 8% dưới 1 đồng): không đổi", f(thue, 2224999.9996, k(thue)), None)
	# Lệch đúng 1 đồng: như thanh_toan_nhieu.ZERO coi là khớp, không ghi đè số người nhập.
	le = [{"pt": S, "so_tien": 100000}, {"pt": "Tiền mặt", "so_tien": 2124999}]
	la("lệch 1 đồng: không đổi", f(le, 2225000, k(le)), None)
	la("tổng 0: không đổi", f(hai, 0, ky), None)
	la("bỏ dòng 0 đồng khi đếm", f(hai + [{"pt": "Chuyển khoản", "so_tien": 0}], 800000, ky),
		[{"pt": S, "so_tien": 100000.0}, {"pt": "Tiền mặt", "so_tien": 700000.0}])


@ca("v607 Codex #493 vòng 8: bấm chip chọn một phương thức cho cả đơn thì bỏ bảng tách và bỏ luôn dấu máy dựng")
def _():
	d = _si_ap_dung()
	tk.chon_pt_ca_don(d, "Tiền mặt", doi_pt=True)
	_chay_validate(d)
	la("bỏ bảng, bỏ dấu", (list(d.vgb_thanh_toan_nhieu), d.get(tk.O_KY_TACH)), ([], ""))


# ---------------------------------------------- v615: chọn tài khoản Giám đốc thu hộ tại chỗ

class _Chan(Exception):
	pass


class _QuyenLoi(Exception):
	pass


def _fr_tk(vai, tk_db=None):
	"""Frappe giả cho luu_tk_gd, tim_tk_gd: ghi lại Cài đặt đã lưu và bộ lọc tìm."""
	da = {"luu": [], "loc": []}

	class Doc(dict):
		flags = NS()

		def set(self, k, v):
			self[k] = v

		def save(self):
			da["luu"].append((dict(self), getattr(self.flags, "ignore_permissions", False)))

	def nem(msg, exc=None, title=None):
		raise (_QuyenLoi if exc == "PERM" else _Chan)(msg)

	def get_all(dt, filters=None, **k):
		da["loc"].append((dt, filters))
		return []
	fr = NS(get_roles=lambda: vai, throw=nem, PermissionError="PERM", get_doc=lambda dt: Doc(),
		get_all=get_all, db=NS(get_value=lambda dt, n, f, as_dict=True: (tk_db or {}).get(n), commit=lambda: None))
	return fr, da


TK_TOT = {"name": "1388 - Phải thu Giám đốc - VGB", "company": "VGB", "is_group": 0, "disabled": 0,
	"root_type": "Asset", "account_type": ""}


@ca("v615 loi_tk_gd: chỉ nhận tài khoản tài sản chi tiết, còn dùng, đúng công ty, không theo dõi đối tượng")
def _():
	la("tài khoản tốt", tk.loi_tk_gd(TK_TOT, "VGB"), "")
	for doi, chu in (({"is_group": 1}, "tổng hợp"), ({"disabled": 1}, "đang tắt"), ({"company": "Khác"}, "công ty khác"),
			({"root_type": "Liability"}, "không phải tài khoản tài sản"), ({"account_type": "Receivable"}, "theo dõi theo đối tượng"),
			({"account_type": "Payable"}, "theo dõi theo đối tượng")):
		loi = tk.loi_tk_gd(dict(TK_TOT, **doi), "VGB")
		dung("%r bị chặn với câu nói rõ (%s)" % (doi, loi), chu in loi)
	dung("không tìm thấy", "Không tìm thấy" in tk.loi_tk_gd(None, "VGB"))


@ca("v615 luu_tk_gd chạy THẬT: Sales bị chặn; kế toán chọn tài khoản theo dõi đối tượng thì không lưu; tài khoản đúng thì lưu vào Cài đặt")
def _():
	db = {TK_TOT["name"]: TK_TOT, "131 - Phải thu khách - VGB": dict(TK_TOT, name="131 - Phải thu khách - VGB", account_type="Receivable")}
	fr, da = _fr_tk(["Sales User"], db)
	with patch.object(tk, "frappe", fr), patch.object(tk, "_la_ke_toan", lambda: False), patch.object(tk, "_cong_ty", lambda: "VGB"):
		try:
			tk.luu_tk_gd(TK_TOT["name"])
			dung("Sales phải bị chặn", False)
		except _QuyenLoi:
			pass
		la("Sales: không lưu gì", da["luu"], [])
	fr, da = _fr_tk(["Accounts User"], db)
	with patch.object(tk, "frappe", fr), patch.object(tk, "_la_ke_toan", lambda: True), patch.object(tk, "_cong_ty", lambda: "VGB"):
		try:
			tk.luu_tk_gd("131 - Phải thu khách - VGB")
			dung("tài khoản phải thu khách phải bị chặn", False)
		except _Chan as e:
			dung("câu chặn nói rõ lý do", "theo dõi theo đối tượng" in str(e))
		la("chọn sai: không lưu", da["luu"], [])
		la("chọn đúng: trả về tài khoản", tk.luu_tk_gd("  " + TK_TOT["name"] + " "), {"ok": 1, "tk": TK_TOT["name"]})
		la("lưu đúng ô, bỏ qua quyền ghi Cài đặt của kế toán", da["luu"], [({"tk_gd_thu_ho": TK_TOT["name"]}, True)])


@ca("v615 tim_tk_gd: lọc đúng phạm vi (tài sản, chi tiết, còn dùng, đúng công ty, không phải thu khách, phải trả); Sales bị chặn")
def _():
	fr, da = _fr_tk(["Accounts User"])
	with patch.object(tk, "frappe", fr), patch.object(tk, "_la_ke_toan", lambda: True), patch.object(tk, "_cong_ty", lambda: "VGB"):
		la("không có kết quả", tk.tim_tk_gd(""), [])
	dt, loc = da["loc"][0]
	la("tìm trong Account", dt, "Account")
	la("bộ lọc", loc, {"company": "VGB", "is_group": 0, "disabled": 0, "root_type": "Asset",
		"account_type": ["not in", ["Receivable", "Payable"]]})
	fr, da = _fr_tk(["Sales User"])
	with patch.object(tk, "frappe", fr), patch.object(tk, "_la_ke_toan", lambda: False):
		try:
			tk.tim_tk_gd("")
			dung("Sales phải bị chặn", False)
		except _QuyenLoi:
			pass


@ca("v615 Cài đặt: ô tài khoản Giám đốc thu hộ có mục riêng 'Khách nạp tiền trả trước', không lẫn vào mục hàng biếu tặng")
def _():
	ds = tk.TRUONG_MOI["Vagabond Settings"]
	sec = [f for f in ds if f["fieldtype"] == "Section Break"]
	la("một mục mới", [(f["fieldname"], f["label"]) for f in sec], [("sec_tra_truoc_khach", "Khách nạp tiền trả trước")])
	o = [f for f in ds if f["fieldname"] == "tk_gd_thu_ho"][0]
	la("ô đứng ngay dưới mục mới", o["insert_after"], "sec_tra_truoc_khach")
	dung("mô tả ô nói kế toán chọn được ngay trên màn nạp", "màn Số dư trả trước" in o["description"])


@ca("v615 Codex #507 P1: loi_tk_gd nằm trong phần thuần, nạp RIÊNG phần trên import frappe vẫn chạy đủ bảng kiểm")
def _():
	src = (GOC / "tra_truoc_khach.py").read_text(encoding="utf-8")
	thuan = src.split("# ------------------------------------------------------- phần chạm Frappe")[0]
	import re
	dung("phần thuần không import frappe", not re.search(r"^\s*(import|from)\s+frappe", thuan, re.M) and "frappe." not in thuan)
	ns = {}
	exec(compile(thuan, "tra_truoc_khach_thuan", "exec"), ns)
	f = ns.get("loi_tk_gd")
	dung("phần thuần có loi_tk_gd", callable(f))
	tot = dict(TK_TOT, is_group="0", disabled=None)
	la("ô Check dạng chuỗi, rỗng vẫn đọc đúng", f(tot, "VGB"), "")
	dung("is_group chuỗi '1' bị chặn", "tổng hợp" in f(dict(TK_TOT, is_group="1"), "VGB"))
	dung("disabled 1 bị chặn", "đang tắt" in f(dict(TK_TOT, disabled=1), "VGB"))
	dung("Receivable bị chặn", "theo dõi theo đối tượng" in f(dict(TK_TOT, account_type="Receivable"), "VGB"))
