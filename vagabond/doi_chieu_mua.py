# -*- coding: utf-8 -*-
"""Doi chieu hoa don mua voi phieu nhap kho (Uyen 12/08/2026).

Uyen hoi: "em noi Hoa don NCC Hoang Le 5605, khop PNK va tien, em bam luu,
nhung cho trang thai hoa don khong thay doi ạ?"

Cau tra loi la con thieu buoc GUI (submit). Nhung cau hoi that nam duoi:
tren man Desk cua ERPNext, "noi phieu" va "ghi so" la hai nut o hai cho
khac nhau, va giua chung khong co gi noi cho nguoi lam biet minh dang o
buoc nao. Uyen lam dung het, chi khong biet la con mot nut nua.

Man nay gop lai thanh MOT duong thang:

  Cho doi chieu  ->  may tu tim phieu nhap khop  ->  hien chenh lech
                 ->  mot nut "Khop va ghi so" lam ca hai viec

Nhung cai KHONG lam, co y:
- Khong tu dong ghi so hang loat. Ghi so hoa don mua la ghi cong no va ghi
  gia von; sai mot to la sai ca ky.
- Khong noi phieu khi so luong hoac ma hang khong khop. Bao ra man hinh de
  nguoi ta xu ly, con hon noi bua roi thang ton kho lech ma khong ai biet.
"""

import re

import frappe
from frappe.utils import cint, flt, getdate, nowdate, add_days

from vagabond import chon_phieu_nhap, dvt_mua, ten_hang_ncc
from vagabond.quy_cach_doi_chieu import dong_hieu_luc, luong_da_ghi

from vagabond.bo_loc_luu import khop_loc

QUYEN = {
	"System Manager",
	"Accounts Manager",
	"Accounts User",
	"Purchase Manager",
	"Purchase User",
	"Stock Manager",
}

# Lech duoi muc nay coi nhu khop: chenh vai dong tien la do lam tron thue
# hoac phi van chuyen, khong dang chan nguoi ta lai.
NGUONG_LECH = 1000.0

# Ai duoc chot mot to hoa don co don gia khac gia dat hang.
#
# Anh Viet chot 27/08/2026: mo cho Uyen. Uyen giu vai Purchase Manager va
# AP Officer nen hai vai do nam trong day.
#
# Vi sao viet vao ma nguon chu khong dua vao o thiet lap cua ERPNext: o
# "role_to_override_stop_action" chi chua DUNG MOT vai, va no chi co tac
# dung khi o kia dang de muc "Stop". Hom nay o kia dang de "Warn" nen ai
# vao duoc man nay cung chot duoc - nhung ai do lo tay doi lai thanh "Stop"
# la Uyen mat quyen ma khong ai hay. Viet ra day thi quyet dinh cua anh Viet
# song sot qua moi lan doi thiet lap.
VAI_CHOT_GIA_KHAC = {
	"System Manager",
	"Accounts Manager",
	"Purchase Manager",
	"AP Officer",
}

TRAN_DONG = 300

NHOM = [
	{"k": "", "ten": "Tất cả", "ic": "📋"},
	{"k": "cho_doi_chieu", "ten": "Chờ đối chiếu", "ic": "🔍"},
	{"k": "lech", "ten": "Lệch tiền", "ic": "⚠️"},
	{"k": "cho_ghi_so", "ten": "Chờ ghi sổ", "ic": "📒"},
	{"k": "khong_thay", "ten": "Không thấy phiếu nhập", "ic": "❓"},
	{"k": "xong", "ten": "Xong", "ic": "✅"},
	{"k": "huy", "ten": "Đã huỷ", "ic": "🚫"},
]


def _kiem_quyen():
	if not QUYEN & set(frappe.get_roles()):
		frappe.throw("Màn đối chiếu hoá đơn mua chỉ dành cho kế toán, thu mua và quản lý kho.")


def _lam_duoc():
	return bool(
		{"System Manager", "Accounts Manager", "Accounts User", "Purchase Manager"}
		& set(frappe.get_roles())
	)


# Ai duoc GHI SO mot to hoa don mua. Hep hon `_lam_duoc` mot bac.
#
# Chi Dung 28/08/2026: *"khi Uyen noi phieu la may tu ghi so luon a em"*.
# Anh Viet hoi lai: chan lai luc noi phieu, chi ke toan moi duoc ghi so.
#
# Vi sao tach lam hai vai chu khong chan tat: noi phieu la viec DOI CHIEU
# giay to, do la viec cua thu mua, va Uyen lam viec do nhanh nhat. Ghi so
# la viec quyet dinh con so vao so cai, do la viec cua ke toan. Gop hai
# viec vao mot nut nghia la nguoi doi chieu tu duyet phan doi chieu cua
# chinh minh - dung cai ma hai cap duyet sinh ra de tranh.
#
# Uyen van bam "Chi noi phieu" duoc, to hoa don nam o dang nhap cho chi
# Dung ghi so. Khong ai bi ket viec.
VAI_GHI_SO = {
	"System Manager",
	"Accounts Manager",
	"Accounts User",
}


def _ghi_so_duoc():
	return bool(VAI_GHI_SO & set(frappe.get_roles()))


# Vai duoc phep ghi so mot to hoa don co don gia khac phieu nhap. Khong ghi
# cung o day ma DOC tu chinh o thiet lap cua ERPNext, de app va ERPNext
# khong bao gio noi hai dieu khac nhau: ERPNext chan hay khong chan cung
# nhin dung o do.
#
# Patch dong_bo_cau_truc dat o do bang "Accounts Manager" khi no con trong.
# Doi vai khac thi vao Buying Settings sua mot cho, khong phai sua ma nguon.
VAI_VUOT_GIA_MAC_DINH = "Accounts Manager"


def _vai_vuot_lech_gia():
	try:
		return (
			frappe.db.get_single_value("Buying Settings", "role_to_override_stop_action") or ""
		).strip()
	except Exception:
		return ""


def _vuot_lech_gia_duoc():
	"""Nguoi dang dung co duoc noi mot dong lech gia vao phieu nhap khong.

	Doc dung hai o thiet lap ma ERPNext doc, de nut ben app va nut ben man
	quan tri KHONG BAO GIO xu khac nhau (anh Viet 26/08/2026, lenh dong bo
	hai man). Tu v318 thiet lap chuyen tu "Stop" sang "Warn": ERPNext chi
	nhac chu khong chan nua, thi ben app cung vay - van ghi vet ai duyet
	vao to hoa don, nhung khong chan.
	"""
	try:
		if (
			frappe.db.get_single_value("Buying Settings", "maintain_same_rate_action")
			or "Stop"
		).strip() != "Stop":
			return True
	except Exception:
		pass
	cua_toi = set(frappe.get_roles())
	if VAI_CHOT_GIA_KHAC & cua_toi:
		return True
	vai = _vai_vuot_lech_gia()
	if not vai:
		return False
	return vai in cua_toi


CAU_LECH_GIA = "Lệch giá dòng %d món %s: hoá đơn %s, phiếu nhập %s (%s duyệt %s)."
_RE_LECH_GIA = re.compile(r"^Lệch giá dòng (\d+) món .*: hoá đơn (\S+), phiếu nhập (\S+) \((\S+) duyệt (\d{4}-\d{2}-\d{2})\)\.$", re.M)


def lech_gia_da_duyet(ghi_chu, idx, gia_hd, gia_nhap):
	"""Ai đã duyệt lệch giá của ĐÚNG dòng này, đọc từ câu `_ghi_chu_lech_gia` ghi. THUẦN.

	Trả {"ai": tài khoản, "ngay": "2026-12-31"} hoặc None. Giá trên hoá đơn hay phiếu
	nhập đổi sau lúc duyệt thì lần duyệt đó không còn tính. Nhiều lần duyệt lấy lần cuối."""
	ra = None
	for so, hd, nhap, ai, ngay in _RE_LECH_GIA.findall(ghi_chu or ""):
		try:
			khop = int(so) == int(idx or 0) and abs(float(hd) - float(gia_hd or 0)) < 0.01 and abs(float(nhap) - float(gia_nhap or 0)) < 0.01
		except ValueError:
			continue
		if khop:
			ra = {"ai": ai, "ngay": ngay}
	return ra


def _ghi_chu_lech_gia(doc, dong, phieu):
	"""Ghi lai vao chinh to hoa don rang ai cho qua khoan lech gia nao.

	Cho qua ma khong de lai dau vet thi thang sau khong ai truy duoc vi sao
	gia von thang nay nhay.
	"""
	if frappe.flags.vgb_may_noi:
		# Máy chỉ tự nối khi tiền từng món khớp, chênh ở đây là phần làm tròn. Không
		# ai duyệt gì nên không ghi tên người.
		return
	cau = (
		CAU_LECH_GIA
		% (
			dong.idx,
			dong.item_name or dong.item_code,
			flt(dong.rate),
			flt(phieu.get("rate")),
			frappe.session.user,
			nowdate(),
		)
	)
	cu = (doc.get("remarks") or "").strip()
	if cau in cu:
		return
	doc.remarks = (cu + "\n" + cau).strip() if cu else cau


# ------------------------------------------------------------- tim phieu nhap


def _dong_pnk(ten_pnk):
	return dong_hieu_luc(frappe.get_all(
		"Purchase Receipt Item",
		filters={"parent": ten_pnk, "docstatus": 1},
		fields=[
			"name", "item_code", "item_name", "qty", "rate", "amount", "billed_amt",
			"uom", "conversion_factor", "stock_uom", "stock_qty", "vgb_hang_mua", "vgb_dac_diem",
		],
		order_by="idx asc",
		limit_page_length=0,
	))


def _dong_hd(name):
	return frappe.get_all(
		"Purchase Invoice Item",
		filters={"parent": name},
		fields=[
			"name", "idx", "item_code", "item_name", "qty", "rate", "amount",
			"uom", "conversion_factor", "stock_uom", "stock_qty", "description",
			"purchase_receipt", "pr_detail",
			"vgb_mon_may_doan", "vgb_dvt_ncc", "ten_hang_ncc", "po_detail",
		],
		order_by="idx asc",
		limit_page_length=0,
	)


def _goi_y(hd, dong, cong_ty=None):
	"""Các phiếu nhập trùng món với hoá đơn này, kèm bộ phiếu máy chọn sẵn.

	Trả (danh sách phiếu, kết quả chon_phieu_nhap.chon_to_hop). Phiếu máy chọn đứng
	đầu, rồi tới phiếu trùng nhiều món, rồi phiếu gần ngày hoá đơn. Không giới hạn
	ngày: phiếu giao đợt đầu có khi trước hoá đơn hơn hai tháng (25/12/2026).
	"""
	from vagabond import chon_phieu_nhap as cp

	theo = cp.phieu_con_hang(hd.get("supplier"), cong_ty=cong_ty) if cong_ty is not None else cp.phieu_con_hang(hd.get("supplier"))
	dong = cp.dong_qua_kho(dong)
	# v1021: mã theo hãng và mã chung của nó là một mặt hàng.
	hop, chon = cp.cham(dong, theo.get(hd.get("supplier")), hd.get("posting_date"), cp.bang_ma(dong, theo))
	ra = []
	for x in hop:
		p = x["goc"]
		ra.append(
			{
				"name": p["name"],
				"ngay": x["ngay"],
				"tien": flt(p.get("total")),
				"tong": flt(p.get("grand_total")),
				"da_hoa_don": cp.phan_da_hoa_don(p["dong"]),
				"so_mon": len(p["dong"]),
				"so_mon_trung": x["trung"],
				"dong": p["dong"],
			}
		)
	thu = {t: i for i, t in enumerate(chon["phieu"])}
	ra.sort(key=lambda x: (thu.get(x["name"], 9999), -x["so_mon_trung"],
		cp.cach_ngay(x["ngay"], hd.get("posting_date")), x["name"]))
	return ra, chon


def _ho_so_chi_theo_hd(ten_hd, cong_ty=None):
	"""{tên hoá đơn: hồ sơ còn hiệu lực đang nối nó làm hoá đơn đến sau}."""
	if not ten_hd:
		return {}
	from vagabond.ho_so_bo_sung import TT_HET_HIEU_LUC
	from vagabond.ho_so_tt import LOAI_TKCT
	ra = {}
	app = None
	if cong_ty is not None:
		from vagabond.ho_so_tt import _ma_doc_cong_ty
		app = tuple(_ma_doc_cong_ty(cong_ty)) or ("",)
	# Chỉ hồ sơ Chi từ TK công ty: tờ nối vào hồ sơ trả NCC vẫn phải ghi sổ.
	for ten, ho_so in frappe.db.sql(
		"""select d.hoa_don_bo_sung, p.name from `tabVagabond Ho So TT Dong` d
		inner join `tabVagabond Ho So TT` p on p.name = d.parent
		where d.hoa_don_bo_sung in %s and p.loai = %s
			and ifnull(p.trang_thai, '') not in %s""" + (" and p.name in %s" if app is not None else ""),
		(tuple(ten_hd), LOAI_TKCT, TT_HET_HIEU_LUC) + ((app,) if app is not None else ())):
		ra.setdefault(ten, ho_so)
	# v530: tờ nối ở mức hồ sơ. Chỉ tờ còn NHÁP mới rơi vào nhóm "không ghi
	# sổ" của màn này; tờ đã ghi sổ thì _nhom_cua xếp Xong trước khi hỏi.
	from vagabond.ho_so_bo_sung import _co_hd_sau
	if _co_hd_sau():
		for ten, ho_so in frappe.db.sql(
			"""select h.hoa_don, p.name from `tabVagabond Ho So TT HD Sau` h
			inner join `tabVagabond Ho So TT` p on p.name = h.parent
			where h.hoa_don in %s and p.loai = %s
				and ifnull(p.trang_thai, '') not in %s""" + (" and p.name in %s" if app is not None else ""),
			(tuple(ten_hd), LOAI_TKCT, TT_HET_HIEU_LUC) + ((app,) if app is not None else ())):
			ra.setdefault(ten, ho_so)
	return ra


def _da_noi(dong):
	"""Bao nhieu dong hoa don da tro toi mot phieu nhap."""
	return len([r for r in dong if (r.get("purchase_receipt") or "").strip()])


def _nhom_cua(hd, dong, co_goi_y):
	if cint(hd.get("vgb_huy")) or hd.get("docstatus") == 2:
		return "huy"
	if hd.get("docstatus") == 1:
		return "xong"
	noi = _da_noi(dong)
	if noi and noi == len(dong):
		return "cho_ghi_so"
	if not co_goi_y:
		return "khong_thay"
	return "cho_doi_chieu"


def hd_noi_cu(dong_theo_hd, cong_ty=None):
	"""Những tờ nháp có dòng nối vào dòng phiếu nhập không còn đủ lượng.

	Đọc hai câu: lượng đã nhận của các dòng phiếu được trỏ tới, và lượng
	các hoá đơn ĐÃ GHI SỔ đã lấy. Tờ nháp không cần loại trừ nhau: nháp
	chưa chiếm gì trong sổ. Trả về tập tên hoá đơn.
	"""
	ten_dong = sorted({
		(d.get("pr_detail") or "") for ds in dong_theo_hd.values() for d in ds
	} - {""})
	if not ten_dong:
		return set()
	kho = {}
	for r in dong_hieu_luc(frappe.get_all(
		"Purchase Receipt Item",
		filters={"name": ["in", ten_dong], "docstatus": 1},
		fields=["name", "item_code", "qty", "uom", "conversion_factor", "stock_uom"],
		limit_page_length=0,
	)):
		r["hs"] = dvt_mua.he_so(r.get("conversion_factor"))
		kho[r["name"]] = r
	_da_dung_o_hoa_don_khac(kho, None, cong_ty=cong_ty) if cong_ty is not None else _da_dung_o_hoa_don_khac(kho, None)
	ra = set()
	for hd, ds in dong_theo_hd.items():
		dung = {}
		for d in ds:
			r = kho.get(d.get("pr_detail") or "")
			if not r:
				continue
			try:
				dung[r["name"]] = dung.get(r["name"], 0.0) + luong_da_ghi(d, r)
			except Exception:
				# Khac don vi voi can cu quy cach: cung la mot dau noi hong.
				ra.add(hd)
		for ten, luong in dung.items():
			if flt(kho[ten]["con_ngoai"]) - luong < -0.0001:
				ra.add(hd)
	return ra


# ------------------------------------------------------------------ man app


@frappe.whitelist()
def danh_sach(so_ngay=60, nhom=None, tu_khoa=""):
	from vagabond.quyen_vao import kiem_doc_o
	kiem_doc_o("DCM", _kiem_quyen)
	ct = _cong_ty_doc()
	return _doc_danh_sach(so_ngay=so_ngay, nhom=nhom, tu_khoa=tu_khoa, cong_ty=ct, chi_doc=ct is not None)


def _doc_danh_sach(so_ngay=60, nhom=None, tu_khoa="", cong_ty=None, chi_doc=False, tran=TRAN_DONG):
	"""Danh sach hoa don mua kem trang thai doi chieu.

	tran: số tờ trả về để BÀY. None là trả đủ, cho nơi cần đếm và cộng (viec_ke_toan, Codex #1430).

	Doc TAT CA trong vai cau truy van roi ghep trong bo nho, khong doc
	tung to mot: hien co hon tam tram hoa don mua con nhap, doc tung to la
	moi lan mo man phai chay may nghin cau truy van.
	"""
	den = getdate(nowdate())
	tu = add_days(den, -max(1, cint(so_ngay) or 60))
	ds = frappe.get_all(
		"Purchase Invoice",
		filters={"docstatus": ["<", 2], "posting_date": ["between", [str(tu), str(den)]], **({"company": cong_ty} if cong_ty is not None else {})},
		fields=[
			"name", "posting_date", "supplier", "supplier_name", "grand_total",
			"total", "docstatus", "bill_no", "bill_date", "update_stock",
			"outstanding_amount", "vgb_huy",
		] + (["custom_trang_thai_hddt"] if _co_tt_hddt() else []) + (["vgb_to_thay_the"] if _co_o_thay_the() else []),
		order_by="posting_date desc, name desc",
		limit_page_length=0,
	)
	# v583: tim theo tung tu, bo dau, bo dau cau (tim_kiem.py).
	from vagabond import tim_kiem

	ds = [r for r in ds if tim_kiem.khop([r.name, r.supplier_name, r.bill_no], tu_khoa)]
	nhap = [r["name"] for r in ds if r.get("docstatus") == 0]
	ncc = sorted({r["supplier"] for r in ds if r.get("docstatus") == 0 and r.get("supplier")})

	# Dong hang cua moi hoa don con nhap, mot cau.
	dong_theo_hd = {}
	if nhap:
		for r in frappe.get_all(
			"Purchase Invoice Item",
			filters={"parent": ["in", nhap]},
			fields=["parent", "item_code", "purchase_receipt", "pr_detail", "qty", "uom",
				"conversion_factor", "amount"],
			limit_page_length=0,
		):
			dong_theo_hd.setdefault(r["parent"], []).append(r)
	# To nao dang giu dau noi da mat hieu luc (phieu bi to khac ghi so lay
	# mat luong). Tinh mot lan cho ca danh sach, de nhom "Cho ghi so" khong
	# hua mot viec ma ke toan bam vao la bi chan (issue #252, 10/09/2026).
	if chi_doc:
		for r in ds:
			_loc_noi_doc(dong_theo_hd.get(r["name"], []), cong_ty, r.get("supplier"))
	noi_cu_theo_hd = hd_noi_cu(dong_theo_hd, cong_ty=cong_ty) if chi_doc else hd_noi_cu(dong_theo_hd)
	# v526: to nhap da noi lam hoa don den sau cua ho so chi tu TK cong ty.
	# Chi phi da vao so qua ho so, to nay khong ghi so nua: xep vao Xong, ghi
	# ro vi sao, khong de nam mai o "Khong thay phieu nhap".
	ho_so_chi = _ho_so_chi_theo_hd(nhap, cong_ty=cong_ty) if chi_doc else _ho_so_chi_theo_hd(nhap)

	# Phiếu nhập còn hàng chưa lên hoá đơn của các nhà cung cấp đang có hoá đơn
	# nháp. Cùng một nguồn với màn chi tiết và lượt máy tự nối, không giới hạn ngày.
	from vagabond import chon_phieu_nhap as cp

	pnk_theo_ncc = cp.phieu_con_hang(ncc, cong_ty=cong_ty) if chi_doc else cp.phieu_con_hang(ncc)
	qua_kho = {}
	if pnk_theo_ncc:
		for d in cp.dong_qua_kho([d for ds_ in dong_theo_hd.values() for d in ds_]):
			qua_kho.setdefault(d["parent"], []).append(d)
	nhom_ma = cp.bang_ma([d for ds_ in dong_theo_hd.values() for d in ds_], pnk_theo_ncc) if pnk_theo_ncc else {}

	ra = []
	for r in ds:
		o = dict(r)
		if r.get("docstatus") == 1:
			o["nhom"] = "huy" if cint(r.get("vgb_huy")) else "xong"
			o["so_dong"] = 0
			o["da_noi"] = 0
			o["so_phieu_goi_y"] = 0
			ra.append(o)
			continue
		if ho_so_chi.get(r["name"]):
			o["nhom"] = "xong"
			o["ho_so_chi"] = ho_so_chi[r["name"]]
			o["so_dong"] = 0
			o["da_noi"] = 0
			o["so_phieu_goi_y"] = 0
			ra.append(o)
			continue
		dong = dong_theo_hd.get(r["name"]) or []
		if _la_dieu_chinh_nhanh(r):
			# v666: tờ điều chỉnh chỉ sửa tiền, không nối phiếu nhập. Đi thẳng
			# nhóm Chờ ghi sổ (ghi sau tờ gốc), không gợi ý phiếu, không chấm lệch.
			o["so_dong"] = len(dong)
			o["da_noi"] = 0
			o["so_phieu_goi_y"] = 0
			o["nhom"] = "cho_ghi_so"
			o["dieu_chinh"] = 1
			ra.append(o)
			continue
		gy, chon = cp.cham(qua_kho.get(r["name"]) or [], pnk_theo_ncc.get(r["supplier"]), r.get("posting_date"), nhom_ma)
		o["so_dong"] = len(dong)
		o["da_noi"] = _da_noi(dong)
		o["so_phieu_goi_y"] = len(gy)
		o["nhom"] = _nhom_cua(r, dong, bool(gy))
		o["noi_cu"] = 1 if r["name"] in noi_cu_theo_hd else 0
		if o["noi_cu"]:
			# Khong de o "Cho ghi so": ghi so la bi chan. Tra ve cho doi chieu
			# de nguoi ta bam noi lai, may tu go dau cu.
			o["nhom"] = "cho_doi_chieu"
		if o["nhom"] == "cho_doi_chieu" and chon["phieu"]:
			# Lệch tiền tính trên BỘ PHIẾU MÁY CHỌN (tiền phần còn lại của phiếu). Chỉ để
			# bày chip cảnh báo từ xa, màn chi tiết tính lại theo phiếu người dùng tích.
			# Tờ đã nối hết thì không chấm: phiếu còn lại trong danh sách là của chuyến khác.
			tien_pnk = sum(sum(p["tien"].values()) for p in gy if p["name"] in chon["phieu"])
			if abs(tien_pnk - flt(r.get("total"))) > NGUONG_LECH:
				o["nhom"] = "lech"
				o["lech"] = flt(r.get("total")) - tien_pnk
		ra.append(o)

	dem = {"": len(ra)}
	for o in ra:
		dem[o["nhom"]] = dem.get(o["nhom"], 0) + 1
	chon = (nhom or "").strip()
	loc = [o for o in ra if khop_loc(chon, o["nhom"])]
	return {
		"hd": loc[:tran],
		"tong_dong": len(loc),
		"bi_cat": max(0, len(loc) - tran) if tran is not None else 0,
		"dem": dem,
		"nhom": NHOM,
		"lam_duoc": 1 if _lam_duoc() else 0,
		# Man hinh phai biet de an nut "Khop va ghi so" di, khong thi Uyen
		# bam roi moi biet minh khong duoc phep - mot vong lam viec vut di.
		"ghi_so_duoc": 1 if _ghi_so_duoc() else 0,
		"tu": str(tu),
		"den": str(den),
	}


@frappe.whitelist()
def xem(name):
	from vagabond.quyen_vao import kiem_doc_o
	kiem_doc_o("DCM", _kiem_quyen)
	ct = _cong_ty_doc()
	return _doc_xem(name=name, cong_ty=ct, chi_doc=ct is not None)


def _viec_in(name):
	"""Hoá đơn của đơn đặt in thì cho Kế toán thấy in để làm gì. Nối qua đơn mua ghi trên hoá đơn hoặc trên phiếu nhập của nó."""
	from vagabond import dat_in

	return dat_in.cua_don([r[0] for r in frappe.db.sql("""select distinct coalesce(nullif(i.purchase_order, ''), p.purchase_order)
		from `tabPurchase Invoice Item` i left join `tabPurchase Receipt Item` p on p.name = i.pr_detail
		where i.parent = %s""", name)])


def _doc_xem(name, cong_ty=None, chi_doc=False):
	"""Mot hoa don: dong hang, phieu nhap goi y, va chenh lech tung mon."""
	if chi_doc:
		_kiem_hd_doc(name, cong_ty)
	hd = frappe.db.get_value(
		"Purchase Invoice",
		name,
		[
			"name", "posting_date", "supplier", "supplier_name", "grand_total",
			"total", "docstatus", "bill_no", "bill_date", "update_stock",
			"outstanding_amount", "vgb_huy", "due_date", "custom_minvoice_id",
		],
		as_dict=True,
	)
	if not hd:
		frappe.throw("Không có hoá đơn %s." % name)
	dong = _dong_hd(name)
	if chi_doc:
		_loc_noi_doc(dong, cong_ty, hd.get("supplier"))
	from vagabond import nhan_du

	dieu_chinh = _dieu_chinh(name, cong_ty=cong_ty) if chi_doc else _dieu_chinh(name)
	# v666: tờ điều chỉnh không nối phiếu nhập, nên không gợi ý phiếu nào.
	gy, chon = (_goi_y(hd, dong, cong_ty=cong_ty) if chi_doc else _goi_y(hd, dong)) if (hd.get("docstatus") == 0 and not dieu_chinh.get("la_dieu_chinh")) else ([], {})
	# Phieu ma hoa don nay DA tro toi. Uyen noi phieu tu hom truoc roi bo
	# do vi khong biet con nut Gui; mo lai man nay ma may tick san mot
	# phieu khac thi bang doi chieu ben duoi noi sai chuyen.
	da_noi_ds = sorted({(r.get("purchase_receipt") or "").strip() for r in dong} - {""})
	ten_gy = {p["name"] for p in gy}
	for ma in da_noi_ds:
		if ma in ten_gy:
			continue
		p = frappe.db.get_value(
			"Purchase Receipt", ma, ["name", "posting_date", "total"], as_dict=True
		)
		if not p:
			continue
		dp = _dong_pnk(ma)
		_con_lai_cua_dong(dp, cong_ty=cong_ty if chi_doc else None)
		gy.insert(0, {
			"name": p["name"],
			"ngay": str(p.get("posting_date") or ""),
			"tien": flt(p.get("total")),
			"tong": flt(p.get("total")),
			"da_hoa_don": chon_phieu_nhap.phan_da_hoa_don(dp),
			"so_mon": len(dp),
			"so_mon_trung": len(dp),
			"dong": dp,
		})
	# To nay sinh tu hoa don dien tu thi so tong voi ban goc. Lech la co
	# nguoi da chep de len dong hang, thuong la nut "Noi phieu nhap kho" ben
	# man quan tri. Doc `vagabond/dung_lai_hddt.py`.
	hddt = None
	try:
		from vagabond import dung_lai_hddt

		g = dung_lai_hddt._goc(hd.get("custom_minvoice_id"))
		if g and flt(g.get("tong_tien")):
			viec, so = dung_lai_hddt.huong_lech(hd.get("grand_total"), g.get("tong_tien"))
			hddt = {
				"so": "%s/%s" % (g.get("ky_hieu") or "", g.get("so_hd") or ""),
				"tong": flt(g.get("tong_tien")),
				"viec": viec,
				"lech": so,
				"dung_lai_duoc": 1 if (not chi_doc and viec != "khop" and hd.get("docstatus") == 0) else 0,
			}
	except Exception:
		frappe.log_error(frappe.get_traceback(), "doi_chieu_mua: soi hoa don dien tu")

	nhom = _nhom_cua(hd, dong, bool(gy))
	ho_so_chi = ""
	if hd.get("docstatus") == 0:
		# Codex #368 vòng 6: cùng MỘT nguồn với màn danh sách (chỉ hồ sơ Chi từ
		# TK công ty), không tự hỏi dấu nối riêng. Tờ nối vào hồ sơ trả NCC vẫn
		# ghi sổ bình thường.
		ho_so_chi = (_ho_so_chi_theo_hd([name], cong_ty=cong_ty) if chi_doc else _ho_so_chi_theo_hd([name])).get(name, "")
		if ho_so_chi:
			nhom = "xong"
	noi_cu = 0
	if hd.get("docstatus") == 0 and da_noi_ds:
		noi_cu = 1 if name in (hd_noi_cu({name: dong}, cong_ty=cong_ty) if chi_doc else hd_noi_cu({name: dong})) else 0
		if noi_cu:
			nhom = "cho_doi_chieu"
	if dieu_chinh.get("la_dieu_chinh") and hd.get("docstatus") == 0 and nhom not in ("huy", "xong"):
		nhom = "cho_ghi_so"
	return {
		"hd": hd,
		"hddt": hddt,
		"dieu_chinh": dieu_chinh,
		"thay_the": _thay_the(name, cong_ty),
		"dong": dong,
		"da_noi": _da_noi(dong),
		"phieu_da_noi": da_noi_ds,
		"goi_y": gy,
		# Bộ phiếu máy ghép sẵn: "khop" là đúng số từng món, "du"/"thieu" thì người xem lại.
		"may_chon": chon.get("phieu") or [],
		"giao_du_cho": (nhan_du.cho_duyet(hd.get("supplier"), cong_ty=cong_ty) if chi_doc else nhan_du.cho_duyet(hd.get("supplier"))) if (gy or not da_noi_ds) and hd.get("docstatus") == 0 else [],
		"may_chon_kieu": chon.get("kieu") or "",
		"may_noi": cint(frappe.db.get_value("Purchase Invoice", name, "vgb_may_noi"))
			if nhan_du.co_o("Purchase Invoice", "vgb_may_noi") else 0,
		"nhom": nhom,
		"noi_cu": noi_cu,
		"viec_in": _viec_in(name),
		"ho_so_chi": ho_so_chi,
		"lam_duoc": 1 if _lam_duoc() else 0,
		# Man hinh phai biet de an nut "Khop va ghi so" di, khong thi Uyen
		# bam roi moi biet minh khong duoc phep - mot vong lam viec vut di.
		"ghi_so_duoc": 1 if _ghi_so_duoc() else 0,
		"nguong_lech": NGUONG_LECH,
	}


@frappe.whitelist()
def so_sanh(name, phieu=None):
	from vagabond.quyen_vao import kiem_doc_o
	kiem_doc_o("DCM", _kiem_quyen)
	ct = _cong_ty_doc()
	return _doc_so_sanh(name=name, phieu=phieu, cong_ty=ct, chi_doc=ct is not None)


def _doc_so_sanh(name, phieu=None, cong_ty=None, chi_doc=False):
	"""Doi chieu tung mon giua hoa don va cac phieu nhap duoc chon."""
	if isinstance(phieu, str):
		phieu = frappe.parse_json(phieu or "[]")
	phieu = [str(p).strip() for p in (phieu or []) if str(p).strip()]
	if chi_doc:
		_kiem_hd_doc(name, cong_ty)
	hd = frappe.db.get_value(
		"Purchase Invoice", name, ["name", "supplier", "total", "docstatus"], as_dict=True
	)
	if not hd:
		frappe.throw("Không có hoá đơn %s." % name)
	if chi_doc:
		for p in phieu:
			if not _phieu_doc_duoc(p, cong_ty, hd.get("supplier")):
				frappe.throw("Phiếu nhập không thuộc công ty và nhà cung cấp của hoá đơn.", frappe.PermissionError)
	dieu_chinh = _dieu_chinh(name, cong_ty=cong_ty) if chi_doc else _dieu_chinh(name)
	if dieu_chinh.get("la_dieu_chinh"):
		frappe.throw("Tờ %s là hoá đơn điều chỉnh, chỉ sửa tiền của tờ gốc nên không đối chiếu "
			"với phiếu nhập. Mở tờ gốc để đối chiếu." % name)
	# v666: tờ gốc có hoá đơn điều chỉnh thì so với phiếu nhập bằng TIỀN SAU
	# ĐIỀU CHỈNH (Gourmet Partner 33387 + 39339 = đúng phiếu PNK-2026-00803).
	tien_dc = flt(dieu_chinh.get("tien_dieu_chinh"))
	dong = _dong_hd(name)
	if chi_doc:
		_loc_noi_doc(dong, cong_ty, hd.get("supplier"))

	if chi_doc:
		# Cùng tập gợi ý và phiếu đã nối mà màn chi tiết công bố.
		gy, _ = _goi_y(hd, dong, cong_ty=cong_ty)
		hop_le = {p["name"] for p in gy} | {r.get("purchase_receipt") for r in dong}
		if set(phieu) - hop_le:
			frappe.throw("Phiếu nhập không nằm trong danh sách đối chiếu của hoá đơn.", frappe.PermissionError)
	for p in ([] if chi_doc else phieu):
		if frappe.db.get_value("Purchase Receipt", p, "supplier") != hd["supplier"]:
			frappe.throw("Phiếu nhập %s không phải của nhà cung cấp này." % p)

	# SO VOI LUONG CON LAI, KHONG SO VOI LUONG DA NHAN (issue #252, 10/09/2026).
	#
	# HĐ 3019 của LARAFARM: phiếu PNK-2026-00043 nhận 5 hộp dâu, một hoá
	# đơn khác đã ghi sổ lấy 3 hộp. Màn này cộng nguyên 5 hộp và 995.000 đ
	# của phiếu nên báo "Khớp 0 đ", trong khi bước ghi sổ (đúng) chỉ còn
	# thấy 2 hộp và chặn. Cùng một nguồn lượng với bước nối và bước ghi sổ:
	# `_kho_con_lai_tu_dong`.
	kho_pnk = (_kho_con_lai_tu_dong(name, dong, phieu, cong_ty=cong_ty)
		if chi_doc else _kho_con_lai_tu_dong(name, dong, phieu))
	tien_pnk = 0.0
	tien_pnk_goc = 0.0
	hd_da_dung = set()
	for ds in kho_pnk.values():
		for x in ds:
			# Tien con lai cua dong phieu = gia moi don vi kho x luong con
			# lai ngoai to nay. Phieu chua ai lay thi bang dung amount.
			tien_pnk += dvt_mua.gia_moi_don_vi_kho(x.get("rate"), x["hs"]) * max(0, flt(x["con_ngoai"]))
			tien_pnk_goc += dvt_mua.gia_moi_don_vi_kho(x.get("rate"), x["hs"]) * x["nhan"]
			hd_da_dung.update(_ten_hd_da_dung(x))
	# Tong tien lam tron ve dong, khop voi cach ERPNext ghi `total`.
	tien_pnk = flt(tien_pnk, 0)

	# v1053: số trên phiếu giao, món nào đọc đủ mọi đợt mới có.
	from vagabond import lech_phieu_giao

	giao = lech_phieu_giao.gom_giao(lech_phieu_giao.gan_sl_giao([x for ds in kho_pnk.values() for x in ds]))
	ra = []
	con = {k: list(v) for k, v in kho_pnk.items()}
	theo_ten = {x["name"]: x for ds in kho_pnk.values() for x in ds}
	ton_hd_mon = {}
	for r in dong:
		if r.get("item_code"):
			ton_hd_mon[r["item_code"]] = ton_hd_mon.get(r["item_code"], 0.0) + dvt_mua.ton(
				r.get("qty"), dvt_mua.he_so(r.get("conversion_factor")))
	for r in dong:
		ds = con.get(r["item_code"]) or []
		hs_hd = dvt_mua.he_so(r.get("conversion_factor"))
		hs_pnk = dvt_mua.he_so(ds[0].get("conversion_factor")) if ds else hs_hd
		dvt_kho = r.get("stock_uom") or (ds[0].get("stock_uom") if ds else "") or ""
		# So luong va don gia deu quy ve DON VI KHO truoc khi tru nhau. Truoc
		# v315 cho nay tru thang "4" voi "4" ma khong nhin don vi, nen mot
		# dong 4 Gram doi dien 4 Tui van hien ra la khop so luong.
		ton_hd = dvt_mua.ton(r.get("qty"), hs_hd)
		# Luong phieu nhap CON LAI cho to nay: con lai ngoai to nay, cong
		# lai phan cac dong khac cua chinh to nay chua tinh (moi dong hoa
		# don nhin phan con cua phieu sau khi tru hoa don khac).
		ton_nhan = sum(flt(x.get("nhan")) for x in ds)
		ton_pnk = sum(max(0, flt(x["con_ngoai"])) for x in ds)
		da_dung_dong = sorted({t for x in ds for t in _ten_hd_da_dung(x)})
		# Dong da noi ma dong phieu no tro toi da bi to khac ghi so chiem:
		# dau noi cu mat hieu luc. Bao ra, va nut noi lai se tu go.
		noi_cu = 0
		if (r.get("pr_detail") or "") in theo_ten:
			x = theo_ten[r["pr_detail"]]
			if flt(x.get("con_tho", 0)) < -0.0001:
				noi_cu = 1
				da_dung_dong = sorted(set(da_dung_dong) | set(_ten_hd_da_dung(x)))
		gia_kho_hd = dvt_mua.gia_moi_don_vi_kho(r.get("rate"), hs_hd)
		gia_kho_pnk = dvt_mua.gia_moi_don_vi_kho(ds[0].get("rate"), hs_pnk) if ds else 0.0
		# MOT phep xet dung chung voi phep noi. Truoc 27/08/2026 hai cho xet
		# khac nhau nen man hinh bao khop ma nut noi lai tu choi.
		xet = (
			dvt_mua.xet_don_vi(r.get("uom"), hs_hd, ds[0].get("uom"), hs_pnk)
			if ds
			else dvt_mua.DVT_KHOP
		)
		lech_dvt = 1 if xet == dvt_mua.DVT_LECH else 0
		khac_ten_dvt = 1 if xet == dvt_mua.DVT_KHAC_TEN else 0
		ra.append(
			{
				"idx": r["idx"],
				"item_code": r["item_code"],
				"item_name": r["item_name"],
				"sl_hd": flt(r["qty"]),
				"gia_hd": flt(r["rate"]),
				"tien_hd": flt(r["amount"]),
				# Con lai cho to nay, tinh theo don vi mua cua phieu. So da
				# nhan de rieng, de man hinh noi "da nhan 5, con 2".
				"sl_pnk": (ton_pnk / hs_pnk) if (ds and hs_pnk) else 0.0,
				"sl_pnk_nhan": sum(flt(x["qty"]) for x in ds),
				"sl_giao": (giao[ds[0]["item_code"]] / hs_pnk) if (ds and hs_pnk and ds[0]["item_code"] in giao) else None,
				"da_dung_hd": da_dung_dong,
				"noi_cu": noi_cu,
				"gia_pnk": flt(ds[0]["rate"]) if ds else 0.0,
				"dvt_hd": r.get("uom") or "",
				"dvt_pnk": (ds[0].get("uom") or "") if ds else "",
				"dvt_kho": dvt_kho,
				# Codex #358 vòng 23: đọc Ô RIÊNG trước, đừng dò lại mô tả.
				# Tên hàng "Hạt dẻ (500g)" mà hoá đơn không ghi đơn vị thì dò
				# mô tả ra "500g", rồi nút Khai đơn vị ghi vĩnh viễn một quy
				# đổi "500g" bịa vào Món.
				# Ô uom của dòng ĐÃ có mã là đơn vị của MÌNH, không phải
				# đơn vị nhà cung cấp ghi, nên không lấy làm chỗ lùi: nói
				# "nhà cung cấp ghi Chai" trong khi họ không ghi gì cũng là
				# bịa. Không đọc ra thì để trống.
				"dvt_ncc": dvt_mua.dvt_ncc_cua_dong(
					r.get("description"), None,
					r.get("ten_hang_ncc"), r.get("vgb_dvt_ncc")),
				# Dấu "máy đoán": dòng còn dấu là dòng CHỜ CHỐT, app dựa vào
				# đây để hiện nút Gắn mã dù ô mã đã có chữ (Codex #358).
				"vgb_mon_may_doan": str(r.get("vgb_mon_may_doan") or "").strip(),
				"ton_hd": ton_hd,
				"ton_pnk": ton_pnk,
				"gia_kho_hd": gia_kho_hd,
				"gia_kho_pnk": gia_kho_pnk,
				"lech_dvt": lech_dvt,
				# Cung so luong, chi khac cai ten. Khong phai loi, phep noi tu
				# doi ten cho khop. Van tra ra de man hinh noi cho nguoi ta biet.
				"khac_ten_dvt": khac_ten_dvt,
				"co_phieu": 1 if ds else 0,
				# He so cua dong phieu nhap. Man hinh dung no de DE XUAT he
				# so khi khai don vi cua nha cung cap vao mon: hai ben cung
				# so luong thi don vi cua ho bang don vi cua minh. Chi de
				# xuat, nguoi van phai go. Xem `khai_don_vi` cuoi tep nay.
				"hs_pnk": flt(hs_pnk) if ds else 0.0,
				# Lech tinh theo MON, khong theo dong: hoa don ghi hai dong
				# dau (1 hop + 5 hop) doi dien mot phieu 6 hop la khop, khong
				# phai "lech -2.500" roi "lech -500" (HD 3019, 10/09/2026).
				"lech_sl": ton_hd_mon.get(r["item_code"], ton_hd) - ton_pnk,
				"lech_gia": (gia_kho_hd - gia_kho_pnk) if ds else 0.0,
				"da_noi": (r.get("purchase_receipt") or ""),
			}
		)

	# Mon nam trong phieu nhap ma hoa don khong he nhac toi: hang da ve kho
	# ma nha cung cap quen tinh tien, hoac hoa don nay chi la mot phan.
	ma_hd = {r["item_code"] for r in dong}
	thua = []
	for ma, ds in kho_pnk.items():
		if ma in ma_hd:
			continue
		# Dong phieu da bi hoa don khac lay het thi khong con la "thua":
		# no khong con gi de to nay tinh tien nua.
		con_lai = sum(max(0, flt(x["con_ngoai"])) for x in ds)
		if con_lai <= 0.0001:
			continue
		thua.append(
			{
				"item_code": ma,
				"item_name": ds[0]["item_name"],
				"sl_pnk": sum((max(0, flt(x["con_ngoai"])) / x["hs"]) if x["hs"] else 0 for x in ds),
				"tien_pnk": flt(sum(
					dvt_mua.gia_moi_don_vi_kho(x.get("rate"), x["hs"]) * max(0, flt(x["con_ngoai"]))
					for x in ds), 0),
				"dvt_pnk": ds[0].get("uom") or "",
				"gia_pnk": flt(ds[0].get("rate")),
			}
		)

	# DONG HOA DON KHONG CO TRONG PHIEU, MA PHIEU LAI CO MON KHONG AI NHAC:
	# hai ben rat co the la MOT mon goi hai ten (LARAFARM 10/09/2026: hoa
	# don ghi "Dau Nhat size 49 hop 500g", phieu ghi "Trai dau tuoi Da Lat",
	# cung 5 Hop x 135.000). Chi ra cai goi y do, nguoi bam mot nut la xong,
	# thay vi doc chu "khong co trong phieu" roi bo do.
	for r in ra:
		if r.get("co_phieu"):
			continue
		gy = [
			t for t in thua
			if abs(flt(t["sl_pnk"]) - flt(r["sl_hd"])) < 0.0001
			and abs(flt(t["gia_pnk"]) - flt(r["gia_hd"])) < 0.5
		]
		r["goi_y_phieu"] = [
			{"item_code": t["item_code"], "item_name": t["item_name"]} for t in gy
		]

	# v1012: một dòng hoá đơn gộp nhiều mã của phiếu nhập (nến số 0, 1, 2).
	tach = goi_y_tach(dong, kho_pnk) if flt(hd["total"]) > 0 and cint(hd["docstatus"]) == 0 else {}
	for r in ra:
		if r["idx"] in tach:
			r["goi_y_tach"] = [{
				"pr": x["name"], "item_code": x["item_code"], "item_name": x["item_name"],
				"sl": flt(x["con"]) / x["hs"], "dvt": x.get("uom") or "",
			} for x in tach[r["idx"]]]

	so_lech_dvt = len([r for r in ra if r.get("lech_dvt")])
	so_khac_ten_dvt = len([r for r in ra if r.get("khac_ten_dvt")])
	so_noi_cu = len([r for r in ra if r.get("noi_cu")])
	# MỘT nguồn cho tiền sau điều chỉnh (hd_dieu_chinh), màn hình đọc lại số này.
	from vagabond import hd_dieu_chinh
	tien_hd_sau = hd_dieu_chinh.tien_sau_dieu_chinh(hd["total"], dieu_chinh.get("cac_to"))
	return {
		"dong": ra,
		"thua": thua,
		"tien_hd": flt(hd["total"]),
		"tien_dieu_chinh": tien_dc,
		"tien_hd_sau": tien_hd_sau,
		"cac_to_dieu_chinh": dieu_chinh.get("cac_to") or [],
		"tien_pnk": tien_pnk,
		"tien_pnk_goc": flt(tien_pnk_goc, 0),
		"lech_tien": tien_hd_sau - tien_pnk,
		# Lech don vi thi khong bao gio duoc coi la khop, du tien co bang nhau
		# tuyet doi: tien bang nhau ma so luong lech mot nghin lan la ca that
		# ngay 26/08/2026, doc `vagabond/dvt_mua.py`.
		# Dau noi cu mat hieu luc cung khong khop: ghi so la bi chan ngay.
		"khop": 1
		if abs(tien_hd_sau - tien_pnk) <= NGUONG_LECH and not thua and not so_lech_dvt
		and not so_noi_cu
		else 0,
		"so_lech_dvt": so_lech_dvt,
		"so_khac_ten_dvt": so_khac_ten_dvt,
		"so_noi_cu": so_noi_cu,
		"hd_da_dung": sorted(hd_da_dung),
		"vuot_lech_gia_duoc": 1 if _vuot_lech_gia_duoc() else 0,
		"nguong_lech": NGUONG_LECH,
	}


def _doi_ten_don_vi(dong, phieu):
	"""Doi ten don vi cua dong hoa don theo dong phieu nhap. True neu doi duoc.

	CHI goi khi da xac dinh hai ben cung so luong quy ve kho, tuc la he so
	bang nhau. Khi do doi ten khong lam so luong that xe dich mot ly nao:
	`stock_qty` van bang `qty` nhan he so, ma he so giu nguyen.

	Van kiem danh muc Mon co khai don vi do khong. Dat mot don vi ma Mon
	chua khai la ERPNext tu tinh lai he so theo cach cua no, va cai gia phai
	tra la sai so luong ton kho - dung cai minh dang tranh.
	"""
	dvt = (phieu.get("uom") or "").strip()
	if not dvt:
		return False
	ma = (dong.get("item_code") or "").strip()
	if not ma:
		return False
	hs = frappe.db.get_value(
		"UOM Conversion Detail", {"parent": ma, "uom": dvt}, "conversion_factor"
	)
	if not hs:
		return False
	if abs(dvt_mua.he_so(hs) - dvt_mua.he_so(phieu.get("hs"))) > 1e-9:
		return False
	dong.uom = dvt
	dong.conversion_factor = flt(hs)
	return True


def _khong_qua_kho(item_code):
	"""Dong nay co di qua kho khong. Khong thi dung doi hoi phieu nhap.

	ANH VIET 31/08/2026
	--------------------------------------------------------------------
	*"Chi can co dong phi dich vu van chuyen la da bi lech ngay roi va he
	thong khong cho phep noi hoa don voi PNK do vi ben PNK khong co dong
	phi dich vu van chuyen va cac dong phu phi khac?"*

	Dung y nguyen. Va do la mot be tac CAU TRUC chu khong phai loi vat.

	Phi ship, phi dich vu, van phong pham KHONG BAO GIO nam trong phieu
	nhap kho, vi chung khong phai hang ton kho. Ma phep noi cu doi MOI dong
	phai tim ra phieu, tim khong ra la nem loi cho ca to. Nghia la he to
	hoa don nao co mot dong phi la to do VINH VIEN khong noi duoc. Hoa don
	7100 cua An Phu dung hai dong: mot dong cherry va mot dong phi ship.

	Nen phai tach hai loai dong:
	  - Dong KHONG qua kho: khong doi phieu, khong bao loi, cho di tiep.
	  - Dong CO qua kho ma chua noi: van noi ra, va van chan luc GHI SO
	    (khong co phieu thi gia von sai), nhung KHONG chan buoc noi.
	"""
	ma = str(item_code or "").strip()
	if not ma:
		# Chua gan ma hang thi chua biet no la gi. Khong doan la hang, cung
		# khong doan la phi. Cho di tiep o buoc noi, con ghi so thi da co
		# hang rao rieng.
		return True
	try:
		return not cint(frappe.db.get_value("Item", ma, "is_stock_item"))
	except Exception:
		return False


def chia_luong_vao_phieu(can, ds):
	"""#227: một dòng 2.400 PCS có thể thuộc ba lần nhận 800 PCS.

	Lập đủ kế hoạch trước khi trừ lượng, thiếu thì không chia dở dòng.
	"""
	if can <= 0 or sum(max(0, r["con"]) for r in ds) < can - 0.0001:
		return []
	ra = []
	for r in ds:
		lay = min(can, max(0, r["con"]))
		if lay > 0:
			ra.append((r, lay))
			can -= lay
		if can <= 0.0001:
			break
	return ra


# Tách một dòng hoá đơn theo nhiều mã: đơn giá mỗi dòng phiếu nhập chỉ được
# cách đơn giá hoá đơn ngần này, xa hơn thì không coi là cùng một mặt hàng.
LECH_GIA_TACH = 0.2
# Phiếu có nhiều món chưa ai nhắc tới hơn thế thì ghép số chỉ là trùng hợp.
MON_TACH_TOI_DA = 10


def goi_y_tach(dong, kho):
	"""Dòng hoá đơn nào là NHIỀU mã của phiếu nhập gộp lại. THUẦN.

	Ca nến sinh nhật (12/2026): nhà cung cấp gộp nến số 0, 1, 2 thành một dòng
	200 cái, kho nhận ba mã 100 + 50 + 50 Hộp. Một dòng hoá đơn chỉ trỏ được
	một dòng phiếu nhập và phải cùng mã, nên không có đường nối.

	`dong`: các dòng hoá đơn; `kho`: {mã: [dòng phiếu còn lượng]} của
	`_kho_con_lai`. Trả {idx của dòng: [dòng phiếu...]}.

	Chỉ gợi ý khi chắc: dòng chưa nối; các dòng phiếu cùng đơn vị, từ hai mã
	trở lên, còn đúng bằng số lượng trên hoá đơn khi cộng lại; mã đang gắn trên
	dòng phải nằm trong đó; mã khác thì không dòng hoá đơn nào nhắc tới; đơn giá
	gần nhau; và chỉ có MỘT cách ghép. Đây là gợi ý, người bấm mới tách.
	"""
	from itertools import combinations

	so_dong_ma = {}
	for d in dong:
		ma = (d.get("item_code") or "").strip()
		so_dong_ma[ma] = so_dong_ma.get(ma, 0) + 1
	con = [r for ds in kho.values() for r in ds if flt(r.get("con")) > 0.0001]
	ra = {}
	for d in dong:
		ma = (d.get("item_code") or "").strip()
		sl, gia = flt(d.get("qty")), flt(d.get("rate"))
		if (d.get("purchase_receipt") or "").strip() or sl <= 0 or gia <= 0:
			continue
		if d.get("po_detail") or (ma and so_dong_ma[ma] > 1):
			continue

		def _sl(r):
			return flt(r["con"]) / dvt_mua.he_so(r.get("hs"))

		def _gan_gia(r):
			return abs(flt(r.get("rate")) - gia) <= gia * LECH_GIA_TACH

		cua_ma = [r for r in con if ma and r["item_code"] == ma]
		# Người đã gắn một mã mà mã đó không có trên phiếu thì giữ mã của người,
		# không thay bằng mấy mã khác chỉ vì số lượng và giá tình cờ khớp.
		if (ma and not cua_ma) or not all(_gan_gia(r) for r in cua_ma):
			continue
		if any(dvt_mua.xet_don_vi(d.get("uom"), dvt_mua.he_so(d.get("conversion_factor")),
			r.get("uom"), r["hs"]) == dvt_mua.DVT_LECH for r in cua_ma):
			continue
		khac = [r for r in con if r["item_code"] not in so_dong_ma and _gan_gia(r)]
		if len(khac) > MON_TACH_TOI_DA:
			continue
		cach = []
		for n in range(1, len(khac) + 1):
			for bo in combinations(khac, n):
				nhom = cua_ma + list(bo)
				if (len({r["item_code"] for r in nhom}) > 1
					and len({(r.get("uom") or "").strip().lower() for r in nhom}) == 1
					and abs(sum(_sl(r) for r in nhom) - sl) <= 0.0001):
					cach.append(nhom)
		if len(cach) == 1:
			ra[d.get("idx")] = cach[0]
	# Một dòng phiếu mà hai dòng hoá đơn cùng nhận thì không biết của ai.
	dem = {}
	for nhom in ra.values():
		for r in nhom:
			dem[r["name"]] = dem.get(r["name"], 0) + 1
	return {i: nhom for i, nhom in ra.items() if all(dem[r["name"]] == 1 for r in nhom)}


def cau_dong_tach(d, r, sl):
	"""Diễn giải của một dòng con: tên và số lượng gốc trên hoá đơn. THUẦN.

	KHÔNG kết thúc bằng "(đơn vị)" như dòng thường: người đã xác nhận số lượng
	hai bên là một lúc bấm tách, không còn là đơn vị chờ đối chiếu.
	"""
	ten = str(d.get("ten_hang_ncc") or d.get("item_name") or d.get("item_code") or "").strip()
	dvt = dvt_mua.dvt_ncc_cua_dong(d.get("description"), d.get("uom"), d.get("ten_hang_ncc"), d.get("vgb_dvt_ncc"))
	return "%s. Tách theo phiếu nhập %s: %g %s trong %g %s của một dòng hoá đơn." % (
		ten, r["phieu"], sl, r.get("uom") or "", flt(d.get("qty")), dvt or r.get("uom") or "")


def _tach_dong(doc, phieu, tach):
	"""Tách các dòng người vừa bấm, theo đúng gợi ý tính LẠI trên dữ liệu lúc này.

	`tach`: [{"idx": số dòng, "pr": [tên dòng phiếu nhập...]}] màn hình gửi lên.
	Khác với gợi ý vừa tính lại (phiếu đã bị tờ khác lấy, dòng đã đổi) thì dừng,
	không tách theo màn hình cũ. Trả danh sách tên dòng phiếu phải nối được.
	"""
	from vagabond import minvoice_chung_tu as mc

	if cint(doc.get("is_return")):
		frappe.throw("Tờ trả hàng không tách dòng theo phiếu nhập được.")
	goi_y = goi_y_tach(doc.items, _kho_con_lai(doc, phieu))
	chon = {cint(t.get("idx")): sorted(str(x) for x in t.get("pr") or []) for t in tach}
	for idx, pr in chon.items():
		if sorted(r["name"] for r in goi_y.get(idx) or []) != pr:
			frappe.throw("Dòng %d hoặc phiếu nhập vừa thay đổi nên chưa tách. Mở lại màn này để "
				"xem số mới rồi bấm lại." % idx, title="Số liệu vừa thay đổi")
	moi, can = [], []
	for d in list(doc.items):
		nhom = goi_y[d.idx] if d.idx in chon else None
		if not nhom:
			moi.append(d)
			continue
		goc = d.as_dict()
		sl_ds = [flt(r["con"]) / dvt_mua.he_so(r["hs"]) for r in nhom]
		gia_ds = mc.gia_cac_dong_chia(goc.get("qty"), sl_ds, flt(goc.get("rate")), *_do_chinh_xac_cua(doc))
		for i, (r, sl, gia) in enumerate(zip(nhom, sl_ds, gia_ds)):
			if i == 0:
				con = d
			else:
				ban = dict(goc)
				for o in ("name", "idx", "parent", "parenttype", "parentfield"):
					ban.pop(o, None)
				con = doc.append("items", ban)
			con.item_code, con.item_name = r["item_code"], r.get("item_name") or r["item_code"]
			con.uom, con.stock_uom = r.get("uom"), r.get("stock_uom")
			con.conversion_factor = r["hs"]
			con.qty, con.stock_qty = sl, sl * r["hs"]
			con.rate = con.price_list_rate = gia
			con.amount = sl * gia
			con.vgb_mon_may_doan = ""
			con.ten_hang_ncc = str(goc.get("ten_hang_ncc") or goc.get("item_name") or "")[:dvt_mua.GIOI_HAN_TEN]
			con.description = cau_dong_tach(goc, r, sl)
			moi.append(con)
			can.append(r["name"])
	doc.set("items", moi)
	return can


# Các ô phải giống hệt nhau thì mới gộp hai dòng hoá đơn làm một: cùng món,
# cùng đơn vị và hệ số, cùng kho, cùng tài khoản, cùng mẫu thuế. Khác một ô
# là hai dòng mang hai nghĩa kế toán khác nhau, gộp là sai sổ.
_O_GOP = ("item_code", "uom", "warehouse", "expense_account", "item_tax_template",
	"cost_center", "project", "vgb_dvt_ncc")

# Dòng mang một trong các ô liên kết này là dòng có NGUỒN riêng (đơn mua,
# đơn bán, đề nghị mua, tài sản, lô, chi phí phân kỳ). Gộp là xoá liên kết
# của dòng bị bỏ (Codex #679: hai dòng nối PO-A và PO-B thành hai dòng PO-A,
# `mua_hang.xem_po` mất hoá đơn của PO-B). Dòng như vậy KHÔNG gộp.
_O_NGUON = ("purchase_order", "po_detail", "sales_order", "so_detail",
	"material_request", "material_request_item", "purchase_receipt", "pr_detail",
	"asset_location", "is_fixed_asset", "batch_no", "serial_no",
	"serial_and_batch_bundle", "enable_deferred_expense", "wip_composite_asset")


def gop_duoc_dong(d):
	"""Dòng được phép vào phép gộp hay không. THUẦN.

	Gộp là bỏ hẳn các dòng sau, nên mọi trạng thái RIÊNG của dòng bị bỏ đều
	mất theo. Hai loại trạng thái không được mất:
	  * liên kết nguồn (`_O_NGUON`);
	  * dấu Món máy đoán chưa chốt (`vgb_mon_may_doan`, hoặc lời đoán cũ
	    nằm trong mô tả): đó là hàng rào chặn ghi sổ của
	    `dvt_mua.chan_ghi_so_may_doan` (Codex #679: gộp làm mất dấu của
	    dòng 2, Nối phiếu vô tình bỏ qua bước chốt Món và quy đổi).
	"""
	if not (d.get("item_code") or "").strip():
		return False
	if any(d.get(o) for o in _O_NGUON):
		return False
	return not dvt_mua.dong_may_doan_chua_chot([d])


def khoa_gop_dong(d):
	"""Khoá để biết hai dòng hoá đơn gộp được làm một hay không. THUẦN.

	Đơn giá KHÔNG nằm trong khoá mà so riêng ở `gia_gop_duoc`, vì đơn giá đọc
	từ hoá đơn điện tử có thể lệch nhau phần lẻ cuối.
	"""
	return tuple(str(d.get(o) or "").strip() for o in _O_GOP) + (
		round(dvt_mua.he_so(d.get("conversion_factor")), 9),
		round(flt(d.get("discount_percentage")), 6),
	)


def gia_gop_duoc(ds):
	"""Các dòng cùng đơn giá (lệch dưới nửa xu) thì mới gộp. THUẦN."""
	gia = [flt(d.get("rate")) for d in ds]
	return bool(gia) and max(gia) - min(gia) < 0.005


def gop_dong_cung_ma(dong, dp, khoa_them=None):
	"""Gộp các dòng hoá đơn cùng món, cùng đơn vị, cùng đơn giá. THUẦN.

	CA THẬT COMCO HDM-26-11-00140 (Thu mua báo 08/12/2026)
	--------------------------------------------------------------------
	Hoá đơn tách cà phê mix thành hai dòng 3 Kg và 7 Kg cùng đơn giá, cả
	hai gắn cùng một mã cà phê. Phiếu nhập PNK-2026-00639 nhận 10 Kg trên
	MỘT dòng. Máy nối cả hai dòng hoá đơn vào cùng dòng phiếu đó, và ERPNext
	v16 chặn: PurchaseInvoice.validate_with_previous_doc đặt "Purchase
	Receipt Item" là is_child_table mà KHÔNG có allow_duplicate_prev_row_id
	(khác "Purchase Order Item"), nên TransactionBase ném "Duplicate row
	{0} with same {1}". Thu mua kẹt, không có đường ra.

	Nên gộp hai dòng đó làm một trước khi nối. Dòng gộp giữ đúng tổng số
	lượng, và thành tiền phải bằng ĐÚNG tổng thành tiền máy ghi của các
	dòng gốc, tới từng đồng. Không ra đúng thì không gộp, để bước nối báo
	rõ bằng tiếng Việt.

	`dong`: các dòng CHƯA nối phiếu, theo thứ tự trên tờ. `dp`: số lẻ (đơn
	giá, tiền, số lượng) của tờ. `khoa_them(d)`: phần khoá thêm của dòng (v991:
	tên hãng khi phiếu nhập tách theo hãng). Trả về danh sách nhóm
	[(dong_giu, [dong_bo...], sl, gia, tien)], chưa đổi gì trên dòng.
	"""
	from vagabond import minvoice_chung_tu as mc

	nhom = {}
	thu_tu = []
	for d in dong:
		if not gop_duoc_dong(d):
			continue
		k = khoa_gop_dong(d) + ((khoa_them(d),) if khoa_them else ())
		if k not in nhom:
			nhom[k] = []
			thu_tu.append(k)
		nhom[k].append(d)
	ra = []
	for k in thu_tu:
		ds = nhom[k]
		if len(ds) < 2 or not gia_gop_duoc(ds):
			continue
		if any(flt(d.get("qty")) <= 0 for d in ds):
			continue
		dp_gia, dp_tien = dp[0], dp[1]
		dp_sl = dp[2] if len(dp) > 2 else None
		sl = flt(sum(flt(d.get("qty")) for d in ds), dp_sl)
		tien = flt(sum(mc.tien_dong_may_ghi(d.get("qty"), d.get("rate"), dp_gia, dp_tien, dp_sl)
			for d in ds), dp_tien)
		gia = mc.gia_cho_dung_thanh_tien(sl, flt(ds[0].get("rate")), tien, dp_gia, dp_tien, dp_sl)
		if abs(mc.tien_dong_may_ghi(sl, gia, dp_gia, dp_tien, dp_sl) - tien) > 0.0001:
			continue
		ra.append((ds[0], ds[1:], sl, gia, tien))
	return ra


def cau_trung_dong_phieu(idx, ten, idx_kia, phieu):
	"""Câu báo khi hai dòng hoá đơn cùng rơi vào một dòng phiếu nhập. THUẦN.

	Thay câu lõi "Duplicate row 2 with same Purchase Receipt Item" bằng việc
	cần làm. Tới được đây là hai dòng KHÔNG gộp được (khác đơn giá, kho, tài
	khoản hoặc thuế), nên thường là gắn nhầm mã.
	"""
	return ("Dòng %d: món %s cùng mã hàng với dòng %d và cùng rơi vào một dòng "
		"của phiếu nhập %s, nhưng hai dòng khác đơn giá (hoặc khác kho, tài khoản, "
		"thuế) nên máy không gộp được. Nếu là hai món khác nhau: nhờ kế toán mở tờ "
		"nháp, bấm \"Sửa mã theo hóa đơn gốc\" để chọn đúng món cho dòng này, rồi "
		"nối lại. Nếu đúng là một món: nhờ kế toán xem lại đơn giá hai dòng với "
		"hoá đơn."
		% (idx, ten, idx_kia, phieu))


def cau_dong_gop(dau, bo):
	"""Dòng diễn giải ghi lại các dòng hoá đơn gốc đã gộp. THUẦN."""
	phan = []
	for d in [dau] + list(bo):
		# Ten nha cung cap ghi (ten_hang_ncc), cung thu tu voi
		# dung_lai_hddt.ten_ncc_cua_dong: item_name da bi doi theo Mon.
		ten = str(d.get("ten_hang_ncc") or d.get("item_name") or d.get("item_code") or "").strip()
		phan.append("%s %g %s" % (ten,
			flt(d.get("qty")), d.get("uom") or ""))
	return "Gộp %d dòng hoá đơn cùng mã, cùng đơn giá: %s." % (len(phan), "; ".join(phan))


def _da_dung_o_hoa_don_khac(kho, ten_hd, cong_ty=None):
	"""Hoá đơn ĐÃ GHI SỔ nào đang chiếm lượng của từng dòng phiếu nhập.

	Đây là nguồn duy nhất cho câu hỏi "dòng phiếu nhập này còn bao nhiêu"
	(issue #252, HĐ 3019 và 2900 của LARAFARM, 10/09/2026). Trước đó màn
	so sánh cộng nguyên số đã nhận của phiếu, còn bước ghi sổ lại trừ phần
	hoá đơn khác đã lấy: màn báo "Khớp 0 đ", kế toán bấm ghi sổ thì bị
	chặn "chỉ còn 1000 đơn vị kho". Hai chỗ đọc hai con số khác nhau là
	cái sinh ra lỗi, nên gom về đây, mọi chỗ cùng gọi.

	Ghi vào từng dòng của `kho`:
	  con_ngoai  lượng còn lại sau các hoá đơn khác đã ghi sổ (đơn vị kho)
	  da_dung    danh sách (tên hoá đơn, lượng) đã lấy
	"""
	for r in kho.values():
		r["con_ngoai"] = dvt_mua.ton(r.get("qty"), r["hs"])
		r["da_dung"] = []
	if not kho:
		return kho
	loc = {"pr_detail": ["in", list(kho)], "docstatus": 1}
	if ten_hd:
		loc["parent"] = ["!=", ten_hd]
	if cong_ty is not None:
		loc["parent"] = ["in", frappe.get_all("Purchase Invoice",
			filters={"company": cong_ty, "docstatus": 1, **({"name": ["!=", ten_hd]} if ten_hd else {})},
			pluck="name", limit_page_length=0)]
	for d in frappe.get_all("Purchase Invoice Item", filters=loc,
		fields=["parent", "pr_detail", "qty", "uom", "conversion_factor"], limit_page_length=0):
		r = kho.get(d.pr_detail)
		if not r:
			continue
		luong = luong_da_ghi(d, r)
		r["con_ngoai"] -= luong
		r["da_dung"].append((d.get("parent") or "", luong))
	return kho


def _con_lai_cua_dong(dong, cong_ty=None):
	"""Điền hs, nhan, con_ngoai cho các dòng phiếu nhập đọc rời (`_dong_pnk`)."""
	for r in dong:
		r["hs"] = dvt_mua.he_so(r.get("conversion_factor"))
		r["nhan"] = dvt_mua.ton(r.get("qty"), r["hs"])
	kho = {r["name"]: r for r in dong}
	_da_dung_o_hoa_don_khac(kho, None, cong_ty=cong_ty) if cong_ty is not None else _da_dung_o_hoa_don_khac(kho, None)
	return dong


def _dong_kho(phieu):
	"""Các dòng của những phiếu nhập được chọn, khoá theo tên dòng."""
	kho = {}
	for p in dict.fromkeys(phieu):
		for r in _dong_pnk(p):
			r["phieu"] = p
			r["hs"] = dvt_mua.he_so(r.get("conversion_factor"))
			r["nhan"] = dvt_mua.ton(r.get("qty"), r["hs"])
			kho[r["name"]] = r
	return kho


def _kho_con_lai_tu_dong(ten_hd, cac_dong, phieu, cong_ty=None):
	"""Lượng còn lại của từng dòng phiếu nhập, sau hoá đơn khác VÀ sau
	những dòng của chính tờ này đã nối.

	`con_tho` giữ số âm khi tờ này đang nối quá lượng còn lại: đó là dấu
	hiệu dòng nối cũ đã bị hoá đơn khác ghi sổ chiếm mất (hai tờ nháp cùng
	trỏ một phiếu, tờ kia ghi sổ trước). `con` thì không âm, để phép chia
	lượng dùng.

	v1021: dòng chưa nối mang mã theo hãng mà phiếu mang mã chung (hay ngược
	lại) thì đổi mã dòng theo phiếu ngay ở đây, sau khi đã biết mã nào còn lượng, để màn so sánh, bước tách dòng
	và bước nối cùng nhìn một mã.
	"""
	kho = (_da_dung_o_hoa_don_khac(_dong_kho(phieu), ten_hd, cong_ty=cong_ty)
		if cong_ty is not None else _da_dung_o_hoa_don_khac(_dong_kho(phieu), ten_hd))
	for r in kho.values():
		r["con"] = r["con_ngoai"]
		r["cua_to_nay"] = 0.0
	for d in cac_dong:
		if d.get("purchase_receipt") and d.get("pr_detail") in kho:
			r = kho[d.get("pr_detail")]
			luong = luong_da_ghi(d, r)
			r["con"] -= luong
			r["cua_to_nay"] += luong
	ra = {}
	for r in kho.values():
		r["con_tho"] = r["con"]
		r["con"] = max(0, r["con"])
		ra.setdefault(r["item_code"], []).append(r)
	from vagabond.hang_duoc_mua import doi_ma_theo_phieu

	doi_ma_theo_phieu(cac_dong, kho.values())
	return ra


def _kho_con_lai(doc, phieu):
	"""Trừ số lượng đã ghi hoá đơn, không suy số lượng từ billed_amt/giá.

	ERPNext PurchaseInvoice.validate_with_previous_doc so item/uom với
	pr_detail. Mỗi dòng PI chỉ có một pr_detail; phải chia dòng khi ghép
	nhiều lần nhận. Giá hoá đơn vẫn giữ, chênh giá đi cửa kiểm hiện có.
	"""
	return _kho_con_lai_tu_dong(doc.name, doc.items, phieu)


def _ten_hd_da_dung(r):
	"""Tên các hoá đơn đã ghi sổ đang chiếm dòng phiếu nhập này, không lặp."""
	return sorted({t for t, _ in (r.get("da_dung") or []) if t})


def _go_noi_cu(doc, kho):
	"""Gỡ những dòng nối vào phiếu nhập mà lượng đó đã bị hoá đơn khác ghi sổ.

	Ca thật 10/09/2026: HĐ 3019 nối PNK-2026-00043 từ hôm trước, sau đó
	một tờ khác ghi sổ lấy 3 trong 5 hộp dâu của phiếu đó. Tờ 3019 vẫn
	giữ dấu nối cũ, màn báo khớp, kế toán bấm ghi sổ thì bị chặn mà không
	có đường ra. Nay hễ bấm nối lại là máy tự gỡ dấu nối đã mất hiệu lực
	rồi chia lại lượng theo những gì còn thật; dòng nào không còn phiếu
	thì báo rõ tên hoá đơn đã lấy.

	Chỉ gỡ dòng của CHÍNH tờ này, chỉ khi còn nháp, không đụng phiếu nhập
	hay hoá đơn đã ghi sổ. Trả về danh sách câu báo.
	"""
	bao = []
	for ds in kho.values():
		for r in ds:
			if r.get("con_tho", 0) >= -0.0001 or not r.get("cua_to_nay"):
				continue
			ten_hd = ", ".join(_ten_hd_da_dung(r)) or "hoá đơn khác"
			for d in doc.items:
				if d.get("pr_detail") != r["name"]:
					continue
				d.purchase_receipt = None
				d.pr_detail = None
				bao.append(
					"Dòng %d: món %s từng nối vào %s, nhưng %s đã ghi sổ lấy mất "
					"lượng đó (phiếu còn %g %s). Đã gỡ dấu nối cũ để chia lại."
					% (d.idx, d.item_name or d.item_code, r["phieu"], ten_hd,
						max(0, r["con_ngoai"]), r.get("stock_uom") or ""))
			r["con"] = max(0, r["con_ngoai"])
			r["con_tho"] = r["con"]
			r["cua_to_nay"] = 0.0
	return bao


def _do_chinh_xac_cua(doc):
	"""Số lẻ (đơn giá, tiền, số lượng) máy sẽ dùng cho tờ này khi lưu."""
	from vagabond import minvoice_chung_tu as mc
	from vagabond.dung_lai_hddt import _goc

	try:
		goc = _goc(doc.get("custom_minvoice_id"))
	except Exception:
		goc = None
	return mc.do_chinh_xac(doc, goc)


def _gop_truoc_khi_noi(doc, kho):
	"""Gộp dòng cùng món, cùng giá khi tổng của chúng nằm vừa phiếu nhập.

	Xem `gop_dong_cung_ma`. Chỉ gộp dòng CHƯA nối, chỉ khi phiếu đang chọn
	còn đủ lượng cho cả nhóm: không vừa thì gộp cũng chẳng nối được, giữ
	nguyên tờ như hoá đơn. Trả về câu báo cho màn hình.
	"""
	cho = [d for d in doc.items if not (d.get("purchase_receipt") or "").strip()]
	ten_nhom = {}
	for d in cho:
		if gop_duoc_dong(d):
			ten_nhom.setdefault(khoa_gop_dong(d), []).append(d.get("ten_hang_ncc"))
	if not any(len(t) > 1 for t in ten_nhom.values()):
		return []

	def _hang(d):
		# v991: phiếu nhập tách theo hãng thì chỉ gộp các dòng hoá đơn cùng hãng.
		return ten_hang_ncc.khoa_gop_hang(d.get("ten_hang_ncc"), ten_nhom.get(khoa_gop_dong(d)),
			kho.get(d.get("item_code"), []))

	bao = []
	bo_het = []
	for dau, bo, sl, gia, tien in gop_dong_cung_ma(cho, _do_chinh_xac_cua(doc), _hang):
		hs = dvt_mua.he_so(dau.get("conversion_factor"))
		ds = [dict(r) for r in kho.get(dau.get("item_code"), [])
			if dvt_mua.xet_don_vi(dau.get("uom"), hs, r.get("uom"), r["hs"]) != dvt_mua.DVT_LECH]
		if not chia_luong_vao_phieu(dvt_mua.ton(sl, hs), ds):
			continue
		cau = cau_dong_gop(dau, bo)
		dau.qty = sl
		dau.rate = gia
		dau.price_list_rate = gia
		dau.amount = tien
		mo_ta = (dau.get("description") or "").strip()
		# Câu gộp đặt TRƯỚC mô tả cũ: đuôi "(đơn vị)" của mô tả là chỗ
		# dvt_mua.dvt_tren_hoa_don đọc lại đơn vị gốc của nhà cung cấp.
		dau.description = (cau + "<br>" + mo_ta) if mo_ta else cau
		bo_het.extend(bo)
		bao.append("Dòng %d: %s" % (dau.idx, cau))
	if bo_het:
		bo_id = {id(x) for x in bo_het}
		doc.set("items", [x for x in doc.items if id(x) not in bo_id])
	return bao


def _xep_theo_hang(doc, d, ds):
	"""v991: một mã nhiều hãng, thử nối dòng phiếu nhập đúng tên hàng trước."""
	return ten_hang_ncc.xep_dong_nhap(ds, d.get("ten_hang_ncc"),
		flt(d.get("rate")) / dvt_mua.he_so(d.get("conversion_factor")),
		[x.get("ten_hang_ncc") for x in doc.items
			if x is not d and x.get("item_code") == d.get("item_code") and not x.get("pr_detail")])


def _noi(doc, phieu, chi_tiet=False):
	"""Chia dòng qua các phiếu đủ lượng rồi dùng cùng cửa kiểm đơn vị/giá."""
	kho = _kho_con_lai(doc, phieu)
	da_go = _go_noi_cu(doc, kho)
	da_gop = _gop_truoc_khi_noi(doc, kho)
	# Bản kế hoạch riêng: lần nối thật bên dưới chỉ tiêu lượng đúng một lần.
	du_kien = {ma: [dict(r) for r in ds] for ma, ds in kho.items()}
	from vagabond import minvoice_chung_tu as mc
	dp = None
	dong = []
	for d in list(doc.items):
		if d.get("purchase_receipt"):
			dong.append(d)
			continue
		hs = dvt_mua.he_so(d.get("conversion_factor"))
		ds = [r for r in _xep_theo_hang(doc, d, du_kien.get(d.get("item_code"), []))
			if dvt_mua.xet_don_vi(d.get("uom"), hs, r.get("uom"), r["hs"]) != dvt_mua.DVT_LECH]
		chia = chia_luong_vao_phieu(dvt_mua.ton(d.get("qty"), hs), ds)
		if len(chia) < 2:
			dong.append(d)
			for r, sl in chia:
				r["con"] -= sl
			continue
		goc = d.as_dict()
		con = flt(d.qty)
		con_cua_dong = []
		for i, (r, sl) in enumerate(chia):
			luong = con if i == len(chia) - 1 else sl / hs
			con -= luong
			if i == 0:
				moi = d
			else:
				ban = dict(goc)
				for o in ("name", "idx", "parent", "parenttype", "parentfield"):
					ban.pop(o, None)
				moi = doc.append("items", ban)
			moi.qty = luong
			moi.amount = luong * flt(moi.rate)
			dong.append(moi)
			con_cua_dong.append(moi)
			r["con"] -= sl
		# Mỗi dòng con máy làm tròn riêng, cộng lại có thể lệch dòng gốc một
		# đồng (Codex #512: 2 x 3,85 kg bưởi ra 347.002). Chia tiền trước rồi
		# mới ra đơn giá từng dòng con, xem `gia_cac_dong_chia`.
		if dp is None:
			dp = _do_chinh_xac_cua(doc)
		gia_con = mc.gia_cac_dong_chia(
			goc.get("qty"), [c.qty for c in con_cua_dong], flt(goc.get("rate")), *dp)
		for c, g in zip(con_cua_dong, gia_con):
			if flt(c.rate) != flt(g):
				c.rate = g
				c.price_list_rate = g
				c.amount = flt(c.qty) * flt(g)
	doc.set("items", dong)
	kq = _noi_tung_dong(doc, phieu, chi_tiet, kho)
	if chi_tiet:
		kq["da_go_noi_cu"] = da_go
		kq["da_gop"] = da_gop
	return kq


def _noi_tung_dong(doc, phieu, chi_tiet=False, kho=None):
	"""Gan tung dong hoa don vao dung dong phieu nhap. Tra danh sach loi.

	Noi bua la hong ca gia von lan ton kho, nen o day thua nhan la khong
	noi duoc con hon noi sai: ma hang phai trung, va so luong tren hoa don
	khong duoc VUOT so luong con lai cua phieu.

	Tu v315 moi phep so deu quy ve DON VI KHO. Truoc do cho nay tru thang
	so luong voi so luong, nen mot dong hoa don ghi 4 GRAM doi dien mot
	dong phieu nhap 4 TUI van duoc coi la khop - lech mot nghin lan ma
	man hinh bao la chi lech gia. Doc `vagabond/dvt_mua.py`.
	"""
	if kho is None:
		kho = _kho_con_lai(doc, phieu)

	try:
		giu_gia = cint(frappe.db.get_single_value("Buying Settings", "maintain_same_rate"))
	except Exception:
		giu_gia = 0
	vuot_duoc = _vuot_lech_gia_duoc()

	# Hai ro rieng biet. `loi` giu nguyen dinh dang cu (danh sach cau chu)
	# vi `dung_lai_hddt._phieu_da_noi` dang doc kieu do. `xep` ghi them dong
	# nao la hang that - chi nhung dong do moi duoc chan luc ghi so.
	loi = []
	xep = []

	def _ghi(idx, ma, cau):
		loi.append(cau)
		xep.append({"idx": idx, "item_code": ma or "",
			"qua_kho": 0 if _khong_qua_kho(ma) else 1, "cau": cau})

	# ERPNext v16 cấm hai dòng hoá đơn trỏ cùng một dòng phiếu nhập
	# (TransactionBase.validate_with_previous_doc, "Duplicate row {0} with
	# same {1}"). Ghi lại dòng phiếu đã có chủ trên tờ để không nối trùng.
	chu_dong = {}
	for d in doc.items:
		if (d.get("purchase_receipt") or "").strip() and d.get("pr_detail"):
			chu_dong.setdefault(d.pr_detail, d.idx)

	da_noi = 0
	for d in doc.items:
		if (d.get("purchase_receipt") or "").strip():
			continue

		# DONG CHUA GAN MA HANG. Phai chan o day, TRUOC moi phep so sanh.
		#
		# Anh Viet 31/08/2026: *"Anh qua roi voi luong nay roi, cac ben khong
		# the lam viec neu cu bi loi the nay."* Va anh dung.
		#
		# Ca that HDM-26-08-00042, hoa don 6921 cua An Phu: ca ba dong DUA
		# XIEM, CHERRY CALADA va Phi ship deu co `item_code` RONG, vi ten
		# hang cua nha cung cap chua ai anh xa vao Mon nao. Phep tim phieu
		# duoi day tra cuu bang `item_code`, ma khoa rong thi khong bao gio
		# tra ra gi. Man hinh ben duoi ket luan "hang chua duoc nhap kho
		# tren he thong" - trong khi PNK-2026-00171 nam ngay do, da xac
		# nhan, co dung 2 Kg cherry cua chinh nha cung cap do.
		#
		# Cau chan doan sai con hai hon khong co cau nao: Uyen doc xong di
		# lap them phieu nhap cho mot lo hang da nhap kho roi, hoac di tim
		# quyen sua gia. Ngay 31/08 he con 9.985 tren 11.351 dong hoa don o
		# tinh trang nay, tren 2.612 to. Nghia la moi nguoi gap cau bao sai
		# nay gan nhu moi ngay.
		#
		# Nen noi dung mot cau: dong nay chua gan ma hang.
		if not (d.get("item_code") or "").strip():
			_ghi(d.idx, d.get("item_code"),
				"Dòng %d: hàng \"%s\" chưa gắn mã hàng, nên máy không biết "
				"đối chiếu với món nào trong kho. Bấm nút \"Gắn mã hàng\" "
				"ngay trên dòng này để chọn món một lần; lần sau nhà cung cấp "
				"gửi đúng tên hàng đó là máy tự nhận. Hàng không qua kho "
				"(dịch vụ, phí ship, văn phòng phẩm) thì bỏ qua bước nối "
				"phiếu, nhờ kế toán ghi sổ thẳng tờ này."
				% (d.idx, d.item_name or ""))
			continue

		ds = kho.get(d.item_code) or []
		hs_hd = dvt_mua.he_so(d.get("conversion_factor"))
		can = dvt_mua.ton(d.get("qty"), hs_hd)
		dvt_kho = d.get("stock_uom") or (ds[0].get("stock_uom") if ds else "") or ""
		chon = None
		trung = None
		for r in _xep_theo_hang(doc, d, ds):
			if r["con"] >= can - 0.0001 and dvt_mua.xet_don_vi(d.get("uom"), hs_hd, r.get("uom"), r["hs"]) != dvt_mua.DVT_LECH:
				if r["name"] in chu_dong:
					trung = trung or r
					continue
				chon = r
				break
		if not chon and trung:
			_ghi(d.idx, d.item_code, cau_trung_dong_phieu(
				d.idx, d.item_name or d.item_code, chu_dong[trung["name"]], trung["phieu"]))
			continue
		if not chon:
			co = sum(r["con"] for r in ds)
			if not ds:
				# CÂU NÀY TỪNG LÀM UYÊN KẸT (anh Việt báo 31/08/2026).
				#
				# Bản cũ chỉ nói "không có trong phiếu nhập nào đang chọn" rồi
				# dừng. Người đọc hiểu là mình chọn nhầm phiếu nên đi chọn lại,
				# chọn mãi không ra, rồi kết luận là hệ thống chặn quyền sửa
				# giá - trong khi sự thật là món đó CHƯA TỪNG được nhập kho,
				# không có phiếu nào để chọn cả.
				#
				# Ca thật: giấy in A4 của Mực In Bảo Tín, hoá đơn 3513. Nhà
				# cung cấp đó không có một phiếu nhập nào trong hệ.
				#
				# Nên câu báo phải nói cả HAI đường đi tiếp, chứ một câu chẩn
				# đoán mà không có đường ra thì người ta tự nghĩ ra đường sai.
				# Toi day thi dong DA co ma hang (khuc tren da chan roi),
				# nen cau nay moi dung: mon co that, ma khong phieu nhap nao
				# cua nha cung cap nay chua no.
				_ghi(d.idx, d.item_code,
					"Dòng %d: món %s có mã hàng rồi nhưng không nằm trong "
					"phiếu nhập kho nào của nhà cung cấp này. Hai đường đi tiếp. "
					"Hàng có qua kho thì lập phiếu nhập kho trước rồi nối lại. "
					"Hàng không qua kho (văn phòng phẩm, dịch vụ, chi phí) thì "
					"bỏ qua bước nối phiếu, nhờ kế toán ghi sổ thẳng tờ này."
					% (d.idx, d.item_name or d.item_code))
			elif dvt_mua.lech_don_vi(d.get("uom"), hs_hd, ds[0].get("uom"), ds[0]["hs"]):
				# Lech don vi thi so luong lech theo, va cai can noi la don vi
				# chu khong phai so luong. Noi dung cai goc.
				_ghi(d.idx, d.item_code, dvt_mua.loi_lech_don_vi(
						d.idx,
						d.item_name or d.item_code,
						d.get("qty"),
						d.get("uom"),
						hs_hd,
						ds[0].get("qty"),
						ds[0].get("uom"),
						ds[0]["hs"],
						dvt_kho,
						dvt_mua.dvt_tren_hoa_don(d.get("description")),
					))
			else:
				# Noi ro AI da lay, khong thi nguoi doc di tim mai trong phieu
				# nhap ma khong thay so lech nam o dau (10/09/2026).
				ten_hd = sorted({t for r in ds for t in _ten_hd_da_dung(r)})
				nhan = sum(flt(r.get("nhan")) for r in ds)
				_ghi(d.idx, d.item_code,
					"Dòng %d: món %s trên hoá đơn %g %s mà phiếu nhập chỉ còn %g %s"
					% (d.idx, d.item_name or d.item_code, can, dvt_kho, co, dvt_kho)
					+ (" (đã nhận %g, hoá đơn %s đã ghi sổ lấy phần kia)."
						% (nhan, ", ".join(ten_hd)) if ten_hd else "."))
			continue
		# ERPNext doi o "uom" cua hai ben bang nhau TUNG CHU, da do ma nguon
		# v16: compare_fields cua Purchase Receipt Item la
		# [["project","="], ["item_code","="], ["uom","="]]. Don gia KHONG
		# nam trong danh sach do.
		#
		# Nen o day tach lam hai:
		#   * He so khac nhau  -> so luong that lech, KHONG noi, bao ro.
		#   * Cung so luong ma khac ten -> TU DOI ten dong hoa don theo phieu
		#     nhap roi di tiep. An toan vi so luong quy ve kho khong doi mot
		#     ly nao. Truoc 27/08/2026 cho nay bat nguoi ta bam them mot nut,
		#     ma nut do lai khong hien vi man hinh coi la khop - ket cung.
		xet = dvt_mua.xet_don_vi(d.get("uom"), hs_hd, chon.get("uom"), chon["hs"])
		if xet == dvt_mua.DVT_LECH:
			_ghi(d.idx, d.item_code, dvt_mua.loi_lech_don_vi(
					d.idx,
					d.item_name or d.item_code,
					d.get("qty"),
					d.get("uom"),
					hs_hd,
					chon.get("qty"),
					chon.get("uom"),
					chon["hs"],
					dvt_kho,
					dvt_mua.dvt_tren_hoa_don(d.get("description")),
				))
			continue
		if xet == dvt_mua.DVT_KHAC_TEN and not _doi_ten_don_vi(d, chon):
			_ghi(d.idx, d.item_code,
				"Dòng %d: món %s ghi đơn vị %s còn phiếu nhập ghi %s. Hai bên "
				"cùng số lượng nhưng danh mục Món chưa khai %s nên chưa đổi tên "
				"được. Khai đơn vị đó vào bảng quy đổi của món rồi nối lại."
				% (
					d.idx,
					d.item_name or d.item_code,
					d.get("uom") or "",
					chon.get("uom") or "",
					chon.get("uom") or "",
				))
			continue
		# ERPNext dang bat "Giu nguyen don gia suot chu ky mua hang". Noi mot
		# dong lech gia vao phieu nhap la no chan ngay luc luu.
		#
		# Nhung lech gia KHONG phai lúc nào cũng là nhầm. Ngay 26/08/2026 anh
		# Viet bao: Uyen dat hang luc nha cung cap con khuyen mai 161.000, den
		# luc ho xuat hoa don thi het chuong trinh nen ghi 280.000. Hang da ve
		# kho roi, hoa don la that, phai ghi so duoc.
		#
		# Nen o day khong chan cung nua: ai co quyen vuot thi cho di kem mot
		# dong ghi chu vao chinh to hoa don, ai khong co thi bao ro la nho ke
		# toan ghi so, thay vi mot cau tieng Anh khong ai doc ra.
		gia_hd = dvt_mua.gia_moi_don_vi_kho(d.get("rate"), hs_hd)
		gia_pnk = dvt_mua.gia_moi_don_vi_kho(chon.get("rate"), chon["hs"])
		if giu_gia and abs(gia_hd - gia_pnk) > 0.5 / max(1.0, hs_hd):
			if not vuot_duoc:
				_ghi(d.idx, d.item_code,
					"Dòng %d: món %s đơn giá hoá đơn %s, phiếu nhập %s. Hai bên "
					"khác giá nên chỉ kế toán mới ghi sổ được tờ này. Nhờ kế toán "
					"ghi sổ giúp, hoặc đề nghị nhà cung cấp phát hành lại hoá đơn."
					% (d.idx, d.item_name or d.item_code, flt(d.rate), flt(chon["rate"])))
				continue
			_ghi_chu_lech_gia(doc, d, chon)
		chon["con"] -= can
		d.purchase_receipt = chon["phieu"]
		d.pr_detail = chon["name"]
		chu_dong.setdefault(chon["name"], d.idx)
		da_noi += 1

	if not chi_tiet:
		return loi
	return {
		"da_noi": da_noi,
		"loi": loi,
		# Chi nhung dong HANG THAT chua noi moi chan buoc ghi so. Dong phi
		# ship, phi dich vu, van phong pham thi khong bao gio nam trong phieu
		# nhap, doi hoi chung co phieu la doi mot thu khong ton tai.
		"chan_ghi_so": [x for x in xep if x["qua_kho"]],
		"khong_qua_kho": [x for x in xep if not x["qua_kho"]],
	}


@frappe.whitelist()
def noi_phieu(name, phieu=None, ghi_so=0, tk=None, tach=None):
	"""Noi hoa don voi phieu nhap, va ghi so luon neu duoc yeu cau.

	`tach` (v1012): dòng hoá đơn gộp nhiều mã mà người vừa bấm tách, xem `_tach_dong`.

	Mot nut lam ca hai buoc: dung cai lam Uyen ket hom 12/08 - noi xong bam
	Luu ma trang thai khong doi, vi con thieu nut Gui o cho khac.
	"""
	_kiem_quyen()
	if not _lam_duoc():
		frappe.throw("Chỉ kế toán hoặc thu mua mới nối phiếu và ghi sổ hoá đơn mua được.")
	# Noi phieu thi thu mua lam duoc, GHI SO thi chi ke toan. Chan ngay o
	# dau cua, truoc khi dong vao chung tu, de nguoi bam biet lien chu
	# khong phai doi chay het roi moi bao hong.
	if cint(ghi_so) and not _ghi_so_duoc():
		frappe.throw(
			"Chỉ kế toán mới ghi sổ hoá đơn mua được. Anh chị bấm "
			'"Chỉ nối phiếu" để nối chứng từ, tờ hoá đơn sẽ nằm ở dạng nháp '
			"cho kế toán ghi sổ.",
			title="Chưa đủ quyền ghi sổ",
		)
	if isinstance(phieu, str):
		phieu = frappe.parse_json(phieu or "[]")
	phieu = [str(p).strip() for p in (phieu or []) if str(p).strip()]
	if not phieu:
		frappe.throw("Chưa chọn phiếu nhập kho nào để nối.")

	doc = frappe.get_doc("Purchase Invoice", name)
	if doc.docstatus != 0:
		frappe.throw("Hoá đơn %s đã ghi sổ rồi, không nối lại được." % name)
	if _dieu_chinh(name).get("la_dieu_chinh"):
		frappe.throw("Tờ %s là hoá đơn điều chỉnh: hàng đã vào kho bằng phiếu nhập của tờ gốc, "
			"tờ này chỉ sửa tiền nên không nối phiếu nhập. Nối phiếu cho tờ gốc, ghi sổ tờ gốc, "
			"rồi bấm Ghi sổ điều chỉnh ở tờ này." % name)
	if cint(doc.get("update_stock")):
		frappe.throw(
			'Hoá đơn %s đang bật "Cập nhật tồn kho". Nối vào phiếu nhập nữa là hàng vào kho hai lần. Vui lòng tắt ô đó rồi nối lại.' % name
		)
	for p in phieu:
		if frappe.db.get_value("Purchase Receipt", p, "supplier") != doc.supplier:
			frappe.throw("Phiếu nhập %s không phải của nhà cung cấp này." % p)

	tach = frappe.parse_json(tach or "[]") if isinstance(tach, str) else (tach or [])
	can_noi = _tach_dong(doc, phieu, tach) if tach else []
	kq = _noi(doc, phieu, chi_tiet=True)
	if set(can_noi) - {d.get("pr_detail") for d in doc.items}:
		# Tách mà không nối hết là để lại một tờ dở: dừng, chưa lưu gì.
		frappe.throw("Chưa tách được dòng theo phiếu nhập, tờ giữ nguyên như cũ:\n\n%s"
			% "\n".join(kq["loi"]))
	kq["da_tach"] = len(can_noi)

	# KHONG CHAN BUOC NOI NUA (anh Viet 31/08/2026).
	#
	# Ban cu: `if loi: frappe.throw(...)`. Mot dong khong khop la nem loi cho
	# CA TO, khong dong nao duoc noi. Ma dong phi ship thi khong bao gio khop
	# duoc, vi phieu nhap kho khong chua phi ship. Nghia la moi to hoa don co
	# mot dong phi la mot to VINH VIEN khong noi duoc - va hoa don cua tiem
	# thi hau nhu to nao cung co dong phi.
	#
	# Anh Viet: *"Chi can co dong phi dich vu van chuyen la da bi lech ngay
	# roi va he thong khong cho phep noi hoa don voi PNK do?"* Dung. Do la be
	# tac cau truc, va no la ly do that su khien "cac ben khong the lam viec".
	#
	# Nay: noi duoc dong nao thi noi dong do, dong nao chua noi duoc thi noi
	# ro ra chu khong chan. Hang rao chi con o buoc GHI SO, va chi cho dong
	# HANG THAT - vi hang that ma khong co phieu nhap thi gia von sai.
	doc.flags.ignore_permissions = True
	try:
		doc.save()
	except frappe.ValidationError as e:
		_dich_loi_trung_dong(e)
		raise
	frappe.db.commit()

	# DEM LAI TREN TO, dung dem tren cai doc cam tren tay truoc khi luu.
	#
	# Hook `dung_lai_hddt.dong_bo_luc_luu` co quyen dung lai ca bang dong
	# hang ngay trong luot luu nay. No co goi lai `_noi` de gan lai phieu
	# nhap, nhung "co goi lai" khong bang "da dem tren to". Bao da noi 5
	# dong trong khi tren to chi con 3 la day ke toan di ghi so mot to chua
	# du. Doc lai to roi hay bao so (04/09/2026).
	sau = frappe.get_doc("Purchase Invoice", name)
	that = len([1 for x in sau.items if (x.get("purchase_receipt") or "").strip()])
	if that < cint(kq["da_noi"]):
		kq["da_noi"] = that

	con_lai = [x["cau"] for x in kq["chan_ghi_so"]]
	bo_qua = [x["cau"] for x in kq["khong_qua_kho"]]

	if not cint(ghi_so):
		return {
			"da_noi": 1, "da_ghi_so": 0, "name": doc.name,
			"so_dong_da_noi": kq["da_noi"],
			"con_lai": con_lai, "khong_qua_kho": bo_qua,
			"da_go_noi_cu": kq.get("da_go_noi_cu") or [],
			"da_gop": kq.get("da_gop") or [],
			"loi_nhan": _loi_nhan_noi(kq),
		}

	if con_lai:
		frappe.throw(
			"Đã nối %d dòng. Chưa ghi sổ được vì mấy dòng hàng này chưa có "
			"phiếu nhập, ghi sổ luôn thì giá vốn sai:\n\n%s"
			% (kq["da_noi"], "\n".join(con_lai))
		)

	doc.reload()
	# v526 (Codex #368 vòng 6): ghi sổ đi qua đúng một cửa có hạch toán. Tờ có
	# dòng phí mà không gửi tài khoản thì dừng ở đây; dấu nối phiếu đã lưu ở
	# trên, người dùng mở màn Hạch toán rồi ghi sổ tiếp.
	_ghi_so_co_hach_toan(doc, tk)
	return {
		"da_noi": 1, "da_ghi_so": 1, "name": doc.name, "trang_thai": doc.status,
		"so_dong_da_noi": kq["da_noi"], "khong_qua_kho": bo_qua,
		"loi_nhan": _loi_nhan_noi(kq),
	}


def la_loi_trung_dong(cau):
	"""Câu lõi ERPNext "Duplicate row {0} with same {1}", cả bản dịch. THUẦN."""
	s = str(cau or "")
	return ("Duplicate row" in s or "Dòng trùng" in s) and "Purchase Receipt Item" in s


def _dich_loi_trung_dong(e):
	"""Câu lõi tiếng Anh thành việc cần làm, giữ nguyên lớp lỗi gốc."""
	if not la_loi_trung_dong(e):
		return
	frappe.clear_last_message()
	frappe.throw(
		"Hai dòng hoá đơn đang trỏ cùng một dòng phiếu nhập, ERPNext không cho "
		"lưu. Bấm \"Nối phiếu\" lại để máy gộp các dòng cùng mã, cùng đơn giá; "
		"dòng nào khác giá thì nhờ kế toán sửa mã hàng cho đúng món. Lỗi gốc: %s"
		% e,
		exc=e.__class__,
		title="Hai dòng hoá đơn trùng một dòng phiếu nhập",
	)


def _loi_nhan_noi(kq):
	"""Mot cau cho man hinh, noi ro da lam gi va con gi."""
	p = ["Đã nối %d dòng vào phiếu nhập." % kq["da_noi"]]
	if kq.get("da_tach"):
		p.append("Đã tách dòng hoá đơn thành %d dòng theo mã trên phiếu nhập; tổng tiền giữ nguyên."
			% kq["da_tach"])
	if kq.get("da_gop"):
		p.append(
			"Đã gộp %d nhóm dòng hoá đơn cùng mã hàng, cùng đơn giá thành một dòng "
			"để khớp một dòng phiếu nhập; tổng tiền giữ nguyên." % len(kq["da_gop"])
		)
	if kq.get("da_go_noi_cu"):
		p.append(
			"Đã gỡ %d dấu nối cũ vì lượng đó đã bị hoá đơn khác ghi sổ lấy mất, "
			"rồi chia lại theo lượng còn thật." % len(kq["da_go_noi_cu"])
		)
	if kq["khong_qua_kho"]:
		p.append(
			"%d dòng không qua kho (phí ship, dịch vụ, chi phí) nên không cần "
			"phiếu nhập, kế toán ghi sổ thẳng." % len(kq["khong_qua_kho"])
		)
	if kq["chan_ghi_so"]:
		p.append(
			"Còn %d dòng hàng chưa có phiếu nhập, xem chi tiết bên dưới."
			% len(kq["chan_ghi_so"])
		)
	return " ".join(p)


@frappe.whitelist()
def sua_don_vi(name, dong=None, dvt=None, quy_doi=0):
	"""Sua DON VI cua mot dong hoa don mua con nhap, giu nguyen tien.

	Vi sao co ham nay: man hinh bao "hai bên khác đơn vị" ma khong co duong
	nao sua thi cau bao do vo dung. Uyen phai mo Desk, tim dung dong, doi o
	don vi - viec ma man nay sinh ra de khoi phai lam.

	Doi CAI GI: chi `uom` va `conversion_factor`. So luong va don gia giu
	nguyen nen THANH TIEN khong doi mot dong nao, chi so luong quy ve kho
	la duoc nan lai cho dung. Vi du dong 4 Gram gia 280.000 doi sang Tui thi
	van la 1.120.000, nhung ton kho tinh la 4.000 gram chu khong phai 4.

	Don vi moi PHAI co san trong bang quy doi cua chinh mon do. Khong co thi
	tu choi, khong tu them dong vao bang quy doi - bang do la khai bao cua
	nguoi, may khong duoc tu dat.
	"""
	_kiem_quyen()
	if not _lam_duoc():
		frappe.throw("Chỉ kế toán hoặc thu mua mới sửa đơn vị dòng hoá đơn được.")
	# v666 QUY ĐỔI (Gourmet Partner 33387, anh Việt 17/11/2026): hoá đơn ghi
	# 20 KG, phiếu nhập ghi 2 Thùng, quy về Gram hai bên cùng 20.000. Nút đổi
	# đơn vị cũ giữ nguyên số 20 nên thành 20 Thùng = 200 kg, sai mười lần.
	# quy_doi=1: đổi sang đơn vị mới VÀ quy lại số lượng (giữ lượng quy về kho),
	# đơn giá tính lại để thành tiền giữ nguyên tuyệt đối.
	quy_doi = cint(quy_doi)
	dvt = str(dvt or "").strip()
	if not dvt:
		frappe.throw("Chưa chọn đơn vị mới.")
	doc = frappe.get_doc("Purchase Invoice", name)
	if doc.docstatus != 0:
		frappe.throw("Hoá đơn %s đã ghi sổ rồi, không sửa đơn vị được." % name)
	ds_dong = [str(x).strip() for x in frappe.parse_json(dong or "[]")] if isinstance(dong, str) else [
		str(x).strip() for x in (dong or [])
	]
	sua = 0
	da_doi = []
	for d in doc.items:
		if ds_dong and d.name not in ds_dong and str(d.idx) not in ds_dong:
			continue
		if (d.get("purchase_receipt") or "").strip():
			frappe.throw(
				"Dòng %d đã nối vào phiếu nhập rồi. Bỏ nối trước khi đổi đơn vị." % d.idx
			)
		hs = dvt_mua.he_so_cua_mon(d.item_code, dvt)
		if not hs:
			frappe.throw(
				'Món %s chưa khai đơn vị "%s" trong bảng quy đổi. Nhờ thu mua khai '
				"đơn vị đó cho món trước, rồi quay lại đổi." % (d.item_name or d.item_code, dvt)
			)
		# v666: đơn vị nhà cung cấp ghi "KG" mà bảng quy đổi khai "Kg": lấy đúng
		# tên trong bảng quy đổi, không ghi chữ của nhà cung cấp vào ô đơn vị.
		dvt_dung = frappe.db.get_value("UOM Conversion Detail", {"parent": d.item_code, "uom": dvt}, "uom") or dvt
		if dvt_mua.cung_don_vi(d.get("uom"), dvt_dung):
			continue
		if quy_doi:
			sl_moi = flt(dvt_mua.ton(d.qty, dvt_mua.he_so(d.get("conversion_factor"))) / flt(hs), 6)
			if sl_moi <= 0:
				frappe.throw("Dòng %d: số lượng quy đổi ra 0, không đổi được." % d.idx)
			tien = flt(d.amount) or flt(d.qty) * flt(d.rate)
			d.qty = sl_moi
			d.rate = tien / sl_moi
			d.price_list_rate = d.rate
			d.amount = tien
		d.uom = dvt_dung
		d.conversion_factor = hs
		da_doi.append(cint(d.idx))
		sua += 1
	if not sua:
		frappe.throw("Không có dòng nào cần đổi đơn vị.")
	doc.flags.ignore_permissions = True
	doc.save()
	frappe.db.commit()

	# XEM LAI DUNG NHUNG DONG MINH VUA DOI. To dang lech tong voi hoa don
	# dien tu thi nhip luu co the dung lai ca bang dong hang, va don vi vua
	# doi bi tra ve don vi may tra ra. Bao "da sua" ma tren to khong doi la
	# noi sai (04/09/2026). Dem ca to thi khong ke gi, vi dong khac von da
	# mang san don vi do.
	sau = frappe.get_doc("Purchase Invoice", name)
	con = len([
		1 for x in sau.items
		if cint(x.idx) in da_doi and dvt_mua.cung_don_vi(x.get("uom"), dvt)
	])
	if not con:
		return {
			"da_sua": 0, "name": doc.name, "khong_giu_duoc": 1,
			"loi_nhan": (
				"Đã đổi đơn vị nhưng tờ này vừa được dựng lại theo hoá đơn điện "
				"tử trong cùng lượt lưu nên đơn vị chưa giữ được. Kiểm tra tổng "
				"tiền của tờ so với hoá đơn điện tử trước, khớp rồi hãy đổi đơn "
				"vị lại."
			),
		}
	return {"da_sua": sua, "name": doc.name}


@frappe.whitelist()
def bo_noi(name, dong=None):
	"""Gỡ dấu nối phiếu nhập trên một tờ hoá đơn mua CÒN NHÁP.

	Vì sao có nút này (issue #252, 10/09/2026): dấu nối được đặt hôm trước
	có thể mất hiệu lực hôm sau, khi một tờ khác ghi sổ lấy mất lượng của
	phiếu. Trước đó không có đường nào gỡ ngoài mở Desk xoá tay từng ô.

	Chỉ xoá hai ô purchase_receipt và pr_detail của dòng, KHÔNG đụng số
	lượng, đơn giá, tiền. Không đụng tờ đã ghi sổ, không đụng phiếu nhập.
	Để trống `dong` là gỡ mọi dòng của tờ.
	"""
	_kiem_quyen()
	if not _lam_duoc():
		frappe.throw("Chỉ kế toán hoặc thu mua mới gỡ nối phiếu được.")
	doc = frappe.get_doc("Purchase Invoice", name)
	if doc.docstatus != 0:
		frappe.throw("Hoá đơn %s đã ghi sổ rồi, không gỡ nối được." % name)
	chon = [str(x).strip() for x in frappe.parse_json(dong or "[]")] if isinstance(dong, str) else [
		str(x).strip() for x in (dong or [])
	]
	go = 0
	for d in doc.items:
		if chon and d.name not in chon and str(d.idx) not in chon:
			continue
		if not (d.get("purchase_receipt") or "").strip():
			continue
		d.purchase_receipt = None
		d.pr_detail = None
		go += 1
	if not go:
		frappe.throw("Tờ này không có dòng nào đang nối phiếu nhập.")
	doc.flags.ignore_permissions = True
	doc.save()
	frappe.db.commit()
	return {
		"name": doc.name, "da_go": go,
		"loi_nhan": "Đã gỡ nối %d dòng. Chọn lại phiếu nhập còn lượng rồi bấm nối." % go,
	}


@frappe.whitelist()
def don_vi_cua_mon(item_code):
	"""Cac don vi mot mon dang khai, de man hinh cho chon. CHI DOC."""
	_kiem_quyen()
	kho = frappe.db.get_value("Item", item_code, "stock_uom") or ""
	ds = frappe.get_all(
		"UOM Conversion Detail",
		filters={"parent": item_code},
		fields=["uom", "conversion_factor"],
		order_by="conversion_factor asc",
		limit_page_length=0,
	)
	return {"kho": kho, "dvt": [{"ten": r["uom"], "he_so": flt(r["conversion_factor"])} for r in ds]}


def _ds_don_vi(gioi_han=500):
	"""Danh mục Đơn vị tính cho màn hình chọn.

	Codex #358 vòng 22: đọc không ra mà trả rỗng thì màn hình nói "danh mục
	chưa có đơn vị nào, nhờ kế toán thêm" - vừa sai vừa giấu mất lỗi thật,
	còn dòng đang kẹt thì không ai gỡ được. Nói thẳng là chưa đọc được."""
	try:
		return frappe.get_all("UOM", pluck="name", order_by="name",
			limit_page_length=gioi_han)
	except Exception:
		frappe.log_error(frappe.get_traceback(), "doi_chieu_mua: doc danh muc UOM")
		frappe.throw("Chưa đọc được danh mục Đơn vị tính nên không hỏi đơn vị được. "
			"Báo kỹ thuật rồi thử lại, đừng gắn Món cho dòng này trong lúc đó.")


def _nho_uom_map(ten_map, uom):
	"""Ghi đơn vị người vừa chốt vào ánh xạ NCC. Không có ô thì thôi.

	Codex #358 vòng 20: hoá đơn gốc không ghi đơn vị thì tờ sau cũng không
	ghi, nên nếu ánh xạ chỉ nhớ Món mà quên đơn vị thì lần nào kế toán cũng
	phải khai lại đúng câu đó."""
	if not ten_map or not uom:
		return
	try:
		frappe.db.set_value("MInvoice NCC Map", ten_map, "vgb_uom", uom)
	except Exception:
		# Codex #358 vòng 21: nuốt lỗi ở đây là báo "đã ghi nhớ" trong khi ghi
		# nhớ trống, và tờ sau kế toán lại phải khai đúng câu đó. Ném lỗi để
		# Frappe lùi cả lượt, thà làm lại còn hơn tin một câu báo sai.
		frappe.log_error(frappe.get_traceback(), "doi_chieu_mua: nho uom map")
		frappe.throw(
			'Đã chọn Món và đơn vị "%s" nhưng không ghi được đơn vị đó vào ghi nhớ '
			"của nhà cung cấp. Cả lượt này được hoàn lại để không báo xong nửa vời. "
			"Báo kỹ thuật rồi thử lại." % uom
		)


def _kiem_dvt_danh_muc(dvt):
	"""Đơn vị phải có sẵn trong danh mục Đơn vị tính. Một nguồn cho mọi cửa khai.

	Codex #358 vòng 20: cửa gắn Món tự lập đơn vị mới từ chuỗi người gõ, nên
	một lần gõ nhầm "Thùngg" là danh mục Đơn vị tính mang vĩnh viễn một đơn
	vị rác, và số lượng quy về kho của các chứng từ sau đi theo nó. Danh mục
	dùng chung cả hệ thì chỉ kế toán mới được thêm, y như cửa `khai_don_vi`
	vẫn làm từ đầu."""
	dvt = str(dvt or "").strip()
	if not frappe.db.exists("UOM", dvt):
		frappe.throw(
			'Hệ chưa có đơn vị "%s" trong danh mục Đơn vị tính. Nhờ kế toán '
			"thêm đơn vị đó vào danh mục trước, rồi quay lại khai cho món." % dvt
		)


@frappe.whitelist()
def khai_don_vi(item_code, dvt, he_so):
	"""Khai mot don vi moi vao bang quy doi cua mot mon.

	VI SAO PHAI CO CAI NAY, anh Viet hoi 31/08/2026
	--------------------------------------------------------------------
	*"Cai vu don vi tinh cu suot ngay bi lech anh chang hieu anh phai lam
	gi de no khong lech."*

	Duong cut nam o chinh man nay. Khi nha cung cap ghi mot don vi ma mon
	chua khai, `sua_don_vi` tu choi bang cau "Mon X chua khai don vi Y
	trong bang quy doi. Nho thu mua khai don vi do cho mon truoc, roi quay
	lai doi." Nhung KHONG CO CHO NAO de khai. Muon khai phai mo Desk, tim
	dung mon, mo bang quy doi, them dong. Khong ai lam, nen thang sau lai
	lech y nguyen.

	Nut nay la cai cho do. Khai mot lan cho mot mon, tu do ve sau may
	khong doan nua.

	HAI DIEU KHONG LAM
	--------------------------------------------------------------------
	Khong tu dat he so. He so la con so cua nguoi: 1 THUNG cua nha cung
	cap nay la 5 kg, cua nha khac la 10 kg, may khong biet. Man hinh co
	de xuat mot con so khi hoa don va phieu nhap cung so luong, nhung
	nguoi van phai nhin va bam.

	Khong ghi de he so da co. Doi he so cua mot don vi dang dung la doi
	so luong quy ve kho cua MOI chung tu cu dang dung don vi do, tuc doi
	gia von qua khu. Muon doi thi vao Desk doi tay, co lich su han hoi.
	"""
	_kiem_quyen()
	if not _lam_duoc():
		frappe.throw("Chỉ kế toán hoặc thu mua mới khai đơn vị cho món được.")

	item_code = str(item_code or "").strip()
	dvt = str(dvt or "").strip()
	if not item_code or not frappe.db.exists("Item", item_code):
		frappe.throw("Không tìm thấy món %s." % item_code)
	if not dvt:
		frappe.throw("Chưa chọn đơn vị cần khai.")
	_kiem_dvt_danh_muc(dvt)

	hs = flt(he_so)
	if hs <= 0:
		frappe.throw("Hệ số quy đổi phải là số lớn hơn 0.")

	dvt_kho = frappe.db.get_value("Item", item_code, "stock_uom") or ""
	if dvt_mua.cung_don_vi(dvt, dvt_kho):
		frappe.throw(
			'"%s" chính là đơn vị kho của món này, không cần khai quy đổi.' % dvt
		)

	cu = dvt_mua.he_so_cua_mon(item_code, dvt)
	if cu:
		return {
			"da_co": 1, "item_code": item_code, "dvt": dvt, "he_so": flt(cu),
			"dvt_kho": dvt_kho,
			"loi_nhan": 'Món này đã khai "%s" rồi, 1 %s = %s %s.'
			% (dvt, dvt, flt(cu), dvt_kho),
		}

	_ghi_quy_doi(item_code, dvt, hs, dvt_kho)
	frappe.db.commit()
	return {
		"da_co": 0, "item_code": item_code, "dvt": dvt, "he_so": hs,
		"dvt_kho": dvt_kho,
		"loi_nhan": 'Đã khai: 1 %s = %s %s. Từ giờ hoá đơn ghi "%s" là hệ hiểu đúng.'
		% (dvt, hs, dvt_kho, dvt),
	}


def _ghi_quy_doi(item_code, dvt, hs, dvt_kho):
	"""Thêm MỘT dòng quy đổi vào bảng quy đổi của Món, kèm dấu vết ai khai.

	Một chỗ ghi cho cả nút Khai đơn vị lẫn lúc gắn Món có hệ số (#358,
	QT-19). Không ghi đè dòng đã có: người gọi phải kiểm he_so_cua_mon trước."""
	doc = frappe.get_doc("Item", item_code)
	doc.append("uoms", {"uom": dvt, "conversion_factor": hs})
	doc.flags.ignore_permissions = True
	doc.save()
	doc.add_comment(
		"Comment",
		"Khai đơn vị %s cho món này: 1 %s = %s %s. %s khai ngày %s."
		% (dvt, dvt, hs, dvt_kho, frappe.session.user, nowdate()),
	)


def _mst_cua_to(doc):
	"""Ma so thue GOC cua nha cung cap tren mot to hoa don. '' neu chiu.

	Doc tren chinh to truoc, roi moi lui ve ho so Nha cung cap: to hoa don
	dien tu mang MST cua ban goc, con ho so co the da bi sua tay.

	CAT DUOI CHI NHANH (04/09/2026). MST chi nhanh co dang "0108269207-005".
	Duong tra anh xa trong `minvoice_chung_tu._tra_ma_hang` luon cat o dau
	gach roi moi tra, con cho nay truoc do tra ve nguyen ca duoi. Nen moi
	lan ai bam "Gan ma hang" tren to cua mot chi nhanh, cai ghi nho di vao
	mot khoa KHONG AI DOC, va lan sau van phai bam lai - im lang, khong bao
	loi. He dang co 39 nha cung cap mang MST kieu nay.
	"""
	mst = str(doc.get("tax_id") or "").strip()
	if not mst:
		mst = str(
			frappe.db.get_value("Supplier", doc.get("supplier"), "tax_id") or ""
		).strip()
	return mst.split("-")[0]


@frappe.whitelist()
def goi_y_mon(name, dong):
	"""Mon nao co the la dong hoa don nay. CHI DOC.

	VI SAO XEP THEO PHIEU NHAP CHU KHONG THEO TEN
	--------------------------------------------------------------------
	Ten hang cua nha cung cap va ten Mon cua minh gan nhu khong bao gio
	giong nhau. Hoa don 6921 cua An Phu ghi "CHERRY CALADA S10_5K/T", ben
	minh goi la "Trai cherry tuoi, Thung 5 kg". So chuoi kieu gi cung
	khong ra.

	Nhung co mot manh moi chac hon ten: HANG DA VE KHO ROI. Phieu nhap
	chua thanh toan cua chinh nha cung cap do, trong cung khoang ngay, gan
	nhu chac chan la lo hang cua to hoa don nay. Nen dua thang danh sach
	do ra cho nguoi chon, thay vi bat ho go tim trong ba nghin Mon.

	Van co o tim cho truong hop hang khong qua kho. Day chi la xep cai kha
	nang cao nhat len tren.
	"""
	_kiem_quyen()
	doc = frappe.get_doc("Purchase Invoice", name)
	idx = cint(dong)
	d = None
	for x in doc.items:
		if x.idx == idx or x.name == str(dong):
			d = x
			break
	if not d:
		frappe.throw("Không tìm thấy dòng %s trên hoá đơn %s." % (dong, name))

	ten_ncc = (d.get("ten_hang_ncc") or d.item_name or "").strip()
	mst = _mst_cua_to(doc)

	ra, da_co = [], set()
	# 0. #358: MÁY ĐOÁN. Nhà cung cấp này từng gửi ĐÚNG tên hàng này và đã
	#    được gắn Món, hoặc lúc dựng phiếu máy đã ghi lời đoán lên dòng. Đưa
	#    lên đầu để người chỉ việc bấm xác nhận.
	doan = str(d.get("vgb_mon_may_doan") or "").strip() or dvt_mua.mon_may_doan(d.get("description"))
	if not doan and mst and ten_ncc:
		try:
			from vagabond.quy_cach_ncc import tim_mon
			doan = tim_mon(mst, None, ten_ncc)
		except Exception:
			doan = None
	if doan and frappe.db.exists("Item", {"name": doan, "disabled": 0}):
		da_co.add(doan)
		ra.append({
			"item_code": doan,
			"item_name": frappe.db.get_value("Item", doan, "item_name") or doan,
			"vi_sao": "Máy đoán: nhà cung cấp này từng gửi đúng tên hàng này",
			"sl_pnk": 0.0, "dvt_pnk": "", "uu_tien": 0, "may_doan": 1,
		})

	# 1. Mon nam tren phieu nhap chua thanh toan cua chinh nha cung cap nay.
	phieu = _phieu_ung_vien(doc)
	# 0b. v1356: dòng phiếu nhập cùng số lượng VÀ cùng tiền với dòng hoá đơn này, trong 30 ngày.
	#     Chạy lại 1.333 dòng người đã gắn: chỉ ra một món thì đúng hơn 99%. Vẫn để người bấm.
	gan = [dict(r, phieu=p["name"], ngay=p.get("posting_date")) for p in phieu
		if chon_phieu_nhap.cach_ngay(p.get("posting_date"), doc.posting_date) <= chon_phieu_nhap.CACH_TOI_DA for r in p["dong"]]
	for r in chon_phieu_nhap.dong_cung_luong_tien(d.qty, d.amount, gan, 100.0):
		if r["item_code"] in da_co:
			continue
		da_co.add(r["item_code"])
		ra.append({
			"item_code": r["item_code"], "item_name": r["item_name"],
			"vi_sao": "Cùng số lượng, cùng tiền với phiếu nhập %s ngày %s" % (r["phieu"], r["ngay"] or ""),
			"sl_pnk": flt(r.get("qty")), "dvt_pnk": r.get("uom") or "", "uu_tien": 0.5,
		})
	for p in phieu:
		for r in p["dong"]:
			if r["item_code"] in da_co:
				continue
			da_co.add(r["item_code"])
			ra.append({
				"item_code": r["item_code"],
				"item_name": r["item_name"],
				"vi_sao": "Có trên phiếu nhập %s ngày %s" % (p["name"], p.get("posting_date") or ""),
				"sl_pnk": flt(r.get("qty")),
				"dvt_pnk": r.get("uom") or "",
				"uu_tien": 1,
			})

	# 2. Mon ma chinh nha cung cap nay tung duoc anh xa toi. Hang khong qua
	#    kho (phi ship, dich vu) khong bao gio nam o muc 1, phai co duong nay.
	if mst:
		for m in frappe.get_all(
			"MInvoice NCC Map",
			filters={"supplier_mst": mst, "item_code": ["is", "set"]},
			fields=["item_code", "ten_ncc"],
			limit_page_length=60,
		):
			if m.item_code in da_co:
				continue
			da_co.add(m.item_code)
			ra.append({
				"item_code": m.item_code,
				"item_name": frappe.db.get_value("Item", m.item_code, "item_name") or m.item_code,
				"vi_sao": "Nhà cung cấp này từng gửi \"%s\"" % (m.ten_ncc or ""),
				"sl_pnk": 0.0,
				"dvt_pnk": "",
				"uu_tien": 2,
			})

	ra.sort(key=lambda x: (x["uu_tien"], x["item_name"]))
	return {
		"name": name, "idx": idx, "ten_ncc": ten_ncc, "mst": mst,
		"dvt_ncc": (d.get("uom") or ""),
		"goi_y": ra[:40],
	}


def _phieu_ung_vien(doc):
	"""Phiếu nhập còn hàng chưa lên hoá đơn của chính nhà cung cấp trên tờ này, mới nhất trước."""
	ds = chon_phieu_nhap.phieu_con_hang(doc.supplier, cong_ty=doc.company).get(doc.supplier) or []
	return sorted(ds, key=lambda p: (str(p.get("posting_date") or ""), p["name"]), reverse=True)


def _cua_nguon_mo(doc):
	"""Cửa "Sửa mã theo hóa đơn gốc" có mở cho tờ này không.

	Một nguồn duy nhất là `sua_ma_hoa_don`, nơi giữ phép thật của cửa đó;
	chép lại phép ở đây là hai nơi tự tính rồi lệch nhau (Codex #358 vòng 19).
	"""
	from vagabond import sua_ma_hoa_don

	return sua_ma_hoa_don.sua_theo_nguon_duoc(doc)


def chan_ghi_so_may_doan(doc, method=None):
	"""before_submit Hoá đơn mua (Codex #358 P1).

	Dòng máy đoán ra Món mà chưa biết quy đổi được để trống mã trên phiếu
	nháp. ERPNext coi dòng trống mã như dịch vụ và vẫn cho ghi sổ, nên phải
	chặn ở đây: mọi đường ghi sổ (Desk, app, ghi_so_thang) đều đi qua."""
	ds = dvt_mua.dong_may_doan_chua_chot(doc.items)
	if ds:
		frappe.throw(
			"Chưa ghi sổ được: còn dòng máy mới đoán Món mà người chưa chốt.<br>"
			+ "<br>".join("Dòng %d: máy đoán Món %s." % (i, m) for i, m in ds)
			+ "<br>Bấm \"Gắn Món cho dòng trống mã\", chọn Món và gõ hệ số rồi ghi sổ lại."
		)


@frappe.whitelist()
def gan_ma_hang(name, dong, item_code, nho=1, doi=0, he_so=None, he_so_cho=None, dvt_khai=None):
	"""Gan mot Mon vao dong hoa don chua co ma hang, va NHO cho lan sau.

	ANH VIET 31/08/2026
	--------------------------------------------------------------------
	*"Mong em phai fix triet de."*

	Triet de o day khong phai la sua mot dong. Ngay 31/08 he co 9.985 tren
	11.351 dong hoa don khong co ma hang, tren 2.612 to. Sua tay tung dong
	la lam mai khong het.

	Nen ham nay lam HAI viec trong mot lan bam:

	  1. Gan Mon vao dong nay, va nan lai don vi cho dung bang quy doi cua
	     Mon do. Dong chua co ma hang thi don vi dang la don vi tho cua nha
	     cung cap voi he so 1 - chinh cai duong ha ngam sinh ra lech don vi.
	  2. GHI NHO: ten hang do cua nha cung cap do ung voi Mon nay. Lan sau
	     ho gui hoa don co dung ten do la may tu nhan, khong ai phai bam
	     nua.

	Viec 2 moi la cai chua goc. Moi lan nguoi ta bam nut la mot cai ten
	khong bao giờ phai bam lai.

	KHONG dong toi so luong va don gia. Tien tren to hoa don khong xe dich
	mot dong nao - do la so cua ban goc da gui co quan thue.
	"""
	_kiem_quyen()
	if not _lam_duoc():
		frappe.throw("Chỉ kế toán hoặc thu mua mới gắn mã hàng cho dòng hoá đơn được.")

	item_code = str(item_code or "").strip()
	if not item_code or not frappe.db.exists("Item", item_code):
		frappe.throw("Không tìm thấy món %s." % item_code)

	doc = frappe.get_doc("Purchase Invoice", name)
	if doc.docstatus != 0:
		frappe.throw("Hoá đơn %s đã ghi sổ rồi, không gắn mã hàng được." % name)

	idx = cint(dong)
	d = None
	for x in doc.items:
		if x.idx == idx or x.name == str(dong):
			d = x
			break
	if not d:
		frappe.throw("Không tìm thấy dòng %s trên hoá đơn %s." % (dong, name))
	ma_cu = (d.get("item_code") or "").strip()
	# Dòng còn dấu "máy đoán" là dòng CHƯA CHỐT, dù ô mã đã có chữ (người gõ
	# thẳng vào lưới Desk). Cửa này là đường chốt duy nhất nên phải nhận
	# (Codex #358), chứ không đuổi người về chỗ khác.
	cho_chot = bool(str(d.get("vgb_mon_may_doan") or "").strip())
	if ma_cu and not cint(doi) and not cho_chot:
		frappe.throw("Dòng %d đã có mã hàng %s rồi." % (d.idx, d.item_code))
	if ma_cu and (d.get("purchase_receipt") or "").strip():
		frappe.throw(
			"Dòng %d đã nối vào phiếu nhập rồi. Bỏ nối trước khi đổi mã hàng." % d.idx
		)
	if ma_cu == item_code and not cho_chot:
		frappe.throw("Dòng %d đang mang đúng mã %s rồi." % (d.idx, item_code))

	# TEN NHA CUNG CAP GHI, khong phai ten Mon cua minh. O `ten_hang_ncc`
	# la o duoc ghi luc dung to va khong bi ERPNext thay, nen doc no truoc.
	ten_ncc = (d.get("ten_hang_ncc") or d.item_name or "").strip()
	# Món máy đoán ghi trên dòng lúc dựng tờ (#358). Đọc TRƯỚC khi lưu vì
	# lưu xong mô tả có thể bị dựng lại.
	doan = str(d.get("vgb_mon_may_doan") or "").strip() or dvt_mua.mon_may_doan(d.get("description"))
	# Đơn vị GỐC nhà cung cấp ghi nằm cuối mô tả "(Lần)". Ô uom của dòng
	# trống mã có thể là "Nos" khi đơn vị gốc chưa có trong danh mục, hỏi
	# "1 Nos bằng bao nhiêu" thì người đọc không hiểu (#358).
	dvt_ncc = dvt_mua.dvt_ncc_cua_dong(d.get("description"), d.get("uom"), ten_ncc, d.get("vgb_dvt_ncc"))

	# NAN LAI DON VI. Don vi tho cua nha cung cap ("BAG", "TRAI") duoc dich
	# sang ten cua minh roi tra bang quy doi cua Mon. Tra khong ra thi lui ve
	# don vi kho he so 1 - y het duong dung chung tu, de hai cho khong bao
	# gio xu khac nhau (QT-19).
	la_kho = cint(frappe.db.get_value("Item", item_code, "is_stock_item"))
	dvt_kho = frappe.db.get_value("Item", item_code, "stock_uom") or "Nos"
	# Codex #358: hoá đơn gốc không ghi đơn vị mà Món là hàng tồn kho thì
	# KHÔNG được lấy đơn vị kho hệ số 1 - một gói không rõ lượng thành một
	# đơn vị kho. Dịch vụ thì vẫn cho, y như lúc dựng phiếu.
	khai_cho = ""
	if dvt_mua.chan_hang_kho_khong_dvt(dvt_ncc, la_kho):
		# Codex #358 vòng 19: chỉ được mời sang cửa "Sửa mã theo hóa đơn gốc"
		# khi cửa đó THẬT SỰ mở. Tờ trả hàng không đi cửa đó, mời sang là
		# đường cụt. Tờ nào cũng còn đường người tự khai đơn vị và hệ số.
		khai_cho = (
			str(dvt_khai or "").strip()
			if str(he_so_cho or "").strip() == item_code else ""
		)
		cach = dvt_mua.cach_go_thieu_dvt(_cua_nguon_mo(doc), khai_cho, he_so)
		if cach == "nguon":
			# KHÔNG ném lỗi cụt: trả cờ để màn hình mở thẳng đường sửa theo hoá
			# đơn gốc (Codex #358 vòng 8). Chưa lưu gì trên tờ.
			return {
				"name": doc.name, "idx": idx, "item_code": item_code, "can_nguon": 1,
				"loi_nhan": (
					"Hoá đơn gốc không ghi đơn vị cho dòng %d, mà %s là hàng tồn kho. "
					"Gắn thẳng thì phải lấy đơn vị kho hệ số 1, tức là đoán lượng nhập. "
					"Chọn dòng trên hoá đơn gốc và đúng quy cách để máy lấy lượng thật."
					% (d.idx, item_code)
				),
			}
		if cach == "hoi":
			return {
				"name": doc.name, "idx": idx, "item_code": item_code, "can_dvt": 1,
				"dvt_kho": dvt_kho, "de_xuat": 0,
				# Màn hình CHỌN trong danh mục chứ không gõ tự do: đơn vị gõ
				# tay thành đơn vị rác dùng chung cả hệ (Codex #358 vòng 20).
				"dvt_ds": _ds_don_vi(),
				"loi_nhan": (
					"Hoá đơn gốc không ghi đơn vị cho dòng %d, mà %s là hàng tồn kho. "
					"Tờ này không đi được cửa sửa theo hoá đơn gốc, nên gõ đơn vị nhà "
					"cung cấp ghi trên tờ giấy và 1 đơn vị đó bằng bao nhiêu %s. "
					"Máy ghi vào Món, lần sau tự hiểu."
					% (d.idx, item_code, dvt_kho)
				),
			}
		# Người đã khai: từ đây coi như hoá đơn ghi đúng đơn vị đó.
		dvt_ncc = khai_cho
	dung_uom, he_so_moi = dvt_kho, 1.0
	tim_thay = False
	for ten_thu in [dvt_ncc, dvt_mua.goi_y_don_vi(dvt_ncc)]:
		if not ten_thu:
			continue
		hs = dvt_mua.he_so_cua_mon(item_code, ten_thu)
		if hs:
			dung_uom, he_so_moi, tim_thay = ten_thu, hs, True
			break
		if dvt_mua.cung_don_vi(ten_thu, dvt_kho):
			dung_uom, he_so_moi, tim_thay = dvt_kho, 1.0, True
			break

	# v991: một mã nhiều hãng. Món đã khai "Hộp" theo hãng cũ mà tên hàng mới ghi
	# cỡ khác thì hỏi đơn vị đúng cỡ, không lấy hệ số của hãng cũ. Người đã trả lời
	# (dvt_khai kèm đúng Món được hỏi) thì dùng câu trả lời đó.
	if la_kho and not khai_cho:
		from vagabond.ten_hang_ncc import lech_quy_cach

		tra_loi = str(dvt_khai or "").strip() if str(he_so_cho or "").strip() == item_code else ""
		if tra_loi and flt(he_so) > 0:
			_kiem_dvt_danh_muc(tra_loi)
			da_co = 1.0 if dvt_mua.cung_don_vi(tra_loi, dvt_kho) else dvt_mua.he_so_cua_mon(item_code, tra_loi)
			if da_co and abs(da_co - flt(he_so)) > 1e-6:
				frappe.throw('Món %s đã khai 1 %s = %g %s. Quy cách mới là %g thì chọn đơn vị khác '
					'(ví dụ đơn vị có ghi cỡ), không dùng lại "%s".'
					% (item_code, tra_loi, da_co, dvt_kho, flt(he_so), tra_loi))
			if not da_co:
				_ghi_quy_doi(item_code, tra_loi, flt(he_so), dvt_kho)
			khai_cho = dvt_ncc = tra_loi
			dung_uom, he_so_moi, tim_thay = tra_loi, flt(he_so), True
		elif tim_thay and lech_quy_cach(ten_ncc, dung_uom, he_so_moi, dvt_kho):
			return {
				"name": doc.name, "idx": idx, "item_code": item_code, "can_dvt": 1,
				"dvt_kho": dvt_kho, "de_xuat": 0, "dvt_ds": _ds_don_vi(),
				"loi_nhan": (
					'Món %s đang khai 1 %s = %g %s, nhưng tên hàng "%s" ghi cỡ khác. '
					"Chọn đơn vị đúng cỡ của hàng này rồi gõ 1 đơn vị đó bằng bao nhiêu %s. "
					"Máy nhớ riêng cho tên hàng này."
					% (item_code, dung_uom, he_so_moi, dvt_kho, ten_ncc, dvt_kho)
				),
			}

	# #358 (anh Việt 22/09/2026): chưa biết quy đổi thì KHÔNG gắn tạm hệ số 1
	# nữa. Người gõ hệ số thì ghi luôn vào bảng quy đổi của Món, lần sau máy
	# tự hiểu; chưa gõ thì trả về để màn hình hỏi, không lưu gì.
	viec = dvt_mua.can_nguoi_khai_he_so(dvt_ncc, tim_thay, he_so, item_code, he_so_cho)
	if viec == "hoi":
		return {
			"name": doc.name, "idx": idx, "item_code": item_code, "can_he_so": 1,
			"dvt_ncc": dvt_ncc, "dvt_kho": dvt_kho, "de_xuat": 0 if la_kho else 1,
			"loi_nhan": 'Món %s chưa khai đơn vị "%s". Gõ 1 %s bằng bao nhiêu %s để gắn và ghi nhớ.'
			% (item_code, dvt_ncc, dvt_ncc, dvt_kho),
		}
	if viec == "khai":
		# KHÔNG tự lập đơn vị mới trong danh mục (Codex #358 vòng 20).
		_kiem_dvt_danh_muc(dvt_ncc)
		if dvt_mua.cung_don_vi(dvt_ncc, dvt_kho):
			frappe.throw('"%s" chính là đơn vị kho của món này.' % dvt_ncc)
		_ghi_quy_doi(item_code, dvt_ncc, flt(he_so), dvt_kho)
		dung_uom, he_so_moi = dvt_ncc, flt(he_so)

	d.item_code = item_code
	d.uom = dung_uom
	d.conversion_factor = he_so_moi
	if not (d.get("stock_uom") or "").strip():
		d.stock_uom = dvt_kho
	# Giu lai ten nha cung cap ghi TRUOC khi ERPNext thay `item_name` bang
	# ten Mon cua minh. Mat ten do la mat cai khoa duy nhat de dung lai to
	# ma van giu duoc ma hang vua gan.
	if not (d.get("ten_hang_ncc") or "").strip() and ten_ncc:
		d.ten_hang_ncc = ten_ncc[:140]
	# Người đã chốt Món và quy đổi ở đây thì dấu "máy đoán" hết nhiệm vụ.
	# Xoá dấu mới là xoá hàng rào chặn ghi sổ (Codex #358).
	d.vgb_mon_may_doan = ""
	doc.flags.ignore_permissions = True
	doc.save()

	# GHI NHO cho lan sau. Day moi la phan chua goc.
	da_nho = 0
	mst = _mst_cua_to(doc)
	from vagabond import in_tang

	# Mã chung của hàng in để tặng không phải một mặt hàng: nhớ lại thì lần sau tem, nhãn cùng tên cũng bị ghi thẳng chi phí.
	if cint(nho) and mst and ten_ncc and item_code != in_tang.MA:
		cu = frappe.db.get_value(
			"MInvoice NCC Map", {"supplier_mst": mst, "ten_ncc": ten_ncc[:140]}, "name"
		)
		if not cu:
			m = frappe.get_doc({
				"doctype": "MInvoice NCC Map",
				"supplier_mst": mst,
				"ten_ncc": ten_ncc[:140],
				"item_code": item_code,
			})
			m.flags.ignore_permissions = True
			m.insert(ignore_permissions=True)
			_nho_uom_map(m.name, khai_cho and dung_uom)
			da_nho = 1
		elif (
			not (frappe.db.get_value("MInvoice NCC Map", cu, "item_code") or "").strip()
			or (ma_cu and cint(doi))
			# Codex #358 P2: ghi nhớ đang trỏ đúng Món máy đoán sai, người chọn
			# Món khác thì sửa ghi nhớ, không thì tờ sau lại đoán sai y hệt.
			or (doan and doan != item_code
				and (frappe.db.get_value("MInvoice NCC Map", cu, "item_code") or "").strip() == doan)
			# Dòng chờ chốt mà người đổi sang Món khác Món đang mang: ghi nhớ
			# phải theo người, không thì tờ sau lại về mã cũ (Codex #358).
			or (cho_chot and ma_cu and ma_cu != item_code)
		):
			# Doi ma tren dong la doi luon cai ghi nho, khong thi thang sau
			# nha cung cap gui lai ten do la may lai gan ma cu (10/09/2026).
			frappe.db.set_value("MInvoice NCC Map", cu, "item_code", item_code)
			_nho_uom_map(cu, khai_cho and dung_uom)
			da_nho = 1
		elif khai_cho:
			# Ghi nhớ đang trỏ đúng Món rồi, chỉ thiếu đơn vị.
			_nho_uom_map(cu, dung_uom)
			da_nho = 1
	if ma_cu:
		doc.add_comment(
			"Comment",
			"Đổi mã hàng dòng %d từ %s sang %s (%s, %s). Số lượng và đơn giá giữ nguyên."
			% (d.idx, ma_cu, item_code, frappe.session.user, nowdate()),
		)
	# Máy vừa học mã này: các tờ khác của nhà cung cấp được điền mã và nối luôn, không phải gắn lại.
	chon_phieu_nhap.xep_tu_noi(doc.supplier)
	frappe.db.commit()

	# LUU XONG PHAI XEM LAI TREN TO, DUNG TIN CAI DONG CAM TREN TAY.
	#
	# Hook `dung_lai_hddt.dong_bo_luc_luu` co quyen dung lai ca bang dong
	# hang ngay trong chinh luot luu vua roi, nen `d` co the da roi khoi to.
	# Bao "da gan" trong khi tren to khong co ma nao la day nguoi ta di lam
	# tiep tren mot thu khong co that: Uyen bam nut, nhan cau bao thanh
	# cong, roi ngoi cho mot to khong bao gio noi duoc phieu nhap. Ca that
	# HDM-26-08-00149 Green Ball ngay 04/09/2026.
	sau = frappe.get_doc("Purchase Invoice", name)
	theo_ten = [
		x for x in sau.items
		if ten_ncc and str(x.get("ten_hang_ncc") or "").strip() == ten_ncc[:140]
	]
	theo_so = [x for x in sau.items if cint(x.idx) == idx]
	con = ""
	for x in (theo_ten or theo_so):
		con = str(x.get("item_code") or "").strip()
		if con:
			break
	if con != item_code:
		return {
			"name": doc.name, "idx": idx, "item_code": con,
			"dvt": dung_uom, "he_so": he_so_moi, "da_nho": da_nho,
			"chua_khai_don_vi": 0, "khong_giu_duoc": 1,
			"loi_nhan": (
				"Đã chọn món nhưng tờ này vừa được dựng lại theo hoá đơn điện tử "
				"trong cùng lượt lưu nên dòng %d chưa giữ được mã hàng. "
				"Mở lại tờ và bấm gắn lần nữa; nếu vẫn không giữ được thì báo "
				"kỹ thuật, đừng nối phiếu nhập khi dòng còn trống mã." % idx
			),
		}
	return {
		"name": doc.name, "idx": idx, "item_code": item_code,
		"dvt": dung_uom, "he_so": he_so_moi, "da_nho": da_nho,
		"chua_khai_don_vi": 1 if (dvt_ncc and not dvt_mua.cung_don_vi(dvt_ncc, dung_uom)
			and abs(he_so_moi - 1.0) < 1e-9) else 0,
		"loi_nhan": ("Đã gắn món cho dòng %d." % idx)
		+ (" Từ giờ nhà cung cấp này gửi \"%s\" là máy tự nhận." % ten_ncc if da_nho else "")
		+ (" Đơn vị \"%s\" món này chưa khai nên tạm để %s, nhớ khai đơn vị."
			% (dvt_ncc, dung_uom)
			if (dvt_ncc and not dvt_mua.cung_don_vi(dvt_ncc, dung_uom)
				and abs(he_so_moi - 1.0) < 1e-9) else ""),
	}


@frappe.whitelist()
def ghi_so_thang(name, tk=None):
	"""Ghi so mot to hoa don KHONG noi phieu nhap nao.

	CHI DUNG MAT NUT GHI SO (anh Viet bao 31/08/2026)
	--------------------------------------------------------------------
	*"Ben chi Dung noi bong bi mat nut ghi so hoa don du truoc day co."*

	Khong phai bong nhien, va khong phai xung dot ban. Man Doi chieu chi ve
	KHOI NUT khi tim ra it nhat mot phieu nhap goi y:

	    if (kq.lam_duoc && gy.length) { ... }

	Cau do co tu lan tach tep, truoc ban v362. To nao khong co phieu nhap
	nao de goi y thi ca cum nut bien mat, ke ca nut ghi so. Ke toan mo to
	ra, doc cau "nho ke toan ghi so thang to nay", roi khong tim thay nut
	nao de lam viec do.

	Ngay 31/08 nhom "Khong thay phieu nhap nao" co 618 to. Nghia la chi Dung
	gap dung cai ngo cut nay 618 lan. Va phan lon so do la hoa don KHONG BAO
	GIO co phieu nhap: xang dau, Grab, phi dich vu. Chung khong phai hang ton
	kho nen khong co gi de noi ca.

	HANG RAO VAN CON, VA DUNG CHO
	--------------------------------------------------------------------
	Ghi so thang khong co nghia la ghi bua. Dong HANG THAT ma khong co phieu
	nhap thi gia von sai, nen van chan. Chi tha nhung dong khong qua kho -
	dung phep xet `_khong_qua_kho` ma buoc noi phieu dang dung, de hai cho
	khong bao gio xu khac nhau (QT-19).
	"""
	_kiem_quyen()
	if not _ghi_so_duoc():
		frappe.throw(
			"Chỉ kế toán mới ghi sổ hoá đơn mua được. Nhờ kế toán ghi sổ giúp tờ này."
		)

	doc = frappe.get_doc("Purchase Invoice", name)
	if doc.docstatus != 0:
		frappe.throw("Hoá đơn %s không còn ở dạng nháp." % name)
	if _dieu_chinh(name).get("la_dieu_chinh"):
		return ghi_so_dieu_chinh(name, tk)

	# Dong hang that ma chua noi phieu: chan. Dong dich vu, phi ship, van
	# phong pham thi cho di.
	ket = []
	for d in doc.items:
		if (d.get("purchase_receipt") or "").strip():
			continue
		if _khong_qua_kho(d.get("item_code")):
			continue
		ket.append(
			"Dòng %d: món %s là hàng qua kho mà chưa nối phiếu nhập. Nối phiếu "
			"trước rồi ghi sổ, ghi sổ luôn thì giá vốn sai."
			% (d.idx, d.item_name or d.item_code)
		)
	if ket:
		frappe.throw("Chưa ghi sổ thẳng được:\n\n" + "\n".join(ket))

	# v526 (chị Dung 24/09/2026): hạch toán từng dòng trước khi ghi sổ. Hoá
	# đơn xăng HDM-26-09-00335 ghi thẳng rơi vào 632 vì màn không cho xem
	# dòng nào đi đâu. Nay màn gửi kèm tài khoản từng dòng chi phí, bắt buộc.
	_ghi_so_co_hach_toan(doc, tk)
	co_phieu = any((d.get("purchase_receipt") or "").strip() for d in doc.items)
	return {
		"name": doc.name, "da_ghi_so": 1, "trang_thai": doc.status,
		"loi_nhan": ("Đã ghi sổ tờ %s." % doc.name) if co_phieu else (
			"Đã ghi sổ tờ %s. Tờ này không có dòng hàng qua kho nên "
			"không cần nối phiếu nhập." % doc.name),
	}


def _ghi_so_co_hach_toan(doc, tk):
	"""MỘT nguồn cho mọi nút ghi sổ hoá đơn mua trên màn Đối chiếu (v526).

	Dòng chi phí (không qua kho, chưa nối phiếu nhập: phí ship, dịch vụ) phải
	có tài khoản người chọn; ghi sổ xong đọc lại dòng và sổ cái, lệch thì huỷ
	giao dịch. Codex #368 vòng 6: nút "Khớp và ghi sổ" (tờ lẫn hàng kho và
	dòng phí) từng gọi submit riêng, không qua đây, nên dòng phí vẫn rơi 632.
	Mọi đường ghi sổ của màn này phải gọi hàm này, không tự submit."""
	from vagabond import hach_toan_thang
	if isinstance(tk, str):
		tk = frappe.parse_json(tk) if tk.strip() else None
	co_dong_chi_phi = any(hach_toan_thang.la_dong_chi_phi(d) for d in doc.items)
	if co_dong_chi_phi and not isinstance(tk, dict):
		frappe.throw("Chưa chọn tài khoản hạch toán cho các dòng chi phí (phí ship, dịch vụ). "
			"Tải lại màn Đối chiếu (kéo xuống để làm mới) rồi bấm ghi sổ lần nữa, máy sẽ mở "
			"màn chọn tài khoản.")
	chon = hach_toan_thang.ap_tai_khoan(doc, tk) if co_dong_chi_phi else {}
	doc.flags.ignore_permissions = True
	doc.submit()
	lech = hach_toan_thang.soat_sau_ghi(doc.name, chon)
	if lech:
		frappe.db.rollback()
		frappe.throw("Chưa ghi sổ: máy tự đổi tài khoản khác với chị chọn (%s). Báo kỹ thuật." % "; ".join(lech))
	frappe.db.commit()
	return chon


def _co_tt_hddt():
	from vagabond import hd_dieu_chinh
	return hd_dieu_chinh.co_truong("Purchase Invoice", "custom_trang_thai_hddt")


def _la_dieu_chinh_nhanh(r):
	"""Màn danh sách: tờ nháp có trạng thái hoá đơn điện tử "Điều chỉnh". Đọc ô
	trên chính tờ, không hỏi M-Invoice từng tờ (màn danh sách đọc vài trăm tờ)."""
	from vagabond import hd_dieu_chinh
	return str(r.get("custom_trang_thai_hddt") or "").strip() == hd_dieu_chinh.TT_DIEU_CHINH


def _co_o_thay_the():
	from vagabond import hd_dieu_chinh, hd_thay_the
	return hd_dieu_chinh.co_truong("Purchase Invoice", hd_thay_the.O_DAU)


def _thay_the(name, cong_ty=None):
	"""Tờ này bị tờ khác thay, hay thay cho tờ khác (hd_thay_the). Lỗi đọc không chặn màn đối chiếu."""
	try:
		from vagabond import hd_thay_the
		return hd_thay_the.thong_tin(name, cong_ty=cong_ty) or {}
	except Exception:
		frappe.log_error(frappe.get_traceback(), "doi_chieu_mua: doc to thay the")
		return {}


def _dieu_chinh(name, cong_ty=None):
	"""Thông tin hoá đơn điều chỉnh của một tờ ({} nếu không dính). Lỗi đọc thì
	ghi nhật ký và coi như không dính, không làm hỏng màn Đối chiếu."""
	try:
		from vagabond import hd_dieu_chinh
		return (hd_dieu_chinh.thong_tin(name, cong_ty=cong_ty) if cong_ty is not None else hd_dieu_chinh.thong_tin(name)) or {}
	except Exception:
		try:
			frappe.log_error(frappe.get_traceback(), "doi_chieu_mua: hoa don dieu chinh")
		except Exception:
			pass  # Lỗi ghi nhật ký cũng không được làm hỏng màn Đối chiếu.
		return {}


@frappe.whitelist(methods=["POST"])
def ghi_so_dieu_chinh(name, tk=None):
	"""v666: ghi sổ một tờ hoá đơn điều chỉnh vào tờ gốc đã ghi sổ.

	Tờ âm thành phiếu nợ trả lại gắn tờ gốc (return_against): công nợ tờ gốc
	giảm đúng số điều chỉnh, không đụng tồn kho. Đi qua đúng một cửa ghi sổ có
	hạch toán của màn này (`_ghi_so_co_hach_toan`)."""
	_kiem_quyen()
	if not _ghi_so_duoc():
		frappe.throw("Chỉ kế toán mới ghi sổ hoá đơn mua được. Nhờ kế toán ghi sổ giúp tờ này.")
	from vagabond import hd_dieu_chinh
	doc = hd_dieu_chinh.chuan_bi_ghi_so(name)
	_ghi_so_co_hach_toan(doc, tk)
	goc = doc.get("return_against") or ""
	return {
		"name": doc.name, "da_ghi_so": 1, "trang_thai": doc.status, "goc": goc,
		"loi_nhan": "Đã ghi sổ tờ điều chỉnh %s%s." % (
			doc.name, (" vào tờ gốc " + goc + ", công nợ tờ gốc đã giảm theo") if goc else ""),
	}


def chan_vuot_luong_da_nhan(doc, method=None):
	"""Giữ lượng ngay submit, kể cả PI nối từ Desk/API hay hai nháp song song.

	ERPNext PurchaseInvoice.validate_multiple_billing dùng field 'amount'
	cho Purchase Receipt/pr_detail. Giá PI thấp hơn PR có thể qua cửa tiền
	dù đã quá lượng, nên phải kiểm thêm qty * conversion_factor. Frappe
	Document._save chạy before_submit trước db_update/on_submit trong cùng
	giao dịch. Khoá các dòng PR theo tên và current read PI đã ghi sổ để
	hai giao dịch không cùng dùng lại lượng từ ảnh chụp REPEATABLE READ.
	"""
	can = {}
	for d in doc.get("items") or []:
		if d.get("pr_detail"):
			can[d.pr_detail] = can.get(d.pr_detail, 0) + dvt_mua.ton(d.qty, d.conversion_factor)
	if not can:
		return
	ten = sorted(can)
	phieu = frappe.db.sql("""select name, parent, qty, uom, conversion_factor
		from `tabPurchase Receipt Item` where name in %(ten)s
		order by name for update""", {"ten": ten}, as_dict=True)
	phieu = dong_hieu_luc(phieu, khoa=True)
	theo_dong = {r.name: r for r in phieu}
	can = {t: 0 for t in ten}
	for d in doc.get("items") or []:
		if d.get("pr_detail") in theo_dong:
			r = theo_dong[d.pr_detail]
			if r.get("can_cu_quy_cach") and abs(flt(d.conversion_factor) - flt(r.conversion_factor)) > 0.000001:
				frappe.throw("Dòng hoá đơn nối phiếu %s phải dùng hệ số đã xác nhận %g. Tải lại đối chiếu trước khi ghi sổ." % (r.parent, r.conversion_factor))
			can[d.pr_detail] += luong_da_ghi(d, r)
	da = {t: 0 for t in ten}
	ai = {t: [] for t in ten}
	# Child docstatus được core cập nhật cùng giao dịch. Không JOIN khoá
	# parent PI khác: mỗi submit đã giữ khoá parent riêng trước hook này.
	# Index (pr_detail,docstatus) của patch mua_hddt_v446 chỉ quét trạng
	# thái 1, tránh chờ dòng nháp 0 của submit đang đợi khoá PR.
	for d in frappe.db.sql("""select d.parent, d.pr_detail, d.qty, d.uom, d.conversion_factor
		from `tabPurchase Invoice Item` d FORCE INDEX (vgb_pr_docstatus_227)
		where d.pr_detail in %(ten)s and d.docstatus = 1 and d.parent != %(hd)s
		order by d.pr_detail, d.name for update""", {"ten": ten, "hd": doc.name}, as_dict=True):
		da[d.pr_detail] += luong_da_ghi(d, theo_dong[d.pr_detail])
		if d.parent and d.parent not in ai[d.pr_detail]:
			ai[d.pr_detail].append(d.parent)
	for r in phieu:
		nhan = dvt_mua.ton(r.qty, r.conversion_factor)
		# Trả hàng giảm lượng đã ghi; core kiểm quan hệ return và chứng từ gốc.
		if can[r.name] > 0 and da[r.name] + can[r.name] > nhan + 0.0001:
			# Noi ten hoa don da lay va noi duong ra, thay vi mot cau chan
			# khong biet di dau (chi Dung, HĐ 3019 ngay 10/09/2026).
			frappe.throw(cau_chan_vuot_luong(r.parent, nhan, da[r.name], can[r.name], ai[r.name]))


def cau_chan_vuot_luong(phieu, nhan, da, can, hoa_don):
	"""Câu báo khi tờ hoá đơn đòi nhiều hơn phần phiếu nhập còn lại. THUẦN."""
	return (
		"Phiếu nhập %s đã nhận %g đơn vị kho, hoá đơn %s đã ghi sổ lấy %g, "
		"chỉ còn %g, nhưng tờ này đang dùng %g. Mở màn Đối chiếu hoá đơn mua, "
		"bấm \"Nối phiếu\" lại để máy gỡ dấu nối cũ và chia theo lượng còn thật, "
		"hoặc chọn thêm phiếu nhập khác còn lượng."
		% (phieu, nhan, ", ".join(hoa_don) or "khác", da, max(0, nhan - da), can)
	)


def _cong_ty_doc():
	if set(frappe.get_roles()) & QUYEN:
		return None
	from vagabond.ncc import _cong_ty_doc as doc
	return doc()


def _kiem_hd_doc(name, cong_ty):
	if frappe.db.get_value("Purchase Invoice", name, "company") != cong_ty:
		frappe.throw("Hoá đơn không thuộc công ty được đọc.", frappe.PermissionError)


def _phieu_doc_duoc(name, cong_ty, ncc):
	p = frappe.db.get_value("Purchase Receipt", name, ["company", "supplier", "docstatus"], as_dict=True)
	return bool(p and p.get("company") == cong_ty and p.get("supplier") == ncc and p.get("docstatus") == 1)


def _loc_noi_doc(dong, cong_ty, ncc):
	"""Bỏ đầu nối cũ sai phạm vi trước khi đọc dòng phiếu nhập."""
	hop_le = {p for p in {r.get("purchase_receipt") for r in dong} if p and _phieu_doc_duoc(p, cong_ty, ncc)}
	for r in dong:
		p = r.get("purchase_receipt")
		if p not in hop_le:
			r["purchase_receipt"] = ""
			r["pr_detail"] = ""
		elif r.get("pr_detail") and frappe.db.get_value("Purchase Receipt Item", r["pr_detail"], "parent") != p:
			r["pr_detail"] = ""
