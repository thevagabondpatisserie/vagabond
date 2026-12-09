# -*- coding: utf-8 -*-
"""v762 Gửi đơn thật đã thanh toán về Meta (meta_don_that) và đơn web Sales đặt hộ
(don_web.may_dat_ho).

Kế hoạch anh Việt duyệt 09/12/2026: chiến dịch học sai vì Meta không thấy đơn
chat, đơn quầy, và thấy máy Sales như người mua khi Sales đặt web hộ khách.
Dữ liệu trong ca là dữ liệu giả cùng dạng.
"""

import unittest.mock as um

from vagabond.khung.kiem_thu.nen import Doi, ca, dung, gia_lap, la

gia_lap()

from vagabond import don_web as W  # noqa: E402
from vagabond import meta_don_that as X  # noqa: E402

SDT = "0900000762"


def _hd(**k):
	o = {"docstatus": 1, "is_return": 0, "grand_total": 450000, "customer": "Nguyễn Thị Thử",
		"vgb_quay": "", "custom_nguon": "Pancake", "custom_pancake_id": "123", "co_don_web": False,
		"bat_chat": 1, "bat_quay": 1}
	o.update(k)
	return o


@ca("v762 Meta đơn thật: chọn nguồn đúng, bỏ trả hàng, đơn web, sỉ, sàn, khách chung; công tắc tắt thì không gửi")
def _chon():
	la("đơn chat", X.chon_nguon(_hd()), ("chat", ""))
	la("đơn quầy", X.chon_nguon(_hd(vgb_quay="TCV", custom_nguon="Mang về")), ("physical_store", ""))
	la("nháp", X.chon_nguon(_hd(docstatus=0))[1], "chua_ghi_so")
	la("đã huỷ", X.chon_nguon(_hd(docstatus=2))[1], "chua_ghi_so")
	la("trả hàng", X.chon_nguon(_hd(is_return=1))[1], "tra_hang")
	la("tổng 0", X.chon_nguon(_hd(grand_total=0))[1], "khong_tien")
	la("tổng None", X.chon_nguon(_hd(grand_total=None))[1], "khong_tien")
	la("đơn web gửi riêng", X.chon_nguon(_hd(co_don_web=True))[1], "don_web_gui_rieng")
	la("bán sỉ", X.chon_nguon(_hd(custom_pancake_id="BSI-0001"))[1], "ban_si")
	for s in ("GrabFood", "ShopeeFood", "Be", "baemin"):
		la("đơn sàn " + s, X.chon_nguon(_hd(vgb_quay="TCV", custom_nguon=s))[1], "don_san")
	la("chữ 'Bento' không phải sàn Be", X.chon_nguon(_hd(custom_nguon="Bento"))[0], "chat")
	for k in ("Khách lẻ Online", "Khách bán lẻ", "Khách vãng lai", "", None):
		la("khách chung %r" % k, X.chon_nguon(_hd(customer=k))[1], "khach_chung")
	la("Codex #698: khách nhóm sỉ, đơn tay không mã BSI-", X.chon_nguon(_hd(custom_pancake_id="", khach_si=True))[1], "ban_si")
	la("giỏ dùng chung theo danh sách khach_hang", X.chon_nguon(_hd(khach_chung=True))[1], "khach_chung")
	la("tắt chat", X.chon_nguon(_hd(bat_chat=0)), (None, "tat_chat"))
	la("tắt quầy", X.chon_nguon(_hd(vgb_quay="TCV", bat_quay=0)), (None, "tat_quay"))
	la("tắt chat không chặn quầy", X.chon_nguon(_hd(vgb_quay="TCV", bat_chat=0))[0], "physical_store")
	la("vgb_quay chỉ khoảng trắng là đơn chat", X.chon_nguon(_hd(vgb_quay="  "))[0], "chat")


@ca("v762 Meta đơn thật: gói Purchase chỉ có số điện thoại, email đã băm, mã sự kiện cố định; thiếu số thì không gửi")
def _goi():
	g = X.goi_mua("ACC-SINV-2026-00001", 1765000000, 450000.4, "chat", SDT, " Thu@Vi.Du ")
	la("tên sự kiện", g["event_name"], "Purchase")
	la("mã sự kiện", g["event_id"], "si-ACC-SINV-2026-00001")
	la("mã sự kiện ổn định", X.event_id("ACC-SINV-2026-00001"), g["event_id"])
	la("nguồn", g["action_source"], "chat")
	la("số điện thoại băm dạng quốc tế", g["user_data"]["ph"], [W.bam("84900000762")])
	la("email băm viết thường", g["user_data"]["em"], [W.bam("thu@vi.du")])
	la("quốc gia băm", g["user_data"]["country"], [W.bam("vn")])
	la("giá trị làm tròn", g["custom_data"], {"value": 450000, "currency": "VND"})
	tho = repr(g)
	dung("không có số điện thoại thô", SDT not in tho and "84900000762" not in tho)
	dung("không có email thô", "thu@vi.du" not in tho.lower())
	dung("không gửi tên, địa chỉ", set(g["user_data"]) == {"ph", "country", "em"})
	la("thiếu số thì None", X.goi_mua("A", 1, 1, "chat", ""), None)
	la("số sai dạng thì None", X.goi_mua("A", 1, 1, "chat", "12"), None)
	la("email sai dạng thì bỏ", sorted(X.goi_mua("A", 1, 1, "chat", SDT, "khong-co")["user_data"]), ["country", "ph"])


class _Doc(Doi):
	def get(self, k, d=None):
		return dict.get(self, k, d)


def _chay_hook(doc, ct=None, co_web=False, px="123", tk="tk", loai_khach=None):
	vet = []
	fr = X.frappe
	with um.patch.object(X, "_cong_tac", lambda: ct or {"bat_chat": 1, "bat_quay": 1}), \
			um.patch.object(X, "_loai_khach", lambda k: loai_khach or {"khach_si": False, "khach_chung": False}), \
			um.patch.object(X, "_token", lambda: tk), \
			um.patch.object(X.M, "pixel_id", lambda: px), \
			um.patch.object(X, "_co_don_web", lambda d: co_web), \
			um.patch.object(fr, "enqueue", lambda *a, **k: vet.append((a, k)), create=True):
		X.khi_ghi_so_hoa_don(doc)
	return vet


@ca("v762 Meta đơn thật: hook xếp đúng một việc sau commit theo nguồn; tắt, thiếu Pixel, đơn web, lỗi thì không xếp và không chặn ghi sổ")
def _hook():
	doc = _Doc(name="SINV-T1", **{k: v for k, v in _hd().items() if k not in ("co_don_web", "bat_chat", "bat_quay")})
	v = _chay_hook(doc)
	la("xếp một việc", len(v), 1)
	la("đúng hàm và tham số", (v[0][0], v[0][1]["ten_hd"], v[0][1]["nguon"], v[0][1]["enqueue_after_commit"]),
		(("vagabond.meta_don_that.gui",), "SINV-T1", "chat", True))
	q = _Doc(doc, vgb_quay="TCV", custom_nguon="Mang về")
	la("quầy", _chay_hook(q)[0][1]["nguon"], "physical_store")
	la("cả hai công tắc tắt", _chay_hook(doc, ct={"bat_chat": 0, "bat_quay": 0}), [])
	la("tắt chat thì đơn chat không xếp", _chay_hook(doc, ct={"bat_chat": 0, "bat_quay": 1}), [])
	la("thiếu Pixel", _chay_hook(doc, px=""), [])
	la("thiếu token", _chay_hook(doc, tk=""), [])
	la("đơn web", _chay_hook(doc, co_web=True), [])
	la("Codex #698: khách nhóm sỉ không xếp", _chay_hook(doc, loai_khach={"khach_si": True, "khach_chung": False}), [])
	X.frappe.flags.vagabond_kiem_that = True
	try:
		la("ca bench thì im", _chay_hook(doc), [])
	finally:
		X.frappe.flags.vagabond_kiem_that = False

	def _hong():
		raise RuntimeError("hỏng")
	vet = []
	with um.patch.object(X, "_cong_tac", _hong), um.patch.object(X.frappe, "log_error", lambda **k: vet.append(k)):
		X.khi_ghi_so_hoa_don(doc)
	la("lỗi bị nuốt, ghi log một lần", len(vet), 1)
	dung("log không có số điện thoại", SDT not in repr(vet))


def _chay_gui(dong, sdt=SDT, ok=(True, "")):
	vet = {"gui": [], "set": [], "commit": 0, "rollback": 0, "log": []}
	db = X.frappe.db

	def _gui(ev):
		vet["gui"].append(ev)
		return ok
	with um.patch.object(db, "sql", lambda *a, **k: dong), \
			um.patch.object(db, "set_value", lambda *a, **k: vet["set"].append(a)), \
			um.patch.object(db, "commit", lambda: vet.__setitem__("commit", vet["commit"] + 1)), \
			um.patch.object(db, "rollback", lambda *a, **k: vet.__setitem__("rollback", vet["rollback"] + 1), create=True), \
			um.patch.object(X.frappe, "log_error", lambda **k: vet["log"].append(k)), \
			um.patch.object(X, "_sdt_email", lambda c: (sdt, "")), \
			um.patch.object(X, "gui_su_kien", _gui):
		X.gui("SINV-T1", "chat")
	return vet


@ca("v762 Meta đơn thật: gửi đọc hoá đơn dưới khoá, đã báo thì thôi, gửi xong ghi giờ, lỗi thì không ghi giờ và log không lộ số")
def _gui():
	d = Doi(name="SINV-T1", customer="Nguyễn Thị Thử", grand_total=450000, docstatus=1, vgb_meta_mua_luc=None)
	v = _chay_gui([d])
	la("gửi một lần", len(v["gui"]), 1)
	la("đúng mã sự kiện", v["gui"][0][0]["event_id"], "si-SINV-T1")
	la("ghi giờ đã báo", [a[:3] for a in v["set"]][0][:3][:2], ("Sales Invoice", "SINV-T1"))
	la("ô ghi", v["set"][0][2], "vgb_meta_mua_luc")
	la("commit", v["commit"], 1)
	v = _chay_gui([Doi(d, vgb_meta_mua_luc="2026-12-09 10:00:00")])
	la("đã báo thì không gửi lại", (v["gui"], v["set"]), ([], []))
	v = _chay_gui([Doi(d, docstatus=2)])
	la("hoá đơn đã huỷ thì không gửi", v["gui"], [])
	v = _chay_gui([])
	la("không thấy hoá đơn", v["gui"], [])
	v = _chay_gui([d], sdt="")
	la("khách không số (hay trong danh sách không quảng cáo) thì không gửi", v["gui"], [])
	v = _chay_gui([d], ok=(False, "HTTP 400 sai"))
	la("lỗi: không ghi giờ, rollback, một log", (v["set"], v["rollback"], len(v["log"])), ([], 1, 1))
	dung("log có số hoá đơn, không có số điện thoại", "SINV-T1" in repr(v["log"]) and SDT not in repr(v["log"]))
	X.frappe.flags.vagabond_kiem_that = True
	try:
		la("ca bench thì im", _chay_gui([d])["gui"], [])
	finally:
		X.frappe.flags.vagabond_kiem_that = False


def _cfg(sdt_ho_so=None, khong_qc=0, mobile="", email=""):
	def get_value(dt, ten, truong, as_dict=False):
		if dt == X.DT_HO_SO:
			return khong_qc if truong == "khong_quang_cao" else sdt_ho_so
		return {"mobile_no": mobile, "email_id": email}
	return get_value


@ca("v762 Meta đơn thật: số khách lấy từ Customer, thiếu thì lấy hồ sơ CRM; khách không quảng cáo thì rỗng")
def _sdt():
	db = X.frappe.db
	with um.patch.object(db, "exists", lambda *a, **k: True), um.patch.object(db, "get_value", _cfg(sdt_ho_so=SDT, khong_qc=1, mobile=SDT)):
		la("không quảng cáo", X._sdt_email("K1"), ("", ""))
	with um.patch.object(db, "exists", lambda *a, **k: True), um.patch.object(db, "get_value", _cfg(sdt_ho_so="0900000001", mobile=SDT, email="a@b.c")):
		la("ưu tiên Customer", X._sdt_email("K1"), (SDT, "a@b.c"))
	with um.patch.object(db, "exists", lambda *a, **k: True), um.patch.object(db, "get_value", _cfg(sdt_ho_so=SDT)):
		la("thiếu thì lấy CRM", X._sdt_email("K1"), (SDT, ""))
	with um.patch.object(db, "exists", lambda *a, **k: False), um.patch.object(db, "get_value", _cfg(mobile=SDT)):
		la("không có hồ sơ CRM", X._sdt_email("K1"), (SDT, ""))
	la("không có khách", X._sdt_email(""), ("", ""))


class _Tra:
	def __init__(self, ma, dl=None):
		self.status_code, self._d = ma, dl or {}

	def json(self):
		return self._d


@ca("v762 Meta đơn thật: gửi Conversions API thử lại 5xx và 429, dừng ở 4xx, che token trong lỗi")
def _post():
	import sys
	import types
	vet = []

	def _mo(dap):
		it = iter(dap)

		def post(url, params=None, json=None, timeout=None):
			vet.append((url, params, json))
			x = next(it)
			if isinstance(x, Exception):
				raise x
			return x
		return types.SimpleNamespace(post=post)
	cu = sys.modules.get("requests")
	try:
		with um.patch.object(X.M, "pixel_id", lambda: "999"), um.patch.object(X, "_token", lambda: "TOKENBIMAT"), \
				um.patch("time.sleep", lambda s: None), \
				um.patch("vagabond.lib.cfg_o", lambda t: ""):
			sys.modules["requests"] = _mo([_Tra(500), _Tra(429), _Tra(200)])
			la("thử lại tới khi được", X.gui_su_kien([{"a": 1}]), (True, ""))
			la("ba lần", len(vet), 3)
			dung("token trong tham số, không trong thân", vet[0][1] == {"access_token": "TOKENBIMAT"} and "TOKENBIMAT" not in repr(vet[0][2]))
			dung("đúng Pixel", "/999/events" in vet[0][0])
			vet.clear()
			sys.modules["requests"] = _mo([_Tra(400, {"error": {"message": "sai token TOKENBIMAT"}})])
			ok, loi = X.gui_su_kien([{"a": 1}])
			la("4xx dừng ngay", (ok, len(vet)), (False, 1))
			dung("che token", "TOKENBIMAT" not in loi and "***" in loi)
			vet.clear()
			sys.modules["requests"] = _mo([OSError(), OSError(), OSError()])
			ok, loi = X.gui_su_kien([{"a": 1}])
			la("mất mạng ba lần", (ok, len(vet)), (False, 3))
	finally:
		if cu is None:
			sys.modules.pop("requests", None)
		else:
			sys.modules["requests"] = cu


@ca("v762 Meta đơn thật: hook đăng ký SAU hook đơn web, ô hoá đơn ẩn và giữ khi ghi sổ, công tắc mặc định tắt")
def _dang_ky():
	from vagabond import hooks
	ds = hooks.doc_events["Sales Invoice"]["on_submit"]
	ds = [ds] if isinstance(ds, str) else list(ds)
	dung("có hook", "vagabond.meta_don_that.khi_ghi_so_hoa_don" in ds)
	dung("sau hook đơn web", ds.index("vagabond.meta_don_that.khi_ghi_so_hoa_don") > ds.index("vagabond.don_web.khi_ghi_so_hoa_don"))
	o = X.TRUONG_MOI["Sales Invoice"][0]
	la("ô giờ đã báo", (o["fieldname"], o["hidden"], o["read_only"], o["no_copy"], o["allow_on_submit"]),
		("vgb_meta_mua_luc", 1, 1, 1, 1))
	ct = {x["fieldname"]: x for x in X.TRUONG_MOI["Vagabond Settings"]}
	la("hai công tắc tắt sẵn", (ct["meta_don_that_chat"]["default"], ct["meta_don_that_quay"]["default"]), ("0", "0"))
	dung("mọi ô có insert_after", all(x.get("insert_after") for v in X.TRUONG_MOI.values() for x in v))
	import inspect
	from vagabond import truong_tu_them
	dung("đăng ký trường", '_dung_nhom(meta_don_that.TRUONG_MOI, "meta_don_that")' in inspect.getsource(truong_tu_them.dung))


@ca("v762 Meta đơn thật (Codex #698): nhận khách sỉ theo nhóm khách bằng khach_hang._la_si, giỏ chung theo khach_hang.la_khach_gop")
def _loai_khach():
	import sys
	import types
	gia = types.SimpleNamespace(_la_si=lambda n: n == "Khách sỉ B2B", la_khach_gop=lambda m: m == "Khách lẻ Online")
	nhom = {"K-SI": "Khách sỉ B2B", "K-LE": "Cá nhân", "Khách lẻ Online": "Cá nhân"}
	with um.patch.dict(sys.modules, {"vagabond.khach_hang": gia}), \
			um.patch.object(X.frappe.db, "get_value", lambda dt, ten, truong: nhom.get(ten)):
		import vagabond
		with um.patch.object(vagabond, "khach_hang", gia, create=True):
			la("khách sỉ", X._loai_khach("K-SI"), {"khach_si": True, "khach_chung": False})
			la("khách lẻ", X._loai_khach("K-LE"), {"khach_si": False, "khach_chung": False})
			la("giỏ chung", X._loai_khach("Khách lẻ Online"), {"khach_si": False, "khach_chung": True})
			la("không khách", X._loai_khach(""), {"khach_si": False, "khach_chung": True})


@ca("v762 đơn web đặt hộ (Codex #698): biên nhận trả meta false cho máy đặt hộ, đọc hỏng thì coi như máy khách")
def _bien_nhan_meta():
	b = {"name": "DW-1", "fbp": "fb.1.1765000000000.1234567890", "fbc": None, "dien_thoai": SDT}
	with um.patch.object(W, "_so_khach_cung_may", lambda *a, **k: 1):
		la("máy đặt hộ", W._may_dat_ho_don(b), True)
	with um.patch.object(W, "_so_khach_cung_may", lambda *a, **k: 0):
		la("máy khách", W._may_dat_ho_don(b), False)

	def _hong(*a, **k):
		raise RuntimeError("csdl")
	with um.patch.object(W, "_so_khach_cung_may", _hong):
		la("đọc hỏng", W._may_dat_ho_don(b), False)

	def _mo(so_khac):
		dong = Doi(name="DW-1", trang_thai="Moi", tien_banh=450000, snapshot="{}", event_id_gui_don="ev-1",
			fbp=b["fbp"], fbc=None, dien_thoai=SDT)
		with um.patch.object(W, "token_hop_le", lambda t: True), \
				um.patch.object(W.frappe, "get_all", lambda *a, **k: [dong]), \
				um.patch.object(W, "tom_tat_bien_nhan", lambda *a, **k: {}), \
				um.patch.object(W, "anh_mon_bien_nhan", lambda *a, **k: {}), \
				um.patch.object(W, "_so_khach_cung_may", lambda *a, **k: so_khac):
			return W.bien_nhan_theo_token("t")["su_kien"]
	la("biên nhận máy đặt hộ: meta false", _mo(2)["meta"], False)
	la("biên nhận máy khách: meta true, vẫn bán", (_mo(0)["meta"], _mo(0)["ban"]), (True, True))


# ------------------------------------------------------------------ đơn web Sales đặt hộ


@ca("v762 đơn web đặt hộ: máy đã đặt cho số khác thì là máy đặt hộ")
def _dat_ho():
	la("chưa đặt cho ai khác", W.may_dat_ho(0), False)
	la("None", W.may_dat_ho(None), False)
	la("một số khác", W.may_dat_ho(1), True)
	la("nhiều số", W.may_dat_ho(7), True)


@ca("v762 đơn web đặt hộ: đếm theo cookie hợp lệ, bỏ chính đơn và chính số khách; không có cookie thì không truy vấn")
def _dem():
	vet = []

	def sql(q, v):
		vet.append((q, v))
		return [(2,)]
	fbp = "fb.1.1765000000000.1234567890"
	with um.patch.object(W.frappe.db, "sql", sql):
		la("không cookie", W._so_khach_cung_may("DW-1", "", "rác", SDT), 0)
		la("không truy vấn", vet, [])
		la("đếm", W._so_khach_cung_may("DW-1", fbp, None, SDT), 2)
	q, v = vet[0]
	dung("lọc theo fbp, bỏ fbc rỗng", "fbp=%s" in q and "fbc=%s" not in q)
	dung("bỏ chính đơn và chính số", "name!=%s" in q and "ifnull(dien_thoai,'')!=%s" in q)
	la("tham số", v[:3], ("DW-1", fbp, SDT))


def _chay_capi(so_khac):
	gui = []
	d = Doi(name="DW-1", snapshot='{"nguoi_dat": {"dien_thoai": "%s"}, "mon": [{"ma": "BAWC00001"}]}' % SDT,
		event_id_gui_don="ev1", creation="2026-12-09 10:00:00", tien_banh=450000,
		fbp="fb.1.1765000000000.1234567890", fbc="fb.1.1765000000000.AbCdEf", trinh_duyet="Mozilla/5.0 thu", dien_thoai=SDT)
	d.get = lambda k, mac=None: dict.get(d, k, mac)

	def post(url, params=None, json=None, timeout=None):
		gui.append(json)
		return _Tra(200)
	import sys
	import types
	cu = sys.modules.get("requests")
	sys.modules["requests"] = types.SimpleNamespace(post=post)
	try:
		with um.patch.object(W, "pixel_id", lambda: "999"), um.patch.object(W, "key", lambda c, f: "tk"), \
				um.patch.object(W, "cfg", lambda: {}), um.patch.object(W, "cfg_o", lambda t: ""), \
				um.patch.object(W.frappe, "get_doc", lambda *a, **k: d), \
				um.patch.object(W, "_unix", lambda x: 1765000000), \
				um.patch.object(W, "_so_khach_cung_may", lambda *a, **k: so_khac):
			W.gui_capi("DW-1", "GuiDon", ip="10.0.0.1", ua="Mozilla/5.0 may")
	finally:
		if cu is None:
			sys.modules.pop("requests", None)
		else:
			sys.modules["requests"] = cu
	return gui[0]["data"][0]["user_data"]


@ca("v762 đơn web đặt hộ: máy đặt hộ thì CAPI chỉ gửi số khách đã băm, bỏ cookie, IP, trình duyệt; máy của khách giữ nguyên")
def _capi():
	ud = _chay_capi(0)
	dung("máy khách: có cookie, IP, trình duyệt", {"fbp", "fbc", "client_ip_address", "client_user_agent", "ph"} <= set(ud))
	ud = _chay_capi(1)
	la("máy đặt hộ: chỉ số điện thoại", sorted(ud), ["ph"])
	la("đúng số khách", ud["ph"], [W.bam("84900000762")])
