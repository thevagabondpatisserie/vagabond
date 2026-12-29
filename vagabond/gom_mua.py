# -*- coding: utf-8 -*-
"""v646: Gom yêu cầu mua thành đơn mua theo nhà cung cấp (anh Việt 09/11/2026).

Anh Việt: *"Thu mua em làm luôn đi đâu cần hạn mức. Tổng hợp từ mấy cái đơn
yêu cầu mua hàng của các bộ phận gửi lên ấy. Rồi staff thu mua vào chỉ việc
sửa số rồi chốt."*

Trước bản này, thu mua duyệt từng dòng trên app (duyet_ycmh.py) rồi sang Desk
bấm một nút "Tách đơn theo NCC" nằm trong cơ sở dữ liệu. Năm phiếu xin cùng
một món là năm dòng phải duyệt riêng.

Màn Gom yêu cầu mua làm ngược lại: máy gom MỌI dòng yêu cầu mua đã gửi mà chưa
ai duyệt, chia theo nhà cung cấp mặc định của món, cộng các phiếu cùng món
thành một dòng. Số mua máy điền sẵn bằng tổng số xin (số ĐẶT, điền sẵn được).
Thu mua sửa số rồi bấm Chốt cho từng nhà cung cấp: máy ghi phần duyệt lên đúng
từng dòng phiếu xin (giữ nguyên số xin của nhân viên, luật PA-3) và lập đơn mua
nối về từng dòng đó, nên phiếu xin tự đóng khi hàng về.

Luật cũ giữ nguyên, không đi vòng:
  - Số xin `qty` không bao giờ bị sửa; phần duyệt nằm ở `sl_duyet`.
  - Mua 0 là từ chối, có lý do ghi sẵn để nhân viên biết vì sao.
  - Đơn mua đi qua đúng hai hàng rào của Desk (dong_bo_don_mua_theo_duyet,
    chan_don_mua_trai_duyet), không có đường riêng.
  - Gửi đơn cho nhà cung cấp vẫn là nút riêng (anh Việt 03/10/2026), chốt
    ở đây không tự gửi thư.

Phần THUẦN đứng trước vạch, phần chạm hệ đứng sau.
"""

import json

import frappe
from frappe.utils import add_days, cint, flt, getdate, now_datetime, nowdate

from vagabond.bo_phan_nguoi import ten_ngan_kho

EPS = 0.0001
CHUA_CO_NCC = ""


# ================================================================== THUẦN


def chon_ncc(ma, mac_dinh=None, cung_cap=None, lan_cuoi=None):
	"""Nhà cung cấp cho một món: mặc định của món, rồi nhà cung cấp khai trên
	món, rồi nhà cung cấp của đơn mua gần nhất. Không có thì chuỗi rỗng. THUẦN."""
	for nguon in (mac_dinh, cung_cap, lan_cuoi):
		v = (nguon or {}).get(ma)
		if v:
			return v
	return CHUA_CO_NCC


def chia_so(cac_dong, tong):
	"""Chia số mua (đơn vị kho) xuống từng dòng phiếu xin, theo thứ tự đưa vào. THUẦN.

	cac_dong: [{"ten", "xin"}] với xin theo đơn vị kho. Mỗi dòng nhận tối đa
	số nó xin; mua nhiều hơn tổng xin (mua chẵn thùng) thì phần dôi vào dòng
	cuối, đúng luật "duyệt thêm" đã có từ 24/08/2026. Mua ít hơn thì dòng
	đầu (cần sớm nhất) được trước, dòng sau nhận phần còn lại hoặc 0.
	"""
	con = max(flt(tong), 0)
	ra = {}
	for i, d in enumerate(cac_dong or []):
		xin = max(flt(d.get("xin")), 0)
		if i == len(cac_dong) - 1:
			lay = con
		else:
			lay = min(xin, con)
		ra[d["ten"]] = round(lay, 6)
		con = round(con - lay, 6)
	return ra


def thue_cua_mon(mau_cua_mon, chi_tiet_mau, tk_vao="1331"):
	"""Thuế suất GTGT đầu vào (%) của từng món theo mẫu thuế khai trên món. THUẦN.

	mau_cua_mon: {ma: tên mẫu thuế}; chi_tiet_mau: {tên mẫu: [(tài khoản, thuế suất)]}.
	Lấy đúng dòng tài khoản 1331 (mẫu của site khai cả 1331 lẫn 33311). Món chưa
	khai mẫu, hay mẫu không có dòng 1331, thì không có trong kết quả."""
	ra = {}
	for ma, mau in (mau_cua_mon or {}).items():
		for tk, ts in (chi_tiet_mau or {}).get(mau) or []:
			if str(tk or "").split(" ")[0] == tk_vao:
				ra[ma] = flt(ts)
				break
	return ra


def xep_dong(dong):
	"""Thứ tự chia hàng: cần sớm trước, rồi mã phiếu; cùng phiếu giữ thứ tự dòng. THUẦN.

	Màn Gom và lúc chốt cùng dùng thứ tự này, kể cả dòng đã duyệt trước, để số kho máy báo
	trước khi chốt đúng bằng số đơn lập ra."""
	return sorted(dong or [], key=lambda x: (str(x.get("ngay") or "9"), x.get("phieu") or ""))


def xin_trung(dong):
	"""Các món được xin từ hai phiếu trở lên về cùng một kho, chưa phiếu nào mua. THUẦN.

	Anh Việt chọn 28/12/2026 (chuyện bột tảo: phiếu cũ chưa mua, người khác xin lại, Thu mua chốt cả hai):
	máy nhắc, Thu mua bấm chọn, không chặn và không tự bớt số. Phiếu hệ thống tự soạn không tính là người xin.
	Trả {món: [[dòng phiếu xin, phiếu lập trước đứng trước]]}."""
	theo = {}
	for d in dong or []:
		if not cint(d.get("may")):
			theo.setdefault((d["ma"], d.get("kho") or ""), []).append(d)
	ra = {}
	for (ma, _k), ds_ in theo.items():
		if len({d.get("phieu") for d in ds_}) > 1:
			ra.setdefault(ma, []).append(sorted(ds_, key=lambda d: (str(d.get("tao") or ""), str(d.get("phieu") or ""))))
	return ra


def gom(dong_yc, ncc_cua, boi_canh=None, gia=None, anh=None, ten_ncc=None, thue=None):
	"""Dòng phiếu xin -> nhóm theo nhà cung cấp, mỗi nhóm cộng theo món. THUẦN.

	dong_yc: [{ten, phieu, ma, ten_mon, xin (đơn vị kho), dvt (đơn vị kho), ngay,
	bo_phan}]. ncc_cua: {ma: nhà cung cấp}. Nhóm "chưa có nhà cung cấp" đứng
	cuối để thu mua chọn tay."""
	boi_canh, gia, anh, ten_ncc, thue = boi_canh or {}, gia or {}, anh or {}, ten_ncc or {}, thue or {}
	nhom = {}
	for d in xep_dong(dong_yc):
		ncc = ncc_cua.get(d["ma"]) or CHUA_CO_NCC
		g = nhom.setdefault(ncc, {"ncc": ncc, "ten_ncc": ten_ncc.get(ncc) or ncc or "Chưa có nhà cung cấp",
			"mon": {}, "so_phieu": set()})
		m = g["mon"].setdefault(d["ma"], {"ma": d["ma"], "ten": d.get("ten_mon") or d["ma"], "dvt": d.get("dvt") or "",
			"xin": 0.0, "phieu": [], "ngay_can": "", "anh": anh.get(d["ma"]) or "",
			"ton": flt((boi_canh.get(d["ma"]) or {}).get("ton")),
			"cho_ve": flt((boi_canh.get(d["ma"]) or {}).get("cho_ve")),
			"gia": flt(gia.get(d["ma"])), "thue": thue.get(d["ma"])})
		m["xin"] = round(m["xin"] + flt(d.get("xin")), 6)
		m["phieu"].append({"phieu": d.get("phieu"), "dong": d.get("ten"), "bo_phan": d.get("bo_phan") or "", "xin": flt(d.get("xin")),
			"kho": ten_ngan_kho(d.get("kho")), "nguoi": d.get("nguoi") or "", "tao": str(d.get("tao") or "")[:16],
			"ngay": str(d.get("ngay") or ""), "may": cint(d.get("may")), "da_duyet": 1 if (d.get("nguoi_duyet") or "").strip() else 0})
		if d.get("ngay") and (not m["ngay_can"] or str(d["ngay"]) < m["ngay_can"]):
			m["ngay_can"] = str(d["ngay"])
		g["so_phieu"].add(d.get("phieu"))
	ra, trung = [], xin_trung(dong_yc)
	for ncc, g in nhom.items():
		mon = sorted(g["mon"].values(), key=lambda x: x["ten"])
		for m in mon:
			m["mua"] = m["xin"]
			m["trung"] = [[d.get("ten") for d in ds_] for ds_ in trung.get(m["ma"], [])]
		ra.append({"ncc": ncc, "ten_ncc": g["ten_ncc"], "mon": mon, "so_mon": len(mon), "so_phieu": len(g["so_phieu"]),
			"tien": round(sum(m["mua"] * m["gia"] for m in mon)),
			"tien_thue": round(sum(m["mua"] * m["gia"] * flt(m.get("thue")) / 100 for m in mon))})
	ra.sort(key=lambda g: (g["ncc"] == CHUA_CO_NCC, g["ten_ncc"]))
	return ra


def doi_thue_theo_ngay(nhom, hom_nay, han):
	"""v1054: mức thuế 8% của từng nhóm thành 10% khi đơn mua sẽ cần hàng sau hạn 8%. THUẦN.

	Ngày tính giống ngày cần hàng mà `_lap_don` ghi lên đơn: ngày sớm nhất của các dòng về
	cùng một kho (mỗi kho một đơn), không sớm hơn hôm nay. Món về nhiều kho mà các đơn khác
	mức thì ước theo đơn của kho cần sớm nhất; số chốt là số trên đơn."""
	from vagabond.thue_ban_ra import doi_muc, het_8

	for g in nhom:
		theo_kho = {}
		for m in g["mon"]:
			for p in m["phieu"]:
				cac = theo_kho.setdefault(p.get("kho") or "", [])
				if p.get("ngay"):
					cac.append(str(p["ngay"])[:10])
		doi = {k: het_8(max(min(cac), str(hom_nay)[:10]) if cac else hom_nay, han) for k, cac in theo_kho.items()}
		if not any(doi.values()):
			continue
		for m in g["mon"]:
			# `gom` xếp phiếu theo ngày cần, phiếu đầu là phiếu cần sớm nhất.
			if doi[m["phieu"][0].get("kho") or ""]:
				m["thue"] = doi_muc(m.get("thue"), True)
		g["tien_thue"] = round(sum(m["mua"] * m["gia"] * flt(m.get("thue")) / 100 for m in g["mon"]))
	return nhom


def doc_dong_chot(dong):
	"""Danh sách {ma, sl} gửi lên -> {ma: số mua}. Số âm, chữ hỏng bị từ chối. THUẦN."""
	if isinstance(dong, str):
		try:
			dong = json.loads(dong or "[]")
		except (ValueError, TypeError):
			return None, "Dữ liệu gửi lên không đọc được, thoát ra mở lại màn."
	ra = {}
	for x in dong or []:
		ma = str((x or {}).get("ma") or "").strip()
		if not ma:
			continue
		try:
			sl = float(str((x or {}).get("sl")).replace(",", "."))
		except (TypeError, ValueError):
			return None, "Số mua của %s chưa đúng." % ma
		if sl < 0:
			return None, "Số mua của %s không được âm." % ma
		# v991: một món có thể gửi nhiều dòng (mua hai hãng), số mua là tổng.
		ra[ma] = round(ra.get(ma, 0) + sl, 6)
	if not ra:
		return None, "Chưa có món nào để chốt."
	return ra, ""


def dung_man(dong, cho):
	"""Giữ đúng những dòng phiếu xin mà người bấm đã nhìn thấy, còn nguyên số chờ mua. THUẦN.

	`cho`: {dòng phiếu xin: số chờ mua lúc mở màn}. Dòng biến mất hay đổi số nghĩa là người khác vừa
	đặt mua hoặc duyệt, số trên màn không còn đúng: trả lỗi để tải lại, không mua chồng. Dòng xin mới
	tới sau khi mở màn thì để yên ở Gom, không chốt hay từ chối giùm thứ chưa ai xem.
	Trả (các dòng, lỗi)."""
	if isinstance(cho, str):
		try:
			cho = json.loads(cho or "null")
		except (ValueError, TypeError):
			cho = None
	if not isinstance(cho, dict) or not cho:
		return [], "Màn đang mở là bản cũ. Tải lại màn Gom yêu cầu mua rồi làm lại."
	con = {d["ten"]: d for d in dong or []}
	for ten, sl in cho.items():
		d = con.get(ten)
		if not d or abs(flt(d["xin"]) - flt(sl)) > max(EPS, 0.0015 * (flt(d.get("cf")) or 1)):
			return [], "Số chờ mua vừa đổi vì có người khác đặt mua hoặc duyệt. Tải lại màn, xem lại số rồi làm lại."
	return [d for d in dong if d["ten"] in cho], ""


def doc_phan_chot(dong, lua_chon, ncc_nhom):
	"""Các phần (từng hãng) của mỗi món gửi lên. THUẦN, gọi sau `doc_dong_chot`.

	`moi` là ba ô của hàng chưa có hoá đơn, không có tên để đối chiếu nên lấy đúng chữ người ghi.
	Trả ({ma: [{sl, ncc, hang, gia, khong_ten}]}, lỗi). `hang` là lựa chọn đọc từ máy chủ, không tin tên
	gửi lên: tên không còn trong danh sách thì từ chối. Dòng không gửi tên thì mua của
	nhà cung cấp của nhóm, `hang` trống."""
	from vagabond import dac_diem_hang as dd
	from vagabond import ten_hang_ncc as th

	if isinstance(dong, str):
		dong = json.loads(dong or "[]")
	ra = {}
	for x in dong or []:
		ma = str((x or {}).get("ma") or "").strip()
		if not ma:
			continue
		ten, ncc = str(x.get("ten") or "").strip(), str(x.get("ncc") or "").strip() or ncc_nhom
		hang = th.tim(lua_chon.get(ma), ten, ncc, x.get("hieu")) if ten else None
		if ten and not hang:
			return None, "Tên hàng \"%s\" không còn trong danh sách của món %s. Tải lại màn rồi chọn lại." % (ten, ma)
		if not ten and x.get("moi"):
			try:
				gui = dd.doc_gui({n: ["", v] for n, v in dict(x["moi"]).items()}) or {}
			except (ValueError, TypeError) as e:
				return None, str(e) if str(e).startswith("Ô ") else "Nhãn hiệu, xuất xứ, quy cách của món %s chưa đọc được. Tải lại màn rồi ghi lại." % ma
			bo = {n: gui[n][1] if n in gui else "" for n in dd.NGUOI_GHI}
			if not bo[dd.HIEU]:
				return None, "Món %s còn trống Nhãn hiệu của hàng mới." % ma
			hang = next((o for o in lua_chon.get(ma) or [] if o.get("moi") and o["ncc"] == ncc and o["bo"] == bo), None) or {
				"ten": "", "ncc": ncc, "dvt": "", "he_so": 0.0, "gia": 0.0, "ngay": "", "moi": 1, "bo": bo, "hieu": bo[dd.HIEU]}
		sl = float(str(x.get("sl")).replace(",", "."))
		if sl > EPS and not ncc:
			return None, "Món %s chưa có nhà cung cấp. Chọn nhà cung cấp rồi chốt." % ma
		gia = None
		if x.get("gia") is not None:
			# Giá Thu mua sửa tay, theo một đơn vị kho, chưa VAT.
			try:
				gia = float(x["gia"])
			except (TypeError, ValueError):
				gia = 0.0
			if not 0 < gia < 1e12:
				return None, "Giá mua của món %s chưa đúng, gõ lại số lớn hơn 0." % ma
		ra.setdefault(ma, []).append({"sl": sl, "ncc": ncc, "hang": hang, "gia": gia, "khong_ten": 1 if x.get("khong_ten") and not hang else 0})
	return ra, ""


# ============================================================ PHẦN CHẠM HỆ


def _kiem_quyen():
	from vagabond.quyen_phan_he import chan_neu_khong_thu_mua

	chan_neu_khong_thu_mua("gom yêu cầu mua thành đơn mua")


# v1035: màn Duyệt yêu cầu mua đã gộp vào đây. Dòng duyệt ở màn cũ mà chưa ai lập đơn thì phải
# hiện lại, không thì mất hẳn; chỉ xét dòng duyệt trong chừng này ngày.
SO_NGAY_DA_DUYET = 14


def con_cho_gom(r, len_don):
	"""Lượng còn phải mua của một dòng phiếu xin, theo đơn vị kho. THUẦN.

	Lấy số đã duyệt (chưa ai duyệt thì số xin) trừ lượng đã nằm trong đơn mua, kể cả đơn nháp.
	`ordered_qty` của ERPNext ghi theo đơn vị kho, còn `qty`, `sl_duyet` theo đơn vị của dòng xin.
	Phần lẻ do làm tròn số trên đơn (dưới 0,0015 đơn vị xin) không phải hàng còn thiếu."""
	cf = flt(r.get("cf")) or 1
	so = flt(r.get("sl_duyet")) if (r.get("nguoi_duyet") or "").strip() else flt(r.get("qty"))
	con = round(so * cf - flt(len_don), 6)
	return con if con > max(EPS, 0.0015 * cf) else 0.0


def _gan_con_lai(dong, cong_ty=None):
	"""Gắn `len_don` (đã nằm trong đơn mua) và `xin` (còn phải mua), bỏ dòng đã đủ."""
	if not dong:
		return []
	tham_doc = dict({"ten": tuple(r["ten"] for r in dong)}, **({"cong_ty": cong_ty} if cong_ty is not None else {}))
	co = {x.dong: flt(x.sl) for x in frappe.db.sql("""select poi.material_request_item as dong, sum(poi.qty * poi.conversion_factor) as sl
		from `tabPurchase Order Item` poi join `tabPurchase Order` po on po.name = poi.parent
		where po.docstatus < 2 and coalesce(po.vgb_huy, 0) = 0 and poi.material_request_item in %(ten)s
		""" + (" and po.company = %(cong_ty)s " if cong_ty is not None else "") + "group by poi.material_request_item", tham_doc, as_dict=True)}
	from vagabond import gop_dong_mua

	for ten, sl in gop_dong_mua.da_dat(sorted({r["ma"] for r in dong}), cong_ty=cong_ty).items():
		co[ten] = co.get(ten, 0.0) + sl
	for r in dong:
		r["cf"] = flt(r.get("cf")) or 1
		r["len_don"] = max(flt(r.get("ordered_qty")), co.get(r["ten"], 0.0))
		r["xin"] = con_cho_gom(r, r["len_don"])
	return [r for r in dong if r["xin"] > 0]


def bo_da_dat_tay(dong, don_tay):
	"""Bỏ dòng đã duyệt mà đơn mua lập tay (không nối phiếu xin) đã lo đủ. THUẦN.

	Đơn tay chỉ tính khi cùng món, cùng kho, lập sau lúc duyệt; mỗi đơn chỉ trừ một lần, dòng
	duyệt trước trừ trước. Không đủ cho cả dòng thì vẫn hiện, để người chốt nhìn và quyết.
	dong: `xin` là phần còn lại theo đơn vị kho. don_tay: [{ma, kho, luc, sl theo đơn vị kho}]."""
	con = [dict(d, sl=flt(d.get("sl"))) for d in sorted(don_tay or [], key=lambda d: str(d["luc"]))]
	bo = set()
	for r in sorted(dong or [], key=lambda r: (str(r.get("duyet_luc")), r["ten"])):
		can = flt(r["xin"])
		hop = [d for d in con if d["ma"] == r["ma"] and (d.get("kho") or "") == (r.get("kho") or "")
			and str(d["luc"]) >= str(r.get("duyet_luc"))]
		if sum(d["sl"] for d in hop) < can - EPS:
			continue
		bo.add(r["ten"])
		for d in hop:
			lay = min(d["sl"], can)
			d["sl"] -= lay
			can -= lay
	return [r for r in dong or [] if r["ten"] not in bo]


def _da_duyet_chua_dat(ma_hang=None, cong_ty=None):
	"""Dòng đã có người duyệt, còn phần chưa nằm trong đơn mua nào (kể cả đơn nháp). Mua nhiều đợt thì phần sau vẫn hiện."""
	tu = add_days(nowdate(), -SO_NGAY_DA_DUYET)
	ts = {"tu": tu}
	if cong_ty is not None:
		ts["cong_ty"] = cong_ty
	if ma_hang:
		ts["ma"] = tuple(ma_hang)
	dong = frappe.db.sql(_COT_DONG + """
			and coalesce(mri.nguoi_duyet_dong, '') != '' and mri.duyet_luc >= %(tu)s
			and mri.sl_duyet > 0""" +
		(" and mri.item_code in %(ma)s" if ma_hang else "") + (" and mr.company = %(cong_ty)s" if cong_ty is not None else "") + _XEP_DONG, ts, as_dict=True)
	dong = _gan_con_lai(dong, cong_ty=cong_ty)
	if not dong:
		return []
	from vagabond.don_mua_cho import sql_sl_da_lo

	tham_doc = dict({"tu": tu, "ma": tuple({r.ma for r in dong})}, **({"cong_ty": cong_ty} if cong_ty is not None else {}))
	tay = frappe.db.sql("""select poi.item_code as ma, poi.warehouse as kho, po.creation as luc,
			""" + sql_sl_da_lo() + """ * poi.conversion_factor as sl
		from `tabPurchase Order Item` poi join `tabPurchase Order` po on po.name = poi.parent
		where po.docstatus < 2 and coalesce(po.vgb_huy, 0) = 0 and coalesce(poi.material_request_item, '') = ''
			and coalesce(poi.vgb_gop_phieu, '') = ''
			and po.creation >= %(tu)s and poi.item_code in %(ma)s""" + (" and po.company = %(cong_ty)s" if cong_ty is not None else ""), tham_doc, as_dict=True)
	return bo_da_dat_tay(dong, tay)


# Lượng quyết định còn hay hết, không phải trạng thái phiếu: phiếu đặt một phần mà hàng đã về thì
# ERPNext ghi "Partially Received", duyệt thêm quá số xin thì ghi "Ordered", cả hai vẫn còn phần phải mua.
_PHIEU_SONG = "mr.material_request_type = 'Purchase' and mr.docstatus = 1 and mr.status not in ('Stopped', 'Cancelled')"
_COT_DONG = """
		select mri.name as ten, mri.parent as phieu, mri.item_code as ma, mri.item_name as ten_mon,
			mri.qty, mri.ordered_qty, mri.conversion_factor as cf, mri.uom, mri.stock_uom as dvt,
			mri.warehouse as kho, mri.schedule_date as ngay, mr.company as cong_ty, mr.creation as tao,
			(select u.full_name from `tabUser` u where u.name = mr.owner) as nguoi,
			mr.bo_phan_yeu_cau as bo_phan, mr.vgb_may_soan as may, mri.nguoi_duyet_dong as nguoi_duyet, mri.duyet_luc, mri.sl_duyet
		from `tabMaterial Request Item` mri
		join `tabMaterial Request` mr on mr.name = mri.parent
		where """ + _PHIEU_SONG
_XEP_DONG = " order by mri.schedule_date asc, mri.parent asc, mri.idx asc"


def dong_cho_gom(ma_hang=None, cong_ty=None):
	"""Dòng yêu cầu mua đã gửi, còn phần chưa lên đơn mua. Số quy về đơn vị kho."""
	dk, ts = "", {}
	if ma_hang:
		dk = " and mri.item_code in %(ma)s"
		ts["ma"] = tuple(ma_hang)
	if cong_ty is not None:
		dk += " and mr.company = %(cong_ty)s"
		ts["cong_ty"] = cong_ty
	rows = _gan_con_lai(frappe.db.sql(_COT_DONG + """
			and coalesce(mri.nguoi_duyet_dong, '') = ''
			and mri.stock_qty > mri.ordered_qty""" + dk + _XEP_DONG, ts, as_dict=True), cong_ty=cong_ty)
	return xep_dong(rows + _da_duyet_chua_dat(ma_hang, cong_ty=cong_ty))


def _ncc_cua(cac_ma, cong_ty=None):
	if not cac_ma:
		return {}, {}
	loc_doc = {"parent": ["in", cac_ma], "parenttype": "Item", **({"company": cong_ty} if cong_ty is not None else {})}
	mac = {r.parent: r.default_supplier for r in frappe.get_all("Item Default",
		filters=loc_doc, fields=["parent", "default_supplier"],
		limit_page_length=0) if r.get("default_supplier")}
	cung = {}
	for r in frappe.get_all("Item Supplier", filters={"parent": ["in", cac_ma], "parenttype": "Item"},
			fields=["parent", "supplier", "idx"], order_by="idx asc", limit_page_length=0):
		cung.setdefault(r.parent, r.supplier)
	# v1021: mã chung chưa có đơn nào thì theo nhà bán các mã theo hãng đã gom vào nó.
	from vagabond.hang_duoc_mua import ma_con_cua

	con = ma_con_cua(cac_ma)
	cuoi = {}
	tham_doc = dict({"ma": tuple(sorted(set(cac_ma) | set(con)))}, **({"cong_ty": cong_ty} if cong_ty is not None else {}))
	for r in frappe.db.sql("""select poi.item_code as ma, po.supplier as ncc
			from `tabPurchase Order Item` poi join `tabPurchase Order` po on po.name = poi.parent
			where po.docstatus = 1 and poi.item_code in %(ma)s
			""" + (" and po.company = %(cong_ty)s " if cong_ty is not None else "") + "order by po.transaction_date desc, po.creation desc", tham_doc, as_dict=True):
		cuoi.setdefault(r.ma, r.ncc)
		if r.ma in con:
			cuoi.setdefault(con[r.ma], r.ncc)
	ncc = {m: chon_ncc(m, mac, cung, cuoi) for m in cac_ma}
	ten = {s.name: s.supplier_name for s in frappe.get_all("Supplier",
		filters={"name": ["in", sorted({v for v in ncc.values() if v})]}, fields=["name", "supplier_name"],
		limit_page_length=0)} if any(ncc.values()) else {}
	return ncc, ten


def _gia_anh(cac_ma):
	"""Giá một đơn vị kho và ảnh của từng món.

	#825: giá lấy từ gia_mua.gia_kho, đúng bảng giá mà đơn mua của ERPNext đọc
	(Bảng giá nhập, ghi theo hoá đơn mua), rồi mới tới giá mua lần cuối. Bản cũ
	đọc thẳng Item.last_purchase_rate (giá của đơn mua gần nhất, kể cả đơn gõ
	nhầm), nên cùng một món Gom yêu cầu mua, Kế hoạch mua hàng và Bảng giá mua
	hiện ba giá khác nhau."""
	if not cac_ma:
		return {}, {}
	from vagabond import gia_mua

	gia, anh = {}, {}
	g = gia_mua.gia_kho(cac_ma)
	for i in frappe.get_all("Item", filters={"name": ["in", cac_ma]}, fields=["name", "image"],
			limit_page_length=0):
		gia[i.name] = flt((g.get(i.name) or {}).get("gia"))
		anh[i.name] = i.get("image") or ""
	return gia, anh


def _thue(cac_ma):
	if not cac_ma:
		return {}
	mau = {}
	for r in frappe.get_all("Item Tax", filters={"parent": ["in", cac_ma], "parenttype": "Item"},
			fields=["parent", "item_tax_template", "idx"], order_by="idx asc", limit_page_length=0):
		if r.get("item_tax_template"):
			mau.setdefault(r.parent, r.item_tax_template)
	if not mau:
		return {}
	ct = {}
	for r in frappe.get_all("Item Tax Template Detail", filters={"parent": ["in", sorted(set(mau.values()))],
			"parenttype": "Item Tax Template"}, fields=["parent", "tax_type", "tax_rate"], limit_page_length=0):
		ct.setdefault(r.parent, []).append((r.tax_type, r.tax_rate))
	return thue_cua_mon(mau, ct)


@frappe.whitelist()
def ds():
	"""Màn Gom yêu cầu mua: nhóm theo nhà cung cấp, mỗi nhóm cộng theo món."""
	from vagabond import duyet_ycmh as dy

	from vagabond.quyen_vao import kiem_doc_o

	kiem_doc_o("GOMMUA", _kiem_quyen)
	cong_ty = _cong_ty_doc_them()
	if cong_ty is not None:
		return _ds_doc_them(cong_ty)
	dong = dong_cho_gom()
	cac_ma = sorted({d["ma"] for d in dong})
	ncc, ten = _ncc_cua(cac_ma)
	gia, anh = _gia_anh(cac_ma)
	bc = {}
	try:
		# Codex #553 vòng 4: chip "Kho tổng" phải đếm đúng Kho tổng 307, không
		# cộng tồn bếp (hàng ở bếp không kéo ngược về kho tổng để bớt mua).
		from vagabond.kho_san_xuat import KHO_GOC

		bc = dy.boi_canh_hang(cac_ma, kho=KHO_GOC) if cac_ma else {}
	except Exception:
		frappe.log_error(frappe.get_traceback(), "gom_mua: bối cảnh hàng")
	thue = {}
	try:
		thue = _thue(cac_ma)
	except Exception:
		frappe.log_error(frappe.get_traceback(), "gom_mua: thuế của món")
	nhom = gom(dong, ncc, bc, gia, anh, ten, thue)
	from vagabond.thue_ban_ra import han_8

	doi_thue_theo_ngay(nhom, nowdate(), han_8())
	# v930: món còn đơn cũ quá hẹn chưa giao thì hiện ngay trên thẻ món, kèm hai nút
	# Huỷ phần chưa giao, Hẹn lại ngày giao. Chỉ nhắc, vẫn chốt được (anh Việt 21/12 tối).
	try:
		from vagabond import don_mua_cho

		cu = don_mua_cho.don_mo_theo_mon(cac_ma) if cac_ma else {}
		for g in nhom:
			for m in g["mon"]:
				# Một nguồn với lời nhắc lúc ghi sổ đơn mua: đơn kho đang nhận không nhắc (Codex #912).
				m["don_qua_hen"] = don_mua_cho.don_chan(cu, [m["ma"]])
	except Exception:
		frappe.log_error(frappe.get_traceback(), "gom_mua: đơn cũ quá hẹn")
	# v1143: phiếu xin ghi 3 ML trong khi món mua theo Chai 900 ML thì nhắc trên thẻ món.
	try:
		from vagabond import don_vi_mua

		dv = don_vi_mua.cua_mon(cac_ma)
		don_vi_mua.gan_nhac(nhom, dong, dv)
		for g in nhom:
			for m in g["mon"]:
				# Sửa giá mua gõ theo đơn vị này (Kg, Thùng), không gõ giá một gram.
				m["dv_gia"] = dv.get(m["ma"])
	except Exception:
		frappe.log_error(frappe.get_traceback(), "gom_mua: đơn vị mua")
	# v991: tên hàng từng nhà cung cấp của món (hãng, quy cách, giá), điền sẵn lần mua gần nhất.
	try:
		_gan_ten_hang(nhom, cac_ma)
	except Exception:
		frappe.log_error(frappe.get_traceback(), "gom_mua: tên hàng nhà cung cấp")
	# v1013: bộ hộp, hạn đặt, lời dặn, vướng Kho từng báo với nhà cung cấp.
	bb = None
	try:
		from vagabond import bao_bi

		bb = bao_bi.gan_gom(nhom)
	except Exception:
		frappe.log_error(frappe.get_traceback(), "gom_mua: thông tin mua bao bì")
	du_tru = None
	try:
		du_tru = _du_tru()
	except Exception:
		frappe.log_error(frappe.get_traceback(), "gom_mua: tồn tối thiểu")
	return {"nhom": nhom, "bao_bi": bb, "du_tru": du_tru, "tu_choi": da_tu_choi(), "so_dong": len(dong), "so_mon": len(cac_ma),
		"so_phieu": len({d["phieu"] for d in dong})}


def _gan_ten_hang(nhom, cac_ma):
	"""Gắn `hang` (các lựa chọn) và `hang_chon` (vị trí điền sẵn, -1 là chưa có) vào từng món."""
	from vagabond import hang_duoc_mua as hdm
	from vagabond import ten_hang_ncc as th

	lc = th.lua_chon(cac_ma)
	cac_ncc = sorted({o["ncc"] for ds_ in lc.values() for o in ds_})
	ten = {s.name: s.supplier_name for s in frappe.get_all("Supplier", filters={"name": ["in", cac_ncc]},
		fields=["name", "supplier_name"], limit_page_length=0)} if cac_ncc else {}
	for g in nhom:
		hdm.gan(g["mon"])
		for m in g["mon"]:
			ds_ = lc.get(m["ma"]) or []
			chon = th.mac_dinh(ds_, g["ncc"])
			m["gia"] = th.gia_mot_don_vi_kho(None, ds_, m["gia"])
			m["hang"] = [dict(o, ten_ncc=ten.get(o["ncc"]) or o["ncc"],
				gia=th.gia_mot_don_vi_kho(o, ds_, m["gia"]),
				da_chot=hdm.da_chot(o["ten"] or o.get("hieu"), m.get("hang_duoc_mua"))) for o in ds_]
			m["hang_chon"] = next((i for i, o in enumerate(ds_) if o is chon), -1)
		g["tien"] = round(sum(m["mua"] * _gia_hien(m) for m in g["mon"]))
		g["tien_thue"] = round(sum(m["mua"] * _gia_hien(m) * flt(m.get("thue")) / 100 for m in g["mon"]))
	try:
		from vagabond import dac_diem_hang

		dac_diem_hang.gan_lua_chon([m for g in nhom for m in g["mon"]])
	except Exception:
		frappe.log_error(frappe.get_traceback(), "gom_mua: nhãn hiệu, quy cách")


def _gia_hien(m):
	return flt(m["hang"][m["hang_chon"]]["gia"]) if m.get("hang_chon", -1) >= 0 else flt(m.get("gia"))


def _dau_duyet(nguoi, luc):
	"""Dấu nhận ra lần duyệt của một dòng: rỗng khi chưa ai duyệt. THUẦN."""
	nguoi = str(nguoi or "").strip()
	return "%s|%s" % (nguoi, str(luc or "")[:19]) if nguoi else ""


def _ghi_duyet(dong_theo_phieu, nguoi, luc, ly_do_0, da_duyet=None, len_don=None, doi_dvt=None):
	"""Ghi phần duyệt lên từng phiếu xin, dùng đúng luật soát của màn Duyệt.

	Số chốt là phần mua THÊM, nên số duyệt của dòng là lượng đã nằm trong đơn mua cộng số chốt.
	len_don: {tên dòng: lượng đã nằm trong đơn mua lúc đọc danh sách, theo đơn vị kho}.
	doi_dvt: {tên dòng: đơn vị mua} của dòng Thu mua đã xác nhận bộ phận gõ sai đơn vị: 3 ML sửa
	thành 3 Chai ngay trên phiếu xin, giữ con số. Không sửa thì ERPNext chặn đơn mua 2.700 ML vì vượt
	số xin 3 ML và đơn kẹt ở dạng nháp."""
	from vagabond import duyet_ycmh as dy

	for phieu, chia in dong_theo_phieu.items():
		d = frappe.get_doc("Material Request", phieu, for_update=True)
		vet, doi = [], []
		for r in d.items:
			if r.name not in chia:
				continue
			# Phiếu đã khoá: dấu duyệt phải đúng như lúc đọc danh sách, khác là người khác vừa chốt.
			if _dau_duyet(r.get("nguoi_duyet_dong"), r.get("duyet_luc")) != (da_duyet or {}).get(r.name, ""):
				frappe.throw("Dòng %s của phiếu %s vừa được người khác duyệt. Tải lại màn rồi chốt lại."
					% (r.item_name or r.item_code, phieu))
			da_len = flt((len_don or {}).get(r.name))
			if flt(r.ordered_qty) > da_len + EPS:
				frappe.throw("Dòng %s của phiếu %s vừa lên thêm đơn mua. Tải lại màn rồi chốt lại."
					% (r.item_name or r.item_code, phieu))
			y = (doi_dvt or {}).get(r.name)
			if y and flt(chia[r.name]) > EPS:
				doi.append(r.name)
				vet.append("%s sửa đơn vị %s %s thành %s %s" % (r.item_name or r.item_code, dy._so(r.qty), r.uom, dy._so(r.qty), y["dvt"]))
				# Dòng phiếu đã gửi không cho sửa đơn vị qua save(), nên ghi thẳng dòng đang khoá.
				r.db_set({"uom": y["dvt"], "conversion_factor": y["he_so"], "stock_qty": flt(r.qty) * flt(y["he_so"])}, update_modified=False)
			cf = flt(r.conversion_factor) or 1
			sl_duyet = round((da_len + flt(chia[r.name])) / cf, 6)
			# Bỏ phần còn lại của dòng đã mua một đợt cũng phải để lại lý do cho người xin.
			ly = ly_do_0 if flt(chia[r.name]) <= EPS else ""
			loi, _ = dy.soat_so_duyet(sl_duyet, r.qty, round(da_len / cf, 6), ly, r.item_name or r.item_code)
			if loi:
				frappe.throw("<br>".join(loi))
			r.sl_duyet = sl_duyet
			r.ly_do_duyet = ly or None
			r.nguoi_duyet_dong = nguoi
			r.duyet_luc = luc
			if sl_duyet <= EPS:
				r.trang_thai_cung_ung = dy.TT_TU_CHOI
			vet.append("%s xin %s, duyệt %s" % (r.item_name or r.item_code, dy._so(r.qty), dy._so(sl_duyet)))
		d.flags.ignore_permissions = True
		d.save()
		if doi:
			d.update_requested_qty(doi)
		if vet:
			dy._ghi_vet(phieu, "Gom yêu cầu mua: " + "; ".join(vet))


def _lap_don(ncc, dong, chia, phan=None, lua_chon=None, dan=None, khong_ten=()):
	"""Đơn mua cho một nhà cung cấp, mỗi dòng nối về đúng dòng phiếu xin. Hai phiếu xin cùng món, cùng kho,
	cùng giá thì chung một dòng (gop_dong_mua.py).

	phan: [(tên dòng phiếu xin, lựa chọn tên hàng hoặc None, lượng theo đơn vị kho, giá Thu mua
	sửa tay theo đơn vị kho hoặc None)] của riêng nhà này. Không truyền thì lập theo `chia`, không ghi tên hàng.
	dan: {mã: (lời dặn, bộ phận nhận)} thu mua đã xem trên màn; mã không có thì hook điền.
	khong_ten: các món Thu mua chọn Không ghi tên hàng."""
	from vagabond import bao_bi, don_vi_mua, gop_dong_mua
	from vagabond import dac_diem_hang as dd
	from vagabond import ten_hang_ncc as th

	po = frappe.new_doc("Purchase Order")
	po.supplier = ncc
	po.flags.vgb_dan_xong = tuple(dan or ())
	po.flags.vgb_khong_ten = tuple(khong_ten or ())
	po.company = dong[0].get("cong_ty")
	po.transaction_date = getdate(nowdate())
	if phan is None:
		phan = [(d["ten"], None, flt(chia.get(d["ten"])), None) for d in dong]
	theo_ten = {d["ten"]: d for d in dong}
	co_mat = {x[0] for x in phan}
	ngay = [getdate(d["ngay"]) for d in dong if d.get("ngay") and d["ten"] in co_mat]
	po.schedule_date = max(min(ngay), getdate(nowdate())) if ngay else getdate(nowdate())
	gia, _ = _gia_anh(sorted({d["ma"] for d in dong}))
	dv_mua = don_vi_mua.cua_mon({d["ma"] for d in dong})
	cac_dong = []
	for ten, hang, sl_kho, gia_tay in phan:
		if flt(sl_kho) <= EPS:
			continue
		d = theo_ten[ten]
		dvt, cf = don_vi_mua.dvt_dat(sl_kho, d.get("uom") or d.get("dvt"), d.get("cf"), dv_mua.get(d["ma"]))
		sl, dvt, cf = th.don_vi_dat(sl_kho, hang, dvt, cf, d.get("dvt"))
		dong_po = {"item_code": d["ma"], "qty": sl, "uom": dvt,
			"stock_uom": d.get("dvt"), "conversion_factor": cf, "warehouse": d.get("kho"),
			"schedule_date": max(getdate(d["ngay"]), po.schedule_date) if d.get("ngay") else po.schedule_date,
			"material_request": d["phieu"], "material_request_item": d["ten"]}
		# Nhãn hiệu gắn TRƯỚC khi gộp: hai nhãn hiệu cùng tên, cùng giá phải ra hai dòng.
		if hang and hang.get("moi"):
			dong_po[dd.O] = dd.viet(list(hang["bo"].items()))
		elif hang:
			dong_po[th.O_HANG] = hang["ten"]
			if hang.get("hieu") is not None:
				dong_po[dd.O] = dd.tinh([dict(dd.cua_dong(dong_po, ncc), ten_mon=d.get("ten_mon"), hieu=hang["hieu"])])[0]
		if d["ma"] in (dan or {}):
			dong_po[bao_bi.O_DAN], dong_po[bao_bi.O_GIAO] = dan[d["ma"]]
		g = gia_tay if gia_tay is not None else th.gia_mot_don_vi_kho(hang, (lua_chon or {}).get(d["ma"]), gia.get(d["ma"]))
		if g:
			dong_po["rate"] = round(g * cf, 4)
		cac_dong.append(dong_po)
	for dong_po in gop_dong_mua.gop(cac_dong):
		po.append("items", dong_po)
	return po


def loc_ncc(ds, tu_khoa=""):
	"""THUẦN: lọc danh mục nhà cung cấp cho ô chọn (Codex 549, AGENTS.md QT-31).

	Gõ không dấu vẫn ra ("nguyen bao" khớp "Nguyễn Bảo"), khớp cả mã danh mục
	và mã số thuế. Nhà chưa có tên thì hiện mã để vẫn chọn được."""
	from vagabond.duong_app import khong_dau

	tu = khong_dau(tu_khoa or "").lower().split()
	ra = []
	for x in ds or []:
		ten = (x.get("supplier_name") or "").strip() or x.get("name")
		chu = khong_dau(" ".join([x.get("name") or "", ten, x.get("tax_id") or ""])).lower()
		if all(t in chu for t in tu):
			ra.append({"ncc": x.get("name"), "ten": ten, "mst": x.get("tax_id") or ""})
	return ra


@frappe.whitelist()
def tim_ncc(tu_khoa=""):
	"""Danh mục nhà cung cấp đang dùng cho ô chọn khi chốt nhóm chưa có nhà cung cấp."""
	from vagabond.quyen_vao import kiem_doc_o

	kiem_doc_o("GOMMUA", lambda: None)
	_kiem_quyen()
	ds = frappe.get_all("Supplier", filters={"disabled": 0}, fields=["name", "supplier_name", "tax_id"],
		order_by="supplier_name asc", limit_page_length=0)
	return {"ds": loc_ncc(ds, tu_khoa)}


@frappe.whitelist(methods=["POST"])
def chot(ncc, dong, ncc_chon=None, cho=None):
	"""Chốt một nhóm: ghi phần duyệt lên phiếu xin rồi lập đơn mua cho nhà cung cấp.

	Mỗi kho nhận một đơn riêng: bản in chỉ ghi một địa chỉ Giao tới, gộp hai kho vào một
	đơn thì nhà cung cấp giao hết về một chỗ (Thu mua báo 28/12/2026).

	Đọc lại dòng phiếu xin NGAY LÚC CHỐT, không tin danh sách máy khách gửi
	lên: giữa lúc mở màn và lúc bấm, phiếu có thể đã được người khác duyệt.
	`cho` là số chờ mua của từng dòng lúc mở màn, xem `dung_man`.
	Mọi thứ trong một giao dịch: lập đơn hỏng thì phần duyệt cũng lùi."""
	_kiem_quyen()
	so, loi = doc_dong_chot(dong)
	if loi:
		frappe.throw(loi)
	goc = json.loads(dong or "[]") if isinstance(dong, str) else dong
	ncc = (ncc or "").strip()
	ncc_that = (ncc_chon or "").strip() or ncc
	from vagabond import ten_hang_ncc

	# Món không ghi tên hàng cũng cần danh sách này: giá chung có thể là giá của hạng khác. Chỉ khi có
	# tên gửi lên thì đọc hỏng mới dừng chốt, vì không đối chiếu được tên.
	try:
		lua_chon = ten_hang_ncc.lua_chon(sorted(so))
	except Exception:
		if any(str((x or {}).get("ten") or "").strip() for x in goc or []):
			raise
		frappe.log_error(frappe.get_traceback(), "gom_mua: tên hàng nhà cung cấp")
		lua_chon = {}
	phan_mon, loi = doc_phan_chot(goc, lua_chon, ncc_that)
	if loi:
		frappe.throw(loi)
	from vagabond import bao_bi

	dan, loi = bao_bi.doc_dan(goc, bao_bi._ma_bo_phan(), ncc_that)
	if loi:
		frappe.throw(loi)
	cac_ncc = sorted({p["ncc"] for ds_ in phan_mon.values() for p in ds_ if p["sl"] > EPS})
	for n in cac_ncc or [ncc_that]:
		if n and not frappe.db.exists("Supplier", n):
			frappe.throw("Không tìm thấy nhà cung cấp %s trong danh mục." % n)

	dong_all, loi = dung_man(dong_cho_gom(sorted(so)), cho)
	if loi:
		frappe.throw(loi)
	cac_ma = sorted({d["ma"] for d in dong_all})
	ncc_cua, _ = _ncc_cua(cac_ma)
	dong = [d for d in dong_all if (ncc_cua.get(d["ma"]) or CHUA_CO_NCC) == ncc]
	thieu = sorted(set(so) - {d["ma"] for d in dong})
	if thieu:
		frappe.throw("Món %s không còn dòng chờ gom ở nhóm này (có thể vừa được duyệt). Tải lại màn rồi chốt lại."
			% ", ".join(thieu))

	# v1143: món Thu mua đã bấm tính lại đơn vị thì chia theo số đúng của TỪNG phiếu, không dồn phần
	# tăng vào phiếu cuối (3 ML về kho A, 3 Chai về kho B: mỗi kho phải nhận 3 Chai). Máy chủ tự tính lại.
	# `theo_dvt` là quy cách người bấm đã xem: khác bây giờ thì không sửa phiếu xin theo số chưa ai xác nhận.
	tinh_lai = {str(x.get("ma") or "").strip(): x["theo_dvt"] for x in goc or [] if (x or {}).get("theo_dvt")}
	dung, doi_dvt = {}, {}
	if tinh_lai:
		from vagabond import don_vi_mua

		goi_y = don_vi_mua.cua_mon(tinh_lai)
		doi = [ma for ma, xem in tinh_lai.items() if not don_vi_mua.cung_quy_cach(xem, goi_y.get(ma))]
		if doi:
			frappe.throw("Đơn vị mua của %s vừa đổi. Tải lại màn, xem lại số rồi chốt lại."
				% ", ".join(sorted({d.get("ten_mon") or d["ma"] for d in dong if d["ma"] in doi})))
		dung = {d["ten"]: don_vi_mua.so_dung(d, goi_y.get(d["ma"])) for d in dong if d["ma"] in tinh_lai}
		doi_dvt = {d["ten"]: goi_y[d["ma"]] for d in dong if dung.get(d["ten"]) is not None}
		for d in dong:
			if d["ten"] in doi_dvt:
				d.update(uom=doi_dvt[d["ten"]]["dvt"], cf=doi_dvt[d["ten"]]["he_so"])

	chia = {}
	theo_phieu = {}
	for ma, sl in so.items():
		cac = [d for d in dong if d["ma"] == ma]
		phan = chia_so([{"ten": d["ten"], "xin": d["xin"] if dung.get(d["ten"]) is None else dung[d["ten"]]} for d in cac], sl)
		chia.update(phan)
		for d in cac:
			theo_phieu.setdefault(d["phieu"], {})[d["ten"]] = phan.get(d["ten"], 0)

	# Rải từng hãng lên các dòng phiếu xin, rồi tách theo nhà cung cấp và kho nhận.
	from vagabond.ten_hang_ncc import cat_phan

	kho_cua = {d["ten"]: d.get("kho") or "" for d in dong}
	theo_don = {}
	for ma, ds_ in phan_mon.items():
		cac = [(d["ten"], chia.get(d["ten"])) for d in dong if d["ma"] == ma]
		for ten, i, sl in cat_phan(cac, [(i, p["sl"]) for i, p in enumerate(ds_)]):
			theo_don.setdefault((ds_[i]["ncc"], kho_cua[ten]), []).append((ten, ds_[i]["hang"], sl, ds_[i]["gia"]))

	nguoi, luc = frappe.session.user, now_datetime()
	da_duyet = {d["ten"]: _dau_duyet(d.get("nguoi_duyet"), d.get("duyet_luc")) for d in dong}
	len_don = {d["ten"]: flt(d.get("len_don")) for d in dong}
	ly_do_0 = "Thu mua gom đơn %s: chưa mua đợt này" % getdate(nowdate()).strftime("%d/%m")
	cac_po = []
	frappe.db.savepoint("gom_mua_chot")
	try:
		_ghi_duyet(theo_phieu, nguoi, luc, ly_do_0, da_duyet, len_don, doi_dvt)
		if not theo_don:
			frappe.db.commit()
			return {"ok": 1, "don": "", "cac_don": [], "ghi_chu": "Đã ghi: mọi món nhóm này để 0, không lập đơn mua."}
		# Nhà cung cấp của nhóm đứng trước, màn mở đơn đó sau khi chốt.
		for n, kho in sorted(theo_don, key=lambda x: (x[0] != ncc_that, x)):
			po = _lap_don(n, dong, chia, theo_don[(n, kho)], lua_chon,
				{ma: v for (nha, ma), v in dan.items() if nha == n},
				[ma for ma, ds_ in phan_mon.items() if any(p["khong_ten"] and p["ncc"] == n for p in ds_)])
			po.flags.ignore_permissions = True
			po.insert()
			cac_po.append(po)
	except Exception:
		frappe.db.rollback(save_point="gom_mua_chot")
		raise
	frappe.db.commit()
	# Ghi sổ đơn là bước riêng: thiếu giá hay ngày thì đơn còn NHÁP, phần
	# duyệt và đơn nháp vẫn giữ, thu mua mở đơn sửa rồi xác nhận.
	xong, nhap = [], []
	for po in cac_po:
		frappe.db.savepoint("gom_mua_ghi_so")
		try:
			po.submit()
			frappe.db.commit()
			kho = ten_ngan_kho(po.items[0].get("warehouse"))
			xong.append("%s cho %s%s, %d dòng" % (po.name, po.supplier, ", giao " + kho if kho else "", len(po.items)))
		except Exception as e:
			frappe.db.rollback(save_point="gom_mua_ghi_so")
			frappe.db.commit()
			nhap.append("Đã lập đơn mua %s ở dạng NHÁP, chưa xác nhận được: %s"
				% (po.name, frappe.utils.strip_html(str(e))[:300]))
	cau = []
	if xong:
		cau.append("Đã lập và xác nhận đơn mua %s. Gửi đơn cho nhà cung cấp ở màn Đơn mua hàng." % "; ".join(xong))
	return {"ok": 1, "don": cac_po[0].name, "cac_don": [p.name for p in cac_po], "da_xac_nhan": 0 if nhap else 1,
		"ghi_chu": " ".join(cau + nhap)}


@frappe.whitelist(methods=["POST"])
def tu_choi(ma, ly_do, dong=None, cho=None):
	"""Từ chối một món (mọi phiếu xin của món đó), hoặc một dòng phiếu xin.

	v1035: thay nút Từ chối của màn Duyệt yêu cầu mua cũ. Không sửa số bộ phận xin, không
	xoá dòng; lý do hiện trên phiếu của người xin."""
	from vagabond.duyet_ycmh import _so

	_kiem_quyen()
	ly = " ".join(str(ly_do or "").split())[:200]
	if not ly:
		frappe.throw("Chọn hoặc gõ lý do từ chối, để người xin biết.")
	cac, loi = dung_man([d for d in dong_cho_gom([ma]) if not dong or d["ten"] == dong], cho)
	if loi:
		frappe.throw(loi)
	theo, dau = {}, {}
	for d in cac:
		theo.setdefault(d["phieu"], {})[d["ten"]] = 0
		dau[d["ten"]] = _dau_duyet(d.get("nguoi_duyet"), d.get("duyet_luc"))
	_ghi_duyet(theo, frappe.session.user, now_datetime(), ly, dau, {d["ten"]: flt(d.get("len_don")) for d in cac})
	frappe.db.commit()
	return {"ok": 1, "so_dong": len(cac), "xin": _so(sum(d["xin"] for d in cac)), "dvt": cac[0].get("dvt") or ""}


@frappe.whitelist(methods=["POST"])
def lay_phieu_moi(ma, cho):
	"""Món được xin hai lần về cùng một kho: giữ phiếu lập sau cùng, các phiếu trước ghi từ chối kèm lý do.

	`cho`: số chờ mua của ĐÚNG các dòng trong khung nhắc người bấm đang nhìn (xem `dung_man`). Phiếu nào là
	phiếu mới do máy chủ tự xác định. Khoá phiếu giữ lại rồi mới ghi, để không từ chối phiếu cũ trong khi
	phiếu mới vừa bị người khác huỷ hay mua mất."""
	_kiem_quyen()
	cac, loi = dung_man(dong_cho_gom([ma]), cho)
	if loi:
		frappe.throw(loi)
	nhom = xin_trung(cac).get(ma) or []
	if len(nhom) != 1 or len(nhom[0]) != len(cac):
		frappe.throw("Các phiếu xin món này vừa đổi. Tải lại màn rồi chọn lại.")
	moi = nhom[0][-1]["phieu"]
	bo = [d for d in nhom[0] if d["phieu"] != moi]
	giu = frappe.get_doc("Material Request", moi, for_update=True)
	con = {r.name: r for r in giu.items}
	for d in nhom[0]:
		if d["phieu"] != moi:
			continue
		r = con.get(d["ten"])
		if giu.docstatus != 1 or giu.status == "Stopped" or not r or flt(r.ordered_qty) > flt(d.get("len_don")) + EPS \
				or _dau_duyet(r.get("nguoi_duyet_dong"), r.get("duyet_luc")) != _dau_duyet(d.get("nguoi_duyet"), d.get("duyet_luc")):
			frappe.throw("Phiếu %s vừa có người xử lý. Tải lại màn rồi chọn lại." % moi)
	theo = {}
	for d in bo:
		theo.setdefault(d["phieu"], {})[d["ten"]] = 0
	_ghi_duyet(theo, frappe.session.user, now_datetime(), "Trùng với phiếu %s xin sau" % moi,
		{d["ten"]: _dau_duyet(d.get("nguoi_duyet"), d.get("duyet_luc")) for d in bo}, {d["ten"]: flt(d.get("len_don")) for d in bo})
	frappe.db.commit()
	return {"ok": 1, "giu": moi, "bo": sorted(theo)}


SO_NGAY_XEM_TU_CHOI = 3


def da_tu_choi():
	"""Dòng vừa bị từ chối mấy ngày qua, để bấm nhầm thì trả lại được."""
	return [{"dong": r.ten, "phieu": r.phieu, "ma": r.ma, "ten": r.ten_mon or r.ma, "xin": flt(r.qty) * (flt(r.cf) or 1), "dvt": r.dvt or "",
		"bo_phan": r.bo_phan or "", "ly_do": r.ly_do or ""} for r in frappe.db.sql("""
		select mri.name as ten, mri.parent as phieu, mri.item_code as ma, mri.item_name as ten_mon, mri.qty,
			mri.conversion_factor as cf, mri.stock_uom as dvt, mri.ly_do_duyet as ly_do, mr.bo_phan_yeu_cau as bo_phan
		from `tabMaterial Request Item` mri join `tabMaterial Request` mr on mr.name = mri.parent
		where """ + _PHIEU_SONG + """
			and coalesce(mri.nguoi_duyet_dong, '') != '' and coalesce(mri.sl_duyet, 0) <= %(eps)s and mri.ordered_qty = 0
			and mri.duyet_luc >= %(tu)s
		order by mri.duyet_luc desc limit 50""", {"eps": EPS, "tu": add_days(nowdate(), -SO_NGAY_XEM_TU_CHOI)}, as_dict=True)]


def _du_tru():
	"""Tình hình trữ hàng của Kho tổng cho đầu màn: giá trị tồn, trần, món hoãn. Việc tắt thì None."""
	from vagabond import ton_toi_thieu, viec_tu_dong

	c = viec_tu_dong.cau_hinh().get("ycmh_tu_dong") or {}
	if not c.get("bat"):
		return None
	k = ton_toi_thieu.tinh(c.get("nguong"), c.get("du"), c.get("tran_tien"))
	return {"gia_tri": k["gia_tri"], "tran": k["tran"], "hoan": [{"ma": m["ma"], "ten": m["ten"], "con_ngay": m["con_ngay"],
		"tien": m["tien"]} for m in k["hoan"]]}


def dem_cho_gom():
	"""Số món, số phiếu đang chờ gom (cho Việc cần làm và nhịp nhắc)."""
	dong = dong_cho_gom()
	return len({d["ma"] for d in dong}), len({d["phieu"] for d in dong})


def _cong_ty_doc_them():
	from vagabond.quyen_phan_he import duoc_thu_mua
	if duoc_thu_mua():
		return None
	from vagabond.ncc import _cong_ty_doc
	return _cong_ty_doc()


def _ds_doc_them(cong_ty):
	"""Chỉ số lượng phiếu thuộc công ty, không nạp giá, công nợ hoặc lời dặn."""
	dong = dong_cho_gom(cong_ty=cong_ty)
	cac_ma = sorted({d["ma"] for d in dong})
	ncc, ten = _ncc_cua(cac_ma, cong_ty=cong_ty)
	nhom = gom(dong, ncc, ten_ncc=ten)
	for g in nhom:
		g["tien"] = g["tien_thue"] = None
		for m in g["mon"]:
			m["gia"] = m["thue"] = m["ton"] = m["cho_ve"] = None
			for p in m["phieu"]:
				p["nguoi"] = ""
	return {"chi_doc": 1, "nhom": nhom, "bao_bi": None, "du_tru": None, "tu_choi": [],
			"so_dong": len(dong), "so_mon": len(cac_ma), "so_phieu": len({d["phieu"] for d in dong})}
