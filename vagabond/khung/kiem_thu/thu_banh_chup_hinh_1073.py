# -*- coding: utf-8 -*-
"""v1073 bánh làm để chụp hình trên Phiếu yêu cầu sản xuất (anh Việt chọn 26/12/2026).

Chốt điều dễ hỏng nhất: bill và tin bếp ghi KHÔNG BÁN mà không kêu gấp oan; phiếu bán thường không đổi
gì; phần đã soạn không soạn lần nữa; máy soạn hỏng thì bếp vẫn ghi sổ được. Mã, tên là GIẢ.
"""

import json
import os
import subprocess
import types
import unittest.mock as um

from vagabond.khung.kiem_thu.nen import ca, dung, gia_lap, la

fr = gia_lap()
if not hasattr(fr.utils, "get_url"):
	fr.utils.get_url = lambda *a, **k: "https://vagabond.test" + (a[0] if a else "")

from vagabond import banh_chup_hinh as c  # noqa: E402
from vagabond import in_bep, tin_kho  # noqa: E402
from vagabond import in_bep_thuan as t  # noqa: E402
from vagabond import xuat_noi_bo  # noqa: E402

GOC = os.path.dirname(os.path.abspath(__file__))
P = {"ten": "GIA-1", "bep_nhan": "Bếp Pastry", "can": "2026-12-28", "kho": "Pastry - Thành phẩm", "nguoi": "Marketing, Người Thử"}
MON = [{"ten": "Bánh Thử, size 16cm", "sl": 1, "dvt": "Cái"}]


@ca("v1073 bill bếp: dải KHÔNG BÁN, để tại bếp; phiếu bán không đổi; phiếu huỷ không ghi KHÔNG BÁN")
def _bill():
	thuong = t.soan_bill(P, MON, "2026-12-26", "Bếp Pastry")
	chup = t.soan_bill(dict(P, chup_hinh=True), MON, "2026-12-26", "Bếp Pastry")
	la("dải đầu bill", chup[:2], [("dai", "KHÔNG BÁN"), ("giua", "BÁNH CHỤP HÌNH, GIAO MARKETING")])
	dung("để tại kho bếp", ("thuong", "Để tại: Pastry - Thành phẩm") in chup)
	dung("bill bán không có chữ KHÔNG BÁN, vẫn ghi nơi giao", ("dai", t.KHONG_BAN) not in thuong and ("thuong", "Giao: Pastry - Thành phẩm") in thuong)
	la("cần hôm nay thì cả GẤP lẫn KHÔNG BÁN", [k[1] for k in t.soan_bill(dict(P, chup_hinh=True), MON, "2026-12-28", "Bếp Pastry") if k[0] == "dai"], ["GẤP", "KHÔNG BÁN"])
	la("bill huỷ chỉ có HUỶ", [k[1] for k in t.soan_bill(dict(P, chup_hinh=True), MON, "2026-12-26", "Bếp Pastry", t.HUY) if k[0] == "dai"], ["HUỶ"])


@ca("v1073 bill KHÔNG BÁN chưa gấp thì kêu như phiếu thường; vừa GẤP vừa KHÔNG BÁN thì kêu gấp")
def _keu():
	for chup, hom_nay, mong in ((True, "2026-12-26", 2), (True, "2026-12-28", 5), (False, "2026-12-28", 5), (False, "2026-12-26", 2)):
		khoi = t.soan_bill(dict(P, chup_hinh=chup), MON, hom_nay, "Bếp Pastry")
		keu = []
		with um.patch.object(in_bep, "khoi_bill", lambda b, n: khoi), um.patch.object(in_bep, "ve_anh", lambda k: (b"", 576, 0)), \
				um.patch.object(t, "lenh_in", lambda d, r, h, k: keu.append(k)):
			in_bep.ve_lenh(None)
		la("chụp %s, ngày %s" % (chup, hom_nay), keu, [mong])


@ca("v1073 tin Yêu cầu sản xuất: phiếu chụp hình ghi KHÔNG BÁN, phiếu bán giữ nguyên câu")
def _tin():
	d = {"name": "GIA-1", "material_request_type": "Manufacture", "custom_bep_nhan": "Bếp Pastry", "schedule_date": "2026-12-28", "set_warehouse": "Pastry - Thành phẩm - TV"}
	td, dong = tin_kho.soan_ycsx(dict(d, vgb_muc_dich=c.CHUP_HINH), [], "2026-12-26")
	la("tiêu đề", td, "Yêu cầu sản xuất mới cho Bếp Pastry (chụp hình, KHÔNG BÁN)")
	dung("chờ Marketing nhận", "chờ Marketing nhận" in dong[0])
	td, dong = tin_kho.soan_ycsx(d, [], "2026-12-26")
	la("phiếu bán", (td, "Marketing" in dong[0], ", giao " in dong[0]), ("Yêu cầu sản xuất mới cho Bếp Pastry", False, True))


@ca("v1073 phần còn phải xuất: trừ phiếu đã soạn, phiếu đã bỏ thì tính lại; hai dòng cùng mã chia nhau tồn")
def _phep():
	dong = [{"name": "d1", "ma": "A", "sl": 2}, {"name": "d2", "ma": "A", "sl": 1}, {"name": "d3", "ma": "B", "sl": 1}]
	so = c.doc_so('{"PX1": {"d1": 2}, "PX2": {"d2": 1}}')
	la("còn", [(d["name"], d["con"]) for d in c.con_phai_xuat(dong, so)], [("d3", 1.0)])
	la("bỏ PX2", [(d["name"], d["con"]) for d in c.con_phai_xuat(dong, so, {"PX2"})], [("d2", 1.0), ("d3", 1.0)])
	con = c.con_phai_xuat(dong, {})
	lay, het = c.chia_ton(con, {"A": 2.5, "B": 1})
	la("chia tồn", ([(d["name"], d["lay"]) for d in lay], het), ([("d1", 2.0), ("d2", 0.5), ("d3", 1.0)], False))
	la("đủ hết", c.chia_ton(con, {"A": 3, "B": 1})[1], True)
	la("tồn âm hay không có", c.chia_ton(con, {"A": -2}), ([], False))
	la("sổ hỏng", [c.doc_so(x) for x in (None, "", "{", "[1]", '{"a": 1}')], [{}] * 5)
	la("tới lượt", [c.den_luot(*x) for x in (("2026-12-28", "2026-12-26", False), ("2026-12-28", "2026-12-26", True), ("2026-12-26", "2026-12-26", False), (None, "2026-12-26", False))],
		[False, True, True, False])


class _MR(dict):
	__getattr__ = dict.get

	def __setattr__(self, k, v):
		self[k] = v


@ca("v1073 CỔNG CHẶN lập yêu cầu: mã mục đích lạ bị chặn ở mọi cửa; phiếu bán, phiếu mua không bị đổi kho")
def _chuan():
	class Loi(Exception):
		pass

	def nem(m, *a, **k):
		raise Loi(m)

	def phieu(**k):
		return _MR(dict(material_request_type="Manufacture", custom_bep_nhan="Bếp Pastry", set_warehouse="Quầy", items=[_MR(warehouse="Quầy")]), **k)

	with um.patch.object(c, "kho_thanh_pham", lambda b, ct: "TP Pastry" if b == "Bếp Pastry" else ""), um.patch.object(c.frappe, "throw", nem):
		d = phieu(vgb_muc_dich="marketing")
		c.chuan(d)
		la("chụp hình về kho bếp", (d.set_warehouse, d["items"][0].warehouse), ("TP Pastry", "TP Pastry"))
		d = phieu()
		c.chuan(d)
		la("phiếu bán giữ kho", (d.vgb_muc_dich, d.set_warehouse, d["items"][0].warehouse), ("", "Quầy", "Quầy"))
		d = phieu(vgb_muc_dich="marketing")
		d["material_request_type"] = "Purchase"
		c.chuan(d)
		la("phiếu mua không mang mục đích", (d.vgb_muc_dich, d.set_warehouse), ("", "Quầy"))
		for sai in (phieu(vgb_muc_dich="bia"), dict(phieu(vgb_muc_dich="marketing"), custom_bep_nhan="Bếp Lab", set_warehouse="")):
			try:
				c.chuan(_MR(sai))
				dung("phải bị chặn", False)
			except Loi:
				pass


@ca("v1073 máy soạn hỏng thì bếp vẫn ghi sổ, hộp báo lỗi được dẹp; lỗi chết giao dịch thì để đi lên")
def _hong():
	doc = _MR(purpose="Manufacture", items=[_MR(item_code="A", t_warehouse="K", is_finished_item=1)])
	log, goi = [], []
	noi = types.SimpleNamespace(message_log=["cũ"])

	def hong(*a):
		noi.message_log.append("lỗi máy soạn")
		raise ValueError("hỏng")

	with um.patch.object(c.frappe, "local", noi), um.patch.object(c.frappe, "log_error", lambda *a, **k: log.append(a)), \
			um.patch.object(c.frappe, "get_traceback", lambda: "", create=True), \
			um.patch.object(c.frappe, "db", types.SimpleNamespace(savepoint=lambda d: goi.append("diem"), rollback=lambda save_point=None: goi.append("lui"))):
		with um.patch.object(c, "_sau_san_xuat", hong):
			c.khi_san_xuat(doc)
		la("lùi đúng điểm lưu, ghi lỗi, hộp lỗi sạch", (goi, len(log), noi.message_log), (["diem", "lui"], 1, ["cũ"]))
		with um.patch.object(c, "_sau_san_xuat", lambda *a: (_ for _ in ()).throw(Exception(1213, "Deadlock"))):
			try:
				c.khi_san_xuat(doc)
				dung("deadlock phải đi lên", False)
			except Exception as e:
				la("đúng lỗi", e.args[0], 1213)
		goi.clear()
		c.khi_san_xuat(_MR(purpose="Material Transfer", items=doc["items"]))
		la("phiếu loại khác không đụng", goi, [])


@ca("v1073 hai lượt soạn cùng lúc: phiếu lượt trước vừa lưu không bị tưởng là đã xoá; phiếu xoá thật thì bỏ qua")
def _cung_luc():
	moi = types.SimpleNamespace(name="PX1", docstatus=0, vgb_huy=0)
	khoa = []

	def doc(dt, ten, o, as_dict=False, for_update=False):
		khoa.append(for_update)
		return moi if ten == "PX1" and for_update else None

	so = {"PX1": {"d1": 1}, "PX2": {"d2": 1}}
	with um.patch.object(c.frappe, "get_all", lambda *a, **k: []), um.patch.object(c.frappe, "db", types.SimpleNamespace(get_value=doc)):
		la("chỉ phiếu xoá thật mới tính là bỏ", (c._bo(so, c._phieu_cua(so, True)), khoa), ({"PX2"}, [True, True]))
		khoa.clear()
		c._phieu_cua(so)
		la("màn chỉ xem thì không khoá", khoa, [])


@ca("v1073 mọi lượt soạn: chốt giao dịch, khoá kho, rồi mới đọc và soạn, xong chốt; một yêu cầu hỏng không kéo yêu cầu sau")
def _thu_tu():
	b = []

	def soan(ten, can_du=True):
		b.append(("soan", ten, can_du))
		if ten == "HONG":
			raise ValueError("hỏng")
		return "PX" if ten == "A" else ""

	db = types.SimpleNamespace(commit=lambda: b.append("chot"), rollback=lambda: b.append("lui"),
		get_value=lambda dt, ten, o: b.append("doc") or "K-" + ten,
		sql=lambda q, v: b.append(("khoa", v[0], "tabWarehouse" in q and "for update" in q)))
	with um.patch.object(c.frappe, "db", db), um.patch.object(c, "_soan", soan), um.patch.object(c.frappe, "log_error", lambda *a, **k: None), \
			um.patch.object(c.frappe, "get_traceback", lambda: "", create=True), um.patch.object(c, "_bao_xong", lambda t, p: b.append(("bao", t, p))):
		c.viec_soan(["HONG", "A", "B"])
		la("thứ tự", b, ["doc", "chot", ("khoa", "K-HONG", True), ("soan", "HONG", True), "lui",
			"doc", "chot", ("khoa", "K-A", True), ("soan", "A", True), "chot", ("bao", "A", "PX"), "chot",
			"doc", "chot", ("khoa", "K-B", True), ("soan", "B", True), "chot"])
		b.clear()
		c.viec_soan(["B"], 1)
		la("bếp báo xong thì vẫn báo người xin dù chưa soạn được", b[-2:], [("bao", "B", ""), "chot"])
		b.clear()
		with um.patch.object(c.xuat_kho, "_duoc_xuat", lambda: None), um.patch.object(c, "_mo", lambda p: None):
			la("bấm tay cũng qua cửa đó", (c.soan("A"), b), ({"name": "PX"}, ["doc", "chot", ("khoa", "K-A", True), ("soan", "A", False), "chot"]))


@ca("v1073 một mục đích, một nguồn: mã chụp hình là mã của Xuất dùng nội bộ, chi phí về Marketing 641")
def _mot_nguon():
	m = xuat_noi_bo.muc_dich_theo_ma(c.CHUP_HINH)
	la("bộ phận và tài khoản đầu", (m["bo_phan"], m["tk"][:2]), ("Marketing", ("6417", "641")))


@ca("v1073 màn Phiếu yêu cầu sản xuất chạy thật: chọn Chụp hình, gửi, mở từ tin Zalo, soạn phiếu xuất dùng, Bảng bếp")
def _man():
	r = subprocess.run(["node", os.path.join(GOC, "hanh_vi", "chup_hinh_1073.js")], capture_output=True, text=True, timeout=120)
	la("chup_hinh_1073.js chạy xanh", (r.returncode, (r.stderr or "")[-900:]), (0, ""))
	json.loads(r.stdout or "{}")
