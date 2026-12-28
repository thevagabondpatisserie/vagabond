# -*- coding: utf-8 -*-
"""v830 #760 M06b: phương án quảng cáo GrabFood dạng nháp, phần chạm hệ.

Người có quyền bấm "Lập phương án mới" ở màn Lãi và quảng cáo Food App: máy đọc 28 ngày bán
GrabFood đã nối hoá đơn (số của M06a), giá vốn thực tế trong sổ kho, tồn ở kho bán,
rồi ghi MỘT bản nháp có số bản (Vagabond Grab QC Nhap). Bản trước thành "Đã thay".
Không có lịch tự chạy, không gọi Grab, không tạo quảng cáo, không ghi sổ.

Trạng thái tài khoản quảng cáo Grab (số dư, hạn tín dụng, phí ngoài gói, chiến
dịch dùng chung) không đọc được vì Grab chưa có API quảng cáo chính thức, nên mọi
mục đó là "chưa biết" và cổng chặn tạo luôn còn lý do. Trần chi thật là 0 đ theo
chỉ đạo của giám đốc cho đợt này.
"""

import datetime
import json

import frappe
from vagabond.quyen_vao import kiem_doc_o
from frappe.utils import now_datetime

from vagabond import grab_lai as GL
from vagabond import grab_lai_thuan as TL
from vagabond import grab_qc_thuan as T

DT = "Vagabond Grab QC Nhap"
LAP = ("Giám đốc", "AP Giám đốc", "Marketing", "System Manager")
TRAN_THAT = 0
SO_NGAY_CHO_PHEP = (3, 5, 7)
GIU_JSON_CS = ("tran_that", "nguong_kiem", "nguong_so_du")
GIU_JSON_PA = ("lai_moi_don", "hoa_von_don")


def _bay_gio():
	return now_datetime()


def trang_thai_tai_khoan():
	"""Trạng thái tài khoản quảng cáo Grab. Không có API chính thức: mọi mục là chưa biết."""
	return {"api_chinh_thuc": False, "so_du": None, "chien_dich_chung": None, "tin_dung_het_han": None,
		"phi_ngoai_goi": None}


# ---------------------------------------------------------------- đọc số


def _mon(merchant, tu, den, chi=None, kenh=GL.KENH_GRAB):
	"""Số bán từng món qua một sàn trong khoảng, từ dòng đối soát đã nối hoá đơn.
	Báo cáo ShopeeFood gửi chung mọi cửa hàng (nguồn không có mã) nên lọc theo cửa hàng ở dòng đơn.
	chi: ca bench truyền {"nguon": [...]} để chỉ đọc nguồn của ca."""
	mau = tuple(m for m, k in GL.MAU_KENH.items() if k == kenh)
	nguon = {k: v for k, v in GL._nguon(tu, den, chi, mau).items() if v["ok"] and (v["merchant"] == merchant or (kenh != GL.KENH_GRAB and not v["merchant"]))}
	dong = [r for r in GL._dong(nguon) if r.loai == "ban" and r.sales_invoice and r.trang_thai_khop == "Đã nối" and r.merchant == merchant
		and tu <= TL.d(r.ngay) <= den]
	if not dong:
		return []
	hd = GL._hoa_don([r.sales_invoice for r in dong])
	# Đơn gộp: nhiều dòng Grab nối chung một hoá đơn. Thực nhận cộng đủ mọi dòng; thuế,
	# giá vốn và dòng món của hoá đơn chỉ tính một lần (như grab_lai_thuan.tinh_ngay).
	nhan = {}
	for r in dong:
		s = r.sales_invoice
		if s not in nhan:
			h = hd.get(s) or {}
			gv, _ = TL.gia_von_hoa_don(h) if h else (None, "")
			nhan[s] = {"tn": -float(h.get("thue") or 0), "gv": gv, "ngay": TL.d(r.ngay), "tra": 0.0, "gop": 0.0}
		nhan[s]["tn"] += float(r.thuc_nhan or 0)
		# tien_hang của mọi sàn là số SAU khuyến mại của quán (doi_soat_mau); cộng lại giảm giá ra giá trên app.
		nhan[s]["tra"] += float(r.tien_hang or 0)
		nhan[s]["gop"] += float(r.tien_hang or 0) + float(r.giam_gia or 0)
	si = sorted(nhan)
	dong_mon = []
	for i in range(0, len(si), 200):
		# Số lượng theo ĐƠN VỊ KHO (stock_qty) để so được với tồn Bin và cộng được các dòng
		# bán bằng đơn vị khác nhau; lãi mỗi phần cũng tính theo đơn vị kho.
		dong_mon += frappe.db.sql("""select sii.parent, sii.name, sii.item_code, sii.item_name,
			ifnull(nullif(sii.stock_qty, 0), sii.qty * ifnull(nullif(sii.conversion_factor, 0), 1)), sii.net_amount,
			sii.warehouse, ifnull(it.is_stock_item, 0), it.image from `tabSales Invoice Item` sii left join `tabItem` it on it.name=sii.item_code
			where sii.parent in %s order by sii.parent, sii.idx""", (tuple(si[i:i + 200]),))
	# Giá vốn từng dòng: theo dòng sổ kho của chính dòng hoá đơn; phần còn lại (bộ món,
	# trừ bù, trả hàng) chia theo tiền hàng để tổng khớp giá vốn hoá đơn của M06a.
	sle = {}
	for i in range(0, len(si), 200):
		for a, b in frappe.db.sql("""select voucher_detail_no, -sum(stock_value_difference) from `tabStock Ledger Entry`
				where voucher_type='Sales Invoice' and voucher_no in %s and is_cancelled=0 group by voucher_detail_no""",
				(tuple(si[i:i + 200]),)):
			sle[a] = float(b or 0)
	theo_hd = {}
	for x in dong_mon:
		theo_hd.setdefault(x[0], []).append(x)
	gom = {}
	for s, ds in theo_hd.items():
		n = nhan[s]
		tong_tien = sum(float(x[5] or 0) for x in ds)
		truc_tiep = sum(sle.get(x[1], 0) for x in ds)
		for x in ds:
			ty = float(x[5] or 0) / tong_tien if tong_tien else 1.0 / len(ds)
			m = gom.setdefault(x[2], {"item": x[2], "ten": x[3], "so_luong": 0.0, "doanh_thu_rong": 0.0, "gia_von": 0.0,
				"co_hang_kho": int(x[7] or 0), "kho": x[6], "anh": x[8] or "", "ngay": set(),
				"sl_du": 0.0, "gop_du": 0.0, "tra_du": 0.0, "rong_du": 0.0, "von_du": 0.0})
			m["so_luong"] += float(x[4] or 0)
			m["doanh_thu_rong"] += n["tn"] * ty
			m["ngay"].add(n["ngay"])
			m["kho"] = x[6] or m["kho"]
			if n["gv"] is None or m["gia_von"] is None:
				m["gia_von"] = None
			else:
				m["gia_von"] += sle.get(x[1], 0) + (n["gv"] - truc_tiep) * ty
			# v958: các ô *_du chỉ cộng hoá đơn đã đủ giá vốn, để một đơn thiếu không xoá số của cả món.
			if n["gv"] is not None:
				for k, v in (("sl_du", float(x[4] or 0)), ("gop_du", n["gop"] * ty), ("tra_du", n["tra"] * ty), ("rong_du", n["tn"] * ty),
						("von_du", sle.get(x[1], 0) + (n["gv"] - truc_tiep) * ty)):
					m[k] += v
	# Bộ món (Product Bundle): món cha không theo tồn, tồn là số bộ làm được từ thành phần.
	bo = {}
	if gom:
		for b in frappe.db.sql("""select pb.new_item_code, pbi.item_code, pbi.qty, ifnull(it.is_stock_item, 0)
				from `tabProduct Bundle` pb join `tabProduct Bundle Item` pbi on pbi.parent=pb.name
				left join `tabItem` it on it.name=pbi.item_code where pb.new_item_code in %s""", (tuple(gom),)):
			bo.setdefault(b[0], []).append((b[1], float(b[2] or 0), int(b[3] or 0)))
	ra = []
	for m in gom.values():
		ton = None
		if m["item"] in bo:
			tp = bo[m["item"]]
			m["co_hang_kho"] = 1 if any(x[2] for x in tp) else 0
			if m["kho"]:
				ton = T.ton_bo_mon(tp, {x[0]: _ton(x[0], m["kho"]) for x in tp if x[2]})
		elif m["co_hang_kho"] and m["kho"]:
			ton = _ton(m["item"], m["kho"])
		ra.append(dict(m, ton_kho=ton, so_ngay_ban=(den - tu).days + 1, ngay=len(m["ngay"])))
	return ra


def _ton(item, kho):
	"""Tồn thật ở kho bán. Chưa có Bin nghĩa là chưa từng có hàng ở kho đó: 0."""
	return float(frappe.db.get_value("Bin", {"item_code": item, "warehouse": kho}, "actual_qty") or 0)


def _lai_moi_don(merchant, tu, den, chi=None):
	"""Lãi trước quảng cáo mỗi đơn của các ngày đủ dữ liệu, không quảng cáo (số M06a)."""
	r = [x for x in GL._theo_ngay(merchant, tu, den, chi).values() if x.get("trang_thai") == TL.TT_DU
		and not (x.get("qc_cp") or 0) and x.get("so_don")]
	don = sum(x["so_don"] for x in r)
	return None if not don else sum(x["lai_truoc_qc"] or 0 for x in r) / float(don)


# ---------------------------------------------------------------- lập nháp


def _so_hoac_none(x):
	return None if x is None or str(x).strip() == "" else T.so(x)


@frappe.whitelist()
def lap_nhap(merchant, tu_ngay, so_ngay, ngan_sach_ngay, nguong_kiem=None, nguong_so_du=None):
	"""Lập một bản nháp phương án mới cho cửa hàng. Không gọi Grab, không tạo quảng cáo."""
	GL._kiem(LAP, "lập phương án quảng cáo GrabFood")
	return _lap_nhap(merchant, tu_ngay, so_ngay, ngan_sach_ngay, nguong_kiem, nguong_so_du)


def _lap_nhap(merchant, tu_ngay, so_ngay, ngan_sach_ngay, nguong_kiem=None, nguong_so_du=None, chi=None):
	merchant = str(merchant or "").strip()
	if not merchant:
		frappe.throw("Chọn cửa hàng GrabFood trước khi lập phương án.")
	if GL.kenh_cua(merchant) != GL.KENH_GRAB:
		frappe.throw("Phương án quảng cáo chỉ lập cho cửa hàng GrabFood: báo cáo ShopeeFood không có phí quảng cáo.")
	so_ngay = int(so_ngay or 0)
	if so_ngay not in SO_NGAY_CHO_PHEP:
		frappe.throw("Số ngày chạy chọn 3, 5 hoặc 7 ngày.")
	ns = _so_hoac_none(ngan_sach_ngay)
	if not ns or ns <= 0:
		frappe.throw("Nhập ngân sách mỗi ngày lớn hơn 0 đ (chỉ để tính trên nháp, trần chi thật vẫn là 0 đ).")
	bay_gio = _bay_gio()
	try:
		tu = T.d(tu_ngay)
	except ValueError:
		tu = None
	if not tu or tu <= bay_gio.date():
		frappe.throw("Ngày bắt đầu phải sau hôm nay.")
	den = bay_gio.date()
	tu_xem = den - datetime.timedelta(days=T.SO_NGAY_QUAN_SAT - 1)
	mon = _mon(merchant, tu_xem, den, chi)
	lai_don = _lai_moi_don(merchant, tu_xem, den, None if chi is None else chi.get("lai"))
	pa = T.phuong_an(mon, tu, so_ngay, ns, lai_don, None, 0.0, GL._ngay_le())
	cs = {"tran_that": TRAN_THAT, "nguong_kiem": _so_hoac_none(nguong_kiem), "nguong_so_du": _so_hoac_none(nguong_so_du),
		"cho_tu_chay": False, "dung_khan": False}
	# Ô Currency, Int của Frappe lưu None thành 0: giữ bản gốc (có "chưa biết") trong JSON.
	pa["chinh_sach"] = {k: cs[k] for k in GIU_JSON_CS}
	khoa_lk = "vgb_grab_qc_nhap:" + merchant
	if not frappe.db.sql("select get_lock(%s, 10)", khoa_lk)[0][0]:
		frappe.throw("Đang có người lập phương án cho cửa hàng này, thử lại sau ít giây.")
	try:
		cu = frappe.db.sql("select name, phien_ban, tu_ngay, den_ngay, ngan_sach_ngay from `tab%s` where merchant=%%s "
			"order by phien_ban desc limit 1 for update" % DT, merchant, as_dict=True)
		pb = (cu[0].phien_ban if cu else 0) + 1
		chan = T.cong_tao(pa, trang_thai_tai_khoan(), cs, None)
		doc = frappe.get_doc(dict(doctype=DT, merchant=merchant, phien_ban=pb, trang_thai=T.TT_NHAP, tu_ngay=pa["tu_ngay"],
			den_ngay=pa["den_ngay"], so_ngay=so_ngay, ngan_sach_ngay=ns, tong_ngan_sach=pa["tong_ngan_sach"], tran_that=TRAN_THAT,
			nguong_kiem=cs["nguong_kiem"], nguong_so_du=cs["nguong_so_du"], lai_moi_don=pa["lai_moi_don"],
			hoa_von_don=pa["hoa_von_don"], so_chan=len(chan), noi_dung=json.dumps(pa, ensure_ascii=False),
			chan="\n".join(chan), khoa="%s|%d" % (merchant, pb), tao_boi=frappe.session.user, tao_luc=bay_gio))
		doc.flags.vgb_grab_qc = True
		doc.insert(ignore_permissions=True)
		frappe.db.sql("update `tab%s` set trang_thai=%%s where merchant=%%s and name!=%%s and trang_thai=%%s" % DT,
			(T.TT_THAY, merchant, doc.name, T.TT_NHAP))
	finally:
		frappe.db.sql("select release_lock(%s)", khoa_lk)
	return _mot(doc.name)


def _mot(ten):
	r = frappe.db.get_value(DT, ten, ["name", "merchant", "phien_ban", "trang_thai", "tu_ngay", "den_ngay", "so_ngay",
		"ngan_sach_ngay", "tong_ngan_sach", "tran_that", "nguong_kiem", "nguong_so_du", "lai_moi_don", "hoa_von_don",
		"so_chan", "noi_dung", "chan", "tao_boi", "tao_luc"], as_dict=True)
	r["noi_dung"] = json.loads(r.noi_dung or "{}")
	# Số "chưa biết" đọc từ JSON, không từ cột (cột đã thành 0).
	cs = r["noi_dung"].get("chinh_sach") or {}
	for k in GIU_JSON_CS:
		if k in cs:
			r[k] = cs[k]
	for k in GIU_JSON_PA:
		if k in r["noi_dung"]:
			r[k] = r["noi_dung"][k]
	r["chan"] = [x for x in (r.chan or "").split("\n") if x]
	for k in ("tu_ngay", "den_ngay", "tao_luc"):
		r[k] = str(r.get(k) or "")
	return r


@frappe.whitelist()
def ds_nhap(merchant=""):
	"""Các bản phương án của một cửa hàng, mới nhất trước (tối đa 10 bản)."""
	kiem_doc_o("GRABLAI", lambda: GL._kiem(GL.XEM, 'xem phương án quảng cáo GrabFood'))
	return _ds_nhap(merchant)


def _ds_nhap(merchant=""):
	ten = [r.name for r in frappe.get_all(DT, filters={"merchant": str(merchant or "")}, fields=["name"],
		order_by="phien_ban desc", limit_page_length=10, ignore_permissions=True)]
	return {"ban": [_mot(x) for x in ten], "duoc_lap": GL._co(LAP), "khong_api": T.KHONG_API, "tran_that": TRAN_THAT}
