# -*- coding: utf-8 -*-
"""v991: một mã hàng, nhiều hãng. Hãng là TÊN HÀNG của nhà cung cấp trên dòng mua.

Anh Việt chốt 23/12/2026 (theo Khải): nguyên liệu cùng tính chất dùng MỘT mã cho
mua, kho, công thức. Hãng không đẻ ra mã mới. Vậy lúc đặt và lúc nhận phải nhìn
thấy đang mua hãng nào, quy cách nào.

Không lập danh mục hãng. Tên hàng nhà cung cấp đã có sẵn ở hai chỗ:
  - MInvoice NCC Map: tên trên hoá đơn điện tử nối với Món, kèm đơn vị đã đối chiếu;
  - hoá đơn mua đã ghi sổ: tên, đơn vị, hệ số, giá của từng lần mua.
Tệp này ghép hai nguồn đó thành danh sách lựa chọn cho từng món. Tên được chọn
nằm ở ô `vgb_hang_mua` trên dòng đơn mua; ERPNext tự chép ô cùng tên sang phiếu nhập.

Ô này cố ý KHÁC tên với `ten_hang_ncc` của hoá đơn mua: ô kia là chữ nguyên văn trên
hoá đơn điện tử, dung_lai_hddt và quy_cach_ncc so đúng từng chữ, không được để chữ
trên đơn mua chảy sang.

Phần THUẦN đứng trước vạch, phần chạm hệ đứng sau.
"""

import re

import frappe
from frappe.utils import add_days, cint, flt, nowdate

O_HANG = "vgb_hang_mua"
NHAN = "Hàng đặt: "
# Giá và quy cách chỉ đọc hoá đơn trong khoảng này; tên cũ hơn chỉ còn nếu có trong ánh xạ.
SO_NGAY_GIA = 365

TRUONG_MOI = {
	"Purchase Order Item": [
		{"fieldname": O_HANG, "label": "Tên hàng nhà cung cấp", "fieldtype": "Data", "length": 140,
			"insert_after": "item_name", "allow_on_submit": 0,
			"description": "Hãng và quy cách đang đặt, đúng tên nhà cung cấp ghi. Máy điền theo lần mua gần nhất."},
	],
	"Purchase Receipt Item": [
		{"fieldname": O_HANG, "label": "Tên hàng nhà cung cấp", "fieldtype": "Data", "length": 140,
			"insert_after": "item_name", "read_only": 1,
			"description": "Chép từ đơn mua, để Kho nhận đúng hãng đã đặt."},
	],
}


# ================================================================== THUẦN


def khoa(ten):
	"""Khoá so tên hàng: gọn khoảng trắng, không phân biệt hoa thường, giữ dấu. THUẦN."""
	return " ".join(str(ten or "").split()).casefold()


def gom_lua_chon(anh_xa, hoa_don, don_vi, dvt_kho):
	"""Ghép ánh xạ và hoá đơn thành lựa chọn của từng món. THUẦN.

	anh_xa: [{ma, ten, ncc: [mã nhà cung cấp], dvt}].
	hoa_don: MỚI NHẤT TRƯỚC [{ma, ten, ncc, dvt, cf, gia, ngay, dvt_kho}], `ma` là Món mà
	ánh xạ hiện đang trỏ tới (hoá đơn cũ có thể còn mang mã cũ).
	don_vi: {ma: {đơn vị: hệ số}}; dvt_kho: {ma: đơn vị kho}.
	Trả {ma: [{ten, ncc, dvt, he_so, gia, ngay}]}, lần mua gần nhất đứng đầu. `gia` theo
	MỘT đơn vị kho. Đơn vị không còn trên Món, hay hệ số đã đổi, thì bỏ trống đơn vị."""
	ra = {}

	def _dat(ma, ncc, ten):
		return ra.setdefault(ma, {}).setdefault((ncc, khoa(ten)),
			{"ten": str(ten).strip()[:140], "ncc": ncc, "dvt": "", "he_so": 0.0, "gia": 0.0, "ngay": ""})

	for r in hoa_don or []:
		if not khoa(r.get("ten")) or not r.get("ncc") or r.get("ma") not in dvt_kho:
			continue
		o = _dat(r["ma"], r["ncc"], r["ten"])
		if o["ngay"]:
			continue
		o["ngay"] = str(r.get("ngay") or "")
		cf = flt(r.get("cf"))
		# Khác đơn vị kho (mã cũ tính Gram, mã chung tính ML) thì giá không so được.
		if cf <= 0 or r.get("dvt_kho") != dvt_kho[r["ma"]]:
			continue
		o["gia"] = flt(r.get("gia")) / cf
		if abs(flt((don_vi.get(r["ma"]) or {}).get(r.get("dvt"))) - cf) < 1e-6:
			o["dvt"], o["he_so"] = r["dvt"], cf
	for a in anh_xa or []:
		if not khoa(a.get("ten")) or a.get("ma") not in dvt_kho:
			continue
		for ncc in a.get("ncc") or []:
			o = _dat(a["ma"], ncc, a["ten"])
			hs = flt((don_vi.get(a["ma"]) or {}).get(a.get("dvt")))
			# Đơn vị người đã đối chiếu thắng đơn vị đọc từ hoá đơn cũ.
			if a.get("dvt") and hs > 0:
				o["dvt"], o["he_so"] = a["dvt"], hs
	return {ma: sorted(sorted(ds.values(), key=lambda x: khoa(x["ten"])), key=lambda x: x["ngay"], reverse=True)
		for ma, ds in ra.items()}


def mon_theo_chung_tu(anh_xa, hoa_don, song):
	"""Tên hàng nào là món nào: ánh xạ và hoá đơn đã ghi sổ, bên nào MỚI HƠN thì theo. THUẦN.

	Ánh xạ máy dò tự động có thể nối nhầm, và hệ thống cố ý không tự sửa ánh xạ. Thu mua sửa món trên từng
	hoá đơn mà ánh xạ vẫn sai thì tên và giá của món kia bị kéo sang món này (matcha 28/12/2026). Hoá đơn
	lập SAU lần sửa ánh xạ cuối, mang món còn dùng (`song`), là lời người vừa chốt. Hoá đơn cũ hơn, hoặc
	mang mã đã ngừng, đã gom về mã chung, thì vẫn theo ánh xạ như trước.
	anh_xa: [{mst, ten, ma, luc}]; hoa_don: [{mst, ten, ma, luc}], thứ tự nào cũng được. Thiếu `luc` thì
	coi như không biết, theo ánh xạ. Trả ({(mst, khoá tên): món}, [món của từng dòng hoá đơn])."""
	ax = {}
	for a in anh_xa or []:
		k = (a["mst"], khoa(a["ten"]))
		if k not in ax or str(a.get("luc") or "") > ax[k][0]:
			ax[k] = (str(a.get("luc") or ""), a["ma"])
	tro, cuoi, dong = {k: v[1] for k, v in ax.items()}, {}, []
	for r in hoa_don or []:
		k, luc = (r["mst"], khoa(r["ten"])), str(r.get("luc") or "")
		moi = k in ax and luc and ax[k][0] and luc > ax[k][0] and r["ma"] in song
		if moi and luc > cuoi.get(k, ("",))[0]:
			cuoi[k] = (luc, r["ma"])
		dong.append((k, r["ma"], moi))
	tro.update({k: v[1] for k, v in cuoi.items()})
	return tro, [ma if moi else tro.get(k) or ma for k, ma, moi in dong]


def gop_ma_con(anh_xa, hoa_don, con, don_vi, dvt_kho):
	"""Chép dòng của mã theo hãng sang mã chung (con: {mã theo hãng: mã chung}). THUẦN.

	Chép chứ không chuyển: đơn cũ của mã theo hãng vẫn phải tra được tên. Đơn vị của ánh xạ chỉ
	mang theo khi hai mã cùng đơn vị kho và cùng hệ số, không thì để trống (Hộp của mã này 500
	ml, của mã kia 1.000 ml)."""
	ax = list(anh_xa or [])
	for a in anh_xa or []:
		c = con.get(a.get("ma"))
		if c:
			hs = [flt((don_vi.get(m) or {}).get(a.get("dvt"))) for m in (a["ma"], c)]
			khop = dvt_kho.get(a["ma"]) == dvt_kho.get(c) and hs[0] > 0 and abs(hs[0] - hs[1]) < 1e-6
			ax.append(dict(a, ma=c, dvt=a.get("dvt") if khop else ""))
	hd = list(hoa_don or []) + [dict(r, ma=con[r["ma"]]) for r in hoa_don or [] if r.get("ma") in con]
	return ax, sorted(hd, key=lambda r: str(r.get("ngay") or ""), reverse=True)


_KHONG_PHAI_HANG = {"lon", "chai", "hop", "goi", "tui", "thung", "bao", "can", "binh", "cuon", "tam", "bo", "set", "size", "sz", "so", "no",
	"lo", "lot", "x", "t", "q", "d", "phi", "hsd", "nsx", "date", "kg", "g", "gr", "gram", "ml", "l", "cm", "mm", "pcs", "loc", "vat"}
_MA_HANG = re.compile(r"(?<![0-9A-Za-z.,/])([A-Za-z]{1,5})-?(\d{1,4})(?![0-9A-Za-z%/]|[.,]\d|\s*(?:kg|gr|gram|g|ml|lit|l|cm|mm|x|%)(?![a-z]))", re.I)
_MA_HANG_ROI = re.compile(r"(?<![0-9A-Za-z.,/])([A-Z]{1,2}) (\d{1,4})(?![0-9A-Za-z%/]|[.,]\d|\s*(?:[kK][gG]|[gG][rR]?|[mM]?[lL]|[cCmM][mM]|[xX]|%)(?![A-Za-z]))")
_SO_HANG = re.compile(r"(?<![a-z])so\s*(\d{1,3})(?![0-9a-z%/]|[.,]\d)")
_PHAN_TRAM = re.compile(r"(\d+(?:[.,]\d+)?)\s*%")
_KHUYEN_MAI = re.compile(r"(?<![a-z])(?:vat|thue|giam|ck|km|chiet khau)\s*\d+(?:[.,]\d+)?\s*%")


def dau_hang(ten):
	"""Dấu phân hạng đọc được trong một tên: ({mã hạng}, {số}, {phần trăm}). THUẦN.

	"Matcha MOK4" ra mã ("mok", 4); "Bột mì số 13" ra số 13; "Chocolate 70,5%" ra 70.5. Quy cách (1kg,
	12x1L, lon 400) và 100% không phải hạng."""
	from vagabond.duong_app import khong_dau

	chu = khong_dau(str(ten or ""))
	thuong = chu.lower()
	ma = {(a.lower(), int(b)) for m in (_MA_HANG, _MA_HANG_ROI) for a, b in m.findall(chu) if a.lower() not in _KHONG_PHAI_HANG}
	pt = {float(x.replace(",", ".")) for x in _PHAN_TRAM.findall(_KHUYEN_MAI.sub(" ", thuong))}
	return ma, {int(x) for x in _SO_HANG.findall(thuong)}, {x for x in pt if 0 < x < 100}


def khac_hang(mon, ten_hang):
	"""Tên hàng nhà cung cấp ghi một hạng KHÁC hạng của món. THUẦN.

	Thu mua báo 28/12/2026: món matcha hạng F50 bị điền tên và giá của hạng MOK4. Chỉ kết luận khi HAI
	bên cùng ghi hạng mà không khớp cái nào; một bên không ghi thì không có gì để so. Dùng để máy khỏi
	tự điền và để nhắc, không dùng để chặn."""
	(ma, so, pt), (ma2, so2, pt2) = dau_hang(mon), dau_hang(ten_hang)
	if ma and ma2:
		# Chỉ so số: nhà cung cấp ghi MOK4 cho hạng MK4, GM50 cho hạng F50.
		return not {a[1] for a in ma} & {b[1] for b in ma2}
	if so and so2 and not so & so2:
		return True
	return bool(pt and pt2 and not any(abs(a - b) <= 0.05 * max(a, b) for a in pt for b in pt2))


def mac_dinh(lua_chon, ncc):
	"""Tên điền sẵn: lần mua gần nhất của đúng nhà cung cấp. Nhóm chưa có nhà cung cấp
	thì lấy lần mua gần nhất của bất kỳ nhà nào. Tên khác hạng với món thì không tự điền,
	người mua vẫn chọn tay được. Không có thì None. THUẦN."""
	for o in lua_chon or []:
		if (not ncc or o["ncc"] == ncc) and not o.get("khac_hang"):
			return o
	return None


def gia_chung_dung(gia_chung, lua_chon):
	"""Giá mua chung của món, bỏ đi khi nó chính là giá của tên hàng khác hạng. THUẦN.

	Bảng giá nhập chạy theo hoá đơn sau cùng, nên một hoá đơn nối nhầm hạng là giá chung thành giá của
	hạng kia. Lúc đó lấy lần mua gần nhất của tên đúng hạng; không có thì 0, tức là chưa có giá."""
	gan = lambda o: abs(flt(o.get("gia")) - flt(gia_chung)) <= 0.01 * flt(gia_chung)  # noqa: E731
	co = [o for o in lua_chon or [] if flt(o.get("gia")) > 0]
	dung = [o for o in co if not o.get("khac_hang")]
	if flt(gia_chung) <= 0 or any(gan(o) for o in dung) or not any(gan(o) for o in co if o.get("khac_hang")):
		return flt(gia_chung)
	return flt(dung[0]["gia"]) if dung else 0.0


def tim(lua_chon, ten, ncc, hieu=None):
	"""Lựa chọn đúng tên và đúng nhà cung cấp, không có thì None. Một tên có nhiều nhãn hiệu thì phải đúng cả nhãn
	hiệu; không nói nhãn hiệu nào thì None, không đoán. THUẦN."""
	k = khoa(ten)
	ds = [o for o in lua_chon or [] if k and o["ncc"] == ncc and khoa(o["ten"]) == k]
	if len(ds) > 1:
		ds = [o for o in ds if hieu is not None and khoa(o.get("hieu")) == khoa(hieu)]
	return ds[0] if ds else None


def gia_mot_don_vi_kho(hang, lua_chon, gia_chung):
	"""Giá đặt cho một đơn vị kho. THUẦN.

	Món chỉ có một tên thì theo giá mua chung (gia_mua, #825: mọi màn một nguồn giá).
	Có từ hai tên thì giá chung là giá của tên mua sau cùng, đặt cho tên kia là sai,
	nên lấy giá lần mua gần nhất của chính tên đó. Mã chung mới gom chưa có giá mua (v1021)
	cũng vậy. Giá chung bị lẫn hạng khác thì xem `gia_chung_dung`."""
	gia_chung = gia_chung_dung(gia_chung, lua_chon)
	if hang and flt(hang.get("gia")) > 0 and (len(lua_chon or []) > 1 or flt(gia_chung) <= 0):
		return flt(hang["gia"])
	return flt(gia_chung)


def cat_phan(cac_dong, phan):
	"""Rải các phần (từng hãng) lên các dòng phiếu xin theo thứ tự. THUẦN.

	cac_dong: [(tên dòng, lượng)], phan: [(khoá phần, lượng)], cùng đơn vị kho và cùng
	tổng. Trả [(tên dòng, khoá phần, lượng)], bỏ lượng 0."""
	ra, con = [], [[k, flt(sl)] for k, sl in phan or [] if flt(sl) > 1e-6]
	for ten, sl in cac_dong or []:
		can = flt(sl)
		while can > 1e-6 and con:
			lay = min(can, con[0][1])
			ra.append((ten, con[0][0], round(lay, 6)))
			can = round(can - lay, 6)
			con[0][1] = round(con[0][1] - lay, 6)
			if con[0][1] <= 1e-6:
				con.pop(0)
	return ra


def dung_quy_cach(hang, dvt, cf, dvt_kho):
	"""Dòng ghi đơn vị `dvt` (1 = `cf` đơn vị kho) có mang tên hàng này được không. THUẦN.

	Ghi "0,75 Hộp" cạnh tên hàng hộp 500 ml trong khi hệ số là 1.000 thì nhà cung cấp giao
	một đằng, kho nhập một nẻo. Đơn vị kho và đơn vị cân đong thì hãng nào cũng đúng; đơn
	vị đóng gói phải đúng quy cách của tên hàng, hoặc đúng một cỡ ghi trong tên."""
	cf = flt(cf) or 1.0
	if not hang or cf == 1 or khoa(dvt) == khoa(dvt_kho) or khoa(dvt) in _DON_VI_DO:
		return True
	hs = flt(hang.get("he_so"))
	if hs > 0 and abs(cf - hs) < 1e-6:
		return True
	co = quy_cach_trong_ten(hang.get("ten")) if khoa(dvt_kho) in ("gram", "g", "ml") else set()
	if co:
		return any(abs(c - cf) <= 0.05 * cf for c in co)
	return hs <= 0


def don_vi_dat(sl_kho, hang, dvt, cf, dvt_kho):
	"""Đơn vị ghi trên đơn mua: quy cách của tên hàng nếu ra số chẵn; không thì đơn vị của
	phiếu xin nếu đúng cỡ của tên hàng; không nữa thì đơn vị kho. Trả (số, đơn vị, hệ số). THUẦN."""
	hs = flt((hang or {}).get("he_so"))
	if hs > 0 and hang.get("dvt"):
		sl = flt(sl_kho) / hs
		if sl > 0 and abs(sl - round(sl)) < 1e-6:
			return float(round(sl)), hang["dvt"], hs
	if not dung_quy_cach(hang, dvt, cf, dvt_kho):
		return round(flt(sl_kho), 6), dvt_kho, 1.0
	cf = flt(cf) or 1.0
	return round(flt(sl_kho) / cf, 6), dvt, cf


def xep_dong_nhap(dong_nhap, ten, gia_kho, ten_dong_khac=()):
	"""Thứ tự thử nối một dòng hoá đơn vào các dòng phiếu nhập cùng món. THUẦN.

	Phiếu chỉ có một tên hàng (hay chưa ghi tên) thì giữ nguyên thứ tự cũ. Có từ hai tên:
	đúng tên trước, rồi dòng chưa ghi tên, rồi dòng tên khác, sau cùng là dòng mà một dòng
	hoá đơn khác gọi đúng tên. Cùng tên (hay cùng chưa có tên) mà hai nhãn hiệu thì xét theo giá. Cùng hạng thì dòng có giá gần giá hoá đơn hơn đứng trước."""
	ds = list(dong_nhap or [])
	from vagabond.dac_diem_hang import HIEU, O, doc

	hieu = {khoa(dict(doc(r.get(O))).get(HIEU)) for r in ds} - {""}
	if len({khoa(r.get(O_HANG)) for r in ds if khoa(r.get(O_HANG))}) < 2 and len(hieu) < 2:
		return ds
	k, khac = khoa(ten), {khoa(x) for x in ten_dong_khac or () if khoa(x)} - {khoa(ten)}

	def _hang(r):
		t = khoa(r.get(O_HANG))
		if k and t == k:
			return 0
		if not t:
			return 1
		return 3 if t in khac else 2

	def _lech(r):
		return abs(flt(r.get("rate")) / (flt(r.get("hs")) or flt(r.get("conversion_factor")) or 1.0) - flt(gia_kho))

	return sorted(ds, key=lambda r: (_hang(r), round(_lech(r), 6)))


def khoa_gop_hang(ten, ten_cung_nhom, dong_nhap):
	"""Phần khoá theo hãng khi gộp dòng hoá đơn trước lúc nối. THUẦN.

	Hoá đơn và phiếu nhập CÙNG tách từ hai tên trở lên thì chỉ gộp các dòng cùng tên (hai
	dòng hãng X gộp với nhau, hãng Y để riêng). Còn lại trả rỗng: gộp như trước v991."""
	if (len({khoa(t) for t in ten_cung_nhom or () if khoa(t)}) < 2
		or len({khoa(r.get(O_HANG)) for r in dong_nhap or () if khoa(r.get(O_HANG))}) < 2):
		return ""
	return khoa(ten)


_CO = re.compile(r"(\d+(?:[.,]\d+)?)\s*(kg|kilogram|gram|gr|g|ml|lít|lit|l)(?![a-zà-ỹ])", re.I)
_SO = re.compile(r"(?<![\d.,])(\d{1,3})(?![\d.,%]|\s*%)")
_DON_VI_DO = {"gram", "g", "gr", "kg", "kilogram", "ml", "lít", "lit", "l", "litre", "liter"}


def quy_cach_trong_ten(ten):
	"""Các lượng (gam hoặc ml) đọc được trong tên hàng. "Kem 12x1L" ra {1000, 12000}. THUẦN."""
	chu, co = str(ten or ""), []
	for m in _CO.finditer(chu):
		so = float(m.group(1).replace(",", "."))
		co.append(so * (1000 if m.group(2).lower() in ("kg", "kilogram", "lít", "lit", "l") else 1))
	con = _CO.sub(" ", chu)
	ra = {c for c in co if c > 0}
	for m in _SO.finditer(con.replace("x", " ").replace("X", " ").replace("*", " ")):
		if int(m.group(1)) > 1:
			ra |= {c * int(m.group(1)) for c in co if c > 0}
	return ra


def lech_quy_cach(ten, dvt, he_so, dvt_kho):
	"""Tên hàng ghi một cỡ, mà đơn vị đang khai trên Món ra cỡ khác. THUẦN.

	Ca cần chặn: Món đã khai "Hộp" 1.000 ml, nhà cung cấp mới cũng ghi "Hộp" nhưng hộp
	500 ml. Lấy hệ số cũ là nhập kho gấp đôi. Chỉ xét đơn vị đóng gói của món kho tính
	theo gam hay ml, và chỉ khi tên CÓ ghi cỡ; sai số 5% (1 lít kem khoảng 1.000 gam)."""
	if khoa(dvt_kho) not in ("gram", "g", "ml") or khoa(dvt) in _DON_VI_DO or flt(he_so) <= 0:
		return False
	co = quy_cach_trong_ten(ten)
	return bool(co) and all(abs(c - flt(he_so)) > 0.05 * flt(he_so) for c in co)


def mo_ta_moi(mo_ta, ten):
	"""Mô tả dòng đơn mua có câu "Hàng đặt: ..." ở đầu, đổi tên thì thay câu cũ. THUẦN."""
	cu = str(mo_ta or "")
	cu = re.sub(r"^(<div>)?%s.*?(</div>|<br>|$)" % re.escape(NHAN), "", cu, count=1, flags=re.S)
	if not khoa(ten):
		return cu
	dau = NHAN + frappe.utils.escape_html(str(ten).strip())
	return "<div>%s</div>%s" % (dau, cu)


O_TEN_MON = "{{ row.item_name }}"
O_IN = O_TEN_MON + "</td>"
IN_CU = "{%% if row.%s %%}<br><b>{{ row.%s | e }}</b>{%% endif %%}" % (O_HANG, O_HANG)
DAU_MOI = "vgb_dac_diem_in(row)"
# Mỗi dòng "Nhãn: giá trị" dưới tên món (dac_diem_hang.py); đơn cũ chưa có thì hàm trả tên hàng, không nhãn.
IN_MOI = ("{% for nhan, gt in " + DAU_MOI + " %}<br>{% if nhan %}<span style=\"color:#6b6257;\">{{ nhan }}:</span> {{ gt | e }}"
	"{% else %}{{ gt | e }}{% endif %}{% endfor %}")
DUOI_MOI = IN_MOI + "</td>"


def chen_vao_mau_in(html):
	"""Mẫu in đơn mua: tên món in đậm, bên dưới là Nhãn hiệu, Xuất xứ, Quy cách. THUẦN.

	Đã có thì giữ nguyên. Mẫu đã chèn tên hàng kiểu cũ (v991) thì thay đúng chỗ đó, giữ lời dặn, kho giao
	đang có quanh nó. Không thấy đúng một chỗ thì trả None, không đoán."""
	html = str(html or "")
	if DAU_MOI in html:
		return html
	if html.count(O_TEN_MON) != 1:
		return None
	if html.count(IN_CU) == 1:
		html = html.replace(IN_CU, IN_MOI)
	elif O_HANG not in html and html.count(O_IN) == 1:
		html = html.replace(O_IN, O_TEN_MON + DUOI_MOI)
	else:
		return None
	return html if "<b>" + O_TEN_MON in html else html.replace(O_TEN_MON, "<b>" + O_TEN_MON + "</b>")


# ============================================================ PHẦN CHẠM HỆ


def ten_de_so(cac_ma):
	"""{mã món: tên món kèm quy cách} để so hạng với tên hàng nhà cung cấp (xem `khac_hang`)."""
	cac_ma = sorted({m for m in cac_ma or [] if m})
	if not cac_ma:
		return {}
	cot = ["name", "item_name"] + (["custom_quy_cach"] if frappe.db.has_column("Item", "custom_quy_cach") else [])
	return {i.name: "%s, %s" % (i.item_name or "", i.get("custom_quy_cach") or "") for i in frappe.get_all("Item",
		filters={"name": ["in", cac_ma]}, fields=cot, limit_page_length=0)}


def _mon_song(cac_ma):
	"""Các mã còn dùng và chưa gom về mã chung."""
	from vagabond.hang_duoc_mua import O_CHUNG

	cac_ma = {m for m in cac_ma or [] if m}  # dòng hoá đơn không có mã món (chi phí, dịch vụ) thì mã là None
	if not cac_ma:
		return set()
	co_chung = frappe.db.has_column("Item", O_CHUNG)
	return {i.name for i in frappe.get_all("Item", filters={"name": ["in", sorted(cac_ma)], "disabled": 0},
		fields=["name"] + ([O_CHUNG] if co_chung else []), limit_page_length=0) if not i.get(O_CHUNG)}


# Giá của mọi tên hàng là giá TRƯỚC thuế. Hoá đơn ghi giá đã gồm VAT thì base_rate còn lẫn thuế.
GIA_TRUOC_THUE = """if(exists(select 1 from `tabPurchase Taxes and Charges` tx where tx.parent = pi.name
	and tx.parenttype = 'Purchase Invoice' and tx.included_in_print_rate = 1), pii.base_net_rate, pii.base_rate)"""


def lua_chon(cac_ma):
	"""{mã món: [lựa chọn]} cho mọi nhà cung cấp đang dùng. Xem gom_lua_chon. `khac_hang` là 1
	khi tên hàng ghi một hạng khác hạng của món.

	v1021: mã chung có thêm tên hàng của các mã theo hãng đã gom vào nó."""
	hoi = {m for m in cac_ma or [] if m}
	if not hoi:
		return {}
	from vagabond.hang_duoc_mua import ma_con_cua
	from vagabond.hd_dieu_chinh import sql_bo_to_chenh

	con = ma_con_cua(hoi)
	cac_ma = sorted(hoi | set(con))

	dvt_kho = {i.name: i.stock_uom for i in frappe.get_all("Item", filters={"name": ["in", cac_ma]},
		fields=["name", "stock_uom"], limit_page_length=0)}
	don_vi = {m: {u: 1.0} for m, u in dvt_kho.items()}
	for r in frappe.get_all("UOM Conversion Detail", filters={"parent": ["in", cac_ma], "parenttype": "Item"},
			fields=["parent", "uom", "conversion_factor"], limit_page_length=0):
		don_vi.setdefault(r.parent, {}).setdefault(r.uom, flt(r.conversion_factor))

	ncc_theo_mst, mst_cua = {}, {}
	for s in frappe.get_all("Supplier", filters={"disabled": 0}, fields=["name", "tax_id"],
			order_by="name asc", limit_page_length=0):
		mst = str(s.tax_id or "").strip().split("-")[0]
		mst_cua[s.name] = mst
		if mst:
			ncc_theo_mst.setdefault(mst, []).append(s.name)

	anh_xa = []
	if frappe.db.exists("DocType", "MInvoice NCC Map"):
		cot = ["supplier_mst", "ten_ncc", "item_code", "modified"]
		if frappe.get_meta("MInvoice NCC Map").has_field("vgb_uom"):
			cot.append("vgb_uom")
		for a in frappe.get_all("MInvoice NCC Map", filters={"item_code": ["in", cac_ma], "ten_ncc": ["!=", ""]},
				fields=cot, limit_page_length=0):
			anh_xa.append({"ma": a.item_code, "ten": a.ten_ncc, "dvt": a.get("vgb_uom") or "",
				"mst": str(a.supplier_mst or "").strip().split("-")[0], "luc": a.get("modified")})

	cot_huy = " and ifnull(pi.vgb_huy, 0) = 0" if frappe.db.has_column("Purchase Invoice", "vgb_huy") else ""
	ten_ax = sorted({a["ten"] for a in anh_xa}) or [""]
	hd = frappe.db.sql("""select pii.item_code as ma, pii.ten_hang_ncc as ten, pi.supplier as ncc, pii.uom as dvt,
			pii.conversion_factor as cf, """ + GIA_TRUOC_THUE + """ as gia, pi.posting_date as ngay, pii.stock_uom as dvt_kho, pi.creation as luc
		from `tabPurchase Invoice Item` pii join `tabPurchase Invoice` pi on pi.name = pii.parent
		where pi.docstatus = 1 and ifnull(pii.ten_hang_ncc, '') != '' and pi.posting_date >= %(tu)s
			and (pii.item_code in %(ma)s or pii.ten_hang_ncc in %(ten)s)""" + cot_huy + sql_bo_to_chenh("pi") + """
		order by pi.posting_date desc, pi.creation desc, pii.idx asc""",
		{"tu": add_days(nowdate(), -SO_NGAY_GIA), "ma": tuple(cac_ma), "ten": tuple(ten_ax)}, as_dict=True)

	# Món hiện hành của (MST, tên), kể cả tên đã chuyển sang món ngoài danh sách hỏi.
	hd = [r for r in hd if r.ncc in mst_cua]
	for r in hd:
		r["mst"] = mst_cua[r.ncc]
	ax_tro, ten_hd = list(anh_xa), sorted({r.ten for r in hd})
	if ten_hd and frappe.db.exists("DocType", "MInvoice NCC Map"):
		for a in frappe.get_all("MInvoice NCC Map", filters={"ten_ncc": ["in", ten_hd], "item_code": ["!=", ""]},
				fields=["supplier_mst", "ten_ncc", "item_code", "modified"], limit_page_length=0):
			ax_tro.append({"mst": str(a.supplier_mst or "").strip().split("-")[0], "ten": a.ten_ncc,
				"ma": a.item_code, "luc": a.get("modified")})
	tro, mon_dong = mon_theo_chung_tu(ax_tro, hd, _mon_song({r.ma for r in hd}))
	dong, da_ban = [], {}
	for r, ma in zip(hd, mon_dong):
		r["ma"] = ma
		if ma not in dvt_kho:
			continue
		dong.append(r)
		if r.mst:
			da_ban.setdefault((r.mst, khoa(r.ten)), set()).add(r.ncc)
	co_dong = {(r.mst, khoa(r.ten), r.ma) for r in dong}
	# Ánh xạ mà hoá đơn mới hơn đã chuyển sang món khác thì không còn là lựa chọn của món cũ.
	anh_xa = [a for a in anh_xa if tro.get((a["mst"], khoa(a["ten"]))) == a["ma"] or (a["mst"], khoa(a["ten"]), a["ma"]) in co_dong]
	for a in anh_xa:
		# Một MST có nhiều hồ sơ nhà cung cấp (chi nhánh): lấy đúng hồ sơ đã từng bán tên này.
		a["ncc"] = sorted(da_ban.get((a["mst"], khoa(a["ten"])), ())) or ncc_theo_mst.get(a["mst"], [])
	anh_xa, dong = gop_ma_con(anh_xa, dong, con, don_vi, dvt_kho)
	ra = {m: ds for m, ds in gom_lua_chon(anh_xa, dong, don_vi, dvt_kho).items() if m in hoi}
	from vagabond import dac_diem_hang

	ra = dac_diem_hang.them_lua_chon(ra, hoi, con, don_vi, dvt_kho)
	mon = ten_de_so(ra)
	for m, ds in ra.items():
		for o in ds:
			o["khac_hang"] = 1 if khac_hang(mon.get(m), o["ten"] or o.get("dd")) else 0
	return ra


def dien_don_mua(doc, method=None):
	"""Đơn mua MỚI, mọi đường lập (app, Desk): dòng chưa ghi tên hàng thì điền tên của lần
	mua gần nhất từ đúng nhà cung cấp, chỉ khi đơn vị của dòng đúng cỡ của tên đó (khác cỡ
	thì để trống, không đoán hãng khác). Tên khác hạng với món thì không điền. Món Thu mua đã
	bấm Không ghi tên hàng nằm ở flags.vgb_khong_ten. Dòng đã ghi Nhãn hiệu mà chưa có tên là hàng mới
	chưa có hoá đơn: điền tên của hãng cũ vào là đặt nhầm. Hỏng thì bỏ qua, không chặn việc mua hàng."""
	if cint(doc.get("docstatus")) != 0 or not doc.get("supplier"):
		return
	from vagabond import dac_diem_hang as dd

	trong = [r for r in doc.get("items") or [] if r.get("item_code") and not khoa(r.get(O_HANG)) and not dd.bo_hang_moi(r.get(dd.O), "")
		and r.item_code not in ((getattr(doc, "flags", None) or {}).get("vgb_khong_ten") or ())]
	if not trong or not doc.is_new():
		return
	try:
		lc = lua_chon([r.item_code for r in trong])
	except Exception:
		frappe.log_error(frappe.get_traceback(), "ten_hang_ncc: điền đơn mua")
		return
	for r in trong:
		o = mac_dinh(lc.get(r.item_code), doc.supplier)
		if o and dung_quy_cach(o, r.get("uom"), r.get("conversion_factor"), r.get("stock_uom")):
			if o.get("moi"):
				r.set(dd.O, o["dd"])
				continue
			r.set(O_HANG, o["ten"])


def ghi_mo_ta(doc, method=None):
	"""Đưa tên hàng vào mô tả dòng để bản đơn mua gửi nhà cung cấp ghi rõ hãng."""
	for r in doc.get("items") or []:
		if khoa(r.get(O_HANG)) or NHAN in str(r.get("description") or ""):
			r.description = mo_ta_moi(r.get("description"), r.get(O_HANG))


MAU_IN_DON_MUA = "Vagabond - Đơn đặt hàng"


def them_vao_mau_in(ten=MAU_IN_DON_MUA):
	"""after_migrate: bản in đơn mua gửi nhà cung cấp phải ghi hãng đang đặt.

	Mẫu này lập tay trên Desk, chỉ in mã và tên món, không in mô tả. Chỉ chèn đúng một
	chỗ, chạy lại không đổi gì; mẫu đã bị sửa khác đi thì ghi nhật ký chứ không làm ngã
	lượt cập nhật site."""
	try:
		cu = frappe.db.get_value("Print Format", ten, "html")
		if not cu or "vgb_giay_don_mua" in cu:
			return 0  # v1315: thân mẫu nằm trong mã nguồn (don_dat_hang.py)
		moi = chen_vao_mau_in(cu)
		if moi is None:
			frappe.log_error("Mẫu in %s không còn đúng một ô tên món, chưa chèn được tên hàng." % ten, "ten_hang_ncc: mẫu in đơn mua")
			return 0
		if moi == cu:
			return 0
		frappe.db.set_value("Print Format", ten, "html", moi)
		frappe.clear_cache(doctype="Print Format")
		return 1
	except Exception:
		frappe.log_error(frappe.get_traceback(), "ten_hang_ncc: mẫu in đơn mua")
		return 0
