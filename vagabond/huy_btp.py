# -*- coding: utf-8 -*-
"""Xuất huỷ bán thành phẩm không có tồn: tách ra nguyên liệu theo công thức (anh Việt 02/01/2027).

Bếp bỏ một mẻ hỏng giữa chừng thì sổ kho thường chưa có bán thành phẩm đó (chưa hoàn tất lệnh, hoặc
mã không giữ tồn), nên màn Xuất huỷ trước đây không cho chọn và tiền huỷ không vào đâu cả. Nay phần
không có tồn được tách ra nguyên liệu, mỗi dòng nguyên liệu nhớ bán thành phẩm gốc để cuối tháng cộng
theo món. Vẫn là phiếu xuất huỷ ghi sổ ngay, Nợ 6328, Có tài khoản kho (chính sách 29/12/2026).

Không trừ hai lần:
  - mọi món: phần mà lần kiểm kê sau lúc bỏ hàng đã đếm THIẾU so với sổ là đã tính, xét trước cả tồn; mỗi số thiếu
    chỉ giải thích được một lần huỷ (con_hut);
  - rồi mới trừ tồn, bán thành phẩm không đủ tồn thì chỉ phần thiếu mới tách;
  - nguyên liệu đã kiểm kê SAU lúc làm mẻ thì số đếm đã thiếu sẵn phần đó: không trừ, chỉ ghi lại;
  - bán thành phẩm đã kiểm kê sau lúc đó thì chỉ phần đếm THIẾU so với sổ là đã tính; đếm khớp sổ nghĩa là sổ chưa
    từng ghi mẻ đó, nên vẫn phải tách ra nguyên liệu;
  - bán thành phẩm đang có lệnh sản xuất mở, hay còn tồn ở kho khác: nhắc người lập, không chặn.
Kho không đủ nguyên liệu thì trừ phần đủ, phần thiếu ghi lại kèm giá tạm tính, không chặn người làm.
"""

import contextlib
import datetime
import hashlib
import json

import frappe
from frappe.utils import cint, flt, now_datetime

from vagabond.giay_huy_thuan import KHONG_TRU

O_GOC, O_GOC_SL, O_CHUA = "vgb_btp_goc", "vgb_btp_sl", "vgb_huy_chua_tru"
LI = 0.0005
CAP_TOI_DA = 6
SO_NGAY_DEM = 3
CACH_LAN_DEM = 10  # phút: các phiếu đếm sát nhau là một lần đếm
DEM, THIEU = "dem", "thieu"

TRUONG_MOI = {
	"Stock Entry": [
		dict(fieldname=O_CHUA, label="Phần huỷ chưa trừ kho", fieldtype="Long Text", read_only=1, no_copy=1, print_hide=1,
			hidden=1, insert_after="remarks",
			description="Nguyên liệu của mẻ huỷ đã nằm trong lần kiểm kê, hoặc kho không đủ. Máy ghi, kèm giá tạm tính."),
	],
	"Stock Entry Detail": [
		dict(fieldname=O_GOC, label="Huỷ bán thành phẩm", fieldtype="Link", options="Item", read_only=1, no_copy=1,
			insert_after="item_name", description="Dòng nguyên liệu này tách từ bán thành phẩm bị huỷ ghi ở đây."),
		dict(fieldname=O_GOC_SL, label="Số lượng bán thành phẩm huỷ", fieldtype="Float", precision="3", read_only=1,
			no_copy=1, insert_after=O_GOC),
	],
}


# ---------------------------------------------------------------- phần thuần

def gom(dong):
	"""[{ma, sl}] -> [(mã, tổng)] giữ thứ tự gặp đầu. THUẦN."""
	ra = {}
	for d in dong or []:
		ra[d["ma"]] = ra.get(d["ma"], 0.0) + flt(d["sl"])
	return list(ra.items())


def tach(ma, sl, thanh_phan, cac_kho, con, da_dem, nguyen=lambda m: False, hut=None, cap=1):
	"""Nguyên liệu phải trừ để huỷ `sl` của `ma`. THUẦN, trừ dần vào `con` là tồn còn lại.

	thanh_phan(ma, sl) -> [{ma, sl, ton (mã giữ tồn)}] hoặc None khi không có công thức để tách
	con(ma, kho) -> tồn dùng được; con.tru(ma, kho, so)
	da_dem(ma, kho) -> mã đã được kiểm kê ở kho đó sau lúc làm mẻ
	hut(ma, kho) -> số đếm thiếu so với sổ, dùng cho bán thành phẩm; hut.tru như con. None: coi như thiếu đủ
	Xét lần lượt từng kho: kho nào đã đếm thì phần còn lại tính vào lần đếm đó, kho chưa đếm thì trừ tồn.
	Trả ([{ma, kho, sl}], [{ma, sl, ly_do}])."""
	tru, chua = [], []
	for d in thanh_phan(ma, sl) or []:
		m, can = d["ma"], flt(d["sl"])
		if can <= 0:
			continue
		sau = (lambda so: cap < CAP_TOI_DA and thanh_phan(m, so) is not None)
		if not d.get("ton"):
			# Mã không giữ tồn: có công thức thì tách tiếp, không thì là nước máy, không có gì để trừ.
			if sau(can):
				_noi(tru, chua, tach(m, can, thanh_phan, cac_kho, con, da_dem, nguyen, hut, cap + 1))
			continue
		if nguyen(m):
			can = float(int(can + 0.5))
			if can <= 0:
				chua.append({"ma": m, "sl": flt(d["sl"]), "ly_do": THIEU})
				continue
		for k in cac_kho:
			if da_dem(m, k):
				phu = round(min(hut(m, k), can), 3) if hut and sau(can) else round(can, 3)
				if phu > LI:
					chua.append({"ma": m, "kho": k, "sl": phu, "ly_do": DEM})
					if hut:
						hut.tru(m, k, phu)
					can = round(can - phu, 6)
				if can <= LI:
					break
				continue
			lay = round(min(con(m, k), can), 3)
			if nguyen(m):
				lay = float(int(lay + LI))
			if lay <= LI:
				continue
			con.tru(m, k, lay)
			tru.append({"ma": m, "kho": k, "sl": lay})
			can = round(can - lay, 6)
			if can <= LI:
				break
		if can <= LI:
			continue
		if sau(can):
			_noi(tru, chua, tach(m, can, thanh_phan, cac_kho, con, da_dem, nguyen, hut, cap + 1))
		else:
			chua.append({"ma": m, "sl": round(can, 3), "ly_do": THIEU})
	return gop(tru, ("ma", "kho")), gop(chua, ("ma", "kho", "ly_do"))


def cac_ma(ma, thanh_phan, cap=1):
	"""Mọi mã có thể gặp khi tách `ma`, kể cả chính nó và bán thành phẩm trung gian. THUẦN."""
	ra = {ma}
	for d in (thanh_phan(ma, 1.0) if cap <= CAP_TOI_DA else None) or []:
		ra |= cac_ma(d["ma"], thanh_phan, cap + 1)
	return ra


def _noi(tru, chua, them):
	tru.extend(them[0])
	chua.extend(them[1])


def gop(ds, khoa):
	"""Cộng `sl` các dòng cùng khoá, giữ thứ tự. THUẦN."""
	ra = {}
	for d in ds:
		k = tuple(d.get(x) for x in khoa)
		if k in ra:
			ra[k]["sl"] = round(ra[k]["sl"] + d["sl"], 3)
		else:
			ra[k] = dict(d)
	return list(ra.values())


class Con:
	"""Tồn còn lại khi nhiều dòng của một phiếu cùng lấy một nguyên liệu."""

	def __init__(self, doc):
		self.doc, self.so = doc, {}

	def __call__(self, ma, kho):
		if (ma, kho) not in self.so:
			self.so[(ma, kho)] = max(flt(self.doc(ma, kho)), 0.0)
		return self.so[(ma, kho)]

	def tru(self, ma, kho, so):
		self.so[(ma, kho)] = max(self(ma, kho) - so, 0.0)


def _ghi(luc):
	return luc.strftime("%H:%M %d/%m")


def cac_lua_chon(cac_lan, dong_tu="Làm"):
	"""Các câu trả lời cho "mẻ này làm lúc nào" quanh các lần kiểm kê, mới trước. THUẦN.

	[{luc, nhan}]: `luc` là thời điểm đem so với lần đếm (moc_dem: đếm SAU `luc` là đã gồm)."""
	cum = []
	for x in sorted(set(cac_lan or [])):
		if cum and x - cum[-1][1] <= datetime.timedelta(minutes=CACH_LAN_DEM):
			cum[-1][1] = x
		else:
			cum.append([x, x])
	if not cum:
		return []
	giay = datetime.timedelta(seconds=1)
	ra = [{"luc": str(cum[-1][1].replace(microsecond=0) + giay), "nhan": "%s sau lần đếm %s" % (dong_tu, _ghi(cum[-1][1]))}]
	for i in range(len(cum) - 2, -1, -1):
		ra.append({"luc": str(cum[i][1].replace(microsecond=0) + giay),
			"nhan": "%s giữa lần đếm %s và %s" % (dong_tu, _ghi(cum[i][1]), _ghi(cum[i + 1][0]))})
	ra.append({"luc": str(cum[0][0].replace(microsecond=0) - giay), "nhan": "%s trước lần đếm %s" % (dong_tu, _ghi(cum[0][0]))})
	return ra


def con_hut(lan_hut, da_ghi):
	"""Số đếm thiếu còn lại sau khi trừ các lần huỷ trước đã dùng nó để khỏi trừ kho. THUẦN.

	lan_hut: {(mã, kho): [(thời điểm đếm, số thiếu)]}; da_ghi: [{ma, kho, sl, luc}] là các dòng lý do DEM đã lưu.
	Đếm thiếu 500 mà hai người cùng báo huỷ 500 trước lần đếm thì chỉ một người được coi là đã tính."""
	from vagabond.moc_dem import _gio
	ra = {k: sorted([t, flt(so)] for t, so in v) for k, v in lan_hut.items()}
	for x in da_ghi or []:
		if x.get("ly_do") != DEM or not x.get("luc"):
			continue
		sl, luc = flt(x.get("sl")), _gio(x["luc"])
		for o in ra.get((x.get("ma"), x.get("kho")), []):
			if o[0] > luc and sl > 0:
				lay = min(o[1], sl)
				o[1], sl = o[1] - lay, sl - lay
	return ra


def doc_chua(chu):
	"""Ô vgb_huy_chua_tru -> danh sách dòng; hỏng hay trống thì rỗng. THUẦN."""
	try:
		ds = json.loads(chu or "[]")
	except (TypeError, ValueError):
		return []
	return [x for x in ds if isinstance(x, dict)] if isinstance(ds, list) else []


def ma_hien(x):
	"""Món bị huỷ của một dòng: bán thành phẩm gốc, không có thì chính mã dòng. THUẦN."""
	return x.get("goc") or x.get("ma")


def theo_mon(ds):
	"""Tiền và số lượng huỷ theo món bị huỷ, nhiều tiền trước. THUẦN. ds: các dòng của tai_chinh.dong_huy.

	Nguyên liệu tách từ bán thành phẩm cộng về bán thành phẩm đó; số lượng lấy số bếp báo huỷ, mỗi
	phiếu tính một lần chứ không cộng gram của từng nguyên liệu."""
	ra, da = {}, set()
	for x in ds or []:
		k = ma_hien(x)
		o = ra.setdefault(k, {"ma": k, "ten": (x.get("goc_ten") if x.get("goc") else x.get("ten")) or k,
			"dvt": (x.get("goc_dvt") if x.get("goc") else x.get("dvt")) or "", "sl": 0.0, "tien": 0.0})
		o["tien"] += flt(x.get("tien"))
		if not x.get("goc"):
			o["sl"] += flt(x.get("sl"))
		elif (x.get("phieu"), k) not in da:
			da.add((x.get("phieu"), k))
			o["sl"] += flt(x.get("goc_sl"))
	return sorted(({**o, "sl": round(o["sl"], 3), "tien": round(o["tien"], 2)} for o in ra.values()),
		key=lambda o: (-o["tien"], o["ma"]))


def theo_nhom(ds, khoa):
	"""[{ten, tien}] cộng theo khoa(dòng), nhiều tiền trước. THUẦN."""
	ra = {}
	for x in ds or []:
		k = khoa(x) or "Chưa ghi"
		ra[k] = ra.get(k, 0.0) + flt(x.get("tien"))
	return [{"ten": k, "tien": round(v, 2)} for k, v in sorted(ra.items(), key=lambda t: (-t[1], t[0]))]


def bang_huy(ds, chua, ten_bep):
	"""Khối Chi phí huỷ của màn Tỉ lệ giá vốn và hao hụt. THUẦN."""
	chua = chua or []

	def cong(ly):
		return round(sum(flt(x.get("tien")) for x in chua if x.get("ly_do") == ly), 2)
	return {"tong": round(sum(flt(x.get("tien")) for x in ds or []), 2), "so_phieu": len({x.get("phieu") for x in ds or []}),
		"theo_bep": theo_nhom(ds, lambda x: ten_bep(x.get("kho_phieu") or x.get("kho"))),
		"theo_ly_do": theo_nhom(ds, lambda x: x.get("ly_do")), "theo_mon": theo_mon(ds),
		"da_dem": cong(DEM), "kho_thieu": cong(THIEU),
		"chua_mon": theo_nhom(chua, lambda x: x.get("goc_ten") or x.get("goc"))}


# ------------------------------------------------------------ phần chạm hệ

def _la_btp(cac_ma):
	"""Các mã thuộc nhóm bán thành phẩm (kể cả nhóm con), đang dùng, có công thức mặc định đã duyệt."""
	from vagabond.de_xuat_cong_thuc import NHOM_BTP, _DK_NHOM
	cac_ma = tuple({m for m in cac_ma or () if m})
	if not cac_ma:
		return set()
	return set(frappe.db.sql_list("""select i.name from `tabItem` i join `tabItem Group` g on g.name = i.item_group
		where i.name in %%(ma)s and i.disabled = 0 and %s and exists (select 1 from `tabBOM` b where b.item = i.name
			and b.docstatus = 1 and b.is_active = 1 and b.is_default = 1)""" % _DK_NHOM, {"goc": NHOM_BTP, "ma": cac_ma}))


def tim(tru=()):
	"""Mọi bán thành phẩm tách được theo công thức, trừ các mã đã có trong danh sách còn tồn."""
	from vagabond.de_xuat_cong_thuc import NHOM_BTP, _DK_NHOM
	tru = set(tru)
	ds = frappe.db.sql("""select i.name as ma, i.item_name as ten, i.item_group as nhom, i.stock_uom as dvt
		from `tabItem` i join `tabItem Group` g on g.name = i.item_group
		where i.disabled = 0 and %s and exists (select 1 from `tabBOM` b where b.item = i.name
			and b.docstatus = 1 and b.is_active = 1 and b.is_default = 1)
		order by i.item_name""" % _DK_NHOM, {"goc": NHOM_BTP}, as_dict=True)
	return [dict(d, ton=0.0, gia_von=None, ct=1) for d in ds if d["ma"] not in tru]


def _cac_kho(ma, kho, cong_ty):
	"""Nơi lấy nguyên liệu: kho người lập chọn, rồi kho nguyên liệu của bếp làm món."""
	from vagabond.may_ghi_sx import _cong_thuc, _kho_nguon
	k = _kho_nguon(ma, _cong_thuc(ma), cong_ty)
	return [kho] + ([k] if k and k != kho else [])


def _thanh_phan_cua(cong_ty):
	from erpnext.manufacturing.doctype.bom.bom import get_bom_items_as_dict
	from vagabond.may_ghi_sx import _cong_thuc
	btp, nho = {}, {}

	def doc(ma, sl):
		if ma not in btp:
			btp[ma] = _cong_thuc(ma) if _la_btp([ma]) else None
		if not btp[ma]:
			return None
		if (ma, sl) not in nho:
			dong = get_bom_items_as_dict(btp[ma], cong_ty, qty=sl, fetch_exploded=1, include_non_stock_items=True)
			giu = dict(frappe.get_all("Item", filters={"name": ["in", list(dong) or [""]]}, fields=["name", "is_stock_item"], as_list=True))
			nho[(ma, sl)] = [{"ma": m, "sl": flt(d.qty), "ton": cint(giu.get(m))} for m, d in dong.items()]
		return nho[(ma, sl)]
	return doc


def _nguyen(ma):
	from vagabond.may_ghi_sx import dem_nguyen
	dvt = frappe.get_cached_value("Item", ma, "stock_uom")
	return dem_nguyen(dvt, frappe.get_cached_value("UOM", dvt, "must_be_whole_number"))


def _gia(ma):
	"""Giá tạm tính một đơn vị kho, cùng thứ tự ưu tiên với màn Giá vốn tạm tính."""
	from vagabond.gia_von_tam import gia_la
	from vagabond.may_ghi_sx import _cong_thuc
	it = frappe.db.get_value("Item", ma, ["valuation_rate", "last_purchase_rate"], as_dict=True) or {}
	gia = flt(gia_la(frappe.get_all("Bin", filters={"item_code": ma}, fields=["actual_qty", "stock_value"]),
		it.get("valuation_rate"), it.get("last_purchase_rate"))[0])
	if not gia:
		# Bán thành phẩm con chưa từng nhập kho thì không có giá kho: lấy giá theo công thức.
		b = frappe.db.get_value("BOM", _cong_thuc(ma) or "", ["total_cost", "quantity"], as_dict=True)
		gia = flt(b.total_cost) / flt(b.quantity) if b and flt(b.quantity) else 0.0
	return gia


def _ton(ma, kho):
	return flt(frappe.db.get_value("Bin", {"item_code": ma, "warehouse": kho}, "actual_qty"))


def _doc_luc(luc):
	"""Câu trả lời "làm lúc nào" gửi từ app: phải là thời điểm đọc được, trong tuần qua, không ở tương lai."""
	from vagabond.moc_dem import _gio
	try:
		x = _gio(luc)
	except (ValueError, IndexError):
		frappe.throw("Giờ làm mẻ không đọc được. Tải lại app rồi chọn lại.")
	nay = now_datetime()
	if x > nay + datetime.timedelta(minutes=1) or x < nay - datetime.timedelta(days=SO_NGAY_DEM + 4):
		frappe.throw("Giờ làm mẻ không hợp lệ. Mở lại phiếu rồi chọn lại.")
	return x


@contextlib.contextmanager
def khoa_kho(kho):
	"""Mỗi kho ghi huỷ lần lượt: hai người báo cùng lúc thì người sau phải thấy số đếm thiếu người trước đã dùng.

	Gọi TRƯỚC khi ghi gì: commit ở đây chỉ để lần đọc sau khi có khoá thấy dữ liệu mới nhất, không đọc bản chụp cũ."""
	ten = "vgb_huy_" + hashlib.sha256(str(kho).encode()).hexdigest()[:40]
	if not frappe.db.sql("select get_lock(%s, 15)", (ten,))[0][0]:
		frappe.throw("Kho này đang ghi một phiếu huỷ khác. Chờ vài giây rồi bấm lại.")
	try:
		frappe.db.commit()
		yield
	finally:
		frappe.db.sql("select release_lock(%s)", (ten,))


def tinh(kho, dong, cong_ty, luc_lam=None):
	"""Phiếu huỷ sẽ trừ gì. Chỉ đọc.

	Trả {dong: [{ma, sl, kho, goc, goc_sl}], chua: [{goc, ma, ten, dvt, sl, ly_do, tien, kho, luc}], tach: [(mã, số phải tách)],
	lan_dem: [lựa chọn], bo: câu hỏi là lúc BỎ hàng chứ không phải lúc làm mẻ}.
	`lan_dem` có nội dung mà chưa có luc_lam thì phải hỏi người lập trước khi ghi."""
	from vagabond import moc_dem
	from vagabond.xuat_kho import _chan_qua_ton
	con, mon = Con(_ton), gom(dong)
	btp = _la_btp([m for m, _sl in mon])
	tp, noi = _thanh_phan_cua(cong_ty), {}
	# Chỉ món có thể phải tách mới cần tra cả cây nguyên liệu: đủ tồn cho cả số huỷ thì không bao giờ tách.
	for m, sl in mon:
		noi[m] = _cac_kho(m, kho, cong_ty) if m in btp and sl - con(m, kho) > LI else [kho]
	# Kiểm kê tra theo MỌI mã trong cây tách: bán thành phẩm trung gian đã tách hết thì không còn dòng nào mang mã nó.
	cap, tu = set(), now_datetime() - datetime.timedelta(days=SO_NGAY_DEM)
	for m, sl in mon:
		cay = cac_ma(m, tp) if m in btp and sl - con(m, kho) > LI else {m}
		cap |= {(x, k) for x in cay for k in noi[m]}
	lan = moc_dem.cac_lan_dem(cap, tu)
	lan_hut = moc_dem.cac_lan_hut(lan, tu)
	if lan_hut:
		lan_hut = con_hut(lan_hut, chua_tru(tu.date(), now_datetime().date()))

	def chay(luc=None):
		def da_dem(m, k):
			return bool(luc and moc_dem.da_nam_trong_dem(luc, lan.get((m, k))))
		con.so = {}
		hut = Con(lambda m, k: sum(so for t, so in lan_hut.get((m, k), []) if luc and t > luc))
		thang, kq, can_tach = [], [], []
		for m, sl in mon:
			# Lần đếm sau lúc bỏ hàng đã thiếu sẵn phần này: sổ đã giảm theo số đếm, trừ nữa là trừ hai lần.
			phu = round(min(hut(m, kho), sl), 3)
			if phu > LI:
				hut.tru(m, kho, phu)
				kq.append((m, sl, [], [{"ma": m, "kho": kho, "sl": phu, "ly_do": DEM}]))
			else:
				phu = 0
			cl = round(sl - phu, 3)
			co = cl if m not in btp else round(min(con(m, kho), cl), 3)
			if co > LI:
				con.tru(m, kho, co)
				thang.append({"ma": m, "sl": co, "kho": kho, "goc": None, "goc_sl": 0})
			if round(cl - co, 3) > LI:
				can_tach.append((m, round(cl - co, 3), round(sl - co, 3)))
		for m, sl, goc_sl in can_tach:
			kq.append((m, goc_sl) + tach(m, sl, tp, noi[m], con, da_dem, _nguyen, hut))
		return thang, kq, [(m, sl) for m, sl, _g in can_tach]
	cac_lan = [x for ds in lan.values() for x in ds]
	lua, luc = cac_lua_chon(cac_lan), None
	kq = chay()
	cac = [chay(moc_dem._gio(x["luc"])) for x in lua]
	bo = not any(x[2] for x in [kq] + cac)
	if all(x == kq for x in cac):
		lua = []  # trả lời thế nào cũng ra một kết quả thì không hỏi
	else:
		lua = cac_lua_chon(cac_lan, "Bỏ" if bo else "Làm")
		if luc_lam:
			luc = _doc_luc(luc_lam)
			kq = chay(luc)
	thang, phan, can_tach = kq
	if luc or not lua:
		# Món không tách được mà vượt tồn: giữ nguyên câu báo cũ. Còn phải hỏi thì chưa biết phần phải trừ là bao nhiêu.
		_chan_qua_ton(kho, [d for d in thang if d["ma"] not in btp])
	ra, chua, ten = list(thang), [], {}
	for m, sl, tru, thieu in phan:
		ra += [dict(d, goc=m, goc_sl=sl) for d in tru]
		for d in thieu:
			t = ten.setdefault(d["ma"], frappe.db.get_value("Item", d["ma"], ["item_name", "stock_uom"], as_dict=True) or {})
			chua.append(dict(d, goc=m, goc_sl=sl, goc_ten=frappe.get_cached_value("Item", m, "item_name") or m, ten=t.get("item_name") or d["ma"], dvt=t.get("stock_uom") or "",
				tien=round(flt(d["sl"]) * _gia(d["ma"]), 2), **({"luc": str(luc)} if luc and d["ly_do"] == DEM else {})))
	return {"dong": ra, "chua": chua, "tach": can_tach, "lan_dem": lua, "bo": int(bo)}


def tom_tat(kho, kq):
	"""Phần màn hình cần để hỏi lại người lập: tách món nào, phần nào không trừ, điều gì nên xem trước."""
	from vagabond.may_ghi_sx import _lenh_mo
	ra = []
	for m, sl in kq["tach"]:
		it = frappe.db.get_value("Item", m, ["item_name", "stock_uom"], as_dict=True) or {}
		ra.append({"ma": m, "ten": it.get("item_name") or m, "dvt": it.get("stock_uom") or "", "sl": sl,
			"so_nl": len({d["ma"] for d in kq["dong"] if d["goc"] == m}),
			"kho_tru": sorted({d["kho"] for d in kq["dong"] if d["goc"] == m}),
			"lenh": [w.name for w in _lenh_mo(m)],
			"kho_khac": frappe.get_all("Bin", filters={"item_code": m, "warehouse": ["!=", kho], "actual_qty": [">", LI]},
				fields=["warehouse as kho", "actual_qty as ton"], order_by="actual_qty desc", limit_page_length=3)})
	return {"tach": ra, "chua": [{k: d[k] for k in ("goc", "ma", "ten", "dvt", "sl", "ly_do")} for d in kq["chua"]],
		"lan_dem": kq["lan_dem"], "bo": kq["bo"], "so_dong": len(kq["dong"])}


def chua_tru(tu, den, phieu=None):
	"""Phần huỷ không trừ kho trong kỳ, giá tạm tính lúc lập: của phiếu xuất huỷ đã ghi sổ, và của mẻ chỉ ghi nhận."""
	ra = []
	for ten, chu in frappe.db.sql("""select name, vgb_huy_chua_tru from `tabStock Entry` where docstatus=1
			and posting_date between %s and %s and purpose='Material Issue' and coalesce(vgb_ly_do_huy,'')!=''
			and coalesce(vgb_huy_chua_tru,'')!=''""" + (" and name in %s" if phieu is not None else ""),
			(str(tu), str(den)) + ((tuple(phieu) or ("",),) if phieu is not None else ())):
		ra += [dict(x, phieu=ten) for x in doc_chua(chu)]
	# Mẻ không còn gì để trừ thì không có phiếu kho, chỉ có dòng ghi nhận (giay_huy.ghi_khong_tru).
	for ten, chu in frappe.db.sql("""select name, chua_tru from `tabVagabond Giay Huy` where trang_thai=%s and ngay between %s and %s""" + (
			" and name in %s" if phieu is not None else ""), (KHONG_TRU, str(tu), str(den)) + ((tuple(phieu) or ("",),) if phieu is not None else ())):
		ra += [dict(x, phieu=ten) for x in doc_chua(chu)]
	return ra


def them_ly_do():
	"""after_migrate: ô Lý do huỷ tạo trên Desk, nếu là ô chọn thì chèn lựa chọn còn thiếu, giữ mọi lựa chọn cũ."""
	from vagabond.bep_phu_trach import them_lua_chon
	from vagabond.xuat_kho import LY_DO_HUY
	cf = frappe.db.get_value("Custom Field", {"dt": "Stock Entry", "fieldname": "vgb_ly_do_huy"}, ["name", "fieldtype", "options"], as_dict=True)
	if not cf or cf.fieldtype != "Select":
		return []
	moi, them = them_lua_chon(cf.options, LY_DO_HUY)
	if them:
		frappe.db.set_value("Custom Field", cf.name, "options", moi)
		frappe.clear_cache(doctype="Stock Entry")
	return them
