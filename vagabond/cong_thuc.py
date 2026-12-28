# -*- coding: utf-8 -*-
"""Danh mục công thức BOM trên app, cho bếp trưởng (anh Việt giao 21/08/2026).

Bếp trưởng cần một chỗ trên điện thoại để xem, tạo và sửa công thức mà
không phải mở Desk. Ba tab theo nơi làm: Bánh Pastry, Bánh Baker, Quầy
Bar; kèm ô tìm và chip lọc trạng thái.

CÁCH LÀM PHIÊN BẢN, ghi rõ vì đề bài nói "Cancel bản cũ" mà em làm khác:
ERPNext TỪ CHỐI cancel một BOM đã có lệnh sản xuất trỏ vào (linked
documents), nên đường cancel chỉ chạy được với công thức chưa ai dùng,
tức là vô dụng đúng lúc cần. Đường chuẩn của ERPNext, và là đường ở đây:

    Điều chỉnh  ->  tạo BẢN NHÁP sao chép từ bản đang chạy, trỏ ngược
                    về bản gốc qua ô custom_ban_truoc
    Ghi sổ      ->  bản mới thành mặc định; bản cũ BỎ mặc định và TẮT
                    hoạt động - biến khỏi ô chọn khi tạo lệnh nhưng vẫn
                    nằm nguyên trong sổ, tra lại được trọn lịch sử (QT-20)

Chuỗi phiên bản lần ngược qua custom_ban_truoc, không cần đánh số."""

# ------------------------------------------------------------ phần thuần

TRANG_THAI = ("nhap", "dang_dung", "ban_cu", "da_huy")

# Từ khoá suy bếp từ tên món, dùng khi món chưa khai Bếp phụ trách.
# Từ khoá Baker xét TRƯỚC: "Croissant Tart" là vỏ cuộn của Baker đem ráp,
# xét ngược lại là gán nhầm sang Pastry.
TU_BAKER = ("croissant", "brioche", "chocolatine", "shokupan", "shiopan",
	"danish", "foccacia", "focaccia", "bánh mì", "epi", "suisse")
TU_PASTRY = ("cheesecake", "verrine", "canelé", "canele", "mille crepe",
	"tuile", "slice", "hũ ", "bánh ổ", "tart", "entremet", "mousse",
	"sponge", "biscuit", "custard", "ganache", "compote", "confit",
	"glaze", "crumble", "crunchy")
TU_BAR = ("trà ", "cà phê", "coffee", "matcha latte", "cacao", "sữa hạt",
	"kem ", "ice cream", "đá xay", "sinh tố", "nước ép")


def trang_thai_bom(docstatus, is_active, is_default):
	"""Một BOM đang ở trạng thái nào theo cách bếp gọi. THUẦN."""
	ds = int(docstatus or 0)
	if ds == 0:
		return "nhap"
	if ds == 2:
		return "da_huy"
	if int(is_active or 0) and int(is_default or 0):
		return "dang_dung"
	return "ban_cu"


def phan_tab(nhom_nuoc, bep_phu_trach, ten):
	"""Món này thuộc tab nào: pastry, baker, bar hay khac. THUẦN.

	Ưu tiên theo thứ tự chắc chắn giảm dần: nhóm hàng thuộc nhánh Nước là
	Quầy Bar; ô Bếp phụ trách đã khai thì nghe theo; còn lại đoán qua tên.
	"""
	if nhom_nuoc:
		return "bar"
	b = (bep_phu_trach or "").strip()
	if b == "Bếp Pastry":
		return "pastry"
	if b == "Bếp Baker":
		return "baker"
	t = (ten or "").lower()
	if any(k in t for k in TU_BAKER):
		return "baker"
	if any(k in t for k in TU_PASTRY):
		return "pastry"
	if any(k in t for k in TU_BAR):
		return "bar"
	return "khac"


def doi_mon_ngung(dong, thay, khop):
	"""Đổi nguyên liệu đã ngừng sang món thay khi chép công thức. THUẦN.

	dong: [{ma, sl, dvt, ...}]; thay: {mã đã ngừng: {ma, ten} hoặc None}; khop(cũ, mới, đơn vị):
	đơn vị đang ghi có cùng nghĩa ở món thay không (1 Hộp 500 ml không phải 1 Hộp 1 lít). Món thay
	đã có dòng cùng đơn vị thì cộng vào dòng đó. Trả (dòng mới, [(cũ, mới)], [mã còn phải chọn tay])."""
	ra, da_thay, con = [], [], []
	for d in dong or []:
		d = dict(d)
		ma = d.get("ma")
		if ma in thay:
			t = thay[ma]
			if t and khop(ma, t["ma"], d.get("dvt")):
				da_thay.append((ma, t["ma"]))
				d["ma"], d["ten"], d["doi"] = t["ma"], t["ten"], 1
			elif ma not in con:
				con.append(ma)
		ra.append(d)
	gon = []
	dich = {m for _, m in da_thay}
	for d in ra:
		cu = next((x for x in gon if x["ma"] == d["ma"] and x.get("dvt") == d.get("dvt")), None) if d["ma"] in dich else None
		if cu:
			cu["sl"] = float(cu.get("sl") or 0) + float(d.get("sl") or 0)
		else:
			gon.append(d)
	return gon, da_thay, con


def cau_mon_ngung(da_thay, con, ten):
	"""Câu báo sau khi chép công thức có món đã ngừng. THUẦN."""
	cau = ["Đã thay %s bằng %s." % (ten.get(a) or a, ten.get(b) or b) for a, b in da_thay]
	if con:
		cau.append("Đã ngừng dùng, cần chọn món thay: %s." % ", ".join(ten.get(m) or m for m in con))
	return " ".join(cau)


def duoi_phien_ban(ten_bom):
	"""Duoi so phien ban cua mot ma BOM. THUAN.

	ERPNext dat ten BOM kieu `BOM-BTPB00007-002`, duoi la so phien ban. Ban
	Khai 25/08/2026: *"Anh chinh keo rong cai nay giup em de em xem cai
	phien ban BOM"*. Danh sach tren Desk cat mat duoi do vi cot hep.

	Rut rieng ra thanh mot chuoi ngan de gan vao CHIP trang thai, cho ma
	chip thi khong bao gio bi cat. Rong khi ten khong co duoi so - luc do
	man hinh khong hien gi ca chu khong hien so 0 gia.
	"""
	t = str(ten_bom or "").strip()
	if "-" not in t:
		return ""
	duoi = t.rsplit("-", 1)[-1]
	return duoi if (duoi.isdigit() and duoi) else ""


def khop_tim(tim, ma, ten):
	"""Dòng có khớp ô tìm kiếm không. THUẦN, không phân biệt hoa thường."""
	t = (tim or "").strip().lower()
	if not t:
		return True
	return t in (ma or "").lower() or t in (ten or "").lower()


def tab_dang_loc(tab, tim):
	"""Tab thực sự đang lọc, sau khi cân nhắc ô tìm. THUẦN.

	Gõ chữ vào ô tìm là muốn tìm CẢ TIỆM, không phải tìm trong một tab.

	Ca thật 26/08/2026: anh Việt đứng ở tab Pastry gõ "Sable", màn báo
	"không có công thức nào khớp bộ lọc". Công thức Sable vẫn còn nguyên,
	nhưng nó nằm ở tab "Chưa phân" vì món chưa khai ô Bếp phụ trách và cái
	tên không chứa từ khoá nào để đoán ra. Người dùng không có cách nào biết
	điều đó, và kết luận là công thức đã mất.

	95 trên 382 công thức đang nằm ở "Chưa phân", nên đây không phải ca hiếm.
	"""
	return "" if (tim or "").strip() else (tab or "")


# ------------------------------------------------------- phần cần Frappe

import base64
from html import unescape
import io
import json
import re

import frappe
from frappe.utils import add_days, cint, flt, get_datetime, now_datetime, nowdate

# Ô mới trên BOM: trỏ về bản trước trong chuỗi phiên bản.
#
# Ô "Note" trên DÒNG nguyên liệu thêm 25/08/2026. Bạn Khải xin: *"Trong BOM
# customize thêm 1 cột giúp em, tiêu đề Note: để ghi chú ạ"*. Chỗ dùng thật
# là ghi tính chất nguyên liệu mà con số không nói được, ví dụ dòng trứng
# ghi "Nguyên quả" để phân biệt với công thức chỉ lấy lòng trắng.
#
# `in_list_view` để ô hiện thẳng trong lưới, không phải mở từng dòng ra mới
# thấy. `columns` là bề rộng trong lưới, tính theo thang 10 của Frappe: bốn
# cột sẵn có của BOM Item đang chiếm 8, nên lấy 2 là vừa khít, lấy hơn thì
# Frappe đẩy cột cuối rơi xuống dòng dưới.
#
# Small Text chứ không phải Data: ghi chú chế biến hay dài hơn một dòng, mà
# Data thì cắt ở 140 ký tự không báo gì.
TRUONG_MOI = {
	"BOM": [{
		"fieldname": "custom_ban_truoc", "label": "Bản trước",
		"fieldtype": "Link", "options": "BOM", "read_only": 1,
		"insert_after": "item_name", "description":
			"Bản công thức mà bản này điều chỉnh từ đó. Lần ngược ô này là ra "
			"trọn lịch sử phiên bản.",
	}],
	"BOM Item": [{
		"fieldname": "custom_note", "label": "Note",
		"fieldtype": "Small Text", "insert_after": "uom",
		"in_list_view": 1, "columns": 2, "translatable": 0,
		"description":
			"Ghi chú tính chất của nguyên liệu ở dòng này, ví dụ nguyên quả, "
			"chỉ lấy lòng trắng, để lạnh, rây mịn. Chữ ở đây chảy sang màn "
			"Danh mục công thức và bản in Hướng dẫn chế biến.",
	}],
}


def _vai_xem():
	from vagabond.vai_cua_hang import VAI_BAR, VAI_QLCT

	return {"Manufacturing User", "Manufacturing Manager", "System Manager",
		"Giám đốc", "AP Giám đốc", "Bếp phó", VAI_BAR, VAI_QLCT}


def _vai_soan():
	"""Ai được TẠO và SỬA BẢN NHÁP. Anh Việt chốt 16/09/2026."""
	from vagabond.vai_cua_hang import VAI_BAR

	return _vai_ghi_so() | {"Bếp phó", VAI_BAR}


def _vai_ghi_so():
	"""Ai được GHI SỔ, tức chốt bản đang dùng. Hẹp hơn hẳn cửa soạn.

	Ghi sổ là lúc công thức bắt đầu quyết giá vốn và nổ Lệnh sản xuất, nên
	giữ nguyên bộ vai cũ. Bếp phó và Quầy Bar soạn nháp, bếp trưởng chốt.
	"""
	from vagabond.vai_cua_hang import VAI_QLCT

	return {"Manufacturing Manager", "System Manager", "Giám đốc",
		"AP Giám đốc", VAI_QLCT}


def _kiem_xem():
	if not _vai_xem() & set(frappe.get_roles()):
		frappe.throw("Màn Danh mục công thức dành cho bếp, quầy bar và quản lý sản xuất.")


def _kiem_soan():
	# VAI_QLCT them 25/08/2026. Ban Khai la ke toan gia thanh, nguoi nam
	# cong thuc va gia von, nhung chi co `Manufacturing User` nen mo duoc
	# man ma khong sua duoc. Tren Desk ban ay von SUA DUOC tu truoc (vai
	# do da co quyen ghi tren doctype BOM), cho ket chi la man nay.
	#
	# 16/09/2026 mo them `Bep pho` va `Quay Bar`: ho soan duoc ban nhap,
	# khong ghi so duoc. Xem `_vai_ghi_so`.
	if not _vai_soan() & set(frappe.get_roles()):
		frappe.throw(
			"Màn này chỉ bếp và quầy bar soạn công thức được. "
			"Anh chị cần sửa thì nhờ bếp trưởng mở quyền.")


def _kiem_ghi_so():
	if not _vai_ghi_so() & set(frappe.get_roles()):
		frappe.throw(
			"Chỉ bếp trưởng (Manufacturing Manager) hoặc giám đốc mới ghi sổ "
			"công thức. Anh chị cứ lưu bản nháp rồi nhờ bếp trưởng chốt.")


def _nhom_nuoc():
	"""Các nhóm hàng thuộc nhánh Nước, tính cả cây con."""
	ra = set()
	goc = [g.name for g in frappe.get_all("Item Group",
		filters={"name": ["in", ["Thành phẩm Nước", "Bán thành phẩm Nước"]]},
		fields=["name"])]
	con = frappe.get_all("Item Group", fields=["name", "parent_item_group"],
		limit_page_length=0)
	cha = {x.name: x.parent_item_group for x in con}
	for g in cha:
		x = g
		for _ in range(6):
			if x in goc:
				ra.add(g)
				break
			x = cha.get(x) or ""
			if not x:
				break
	ra.update(goc)
	return ra


from vagabond.ton_chang import chang_cua_nhan, ten_chang


def ten_chang_gom(nhan):
	"""Nhãn chặng cũ hiện lên màn hình bằng tên đã gom. Rỗng thì để rỗng.

	Khải chốt 28/08/2026: năm nhãn cũ gom còn hai tên cho phần bán thành
	phẩm. Bảng gom nằm ở `ton_chang`, đây chỉ gọi sang - để hai chỗ không
	nói hai câu khác nhau về cùng một công thức.
	"""
	c = chang_cua_nhan(nhan)
	return ten_chang(c) if c else ((nhan or "").strip())


@frappe.whitelist()
def danh_sach(tab=None, trang_thai=None, tim=None, huong_dan=None, chang=None,
		_tat_ca=False):
	"""Toàn bộ công thức, gắn tab và trạng thái, lọc tại máy chủ.

	`chang` lọc theo chặng ĐÃ GOM, không phải nhãn cũ. Bấm chip "BTP sơ
	cấp" thì ra cả công thức ghi "BTP thành phần" lẫn công thức ghi "Ruột
	bánh (C1)" - đó chính là ý của việc gom.
	"""
	from vagabond.quyen_vao import kiem_doc_o
	kiem_doc_o("CTBOM", _kiem_xem)
	cong_ty = _cong_ty_doc_them()
	return _doc_danh_sach(tab, trang_thai, tim, huong_dan, chang, _tat_ca, cong_ty)


def _doc_danh_sach(tab=None, trang_thai=None, tim=None, huong_dan=None, chang=None,
		_tat_ca=False, cong_ty=None):
	boms = frappe.get_all(
		"BOM",
		**({"filters": {"company": cong_ty}} if cong_ty is not None else {}),
		fields=["name", "item", "item_name", "docstatus", "is_active",
			"is_default", "quantity", "uom", "custom_chang",
			"custom_ban_truoc", "modified"],
		order_by="modified desc", limit_page_length=0 if _tat_ca else 1200)
	cac_ma = sorted({b.item for b in boms})
	meta = {}
	for i in range(0, len(cac_ma), 300):
		for it in frappe.get_all("Item",
				filters={"name": ["in", cac_ma[i:i + 300]]},
				fields=["name", "item_name", "item_group",
					"custom_bep_phu_trach"], limit_page_length=0):
			meta[it.name] = it
	nuoc = _nhom_nuoc()
	# Go chu vao o tim thi bo loc tab - xem tab_dang_loc.
	tab_loc = tab_dang_loc(tab, tim)
	theo_tab = {}
	ra = []
	for b in boms:
		it = meta.get(b.item) or {}
		ten = it.get("item_name") or b.item_name or b.item
		t = phan_tab(it.get("item_group") in nuoc,
			it.get("custom_bep_phu_trach"), ten)
		tt = trang_thai_bom(b.docstatus, b.is_active, b.is_default)
		if tab_loc and t != tab_loc:
			continue
		if trang_thai and tt != trang_thai:
			continue
		if not khop_tim(tim, b.item, ten):
			continue
		if chang and chang_cua_nhan(b.custom_chang) != chang:
			continue
		theo_tab[t] = theo_tab.get(t, 0) + 1
		ra.append({"bom": b.name, "ma": b.item, "ten": ten, "tab": t,
			"trang_thai": tt, "so_luong": b.quantity, "dvt": b.uom,
			"chang": ten_chang_gom(b.custom_chang),
			"ban_truoc": (b.custom_ban_truoc or "") if cong_ty is None or not b.custom_ban_truoc or frappe.db.exists("BOM", {"name": b.custom_ban_truoc, "company": cong_ty}) else "",
			"phien_ban": duoi_phien_ban(b.name),
			"sua_luc": str(b.modified)[:16]})
	# Gan tinh trang huong dan che bien len tung the. Mot truy van cho ca
	# danh sach chu khong hoi tung mon: 378 cong thuc thi hoi tung mon la
	# 378 lan chay vong xuong co so du lieu.
	_gan_huong_dan(ra)
	if huong_dan == "lech":
		# "Cong thuc da doi" khong phai mot tinh trang thu tu, no la mot CO
		# gan them: mon van co huong dan, nhung huong dan do soan theo mot
		# ban cong thuc khac ban dang dung. Nen loc rieng chu khong so bang.
		ra = [x for x in ra if x.get("hd_lech")]
	elif huong_dan:
		ra = [x for x in ra if x.get("huong_dan") == huong_dan]
	if huong_dan:
		# Hai bo loc tren da cat bot danh sach nen bang dem phai dem lai,
		# khong thi con so hien ra to hon danh sach that.
		theo_tab = {}
		for x in ra:
			theo_tab[x["tab"]] = theo_tab.get(x["tab"], 0) + 1
	return {"ds": ra if _tat_ca else ra[:400], "tong": len(ra), "theo_tab": theo_tab,
		"bo_loc_tab": 1 if (tab and not tab_loc) else 0, **({"chi_doc": 1} if cong_ty is not None else {})}


def _so_dep(x):
	"""Số trong câu lịch sử, không để đuôi .0 vô ích. THUẦN."""
	try:
		n = float(x)
		return str(int(n)) if n.is_integer() else ("%.6f" % n).rstrip("0").rstrip(".")
	except (TypeError, ValueError):
		return str(x or "")


def _cau_dong(loai, dong, cu=None):
	"""Dịch một dòng BOM Item thành câu người trong bếp đọc được. THUẦN."""
	dong = dong or {}
	ten = dong.get("item_name") or dong.get("item_code") or "nguyên liệu"
	sl = dong.get("qty")
	dvt = dong.get("uom") or dong.get("stock_uom") or ""
	if loai == "them":
		return "Thêm %s %s %s" % (ten, _so_dep(sl), dvt)
	if loai == "bo":
		return "Bỏ %s %s %s" % (ten, _so_dep(sl), dvt)
	return "Đổi %s %s thành %s %s" % (ten, _so_dep(cu), _so_dep(sl), dvt)


def dich_version(du_lieu, dong_theo=None):
	"""Dịch `Version.data` của BOM, bỏ bảng khai triển và trường máy tính. THUẦN."""
	if isinstance(du_lieu, str):
		try:
			du_lieu = json.loads(du_lieu or "{}")
		except (TypeError, ValueError):
			return []
	du_lieu = du_lieu or {}
	ra = []
	bo_qua = {"exploded_items", "modified", "modified_by", "total_cost",
		"raw_material_cost", "operating_cost", "base_total_cost"}
	nhan = {"quantity": "số lượng ra", "is_active": "hoạt động",
		"is_default": "mặc định", "docstatus": "trạng thái"}
	for d in du_lieu.get("changed") or []:
		if len(d) < 3 or d[0] in bo_qua:
			continue
		if d[0] in nhan:
			ra.append("Đổi %s %s thành %s" % (nhan[d[0]], _so_dep(d[1]), _so_dep(d[2])))
	for loai, cau in (("added", "them"), ("removed", "bo")):
		for d in du_lieu.get(loai) or []:
			if len(d) >= 2 and d[0] == "items":
				ra.append(_cau_dong(cau, d[1]))
	for d in du_lieu.get("row_changed") or []:
		if len(d) < 4 or d[0] != "items":
			continue
		thay = d[3] or []
		meta = (dong_theo or {}).get(str(d[2]), {})
		ten = meta.get("item_name") or meta.get("item_code") or "dòng %s" % d[2]
		dvt = meta.get("uom") or ""
		for x in thay:
			if len(x) >= 3 and x[0] in ("item_name", "item_code"):
				ten = x[2] or x[1] or ten
			if len(x) >= 3 and x[0] == "uom":
				dvt = x[2] or x[1] or ""
		for x in thay:
			if len(x) >= 3 and x[0] == "qty":
				ra.append("Đổi %s %s thành %s %s" % (ten, _so_dep(x[1]), _so_dep(x[2]), dvt))
	return ra


def _kiem_xuat():
	if not _vai_ghi_so() & set(frappe.get_roles()):
		frappe.throw("Chỉ bếp trưởng, quản lý công thức hoặc giám đốc được xuất Excel công thức.")


@frappe.whitelist()
def xuat_excel(tab=None, trang_thai=None, tim=None, huong_dan=None, chang=None,
		bom=None):
	"""Xuất đúng tập đang lọc, mỗi dòng nguyên liệu là một dòng Excel."""
	from vagabond.quyen_vao import kiem_doc_o
	kiem_doc_o("CTBOM", _kiem_xuat)
	cong_ty = _cong_ty_doc_them()
	if bom:
		cac_bom = [bom]
	else:
		kq = _doc_danh_sach(tab, trang_thai, tim, huong_dan, chang, _tat_ca=True, cong_ty=cong_ty)
		cac_bom = [x["bom"] for x in kq["ds"]]
	bang = [["Bộ lọc: khu=%s; trạng thái=%s; tìm=%s; hướng dẫn=%s; chặng=%s; giờ xuất=%s; người xuất=%s" % (
		tab or "tất cả", trang_thai or "tất cả", tim or "", huong_dan or "",
		chang or "", now_datetime(), frappe.session.user)], []]
	bang.append(["Mã món", "Tên món", "Mã BOM", "Trạng thái", "Số lượng ra", "Đơn vị",
		"Mã NVL", "Tên NVL", "Số lượng", "Đơn vị NVL", "Đơn giá", "Thành tiền",
		"Tổng giá vốn", "Giá vốn một đơn vị", "Người tạo", "Người sửa cuối", "Ngày sửa cuối"])
	for ten in cac_bom:
		_kiem_bom_doc(ten, cong_ty)
		b = frappe.get_doc("BOM", ten)
		trang = trang_thai_bom(b.docstatus, b.is_active, b.is_default)
		for d in b.items or []:
			bang.append([str(b.item), b.item_name or "", str(b.name),
				{"nhap": "Nháp", "dang_dung": "Đang dùng", "ban_cu": "Bản cũ", "da_huy": "Đã huỷ"}.get(trang, trang),
				flt(b.quantity), b.uom or "", str(d.item_code), d.item_name or "", flt(d.qty),
				d.uom or "", (None if cong_ty is not None else flt(d.rate)), (None if cong_ty is not None else flt(d.amount)), (None if cong_ty is not None else flt(b.total_cost)),
				(None if cong_ty is not None else flt(b.total_cost) / flt(b.quantity) if flt(b.quantity) else 0),
				b.owner or "", b.modified_by or "", b.modified])
	from frappe.utils.xlsxutils import make_xlsx
	tep = make_xlsx(bang, "Cong thuc BOM")
	noi = tep.getvalue() if isinstance(tep, io.BytesIO) else tep
	return {"ten_file": "cong-thuc-bom-%s.xlsx" % nowdate(),
		"b64": base64.b64encode(noi).decode(), "so_dong": max(0, len(bang) - 3)}


def _chuoi_bom(name):
	"""Tên bản hiện tại và các bản trước, không để vòng liên kết làm treo."""
	ra, x = [], name
	for _ in range(30):
		if not x or x in ra:
			break
		ra.append(x)
		x = frappe.db.get_value("BOM", x, "custom_ban_truoc")
	return ra


def _ten_nguoi(cac_email):
	ra = {}
	for e in cac_email:
		ra[e] = frappe.db.get_value("User", e, "full_name") or e
	return ra


def _lich_su_cua(cac_bom, tu_ngay=None, den_ngay=None, nguoi=None):
	loc_v = {"ref_doctype": "BOM", "docname": ["in", cac_bom]}
	loc_c = {"reference_doctype": "BOM", "reference_name": ["in", cac_bom],
		"comment_type": ["in", ["Comment", "Info"]]}
	if tu_ngay:
		loc_v["creation"] = [">=", tu_ngay]
		loc_c["creation"] = [">=", tu_ngay]
	if den_ngay:
		loc_v["creation"] = ["between", [tu_ngay or "2000-01-01", "%s 23:59:59" % den_ngay]]
		loc_c["creation"] = ["between", [tu_ngay or "2000-01-01", "%s 23:59:59" % den_ngay]]
	if nguoi:
		loc_v["owner"] = nguoi
		loc_c["owner"] = nguoi
	versions = frappe.get_all("Version", filters=loc_v,
		fields=["name", "docname", "owner", "creation", "data"], limit_page_length=0)
	comments = frappe.get_all("Comment", filters=loc_c,
		fields=["name", "reference_name", "owner", "creation", "content"], limit_page_length=0)
	emails = {x.owner for x in versions + comments}
	ten = _ten_nguoi(emails)
	ra = []
	dong_theo = {x.name: x for x in frappe.get_all("BOM Item", filters={"parent": ["in", cac_bom]},
		fields=["name", "item_name", "item_code", "uom"], limit_page_length=0)}
	for x in versions:
		cau = dich_version(x.data, dong_theo)
		if cau:
			ra.append({"bom": x.docname, "luc": str(x.creation), "nguoi": ten.get(x.owner, x.owner), "email": x.owner, "cau": cau})
	for x in comments:
		noi = unescape(re.sub(r"<[^>]+>", "", x.content or "")).strip()
		if noi:
			ra.append({"bom": x.reference_name, "luc": str(x.creation), "nguoi": ten.get(x.owner, x.owner), "email": x.owner, "cau": [noi]})
	return sorted(ra, key=lambda x: x["luc"], reverse=True)


@frappe.whitelist()
def lich_su(name):
	from vagabond.quyen_vao import kiem_doc_o
	kiem_doc_o("CTBOM", _kiem_xem)
	cong_ty = _cong_ty_doc_them()
	_kiem_bom_doc(name, cong_ty)
	return _lich_su_doc(_chuoi_doc(name, cong_ty), cong_ty)


def _ban_da_xoa(data):
	# Frappe delete_doc.add_to_deleted_document lưu doc.as_json(), không phải Version.
	try:
		d = json.loads(data or "{}")
	except (TypeError, ValueError):
		return None
	if not isinstance(d, dict) or d.get("doctype") != "BOM":
		return None
	return {"bom": d.get("name"), "ma": d.get("item"), "ten": d.get("item_name"),
		"so_luong": d.get("quantity"), "dvt": d.get("uom"),
		"dong": [{"ma": x.get("item_code"), "ten": x.get("item_name"),
			"sl": x.get("qty"), "dvt": x.get("uom")} for x in d.get("items") or []]}


@frappe.whitelist()
def ban_da_xoa(name):
	"""Chỉ đọc bản lưu của BOM đã xoá, không nạp hay phục hồi BOM."""
	from vagabond.quyen_vao import kiem_doc_o
	kiem_doc_o("CTBOM", _kiem_xem)
	cong_ty = _cong_ty_doc_them()
	d = frappe.db.get_value("Deleted Document", {"name": name, "deleted_doctype": "BOM"},
		["data", "deleted_name"], as_dict=True)
	if cong_ty is not None and (not d or not _ban_cung_cong_ty(d.data, cong_ty)):
		frappe.throw("Công thức không thuộc công ty đang xem.", frappe.PermissionError)
	ra = _ban_da_xoa(d.data) if d else None
	if not ra:
		frappe.throw("Không còn bản lưu công thức này. Nhờ quản lý kiểm tra lịch sử.")
	return ra


@frappe.whitelist()
def nhat_ky(nguoi=None, mon=None, tu_ngay=None, den_ngay=None):
	"""Nhật ký tập trung, mặc định bảy ngày và trả lựa chọn cho bộ lọc."""
	from vagabond.quyen_vao import kiem_doc_o
	kiem_doc_o("CTBOM", _kiem_xem)
	cong_ty = _cong_ty_doc_them()
	tu_ngay = tu_ngay or str(add_days(nowdate(), -6))
	den_ngay = den_ngay or nowdate()
	loc = {"item": mon} if mon else {}
	if cong_ty is not None:
		loc["company"] = cong_ty
	boms = frappe.get_all("BOM", filters=loc,
		fields=["name", "item", "item_name"], limit_page_length=0)
	cac = [x.name for x in boms]
	ds = _lich_su_doc(cac, cong_ty, tu_ngay, den_ngay, nguoi) if cac else []
	mon_theo = {x.item: x.item_name or x.item for x in boms}
	loc_xoa = {"deleted_doctype": "BOM", "creation": ["between", [tu_ngay, "%s 23:59:59" % den_ngay]]}
	if nguoi:
		loc_xoa["owner"] = nguoi
	for x in frappe.get_all("Deleted Document", filters=loc_xoa,
			fields=["name", "deleted_name", "owner", "creation", "data"], limit_page_length=0):
		if cong_ty is not None and not _ban_cung_cong_ty(x.data, cong_ty):
			continue
		ban = _ban_da_xoa(x.data)
		if not ban or (mon and ban["ma"] != mon):
			continue
		mon_theo[ban["ma"]] = ban["ten"] or ban["ma"]
		ds.append({"bom": x.deleted_name, "da_xoa": x.name, "luc": str(x.creation),
			"nguoi": "" if cong_ty is not None else _ten_nguoi([x.owner])[x.owner], "email": "" if cong_ty is not None else x.owner,
			"cau": ["Đã xoá công thức. Bấm để xem bản lưu chỉ đọc."]})
	ds.sort(key=lambda x: x["luc"], reverse=True)
	return {"ds": ds[:500], "tong": len(ds), "tu_ngay": tu_ngay, "den_ngay": den_ngay,
		"nguoi": sorted({(x["email"], x["nguoi"]) for x in ds}, key=lambda x: x[1]),
		"mon": sorted(mon_theo.items(), key=lambda x: x[1])}


SIDEBAR_DESK = "Manufacturing"


def muc_sidebar():
	"""Lối vào nhật ký trên sidebar Desk, khai thuần để ca kiểm chốt."""
	return {"type": "Link", "label": "Nhật ký sửa công thức", "link_type": "URL",
		"url": "/nhat-ky-sua-cong-thuc", "child": 0}


def dung_sidebar():
	"""Dựng lối vào Desk lặp lại được, không thay các mục sẵn có."""
	try:
		if not frappe.db.exists("Workspace Sidebar", SIDEBAR_DESK):
			return 0
		doc = frappe.get_doc("Workspace Sidebar", SIDEBAR_DESK)
		m = muc_sidebar()
		if any(x.get("type") == m["type"] and x.get("label") == m["label"] for x in doc.get("items") or []):
			return 0
		doc.append("items", m)
		doc.flags.ignore_permissions = True
		doc.save()
		return 1
	except Exception:
		frappe.log_error(frappe.get_traceback(), "cong_thuc: dung sidebar")
		return 0


def _gan_huong_dan(ra):
	"""Moi the biet mon cua no da co huong dan che bien chua.

	Ba tinh trang: `chua` chua soan, `nhap` co ban nhap, `xong` dang dung.
	Them `lech` khi huong dan soan theo mot cong thuc khac ban mac dinh
	hien nay - do la luc bep dang lam theo giay cu.
	"""
	cac_ma = sorted({x["ma"] for x in ra})
	if not cac_ma:
		return
	co = {}
	for i in range(0, len(cac_ma), 300):
		for d in frappe.get_all(
				"Vagabond Huong Dan Che Bien",
				filters={"ma_mon": ["in", cac_ma[i:i + 300]]},
				fields=["name", "ma_mon", "trang_thai", "cong_thuc_da_doi"],
				limit_page_length=0):
			co[d.ma_mon] = d
	for x in ra:
		d = co.get(x["ma"])
		if not d:
			x["huong_dan"] = "chua"
			x["hd_name"] = ""
			x["hd_lech"] = 0
			continue
		x["huong_dan"] = "xong" if str(d.trang_thai) == "Đang dùng" else "nhap"
		x["hd_name"] = d.name
		x["hd_lech"] = 1 if d.cong_thuc_da_doi else 0


def _mon_ngung(cac_ma):
	"""{mã đã ngừng: tên} trong các mã. Một nguồn cho màn xem, màn sửa và cửa chặn."""
	cac_ma = sorted({m for m in cac_ma or () if m})
	if not cac_ma:
		return {}
	return {r.name: r.item_name or r.name for r in frappe.get_all("Item",
		filters={"name": ["in", cac_ma], "disabled": 1}, fields=["name", "item_name"], limit_page_length=0)}


def _mon_thay(cac_ma, mon):
	"""{mã đã ngừng: {ma, ten} hoặc None}. Món thay lấy từ ô Đã gom vào mã, không có thì lấy
	từ mã thay thế đã khai; phải còn dùng, cùng đơn vị kho, đúng nhóm được vào công thức của
	`mon` (QT-32) và chỉ có đúng một, còn lại để người soạn chọn."""
	from vagabond.hang_duoc_mua import O_CHUNG

	ra = {}
	for ma in cac_ma:
		cu = frappe.db.get_value("Item", ma, ["stock_uom", O_CHUNG], as_dict=True)
		if cu.get(O_CHUNG):
			uv = {cu[O_CHUNG]}
		else:
			uv = set(frappe.get_all("Item Alternative", filters={"item_code": ma}, pluck="alternative_item_code", limit_page_length=0))
			uv |= set(frappe.get_all("Item Alternative", filters={"alternative_item_code": ma, "two_way": 1}, pluck="item_code", limit_page_length=0))
			# Mã thay thế đã gom vào mã chung thì dùng thẳng mã chung.
			uv = {frappe.db.get_value("Item", m, O_CHUNG) or m for m in uv}
		uv -= {m for m, _ten in _ngoai_nhom(mon, uv)[0]}
		ds = frappe.get_all("Item", filters={"name": ["in", sorted(uv)], "disabled": 0, "stock_uom": cu.stock_uom},
			fields=["name", "item_name"], limit_page_length=2) if uv else []
		ra[ma] = {"ma": ds[0].name, "ten": ds[0].item_name or ds[0].name} if len(ds) == 1 else None
	return ra


def _he_so(ma, dvt):
	"""Số đơn vị kho trong một đơn vị ghi trên dòng; 0 khi món chưa khai quy đổi."""
	if not dvt or dvt == frappe.db.get_value("Item", ma, "stock_uom"):
		return 1.0
	return flt(frappe.db.get_value("UOM Conversion Detail",
		{"parent": ma, "parenttype": "Item", "uom": dvt}, "conversion_factor"))


def _khop_dvt(cu, moi, dvt):
	"""Đơn vị đang ghi có cùng hệ số ở hai mã không."""
	from vagabond.gram_bom_252 import MA_NGUYEN_LIEU

	if moi in MA_NGUYEN_LIEU and dvt not in ("ML", "Gram"):
		return False  # Quy ước #252: các mã này chỉ được ghi Gram, tự thay là bản nháp bị từ chối.
	b = _he_so(moi, dvt)
	return b > 0 and abs(_he_so(cu, dvt) - b) < 1e-9


def chep_dong(dong, mon):
	"""Chép dòng công thức đang dùng để điều chỉnh, món đã ngừng đổi sang món thay. Một nguồn
	cho nút Điều chỉnh và phiếu Đề xuất điều chỉnh. Trả (dòng, mã còn phải chọn tay, câu báo)."""
	ten = _mon_ngung([d.get("ma") for d in dong])
	if not ten:
		return dong, [], ""
	thay = _mon_thay(sorted(ten), mon)
	ten.update({t["ma"]: t["ten"] for t in thay.values() if t})
	moi, da_thay, con = doi_mon_ngung(dong, thay, _khop_dvt)
	return moi, con, cau_mon_ngung(da_thay, con, ten)


def cau_con_ngung(cac_ma):
	"""Câu lỗi khi công thức còn món đã ngừng, rỗng khi không còn."""
	ten = _mon_ngung(cac_ma)
	if not ten:
		return ""
	return "Đã ngừng dùng: %s. Xoá dòng đó rồi thêm món thay." % ", ".join(ten[m] for m in sorted(ten))


def chan_ngung(cac_ma):
	"""ERPNext cũng từ chối món đã ngừng nhưng câu lỗi chỉ có mã, không nói phải làm gì."""
	cau = cau_con_ngung(cac_ma)
	if cau:
		frappe.throw(cau, title="Công thức còn món đã ngừng")


@frappe.whitelist()
def chi_tiet(name):
	"""Một công thức: đầu phiếu, dòng nguyên liệu, và chuỗi phiên bản."""
	from vagabond.quyen_vao import kiem_doc_o
	kiem_doc_o("CTBOM", _kiem_xem)
	cong_ty = _cong_ty_doc_them()
	_kiem_bom_doc(name, cong_ty)
	b = frappe.get_doc("BOM", name)
	dong = [{"ma": d.item_code, "ten": d.item_name, "sl": d.qty,
		"dvt": d.uom, "note": d.get("custom_note") or ""}
		for d in (b.items or [])]
	ngung = _mon_ngung([d["ma"] for d in dong])
	for d in dong:
		d["ngung"] = 1 if d["ma"] in ngung else 0
	# Chuoi phien ban: lan nguoc ban_truoc, va tim ban sau tro ve minh.
	chuoi, x = [], b.get("custom_ban_truoc")
	for _ in range(10):
		if not x:
			break
		if cong_ty is not None and not frappe.db.exists("BOM", {"name": x, "company": cong_ty}):
			break
		chuoi.append(x)
		x = frappe.db.get_value("BOM", x, "custom_ban_truoc")
	ban_sau = frappe.get_all("BOM", filters={"custom_ban_truoc": name, **({"company": cong_ty} if cong_ty is not None else {})},
		pluck="name", limit_page_length=5)
	return {
		"bom": b.name, "ma": b.item,
		"ten": frappe.db.get_value("Item", b.item, "item_name") or b.item,
		"trang_thai": trang_thai_bom(b.docstatus, b.is_active, b.is_default),
		"so_luong": b.quantity, "dvt": b.uom,
		"chang": ten_chang_gom(b.get("custom_chang")),
		"dong": dong, "ban_truoc": chuoi, "ban_sau": ban_sau,
		"phien_ban": duoi_phien_ban(b.name),
		"lich_su": _lich_su_doc(_chuoi_doc(b.name, cong_ty), cong_ty)[:20],
		# v656 (anh Việt 13/11): giá vốn và % giá bán ngay trên màn, cho bếp, Lab, Khải, anh.
		"gia_von": None if cong_ty is not None else _gia_von(b),
		**({"chi_doc": 1} if cong_ty is not None else {}),
	}


def _gia_von(b):
	try:
		from vagabond import de_xuat_cong_thuc
		return de_xuat_cong_thuc.gia_von_bom(b)
	except Exception:
		frappe.log_error(frappe.get_traceback(), "cong_thuc: gia von")
		return None


@frappe.whitelist()
def dieu_chinh(bom_cu):
	"""Tạo BẢN NHÁP mới sao chép từ một công thức đã ghi sổ."""
	_kiem_soan()
	cu = frappe.get_doc("BOM", bom_cu)
	if cint(cu.docstatus) != 1:
		frappe.throw(
			"Chỉ điều chỉnh được công thức đã ghi sổ. Bản nháp thì sửa "
			"thẳng, khỏi tạo phiên bản.")
	nhap = frappe.get_all("BOM", filters={"item": cu.item, "docstatus": 0},
		pluck="name", limit_page_length=1)
	if nhap:
		return {"bom_nhap": nhap[0], "da_co": 1,
			"ghi_chu": "Món này đang có sẵn bản nháp %s, sửa tiếp bản đó "
				"cho khỏi lạc nhau." % nhap[0]}
	if _mon_ngung([cu.item]):
		frappe.throw("Món này đã ngừng dùng nên không điều chỉnh công thức được.")
	moi = frappe.copy_doc(cu)
	moi.custom_ban_truoc = cu.name
	moi.is_default = 0
	# Bản đem ra sửa có thể là bản lưu, còn trỏ công thức nhân đã lui. Để trống thì ERPNext lấy công
	# thức mặc định đang dùng của nhân; giữ nguyên thì ERPNext từ chối vì bản đó đã tắt.
	con_dung = set(frappe.get_all("BOM", filters={"name": ["in", [r.bom_no for r in moi.items if r.bom_no] or [""]],
		"docstatus": 1, "is_active": 1}, pluck="name", limit_page_length=0))
	for r in moi.items:
		if r.bom_no and r.bom_no not in con_dung:
			r.bom_no = None
	dong, con, cau = chep_dong([{"ma": r.item_code, "sl": r.qty, "dvt": r.uom, "goc": r} for r in moi.items], cu.item)
	if cau:
		for d in dong:
			d["goc"].qty = d["sl"]
			if d.get("doi"):
				# Tên, mô tả, ảnh, giá là của mã cũ: để trống cho ERPNext điền lại theo mã mới.
				d["goc"].update({"item_code": d["ma"], "item_name": d["ten"], "description": None, "image": None,
					"bom_no": None, "rate": 0, "conversion_factor": _he_so(d["ma"], d["dvt"])})
		moi.set("items", [d["goc"] for d in dong])
	# ERPNext không cho lưu công thức còn món đã ngừng. Bản nháp vẫn phải ra được để người soạn
	# thấy dòng đó mà thay; lưu nháp và ghi sổ đều kiểm lại đủ.
	moi.flags.ignore_validate = bool(con)
	moi.insert(ignore_permissions=True)
	return {"bom_nhap": moi.name, "da_co": 0,
		"ghi_chu": ("Đã tạo bản nháp %s từ %s. %s" % (moi.name, cu.name, cau)) if cau else
			"Đã tạo bản nháp %s từ %s. Sửa dòng nguyên liệu rồi bấm "
			"Ghi sổ, bản cũ tự lui về làm bản lưu." % (moi.name, cu.name)}


def _ngoai_nhom(mon, cac_ma):
	"""([(mã, tên)] không được vào công thức của món, món có phải thành phẩm không).

	Luật lõi QT-32 (Codex #877): công thức chỉ nguyên liệu, bán thành phẩm; bao bì chỉ khi
	món đầu ra là thành phẩm. Một nguồn nhóm: de_xuat_cong_thuc.NHOM_NL_CONG_THUC."""
	from vagabond import de_xuat_cong_thuc as dx
	from vagabond.hop_qua import banh_con_cua_hop
	# v1073: hộp theo mùa ghi được đúng các bánh đã khai ở Định mức của hộp.
	cac_ma = {m for m in cac_ma or () if m} - banh_con_cua_hop(mon)
	bb = dx.la_mon_thanh_pham(mon)
	return dx.ngoai_nhom(cac_ma, bao_bi=bb), bb


def _chan_nhom(mon, cac_ma):
	from vagabond import de_xuat_cong_thuc as dx

	sai, bb = _ngoai_nhom(mon, cac_ma)
	loi = dx.cau_ngoai_nhom(sai, bb)
	if loi and bb:
		loi = loi[:7] + ["Bánh trong hộp theo mùa: khai ở mục Định mức, màn Kiểm bánh theo mùa trước, rồi thêm lại."]
	dx.chan_ngoai_nhom(loi)


@frappe.whitelist()
def banh_trong_hop(ma_item):
	"""Bánh trong MỘT hộp cho màn sửa công thức, theo Định mức mùa mới nhất (v1073):
	[{ma, ten, sl, dvt}]. Món không phải hộp thì rỗng, màn không hiện nút."""
	from vagabond.quyen_vao import kiem_doc_o
	kiem_doc_o("CTBOM", _kiem_soan)
	cong_ty = _cong_ty_doc_them()
	if cong_ty is not None and not frappe.db.exists("BOM", {"item": ma_item, "company": cong_ty}):
		frappe.throw("Món không có công thức trong công ty đang xem.", frappe.PermissionError)
	from vagabond import hop_qua
	duoc = hop_qua.banh_con_cua_hop(ma_item)
	return [x for x in hop_qua.gom_banh(hop_qua.ruot_mua_moi_nhat(ma_item)) if x["ma"] in duoc]


@frappe.whitelist()
def tao_moi(ma_item, so_luong, dvt=None, dong=None):
	"""Tạo công thức nháp mới cho một món chưa có, hoặc thêm bản đầu tiên."""
	_kiem_soan()
	if not frappe.db.exists("Item", ma_item):
		frappe.throw("Không thấy mã %s trên hệ." % ma_item)
	nhap = frappe.get_all("BOM", filters={"item": ma_item, "docstatus": 0},
		pluck="name", limit_page_length=1)
	if nhap:
		frappe.throw("Món này đang có bản nháp %s chờ duyệt, sửa tiếp bản đó."
			% nhap[0])
	if isinstance(dong, str):
		import json as _json
		dong = _json.loads(dong or "[]")
	if not dong:
		frappe.throw("Công thức phải có ít nhất một dòng nguyên liệu.")
	_chan_nhom(ma_item, [d.get("ma") for d in dong])
	chan_ngung([d.get("ma") for d in dong])
	doc = frappe.new_doc("BOM")
	doc.item = ma_item
	doc.company = frappe.db.get_single_value("Global Defaults", "default_company")
	doc.quantity = flt(so_luong) or 1
	doc.uom = dvt or frappe.db.get_value("Item", ma_item, "stock_uom")
	doc.currency = "VND"
	doc.rm_cost_as_per = "Valuation Rate"
	doc.with_operations = 0
	for d in dong:
		doc.append("items", {"item_code": d.get("ma"),
			"qty": flt(d.get("sl")), "uom": d.get("dvt") or None})
	doc.insert(ignore_permissions=True)
	return {"bom_nhap": doc.name,
		"ghi_chu": "Đã tạo bản nháp %s. Xem lại rồi bấm Ghi sổ." % doc.name}


@frappe.whitelist()
def sua_nhap(bom_nhap, so_luong=None, dong=None):
	"""Sửa dòng nguyên liệu của một bản nháp."""
	_kiem_soan()
	doc = frappe.get_doc("BOM", bom_nhap)
	if cint(doc.docstatus) != 0:
		frappe.throw("Bản %s đã ghi sổ, muốn đổi thì bấm Điều chỉnh để ra "
			"bản mới." % bom_nhap)
	if so_luong is not None and flt(so_luong) > 0:
		doc.quantity = flt(so_luong)
	if isinstance(dong, str):
		import json as _json
		dong = _json.loads(dong or "[]")
	if dong is not None:
		if not dong:
			frappe.throw("Công thức phải còn ít nhất một dòng nguyên liệu.")
		# Dòng đã có trong bản nháp giữ nguyên; chỉ xét mã mới thêm (luật lõi QT-32).
		cu = {r.item_code for r in doc.items or []}
		_chan_nhom(doc.item, [d.get("ma") for d in dong if d.get("ma") not in cu])
		doc.set("items", [])
		for d in dong:
			doc.append("items", {"item_code": d.get("ma"),
				"qty": flt(d.get("sl")), "uom": d.get("dvt") or None})
	chan_ngung([r.item_code for r in doc.items or []])
	doc.save(ignore_permissions=True)
	return {"ok": 1, "bom_nhap": doc.name, "ghi_chu": "Đã lưu bản nháp."}


def thu_tu_cha(goc, lien):
	"""Mọi công thức nằm trên `goc`, cha đứng sau con để tính giá từ dưới lên. THUẦN.

	lien: [(công thức cha, công thức con)]. Một nhân dùng ở hai tầng vẫn chỉ ra một lần."""
	cha_cua, con_cua = {}, {}
	for cha, con in lien:
		cha_cua.setdefault(con, set()).add(cha)
		con_cua.setdefault(cha, set()).add(con)
	tren, hang = set(), [goc]
	while hang:
		for c in cha_cua.get(hang.pop(), ()):
			if c != goc and c not in tren:
				tren.add(c)
				hang.append(c)
	ra = []
	while tren:
		# Vòng lặp công thức thì ERPNext đã chặn lúc ghi sổ; gặp dữ liệu hỏng thì tính hết một lượt.
		dot = sorted(x for x in tren if not con_cua[x] & tren) or sorted(tren)
		ra += dot
		tren -= set(dot)
	return ra


def _lien_dang_dung():
	"""[(cha, con)] giữa các công thức đã ghi sổ và đang dùng. Bản lưu lịch sử không vào đây."""
	ra = []
	for bang in ("BOM Item", "BOM Operation"):
		if frappe.db.has_column(bang, "bom_no"):
			ra += frappe.db.sql("""select d.parent, d.bom_no from `tab%s` d join `tabBOM` b on b.name = d.parent
				where d.parenttype = 'BOM' and ifnull(d.bom_no, '') != '' and b.docstatus = 1 and b.is_active = 1""" % bang)
	return ra


def tinh_lai_cha(bom):
	"""Việc nền: tính lại phân rã và giá vốn các công thức ĐANG DÙNG nằm trên `bom`. Chạy lại
	bao nhiêu lần cũng ra một kết quả.

	Không dùng BOM Update Log của ERPNext: việc đó đổi và tính lại cả bản lưu lịch sử."""
	from frappe.utils.synchronization import filelock

	with filelock("vgb_tinh_lai_cong_thuc", timeout=900):
		# Lượt trước có thể vừa ghi trong lúc lượt này đợi khoá: mở phiên đọc mới rồi mới đọc.
		frappe.db.commit()
		for ten in thu_tu_cha(bom, _lien_dang_dung()):
			b = frappe.get_doc("BOM", ten)
			b.update_exploded_items()
			b.calculate_cost(save_updates=True)
			b.db_update()
			frappe.clear_document_cache("BOM", ten)
		frappe.db.commit()


def noi_cong_thuc_cha(moi):
	"""Công thức đang dùng hoặc còn nháp nào trỏ một bản đã tắt của món này thì chuyển sang bản
	mới. Bản lưu lịch sử giữ nguyên đường nối cũ. Trả số công thức đang dùng đã chuyển.

	Đổi đường nối ngay trong lượt ghi sổ, để không lúc nào bánh trỏ một bản đã tắt. Phân rã và
	giá vốn tính ở việc nền, vì một nhân có thể nằm trong hàng chục bánh."""
	b = frappe.db.get_value("BOM", moi, ["item", "company", "currency"], as_dict=True)
	da_tat = frappe.get_all("BOM", filters={"item": b.item, "company": b.company, "currency": b.currency,
		"docstatus": 1, "is_active": 0, "name": ["!=", moi]}, pluck="name", limit_page_length=0)
	if not da_tat:
		return 0
	dang_dung = {}
	for bang in ("BOM Item", "BOM Operation"):
		if not frappe.db.has_column(bang, "bom_no"):
			continue
		for r in frappe.db.sql("""select d.name, d.parent, d.bom_no, b.docstatus from `tab%s` d join `tabBOM` b on b.name = d.parent
			where d.parenttype = 'BOM' and d.bom_no in %%(cu)s and (b.docstatus = 0 or (b.docstatus = 1 and b.is_active = 1))""" % bang,
			{"cu": tuple(da_tat)}, as_dict=True):
			frappe.db.set_value(bang, r.name, "bom_no", moi, update_modified=False)
			frappe.clear_document_cache("BOM", r.parent)
			if r.docstatus == 1:
				dang_dung[r.parent] = r.bom_no
	for cha in sorted(dang_dung):
		frappe.get_doc("BOM", cha).add_comment("Comment", "Thành phần %s chuyển từ công thức %s sang %s." % (b.item, dang_dung[cha], moi))
	if dang_dung:
		frappe.enqueue("vagabond.cong_thuc.tinh_lai_cha", queue="long", timeout=1500, enqueue_after_commit=True, bom=moi)
	return len(dang_dung)


@frappe.whitelist()
def ghi_so(bom_nhap):
	"""Ghi sổ bản nháp thành bản đang dùng; bản trước lui về làm bản lưu."""
	_kiem_ghi_so()
	doc = frappe.get_doc("BOM", bom_nhap)
	if cint(doc.docstatus) != 0:
		frappe.throw("Bản %s không còn là nháp." % bom_nhap)
	chan_ngung([r.item_code for r in doc.items or []])
	cu = (doc.get("custom_ban_truoc") or "").strip()
	# Đặt mặc định TRƯỚC khi ghi sổ để ERPNext tự bỏ mặc định các bản khác và đổi luôn ô Công thức
	# mặc định trên Món. Đặt sau bằng db.set_value thì ô đó vẫn trỏ bản cũ (đo trên site 27/12/2026).
	dang_dung = frappe.get_all("BOM", filters={"item": doc.item, "docstatus": 1, "is_active": 1, "is_default": 1},
		pluck="name", limit_page_length=0)
	doc.is_default = doc.is_active = 1
	doc.submit()
	# Hai co is_active / is_default cua BOM cho sua sau ghi so, nen doi
	# thang bang db.set_value la duong chuan, khong lach luat gi.
	# Bản gốc có thể là một bản cũ đem sửa lại: bản đang dùng lúc này cũng phải lui, không thì
	# món có hai công thức cùng chạy.
	lui = [x for x in dict.fromkeys([cu] + dang_dung) if x and x != doc.name and frappe.db.exists("BOM", x)]
	for x in lui:
		frappe.db.set_value("BOM", x, {"is_default": 0, "is_active": 0})
	so_cha = noi_cong_thuc_cha(doc.name)
	cu = ", ".join(lui)
	doc.add_comment("Comment", "Ghi sổ%s." % (", thay bản %s" % cu if cu else ""))
	for x in lui:
		frappe.get_doc("BOM", x).add_comment("Comment", "Bản %s đã ghi sổ thay công thức này." % doc.name)
	frappe.db.commit()
	loi = "Đã ghi sổ %s thành bản đang dùng." % doc.name
	if cu:
		loi += " Bản cũ %s lui về làm bản lưu, vẫn tra lại được." % cu
	if so_cha:
		loi += " %d công thức dùng món này đã chuyển sang bản mới, giá vốn cập nhật sau ít phút." % so_cha
	return {"ok": 1, "bom": doc.name, "ban_cu": cu, "ghi_chu": loi}


@frappe.whitelist()
def bo_nhap(bom_nhap):
	"""Bỏ một bản nháp tạo nhầm. Chỉ nháp mới bỏ được."""
	_kiem_soan()
	ds = cint(frappe.db.get_value("BOM", bom_nhap, "docstatus"))
	if ds != 0:
		frappe.throw("Bản %s đã ghi sổ, không bỏ được. Muốn thay thì Điều "
			"chỉnh ra bản mới." % bom_nhap)
	frappe.delete_doc("BOM", bom_nhap, ignore_permissions=True)
	return {"ok": 1, "ghi_chu": "Đã bỏ bản nháp %s." % bom_nhap}


def _cong_ty_doc_them():
	if _vai_xem() & set(frappe.get_roles()):
		return None
	from vagabond.ncc import _cong_ty_doc
	return _cong_ty_doc()


def _kiem_bom_doc(name, cong_ty):
	if cong_ty is not None and not frappe.db.exists("BOM", {"name": name, "company": cong_ty}):
		frappe.throw("Công thức không thuộc công ty đang xem.", frappe.PermissionError)


def _chuoi_doc(name, cong_ty):
	if cong_ty is None:
		return _chuoi_bom(name)
	ra = []
	while name and name not in ra and len(ra) < 30:
		if not frappe.db.exists("BOM", {"name": name, "company": cong_ty}):
			break
		ra.append(name)
		name = frappe.db.get_value("BOM", name, "custom_ban_truoc")
	return ra


def _lich_su_doc(cac, cong_ty, *args):
	if cong_ty is None:
		return _lich_su_cua(cac, *args)
	# Nội dung Version/Comment có thể chứa giá vốn hoặc lời tự do.
	loc = {"ref_doctype": "BOM", "docname": ["in", cac]}
	if args and args[0]:
		loc["creation"] = ["between", [args[0], str(args[1]) + " 23:59:59"]]
	if len(args) > 2 and args[2]:
		loc["owner"] = args[2]
	return [{"bom": d.docname, "luc": str(d.creation), "nguoi": "", "email": "", "cau": ["Đã cập nhật công thức."]}
		for d in frappe.get_all("Version", filters=loc, fields=["docname", "creation"], order_by="creation desc", limit_page_length=0)]


def _ban_cung_cong_ty(data, cong_ty):
	try:
		d = json.loads(data or "{}")
		return isinstance(d, dict) and d.get("company") == cong_ty
	except (ValueError, TypeError):
		return False
