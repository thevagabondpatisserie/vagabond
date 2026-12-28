# -*- coding: utf-8 -*-
"""v859 Kế hoạch mua hàng cho bánh theo mùa (Thu mua đề xuất 16/12/2026).

Thu mua đang tự tính trên bảng tính: số dự bán của Sales nhân công thức của bếp
ra bán thành phẩm phải làm thêm và nguyên liệu phải mua. Mô đun này làm đúng
phép đó trên số của hệ thống:

  dự bán từng bánh (ô mới trên dòng sản phẩm của mùa vụ)
    trừ số bếp đã làm, cộng bánh nằm trong hộp (định mức hộp của mùa)
    -> nhân công thức (bản đang dùng; chưa có thì lấy bản nháp, có gắn cờ)
    -> bán thành phẩm: trừ tồn mọi kho rồi mới tính tiếp xuống dưới
    -> nguyên liệu: cộng phần hao sơ chế, trừ tồn Kho tổng, trừ hàng đang chờ về,
       trừ yêu cầu mua đang chờ
    -> số mua theo đơn vị mua, làm tròn lên.

v881 (giám đốc chốt 16/12/2026):
  - Nguyên liệu chỉ trừ tồn của Kho tổng (kho_san_xuat.KHO_GOC). Hàng đã nằm ở
    bếp không kéo ngược về kho tổng được, và đó cũng là con số thu mua đang xem
    ở Gom yêu cầu mua. Bán thành phẩm nằm ở bếp nên vẫn trừ tồn mọi kho.
  - Mỗi nguyên liệu có ô "Hao sơ chế (%)" trên mã hàng (O_HAO). Cần gồm hao =
    cần theo công thức x (1 + hao / 100). Để trống hoặc 0 là không cộng.

Không doctype mới. Nút Tạo yêu cầu mua lập MỘT phiếu yêu cầu mua đã gửi, đi tiếp
qua màn Gom yêu cầu mua như mọi phiếu khác (thu mua vẫn là
người chốt đơn; mô đun này không lập đơn mua, không ghi sổ kho hay tiền).

Phần THUẦN (không chạm Frappe) nằm trên, ca kiểm ở
khung/kiem_thu/thu_ke_hoach_mua_859.py.
"""

import math

import frappe

EPS = 0.000001
SO_TOI_DA = 1000000
TEN_SHEET_NVL = "Nguyên liệu"
TEN_SHEET_BTP = "Bán thành phẩm"
TEN_SHEET_DU_BAN = "Dự bán"
O_HAO = "custom_hao_so_che"
HAO_TOI_DA = 100.0

TRUONG_MOI = {
	"Item": [
		{"fieldname": O_HAO, "label": "Hao sơ chế (%)", "fieldtype": "Percent", "insert_after": "stock_uom",
			"description": "Phần nguyên liệu mất khi sơ chế (gọt vỏ, bỏ hạt, lọc). Kế hoạch mua hàng cộng thêm phần này vào số cần mua. "
				"Để trống là không cộng."},
	],
}
KIEU_XLSX = "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"


# ------------------------------------------------------------------ THUẦN

def _so(v):
	try:
		return float(v or 0)
	except (TypeError, ValueError):
		return 0.0


def da_co_du_ban(dong):
	"""Dòng này Sales đã nhập dự bán chưa. Số 0 là số đã nhập (bánh không bán
	mùa này), nên dựa vào mốc giờ nhập chứ không dựa vào số khác 0."""
	return bool((dong or {}).get("du_ban_luc"))


def ap_du_ban(dong, doi):
	"""Các dòng mùa vụ sau khi áp dự bán MỚI (chưa ghi). THUẦN.

	doi: [{ma, du_ban}] (du_ban None là xoá số đã nhập). Dùng để tính kế hoạch
	"sẽ có" khi một tệp Excel đổi cả Dự bán lẫn Số mua: Số mua trong tệp phải
	được soát với kế hoạch theo dự bán của chính tệp đó, không phải kế hoạch cũ.
	Không sửa danh sách gốc."""
	moi = {str((x or {}).get("ma") or "").strip(): (x or {}).get("du_ban") for x in doi or []}
	ra = []
	for d in dong or []:
		d = dict(d)
		ma = str(d.get("ma_hang") or "").strip()
		if ma in moi:
			if moi[ma] is None:
				d["du_ban"], d["du_ban_luc"] = 0, None
			else:
				d["du_ban"] = int(moi[ma])
				d["du_ban_luc"] = d.get("du_ban_luc") or "sắp ghi"
		ra.append(d)
	return ra


def nhu_cau_banh(dong, dinh_muc):
	"""Mỗi bánh của mùa còn phải làm bao nhiêu.

	Hộp: cần đúng số dự bán (vỏ và phụ kiện theo công thức của hộp), bánh trong
	hộp cộng vào dòng bánh lẻ theo định mức. Bánh lẻ: dự bán của chính nó cộng
	phần nằm trong hộp, trừ số bếp đã làm.
	"""
	hop = set()
	for m in dinh_muc or []:
		h = str((m or {}).get("ma_hop") or "").strip()
		if h:
			hop.add(h)
	theo_ma = {}
	for d in dong or []:
		ma = str((d or {}).get("ma_hang") or "").strip()
		if ma and ma not in theo_ma:
			theo_ma[ma] = d
	tu_hop = {}
	for m in dinh_muc or []:
		h = str((m or {}).get("ma_hop") or "").strip()
		b = str((m or {}).get("ma_banh") or "").strip()
		d = theo_ma.get(h)
		if not h or not b or not d or not da_co_du_ban(d):
			continue
		tu_hop[b] = tu_hop.get(b, 0) + max(0, int(_so(d.get("du_ban")))) * max(0.0, _so(m.get("so_luong")))
	ra = []
	for ma, d in theo_ma.items():
		co = da_co_du_ban(d)
		du_ban = max(0, int(_so(d.get("du_ban")))) if co else 0
		da_lam = max(0, int(_so(d.get("san_xuat"))))
		la_hop = ma in hop
		th = 0 if la_hop else tu_hop.get(ma, 0)
		can = du_ban if la_hop else max(0, du_ban + th - da_lam)
		ra.append({
			"ma": ma, "ten": d.get("ten_banh") or ma, "anh": d.get("hinh") or "", "la_hop": 1 if la_hop else 0,
			"co_du_ban": 1 if co else 0, "du_ban": du_ban if co else None,
			"du_ban_luc": str(d.get("du_ban_luc") or ""), "du_ban_boi": d.get("du_ban_boi") or "",
			"da_lam": da_lam, "tu_hop": th, "can_lam": can,
		})
	return ra


def chon_cong_thuc(ds_bom):
	"""Mỗi mã một công thức: bản đang dùng (đã ghi sổ, mặc định) trước, rồi bản
	đã ghi sổ mới nhất, cuối cùng mới tới bản nháp mới nhất (gắn cờ nhap).

	Dòng bán thành phẩm quản tồn trong công thức cha không giữ số công thức con,
	nên phải tìm công thức theo MÃ chứ không theo dòng.
	"""
	ra = {}

	def hang(b):
		ds = int(_so(b.get("docstatus")))
		if ds == 1 and int(_so(b.get("is_active"))) and int(_so(b.get("is_default"))):
			return 3
		if ds == 1 and int(_so(b.get("is_active"))):
			return 2
		if ds == 0:
			return 1
		return 0

	for b in ds_bom or []:
		ma = str(b.get("item") or "").strip()
		h = hang(b)
		if not ma or not h or _so(b.get("quantity")) <= 0:
			continue
		khoa = (h, str(b.get("modified") or ""), str(b.get("name") or ""))
		if ma not in ra or khoa > ra[ma]["_khoa"]:
			ra[ma] = {"bom": b.get("name"), "me": _so(b.get("quantity")), "nhap": 1 if h == 1 else 0, "_khoa": khoa}
	for v in ra.values():
		v.pop("_khoa", None)
	return ra


def no_cong_thuc(can, cong_thuc, dong_bom, ton=None, ma_mua=None):
	"""Nhân công thức nhiều tầng. THUẦN.

	can:        {mã bánh: số phải làm} (tầng trên cùng, không trừ tồn nữa).
	cong_thuc:  {mã: {bom, me, nhap}} từ chon_cong_thuc.
	dong_bom:   {bom: [{ma, sl}]} số lượng theo đơn vị kho cho MỘT mẻ (me).
	ton:        {mã: tồn mọi kho} để trừ ở tầng bán thành phẩm.
	ma_mua:     các mã sản phẩm của mùa; gặp trong công thức thì bỏ qua (bánh
	            trong hộp đã tính qua định mức, không nhân hai lần).

	Trả {"btp": {mã: {...}}, "nvl": {mã: {can, dung_cho}}, "thieu": [mã bánh chưa
	có công thức], "nhap": [mã bánh công thức còn nháp], "vong": [mã bị vòng]}.
	"""
	ton = ton or {}
	ma_mua = set(ma_mua or [])
	goc = [m for m in sorted(can or {}) if _so(can[m]) > EPS]
	thieu = [m for m in goc if m not in cong_thuc]
	con = {}

	def cac_con(ma):
		if ma not in con:
			ct = cong_thuc.get(ma)
			ds = []
			for r in (dong_bom.get(ct["bom"]) or []) if ct else []:
				c = str(r.get("ma") or "").strip()
				if c and c != ma and c not in ma_mua and _so(r.get("sl")) > EPS:
					ds.append((c, _so(r.get("sl"))))
			con[ma] = ds
		return con[ma]

	# Xếp thứ tự cha trước con (để cộng đủ nhu cầu của một bán thành phẩm dùng ở
	# nhiều bánh rồi mới trừ tồn một lần). Cạnh quay ngược lên là vòng: bỏ cạnh đó.
	thu_tu, mau, vong, bo_canh = [], {}, set(), set()
	for g in goc:
		if mau.get(g):
			continue
		ngan = [(g, iter(cac_con(g)))]
		mau[g] = 1
		while ngan:
			ma, it = ngan[-1]
			tiep = None
			for c, _sl in it:
				if mau.get(c) == 1:
					vong.add(c)
					bo_canh.add((ma, c))
					continue
				if not mau.get(c):
					tiep = c
					break
			if tiep is None:
				mau[ma] = 2
				thu_tu.append(ma)
				ngan.pop()
			else:
				mau[tiep] = 1
				ngan.append((tiep, iter(cac_con(tiep))))
	thu_tu.reverse()

	tong = {m: _so(can[m]) for m in goc}
	dung_cho = {m: {m} for m in goc}
	btp, nvl = {}, {}
	la_goc = set(goc)
	for ma in thu_tu:
		g = tong.get(ma, 0.0)
		ct = cong_thuc.get(ma)
		if g <= EPS and ma not in la_goc:
			continue  # bán thành phẩm phía trên đủ tồn nên nhánh này không cần gì
		if ma in la_goc:
			lam = g
		elif ct:
			co = max(0.0, _so(ton.get(ma)))
			lam = max(0.0, g - co)
			btp[ma] = {"can": g, "ton": co, "lam": lam, "bom": ct["bom"], "me": ct["me"], "nhap": ct.get("nhap", 0),
				"dung_cho": sorted(dung_cho.get(ma) or [])}
		else:
			nvl[ma] = {"can": g, "dung_cho": sorted(dung_cho.get(ma) or [])}
			continue
		if not ct or lam <= EPS:
			continue
		for c, sl in cac_con(ma):
			if (ma, c) in bo_canh:
				continue
			tong[c] = tong.get(c, 0.0) + lam * sl / ct["me"]
			dung_cho.setdefault(c, set()).update(dung_cho.get(ma) or [])
	return {"btp": btp, "nvl": nvl, "thieu": thieu, "nhap": [m for m in goc if (cong_thuc.get(m) or {}).get("nhap")],
		"vong": sorted(vong)}


def lam_tron_len(so, buoc=1.0):
	"""Số nhỏ nhất chia hết cho buoc mà không nhỏ hơn so (sai số máy không đẩy
	12,0000001 lên 13)."""
	if so <= EPS:
		return 0.0
	return math.ceil(so / buoc - 0.0001) * buoc


def doc_hao(v):
	"""Phần trăm hao sơ chế hợp lệ: số từ 0 tới HAO_TOI_DA. THUẦN.

	Trả (số, None) hoặc (None, câu lỗi). Rỗng là 0 (không cộng hao)."""
	if v is None or str(v).strip() == "":
		return 0.0, None
	try:
		so = float(str(v).strip().replace("%", "").replace(",", "."))
	except (TypeError, ValueError):
		return None, "phải là số"
	if so != so or so < 0 or so > HAO_TOI_DA:
		return None, "phải từ 0 tới %d" % HAO_TOI_DA
	return round(so, 2), None


def can_gom_hao(can, hao):
	"""Cần theo công thức cộng phần hao sơ chế. THUẦN. MỘT chỗ duy nhất tính.

	Số hao đọc từ ô trên mã hàng có thể bị nhập sai trên Desk (âm, quá trần):
	ngoài khoảng thì coi như không hao, không làm số mua phồng hay âm."""
	h = _so(hao)
	if h <= 0 or h > HAO_TOI_DA:
		h = 0.0
	return _so(can) * (1.0 + h / 100.0), h


def dong_mua(ma, can, boi_canh=None, dv=None):
	"""Một dòng nguyên liệu: cần, đã có, còn thiếu, số mua theo đơn vị mua. THUẦN.

	boi_canh: {ton, cho_ve, cho_duyet} theo đơn vị kho; ton là tồn Kho tổng.
	dv:       {dvt, dvt_mua, he_so, gia_mua, hao} (1 đơn vị mua = he_so đơn vị kho,
	          gia_mua là giá một đơn vị mua, None khi chưa có giá, hao là phần
	          trăm hao sơ chế).
	"""
	bc = boi_canh or {}
	dv = dv or {}
	ton = max(0.0, _so(bc.get("ton")))
	cho_ve = max(0.0, _so(bc.get("cho_ve")))
	cho_duyet = max(0.0, _so(bc.get("cho_duyet")))
	can_hao, hao = can_gom_hao(can, dv.get("hao"))
	thieu = max(0.0, can_hao - ton - cho_ve - cho_duyet)
	if thieu <= EPS:
		thieu = 0.0
	he_so = _so(dv.get("he_so"))
	dvt = dv.get("dvt") or ""
	if he_so <= EPS or not dv.get("dvt_mua"):
		he_so, dvt_mua = 1.0, dvt
	else:
		dvt_mua = dv.get("dvt_mua")
	so_mua = lam_tron_len(thieu / he_so) if thieu else 0.0
	gia = dv.get("gia_mua")
	if thieu:
		tt = "thieu"
	elif can_hao - ton > EPS:
		tt = "cho"  # đủ nhờ hàng đang chờ về hoặc yêu cầu mua đang chờ
	else:
		tt = "du"
	return {
		"ma": ma, "can": _so(can), "hao": hao, "can_hao": can_hao, "ton": ton, "cho_ve": cho_ve, "cho_duyet": cho_duyet, "thieu": thieu,
		"dvt": dvt, "dvt_mua": dvt_mua, "he_so": he_so, "so_mua": so_mua,
		"gia_mua": None if gia is None else _so(gia),
		"tien": None if gia is None else round(so_mua * _so(gia)),
		"trang_thai": tt,
	}


def _chu(v):
	return " ".join(str(v if v is not None else "").split())


def _khong_dau(s):
	import unicodedata

	s = unicodedata.normalize("NFD", _chu(s).lower().replace("đ", "d"))
	return "".join(c for c in s if unicodedata.category(c) != "Mn")


def tim_cot(dau, *ten):
	"""Vị trí cột theo chữ đầu cột (bỏ dấu, không kể hoa thường). Không có: None."""
	can = [_khong_dau(t) for t in ten]
	for i, o in enumerate(dau or []):
		if _khong_dau(o) in can:
			return i
	return None


def doc_so(v, nguyen=False):
	"""Đọc một ô số người gõ. Trả (số, lỗi). Ô trống trả (None, None).

	Nhận 1.300 và 1,300 kiểu Việt cho số nguyên; số lẻ dùng dấu phẩy hoặc chấm.
	"""
	if v is None or _chu(v) == "":
		return None, None
	if isinstance(v, bool):
		return None, "không phải số"
	if isinstance(v, (int, float)):
		so = float(v)
	else:
		s = _chu(v).replace(" ", "")
		if nguyen:
			s = s.replace(".", "").replace(",", "")
		else:
			s = s.replace(",", ".")
		try:
			so = float(s)
		except ValueError:
			return None, "không phải số"
	if so != so or so in (float("inf"), float("-inf")):
		return None, "không phải số"
	if so < 0:
		return None, "số âm"
	if so > SO_TOI_DA:
		return None, "số quá lớn"
	if nguyen and abs(so - round(so)) > EPS:
		return None, "phải là số nguyên"
	return (int(round(so)) if nguyen else so), None


def doc_bang_du_ban(hang, ma_trong_mua):
	"""Đọc sheet Dự bán. hang: list các dòng (list ô), dòng đầu là tên cột.

	Trả {"doi": [{ma, du_ban}], "loi": [chuỗi], "trong": số dòng để trống}.
	Ô trống là không đổi. Mã lặp lại hai dòng là lỗi (không đoán dòng nào đúng).
	"""
	ra = {"doi": [], "loi": [], "trong": 0}
	if not hang:
		ra["loi"].append("Sheet %s không có dòng nào." % TEN_SHEET_DU_BAN)
		return ra
	c_ma, c_so = tim_cot(hang[0], "Mã hàng", "Mã"), tim_cot(hang[0], "Dự bán", "Dự bán cả mùa")
	if c_ma is None or c_so is None:
		ra["loi"].append("Sheet %s phải có cột Mã hàng và cột Dự bán. Bấm Xuất Excel để lấy đúng mẫu." % TEN_SHEET_DU_BAN)
		return ra
	co = {str(m).strip().upper(): m for m in ma_trong_mua or []}
	da = set()
	for i, r in enumerate(hang[1:], start=2):
		r = list(r or [])
		ma = _chu(r[c_ma] if c_ma < len(r) else "").upper()
		if not ma:
			continue
		so, loi = doc_so(r[c_so] if c_so < len(r) else None, nguyen=True)
		if loi:
			ra["loi"].append("Dòng %d (%s): Dự bán %s." % (i, ma, loi))
			continue
		if ma not in co:
			ra["loi"].append("Dòng %d: mã %s không có trong mùa này. Thêm sản phẩm ở màn Kiểm bánh theo mùa trước." % (i, ma))
			continue
		if ma in da:
			ra["loi"].append("Dòng %d: mã %s lặp lại hai lần trong tệp." % (i, ma))
			continue
		da.add(ma)
		if so is None:
			ra["trong"] += 1
			continue
		ra["doi"].append({"ma": co[ma], "du_ban": so})
	return ra


def doc_bang_so_mua(hang, ma_dang_thieu):
	"""Đọc sheet Nguyên liệu, cột Số mua. Trả {"sua": {mã: số}, "loi": [...]}.

	Chỉ nhận món đang thiếu trên kế hoạch; món đã đủ thì bỏ qua không báo lỗi
	(tệp xuất ra có cả món đủ, người dùng không phải xoá dòng).
	"""
	ra = {"sua": {}, "loi": []}
	if not hang:
		return ra
	c_ma, c_so = tim_cot(hang[0], "Mã hàng", "Mã"), tim_cot(hang[0], "Số mua")
	if c_ma is None or c_so is None:
		ra["loi"].append("Sheet %s phải có cột Mã hàng và cột Số mua. Bấm Xuất Excel để lấy đúng mẫu." % TEN_SHEET_NVL)
		return ra
	co = {str(m).strip().upper(): m for m in ma_dang_thieu or []}
	for i, r in enumerate(hang[1:], start=2):
		r = list(r or [])
		ma = _chu(r[c_ma] if c_ma < len(r) else "").upper()
		if not ma or ma not in co:
			continue
		so, loi = doc_so(r[c_so] if c_so < len(r) else None)
		if loi:
			ra["loi"].append("Dòng %d (%s): Số mua %s." % (i, ma, loi))
			continue
		if so is None:
			continue
		if co[ma] in ra["sua"]:
			ra["loi"].append("Dòng %d: mã %s lặp lại hai lần trong tệp." % (i, ma))
			continue
		ra["sua"][co[ma]] = so
	return ra


def soat_dong_tao(dong, ke_hoach_nvl):
	"""Soát các dòng màn gửi lên trước khi lập yêu cầu mua. THUẦN.

	dong: [{ma, sl, thieu}] sl theo đơn vị mua, thieu là số thiếu (đơn vị kho)
	người dùng đã thấy trên màn. Số thiếu trên hệ đã khác (hàng vừa về, người
	khác vừa tạo yêu cầu, bấm hai lần) thì trả lỗi để màn tải lại, không lập
	trùng. Trả (ds [{ma, sl_kho, dvt}], lỗi hoặc None).
	"""
	theo = {x["ma"]: x for x in ke_hoach_nvl or []}
	ra, da = [], set()
	for x in dong or []:
		ma = str((x or {}).get("ma") or "").strip()
		sl, loi = doc_so((x or {}).get("sl"))
		if loi:
			return None, "Số mua của %s %s. Sửa lại rồi bấm lần nữa." % (ma, loi)
		if not ma or not sl:
			continue
		if ma in da:
			return None, "Món %s có hai dòng trong lần gửi này. Tải lại màn rồi bấm lần nữa." % ma
		da.add(ma)
		k = theo.get(ma)
		if not k or k["thieu"] <= EPS or abs(k["thieu"] - _so(x.get("thieu"))) > max(0.001, k["thieu"] * 0.0001):
			return None, ("Số còn thiếu vừa đổi (hàng vừa về, hoặc vừa có yêu cầu mua khác cho món này). "
				"Màn đã tải lại số mới, xem lại rồi bấm Tạo yêu cầu mua lần nữa.")
		ra.append({"ma": ma, "sl_kho": sl * k["he_so"], "dvt": k["dvt"]})
	if not ra:
		return None, "Chưa có món nào có số mua lớn hơn 0."
	return ra, None


# ------------------------------------------------------------------ CHẠM HỆ

def _vai():
	return set(frappe.get_roles())


def _duoc_mua():
	from vagabond.quyen_phan_he import duoc_thu_mua

	return duoc_thu_mua()


def _duoc_du_ban():
	"""Ai nhập được dự bán: Sales (cùng cổng với màn Kiểm bánh theo mùa) và Thu mua."""
	from vagabond.ban_hang import QUYEN_BAN_HANG

	return bool(QUYEN_BAN_HANG & _vai()) or _duoc_mua()


def _chan_xem():
	if not (_duoc_mua() or _duoc_du_ban()):
		frappe.throw("Kế hoạch mua hàng chỉ mở cho Thu mua, Kế toán, Giám đốc; Sales vào để nhập Dự bán. "
			"Nhờ quản trị gán vai Thu mua hoặc Sales User cho tài khoản của bạn.")


def _chan_mua(viec):
	from vagabond.quyen_phan_he import chan_neu_khong_thu_mua

	chan_neu_khong_thu_mua(viec)


def _cac_mua():
	return frappe.get_all("Vagabond Mua Vu", fields=["name", "ten_mua", "tu_ngay", "den_ngay", "tinh_trang"],
		order_by="tu_ngay desc", limit_page_length=12)


def _chon_mua(mua, ds):
	"""Mùa người dùng chọn; chưa chọn thì mùa đang bán gần nhất, rồi mùa mới nhất."""
	mua = str(mua or "").strip()
	if mua:
		if not frappe.db.exists("Vagabond Mua Vu", mua):
			frappe.throw("Mùa vụ này không còn trên hệ thống. Chọn lại mùa ở đầu màn.")
		return mua
	from vagabond.mua_vu import TT_DANG_BAN

	for d in ds:
		if d.get("tinh_trang") == TT_DANG_BAN:
			return d["name"]
	return ds[0]["name"] if ds else None


def _don_vi(cac_ma, chi_doc=False):
	"""Đơn vị kho, đơn vị mua, hệ số và giá một đơn vị mua của từng mã.

	#825: giá lấy từ gia_mua.gia_kho (bảng giá mua mặc định mà đơn mua đọc, rồi
	giá mua lần cuối), không tự đọc "Standard Buying" nữa."""
	if not cac_ma:
		return {}
	from vagabond import gia_mua

	ra = {}
	for i in frappe.get_all("Item", filters={"name": ["in", cac_ma]},
			fields=["name", "item_name", "stock_uom", "purchase_uom", "image", O_HAO], limit_page_length=0):
		ra[i["name"]] = {"ten": i.get("item_name") or i["name"], "dvt": i.get("stock_uom") or "",
			"dvt_mua": i.get("purchase_uom") or "", "he_so": 1.0, "gia_mua": None, "nguon_gia": "",
			"anh": "" if chi_doc else i.get("image") or "", "hao": _so(i.get(O_HAO))}
	hs = {}
	for r in frappe.get_all("UOM Conversion Detail", filters={"parent": ["in", cac_ma], "parenttype": "Item"},
			fields=["parent", "uom", "conversion_factor"], limit_page_length=0):
		hs[(r["parent"], r["uom"])] = _so(r.get("conversion_factor"))
	gia = {} if chi_doc else gia_mua.gia_kho(list(ra))
	for ma, o in ra.items():
		if o["dvt_mua"] and o["dvt_mua"] != o["dvt"] and hs.get((ma, o["dvt_mua"]), 0) > EPS:
			o["he_so"] = hs[(ma, o["dvt_mua"])]
		else:
			o["dvt_mua"] = o["dvt"]
		g = gia.get(ma) or {}
		o["gia_mua"] = gia_mua.theo_don_vi(g.get("gia"), o["he_so"])
		o["nguon_gia"] = g.get("nguon") or ""
	return ra


def _doc_cong_thuc(goc, cong_ty=None):
	"""Công thức và dòng công thức của cây bắt đầu từ các mã `goc`, đọc từng tầng.

	Chỉ đọc công thức của các mã nằm trong cây của mùa này (không quét cả danh
	mục công thức). Trả (cong_thuc, dong_bom, mọi mã con gặp trong cây).
	"""
	ct, dong, da, trong_cay = {}, {}, set(), set()
	cho = sorted({m for m in goc if m})
	for _tang in range(12):  # cây công thức của tiệm sâu 4 tới 5 tầng; 12 là chốt chặn vòng
		cho = [m for m in cho if m not in da]
		if not cho:
			break
		da.update(cho)
		ds = frappe.get_all("BOM", filters={"docstatus": ["<", 2], "item": ["in", cho], **({"company": cong_ty} if cong_ty is not None else {})},
			fields=["name", "item", "quantity", "is_default", "is_active", "docstatus", "modified"], limit_page_length=0)
		moi = chon_cong_thuc(ds)
		ct.update(moi)
		ten = sorted({v["bom"] for v in moi.values()})
		tiep = set()
		if ten:
			for r in frappe.get_all("BOM Item", filters={"parent": ["in", ten], "parenttype": "BOM"},
					fields=["parent", "item_code", "stock_qty", "qty", "conversion_factor"], limit_page_length=0):
				sl = _so(r.get("stock_qty")) or _so(r.get("qty")) * (_so(r.get("conversion_factor")) or 1.0)
				dong.setdefault(r["parent"], []).append({"ma": r["item_code"], "sl": sl})
				tiep.add(r["item_code"])
		trong_cay |= tiep
		cho = sorted(tiep)
	return ct, dong, trong_cay


def _tinh(mua, du_ban_moi=None, cong_ty=None):
	"""Kế hoạch đầy đủ của một mùa (chưa lọc theo quyền).

	du_ban_moi: [{ma, du_ban}] thì tính theo dự bán sắp ghi (xem ap_du_ban)."""
	from vagabond.duyet_ycmh import boi_canh_hang
	from vagabond.kho_san_xuat import KHO_GOC

	doc = frappe.get_doc("Vagabond Mua Vu", mua)
	dong = [d.as_dict() for d in doc.dong]
	if du_ban_moi:
		dong = ap_du_ban(dong, du_ban_moi)
	dinh_muc = [m.as_dict() for m in doc.get("dinh_muc") or []]
	banh = nhu_cau_banh(dong, dinh_muc)
	can = {b["ma"]: b["can_lam"] for b in banh if b["can_lam"] > 0}
	ma_mua = [b["ma"] for b in banh]
	ct, dong_bom, trong_cay = _doc_cong_thuc(ma_mua, **({"cong_ty": cong_ty} if cong_ty is not None else {}))
	trong_cay -= set(ma_mua)
	# ton là tồn Kho tổng (cho nguyên liệu), ton_tat_ca là mọi kho (cho bán thành phẩm).
	bc = boi_canh_hang(sorted(trong_cay), kho=KHO_GOC, **({"cong_ty": cong_ty} if cong_ty is not None else {})) if trong_cay else {}
	ton = {m: _so(o.get("ton_tat_ca")) for m, o in bc.items()}
	kq = no_cong_thuc(can, ct, dong_bom, ton, ma_mua)
	dv = _don_vi(sorted(set(kq["nvl"]) | set(kq["btp"])), **({"chi_doc": True} if cong_ty is not None else {}))
	ten_banh = {b["ma"]: b["ten"] for b in banh}

	def dung_cho(ds):
		return [ten_banh.get(m, m) for m in ds]

	nvl = []
	for ma, o in kq["nvl"].items():
		d = dong_mua(ma, o["can"], bc.get(ma), dv.get(ma))
		d.update({"ten": (dv.get(ma) or {}).get("ten") or ma, "anh": (dv.get(ma) or {}).get("anh") or "",
			"dung_cho": dung_cho(o["dung_cho"])})
		nvl.append(d)
	thu_tu = {"thieu": 0, "cho": 1, "du": 2}
	nvl.sort(key=lambda x: (thu_tu[x["trang_thai"]], -(x["tien"] or 0), x["ten"]))
	btp = []
	for ma, o in kq["btp"].items():
		btp.append({"ma": ma, "ten": (dv.get(ma) or {}).get("ten") or ma, "anh": (dv.get(ma) or {}).get("anh") or "",
			"dvt": (dv.get(ma) or {}).get("dvt") or "", "can": o["can"], "ton": o["ton"], "lam": o["lam"],
			"me": o["me"], "so_me": (o["lam"] / o["me"]) if o["me"] else 0, "nhap": o["nhap"], "bom": o["bom"],
			"dung_cho": dung_cho(o["dung_cho"]), "trang_thai": "lam" if o["lam"] > EPS else "du"})
	btp.sort(key=lambda x: (0 if x["trang_thai"] == "lam" else 1, x["ten"]))
	for b in banh:
		if cong_ty is not None:
			b["anh"] = b["du_ban_boi"] = ""
		b["cong_thuc"] = "thieu" if b["ma"] not in ct else ("nhap" if ct[b["ma"]].get("nhap") else "co")
	banh.sort(key=lambda b: (b["co_du_ban"], b["ten"]))
	thieu = [x for x in nvl if x["trang_thai"] == "thieu"]
	return {
		"mua": {"name": doc.name, "ten_mua": doc.ten_mua, "tu_ngay": str(doc.tu_ngay or ""), "den_ngay": str(doc.den_ngay or ""),
			"da_dong": 1 if doc.tinh_trang == "Da dong" else 0},
		"banh": banh, "btp": btp, "nvl": nvl,
		"tong": {
			"so_thieu": len(thieu), "tien": None if cong_ty is not None else sum(x["tien"] or 0 for x in thieu),
			"so_chua_gia": 0 if cong_ty is not None else len([x for x in thieu if x["gia_mua"] is None]),
			"so_btp_lam": len([x for x in btp if x["trang_thai"] == "lam"]),
			"chua_du_ban": [b["ten"] for b in banh if not b["co_du_ban"]],
			"thieu_cong_thuc": [ten_banh.get(m, m) for m in kq["thieu"]],
			"cong_thuc_nhap": [ten_banh.get(m, m) for m in kq["nhap"]],
			"vong": kq["vong"],
		},
	}


@frappe.whitelist()
def xem(mua=None):
	"""Dữ liệu màn Kế hoạch mua hàng. Sales chỉ nhận phần Dự bán, không có giá."""
	from vagabond.quyen_vao import kiem_doc_o
	kiem_doc_o("KHMUA", _chan_xem)
	return _doc_xem(mua, _cong_ty_doc_them())


def _doc_xem(mua=None, cong_ty=None):
	ds = _cac_mua()
	mua = _chon_mua(mua, ds)
	quyen = {"mua": 1 if _duoc_mua() else 0, "du_ban": 1 if _duoc_du_ban() else 0}
	for d in ds:
		d["tu_ngay"], d["den_ngay"] = str(d.get("tu_ngay") or ""), str(d.get("den_ngay") or "")
	if not mua:
		return {**({"chi_doc": 1} if cong_ty is not None else {}), "cac_mua": [], "quyen": quyen, "mua": None, "banh": [], "btp": [], "nvl": [], "tong": {}}
	kq = _tinh(mua, **({"cong_ty": cong_ty} if cong_ty is not None else {}))
	kq.update({"cac_mua": ds, "quyen": quyen})
	if cong_ty is not None:
		kq["chi_doc"] = 1
	if cong_ty is None and not quyen["mua"]:
		kq["btp"], kq["nvl"] = [], []
		kq["tong"] = {"chua_du_ban": kq["tong"]["chua_du_ban"]}
	return kq


def _khoa_mua(mua):
	"""Khoá dòng mùa vụ tới hết giao dịch: hai người bấm cùng lúc thì người sau
	chờ rồi đọc số mới (sổ mẫu lỗi loại 1)."""
	if not frappe.db.sql("select name from `tabVagabond Mua Vu` where name=%s for update", (mua,)):
		frappe.throw("Mùa vụ này không còn trên hệ thống. Chọn lại mùa ở đầu màn.")


def _ghi_du_ban(mua, doi):
	"""Ghi dự bán cho các dòng [{ma, du_ban}] (du_ban None là xoá). Trả số dòng đã ghi.

	Ghi thẳng từng ô của dòng con, không lưu cả bản ghi mùa vụ: lượt đồng bộ
	Pancake đang chạy giữ bản ghi cũ trong tay, lưu cả bản ghi ở đây rồi nó lưu
	đè là mất số vừa nhập (mua_vu._giu_du_ban lo chiều ngược lại).
	"""
	from frappe.utils import get_fullname, now_datetime

	_khoa_mua(mua)
	if frappe.db.get_value("Vagabond Mua Vu", mua, "tinh_trang") == "Da dong":
		frappe.throw("Mùa vụ này đã đóng nên không sửa dự bán nữa. Mở lại mùa ở màn Kiểm bánh theo mùa rồi sửa.")
	ten = {r["ma_hang"]: r["name"] for r in frappe.get_all("Vagabond Mua Vu Dong",
		filters={"parent": mua, "parenttype": "Vagabond Mua Vu"}, fields=["name", "ma_hang"], limit_page_length=0)}
	ai = (get_fullname(frappe.session.user) or frappe.session.user)[:140]
	luc = now_datetime()
	n = 0
	for x in doi:
		ma = str(x.get("ma") or "").strip()
		if ma not in ten:
			frappe.throw("Không thấy mã %s trong mùa này. Tải lại màn rồi nhập lại." % ma)
		if x.get("du_ban") is None:
			gt = {"du_ban": 0, "du_ban_luc": None, "du_ban_boi": ""}
		else:
			gt = {"du_ban": int(x["du_ban"]), "du_ban_luc": luc, "du_ban_boi": ai}
		frappe.db.set_value("Vagabond Mua Vu Dong", ten[ma], gt, update_modified=False)
		n += 1
	return n


@frappe.whitelist()
def luu_du_ban(mua=None, dong=None):
	"""Lưu dự bán cả mùa của các bánh vừa sửa. dong: JSON [{ma, du_ban}], du_ban
	rỗng là xoá số đã nhập (bánh trở về "chưa có dự bán")."""
	if not _duoc_du_ban():
		frappe.throw("Dự bán do Sales hoặc Thu mua nhập. Nhờ quản trị gán vai cho tài khoản của bạn.")
	ds = frappe.parse_json(dong) if isinstance(dong, str) else (dong or [])
	doi = []
	for x in ds or []:
		so, loi = doc_so((x or {}).get("du_ban"), nguyen=True)
		if loi:
			frappe.throw("Dự bán của %s %s. Gõ số nguyên từ 0 trở lên." % ((x or {}).get("ma"), loi))
		doi.append({"ma": (x or {}).get("ma"), "du_ban": so})
	if not doi:
		frappe.throw("Chưa có ô Dự bán nào được sửa.")
	n = _ghi_du_ban(str(mua or "").strip(), doi)
	frappe.db.commit()
	return {"ok": 1, "so_dong": n}


@frappe.whitelist()
def luu_hao(ma=None, hao=None):
	"""Ghi phần trăm hao sơ chế của MỘT nguyên liệu lên mã hàng (dùng chung cho mọi mùa).

	Không ghi sổ: chỉ đổi một ô danh mục. Kế hoạch tính lại ở lượt xem sau."""
	_chan_mua("sửa hao sơ chế của nguyên liệu")
	ma = str(ma or "").strip()
	so, loi = doc_hao(hao)
	if loi:
		frappe.throw("Hao sơ chế %s. Gõ số phần trăm từ 0 tới %d." % (loi, HAO_TOI_DA))
	# Khoá dòng mã hàng: hai người sửa cùng lúc thì người sau ghi sau, không lẫn.
	co = frappe.db.sql("select name, disabled from `tabItem` where name=%s for update", (ma,), as_dict=True)
	if not ma or not co:
		frappe.throw("Không thấy nguyên liệu này trong danh mục hàng. Tải lại màn rồi thử lại.")
	if int(_so(co[0].get("disabled"))):
		frappe.throw("Mã hàng này đã ngưng dùng nên không sửa hao sơ chế nữa.")
	frappe.db.set_value("Item", ma, O_HAO, so)
	frappe.db.commit()
	return {"ok": 1, "ma": ma, "hao": so}


@frappe.whitelist()
def tao_yeu_cau_mua(mua=None, dong=None, ngay_can=None):
	"""Lập MỘT phiếu yêu cầu mua đã gửi cho các nguyên liệu còn thiếu.

	Không ghi sổ kho, không ghi tiền: phiếu đi tiếp qua
	Gom yêu cầu mua, thu mua chốt đơn như mọi phiếu khác. Máy tính lại kế hoạch
	SAU khi khoá mùa vụ; số thiếu đã khác số người dùng thấy thì dừng.
	"""
	from frappe.utils import add_days, get_fullname, getdate, nowdate

	_chan_mua("tạo yêu cầu mua từ kế hoạch mua hàng")
	mua = str(mua or "").strip()
	ds = frappe.parse_json(dong) if isinstance(dong, str) else (dong or [])
	hom_nay = getdate(nowdate())
	try:
		ngay = getdate(ngay_can) if ngay_can else add_days(hom_nay, 3)
	except Exception:
		frappe.throw("Ngày cần hàng không đọc được. Chọn lại ngày rồi bấm lần nữa.")
	if ngay < hom_nay:
		frappe.throw("Ngày cần hàng đã qua. Chọn từ hôm nay trở đi.")
	_khoa_mua(mua)
	kq = _tinh(mua)
	mon, loi = soat_dong_tao(ds, kq["nvl"])
	if loi:
		frappe.throw(loi)
	from vagabond.kho_san_xuat import KHO_GOC

	mr = frappe.new_doc("Material Request")
	mr.material_request_type = "Purchase"
	mr.transaction_date = nowdate()
	mr.schedule_date = ngay
	mr.set_warehouse = KHO_GOC
	cty = frappe.db.get_value("Warehouse", KHO_GOC, "company")
	if cty:
		mr.company = cty
	meta = frappe.get_meta("Material Request")
	if meta.has_field("bo_phan_yeu_cau"):
		mr.bo_phan_yeu_cau = ("Thu mua, kế hoạch mùa %s" % (kq["mua"]["ten_mua"] or mua))[:140]
	if meta.has_field("nguoi_yeu_cau"):
		mr.nguoi_yeu_cau = get_fullname(frappe.session.user) or frappe.session.user
	for x in mon:
		# Phiếu ghi theo đơn vị kho (hệ số 1) như phiếu máy soạn; màn hiện đơn vị mua cho dễ đọc.
		mr.append("items", {"item_code": x["ma"], "qty": x["sl_kho"], "uom": x["dvt"] or None, "stock_uom": x["dvt"] or None,
			"conversion_factor": 1, "warehouse": KHO_GOC, "schedule_date": ngay})
	mr.flags.ignore_permissions = True
	mr.insert(ignore_permissions=True)
	mr.submit()
	frappe.db.commit()
	return {"ok": 1, "phieu": mr.name, "so_mon": len(mon)}


# ------------------------------------------------------------------ EXCEL

def bang_xuat(kq):
	"""Ba bảng (tên sheet, các dòng) để ghi ra Excel. THUẦN."""
	nvl = [["Mã hàng", "Tên nguyên liệu", "Trạng thái", "Cần theo công thức", "Hao sơ chế (%)", "Cần gồm hao", "Tồn Kho tổng", "Đang chờ về", "Yêu cầu mua đang chờ",
		"Còn thiếu", "Đơn vị kho", "Số mua", "Đơn vị mua", "1 đơn vị mua bằng", "Giá một đơn vị mua", "Thành tiền", "Dùng cho"]]
	nhan = {"thieu": "Còn thiếu", "cho": "Đủ khi hàng về", "du": "Đủ"}
	for x in kq.get("nvl") or []:
		nvl.append([x["ma"], x["ten"], nhan[x["trang_thai"]], round(x["can"], 3), x.get("hao") or 0, round(x.get("can_hao", x["can"]), 3), round(x["ton"], 3), round(x["cho_ve"], 3),
			round(x["cho_duyet"], 3), round(x["thieu"], 3), x["dvt"], x["so_mua"], x["dvt_mua"], x["he_so"],
			x["gia_mua"] if x["gia_mua"] is not None else "", x["tien"] if x["tien"] is not None else "", ", ".join(x["dung_cho"])])
	btp = [["Mã hàng", "Tên bán thành phẩm", "Trạng thái", "Cần cả mùa", "Tồn mọi kho", "Làm thêm", "Đơn vị kho",
		"Một lần công thức ra", "Số lần công thức", "Công thức", "Dùng cho"]]
	for x in kq.get("btp") or []:
		btp.append([x["ma"], x["ten"], "Làm thêm" if x["trang_thai"] == "lam" else "Đủ tồn", round(x["can"], 3), round(x["ton"], 3),
			round(x["lam"], 3), x["dvt"], x["me"], round(x["so_me"], 2), "Còn nháp" if x["nhap"] else "Đang dùng", ", ".join(x["dung_cho"])])
	ct = {"co": "Đang dùng", "nhap": "Còn nháp", "thieu": "Chưa có"}
	db = [["Mã hàng", "Tên bánh", "Dự bán", "Bếp đã làm", "Nằm trong hộp", "Còn phải làm", "Công thức", "Người nhập", "Lúc nhập"]]
	for b in kq.get("banh") or []:
		db.append([b["ma"], b["ten"], b["du_ban"] if b["co_du_ban"] else "", b["da_lam"], b["tu_hop"], b["can_lam"],
			ct.get(b.get("cong_thuc"), ""), b["du_ban_boi"], b["du_ban_luc"][:16]])
	return [(TEN_SHEET_NVL, nvl), (TEN_SHEET_BTP, btp), (TEN_SHEET_DU_BAN, db)]


def _ten_tep(ten_mua):
	s = "".join(c if c.isalnum() else "-" for c in _khong_dau(ten_mua or "mua"))
	return "Ke-hoach-mua-hang-%s.xlsx" % "-".join(p for p in s.split("-") if p)[:60]


@frappe.whitelist()
def xuat_excel(mua=None):
	"""Tệp Excel ba sheet. Tệp này cũng là mẫu để sửa cột Dự bán, Số mua rồi nhập lại."""
	from vagabond.quyen_vao import kiem_doc_o
	kiem_doc_o("KHMUA", _chan_xem)
	import base64
	import io

	from openpyxl import Workbook
	from openpyxl.styles import Font, PatternFill

	kq = _doc_xem(mua, _cong_ty_doc_them())
	if not kq.get("mua"):
		frappe.throw("Chưa có mùa vụ nào. Lập mùa ở màn Kiểm bánh theo mùa trước.")
	bang = bang_xuat(kq)
	if not kq["quyen"]["mua"] and not kq.get("chi_doc"):
		bang = [b for b in bang if b[0] == TEN_SHEET_DU_BAN]
	wb = Workbook()
	wb.remove(wb.active)
	to = {TEN_SHEET_NVL: "Số mua", TEN_SHEET_DU_BAN: "Dự bán"}
	for ten, hang in bang:
		ws = wb.create_sheet(ten)
		for r in hang:
			ws.append(r)
		for i, o in enumerate(hang[0], start=1):
			c = ws.cell(row=1, column=i)
			c.font = Font(bold=True)
			ws.column_dimensions[c.column_letter].width = 44 if i == 2 else max(13, len(str(o)) + 3)
			if o == to.get(ten):
				# Cột được sửa rồi nhập lại: tô vàng cả cột.
				for j in range(1, len(hang) + 1):
					ws.cell(row=j, column=i).fill = PatternFill("solid", fgColor="FFF3C4")
		ws.freeze_panes = "C2"
	buf = io.BytesIO()
	wb.save(buf)
	return {"ten_file": _ten_tep(kq["mua"]["ten_mua"]), "b64": base64.b64encode(buf.getvalue()).decode(), "kieu": KIEU_XLSX}


def _doc_tep(b64):
	import base64
	import io

	from openpyxl import load_workbook

	if not b64:
		frappe.throw("Chưa chọn tệp Excel.")
	try:
		wb = load_workbook(io.BytesIO(base64.b64decode(b64)), read_only=True, data_only=True)
	except Exception:
		frappe.throw("Không đọc được tệp. Tệp phải là Excel đuôi .xlsx, lấy từ nút Xuất Excel của màn này.")
	ra = {}
	for ws in wb.worksheets:
		ra[_khong_dau(ws.title)] = [list(r) for r in ws.iter_rows(values_only=True)]
	return ra


@frappe.whitelist()
def nhap_excel(mua=None, b64=None, that_su=0):
	"""Nhập lại tệp đã xuất: cột Dự bán (sheet Dự bán) và cột Số mua (sheet Nguyên liệu).

	that_su=0 chỉ soát và trả tóm tắt; that_su=1 mới ghi Dự bán. Số mua không lưu
	trên máy chủ: trả về cho màn điền vào ô, người dùng xem rồi bấm Tạo yêu cầu mua.
	Có lỗi ở bất kỳ dòng nào thì không ghi gì.
	"""
	_chan_xem()
	mua = str(mua or "").strip()
	if not mua or not frappe.db.exists("Vagabond Mua Vu", mua):
		frappe.throw("Chưa chọn mùa vụ. Chọn mùa ở đầu màn rồi nhập lại.")
	sheet = _doc_tep(b64)
	kq = _tinh(mua)
	ra = {"that_su": 1 if frappe.utils.cint(that_su) else 0, "du_ban": [], "sua": {}, "loi": [], "trong": 0, "bo_qua": []}
	h_db, h_nvl = sheet.get(_khong_dau(TEN_SHEET_DU_BAN)), sheet.get(_khong_dau(TEN_SHEET_NVL))
	if h_db is None and h_nvl is None:
		frappe.throw("Tệp không có sheet %s hay sheet %s. Bấm Xuất Excel để lấy đúng mẫu." % (TEN_SHEET_DU_BAN, TEN_SHEET_NVL))
	if h_db is not None:
		d = doc_bang_du_ban(h_db, [b["ma"] for b in kq["banh"]])
		cu = {b["ma"]: (b["du_ban"] if b["co_du_ban"] else None) for b in kq["banh"]}
		ten = {b["ma"]: b["ten"] for b in kq["banh"]}
		doi = [x for x in d["doi"] if cu.get(x["ma"]) != x["du_ban"]]
		ra["loi"] += d["loi"]
		ra["trong"] = d["trong"]
		if doi and not _duoc_du_ban():
			ra["loi"].append("Tài khoản của bạn không được sửa Dự bán.")
		ra["du_ban"] = [{"ma": x["ma"], "ten": ten.get(x["ma"], x["ma"]), "cu": cu.get(x["ma"]), "moi": x["du_ban"]} for x in doi]
	if h_nvl is not None:
		if _duoc_mua():
			# Tệp đổi cả Dự bán: Số mua soát với kế hoạch THEO DỰ BÁN MỚI của tệp (món
			# đang đủ có thể thành thiếu, số máy gợi ý đổi), giống hệt nhau ở lượt
			# xem trước và lượt ghi. Dự bán còn lỗi thì giữ kế hoạch hiện có.
			sap = [{"ma": x["ma"], "du_ban": x["moi"]} for x in ra["du_ban"]]
			ke = _tinh(mua, sap) if (sap and not ra["loi"]) else kq
			s = doc_bang_so_mua(h_nvl, [x["ma"] for x in ke["nvl"] if x["trang_thai"] == "thieu"])
			ra["loi"] += s["loi"]
			goi_y = {x["ma"]: x["so_mua"] for x in ke["nvl"]}
			# Ô Số mua người dùng KHÔNG sửa vẫn mang số máy gợi ý lúc xuất tệp (kế hoạch
			# cũ). Ô nào còn đúng số cũ đó thì coi là chưa sửa và theo số mới; chỉ ô
			# khác cả số cũ lẫn số mới mới là số người dùng chủ động gõ.
			goi_y_cu = {x["ma"]: x["so_mua"] for x in kq["nvl"]}
			ra["sua"] = {m: v for m, v in s["sua"].items()
				if abs(v - goi_y.get(m, 0)) > EPS and abs(v - goi_y_cu.get(m, 0)) > EPS}
			if sap and ke is not kq:
				ra["bo_qua"].append("Dự bán đổi nên máy tính lại Số mua theo dự bán mới. Ô Số mua nào trong tệp còn "
					"nguyên số lúc xuất thì theo số mới; ô bạn đã sửa thì giữ số của bạn.")
		else:
			ra["bo_qua"].append("Sheet %s chỉ Thu mua nhập được, máy bỏ qua." % TEN_SHEET_NVL)
	ra["so_loi"] = len(ra["loi"])
	ra["loi"] = ra["loi"][:40]
	if ra["that_su"]:
		if ra["so_loi"]:
			frappe.throw("Tệp còn %d dòng lỗi nên máy chưa ghi gì. Sửa tệp rồi nhập lại." % ra["so_loi"])
		if ra["du_ban"]:
			_ghi_du_ban(mua, [{"ma": x["ma"], "du_ban": x["moi"]} for x in ra["du_ban"]])
			frappe.db.commit()
	return ra


def _cong_ty_doc_them():
	if _duoc_du_ban():
		return None
	from vagabond.ncc import _cong_ty_doc
	return _cong_ty_doc()
