# -*- coding: utf-8 -*-
"""v1082 hành trình mua bánh trong Chat tư vấn khách: link ngắn, tin Xác nhận đơn kèm link, nút Gửi xác nhận,
đơn Tạm và Xác nhận đơn, tin Đã nhận tiền cho đơn chat, công tắc Kết nối kênh không bị màn cũ lưu đè."""

import json
import re
import subprocess
from unittest import mock as um

from vagabond.khung.kiem_thu.nen import Doi, ca, dung, la, nem
from vagabond.khung.kiem_thu.thu_don_chat_erp_747 import _p
from vagabond.khung.kiem_thu.thu_hop_thu_729 import BAY_GIO, CD_BAT, Kho, Moi, _ht_mo, frappe
from vagabond import link_ngan, tin_tu_dong as td, tin_tu_dong_thuan as T


@ca("v1082 link ngắn: mã thanh toán có mã đơn và 8 ký tự ngẫu nhiên không lẫn 0 o 1 l i; /dat-banh/<mã> mở đúng form, đường lạ thì thôi")
def _link():
	ma = [link_ngan.ma_thanh_toan("101450") for _ in range(200)]
	dung("dạng", all(re.fullmatch(r"101450-[2-9a-hj-km-np-z]{8}", x) for x in ma))
	la("không trùng", len(set(ma)), 200)
	la("mã đơn VGB giữ nguyên, bỏ ký tự lạ", link_ngan.ma_thanh_toan("VGB2701/D0009")[:-8], "VGB2701D0009-")
	la("không mã đơn", len(link_ngan.ma_thanh_toan("")), 8)
	la("form", link_ngan.duong_form("/dat-banh/k7m2xq9p"), "/banh?f=k7m2xq9p")
	la("form giữ nguồn khách", link_ngan.duong_form("/dat-banh/k7m2xq9p/", "?utm=fb"), "/banh?f=k7m2xq9p&utm=fb")
	la("đường khác", [link_ngan.duong_form(x) for x in ("/dat-banh", "/dat-banh/ab", "/dat-banh/k7m2xq9p/x", "/banh", None)], [""] * 5)


@ca("v1082 tin Xác nhận đơn: chữ tiệm sửa từ trước chưa có ô link thì nối dòng link; không có link thì không để dòng trống hay ô ngoặc")
def _kem_link():
	cu = "Dạ em xác nhận đơn [Mã đơn].\n[anh/chị] kiểm giúp em."
	chu = T.dien(T.kem_link(cu), {"[Mã đơn]": "90001", T.O_LINK_TT: "https://x.vn/thanh-toan-don/90001-k7m2xq9p"}, "chị")
	dung("có link ở cuối", chu.endswith("https://x.vn/thanh-toan-don/90001-k7m2xq9p") and "[" not in chu)
	la("đã có ô thì không nối thêm", T.kem_link("Trả: [Link thanh toán]"), "Trả: [Link thanh toán]")
	mau = [m for m in T.MAU if m[0] == "xac_nhan"][0][-1]
	khong = T.dien(mau, dict(T.gia_tri_don(_p(), "90001", 1000), **{T.O_LINK_TT: ""}), "")
	la("tin có lời chúc để khách soát chính tả", T.gia_tri_don(_p(loi_chuc=" Mừng  sinh nhật Na "), "90001", 1)["[Danh sách món]"].split("\n")[-1], "- Lời chúc: Mừng sinh nhật Na")
	dung("không link: không mời bấm link", "thanh toán tại đây" not in khong and "[" not in khong)


def _don(kho, **k):
	d = {"name": "DHT-1", "doctype": "Vagabond Don Hop Thu", "hoi_thoai": "HT-1", "trang_thai": "Đã lên đơn", "ma_don": "90001",
		"don_pancake": "90001", "tong": 1175000, "du_lieu": json.dumps(_p()), "tam": 0, "huy_luc": None, "phieu_dat": "",
		"xac_nhan_luc": None, "chot_luc": None, "gui_luc": BAY_GIO, "link_tt": ""}
	d.update(k)
	kho.bang["Vagabond Don Hop Thu"][d["name"]] = d
	return d


class _San:
	"""Dựng sân: kho giả, trạng thái đơn ở Pancake, tin gửi ra, việc nền xếp."""

	def __init__(self, tt=0, day=True, bat=1, gui_ok=True, link="https://x.vn/thanh-toan-don/90001-k7m2xq9p", **don):
		from vagabond import hop_thu_don as hd

		self.hd, self.kho, self.gui, self.xep, self.day = hd, Kho(CD_BAT), [], [], []
		_ht_mo(self.kho)
		khoa, lay = self.kho.sql, self.kho.get_doc
		self.kho.sql = lambda cau="", *a, **k: [("DHT-1",)] if "Don Hop Thu" in str(cau) and "for update" in str(cau) else khoa(cau, *a, **k)
		self.kho.get_doc = lambda a, ten=None, for_update=False: lay(a, ten)
		self.d = _don(self.kho, **don)
		self.tt = tt

		def day_tt(pid, status=3):
			self.day.append((pid, status))
			if day:
				self.tt = status
			return day

		def gui(ht, chu, nguon, nguoi, khoa, *a, **k):
			self.gui.append((ht, chu, khoa))
			return {"ok": 1 if gui_ok else 0, "loi": "" if gui_ok else "Khách đã quá 24 giờ."}
		cai = {"tin": {"xac_nhan": {"bat": bat, "chu": "Xác nhận [Mã đơn].\n[Link thanh toán]"}, "nhan_tien": {"bat": 1, "chu": "Nhận [Số tiền] đơn [Mã đơn]"}}}
		import vagabond.van_don as vd
		from vagabond import hop_thu_khach as hk
		self.moi = Moi(self.kho)
		self.va = [um.patch.object(vd, "_day_trang_thai_pancake", day_tt),
			um.patch("vagabond.tang_qua_don._doc_don_pancake", lambda c, k, pid: None if self.tt is None else {"status": self.tt}),
			um.patch("vagabond.lib.cfg", lambda: Doi(), create=True), um.patch("vagabond.lib.key", lambda *a: "gia", create=True),
			um.patch.object(hk, "gui_trong_khoa", gui), um.patch.object(td, "cai", lambda c=None: cai), um.patch.object(td, "xung_cua", lambda ht: "chị"),
			um.patch.object(td, "ten_cua_hang", lambda m: "D1"), um.patch.object(td, "link_kem", lambda ten: link),
			um.patch.object(td, "xep", lambda ma, ht, gt, khoa, **k: self.xep.append((ma, khoa)) or 1),
			um.patch.object(hd, "now_datetime", lambda: BAY_GIO)]

	def __enter__(self):
		self.moi.__enter__()
		for v in self.va:
			v.start()
		return self

	def __exit__(self, *a):
		for v in reversed(self.va):
			v.stop()
		self.moi.__exit__()


@ca("v1082 Xác nhận đơn (đơn Tạm): chuyển Đã đặt ở Kiểm bánh, bỏ Tạm, xếp đúng một tin xác nhận; người thứ hai bấm thì không gửi thêm")
def _chot():
	with _San(tam=1) as s:
		s.hd.xac_nhan_don("DHT-1")
		la("đơn chuyển sang Đã xác nhận", s.day, [("90001", 1)])
		la("bỏ Tạm, ghi giờ chốt", (s.d["tam"], s.d["chot_luc"]), (0, BAY_GIO))
		la("xếp một tin", s.xep, [("xac_nhan", "td:xn:DHT-1")])
		la("người thứ hai", s.hd.xac_nhan_don("DHT-1").get("lap"), 1)
		la("không gửi thêm, không đẩy thêm", (len(s.xep), len(s.day)), (1, 1))


@ca("v1082 Xác nhận đơn bị chặn thì đơn vẫn Tạm, không báo khách: thiếu địa chỉ, đơn đã huỷ, chưa đọc được đơn, đẩy trạng thái hỏng")
def _chot_chan():
	for ten, dn, chu in (("thiếu địa chỉ, cách trả", dict(du_lieu=json.dumps(_p(dia_chi="", thanh_toan=""))), "Sửa đơn"),
			("huỷ ở máy khác", dict(tt=6), "huỷ"), ("chưa đọc được", dict(tt=None), "Chờ một phút"), ("đẩy hỏng", dict(day=False), "Chờ một phút"),
			("đã có dấu huỷ", dict(huy_luc=BAY_GIO), "huỷ")):
		with _San(tam=1, **dn) as s:
			loi = ""
			try:
				s.hd.xac_nhan_don("DHT-1")
			except Exception as e:  # noqa: BLE001
				loi = str(e)
			dung(ten + ": câu lỗi nói việc cần làm (" + loi[:60] + ")", chu in loi)
			la(ten + ": còn Tạm, chưa báo khách", (s.d["tam"], s.xep), (1, []))


@ca("v1082 đẩy trạng thái đã chốt không bao giờ kéo lùi: đơn đang giao, đã giao, đã huỷ giữ nguyên; đơn Mới mới chuyển")
def _khong_lui():
	for tt, mong, day in ((0, 1, [("90001", 1)]), (1, 1, []), (2, 2, []), (3, 3, []), (6, 6, [])):
		with _San(tt=tt) as s:
			la("đang ở %s" % tt, (s.hd.day_da_chot("90001"), s.day), (mong, day))


@ca("v1082 đơn Tạm: Gửi QR và Gửi xác nhận đều bị chặn, khách không nhận gì; đơn huỷ, tin đang tự gửi cũng bị chặn")
def _tam_khong_gui():
	import datetime

	for ten, dn, ham in (("QR", dict(tam=1), "gui_qr"), ("xác nhận", dict(tam=1), "gui_xac_nhan"),
			("đơn huỷ", dict(huy_luc=BAY_GIO, gui_luc=BAY_GIO - datetime.timedelta(hours=1)), "gui_xac_nhan"), ("đang tự gửi", {}, "gui_xac_nhan")):
		with _San(**dn) as s, um.patch.object(s.hd, "_xn_dang", lambda x: 1 if ten == "đang tự gửi" else 0):
			nem(ten, lambda: getattr(s.hd, ham)("DHT-1"))
			la(ten + ": không gửi", s.gui, [])


@ca("v1082 Gửi xác nhận: khách nhận tin có link, đơn ghi giờ đã báo, khách quen đang Đã nhận chuyển sang Thanh toán để máy soát tiền; gửi hỏng thì không ghi đã báo")
def _gui_xn():
	with _San() as s, um.patch.object(s.hd, "_xn_dang", lambda x: 0):
		s.kho.bang["Vagabond Hoi Thoai"]["HT-1"]["giai_doan"] = "Đã nhận"
		r = s.hd.gui_xac_nhan("DHT-1", "xn:1")
		dung("tin có link", "thanh-toan-don/90001-k7m2xq9p" in s.gui[0][1] and s.gui[0][2] == "xn:DHT-1:xn:1")
		la("ghi", (r["ok"], s.d["xac_nhan_luc"], s.d["link_tt"][-8:], s.kho.bang["Vagabond Hoi Thoai"]["HT-1"]["giai_doan"]), (1, BAY_GIO, "k7m2xq9p", "Thanh toán"))
	with _San(gui_ok=False) as s, um.patch.object(s.hd, "_xn_dang", lambda x: 0):
		nem("gửi hỏng", lambda: s.hd.gui_xac_nhan("DHT-1", "xn:1"))
		la("chưa ghi đã báo", (s.d["xac_nhan_luc"], s.d["link_tt"]), (None, ""))


@ca("v1082 xác nhận ở Quản lý đơn hàng đặt trước: đơn Tạm trong chat theo cùng; còn thiếu ô thì chặn trước khi đổi; đơn thường không đụng")
def _xn_quan_ly():
	with _San(tam=1) as s:
		s.hd.kiem_don_tam("90001")
		s.hd.khi_don_xac_nhan("90001")
		la("hết Tạm, một tin", (s.d["tam"], len(s.xep)), (0, 1))
		s.hd.khi_don_xac_nhan("90001")
		la("gọi lại không gửi thêm", len(s.xep), 1)
	with _San(tam=1, du_lieu=json.dumps(_p(dia_chi=""))) as s:
		nem("thiếu địa chỉ", lambda: s.hd.kiem_don_tam("90001"))
	with _San(tam=0, du_lieu=json.dumps(_p(dia_chi=""))) as s:
		s.hd.kiem_don_tam("90001")
		la("đơn thường", s.xep, [])


@ca("v1082 đơn Tạm bỏ qua địa chỉ, người nhận, cách trả; vẫn bắt món, ngày, giờ, tên, số điện thoại vì bánh phải giữ đúng ngày")
def _thieu_tam():
	from vagabond import hop_thu_don as hd

	with _San():
		p = {"mon": [{"ma": "M1", "sl": 1}], "ngay": "2026-12-24", "khung_gio": "13h - 15h", "ten": "Chị Thử", "sdt": "0900000747",
			"cua_hang": "D1", "sales": "sales@thu.vn"}
		la("đủ để giữ bánh", [c for _o, c in hd._thieu_nhap(p, tam=1)], [])
		dung("chưa đủ để lên đơn thật", {"dia_chi", "thanh_toan"} <= {o for o, _c in hd._thieu_nhap(p)})
		dung("thiếu món, ngày vẫn chặn", {"ngay"} <= {o for o, _c in hd._thieu_nhap(dict(p, ngay="", mon=[]), tam=1)})


@ca("v1082 tin Đã nhận tiền cho đơn chat: báo đúng lúc tiền khớp, một lần cho mỗi tổng tiền; đơn qua ngày nhận hay lên ngoài chat thì không")
def _nhan_tien():
	xep = []
	with um.patch.object(td, "xep", lambda ma, ht, gt, khoa, **k: xep.append((ma, ht, gt["[Số tiền]"], khoa)) or 1), \
			um.patch.object(td, "ten_cua_hang", lambda m: ""), um.patch.object(frappe.utils, "nowdate", lambda: "2026-12-24", create=True):
		d = Doi(name="DHT-1", hoi_thoai="HT-1", ma_don="90001", tong=1175000)
		td.nhan_tien_don_chat(d, _p())
		la("báo", xep, [("nhan_tien", "HT-1", "1.175.000", "td:nt:DHT-1:1175000")])
		td.nhan_tien_don_chat(d, _p(ngay="2026-12-23"))
		td.nhan_tien_don_chat(Doi(d, hoi_thoai=""), _p())
		la("qua ngày nhận, ngoài chat: thôi", len(xep), 1)


@ca("v1082 nhịp kiểm tiền: chỉ đơn vừa khớp sao kê được báo đã nhận tiền; chạy lại và đơn đã trả từ trước không báo")
def _quet_bao():
	from vagabond import hop_thu_don as hd
	from vagabond.khung.kiem_thu.thu_tien_chat_757 import _chay, _don as don, _Kho, _sk, _yc

	bao = []
	kho = _Kho([{"name": "HT-1", "giai_doan": "Thanh toán"}], [don("D1", "90001"), don("D2", "90002")],
		[_yc("Y1", "90001"), _yc("Y2", "90002", nd="ZZZZ9999YYYY8888", tt="Da thanh toan")], [_sk("BT-1")])
	# Chạy thật nhan_tien_don_chat trên đúng các cột câu đọc xin (Codex #1062: thiếu cột hội thoại nên tin không đi).
	with um.patch.object(td, "xep", lambda ma, ht, gt, khoa, **k: bao.append(gt["[Mã đơn]"]) if ht == "HT-1" else 0), \
			um.patch.object(td, "ten_cua_hang", lambda m: ""), um.patch.object(frappe.utils, "nowdate", lambda: "", create=True):
		_chay(kho, hd.quet_tien_chat, ["HT-1"])
		la("chỉ đơn vừa khớp", bao, ["90001"])
		kho.ht[0]["giai_doan"] = "Thanh toán"
		_chay(kho, hd.quet_tien_chat, ["HT-1"])
		la("chạy lại không báo thêm", bao, ["90001"])


@ca("v1082 Lưu kết nối: chỉ gửi công tắc vừa đổi, màn mở từ trước không tắt kênh người khác vừa bật; bật Bỏ Pancake kèm ngày")
def _ket_noi():
	js = r"""
const fs=require('fs'),vm=require('vm');const s=fs.readFileSync('vagabond/public/js/bep/97-hop-thu.js','utf8');
const cat=t=>{const i=s.indexOf('\nfunction '+t+'(');return s.slice(i+1,s.indexOf('\n}\n',i)+3)};
const c={};vm.createContext(c);vm.runInContext(cat('htkKnCongTac')+cat('htkKnThayDoi'),c);
const kn=()=>({bat:1,bo_pancake:0,bo_pancake_tu:'2027-01-01',pancake:[{o_nguon:'fb_nguon',nguon:'Meta'}],kenh:[{o_nhan:'tt_nhan',o_gui:'tt_gui',nhan:1,gui:0},{o_nhan:'zcn_nhan',o_gui:'zcn_gui',nhan:0,gui:0}]});
const a=kn();a.goc=c.htkKnCongTac(a);const r=[c.htkKnThayDoi(a)];a.kenh[1].nhan=1;r.push(c.htkKnThayDoi(a));
const b=kn();b.goc=c.htkKnCongTac(b);b.bo_pancake=1;b.pancake[0].nguon='Pancake';r.push(c.htkKnThayDoi(b));console.log(JSON.stringify(r));"""
	r = subprocess.run(["node", "-e", js], capture_output=True, text=True, timeout=60)
	la("gói gửi", json.loads(r.stdout or "null"), [{}, {"zcn_nhan": 1}, {"bo_pancake": 1, "fb_nguon": "Pancake", "bo_pancake_tu": "2027-01-01"}])


@ca("v1082 lên đơn Tạm thì khách KHÔNG nhận tin xác nhận và đơn ở lại Chờ chốt; lên đơn thường thì gửi tin và chuyển Đã đặt")
def _gan_tam():
	for tam, mong in ((1, []), (0, ["tin", "chot:90001"])):
		with _San(tam=tam) as s:
			lam = []
			with um.patch.object(td, "sau_len_don", lambda d, p: lam.append("tin")), um.patch.object(s.hd, "_xep_da_chot", lambda pid: lam.append("chot:" + pid)), \
					um.patch.object(s.hd, "_ghi_so_dia_chi", lambda *a: None), um.patch.object(frappe, "log_error", lambda *a, **k: None, create=True):
				s.hd._gan_don(Doi(s.d, gui_boi="", khach="", save=lambda **k: None), "HT-1", _p(), "90001", "90001")
			la("Tạm" if tam else "đơn thường", lam, mong)


@ca("v1082 trang thanh toán: yêu cầu đã huỷ hay đã trả thì không soát sao kê lại; đang chờ thì soát, tiền về thì xếp ghi nhận cho đúng hội thoại")
def _vua_ve():
	from vagabond import hop_thu_don as hd, thanh_toan as tt

	for tinh, mong in (("Da huy", (False, 0, [])), ("Da thanh toan", (False, 0, [])), ("Cho thanh toan", (True, 1, [["HT-1"]]))):
		soat, xep, nho = [], [], {}
		dem = Doi(get_value=nho.get, set_value=lambda k, v, **kw: nho.update({k: v}))
		with um.patch.object(hd, "_sao_ke_khop", lambda yc: soat.append(1) or ["BT-1"]), um.patch.object(tt.frappe, "cache", lambda: dem, create=True), \
				um.patch.object(tt.frappe, "db", Doi(get_value=lambda *a, **k: "HT-1")), \
				um.patch.object(tt.frappe, "enqueue", lambda *a, **k: xep.append(k["chi_ht"]), create=True):
			yc = {"name": "Y1", "ma_don": "90001", "tinh_trang": tinh}
			r = [tt._tien_vua_ve(yc), tt._tien_vua_ve(yc)][0]
		la(tinh, (r, len(soat), xep), mong)


@ca("v1082 ô Trang thanh toán ở Cài đặt còn địa chỉ mặc định cũ thì vẫn dùng link ngắn; tiệm tự khai địa chỉ riêng thì giữ")
def _goc_tt():
	from vagabond import thanh_toan as tt

	with um.patch("vagabond.ten_mien.link_gui_khach", lambda d: "https://x.vn" + d):
		for goc in ("", None, "https://order.thevagabondpatisserie.com/tt", " https://thevagabondpatisserie.com/tt/ "):
			la("cũ %s" % goc, tt._link({"trang_thanh_toan": goc}, "90001-k7m2xq9p"), "https://x.vn" + link_ngan.DUONG_TT + "/90001-k7m2xq9p")
		la("địa chỉ riêng", tt._link({"trang_thanh_toan": "https://rieng.vn/tra"}, "M1"), "https://rieng.vn/tra?m=M1")


@ca("v1082 đơn trong sổ đơn ERP: báo Đã nhận tiền đúng lúc đơn vừa trả đủ; đơn đã đủ từ trước hay còn thiếu thì không báo")
def _erp_nhan_tien():
	from vagabond import cua_don

	for ten, truoc, sau, mong in (("vừa đủ", 500000, 0, ["VGB1"]), ("đã đủ từ trước", 0, 0, []), ("còn thiếu", 500000, 100000, [])):
		bao = []
		with um.patch.object(cua_don.frappe, "get_all", lambda *a, **k: [], create=True), um.patch.object(cua_don.frappe, "db", Doi(sql=lambda *a: None)), \
				um.patch.object(cua_don, "doc", lambda ma: {"con_thu": truoc}), um.patch.object(cua_don, "sua", lambda ma, th: {"con_thu": sau}), \
				um.patch.object(cua_don.t, "ghi_ngan_hang", lambda o, gd: {"bank_payments": 1}), um.patch.object(td, "nhan_tien_ma", bao.append), \
				um.patch.object(cua_don.frappe, "enqueue", lambda *a, **k: None, create=True):
			cua_don._ghi_tien("VGB1", [])
		la(ten, bao, mong)


@ca("v1082 Quản lý đơn hàng đặt trước: xác nhận đơn Tạm còn thiếu ô thì dừng TRƯỚC khi đổi trạng thái; huỷ đơn thì không soát ô thiếu")
def _erp_xac_nhan():
	from vagabond import don_erp as E, so_don_erp_thuan as S

	def chay(tt, thieu):
		lam = []

		def kiem(ma):
			lam.append("kiem")
			if thieu:
				raise ValueError("thiếu địa chỉ")
		with um.patch.object(E, "_kiem_ghi", lambda: None), um.patch.object(E, "_doc", lambda ma, khoa=False: (Doi(name="VGB1"), {"status": 0, "prepaid": 0})), \
				um.patch.object(E, "_ly_do_khoa", lambda o: ""), um.patch.object(E.t, "loi_doi_tt", lambda *a: ""), um.patch.object(E, "_ghi", lambda f: lam.append("ghi")), \
				um.patch.object(E, "_vet", lambda *a: None), um.patch.object(E, "_xem", lambda ma: {}), \
				um.patch.object(E, "_ma", lambda ma: ma), um.patch.object(E, "_khoa_huy", lambda o: ""), um.patch.object(E, "_erp", lambda o: {"ycsx": ""}), \
				um.patch.object(E, "huy_don", Doi(YC_DA_LEN=(), khoa_don_chat=lambda ma: lam.append("khoa"), sau_huy=lambda *a: lam.append("theo"))), \
				um.patch.object(E.D, "kiem_don_tam", kiem), um.patch.object(E.D, "khi_don_xac_nhan", lambda ma: lam.append("bao")):
			try:
				E.doi_trang_thai("VGB1", tt, "x")
			except ValueError:
				lam.append("chan")
		return lam
	la("thiếu ô", chay(S.TT_XAC_NHAN, 1), ["kiem", "chan"])
	la("đủ ô", chay(S.TT_XAC_NHAN, 0), ["kiem", "ghi", "bao"])
	la("huỷ: khoá đơn chat trước, ghi, rồi các phần đi theo (v1149)", chay(S.TT_HUY, 1), ["khoa", "ghi", "theo"])


@ca("v1082 sửa đơn Tạm không bắt điền địa chỉ, cách trả; sửa đơn đã chốt vẫn bắt đủ; xem trước và cập nhật cùng một luật")
def _sua_tam():
	from vagabond import sua_don as sd

	for tam in (1, 0):
		hoi = []

		def thieu(p, ma=None, tam=0):
			hoi.append(tam)
			return [("dia_chi", "THIEU")]
		d = Doi(name="DHT-1", tam=tam, tong=1, modified="x", ma_don="90001", don_pancake="90001", as_dict=lambda: {})
		with um.patch.object(sd.hop_thu, "_kiem", lambda *a, **k: None), um.patch.object(sd, "_don_goc", lambda ma: (ma, "")), um.patch.object(sd, "_doc", lambda ma, khoa=False: (d, _p())), \
				um.patch.object(sd, "_kiem_mo", lambda *a, **k: ("PANCAKE", {})), um.patch.object(sd, "_p_moi", lambda *a: (_p(), [])), um.patch.object(sd, "_da_tra", lambda *a: 0), \
				um.patch.object(sd.S, "nguon", lambda x: "PANCAKE"), um.patch.object(sd, "_ten_sales", lambda: {}), um.patch.object(sd.D, "_ten_cua_hang", lambda: {}), \
				um.patch.object(sd.D, "_thieu_nhap", thieu):
			sd.xem_sua("DHT-1", {})
			nem("cập nhật bị chặn", lambda: sd.cap_nhat_don("DHT-1", {}))
		la("tam=%s: cả hai nơi" % tam, hoi, [tam, tam])


def _tin(s, khoa, tt, phut=0):
	import datetime

	s.kho.bang["Vagabond Tin Nhan"][khoa] = {"name": khoa, "hoi_thoai": "HT-KHAC", "khoa_gui": khoa, "trang_thai": tt, "chieu": "Ra", "luc": BAY_GIO - datetime.timedelta(minutes=phut)}


@ca("v1082 Codex #1062: hàng đợi chậm, Sales đã bấm Gửi xác nhận thì tin tự gửi tới lượt phải thôi; khách nhận đúng một tin")
def _mot_tin():
	import datetime

	cu = dict(chot_luc=BAY_GIO - datetime.timedelta(minutes=3), gui_luc=BAY_GIO - datetime.timedelta(minutes=3))
	nen_gui = lambda: td.gui_su_kien("xac_nhan", "HT-1", {}, "td:xn:DHT-1", don="DHT-1")  # noqa: E731
	with _San(**cu) as s, um.patch.object(s.hd, "_xn_dang", lambda x: 0):
		la("Sales gửi tay ở phút thứ ba", s.hd.gui_xac_nhan("DHT-1", "a", da_xn="")["ok"], 1)
		la("việc nền tới sau", (nen_gui(), len(s.gui)), ("da_co", 1))
	for tt, mong in (("Đang gửi", "da_co"), ("Đã gửi", "da_co"), ("Chưa rõ", "da_co"), ("Lỗi", "gui")):
		with _San(**cu) as s, um.patch.object(s.hd, "_xn_dang", lambda x: 0):
			_tin(s, "xn:DHT-1:a", tt)
			la("tin tay đang ở " + tt, (nen_gui(), len(s.gui)), (mong, int(mong == "gui")))
	with _San(**cu) as s, um.patch.object(s.hd, "_xn_dang", lambda x: 0):
		_tin(s, "xn:DHT-19:a", "Đã gửi")
		la("tin của đơn khác không tính", nen_gui(), "gui")
	for ten, gui in (("việc nền", nen_gui), ("Sales", lambda: s.hd.gui_xac_nhan("DHT-1", "a", da_xn=""))):
		with _San(**cu) as s, um.patch.object(s.hd, "_xn_dang", lambda x: 0), um.patch.object(td, "link_kem", lambda ma: s.d.update(huy_luc=BAY_GIO) or "x"):
			if ten == "Sales":
				nem("đơn huỷ trong lúc xin link: Sales", gui)
			else:
				la("đơn huỷ trong lúc xin link: việc nền", gui(), "huy")
			la("không gửi: " + ten, s.gui, [])


@ca("v1082 Codex #1062: chiều ngược lại, tin tự gửi hay Sales khác vừa gửi mà màn còn cũ thì bấm Gửi xác nhận không ra tin thứ hai; màn đã thấy giờ gửi thì gửi lại được")
def _mot_tin_nguoc():
	import datetime

	cu = dict(chot_luc=BAY_GIO - datetime.timedelta(minutes=3), gui_luc=BAY_GIO - datetime.timedelta(minutes=3))
	with _San(xac_nhan_luc=BAY_GIO, **cu) as s, um.patch.object(s.hd, "_xn_dang", lambda x: 0):
		la("màn cũ", (s.hd.gui_xac_nhan("DHT-1", "a", da_xn="").get("lap"), s.gui), (1, []))
		la("màn đã thấy: gửi lại", (s.hd.gui_xac_nhan("DHT-1", "a", da_xn=str(BAY_GIO)).get("lap"), len(s.gui)), (None, 1))
	for khoa in ("td:xn:DHT-1", "xn:DHT-1:a", "xn:DHT-1:b"):
		for tt, phut in (("Chưa rõ", 0), ("Chưa rõ", 90), ("Đang gửi", 5)):
			with _San(**cu) as s, um.patch.object(s.hd, "_xn_dang", lambda x: 0):
				_tin(s, khoa, tt, phut)
				r = s.hd.gui_xac_nhan("DHT-1", "a", da_xn="")
				la("%s %s %s phút: hỏi Sales, chưa gửi" % (khoa, tt, phut), (r["ok"], r["hoi"], s.gui, s.d["xac_nhan_luc"]), (0, 1, [], None))
				s.hd.gui_xac_nhan("DHT-1", "moi", da_xn="", chac=1)
				la("Sales chắc thì gửi", len(s.gui), 1)
				s.hd.gui_xac_nhan("DHT-1", "nua", da_xn=str(BAY_GIO))
				la("đã báo sau đó: gửi lại không hỏi nữa", len(s.gui), 2)
	for phut in (0, 90):
		with _San(**cu) as s, um.patch.object(s.hd, "_xn_dang", lambda x: 0):
			s.kho.bang["Vagabond Hoi Thoai"]["HT-KHAC"] = dict(s.kho.bang["Vagabond Hoi Thoai"]["HT-1"], name="HT-KHAC", giai_doan="Đã nhận")
			_tin(s, "td:xn:DHT-1", "Đã gửi", phut)
			la("chưa rõ rồi kênh báo đã tới: ghi bù, không gửi thêm", (s.hd.gui_xac_nhan("DHT-1", "a", da_xn="").get("lap"), s.gui, s.d["xac_nhan_luc"],
				s.kho.bang["Vagabond Hoi Thoai"]["HT-KHAC"]["giai_doan"]), (1, [], BAY_GIO, "Thanh toán"))
	truoc = BAY_GIO - datetime.timedelta(hours=1)
	with _San(xac_nhan_luc=truoc, **cu) as s, um.patch.object(s.hd, "_xn_dang", lambda x: 0):
		s.kho.bang["Vagabond Hoi Thoai"]["HT-KHAC"] = dict(s.kho.bang["Vagabond Hoi Thoai"]["HT-1"], name="HT-KHAC")
		bam = lambda: s.hd.gui_xac_nhan("DHT-1", "a", da_xn=str(truoc))  # noqa: E731
		_tin(s, "xn:DHT-1:b", "Chưa rõ", 10)
		la("đơn đã báo, lần gửi lại chưa rõ: hỏi", (bam().get("hoi"), s.gui), (1, []))
		_tin(s, "xn:DHT-1:b", "Đã gửi", 10)
		la("rồi kênh báo lần gửi lại đã tới: ghi bù, không gửi", (bam().get("lap"), s.gui, s.d["xac_nhan_luc"]), (1, [], BAY_GIO))
		la("màn thấy giờ mới, Sales muốn gửi nữa thì gửi", (s.hd.gui_xac_nhan("DHT-1", "c", da_xn=str(BAY_GIO)).get("lap"), len(s.gui)), (None, 1))
	for khoa, tt, phut, chan in (("td:xn:DHT-1", "Đang gửi", 0, 1), ("xn:DHT-1:b", "Đang gửi", 1, 1),
			("xn:DHT-1:a", "Đang gửi", 0, 0), ("td:xn:DHT-1", "Lỗi", 0, 0), ("xn:DHT-12:b", "Đang gửi", 0, 0)):
		with _San(**cu) as s, um.patch.object(s.hd, "_xn_dang", lambda x: 0):
			_tin(s, khoa, tt, phut)
			if chan:
				nem("%s %s" % (khoa, tt), lambda: s.hd.gui_xac_nhan("DHT-1", "a", da_xn=""))
			else:
				s.hd.gui_xac_nhan("DHT-1", "a", da_xn="")
			la("%s %s: số tin" % (khoa, tt), len(s.gui), 0 if chan else 1)


@ca("v1082 Codex #1062: phiếu đặt ERP đã huỷ hay đóng ở nơi khác thì Xác nhận đơn, Gửi xác nhận và tin tự gửi đều dừng, khách không nhận gì")
def _phieu_huy():
	from vagabond import don_chat_erp

	for huy in (1, None, 0):
		doc = []

		def tom(so, khoa=False):
			doc.append(khoa)
			return None if huy is None else {"huy": huy}
		with _San(tam=1, phieu_dat="SO-1", don_pancake="") as s, um.patch.object(don_chat_erp, "tom_tat", tom), um.patch.object(s.hd, "_xn_dang", lambda x: 0):
			if huy == 0:
				s.hd.xac_nhan_don("DHT-1")
				la("phiếu còn: xác nhận, đọc có khoá", (s.d["tam"], len(s.xep), doc), (0, 1, [True]))
				continue
			nem("xác nhận", lambda: s.hd.xac_nhan_don("DHT-1"))
			la("còn Tạm, không báo khách", (s.d["tam"], s.xep), (1, []))
			s.d["tam"] = 0
			nem("gửi xác nhận", lambda: s.hd.gui_xac_nhan("DHT-1", "xn:1"))
			with um.patch.object(td, "ten_cua_hang", lambda m: ""):
				la("tin tự gửi tới lượt thì thôi", td.gui_su_kien("xac_nhan", "HT-1", {}, "td:xn:DHT-1", don="DHT-1"), "huy")
			la("không gửi", s.gui, [])
