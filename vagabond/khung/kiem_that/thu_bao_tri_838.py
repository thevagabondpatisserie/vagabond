"""v838 ca TÍCH HỢP cho sổ Thiết bị và bảo trì (vagabond/bao_tri.py) và bản vá v838_tin_bao_tri.

Ca chạy hai doctype mới trên ERPNext thật: khai máy, Báo hỏng, Đã sửa (bấm hai lần), Vệ sinh,
Desk ghi tay bị chặn, Việc cần làm và nhắc Zalo chỉ trên máy của ca (truyền ten_may, luật #592).
Điểm làm là điểm GIẢ (vá _diem), ảnh giả (vá _kiem_anh_co), tin Zalo chỉ ghi lại lời gọi, không
gửi. Bản vá gọi thật execute() trên ba nhóm Zalo GIẢ, nhóm thật giữ nguyên. Mọi thứ lùi về
điểm lưu, xem nen.py. Không chạm sổ cái, kho, hoá đơn.
"""

import datetime
from unittest.mock import patch

import frappe
from frappe.utils import add_days, nowdate

from vagabond.khung.kiem_that.nen import ca, dung, la

DIEM = {"KIEM838": "Điểm kiểm 838"}


def bo_phan_ca():
	"""v889: bộ phận dùng máy là Department của Nhân sự (Link). Ca dựng ba bộ phận GIẢ, tên đặt để
	nhóm Zalo đoán theo tên ra đúng Bán hàng, Bếp, Kho; lùi theo điểm lưu của ca."""
	import uuid

	cty = frappe.defaults.get_global_default("company") or frappe.get_all("Company", pluck="name", limit=1)[0]
	goc = (frappe.get_all("Department", filters={"is_group": 1}, order_by="lft asc", pluck="name", limit=1) or ["All Departments"])[0]
	tag = uuid.uuid4().hex[:4].upper()
	ra = {}
	for k, ten in (("quay", "Quầy kiểm %s" % tag), ("bep", "Bếp kiểm %s" % tag), ("kho", "Kho kiểm %s" % tag)):
		d = frappe.get_doc({"doctype": "Department", "department_name": ten, "company": cty, "parent_department": goc, "is_group": 0})
		d.insert(ignore_permissions=True)
		ra[k] = d.name
	return ra


@ca("v838 thật: bản vá execute() tích 5 tin bảo trì theo mốc cho nhóm giả (cả nhóm mã gom), nhóm không mốc giữ nguyên, chạy lại không đổi; nhóm thật không bị đụng")
def _ban_va_838():
	from vagabond.patches import v838_tin_bao_tri as vt

	that = {r.name: r.tin_nhan for r in frappe.get_all("Vagabond Kenh Zalo",
		filters={"parenttype": "Vagabond Settings", "parentfield": "zalo_nhom"}, fields=["name", "tin_nhan"], limit_page_length=0)}
	ten = []
	for i, tn in enumerate(("kho_ton_am, kho_nhan_thieu_ton", "bh_weborder_moi", "bgd_kiem_ke_qua_han, bep_ycsx_moi", "kt_kiem_ke_lech",
			"v11_kho, c5_kho")):
		d = frappe.get_doc(dict(doctype="Vagabond Kenh Zalo", parent="Vagabond Settings", parenttype="Vagabond Settings",
			parentfield="zalo_nhom", idx=900 + i, ten_nhom="Nhóm kiểm 838 số %d" % i, tin_nhan=tn, bat=0))
		d.name = "KIEM838-" + frappe.generate_hash(length=8)
		d.db_insert()
		ten.append(d.name)
	goc = frappe.get_all

	def chi_nhom_ca(dt, *a, **k):
		if dt == "Vagabond Kenh Zalo":
			k = dict(k, filters=dict(k.get("filters") or {}, name=["in", ten]))
		return goc(dt, *a, **k)

	with patch.object(frappe, "get_all", side_effect=chi_nhom_ca):
		dung("lần đầu đổi nhóm", (vt.execute() or 0) >= 1)
		la("chạy lại không đổi", vt.execute() or 0, 0)
	doc = {n: frappe.db.get_value("Vagabond Kenh Zalo", n, "tin_nhan") for n in ten}
	la("nhóm Kho nhận tin sáng và tin máy hỏng", doc[ten[0]], "kho_ton_am, kho_nhan_thieu_ton, kho_bao_tri_sang, kho_bao_tri")
	la("nhóm quầy nhận tin máy cửa hàng", doc[ten[1]], "bh_weborder_moi, bh_bao_tri")
	la("nhóm giám đốc, bếp nhận đúng tin", doc[ten[2]], "bgd_kiem_ke_qua_han, bep_ycsx_moi, bep_bao_tri, bgd_bao_tri_qua_han")
	la("nhóm không mốc giữ nguyên", doc[ten[3]], "kt_kiem_ke_lech")
	la("nhóm đã đổi mã gom: tích mã gom C7, tin sáng đã có trong V11", doc[ten[4]], "v11_kho, c5_kho, c7_kho")
	sau = {r.name: r.tin_nhan for r in frappe.get_all("Vagabond Kenh Zalo",
		filters={"parenttype": "Vagabond Settings", "parentfield": "zalo_nhom", "name": ["not in", ten]},
		fields=["name", "tin_nhan"], limit_page_length=0)}
	dung("nhóm thật giữ nguyên", sau == that)


@ca("v838 thật: khai máy, Báo hỏng báo Kho và quầy, Đã sửa bấm hai lần chỉ một dòng, Đã sửa máy không hỏng bị chặn, Vệ sinh tính hạn mới, Desk ghi tay bị chặn; máy thật giữ nguyên")
def _luong_may():
	from vagabond import bao_tri as bt

	may_that = sorted(frappe.get_all(bt.DT_MAY, pluck="name", limit_page_length=0))
	ghi_that = frappe.db.count(bt.DT_GHI)
	tin = []

	def ghi_tin(loai, chu_de, tieu, dong, link=None, khoa=None, nguon=None, ma_tin=None, **k):
		tin.append((ma_tin, khoa))

	hn = nowdate()
	bp = bo_phan_ca()
	with patch.object(bt, "_diem", return_value=DIEM), patch.object(bt, "_kiem_anh_co", return_value=None), \
			patch("vagabond.kenh_zalo.bao_hoac_ghi_loi", side_effect=ghi_tin):
		a = bt.luu_may(du_lieu={"ten_may": "Tủ đông kiểm 838", "loai": "Tủ đông", "diem": "KIEM838", "bo_phan_dung": bp["quay"],
			"chu_ky_ngay": "", "lan_ve_sinh_truoc": add_days(hn, -40)})
		la("máy mới: chu kỳ mặc định tủ đông 30, quá hạn 10 ngày", (a["chu_ky_ngay"], a["tt"], a["con_ngay"], a["ten_diem"]),
			(30, bt.TT_QUA_HAN, -10, "Điểm kiểm 838"))
		b = bt.luu_may(du_lieu={"ten_may": "Máy lạnh kiểm 838", "loai": "Máy lạnh", "diem": "KIEM838", "bo_phan_dung": bp["bep"],
			"chu_ky_ngay": 0})
		la("chu kỳ 0 giữ 0: không nhắc lịch", (b["chu_ky_ngay"], b["tt"]), (0, bt.TT_KHONG_NHAC))
		ten = [a["name"], b["name"]]

		r = bt.ghi(a["name"], "Báo hỏng", {"loi": ["Không lạnh"], "ghi_chu": "nhiệt kế giả 12 độ"})
		la("báo hỏng: máy đang hỏng", r["tt"], bt.TT_HONG)
		la("tin báo hỏng tới Kho và quầy, mỗi nơi một khoá", sorted(m for m, _k in tin), ["bh_bao_tri", "kho_bao_tri"])
		dung("khoá báo hỏng khác nhau", len(set(k for _m, k in tin)) == 2)

		r1 = bt.ghi(a["name"], "Đã sửa", {"so_tien": 0, "ghi_chu": "bảo hành"})
		r2 = bt.ghi(a["name"], "Đã sửa", {"so_tien": 0, "ghi_chu": "bảo hành"})
		la("Đã sửa: hết hỏng, bấm lần hai trả cùng kết quả", (r1["tt"], r2["tt"]), (bt.TT_QUA_HAN, bt.TT_QUA_HAN))
		la("bấm hai lần chỉ một dòng Đã sửa", frappe.db.count(bt.DT_GHI, {"thiet_bi": a["name"], "loai_ghi": "Đã sửa"}), 1)
		la("tiền 0 lưu là 0", frappe.db.get_value(bt.DT_GHI, {"thiet_bi": a["name"], "loai_ghi": "Đã sửa"}, "so_tien"), 0)

		loi = ""
		try:
			bt.ghi(b["name"], "Đã sửa", {})
		except frappe.ValidationError as e:
			loi = str(e)
		dung("Đã sửa máy không hỏng bị chặn", "không có báo hỏng" in loi)

		r = bt.ghi(a["name"], "Vệ sinh", {"anh_truoc": "/files/kiem838-truoc.jpg", "anh_sau": "/files/kiem838-sau.jpg"})
		la("vệ sinh hôm nay: hạn mới sau 30 ngày, đúng hạn", (r["tt"], r["han"], r["moc"]),
			(bt.TT_DUNG, str(add_days(hn, 30)), str(hn)))

		loi = ""
		try:
			frappe.get_doc({"doctype": bt.DT_MAY, "ten_may": "Ghi tay Desk", "loai": "Khác", "diem": "KIEM838",
				"bo_phan_dung": bp["kho"]}).insert(ignore_permissions=True)
		except frappe.ValidationError as e:
			loi = str(e)
		dung("Desk ghi tay bị chặn", "chỉ ghi trên app" in loi)
		la("danh sách rỗng là không máy nào", bt.tinh_ca_so(ten_may=[]), [])
		la("chi tiết: chi phí năm đếm lần Đã sửa", (bt.chi_tiet(a["name"])["lan_sua_nam"]), 1)

	la("máy thật giữ nguyên", sorted(x for x in frappe.get_all(bt.DT_MAY, pluck="name", limit_page_length=0) if x not in ten), may_that)
	la("nhật ký thật giữ nguyên", frappe.db.count(bt.DT_GHI, {"thiet_bi": ["not in", ten]}), ghi_that)


@ca("v838 thật: Việc cần làm và nhắc chỉ khi công tắc bật; tin sáng một lần, quá 3 ngày lên giám đốc và nhóm bếp, chạy lại không nhắc lại; chỉ máy của ca")
def _nhac():
	from vagabond import bao_tri as bt
	from vagabond import viec_tu_dong as vtd

	tin, da = [], set()

	def ghi_tin(loai, chu_de, tieu, dong, link=None, khoa=None, nguon=None, ma_tin=None, **k):
		tin.append(ma_tin)

	hn = nowdate()
	bp = bo_phan_ca()
	with patch.object(bt, "_diem", return_value=DIEM), patch.object(bt, "_kiem_anh_co", return_value=None), \
			patch("vagabond.kenh_zalo.bao_hoac_ghi_loi", side_effect=ghi_tin), \
			patch.object(vtd, "_chua_bao", side_effect=lambda k: k not in da), \
			patch.object(vtd, "_da_bao", side_effect=lambda k: da.add(k)), \
			patch.object(vtd, "den_gio", return_value=True):
		a = bt.luu_may(du_lieu={"ten_may": "Tủ mát kiểm 838", "loai": "Tủ mát", "diem": "KIEM838", "bo_phan_dung": bp["bep"],
			"lan_ve_sinh_truoc": add_days(hn, -35)})
		b = bt.luu_may(du_lieu={"ten_may": "Tủ đông kiểm 838 B", "loai": "Tủ đông", "diem": "KIEM838", "bo_phan_dung": bp["kho"],
			"lan_ve_sinh_truoc": hn})
		ten = [a["name"], b["name"]]
		with patch.object(bt, "cong_tac_bat", return_value=(False, {})):
			la("tắt: không dòng Việc cần làm", bt.viec({"Stock User"}, ten_may=ten), [])
		with patch.object(bt, "cong_tac_bat", return_value=(True, {})):
			v = bt.viec({"Stock User"}, ten_may=ten)
		la("bật: chỉ máy quá hạn có dòng", [(x["ma"], x.get("tieu_de")) for x in v], [(a["name"], "Tủ mát kiểm 838")])
		c = {"gio": "06:00", "han": "24", "han2": "72"}
		bt.lam_nhac(c, datetime.datetime.combine(datetime.date.fromisoformat(str(hn)), datetime.time(6, 5)), ten_may=ten)
		la("lượt đầu: tin sáng Kho, giám đốc, nhóm bếp", sorted(tin), ["bep_bao_tri", "bgd_bao_tri_qua_han", "kho_bao_tri_sang"])
		bt.lam_nhac(c, datetime.datetime.combine(datetime.date.fromisoformat(str(hn)), datetime.time(6, 20)), ten_may=ten)
		la("lượt sau không nhắc lại", len(tin), 3)
