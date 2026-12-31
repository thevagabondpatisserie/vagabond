"""v1272: sổ món nước ĐÃ RA PHIẾU LÀM MÓN của từng bill.

Anh Việt 31/12/2026: khách vào sau quét QR gọi thêm thì máy in lại cả món của
lượt trước đã ra rồi, "đáng lẽ chỉ in cho mỗi lượt gọi thôi". Phiếu lúc quầy
nhận đơn vốn chỉ có món của lượt đó; tờ in lại đến từ hai chỗ khác: in hoá đơn
tự kèm phiếu của CẢ bill, và nút In phiếu làm món cũng in cả bill, vì không nơi
nào nhớ các lượt trước đã in gì.

Đã ra phiếu = các lượt QR quầy đã nhận (Vagabond Goi Mon Ban, trừ lượt không ra
được giấy) + các lần in ghi ở Vagabond Phieu Mon. Mỗi lần in lấy phần còn lại và
ghi ngay, tuần tự theo bill, nên hai máy cùng bấm không ra hai tờ trùng nhau.

Không chạm tiền, kho, sổ cái. Không bao giờ chặn bán hàng: hỏng thì màn quầy
báo và cho in lại bằng tay.
"""
# phần thuần
import json
import re

DT = "Vagabond Phieu Mon"
TT_DA_IN = "Đã in"
TT_KHONG_RA = "Không ra giấy"
CACH_BILL = "In phiếu"
CACH_BOT = "Bớt món trên bill"


def chuan_tc(chuoi):
	"""Tuỳ chọn pha chế thành danh sách đã gọn khoảng trắng. THUẦN."""
	return [x.strip() for x in str(chuoi or "").split(",") if x.strip()]


def doc_mo_ta(mo_ta):
	"""(tuỳ chọn, ghi chú món, tên combo) từ mô tả dòng hoá đơn; đọc ngược đúng ba
	dấu của ban_hang.mo_ta_dong, như monTuDoc ở 10-bill-quay.js. THUẦN."""
	s = str(mo_ta or "")
	tc, gc, cb = re.search(r"\[([^\]]+)\]", s), re.search(r"※\s*(.+)", s), re.search(r"◈\s*(.+)", s)
	return chuan_tc(tc.group(1)) if tc else [], gc.group(1).strip() if gc else "", cb.group(1).strip() if cb else ""


def khoa(ma, tc, gc):
	return (str(ma or ""), ", ".join(tc or []), str(gc or ""))


def mon_cua_bill(items, nhom_mon, la_nuoc):
	"""Các món nước trên bill, dòng cùng món cùng tuỳ chọn cùng ghi chú gộp làm
	một, theo thứ tự trên bill. THUẦN."""
	ra, bang = [], {}
	for d in items or []:
		ma = str(d.get("item_code") or "")
		nhom = nhom_mon.get(ma) or d.get("item_group") or ""
		if not la_nuoc(ma, nhom):
			continue
		tc, gc, cb = doc_mo_ta(d.get("description"))
		k = khoa(ma, tc, gc)
		if k not in bang:
			bang[k] = {"item_code": ma, "ten": d.get("item_name") or ma, "nhom": nhom, "tc": tc, "gc": gc, "combo": cb, "qty": 0.0}
			ra.append(bang[k])
		bang[k]["combo"] = cb or bang[k]["combo"]
		bang[k]["qty"] += float(d.get("qty") or 0)
	return ra


def mon_cua_luot(mon):
	"""Một lượt gọi QR đã nhận -> [[mã, tuỳ chọn, ghi chú, số lượng]] theo ĐÚNG
	cách món đó nằm trên bill (goi_mon_ban.dong_hoa_don, combo rã món). THUẦN."""
	from vagabond.goi_mon_ban import dong_hoa_don

	ra = []
	for x in mon or []:
		if x.get("thanh_phan"):
			ra += [[y.get("ma"), "", "", float(x.get("sl") or 0) * float(y.get("sl") or 0)] for y in x["thanh_phan"]]
			continue
		for d in dong_hoa_don([x]):
			# mo_ta_dong cắt tuỳ chọn ở 200 ký tự.
			ra.append([d["item_code"], ", ".join(chuan_tc(d["tuy_chon"].strip()[:200])), "", float(d["qty"])])
	return ra


def cong_da_in(luot):
	"""{khoá: số lượng đã ra phiếu} từ mọi lượt. THUẦN."""
	ra = {}
	for ds in luot or []:
		for ma, tc, gc, sl in ds or []:
			k = (str(ma or ""), str(tc or ""), str(gc or ""))
			ra[k] = ra.get(k, 0.0) + float(sl or 0)
	return ra


def _theo_ma(cap):
	ra = {}
	for ma, sl in cap:
		ra[ma] = ra.get(ma, 0.0) + sl
	return ra


def con_lai(mon, da_in):
	"""Phần chưa ra phiếu của bill. THUẦN.

	So theo món + tuỳ chọn + ghi chú để biết ly nào mới, nhưng tổng in của một món
	không bao giờ vượt số ly tăng thêm: chỉ sửa ghi chú hay đổi tuỳ chọn của ly đã
	in thì không tự ra thêm tờ. Thiếu chỗ thì ưu tiên dòng nằm dưới, là dòng thêm sau."""
	du = _theo_ma([(m["item_code"], m["qty"]) for m in mon])
	for ma, sl in _theo_ma([(k[0], v) for k, v in da_in.items()]).items():
		if ma in du:
			du[ma] -= sl
	ra = []
	for m in reversed(mon):
		k = khoa(m["item_code"], m["tc"], m["gc"])
		sl = min(m["qty"] - da_in.get(k, 0.0), du[m["item_code"]])
		if sl > 0.0001:
			du[m["item_code"]] -= sl
			ra.append(dict(m, qty=sl))
	return ra[::-1]


def phan_bot(mon, da_in):
	"""Bill bớt món đã in: số âm phải ghi để số đã in không vượt số trên bill,
	khách gọi lại đúng món đó thì phiếu vẫn ra. THUẦN."""
	co = {khoa(m["item_code"], m["tc"], m["gc"]): m["qty"] for m in mon}
	tong = _theo_ma([(m["item_code"], m["qty"]) for m in mon])
	thua = {ma: sl - tong.get(ma, 0.0) for ma, sl in _theo_ma([(k[0], v) for k, v in da_in.items()]).items()}
	ra = []
	for k, sl in da_in.items():
		bot = min(sl - co.get(k, 0.0), thua.get(k[0], 0.0))
		if bot > 0.0001:
			thua[k[0]] -= bot
			ra.append([k[0], k[1], k[2], -bot])
	return ra


import frappe
from frappe.utils import cint, now_datetime


def _la_nuoc(ma, nhom):
	"""Cùng luật với posLaNuoc ở 10-bill-quay.js."""
	from vagabond.goi_mon_ban import la_do_uong

	return str(ma or "").upper().startswith("NU") or la_do_uong(nhom)


def _doc_json(v):
	try:
		x = json.loads(v or "[]")
		return x if isinstance(x, list) else []
	except (TypeError, ValueError):
		return []


def _mon(name):
	items = frappe.get_all("Sales Invoice Item", filters={"parent": name, "parenttype": "Sales Invoice"},
		fields=["item_code", "item_name", "description", "qty", "item_group"], order_by="idx asc",
		limit_page_length=0, ignore_permissions=True)
	ma = sorted({r.get("item_code") for r in items if r.get("item_code")})
	nhom = {r["name"]: r.get("item_group") or "" for r in frappe.get_all("Item", filters={"name": ["in", ma]},
		fields=["name", "item_group"], limit_page_length=0, ignore_permissions=True)} if ma else {}
	return mon_cua_bill(items, nhom, _la_nuoc)


def _da_in(name):
	"""(số đã ra phiếu theo khoá, lần ra phiếu gần nhất)."""
	from vagabond import goi_mon_ban as g

	qr = frappe.get_all(g.DT, filters={"hoa_don": name, "trang_thai": g.TT_NHAN, "phieu_khong_ra": ["!=", 1]},
		fields=["mon", "nhan_luc"], limit_page_length=0, ignore_permissions=True)
	lo = frappe.get_all(DT, filters={"hoa_don": name, "trang_thai": TT_DA_IN},
		fields=["mon", "luc", "cach"], limit_page_length=0, ignore_permissions=True)
	luc = [r.get("nhan_luc") for r in qr] + [r.get("luc") for r in lo if r.get("cach") != CACH_BOT]
	luc = max([str(x) for x in luc if x] or [""])
	return cong_da_in([mon_cua_luot(_doc_json(r.get("mon"))) for r in qr] + [_doc_json(r.get("mon")) for r in lo]), luc


class _khoa_bill:
	"""Tuần tự theo bill, và theo bàn để không chen giữa lúc quầy đang nhận một
	lượt QR của chính bàn đó. Lấy được khoá thì mở giao dịch mới: ảnh chụp dữ liệu
	của giao dịch cũ có thể chưa thấy lần in máy khác vừa ghi."""

	def __init__(self, name, giay=8):
		self.name, self.giay, self.giu = name, giay, []

	def __enter__(self):
		from vagabond import goi_mon_ban as g

		try:
			self._lay(g, "vgb_phieu_mon:%s" % self.name)
			r = frappe.db.get_value("Sales Invoice", self.name, ["vgb_quay", "vgb_so_ban"], as_dict=True) or {}
			if r.get("vgb_so_ban"):
				self._lay(g, g.TEN_KHOA_BAN % (r.get("vgb_quay"), r.get("vgb_so_ban")))
			frappe.db.commit()
		except Exception:
			self.__exit__()
			raise
		return self

	def _lay(self, g, ten):
		if not g._lay_khoa(ten, self.giay):
			frappe.throw("Bill này đang được in ở máy khác. Bấm lại sau vài giây.")
		self.giu.append(ten)

	def __exit__(self, *a):
		from vagabond import goi_mon_ban as g

		for ten in reversed(self.giu):
			g._nha_khoa(ten)
		self.giu = []


def _ghi(name, cach, mon):
	d = frappe.get_doc({"doctype": DT, "hoa_don": name, "luc": now_datetime(), "nguoi": frappe.session.user,
		"cach": cach, "trang_thai": TT_DA_IN, "mon": json.dumps(mon, ensure_ascii=False)})
	d.insert(ignore_permissions=True)
	return d.name


@frappe.whitelist(methods=["POST"])
def lay(name=None):
	"""Lấy phần CHƯA ra phiếu của một bill và ghi là đã in. Không còn gì thì `mon`
	rỗng, không ghi. In không ra giấy thì màn gọi `khong_ra` để trả lại phần này."""
	from vagabond import ban_hang

	ban_hang._kiem_quyen_ban()
	name = str(name or "").strip()
	if cint(ban_hang._pos_lay(name).get("vgb_huy")):
		return {"mon": [], "huy": 1, "lo": "", "da_co": 0, "luc": ""}
	with _khoa_bill(name):
		da_in, luc = _da_in(name)
		mon = con_lai(_mon(name), da_in)
		lo = _ghi(name, CACH_BILL, [[*khoa(m["item_code"], m["tc"], m["gc"]), m["qty"]] for m in mon]) if mon else ""
		frappe.db.commit()
	return {"mon": mon, "huy": 0, "lo": lo, "da_co": 1 if luc else 0, "luc": luc[11:16]}


@frappe.whitelist(methods=["POST"])
def khong_ra(lo=None, luot=None):
	"""Giấy không ra (trình duyệt chặn cửa sổ in, máy in lỗi): trả phần món về
	chưa in. `lo` là mã một lần `lay`, `luot` là mã đơn gọi món QR vừa nhận."""
	from vagabond import ban_hang
	from vagabond import goi_mon_ban as g

	ban_hang._kiem_quyen_ban()
	lo, luot = str(lo or "").strip(), str(luot or "").strip()
	if lo and frappe.db.get_value(DT, lo, "cach") == CACH_BILL:
		frappe.db.set_value(DT, lo, "trang_thai", TT_KHONG_RA)
	if luot and frappe.db.get_value(g.DT, luot, "trang_thai") == g.TT_NHAN:
		frappe.db.set_value(g.DT, luot, "phieu_khong_ra", 1)
	frappe.db.commit()
	return {"ok": 1}


def sau_sua(name):
	"""Bill vừa sửa món (ban_hang.pos_sua_don, sau khi đã lưu xong). Lỗi ở đây chỉ
	ghi lại, không làm hỏng lần sửa bill."""
	try:
		with _khoa_bill(name, 3):
			da_in, _luc = _da_in(name)
			bot = phan_bot(_mon(name), da_in) if da_in else []
			if bot:
				_ghi(name, CACH_BOT, bot)
				frappe.db.commit()
	except Exception:
		frappe.log_error(frappe.get_traceback(), "phieu_mon: ghi bớt món %s" % name)
