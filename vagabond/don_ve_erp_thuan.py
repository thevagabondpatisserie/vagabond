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


# Trong ô phân bổ: phần Sales báo miệng cho bếp ngoài số của phiếu, và số của đơn lúc lên YCSX gần nhất.
P_BAO, P_DON = "_bao", "_don"


def doc_phan(r):
	"""({phiếu YCSX: số bánh phiếu đó làm cho dòng này, _bao: phần báo miệng}, số của đơn lúc lên YCSX).
	Một dòng có thể nằm ở nhiều phiếu: khách đặt thêm thì phiếu sau làm phần thêm."""
	try:
		p = json.loads(r.get("vgb_ycsx_phan") or "{}")
		p = {str(k): float(v or 0) for k, v in p.items()}
	except (ValueError, TypeError, AttributeError):
		p = {}
	if not p and r.get("vgb_ycsx"):
		p = {str(r["vgb_ycsx"]): float(r.get("vgb_ycsx_sl") or 0)}
	don = p.pop(P_DON, float(r.get("vgb_ycsx_sl") or 0))
	return p, don


def cac_phieu(r):
	return [k for k in doc_phan(r)[0] if k != P_BAO]


def ghi_phan(p, don, ngay):
	"""Bốn ô dấu YCSX của dòng món. Không còn phiếu thật nào thì bỏ hết dấu."""
	that = [k for k in p if k != P_BAO]
	if not that:
		return {"vgb_ycsx": None, "vgb_ycsx_sl": 0, "vgb_ycsx_ngay": None, "vgb_ycsx_phan": None}
	return {"vgb_ycsx": that[-1], "vgb_ycsx_sl": sum(p.values()), "vgb_ycsx_ngay": ngay,
		"vgb_ycsx_phan": json.dumps(dict(p, **{P_DON: don}), ensure_ascii=False)}


def _dung_ngay(r):
	return str(r.get("vgb_ycsx_ngay") or "")[:10] == str(r.get("delivery_date") or "")[:10]


def them_phieu(r, mr, toi_da):
	"""Phiếu mr làm phần còn thiếu của dòng, không quá toi_da là số bánh của phiếu đã dành cho dòng này: phần
	thiếu có thể vừa tăng vì phiếu khác bị huỷ. Phiếu trước giữ phần của nó, trừ khi làm cho ngày khác."""
	p = doc_phan(r)[0] if _dung_ngay(r) else {}
	them = min(can_them(r), float(toi_da))
	if them > 0:
		p[mr] = p.get(mr, 0) + them
	return ghi_phan(p, float(r.get("qty") or 0), r.get("delivery_date"))


def bot_phieu(r, mr):
	"""Phiếu mr huỷ hay không còn đủ bánh: chỉ trừ phần của phiếu đó."""
	p, don = doc_phan(r)
	p.pop(mr, None)
	return ghi_phan(p, don, r.get("vgb_ycsx_ngay"))


def chot_bao_bep(r):
	"""Đã báo bếp: dấu theo số và ngày hiện tại. Thêm thì ghi phần báo miệng, bớt thì trừ từ phần sau cùng."""
	p, _ = doc_phan(r)
	don = float(r.get("qty") or 0)
	lech = don - sum(p.values())
	if lech > 0:
		p[P_BAO] = p.get(P_BAO, 0) + lech
	for k in sorted(list(p)[::-1], key=lambda k: k != P_BAO):
		if lech >= 0:
			break
		tru = min(p[k], -lech)
		p[k] -= tru
		lech += tru
	return ghi_phan({k: v for k, v in p.items() if v > 0 or k != P_BAO}, don, r.get("delivery_date"))


def can_them(r):
	"""Số còn phải đưa vào YCSX của một dòng món."""
	sl = float(r.get("qty") or 0)
	if not r.get("vgb_ycsx") or not _dung_ngay(r):
		return sl
	return max(0.0, sl - float(r.get("vgb_ycsx_sl") or 0))


def dong_doi(r):
	"""Dòng đã lên YCSX mà số lượng hay ngày nhận khác lúc lên."""
	return bool(r.get("vgb_ycsx")) and (float(r.get("qty") or 0) != doc_phan(r)[1] or not _dung_ngay(r))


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
	return YC_MOT_PHAN if any(can_them(r) > 0 for r in rows) else YC_DU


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
	dang: dòng đang mang dấu phiếu này, phan là số phiếu này làm cho dòng. ung: dòng còn thiếu, theo giờ nhận."""
	con, bo = float(phu or 0), []
	for r in dang or []:
		phan = float(r.get("phan") or 0)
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
