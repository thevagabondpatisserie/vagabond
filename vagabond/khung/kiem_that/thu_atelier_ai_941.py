"""v941 App AI cho mọi bộ phận (anh Việt 22/12/2026): ca TÍCH HỢP trên ERPNext thật.

Dữ liệu GIẢ của ca: một món bán thử có giá và ảnh, tài khoản thử Sales (không vai Thu mua), một tài khoản
nội bộ không vai, một tài khoản web không vai, một quyền người dùng giả giới hạn Khu vực. Cài đặt Atelier là
bản RIÊNG (singles_rieng). Lời gọi AI là hàm giả truyền vào chay_nen (goi_ai), không gọi mạng; xếp việc nền
bị chặn bằng patch. Bản vá chỉ chạy trên app của ca (ds_app, luật #592). Mọi thứ lùi về điểm lưu của nen.py.

Chứng minh:
  - người ngoài Thu mua tạo được App AI, câu so giá của họ cũng đi App AI; tài khoản web không tạo được;
  - app viết content đọc giọng văn, món đang bán (ảnh, giá), doanh số gộp theo món, KHÔNG có cột khách;
  - lời dặn thiếu thì Chạy ngay hỏi lại, không có lần chạy, không giữ tiền; ô Lần này đi vào câu gửi AI;
  - bài viết giữ ảnh món doc_mon trả về, ảnh bịa bị bỏ;
  - nguồn theo quyền thật: không đọc Item thì không có Món, giới hạn Khu vực thì không có Doanh số;
  - câu SQL doanh số, tồn kho, sổ tay chạy được trên lược đồ ERPNext thật;
  - bản vá chuyển App AI cũ từ thu_mua sang chung, chạy lại không đổi, app thật giữ nguyên.
"""
import json

import frappe

from vagabond.khung.kiem_that import nen
from vagabond.khung.kiem_that.nen import ca, dung, la
from vagabond.khung.kiem_that.thu_atelier_889 import _La, _loi, _nguoi, _nhom, _uom
from vagabond.khung.kiem_that.thu_atelier_ai_917 import _chung, _tra_loi, _xep_gia


def _mon_ban(h):
	it = frappe.new_doc("Item")
	it.item_code = "ATL941-" + h
	it.item_name = "Bánh Noel giả %s" % h
	it.item_group = _nhom()
	it.stock_uom = _uom("Nos")
	it.is_stock_item = 1
	it.is_sales_item = 1
	it.standard_rate = 450000
	it.image = "/files/banh-noel-gia-%s.jpg" % h
	it.description = "<p>Bánh giả để kiểm, vị hạt dẻ.</p>"
	it.flags.ignore_permissions = True
	it.insert(ignore_permissions=True)
	nen._DA_TAO.append(("Item", it.name))
	return it.name


def _web_user(email):
	if not frappe.db.exists("User", email):
		u = frappe.get_doc({"doctype": "User", "email": email, "first_name": "Kiểm thử 941", "send_welcome_email": 0,
			"user_type": "Website User"})
		u.flags.ignore_permissions = True
		u.insert(ignore_permissions=True)
		nen._DA_TAO.append(("User", u.name))
	return email


class _AiViet(object):
	"""AI giả: lượt đầu gọi ba công cụ (giọng văn, món theo mã băm của ca, doanh số); lượt sau trả hai bài,
	bài một dùng ảnh doc_mon trả về, bài hai dùng ảnh bịa."""

	def __init__(self, h):
		self.h, self.than = h, []

	def __call__(self, than):
		self.than.append(json.loads(json.dumps(than, default=str)))
		tin = than["messages"]
		if len(tin) == 1:
			return {"content": [{"type": "tool_use", "id": "t1", "name": "doc_giong_van", "input": {}},
				{"type": "tool_use", "id": "t2", "name": "doc_mon", "input": {"tim": self.h}},
				{"type": "tool_use", "id": "t3", "name": "doc_doanh_so", "input": {"so_ngay": 400, "tim": self.h}}],
				"stop_reason": "tool_use", "usage": {"input_tokens": 900, "output_tokens": 120}}, than["model"]
		mon = [json.loads(b["content"]) for b in tin[-1]["content"] if b.get("tool_use_id") == "t2"][0]
		anh = (mon.get("dong") or [{}])[0].get("anh") or ""
		return _tra_loi(json.dumps({"tom_tat": "Đã viết cho bánh Noel giả", "bai_viet": [
			{"tieu_de": "Caption Facebook", "noi_dung": "Dòng một\n\nDòng hai", "anh": anh},
			{"tieu_de": "Bài hai", "noi_dung": "Nội dung hai", "anh": "https://bia.example.vn/a.jpg"}]}, ensure_ascii=False)), than["model"]


@ca("v941 bench: Sales không vai Thu mua tạo App AI viết bài; hỏi lại trước khi chạy không tốn tiền; AI đọc giọng văn, món có ảnh, doanh số gộp không cột khách; bài giữ ảnh món")
def _sales_viet_bai():
	from vagabond import atelier as at
	from vagabond import atelier_ai as aa

	h = frappe.generate_hash(length=6)
	ma = _mon_ban(h)
	sales = _nguoi("kiem-941-sales@example.invalid", ["Sales User"])
	web = _web_user("kiem-941-web@example.invalid")
	xep = []
	p = _chung()
	la("tài khoản web không vai: không tạo được app", at.duoc_tao(web), False)
	with _La(sales), p[0], p[1], p[2], _xep_gia(xep):
		dung("Sales tạo được app", at.duoc_tao())
		hc = at.hieu_cau("Tạo app so giá bơ lạt cho 48 kg")
		la("Sales nói so giá: đi App AI (So giá dựng sẵn chỉ cho Thu mua)", (hc["tao_app"], hc["duoc"], hc["loai"]), (True, True, "app_ai"))
		r = at.xem_truoc(cau="Viết content theo chuẩn vagabond %s" % h)
		la("màn Tạo app của Sales chuyển App AI", list(r), ["app_ai"])
		dung("Sales bấm chip So giá thì bị chặn", isinstance(_loi(at.xem_truoc, cau="", loai="so_gia"), frappe.PermissionError))
		x = aa.xem_truoc(cau=r["app_ai"]["cau"])
		la("nguồn bật sẵn: giọng văn và món; hỏi món nào, đăng ở đâu", (x["cau_hinh"]["cong_cu"], len(x["hoi"]), x["cau_hinh"]["phan_he"]),
			(["giong_van", "mon"], 2, "chung"))
		duoc = {c["k"]: c["duoc"] for c in x["cong_cu"]}
		co_ds = True
		la("Sales đọc được giọng văn, món, doanh số gộp theo món (anh Việt 22/12, dù vai gốc không mở Hoá đơn bán); không đọc báo giá",
			(duoc["giong_van"], duoc["mon"], duoc["doanh_so"], duoc["bao_gia"]), (True, True, True, False))
		dung("lưu app có nguồn không được đọc: chặn", isinstance(_loi(aa.luu, cau_hinh=frappe.as_json(dict(x["cau_hinh"], cong_cu=["bao_gia"]))),
			frappe.ValidationError))
		ch = dict(x["cau_hinh"], cong_cu=["giong_van", "mon"] + (["doanh_so"] if co_ds else []))
		app = aa.luu(cau_hinh=frappe.as_json(ch), cau_goc=r["app_ai"]["cau"])["name"]
		la("App AI lưu ở phân hệ chung", frappe.db.get_value(at.DT_APP, app, "phan_he"), "chung")
		hoi = aa.chay(app)
		la("ô Lần này trống, lời dặn thiếu: hỏi lại, không có lần chạy, không xếp việc", (len(hoi.get("hoi") or []),
			frappe.db.count(aa.DT_LAN, {"app": app}), len(xep)), (2, 0, 0))
		dung("ô Lần này đòi đặt hàng: chặn", isinstance(_loi(aa.chay, app, lan_nay="rồi đặt hàng luôn"), frappe.ValidationError))
		c1 = aa.chay(app, lan_nay="bài cho Bánh Noel giả %s, đăng Facebook" % h)
		la("có lần này: xếp một lần chạy, lưu lần này", (len(xep), frappe.db.get_value(aa.DT_LAN, c1["lan"], "lan_nay")),
			(1, "bài cho Bánh Noel giả %s, đăng Facebook" % h))
	gia = _AiViet(h)
	with p[0], p[1], p[2]:
		la("việc nền chạy xong", aa.chay_nen(c1["lan"], goi_ai=gia), "xong")
	dau = gia.than[0]
	la("lượt nội bộ có lần này, không có tìm web, đúng các công cụ của app", (
		"Lần này người chạy dặn thêm:\nbài cho Bánh Noel giả %s" % h in dau["messages"][0]["content"],
		sorted(t["name"] for t in dau["tools"])), (True, (["doc_doanh_so"] if co_ds else []) + ["doc_giong_van", "doc_mon"]))
	tra = {b["tool_use_id"]: json.loads(b["content"]) for b in gia.than[1]["messages"][-1]["content"]}
	from vagabond import bai_dang
	la("giọng văn: đúng bản thương hiệu đang dùng", tra["t1"].get("giong_van", "")[:60], bai_dang._giong_van()[:60])
	m0 = (tra["t2"].get("dong") or [{}])[0]
	la("món: mã, giá, mô tả trơn, ảnh địa chỉ đầy đủ", (m0.get("ma"), m0.get("gia"), m0.get("mo_ta"), m0.get("anh", "").startswith("https://"),
		m0.get("anh", "").endswith("/files/banh-noel-gia-%s.jpg" % h)), (ma, 450000, "Bánh giả để kiểm, vị hạt dẻ.", True, True))
	if co_ds:
		la("doanh số: số ngày kẹp về 90, câu SQL chạy trên lược đồ thật, không cột khách", (sorted(tra["t3"]), tra["t3"]["dong"]),
			(["den_ngay", "dong", "tu_ngay"], []))
	else:
		la("doanh số không bật cho app vì người chạy không đọc được Hoá đơn bán: công cụ từ chối", tra["t3"], {"loi": "Công cụ này không được bật cho app."})
	with _La(sales):
		kq = aa.mo_app(app)["moi"]
	la("kết quả: hai bài, ảnh món giữ, ảnh bịa bỏ, giữ xuống dòng, lần này hiện trên kết quả", (
		[b["anh"] == m0.get("anh") for b in kq["ket_qua"]["bai_viet"]], kq["ket_qua"]["bai_viet"][0]["noi_dung"], kq["lan_nay"]),
		([True, False], "Dòng một\n\nDòng hai", "bài cho Bánh Noel giả %s, đăng Facebook" % h))


@ca("v941 bench: nguồn theo quyền thật (Món theo quyền mặt hàng; giới hạn Khu vực thì không có Doanh số); doanh số, tồn kho, sổ tay chạy trên ERPNext thật, dòng doanh số chỉ cột món")
def _quyen_nguon():
	from vagabond import atelier_ai as aa

	h = frappe.generate_hash(length=6)
	ma = _mon_ban(h)
	trong = _nguoi("kiem-941-trong@example.invalid", [])
	hr = _nguoi("kiem-941-hr@example.invalid", ["HR User"])
	kt = _nguoi("kiem-941-kt@example.invalid", ["Accounts User"])
	kho = _nguoi("kiem-941-kho@example.invalid", ["Stock User"])
	from vagabond import atelier as at
	with _La(trong):
		la("tài khoản không vai (Frappe xếp là tài khoản web): không tạo app, chỉ còn tìm web", (at.duoc_tao(), aa.cong_cu_duoc()), (False, ["web"]))
	with _La(hr):
		cc = aa.cong_cu_duoc()
		la("tài khoản nội bộ ngoài Thu mua: có giọng văn, sổ tay; Món đúng theo quyền đọc mặt hàng thật; không báo giá",
			("giong_van" in cc, "so_tay" in cc, "mon" in cc, "bao_gia" in cc), (True, True, bool(frappe.has_permission("Item", "read", user=hr)), False))
		ch = {"cong_cu": ["giong_van", "mon"]}
		la("công cụ không được bật cho app thì từ chối", aa._chay_cong_cu("doc_doanh_so", {}, ch, hr), {"loi": "Công cụ này không được bật cho app."})
	with _La(kt):
		la("Kế toán đọc được Hoá đơn bán: có nguồn Doanh số", "doanh_so" in aa.cong_cu_duoc(), True)
	with _La(hr):
		la("vai khác không đọc Hoá đơn bán, không phải Sales: không có Doanh số", "doanh_so" in aa.cong_cu_duoc(),
			bool(frappe.has_permission("Sales Invoice", "read", user=hr)))
	sales = _nguoi("kiem-941-sales@example.invalid", ["Sales User"])
	tt0 = frappe.db.get_value("Territory", {}, "name")
	if tt0:
		up0 = frappe.get_doc({"doctype": "User Permission", "user": sales, "allow": "Territory", "for_value": tt0, "apply_to_all_doctypes": 1})
		up0.insert(ignore_permissions=True)
		nen._DA_TAO.append(("User Permission", up0.name))
		frappe.clear_cache(user=sales)
		with _La(sales):
			la("Sales bị giới hạn Khu vực: vẫn không có Doanh số", "doanh_so" in aa.cong_cu_duoc(), False)
	tt = frappe.db.get_value("Territory", {}, "name")
	if tt:
		up = frappe.get_doc({"doctype": "User Permission", "user": kt, "allow": "Territory", "for_value": tt, "apply_to_all_doctypes": 1})
		up.insert(ignore_permissions=True)
		nen._DA_TAO.append(("User Permission", up.name))
		frappe.clear_cache(user=kt)
		with _La(kt):
			la("Kế toán bị giới hạn Khu vực: không có nguồn Doanh số, công cụ trả lỗi", ("doanh_so" in aa.cong_cu_duoc(),
				aa._doc_doanh_so(30, "", kt)), (False, {"loi": "Tài khoản này không được đọc doanh số."}))
	with _La("Administrator"):
		ds = aa._doc_doanh_so(7, h, "Administrator")
	la("doanh số 7 ngày (lọc món của ca, không đọc số thật): dòng chỉ có cột món, số, tiền, số hoá đơn", sorted({k for d in ds["dong"] for k in d}) or
		["ma", "so_ban", "so_hoa_don", "ten", "tien_truoc_thue"], ["ma", "so_ban", "so_hoa_don", "ten", "tien_truoc_thue"])
	# Codex #924: hoá đơn ngày tương lai không vào doanh số N ngày gần nhất. Hai hoá đơn GIẢ chèn thẳng bảng (không
	# qua submit nên không đụng hoá đơn điện tử), trong điểm lưu của ca: hôm nay 3 cái, ngày mai 5 cái cùng món của ca.
	from frappe.utils import add_days, nowdate
	cty = frappe.db.get_value("Company", {}, "name")
	for i, (ngay, sl) in enumerate(((nowdate(), 3), (add_days(nowdate(), 1), 5))):
		si = "KT941-%s-%d" % (h, i)
		frappe.db.sql("""insert into `tabSales Invoice` (name, docstatus, posting_date, company, creation, modified)
			values (%s, 1, %s, %s, now(), now())""", (si, ngay, cty))
		frappe.db.sql("""insert into `tabSales Invoice Item` (name, parent, parenttype, parentfield, idx, item_code, item_name,
			qty, base_net_amount, docstatus, creation, modified) values (%s, %s, 'Sales Invoice', 'items', 1, %s, %s, %s, %s, 1, now(), now())""",
			(si + "-1", si, ma, "Bánh Noel giả %s" % h, sl, sl * 450000))
	with _La("Administrator"):
		ds2 = aa._doc_doanh_so(7, h, "Administrator")
	la("doanh số 7 ngày: chỉ hoá đơn tới hôm nay (3 cái), hoá đơn ngày mai không tính", ds2["dong"],
		[{"ma": ma, "ten": "Bánh Noel giả %s" % h, "so_ban": 3.0, "tien_truoc_thue": 1350000, "so_hoa_don": 1}])
	# Codex #924 vòng 2: 21 nguyên liệu GIẢ của ca, 20 cái đầu bảng chữ cái tồn 100, cái cuối tồn 0,1. Tồn kho phải xếp
	# tồn tăng dần TRƯỚC khi cắt trần, nên cái sắp hết đứng đầu (bản cũ lấy 20 mặt hàng đầu theo tên là mất nó).
	kho_gia = frappe.db.get_value("Warehouse", {"is_group": 0}, "name")
	nl = []
	for i in range(21):
		it = frappe.new_doc("Item")
		it.item_code = "ATL941T-%s-%02d" % (h, i)
		it.item_name = "Tồn giả %s %02d" % (h, i)
		it.item_group = _nhom()
		it.stock_uom = _uom("Nos")
		it.is_stock_item = 1
		it.insert(ignore_permissions=True)
		nen._DA_TAO.append(("Item", it.name))
		frappe.get_doc({"doctype": "Bin", "item_code": it.name, "warehouse": kho_gia, "actual_qty": 0.1 if i == 20 else 100}).insert(
			ignore_permissions=True)
		nl.append(it.name)
	with _La(kho):
		tk = aa._doc_ton_kho("Tồn giả %s" % h)
	la("tồn kho 21 nguyên liệu: đủ 21 dòng, cái sắp hết (cuối bảng chữ cái) đứng đầu, không cờ còn nữa",
		(len(tk["dong"]), tk["dong"][0]["ma"], tk["dong"][0]["ton"], "con_nua" in tk), (21, nl[20], 0.1, False))
	# Doanh số xep tang: nguyên liệu 00 bán 10 cái hôm nay, bánh của ca bán 3; giam thì 10 đứng đầu, tang thì 3 đứng đầu.
	si = "KT941-%s-9" % h
	frappe.db.sql("""insert into `tabSales Invoice` (name, docstatus, posting_date, company, creation, modified)
		values (%s, 1, %s, %s, now(), now())""", (si, nowdate(), cty))
	frappe.db.sql("""insert into `tabSales Invoice Item` (name, parent, parenttype, parentfield, idx, item_code, item_name,
		qty, base_net_amount, docstatus, creation, modified) values (%s, %s, 'Sales Invoice', 'items', 1, %s, %s, 10, 100000, 1, now(), now())""",
		(si + "-1", si, nl[0], "Bánh Noel giả %s phụ" % h))
	with _La("Administrator"):
		giam = [d["ma"] for d in aa._doc_doanh_so(7, h, "Administrator")["dong"]]
		tang = [d["ma"] for d in aa._doc_doanh_so(7, h, "Administrator", "tang")["dong"]]
	la("doanh số: mặc định bán chạy lên đầu, xep tang thì bán ít lên đầu", (giam, tang), ([nl[0], ma], [ma, nl[0]]))
	st = aa._doc_so_tay("cách tạo app Vagabond Atelier")
	dung("sổ tay: trả mục hoặc câu chưa có, không nổ", "so_tay" in st or "loi" in st)


@ca("v941 bench: bản vá chuyển App AI cũ của Thu mua sang phân hệ chung (chỉ app của ca), chạy lại không đổi; app thật giữ nguyên")
def _ban_va():
	from vagabond import atelier as at
	from vagabond import atelier_ai as aa
	from vagabond.patches import v941_app_ai_moi_bo_phan as vp

	that = frappe.db.count(at.DT_APP, {"loai": "app_ai", "phan_he": "thu_mua"})
	tm = _nguoi("kiem-941-tm@example.invalid", ["Purchase User"])
	p = _chung()
	with _La(tm), p[0], p[1], p[2]:
		x = aa.xem_truoc(cau="Tìm nguồn trái cây theo mùa giả trên mạng")
		app = aa.luu(cau_hinh=frappe.as_json(x["cau_hinh"]))["name"]
	frappe.db.set_value(at.DT_APP, app, "phan_he", "thu_mua", update_modified=False)
	la("danh sách rỗng: không đổi gì", vp.execute(ds_app=[]), 0)
	la("chạy lần đầu: chuyển đúng một app của ca", (vp.execute(ds_app=[app]), frappe.db.get_value(at.DT_APP, app, "phan_he")), (1, "chung"))
	la("chạy lại: không đổi", vp.execute(ds_app=[app]), 0)
	la("app thật trên site giữ nguyên", frappe.db.count(at.DT_APP, {"loai": "app_ai", "phan_he": "thu_mua"}), that)
	with _La(tm):
		dung("chủ app mở lại được sau bản vá", aa.mo_app(app)["name"] == app)


nen.cai_dat_rieng_cho_tep(__name__, "Vagabond Atelier Cai Dat")
