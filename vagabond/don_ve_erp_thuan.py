# -*- coding: utf-8 -*-
"""v964 Mọi đơn thành đơn đặt trước ERP: phần THUẦN. Đọc don_ve_erp.py để biết luồng."""

import hashlib
import json

# Trạng thái đơn Pancake.
TT_MOI = 0
# Đã giao, đã thu tiền, đang hoàn, đã hoàn, hoàn một phần: đơn đã qua khâu làm bánh, đóng phiếu đặt.
TT_XONG = (3, 4, 5, 15, 16)

YC_CHUA, YC_MOT_PHAN, YC_DU, YC_DOI = "chua", "mot_phan", "du", "doi"
YC_NHAN = {YC_CHUA: "Chưa lên YCSX", YC_MOT_PHAN: "Lên một phần", YC_DU: "Đã lên YCSX", YC_DOI: "Đổi sau YCSX"}


def viec_can_lam(tt, co_phieu, huy):
	"""Việc cần làm với phiếu đặt ERP của một đơn Pancake: huy, dong, bo_qua, ghi."""
	if huy:
		return "huy" if co_phieu else "bo_qua"
	if int(tt or 0) in TT_XONG:
		return "dong" if co_phieu else "bo_qua"
	return "ghi"


def chu_ky(rows, giam, ngay, khach):
	"""Dấu nhận ra đơn có đổi phần phải lập lại phiếu: món, số lượng, giá, giảm giá, ngày, khách."""
	goc = [[str(r.get("item_code")), float(r.get("qty") or 0), round(float(r.get("rate") or 0), 2)] for r in rows or []]
	s = json.dumps([goc, round(float(giam or 0), 2), str(ngay)[:10], str(khach or "")], ensure_ascii=False)
	return hashlib.sha1(s.encode("utf-8")).hexdigest()[:20]


def mang_dau(cu, moi):
	"""Chép dấu "đã lên YCSX" từ dòng món của phiếu cũ sang phiếu thay thế, theo mã món.

	Số đã lên giữ nguyên (không chạy theo số mới) để thấy được là đơn đổi sau YCSX.
	Trả True khi có món đã lên YCSX mà đơn mới không còn."""
	kho = {}
	for r in cu or []:
		if r.get("vgb_ycsx"):
			kho.setdefault(r.get("item_code"), []).append(r)
	for r in moi or []:
		ds = kho.get(r.get("item_code"))
		if ds:
			x = ds.pop(0)
			for k in ("vgb_ycsx", "vgb_ycsx_sl", "vgb_ycsx_ngay", "vgb_ycsx_phan"):
				r[k] = x.get(k)
	return any(kho.values())


def can_them(r):
	"""Số còn phải đưa vào YCSX của một dòng món."""
	sl = float(r.get("qty") or 0)
	if not r.get("vgb_ycsx") or str(r.get("vgb_ycsx_ngay") or "")[:10] != str(r.get("delivery_date") or "")[:10]:
		return sl
	return max(0.0, sl - float(r.get("vgb_ycsx_sl") or 0))


def dong_doi(r):
	"""Dòng đã lên YCSX mà số lượng hay ngày nhận khác lúc lên."""
	return bool(r.get("vgb_ycsx")) and (float(r.get("qty") or 0) != float(r.get("vgb_ycsx_sl") or 0)
		or str(r.get("vgb_ycsx_ngay") or "")[:10] != str(r.get("delivery_date") or "")[:10])


def tinh_trang_ycsx(rows, mat_mon=False, huy=False):
	"""Tình trạng YCSX của cả đơn, rows chỉ gồm món bếp làm. "" là đơn không có gì cần bếp làm."""
	co = [r for r in rows or [] if r.get("vgb_ycsx")]
	if huy:
		return YC_DOI if co or mat_mon else ""
	if mat_mon or any(dong_doi(r) for r in co):
		return YC_DOI
	if not rows:
		return ""
	if not co:
		return YC_CHUA
	return YC_DU if len(co) == len(rows) else YC_MOT_PHAN


def chon_theo_so(rows, sl):
	"""Phiếu YCSX lập tay (không có danh sách đơn kèm theo): số bánh của phiếu phủ được những
	đơn nào, đơn nhận trước tính trước. Đơn không phủ trọn thì dừng, không đánh dấu nửa đơn."""
	con, ra = float(sl or 0), []
	for r in rows:
		can = can_them(r)
		if can <= 0:
			continue
		if can > con + 1e-9:
			break
		con -= can
		ra.append(r)
	return ra


def chia_lai(dang, ung, phu):
	"""Một mã món của một phiếu YCSX phủ được phu cái: (dòng phải bỏ dấu, dòng đánh dấu thêm).
	dang: dòng đang mang dấu phiếu này, tính phần phiếu phủ (vgb_ycsx_phan). ung: dòng còn thiếu, theo giờ nhận."""
	con, bo = float(phu or 0), []
	for r in dang or []:
		phan = float(r.get("vgb_ycsx_phan") or 0)
		if phan > con + 1e-9:
			bo.append(r)
		else:
			con -= phan
	co = {r.get("name") for r in dang or []}
	return bo, chon_theo_so([r for r in ung or [] if r.get("name") not in co], con)


def gop_goi_y(rows, bo_ma, ten):
	"""Dòng món của đơn đặt trước -> dòng gợi ý YCSX theo mã (bỏ mã đã có ở bảng Kiểm bánh)."""
	gom = {}
	for r in rows or []:
		ma, can = r.get("item_code"), can_them(r)
		if not ma or ma in bo_ma or can <= 0:
			continue
		o = gom.setdefault(ma, {"can": 0.0, "don": set()})
		o["can"] += can
		o["don"].add(r.get("parent"))
	ra = []
	for ma, o in gom.items():
		can = int(-(-o["can"] // 1))
		ra.append({"ma_hang": ma, "ten_banh": ten.get(ma) or ma, "hinh": "", "can": can, "nguon": {
			"ma": "don_dat", "nhan": "Đơn đặt trước", "so": can, "giai_thich": "%d đơn chưa lên YCSX" % len(o["don"])}})
	return ra


def doc_danh_sach(chu):
	"""Ô "Đơn đặt trước của phiếu" (JSON): {tên phiếu đặt: [mã món]}. Hỏng thì rỗng."""
	try:
		d = json.loads(chu or "{}")
	except ValueError:
		return {}
	if not isinstance(d, dict):
		return {}
	return {str(k)[:140]: [str(x) for x in v] for k, v in d.items() if isinstance(v, list)}


def doc_bu(chu):
	"""{mã món: số bánh của các đơn trong danh sách đã có sẵn, không cần làm}: gợi ý từ Kiểm bánh đã trừ tồn."""
	try:
		d = json.loads(chu or "{}").get("_bu") or {}
		return {str(k): max(0.0, float(v or 0)) for k, v in d.items()}
	except (ValueError, TypeError, AttributeError):
		return {}
