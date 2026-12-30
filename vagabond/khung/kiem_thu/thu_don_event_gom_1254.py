# -*- coding: utf-8 -*-
"""v1254: đơn event, tea break, bánh công ty nằm trong màn Đơn hàng, phân công như đơn lẻ.

Anh Việt 30/12/2026 17:37: "Còn đơn tiệc, event,... gom luôn được không?". Phần thuần và phép ghép ở đây; vận đơn thật
trên ERPNext ở kiem_that/thu_don_event_gom_1254.py; màn chạy thật ở hanh_vi/mot_man_don_hang_1090.js. Dữ liệu giả.
"""

import os
from unittest import mock

from vagabond.khung.kiem_thu.nen import ca, dung, gia_lap, la

gia_lap()

from vagabond import chong_nham, don_event as de, event_van_don as ev, hoi_truoc_giao_thuan as htg, so_don, so_don_thuan as t  # noqa: E402

HOM = "2026-12-30"
DON = {"name": "HD-1", "ma": "EV2612-001", "ten": "Tea break mẫu", "ten_loai": "Tea break", "trang_thai": "Đang thực hiện", "ngay": HOM, "gio": "09:30",
	"dia_diem": "12 Đường Thử", "ten_khach": "Công ty Mẫu", "sdt_khach": "0900000111", "mon": [{"ma": "M1", "ten": "Bánh Thử", "sl": 40}, {"ma": "", "ten": "Món riêng", "sl": 2}]}
TIEN = {"gia_tri": 12000000.0, "da_ghi_so": 5000000, "cho_ghi_so": 1000000, "con": 6000000, "tra_sau": 0}


def _dong(don=None, tien=None, da_lap=False):
	r = t.chot_thu(t.dong_event(dict(DON, **(don or {})), dict(TIEN, **(tien or {})), HOM, da_lap))
	r["nhom"] = t.nhom_viec(r)
	r["o"] = t.cac_o(r)
	return r


@ca("v1254 tiền của đơn event: còn phải thu là Chờ thanh toán, vẫn phân công được; trả sau hoá đơn, đủ tiền thì chờ giao; người giao không bao giờ phải thu")
def _tien():
	r = _dong()
	la("còn thu", (r["tt"], r["o"], r["da_thu"], r["con"], r["thu"], r["phan_cong"]), ("cho_tt", ["tra", "gan"], 6000000, 6000000, 0, 1))
	r = _dong(tien={"tra_sau": 1})
	la("trả sau", (r["tt"], r["o"], r["thu"], r["nhan_thu"]), ("cho_giao", ["gan"], 0, "Khách trả sau hoá đơn, không thu khi giao"))
	r = _dong(tien={"con": 0})
	la("đủ tiền", (r["tt"], r["nhan_thu"]), ("cho_giao", "Khách đã trả, không thu khi giao"))
	la("chưa ghi giá", _dong(tien={"gia_tri": 0, "con": 0})["nhan_thu"], "Đơn chưa ghi giá gói, không thu khi giao")
	la("đủ món, kể cả món chưa có mã", [(m["ma"], m["ten"], m["sl"]) for m in _dong()["mon"]], [("M1", "Bánh Thử", 40), ("", "Món riêng", 2)])
	le = _dong({"mon": [{"ma": "M1", "ten": "Bánh Thử", "sl": 1.5, "dvt": "Kg"}, {"ma": "M2", "ten": "Nửa ổ", "sl": 0.5, "dvt": "cái"}, {"ma": "M3", "ten": "Tròn", "sl": 3.0}]})
	la("số lẻ giữ nguyên, số tròn không đuôi, đơn vị khác cái đi theo", [(m["sl"], str(m["sl"]), m.get("dvt")) for m in le["mon"]], [(1.5, "1.5", "Kg"), (0.5, "0.5", None), (3, "3", None)])
	la("cộng món không mất phần lẻ", [(x["ma"], x["sl"]) for x in t.tong_mon([le, le])], [("M3", 6), ("M1", 3), ("M2", 1)])
	ds = [{"ma": "M1", "ten": "Bánh Thử", "sl": 40.0}, {"ma": None, "ten": "Món riêng", "sl": 2}]
	vd = dict(ev.o_van_don(DON), trang_thai="Chờ giao")
	la("vận đơn lệch đơn: đúng thì 0; khác địa chỉ, ngày, món thì 1; đã giao, đã huỷ thì thôi", [ev.lech(DON, x, m) for x, m in ((vd, ds), (dict(vd, dia_chi="Chỗ cũ"), ds),
		(dict(vd, ngay_giao="2026-12-01"), ds), (vd, ds[:1]), (dict(vd, dia_chi="Chỗ cũ", trang_thai="Đã giao"), ds), (dict(vd, dia_chi="Chỗ cũ", trang_thai="Huỷ"), ds), (None, []))], [0, 1, 1, 1, 0, 0, 0])
	la("cộng số lẻ không ra đuôi", t.tong_mon([{"mon": [{"ma": "M", "sl": 0.1}, {"ma": "M", "sl": 0.2}]}])[0]["sl"], 0.3)
	la("vận đơn ghi đủ số lẻ, đơn vị khác cái nằm sau tên", [(m["ten"], m["so_luong"]) for m in ev.o_mon({"mon": [{"ten": "Bánh", "sl": 1.5, "dvt": "Kg"}, {"ten": "Bánh", "sl": 2, "dvt": "Cái"}]})], [("Bánh (Kg)", 1.5), ("Bánh", 2)])


@ca("v1254 đơn cũ giao từ trước khi có vận đơn không đòi phân công lại; đơn hôm qua, đơn từng có vận đơn thì vẫn phải thấy; đơn huỷ là đã huỷ")
def _cu():
	xem = lambda ngay, **k: (lambda r: (r["tt"], r["nhom"], r["phan_cong"]))(_dong({"ngay": ngay}, {"con": 0}, **k))
	la("hôm nay, hôm qua, ngày tới", [xem(x) for x in (HOM, "2026-12-29", "2027-01-05")], [("cho_giao", "gan", 1)] * 3)
	la("hôm kia, chưa từng có vận đơn", xem("2026-12-28"), ("da_giao", "xong", 0))
	la("hôm kia mà từng có vận đơn", xem("2026-12-28", da_lap=True), ("cho_giao", "gan", 1))
	la("huỷ, kể cả ngày cũ", [_dong({"trang_thai": "Huỷ", "ngay": x})["nhom"] for x in (HOM, "2026-12-01")], ["huy", "huy"])


def _vd(tt="cho_giao", nhan="Chờ giao", **them):
	return dict({"name": "VD-1", "don_event": "HD-1", "dong": {"khoa": "event:x", "vd": "VD-1", "vdo": {"name": "VD-1", "trang_thai": nhan}, "tt": tt, "nhan_tt": nhan, "gio": "10:00"}}, **them)


@ca("v1254 ghép vận đơn: một đơn một dòng, đã giao và lỗi giao theo vận đơn, vận đơn huỷ là chưa phân công, đơn huỷ giữ huỷ, không quyền xem đơn thì vận đơn đứng riêng")
def _ghep():
	r = _dong()
	g = lambda vd, rr=r: [(x.get("mo"), x["tt"], x.get("vd")) for x in t.gop_event([rr], [vd])]
	la("chờ giao vẫn giữ Chờ thanh toán", g(_vd()), [("HD-1", "cho_tt", "VD-1")])
	la("đã giao, có lỗi", [g(_vd("da_giao", "Đã giao")), g(_vd("can_xu", "Không giao được"))], [[("HD-1", "da_giao", "VD-1")], [("HD-1", "can_xu", "VD-1")]])
	la("vận đơn huỷ", g(_vd("da_huy", "Huỷ")), [("HD-1", "cho_tt", None)])
	la("đơn huỷ", g(_vd(), _dong({"trang_thai": "Huỷ"})), [("HD-1", "da_huy", None)])
	la("đứng riêng", len(t.gop_event([], [_vd()])), 1)
	la("giờ lấy của đơn event", t.gop_event([r], [_vd()])[0]["gio"], "09:30")


@ca("v1254 vận đơn đổi theo đơn event: chỉ ghi ô khác, đã giao hay Sales tự huỷ thì không đụng, huỷ đơn thì huỷ vận đơn, không thu hộ")
def _viec():
	o = ev.o_van_don(DON)
	la("ô vận đơn", (o["ma_don"], o["khach"], o["ngay_giao"], o["gio_giao"], o["dia_chi"], "tien_thu_ho" in o), ("EV2612-001", "Công ty Mẫu", HOM, HOM + " 09:30:00", "12 Đường Thử", False))
	la("không giờ", ev.o_van_don(dict(DON, gio=""))["gio_giao"], "")
	import datetime

	cu = dict(o, ngay_giao=datetime.date(2026, 12, 30), sdt=None)
	la("khác", ev.khac(dict(o, ngay_giao=datetime.date(2026, 12, 30)), o), {})
	la("rỗng và None là một", ev.khac(cu, dict(o, sdt="")), {})
	la("đổi giờ, đổi chỗ", ev.khac(cu, ev.o_van_don(dict(DON, gio="10:00", dia_diem="9 Đường Mới", sdt_khach=""))), {"gio_giao": HOM + " 10:00:00", "dia_chi": "9 Đường Mới"})
	v = lambda huy, tt, moi=1: ev.viec_dong_bo(huy, {"trang_thai": tt}, moi)
	la("đang mở", [v(0, "Chờ giao"), v(0, "Đang giao"), v(0, "Chờ giao", 0), v(1, "Chờ giao", 0)], ["doi", "doi", "", "huy"])
	la("đã xong", [v(h, x) for h in (0, 1) for x in ("Đã giao", "Huỷ")], [""] * 4)
	la("chưa có vận đơn", ev.viec_dong_bo(0, None, 1), "")


@ca("v1254 mở lại vận đơn từng gọi xe (đơn event và đơn sỉ): người bấm được nhắc đúng chuyến cũ; chưa gọi xe thì không nhắc")
def _xe_cu():
	from vagabond import si_van_don as sv

	fr = mock.MagicMock()
	fr._dict = dict
	doc = mock.MagicMock()
	doc.name, doc.trang_thai = "HD-1", "Đang thực hiện"
	for ma, mong in (("CX-1", True), ("", False)):
		vd = mock.MagicMock(trang_thai="Huỷ", booking_id=ma, kenh="BE", shipper=None)
		vd.name = "VD-1"
		with mock.patch.object(ev, "frappe", fr), mock.patch.object(ev, "_van_don", lambda *a, **k: vd), mock.patch.object(ev, "_ghi"), \
				mock.patch.object(de, "_tom_tat", lambda d, h: DON), mock.patch.object(ev, "khac", lambda *a: {}):
			la("event " + ma, "CX-1" in ev.dong_bo(doc, mo_lai=1), mong)
		bs = mock.MagicMock()
		bs.tom_tat.return_value = {"lich": "da_chot", "trang_thai": "cho_giao", "ngay_hen": HOM}
		vd.ly_do_loi, vd.get = "", lambda k, d=None: {"trang_thai": "Huỷ", "ly_do_loi": ""}.get(k, d)
		with mock.patch.object(sv, "frappe", fr), mock.patch.object(sv, "_van_don", lambda *a, **k: vd), mock.patch.object(sv, "_bs", lambda: bs):
			la("sỉ " + ma, "CX-1" in sv.dong_bo("SO-1", mo_lai=1)["nhac"], mong)


@ca("v1254 nhắc người giao có tính đơn event; máy không tự nhắn khách của đơn event trước giờ giao; đơn Sales lên không treo nhãn Chưa xem")
def _nhac():
	r = _dong(tien={"con": 0})
	la("sắp tới giờ chưa có người", chong_nham.con_phut(r, HOM, 9 * 60) is not None, True)
	la("hôm qua chưa ai giao", chong_nham.quen_giao(_dong({"ngay": "2026-12-29"}, {"con": 0}), HOM, 600), "hom_qua")
	vd = {"kenh": "Shipper nội bộ", "trang_thai": "Chờ giao"}
	la("tin hỏi khách", (bool(htg.la_don_giao(vd)), bool(htg.la_don_giao(dict(vd, don_event="HD-1"))), "don_event" in htg.O_KEM), (True, False, True))
	la("nhãn chưa xem", t.la_moi(dict(r, xem=["vd:VD-1"], dat=HOM + " 09:00", sales="Nhân viên"), None, "2026-12-01"), False)


@ca("v1254 nhịp 5 phút: đơn lỗi không chặn đơn sau, mỗi đơn khoá rồi mới đồng bộ; đồng bộ hỏng lúc lưu thì nhắc luôn xe đã gọi")
def _nhip():
	fr, di = mock.MagicMock(), []

	def db(doc):
		di.append(doc)
		if doc == "khoá HD-1":
			raise RuntimeError("hỏng")
	with mock.patch.object(ev, "frappe", fr), mock.patch.object(ev, "dong_bo", db), mock.patch.object(de, "_lay_khoa", lambda n: "khoá " + n):
		ev.quet(["HD-2", "HD-1"])
	la("đi hết, đơn hỏng thì lùi và ghi lỗi", (di, fr.db.commit.call_count, fr.db.rollback.call_count, fr.log_error.call_count), (["khoá HD-1", "khoá HD-2"], 1, 1, 1))
	doc = mock.MagicMock()
	doc.name = "HD-1"
	with mock.patch.object(ev, "frappe", fr), mock.patch.object(ev, "dong_bo", side_effect=RuntimeError("hỏng")), \
			mock.patch.object(ev, "_van_don", lambda n: mock.MagicMock(kenh="BE", booking_id="CX-1")):
		cau = ev.dong_bo_kem(doc)
	dung("nhắc cả hai việc", "chưa đổi theo" in cau and "Đã gọi xe BE" in cau)


@ca("v1254 đọc đơn event cho màn: vận đơn đọc theo đơn, không theo ngày trên vận đơn; người không có quyền không đọc được")
def _doc():
	goi, goc = [], dict(ev.o_van_don(DON), trang_thai="Chờ giao")
	mon = [{"ma": m["ma"], "ten": m["ten"], "sl": m["sl"]} for m in DON["mon"]]
	doc = mock.MagicMock(creation="2026-12-20 09:00:00")
	with mock.patch.object(so_don.frappe, "get_all", lambda dt, **k: ["HD-1"]), mock.patch.object(so_don.frappe, "get_doc", lambda *a: doc), \
			mock.patch.object(so_don, "nowdate", lambda: HOM), mock.patch.object(de, "_tom_tat", lambda d, h: DON), mock.patch.object(de, "_tien_don", lambda d: TIEN), \
			mock.patch.object(so_don, "_doc_van_don", lambda tu, den, d, loc=None: goi.append(loc) or [dict(_vd(), goc=goc, mon=mon)]):
		r = so_don._doc_event("2026-12-23", "2027-02-28")
		la("khớp đơn thì không dấu", r[0].get("vd_lech"), None)
		goc["dia_chi"] = "Chỗ cũ"
		la("vận đơn chưa đổi theo thì có dấu", so_don._doc_event("2026-12-23", "2027-02-28")[0].get("vd_lech"), 1)
		goi.pop()
	la("một dòng, có vận đơn", [(x["ma"], x["vd"], x["tao"]) for x in r], [("EV2612-001", "VD-1", "2026-12-20 09:00")])
	la("lọc vận đơn theo đơn", goi, [{"don_event": ["in", ["HD-1"]]}])
	with mock.patch.object(de, "_bo_phan_cua", lambda: []):
		for vai, mong in (({"Sales User"}, True), ({"Accounts User"}, True), ({"Employee"}, False), ({"VGB - Quản lý cửa hàng"}, False)):
			with mock.patch.object(de, "_vai", lambda v=vai: v):
				la("quyền " + sorted(vai)[0], de.xem_duoc(), mong)


@ca("v1254 mọi đường ghi đơn event đều kéo vận đơn theo: lưu bản mới, bếp trưởng đồng ý đổi, huỷ")
def _cua_ghi():
	src = open(os.path.join(os.path.dirname(de.__file__), "don_event.py"), encoding="utf8").read()
	for ham in ("luu", "bep_duyet_doi", "huy"):
		dung(ham, "event_van_don.dong_bo_kem(doc)" in src.split("\ndef %s(" % ham)[1].split("\ndef ")[0])
