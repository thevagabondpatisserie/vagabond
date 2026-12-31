"""v1272: sổ món nước ĐÃ RA PHIẾU LÀM MÓN của từng bill.

Anh Việt 31/12/2026: khách vào sau quét QR gọi thêm thì máy in lại cả món của
lượt trước đã ra rồi, "đáng lẽ chỉ in cho mỗi lượt gọi thôi". Phiếu lúc quầy
nhận đơn vốn chỉ có món của lượt đó; tờ in lại đến từ hai chỗ khác: in hoá đơn
tự kèm phiếu của CẢ bill, và nút In phiếu làm món cũng in cả bill, vì không nơi
nào nhớ các lượt trước đã in gì.

Nhớ theo TỪNG DÒNG của bill, không theo tên món: hai ly giống hệt nhau trên một
bill vẫn biết ly nào đã ra phiếu (Codex PR #1322). Mỗi lần in, mỗi lượt QR quầy
nhận là một bản ghi Vagabond Phieu Mon gồm dòng nào, mấy ly. Sửa bill thì mọi dòng
được lập lại với tên mới, nên lần sửa ghi "dòng cũ thành dòng mới"; đọc sổ là lần
theo chuỗi đó. Nhờ vậy lần in báo hỏng muộn, sau khi bill đã sửa, vẫn trả đúng ly.
Hai máy cùng bấm in một bill thì chạy tuần tự.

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
CACH_QR = "Nhận đơn QR"
CACH_SUA = "Sửa món trên bill"
KHOA_BILL = "vgb_phieu_mon:%s"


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
	"""Thứ phân biệt ly này với ly kia trên giấy: món, tuỳ chọn, ghi chú. THUẦN."""
	return (str(ma or ""), ", ".join(tc or []), str(gc or ""))


def dong_nuoc(items, nhom_mon, la_nuoc):
	"""Các dòng món nước của bill, đúng thứ tự: {dong, khoa, item_code, ten, nhom, tc,
	gc, combo, qty}. THUẦN."""
	ra = []
	for d in items or []:
		ma = str(d.get("item_code") or "")
		nhom = nhom_mon.get(ma) or d.get("item_group") or ""
		if not la_nuoc(ma, nhom):
			continue
		tc, gc, cb = doc_mo_ta(d.get("description"))
		ra.append({"dong": d.get("name"), "khoa": khoa(ma, tc, gc), "item_code": ma, "ten": d.get("item_name") or ma,
			"nhom": nhom, "tc": tc, "gc": gc, "combo": cb, "qty": float(d.get("qty") or 0)})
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


def da_in_theo_dong(lan_in, lan_sua):
	"""Hàm (tên dòng) -> số ly dòng đó đã ra phiếu. THUẦN.

	lan_in: các [[dòng, số ly]]; lan_sua: các [[dòng cũ, dòng mới, số lượng mới]].
	Dòng mới mang theo phần đã in của dòng cũ, không quá số lượng mới: bớt ly đã in
	rồi gọi lại thì phiếu vẫn ra. Dòng cũ tách làm nhiều dòng thì phần tử thứ tư là số ly
	đã chia cho các dòng tách đứng trước: ly đã in không ra lại, ly chưa in không mất."""
	thang, tu = {}, {}
	for ds in lan_in:
		for dong, sl in ds:
			thang[dong] = thang.get(dong, 0.0) + float(sl or 0)
	for ds in lan_sua:
		for x in ds:
			if x[0] != x[1]:
				tu[x[1]] = (x[0], float(x[2] or 0), float(x[3] or 0) if len(x) > 3 else 0.0)

	def so(dong):
		chuoi, thay = [dong], {dong}
		while chuoi[-1] in tu and tu[chuoi[-1]][0] not in thay:
			chuoi.append(tu[chuoi[-1]][0])
			thay.add(chuoi[-1])
		co = thang.get(chuoi.pop(), 0.0)
		while chuoi:
			d = chuoi.pop()
			co = min(max(co - tu[d][2], 0.0), tu[d][1]) + thang.get(d, 0.0)
		return co

	return so


def cap_sua(giu_lai):
	"""[(dòng cũ, dòng mới, số lượng mới)] theo thứ tự trên bill -> thêm số ly mà các dòng
	khác cùng tách từ dòng cũ đó đã nhận trước. THUẦN."""
	ra, da_chia = [], {}
	for cu, moi, sl in giu_lai:
		ra.append([cu, moi, sl, da_chia.get(cu, 0.0)])
		da_chia[cu] = da_chia.get(cu, 0.0) + float(sl or 0)
	return ra


def chia_luot(dong, luot):
	"""Món của một lượt QR nằm ở dòng nào trên bill: [[dòng, số ly]]. THUẦN. Dò từ DƯỚI
	lên vì goi_mon_ban luôn thêm món của lượt vừa nhận vào cuối bill. `dong` có `con`
	là số ly chưa ra phiếu của dòng, hàm trừ dần."""
	can, ra = {}, []
	for ma, tc, gc, sl in luot or []:
		can[(ma, tc, gc)] = can.get((ma, tc, gc), 0.0) + float(sl or 0)
	for d in reversed(dong):
		sl = min(d["con"], can.get(d["khoa"], 0.0))
		if sl > 0.0001:
			can[d["khoa"]] -= sl
			d["con"] -= sl
			ra.append([d["dong"], sl])
	# Tuỳ chọn trên bill đã khác lúc khách gọi: vẫn là ly của lượt này, dò theo món.
	con = {}
	for (ma, _tc, _gc), sl in can.items():
		con[ma] = con.get(ma, 0.0) + sl
	for d in reversed(dong):
		sl = min(d["con"], con.get(d["item_code"], 0.0))
		if sl > 0.0001:
			con[d["item_code"]] -= sl
			d["con"] -= sl
			ra.append([d["dong"], sl])
	return ra


def gom_mon(dong):
	"""Phần còn phải in, dòng cùng món cùng tuỳ chọn cùng ghi chú gộp làm một. THUẦN."""
	ra, bang = [], {}
	for d in dong:
		if d["con"] <= 0.0001:
			continue
		if d["khoa"] not in bang:
			bang[d["khoa"]] = {k: d[k] for k in ("item_code", "ten", "nhom", "tc", "gc", "combo")}
			bang[d["khoa"]]["qty"] = 0.0
			ra.append(bang[d["khoa"]])
		bang[d["khoa"]]["qty"] += d["con"]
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


def _dong_bill(name):
	items = frappe.get_all("Sales Invoice Item", filters={"parent": name, "parenttype": "Sales Invoice"},
		fields=["name", "item_code", "item_name", "description", "qty", "item_group"], order_by="idx asc",
		limit_page_length=0, ignore_permissions=True)
	ma = sorted({r.get("item_code") for r in items if r.get("item_code")})
	nhom = {r["name"]: r.get("item_group") or "" for r in frappe.get_all("Item", filters={"name": ["in", ma]},
		fields=["name", "item_group"], limit_page_length=0, ignore_permissions=True)} if ma else {}
	return dong_nuoc(items, nhom, _la_nuoc)


def _con_in(name):
	"""(các dòng món nước của bill, `con` là số ly chưa ra phiếu; lần ra phiếu gần nhất)."""
	return _doc_so(name)[:2]


def _doc_so(name):
	"""Như _con_in, kèm các lượt QR chưa có bản ghi: [(lượt, giờ nhận, [[dòng, số ly]])]."""
	from vagabond import goi_mon_ban as g

	so = frappe.get_all(DT, filters={"hoa_don": name}, fields=["cach", "trang_thai", "luc", "luot", "mon"],
		limit_page_length=0, ignore_permissions=True)
	in_ = [r for r in so if r.get("cach") != CACH_SUA and r.get("trang_thai") == TT_DA_IN]
	da_in = da_in_theo_dong([_doc_json(r.get("mon")) for r in in_],
		[_doc_json(r.get("mon")) for r in so if r.get("cach") == CACH_SUA])
	dong = _dong_bill(name)
	for d in dong:
		d["con"] = max(d["qty"] - da_in(d["dong"]), 0.0)
	# Lượt QR nhận trước v1272 chưa có bản ghi: coi là đã ra phiếu lúc nhận, đúng cách cũ.
	co = {r.get("luot") for r in so if r.get("luot")}
	cu = [r for r in frappe.get_all(g.DT, filters={"hoa_don": name, "trang_thai": g.TT_NHAN},
		fields=["name", "mon", "nhan_luc"], order_by="nhan_luc desc", limit_page_length=0, ignore_permissions=True)
		if r.get("name") not in co]
	chia = [(r["name"], r.get("nhan_luc"), chia_luot(dong, mon_cua_luot(_doc_json(r.get("mon"))))) for r in cu]
	luc = max([str(x) for x in [r.get("luc") for r in in_] + [r.get("nhan_luc") for r in cu] if x] or [""])
	return dong, luc, chia


class _khoa_bill:
	"""Tuần tự theo bill, và theo bàn để không chen giữa lúc quầy đang nhận một
	lượt QR của chính bàn đó. Lấy được khoá thì mở giao dịch mới: ảnh chụp dữ liệu
	của giao dịch cũ có thể chưa thấy lần in máy khác vừa ghi."""

	def __init__(self, name, giay=8):
		self.name, self.giay, self.giu = name, giay, []

	def __enter__(self):
		from vagabond import goi_mon_ban as g

		try:
			r = frappe.db.get_value("Sales Invoice", self.name, ["vgb_quay", "vgb_so_ban"], as_dict=True) or {}
			if r.get("vgb_so_ban"):
				self._lay(g, g.TEN_KHOA_BAN % (r.get("vgb_quay"), r.get("vgb_so_ban")))
			self._lay(g, KHOA_BILL % self.name)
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


def _ghi(name, cach, mon, luot="", trang_thai=TT_DA_IN, luc=None):
	d = frappe.get_doc({"doctype": DT, "hoa_don": name, "luc": luc or now_datetime(), "nguoi": frappe.session.user,
		"cach": cach, "trang_thai": trang_thai, "luot": luot, "mon": json.dumps(mon, ensure_ascii=False)})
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
		dong, luc = _con_in(name)
		mon = gom_mon(dong)
		lo = _ghi(name, CACH_BILL, [[d["dong"], d["con"]] for d in dong if d["con"] > 0.0001]) if mon else ""
		frappe.db.commit()
	return {"mon": mon, "huy": 0, "lo": lo, "da_co": 1 if luc else 0, "luc": luc[11:16]}


@frappe.whitelist()
def tinh_trang(name=None):
	"""{tên dòng trên bill: số ly đã ra phiếu} cho chip dưới tên món. Chỉ đọc."""
	from vagabond import ban_hang

	ban_hang._kiem_quyen_ban()
	dong, _luc = _con_in(ban_hang._pos_lay(str(name or "").strip()).name)
	return {d["dong"]: d["qty"] - d["con"] for d in dong if d["qty"] - d["con"] > 0.0001}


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
	if luot:
		co = frappe.db.get_value(DT, {"luot": luot}, "name")
		r = frappe.db.get_value(g.DT, luot, ["trang_thai", "hoa_don"], as_dict=True) or {}
		if co:
			frappe.db.set_value(DT, co, "trang_thai", TT_KHONG_RA)
		elif r.get("trang_thai") == g.TT_NHAN and r.get("hoa_don"):
			_ghi(r["hoa_don"], CACH_QR, [], luot, TT_KHONG_RA)
	frappe.db.commit()
	return {"ok": 1}


def ghi_luot(name, luot, mon):
	"""goi_mon_ban.nhan gọi trong lúc giữ khoá bàn, trước commit cuối: ghi các dòng của
	lượt vừa nhận là đã ra phiếu. Lỗi thì chỉ ghi lại, đơn vẫn nhận được, và lần đọc
	sau tự chia lại như lượt cũ."""
	try:
		dong = _dong_bill(name)
		for d in dong:
			d["con"] = d["qty"]
		ds = chia_luot(dong, mon_cua_luot(mon))
		if ds:
			_ghi(name, CACH_QR, ds, luot)
	except Exception:
		frappe.log_error(frappe.get_traceback(), "phieu_mon: nhận đơn %s" % luot)


def neo_luot_cu(name):
	"""ban_hang.pos_sua_don gọi TRƯỚC khi lập lại các dòng: lượt QR chưa có bản ghi (nhận
	trước v1272) được ghi vào đúng dòng đang mang nó. Để tới sau khi sửa thì phần đã in
	bị chia lại từ đầu, ly bớt rồi gọi lại không ra phiếu (Codex PR #1322 vòng 3)."""
	try:
		for luot, luc, ds in _doc_so(name)[2]:
			_ghi(name, CACH_QR, ds, luot, luc=luc)
	except Exception:
		frappe.log_error(frappe.get_traceback(), "phieu_mon: lượt cũ %s" % name)


def ghi_sua(name, cap):
	"""ban_hang.pos_sua_don gọi trước commit, cùng giao dịch với bản sửa: `cap` là
	[[dòng cũ, dòng mới, số lượng mới, số ly đã chia trước]] (cap_sua). Lượt in đang chạy ở máy khác ghi theo dòng cũ
	vẫn được lần tới dòng mới, nên không cần khoá."""
	cap = [x for x in cap if x[0] != x[1]]
	if not cap:
		return
	try:
		_ghi(name, CACH_SUA, cap)
	except Exception:
		frappe.log_error(frappe.get_traceback(), "phieu_mon: sửa món %s" % name)
