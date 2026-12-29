# -*- coding: utf-8 -*-
"""v1183: Nhãn hiệu, Xuất xứ, Quy cách của từng dòng đơn mua, thay cho tên dài trên hoá đơn nhà cung cấp.

Anh Việt 29/12/2026: tên món đã rút ngắn nhưng dòng bên dưới vẫn là nguyên văn tên trên hoá đơn, rất dài.
Tách thành "Nhãn hiệu:", "Xuất xứ:", "Quy cách:"; bao bì đặt in thì "Quy cách:", "Chất liệu:", "In ấn:".

Mọi dòng nằm trong MỘT ô chữ `vgb_dac_diem`, mỗi dòng "Nhãn: giá trị", ở hai nơi:
  - dòng đơn mua, phiếu nhập: đúng những gì in ra và Kho thấy. ERPNext tự chép ô cùng tên sang phiếu nhập;
  - MInvoice NCC Map: các ô Thu mua đã ghi cho một tên hàng, giữ cả nhãn để trống, vì để trống cũng là
    người đã chọn. Một mã có nhiều hãng nên không đặt trên Món.
Máy chỉ điền điều đọc được: nhãn hiệu có trong tên và đã khai ở ô Thương hiệu, quy cách theo đơn vị đã đối
chiếu. Xuất xứ không đoán, chỉ theo tên khác cùng món, cùng nhãn hiệu mà Thu mua đã ghi.

`vgb_hang_mua` giữ nguyên văn để khớp hoá đơn. Ba dòng mới chưa nói đủ (thiếu nhãn hiệu, thiếu hạng, phần
trăm béo) thì thêm dòng "Tên hàng:" ghi tên gốc, để nhà cung cấp không giao nhầm loại."""

import json
import re

import frappe
from frappe.utils import cint, flt

from vagabond.ten_hang_ncc import _CO, _DON_VI_DO, O_HANG, dau_hang, khoa

O = "vgb_dac_diem"
LOAI = "MInvoice NCC Map"
HIEU, XU, CACH, CHAT, IN, GOC = "Nhãn hiệu", "Xuất xứ", "Quy cách", "Chất liệu", "In ấn", "Tên hàng"
NGUOI_GHI = (HIEU, XU, CACH)
THU_TU = (HIEU, XU, CACH, CHAT, IN, GOC)
DAI = 100

TRUONG_MOI = {
	"Purchase Order Item": [
		{"fieldname": O, "label": "Nhãn hiệu, xuất xứ, quy cách", "fieldtype": "Small Text", "insert_after": O_HANG,
			"description": "Mỗi dòng một ý, ví dụ Nhãn hiệu: Meiji. Bản in đơn mua in đúng các dòng này. Máy điền khi lưu đơn."},
	],
	"Purchase Receipt Item": [
		{"fieldname": O, "label": "Nhãn hiệu, xuất xứ, quy cách", "fieldtype": "Small Text", "insert_after": O_HANG,
			"read_only": 1, "description": "Chép từ đơn mua, để Kho nhận đúng hàng đã đặt."},
	],
}
TRUONG_NHO = {LOAI: [{"fieldname": O, "label": "Nhãn hiệu, xuất xứ, quy cách Thu mua đã ghi", "fieldtype": "Small Text",
	"insert_after": "item_code", "description": "Đơn mua sau của đúng tên hàng này lấy theo đây."}]}


# ================================================================== THUẦN


def doc(chu):
	"""Đọc ô chữ thành [(nhãn, giá trị)], giữ dòng để trống. Dòng không có nhãn thì nhãn rỗng. THUẦN."""
	ra = []
	for d in str(chu or "").splitlines():
		n, co, v = d.strip().partition(":")
		if co and n.strip() in THU_TU:
			ra.append((n.strip(), v.strip()))
		elif d.strip():
			ra.append(("", d.strip()))
	return ra


def viet(cap, giu_trong=False):
	"""[(nhãn, giá trị)] thành ô chữ. THUẦN."""
	return "\n".join(("%s: %s" % (n, v) if n else v).strip() for n, v in cap or [] if v or (giu_trong and n))


def nhan_hieu(ten, thuong_hieu):
	"""Hãng khai ở ô Thương hiệu mà tên hàng có ghi, không thấy thì rỗng. Nhiều hãng cùng khớp thì lấy tên dài
	nhất ("Metro Chef" thắng "Metro"). THUẦN."""
	from vagabond.hang_duoc_mua import da_chot
	from vagabond.quy_tac_ma import tach_hang

	return max([x for x in tach_hang(thuong_hieu) if da_chot(ten, x)], key=len, default="")


def so_do(luong, long_):
	"""1000 ml ra "1 lít", 2500 g ra "2,5 kg". THUẦN."""
	v, dv = (luong / 1000.0, "lít" if long_ else "kg") if luong >= 1000 else (luong, "ml" if long_ else "g")
	return "%s %s" % (("%.3f" % v).rstrip("0").rstrip(".").replace(".", ","), dv)


_VO = r"(túi|hộp|gói|bao|chai|lon|hũ|vỉ|khay|thùng|can|bình|xô|cục|khối|thỏi)"


def _co_trong(ten):
	"""[(lượng theo g hoặc ml, là chất lỏng, vị trí đầu, vị trí cuối)] đọc được trong tên. THUẦN."""
	ra = []
	for m in _CO.finditer(str(ten or "")):
		dv = m.group(2).lower()
		ra.append((float(m.group(1).replace(",", ".")) * (1000 if dv in ("kg", "kilogram", "lít", "lit", "l") else 1),
			dv in ("ml", "lít", "lit", "l"), m.start(), m.end()))
	return [x for x in ra if x[0] > 0]


def quy_cach(ten, dvt, he_so, dvt_kho):
	"""Câu Quy cách máy đọc được: "Hộp 1 lít, thùng 12 hộp". Không chắc thì rỗng. THUẦN.

	Đơn vị đóng gói lấy theo hệ số đã đối chiếu (đơn đang đặt đúng cỡ đó). Đặt theo Kg, Gram thì chỉ đọc
	khi tên ghi đúng một cỡ."""
	ten, kho, cf = str(ten or ""), khoa(dvt_kho), flt(he_so)
	co = _co_trong(ten)
	if kho not in ("gram", "g", "ml"):
		if cf <= 1 or khoa(dvt) == kho or not dvt:
			return ""
		return "%s %s %s" % (dvt, "{:,.0f}".format(cf).replace(",", "."), "cái" if kho in ("pcs", "nos", "cái") else str(dvt_kho).lower())
	if dvt and khoa(dvt) not in _DON_VI_DO and cf > 1:
		dung = next((c for c in co if abs(c[0] - cf) <= 0.05 * cf), None)
		cau = "%s %s" % (dvt, so_do(*(dung[:2] if dung else (cf, kho == "ml"))))
		if dung and khoa(dvt) != "thùng":
			truoc = re.search(r"(?<![\d.,])(\d{1,3})\s*[xX*]\s*$", ten[:dung[2]])
			sau = re.match(r"\s*[xX*]\s*(\d{1,3})(?![\d.,%])", ten[dung[3]:])
			n = int((truoc or sau).group(1)) if truoc or sau else 0
			if n > 1:
				cau += ", thùng %d %s" % (n, str(dvt).lower())
		return cau
	if len({c[0] for c in co}) != 1:
		return ""
	c = co[0]
	vo = re.search(_VO + r"\s*$", ten[:c[2]], re.I) or re.match(r"\s*/\s*" + _VO, ten[c[3]:], re.I)
	return "%s %s" % (vo.group(1).capitalize() if vo else "Loại", so_do(c[0], c[1]))


_LA_IN = re.compile(r"^(in(?![a-zà-ỹ])|ép kim|cán (mờ|bóng)|dập nổi|phủ)", re.I)
_LA_CHAT = re.compile(r"gsm|kraft|ivory|couche|ford|chipboard|carton|vải|(?<![a-zà-ỹ])giấy|(?<![a-zà-ỹ])c300|cán pe|\d lớp", re.I)
_TACH_IN = re.compile(r"\s+(?=(?:in(?![a-zà-ỹ])|ép kim|dập nổi|cán mờ|cán bóng)\s*)", re.I)


def tach_bao_bi(chu):
	"""Ô Quy cách của bao bì thành Quy cách, Chất liệu, In ấn. Không nhận ra chất liệu hay in ấn nào thì để
	cả câu ở Quy cách. Mọi chữ đều có mặt ở một trong ba dòng. THUẦN."""
	o = {CACH: [], CHAT: [], IN: []}
	for doan in re.split(r",(?!\d)", " ".join(str(chu or "").split())):
		if not doan.strip():
			continue
		# "giấy Kraft 210gsm ép kim logo": chất liệu đứng trước, phần in đứng sau.
		phan = _TACH_IN.split(doan.strip(), maxsplit=1) if _LA_CHAT.search(doan) and not _LA_IN.match(doan.strip()) else [doan.strip()]
		for p in phan:
			la_quai = khoa(p).startswith(("quai", "nút"))
			o[IN if _LA_IN.match(p) else CHAT if _LA_CHAT.search(p) and not la_quai else CACH].append(p)
	hoa = lambda s: s[:1].upper() + s[1:]  # noqa: E731
	return [(n, hoa(", ".join(o[n]))) for n in (CACH, CHAT, IN) if o[n]]


def thieu_hang(ten_goc, da_co):
	"""Các hạng, số hiệu, phần trăm của tên gốc mà chữ `da_co` chưa có, viết lại đọc được. THUẦN."""
	(ma, so, pt), (ma2, so2, pt2) = dau_hang(ten_goc), dau_hang(da_co)
	return (["%s%d" % (a.upper(), b) for a, b in sorted(ma - ma2)] + ["số %d" % x for x in sorted(so - so2)]
		+ ["%s%%" % ("%g" % x).replace(".", ",") for x in sorted(pt - pt2)])


_BO_QUA = {"loai", "hang", "tui", "hop", "goi", "bao", "chai", "lon", "hu", "vi", "thung", "kg", "g", "gr", "gram", "ml", "lit", "l", "x", "cai"}


def con_chu_rieng(ten_goc, da_co):
	"""Tên gốc còn chữ nào nói lên loại hàng mà `da_co` chưa có không ("Nâu", "Envy"). THUẦN."""
	from vagabond.hang_duoc_mua import _chu

	co = set(_chu(da_co).split())
	return [t for t in _chu(_CO.sub(" ", str(ten_goc or ""))).split() if t not in co and t not in _BO_QUA and not t.isdigit()]


def dong(ten_mon, ten_goc, may, nguoi=None, bao_bi=None):
	"""Các dòng dưới tên món, [(nhãn, giá trị)]. THUẦN.

	may, nguoi: {nhãn: giá trị}; nguoi có mặt thì thắng máy ở đúng nhãn đó, kể cả khi để trống.
	bao_bi: kết quả `tach_bao_bi` của món bao bì. Hạng, phần trăm còn thiếu thì máy thêm vào Quy cách; phần
	người đã ghi thì không sửa chữ của họ. Còn thiếu nữa thì có dòng Tên hàng."""
	if bao_bi:
		o = dict(bao_bi)
	elif khoa(ten_goc):
		o = {n: (nguoi[n] if nguoi and n in nguoi else (may or {}).get(n) or "") for n in NGUOI_GHI}
	else:
		return []
	chu = lambda: " , ".join([str(ten_mon or "")] + [v for v in o.values() if v])  # noqa: E731
	thieu = thieu_hang(ten_goc, chu())
	if thieu and not (nguoi and CACH in nguoi and not bao_bi):
		o[CACH] = ", ".join([x for x in [o.get(CACH)] if x] + thieu)
		thieu = thieu_hang(ten_goc, chu())
	if khoa(ten_goc) and (thieu or not (bao_bi or o.get(HIEU) or not con_chu_rieng(ten_goc, chu()))):
		o[GOC] = " ".join(str(ten_goc).split())
	return [(n, o[n]) for n in THU_TU if o.get(n)]


def _gon(v):
	return " ".join(str(v or "").split())


def doc_gui(v):
	"""Các ô người bấm đã sửa: {nhãn: (chữ lúc mở hộp, chữ mới)}. Không gửi, không ô nào đổi thì None. Sai dạng thì
	ValueError. THUẦN."""
	if v is None or v == "":
		return None
	v = json.loads(v) if isinstance(v, str) else v
	if not isinstance(v, dict) or any(n not in NGUOI_GHI or not isinstance(x, (list, tuple)) or len(x) != 2 for n, x in v.items()):
		raise ValueError("dac_diem")
	ra = {n: (_gon(v[n][0]), _gon(v[n][1])) for n in NGUOI_GHI if n in v}
	ra = {n: x for n, x in ra.items() if x[0] != x[1]}
	dai = [n for n in ra if len(ra[n][1]) > DAI]
	if dai:
		raise ValueError("Ô %s dài quá %d chữ, ghi ngắn lại." % (dai[0], DAI))
	return ra or None


def ghep(hien, gui, chan=True):
	"""Đủ ba nhãn: chữ đang lưu `hien`, chỉ thay đúng ô người bấm đã sửa. Hai người mở cùng một hộp, sửa hai ô khác
	nhau thì giữ cả hai; cùng một ô mà người kia vừa ghi khác thì ValueError, không ghi đè (Codex #1187). THUẦN."""
	ra = {n: _gon((hien or {}).get(n)) for n in NGUOI_GHI}
	for n, (cu, moi) in gui.items():
		if chan and ra[n] not in (cu, moi):
			raise ValueError("Ô %s vừa có người sửa thành \"%s\". Tải lại màn rồi sửa lại." % (n, ra[n] or "để trống"))
		ra[n] = moi
	return ra


def de_nho(da, hien, gui, chan):
	"""Phần nhớ cho đơn sau: ô đã nhớ từ trước, ô vừa sửa, thêm nhãn hiệu để hàng cùng hãng theo được xuất xứ.
	Ô người chưa đụng tới thì không nhớ: quy cách hệ thống đọc theo đơn vị đang đặt, đơn sau đặt thùng thì phải khác. THUẦN."""
	du = ghep(dict(hien or {}, **da), gui, chan)
	return {n: du[n] for n in NGUOI_GHI if n in da or n in gui or (n == HIEU and du[n])}


def vgb_dac_diem_in(row):
	"""Các dòng in dưới tên món. Đơn lập trước v1183 chưa có thì in tên hàng như cũ. THUẦN."""
	cu = str(row.get(O_HANG) or "").strip()
	return doc(row.get(O)) or ([("", cu)] if cu else [])


# ============================================================ PHẦN CHẠM HỆ


def dung():
	"""Dựng ô ở dòng đơn mua, phiếu nhập và bảng ánh xạ (bảng ánh xạ là doctype lập trên Desk, máy mới có thể chưa có)."""
	from vagabond.truong_tu_them import _dung_nhom

	_dung_nhom(TRUONG_MOI, "dac_diem_hang")
	if frappe.db.exists("DocType", LOAI):
		_dung_nhom(TRUONG_NHO, "dac_diem_hang")


def _mst(v):
	return str(v or "").strip().split("-")[0]


def _anh_xa(cac_ten, khoa_dong=False):
	"""[{name, mst, ten, chu, ma}] ánh xạ của các tên hàng. So lại bằng `khoa` ở nơi gọi."""
	cac_ten = sorted({str(t or "").strip()[:140] for t in cac_ten if khoa(t)})
	if not cac_ten or not frappe.db.has_column(LOAI, O):
		return []
	return [frappe._dict(name=r.name, mst=_mst(r.supplier_mst), ten=khoa(r.ten_ncc), chu=r.get(O), ma=r.item_code) for r in frappe.db.sql(
		"select name, supplier_mst, ten_ncc, item_code, `%s` from `tab%s` where ten_ncc in %%s order by name%s" % (O, LOAI, " for update" if khoa_dong else ""),
		(tuple(cac_ten),), as_dict=True)]


def _xuat_xu(cac_ma):
	"""{(mã chung, nhãn hiệu): xuất xứ} Thu mua đã ghi cho các tên hàng khác của cùng món."""
	from vagabond.hang_duoc_mua import ma_chung_cua, ma_con_cua

	if not cac_ma or not frappe.db.has_column(LOAI, O):
		return {}, {}
	chung = ma_chung_cua(cac_ma)
	con = ma_con_cua(set(cac_ma) | set(chung.values()))
	goc = dict(chung, **con)
	ra = {}
	for r in frappe.get_all(LOAI, filters={"item_code": ["in", sorted(set(cac_ma) | set(goc) | set(goc.values()))], O: ["like", "%" + XU + ":%"]},
			fields=["item_code", O], order_by="name asc", limit_page_length=0):
		o = dict(doc(r.get(O)))
		if o.get(HIEU) and o.get(XU):
			ra.setdefault((goc.get(r.item_code, r.item_code), khoa(o[HIEU])), o[XU])
	return ra, goc


def bao_bi_cua(cac_ma):
	"""{mã: các dòng Quy cách, Chất liệu, In ấn} của các mã bao bì đã khai ô Quy cách trên Món. Bao bì lấy theo Món, không ghi riêng từng tên hàng."""
	from vagabond import bao_bi, hang_duoc_mua

	cac_ma = sorted({m for m in cac_ma or [] if m})
	ds = frappe.get_all("Item", filters={"name": ["in", cac_ma], "item_group": bao_bi.NHOM}, pluck="name", limit_page_length=0) if cac_ma else []
	bang = hang_duoc_mua.doc(ds) if ds else {}
	return {m: tach_bao_bi(x["quy_cach"]) for m, x in bang.items() if x.get("quy_cach")}


def tinh(ds):
	"""Ô chữ của từng dòng. ds: [{ma, ten_mon, ncc, hang, dvt, he_so, dvt_kho}], `nguoi` là phần vừa ghi nếu có."""
	from vagabond import hang_duoc_mua

	cac_ma = sorted({d["ma"] for d in ds if d.get("ma")})
	if not cac_ma:
		return []
	bang = hang_duoc_mua.doc(cac_ma)
	bb = bao_bi_cua(cac_ma)
	cac_ncc = sorted({d["ncc"] for d in ds if d.get("ncc")})
	mst = {s.name: _mst(s.tax_id) for s in frappe.get_all("Supplier", filters={"name": ["in", cac_ncc]}, fields=["name", "tax_id"],
		limit_page_length=0)} if cac_ncc else {}
	nho = {}
	for r in _anh_xa([d.get("hang") for d in ds]):
		if r.mst and doc(r.chu):
			nho.setdefault((r.mst, r.ten), dict(doc(r.chu)))
	xu, goc = _xuat_xu(cac_ma)
	ra = []
	for d in ds:
		x, ten = bang.get(d["ma"]) or {}, d.get("hang")
		nguoi = d.get("nguoi") or nho.get((mst.get(d.get("ncc")), khoa(ten)))
		may = {HIEU: nhan_hieu(ten, x.get("thuong_hieu")), CACH: quy_cach(ten, d.get("dvt"), d.get("he_so"), d.get("dvt_kho"))}
		hieu = nguoi[HIEU] if nguoi and HIEU in nguoi else may[HIEU]
		may[XU] = xu.get((goc.get(d["ma"], d["ma"]), khoa(hieu)), "") if hieu else ""
		ra.append(viet(dong(d.get("ten_mon"), ten, may, nguoi, bb.get(d["ma"]))))
	return ra


def cua_dong(r, ncc, nguoi=None):
	"""Dữ liệu cho `tinh` từ một dòng đơn mua."""
	return {"ma": r.get("item_code"), "ten_mon": r.get("item_name"), "ncc": ncc, "hang": r.get(O_HANG), "dvt": r.get("uom"),
		"he_so": r.get("conversion_factor"), "dvt_kho": r.get("stock_uom"), "nguoi": nguoi}


_NGUON = ("item_code", O_HANG, "uom", "conversion_factor")


def dien_don_mua(doc_, method=None):
	"""Hook validate Đơn mua, sau ten_hang_ncc.dien_don_mua. Dòng còn trống thì điền; đơn nháp đổi nhà cung cấp, món,
	tên hàng, đơn vị thì tính lại, trừ khi người sửa đúng ô này trong cùng lần lưu. Hỏng thì bỏ qua, bản in dùng tên hàng cũ."""
	if cint(doc_.get("docstatus")) != 0:
		return
	truoc = None if doc_.is_new() else doc_.get_doc_before_save()
	cu = {r.name: r for r in (truoc.get("items") if truoc else None) or []}
	# Phần Thu mua đã ghi tra theo nhà cung cấp, đổi nhà cung cấp là đổi nguồn (Codex #1187).
	doi_ncc = bool(truoc) and (truoc.get("supplier") or "") != (doc_.get("supplier") or "")
	lam = []
	for r in doc_.get("items") or []:
		t = cu.get(r.get("name"))
		doi = t and (doi_ncc or any((flt(t.get(o)) != flt(r.get(o))) if o == "conversion_factor" else (t.get(o) or "") != (r.get(o) or "") for o in _NGUON))
		if r.get("item_code") and (not doc(r.get(O)) or (doi and (t.get(O) or "") == (r.get(O) or ""))):
			lam.append(r)
	if not lam:
		return
	try:
		for r, chu in zip(lam, tinh([cua_dong(r, doc_.get("supplier")) for r in lam])):
			r.set(O, chu)
	except Exception:
		frappe.log_error(frappe.get_traceback(), "dac_diem_hang: điền đơn mua")
		# Dòng cũ của món khác còn sót lại là in sai hàng, để trống thì bản in dùng tên hàng.
		for r in lam:
			r.set(O, "")


def nho(ncc, hang, gui, hien, chan=False):
	"""Ghi các ô Thu mua vừa sửa vào ánh xạ của đúng tên hàng, giữ ô người khác đã ghi. Trả phần đã nhớ, None khi
	tên hàng chưa có ánh xạ hay nhà cung cấp chưa khai mã số thuế: nơi gọi phải nói cho người bấm biết.

	hien: ba ô đang thấy, làm nền khi ánh xạ chưa ghi gì. chan: người khác vừa sửa cùng ô thì ValueError; so với
	chữ đọc SAU khoá nên hai người bấm cùng lúc cũng thấy nhau.

	KHÔNG đổi mốc `modified`: ten_hang_ncc.mon_theo_chung_tu so mốc đó với hoá đơn để biết ai mới hơn, đụng
	vào là một ánh xạ nối nhầm món thắng lại hoá đơn đã sửa đúng (#1159)."""
	mst = _mst(frappe.db.get_value("Supplier", ncc, "tax_id"))
	ds = [r for r in _anh_xa([hang], khoa_dong=True) if mst and r.mst == mst and r.ten == khoa(hang)]
	cac = [de_nho(dict(doc(r.chu)), hien, gui, chan) for r in ds]
	for r, o in zip(ds, cac):
		frappe.db.set_value(LOAI, r.name, O, viet([(n, o[n]) for n in NGUOI_GHI if n in o], giu_trong=True), update_modified=False)
	return cac[0] if cac else None


def hoac_chan(f, *a):
	"""Gọi phép thuần, lỗi của người bấm thì thành câu trên màn."""
	try:
		return f(*a)
	except ValueError as e:
		frappe.throw(str(e) if str(e).startswith("Ô ") else "Nhãn hiệu, xuất xứ, quy cách gửi lên chưa đọc được. Tải lại màn rồi sửa lại.")


def gan_lua_chon(mon):
	"""Gom yêu cầu mua: gắn `dd` (ô chữ) vào từng tên hàng, `dd_sua` (1 là ghi được ba ô) vào từng món. mon: các món đã có `hang`."""
	bb = bao_bi_cua([m["ma"] for m in mon])
	for m in mon:
		m["dd_sua"] = 0 if m["ma"] in bb else 1
	cap = [(m, o) for m in mon for o in m.get("hang") or []]
	for (m, o), chu in zip(cap, tinh([{"ma": m["ma"], "ten_mon": m.get("ten"), "ncc": o["ncc"], "hang": o["ten"],
			"dvt": o.get("dvt") or m.get("dvt"), "he_so": o.get("he_so") or 1, "dvt_kho": m.get("dvt")} for m, o in cap])):
		o["dd"] = chu


@frappe.whitelist(methods=["POST"])
def luu(ma, ncc, ten, dac_diem):
	"""Thu mua ghi nhãn hiệu, xuất xứ, quy cách của một tên hàng ngay ở Gom yêu cầu mua. Các đơn sau tự theo."""
	from vagabond import ten_hang_ncc as th
	from vagabond.quyen_phan_he import chan_neu_khong_thu_mua

	chan_neu_khong_thu_mua("sửa nhãn hiệu, quy cách hàng mua")
	gui = hoac_chan(doc_gui, dac_diem)
	o = th.tim(th.lua_chon([ma]).get(ma), ten, ncc)
	if not o:
		frappe.throw("Tên hàng \"%s\" không còn trong danh sách của món này. Tải lại màn rồi chọn lại." % ten)
	if bao_bi_cua([ma]):
		frappe.throw("Món bao bì lấy quy cách, chất liệu, in ấn từ ô Quy cách trên mã món. Sửa ở đó.")
	i = frappe.db.get_value("Item", ma, ["item_name", "stock_uom"], as_dict=True)
	d = {"ma": ma, "ten_mon": i.item_name, "ncc": ncc, "hang": o["ten"], "dvt": o["dvt"] or i.stock_uom,
		"he_so": o["he_so"] or 1, "dvt_kho": i.stock_uom}
	hien = tinh([d])[0]
	if not gui:
		return {"dd": hien}
	nguoi = hoac_chan(nho, ncc, o["ten"], gui, dict(doc(hien)), True)
	if not nguoi:
		frappe.throw("Tên hàng này chưa có trong bảng ánh xạ nhà cung cấp nên chưa ghi nhớ được. Lập đơn xong sửa ở Đơn mua hàng.")
	return {"dd": tinh([dict(d, nguoi=nguoi)])[0]}
