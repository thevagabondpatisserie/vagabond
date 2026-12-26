"""v1073 ca TÍCH HỢP: bánh làm để chụp hình, từ Yêu cầu sản xuất tới sổ cái, trên ERPNext thật.

Hỏi điều bản giả không trả lời được: ghi sổ phiếu Sản xuất THẬT thì phiếu xuất dùng nháp có ra đúng một
tờ không, ERPNext có nhận dòng nối yêu cầu không, quản lý kho ghi sổ thì Nợ 641 / Có kho đúng số tiền
không, phiếu bán và phiếu chưa tới ngày có bị đụng nhầm không, máy soạn hỏng thì bếp có ghi sổ được không.

Kho, mã hàng, lệnh là bản ghi tạm của ca. Hàm soạn chỉ tìm yêu cầu theo đúng kho của ca nên không chạm
yêu cầu thật. Tin Zalo bắt lại bằng patch, không gửi.
"""

import contextlib
from unittest.mock import patch

import frappe
from frappe.utils import add_days, flt, nowdate

from vagabond import banh_chup_hinh as c
from vagabond import bo_phan, in_bep, in_bep_thuan, xuat_kho, xuat_noi_bo
from vagabond.khung.kiem_that import nen
from vagabond.khung.kiem_that.nen import ca, cong_ty, dung, la
from vagabond.khung.kiem_that.thu_hach_toan_kho_542 import _gl, _so, _tk, _tt_bep
from vagabond.khung.kiem_that.thu_ma_cap_so import _bom_thu, _mon_thu
from vagabond.khung.kiem_that.thu_tra_thieu_639 import _kho, _luu, _nhap, _ton


class _Canh:
	"""Một kho thành phẩm riêng, một bánh có công thức một nguyên liệu, đủ nguyên liệu để làm."""

	def __init__(self):
		frappe.db.set_single_value("Stock Settings", "allow_negative_stock", 0)
		frappe.clear_document_cache("Stock Settings")
		self.ct = cong_ty()
		self.kho, self.quay = _kho(self.ct, "CHUP"), _kho(self.ct, "QUAY")
		_tk(self.ct, "641", "Chi phí bán hàng", "Expense")
		_tt_bep(self.ct, "Marketing")
		dau = frappe.generate_hash(length=8)
		self.nvl, self.banh = _mon_thu("KT1073-NVL-" + dau), _mon_thu("KT1073-BANH-" + dau)
		_nhap(self.ct, self.nvl, self.kho, 50)
		self.bom = _bom_thu(self.banh, self.nvl, self.ct)
		self.tin, self.viec = [], []

	def yeu_cau(self, sl=1, ngay=None, chup=True):
		ngay = ngay or nowdate()
		mr = _luu(frappe.get_doc(dict(doctype=c.MR, material_request_type="Manufacture", company=self.ct,
			transaction_date=min(str(ngay), nowdate()), schedule_date=ngay, set_warehouse=self.quay, custom_bep_nhan="Bếp Pastry",
			vgb_muc_dich=c.CHUP_HINH if chup else "",
			items=[dict(item_code=self.banh, qty=sl, warehouse=self.quay, schedule_date=ngay)])))
		mr.submit()
		return mr

	def lam(self, sl, mr=None):
		from erpnext.manufacturing.doctype.work_order.work_order import make_stock_entry

		noi = dict(material_request=mr.name, material_request_item=mr.items[0].name) if mr else {}
		wo = _luu(frappe.get_doc(dict(doctype="Work Order", company=self.ct, production_item=self.banh, bom_no=self.bom.name, qty=sl,
			skip_transfer=1, source_warehouse=self.kho, wip_warehouse=self.kho, fg_warehouse=self.kho, **noi)))
		wo.submit()
		se = _luu(frappe.get_doc(make_stock_entry(wo.name, "Manufacture", qty=sl)))
		se.submit()
		la("phiếu sản xuất ghi sổ được", se.docstatus, 1)
		self.chay_viec()
		return se

	def chay_viec(self):
		"""Việc nền bếp vừa xếp. Khung chặn hàng đợi nên ca tự chạy, đúng thứ tự."""
		viec, self.viec = self.viec, []
		for ds, bao_ca in viec:
			c.viec_soan(ds, bao_ca)

	def phieu(self, mr):
		ten = list(c.doc_so(frappe.db.get_value(c.MR, mr.name, "vgb_phieu_chup")))
		for t in ten:
			nen._DA_TAO.append(("Stock Entry", t))
		return ten


@contextlib.contextmanager
def _canh():
	o = _Canh()
	with patch.object(c, "_xep", lambda ds, bao_ca=0: o.viec.append((ds, bao_ca))), \
			patch.object(c, "kho_thanh_pham", lambda bep, ct: o.kho if bep == "Bếp Pastry" else ""), \
			patch.object(c.kenh_zalo, "bao", lambda *a, **k: o.tin.append((k["ma_tin"], k["nguoi_giu"], k["khoa"], k["vao_nhom"], a[3][-1]))), \
			patch.object(xuat_kho, "_duoc_xuat", lambda: True), patch.object(xuat_kho, "duoc_duyet", lambda: True):
		yield o


@ca("v1073 thật: bếp hoàn tất lệnh thì ra đúng một phiếu xuất dùng nháp và một tin; quản lý kho ghi sổ Nợ 641 / Có kho đúng tiền")
def _tron_luong():
	with _canh() as o:
		mr = o.yeu_cau(2, add_days(nowdate(), 1))
		la("bánh để lại kho bếp", (mr.set_warehouse, mr.items[0].warehouse, mr.vgb_muc_dich), (o.kho, o.kho, c.CHUP_HINH))
		for p, co in ((mr, True), (o.yeu_cau(1, add_days(nowdate(), 1), chup=False), False)):
			khoi = in_bep.khoi_bill(frappe._dict(phieu=p.name, bep="Bếp Pastry", loai=in_bep_thuan.MOI))
			la("bill bếp ghi KHÔNG BÁN đúng phiếu", ("dai", in_bep_thuan.KHONG_BAN) in khoi, co)
		frappe.db.set_value(c.MR, mr.name, "owner", "Guest", update_modified=False)
		la("chưa làm thì chưa có phiếu", (o.phieu(mr), c.tinh_trang(mr.name)["soan_duoc"]), ([], 0))
		o.lam(2, mr)
		ten = o.phieu(mr)
		la("đúng một phiếu", len(ten), 1)
		se = frappe.get_doc("Stock Entry", ten[0])
		la("nháp xuất dùng Marketing, đứng tên người xin", (se.docstatus, se.purpose, se.vgb_muc_dich_xuat, se.from_warehouse, se.owner),
			(0, "Material Issue", c.CHUP_HINH, o.kho, "Guest"))
		d = se.items[0]
		la("đúng món, đúng số, nối đúng yêu cầu", (len(se.items), d.item_code, flt(d.qty), d.material_request, d.material_request_item),
			(1, o.banh, 2.0, mr.name, mr.items[0].name))
		la("chi phí của Marketing", d.cost_center, bo_phan.ten_that("Marketing", frappe.get_cached_value("Company", o.ct, "abbr")))
		dung("tài khoản 641", str(frappe.db.get_value("Account", d.expense_account, "account_number")).startswith("641"))
		la("một tin riêng cho người xin, không vào nhóm", [x[:4] for x in o.tin], [("mkt_banh_chup_xong", [["Guest"]], "chup-xong:" + mr.name, 0)])
		dung("tin nêu phiếu đã soạn", ten[0] in o.tin[0][4])
		la("nháp chưa trừ kho", _ton(o.banh, o.kho), 2.0)
		o.lam(3)
		la("làm thêm bánh khác không ra phiếu, không báo lần nữa", (o.phieu(mr), len(o.tin)), (ten, 1))
		xuat_noi_bo.ghi_so(se.name)
		se.reload()
		la("ghi sổ xong trừ đúng 2", (se.docstatus, _ton(o.banh, o.kho)), (1, 3.0))
		so_kho = frappe.get_all("Stock Ledger Entry", filters={"voucher_no": se.name, "is_cancelled": 0}, fields=["actual_qty", "stock_value_difference"])
		tien = round(-sum(x.stock_value_difference for x in so_kho), 2)
		dung("giá trị bánh dương", tien > 0)
		gl = _gl("Stock Entry", se.name)
		la("Nợ 641 đúng giá trị xuất", _so(gl, d.expense_account), tien)
		la("Có tài khoản kho đúng giá trị xuất", _so(gl, frappe.db.get_value("Warehouse", o.kho, "account")), -tien)
		la("sổ cân", round(sum(x.debit - x.credit for x in gl), 2), 0)
		la("màn yêu cầu hiện đã ghi sổ, hết việc", c.tinh_trang(mr.name), {"phieu": [{"name": se.name, "tt": "Đã ghi sổ"}], "con": 0, "soan_duoc": 0})
		try:
			c.soan(mr.name)
			dung("đã đủ thì không soạn nữa", False)
		except frappe.ValidationError:
			pass


@ca("v1073 thật: phiếu bán, phiếu chưa tới ngày không bị soạn nhầm; hai yêu cầu không giành một cái bánh; bỏ nháp thì soạn lại được")
def _khong_nham():
	with _canh() as o:
		ban, mai = o.yeu_cau(1, chup=False), o.yeu_cau(1, add_days(nowdate(), 1))
		la("phiếu bán giữ kho nhận của mình", (ban.set_warehouse, ban.vgb_muc_dich or ""), (o.quay, ""))
		o.lam(1)
		la("không phiếu nào được soạn", (o.phieu(ban), o.phieu(mai), o.tin), ([], [], []))
		la("nhưng bấm tay thì soạn được", c.tinh_trang(mai.name)["soan_duoc"], 1)
		a, b = o.yeu_cau(2), o.yeu_cau(1)
		o.lam(1)
		la("hai bánh trong kho đủ cho yêu cầu đầu, hết phần yêu cầu sau", (len(o.phieu(a)), len(o.phieu(b)), c.tinh_trang(b.name)["soan_duoc"]), (1, 0, 0))
		xuat_noi_bo.bo_phieu(o.phieu(a)[0], "thử bỏ")
		la("bỏ rồi thì hiện Đã bỏ và soạn lại được", (c.tinh_trang(a.name)["phieu"][0]["tt"], c.tinh_trang(a.name)["soan_duoc"]), ("Đã bỏ", 1))
		moi = c.soan(a.name)["name"]
		la("tờ mới là tờ khác, đủ số", (len(o.phieu(a)), flt(frappe.get_doc("Stock Entry", moi).items[0].qty)), (2, 2.0))
		a.reload()
		a.cancel()
		la("huỷ yêu cầu thì nháp bỏ theo", frappe.db.get_value("Stock Entry", moi, ["docstatus", "vgb_huy"]), (0, 1))
		c._soan(b.name)
		la("bánh nhả ra thì yêu cầu sau soạn được", len(o.phieu(b)), 1)


@ca("v1073 thật: bếp báo xong trước khi bánh vào kho thì vẫn báo người xin, phiếu ra sau; soạn tay lấy phần đang có")
def _bao_truoc():
	with _canh() as o:
		mr = o.yeu_cau(2)
		mr.trang_thai_bep = "Đã xong"
		with patch.object(type(mr), "has_value_changed", lambda self, f: f == "trang_thai_bep"):
			c.khi_sua(mr)
		o.chay_viec()
		la("báo một tin, chưa có phiếu", (len(o.tin), o.phieu(mr)), (1, []))
		dung("tin nói phiếu sẽ soạn sau", "khi bếp hoàn tất lệnh" in o.tin[0][4])
		o.lam(1)
		la("mới có một bánh, máy chờ đủ", o.phieu(mr), [])
		mot = c.soan(mr.name)["name"]
		la("bấm tay lấy một", flt(frappe.get_doc("Stock Entry", mot).items[0].qty), 1.0)
		o.lam(1)
		ds = o.phieu(mr)
		la("bánh thứ hai ra tờ thứ hai", (len(ds), sum(flt(frappe.get_doc("Stock Entry", t).items[0].qty) for t in ds)), (2, 2.0))


@ca("v1073 thật: hoàn tất lệnh chỉ XẾP việc, sau khi giao dịch của bếp chốt; không tự soạn trong lúc bếp ghi sổ")
def _xep_viec():
	with _canh() as o:
		mr = o.yeu_cau(1)
		o.chay_viec = lambda: None
		o.lam(1, mr)
		la("đúng một việc, chưa có phiếu, chưa có tin", (o.viec, o.phieu(mr), o.tin), ([([mr.name], 0)], [], []))
	goi = []
	with patch.object(frappe, "enqueue", lambda ham, **k: goi.append((ham, k["enqueue_after_commit"], k["ds"]))):
		c._xep([mr.name])
	la("chạy sau khi chốt", goi, [("vagabond.banh_chup_hinh.viec_soan", True, [mr.name])])


@ca("v1073 thật CỔNG CHẶN: máy soạn hỏng thì bếp vẫn ghi sổ được, không để lại phiếu dở; mã mục đích lạ không lưu được")
def _hong():
	with _canh() as o:
		mr = o.yeu_cau(1)
		truoc = frappe.db.count("Stock Entry", {"from_warehouse": o.kho, "purpose": "Material Issue"})
		with patch.object(bo_phan, "ten_that", lambda *a: "Không Có Thật 1073"):
			o.lam(1, mr)
		la("không phiếu, không tin", (o.phieu(mr), o.tin, frappe.db.count("Stock Entry", {"from_warehouse": o.kho, "purpose": "Material Issue"})),
			([], [], truoc))
		la("bánh vẫn vào kho", _ton(o.banh, o.kho), 1.0)
		try:
			frappe.get_doc(dict(doctype=c.MR, material_request_type="Manufacture", company=o.ct, transaction_date=nowdate(), schedule_date=nowdate(),
				vgb_muc_dich="bia", items=[dict(item_code=o.banh, qty=1, warehouse=o.quay, schedule_date=nowdate())])).insert(ignore_permissions=True)
			dung("mã lạ phải bị chặn", False)
		except frappe.ValidationError as e:
			dung("câu chặn dễ hiểu", "Mục đích làm bánh" in str(e))


# Ca đổi Stock Settings nên chạy trên Cài đặt riêng (#793); khung tự so dòng thật ngay sau từng ca.
nen.cai_dat_rieng_cho_tep(__name__, "Vagabond Settings", "Stock Settings")
