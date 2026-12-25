# -*- coding: utf-8 -*-
"""v930: chặn đặt trùng khi nhà cung cấp chưa giao (anh Việt họp Kho 21/12/2026).

A. Món còn đơn cũ QUÁ HẸN chưa giao thì không ghi sổ được đơn mới, tới khi Thu
   mua bấm Huỷ phần chưa giao hoặc Hẹn lại ngày giao.
B. Bộ phận xin mua thấy món đã đặt mà chưa về, có nút Nhắc Thu mua; 08:00 bộ
   phận đã xin nhận tin món trễ hẹn.

Phần thuần của vagabond/don_mua_cho.py, hàng rào before_submit với cơ sở dữ liệu
giả, một nguồn cho chữ "quá hẹn", và hành vi màn app (nạp nguyên app_bep.js vào
node). Dữ liệu giả.
"""
import io
import json
import os
import re
import subprocess
import sys

from vagabond.khung.kiem_thu.nen import ca, dung, la, nem, gia_lap

gia_lap()

if not hasattr(sys.modules["frappe"].utils, "get_url"):
	sys.modules["frappe"].utils.get_url = lambda *a, **k: "https://vagabond.test"

from vagabond import don_mua_cho as dm  # noqa: E402

GOC = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def _doc(ten):
	return io.open(os.path.join(GOC, ten), encoding="utf-8").read()


def _dong(**k):
	d = {"ma": "NL-1", "ten_mon": "Bột giả", "don": "PO-1", "ncc": "NCC-1", "ten_ncc": "NCC giả", "ngay": "2026-12-01",
		"hen": "2026-12-10", "hen_lai": None, "con_lai": 5, "dvt": "Kg", "da_nhan_don": 0}
	d.update(k)
	return d


@ca("v930 hẹn hiệu lực: lấy ngày muộn hơn giữa hẹn trên đơn và hẹn lại; trống bên nào lấy bên kia")
def _hen():
	la("chỉ hẹn trên đơn", dm.hen_hieu_luc("2026-12-10", None), "2026-12-10")
	la("hẹn lại muộn hơn", dm.hen_hieu_luc("2026-12-10", "2026-12-24"), "2026-12-24")
	la("hẹn lại sớm hơn không kéo lùi", dm.hen_hieu_luc("2026-12-10", "2026-12-05"), "2026-12-10")
	la("chỉ hẹn lại", dm.hen_hieu_luc("", "2026-12-24"), "2026-12-24")
	la("không có gì", dm.hen_hieu_luc(None, None), "")
	import datetime
	la("nhận kiểu ngày và giờ", dm.hen_hieu_luc(datetime.date(2026, 12, 10), datetime.datetime(2026, 12, 11, 23, 59)), "2026-12-11")


@ca("v930 quá hẹn: hôm nay còn trong hẹn; 28/02, cuối tháng, cuối năm; hẹn lại kéo dài hẹn")
def _qua_hen():
	la("đúng ngày hẹn chưa quá", dm.la_qua_hen("2026-12-21", None, "2026-12-21"), False)
	la("qua một ngày là quá", dm.la_qua_hen("2026-12-20", None, "2026-12-21"), True)
	la("hẹn lại tới 24 thì chưa quá", dm.la_qua_hen("2026-12-10", "2026-12-24", "2026-12-21"), False)
	la("hẹn lại cũng trễ", dm.la_qua_hen("2026-12-10", "2026-12-15", "2026-12-21"), True)
	la("không hẹn thì không quá", dm.la_qua_hen(None, None, "2026-12-21"), False)
	la("28/02 qua 01/03 trễ 1 ngày", dm.so_ngay_tre("2027-02-28", None, "2027-03-01"), 1)
	la("31/12 qua 02/01 trễ 2 ngày", dm.so_ngay_tre("2026-12-31", None, "2027-01-02"), 2)
	la("30/11 qua 01/12", dm.so_ngay_tre("2026-11-30", None, "2026-12-01"), 1)
	la("chưa trễ là 0", dm.so_ngay_tre("2026-12-25", None, "2026-12-21"), 0)
	la("trễ tính từ hẹn lại", dm.so_ngay_tre("2026-12-01", "2026-12-18", "2026-12-21"), 3)


@ca("v930 gom đơn mở theo món: cộng hai dòng cùng đơn, bỏ dòng hết nợ, xếp hẹn sớm trước, cờ chưa về gì")
def _gom():
	t = dm.gom_don_mo([
		_dong(don="PO-2", hen="2026-12-18", con_lai=2, da_nhan_don=40),
		_dong(don="PO-1", con_lai=3),
		_dong(don="PO-1", con_lai=2),
		_dong(don="PO-3", con_lai=0),
		_dong(ma="NL-2", don="PO-4", hen="2026-12-25", hen_lai=None),
		_dong(ma="", don="PO-5"),
	], "2026-12-21")
	la("hai món", sorted(t), ["NL-1", "NL-2"])
	la("NL-1: PO-1 hẹn sớm trước, cộng 5; bỏ PO-3 hết nợ", [(x["don"], x["con_lai"]) for x in t["NL-1"]], [("PO-1", 5.0), ("PO-2", 2.0)])
	la("PO-1 trễ 11 ngày chưa về gì", (t["NL-1"][0]["qua_hen"], t["NL-1"][0]["tre_ngay"], t["NL-1"][0]["chua_ve_gi"]), (1, 11, 1))
	la("PO-2 đã nhận một phần", t["NL-1"][1]["chua_ve_gi"], 0)
	la("NL-2 còn trong hẹn", t["NL-2"][0]["qua_hen"], 0)
	la("rỗng", dm.gom_don_mo(None, "2026-12-21"), {})


@ca("v930 chặn: chỉ đơn QUÁ HẸN của món sắp đặt; không chặn đơn đang ghi sổ; đơn trong hẹn không chặn")
def _don_chan():
	t = dm.gom_don_mo([_dong(don="PO-1"), _dong(don="PO-2", hen="2026-12-25"), _dong(ma="NL-9", don="PO-9")], "2026-12-21")
	la("NL-1: chỉ PO-1 quá hẹn", [x["don"] for x in dm.don_chan(t, ["NL-1"])], ["PO-1"])
	la("đơn đang ghi sổ không chặn chính nó", dm.don_chan(t, ["NL-1"], "PO-1"), [])
	la("món khác không dính", dm.don_chan(t, ["NL-5"]), [])
	la("món trùng trong danh sách không lặp", len(dm.don_chan(t, ["NL-1", "NL-1"])), 1)
	c = dm.cau_chan(dm.don_chan(t, ["NL-1", "NL-9"]))
	dung("câu chặn nói đơn, NCC, hẹn, trễ", "đơn PO-1 của NCC giả, hẹn 10/12 (trễ 11 ngày), còn chờ 5 Kg" in c)
	dung("câu chặn chỉ đúng hai nút", "Huỷ phần chưa giao" in c and "Hẹn lại ngày giao" in c)
	nhieu = dm.gom_don_mo([_dong(ma="NL-%d" % i, don="PO-%d" % i) for i in range(7)], "2026-12-21")
	c7 = dm.cau_chan(dm.don_chan(nhieu, ["NL-%d" % i for i in range(7)]))
	dung("7 dòng: kể 5, còn lại gom", "và 2 dòng nữa" in c7 and c7.count("- Bột giả") == 5)
	la("không chặn thì không có câu", dm.cau_chan([]), "")


@ca("v930 hẹn lại: từ hôm nay tới 60 ngày; ngày trống, ngày cũ, ngày sai bị chặn")
def _ngay_hen_lai():
	la("hôm nay được", dm.kiem_ngay_hen_lai("2026-12-21", "2026-12-21"), ("2026-12-21", None))
	la("60 ngày được", dm.kiem_ngay_hen_lai("2027-02-19", "2026-12-21")[1], None)
	dung("61 ngày bị chặn", dm.kiem_ngay_hen_lai("2027-02-20", "2026-12-21")[1])
	dung("hôm qua bị chặn", dm.kiem_ngay_hen_lai("2026-12-20", "2026-12-21")[1])
	dung("trống bị chặn", dm.kiem_ngay_hen_lai("", "2026-12-21")[1])
	dung("ngày sai bị chặn", dm.kiem_ngay_hen_lai("2026-02-30", "2026-12-21")[1])


@ca("v930 tin 08:00 cho bộ phận đã xin: Bếp và Bán hàng mỗi nhóm một mã, Kho không, không lặp, không có giá")
def _tin_bo_phan():
	la("mã tin", [dm.nhom_ma_tin(x) for x in ("Bếp", "Bán hàng", "Kho", None)], ["bep_hang_cho_ve", "bh_hang_cho_ve", None, None])
	x = dict(dm.gom_don_mo([_dong()], "2026-12-21")["NL-1"][0])
	ra = dm.soan_tin_bo_phan([dict(x, bo_phan="Pastry", nhom="Bếp"), dict(x, bo_phan="Pastry", nhom="Bếp"),
		dict(x, bo_phan="Cửa hàng Q1", nhom="Bán hàng"), dict(x, bo_phan="Kho tổng", nhom="Kho")])
	la("hai mã, mỗi bộ phận một dòng", {k: len(v) for k, v in ra.items()}, {"bep_hang_cho_ve": 1, "bh_hang_cho_ve": 1})
	la("dòng tin", ra["bep_hang_cho_ve"][0], "Pastry xin Bột giả: NCC giả hẹn 10/12, trễ 11 ngày, còn chờ 5 Kg")
	la("dòng màn xin mua", dm.dong_bao_bep(x), "Đã đặt NCC giả, hẹn 10/12, trễ 11 ngày, còn chờ 5 Kg")


class _Db(object):
	"""Cơ sở dữ liệu giả: trả dòng đơn mở theo câu SQL, ghi lại tham số."""

	def __init__(self, dong, co_cot=True):
		self.dong, self.co_cot, self.goi = dong, co_cot, []

	def has_column(self, dt, cot):
		return self.co_cot

	def sql(self, q, ts=None, as_dict=False):
		self.goi.append((q, ts))
		if "tabPurchase Order Item" in q and "group by" in q:
			ds = ts.get("ds")
			return [d for d in self.dong if (ds is None or d["ma"] in ds) and d["don"] != ts.get("bo_qua")]
		return []


def _voi_db(db, ham):
	frappe = dm.frappe

	cu = (frappe.db, getattr(frappe.utils, "nowdate", None))
	frappe.db = db
	frappe.utils.nowdate = lambda: "2026-12-21"
	try:
		return ham()
	finally:
		frappe.db = cu[0]
		if cu[1] is None:
			del frappe.utils.nowdate
		else:
			frappe.utils.nowdate = cu[1]


class _Po(object):
	def __init__(self, name, ma):
		self.name, self.items = name, [{"item_code": m} for m in ma]

	def get(self, k):
		return getattr(self, k)


@ca("v930 anh Việt 21/12 tối: ghi sổ đơn mới KHÔNG bị chặn, chỉ nhắc (cam); đơn trong hẹn, đơn đang ghi sổ, món khác thì không nhắc")
def _hang_rao():
	frappe = dm.frappe
	bao = []
	cu = (getattr(frappe, "msgprint", None), getattr(frappe, "log_error", None))
	frappe.msgprint = lambda cau, title=None, indicator=None, **k: bao.append((title, indicator, cau))
	frappe.log_error = lambda *a, **k: bao.append(("loi", None, ""))
	try:
		db = _Db([_dong(don="PO-1"), _dong(ma="NL-2", don="PO-2", hen="2026-12-25")])
		la("đặt NL-1 khi PO-1 trễ: không ném lỗi", _voi_db(db, lambda: dm.chan_dat_trung(_Po("PO-NEW", ["NL-1", "NL-3"]))), None)
		la("chỉ một lời nhắc cam", [(t, ind) for t, ind, _c in bao], [("Còn đơn cũ quá hẹn chưa giao", "orange")])
		dung("lời nhắc nói đơn mới đã lập và đơn cũ nào", bao[0][2].startswith("Đơn mới đã lập.") and "đơn PO-1 của NCC giả" in bao[0][2])
		la("SQL lọc đúng món sắp đặt và bỏ đơn đang ghi sổ", (db.goi[-1][1]["ds"], db.goi[-1][1]["bo_qua"]), (["NL-1", "NL-3"], "PO-NEW"))
		dung("SQL bỏ đơn đã đóng, đã huỷ mềm", "not in ('Closed', 'Completed')" in db.goi[-1][0] and "vgb_huy" in db.goi[-1][0])
		dung("SQL đọc ô hẹn lại khi có cột", "po.vgb_hen_lai as hen_lai" in db.goi[-1][0])
		dung("SQL bỏ đơn đặt trước 01/12", "po.transaction_date >= %(moc_bao)s" in db.goi[-1][0] and db.goi[-1][1]["moc_bao"] == "2026-12-01")
		del bao[:]
		_voi_db(db, lambda: dm.chan_dat_trung(_Po("PO-NEW", ["NL-2"])))
		_voi_db(db, lambda: dm.chan_dat_trung(_Po("PO-1", ["NL-1"])))
		_voi_db(db, lambda: dm.chan_dat_trung(_Po("PO-NEW", [])))
		_voi_db(_Db([_dong(don="PO-1", hen_lai="2026-12-24")]), lambda: dm.chan_dat_trung(_Po("PO-NEW", ["NL-1"])))
		la("trong hẹn, chính nó, không món, đã hẹn lại: không nhắc", bao, [])

		class Hong(_Db):
			def sql(self, *a, **k):
				raise RuntimeError("cơ sở dữ liệu lỗi giả")

		la("đọc lỗi cũng không làm ngã việc ghi sổ đơn mua", _voi_db(Hong([]), lambda: dm.chan_dat_trung(_Po("PO-NEW", ["NL-1"]))), None)
		la("lỗi chỉ ghi Error Log", [t for t, _i, _c in bao], ["loi"])
		la("hàm kiểm trả câu, không ném", _voi_db(db, lambda: dm.kiem_dat_trung(["NL-2"])), "")
	finally:
		frappe.msgprint, frappe.log_error = cu


@ca("v930 một nguồn chữ quá hẹn: màn Đơn mua hàng, tin 08:00, Gom mua gọi don_mua_cho; hook gắn before_submit")
def _mot_nguon():
	mh = _doc("mua_hang.py")
	dung("mua_hang._xep_po dùng la_qua_hen", re.search(r"def _xep_po[\s\S]{0,1500}_cho\.la_qua_hen\(", mh))
	dung("mua_hang không còn tự so schedule_date < hom_nay", not re.search(r"schedule_date[^\n]{0,40}<\s*hom_nay", mh))
	tk = _doc("tin_kho.py")
	dung("tin_kho.nhac_don_mua_tre_hen dùng ds_qua_hen", re.search(r"def nhac_don_mua_tre_hen[\s\S]{0,1500}don_mua_cho\.ds_qua_hen\(", tk))
	gm = _doc("gom_mua.py")
	dung("Gom mua chốt không chặn món còn đơn cũ (anh Việt 21/12 tối)", "kiem_dat_trung" not in gm)
	from vagabond import hooks

	la("hook before_submit của Purchase Order", hooks.doc_events["Purchase Order"]["before_submit"][-1],
		"vagabond.don_mua_cho.chan_dat_trung")
	dung("lịch 08:00 tin bộ phận", "vagabond.don_mua_cho.nhac_bo_phan_tre_hen" in hooks.scheduler_events["cron"]["0 8 * * *"])
	dung("ô Hẹn giao lại được dựng", "don_mua_cho.TRUONG_MOI" in _doc("truong_tu_them.py"))
	o = dm.TRUONG_MOI["Purchase Order"][0]
	la("ô hẹn lại: ngày, sửa sau ghi sổ, không chép sang đơn mới, có insert_after",
		(o["fieldtype"], o["allow_on_submit"], o["no_copy"], bool(o.get("insert_after"))), ("Date", 1, 1, True))
	p = _doc("patches.txt").splitlines()
	dung("bản vá tick tin nằm sau dòng #v930", "vagabond.patches.v930_tin_hang_cho_ve" in p
		and p.index("vagabond.patches.v930_tin_hang_cho_ve") > p.index("vagabond.patches.dong_bo_cau_truc #v930"))


@ca("v930 hẹn lại: chặn người không phải Thu mua, đơn đã đóng, đã nhận đủ; ghi vết khi được")
def _hen_lai_he():
	from vagabond import nhan_hang, quyen_phan_he

	frappe = dm.frappe

	vet, ghi = [], []
	cu = (quyen_phan_he.chan_neu_khong_thu_mua, nhan_hang._ghi_vet, frappe.db, getattr(frappe.db, "set_value", None))

	class Db(_Db):
		def __init__(self, don):
			_Db.__init__(self, [])
			self.don = don

		def sql(self, q, ts=None, as_dict=False):
			if "for update" in q:
				return [self.don] if self.don else []
			return []

		def set_value(self, *a, **k):
			ghi.append(a)

		def commit(self):
			pass

	nhan_hang._ghi_vet = lambda dt, ten, cau: vet.append(cau)
	try:
		quyen_phan_he.chan_neu_khong_thu_mua = lambda *a: (_ for _ in ()).throw(frappe.PermissionError("không quyền"))
		nem("không phải Thu mua", lambda: _voi_db(Db({}), lambda: dm.hen_lai("PO-1", "2026-12-24")))
		quyen_phan_he.chan_neu_khong_thu_mua = lambda *a: None
		mo = {"name": "PO-1", "docstatus": 1, "status": "To Receive and Bill", "per_received": 0, "huy": 0}
		nem("ngày đã qua", lambda: _voi_db(Db(mo), lambda: dm.hen_lai("PO-1", "2026-12-01")))
		nem("đơn đã đóng", lambda: _voi_db(Db(dict(mo, status="Closed")), lambda: dm.hen_lai("PO-1", "2026-12-24")))
		nem("đơn huỷ mềm", lambda: _voi_db(Db(dict(mo, huy=1)), lambda: dm.hen_lai("PO-1", "2026-12-24")))
		nem("đã nhận đủ", lambda: _voi_db(Db(dict(mo, per_received=100)), lambda: dm.hen_lai("PO-1", "2026-12-24")))
		la("chưa ghi gì khi bị chặn", ghi, [])
		r = _voi_db(Db(mo), lambda: dm.hen_lai("PO-1", "2026-12-24", "NCC hứa giao"))
		la("ghi ô hẹn lại", (r, ghi), ({"ok": 1, "hen_lai": "2026-12-24"}, [("Purchase Order", "PO-1", "vgb_hen_lai", "2026-12-24")]))
		la("ghi vết", vet, ["Hẹn giao lại 24/12. Lý do: NCC hứa giao"])
	finally:
		quyen_phan_he.chan_neu_khong_thu_mua, nhan_hang._ghi_vet, frappe.db = cu[0], cu[1], cu[2]


@ca("v930 màn app: khối món đã đặt khi xin mua, Nhắc Thu mua, Gom mua nhắc khi chốt, hai nút trên đơn cũ")
def _hanh_vi():
	goi = os.path.normpath(os.path.join(os.path.dirname(__file__), "hanh_vi", "dat_trung_930.js"))
	r = subprocess.run(["node", goi], capture_output=True)
	la("node chạy được: " + r.stderr.decode("utf-8")[:300], r.returncode, 0)
	k = json.loads(r.stdout.decode("utf-8") or "{}")
	la("không lỗi", k.get("loi"), None)
	la("không nổ ngầm", k.get("no_nen"), [])
	dd = k.get("dd") or {}
	la("phiếu chuyển kho không hiện khối", dd.get("khong_mua"), "")
	la("món chưa đặt không hiện khối", dd.get("khong_co"), "")
	la("món trễ hẹn: nút Nhắc Thu mua, câu trễ", dd.get("tre"), {"nhac": True, "tre": True, "cau": True})
	la("món còn trong hẹn: chỉ nhắc xin thêm nếu thiếu", dd.get("dung_hen"), {"tre": False, "them": True})
	la("bốn đơn: kể 3, gom 1", dd.get("bon_don"), "3|true")
	la("chữ máy chủ được thoát mã", dd.get("chen_ma"), False)
	la("đọc món đã đặt một lần mỗi món, phiếu chuyển kho không đọc", (k.get("tai") or {}).get("goi"), [["NL-1", "NL-2", "NL-5"], ["NL-6"]])
	la("nhớ món có đơn chờ", (k.get("tai") or {}).get("co"), ["NL-1", "NL-2"])
	la("Nhắc Thu mua gọi máy chủ rồi tắt nút", k.get("nhac"), {"goi": ["NL-1"], "tat": True, "toast": "Đã nhắc Thu mua qua Zalo."})
	la("chip đỏ Đơn cũ quá hẹn", k.get("chip"), ["Đơn cũ quá hẹn/r"])
	la("chip lọc Đơn cũ quá hẹn", k.get("loc"), [True, False])
	ch = k.get("chot") or {}
	la("chốt món còn đơn cũ: hộp xác nhận nhắc tên món, vẫn gọi chốt", ch, {"nhac": True, "chot": True})
	la("gõ 0 thì không nhắc", k.get("chot_0"), {"toast": [], "nhac": False})
	la("thẻ món Gom mua có hai nút", k.get("gm_mon"), {"huy": True, "hen": True})
	dn = k.get("don") or {}
	la("chi tiết đơn trễ: câu trễ, hai nút", dn.get("tre"), {"cau": True, "huy": True, "hen": True})
	la("đơn còn trong hẹn vẫn có nút", dn.get("dung_hen"), True)
	la("đơn đóng, nháp, đã nhận đủ không có nút", [dn.get("dong"), dn.get("nhap"), dn.get("du")], ["", "", ""])
	la("đơn kho đang nhận: nói Kho đang nhận, không đỏ, không câu trễ", dn.get("dang_nhan"), {"kho": True, "tre": False, "do": False})
	la("bấm chỗ khác không phải nút của khối", k.get("bam_khac"), None)
	la("hẹn lại xong, bỏ chọn ngày thì thôi", [k.get("hen"), k.get("hen_bo")], [True, False])
	la("huỷ: lý do trống, không xác nhận thì thôi; đủ thì xong",
		[k.get("huy_trong"), k.get("huy_khong_xn"), k.get("huy")], [False, False, True])
	la("chỉ hai lần gọi máy chủ đúng đơn, đúng ngày, đúng lý do", k.get("goi_nut"),
		["don_mua_cho.hen_lai:PO-7:2026-12-24", "don_mua_cho.huy_phan_chua_giao:PO-7:NCC báo hết hàng:0",
			"don_mua_cho.huy_phan_chua_giao:PO-7:NCC báo hết hàng:1"])
	la("sheet hỏi mua lại: không, mua lại, quay lại, chạm ngoài", k.get("hoi_lai"), [0, 1, None, None])
	la("mua lại thì báo phần thiếu đã vào Gom", k.get("toast_lai"), "Đã huỷ. Phần thiếu đã vào Gom yêu cầu mua")
	# Codex #912: lưu nháp rồi mở lại thì đọc lại món đã đặt; bộ nhớ không nằm trên phiếu.
	la("bộ nhớ món đã đặt không nằm trên phiếu (không vào bản nháp)", (k.get("tai") or {}).get("tren_phieu"), [])
	la("mở lại bản nháp: hỏi lại máy chủ, đơn đã xử lý không còn cảnh báo", k.get("mo_lai"),
		{"goi_them": 1, "co": ["NL-2"], "khoi_nl1": ""})
	# Codex #912: nhiều đơn cũ trên thẻ món thì gọn: số đếm, 2 đơn đầu, nút Xem thêm.
	la("4 đơn cũ: hiện số đếm, 2 đơn, Xem thêm 2; bung thì đủ 4; 1 đơn không có nút", k.get("gon"),
		{"dau": True, "nut": 2, "them": True, "het": 4, "het_them": False, "mot": False})
	la("Gom mua bấm Xem thêm: nhớ món, vẽ lại đủ 4 đơn", k.get("gm_them"), {"truoc": 2, "sau": 4, "nho": {"NL-1": 1}})


@ca("v930 lịch 08:00: Bếp và Cửa hàng mỗi bên một tin, mỗi ngày một khoá; không có món trễ thì không gửi")
def _lich_bo_phan():
	from vagabond import bo_phan_chung, kenh_zalo

	gui = []
	cu = (dm.doc_dong_mo, dm._bo_phan_xin, kenh_zalo.bao, bo_phan_chung.nhom_tin_goi_y, bo_phan_chung.nhom_tin)
	dm._bo_phan_xin = lambda ds: {("PO-1", "NL-1"): ["Pastry", "Cửa hàng Q1"]}
	kenh_zalo.bao = lambda *a, **k: gui.append((k.get("ma_tin"), k.get("khoa"), len(a[3]))) or "tin"
	bo_phan_chung.nhom_tin_goi_y = lambda b: ("Bếp" if ("Pastry" in b or "Bếp" in b) else
		"Bán hàng" if "Cửa hàng" in b else "Kho")
	# Codex #912: quản trị đã chọn nhóm trên Department thì theo đó; chữ không phải mã bộ phận thì đoán.
	bo_phan_chung.nhom_tin = lambda b: {"Bếp nhầm": "Bán hàng"}.get(b)
	try:
		dm.doc_dong_mo = lambda *a: [_dong(don="PO-1"), _dong(ma="NL-2", don="PO-2", hen="2026-12-25")]
		_voi_db(_Db([]), dm.nhac_bo_phan_tre_hen)
		la("hai tin, đúng mã, khoá theo ngày", sorted(gui),
			[("bep_hang_cho_ve", "hang-cho-ve:bep:2026-12-21", 1), ("bh_hang_cho_ve", "hang-cho-ve:bh:2026-12-21", 1)])
		del gui[:]
		dm.doc_dong_mo = lambda *a: [_dong(don="PO-2", hen="2026-12-25")]
		_voi_db(_Db([]), dm.nhac_bo_phan_tre_hen)
		la("không món trễ thì không gửi", gui, [])
		la("nhóm theo ô Department trước, rồi mới đoán theo tên",
			[dm._nhom_cua(bo_phan_chung, b) for b in ("Bếp nhầm", "Pastry", "Văn phòng")], ["Bán hàng", "Bếp", "Kho"])
	finally:
		dm.doc_dong_mo, dm._bo_phan_xin, kenh_zalo.bao, bo_phan_chung.nhom_tin_goi_y, bo_phan_chung.nhom_tin = cu



@ca("v930 Codex #912: Huỷ phần chưa giao mở cho Thu mua (không đòi vai kho), khoá đơn trước, đi chung thân dong_con_lai")
def _huy_phan_chua_giao():
	from vagabond import nhan_hang, quyen_phan_he

	frappe = dm.frappe
	goi = []
	cu = (quyen_phan_he.chan_neu_khong_thu_mua, nhan_hang.dong_phan_con_lai, nhan_hang._kiem_quyen, dm._khoa_don)
	try:
		nhan_hang._kiem_quyen = lambda: (_ for _ in ()).throw(frappe.PermissionError("không vai kho"))
		nhan_hang.dong_phan_con_lai = lambda don, ly_do=None, mua_lai=None: goi.append(("dong", don, ly_do, mua_lai)) or {"ok": 1}
		tt = {"docstatus": 1, "status": "To Receive and Bill"}
		dm._khoa_don = lambda don: goi.append(("khoa", don)) or tt
		quyen_phan_he.chan_neu_khong_thu_mua = lambda *a: None
		la("Thu mua không vai kho vẫn huỷ được", dm.huy_phan_chua_giao("PO-1", "NCC hết hàng"), {"ok": 1})
		la("khoá đơn trước rồi mới đóng", goi, [("khoa", "PO-1"), ("dong", "PO-1", "NCC hết hàng", "Không mua lại")])
		# v1042: chọn mua lại thì lập phiếu xin SAU khoá, TRƯỚC lệnh đóng (lệnh đóng mới ghi hẳn).
		del goi[:]
		cu_xin, dm._xin_mua_lai = dm._xin_mua_lai, lambda don, ly: goi.append(("xin", don, ly)) or "YCMH-9"
		try:
			la("mua lại trả tên phiếu", dm.huy_phan_chua_giao("PO-1", " NCC hết hàng ", "1"), {"ok": 1, "phieu": "YCMH-9"})
			la("khoá, xin, rồi đóng kèm số phiếu trong lý do", goi, [("khoa", "PO-1"), ("xin", "PO-1", "NCC hết hàng"),
				("dong", "PO-1", "NCC hết hàng. Đã xin mua lại ở phiếu YCMH-9", "YCMH-9")])
			for nhan, doi, ly, lai in (("người sau thấy đơn đã đóng", {"status": "Closed"}, "x", 1), ("chọn không mua lại", {}, "x", "0"),
				("chưa ghi lý do", {}, " ", 1)):
				del goi[:]
				tt.update({"status": "To Receive"}, **doi)
				dm.huy_phan_chua_giao("PO-1", ly, lai)
				la("%s: không lập phiếu xin" % nhan, [g[0] for g in goi], ["khoa", "dong"])
		finally:
			dm._xin_mua_lai = cu_xin
		del goi[:]
		quyen_phan_he.chan_neu_khong_thu_mua = lambda *a: (_ for _ in ()).throw(frappe.PermissionError("không Thu mua"))
		nem("không phải Thu mua thì chặn", lambda: dm.huy_phan_chua_giao("PO-1", "x"))
		la("bị chặn thì không đụng đơn", goi, [])
	finally:
		quyen_phan_he.chan_neu_khong_thu_mua, nhan_hang.dong_phan_con_lai, nhan_hang._kiem_quyen, dm._khoa_don = cu
	nh = io.open(os.path.join(GOC, "nhan_hang.py"), encoding="utf-8").read()
	dung("dong_con_lai của màn nhận hàng vẫn kiểm quyền kho rồi gọi chung thân",
		re.search(r"def dong_con_lai\(don, ly_do=None\):[\s\S]{0,600}_kiem_quyen\(\)\s*\n\s*return dong_phan_con_lai\(don, ly_do\)", nh))


@ca("v1042: đơn đóng mà đã chọn mua lại hay không mua lại thì tính đủ; chưa có ô thì như cũ")
def _sql_da_lo():
	import frappe

	cu = frappe.db
	try:
		for co, muon in ((True, "if(po.status = 'Closed' and coalesce(po.vgb_phieu_mua_lai, '') = '', poi.received_qty, poi.qty)"),
				(False, "if(po.status = 'Closed', poi.received_qty, poi.qty)")):
			frappe.db = type("D", (), {"has_column": lambda s, dt, c, co=co: co})()
			la("có ô: %s" % co, dm.sql_sl_da_lo(), muon)
	finally:
		frappe.db = cu
	dung("Gom đọc đúng một nguồn này", "sql_sl_da_lo()" in _doc("gom_mua.py") and "'Closed', poi.received_qty" not in _doc("gom_mua.py"))


@ca("v1042: mua lại đúng phần chưa giao, giữ lượng thật khi đơn vị trên đơn không khai trên món")
def _dong_mua_lai():
	d = lambda **k: dict({"ma": "A", "qty": 10, "nhan": 0, "uom": "Thùng", "cf": 12, "kho": "K", "dvt": "Cái"}, **k)
	gon = lambda ds, hs: [(r["item_code"], r["qty"], r["uom"], r["conversion_factor"]) for r in dm.dong_mua_lai(ds, hs)]
	hs = {("A", "Thùng"): 12}
	la("nhận một phần thì chỉ xin phần thiếu", gon([d(nhan=4)], hs), [("A", 6.0, "Thùng", 12.0)])
	la("đã nhận đủ hay nhận dư thì bỏ", gon([d(nhan=10), d(nhan=11)], hs), [])
	la("món khai hệ số khác thì quy ra đơn vị kho", gon([d(nhan=4)], {("A", "Thùng"): 10}), [("A", 72.0, "Cái", 1.0)])
	la("món không khai đơn vị đó", gon([d(nhan=9.5)], {}), [("A", 6.0, "Cái", 1.0)])
	la("đơn vị kho giữ nguyên", gon([d(uom="Cái", cf=1, qty=3)], {}), [("A", 3.0, "Cái", 1.0)])


@ca("v930 anh Việt hỏi tiêu chí: đơn có phiếu nhập kho nháp gần đây là kho đang nhận, không chặn, không tính chưa giao")
def _dang_nhan():
	t = dm.gom_don_mo([_dong(don="PO-1", dang_nhan=1), _dong(don="PO-1", con_lai=1), _dong(don="PO-2"),
		_dong(don="PO-3", con_lai=2, dang_nhan=0)], "2026-12-21")
	x = {d["don"]: d for d in t["NL-1"]}
	la("cờ đi theo đơn, hai dòng cùng đơn giữ cờ", (x["PO-1"]["dang_nhan"], x["PO-1"]["con_lai"], x["PO-2"]["dang_nhan"]), (1, 6.0, 0))
	la("đơn kho đang nhận không chặn, đơn khác vẫn chặn", [d["don"] for d in dm.don_chan(t, ["NL-1"])], ["PO-2", "PO-3"])
	la("dòng màn xin mua nói kho đang nhận", dm.dong_bao_bep(x["PO-1"]), "Kho đang nhận hàng của NCC giả (phiếu nhập chưa ghi sổ), còn chờ 6 Kg")
	t2 = dm.gom_don_mo([_dong(don="PO-1", con_lai=1), _dong(don="PO-1", dang_nhan=1)], "2026-12-21")
	la("cờ ở dòng sau cũng được giữ", t2["NL-1"][0]["dang_nhan"], 1)
	mo = {"docstatus": 1, "status": "To Receive and Bill", "per_received": 0, "schedule_date": "2026-12-10", "vgb_huy": 0,
		"transaction_date": "2026-12-03"}
	la("Desk: đơn trễ", dm.tinh_trang_thuan(mo, "2026-12-21", False, True),
		{"cho_giao": 1, "hen": "2026-12-10", "hen_lai": "", "qua_hen": 1, "tre_ngay": 11, "dang_nhan": 0, "sua": 1})
	la("Desk: kho đang nhận", dm.tinh_trang_thuan(mo, "2026-12-21", True, False)["dang_nhan"], 1)
	r = dm.tinh_trang_thuan(dict(mo, transaction_date="2026-11-30", schedule_date="2026-11-30"), "2026-12-21", False, True)
	la("Desk: đơn đặt 30/11 không báo trễ hẹn, vẫn còn nút dọn", (r["cho_giao"], r["qua_hen"], r["tre_ngay"], r["sua"]), (1, 0, 0, 1))
	la("Codex #912: số ngày trễ để nhắc, đơn đặt 30/11 là 0, đặt 03/12 vẫn tính",
		[dm.tre_ngay_bao("2026-11-30", None, "2026-11-30", "2026-12-21"), dm.tre_ngay_bao("2026-12-10", None, "2026-12-03", "2026-12-21")],
		[0, 11])
	mh = _doc("mua_hang.py")
	dung("chi tiết đơn trên app (xem_po) lấy số ngày trễ qua tre_ngay_bao, không tự tính",
		re.search(r"def xem_po[\s\S]{0,6000}\"tre_ngay\": _cho\.tre_ngay_bao\(d\.schedule_date, d\.get\(_cho\.O_HEN_LAI\), d\.transaction_date", mh))
	la("mốc 01/12: 30/11 không báo, 01/12 báo, trống không báo",
		[dm.la_don_bao(x) for x in ("2026-11-30", "2026-12-01", None)], [False, True, False])
	la("Desk: hẹn lại kéo dài thì chưa trễ", dm.tinh_trang_thuan(dict(mo, vgb_hen_lai="2026-12-24"), "2026-12-21", False, True)
		["qua_hen"], 0)
	for ten, d in (("đóng", dict(mo, status="Closed")), ("hoàn thành", dict(mo, status="Completed")),
			("huỷ mềm", dict(mo, vgb_huy=1)), ("nhận đủ", dict(mo, per_received=100)), ("nháp", dict(mo, docstatus=0)),
			("rỗng", {})):
		r = dm.tinh_trang_thuan(d, "2026-12-21", True, True)
		la("Desk: đơn %s không chờ giao, không trễ, không đang nhận" % ten, (r["cho_giao"], r["qua_hen"], r["dang_nhan"]), (0, 0, 0))

	goi = []

	class Db(_Db):
		def sql(self, q, ts=None, as_dict=False):
			goi.append((q, ts))
			return [("PO-1", "NL-1", 1), ("PO-1", "NL-2", 1), ("PO-2", "NL-1", 1), ("PO-2", "NL-2", 0)]

	frappe = dm.frappe
	cu = getattr(frappe.utils, "add_days", None)
	frappe.utils.add_days = lambda d, n: "2026-12-14" if n == -dm.NGAY_PHIEU_NHAP_NHAP else "?"
	try:
		la("Codex #912: phiếu nháp có đủ món còn thiếu mới là kho đang nhận; PO-2 thiếu NL-2 không tính",
			_voi_db(Db([]), lambda: dm.don_dang_nhan(["PO-2", "PO-1", "", "PO-1"])), {"PO-1"})
		q, ts = goi[-1]
		la("chỉ phiếu nháp từ 7 ngày gần đây, đúng đơn", (ts["moc"], ts["ds"]), ("2026-12-14", ["PO-1", "PO-2"]))
		dung("theo từng món còn thiếu, phiếu nháp chưa huỷ mềm", "pr.docstatus = 0" in q and "ifnull(pr.vgb_huy, 0) = 0" in q
			and "pri.purchase_order = poi.parent" in q and "pri.item_code = poi.item_code" in q and "pr.creation >=" in q
			and "poi.qty - poi.received_qty >" in q)
		la("thuần: một món chưa có phiếu là cả đơn chưa nhận", dm.don_nhan_het([("A", "x", 1), ("A", "y", 0), ("B", "x", 1),
			("B", "x", 1), ("C", "z", 0), ("", "x", 1)]), {"B"})
		del goi[:]
		la("không đơn thì không hỏi", (_voi_db(Db([]), lambda: dm.don_dang_nhan([])), goi), (set(), []))
		db = _Db([_dong(don="PO-1")])
		_voi_db(db, lambda: dm.doc_dong_mo(["NL-1"]))
		q, ts = db.goi[-1]
		dung("đọc đơn mở có cờ kho đang nhận theo đúng đơn và món", "as dang_nhan" in q and "pri.purchase_order = po.name"
			in q and "pri.item_code = poi.item_code" in q and "pr.docstatus = 0" in q
			and "ifnull(pr.vgb_huy, 0) = 0" in q)
		la("mốc phiếu nháp", ts["moc_nhap"], "2026-12-14")
		db0 = _Db([_dong(don="PO-1")], co_cot=False)
		_voi_db(db0, lambda: dm.doc_dong_mo(["NL-1"]))
		dung("site chưa có ô huỷ mềm trên phiếu nhập: câu đọc không nhắc pr.vgb_huy (bench 21/12 ngã vì thiếu cột)",
			"pr.vgb_huy" not in db0.goi[-1][0] and "as dang_nhan" in db0.goi[-1][0])
		del goi[:]

		class Db0(Db):
			def has_column(self, dt, cot):
				return False

		_voi_db(Db0([]), lambda: dm.don_dang_nhan(["PO-1"]))
		dung("don_dang_nhan cũng bỏ điều kiện khi thiếu cột", "pr.vgb_huy" not in goi[-1][0])
	finally:
		if cu is None:
			del frappe.utils.add_days
		else:
			frappe.utils.add_days = cu
	mh, tk = _doc("mua_hang.py"), _doc("tin_kho.py")
	dung("màn Đơn mua hàng biết đơn kho đang nhận", "_cho.don_dang_nhan(" in mh)
	dung("tin 08:00 Kho ghi kho đang nhận", "kho đang nhận, phiếu nhập chưa ghi sổ" in tk)
	nb = _doc("don_mua_cho.py")
	dung("ds_qua_hen: đơn kho đang nhận không vào nhóm cần chọn", re.search(r"can_chon\"\] = 1 if \([\s\S]{0,200}not d\[\"dang_nhan\"\]", nb))


@ca("v930 Desk form Đơn mua hàng: dòng báo trễ hẹn, hai nút cho Thu mua, gọi đúng hàm máy chủ")
def _desk():
	goi = os.path.normpath(os.path.join(os.path.dirname(__file__), "hanh_vi", "desk_don_cho_930.js"))
	r = subprocess.run(["node", goi], capture_output=True)
	la("node chạy được: " + r.stderr.decode("utf-8")[:300], r.returncode, 0)
	k = json.loads(r.stdout.decode("utf-8") or "{}")
	la("không lỗi", k.get("loi"), None)
	la("đơn trễ: báo đỏ, hai nút cho Thu mua", k.get("tre"), {"mau": "red", "cau": True, "nut": ["Huỷ phần chưa giao", "Hẹn lại ngày giao"]})
	la("kho đang nhận: báo xanh, vẫn có nút", k.get("dang_nhan"), {"mau": "blue", "cau": True, "nut": 2})
	la("người không phải Thu mua: chỉ thấy báo, không nút", k.get("khong_sua"), {"mau": "red", "nut": []})
	la("đơn nháp không hỏi máy chủ", k.get("nhap"), [])
	la("đơn hết chờ giao: không báo, không nút", k.get("het"), {"bao": None, "nut": []})
	la("bấm hai nút gọi đúng hàm, đúng đơn", k.get("goi"),
		["vagabond.don_mua_cho.hen_lai:PO-7:2026-12-24", "vagabond.don_mua_cho.huy_phan_chua_giao:PO-7:NCC hết hàng:0", "vagabond.don_mua_cho.huy_phan_chua_giao:PO-7:NCC hết hàng:1"])
	la("làm xong thì tải lại đơn", k.get("nap"), 3)
	la("huỷ không xác nhận thì không gọi", k.get("huy_khong_xn"), [])



@ca("v930 Codex #912 vòng 2: Gom mua không chặn món có đơn cũ kho đang nhận; một nguồn với hàng rào máy chủ")
def _gom_mua_dang_nhan():
	from unittest.mock import patch

	from vagabond import duyet_ycmh as dy
	from vagabond import gom_mua as gm

	cu = dm.gom_don_mo([_dong(don="PO-1", dang_nhan=1), _dong(ma="NL-2", don="PO-2"),
		_dong(ma="NL-3", don="PO-3", hen="2026-12-25")], "2026-12-21")
	dong = [{"ten": "r%d" % i, "phieu": "YCMH-1", "ma": m, "ten_mon": m, "xin": 1, "dvt": "Kg", "ngay": "2026-12-20"}
		for i, m in enumerate(("NL-1", "NL-2", "NL-3"))]
	with patch.object(gm, "_kiem_quyen", lambda: None), patch.object(gm, "dong_cho_gom", lambda: dong), \
			patch.object(gm, "_ncc_cua", lambda m: ({x: "NCC" for x in m}, {"NCC": "NCC giả"})), \
			patch.object(gm, "_gia_anh", lambda m: ({}, {})), patch.object(gm, "_thue", lambda m: {}), \
			patch.object(dy, "boi_canh_hang", lambda ma, **k: {}), patch.object(dm, "don_mo_theo_mon", lambda ma, *a: cu):
		ra = gm.ds()
	theo = {m["ma"]: [x["don"] for x in m["don_qua_hen"]] for g in ra["nhom"] for m in g["mon"]}
	la("kho đang nhận không chặn, trễ thật chặn, trong hẹn không chặn", theo, {"NL-1": [], "NL-2": ["PO-2"], "NL-3": []})


@ca("v930 anh Việt 21/12 tối: tin 08:00 trễ hẹn không báo đơn đặt trước 01/12")
def _tin_bo_don_cu():
	frappe = dm.frappe
	loc = []
	cu = (getattr(frappe, "get_all", None), dm.don_dang_nhan)
	frappe.get_all = lambda dt, filters=None, **k: loc.append(filters) or [
		{"name": "PO-9", "supplier_name": "NCC giả", "schedule_date": "2026-12-05", "per_received": 0}]
	dm.don_dang_nhan = lambda ds: set()
	try:
		r = _voi_db(_Db([]), lambda: dm.ds_qua_hen("2026-12-21"))
	finally:
		frappe.get_all, dm.don_dang_nhan = cu
	la("lọc ngày đặt từ 01/12", loc[-1].get("transaction_date"), [">=", "2026-12-01"])
	la("đơn trong mốc vẫn báo", [(x["name"], x["tre_ngay"]) for x in r], [("PO-9", 16)])
