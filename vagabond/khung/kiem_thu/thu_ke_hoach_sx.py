# -*- coding: utf-8 -*-
"""Kế hoạch sản xuất trong ngày (anh Việt giao 28/08/2026).

Điều kiện anh Việt đặt là "sử dụng tính năng lập kế hoạch sản xuất trên bản
desk để làm cho app, luôn đồng bộ giữa 2 bản, không đẻ thêm doctype". Nên ca
kiểm ở đây canh đúng ba chỗ dễ trượt khỏi điều kiện đó:

1. Không có doctype mới nào, và mọi phép nổ BOM đều gọi sang Production Plan
   của ERPNext chứ không tự tính. Tự tính một con số là hai bản bắt đầu lệch,
   mà lúc lệch thì không ai biết bên nào đúng.
2. Danh sách YCSX lọc theo `schedule_date` (ngày hẹn giao) chứ không theo
   `transaction_date` (ngày lập). Hàm sẵn có của ERPNext lọc theo ngày lập,
   dùng nguyên nó là phiếu rơi vào kế hoạch sai ngày.
3. Nhịp nửa đêm chạy lại không sinh phiếu thứ hai, và phiếu để dạng NHÁP.
"""

import io
import re
import os

from vagabond import ke_hoach_sx as kh
from vagabond.khung.kiem_thu.nen import ca, dung, la


# Ba lan dirname tu tep nay ra dung thu muc goi `vagabond/`, KHONG phai goc
# repo. Noi them mot doan "vagabond" nua la thanh vagabond/vagabond/ va moi ca
# kiem doc tep deu no.
GOI = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def _py(ten):
	return io.open(os.path.join(GOI, ten), encoding="utf-8").read()


def _js(ten):
	return io.open(os.path.join(GOI, "public", "js", "bep", ten),
		encoding="utf-8").read()


# ------------------------------------------------------ phép còn phải làm


@ca("còn phải làm bằng cần trừ tồn")
def _():
	la("thiếu 4", kh.con_phai_lam(10, 6), 4.0)
	la("vừa đủ", kh.con_phai_lam(10, 10), 0.0)


@ca("dư hàng KHÔNG ra số âm")
def _():
	# Am mot me la con so vo nghia, ma no se chay thang vao o so luong cua
	# lenh san xuat.
	la("dư", kh.con_phai_lam(10, 25), 0.0)
	la("không tồn nào", kh.con_phai_lam(0, 5), 0.0)


@ca("số rỗng hay None coi như 0, không nổ")
def _():
	la("cần None", kh.con_phai_lam(None, 5), 0.0)
	la("tồn None", kh.con_phai_lam(7, None), 7.0)
	la("chuỗi rác", kh.con_phai_lam("bậy", 3), 0.0)


# ------------------------------------------------------------ chip trạng thái


@ca("chưa có công thức thắng mọi chip khác")
def _():
	# Dong do may khong tinh duoc gi ca, gan chip "du ton" len no la noi doi.
	la("dù đủ tồn", kh.muc_cua(5, 100, 0, co_bom=False), kh.MUC_CHUA_BOM)
	la("dù thiếu", kh.muc_cua(5, 0, 0, co_bom=False), kh.MUC_CHUA_BOM)


@ca("đã có lệnh đủ số thì không giục làm nữa")
def _():
	# Bam tao lenh lan nua la ra hai lenh cho mot me.
	la("lệnh phủ hết", kh.muc_cua(10, 0, 10), kh.MUC_DA_CO_LENH)
	la("lệnh cộng tồn phủ hết", kh.muc_cua(10, 4, 6), kh.MUC_DA_CO_LENH)


@ca("lệnh chưa phủ hết thì báo thiếu một phần")
def _():
	la("mới ra 3 trên 10", kh.muc_cua(10, 0, 3), kh.MUC_MOT_PHAN)


@ca("đủ tồn và thiếu tồn phân biệt đúng")
def _():
	la("đủ", kh.muc_cua(10, 12), kh.MUC_DU)
	la("thiếu", kh.muc_cua(10, 2), kh.MUC_THIEU)


@ca("mọi chip đều có tên tiếng Việt và màu")
def _():
	for m in (kh.MUC_DU, kh.MUC_THIEU, kh.MUC_MOT_PHAN, kh.MUC_DA_CO_LENH,
			kh.MUC_CHUA_BOM):
		dung("tên %s" % m, bool(kh.TEN_MUC.get(m)))
		dung("màu %s" % m, kh.MAU_MUC.get(m) in ("n", "w", "g", "r"))


# ------------------------------------------------------------- gom theo mã


DONG = [
	{"ma": "BAWC00001", "ten": "Bánh A", "dvt": "Cái", "sl": 4, "nguon": "Kho D1 - TV"},
	{"ma": "BAWC00001", "ten": "Bánh A", "dvt": "Cái", "sl": 6, "nguon": "Kho Sales Online - TV"},
	{"ma": "BAWC00002", "ten": "Bánh B", "dvt": "Cái", "sl": 2, "nguon": "Kho D1 - TV"},
]


@ca("cùng một mã ở hai điểm bán thì cộng lại thành một dòng")
def _():
	r = kh.gom_theo_ma(DONG)
	la("số dòng", len(r), 2)
	la("mã A cộng lại", r[0]["sl"], 10.0)


@ca("gom xong vẫn giữ được số của từng điểm bán")
def _():
	# Gom ma danh mat nguon thi luc con so trong la khong ai truy lai duoc.
	r = kh.gom_theo_ma(DONG)
	n = {x["ten"]: x["sl"] for x in r[0]["nguon"]}
	la("D1", n.get("Kho D1 - TV"), 4.0)
	la("Sales Online", n.get("Kho Sales Online - TV"), 6.0)


@ca("dòng thiếu mã bị bỏ qua chứ không tạo mã rỗng")
def _():
	r = kh.gom_theo_ma(DONG + [{"ma": "", "sl": 99}])
	la("vẫn hai dòng", len(r), 2)


# ----------------------------------------------------------- câu tóm tắt


@ca("không có YCSX thì nói rõ kế hoạch trống là đúng")
def _():
	c = kh.cau_tom_tat(0, 0, 0, 0, 0)
	dung("phải trấn an", "không phải máy sót" in c)


@ca("câu tóm tắt đếm đủ ba khối và nhắc số mã thiếu")
def _():
	c = kh.cau_tom_tat(5, 12, 30, 4, 3)
	dung("đủ phiếu", "4 phiếu yêu cầu" in c)
	dung("thành phẩm", "5 thành phẩm" in c)
	dung("bán thành phẩm", "12 bán thành phẩm" in c)
	dung("nguyên liệu", "30 nguyên liệu" in c)
	dung("mã thiếu", "3 mã thiếu" in c)


# ------------------------------- điều kiện anh Việt: không đẻ doctype mới


@ca("KHÔNG khai doctype mới nào, chỉ thêm ô vào Production Plan có sẵn")
def _():
	m = _py("ke_hoach_sx.py")
	la("không tạo doctype", 'doctype": "DocType"' in m, False)
	la("không tạo Custom DocPerm lạ", "new_doc(\"DocType\"" in m, False)
	dung("ô mới gắn lên Production Plan", "Production Plan" in str(kh.TRUONG_MOI))
	la("chỉ một doctype được thêm ô", len(kh.TRUONG_MOI), 1)


@ca("mọi phép nổ BOM gọi sang ERPNext, không tự tính")
def _():
	# Tu tinh mot con so la hai ban bat dau lech, ma luc lech khong ai biet
	# ben nao dung.
	m = _py("ke_hoach_sx.py")
	for ham in ("get_items()", "get_sub_assembly_items()",
			"get_items_for_material_requests", "create_work_order",
			"prepare_data_for_sub_assembly_items", "make_material_request()"):
		dung("phải gọi %s của ERPNext" % ham, ham in m)


@ca("không tự dựng Work Order bằng tay")
def _():
	# Dung tay thi so luong, kho va cach tru phan da co lenh se khac nut cua
	# Desk, hai ban lech nhau ngay tuan sau.
	m = _py("ke_hoach_sx.py")
	la("không new_doc Work Order", 'new_doc("Work Order")' in m, False)


# ------------------------------------- lọc YCSX theo ngày hẹn, không ngày lập


@ca("YCSX lọc theo ngày HẸN GIAO chứ không theo ngày lập phiếu")
def _():
	# get_pending_material_requests cua ERPNext loc theo transaction_date.
	# Dung nguyen no thi phieu lap hom nay hen ngay kia roi vao ke hoach sai
	# ngay. Day la ly do o day tu chon danh sach YCSX.
	m = _py("ke_hoach_sx.py")
	doan = m.split("def ycsx_can_lam")[1].split("\ndef ")[0]
	dung("phải lọc schedule_date", "mri.schedule_date" in doan)
	la("không được lọc theo ngày lập", "mr.transaction_date <=" in doan, False)


@ca("chỉ lấy phần YCSX còn dư, phần đã ra lệnh thì thôi")
def _():
	# Khong tru phan da ra lenh thi bep lam gap doi.
	m = _py("ke_hoach_sx.py")
	doan = m.split("def ycsx_can_lam")[1].split("\ndef ")[0]
	dung("phải trừ ordered_qty", "mri.qty > ifnull(mri.ordered_qty, 0)" in doan)


@ca("bỏ qua phiếu đã dừng hoặc đã huỷ")
def _():
	m = _py("ke_hoach_sx.py")
	doan = m.split("def ycsx_can_lam")[1].split("\ndef ")[0]
	dung("phải bỏ Stopped và Cancelled", "'Stopped', 'Cancelled'" in doan)


@ca("đơn quá hạn được gắn dấu để bếp nhìn ra")
def _():
	m = _py("ke_hoach_sx.py")
	doan = m.split("def ycsx_can_lam")[1].split("\ndef ")[0]
	dung("phải gắn cờ quá hạn", '"qua_han"' in doan)


# ------------------------------------------------ nhịp nửa đêm và trạng thái


@ca("chạy lại nhịp nửa đêm KHÔNG sinh phiếu thứ hai")
def _():
	m = _py("ke_hoach_sx.py")
	doan = m.split("def lap(")[1].split("\ndef ")[0]
	dung("phải hỏi phiếu đã có chưa", "_phieu_cua_ngay(ngay)" in doan)
	dung("có rồi thì trả lại phiếu cũ", '"da_co": 1' in doan)


@ca("lập phiếu chạy thử là mặc định")
def _():
	m = _py("ke_hoach_sx.py")
	dung("mặc định chạy thử", "def lap(ngay=None, chay_that=0" in m)


@ca("phiếu tự sinh để dạng NHÁP, không tự ghi sổ")
def _():
	# Anh Viet chot 28/08/2026: 5h sang bep doc roi tu bam Chot.
	m = _py("ke_hoach_sx.py")
	doan = m.split("def lap(")[1].split("\ndef ")[0]
	dung("chỉ insert", "doc.insert()" in doan)
	la("không được submit", "doc.submit()" in doan, False)


@ca("nhịp nửa đêm lấy đúng NGÀY VỪA SANG, không cộng thêm một ngày")
def _():
	# Chay luc 00:00 nen "ngay mai" theo cach noi cua anh Viet chinh la hom
	# nay theo dong ho may. Cong them mot ngay la bep 5h sang mo ra thay ke
	# hoach cua ngay kia.
	m = _py("ke_hoach_sx.py")
	doan = m.split("def tu_lap_nua_dem")[1].split("\ndef ")[0]
	dung("phải dùng nowdate", "lap(nowdate()" in doan)
	la("không được cộng ngày", "ngay_mai()" in doan, False)


@ca("nhịp nửa đêm hỏng thì ghi Error Log, không kéo đổ cả bộ lập lịch")
def _():
	m = _py("ke_hoach_sx.py")
	doan = m.split("def tu_lap_nua_dem")[1].split("\ndef ")[0]
	dung("phải bọc try", "except Exception" in doan)
	dung("phải ghi log", "log_error" in doan)


@ca("hai nhịp đã nối vào hooks.py")
def _():
	m = _py("hooks.py")
	dung("nhịp 0h lập phiếu", '"0 0 * * *": ["vagabond.ke_hoach_sx.tu_lap_nua_dem"]' in m)
	dung("nhịp 5h nhắc bếp", "vagabond.ke_hoach_sx.nhac_bep_sang" in m)


# ------------------------------------------------------ tạo lệnh từng dòng


@ca("phiếu còn nháp thì máy TỰ ghi sổ, không bắt bếp bấm chốt tổng")
def _():
	# Anh Viet 29/08/2026 bo nut chot tong: bep khong chot ca phieu mot
	# luot duoc, ma chot xong cung khong biet phieu nam dau. Buoc ghi so
	# lui xuong server, chay ngam o lan ra lenh dau tien.
	m = _py("ke_hoach_sx.py")
	doan = m.split("def tao_lenh(")[1].split("def _goc(")[0]
	dung("gọi bước ghi sổ ngầm", "_chot_ngam(ten)" in doan)
	dung("báo lại cho bếp biết phiếu vừa ghi sổ", "cũng vừa được ghi sổ" in doan)
	ngam = m.split("def _chot_ngam(")[1].split("\ndef ")[0]
	dung("phiếu đã huỷ thì dừng", "đã huỷ" in ngam)
	dung("phiếu đã ghi sổ thì thôi", "return 0" in ngam)


@ca("chia số lượng: gõ đúng số máy cần thì mỗi dòng nhận đúng phần của nó")
def _():
	phan, doi = kh.chia_so_luong([10, 20, 5], 35)
	la("chia đủ", phan, [10, 20, 5])
	la("không dôi", doi, 0.0)


@ca("chia số lượng: gõ ÍT hơn thì rót lần lượt, dòng sau chờ lệnh lần tới")
def _():
	phan, doi = kh.chia_so_luong([10, 20, 5], 12)
	la("dòng đầu đủ, dòng hai được phần còn lại", phan, [10, 2, 0.0])
	la("không dôi", doi, 0.0)


@ca("chia số lượng: gõ NHIỀU hơn thì phần dôi tách riêng, không nhét vào phiếu nào")
def _():
	# Nhet phan doi vao mot phieu yeu cau bat ky la lam sai so cua diem
	# ban do, va phieu ay tu dong som trong khi hang chua giao du.
	phan, doi = kh.chia_so_luong([10, 20], 40)
	la("mỗi dòng vẫn đúng phần của nó", phan, [10, 20])
	la("phần dôi để riêng", doi, 10.0)


@ca("lệnh cho phần dôi ra bị CẮT mọi mối nối về phiếu yêu cầu")
def _():
	m = _py("ke_hoach_sx.py")
	doan = m.split("def _tao_mot_lenh(")[1].split("\n\n@frappe")[0]
	dung("có cờ rời phiếu", "roi_phieu" in doan)
	dung("cắt mối nối phiếu yêu cầu", 'None if roi_phieu else d.material_request' in doan)
	dung("cắt cả mối nối dòng kế hoạch", 'None if roi_phieu else d.name' in doan)


@ca("chọn bếp lấy ứng viên đầu tiên có giá trị")
def _():
	la("bỏ qua ô rỗng", kh.chon_bep("", None, "Pastry"), "pastry")
	la("ứng viên đầu thắng", kh.chon_bep("baker", "pastry"), "baker")
	la("không có gì thì trả rỗng", kh.chon_bep("", None, "  "), "")


@ca("tạo lệnh trừ phần đã ra lệnh, không ra hai lệnh cho một mẻ")
def _():
	m = _py("ke_hoach_sx.py")
	doan = m.split("def tao_lenh")[1].split("\n@frappe")[0]
	dung("thành phẩm trừ ordered_qty", "flt(d.planned_qty) - flt(d.ordered_qty)" in doan)
	dung("bán thành phẩm cũng trừ", "flt(d.qty) - flt(d.ordered_qty)" in doan)


@ca("kho mặc định phải sửa TẠI CHỖ, không truyền bản sao")
def _():
	# set_default_warehouses sua tai cho. Truyen frappe._dict(mon) la mot ban
	# sao moi, sua xong roi vut di, kho mac dinh khong bao gio vao lenh.
	m = _py("ke_hoach_sx.py")
	doan = m.split("def tao_lenh")[1].split("\n@frappe")[0]
	dung("truyền đúng đối tượng", "set_default_warehouses(mon, kho_mac_dinh)" in doan)
	la("không bọc bản sao", "set_default_warehouses(frappe._dict(mon)" in doan, False)


# ------------------------------------------- xin chuyển NVL từ kho tổng


@ca("phiếu xin chuyển nguyên liệu lấy hàng từ Kho tổng 307")
def _():
	m = _py("ke_hoach_sx.py")
	doan = m.split("def xin_chuyen_nvl")[1].split("\n@frappe")[0]
	dung("phải là chuyển kho", '"Material Transfer"' in doan)
	dung("nguồn là kho gốc", "ksx.KHO_GOC" in doan)


@ca("phiếu xin chuyển: việc tự động (không gửi cờ) vẫn ra nháp; nút của bếp từ v655 gửi luôn để kho thấy ngay")
def _():
	from types import SimpleNamespace as NS
	from unittest.mock import patch
	from vagabond import ke_hoach_sx as k
	m = _py("ke_hoach_sx.py")
	doan = m.split("def xin_chuyen_nvl")[1].split("\ndef _gui_phieu_xin")[0]
	dung("lọc phiếu nháp", "m.docstatus = 0" in m)
	la("hàm chính không tự ghi sổ", ".submit()" in doan, False)
	dung("chỉ gửi khi app xin", "if frappe.utils.cint(gui):" in doan)
	gui, nhat = [], []

	def lay(dt, ten):
		d = NS(name=ten, flags=NS())

		def submit():
			if ten == "MR-HONG":
				raise Exception("hỏng")
			gui.append(ten)
		d.submit = submit
		return d
	with patch.object(k.frappe, "get_doc", lay, create=True), \
			patch.object(k.frappe, "db", NS(commit=lambda: nhat.append("c"), rollback=lambda: nhat.append("r")), create=True), \
			patch.object(k.frappe, "log_error", lambda *a, **kw: None, create=True), \
			patch.object(k.frappe, "get_traceback", lambda: "", create=True):
		ra = k._gui_phieu_xin(["MR-1", "MR-HONG", "MR-2"])
	la("gửi phiếu được, phiếu hỏng để nháp và nêu tên", ra, (["MR-1", "MR-2"], ["MR-HONG"]))
	la("hỏng thì lùi, không kéo phiếu khác", nhat, ["c", "r", "c"])
	dung("app gửi cờ gui", "gui: 1" in _js("38-ke-hoach-sx.js"))


@ca("Codex #562 P1 xin chuyển nguyên liệu (gửi luôn): chỉ gửi phiếu CHÍNH lần bấm này sinh ra cho kế hoạch; phiếu nháp người khác lưu chen giữa vẫn là nháp")
def _():
	from types import SimpleNamespace as NS
	from unittest.mock import patch
	from vagabond import ke_hoach_sx as k

	nhap = {"MR-CU": "PP-1", "MR-B": "PP-KHAC"}  # tên phiếu nháp: kế hoạch
	gui, khoa = [], []
	pp = NS(name="PP-1", mr_items=[NS(item_code="BOT", from_warehouse="", warehouse="Pastry - Nguyên liệu - TV",
		material_request_type="")], db_update_all=lambda: None)

	def make_mr():
		nhap["MR-A"] = "PP-1"
		nhap["MR-KHAC"] = "PP-KHAC"  # người khác vừa lưu nháp cho kế hoạch khác
	pp.make_material_request = make_mr

	def sql(q, args=None, **kw):
		if "get_lock" in q:
			khoa.append("khoa")
			return [[1]]
		if "release_lock" in q:
			khoa.append("nha")
			return [[1]]
		assert "Material Request Item" in q, q
		# Hệ giả theo đúng điều kiện của câu SQL: có lọc kế hoạch thì chỉ phiếu của kế hoạch đó.
		loc = " ".join(q.split())
		return [(n,) for n, p in nhap.items() if "where i.production_plan = %s and" not in loc or p == args[0]]

	def get_doc(dt, ten):
		if dt == "Production Plan":
			return pp

		def submit():
			gui.append(ten)
			nhap.pop(ten, None)
		return NS(name=ten, flags=NS(), submit=submit)

	def get_all(dt, filters=None, **kw):
		if dt == "Material Request":  # đường cũ: mọi phiếu nháp toàn hệ thống
			return list(nhap)
		return []
	with patch.object(k, "_chan", lambda *a: None), patch.object(k, "_chot_ngam", lambda t: False), \
			patch.object(k, "_kho_nhan_nvl", lambda ma, bep, kho: kho), \
			patch.object(k.frappe, "get_doc", get_doc, create=True), \
			patch.object(k.frappe, "get_all", get_all, create=True), \
			patch.object(k.frappe, "db", NS(sql=sql, commit=lambda: None, rollback=lambda: None), create=True), \
			patch.object(k.frappe, "log_error", lambda *a, **kw: None, create=True), \
			patch.object(k.frappe, "get_traceback", lambda: "", create=True):
		kq = k.xin_chuyen_nvl("PP-1", gui=1)
	la("chỉ gửi MR-A", (gui, kq["phieu"]), (["MR-A"], ["MR-A"]))
	dung("phiếu kế hoạch khác vẫn là nháp", "MR-KHAC" in nhap and "MR-B" in nhap)
	dung("nháp cũ của chính kế hoạch (trước lần bấm) không bị gửi", "MR-CU" in nhap)
	la("khoá theo kế hoạch rồi nhả", khoa, ["khoa", "nha"])


# ------------------------------------------------ giữ chỗ: KHÔNG tự bật


@ca("KHÔNG tự bật công tắc giữ chỗ của cả hệ kho")
def _():
	# enable_stock_reservation la cong tac chung: bat len thi don ban cung
	# giu cho theo. Doi mot cong tac co do phai la quyet dinh cua anh Viet.
	m = _py("ke_hoach_sx.py")
	doan = m.split("def tinh_hinh_giu_cho")[1]
	la("không được ghi cài đặt", "set_value(\"Stock Settings\"" in doan, False)
	la("không set_single", "db.set_single_value" in doan, False)
	dung("phải nói rõ hệ quả khi bật", "công tắc" in doan)


# --------------------------------------------------------- phía màn hình


@ca("nút mới có đúng tên và ghi chú anh Việt giao")
def _():
	m = _js("02-trang-chu.js")
	dung("tên nút", "'Lập kế hoạch sản xuất'" in m)
	dung("ghi chú nút",
		"'Tính toán nguyên vật liệu, bán thành phẩm, thành phẩm sản xuất trong ngày'" in m)
	dung("có nhánh mở màn", "if (k === 'KHSX') return go(scrKeHoachSX);" in m)
	dung("nằm trong phân hệ Sản xuất", "'MFG', 'KHSX'" in m)
	dung("có địa chỉ riêng", "'lap-ke-hoach-san-xuat': 'KHSX'" in m)


@ca("màn hình không tự tính lại con số nào của ERPNext")
def _():
	m = _js("38-ke-hoach-sx.js")
	# Bon cot deu doc thang tu may chu. Tinh o may khach thi mo hai dien
	# thoai ra co the thay hai con so khac nhau.
	for o in ("x.can", "x.ton_dau", "x.ton_nay", "x.con_lam"):
		dung("phải đọc %s từ máy chủ" % o, o in m)


@ca("nút tạo lệnh hiện cả khi phiếu còn nháp, chỉ cần còn phải làm")
def _():
	m = _js("38-ke-hoach-sx.js")
	doan = m.split("function khsxThe")[1].split("\nasync function")[0]
	dung("phải kiểm còn phải làm", "x.con_lam > 0" in doan)
	la("không còn đòi phiếu đã chốt", "khsx.d.da_chot" in doan, False)
	dung("có ô tick chọn nhiều món", "data-tick=" in doan)


@ca("màn kế hoạch: nút Chốt kế hoạch chỉ hiện khi CHƯA tick món nào và hỏi lại trước khi tạo lệnh")
def _():
	# 29/08/2026 anh Việt bỏ nút chốt tổng (chốt phiếu xong không biết phiếu
	# nằm đâu). 09/11/2026 (v646, Cài đặt tự động hoá) anh chốt lại: "Giữ mỗi
	# lần bấm Chốt của bếp trưởng". Nút mới không ghi sổ phiếu kế hoạch theo
	# kiểu cũ mà đi đúng đường ra lệnh hàng loạt đã có (khsxTaoLenhLo, có hộp
	# hỏi lại), nên không lặp lại lỗi 21/08 "một chạm đẻ 38 lệnh".
	m = _js("38-ke-hoach-sx.js")
	dung("nút Chốt đi qua đường ra lệnh hàng loạt", "await khsxTaoLenhLo(ds.map(" in m)
	dung("chỉ hiện khi chưa tick món nào", ": (conLam.length ? '<button class=\"btn gr\" id=\"khsxChot\"" in m)
	dung("đường hàng loạt luôn hỏi lại", "confirmSheet('Tạo lệnh cho ' + ds.length + ' món?'" in m)
	dung("có nút ra lệnh hàng loạt", "khsxLenhLo" in m)
	dung("có đường mở danh sách lệnh đã tạo", "scrMfgList" in m)


@ca("số cân đong hiển thị bằng kl(), không dùng num() để bếp khỏi đọc nhầm")
def _():
	# Ngay 29/08/2026 bep doc "242,486" thanh 242 nghin gram. So dung, cach
	# viet bay: dau phay la dau thap phan theo loi Viet Nam.
	nen = _js("00-nen.js")
	dung("có hàm kl", "function kl(v, dvt)" in nen)
	dung("nói rõ vì sao không dùng num", "doc nham" in nen)
	m = _js("38-ke-hoach-sx.js")
	doan = m.split("function khsxCot(")[1].split("\nfunction ")[0]
	la("không còn num() trong bảng số", "num(" in doan, False)
	dung("dùng kl kèm đơn vị", "kl(x.can, x.dvt)" in doan)


@ca("kho nhập thành phẩm hiện ra trên thẻ và đổi được")
def _():
	# Anh Viet 29/08/2026: "lo co nhung mon ca 2 bep deu dung thi sao".
	m = _js("38-ke-hoach-sx.js")
	dung("thẻ hiện kho nhập", "x.kho_dich" in m)
	dung("đổi được kho ngay trên thẻ", "data-doikho=" in m)
	dung("ô nhập số Cần nằm ngay trên thẻ", "data-can=" in m)
	p = _py("ke_hoach_sx.py")
	dung("máy chủ trả danh sách kho", '"cac_kho": _cac_kho_chon()' in p)
	dung("tạo lệnh nhận kho bếp chọn", "def tao_lenh(ten, khoa, loai=\"btp\", so_luong=None, kho=None)" in p)


@ca("bán thành phẩm xổ ra được danh sách nguyên liệu của nó")
def _():
	m = _js("38-ke-hoach-sx.js")
	dung("có nút xổ", "data-xo=" in m)
	dung("đọc bảng nvl con", "x.nvl" in m)


@ca("ba tab và các chip lọc đều có mặt")
def _():
	m = _js("38-ke-hoach-sx.js")
	for t in ("'tp', '🎂 Thành phẩm'", "'btp', '🥣 Bán thành phẩm'",
			"'nvl', '🌾 Nguyên liệu'"):
		dung("tab %s" % t, t in m)
	dung("chip bếp", "KHSX_BEP" in m)
	dung("chip tình trạng", "KHSX_MUC" in m)
	dung("chip Phải làm đứng đầu", "['thieu', '🔴 Phải làm']" in m)


@ca("mẫu in A4 gắn đúng Production Plan, không đẻ doctype riêng")
def _():
	m = _py("mau_in/__init__.py")
	dung("đã đăng ký mẫu", '"Vagabond - Kế hoạch sản xuất"' in m)
	dung("gắn lên Production Plan", '("ke_hoach_san_xuat.html", "Production Plan")' in m)


# ------------------- hai loi bat duoc khi chay thu tren site that 28/08


@ca("bảng nguyên liệu truyền LIST CÁC DICT, không phải list chuỗi")
def _():
	# get_warehouse_list cua ERPNext goi row.get("warehouse") tren tung phan
	# tu. Truyen chuoi thi no nem AttributeError, va vi _nap_nvl bot loi nen
	# bang nguyen lieu rong tron ma khong ai biet. Chay thu ngay 28/08 tra ve
	# 58 thanh pham, 79 ban thanh pham, 0 nguyen lieu - dung cai bay nay.
	m = _py("ke_hoach_sx.py")
	doan = m.split("def _nap_nvl")[1].split("\n@frappe")[0]
	dung("phải bọc thành dict", '{"warehouse": k["kho"]}' in doan)
	la("không truyền chuỗi trần", 'kho = [k["kho"] for k' in doan, False)


@ca("đơn quá hạn chỉ gom trong CỬA SỔ, không quét cả tháng")
def _():
	# Do tren site 28/08: 233 phieu YCSX deu Pending, phieu cu nhat tu 28/07.
	# Gom het thi ke hoach ngay mai co 230 phieu trong khi thuc te chi con
	# vai phieu chua lam.
	m = _py("ke_hoach_sx.py")
	dung("có hằng cửa sổ", "SO_NGAY_QUA_HAN" in m)
	la("cửa sổ phải nhỏ", kh.SO_NGAY_QUA_HAN <= 7, True)
	doan = m.split("def ycsx_can_lam")[1].split("\ndef ")[0]
	dung("phải có chặn dưới", "mri.schedule_date >= %(som_nhat)s" in doan)
	dung("vẫn có chặn trên", "mri.schedule_date <= %(ngay)s" in doan)


@ca("không gom quá hạn thì chỉ lấy đúng ngày đó")
def _():
	m = _py("ke_hoach_sx.py")
	doan = m.split("def ycsx_can_lam")[1].split("\ndef ")[0]
	dung("tắt gom thì mốc sớm nhất bằng chính ngày",
		"som_nhat = add_days(ngay, -so_ngay) if cint(gom_qua_han) else ngay" in doan)


@ca("phần tồn đọng ngoài cửa sổ được liệt kê ra, không giấu đi")
def _():
	m = _py("ke_hoach_sx.py")
	dung("có hàm liệt kê", "def ton_dong(" in m)
	doan = m.split("def ton_dong")[1].split("\n@frappe")[0]
	dung("phải nói rõ vì sao tồn đọng", "không ra lệnh sản xuất nối về phiếu" in doan)


@ca("hàm liệt kê tồn đọng CHỈ ĐỌC, không tự đóng phiếu quá khứ")
def _():
	# Quy tac cua tiem: phat hien sai sot trong du lieu cu thi liet ke cho
	# anh Viet, khong tu sua.
	m = _py("ke_hoach_sx.py")
	doan = m.split("def ton_dong")[1].split("\n@frappe")[0]
	la("không ghi", "set_value" in doan, False)
	la("không commit", "db.commit" in doan, False)
	la("không đóng phiếu", "update_status" in doan, False)
	dung("nói rõ là không tự đóng", "tự đóng phiếu nào" in doan)


# ------------- loi thu ba: combine_items cua ERPNext hong voi nguon YCSX


@ca("KHÔNG bật gộp món khi nguồn là phiếu yêu cầu sản xuất")
def _():
	# Hai co hong, doc trong production_plan.add_items cua ERPNext:
	# mot la no nhet ten phieu yeu cau vao o Link tro sang Don ban, lam
	# phieu khong luu duoc; hai la no gan so luong da gop cho TUNG dong ma
	# khong xoa bot dong, thanh ra bep lam gap ba.
	m = _py("ke_hoach_sx.py")
	dung("phải tắt gộp món", "doc.combine_items = 0" in m)
	la("không được bật", "doc.combine_items = 1" in m, False)


@ca("vẫn gộp bán thành phẩm và nguyên liệu, vì đó mới là số bếp đi lấy hàng")
def _():
	m = _py("ke_hoach_sx.py")
	dung("gộp cấp dưới vẫn bật", "doc.combine_sub_items = 1" in m)


@ca("bảng tham chiếu đơn bán được dọn rỗng trước khi lưu")
def _():
	# Hang rao thu hai: mot dong thua trong bang do la ca phieu khong luu
	# duoc, va cau tu choi khong noi gi ve nguyen nhan.
	m = _py("ke_hoach_sx.py")
	doan = m.split("def _dung_phieu")[1].split("\ndef ")[0]
	dung("phải dọn rỗng", 'doc.set("prod_plan_references", [])' in doan)


@ca("ghi chú giải thích đủ CẢ HAI cỗ hỏng, không chỉ cái nhìn thấy")
def _():
	# Loi thu hai am tham hon nhieu: phieu van luu duoc, chi la so gap ba.
	# Nguoi doc sau phai biet ca hai truoc khi dinh bat lai o gop mon.
	m = _py("ke_hoach_sx.py")
	doan = m.split("def _dung_phieu")[1].split('"""')[1]
	dung("nói lỗi không lưu được", "Không tìm thấy Dòng #1" in doan)
	dung("nói lỗi số gấp ba", "Bếp làm gấp ba" in doan)


# ---------- hai cho chua dat, thay khi doc phieu that MFG-PP-2026-00001


@ca("thành phẩm gom theo mã, một mã một thẻ")
def _():
	# ERPNext de moi dong phieu yeu cau thanh mot dong rieng. Do tren phieu
	# that ngay 29/08/2026: 110 dong cho 38 ma, mot ma banh hien sau lan.
	# Bep mo ra khong biet phai lam bao nhieu.
	m = _py("ke_hoach_sx.py")
	doan = m.split("def xem(")[1].split("\n@frappe")[0]
	dung("phải gom theo mã", "gom_tp" in doan)
	dung("cộng dồn số cần", 'o["can"] += flt(x.get("planned_qty"))' in doan)


@ca("gom xong vẫn giữ danh sách phiếu yêu cầu nguồn")
def _():
	# Gom ma danh mat nguon thi luc con so trong la khong ai truy lai duoc.
	m = _py("ke_hoach_sx.py")
	doan = m.split("def xem(")[1].split("\n@frappe")[0]
	dung("phải giữ nguồn", '"nguon": []' in doan)
	dung("mỗi nguồn có tên phiếu", '"ycsx": x.get("material_request")' in doan)
	dung("mỗi nguồn có số lượng riêng", '"sl": flt(x.get("planned_qty"))' in doan)


@ca("một thẻ gom ra NHIỀU lệnh, mỗi lệnh neo về đúng phiếu yêu cầu của nó")
def _():
	# Gop thanh mot lenh to thi cac phieu yeu cau treo mai o Pending, dung
	# cai dong 233 phieu ton dong dang co tren he.
	m = _py("ke_hoach_sx.py")
	doan = m.split("def tao_lenh(")[1].split("def _goc(")[0]
	dung("phải tách khoá theo dấu phẩy", 'split(",")' in doan)
	dung("phải gọi từng dòng", "_tao_mot_lenh(ten, k, loai_n" in doan)
	dung("nói rõ vì sao không gộp", "neo về đúng phiếu yêu cầu" in doan)


@ca("xin chuyển nguyên liệu bỏ qua mã đã tắt, và liệt kê ra")
def _():
	# Ngay 29/08/2026 bam nut thi Frappe chan ca phieu voi cau "San pham
	# BTPB00046 da tat", bep khong co phieu nao. Ma da tat ma con nam trong
	# cong thuc la chuyen cua danh muc, khong phai chuyen man hinh nay tu
	# sua - nen bo qua roi liet ke.
	m = _py("ke_hoach_sx.py")
	doan = m.split("def xin_chuyen_nvl(")[1].split("\ndef _kho_nhan_nvl(")[0]
	dung("có lọc mã đã tắt", '"disabled": 1' in doan)
	dung("liệt kê mã bỏ qua", "Bỏ qua %d mã đã tắt" in doan)
	dung("không tự mở lại mã", "db_set" not in doan)


@ca("xin chuyển nguyên liệu chặn phiếu có kho nhận trùng kho gửi")
def _():
	# Ho so mon dang tro kho mac dinh ve Kho tong 307 nen ERPNext dien kho
	# nhan cung la Kho tong: phieu chuyen tu 307 sang chinh 307.
	m = _py("ke_hoach_sx.py")
	doan = m.split("def xin_chuyen_nvl(")[1].split("\ndef _kho_nhan_nvl(")[0]
	dung("có phép so hai kho", "d.warehouse == d.from_warehouse" in doan)
	dung("nói rõ cách gỡ", "Chọn bếp ở chip" in doan)


@ca("không câu thông báo nào của kế hoạch còn nêu tên riêng")
def _():
	# Anh Viet 29/08/2026: "lo Kien nghi thi sao". Moi thong bao chi neu
	# ten bo phan.
	for tep in ("ke_hoach_sx.py", "kho_san_xuat.py"):
		m = _py(tep)
		la("%s không nêu tên riêng" % tep, "anh Kiên" in m, False)
	for tep in ("38-ke-hoach-sx.js", "06-nhap-kho-kiem-ke.js"):
		m = _js(tep)
		la("%s không nêu tên riêng" % tep, "anh Kiên" in m, False)


@ca("lệnh thành phẩm KHÔNG nhập vào kho điểm bán")
def _():
	# Ngay 29/08/2026 lenh banh Greengold nhap thang vao Kho Sales Online,
	# la kho ban hang. O `warehouse` cua dong ke hoach la kho DIEM BAN dat,
	# khong phai kho bep nhap hang lam ra.
	m = _py("ke_hoach_sx.py")
	doan = m.split("def _tao_mot_lenh(")[1].split("\n\n@frappe")[0]
	la("không seed kho điểm bán vào ô kho nhập",
		'"fg_warehouse": d.warehouse' in doan, False)
	dung("nói rõ vì sao", "kho DIEM BAN" in doan)
	dung("đặt cả ba kho theo luật", "ksx.kho_cua_lenh(chang, bep)" in doan)


@ca("bếp của thành phẩm suy từ bán thành phẩm con, không đoán theo kho")
def _():
	m = _py("ke_hoach_sx.py")
	doan = m.split("def xem(")[1].split("\n@frappe")[0]
	dung("có bảng bếp đọc một lượt", "_bep_cua_nhieu(cac_ma)" in doan)
	dung("suy ngược từ món con lên món cha", "bep_khai[cha] = bep_khai[con]" in doan)
	dung("giữ riêng kho giao cho điểm bán", 'd["kho_giao"]' in doan)


@ca("mọi dòng đều kèm ảnh món, đọc từ máy chủ")
def _():
	# Anh Viet 29/08/2026: "cai nay phai lam o backend, anh mon luon di kem
	# ten mon".
	p = _py("ke_hoach_sx.py")
	dung("máy chủ đọc ảnh một lượt", "def _anh_cua(cac_ma)" in p)
	dung("gắn ảnh vào từng dòng", '"anh": anh.get(ma, "")' in p)
	nen = _js("00-nen.js")
	dung("có khung ảnh dùng chung", "function anhMon(url)" in nen)
	for tep in ("38-ke-hoach-sx.js", "05-san-xuat.js"):
		dung("%s dùng khung ảnh" % tep, "anhMon(" in _js(tep))


@ca("huỷ phiếu kế hoạch bị chặn khi đã đẻ ra lệnh sản xuất")
def _():
	m = _py("ke_hoach_sx.py")
	doan = m.split("def huy_phieu(")[1].split("\n@frappe")[0]
	dung("có đếm lệnh con", '"production_plan": ten' in doan)
	dung("nói rõ phải huỷ lệnh trước", "Huỷ các lệnh đó trước" in doan)
	dung("phiếu nháp thì xoá hẳn", "doc.delete()" in doan)


@ca("huỷ lệnh sản xuất bị chặn khi đã làm ra hàng")
def _():
	# Huy lenh da lam ra hang la de lai mot khoan ton khong co goc.
	m = _py("ke_hoach_sx.py")
	doan = m.split("def huy_lenh(")[1].split("\n@frappe")[0]
	dung("chặn khi đã làm ra hàng", "flt(doc.produced_qty) > 0" in doan)
	dung("chặn khi đã chuyển nguyên liệu", "material_transferred_for_manufacturing" in doan)
	dung("trả số về cho phiếu kế hoạch", "update_ordered_status()" in doan)


@ca("sửa số lệnh chỉ cho khi lệnh còn nháp")
def _():
	m = _py("ke_hoach_sx.py")
	doan = m.split("def sua_so_lenh(")[1].split("\n\n")[0] + m.split("def sua_so_lenh(")[1]
	dung("chặn lệnh đã ghi sổ", "doc.docstatus != 0" in doan)
	dung("chỉ đường thay thế", "Huỷ lệnh rồi ra lệnh mới" in doan)


@ca("trang danh sách lệnh sản xuất KHÔNG còn thẻ chọn kho chung")
def _():
	# Anh Viet 29/08/2026: moi lenh da chon kho rieng roi, de them mot o
	# chon kho chung o trang danh sach la mau thuan.
	m = _js("05-san-xuat.js")
	doan = m.split("async function scrMfgList()")[1].split("\nasync function scrMfgNew()")[0]
	la("không gọi thẻ kho ở trang danh sách", "mfgWhCard()" in doan, False)
	dung("hai màn kia vẫn còn thẻ kho", m.count("mfgWhCard()") + m.count("mfgWhCard(true)") >= 2)


@ca("màn lệnh sản xuất có nút huỷ và nút sửa số")
def _():
	m = _js("05-san-xuat.js")
	dung("có nút huỷ lệnh", "huy_lenh" in m)
	dung("có nút sửa số", "sua_so_lenh" in m)
	# Tu v353 danh sach lenh doc tu `ds_lenh` nen ten o doi: `qty` thanh
	# `so_can`, `stock_uom` thanh `dvt`. Phep lam tron van la `kl()`.
	dung("số lượng hiển thị làm tròn", "kl(w.so_can, w.dvt)" in m)


@ca("có màn danh mục phiếu kế hoạch, mở và huỷ được")
def _():
	m = _js("38-ke-hoach-sx.js")
	dung("có màn danh mục", "function scrKhsxDsPhieu()" in m)
	dung("gọi được huỷ phiếu", "ke_hoach_sx.huy_phieu" in m)
	dung("có đường mở từ màn kế hoạch", "data-dsp=" in m)


@ca("ô tick là input thật, tròn, không bóp méo khi tên món dài")
def _():
	# Anh Viet review giao dien 30/08/2026: nut tick cu "nhin rat tho,
	# lech truc doc so voi hinh anh va text, dang lam vo layout".
	nen = _js("00-nen.js")
	doan = nen.split(".tik{")[1].split("\n.khsx-o")[0]
	dung("bỏ hình mặc định của trình duyệt", "appearance:none" in doan)
	dung("tròn", "border-radius:50%" in doan)
	dung("không co giãn theo chữ", "flex:0 0 24px" in doan)
	dung("khi tích thì đổi màu", ":checked" in doan)
	dung("dấu tick vẽ bằng SVG nhúng", "data:image/svg+xml" in doan)
	j = _js("38-ke-hoach-sx.js")
	dung("dùng input thật", 'type="checkbox" class="tik"' in j)
	la("không còn vẽ ô tick bằng chữ", "'☑'" in j, False)


@ca("hàng thẻ món dùng đúng lớp .li của hệ thống thiết kế")
def _():
	# Ban v351 boc them mot lop flex tay roi dat align-items:flex-start,
	# thanh ra tick va anh khong thang hang voi ten mon. .li von da
	# display:flex, align-items:center, gap:12px san roi.
	nen = _js("00-nen.js")
	doan = nen.split(".li{")[1].split("\n")[0]
	dung(".li canh giữa theo trục dọc", "align-items:center" in doan)
	j = _js("38-ke-hoach-sx.js")
	doan2 = j.split("function khsxThe(")[1].split("\nasync function")[0]
	# Bo chu thich truoc khi soi: cau van giai thich VI SAO bo
	# align-items:flex-start co quyen nhac lai chinh chuoi do.
	doan2 = re.sub(r"/\*.*?\*/", "", doan2, flags=re.S)
	la("không tự đặt lại align-items", "align-items:flex-start" in doan2, False)
	la("không ép .li thành block", 'class="li" style="display:block"' in doan2, False)
	dung("phần xổ ra nằm ngoài hàng", 'class="khsx-than"' in doan2)


@ca("tên món dài không đẩy được ảnh hay ô tick ra ngoài")
def _():
	nen = _js("00-nen.js")
	dung("khối chữ co lại được", ".li .lt{flex:1;min-width:0}" in nen)
	dung("ảnh giữ nguyên bề ngang", "flex:0 0 40px" in nen or "flex:0 0 46px" in nen)


@ca("bấm vào đâu trên hàng cũng xổ ra được, trừ các nút bên trong")
def _():
	j = _js("38-ke-hoach-sx.js")
	doan = j.split("function khsxGan(")[1].split("\n    };")[0]
	# Thu tu xet co chu y: nut ben trong phai duoc xet TRUOC ca hang.
	dung("xét ô tick trước", doan.index("data-tick") < doan.index("data-xo"))
	dung("xét nút đổi kho trước", doan.index("data-doikho") < doan.index("data-xo"))
	dung("xét nút tạo lệnh trước", doan.index("data-lenh") < doan.index("data-xo"))


@ca("nhân công thức: cần bao nhiêu nguyên liệu cho số mẻ muốn làm")
def _():
	# Cong thuc khai lam ra 10 banh ton 500g bot. Lam 25 banh thi ton 1250g.
	la("nhân đúng tỉ lệ", kh.nhan_cong_thuc(500, 10, 25), 1250.0)
	la("làm đúng một mẻ công thức", kh.nhan_cong_thuc(500, 10, 10), 500.0)


@ca("công thức khai làm ra 0 sản phẩm thì trả 0, KHÔNG chia cho 0")
def _():
	# Mot man hinh bep khong duoc phep no vi mot dong danh muc khai thieu.
	la("không nổ", kh.nhan_cong_thuc(500, 0, 25), 0.0)
	la("số âm cũng không nổ", kh.nhan_cong_thuc(500, -1, 25), 0.0)


@ca("mọi thẻ món đều xổ ra được nguyên liệu, kể cả thành phẩm")
def _():
	# Anh Viet 30/08/2026: "click vao dong banh muon tao lenh thi se xo ra
	# danh sach NVL de xem truoc roi quay lai tao lenh sau".
	m = _py("ke_hoach_sx.py")
	dung("đọc thành phần công thức một lượt", "def _thanh_phan_bom(cac_bom)" in m)
	doan = m.split("def xem(")[1].split("\n@frappe")[0]
	dung("gắn nguyên liệu cho thành phẩm", 'd["nvl"] = _thanh_phan(o["bom"], o["can"])' in doan)
	dung("bán thành phẩm không neo được thì đọc công thức",
		'd["nvl"] = _thanh_phan(x.get("bom_no")' in doan)
	j = _js("38-ke-hoach-sx.js")
	dung("thẻ nào cũng xổ ra được", "Xem nguyên liệu và ra lệnh" in j)


@ca("ô Tồn đầu KHÔNG cho sửa, chỉ Tồn giờ mới sửa")
def _():
	# Ton dau la chuyen da xay ra luc 0h. Sua no la chen but toan lui ngay
	# vao ngay da chot so, lam lech gia von cua ngay do.
	j = _js("38-ke-hoach-sx.js")
	doan = j.split("function khsxCot(")[1].split("\nfunction ")[0]
	dung("có ô gõ tồn giờ", "data-ton=" in doan)
	la("không có ô gõ tồn đầu", "data-tondau" in doan, False)
	dung("tồn đầu vẫn chỉ in ra", "kl(x.ton_dau, x.dvt)" in doan)
	dung("nói rõ vì sao không cho sửa", "lui ngay" in doan or "lùi ngày" in doan)


@ca("đặt lại tồn đi qua phiếu kiểm kê thật, không sửa lụi sổ kho")
def _():
	m = _py("ke_hoach_sx.py")
	doan = m.split("def dat_ton(")[1].split("\ndef _gia_von(")[0]
	dung("dựng phiếu Stock Reconciliation", '"doctype": "Stock Reconciliation"' in doan)
	dung("ghi sổ luôn", "doc.submit()" in doan)
	dung("chỉ kho của bếp", "kho not in _cac_kho_chon()" in doan)
	dung("không lùi ngày", "nowdate()" in doan)
	dung("ghi lại người nhập", "frappe.session.user" in doan)
	la("không đụng thẳng bảng Bin", "db_set" in doan, False)


@ca("món chưa từng có giá vốn thì DỪNG, không bịa giá")
def _():
	m = _py("ke_hoach_sx.py")
	doan = m.split("def dat_ton(")[1].split("\ndef _gia_von(")[0]
	dung("có kiểm giá vốn", "not gia" in doan)
	dung("chỉ đường cho người dùng", "Nhập kho món này một lần" in doan)


@ca("neo nguyên liệu về bán thành phẩm theo MÓN và CÔNG THỨC của BTP")
def _():
	# Dong NVL ghi `main_item_code` la ma THANH PHAM. Phai tim dong BTP cua
	# dung mon do, roi xem cong thuc BTP co chua ma nguyen lieu khong.
	btp = [
		{"name": "b1", "parent_item_code": "BANH01", "bom_no": "BOM-RUOT"},
		{"name": "b2", "parent_item_code": "BANH01", "bom_no": "BOM-VO"},
		{"name": "b3", "parent_item_code": "BANH02", "bom_no": "BOM-KEM"},
	]
	nvl = [
		{"item_code": "BOT", "main_item_code": "BANH01"},
		{"item_code": "DUONG", "main_item_code": "BANH01"},
		{"item_code": "SUA", "main_item_code": "BANH02"},
	]
	ma_cua_bom = {
		"BOM-RUOT": {"BOT"},
		"BOM-VO": {"DUONG"},
		"BOM-KEM": {"SUA"},
	}
	ra = kh.neo_nvl_theo_btp(nvl, btp, ma_cua_bom)
	la("bột về ruột", [x["item_code"] for x in ra.get("b1", [])], ["BOT"])
	la("đường về vỏ", [x["item_code"] for x in ra.get("b2", [])], ["DUONG"])
	la("sữa về kem", [x["item_code"] for x in ra.get("b3", [])], ["SUA"])


@ca("neo KHÔNG dùng cặp (main_item_code, from_bom) như bản v346 hỏng")
def _():
	# Do tren site 29/08/2026: 0 tren 47 dong neo duoc, vi ca hai o do deu
	# noi ve THANH PHAM, khong bao gio trung bom_no cua ban thanh pham.
	btp = [{"name": "b1", "parent_item_code": "BANH01",
		"production_item": "RUOT01", "bom_no": "BOM-RUOT01"}]
	nvl = [{"item_code": "BOT", "main_item_code": "BANH01",
		"from_bom": "BOM-BANH01"}]
	ra = kh.neo_nvl_theo_btp(nvl, btp, {"BOM-RUOT01": {"BOT"}})
	la("vẫn neo được dù from_bom là công thức thành phẩm",
		[x["item_code"] for x in ra.get("b1", [])], ["BOT"])


@ca("nguyên liệu không nằm trong công thức BTP nào thì KHÔNG neo bừa")
def _():
	btp = [{"name": "b1", "parent_item_code": "BANH01", "bom_no": "BOM-RUOT"}]
	nvl = [{"item_code": "HOP_GIAY", "main_item_code": "BANH01"}]
	ra = kh.neo_nvl_theo_btp(nvl, btp, {"BOM-RUOT": {"BOT"}})
	la("không dòng nào", len(ra), 0)


@ca("ô sub_assembly_item_reference của ERPNext vẫn được ưu tiên khi đã có")
def _():
	btp = [{"name": "b1", "parent_item_code": "BANH01", "bom_no": "BOM-RUOT"}]
	nvl = [{"item_code": "BOT", "main_item_code": "BANH01",
		"sub_assembly_item_reference": "b9"}]
	ra = kh.neo_nvl_theo_btp(nvl, btp, {"BOM-RUOT": {"BOT"}})
	la("theo ô của ERPNext", sorted(ra.keys()), ["b9"])


@ca("một nguyên liệu trong hai công thức BTP của cùng món thì neo cả hai")
def _():
	btp = [
		{"name": "b1", "parent_item_code": "BANH01", "bom_no": "BOM-RUOT"},
		{"name": "b2", "parent_item_code": "BANH01", "bom_no": "BOM-VO"},
	]
	nvl = [{"item_code": "BOT", "main_item_code": "BANH01"}]
	ra = kh.neo_nvl_theo_btp(nvl, btp, {"BOM-RUOT": {"BOT"}, "BOM-VO": {"BOT"}})
	la("xổ ra ở cả hai", sorted(ra.keys()), ["b1", "b2"])


@ca("phép neo là PHÉP THUẦN, không chạm Frappe")
def _():
	m = _py("ke_hoach_sx.py")
	doan = m.split("def neo_nvl_theo_btp(")[1].split("\ndef ")[0]
	la("không gọi frappe", "frappe." in doan, False)


@ca("phép neo nguyên liệu CHỈ ĐỌC, không ghi gì xuống phiếu")
def _():
	m = _py("ke_hoach_sx.py")
	doan = m.split("def xem(")[1].split("\n@frappe")[0]
	la("không db_set", "db_set" in doan, False)
	la("không commit", "db.commit" in doan, False)


@ca("thẻ thành phẩm xổ ra được danh sách phiếu yêu cầu nguồn")
def _():
	m = _js("38-ke-hoach-sx.js")
	dung("có nhánh xổ nguồn", "x.nguon || []" in m)
	dung("hiện tên phiếu", "n.ycsx" in m)
	dung("nói rõ gom mấy phiếu", "x.so_nguon > 1" in m)


# ------------------------------- v353: gộp lệnh theo món và chip nối YCSX


@ca("gộp lệnh cùng một món thành một thẻ, cộng đúng tổng")
def _():
	ds = [
		{"ten": "L1", "ma_mon": "CANELE", "ten_mon": "Bánh Canelé", "dvt": "Cái",
			"so_can": 10, "so_da": 0, "ngay_can": "2026-09-02", "ycsx": ["YCSX-1"]},
		{"ten": "L2", "ma_mon": "CANELE", "ten_mon": "Bánh Canelé", "dvt": "Cái",
			"so_can": 6, "so_da": 2, "ngay_can": "2026-08-31", "ycsx": ["YCSX-2"]},
		{"ten": "L3", "ma_mon": "TIRAMISU", "ten_mon": "Tiramisu", "dvt": "Cái",
			"so_can": 4, "so_da": 0, "ngay_can": "2026-09-01", "ycsx": ["YCSX-3"]},
	]
	ra = kh.gom_lenh_theo_mon(ds)
	la("hai thẻ", len(ra), 2)
	la("thẻ đầu là Canelé", ra[0]["ma_mon"], "CANELE")
	la("cộng đủ số cần", ra[0]["so_can"], 16.0)
	la("cộng đủ số đã làm", ra[0]["so_da"], 2.0)
	la("đếm đúng số lệnh", ra[0]["so_lenh"], 2)
	la("giữ đủ hai phiếu", ra[0]["ycsx"], ["YCSX-1", "YCSX-2"])


@ca("ngày cần của thẻ cha là ngày SỚM NHẤT trong đám con")
def _():
	# Lay ngay muon nhat la the cha bao han xa hon han that, bep hoan lai
	# roi tre mot phieu ma khong ai thay.
	ds = [
		{"ten": "L1", "ma_mon": "M", "so_can": 1, "ngay_can": "2026-09-05"},
		{"ten": "L2", "ma_mon": "M", "so_can": 1, "ngay_can": "2026-08-31"},
	]
	la("sớm nhất", kh.gom_lenh_theo_mon(ds)[0]["ngay_can"], "2026-08-31")


@ca("món chỉ có MỘT lệnh thì KHÔNG gộp")
def _():
	# Gop mot dong lai thanh mot the phai bam moi xo ra la them mot cham
	# cho khong duoc gi. Bep nhap 40-50 phieu mot ngay.
	ds = [{"ten": "L1", "ma_mon": "M", "so_can": 3}]
	ra = kh.gom_lenh_theo_mon(ds)
	la("không gộp", ra[0]["gop"], 0)
	ds.append({"ten": "L2", "ma_mon": "M", "so_can": 2})
	la("hai lệnh thì gộp", kh.gom_lenh_theo_mon(ds)[0]["gop"], 1)


@ca("lệnh thiếu mã món thì bỏ qua, không dựng thẻ rỗng")
def _():
	ra = kh.gom_lenh_theo_mon([{"ten": "L1", "ma_mon": ""}, {"ten": "L2"}])
	la("không thẻ nào", ra, [])


@ca("chip nối nói đủ phiếu YCSX, ngày cần và nơi giao")
def _():
	c = kh.chip_cua_lenh({"ycsx": ["YCSX-2026-00012"], "ngay_can": "2026-08-31",
		"noi_giao": "Kho Sales Online"})
	la("có phiếu", "YCSX-2026-00012" in c, True)
	la("ngày cần đọc kiểu Việt", "Cần 31/08" in c, True)
	la("có nơi giao", "Kho Sales Online" in c, True)


@ca("nhiều phiếu quá thì chip gọn lại, không tràn hàng")
def _():
	c = kh.chip_cua_lenh({"ycsx": ["A", "B", "C", "D", "E"]})
	la("chỉ ba phiếu đầu", c[:3], ["A", "B", "C"])
	la("nói rõ còn mấy phiếu", "và 2 phiếu nữa" in c, True)


@ca("lệnh không nối phiếu nào thì chip rỗng, không dựng chip trống")
def _():
	la("rỗng", kh.chip_cua_lenh({"ycsx": [], "ngay_can": "", "noi_giao": ""}), [])


@ca("phép gộp lệnh là PHÉP THUẦN, không chạm Frappe")
def _():
	m = _py("ke_hoach_sx.py")
	for ten in ("gom_lenh_theo_mon", "chip_cua_lenh"):
		doan = m.split("def %s(" % ten)[1].split("\ndef ")[0]
		la("%s không gọi frappe" % ten, "frappe." in doan, False)


@ca("app gộp lại theo đúng luật của Python, gộp trên mảng ĐÃ LỌC")
def _():
	# Goi san `kq.nhom` cua may chu la gom tren CA danh sach. Bep dang nhin
	# qua bo loc "qua han" ma the cha van keu "5 lenh" thi con so noi doi.
	m = _js("05-san-xuat.js")
	dung("có hàm gộp bên app", "function mfgGomMon(" in m)
	dung("gộp trên mảng đã lọc", "mfgGomMon(f)" in m)
	dung("một lệnh thì không gộp", "o.con.length > 1 ? 1 : 0" in m)


@ca("danh sách lệnh đọc MỘT vòng gọi, không hỏi ảnh riêng")
def _():
	m = _js("05-san-xuat.js")
	doan = m.split("async function scrMfgList()")[1].split("\n}")[0]
	dung("gọi ds_lenh", "ke_hoach_sx.ds_lenh" in doan)
	la("không còn tự đi hỏi Work Order", "getList('Work Order'" in doan, False)
	la("không còn vòng hỏi ảnh riêng", "fields: ['name', 'image']" in doan, False)


@ca("màn danh sách có chip trạng thái, chip bếp và chip hạn")
def _():
	m = _js("05-san-xuat.js")
	doan = m.split("async function scrMfgList()")[1].split("\n}")[0]
	for chu in ("Chưa bắt đầu", "Làm dở", "Đã xong", "Mọi bếp", "Quá hạn",
			"Cần hôm nay"):
		dung("có chip %s" % chu, chu in doan)


@ca("chip quá hạn KHÔNG tính lệnh đã xong")
def _():
	# Lenh xong roi ma con nam trong o "qua han" thi con so bao dong sai,
	# bep nhin mai thanh quen.
	m = _js("05-san-xuat.js")
	dung("có điều kiện chưa xong",
		"w.ngay_can < today() && !w.xong" in m)


@ca("nút hoàn thành nằm ngay trên hàng, khoá khi lệnh đã đủ số")
def _():
	m = _js("05-san-xuat.js")
	dung("có nút trên hàng", 'data-ok="' in m)
	dung("khoá khi không còn phải làm", "coLam(w) ? '' : ' disabled'" in m)
	dung("còn phải làm mới cho bấm",
		"!w.xong && (w.so_can - w.so_da) > 0.0001" in m)


@ca("hoàn tất đi đúng MỘT đường, màn chi tiết và nút nhanh dùng chung")
def _():
	# Hai duong cung mot viec thi som muon cung lech nhau, ma lech o day la
	# lech but toan kho.
	m = _js("05-san-xuat.js")
	dung("có hàm dùng chung", "async function mfgChayHoanTat(" in m)
	dung("màn chi tiết gọi hàm đó", "mfgChayHoanTat(d, null)" in m)
	dung("nút nhanh cũng gọi hàm đó", "mfgChayHoanTat(d, goc.cac_dvt" in m)
	# v1023: dựng phiếu qua mfgPhieuTuLenh (bao_bi_sx.phieu_tu_lenh) thay gọi thẳng ERPNext.
	la("chỉ dựng phiếu kho ở một chỗ",
		m.count("mfgPhieuTuLenh(d.name, q)"), 1)


@ca("ô nhập số lúc hoàn tất có chỗ chọn đơn vị tính")
def _():
	m = _js("05-san-xuat.js")
	# Tu v356 ham nhan them ma mon (de tra so da nho) va tieu de rieng cho
	# che do ca nhom.
	dung("nhận danh sách đơn vị",
		"function mfgSheetHoanTat(left, uom, cacDvt, maMon, tieuDe)" in m)
	dung("có ô chọn", "id=\"htDvt\"" in m)
	dung("gợi ý theo đơn vị kho", "u.dvt === dvt ? ' selected' : ''" in m)


@ca("số trả về LUÔN quy về đơn vị kho, không trả theo đơn vị bếp chọn")
def _():
	# Tra ve theo don vi bep vua chon thi moi noi goi ham nay phai tu nho
	# ma nhan lai; quen mot cho la ghi sai kho gap nghin lan.
	m = _js("05-san-xuat.js")
	dung("nhân hệ số khi trả về", "theo_lenh: r3(v(i1) * hs)" in m)
	dung("cả ô cân thực tế", "thuc_te: r3(v(i2) * hs)" in m)


@ca("đổi đơn vị thì quy đổi luôn con số đang hiện")
def _():
	m = _js("05-san-xuat.js")
	dung("quy về đơn vị kho rồi chia hệ số mới",
		"i1.value = r3(v(i1) * hs / moi)" in m)


@ca("đơn vị kho luôn có mặt trong danh sách chọn")
def _():
	# Thieu no thi o chon don vi mo ra khong co chinh don vi dang hien ben
	# canh con so, bep tuong may hong.
	m = _py("ke_hoach_sx.py")
	doan = m.split("def _dvt_cua(")[1].split("\n\n\n")[0]
	dung("chèn đơn vị gốc nếu thiếu", 'ds.insert(0, {"dvt": g, "he_so": 1.0})' in doan)


@ca("chuỗi mã mới có đủ dấu chấm cho năm, tháng và bộ đếm")
def _():
	from vagabond import ma_phieu_sx as mps

	la("lệnh sản xuất", mps.chuoi_ma("LSX"), "LSX-.YY.-.MM.-.####")
	la("kế hoạch sản xuất", mps.chuoi_ma("KHSX"), "KHSX-.YY.-.MM.-.####")
	la("rỗng thì trả rỗng", mps.chuoi_ma(""), "")


@ca("chuỗi naming_series chỉ còn là ĐƯỜNG LÙI, không còn kiểu đánh lại theo ngày")
def _():
	# Doi 06/09/2026 (#206): duoi so phai tang LIEN TUC qua ngay, ma chuoi
	# `.DD.MM.YY.-.######` thi Frappe dem theo tung ngay nen sang ngay la ve
	# 1. Chuoi dat ten nay bay gio chi la duong lui khi hook hong.
	from vagabond import ma_phieu_sx as mps

	la("lệnh sản xuất lùi về chuỗi tháng", mps.chuoi_cua("Work Order"), "LSX-.YY.-.MM.-.####")
	la("kế hoạch giữ theo tháng", mps.chuoi_cua("Production Plan"), "KHSX-.YY.-.MM.-.####")
	la("doctype lạ thì rỗng", mps.chuoi_cua("Stock Entry"), "")
	# Duong lui PHAI khac hinh dang day moi, khong thi hook hong mot luot la
	# co the de ra mot ma trung voi ma hook se cap sau nay.
	dung("đường lùi không mang khuôn ngày", ".DD.MM.YY." not in mps.chuoi_cua("Work Order"))
	# _dat_mot phải lấy chuỗi từ chuoi_cua, không gọi thẳng chuoi_ma nữa:
	# gọi thẳng là cả hai doctype lại chung một kiểu, đúng cái bẫy Codex nêu.
	m = _py("ma_phieu_sx.py")
	doan = m.split("def _dat_mot(")[1].split("\n\n\n")[0]
	dung("_dat_mot dùng chuoi_cua", "chuoi_cua(dt)" in doan)
	dung("_dat_mot không gọi thẳng chuoi_ma(", "chuoi_ma(tien_to)" not in doan)


def _dien_chuoi_frappe(chuoi, ngay, dem):
	"""Mô phỏng parse_naming_series của Frappe v16 (frappe/model/naming.py):
	tách theo dấu chấm, bỏ phần rỗng, DD/MM/YY điền từ ngày, phần bắt đầu
	bằng # là bộ đếm lấy theo TIỀN TỐ ĐÃ ĐIỀN tới đó. Đây là mô phỏng để
	kiểm hình dạng, không phải Frappe thật."""
	ten = ""
	for e in chuoi.split("."):
		if not e:
			continue
		if e.startswith("#"):
			dem[ten] = dem.get(ten, 0) + 1
			ten += ("%0" + str(len(e)) + "d") % dem[ten]
		elif e == "DD":
			ten += ngay.strftime("%d")
		elif e == "MM":
			ten += ngay.strftime("%m")
		elif e == "YY":
			ten += ngay.strftime("%y")
		elif e == "YYYY":
			ten += ngay.strftime("%Y")
		else:
			ten += e
	return ten


@ca("chứng minh chuỗi Frappe ĐÁNH LẠI theo ngày, nên mới phải tự đặt tên")
def _():
	# Ca nay khong kiem code cua minh, no kiem cai LY DO. Neu mot ngay nao
	# do Frappe doi cach dem va chuoi `.DD.MM.YY.` khong con danh lai nua
	# thi ca nay do, va nguoi doc biet ngay la co the bo phan tu dat ten.
	import datetime
	from vagabond import ma_phieu_sx as mps

	dem = {}
	c = "LSX-.DD.MM.YY.-.######"
	d6 = datetime.date(2026, 9, 6)
	la("lệnh đầu ngày 06/09", _dien_chuoi_frappe(c, d6, dem), "LSX-060926-000001")
	la("lệnh thứ hai cùng ngày", _dien_chuoi_frappe(c, d6, dem), "LSX-060926-000002")
	la("sang ngày 07/09 QUAY VỀ 1", _dien_chuoi_frappe(c, d7(), dem), "LSX-070926-000001")
	la("dòng đếm của ngày là tiền tố đã điền", dem.get("LSX-060926-"), 2)
	# KHSX khong bi keo theo, van theo thang.
	la("KHSX vẫn theo tháng", _dien_chuoi_frappe(mps.chuoi_cua("Production Plan"), d6, dem), "KHSX-26-09-0001")
	# Ma sinh ra van phai duoc chinh nha nhan dien va doc lai dung ngay.
	la("nhận là kiểu mới", mps.la_ma_kieu_moi("LSX-060926-000057", "LSX"), True)
	la("nhận là theo ngày", mps.la_ma_theo_ngay("LSX-060926-000057", "LSX"), True)
	la("kiểu tháng không phải theo ngày", mps.la_ma_theo_ngay("LSX-26-09-0001", "LSX"), False)
	la("đọc lại ngày tạo", mps.ngay_tao_trong_ma("LSX-060926-000057", "LSX"), "2026-09-06")
	la("ngày không có thật thì rỗng", mps.ngay_tao_trong_ma("LSX-320926-000001", "LSX"), "")
	la("mã kiểu tháng không đọc ra ngày", mps.ngay_tao_trong_ma("LSX-26-09-0001", "LSX"), "")


def d7():
	import datetime
	return datetime.date(2026, 9, 7)


@ca("đổi chuỗi đặt tên vẫn GIỮ mọi chuỗi cũ trong danh sách chọn")
def _():
	# 48 lệnh mang LSX-2026-xxxxx và các lệnh 30/08 tới 06/09 mang
	# LSX-26-09-xxxx đều phải mở được trên Desk: ô Select phải còn giá trị.
	from vagabond import ma_phieu_sx as mps

	cu = "LSX-.YY.-.MM.-.####\nMFG-WO-.YYYY.-\nLSX-.YYYY.-"
	ra = mps.gop_chuoi(mps.chuoi_cua("Work Order"), cu).split("\n")
	la("đường lùi theo tháng lên đầu", ra[0], "LSX-.YY.-.MM.-.####")
	la("không nhân bản dòng", ra.count("LSX-.YY.-.MM.-.####"), 1)
	la("hai chuỗi cổ còn", "MFG-WO-.YYYY.-" in ra and "LSX-.YYYY.-" in ra, True)
	la("mã theo tháng vẫn tính là kiểu mới khi đếm", mps.la_ma_kieu_moi("LSX-26-09-0001", "LSX"), True)


@ca("chuỗi cũ KHÔNG bị xoá khỏi danh sách chọn")
def _():
	# Phieu cu dang giu gia tri "MFG-WO-.YYYY.-" trong o Select. Bo no di la
	# mo phieu cu tren Desk khong luu duoc mot o nao.
	from vagabond import ma_phieu_sx as mps

	ra = mps.gop_chuoi("LSX-.YY.-.MM.-.####", "MFG-WO-.YYYY.-")
	la("mới lên đầu", ra.split("\n")[0], "LSX-.YY.-.MM.-.####")
	la("cũ vẫn còn", "MFG-WO-.YYYY.-" in ra.split("\n"), True)


@ca("gộp chuỗi hai lần không nhân bản dòng")
def _():
	from vagabond import ma_phieu_sx as mps

	moi = "LSX-.YY.-.MM.-.####"
	mot = mps.gop_chuoi(moi, "MFG-WO-.YYYY.-")
	la("chạy lại vẫn thế", mps.gop_chuoi(moi, mot), mot)


@ca("nhận ra mã kiểu cũ để ĐẾM, không đổi tên phiếu nào")
def _():
	from vagabond import ma_phieu_sx as mps

	la("mã mới", mps.la_ma_kieu_moi("LSX-26-08-0001", "LSX"), True)
	la("mã cũ", mps.la_ma_kieu_moi("MFG-WO-2026-00113", "LSX"), False)
	# Lenh san xuat truoc day DA mang chuoi `LSX-.YYYY.-`, tuc ma cu cung
	# bat dau bang "LSX-" y het ma moi. So moi tien to thi `soat_ma_cu`
	# bao khong con ma cu nao trong khi that ra con 48 lenh.
	la("mã LSX cũ theo năm", mps.la_ma_kieu_moi("LSX-2026-00113", "LSX"), False)
	m = _py("ma_phieu_sx.py")
	doan = m.split("def soat_ma_cu(")[1]
	la("không đổi tên", "rename" in doan, False)
	la("không xoá", "delete" in doan, False)


@ca("chỉ đặt chuỗi mới khi doctype thật sự đặt tên bằng naming_series")
def _():
	# ERPNext co the doi cach dat ten giua cac ban. Ghi chuoi vao mot o
	# khong ai doc toi thi ma van ra kieu cu ma minh lai tuong da xong.
	m = _py("ma_phieu_sx.py")
	dung("có kiểm autoname", 'dat_ten.startswith("naming_series")' in m)
	dung("có kiểm ô tồn tại", 'meta.get_field("naming_series")' in m)


@ca("đặt chuỗi mã hỏng KHÔNG được chặn cả lần migrate")
def _():
	m = _py("truong_tu_them.py")
	doan = m.split("ma_phieu_sx.dung()")[1].split("\n\n")[0]
	dung("có bọc except", "except Exception" in doan)


@ca("không đưa `parent=` vào frappe.get_all khi đọc bảng con")
def _():
	# Ban Frappe cua site nem thang TypeError "execute() got an unexpected
	# keyword argument 'parent'". Ban Frappe gia lap trong bo kiem thu
	# khong biet dieu do, nen ca kiem nay soi CHU chu khong chay that -
	# soi tren ban da BO chu thich khoi, khong thi no khop dung cai cau
	# giai thich cua chinh minh, y nhu ca kiem v352 da tung tu lua.
	# yeu, nhung la thu duy nhat tang khung bat duoc. Ngay 31/08/2026 loi
	# nay lam ca man Lenh san xuat tra ve 500 ngay sau khi deploy v353.
	m = re.sub(r"#.*", "", _py("ke_hoach_sx.py"))
	la("không có parent= làm đối số riêng", 'parent="Item"' in m, False)
	dung("lọc bảng con bằng parenttype", '"parenttype": "Item"' in m)


# ------------------------------- v356: năm ý anh Việt duyệt ngày 31/08/2026


@ca("đếm nguyên liệu thiếu theo TỶ LỆ CÒN LẠI, không theo cả lệnh")
def _():
	# Lenh lam duoc 8 tren 10 thi chi con can nguyen lieu cho 2. Bao thieu
	# theo so cua ca 10 la bao dong gia, bep nhin chip do mai thanh quen
	# roi bo qua ca luc thieu that.
	dong = [{"ma": "BOT", "can": 100, "kho": "K"}]
	ton = {("BOT", "K"): 25}
	la("còn cả lệnh thì thiếu", kh.thieu_cua_lenh(dong, ton, 1.0), ["BOT"])
	la("còn hai phần mười thì đủ", kh.thieu_cua_lenh(dong, ton, 0.2), [])


@ca("thiếu đọc đúng kho của TỪNG dòng nguyên liệu")
def _():
	# Hai dong cung mot ma nhung khac kho: doc nham kho la bao thieu cai
	# dang du va bao du cai dang thieu.
	dong = [{"ma": "BOT", "can": 10, "kho": "A"}, {"ma": "BOT", "can": 10, "kho": "B"}]
	ton = {("BOT", "A"): 50, ("BOT", "B"): 1}
	la("chỉ dòng kho B thiếu", kh.thieu_cua_lenh(dong, ton, 1.0), ["BOT"])
	la("đếm đúng một dòng", len(kh.thieu_cua_lenh(dong, ton, 1.0)), 1)


@ca("lệnh đã đủ số thì không soi thiếu nữa")
def _():
	dong = [{"ma": "BOT", "can": 100, "kho": "K"}]
	la("tỷ lệ 0", kh.thieu_cua_lenh(dong, {}, 0), [])
	la("tỷ lệ âm", kh.thieu_cua_lenh(dong, {}, -1), [])


@ca("dòng thiếu mã hay số 0 thì bỏ qua, không đếm nhầm")
def _():
	ton = {}
	la("mã rỗng", kh.thieu_cua_lenh([{"ma": "", "can": 5, "kho": "K"}], ton, 1.0), [])
	la("cần 0", kh.thieu_cua_lenh([{"ma": "X", "can": 0, "kho": "K"}], ton, 1.0), [])


@ca("phép đếm thiếu là PHÉP THUẦN, không chạm Frappe")
def _():
	m = _py("ke_hoach_sx.py")
	doan = m.split("def thieu_cua_lenh(")[1].split("\ndef ")[0]
	la("không gọi frappe", "frappe." in doan, False)


@ca("đọc Work Order Item vẫn lọc bằng parenttype")
def _():
	# Dung cai bay da lam chet man Lenh san xuat o v353.
	m = _py("ke_hoach_sx.py")
	doan = m.split("def _thieu_nvl(")[1].split("\n\n\n")[0]
	dung("lọc parenttype", '"parenttype": "Work Order"' in doan)
	la("không có parent= làm đối số riêng", 'parent="Work Order"' in doan, False)


@ca("mã quét bị cắt sạch khoảng trắng và tiền tố đường dẫn")
def _():
	la("khoảng trắng", kh.doc_ma_quet("  LSX-26-08-0001  "), "LSX-26-08-0001")
	la("xuống dòng", kh.doc_ma_quet("LSX-26-08-0001\r\n"), "LSX-26-08-0001")
	la("mã QR có đường dẫn", kh.doc_ma_quet("https://erp.abc.com/BATCH-001"), "BATCH-001")
	la("rỗng", kh.doc_ma_quet(None), "")


@ca("quét mã đi ba đường tra, không dừng ở đường đầu")
def _():
	m = _py("ke_hoach_sx.py")
	doan = m.split("def tim_lenh(")[1].split("\n\n\n")[0]
	dung("tra lệnh sản xuất", 'frappe.db.exists("Work Order", ma)' in doan)
	dung("tra mẻ", 'frappe.db.exists("Batch", ma)' in doan)
	dung("mẻ trỏ về lệnh", "custom_lenh_san_xuat" in doan)
	dung("tra mã vạch hàng hoá", '"Item Barcode"' in doan)


@ca("chia số cho lệnh con: rót lần lượt, phần dôi trả về riêng")
def _():
	# Cung mot luat voi `chia_so_luong` ben Python. Nhet phan doi vao mot
	# lenh bat ky la lam sai so cua phieu yeu cau ma lenh do dang neo vao.
	m = _js("05-san-xuat.js")
	dung("có hàm chia bên app", "function mfgChiaSo(" in m)
	dung("trả về cả phần dôi", "doi: conLai > 0 ? r3(conLai) : 0" in m)
	dung("rót lần lượt", "var phan = can <= conLai ? can : conLai;" in m)


@ca("hoàn thành cả nhóm hỏi số MỘT lần rồi tự chia")
def _():
	m = _js("05-san-xuat.js")
	dung("có hàm nhóm", "async function mfgHoanTatNhom(" in m)
	dung("gọi phép chia", "mfgChiaSo(conLai, q)" in m)
	dung("chỉ tính lệnh còn phải làm",
		"return !c.xong && (c.so_can - c.so_da) > 0.0001;" in m)
	dung("nhóm một lệnh thì đi đường lệnh đơn",
		"if (con.length === 1) return mfgHoanTatNhanh(" in m)


@ca("ghi sổ cả nhóm phải hiện rõ từng lệnh nhận bao nhiêu TRƯỚC khi ghi")
def _():
	# But toan kho khong sua lai duoc nen bep phai nhin thay con so truoc,
	# chu khong phai bam mot phat roi doc lai o so cai.
	m = _js("05-san-xuat.js")
	doan = m.split("async function mfgHoanTatNhom(")[1].split("\n}")[0]
	dung("có hộp xác nhận", "confirmSheet(" in doan)
	dung("liệt kê từng lệnh", "c.ten + ': ' + num(chia.phan[i])" in doan)
	dung("nói rõ không sửa lại được", "không sửa lại được" in doan)


@ca("chạy theo lô KHÔNG hỏi lại từng lệnh con, nhưng vẫn tự làm BTP tươi")
def _():
	m = _js("05-san-xuat.js")
	doan = m.split("async function mfgHoanTatMot(")[1].split("\n}\n")[0]
	dung("bỏ hộp hỏi khi chạy lô", "if (plan.length && !imLang) {" in doan)
	dung("vẫn chạy phần làm tươi", "if (plan.length) await mfgRunFresh(plan, 1);" in doan)


@ca("máy KHÔNG tự điền số cũ lên ô nhập, chỉ gợi ý bằng chip")
def _():
	# Tu dien de len thi bep go Enter theo thoi quen la ghi so sai vao but
	# toan kho, ma but toan kho khong sua lai duoc.
	m = _js("05-san-xuat.js")
	doan = m.split("function mfgSheetHoanTat(")[1].split("\n}\n")[0]
	dung("ô nhập vẫn mặc định là còn lại", "id=\"htLenh\" value=\"' + r3(left / hs)" in doan)
	dung("có chip gợi ý", "data-goi=" in doan)
	dung("bấm chip mới điền", "i1.value = x.so;" in doan)


@ca("số nhớ theo ĐƠN VỊ bếp chọn, không quy về đơn vị kho")
def _():
	# Bep nho "2 kg" chu khong nho "2000 gram".
	m = _js("05-san-xuat.js")
	dung("chia hệ số khi cất", "so: r3(soKho / (heSo || 1))" in m)
	dung("cất cả đơn vị", "dvt: dvt || ''" in m)
	dung("chỉ giữ hai số gần nhất", "ds.slice(0, 2)" in m)


@ca("bộ nhớ số không phình mãi trong localStorage")
def _():
	m = _js("05-san-xuat.js")
	dung("có chặn số món", "while (k.length > 150)" in m)


@ca("in tem cả nhóm chỉ đi đường in ngầm, thiếu QZ thì nói thẳng")
def _():
	# Duong trinh duyet mo MOT cua so cho MOT ban in, sau lenh la sau cua
	# so bung ra roi trinh duyet chan bot.
	m = _js("05-san-xuat.js")
	dung("có hàm in nhóm", "async function mfgInTemNhom(" in m)
	dung("kiểm QZ trước", "if (!inSanSang('tem')) {" in m)
	dung("nói rõ khi thiếu QZ", "chưa nối qua QZ Tray" in m)
	dung("có hàm in chờ được", "async function mfgPrintCho(" in m)


@ca("đường dẫn in tem dựng ở MỘT chỗ, hai lối in dùng chung")
def _():
	m = _js("05-san-xuat.js")
	dung("có hàm dựng đường dẫn", "function mfgTemUrl(" in m)
	la("chỉ dựng printview ở một chỗ", m.count("'/printview?doctype=Batch"), 1)


@ca("chip Thiếu nguyên liệu và bộ lọc theo nó có ở màn danh sách")
def _():
	m = _js("05-san-xuat.js")
	dung("có chip trên hàng", "Thiếu ' + w.thieu.length + ' nguyên liệu" in m)
	dung("có chip lọc", "'⚠️ Thiếu nguyên liệu'" in m)
	dung("lọc đúng", "mfg.han === 'thieu' && !(w.thieu && w.thieu.length)" in m)


@ca("nút của thẻ cha bắt TRƯỚC nút xổ thẻ")
def _():
	# Bat sau thi bam ✓ chi lam the xo ra chu khong ghi so gi ca.
	m = _js("05-san-xuat.js")
	doan = m.split("async function scrMfgList()")[1].split("\n}")[0]
	la("gok đứng trước data-g",
		doan.index("[data-gok]") < doan.index("e.target.closest('[data-g]')"), True)
	la("gin đứng trước data-g",
		doan.index("[data-gin]") < doan.index("e.target.closest('[data-g]')"), True)


@ca("quét ra món thì mở hết bộ lọc trạng thái ra")
def _():
	# Mon vua quet co the dang o tab khac; loc xong van trong tron thi bep
	# tuong may hong.
	m = _js("05-san-xuat.js")
	dung("đặt lại tab", "mfg.tab = 'all'; mfg.han = '';" in m)
	dung("có chip bỏ lọc món", "data-xmon=" in m)
