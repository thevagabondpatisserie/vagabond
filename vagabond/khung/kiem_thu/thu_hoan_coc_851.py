# -*- coding: utf-8 -*-
"""Kiểm thử v851: hoàn cọc khách đã chuyển vào TK cá nhân Giám đốc.

Ca gốc 16/12/2026: khách cọc vào TK cá nhân Giám đốc, công ty khách trả đủ
hợp đồng vào TK công ty, Sales phải nhắn Zalo nhờ hoàn vì app không có nút.
Anh Việt chọn: trả từ chính TK cá nhân Giám đốc. Các ca dưới chốt phép tính
số hoàn tối đa, phép giữ phần chờ hoàn khỏi đơn mới, phép chọn dòng sao kê
tiền ra (không nhận tiền ra từ tài khoản công ty), lời tin nhắn, và đường
cửa tạo yêu cầu (khoá, gửi lại cùng mã lần). Dữ liệu đều giả.
"""

from types import SimpleNamespace as NS
from unittest.mock import patch

from vagabond.khung.kiem_thu.nen import ca, dung, la
from vagabond import hoan_coc as hc
from vagabond import tra_truoc_khach as tk


class D(dict):
	__getattr__ = dict.get

	def __setattr__(self, k, v):
		self[k] = v


class Chan(Exception):
	pass


def _nem(msg, *a, **k):
	raise Chan(msg)


@ca("v851 số dư: yêu cầu hoàn đang chờ bớt khả dụng; đã hoàn không tính là đã trừ")
def _():
	nap = [{"docstatus": 1, "tong": 17760000, "con": 17760000}]
	s = tk.tong_so(nap, 0, 17760000, 0)
	la("chờ hoàn hết thì khả dụng 0", s["kha_dung"], 0.0)
	la("khả dụng tạm cũng 0", s["kha_dung_tam"], 0.0)
	la("đã trừ vẫn 0", s["da_tru"], 0.0)
	# Sau khi ghi sổ hoàn: dòng cọc đã cấn nên con về 0, da_hoan ghi lại.
	s = tk.tong_so([{"docstatus": 1, "tong": 17760000, "con": 0}], 0, 0, 17760000)
	la("đã hoàn không phải đã trừ đơn", s["da_tru"], 0.0)
	la("đã hoàn", s["da_hoan"], 17760000.0)
	la("khả dụng 0", s["kha_dung"], 0.0)
	# Đơn giữ chỗ + chờ hoàn một phần.
	s = tk.tong_so([{"docstatus": 1, "tong": 10000000, "con": 10000000}, {"docstatus": 0, "tong": 2000000}], 3000000, 4000000)
	la("khả dụng = con - giữ - chờ hoàn", s["kha_dung"], 3000000.0)
	la("khả dụng tạm thêm phiếu chờ ghi sổ", s["kha_dung_tam"], 5000000.0)
	la("tham số cũ hai đối số vẫn chạy", tk.tong_so(nap, 0)["kha_dung"], 17760000.0)


@ca("v851 tối đa hoàn: không vượt phần cọc Giám đốc trừ yêu cầu khác, không vượt khả dụng")
def _():
	la("đủ cả hai", hc.toi_da_hoan(17760000, 0, 20000000), 17760000.0)
	la("khả dụng ít hơn vì đơn giữ chỗ", hc.toi_da_hoan(17760000, 0, 5000000), 5000000.0)
	la("trừ yêu cầu khác", hc.toi_da_hoan(17760000, 7760000, 20000000), 10000000.0)
	la("âm thì 0", hc.toi_da_hoan(1000000, 2000000, 5000000), 0.0)


@ca("v851 kiểm yêu cầu: số nguyên dương, không quá tối đa, lý do, ngân hàng, số TK, tên")
def _():
	ok = dict(so_tien=5000000, toi_da=17760000, ly_do="tra_du", dien_giai="", ngan_hang="Ngân hàng Mẫu",
		so_tk="0123 456 789", ten_tk="NGUYEN VAN MAU")
	la("hợp lệ", hc.kiem_yeu_cau(**ok), "")
	for sua, tim in (({"so_tien": 0}, "lớn hơn 0"), ({"so_tien": 1000.5}, "số nguyên"),
			({"so_tien": "abc"}, "lớn hơn 0"), ({"toi_da": 0}, "Nạp thêm"),
			({"so_tien": 20000000}, "tối đa 17.760.000"), ({"ly_do": "lung_tung"}, "lý do"),
			({"ly_do": "khac"}, "Diễn giải"), ({"ngan_hang": ""}, "ngân hàng"),
			({"so_tk": "12-34"}, "6 tới 20"), ({"so_tk": "1" * 21}, "6 tới 20"), ({"ten_tk": " "}, "tên chủ")):
		x = dict(ok)
		x.update(sua)
		dung("chặn %s" % sua, tim in hc.kiem_yeu_cau(**x))
	x = dict(ok, ly_do="khac", dien_giai="khách xin lại")
	la("Khác có diễn giải thì qua", hc.kiem_yeu_cau(**x), "")


@ca("v851 mã phiếu trong nội dung chuyển khoản: không dấu cách, khớp sao kê bỏ dấu, chữ thường")
def _():
	la("mã gọn", hc.ma_gon("HC-2026-00042"), "HC202600042")
	la("nội dung", hc.noi_dung_ck("HC-2026-00042"), "THE VAGABOND HOAN COC HC202600042")
	dung("khớp mô tả ngân hàng chèn dấu", hc.khop_mo_ta("MBVCB.123.the vagabond hoan coc hc-2026-00042.CT tu 0000", "HC-2026-00042"))
	dung("không khớp mã khác", not hc.khop_mo_ta("THE VAGABOND HOAN COC HC202600043", "HC-2026-00042"))
	dung("mã rỗng không khớp", not hc.khop_mo_ta("bất kỳ", ""))


@ca("v851 chọn dòng tiền ra: đúng số, có mã, chưa dùng, CHỈ từ TK cá nhân Giám đốc (Codex #819 P1)")
def _():
	ten = "HC-2026-00042"
	g = [
		{"name": "BT-1", "withdrawal": 17760000, "description": "HOAN COC HC202600042", "bank_account": "MB Cong ty", "date": "2026-12-16"},
		{"name": "BT-5", "withdrawal": 17760000, "description": "HOAN COC HC202600042", "bank_account": "MB nhan vien khac", "date": "2026-12-16"},
		{"name": "BT-2", "withdrawal": 17760000, "description": "hoan coc HC-2026-00042", "bank_account": "MB ca nhan GD", "date": "2026-12-17"},
		{"name": "BT-3", "withdrawal": 1776000, "description": "HOAN COC HC202600042", "bank_account": "MB ca nhan GD", "date": "2026-12-16"},
		{"name": "BT-4", "withdrawal": 17760000, "description": "chuyen tien", "bank_account": "MB ca nhan GD", "date": "2026-12-16"},
	]
	d, cb = hc.chon_gd_ra(g, 17760000, ten, {"MB ca nhan GD"})
	la("chọn dòng TK cá nhân Giám đốc, mã có gạch vẫn khớp", (d or {}).get("name"), "BT-2")
	la("không cảnh báo", cb, "")
	d, cb = hc.chon_gd_ra(g, 17760000, ten, {"MB ca nhan GD"}, da_dung={"BT-2"})
	la("dòng đã dùng thì bỏ", d, None)
	dung("chỉ còn dòng TK công ty, TK người khác: cảnh báo, không ghi", "KHÔNG ghi sổ" in cb)
	d, cb = hc.chon_gd_ra(g[1:2], 17760000, ten, {"MB ca nhan GD"})
	la("TK cá nhân người khác không được nhận", d, None)
	dung("cảnh báo nêu tài khoản", "MB nhan vien khac" in cb)
	d, cb = hc.chon_gd_ra(g, 17760000, ten, set())
	la("chưa khai TK Giám đốc thì không tự ghi", d, None)
	d, cb = hc.chon_gd_ra(g[3:], 17760000, ten, {"MB ca nhan GD"})
	la("sai số tiền hoặc thiếu mã thì không nhận", (d, cb), (None, ""))


@ca("v851 dò tiền ra: lấy ứng viên theo số tiền, ngày, KHÔNG lọc LIKE mã liền (Codex #819 P2)")
def _():
	loc = {}

	def ga(dt, filters=None, fields=None, order_by=None, limit_page_length=None):
		loc.update(filters)
		return []

	fr = NS(get_all=ga, utils=NS(add_days=lambda d, n: "2026-12-15"))
	with patch.object(hc, "frappe", fr):
		hc._gd_ung_vien(D(name="HC-2026-00042", so_tien=17760000, creation="2026-12-16 10:00:00"))
	la("không lọc theo mô tả", "description" in loc, False)
	la("lọc đúng số tiền, từ ngày gửi trừ một", (loc.get("withdrawal"), loc.get("date")), (17760000.0, [">=", "2026-12-15"]))


@ca("v851 cọc thành tiền dư: hợp đồng đã thu đủ trong khi cọc còn")
def _():
	hd = [{"name": "HD1", "ten": "HĐ-01", "gia_tri": 30000000, "da_thu": 10000000},
		{"name": "HD2", "ten": "HĐ-02", "gia_tri": 30551000, "da_thu": 30551000}]
	la("chọn hợp đồng thu đủ", (hc.coc_du(17760000, hd) or {}).get("name"), "HD2")
	la("cọc hết thì không báo", hc.coc_du(0, hd), None)
	la("hợp đồng giá trị 0 không tính", hc.coc_du(1, [{"gia_tri": 0, "da_thu": 0}]), None)


@ca("v851 giữ phần chờ hoàn khỏi đơn mới: bớt dòng cọc Giám đốc cũ nhất trước, nguồn khác không đụng")
def _():
	nguon = [
		{"ten": "PE|PE-1|", "con": 3000000, "ngay": "2026-12-01", "coc_gd": False},
		{"ten": "JE|JE-2|r2", "con": 5000000, "ngay": "2026-12-07", "coc_gd": True},
		{"ten": "JE|JE-1|r1", "con": 4000000, "ngay": "2026-12-02", "coc_gd": True},
	]
	la("giữ đủ", tk.giu_hoan(nguon, 6000000), 0.0)
	la("dòng Giám đốc cũ nhất về 0", nguon[2]["con"], 0.0)
	la("dòng Giám đốc sau còn 3 triệu", nguon[1]["con"], 3000000.0)
	la("phiếu nạp công ty không đụng", nguon[0]["con"], 3000000.0)
	la("thiếu thì trả phần thiếu", tk.giu_hoan([{"con": 1000, "coc_gd": True, "ngay": "a", "ten": "x"}], 5000), 4000.0)


@ca("v851 hook ghi sổ đơn: đơn mới không cấn vào phần cọc đang chờ hoàn")
def _():
	adv = [
		D(reference_type="Journal Entry", reference_name="JE-COC", reference_row="r1", amount=5000000),
		D(reference_type="Payment Entry", reference_name="PE-NAP", reference_row=None, amount=2000000, paid_to="131"),
	]
	nap_ = [{"loai": "Journal Entry", "name": "JE-COC", "docstatus": 1},
		{"loai": "Payment Entry", "name": "PE-NAP", "docstatus": 1}]

	def gv(dt, n, f):
		return "gd_thu_ho" if (n, f) == ("JE-COC", tk.O_NGUON) else "2026-12-0%s" % (1 if n == "JE-COC" else 2)

	fr = NS(throw=_nem, db=NS(get_value=gv))

	def chay(tong, cho):
		d = D(name="SINV-T", customer="KH-T", company="C", grand_total=tong, vgb_pt_thanh_toan=tk.PT_SO_DU,
			vgb_huy=0, custom_pancake_display_id="")
		d.get = lambda k, mac=None: dict.get(d, k, mac)
		d.get_advance_entries = lambda include_unallocated=True: adv
		d.advances = []
		d.set = lambda k, v: d.__setitem__(k, list(v))
		d.append = lambda k, v: d[k].append(v)
		d.calculate_taxes_and_totals = lambda: None
		with patch.object(tk, "frappe", fr), patch.object(tk, "cac_phieu_nap", lambda k, cty=None: nap_), \
				patch.object(tk, "_dong_cua", lambda doc: []), \
				patch.object(tk, "so_du_khach", lambda k, tru=None, cty=None: tk.tong_so([], 0)), \
				patch.object(tk, "_hoan", lambda *a, **k: ({"KH-T": cho}, {})):
			tk.can_tru_khi_ghi_so(d)
		return [(a["reference_name"], a["allocated_amount"]) for a in d.advances]

	la("không chờ hoàn: cấn cọc trước", chay(1000000, 0), [("JE-COC", 1000000.0)])
	la("chờ hoàn 4,5 triệu: cọc chỉ còn 500 nghìn, phần còn lại từ phiếu nạp khác",
		chay(1000000, 4500000), [("JE-COC", 500000.0), ("PE-NAP", 500000.0)])
	try:
		chay(3000000, 5000000)
	except Chan as e:
		dung("thiếu thì chặn", "Chưa đủ" in str(e) or "cần trừ" in str(e))
	else:
		dung("cọc đang chờ hoàn hết, đơn 3 triệu phải bị chặn", False)


@ca("v851 tin nhắn: nhóm kế toán có số tiền và nội dung CK, không số tài khoản; nhóm Sales không số tiền")
def _():
	tieu, dong = hc.soan_tin_ke_toan("HC-2026-00042", "Công ty Mẫu", 17760000, "tra_du", "", "Hợp đồng HĐ-01 đã thu đủ", "sales@mau.vn")
	dung("tiêu đề có số tiền", "17.760.000" in tieu and "HC-2026-00042" in tieu)
	chu = "\n".join(dong)
	dung("có nội dung CK", "THE VAGABOND HOAN COC HC202600042" in chu)
	dung("có căn cứ", "HĐ-01" in chu)
	dung("nói rõ chuyển từ TK cá nhân Giám đốc", "TK cá nhân Giám đốc" in chu)
	tieu, dong = hc.soan_tin_sales("HC-2026-00042", "Công ty Mẫu")
	chu = tieu + "\n".join(dong)
	import re
	dung("tin Sales không có số tiền, số tài khoản", not re.search(r"[0-9]{3}", chu.replace("HC-2026-00042", "")))


class _Db(object):
	def __init__(self):
		self.sql_log = []
		self.commit_n = 0
		self.khoa = 1

	def sql(self, q, a=None, **k):
		self.sql_log.append(q)
		if "get_lock" in q:
			return ((self.khoa,),)
		return ()

	def commit(self):
		self.commit_n += 1

	def exists(self, dt, n=None):
		return True

	def get_value(self, dt, loc, f=None, as_dict=False):
		return None


@ca("v851 tạo yêu cầu: đọc số dư SAU khoá; khoá bận thì không tạo; chặn vượt tối đa; gửi lại cùng mã thì trả phiếu cũ")
def _():
	db = _Db()
	thu_tu = []
	tao_ra = []

	class Doc(D):
		flags = NS()

		def insert(self, ignore_permissions=False):
			self.name = "HC-2026-00001"
			tao_ra.append(self)

		def db_set(self, k, v, update_modified=True):
			self[k] = v

	fr = NS(db=db, throw=_nem, session=NS(user="sales@mau.vn"), new_doc=lambda dt: Doc(doctype=dt),
		flags=NS(), log_error=lambda *a, **k: None)

	def toi_da(khach, tru=None):
		thu_tu.append(("toi_da", len([q for q in db.sql_log if "get_lock" in q])))
		return 10000000, 10000000, {}

	ma = "a" * 32
	goi = dict(khach="KH-T", so_tien=5000000, ly_do="tra_du", ngan_hang="NH", so_tk="0123456789", ten_tk="Mau", ma_lan=ma)
	with patch.object(hc, "frappe", fr), patch.object(hc, "_quyen_ban", lambda: None), \
			patch.object(hc, "_toi_da", toi_da), patch.object(hc, "_bao_ke_toan", lambda d: thu_tu.append(("bao", d.name))), \
			patch.object(hc, "_phieu_theo_ma_lan", lambda m: None), patch.object(tk, "_cong_ty", lambda: "C"):
		kq = hc.tao(**goi)
		la("tạo được", kq["name"], "HC-2026-00001")
		la("đọc tối đa sau khi lấy khoá", thu_tu[0], ("toi_da", 1))
		la("báo kế toán", thu_tu[-1], ("bao", "HC-2026-00001"))
		la("nội dung CK có mã", tao_ra[0]["noi_dung_ck"], "THE VAGABOND HOAN COC HC202600001")
		la("số TK gọn, tên viết hoa", (tao_ra[0]["so_tk"], tao_ra[0]["ten_tk"]), ("0123456789", "MAU"))
		dung("nhả khoá", any("release_lock" in q for q in db.sql_log))
		try:
			hc.tao(**dict(goi, so_tien=12000000))
		except Chan as e:
			dung("vượt tối đa thì chặn", "tối đa" in str(e))
		else:
			dung("vượt tối đa phải chặn", False)
		db.khoa = 0
		try:
			hc.tao(**goi)
		except Chan as e:
			dung("khoá bận thì báo", "Đang có thao tác" in str(e))
		else:
			dung("khoá bận phải chặn", False)
		la("không tạo thêm", len(tao_ra), 1)
		try:
			hc.tao(**dict(goi, ma_lan="ngắn"))
		except Chan as e:
			dung("mã lần hỏng thì chặn", "Tải lại app" in str(e))
	db.khoa = 1
	with patch.object(hc, "frappe", fr), patch.object(hc, "_quyen_ban", lambda: None), \
			patch.object(hc, "_toi_da", toi_da), \
			patch.object(hc, "_phieu_theo_ma_lan", lambda m: D(name="HC-2026-00001", khach="KH-T", so_tien=5000000)):
		la("gửi lại cùng mã thì trả phiếu cũ", hc.tao(**goi), {"ok": 1, "name": "HC-2026-00001", "trung": 1})
		try:
			hc.tao(**dict(goi, so_tien=4000000))
		except Chan as e:
			dung("cùng mã khác số tiền thì chặn", "đã gửi yêu cầu" in str(e))
	la("không tạo thêm khi gửi lại", len(tao_ra), 1)


@ca("v851 huỷ: chỉ khi còn Chờ chuyển, phải có lý do")
def _():
	ghi = {}
	tt = {"v": hc.TT_CHO}
	db = NS(sql=lambda q, a=None: ((tt["v"],),), set_value=lambda dt, n, v: ghi.update(v), commit=lambda: None)
	fr = NS(db=db, throw=_nem, session=NS(user="sales@mau.vn"),
		get_doc=lambda dt, n: D(name=n, so_tien=5000000, creation="2026-12-16 10:00:00"))
	with patch.object(hc, "frappe", fr), patch.object(hc, "_quyen_ban", lambda: None), \
			patch.object(hc, "_gd_ung_vien", lambda d, mot_phan=False: []), patch.object(hc, "_gd_da_dung", lambda t: set()):
		try:
			hc.huy("HC-1", "")
		except Chan as e:
			dung("thiếu lý do", "lý do" in str(e))
		tt["v"] = hc.TT_DA_CHUYEN
		try:
			hc.huy("HC-1", "khách đổi ý")
		except Chan as e:
			dung("tiền đã ra thì không huỷ", "Chờ chuyển" in str(e))
		la("chưa ghi gì", ghi, {})
		tt["v"] = hc.TT_CHO
		hc.huy("HC-1", "khách đổi ý")
		la("huỷ được", ghi.get("trang_thai"), hc.TT_HUY)


@ca("v851 ghi sổ tay: chỉ kế toán; Chờ chuyển phải có ảnh; đã ghi sổ thì trả lại không lập thêm")
def _():
	st = {"tt": hc.TT_CHO, "anh": 0, "goi": 0}
	db = NS(get_value=lambda dt, n, f: st["tt"], count=lambda dt, loc: st["anh"])
	fr = NS(db=db, throw=_nem, session=NS(user="kt@mau.vn"), parse_json=lambda s: [])

	def ghi_mot(ten, cach=""):
		st["goi"] += 1
		return "JE-1"

	with patch.object(hc, "frappe", fr), patch.object(hc, "ghi_so_mot", ghi_mot):
		with patch.object(hc, "_la_ke_toan", lambda: False):
			try:
				hc.ghi_so("HC-1")
			except Chan as e:
				dung("không phải kế toán thì chặn", "Chỉ kế toán" in str(e))
		with patch.object(hc, "_la_ke_toan", lambda: True):
			try:
				hc.ghi_so("HC-1")
			except Chan as e:
				dung("chờ chuyển thiếu ảnh thì chặn", "Đính ảnh" in str(e))
			la("chưa ghi", st["goi"], 0)
			st["anh"] = 1
			hc.ghi_so("HC-1")
			la("có ảnh thì ghi", st["goi"], 1)
			st["tt"], st["anh"] = hc.TT_DA_CHUYEN, 0
			hc.ghi_so("HC-1")
			la("máy đã thấy tiền ra thì không cần ảnh", st["goi"], 2)
			st["tt"] = hc.TT_GHI_SO
			la("đã ghi sổ thì trả trùng", hc.ghi_so("HC-1"), {"ok": 1, "trung": 1})
			la("không lập thêm", st["goi"], 2)


@ca("v851 huỷ khi tiền đã ra mà chưa tới nhịp quét: thấy dòng khớp mã thì chặn, từ mọi tài khoản (Codex #819 vòng 2 P1)")
def _():
	ghi = {}
	db = NS(sql=lambda q, a=None: ((hc.TT_CHO,),), set_value=lambda dt, n, v: ghi.update(v), commit=lambda: None)
	fr = NS(db=db, throw=_nem, session=NS(user="sales@mau.vn"),
		get_doc=lambda dt, n: D(name=n, so_tien=5000000, creation="2026-12-16 10:00:00"))
	ds = [{"name": "BT-9", "withdrawal": 5000000, "description": "THE VAGABOND HOAN COC HC-2026-00001",
		"bank_account": "TK cong ty", "date": "2026-12-16"}]
	dung_roi = {"v": set()}
	with patch.object(hc, "frappe", fr), patch.object(hc, "_quyen_ban", lambda: None), \
			patch.object(hc, "_gd_ung_vien", lambda d, mot_phan=False: ds), patch.object(hc, "_gd_da_dung", lambda t: dung_roi["v"]):
		try:
			hc.huy("HC-2026-00001", "khách đổi ý")
			dung("phải chặn", False)
		except Chan as e:
			dung("báo tiền đã chuyển", "đã chuyển" in str(e) and "BT-9" in str(e))
		la("không đổi trạng thái", ghi, {})
		# Dòng đó đã thuộc phiếu khác thì không chặn phiếu này.
		dung_roi["v"] = {"BT-9"}
		hc.huy("HC-2026-00001", "khách đổi ý")
		la("huỷ được khi dòng thuộc phiếu khác", ghi.get("trang_thai"), hc.TT_HUY)
	la("thuần: sai số tiền thì không chặn", hc.gd_chan_huy(ds, 4000000, "HC-2026-00001"), None)
	la("thuần: mã khác thì không chặn", hc.gd_chan_huy(ds, 5000000, "HC-2026-00002"), None)


@ca("v851 TK cá nhân Giám đốc lấy từ ô Cài đặt, không theo sổ cái phải thu (SePay buộc sổ cái 141; Codex #819 vòng 2 P2)")
def _():
	from vagabond import lib

	cfg_goc = lib.cfg
	bang = {"MB GD": {"is_company_account": 0, "disabled": 0}, "MB CTY": {"is_company_account": 1, "disabled": 0},
		"MB TAT": {"is_company_account": 0, "disabled": 1}}
	fr = NS(db=NS(get_value=lambda dt, n, f, as_dict=False: bang.get(n)))
	try:
		with patch.object(hc, "frappe", fr):
			for ten, mong in (("MB GD", {"MB GD"}), ("MB CTY", set()), ("MB TAT", set()), ("", set()), ("KHONG CO", set())):
				lib.cfg = lambda t=ten: {"tk_gd_thu_ho": "1388 - GD", "tk_nh_ca_nhan_gd": t}
				la("ô Cài đặt %r" % ten, hc._tk_gd(), mong)
	finally:
		lib.cfg = cfg_goc
	f = [x for x in tk.TRUONG_MOI["Vagabond Settings"] if x["fieldname"] == "tk_nh_ca_nhan_gd"]
	la("có ô Cài đặt, liên kết Bank Account", (len(f), f and f[0]["options"]), (1, "Bank Account"))
	from vagabond import cai_dat_loi

	la("ô chọn chỉ TK không phải công ty", cai_dat_loi.LOC_LIEN_KET.get("tk_nh_ca_nhan_gd"),
		{"is_company_account": 0, "disabled": 0})


@ca("v868 dò tiền ra chạy đồng thời: đọc trạng thái SAU khoá khách, lượt sau không kéo Đã ghi sổ về Đã chuyển (Codex #819 vòng 3 P1)")
def _():
	kho = {"tt": hc.TT_CHO}
	ghi, goi_ghi_so, thu_tu, giu = [], [], [], []

	def sql(q, a=None):
		if "get_lock" in q:
			thu_tu.append("khoa")
			# Lượt kia (nút Dò lại) vừa ghi sổ xong trong lúc lượt này chờ khoá.
			kho["tt"] = hc.TT_GHI_SO
			return ((1,),)
		if "for update" in q:
			thu_tu.append("khoa_dong")
		return ()

	def get_doc(dt, n):
		thu_tu.append("doc")
		return D(name=n, khach="KH-MAU", so_tien=5000000, trang_thai=kho["tt"], canh_bao="",
			creation="2026-12-16 10:00:00")

	db = NS(sql=sql, get_value=lambda dt, n, f, *a, **k: "KH-MAU" if f == "khach" else kho["tt"],
		set_value=lambda dt, n, v, *a, **k: ghi.append(v), commit=lambda: None, rollback=lambda: None)
	fr = NS(db=db, get_doc=get_doc, throw=_nem)
	ds = [{"name": "BT-1", "withdrawal": 5000000, "description": "HOAN COC HC202600001",
		"bank_account": "MB GD", "date": "2026-12-16"}]
	with patch.object(hc, "frappe", fr), patch.object(hc, "_gd_ung_vien", lambda d, mot_phan=False: ds), \
			patch.object(hc, "_gd_da_dung", lambda t: set()), \
			patch.object(hc, "ghi_so_mot", lambda t, cach="": goi_ghi_so.append(t)):
		kq = hc.do_mot("HC-2026-00001", {"MB GD"})
	la("trả trạng thái mới đọc sau khoá", kq, hc.TT_GHI_SO)
	la("không ghi đè trạng thái", ghi, [])
	la("không lập thêm bút toán", goi_ghi_so, [])
	dung("đọc phiếu sau khi có khoá khách và khoá dòng",
		"doc" in thu_tu and thu_tu.index("khoa") < thu_tu.index("doc") and thu_tu.index("khoa_dong") < thu_tu.index("doc"))
	# Lượt đơn lẻ vẫn chạy: còn Chờ chuyển thì đánh dấu rồi ghi sổ.
	kho["tt"], ghi[:], thu_tu[:] = hc.TT_CHO, [], []
	db.sql = lambda q, a=None: ((1,),) if "get_lock" in q else ()
	with patch.object(hc, "frappe", fr), patch.object(hc, "_gd_ung_vien", lambda d, mot_phan=False: ds), \
			patch.object(hc, "_gd_da_dung", lambda t: set()), patch.object(hc, "now_datetime", lambda: "2026-12-16 11:00:00"), \
			patch.object(hc, "_giu_sao_ke", lambda d, dong, tk: giu.append(dong) or kho["tt"]), \
			patch.object(hc, "ghi_so_mot", lambda t, cach="": goi_ghi_so.append(t)):
		hc.do_mot("HC-2026-00001", {"MB GD"})
	la("đánh dấu Đã chuyển đúng dòng", (ghi[0]["trang_thai"], ghi[0]["gd_ra"]), (hc.TT_DA_CHUYEN, "BT-1"))
	la("gọi ghi sổ một lần", goi_ghi_so, ["HC-2026-00001"])
	la("giữ đúng dòng sao kê cho phiếu", giu, [[{"name": "BT-1", "phan_bo": 5000000.0}]])


@ca("hoàn cọc 18/12: tin kế toán ghi rõ kế toán chuyển từ TK cá nhân Giám đốc, không số tài khoản; tin đã xong có bút toán")
def _():
	import re
	tieu, dong = hc.soan_tin_ke_toan("HC-2026-00003", "Công ty Mẫu", 17760000, "tra_du", "", "", "sales@mau.vn")
	chu = tieu + " " + " ".join(dong)
	dung("có số tiền", "17.760.000" in tieu)
	dung("có nội dung CK đúng mã", hc.noi_dung_ck("HC-2026-00003") in chu)
	dung("kế toán chuyển từ TK cá nhân Giám đốc", "Kế toán chuyển trả từ TK cá nhân Giám đốc" in chu)
	dung("không có số tài khoản nhận", not re.search(r"\d{6,}", chu.replace("202600003", "")))
	tieu, dong = hc.soan_tin_ke_toan_xong("HC-2026-00003", "Công ty Mẫu", 17760000, "PKT-2026-00999", "Máy thấy tiền ra trên sao kê BT-1")
	chu = tieu + " " + " ".join(dong)
	dung("kế toán: có số tiền, bút toán, cách ghi", "17.760.000" in tieu and "PKT-2026-00999" in chu and "BT-1" in chu)


@ca("hoàn cọc 18/12: gửi yêu cầu thì báo kế toán; ghi sổ xong thì báo cả Sales lẫn kế toán, đúng mã tin")
def _():
	goi = []
	kz = NS(bao_hoac_ghi_loi=lambda loai, chu_de, tieu, dong, **kw: goi.append((kw.get("ma_tin"), kw.get("khoa"))))
	import sys
	d = D(name="HC-2026-00003", khach="KH-MAU", ten_khach="Công ty Mẫu", so_tien=5000000, ly_do="tra_du",
		dien_giai="", can_cu="", nguoi_gui="sales@mau.vn", phieu_ghi_so="PKT-1", cach_ghi_so="tay")
	fr = NS(utils=NS(get_url=lambda u: "https://mau.vn" + u), log_error=lambda *a, **k: goi.append(("LOI", a)),
		get_traceback=lambda: "")
	with patch.dict(sys.modules, {"vagabond.kenh_zalo": kz}), patch.object(hc, "frappe", fr):
		import vagabond
		cu = getattr(vagabond, "kenh_zalo", None)
		vagabond.kenh_zalo = kz
		try:
			hc._bao_ke_toan(d)
			hc._bao_sales(d.name, d.ten_khach)
			hc._bao_ke_toan_xong(d)
		finally:
			if cu is not None:
				vagabond.kenh_zalo = cu
			else:
				delattr(vagabond, "kenh_zalo")
	la("đủ ba tin, đúng mã, khoá riêng từng tin", goi, [
		("kt_hoan_tien", "hoan-coc:HC-2026-00003"),
		("bh_hoan_tien_xong", "hoan-coc-xong:HC-2026-00003"), ("kt_hoan_coc_xong", "hoan-coc-xong-kt:HC-2026-00003")])
	import re
	from pathlib import Path

	nguon = (Path(hc.__file__).parent / "kenh_zalo.py").read_text(encoding="utf-8")
	gop = (Path(hc.__file__).parent / "tin_gop.py").read_text(encoding="utf-8")
	for m, bp, gom in (("kt_hoan_coc_xong", "Hoá đơn, kế toán", "v2"),):
		dung("danh mục %s thuộc %s" % (m, bp), re.search(r'"%s": \("%s"' % (m, bp), nguon) is not None)
		dung("mã gom %s là %s" % (m, gom), '"%s": "%s"' % (m, gom) in gop)


@ca("v903 form Hoàn cọc: chọn ngân hàng trong hộp thì lưu TÊN ngân hàng, không phải cả dòng (lỗi [object Object] 18/12)")
def _():
	import json
	import os
	import shutil
	import subprocess
	from pathlib import Path

	if not shutil.which("node"):
		dung("máy kiểm có node", False)
		return
	goc = Path(hc.__file__).parent
	bep = goc / "public" / "js" / "bep"
	js = goc / "khung" / "kiem_thu" / "hanh_vi" / "hoan_coc_ngan_hang_901.js"
	r = subprocess.run(["node", str(js), str(bep / "00-nen.js"), str(bep / "55-so-du-tra-truoc.js")],
		capture_output=True, text=True, timeout=60, env=dict(os.environ))
	dung("node chạy được: " + r.stderr[-400:], r.returncode == 0)
	kq = json.loads(r.stdout or "{}")
	la("không lỗi khi chạy màn", kq.get("loi"), None)
	la("ô ngân hàng giữ chuỗi", kq.get("loai"), "string")
	la("đúng tên ngân hàng đã bấm", kq.get("ngan_hang"), "TCB - Ngân hàng thử B")
	dung("nút không hiện [object Object]", kq.get("co_object") is False)
	dung("nút hiện tên ngân hàng đã chọn", kq.get("nut_dung") is True)
	la("gửi lên máy chủ đúng tên ngân hàng", kq.get("gui_ngan_hang"), "TCB - Ngân hàng thử B")


@ca("v1023 dòng sao kê nối được: đúng TK cá nhân Giám đốc, tiền ra, không lớn hơn số hoàn, phải lấy trọn dòng")
def _():
	tk_gd = {"MB GD"}
	g = {"bank_account": "MB GD", "withdrawal": 3000000}
	la("một phần của khoản hoàn", hc.loi_dong_noi(g, 5000000, tk_gd), "")
	la("đúng bằng khoản hoàn", hc.loi_dong_noi(g, 3000000, tk_gd), "")
	dung("lớn hơn khoản hoàn", "lớn hơn" in hc.loi_dong_noi(g, 2999999, tk_gd))
	dung("sai tài khoản", "Không phải tiền ra từ TK cá nhân" in hc.loi_dong_noi(dict(g, bank_account="MB CTY"), 5000000, tk_gd))
	dung("chưa khai tài khoản", hc.loi_dong_noi(g, 5000000, set()) != "")
	dung("tiền vào", "tiền ra" in hc.loi_dong_noi({"bank_account": "MB GD", "withdrawal": 0, "deposit": 5}, 5000000, tk_gd))
	tien = {"BT-1": 3000000.0, "BT-2": 4000000.0}
	la("trọn hai dòng", hc.loi_phan_le([{"name": "BT-1", "phan_bo": 3000000}, {"name": "BT-2", "phan_bo": 4000000}], tien), "")
	dung("lấy một phần dòng thứ hai", "lớn hơn" in hc.loi_phan_le(
		[{"name": "BT-1", "phan_bo": 3000000}, {"name": "BT-2", "phan_bo": 2000000}], tien))


def _bo(*cac):
	import json

	return json.dumps({"dong": [{"name": n, "phan_bo": t} for n, t in cac], "chung_tu": []})


HAI_DONG = (("BT-1", 3000000), ("BT-2", 2000000))
DONG_GUI = '[{"name":"BT-1","phan_bo":3000000},{"name":"BT-2","phan_bo":2000000}]'


@ca("v1023 dòng đã nối phiếu hoàn cọc thì màn hoàn ứng coi là đã có chủ, đủ mọi dòng, kể cả phiếu cũ chỉ có một mã")
def _():
	from vagabond import ho_so_tt

	loc = []
	ds = [D(name="HC-1", gd_ra="BT-1", vgb_bo_sao_ke=_bo(*HAI_DONG)), D(name="HC-0", gd_ra="BT-9", vgb_bo_sao_ke=None)]
	fr = NS(get_all=lambda dt, filters=None, **k: loc.append(filters) or ds)
	with patch.object(hc, "frappe", fr):
		la("đủ ba dòng, đúng chủ", hc.gd_da_giu(), {"BT-1": "HC-1", "BT-2": "HC-1", "BT-9": "HC-0"})
		la("bỏ chính phiếu đang làm", hc._gd_da_dung("HC-1"), {"BT-9"})
		la("phiếu huỷ không giữ dòng", loc[0]["trang_thai"], ["!=", hc.TT_HUY])
		hs = NS(db=NS(sql=lambda *a, **k: [{"ma_giao_dich": "FT-MAU "}]))
		with patch.object(ho_so_tt, "frappe", hs):
			la("nguồn chung của Sao kê quỹ tạm ứng và tìm giao dịch", ho_so_tt._gd_da_gom(), {"FT-MAU", "BT-1", "BT-2", "BT-9"})


@ca("v1023 khoản hoàn ứng trỏ vào lệnh chuyển trả cọc thì bị chặn, nêu phiếu hoàn cọc")
def _():
	from vagabond import bo_sao_ke_db as bs
	from vagabond import hoan_ung_noi_bo as hu

	fr = NS(db=NS(sql=lambda *a, **k: ()), throw=_nem)
	g = D(name="BT-2", reference_number="FT-2")
	for ten, bo, cu, mong in (("đang giữ bằng bộ", [{"chu": hc.DT + "/HC-1"}], None, "HC-1"),
			("phiếu cũ chỉ có một mã", [], "HC-0", "HC-0"),
			("bộ của chứng từ khác", [{"chu": "Vagabond De Nghi Chi/TTNB-1"}], None, "bộ sao kê")):
		with patch.object(hu, "frappe", fr), patch.object(hu, "giao_dich", lambda ma: g), \
				patch.object(bs, "_cac_bo", lambda ma, khoa=False: bo), \
				patch.object(hc, "frappe", NS(db=NS(get_value=lambda *a, **k: cu))):
			try:
				hu.khoa_ma_giao_dich("FT-2")
			except Chan as e:
				dung("%s: câu báo nêu %s" % (ten, mong), mong in str(e))
			else:
				dung("%s phải bị chặn" % ten, False)


def _canh_noi(phieu, tt_sau_khoa=None, ke_toan=True, tk_gd=("MB GD",), ghi_so_loi=None):
	"""Chạy thật noi_sao_ke, bo_noi_sao_ke trên một phiếu giả; ghi lại mọi việc đã làm."""
	v = {"ghi": [], "so": [], "giu": [], "luu": [], "khoa": [], "chu_thich": []}

	class Doc(D):
		def add_comment(self, loai, chu):
			v["chu_thich"].append(chu)

	def sql(q, a=None):
		v["khoa"].append("lay" if "get_lock" in q else "nha")
		return ((1,),)

	def set_value(dt, ten, k, x=None, **kw):
		moi = k if isinstance(k, dict) else {k: x}
		v["ghi"].append(moi)
		phieu.update(moi)

	def giu(d, dong, tk):
		v["giu"].append((sorted(x["name"] for x in dong), set(tk), v["khoa"][-1]))
		return tt_sau_khoa or phieu["trang_thai"]

	def ghi_so_mot(ten, cach=""):
		v["so"].append(cach)
		if ghi_so_loi:
			raise Chan(ghi_so_loi)
		phieu["trang_thai"] = hc.TT_GHI_SO

	import json

	from vagabond import bo_sao_ke_db as bs

	db = NS(sql=sql, set_value=set_value, commit=lambda: None, rollback=lambda: None,
		get_value=lambda dt, n, f, *a, **k: phieu.get(f))
	fr = NS(db=db, throw=_nem, session=NS(user="kt@mau.vn"), get_doc=lambda dt, n: Doc(phieu),
		parse_json=json.loads, ValidationError=Chan, clear_last_message=lambda: None)
	cac = [patch.object(hc, "frappe", fr), patch.object(hc, "_la_ke_toan", lambda: ke_toan),
		patch.object(hc, "_tk_gd", lambda: set(tk_gd)), patch.object(hc, "_giu_sao_ke", giu),
		patch.object(hc, "ghi_so_mot", ghi_so_mot), patch.object(hc, "now_datetime", lambda: "2026-12-24 17:00:00"),
		patch.object(bs, "luu", lambda d, dong, ct=None: v["luu"].append(dong))]
	return v, cac


def _chay(cac, ham):
	from contextlib import ExitStack

	with ExitStack() as x:
		for c in cac:
			x.enter_context(c)
		try:
			return ham(), ""
		except Chan as e:
			return None, str(e)


def _phieu(**k):
	return dict(dict(name="HC-1", khach="KH-MAU", so_tien=5000000, trang_thai=hc.TT_CHO, gd_ra=None,
		vgb_bo_sao_ke=None, canh_bao=""), **k)


@ca("v1023 nối sao kê: phiếu chờ chuyển thì ghi sổ luôn; phiếu đã ghi sổ thì chỉ giữ dòng, KHÔNG lập thêm bút toán")
def _():
	p = _phieu()
	v, cac = _canh_noi(p)
	kq, loi = _chay(cac, lambda: hc.noi_sao_ke("HC-1", DONG_GUI))
	la("không lỗi", (loi, kq["ok"], kq["loi"], kq["trang_thai"]), ("", 1, "", hc.TT_GHI_SO))
	la("giữ đủ hai dòng, trong lúc có khoá khách", v["giu"], [(["BT-1", "BT-2"], {"MB GD"}, "lay")])
	la("đánh dấu đã thấy tiền", (v["ghi"][0]["trang_thai"], v["ghi"][0]["gd_ra"]), (hc.TT_DA_CHUYEN, "BT-1"))
	la("ghi sổ một lần, có tên người duyệt", (len(v["so"]), "kt@mau.vn" in v["so"][0]), (1, True))
	la("nhả khoá", v["khoa"][-1], "nha")
	dung("lưu vết trên phiếu", "BT-1, BT-2" in v["chu_thich"][0])

	p = _phieu(trang_thai=hc.TT_GHI_SO)
	v, cac = _canh_noi(p)
	kq, loi = _chay(cac, lambda: hc.noi_sao_ke("HC-1", DONG_GUI))
	la("phiếu đã ghi sổ: nối được", (loi, kq["trang_thai"], len(v["giu"])), ("", hc.TT_GHI_SO, 1))
	la("không ghi sổ lần hai", v["so"], [])
	dung("không đổi trạng thái", all("trang_thai" not in x for x in v["ghi"]))

	# Lượt khác vừa ghi sổ xong trong lúc lượt này chờ khoá dòng sao kê.
	v, cac = _canh_noi(_phieu(), tt_sau_khoa=hc.TT_GHI_SO)
	kq, loi = _chay(cac, lambda: hc.noi_sao_ke("HC-1", DONG_GUI))
	la("trạng thái đọc sau khoá: không ghi sổ, không kéo lùi", (v["so"], "trang_thai" in v["ghi"][0]), ([], False))


@ca("v1023 nối sao kê bị chặn: không phải kế toán, chưa khai TK, phiếu huỷ, huỷ đua, đã nối dòng khác; bấm lại thì trả trùng")
def _():
	def thu(phieu, tim, **k):
		v, cac = _canh_noi(phieu, **k)
		kq, loi = _chay(cac, lambda: hc.noi_sao_ke("HC-1", DONG_GUI))
		dung("báo %r, được %r" % (tim, loi), tim in loi and kq is None)
		la("không ghi gì (%s)" % tim, (v["ghi"], v["so"]), ([], []))

	thu(_phieu(), "Chỉ kế toán", ke_toan=False)
	thu(_phieu(), "Tài khoản ngân hàng cá nhân Giám đốc", tk_gd=())
	thu(_phieu(trang_thai=hc.TT_HUY), "đã huỷ")
	thu(_phieu(), "vừa bị huỷ", tt_sau_khoa=hc.TT_HUY)
	thu(_phieu(trang_thai=hc.TT_GHI_SO, gd_ra="BT-7", vgb_bo_sao_ke=_bo(("BT-7", 5000000))), "đã nối sao kê")
	v, cac = _canh_noi(_phieu(trang_thai=hc.TT_GHI_SO, gd_ra="BT-1", vgb_bo_sao_ke=_bo(*reversed(HAI_DONG))))
	kq, loi = _chay(cac, lambda: hc.noi_sao_ke("HC-1", DONG_GUI))
	la("bấm lại cùng các dòng", (loi, kq.get("trung"), v["giu"], v["ghi"]), ("", 1, [], []))


@ca("v1023 nối được nhưng ghi sổ hỏng: dòng vẫn được giữ, trả câu lỗi và lưu cảnh báo trên phiếu")
def _():
	import sys

	p = _phieu()
	v, cac = _canh_noi(p, ghi_so_loi="Kỳ kế toán đã khoá")
	with patch.dict(sys.modules, {"vagabond.loi_csdl": NS(chet_giao_dich=lambda e: False)}):
		kq, loi = _chay(cac, lambda: hc.noi_sao_ke("HC-1", DONG_GUI))
	la("không ném lỗi", loi, "")
	dung("trả câu lỗi", "Kỳ kế toán đã khoá" in kq["loi"])
	la("còn Đã thấy tiền ra để bấm ghi lại", kq["trang_thai"], hc.TT_DA_CHUYEN)
	dung("cảnh báo nằm trên phiếu", "Kỳ kế toán đã khoá" in p["canh_bao"])

	# Mất phản hồi, kế toán bấm Gán lại đúng các dòng cũ (Codex #991): phải ghi sổ tiếp, không báo xong suông.
	p["vgb_bo_sao_ke"] = _bo(*HAI_DONG)
	v, cac = _canh_noi(p, ghi_so_loi="Kỳ kế toán đã khoá")
	with patch.dict(sys.modules, {"vagabond.loi_csdl": NS(chet_giao_dich=lambda e: False)}):
		kq, loi = _chay(cac, lambda: hc.noi_sao_ke("HC-1", DONG_GUI))
	la("bấm lại vẫn hỏng: trả lại câu lỗi, chưa ghi sổ", (loi, "Kỳ kế toán đã khoá" in kq["loi"], kq["trang_thai"]), ("", True, hc.TT_DA_CHUYEN))
	v, cac = _canh_noi(p)
	kq, loi = _chay(cac, lambda: hc.noi_sao_ke("HC-1", DONG_GUI))
	la("bấm lại khi hết vướng: ghi sổ một lần, không giữ dòng lần nữa", (loi, kq["loi"], kq["trang_thai"], len(v["so"]), v["giu"]),
		("", "", hc.TT_GHI_SO, 1, []))
	la("nhả khoá khách trước khi ghi sổ", v["khoa"], ["lay", "nha"])


@ca("v1023 bỏ nối: trả dòng về sao kê; phiếu đã ghi sổ giữ nguyên trạng thái; phiếu chưa ghi sổ về Chờ chuyển")
def _():
	for tt, sau in ((hc.TT_GHI_SO, hc.TT_GHI_SO), (hc.TT_DA_CHUYEN, hc.TT_CHO)):
		p = _phieu(trang_thai=tt, gd_ra="BT-1", vgb_bo_sao_ke=_bo(*HAI_DONG))
		v, cac = _canh_noi(p)
		kq, loi = _chay(cac, lambda: hc.bo_noi_sao_ke("HC-1"))
		la("%s: nhả cả bộ" % tt, (loi, v["luu"], p["gd_ra"], p["trang_thai"]), ("", [[]], None, sau))
	v, cac = _canh_noi(_phieu())
	kq, loi = _chay(cac, lambda: hc.bo_noi_sao_ke("HC-1"))
	la("chưa nối gì thì không làm gì", (kq, v["luu"], v["ghi"]), ({"ok": 1, "trung": 1}, [], []))
	v, cac = _canh_noi(_phieu(gd_ra="BT-1"), ke_toan=False)
	kq, loi = _chay(cac, lambda: hc.bo_noi_sao_ke("HC-1"))
	dung("không phải kế toán thì chặn", "Chỉ kế toán" in loi and not v["luu"])


@ca("v1023 máy thấy tiền ra nhưng dòng đã nằm ở hồ sơ hoàn ứng: không ghi sổ hoàn cọc, để cảnh báo cho kế toán")
def _():
	p = _phieu(name="HC-2026-00001", creation="2026-12-16 10:00:00")
	v, cac = _canh_noi(p)
	ds = [{"name": "BT-1", "withdrawal": 5000000, "description": "HOAN COC HC202600001", "bank_account": "MB GD"}]

	def giu(d, dong, tk):
		raise Chan("Giao dịch BT-1: Giao dịch đã được APP-MAU sử dụng.")

	cac += [patch.object(hc, "_gd_ung_vien", lambda d, mot_phan=False: ds), patch.object(hc, "_gd_da_dung", lambda t: set()),
		patch.object(hc, "_giu_sao_ke", giu)]
	kq, loi = _chay(cac, lambda: hc.do_mot("HC-2026-00001", {"MB GD"}))
	la("vẫn Chờ chuyển, không ghi sổ", (loi, kq, v["so"]), ("", hc.TT_CHO, []))
	dung("cảnh báo nêu hồ sơ đang dùng", "APP-MAU" in p["canh_bao"])


@ca("v1023 màn Phiếu hoàn cọc: bấm Nối sao kê, chọn hai lệnh, gửi đúng hai dòng; bỏ nối; người không phải kế toán không có nút")
def _():
	import json
	import shutil
	import subprocess
	from pathlib import Path

	if not shutil.which("node"):
		dung("máy kiểm có node", False)
		return
	js = Path(hc.__file__).parent / "khung" / "kiem_thu" / "hanh_vi" / "hoan_coc_noi_sao_ke_1023.js"
	r = subprocess.run(["node", str(js)], capture_output=True, text=True, timeout=60)
	dung("node chạy đạt: " + (r.stdout + r.stderr)[-900:], r.returncode == 0)
	la("đủ ca, không ca hỏng", json.loads(r.stdout.strip().splitlines()[-1]) if r.returncode == 0 else None, {"dat": 11, "hong": 0})


@ca("v1023 huỷ: đã chuyển trả một phần, lệnh mang mã phiếu, thì không cho huỷ")
def _():
	ds = [{"name": "BT-1", "withdrawal": 2000000, "description": "HOAN COC HC202600001", "bank_account": "MB GD", "date": "2026-12-16"}]
	la("lệnh một phần có mã thì chặn", (hc.gd_chan_huy(ds, 5000000, "HC-2026-00001") or {}).get("name"), "BT-1")
	la("mã phiếu khác thì không", hc.gd_chan_huy(ds, 5000000, "HC-2026-00002"), None)
	la("lệnh lớn hơn khoản hoàn thì không phải của phiếu", hc.gd_chan_huy(ds, 1000000, "HC-2026-00001"), None)
	hoi = []
	db = NS(sql=lambda q, a=None: ((hc.TT_CHO,),), set_value=lambda *a: hoi.append("HUY"), commit=lambda: None)
	fr = NS(db=db, throw=_nem, session=NS(user="sales@mau.vn"), get_doc=lambda dt, n: D(name=n, so_tien=5000000, creation="2026-12-16"))
	with patch.object(hc, "frappe", fr), patch.object(hc, "_quyen_ban", lambda: None), patch.object(hc, "_gd_da_dung", lambda t: set()), \
			patch.object(hc, "_gd_ung_vien", lambda d, mot_phan=False: ds if mot_phan else []):
		try:
			hc.huy("HC-2026-00001", "khách đổi ý")
		except Chan as e:
			dung("câu báo ghi đúng số của lệnh đã ra", "2.000.000" in str(e))
	la("không huỷ", hoi, [])


@ca("v1023 sao kê về sau khi ghi sổ bằng ảnh: các lệnh mang mã cộng đủ thì máy tự nối, không ghi sổ thêm; thiếu, sai TK thì để kế toán")
def _():
	def g(ten, tien, tk="MB GD"):
		return {"name": ten, "withdrawal": tien, "description": "HOAN COC HC202600001", "bank_account": tk, "date": "2026-12-16"}

	def thu(ds, phieu=None, loi=None):
		p = _phieu(**dict(dict(name="HC-2026-00001", trang_thai=hc.TT_GHI_SO, creation="2026-12-16"), **(phieu or {})))
		v, cac = _canh_noi(p)
		cac += [patch.object(hc, "_gd_ung_vien", lambda d, mot_phan=False: ds), patch.object(hc, "_gd_da_dung", lambda t: set())]
		if loi:
			def giu(*a):
				raise Chan(loi)
			cac.append(patch.object(hc, "_giu_sao_ke", giu))
		kq, _l = _chay(cac, lambda: hc.noi_sau_ghi_so("HC-2026-00001", {"MB GD"}))
		return kq, v, p

	kq, v, p = thu([g("BT-1", 3000000), g("BT-2", 2000000)])
	la("hai lệnh cộng đủ thì nối", (kq, v["giu"][0][0], p["gd_ra"]), (True, ["BT-1", "BT-2"], "BT-1"))
	la("không ghi sổ thêm, giữ trạng thái, nhả khoá", (v["so"], p["trang_thai"], v["khoa"][-1]), ([], hc.TT_GHI_SO, "nha"))
	for ten, ds, ph, loi in (("thiếu tiền", [g("BT-1", 3000000)], None, None), ("một lệnh từ TK khác", [g("BT-1", 3000000), g("BT-2", 2000000, "MB CTY")], None, None),
			("phiếu chờ chuyển", [g("BT-1", 5000000)], {"trang_thai": hc.TT_CHO}, None),
			("đã nối rồi", [g("BT-1", 5000000)], {"gd_ra": "BT-9"}, None), ("lệnh đã ở hoàn ứng", [g("BT-1", 5000000)], None, "đã được APP-MAU sử dụng")):
		kq, v, p = thu(ds, ph, loi)
		la("%s: không tự nối" % ten, (kq, v["ghi"], v["so"]), (False, [], []))


@ca("v1023 nhắc phiếu hoàn cọc chưa nối: ở TK Giám đốc, hoặc khi chưa khai TK; không nhắc ở TK người khác")
def _():
	fr = NS(get_all=lambda *a, **k: [D(name="HC-1", khach="KH", ten_khach="Công ty Mẫu", so_tien=5000000, trang_thai=hc.TT_GHI_SO)])
	for tk_gd, tk_, so, kt in (({"MB GD"}, "MB GD", 1, 1), ({"MB GD"}, "OCB NV", 0, 1), (set(), "OCB NV", 1, 1), ({"MB GD"}, "MB GD", 1, 0)):
		with patch.object(hc, "frappe", fr), patch.object(hc, "_tk_gd", lambda: tk_gd), patch.object(hc, "_la_ke_toan", lambda: kt):
			kq = hc.chua_noi(tk_)
			la("khai %s, xem %s, kế toán %s: tên khách chỉ kế toán thấy" % (sorted(tk_gd), tk_, kt),
				(kq["so"], len(kq["phieu"])), (so, so if kt else 0))


@ca("v1045 TK cá nhân Giám đốc: kế toán chọn trên phiếu; Sales, TK công ty, TK tắt, TK chưa nối SePay đều không lưu được")
def _():
	from vagabond import doi_soat_sepay

	ds = [{"name": "MB GD", "account_name": "TK Mẫu", "is_company_account": 0, "disabled": 0},
		{"name": "MB CTY", "is_company_account": 1, "disabled": 0}, {"name": "MB TAT", "is_company_account": 0, "disabled": 1},
		{"name": "KHACH", "is_company_account": 0, "disabled": 0}]
	chip = [{"ma": m, "nhan": m + " · 0000"} for m in ("MB GD", "MB CTY", "MB TAT")]
	mong = {"ma": "MB GD", "nhan": "MB GD · 0000", "ten": "TK Mẫu"}
	la("chỉ TK cá nhân, còn dùng, đã nối SePay", hc.tk_gd_chon_duoc(ds, chip), [mong])
	luu, vai = [], {"kt": True}

	class CaiDat(object):
		def __init__(self):
			self.o, self.flags = {}, NS(ignore_permissions=False)

		def set(self, k, v):
			self.o[k] = v

		def save(self):
			luu.append((dict(self.o), self.flags.ignore_permissions))
	fr = NS(get_all=lambda *a, **k: ds, get_doc=lambda dt: CaiDat(), throw=_nem, db=NS(commit=lambda: None))
	with patch.object(hc, "frappe", fr), patch.object(hc, "_la_ke_toan", lambda: vai["kt"]), \
			patch.object(doi_soat_sepay, "nhan_tai_khoan", lambda: ({}, chip, [])):
		for ten in ("MB CTY", "MB TAT", "KHACH", "", "KHONG CO"):
			try:
				hc.luu_tk_gd(ten)
				dung("%r phải bị chặn" % ten, False)
			except Chan as e:
				dung("nói rõ chọn được gì", "đã nối SePay" in str(e))
		vai["kt"] = False
		for ham in (hc.cac_tk_gd, lambda: hc.luu_tk_gd("MB GD")):
			try:
				ham()
				dung("không phải kế toán phải bị chặn", False)
			except Chan as e:
				dung("chỉ kế toán", "Chỉ kế toán" in str(e))
		la("chưa lưu gì", luu, [])
		vai["kt"] = True
		la("lưu đúng", hc.luu_tk_gd(" MB GD "), mong)
	la("ghi đúng một ô", luu, [({"tk_nh_ca_nhan_gd": "MB GD"}, True)])
