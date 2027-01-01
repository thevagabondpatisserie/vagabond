# -*- coding: utf-8 -*-
"""v1298 nút Khách đã lấy trên thẻ Thu tại quầy (Felix xin, anh Việt chọn 31/12/2026).

Khách tới quầy lấy bánh đặt trước mà màn thu ngân không có nút ghi đã lấy, phải sang màn Đơn hàng. Nút mới đi
đúng đường của nút sẵn có: đối chiếu khách, bánh rồi van_don.giao_xong. Mã trình duyệt chạy thật trong node."""

from vagabond.khung.kiem_thu.nen import ca, dung, la
from vagabond.khung.kiem_thu.thu_tien_khach_lay_1024 import _chay

NAY = "2026-12-31"


def _vd(**k):
	return dict({"name": "VD-GIA-1", "trang_thai": "Chờ khách lấy", "diem_pickup": "QA", "cach_nhan": "Tự lấy", "ngay_giao": NAY}, **k)


@ca("v1298 đơn nào có nút Khách đã lấy theo đúng luật màn Đơn hàng Madeleine")
def _():
	from vagabond.thu_ho_quay import trao_banh

	co = {"vd": "VD-GIA-1", "da": 0, "toi": 1}
	la("đã gắn điểm lấy", trao_banh(_vd(), NAY), co)
	la("hẹn tự lấy, chưa gắn điểm: quầy vẫn trao được", trao_banh(_vd(trang_thai="Chờ giao", diem_pickup=""), NAY), co)
	la("đơn giao tận nơi đổi ra điểm lấy", trao_banh(_vd(cach_nhan="Giao tận nơi"), NAY), co)
	la("chưa tới ngày nhận", trao_banh(_vd(ngay_giao="2027-01-01"), NAY)["toi"], 0)
	la("trễ ngày", trao_banh(_vd(ngay_giao="2026-12-30"), NAY)["toi"], 1)
	la("đã lấy", trao_banh(_vd(trang_thai="Đã giao", giao_luc="2026-12-31 18:05:00"), NAY), {"vd": "VD-GIA-1", "da": 1, "luc": "2026-12-31 18:05"})
	la("không trao tại quầy", [trao_banh(_vd(**k), NAY) for k in (
		{"cach_nhan": "Giao tận nơi", "diem_pickup": "", "trang_thai": "Chờ giao"},
		{"cach_nhan": "Giao tận nơi", "diem_pickup": "", "trang_thai": "Đã giao"},
		{"trang_thai": "Đang giao", "diem_pickup": "", "shipper": "a@example.com"},
		{"trang_thai": "Không giao được"}, {"trang_thai": "Huỷ"})], [None] * 5)


@ca("v1298 gắn đúng vận đơn cho đúng dòng, một lượt đọc")
def _():
	from unittest.mock import patch

	import frappe
	import frappe.utils

	from vagabond import thu_ho_quay as q, van_don

	hoi = []

	def get_all(dt, **k):
		hoi.append((dt, k["filters"]["pancake_id"]))
		return [frappe._dict(_vd(name="VD-MOI", pancake_id="VGB2612E0001")), frappe._dict(_vd(name="VD-CU", pancake_id="VGB2612E0001", trang_thai="Đã giao")),
			frappe._dict(_vd(name="VD-WEB", pancake_id="900777"))]
	the = [{"ma": "PC-VGB2612E0001"}, {"ma": "DW-1"}, {"ma": "DW-2"}, {"ma": "DW-3"}]
	with patch.object(frappe, "get_all", get_all, create=True), patch.object(van_don, "loc_don_khach", lambda f: f), \
			patch.object(frappe.utils, "nowdate", lambda: NAY, create=True):
		q._gan_trao_banh(the, {"PC-VGB2612E0001": "VGB2612E0001", "DW-1": "900777", "DW-2": "900888", "DW-3": ""})
		q._gan_trao_banh([{"ma": "DW-3"}], {"DW-3": ""})
	la("đúng dòng", [(x.get("lay") or {}).get("vd") for x in the], ["VD-MOI", "VD-WEB", None, None])
	la("đọc một lượt, không mã thì không đọc", hoi, [("Van Don", ["in", ["900777", "900888", "VGB2612E0001"]])])


@ca("v1298 đơn có nhiều vận đơn: còn cái chờ khách lấy thì vẫn có nút, lấy hết mới ghi đã lấy")
def _():
	from vagabond.thu_ho_quay import gop_trao_banh, trao_banh

	da, cho, cho2 = (trao_banh(_vd(**k), NAY) for k in ({"trang_thai": "Đã giao"}, {"name": "VD-B"}, {"name": "VD-C"}))
	la("một đã lấy, một còn chờ", [gop_trao_banh([da, cho]), gop_trao_banh([cho, da])], [cho, cho])
	la("hai cái cùng chờ", gop_trao_banh([cho, cho2, da]), dict(cho, con=2))
	la("lấy hết", gop_trao_banh([da, da])["da"], 1)
	la("một đã lấy, một giao tận nơi còn dở: không báo xong", gop_trao_banh([da, None]), None)
	la("không có vận đơn", gop_trao_banh([]), None)


@ca("v1298 máy chủ khoá rồi kiểm lại: đơn vừa đổi sang giao tận nơi thì không ghi khách đã lấy")
def _():
	from unittest.mock import patch

	import frappe
	import frappe.utils

	from vagabond import van_don

	class Doc(dict):
		__getattr__ = dict.get

		def save(self):
			raise AssertionError("đã ghi")

	class Chan(Exception):
		pass

	def nem(cau, *a, **k):
		raise Chan(cau)

	khoa = []

	def thu(**k):
		def get_doc(dt, ten, for_update=False):
			khoa.append(for_update)
			return Doc(_vd(flags=frappe._dict(), **k))
		with patch.object(frappe, "get_doc", get_doc, create=True), patch.object(frappe, "throw", nem, create=True), \
				patch.object(van_don, "_kiem_quyen_xem", lambda: None), patch.object(van_don, "_kiem_don", lambda d: None), \
				patch.object(van_don, "_la_shipper", lambda: False), patch.object(van_don, "now_datetime", lambda: None), \
				patch.object(van_don, "nowdate", lambda: NAY):
			try:
				van_don.giao_xong("VD-GIA-1", khach_lay=1)
			except Chan as e:
				return str(e)[:10]
			except AssertionError as e:
				return str(e)
	la("đổi sang giao tận nơi", thu(cach_nhan="Giao tận nơi", diem_pickup="", trang_thai="Chờ giao"), "Đơn đã đổi")
	la("đang trên xe", thu(diem_pickup="", trang_thai="Đang giao", shipper="a@example.com"), "Đơn đã đổi")
	la("còn tự lấy thì tới bước ghi", thu(nguoi_trao="a@example.com"), "đã ghi")
	la("lần nào cũng khoá dòng", khoa, [True] * 3)


_DAU = r"""
var traDung = true, hoiTrao = [], hoiNo = [], veLai = 0, dangO = true;
c.vgbManNay = function () { return function () { return dangO; }; }; c.errMsg = function (e) { return e.message; };
c.vdHoiTrao = function (o) { hoiTrao.push(o); return Promise.resolve(traDung); };
c.confirmSheet = function (a) { hoiNo.push(a); return Promise.resolve(vanTrao); }; var vanTrao = true;
c.scrThuDonWeb = function () { veLai += 1; }; tra.giao_xong = { name: 'VD-GIA-1' };
function lay(o) { return Object.assign({ vd: 'VD-GIA-1', da: 0, toi: 1 }, o); }
function tra_online(o) { return don(Object.assign({ tt: 'da_tra_online', tt_chu: 'Đã trả online', con: 0, sdt: '0900000123', lay: lay() }, o)); }
function moi() { goi = []; hoiTrao = []; hoiNo = []; tin = []; veLai = 0; traDung = true; vanTrao = true; dangO = true; }
function ten() { return goi.map(function (x) { return x[0]; }); }
"""


@ca("v1298 thẻ đơn: nút tô đậm khi đã trả đủ và tới ngày, nút viền khi còn nợ hoặc chưa tới ngày, đã lấy thì ghi giờ")
def _():
	k = _chay(_DAU + r"""
	function nut(x) { var t = c.tdwThe(x), m = t.match(/<button class="([^"]*)" data-tdwlay="PC-900001"/); return m ? m[1] : ''; }
	k.nut = [tra_online(), tra_online({ lay: lay({ toi: 0 }) }), don({ lay: lay() }), tra_online({ con_them: 100000 }), tra_online({ tt: 'da_huy' }), tra_online({ lay: undefined })].map(nut);
	var t = c.tdwThe(tra_online({ lay: { vd: 'VD-GIA-1', da: 1, luc: '2026-12-31 18:05' } })); k.da = [t.indexOf('Khách đã lấy bánh · 31/12 18:05') > 0, t.indexOf('data-tdwlay') < 0];
	k.haiNut = c.tdwThe(don({ lay: lay() })); k.haiNut = k.haiNut.indexOf('data-tdwthu') > 0 && k.haiNut.indexOf('data-tdwthu') < k.haiNut.indexOf('data-tdwlay');
	""")
	if k:
		la("kiểu nút", k["nut"], ["btn", "btn gh", "btn gh", "btn gh", "", ""])
		la("đã lấy", k["da"], [True, True])
		dung("còn nợ thì nút Thu đứng trên", k["haiNut"])


@ca("v1298 bấm Khách đã lấy: đọc lại đúng đơn, đối chiếu, ghi đúng vận đơn, tải lại")
def _():
	k = _chay(_DAU + r"""
	moi(); c.TDW_GIA = tra_online(); vm.runInContext("TDW = { ds: [TDW_GIA] }; TDW_DIEM = 'QA';", c);
	tra.danh_sach = kq([tra_online()]);
	await c.tdwBam({ target: { closest: function (q) { return q === '[data-tdwlay]' ? { getAttribute: function () { return 'PC-900001'; } } : null; } } });
	k.goi = goi; k.trao = hoiTrao; k.no = hoiNo.length; k.ve = veLai; k.tin = tin;
	""")
	if k:
		la("gọi máy chủ", k["goi"], [["danh_sach", {"diem": "QA", "khoang": "dat1", "tim": "900001"}], ["giao_xong", {"name": "VD-GIA-1", "khach_lay": 1}]])
		la("đối chiếu đúng khách", [(x["name"], x["ma"], x["khach"], x["sdt"]) for x in k["trao"]], [("VD-GIA-1", "900001", "Khách Giả", "0900000123")])
		la("không hỏi tiền, tải lại một lần", [k["no"], k["ve"], k["tin"]], [0, 1, ["Đã ghi: khách đã lấy bánh."]])


@ca("v1298 không ghi nhầm: người khác vừa bấm, đơn huỷ, đổi sang giao, chưa trao, rời màn; còn nợ thì nhắc chứ không chặn")
def _():
	k = _chay(_DAU + r"""
	k.khong = [];
	for (var x of [tra_online({ lay: { vd: 'VD-GIA-1', da: 1 } }), tra_online({ tt: 'da_huy' }), tra_online({ lay: undefined })]) {
	  moi(); tra.danh_sach = kq([x]); await c.tdwKhachLay(tra_online()); k.khong.push([ten(), hoiTrao.length, tin.length, veLai]); }
	moi(); traDung = false; tra.danh_sach = kq([tra_online()]); await c.tdwKhachLay(tra_online()); k.chua = ten();
	moi(); dangO = false; await c.tdwKhachLay(tra_online()); k.roi = [ten(), hoiTrao.length];
	moi(); tra.danh_sach = kq([tra_online({ con_them: 100000 })]); vanTrao = false; await c.tdwKhachLay(tra_online()); k.no = [hoiNo, ten()];
	moi(); tra.danh_sach = kq([don({ lay: lay(), con_them: 40000 })]); await c.tdwKhachLay(tra_online()); k.van = [hoiNo, ten()];
	moi(); tra.danh_sach = new Error('Mất mạng giả'); await c.tdwKhachLay(tra_online()); k.hong = [ten(), hoiTrao.length, tin];
	moi(); tra.danh_sach = kq([]); await c.tdwKhachLay(tra_online()); k.mat = [ten(), hoiTrao.length, tin.length, veLai];
	moi(); tra.danh_sach = kq([tra_online({ lay: lay({ con: 2 }) })]); await c.tdwKhachLay(tra_online()); k.nhieu = tin;
	moi(); tra.danh_sach = kq([tra_online()]); tra.giao_xong = { toi_quay: 1 }; await c.tdwKhachLay(tra_online()); k.quay = tin;
	moi(); tra.danh_sach = kq([tra_online()]); tra.giao_xong = new Error('Đơn đã ở trạng thái Đã giao.'); await c.tdwKhachLay(tra_online()); k.trung = [tin, veLai];
	""")
	if k:
		la("báo rồi tải lại, không ghi", k["khong"], [[["danh_sach"], 0, 1, 1]] * 3)
		la("chưa trao thì không ghi", k["chua"], ["danh_sach"])
		la("đã rời màn thì thôi", k["roi"], [["danh_sach"], 0])
		la("khách vừa đặt thêm: nhắc, quay lại được", k["no"], [["Khách còn phải trả 100.000 đ"], ["danh_sach"]])
		la("vẫn trao được khi còn nợ", k["van"], [["Khách còn phải trả 600.000 đ"], ["danh_sach", "giao_xong"]])
		la("đọc lại hỏng thì không ghi theo thẻ cũ", k["hong"], [["danh_sach"], 0, ["Chưa đọc lại được đơn nên chưa ghi. Kiểm mạng rồi bấm lại."]])
		la("không thấy lại đơn thì không ghi", k["mat"], [["danh_sach"], 0, 1, 1])
		la("còn vận đơn khác thì nhắc", k["nhieu"], ["Đã ghi. Đơn này còn 1 vận đơn chưa trao, bấm Khách đã lấy tiếp."])
		la("chặng bỏ hàng về quầy thì nói đúng", k["quay"], ["Mới ghi bánh đã về quầy, chưa ghi khách lấy. Nhờ người bán hàng bấm Khách đã lấy."])
		la("hai người bấm: máy chủ báo, màn tải lại", k["trung"], [["Đơn đã ở trạng thái Đã giao."], 1])
