"""Bill bếp (v948): Yêu cầu sản xuất ghi sổ là vào hàng đợi, chương trình in ở bếp lấy về in.

Vì sao cần chương trình in: máy Xprinter chỉ nhận lệnh trong mạng nội bộ của bếp, máy chủ ở ngoài
không gọi vào được. Chương trình (cong_cu/in_bep/in_bep_tram.py) chạy ngầm trên máy tính của Sales,
chung wifi với máy in (anh Việt chọn 22/12/2026), cứ vài giây hỏi máy chủ một lần, có bill thì in rồi
báo kết quả. Phiếu gửi từ đâu (cửa hàng, điện thoại, Desk) cũng ra vì in theo hàng đợi, không theo máy
người gửi. Chạy trên hai máy tính cũng không in trùng: mỗi bill chỉ giao cho một máy.

Vòng đời một bill: Chờ in -> Đang in (đã giao cho chương trình in) -> Đã in. Chương trình không báo lại trong
GIU_VIEC giây thì giao lại, bill ghi "IN LẠI, xem đã có bill này chưa" vì có thể đã ra giấy.
Chương trình nhớ mã bill đã in nên mất mạng lúc báo kết quả không làm in trùng.

Không ghi sổ, không chạm kho.
"""

import hashlib
import hmac
import json

import frappe
from frappe.utils import add_days, add_to_date, cint, get_datetime, getdate, now_datetime, nowdate

from vagabond import in_bep_thuan as t
from vagabond.loi_csdl import chet_giao_dich

BILL = "Vagabond Bill Bep"
MAY = "Vagabond May In Bep"
HOP = "Vagabond Cai Dat In Bep"

QUYEN_XEM = {"System Manager", "Manufacturing Manager", "Manufacturing User", "Bếp phó", "Giám đốc", "AP Giám đốc"}
QUYEN_CAI = {"System Manager", "Manufacturing Manager", "Giám đốc", "AP Giám đốc"}

GIU_VIEC = 180      # giây chương trình được giữ một bill trước khi giao lại
THU_LAI = 30        # giây chờ sau một lần in hỏng (hết giấy, máy tắt)
MOI_LUOT = 3        # số bill giao mỗi lượt hỏi
NHIP = 8            # giây giữa hai lượt hỏi của chương trình in
KET_PHUT = 5        # bill chờ quá số phút này thì báo Zalo
GIU_NGAY = 60       # giữ sổ bill bao nhiêu ngày
KHOA_THAY = "vgb_hop_in_bep_thay"


def _la_ycsx(doc):
	return (doc.get("material_request_type") or "") == "Manufacture"


def _may_dang_bat():
	"""{bếp: máy in} của các bếp đang bật. Mọi nơi hỏi "bếp nào đang in" đều qua đây."""
	return {m.name: m for m in frappe.get_all(MAY, filters={"bat": 1}, fields=["name", "ip", "cong", "keu"])}


def _bep_bat():
	return list(_may_dang_bat())


def _trong(chi):
	"""Bộ lọc giới hạn hàm quét hàng đợi vào các phiếu nêu tên (ca kiểm trên site thật); None là mọi phiếu."""
	return {} if chi is None else {"phieu": ["in", list(chi) or [""]]}


def _them(phieu, bep, loai, lan=1, nguoi=None):
	b = frappe.new_doc(BILL)
	# In thử không có phiếu để chống trùng: khoá ngẫu nhiên, không đếm dòng cũ vì sổ được dọn định kỳ.
	khoa = "%s|%s|%s" % (loai, bep, frappe.generate_hash(length=12)) if loai == t.THU else "%s|%s|%s|%d" % (phieu, bep, loai, lan)
	b.update({"khoa": khoa, "phieu": phieu, "bep": bep, "loai": loai, "lan": lan,
		"trang_thai": t.CHO, "cho_den": now_datetime(), "nguoi_in_lai": nguoi})
	b.flags.ignore_permissions = True
	b.insert()
	return b.name


# ------------------------------------------------------------- hook phiếu


def khi_gui(doc, method=None):
	"""Material Request on_submit. Không bao giờ làm hỏng phiếu; chỉ ném lại lỗi đã giết giao dịch."""
	_an_toan(doc, _khi_gui)


def khi_huy(doc, method=None):
	"""Material Request on_cancel."""
	_an_toan(doc, _khi_huy)


def _an_toan(doc, ham):
	if not _la_ycsx(doc):
		return
	diem = "vgb_bill_bep"
	try:
		frappe.db.savepoint(diem)
		ham(doc)
	except Exception as e:
		if chet_giao_dich(e):
			raise
		frappe.db.rollback(save_point=diem)
		frappe.log_error(frappe.get_traceback(), "Bill bếp: chưa xếp được bill")


def _khi_gui(doc):
	for bep in t.bep_nhan(doc.get("custom_bep_nhan"), _bep_bat()):
		_them(doc.name, bep, t.MOI)


def _khi_huy(doc):
	"""Bill chưa giao cho chương trình in thì bỏ luôn, khỏi in hai tờ. Đã giao hoặc đã in thì in thêm bill HUỶ."""
	da_bao = set()
	ten = frappe.get_all(BILL, filters={"phieu": doc.name, "loai": t.MOI}, order_by="creation asc", pluck="name")
	for n in ten:
		b = frappe.db.get_value(BILL, n, ["bep", "trang_thai", "da_giao"], as_dict=True, for_update=True)
		if b.trang_thai == t.CHO and not b.da_giao:
			frappe.db.set_value(BILL, n, {"trang_thai": t.BO, "loi": "Phiếu huỷ trước khi in"})
		elif b.trang_thai != t.BO and b.bep not in da_bao:
			da_bao.add(b.bep)
			_them(doc.name, b.bep, t.HUY)


# ------------------------------------------------------------- cửa của chương trình in


def _bam(khoa):
	return hashlib.sha256((khoa or "").encode("utf-8")).hexdigest()


def _kiem_hop():
	gui = (frappe.get_request_header("X-Vagabond-Khoa") or "") if frappe.request else ""
	dang = frappe.db.get_single_value(HOP, "khoa_bam") or ""
	if not dang or len(gui) < 20 or not hmac.compare_digest(_bam(gui), dang):
		frappe.throw("Khoá chương trình in không đúng.", frappe.AuthenticationError)


@frappe.whitelist(allow_guest=True, methods=["POST"])
def lay(tim_thay=None):
	"""Chương trình in hỏi việc. Trả {nhip, viec: [{id, giao, bep, ip, cong, lenh}]}, lenh là ESC/POS base64."""
	_kiem_hop()
	_ghi_thay(tim_thay)
	return {"nhip": NHIP, "viec": _giao_viec(now_datetime())}


@frappe.whitelist(allow_guest=True, methods=["POST"])
def bao(ket_qua=None):
	"""Chương trình in báo kết quả. ket_qua: [{id, giao, ok, loi, khong_ro}]. Trả id đã ghi nhận."""
	_kiem_hop()
	try:
		ds = json.loads(ket_qua) if isinstance(ket_qua, str) else (ket_qua or [])
	except ValueError:
		ds = []
	ds = [k for k in ds if isinstance(k, dict)] if isinstance(ds, list) else []
	return {"da_nhan": [k.get("id") for k in ds[:50] if _ghi_ket_qua(k)]}


def _ghi_thay(tim_thay):
	"""Lần gọi gần nhất nằm ở cache, không ghi cơ sở dữ liệu mỗi 8 giây."""
	cu = frappe.cache.get_value(KHOA_THAY) or {}
	try:
		ds = json.loads(tim_thay) if isinstance(tim_thay, str) else tim_thay
	except ValueError:
		ds = None
	ips = [ip for ip in ds if t.ip_noi_bo(ip)][:10] if isinstance(ds, list) else cu.get("tim_thay") or []
	frappe.cache.set_value(KHOA_THAY, {"luc": str(now_datetime()), "tim_thay": ips})


def _giao_viec(luc, chi=None):
	may = {b: m for b, m in _may_dang_bat().items() if m.ip}
	if not may:
		return []
	# Đọc KHÔNG khoá để tìm ứng viên, rồi khoá từng dòng theo tên và xét lại: quét có khoá trên cả
	# bảng sẽ chặn (hoặc deadlock với) phiếu đang ghi sổ cùng lúc.
	ung = frappe.get_all(BILL, filters={"trang_thai": ["in", [t.CHO, t.DANG]], "bep": ["in", list(may)],
		"cho_den": ["<=", luc], **_trong(chi)}, order_by="creation asc, name asc", limit_page_length=MOI_LUOT * 4, pluck="name")
	ra = []
	for ten in ung:
		if len(ra) >= MOI_LUOT:
			break
		b = frappe.db.get_value(BILL, ten, ["name", "phieu", "bep", "loai", "lan", "trang_thai", "cho_den", "da_giao",
			"nghi_trung", "creation"], as_dict=True, for_update=True)
		if not b or b.trang_thai not in (t.CHO, t.DANG) or get_datetime(b.cho_den) > luc:
			continue
		bo = _ly_do_bo(b)
		if bo:
			frappe.db.set_value(BILL, ten, {"trang_thai": t.BO, "loi": bo})
			continue
		nghi = 1 if (b.trang_thai == t.DANG or b.nghi_trung) else 0
		m = may[b.bep]
		try:
			lenh = ve_lenh(b, nghi, cint(m.keu))
		except Exception as e:
			if chet_giao_dich(e):
				raise
			frappe.log_error(frappe.get_traceback(), "Bill bếp: chưa vẽ được bill")
			frappe.db.set_value(BILL, ten, {"loi": "Chưa vẽ được bill, đã báo kỹ thuật", "cho_den": add_to_date(luc, minutes=10)})
			continue
		giao = frappe.generate_hash(length=12)
		frappe.db.set_value(BILL, ten, {"trang_thai": t.DANG, "da_giao": 1, "nghi_trung": nghi, "giao": giao,
			"cho_den": add_to_date(luc, seconds=GIU_VIEC)})
		import base64

		ra.append({"id": ten, "giao": giao, "bep": b.bep, "ip": m.ip, "cong": cint(m.cong) or 9100,
			"lenh": base64.b64encode(lenh).decode("ascii")})
	return ra


def _ly_do_bo(b):
	"""Bill không còn nên in nữa: phiếu đã xoá, đã huỷ, hay đã qua ngày cần mà máy in tắt từ hôm trước."""
	if b.loai == t.THU:
		return ""
	p = frappe.db.get_value("Material Request", b.phieu, ["docstatus", "schedule_date"], as_dict=True)
	if not p:
		return "Phiếu không còn"
	if b.loai == t.MOI and p.docstatus != 1:
		return "Phiếu huỷ trước khi in"
	if getdate(b.creation) < getdate(nowdate()) and p.schedule_date and getdate(p.schedule_date) < getdate(nowdate()):
		return "Đã qua ngày cần"
	return ""


def _ghi_ket_qua(k):
	ten = str(k.get("id") or "")
	b = frappe.db.get_value(BILL, ten, ["trang_thai", "giao", "so_lan_loi"], as_dict=True, for_update=True) if ten else None
	if not b:
		return bool(ten)  # bill đã dọn: nhận cho chương trình in thôi báo lại
	if b.trang_thai in (t.DA, t.BO):
		return True
	if cint(k.get("ok")):
		frappe.db.set_value(BILL, ten, {"trang_thai": t.DA, "in_luc": now_datetime(), "loi": ""})
		return True
	if k.get("giao") != b.giao:
		return True  # kết quả hỏng của lượt giao cũ, lượt mới đang chạy
	moi = {"trang_thai": t.CHO, "loi": str(k.get("loi") or "Máy in không trả lời")[:140], "so_lan_loi": cint(b.so_lan_loi) + 1,
		"cho_den": add_to_date(now_datetime(), seconds=THU_LAI)}
	if cint(k.get("khong_ro")):
		moi["nghi_trung"] = 1
	frappe.db.set_value(BILL, ten, moi)
	return True


# ------------------------------------------------------------- dựng bill


def ve_lenh(b, nghi_trung=0, keu=1):
	khoi = khoi_bill(b, nghi_trung)
	diem, rong, cao = ve_anh(khoi)
	gap = any(k[0] == "dai" and k[1] != t.KHONG_BAN for k in khoi)
	return t.lenh_in(diem, rong, cao, 0 if not keu else (5 if gap else 2))


def khoi_bill(b, nghi_trung=0):
	if b.loai == t.THU:
		return t.soan_bill({}, [], nowdate(), b.bep, t.THU)
	from vagabond.banh_chup_hinh import la_chup_hinh
	from vagabond.tin_kho import ten_kho

	p = frappe.get_doc("Material Request", b.phieu)
	mon = [{"ten": i.item_name or i.item_code, "sl": i.qty, "dvt": i.uom, "gio": i.get("gio_can_lay"),
		"ghi_chu": t.ghi_chu_dong(i.description, i.item_name)} for i in p.items]
	from frappe.utils import strip_html

	gc = frappe.get_all("Comment", filters={"reference_doctype": "Material Request", "reference_name": p.name,
		"comment_type": "Comment", "owner": p.owner}, order_by="creation asc", limit_page_length=3, pluck="content")
	nguoi = ", ".join([x for x in ((p.get("bo_phan_yeu_cau") or "").strip(), (p.get("nguoi_yeu_cau") or "").strip()) if x])
	return t.soan_bill({"ten": p.name, "bep_nhan": p.get("custom_bep_nhan"), "can": str(p.schedule_date or ""),
		"kho": ten_kho(p.set_warehouse) if p.set_warehouse else "", "nguoi": nguoi, "chup_hinh": la_chup_hinh(p)},
		mon, nowdate(), b.bep, b.loai, cint(b.lan) or 1, bool(nghi_trung), [strip_html(x or "") for x in gc])


def ve_anh(khoi):
	"""Vẽ bill thành điểm đen trắng. Trả (bytes, rộng, cao). Chữ là ảnh nên dấu tiếng Việt không rớt."""
	from PIL import Image, ImageDraw, ImageFont

	from vagabond.anh_bang import _phong

	thuong, dam = _phong()
	f = {"dai": ImageFont.truetype(dam, 64), "to": ImageFont.truetype(dam, 46), "sl": ImageFont.truetype(dam, 46),
		"mon": ImageFont.truetype(dam, 32), "dam": ImageFont.truetype(dam, 29), "hai": ImageFont.truetype(dam, 36),
		"thuong": ImageFont.truetype(thuong, 28), "nho": ImageFont.truetype(thuong, 24)}
	R, LE = t.RONG, t.LE
	toi_da = 400 + sum(120 + 45 * (len(str(k)) // 8) for k in khoi)
	im = Image.new("L", (R, toi_da), 255)
	v = ImageDraw.Draw(im)
	y = 6

	def viet(chu, kieu, x, rong, mau=0, giua=False, gach=False):
		nonlocal y
		font = f[kieu]
		cao = int(font.size * 1.32)
		for dong in t.ngat_dong(chu, rong, lambda s: v.textlength(s, font=font)):
			w = v.textlength(dong, font=font)
			xx = x + (rong - w) / 2 if giua else x
			v.text((xx, y), dong, font=font, fill=mau)
			if gach:
				v.line((xx, y + cao * 0.52, xx + w, y + cao * 0.52), fill=0, width=3)
			y += cao

	for k in khoi:
		loai = k[0]
		if loai == "ke":
			y += 8
			for x in range(LE, R - LE, 14):
				v.line((x, y, x + 8, y), fill=0, width=2)
			y += 12
		elif loai == "dai":
			v.rectangle((LE, y, R - LE, y + 92), fill=0)
			w = v.textlength(k[1], font=f["dai"])
			v.text(((R - w) / 2, y + 8), k[1], font=f["dai"], fill=255)
			y += 104
		elif loai == "to":
			viet(k[1], "to", LE, R - 2 * LE, giua=True)
		elif loai == "giua":
			viet(k[1], "dam", LE, R - 2 * LE, giua=True)
		elif loai == "hai":
			w = v.textlength(k[2], font=f["hai"])
			v.text((R - LE - w, y), k[2], font=f["hai"], fill=0)
			viet(k[1], "hai", LE, R - 2 * LE - int(w) - 16)
		elif loai == "mon":
			dau = y
			rong_sl = max(76, int(v.textlength(k[1], font=f["sl"])) + 18)
			v.text((LE, y - 6), k[1], font=f["sl"], fill=0)
			if k[5]:
				v.line((LE, y + 28, LE + rong_sl - 18, y + 28), fill=0, width=4)
			x = LE + rong_sl
			rong = R - LE - x - (52 if k[4] else 0)
			viet(k[2], "mon", x, rong, gach=k[5])
			for p in k[3]:
				viet(p, "thuong", x, rong, gach=k[5])
			if k[4]:
				v.rectangle((R - LE - 36, dau + 4, R - LE, dau + 40), outline=0, width=3)
			y = max(y, dau + 54) + 10
		elif loai == "nho":
			viet(k[1], "nho", LE, R - 2 * LE, giua=True)
		else:
			viet(k[1], loai, LE, R - 2 * LE)
	if y + 6 > toi_da:
		raise ValueError("Bill dài hơn khung vẽ, in ra sẽ mất chữ.")
	cao = y + 6
	den = im.crop((0, 0, R, cao)).point(lambda p: 255 if p < 140 else 0).convert("1")
	return den.tobytes(), R, cao


# ------------------------------------------------------------- màn Bill bếp


def _vai():
	return set(frappe.get_roles())


def _kiem(quyen, cau):
	if not _vai() & quyen:
		frappe.throw(cau, frappe.PermissionError)


@frappe.whitelist()
def danh_sach(ngay=None, bep=None):
	"""Sổ bill in ra từ một ngày trở lại (mặc định hôm nay), kèm tình trạng chương trình in và máy từng bếp."""
	from vagabond.quyen_vao import kiem_doc_o
	kiem_doc_o("BILLBEP", lambda: _kiem(QUYEN_XEM, "Chỉ bếp, quản lý sản xuất và giám đốc xem được màn Bill bếp."))
	chi_doc = not bool(_vai() & QUYEN_XEM)
	ngay = str(getdate(ngay or nowdate()))
	loc = {"creation": [">=", ngay]}
	if chi_doc:
		from vagabond.ncc import _cong_ty_doc
		phieu_doc = frappe.get_all("Material Request", filters={"company": _cong_ty_doc(), "material_request_type": "Manufacture"}, pluck="name", limit_page_length=0)
		loc["phieu"] = ["in", phieu_doc or [""]]
	if bep:
		loc["bep"] = bep
	ds = frappe.get_all(BILL, filters=loc, fields=["name", "phieu", "bep", "loai", "lan", "trang_thai", "creation", "in_luc",
		"loi", "nguoi_in_lai"], order_by="creation desc, name desc", limit_page_length=0)
	phieu = sorted({d.phieu for d in ds if d.phieu})
	mon, tt = {}, {}
	if phieu:
		for i in frappe.get_all("Material Request Item", filters={"parent": ["in", phieu]},
				fields=["parent", "item_name", "item_code", "qty"], order_by="parent, idx", limit_page_length=0):
			mon.setdefault(i.parent, []).append(i)
		meta = frappe.get_meta("Material Request")  # hai ô này tạo trên site, không nằm trong mã
		co = [] if chi_doc else [f for f in ("bo_phan_yeu_cau", "nguoi_yeu_cau") if meta.has_field(f)]
		tt = {p.name: p for p in frappe.get_all("Material Request", filters={"name": ["in", phieu]},
			fields=["name", "schedule_date", "docstatus"] + co, limit_page_length=0)}
	anh = {} if chi_doc else _anh_mon({i.item_code for ds_mon in mon.values() for i in ds_mon})
	for d in ds:
		p, m = tt.get(d.phieu) or {}, mon.get(d.phieu) or []
		if chi_doc:
			d.loi = ""
			d.nguoi_in_lai = ""
			d.chi_doc = 1
		d.can = str(p.get("schedule_date") or "")
		d.ai = ", ".join([x for x in (p.get("bo_phan_yeu_cau"), p.get("nguoi_yeu_cau")) if x])
		d.huy = 1 if p.get("docstatus") == 2 else 0
		d.so_mon = len(m)
		d.mon = "; ".join("%s x %s" % (t.so_luong(i.qty), i.item_name or i.item_code) for i in m[:2])
		d.anh = next((anh[i.item_code] for i in m if anh.get(i.item_code)), "")
		d.creation, d.in_luc = str(d.creation)[:16], str(d.in_luc or "")[:16]
	return {"ds": ds, "ngay": ngay, "may": _ds_may(), "hop": _tinh_trang_hop(), "duoc_cai": 1 if _vai() & QUYEN_CAI else 0, **({"chi_doc": 1} if chi_doc else {})}


def _anh_mon(ma):
	if not ma:
		return {}
	return {i.name: i.image for i in frappe.get_all("Item", filters={"name": ["in", sorted(ma)]}, fields=["name", "image"],
		limit_page_length=0) if i.image}


def _ds_may():
	co = {m.name: m for m in frappe.get_all(MAY, fields=["name", "bat", "ip", "cong", "keu"])}
	return [{"bep": b, "bat": cint(co[b].bat) if b in co else 0, "ip": (co[b].ip or "") if b in co else "",
		"cong": (cint(co[b].cong) or 9100) if b in co else 9100, "keu": cint(co[b].keu) if b in co else 1} for b in t.CAC_BEP]


def _tinh_trang_hop():
	c = frappe.cache.get_value(KHOA_THAY) or {}
	giay = (now_datetime() - get_datetime(c["luc"])).total_seconds() if c.get("luc") else None
	mau, chu = t.tinh_trang_hop(giay)
	return {"mau": mau, "chu": chu, "luc": (c.get("luc") or "")[:16], "tim_thay": c.get("tim_thay") or [],
		"co_khoa": 1 if frappe.db.get_single_value(HOP, "khoa_bam") else 0}


@frappe.whitelist(methods=["POST"])
def in_lai(ten):
	"""In lại một bill. Bill cùng phiếu, cùng bếp đang chờ thì không xếp thêm (bấm hai lần chỉ ra một tờ)."""
	_kiem(QUYEN_XEM, "Chỉ bếp, quản lý sản xuất và giám đốc in lại được bill.")
	b = frappe.db.get_value(BILL, ten, ["phieu", "bep", "loai"], as_dict=True)
	if not b or b.loai == t.THU:
		frappe.throw("Không thấy bill này. Tải lại màn rồi thử lại.")
	if b.bep not in _bep_bat():
		frappe.throw("Máy in của %s đang tắt. Bật máy in trong phần Cài đặt máy in trước." % b.bep)
	# Khoá bill gốc của phiếu: hai người bấm cùng lúc thì người sau đọc thấy bill người trước vừa xếp.
	goc = frappe.get_all(BILL, filters={"phieu": b.phieu, "bep": b.bep}, order_by="creation asc, name asc", limit_page_length=1,
		pluck="name")[0]
	frappe.db.get_value(BILL, goc, "name", for_update=True)
	cung = frappe.db.sql("""select name, trang_thai, loai, lan from `tabVagabond Bill Bep`
		where phieu = %s and bep = %s for update""", (b.phieu, b.bep), as_dict=True)
	if any(x.trang_thai in (t.CHO, t.DANG) for x in cung):
		return {"xep": 0, "cau": "Bill của phiếu này đang chờ in, không xếp thêm."}
	huy = frappe.db.get_value("Material Request", b.phieu, "docstatus") == 2
	loai = t.HUY if huy else t.MOI
	lan = max([cint(x.lan) for x in cung if x.loai == loai] or [0]) + 1
	_them(b.phieu, b.bep, loai, lan, frappe.session.user)
	return {"xep": 1, "cau": "Đã xếp in lại, bill ra sau vài giây."}


@frappe.whitelist(methods=["POST"])
def luu_may(bep, bat=0, ip="", keu=1):
	"""Lưu máy in của một bếp."""
	_kiem(QUYEN_CAI, "Chỉ bếp trưởng, quản lý sản xuất và giám đốc cài được máy in bếp.")
	if bep not in t.CAC_BEP:
		frappe.throw("Không có bếp này.")
	ip = str(ip or "").strip()
	if ip and not t.ip_noi_bo(ip):
		frappe.throw("Địa chỉ máy in phải là địa chỉ trong mạng của bếp, ví dụ 192.168.1.50.")
	if cint(bat) and not ip:
		frappe.throw("Chọn địa chỉ máy in trước rồi mới bật.")
	d = frappe.get_doc(MAY, bep) if frappe.db.exists(MAY, bep) else frappe.new_doc(MAY)
	d.update({"bep": bep, "bat": cint(bat), "ip": ip, "keu": cint(keu)})
	d.flags.ignore_permissions = True
	d.save()
	return {"may": _ds_may()}


@frappe.whitelist(methods=["POST"])
def in_thu(bep):
	"""Xếp một tờ in thử."""
	_kiem(QUYEN_CAI, "Chỉ bếp trưởng, quản lý sản xuất và giám đốc in thử được.")
	if bep not in _bep_bat():
		frappe.throw("Bật máy in của bếp này trước rồi in thử.")
	_them("", bep, t.THU, 1, frappe.session.user)
	return {"cau": "Đã xếp tờ in thử, giấy ra sau vài giây."}


@frappe.whitelist(methods=["POST"])
def tao_khoa():
	"""Tạo khoá mới cho chương trình in, chỉ hiện MỘT lần. Khoá cũ hết dùng ngay."""
	_kiem({"System Manager", "Giám đốc"}, "Chỉ giám đốc và quản trị hệ thống tạo được khoá chương trình in.")
	import secrets

	khoa = secrets.token_urlsafe(32)
	d = frappe.get_doc(HOP)
	d.khoa_bam = _bam(khoa)
	d.flags.ignore_permissions = True
	d.save()
	return {"khoa": khoa}


# ------------------------------------------------------------- lịch


def kiem_ket(chi=None):
	"""Mỗi 5 phút: bill chờ quá KET_PHUT phút thì báo Zalo một lần cho mỗi đợt kẹt.

	Dùng cùng tin nhận với "Yêu cầu sản xuất mới": đúng những người cần quay lại đọc phiếu trên Zalo."""
	from vagabond import kenh_zalo

	moc = add_to_date(now_datetime(), minutes=-KET_PHUT)
	for bep in _bep_bat():
		try:
			ds = frappe.get_all(BILL, filters={"bep": bep, "trang_thai": ["in", [t.CHO, t.DANG]], "loai": ["!=", t.THU],
				"creation": ["<=", moc], **_trong(chi)}, fields=["name", "phieu", "loi", "creation"], order_by="creation asc, name asc", limit_page_length=0)
			if not ds:
				continue
			kenh_zalo.bao("viec", "san_xuat", "Bill %s chưa in được" % bep, soan_tin_ket(ds),
				link=frappe.utils.get_url("/bill-bep"), khoa="bill-bep-ket:%s" % ds[0].name, ma_tin="bep_ycsx_moi")
		except Exception as e:
			if chet_giao_dich(e):
				raise
			frappe.log_error(frappe.get_traceback(), "Bill bếp: chưa báo được bill kẹt")


def soan_tin_ket(ds):
	"""THUẦN: các dòng của tin bill kẹt."""
	loi = next((d["loi"] for d in ds if d.get("loi")), "") or "chương trình in chưa lấy phiếu, xem máy tính của Sales có đang bật và có mạng không"
	ten = [d["phieu"] for d in ds]
	return ["%d bill chờ từ %s" % (len(ds), str(ds[0]["creation"])[11:16]), "Lý do: %s" % loi,
		"Phiếu: %s%s" % (", ".join(ten[:5]), " và %d phiếu nữa" % (len(ten) - 5) if len(ten) > 5 else ""),
		"Đọc phiếu trên Zalo trong lúc chờ. Máy in chạy lại thì bill tự ra, không cần bấm in lại."]


def don_so(chi=None):
	"""Mỗi ngày: xoá dòng sổ bill quá GIU_NGAY ngày đã xong. Đây là sổ in, không phải chứng từ."""
	frappe.db.delete(BILL, {"creation": ["<", add_days(nowdate(), -GIU_NGAY)], "trang_thai": ["in", [t.DA, t.BO]], **_trong(chi)})
