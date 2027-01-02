"""v1403 ca TÍCH HỢP: bản vá áp chuẩn bảo quản lên món giả trên ERPNext thật, món người đã chọn giữ nguyên.

Luật #592: chỉ truyền mã do ca dựng, không đọc ghi món thật."""
import frappe

from vagabond import an_toan_mon as at
from vagabond.khung.kiem_that import nen
from vagabond.khung.kiem_that.nen import ca, dung, la
from vagabond.khung.kiem_that.thu_an_toan_mon_928 import _bom
from vagabond.khung.kiem_that.thu_de_xuat_cong_thuc_656 import _uom
from vagabond.khung.kiem_that.thu_goi_y_nguyen_lieu_916 import _ma, _nhom


@ca("v1403 thật: bản vá ghi chuẩn cho bánh chưa khai, giữ phần người chọn, đổi công thức thì soát lại, chạy lại không ghi")
def _ap():
	from vagabond.patches import v1403_chuan_bao_quan as vp

	if not at._co_o(at.O_AN_TOAN):
		dung("ô an toàn trên Món đã dựng sau cập nhật", False)
		return
	_uom("Gram")
	tag = nen.chu_thu(5).upper()
	nl = _nhom("Nguyên vật liệu Thô", la_nhom=1)
	nhom_nl = _nhom("KT1403 " + tag, nl) if frappe.db.get_value("Item Group", nl, "is_group") else nl
	lanh = _nhom("Bánh lạnh")
	sua = _ma("KT1403-SUA-" + tag, "Sữa tươi thử %s" % tag, nhom_nl)
	rum = _ma("KT1403-RUM-" + tag, "Rượu rum thử %s" % tag, nhom_nl)
	a, b, c = [_ma("KT1403-%s-%s" % (k, tag), "Bánh kem thử %s %s" % (k, tag), lanh) for k in "ABC"]
	for m in (a, b, c):
		frappe.db.set_value("Item", m, "is_sales_item", 1)
	_bom(a, [sua, rum])
	frappe.db.set_value("Item", sua, at.O_NL, "sua")
	frappe.db.set_value("Item", rum, at.O_NL, "khong")
	at.ghi_mon(b, {"moc": "ra_lo", "bao_quan": "phong", "chang": {"chinh": 12}})
	la("ghi đúng hai món chưa khai", vp.execute([a, b, c]), 2)
	ta = at.doc_mon(a)
	la("bánh lạnh theo chuẩn", (ta["tt"]["bao_quan"], ta["tt"]["moc"], ta["tt"]["chang"]["chinh"], ta["tt"].get("chuan")), ("mat", "hoan_thien", 72, 1))
	la("gọi theo nhóm size vẫn đủ sữa", "Sữa" in at.chu_cua(list(at.doc_nhieu([a, c]).values()))["di_ung"], True)
	dung("khách đọc sữa và lời dặn rượu", "Sữa" in at.chu_cho_khach(a)["di_ung"] and at.CAU_RUOU in at.chu_cho_khach(a)["di_ung"])
	la("món người chọn giữ nguyên", (at.doc_mon(b)["tt"]["bao_quan"], at.doc_mon(b)["tt"]["chang"]["chinh"]), ("phong", 12))
	la("chưa có công thức thì nhận dư", at.doc_mon(c)["tt"]["co_xn"], ["gluten", "trung", "sua"])
	la("không còn đòi Bếp", at.thieu_cho_khach(at.doc_mon(c)["tt"], at.doc_mon(c)["di_ung"]), [])
	la("chạy lại không ghi", vp.execute([a, b, c]), 0)
	rieng = {m: at.doc_mon(m) for m in (a, b, c)}
	la("đọc một lượt giống đọc từng món", at.doc_nhieu([a, b, c]), rieng)
	so = []
	goc = frappe.db.sql
	try:
		frappe.db.sql = lambda *x, **k: (so.append(1), goc(*x, **k))[1]
		at.doc_nhieu([a])
		mot = len(so)
		at.doc_nhieu([a, b, c])
	finally:
		frappe.db.sql = goc
	dung("ba món không tốn câu hỏi gấp ba (%s, %s)" % (mot, len(so) - mot), len(so) - mot <= mot + 2)
	_bom(c, [sua])
	la("có công thức thì soát lại", vp.execute([a, b, c]), 1)
	la("hết phần nhận dư", at.doc_mon(c)["tt"].get("co_xn"), None)
	at.ghi_mon(a, dict(at.doc_mon(a)["tt"]), nguoi=1)
	la("lưu mà không đổi thì vẫn theo chuẩn", at.doc_mon(a)["tt"].get("chuan"), 1)
	tt = at.doc_mon(a)["tt"]
	at.ghi_mon(a, dict(tt, bao_quan="phong", chang=dict(tt["chang"], chinh=6)), nguoi=1)
	la("người chọn lại sau thì chuẩn không đụng", (vp.execute([a]), at.doc_mon(a)["tt"]["chang"]["chinh"]), (0, 6))


@ca("v1403 thật: phiếu món mới nhiều size: mọi mã đều nhận chất dị ứng ở thành phần; ô giờ cũ trên Món giữ nguyên (Codex #1481)")
def _nhieu_size():
	from vagabond import chuan_bao_quan as C

	tag = nen.chu_thu(5).upper()
	lanh = _nhom("Bánh lạnh")
	a, b, c = [_ma("KT1403-%s-%s" % (k, tag), "Bánh kem thử %s %s" % (k, tag), lanh) for k in ("S1", "S2", "CU")]
	for m in (a, b, c):
		frappe.db.set_value("Item", m, "is_sales_item", 1)
	p = frappe.get_doc({"doctype": "Vagabond De Xuat Mon", "name": "KT1403-" + tag, "ten_mon": "Bánh kem thử " + tag,
		"ma_mon": a, "thanh_phan": "Walnut biscuit, cream", "di_ung": "dau_phong", "han_gio": 36, "bao_quan": "dong"})
	p.db_insert()
	for i, m in enumerate((a, b), 1):
		frappe.get_doc({"doctype": "Vagabond De Xuat Mon Size", "name": frappe.generate_hash(length=10), "parent": p.name,
			"parenttype": "Vagabond De Xuat Mon", "parentfield": "cac_size", "idx": i, "ma_mon": m}).db_insert()
	co_gio = at._co_o(at.O_GIO)
	if co_gio:
		frappe.db.set_value("Item", c, at.O_GIO, 12)
	la("ghi hai mã của phiếu", C.ap([a, b, c] if co_gio else [a, b]), 2)
	for m in (a, b):
		tt = at.doc_mon(m)["tt"]
		dung("mã %s có óc chó và nhóm người đề xuất khai" % m, {"oc_cho", "dau_phong"} <= set(tt["co_xn"]))
		la("mã %s lấy hạn ngắn hơn, cách giữ lạnh hơn trên phiếu" % m, (tt["chang"]["chinh"], tt["bao_quan"]), (36, "dong"))
	if co_gio:
		la("ô giờ cũ giữ 12", at.doc_mon(c)["tt"]["chang"]["chinh"], 12)
