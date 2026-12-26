"""Bánh làm để chụp hình, quay phim (v1073): từ Phiếu yêu cầu sản xuất tới phiếu xuất dùng nội bộ.

Anh Việt chọn 26/12/2026: mở rộng Phiếu yêu cầu sản xuất, không thêm màn. Marketing lập MỘT phiếu
có mục đích Chụp hình; bill bếp ghi KHÔNG BÁN; bếp làm xong thì Marketing nhận tin và phiếu xuất dùng
được soạn sẵn ở dạng nháp. Quản lý kho vẫn là người ghi sổ (như mọi phiếu xuất dùng nội bộ).

Khi nào soạn:
- phiếu Sản xuất ghi sổ mà thành phẩm vào đúng kho nhận của yêu cầu (lệnh nối với yêu cầu, hoặc
  yêu cầu đã tới ngày cần);
- bếp bấm Xác nhận đã giao ở Bảng bếp;
- người dùng bấm Soạn phiếu xuất dùng trong phiếu yêu cầu.
Kho chưa đủ bánh thì chưa soạn: phiếu xuất dùng không bao giờ vượt tồn.

Phiếu nào đã soạn, mỗi dòng bao nhiêu, nằm ở ô vgb_phieu_chup trên yêu cầu. Mọi lượt soạn đi qua
_soan_rieng: mở giao dịch mới, khoá dòng kho rồi mới đọc tồn và phiếu nháp. Hai lượt cùng kho phải nối
nhau, nên không ra hai phiếu cho một yêu cầu, cũng không hứa một cái bánh cho hai yêu cầu (Codex #1052).
Móc của bếp chỉ XẾP việc chạy sau khi bếp ghi sổ xong, không tự khoá gì.
"""

import json

import frappe
from frappe.utils import add_days, cint, flt, getdate, nowdate

from vagabond import bo_phan, chung_tu, kenh_zalo, xuat_kho, xuat_noi_bo
from vagabond.loi_csdl import chet_giao_dich

MR = "Material Request"
CHUP_HINH = "marketing"  # trùng mã mục đích của xuat_noi_bo.MUC_DICH: hai phiếu cùng một mục đích
MUC_DICH = {"": "Để bán", CHUP_HINH: "Chụp hình, quay phim"}
SAI_SO = 0.0001
QUA_NGAY = 60  # yêu cầu cũ hơn số ngày này thì không tự soạn nữa, muốn thì bấm tay

TRUONG_MOI = {
	MR: [
		{
			"fieldname": "vgb_muc_dich",
			"label": "Mục đích làm bánh",
			"fieldtype": "Data",
			"read_only": 1,
			"insert_after": "schedule_date",
			"description": "Máy điền khi lập phiếu trên app. Trống là để bán; marketing là chụp hình, quay phim, không bán.",
		},
		{
			"fieldname": "vgb_phieu_chup",
			"label": "Phiếu xuất dùng đã soạn (máy)",
			"fieldtype": "Small Text",
			"read_only": 1,
			"hidden": 1,
			"no_copy": 1,
			"allow_on_submit": 1,
			"ignore_xss_filter": 1,
			"insert_after": "vgb_muc_dich",
		},
	]
}


# ------------------------------------------------------------- phần thuần


def la_chup_hinh(d):
	return (d.get("material_request_type") or "") == "Manufacture" and (d.get("vgb_muc_dich") or "").strip() == CHUP_HINH


def doc_so(chuoi):
	"""{tên phiếu xuất: {tên dòng yêu cầu: số theo đơn vị kho}} từ ô vgb_phieu_chup; hỏng hay trống thì {}."""
	try:
		o = json.loads(chuoi or "{}")
	except ValueError:
		return {}
	if not isinstance(o, dict):
		return {}
	return {p: {d: flt(s) for d, s in m.items()} for p, m in o.items() if isinstance(m, dict)}


def con_phai_xuat(dong, so, bo=()):
	"""Dòng yêu cầu còn chưa nằm trên phiếu xuất nào. dong: [{name, ma, ten, dvt, sl}]; bo: phiếu đã bỏ hay huỷ."""
	da = {}
	for phieu, mon in so.items():
		if phieu in bo:
			continue
		for d, s in mon.items():
			da[d] = da.get(d, 0.0) + s
	ra = []
	for d in dong:
		con = round(flt(d["sl"]) - da.get(d["name"], 0.0), 6)
		if con > SAI_SO:
			ra.append(dict(d, con=con))
	return ra


def chia_ton(con, ton):
	"""(phần soạn được, đủ hết không). ton: {mã: tồn còn tự do}. Hai dòng cùng mã chia nhau một số tồn."""
	du, ra, het = dict(ton), [], True
	for d in con:
		lay = min(d["con"], max(du.get(d["ma"], 0.0), 0.0))
		if lay + SAI_SO < d["con"]:
			het = False
		if lay > SAI_SO:
			ra.append(dict(d, lay=round(lay, 6)))
			du[d["ma"]] = du.get(d["ma"], 0.0) - lay
	return ra, het


def den_luot(can, hom_nay, noi_lenh):
	"""Thành phẩm vừa nhập kho có phải cho yêu cầu này: lệnh nối thẳng, hoặc yêu cầu đã tới ngày cần."""
	return bool(noi_lenh) or (bool(can) and getdate(can) <= getdate(hom_nay))


# ------------------------------------------------------------- lập yêu cầu


def chuan(doc, method=None):
	"""Material Request before_validate: mã mục đích hợp lệ ở mọi cửa; bánh chụp hình thì nằm lại kho
	thành phẩm của bếp làm, chờ Marketing tới nhận."""
	ma = (doc.get("vgb_muc_dich") or "").strip()
	if ma not in MUC_DICH:
		frappe.throw("Mục đích làm bánh không đúng. Chọn Để bán hoặc Chụp hình, quay phim.")
	if ma and (doc.get("material_request_type") or "") != "Manufacture":
		ma = ""
	doc.vgb_muc_dich = ma
	if not ma:
		return
	kho = kho_thanh_pham(doc.get("custom_bep_nhan"), doc.get("company"))
	if kho:
		doc.set_warehouse = kho
		for d in doc.get("items") or []:
			d.warehouse = kho
	elif not doc.get("set_warehouse"):
		frappe.throw("%s chưa có kho thành phẩm nên chưa biết để bánh ở đâu. Chọn bếp khác hoặc báo quản lý kho." % (
			doc.get("custom_bep_nhan") or "Phiếu chưa chọn bếp làm,"))


def kho_thanh_pham(bep, cong_ty):
	"""Kho thành phẩm của một bếp; bếp chưa có kho riêng (Bếp Lab, hay chọn chung) thì rỗng."""
	from vagabond.kho_san_xuat import THANH_PHAM, bep_tu_chuoi, ten_kho_cua

	ma = bep_tu_chuoi(bep)
	if not ma:
		return ""
	ten = ten_kho_cua(ma, THANH_PHAM, " - %s" % (frappe.get_cached_value("Company", cong_ty, "abbr") or ""))
	return ten if ten and frappe.db.exists("Warehouse", ten) else ""


# ------------------------------------------------------------- soạn phiếu xuất dùng


def _dong(mr):
	return [{"name": d.name, "ma": d.item_code, "ten": d.item_name or d.item_code, "dvt": d.stock_uom,
		"sl": flt(d.stock_qty) or flt(d.qty) * (flt(d.conversion_factor) or 1)} for d in mr.items]


def _phieu_cua(so, da_khoa=False):
	"""{tên: {docstatus, vgb_huy}} của các phiếu xuất trong sổ. Phiếu đã xoá thì không có mặt.

	da_khoa: nơi gọi đang giữ khoá yêu cầu để ghi. Phiếu do lượt trước vừa lưu trong lúc mình chờ khoá thì
	lần đọc thường chưa thấy, nên phiếu vắng mặt phải đọc lại bằng khoá rồi mới coi là đã xoá."""
	if not so:
		return {}
	ra = {p.name: p for p in frappe.get_all("Stock Entry", filters={"name": ["in", list(so)]},
		fields=["name", "docstatus", "vgb_huy"], limit_page_length=0)}
	for ten in so if da_khoa else ():
		if ten not in ra:
			p = frappe.db.get_value("Stock Entry", ten, ["name", "docstatus", "vgb_huy"], as_dict=True, for_update=True)
			if p:
				ra[ten] = p
	return ra


def _bo(so, phieu):
	return {p for p in so if p not in phieu or phieu[p].docstatus == 2 or cint(phieu[p].vgb_huy)}


def _ton_tu_do(kho, con):
	"""Tồn trong kho trừ phần đang nằm trên phiếu xuất dùng nháp khác: hai yêu cầu không cùng soạn một cái bánh."""
	ma = sorted({d["ma"] for d in con})
	if not ma:
		return {}
	ton = {b.item_code: flt(b.actual_qty) for b in frappe.get_all("Bin", filters={"warehouse": kho, "item_code": ["in", ma]},
		fields=["item_code", "actual_qty"], limit_page_length=0)}
	for m, s in frappe.db.sql("""select d.item_code, sum(d.transfer_qty) from `tabStock Entry Detail` d
			join `tabStock Entry` e on e.name = d.parent
			where e.docstatus = 0 and e.purpose = 'Material Issue' and ifnull(e.vgb_huy, 0) = 0
				and ifnull(e.vgb_muc_dich_xuat, '') = %s and d.s_warehouse = %s and d.item_code in %s
			group by d.item_code""", (CHUP_HINH, kho, ma)):
		ton[m] = ton.get(m, 0.0) - flt(s)
	return ton


def _soan(ten, can_du=True):
	"""Soạn một phiếu xuất dùng NHÁP cho phần chưa xuất của yêu cầu. Trả tên phiếu, rỗng nếu chưa soạn được.

	can_du: máy tự soạn thì chờ đủ cả phiếu; người bấm tay thì có bao nhiêu soạn bấy nhiêu."""
	khoa = frappe.db.get_value(MR, ten, ["name", "docstatus", "status", "vgb_phieu_chup"], as_dict=True, for_update=True)
	mr = frappe.get_doc(MR, ten) if khoa else None
	if not mr or not la_chup_hinh(mr) or khoa.docstatus != 1 or khoa.status in ("Stopped", "Cancelled") or not mr.set_warehouse:
		return ""
	so = doc_so(khoa.vgb_phieu_chup)
	con = con_phai_xuat(_dong(mr), so, _bo(so, _phieu_cua(so, True)))
	lay, het = chia_ton(con, _ton_tu_do(mr.set_warehouse, con))
	if not lay or (can_du and not het):
		return ""
	chiu = (mr.get("bo_phan_yeu_cau") or "").strip()
	if not bo_phan.la_bo_phan_hop_le(chiu):
		chiu = xuat_noi_bo.bo_phan_goi_y(CHUP_HINH)
	doc = xuat_noi_bo.dung_nhap(mr.set_warehouse, xuat_noi_bo.muc_dich_theo_ma(CHUP_HINH), chiu, "Theo %s" % mr.name,
		[{"ma": d["ma"], "sl": d["lay"], "them": {"uom": d["dvt"], "stock_uom": d["dvt"], "conversion_factor": 1,
			"material_request": mr.name, "material_request_item": d["name"]}} for d in lay], mr.company)
	# Người xin bánh đứng tên phiếu: thấy ở Việc cần làm của mình, bỏ được khi không dùng nữa.
	frappe.db.set_value("Stock Entry", doc.name, "owner", mr.owner, update_modified=False)
	so[doc.name] = {d["name"]: d["lay"] for d in lay}
	frappe.db.set_value(MR, mr.name, "vgb_phieu_chup", json.dumps(so), update_modified=False)
	return doc.name


def _an_toan(viec, ham):
	"""Việc máy làm thêm không được chặn bếp: lùi đúng phần của nó, ghi lỗi, dẹp hộp báo lỗi. Lỗi làm chết
	cả giao dịch thì để đi lên."""
	diem, dau = "vgb_chup_hinh", len(frappe.local.message_log or [])
	try:
		frappe.db.savepoint(diem)
		return ham()
	except Exception as e:
		if chet_giao_dich(e):
			raise
		frappe.db.rollback(save_point=diem)
		frappe.local.message_log = (frappe.local.message_log or [])[:dau]
		frappe.log_error(frappe.get_traceback(), "Bánh chụp hình: %s" % viec)
	return ""


def _soan_rieng(ten, can_du=True):
	"""Cửa DUY NHẤT để soạn. Chốt giao dịch đang có để lần đọc sau khoá thấy số mới nhất, không phải ảnh
	chụp cũ; khoá dòng kho để các yêu cầu cùng kho soạn lần lượt; xong thì chốt, nhả khoá ngay."""
	kho = frappe.db.get_value(MR, ten, "set_warehouse")
	frappe.db.commit()
	# Câu ĐẦU TIÊN của giao dịch mới phải là câu khoá: đọc thường trước đó là mở ảnh chụp trước khi chờ khoá.
	frappe.db.sql("select name from `tabWarehouse` where name = %s for update", (kho or "",))
	phieu = _soan(ten, can_du)
	frappe.db.commit()
	return phieu


def _xep(ds, bao_ca=0):
	frappe.enqueue("vagabond.banh_chup_hinh.viec_soan", queue="short", enqueue_after_commit=True, ds=ds, bao_ca=bao_ca)


def viec_soan(ds, bao_ca=0):
	"""Việc nền sau khi bếp ghi sổ: soạn cho từng yêu cầu rồi báo người xin. bao_ca: báo cả khi chưa soạn được."""
	for ten in ds:
		phieu = ""
		try:
			phieu = _soan_rieng(ten)
		except Exception:
			frappe.db.rollback()
			frappe.log_error(frappe.get_traceback(), "Bánh chụp hình: soạn phiếu xuất dùng cho %s" % ten)
		if phieu or bao_ca:
			_bao_xong(ten, phieu)
			frappe.db.commit()


def khi_san_xuat(doc, method=None):
	"""Stock Entry on_submit: thành phẩm vừa vào kho, xem có phải bánh Marketing đang chờ không."""
	if doc.get("purpose") != "Manufacture":
		return
	vao = {(d.item_code, d.t_warehouse) for d in doc.get("items") or [] if cint(d.get("is_finished_item")) and d.t_warehouse}
	if vao:
		_an_toan("tìm yêu cầu đang chờ khi hoàn tất lệnh", lambda: _sau_san_xuat(doc, vao))


def _sau_san_xuat(doc, vao):
	noi = frappe.db.get_value("Work Order", doc.work_order, "material_request") if doc.get("work_order") else None
	ds = []
	for p in frappe.get_all(MR, filters={"vgb_muc_dich": CHUP_HINH, "docstatus": 1, "material_request_type": "Manufacture",
			"status": ["not in", ["Stopped", "Cancelled"]], "set_warehouse": ["in", sorted({k for _, k in vao})],
			"schedule_date": [">=", add_days(nowdate(), -QUA_NGAY)]},
			fields=["name", "schedule_date", "set_warehouse"], order_by="schedule_date asc, creation asc", limit_page_length=0):
		mon = {m for m, k in vao if k == p.set_warehouse}
		if den_luot(p.schedule_date, nowdate(), noi == p.name) and frappe.db.exists("Material Request Item",
				{"parent": p.name, "item_code": ["in", sorted(mon)]}):
			ds.append(p.name)
	if ds:
		_xep(ds)


def khi_sua(doc, method=None):
	"""Material Request on_update_after_submit: bếp vừa bấm Xác nhận đã giao ở Bảng bếp."""
	if la_chup_hinh(doc) and doc.get("trang_thai_bep") == "Đã xong" and doc.has_value_changed("trang_thai_bep"):
		_an_toan("xếp việc soạn khi bếp báo xong", lambda: _xep([doc.name], 1))


def khi_huy(doc, method=None):
	"""Material Request on_cancel: phiếu xuất dùng còn nháp của yêu cầu này cũng bỏ theo."""
	if la_chup_hinh(doc):
		_an_toan("bỏ phiếu xuất dùng của yêu cầu đã huỷ", lambda: _bo_nhap(doc))


def _bo_nhap(doc):
	so = doc_so(frappe.db.get_value(MR, doc.name, "vgb_phieu_chup", for_update=True))
	for p in _phieu_cua(so, True).values():
		if p.docstatus == 0 and not cint(p.vgb_huy):
			chung_tu.danh_dau_huy(frappe.get_doc("Stock Entry", p.name), "Yêu cầu sản xuất %s đã huỷ" % doc.name)


def _bao_xong(ten, phieu):
	"""Tin cho đúng người xin bánh, một lần mỗi yêu cầu."""
	from vagabond.tin_kho import _app, dong_hang, hang_tu_items, ten_kho

	mr = frappe.get_doc(MR, ten)
	dong = ["Phiếu %s, nhận tại %s" % (mr.name, ten_kho(mr.set_warehouse))] + dong_hang(hang_tu_items(mr.items))
	dong.append("Phiếu xuất dùng %s đã soạn sẵn, quản lý kho ghi sổ." % phieu if phieu
		else "Phiếu xuất dùng sẽ được soạn khi bếp hoàn tất lệnh sản xuất.")
	kenh_zalo.bao("viec", "don_web", "Bánh chụp hình đã xong, mời tới bếp nhận", dong,
		link=_app("/phieu-yeu-cau-san-xuat?mo=%s" % mr.name), khoa="chup-xong:%s" % mr.name, ma_tin="mkt_banh_chup_xong",
		nguoi_giu=[[mr.owner]], vao_nhom=0)


# ------------------------------------------------------------- cửa của màn Phiếu yêu cầu sản xuất


def _mo(phieu):
	mr = frappe.get_doc(MR, phieu)
	mr.check_permission("read")
	if not la_chup_hinh(mr):
		frappe.throw("Phiếu này không phải bánh chụp hình.")
	return mr


@frappe.whitelist()
def tinh_trang(phieu=None):
	"""Các phiếu xuất dùng của yêu cầu, và còn soạn được nữa không."""
	mr = _mo(phieu)
	so = doc_so(mr.get("vgb_phieu_chup"))
	p = _phieu_cua(so)
	con = con_phai_xuat(_dong(mr), so, _bo(so, p))
	mo = mr.docstatus == 1 and mr.status not in ("Stopped", "Cancelled")
	lay = chia_ton(con, _ton_tu_do(mr.set_warehouse, con))[0] if mo and mr.set_warehouse else []
	return {
		"phieu": [{"name": n, "tt": "Đã bỏ" if n in _bo(so, p) else ("Đã ghi sổ" if p[n].docstatus == 1 else "Chờ ghi sổ")}
			for n in so if n in p],
		"con": len(con) if mo else 0,
		"soan_duoc": 1 if lay and xuat_kho.VAI_XUAT & set(frappe.get_roles()) else 0,
	}


@frappe.whitelist(methods=["POST"])
def soan(phieu=None):
	"""Nút Soạn phiếu xuất dùng: kho có bao nhiêu soạn bấy nhiêu."""
	xuat_kho._duoc_xuat()
	_mo(phieu)
	ten = _soan_rieng(phieu, can_du=False)
	if not ten:
		frappe.throw("Chưa soạn được: bánh chưa có trong kho thành phẩm của bếp, hoặc phiếu xuất dùng đã soạn đủ. "
			"Bếp hoàn tất lệnh sản xuất rồi thì mở lại phiếu này.")
	return {"name": ten}
