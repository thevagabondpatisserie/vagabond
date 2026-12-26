"""Tuỳ biến ruột hộp quà ngay trên dòng báo giá.

Việc thật ngày 21/08/2026: khách đặt 25 hộp Moongarden nhưng không ăn được
sầu riêng, xin đổi sang hạt dẻ long nhãn và chịu phụ thu. Anh Việt chốt
"Được em, code thì chỉnh được".

CHỖ ĐỀ BÀI KHÔNG KHỚP DỮ LIỆU THẬT
----------------------------------
Đề bài nói "Product Bundle đang bị khoá cứng". Tra ra thì khác: cả hệ thống
đang có ĐÚNG 0 bản ghi Product Bundle, và `BASS00038 - HỘP MOONGARDEN, năm
2026` chỉ là một Item bán hàng bình thường, không Product Bundle, không BOM,
không Vagabond Combo. Nghĩa là hệ thống chưa hề biết trong hộp có bánh gì,
nên không phải bung không được mà là chưa có ruột để bung.

Vậy nên chỗ này làm hai tầng:

  Tầng MASTER, dùng chung mọi đơn: `Product Bundle` chuẩn của ERPNext, mỗi
  hộp một bản ghi, liệt kê bánh trong hộp. Đây là danh mục, KHÔNG bao giờ bị
  đơn hàng sửa vào.

  Tầng ĐƠN, riêng từng dòng báo giá: một bản CHÉP của ruột, cất dạng JSON ở
  ô `ruot_hop` của dòng. Sales đổi món, bớt món, thêm món, gõ phụ thu - tất
  cả nằm trong bản chép này. Mã hộp gốc trong danh mục không suy suyển.

VÌ SAO KHÔNG BUNG THÀNH NHIỀU DÒNG HÀNG
---------------------------------------
Đơn 25 hộp cho khách doanh nghiệp phải xuất hoá đơn đúng một dòng "Hộp
Moongarden x25" theo giá bán hộp. Bung thành từng cái bánh là đổi cả tờ hoá
đơn điện tử, mà hoá đơn đã gửi cơ quan thuế thì không sửa lại được (luật anh
Việt chốt 13/08/2026). Nên dòng hàng giữ nguyên MỘT dòng, phụ thu cộng vào
đơn giá của chính dòng đó, còn ruột đi kèm để bếp biết làm gì và kế toán
tính được giá thành.

Đổi lại được nếu sau này anh Việt muốn in ruột ra hoá đơn: dữ liệu ruột đã
nằm sẵn ở dạng danh sách món, chỉ khác cách vẽ ra giấy.
"""

import json

import frappe
from frappe.utils import cint, flt

# AI SỬA ĐƯỢC BÁO GIÁ THÌ TUỲ BIẾN ĐƯỢC HỘP TRÊN CHÍNH BÁO GIÁ ĐÓ.
#
# Ngày 21/08/2026 Loan Anh mở màn báo giá, bấm chip Tuỳ biến hộp và bị chặn,
# dù chị ấy sửa báo giá bình thường mỗi ngày. Lý do: chỗ này tự chế ra một
# danh sách vai riêng và bỏ sót "Sales User" - đúng vai mà Loan Anh đang giữ.
# Anh Việt thêm "Sales Manager" cho chị ấy vẫn không ăn, vì ô nhập vai không
# lưu và vì kể cả có lưu thì đó cũng là chữa triệu chứng.
#
# Nên bỏ hẳn danh sách riêng, dùng thẳng `bao_gia.QUYEN_SUA`. Tuỳ biến hộp
# không phải một quyền mới: nó là sửa một dòng của tờ báo giá. Hai danh sách
# cho cùng một việc thì sớm muộn cũng lệch nhau, và người chịu là Sales.
def _quyen_sua():
	from vagabond.bao_gia import QUYEN_SUA

	return set(QUYEN_SUA)

# Nhóm hàng nào được coi là hộp quà có ruột. Để rộng vừa đủ: nhóm mùa vụ và
# nhóm hộp quà. Món ngoài nhóm này vẫn khai ruột được nếu có Product Bundle,
# bảng này chỉ quyết định app có gợi ý nút Tuỳ biến hay không.
NHOM_HOP = ("Hộp bánh theo mùa", "Hộp quà", "Set quà tặng")

TRUONG_MOI = {"Bao Gia Dong": [
	{
		"fieldname": "ruot_hop", "label": "Ruột hộp (JSON)",
		"fieldtype": "Long Text", "insert_after": "ck_tien_dong",
		"description": "Danh sách bánh bên trong hộp của RIÊNG dòng này. "
			"Sales sửa trên app, mã hộp gốc trong danh mục không đổi.",
	},
	{
		"fieldname": "phu_thu_hop", "label": "Phụ thu tuỳ biến",
		"fieldtype": "Currency", "insert_after": "ruot_hop",
		"description": "Tiền cộng thêm cho một hộp do khách đổi vị. Đã nằm "
			"trong đơn giá của dòng, ô này chỉ để tra lại về sau.",
	},
]}


# ---------------------------------------------------------------- phép thuần


def doc_ruot(s):
	"""Đọc chuỗi JSON ruột hộp ra danh sách. Hỏng thì trả danh sách rỗng chứ
	không nổ: một ô dữ liệu gõ sai không được làm rớt cả tờ báo giá."""
	if not s:
		return []
	if isinstance(s, list):
		return list(s)
	try:
		v = json.loads(s)
	except Exception:
		return []
	return v if isinstance(v, list) else []


def chuan_ruot(ruot):
	"""Nắn danh sách ruột về đúng bốn khoá, bỏ dòng rác.

	Giữ nguyên thứ tự Sales xếp: thứ tự món trong hộp là thứ tự xếp bánh,
	bếp đọc theo đó.
	"""
	ra = []
	for d in (ruot or []):
		if not isinstance(d, dict):
			continue
		ma = (d.get("ma") or "").strip()
		ten = (d.get("ten") or "").strip()
		if not ma and not ten:
			continue
		sl = flt(d.get("sl"))
		if sl <= 0:
			sl = 1
		ra.append({
			"ma": ma,
			"ten": ten or ma,
			"sl": sl,
			"ghi_chu": (d.get("ghi_chu") or "").strip(),
		})
	return ra


def da_doi_ruot(goc, moi):
	"""Ruột của dòng có khác bản gốc trong danh mục không."""
	g = [(x["ma"], x["sl"]) for x in chuan_ruot(goc)]
	m = [(x["ma"], x["sl"]) for x in chuan_ruot(moi)]
	return sorted(g) != sorted(m)


def so_mon(ruot):
	"""Tổng số bánh trong hộp, để đối chiếu với số bánh chuẩn của hộp."""
	return sum(flt(x.get("sl")) for x in chuan_ruot(ruot))


def don_gia_sau_phu_thu(don_gia_goc, phu_thu):
	"""Đơn giá một hộp sau khi cộng phụ thu tuỳ biến.

	Phụ thu ÂM cũng nhận: khách bỏ bớt một bánh thì trừ tiền, và trừ tiền
	cũng là một kiểu tuỳ biến. Chỉ chặn cho giá xuống dưới 0.
	"""
	g = flt(don_gia_goc) + flt(phu_thu)
	return g if g > 0 else 0.0


# BÁNH TRONG HỘP ĐỀU 80 GRAM NÊN ĐỔI NGANG THÌ KHÔNG BÙ TIỀN.
#
# Anh Việt chốt 21/08/2026: "nếu đổi bánh thì đổi ngang thôi chứ không bù
# thêm tiền, bánh vẫn đều là loại 80 grams hết mà". Nên ô phụ thu chỉ có
# nghĩa khi SỐ MÓN đổi, tức khách thêm bánh hoặc bớt bánh. Đổi món này lấy
# món kia mà vẫn đủ số thì phụ thu phải là 0.
#
# Chốt câu nhắc ở máy chủ chứ không viết cứng trên điện thoại (QT-19), và
# chỉ NHẮC chứ không chặn: vẫn có ca thật khách xin thêm một bánh và tự
# nguyện trả tiền, chặn cứng là làm khó Sales.
def doi_ngang(goc, moi):
	"""Lần tuỳ biến này có phải đổi ngang không: tổng số món giữ nguyên."""
	return so_mon(goc) == so_mon(moi)


def nhac_phu_thu(goc, moi, phu_thu):
	"""Câu nhắc cạnh ô phụ thu. Chuỗi rỗng nghĩa là không có gì phải nhắc."""
	sg, sm = so_mon(goc), so_mon(moi)
	if sg == sm:
		if flt(phu_thu):
			return ("Đổi ngang %s món mà vẫn đang ghi phụ thu. Bánh trong hộp "
				"đều loại 80 gram nên đổi ngang thì để 0, kiểm lại giúp."
				% _so(sm))
		return ""
	if sm > sg:
		return ("Hộp chuẩn %s món, hộp này %s món. Khách thêm bánh thì ghi "
			"phụ thu dương cho đúng." % (_so(sg), _so(sm)))
	return ("Hộp chuẩn %s món, hộp này %s món. Khách bớt bánh thì ghi phụ thu "
		"ÂM để trừ tiền." % (_so(sg), _so(sm)))


def mo_ta_thay_doi(goc, moi):
	"""Một câu tiếng Việt tả đúng chỗ khác nhau, để in lên báo giá và cho
	bếp đọc. Trả chuỗi rỗng nếu không đổi gì."""
	g = {x["ma"]: x for x in chuan_ruot(goc)}
	m = {x["ma"]: x for x in chuan_ruot(moi)}
	bo = [g[k]["ten"] for k in g if k not in m]
	them = [m[k]["ten"] for k in m if k not in g]
	doi_sl = []
	for k in m:
		if k in g and flt(m[k]["sl"]) != flt(g[k]["sl"]):
			doi_sl.append("%s %s thành %s" % (m[k]["ten"],
				_so(g[k]["sl"]), _so(m[k]["sl"])))
	phan = []
	if bo and them:
		phan.append("đổi %s sang %s" % (", ".join(bo), ", ".join(them)))
	else:
		if bo:
			phan.append("bỏ %s" % ", ".join(bo))
		if them:
			phan.append("thêm %s" % ", ".join(them))
	if doi_sl:
		phan.append("đổi số lượng " + ", ".join(doi_sl))
	return "; ".join(phan)


def _so(v):
	v = flt(v)
	return str(int(v)) if v == int(v) else str(v)


def gom_banh(ruot):
	"""Bánh trong một hộp: cộng dồn mã khai hai dòng, bỏ dòng trống hay số 0. THUẦN (v1073)."""
	ra = {}
	for d in ruot or []:
		ma, sl = str(d.get("ma") or "").strip(), flt(d.get("sl"))
		if not ma or sl <= 0:
			continue
		o = ra.setdefault(ma, {"ma": ma, "ten": d.get("ten") or ma, "sl": 0.0, "dvt": d.get("dvt") or ""})
		o["sl"] += sl
	return list(ra.values())


def dat_dong_banh_con(dong, banh_con):
	"""Dòng bánh con trong công thức hộp: trừ đúng cái bánh đã làm xong, không phân rã ra bột,
	đường lần nữa (bánh con đã trừ nguyên liệu ở lệnh sản xuất của nó). THUẦN (v1073).
	Trả số dòng đã đổi."""
	doi = 0
	for d in dong or []:
		if d.get("item_code") not in banh_con:
			continue
		if cint(d.get("do_not_explode")) and not d.get("bom_no") and not cint(d.get("is_phantom_item")):
			continue
		d.do_not_explode, d.bom_no, d.is_phantom_item = 1, "", 0
		doi += 1
	return doi


# ------------------------------------------------------- phần chạm hệ thống


def ruot_mua_moi_nhat(ma_hop):
	"""Bánh trong hộp theo Định mức của mùa mới nhất có khai hộp này: [{ma, ten, sl}]."""
	ma_hop = str(ma_hop or "").strip()
	if not ma_hop:
		return []
	return frappe.db.sql(
		"""select d.ma_banh as ma, coalesce(nullif(i.item_name, ''), nullif(d.ten_banh, ''), d.ma_banh) as ten,
			d.so_luong as sl, i.stock_uom as dvt
		from `tabVagabond Mua Vu Dinh Muc` d
		join `tabItem` i on i.name = d.ma_banh
		where d.ma_hop = %(ma)s and d.parenttype = 'Vagabond Mua Vu' and d.parent = (
			select m.name from `tabVagabond Mua Vu` m
			join `tabVagabond Mua Vu Dinh Muc` x on x.parent = m.name and x.parenttype = 'Vagabond Mua Vu'
			where x.ma_hop = %(ma)s order by m.tu_ngay desc, m.creation desc limit 1)
		order by d.idx""", {"ma": ma_hop}, as_dict=True)


def banh_con_theo_hop(cac_ma):
	"""{mã hộp: {mã bánh con}} được vào công thức của hộp (v1073, ngoại lệ duy nhất của QT-32).

	MỘT nguồn: Định mức trên màn Kiểm bánh theo mùa, mọi mùa đã khai hộp đó. Món không phải
	hộp thì không có khoá, luật lõi giữ nguyên. Định mức nhận mã bất kỳ, nên ở đây chỉ lấy mã
	thành phẩm: công cụ, dịch vụ lỡ khai vào Định mức vẫn bị QT-32 chặn (Codex PR 1053)."""
	from vagabond.kho_san_xuat import TIEN_TO_THANH_PHAM

	cac_ma = sorted({str(m).strip() for m in cac_ma or () if m and str(m).strip()})
	ra = {}
	if not cac_ma:
		return ra
	for d in frappe.get_all("Vagabond Mua Vu Dinh Muc", filters={"ma_hop": ["in", cac_ma],
			"parenttype": "Vagabond Mua Vu"}, fields=["ma_hop", "ma_banh"], limit_page_length=0):
		ma = str(d.get("ma_banh") or "")
		if ma.upper().startswith(TIEN_TO_THANH_PHAM) and ma != d.get("ma_hop"):
			ra.setdefault(d.get("ma_hop"), set()).add(ma)
	return ra


def banh_con_cua_hop(ma_hop):
	"""Bánh con của một hộp, xem banh_con_theo_hop. Tập rỗng khi món không phải hộp."""
	ma_hop = str(ma_hop or "").strip()
	return banh_con_theo_hop([ma_hop]).get(ma_hop, set())


def giu_dong_banh_con(doc, method=None):
	"""Hook before_validate BOM (Desk lẫn app): xem dat_dong_banh_con."""
	if cint(doc.get("docstatus")) > 1:
		return
	con = banh_con_cua_hop(doc.get("item"))
	if con:
		dat_dong_banh_con(doc.get("items"), con)


def _chan():
	if not set(frappe.get_roles()) & _quyen_sua():
		frappe.throw(
			"Tài khoản này không sửa được báo giá nên cũng không tuỳ biến hộp "
			"được. Nhờ quản lý cấp vai Sales rồi thử lại.")


def _ruot_tu_mua_vu(ma_mon):
	"""Ruột hộp đọc từ bảng ĐỊNH MỨC MÙA VỤ - nguồn sự thật của hàng mùa vụ.

	Bảng `Vagabond Mua Vu Dinh Muc` do Sales khai ngay trên màn Kiểm bánh
	theo mùa từ v205, và chính chốt chặn bán lố đang đọc nó. Nên đây mới là
	nơi giữ ruột hộp, không phải Product Bundle.
	"""
	dong = frappe.get_all("Vagabond Mua Vu Dinh Muc", filters={
		"ma_hop": ma_mon, "parenttype": "Vagabond Mua Vu",
	}, fields=["ma_banh", "ten_banh", "so_luong", "parent"],
		order_by="idx asc")
	if not dong:
		return None, None
	return [{
		"ma": d.ma_banh, "ten": d.ten_banh or d.ma_banh, "sl": d.so_luong or 1,
	} for d in dong], dong[0].parent


@frappe.whitelist()
def ruot_goc(ma_mon):
	"""Ruột chuẩn của một hộp.

	Đọc hai nguồn theo thứ tự: ĐỊNH MỨC MÙA VỤ trước, Product Bundle sau.
	Chưa khai ở đâu cả thì trả danh sách rỗng kèm lời nhắc, KHÔNG đoán bừa
	món nào nằm trong hộp.

	VÌ SAO MÙA VỤ ĐI TRƯỚC PRODUCT BUNDLE
	-------------------------------------
	Định mức mùa vụ là nơi Sales đã khai thật từ v205 (13 dòng cho hai hộp
	Trung thu 2026) và là nơi chốt chặn bán lố đang đọc. Khai thêm một bản
	Product Bundle nữa là hai bảng cùng nói về một hộp, và hai bảng thì sớm
	muộn cũng lệch nhau.

	Thêm nữa ERPNext TỪ CHỐI tạo Product Bundle cho món đang theo tồn kho:
	`product_bundle.validate_main_item` ném "Parent Item {0} must not be a
	Stock Item". Hai hộp Trung thu đều đang theo tồn và PHẢI giữ như vậy, vì
	hạn mức mùa vụ và chốt chặn bán lố đều đếm trên tồn của chính cái hộp.
	Tắt cờ đó đi là gãy luôn phần Kiểm bánh theo mùa.

	Product Bundle giữ lại làm đường thứ hai cho hộp quà KHÔNG theo tồn, ví
	dụ set quà ghép từ hàng có sẵn.
	"""
	_chan()
	ma_mon = (ma_mon or "").strip()
	if not ma_mon:
		return {"ma_mon": "", "ruot": [], "co_khai": 0}

	ruot, mua = _ruot_tu_mua_vu(ma_mon)
	if ruot:
		return {"ma_mon": ma_mon, "co_khai": 1, "nguon": "mua_vu",
			"mua_vu": mua, "ruot": chuan_ruot(ruot)}

	pb = frappe.db.get_value("Product Bundle", {"new_item_code": ma_mon}, "name")
	if not pb:
		return {
			"ma_mon": ma_mon, "ruot": [], "co_khai": 0, "nguon": "",
			"nhac": "Hộp này chưa khai ruột ở đâu cả. Vào app, màn Kiểm bánh "
				"theo mùa, mục Định mức, khai bánh trong hộp %s. Khai một lần, "
				"mọi báo giá về sau dùng chung." % ma_mon,
		}
	dong = frappe.get_all("Product Bundle Item", filters={"parent": pb},
		fields=["item_code", "description", "qty"], order_by="idx asc")
	ten = {}
	ma_ds = [d.item_code for d in dong if d.item_code]
	if ma_ds:
		for it in frappe.get_all("Item", filters={"name": ["in", ma_ds]},
				fields=["name", "item_name"]):
			ten[it.name] = it.item_name
	return {
		"ma_mon": ma_mon, "co_khai": 1, "nguon": "product_bundle", "bundle": pb,
		"ruot": chuan_ruot([{
			"ma": d.item_code,
			"ten": ten.get(d.item_code) or d.description or d.item_code,
			"sl": d.qty,
		} for d in dong]),
	}


@frappe.whitelist()
def mon_thay_the(tim=None, gioi_han=40):
	"""Danh sách bánh Sales có thể chọn để thay vào hộp.

	Chỉ trả món ĐANG BÁN và không phải chính hộp quà, để khỏi lồng hộp vào
	hộp.
	"""
	_chan()
	dk = {"disabled": 0, "is_sales_item": 1}
	tim = (tim or "").strip()
	loc = [["Item", k, "=", v] for k, v in dk.items()]
	loc.append(["Item", "item_group", "not in", list(NHOM_HOP)])
	from vagabond import tim_kiem

	# v583: tim theo tung tu, bo dau, bo dau cau (tim_kiem.py).
	ds = frappe.get_all("Item", filters=tim_kiem.them_loc(loc, "Item", tim, ["name", "item_name"]),
		fields=["name", "item_name", "item_group", "stock_uom"],
		limit=cint(gioi_han) or 40, order_by="item_name asc")
	return {"ds": [{"ma": x.name, "ten": x.item_name, "nhom": x.item_group,
		"dvt": x.stock_uom} for x in ds]}


@frappe.whitelist()
def xem_tuy_bien(ma_mon, ruot=None, don_gia_goc=0, phu_thu=0):
	"""Máy chốt số cho một lần tuỳ biến: ruột đã nắn, câu mô tả, đơn giá mới.

	Cửa này để app hỏi máy chủ thay vì tự tính trên điện thoại (QT-19).
	"""
	_chan()
	if isinstance(ruot, str):
		ruot = doc_ruot(ruot)
	goc = ruot_goc(ma_mon)
	moi = chuan_ruot(ruot if ruot is not None else goc.get("ruot"))
	return {
		"ma_mon": ma_mon,
		"ruot_goc": goc.get("ruot") or [],
		"ruot": moi,
		"co_khai_goc": goc.get("co_khai") or 0,
		"nguon_goc": goc.get("nguon") or "",
		"nhac": goc.get("nhac") or "",
		"da_doi": 1 if da_doi_ruot(goc.get("ruot"), moi) else 0,
		"mo_ta": mo_ta_thay_doi(goc.get("ruot"), moi),
		"so_mon": so_mon(moi),
		"so_mon_goc": so_mon(goc.get("ruot")),
		"doi_ngang": 1 if doi_ngang(goc.get("ruot"), moi) else 0,
		"nhac_phu_thu": nhac_phu_thu(goc.get("ruot"), moi, phu_thu),
		"don_gia_moi": don_gia_sau_phu_thu(don_gia_goc, phu_thu),
		"phu_thu": flt(phu_thu),
	}
