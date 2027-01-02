# -*- coding: utf-8 -*-
"""Tach buoc DUYET CHI ra khoi buoc GHI SO tren phieu chi.

Anh Viet 03/09/2026, kem anh phieu APP-26-09-050:

    *"APP ma giam doc duyet xong sao lai de trang thai la da thanh toan?
    Giam doc duyet la moi duyet chi thoi, ke toan chi tien roi dinh kem UNC,
    khop giao dich SePay vao thi moi ghi so va chuyen trang thai da thanh
    toan chu."*

Anh dung. Duong duyet phieu chi dang chay gop hai viec vao mot buoc:

    Nhap -> Cho FIN kiem tra -> Cho giam doc duyet -> "Da duyet - Da ghi so"

Buoc cuoi vua la chu ky cua giam doc vua la lenh ghi so (no dat trang thai
chung tu sang da ghi so). Nghia la giam doc bam Duyet chi mot cai la:

  - tien roi khoi so, cong no nha cung cap giam,
  - trong khi CHUA AI chuyen mot dong nao,
  - chua co uy nhiem chi nao,
  - chua doi chieu voi mot giao dich ngan hang nao.

Sai o cho nao: duyet chi la mot LOI HUA se tra, con ghi so la ghi nhan tien
DA ROI khoi tai khoan. Gop hai cai lam mot thi so sach luon di truoc thuc te,
va cai gia phai tra chi lo ra vao cuoi thang khi so du ngan hang khong khop
voi so du tren so.

Duong moi, them dung mot buoc:

    ... -> Cho giam doc duyet -> DA DUYET CHI, CHO CHUYEN TIEN -> Da ghi so
                                (giam doc ky)            (ke toan xac nhan)

Buoc moi KHONG ghi so. Ke toan chuyen tien that, dinh uy nhiem chi, doi
chieu voi giao dich SePay, roi moi bam mot nut de phieu ghi so.

BA HANG RAO khi ghi so, cai nao thieu cung chan:

  1. Phieu phai da qua chu ky giam doc.
  2. Phai co it nhat mot to uy nhiem chi dinh kem.
  3. Giao dich ngan hang mang ma phieu phai da ve, va tong tien chi ra
     phai du.

Rieng hang rao ba co duong thoat CO VET: chuyen khoan lien ngan hang ngoai
gio thi giao dich co the ve cham, ma tien thi da di that. Ke toan truong go
mot cau ly do la ghi so duoc, va cau do nam lai tren phieu cho ky sau doc.
Khong co duong thoat nay thi den luc ket, nguoi ta se tim cach vong qua ca
he thong, va vong qua thi khong con vet nao het.

Tep nay giu phep THUAN o dau va phan cham Frappe o cuoi.
"""

import frappe
from frappe.utils import cint, flt

PE = "Payment Entry"
PO = "Purchase Order"

TEN_WORKFLOW = "Duyet phieu chi APP"

# Ten cac buoc. Ba buoc dau va buoc cuoi GIU NGUYEN TEN CU: tren he dang co
# phieu mang dung nhung chuoi nay trong o trang thai, doi ten la phieu cu tro
# vao mot buoc khong con ton tai.
TT_NHAP = "Nháp"
TT_CHO_FIN = "Chờ FIN kiểm tra"
TT_CHO_GD = "Chờ giám đốc duyệt"
TT_DA_DUYET_CHI = "Đã duyệt chi - chờ chuyển tiền"
TT_DA_GHI_SO = "Đã duyệt - Đã ghi sổ"
TT_TRA_LAI = "Bị trả lại"

# Nhan doc tren app. O trang thai cu ten la "Da duyet - Da ghi so", nhung tu
# nay no chi con nghia "tien da di va da ghi so", nen app doc khac di.
NHAN = {
	TT_NHAP: "Nháp",
	TT_CHO_FIN: "Chờ kế toán kiểm tra",
	TT_CHO_GD: "Chờ giám đốc duyệt chi",
	TT_DA_DUYET_CHI: "Đã duyệt chi, chờ chuyển tiền",
	TT_DA_GHI_SO: "Đã chuyển tiền, đã ghi sổ",
	TT_TRA_LAI: "Bị trả lại",
}

# Buoc chua ghi so: tien chua di, phieu con phai co nguoi dung tay vao.
TT_CHUA_GHI_SO = (TT_NHAP, TT_CHO_FIN, TT_CHO_GD, TT_DA_DUYET_CHI, TT_TRA_LAI)

VAI_GD = {"AP Giám đốc", "System Manager"}
VAI_FIN = {"AP Kiểm soát (FIN)", "Accounts Manager", "Accounts User", "System Manager"}
# Ai duoc ghi so khi giao dich ngan hang chua ve. Hep hon VAI_FIN mot bac.
VAI_BO_QUA_SEPAY = {"Accounts Manager", "System Manager"}

# Sai lech cho phep giua tien tren phieu va tien ngan hang bao da chi.
# Mot dong: chenh vai tram dong la phi chuyen khoan hoac lam tron.
SAI_LECH_CHO_PHEP = 1.0


# ------------------------------------------------------------- phep THUAN


def nhan_buoc(buoc):
	"""Ten buoc doc duoc tren app."""
	return NHAN.get(str(buoc or "").strip(), str(buoc or "").strip())


def chua_ghi_so(buoc):
	"""Phieu o buoc nay thi tien chua ra khoi so."""
	return str(buoc or "").strip() in TT_CHUA_GHI_SO


def sepay_du(tien_phieu, tien_da_chi):
	"""Giao dich ngan hang mang ma phieu da du tien chua."""
	return 1 if flt(tien_da_chi) >= flt(tien_phieu) - SAI_LECH_CHO_PHEP else 0


def soat_ghi_so(buoc, so_unc, tien_phieu, tien_da_chi, ly_do_som="", duoc_bo_qua=0):
	"""Phieu nay ghi so duoc chua. Tra ve {"ok", "vi_sao", "thieu"}.

	`thieu` la danh sach ma nhung dieu kien con thieu, de man hinh biet to
	do dung o nao thay vi chi hien mot cau chung chung.
	"""
	thieu = []
	if str(buoc or "").strip() != TT_DA_DUYET_CHI:
		thieu.append("chua_duyet")
	if cint(so_unc) <= 0:
		thieu.append("thieu_unc")
	du = sepay_du(tien_phieu, tien_da_chi)
	if not du:
		if (ly_do_som or "").strip() and cint(duoc_bo_qua):
			pass
		else:
			thieu.append("chua_ve_tien")
	if not thieu:
		return {"ok": 1, "vi_sao": "", "thieu": []}
	return {"ok": 0, "vi_sao": cau_thieu(thieu, tien_phieu, tien_da_chi), "thieu": thieu}


def cau_thieu(thieu, tien_phieu=0, tien_da_chi=0):
	"""Cau noi cho nguoi dung, noi ro thieu gi va phai lam gi."""
	cau = []
	if "chua_duyet" in thieu:
		cau.append(
			"Phiếu chưa qua chữ ký giám đốc. Duyệt chi xong mới tới bước "
			"chuyển tiền."
		)
	if "thieu_unc" in thieu:
		cau.append(
			"Chưa đính uỷ nhiệm chi. Chuyển tiền xong thì chụp hoặc tải tờ "
			"uỷ nhiệm chi lên phiếu, đó là bằng chứng tiền đã rời tài khoản."
		)
	if "chua_ve_tien" in thieu:
		cau.append(
			"Chưa thấy giao dịch ngân hàng nào mang mã phiếu này, hoặc số "
			"tiền chưa đủ (%s trên %s). Chờ ngân hàng đẩy về, hoặc nếu tiền "
			"đã đi thật thì kế toán trưởng ghi một câu lý do rồi ghi sổ."
			% (_tien(tien_da_chi), _tien(tien_phieu))
		)
	return "<br><br>".join(cau)


def _tien(x):
	try:
		return "{:,.0f} đ".format(float(x or 0)).replace(",", ".")
	except Exception:
		return "0 đ"


def khuon_workflow():
	"""Khuon duong duyet phieu chi, dung de dung lai bang ma nguon.

	Tra ve (states, transitions) dang danh sach tu dien THUAN, khong cham
	Frappe, de ca kiem doc duoc ma khong can site.
	"""
	states = [
		{"state": TT_NHAP, "doc_status": "0", "allow_edit": "AP Officer"},
		{"state": TT_CHO_FIN, "doc_status": "0", "allow_edit": "AP Kiểm soát (FIN)"},
		{"state": TT_CHO_GD, "doc_status": "0", "allow_edit": "AP Giám đốc"},
		# Buoc moi. doc_status 0: chu ky cua giam doc KHONG ghi so.
		{"state": TT_DA_DUYET_CHI, "doc_status": "0", "allow_edit": "AP Kiểm soát (FIN)"},
		{"state": TT_DA_GHI_SO, "doc_status": "1", "allow_edit": "AP Kiểm soát (FIN)"},
		{"state": TT_TRA_LAI, "doc_status": "0", "allow_edit": "AP Officer"},
	]
	trans = [
		{"state": TT_NHAP, "action": "Gửi kiểm tra", "next_state": TT_CHO_FIN,
			"allowed": "AP Officer"},
		{"state": TT_CHO_FIN, "action": "Xác nhận hợp lệ", "next_state": TT_CHO_GD,
			"allowed": "AP Kiểm soát (FIN)"},
		{"state": TT_CHO_FIN, "action": "Trả lại", "next_state": TT_TRA_LAI,
			"allowed": "AP Kiểm soát (FIN)"},
		# Giam doc ky. KHONG con di thang toi buoc ghi so nua.
		{"state": TT_CHO_GD, "action": "Duyệt chi", "next_state": TT_DA_DUYET_CHI,
			"allowed": "AP Giám đốc"},
		{"state": TT_CHO_GD, "action": "Trả lại", "next_state": TT_TRA_LAI,
			"allowed": "AP Giám đốc"},
		# Ke toan xac nhan tien da di. Day moi la luc phieu ghi so.
		{"state": TT_DA_DUYET_CHI, "action": "Xác nhận đã chuyển tiền",
			"next_state": TT_DA_GHI_SO, "allowed": "AP Kiểm soát (FIN)"},
		{"state": TT_DA_DUYET_CHI, "action": "Trả lại", "next_state": TT_TRA_LAI,
			"allowed": "AP Kiểm soát (FIN)"},
		{"state": TT_TRA_LAI, "action": "Gửi kiểm tra", "next_state": TT_CHO_FIN,
			"allowed": "AP Officer"},
	]
	return states, trans


# ---------------------------------------------------------- cham Frappe

# O ghi vet tren phieu chi. Ba o deu chi de DOC LAI, khong o nao dung vao
# con so tien.
TRUONG_MOI = {
	"Vagabond Ho So TT": [
		{
			"fieldname": "vgb_tt_ly_do_som",
			"label": "Lý do ghi nhận khi chưa thấy giao dịch",
			"fieldtype": "Small Text",
			"read_only": 1,
			"description": (
				"Kế toán trưởng ghi khi tiền đã chuyển thật mà giao dịch ngân "
				"hàng chưa đẩy về. Để lại cho kỳ sau đối chiếu."
			),
		},
	],
	"Payment Entry": [
		{
			"fieldname": "vgb_chi_ma_gd",
			"label": "Mã giao dịch ngân hàng",
			"fieldtype": "Data",
			"read_only": 1,
			"description": "Số tham chiếu của giao dịch chuyển tiền, máy ghi khi kế toán xác nhận.",
		},
		{
			"fieldname": "vgb_chi_ly_do_som",
			"label": "Lý do ghi sổ khi chưa thấy giao dịch",
			"fieldtype": "Small Text",
			"read_only": 1,
			"description": (
				"Kế toán trưởng ghi câu này khi tiền đã chuyển thật mà giao "
				"dịch ngân hàng chưa đẩy về. Để lại cho kỳ sau đối chiếu."
			),
		},
		{
			"fieldname": "vgb_chi_boi",
			"label": "Người xác nhận đã chuyển tiền",
			"fieldtype": "Data",
			"read_only": 1,
		},
		{
			"fieldname": "vgb_chi_unc",
			"label": "Uỷ nhiệm chi của phiếu này",
			"fieldtype": "Small Text",
			"read_only": 1,
			"description": (
				"Kế toán đánh dấu ĐÚNG tờ nào là uỷ nhiệm chi, lúc bấm xác "
				"nhận đã chuyển tiền. Đếm mọi tệp đính kèm thì bảng báo giá "
				"cũng tính là uỷ nhiệm chi, và hàng rào thành ra không rào gì."
			),
		},
	],
}


def _dung_san_ten(states, trans):
	"""Dung san ban ghi ten buoc va ten nut truoc khi luu duong duyet.

	Frappe soi lien ket: ten buoc phai co san trong Workflow State, ten nut
	phai co san trong Workflow Action Master. Thieu mot cai la luu hong, ma
	hong o day thi duong duyet nam nguyen ban cu trong khi hang rao moi da
	chay - phieu chi tac ngay giua duong. Da xay ra dung the ngay 04/09/2026.
	"""
	for s in states:
		ten = s["state"]
		if not frappe.db.exists("Workflow State", ten):
			frappe.get_doc({
				"doctype": "Workflow State",
				"workflow_state_name": ten,
			}).insert(ignore_permissions=True)
	for t in trans:
		ten = t["action"]
		if not frappe.db.exists("Workflow Action Master", ten):
			frappe.get_doc({
				"doctype": "Workflow Action Master",
				"workflow_action_name": ten,
			}).insert(ignore_permissions=True)


def dung_workflow():
	"""Dung lai duong duyet phieu chi bang ma nguon. Goi tu after_migrate.

	Lam lai duoc khong gioi han lan. KHONG dung vao phieu nao dang chay: chi
	dat lai danh sach buoc va danh sach duong di cua ban thiet ke.
	"""
	try:
		if not frappe.db.exists("Workflow", TEN_WORKFLOW):
			# Chua co thi khong tu dung moi: duong duyet dinh toi tien, dung
			# ra roi khong ai hay la nguy hiem hon la khong co. Ghi lai de
			# nguoi doc Error Log biet ma dung tay.
			frappe.log_error(
				"Chua co duong duyet %s tren he nay, khong tu dung." % TEN_WORKFLOW,
				"duyet_chi: thieu workflow",
			)
			return
		w = frappe.get_doc("Workflow", TEN_WORKFLOW)
		states, trans = khuon_workflow()
		_dung_san_ten(states, trans)
		cu_state = {s.state: s for s in (w.states or [])}
		w.set("states", [])
		for s in states:
			cu = cu_state.get(s["state"])
			w.append("states", {
				"state": s["state"],
				"doc_status": s["doc_status"],
				"allow_edit": s["allow_edit"],
				"update_field": cu.update_field if cu else None,
				"update_value": cu.update_value if cu else None,
			})
		w.set("transitions", [])
		for t in trans:
			w.append("transitions", {
				"state": t["state"],
				"action": t["action"],
				"next_state": t["next_state"],
				"allowed": t["allowed"],
			})
		w.is_active = 1
		w.flags.ignore_permissions = True
		w.save(ignore_permissions=True)
		frappe.db.commit()
	except Exception:
		frappe.log_error(frappe.get_traceback(), "duyet_chi: dung workflow")


def la_phieu_chi_app(doc):
	"""Phieu nay co thuoc duong duyet phieu chi khong.

	Nhan dien bang NEO VAO DON MUA: phieu tra truoc neo vao Purchase Order,
	con but toan cua man Ho so thanh toan neo vao Purchase Invoice. Nho vay
	hang rao o day khong bao gio cham vao luong kia.
	"""
	if (doc.get("payment_type") or "") != "Pay":
		return 0
	if (doc.get("party_type") or "") != "Supplier":
		return 0
	for r in doc.get("references") or []:
		if (r.get("reference_doctype") or "") == PO:
			return 1
	return 0


# v613 (anh Việt 27/10/2026): báo Zalo từng bước duyệt phiếu chi APP. Bước -> (hàm gửi, tiêu đề).
# Mỗi tin một hàm gửi với mã tin viết thẳng: ca thu_tin_zalo_604 dò từng lời gọi bao()
# phải có ma_tin hằng, để nhóm đã tích Tin nhận không bao giờ lỡ tin vì mã tính lúc chạy.
TIN_BUOC = {
	TT_CHO_GD: ("_bao_app_cho_gd", "Phiếu chi %s chờ giám đốc duyệt"),
	TT_DA_DUYET_CHI: ("_bao_app_da_duyet", "Phiếu chi %s giám đốc đã duyệt, chờ chuyển tiền"),
	TT_TRA_LAI: ("_bao_app_tra_lai", "Phiếu chi %s bị trả lại"),
	TT_DA_GHI_SO: ("_bao_app_da_chi", "Phiếu chi %s đã chuyển tiền và ghi sổ"),
}


# Hai câu mở đầu của vết ghi sổ, chuỗi duyệt đọc lại để biết lúc ghi.
VET_XAC_NHAN = "Xác nhận đã chuyển tiền"
VET_MAY_GHI = "Máy ghi sổ theo uỷ nhiệm chi và sao kê"


def tin_doi_buoc(cu, moi):
	"""THUẦN: (tên hàm gửi, tiêu đề) khi phiếu vừa sang bước moi từ bước cu; None nếu không đổi
	bước hoặc bước không cần báo."""
	if not moi or moi == cu:
		return None
	return TIN_BUOC.get(moi)


def dong_tin_buoc(moi, tien, ncc, nguoi, ma_gd="", may=0):
	"""THUẦN: các dòng của tin đổi bước phiếu chi (tin kế toán, được mang số tiền)."""
	dong = ["%s cho %s" % (_tien(tien), ncc or "nhà cung cấp")]
	if moi == TT_CHO_GD:
		dong.append("Kế toán %s đã kiểm hợp lệ. Giám đốc mở phiếu bấm Duyệt chi hoặc Trả lại." % (nguoi or ""))
	elif moi == TT_DA_DUYET_CHI:
		dong.append("Giám đốc %s đã duyệt. Kế toán chuyển khoản, đính uỷ nhiệm chi rồi bấm Xác nhận đã chuyển tiền." % (nguoi or ""))
	elif moi == TT_TRA_LAI:
		dong.append("%s trả lại phiếu. Người lập xem lý do trong phiếu, sửa rồi gửi kiểm tra lại." % (nguoi or "Người duyệt"))
	elif moi == TT_DA_GHI_SO and may:
		dong.append("Giám đốc đã duyệt, có uỷ nhiệm chi và sao kê%s đúng số tiền nên máy đã ghi sổ. Kế toán không cần bấm thêm."
			% ((" " + ma_gd) if ma_gd else ""))
	elif moi == TT_DA_GHI_SO:
		dong.append("Kế toán %s đã chuyển tiền%s. Phiếu đã ghi sổ, thư báo nhà cung cấp tự gửi khi có email."
			% (nguoi or "", (", mã giao dịch %s" % ma_gd) if ma_gd else ""))
	return dong


def _bao_app_cho_gd(tieu, dong, **kw):
	from vagabond import kenh_zalo
	return kenh_zalo.bao_hoac_ghi_loi("viec", "cong_no", tieu, dong, ma_tin="bgd_app_cho_duyet", **kw)


def _bao_app_da_duyet(tieu, dong, **kw):
	from vagabond import kenh_zalo
	return kenh_zalo.bao_hoac_ghi_loi("viec", "cong_no", tieu, dong, ma_tin="kt_app_da_duyet", kiem="app_da_duyet", **kw)


def con_cho_chuyen_tien(ma):
	"""Phiếu còn chờ kế toán chuyển tiền và ghi sổ không (kenh_zalo.DIEU_KIEN)."""
	return frappe.db.get_value(PE, ma, ["workflow_state", "docstatus"]) == (TT_DA_DUYET_CHI, 0)


def _bao_app_tra_lai(tieu, dong, **kw):
	from vagabond import kenh_zalo
	return kenh_zalo.bao_hoac_ghi_loi("viec", "cong_no", tieu, dong, ma_tin="kt_app_tra_lai", **kw)


def _bao_app_da_chi(tieu, dong, **kw):
	from vagabond import kenh_zalo
	return kenh_zalo.bao_hoac_ghi_loi("thong_bao", "cong_no", tieu, dong, ma_tin="kt_app_da_chi", **kw)


def _may_ghi(doc):
	"""Lượt này do máy tự ghi (lo_chi_tra_truoc.ghi_nhan, tu_dong), không phải kế toán bấm."""
	return bool((getattr(doc, "flags", None) or {}).get("vgb_may_tu_ghi"))


def bao_doi_buoc(doc, method=None):
	"""Hook Payment Entry on_update và on_submit: phiếu chi APP vừa đổi bước thì báo Zalo.

	Hai hook vì Desk bấm "Xác nhận đã chuyển tiền" đi thẳng submit (chỉ on_submit), còn app
	lưu bước rồi mới submit (on_update). Bước cuối khoá theo phiếu nên không báo hai lần.
	Không bao giờ làm hỏng phiếu: lỗi lẻ ghi Error Log; lỗi làm chết giao dịch thì đi lên."""
	try:
		if not la_phieu_chi_app(doc):
			return
		truoc = doc.get_doc_before_save() if hasattr(doc, "get_doc_before_save") else None
		cu = truoc.get("workflow_state") if truoc else None
		moi = doc.get("workflow_state")
		tin = tin_doi_buoc(cu, moi)
		if not tin:
			return
		ham, tieu = tin
		nguoi = frappe.utils.get_fullname(frappe.session.user)
		khoa = "app-buoc:%s:%s" % (doc.name, moi)
		if moi != TT_DA_GHI_SO:
			khoa += ":" + str(doc.get("modified") or "")[:19]
		globals()[ham](tieu % doc.name,
			dong_tin_buoc(moi, flt(doc.get("paid_amount")), doc.get("party_name") or doc.get("party"), nguoi,
				doc.get("vgb_chi_ma_gd") or "", 1 if _may_ghi(doc) else 0),
			link=frappe.utils.get_url("/app/payment-entry/%s" % doc.name), khoa=khoa, nguon=doc.name)
	except Exception as e:
		from vagabond.loi_csdl import chet_giao_dich
		if chet_giao_dich(e):
			raise
		frappe.log_error(frappe.get_traceback(), "duyet_chi: bao zalo doi buoc loi")


def _so_unc(doc):
	"""So to uy nhiem chi cua phieu.

	Dem o `vgb_chi_unc` chu KHONG dem moi tep dinh kem. Phieu APP-26-09-050
	co ba tep dinh kem ma ca ba deu la bang bao gia va hoa don dau vao; dem
	tep dinh kem thi hang rao xanh trong khi chua ai chuyen mot dong nao.
	"""
	try:
		from vagabond import tep_dinh_kem

		return len(tep_dinh_kem.doc_ds(doc.get("vgb_chi_unc")))
	except Exception:
		frappe.log_error(frappe.get_traceback(), "duyet_chi: dem UNC")
		return 0


def tien_ra(ten_phieu):
	"""Bằng chứng tiền ra của phiếu: {chi, so_gd, ma_gd, lo, vi_sao}.

	Trước hết là dòng sao kê mang mã phiếu. Không có thì tìm phần của phiếu trên
	dòng MB trừ GỘP cả lô chi (v1026), cùng phép chia với màn Lô chi; `lo` là mã
	lô, `vi_sao` nói vì sao dòng gộp không dùng được."""
	from vagabond.ho_so_tt import _sepay_theo_ma_app

	o = (_sepay_theo_ma_app([ten_phieu]) or {}).get(ten_phieu) or {}
	ra = {"chi": flt(o.get("chi")), "so_gd": cint(o.get("so_gd")), "ma_gd": o.get("ma_gd") or "", "lo": "", "vi_sao": "",
		"ngay": o.get("ngay_cuoi") or "", "ds_gd": sorted(x for x in o.get("ds_gd") or [] if x)}
	if ra["so_gd"]:
		return ra
	from vagabond.lo_chi import phan_cua_ho_so

	pe = frappe.db.get_value(PE, ten_phieu, ["name", "paid_amount", "paid_from"], as_dict=True)
	lo = phan_cua_ho_so(ten_phieu, flt(pe.paid_amount)) if pe else None
	if not lo:
		return ra
	ly = lo["cau"] or _ly_do_dong_gop(pe, lo["bt"])
	if ly:
		return dict(ra, vi_sao=ly)
	return dict(ra, chi=flt(pe.paid_amount), so_gd=1, ma_gd=lo["bt"], lo=lo["lo"], ngay="")


def _con_cho_phieu(g, khoa=False):
	"""Phần dòng sao kê chưa đối chiếu và chưa hồ sơ nào giữ."""
	from vagabond import bo_sao_ke_db as bs
	from vagabond.bo_sao_ke import phan_con

	return phan_con(flt(g.withdrawal), bs._loi(g.name) if khoa else [dict(doctype=r.payment_document, name=r.payment_entry,
		tien=r.allocated_amount) for r in g.payment_entries or []], bs._cac_bo(g.name, khoa), g.name)


def _da_noi(g, ten_pe):
	return any(r.payment_document == PE and r.payment_entry == ten_pe for r in g.payment_entries or [])


def _ly_do_dong_gop(pe, bt):
	"""Vì sao phần của phiếu trên dòng gộp không dùng được. Rỗng là được."""
	g = frappe.get_doc("Bank Transaction", bt)
	if frappe.db.get_value("Bank Account", g.bank_account, "account") != pe.paid_from:
		return "Dòng sao kê của lô thuộc tài khoản khác tài khoản chi của phiếu."
	if not _da_noi(g, pe.name) and _con_cho_phieu(g) + LECH_NOI < flt(pe.paid_amount):
		return "Dòng sao kê của lô không còn đủ tiền cho phiếu này. Kế toán đối chiếu tay."
	return ""


def ly_do_dong_rieng(pe, bt):
	"""Dòng sao kê mang mã phiếu có đúng tài khoản chi và còn nguyên tiền không.

	Dùng khi ghi nhận từ Lô chi: phiếu chỉ vào sổ khi chắc nối được sao kê."""
	g = frappe.get_doc("Bank Transaction", bt)
	return ly_do_khong_noi(dict(pe.as_dict(), docstatus=1), g.as_dict(),
		frappe.db.get_value("Bank Account", g.bank_account, "account"), False)


def _bang_chung(ten_phieu):
	"""`tien_ra`, đọc hỏng thì ghi lỗi và coi như chưa thấy tiền."""
	try:
		return tien_ra(ten_phieu)
	except Exception:
		frappe.log_error(frappe.get_traceback(), "duyet_chi: doc SePay")
		return {"chi": 0.0, "so_gd": 0, "ma_gd": "", "lo": "", "vi_sao": ""}


def _da_chi_theo_sepay(ten_phieu):
	"""Tien ngan hang bao da chi ra cho ma phieu nay."""
	g = _bang_chung(ten_phieu)
	return g["chi"], g["ma_gd"]


def chan_ghi_so_som(doc, method=None):
	"""Chan phieu chi ghi so khi tien chua thuc su di.

	Dat o `before_submit`: luu nhap thi cu cho luu, chi chan dung luc con so
	sap cham vao so cai. Hang rao nay soi CA hai duong - nut tren Desk va
	nut tren app - vi ca hai deu di qua day.
	"""
	try:
		if not la_phieu_chi_app(doc):
			return
		if cint(doc.get("vgb_da_soat_duyet_chi") or 0):
			return
		if doc.flags.get("vgb_da_soat_duyet_chi"):
			return
		so_unc = _so_unc(doc)
		da_chi, _ = _da_chi_theo_sepay(doc.name)
		kq = soat_ghi_so(
			doc.get("workflow_state"),
			so_unc,
			flt(doc.get("paid_amount")),
			da_chi,
			doc.get("vgb_chi_ly_do_som") or "",
			1 if (VAI_BO_QUA_SEPAY & set(frappe.get_roles())) else 0,
		)
	except Exception:
		# Hang rao hong KHONG duoc chan ca duong tien: ghi lai roi cho di
		# tiep, vi chan nham con te hon khong chan.
		frappe.log_error(frappe.get_traceback(), "duyet_chi: soat truoc khi ghi so")
		return
	if kq["ok"]:
		return
	frappe.throw(kq["vi_sao"], title="Chưa ghi sổ phiếu chi được")


BUOC_CHUOI = (
	("lap", "Lập phiếu", None),
	("fin", "Kế toán kiểm tra", TT_CHO_GD),
	("gd", "Giám đốc duyệt chi", TT_DA_DUYET_CHI),
	("chi", "Chuyển tiền, ghi sổ", TT_DA_GHI_SO),
)


def dung_chuoi_duyet(vet, nguoi_lap, ngay_lap, chi_boi, chi_luc, da_ghi_so):
	"""Chuỗi duyệt bốn bước của một phiếu chi, cho màn kiểu hồ sơ APP. THUẦN.

	`vet`: dòng Comment kiểu Workflow của phiếu ({content, owner, creation}),
	nội dung là bước MỚI sau mỗi lần bấm (frappe.model.workflow.apply_workflow).
	Chỉ tính lượt gửi gần nhất: sau lần "Bị trả lại" cuối, người lập gửi lại
	thì kế toán, giám đốc phải duyệt lại, dấu duyệt của lượt cũ không còn.
	Bước chuyển tiền đi cửa riêng (xac_nhan_da_chuyen), không có Comment
	Workflow: đọc vgb_chi_boi và trạng thái ghi sổ.
	"""
	ds = sorted([v for v in (vet or []) if v.get("content")], key=lambda v: str(v.get("creation") or ""))
	tu = 0
	for i, v in enumerate(ds):
		if _chu(v.get("content")) == TT_TRA_LAI:
			tu = i + 1
	luot = {}
	for v in ds[tu:]:
		b = _chu(v.get("content"))
		if b == TT_CHO_GD and b in luot:
			# v1187 (Codex #1192): về lại Chờ giám đốc duyệt trong cùng lượt là đổi tài
			# khoản nhận sau khi đã duyệt. Kế toán giữ dấu cũ, chữ ký giám đốc hết giá trị.
			luot.pop(TT_DA_DUYET_CHI, None)
			continue
		luot[b] = v
	ra = []
	for ma, nhan, buoc in BUOC_CHUOI:
		if ma == "lap":
			ra.append({"ma": ma, "nhan": nhan, "xong": 1, "ai": nguoi_lap or "", "luc": str(ngay_lap or "")})
		elif ma == "chi":
			xong = 1 if da_ghi_so else 0
			ra.append({"ma": ma, "nhan": nhan, "xong": xong, "ai": (chi_boi or "") if xong else "",
				"luc": str(chi_luc or "")[:10] if xong else ""})
		else:
			v = luot.get(buoc)
			ra.append({"ma": ma, "nhan": nhan, "xong": 1 if v else 0, "ai": (v or {}).get("owner") or "",
				"luc": str((v or {}).get("creation") or "")[:10], "luc_ky": str((v or {}).get("creation") or "")})
	return ra


def _chu(x):
	import re

	return re.sub(r"<[^>]*>", "", str(x or "")).strip()


@frappe.whitelist()
def chuoi_duyet(name):
	"""Chuỗi duyệt của phiếu chi, tên người thật. Chỉ ĐỌC, ai đọc được phiếu thì đọc được."""
	doc = frappe.get_doc(PE, name)
	doc.check_permission("read")
	from vagabond.lo_chi import _lo_khac

	# v1026: phiếu đang nằm trong lô chi thì tiền đi theo lô, không chuyển lẻ.
	return {"buoc": chuoi_cua(doc), "lo": _lo_khac(doc.name) if cint(doc.docstatus) == 0 else ""}


def chuoi_cua(doc):
	"""Bốn bước của phiếu đã đọc. Nơi gọi đã kiểm quyền xem."""
	from frappe.utils import get_fullname

	vet = frappe.get_all("Comment", filters={"reference_doctype": PE, "reference_name": doc.name,
		"comment_type": "Workflow"}, fields=["content", "owner", "creation"],
		order_by="creation asc", limit_page_length=0)
	ten = {}

	def tn(u):
		if u and u not in ten:
			ten[u] = get_fullname(u) or u
		return ten.get(u, "")

	# Lúc ghi sổ: vết do ghi_so_da_chuyen để lại (người bấm hoặc máy tự ghi); không có thì lấy ngày phiếu.
	chi = frappe.get_all("Comment", filters={"reference_doctype": PE, "reference_name": doc.name,
		"comment_type": "Info"}, or_filters=[["content", "like", VET_XAC_NHAN + "%"], ["content", "like", VET_MAY_GHI + "%"]],
		fields=["creation"], order_by="creation desc", limit_page_length=1)
	ra = dung_chuoi_duyet(vet, doc.get("nguoi_lap_ten") or tn(doc.owner), str(doc.get("creation") or doc.posting_date or "")[:10],
		tn(doc.get("vgb_chi_boi")), chi[0].creation if chi else doc.posting_date, cint(doc.docstatus) == 1)
	for b in ra:
		if b["ma"] in ("fin", "gd") and b["ai"]:
			b["boi"], b["ai"] = b["ai"], tn(b["ai"])
	return ra


VAI_THEM_CHUNG_TU = VAI_FIN | {"AP Officer", "Purchase User", "Purchase Manager"}


def duoc_them_chung_tu(nguoi, chu_phieu, vai, docstatus, payment_type, party_type):
	"""Ai được thêm chứng từ vào phiếu chi nhà cung cấp. THUẦN.

	Thu mua Uyên báo 16/12/2026 (APP-261210-000218): người lập phiếu trả trước
	là người bổ sung chứng từ (hoá đơn, phiếu giao hàng), kế toán duyệt sau;
	màn lại báo "Không có thao tác cho vai trò của bạn". Người lập phiếu, Thu
	mua và kế toán được thêm; phiếu đã huỷ thì không.
	"""
	if payment_type != "Pay" or party_type != "Supplier" or cint(docstatus) == 2:
		return False
	return bool(nguoi and nguoi == chu_phieu) or bool(VAI_THEM_CHUNG_TU & set(vai or ()))


@frappe.whitelist(methods=["POST"])
def them_chung_tu(name, tep=None):
	"""Thêm chứng từ (hoá đơn, phiếu giao hàng...) vào phiếu chi nhà cung cấp.

	Chỉ buộc tệp vào phiếu, không đụng bút toán, không đổi trạng thái duyệt.
	Bấm lại với cùng tệp thì không buộc hai lần (tep_dinh_kem.gan_vao).
	"""
	doc = frappe.get_doc(PE, name)
	doc.check_permission("read")
	if not duoc_them_chung_tu(frappe.session.user, doc.owner, frappe.get_roles(), doc.docstatus,
			doc.payment_type, doc.party_type):
		frappe.throw("Chỉ người lập phiếu, Thu mua hoặc kế toán mới thêm chứng từ vào phiếu chi này.")
	from vagabond import tep_dinh_kem

	them = tep_dinh_kem.gan_vao(PE, doc.name, None, tep)
	if not them:
		frappe.throw("Chưa có tệp nào được thêm. Chọn lại tệp rồi bấm lưu.")
	_ghi_vet(doc.name, "Thêm %d chứng từ vào phiếu" % len(them))
	frappe.db.commit()
	return {"ok": 1, "so_tep": len(them)}


@frappe.whitelist()
def tinh_hinh(name):
	"""Phieu nay dang thieu gi de ghi so. Chi DOC, khong ghi gi."""
	_kiem_quyen_fin()
	doc = frappe.get_doc(PE, name)
	so_unc = _so_unc(doc)
	from vagabond.lo_chi import _lo_khac

	bc = _bang_chung(doc.name)
	da_chi, ma_gd = bc["chi"], bc["ma_gd"]
	kq = soat_ghi_so(
		doc.get("workflow_state"), so_unc, flt(doc.paid_amount), da_chi,
		doc.get("vgb_chi_ly_do_som") or "",
		1 if (VAI_BO_QUA_SEPAY & set(frappe.get_roles())) else 0,
	)
	return {
		"name": doc.name,
		"buoc": doc.get("workflow_state") or "",
		"nhan": nhan_buoc(doc.get("workflow_state")),
		"tong_tien": flt(doc.paid_amount),
		"so_unc": so_unc,
		"da_chi": da_chi,
		"ma_gd": ma_gd,
		# v1026: lô chi đang giữ phiếu, lô có dòng tiền ra gộp, vì sao dòng gộp
		# chưa dùng được.
		"lo": _lo_khac(doc.name),
		"lo_gop": bc["lo"],
		"vi_sao_lo": bc["vi_sao"],
		"du_tien": sepay_du(flt(doc.paid_amount), da_chi),
		"ghi_so_duoc": kq["ok"],
		"thieu": kq["thieu"],
		"vi_sao": kq["vi_sao"],
		"duoc_bo_qua_sepay": 1 if (VAI_BO_QUA_SEPAY & set(frappe.get_roles())) else 0,
		"da_ghi_so": 1 if cint(doc.docstatus) == 1 else 0,
	}


def _kiem_quyen_fin():
	if not (VAI_FIN & set(frappe.get_roles())):
		frappe.throw("Chỉ kế toán mới xác nhận chuyển tiền được.")


@frappe.whitelist()
def xac_nhan_da_chuyen(name, ma_giao_dich=None, ly_do_som=None, unc=None):
	"""Ke toan xac nhan tien da chuyen: soat ba hang rao roi ghi so.

	Day la buoc duy nhat dua phieu chi vao so. Truoc buoc nay phieu chi la
	mot loi hua co chu ky, khong phai mot khoan tien da di.
	"""
	_kiem_quyen_fin()
	# v1026: khoá phiếu TRƯỚC khi đọc. Hai người cùng bấm (ở phiếu và ở lô chi)
	# thì người sau thấy phiếu đã ghi sổ, không ghi lần hai.
	doc = frappe.get_doc(PE, name, for_update=True)
	if cint(doc.docstatus) == 1:
		return {"ok": 1, "da_lam_roi": 1, "buoc": doc.get("workflow_state") or ""}
	if not la_phieu_chi_app(doc):
		frappe.throw("Phiếu này không thuộc đường duyệt phiếu chi, không xác nhận ở đây được.")

	# Uy nhiem chi dinh ngay tai buoc nay, khong bat ai nho quay lai dinh sau.
	if unc:
		from vagabond import tep_dinh_kem

		da = tep_dinh_kem.doc_ds(doc.get("vgb_chi_unc"))
		them = tep_dinh_kem.gan_vao(PE, doc.name, "vgb_chi_unc", unc)
		doc.vgb_chi_unc = tep_dinh_kem.ghi_ds(da + them)
	lo = ghi_so_da_chuyen(doc, ma_giao_dich, ly_do_som)
	frappe.db.commit()
	noi_va_ghi_vet(doc.name)
	frappe.db.commit()
	if lo:
		from vagabond.lo_chi import dong_lo_xong

		dong_lo_xong(lo)
	from vagabond.thu_tra_truoc import tu_gui

	return {"ok": 1, "buoc": doc.get("workflow_state") or "", "ma_gd": doc.vgb_chi_ma_gd, "thu": tu_gui(doc.name)}


def ghi_so_da_chuyen(doc, ma_giao_dich=None, ly_do_som=None):
	"""Soát ba hàng rào rồi ghi sổ phiếu. MỘT thân cho nút Xác nhận đã chuyển tiền
	và nút Ghi nhận các dòng đã khớp của Lô chi. Không commit; nơi gọi đã kiểm vai
	kế toán và khoá phiếu. Trả mã lô khi tiền ra bằng dòng gộp của lô."""
	so_unc = _so_unc(doc)
	bc = _bang_chung(doc.name)
	da_chi = bc["chi"]
	ly_do = (ly_do_som or "").strip()
	duoc_bo_qua = 1 if (VAI_BO_QUA_SEPAY & set(frappe.get_roles())) else 0
	kq = soat_ghi_so(
		doc.get("workflow_state"), so_unc, flt(doc.paid_amount), da_chi,
		ly_do, duoc_bo_qua,
	)
	if not kq["ok"]:
		frappe.throw(kq["vi_sao"], title="Chưa ghi sổ phiếu chi được")

	ly = _ly_do_dong_phieu(doc, bc, da_chi)
	if ly:
		frappe.throw(ly, title="Chưa ghi sổ phiếu chi được")

	# Tiền ra bằng dòng gộp của lô thì mã giao dịch là chính dòng đó, không theo
	# số người bấm gõ (số tham chiếu trên uỷ nhiệm chi là của từng lệnh).
	doc.vgb_chi_ma_gd = bc["ma_gd"] if bc["lo"] else (ma_giao_dich or bc["ma_gd"] or "").strip()
	doc.vgb_chi_boi = frappe.session.user
	if ly_do and not sepay_du(flt(doc.paid_amount), da_chi):
		doc.vgb_chi_ly_do_som = ly_do
	ngay = _ngay_tien_ra(doc, bc, da_chi)
	if ngay:
		doc.posting_date = doc.reference_date = ngay
	doc.workflow_state = TT_DA_GHI_SO
	# Co rieng cho hang rao biet la duong nay DA SOAT roi, khoi soat hai lan.
	doc.flags.vgb_da_soat_duyet_chi = 1
	doc.flags.ignore_permissions = True
	doc.save(ignore_permissions=True)
	doc.submit()
	_ghi_vet(
		doc.name,
		"%s %s%s%s%s"
		% (
			VET_MAY_GHI if _may_ghi(doc) else VET_XAC_NHAN,
			_tien(doc.paid_amount),
			(" - giao dịch " + doc.vgb_chi_ma_gd) if doc.vgb_chi_ma_gd else "",
			(" (dòng gộp cả lô " + bc["lo"] + ")") if bc["lo"] else "",
			(" - ghi sổ sớm: " + ly_do) if (ly_do and not sepay_du(flt(doc.paid_amount), da_chi)) else "",
		),
	)
	return bc["lo"]


def ly_do_bo_dong(tien_phieu, dong):
	"""Các dòng sao kê mang mã phiếu có dùng được để ghi sổ không. THUẦN. "" là được.

	dong: [{"dung_tk": đúng tài khoản chi của phiếu, "tk": tên tài khoản của dòng, "con": phần chưa
	dùng cho chứng từ khác}]."""
	sai = next((d for d in dong if not d["dung_tk"]), None)
	if sai:
		return ("Sao kê cho thấy tiền của phiếu đi từ tài khoản %s, khác tài khoản chi trên phiếu. Bấm "
			"Chọn tài khoản chi, chọn đúng tài khoản đó rồi xác nhận lại." % sai["tk"])
	con = sum(flt(d["con"]) for d in dong)
	if con + LECH_NOI < flt(tien_phieu):
		return ("Dòng sao kê mang mã phiếu đã dùng cho chứng từ khác, chỉ còn %s trên %s. Kế toán mở Sao kê "
			"chưa có chứng từ kiểm lại dòng đó trước khi ghi sổ." % (_tien(con), _tien(tien_phieu)))
	return ""


def _ly_do_dong_phieu(doc, bc, da_chi):
	"""Phiếu TRẢ TRƯỚC: khoá các dòng sao kê mang mã phiếu rồi soát tài khoản và phần tiền còn, TRƯỚC khi
	ghi sổ (v1211, Codex #1225). Trước đó nút kế toán bấm chỉ so tổng tiền: tiền ra từ tài khoản khác thì
	bút toán vẫn ghi Có tài khoản trên phiếu, tới lúc nối sao kê mới báo. Dòng gộp cả lô đã soát ở `tien_ra`."""
	from vagabond.tra_truoc import neo_phieu

	if not bc.get("ds_gd") or not sepay_du(flt(doc.paid_amount), da_chi) or not neo_phieu(doc):
		return ""
	dong = []
	for ten in bc["ds_gd"]:
		g = frappe.get_doc("Bank Transaction", ten, for_update=True)
		dong.append({"dung_tk": frappe.db.get_value("Bank Account", g.bank_account, "account") == doc.paid_from,
			"tk": g.bank_account, "con": min(flt(g.unallocated_amount), _con_cho_phieu(g, True))})
	return ly_do_bo_dong(doc.paid_amount, dong)


def _ngay_tien_ra(doc, bc, da_chi):
	"""Ngày tiền ra theo sao kê cho phiếu TRẢ TRƯỚC, None thì giữ ngày trên phiếu (v1211).

	Phiếu mang ngày LẬP; duyệt và chuyển tiền có khi nhiều ngày sau, nên bút toán vào sổ trước cả ngày
	tiền ra. Cùng luật v858 của hồ sơ thanh toán: ngày chi là ngày trên sao kê, nhiều dòng thì ngày dòng
	cuối. Ghi sổ sớm khi chưa có sao kê thì không có ngày nào để theo."""
	from vagabond.tra_truoc import neo_phieu
	from vagabond.tu_ghi_nhan_app import ngay_chi_that

	if not sepay_du(flt(doc.paid_amount), da_chi) or not neo_phieu(doc):
		return None
	ngay = bc.get("ngay") or (frappe.db.get_value("Bank Transaction", bc["ma_gd"], "date") if bc.get("ma_gd") else None)
	return ngay_chi_that(None, ngay)


def noi_va_ghi_vet(ten):
	"""Nối sao kê ngay sau khi ghi sổ, chưa nối được thì ghi lý do trên phiếu.

	Anh Việt 19/11/2026: phiếu chi xác nhận ở đây chỉ GHI mã dòng sao kê vào
	vgb_chi_ma_gd mà không nối đối chiếu lõi ERPNext, nên dòng sao kê vẫn
	"chưa phân bổ" và mỗi sáng hiện ở tin tiền ra chưa có chứng từ (7 phiếu
	APP tháng 11, 39,7 tr). Nối ngay sau khi ghi sổ; hỏng thì lượt 07:40 nối lại."""
	ly = noi_sao_ke(ten)
	if ly:
		_ghi_vet(ten, "Chưa nối được dòng sao kê vào Đối chiếu ngân hàng: %s" % ly)


# ---------------------------------------------- nối đối chiếu lõi (19/11/2026)

MOC_NOI_SAO_KE = "2026-11-01"
LECH_NOI = 1.0


def ly_do_khong_noi(pe, g, ba_account, da_noi):
	"""Vì sao chưa nối phiếu chi `pe` với dòng sao kê `g`. THUẦN.

	"" là nối được; "da_noi" là đã nối rồi (không làm gì). pe cần docstatus,
	paid_amount, paid_from; g cần docstatus, withdrawal, deposit,
	unallocated_amount; ba_account là tài khoản sổ cái của Bank Account của g."""
	if da_noi:
		return "da_noi"
	if cint(pe.get("docstatus")) != 1:
		return "phiếu chi chưa ghi sổ"
	if not g:
		return "không xác định được một dòng sao kê"
	if cint(g.get("docstatus")) != 1 or flt(g.get("withdrawal")) <= 0 or flt(g.get("deposit")) > 0:
		return "dòng sao kê không phải tiền ra đã xác nhận"
	if not ba_account or ba_account != pe.get("paid_from"):
		return "dòng sao kê thuộc tài khoản khác tài khoản chi của phiếu"
	if flt(g.get("unallocated_amount")) + LECH_NOI < flt(pe.get("paid_amount")):
		return "dòng sao kê không còn đủ tiền chưa đối chiếu"
	return ""


def _bt_cua(ma):
	"""Tên Bank Transaction từ mã đã lưu (tên dòng hoặc số tham chiếu duy nhất)."""
	ma = (ma or "").strip()
	if not ma:
		return None
	if frappe.db.exists("Bank Transaction", ma):
		return ma
	ds = frappe.get_all("Bank Transaction", filters={"reference_number": ma, "docstatus": 1},
		pluck="name", limit_page_length=2)
	return ds[0] if len(ds) == 1 else None


def noi_sao_ke(ten_pe):
	"""Nối phiếu chi đã ghi sổ vào dòng sao kê đã chọn (vgb_chi_ma_gd) trong
	Đối chiếu ngân hàng của ERPNext. Trả "" nếu đã nối (hoặc nối rồi từ trước),
	còn lại là câu lý do. Không đổi bút toán: lõi chỉ thêm dòng đối chiếu và
	ngày thanh toán bù trừ, đúng như kế toán bấm tay ở màn Đối chiếu ngân hàng.

	Lõi ERPNext (đọc ở thu_tien.ghi_so_thu): add_payment_entries thêm dòng
	allocated 0, save() trên giao dịch đã xác nhận chạy allocate_payment_entries
	cấp min(allocable từ GL, phần còn lại). Vì vậy đọc lại và đòi cấp đủ số
	phiếu; thiếu là lùi về điểm lưu, không để nối dở."""
	pe = frappe.db.get_value(PE, ten_pe, ["name", "docstatus", "paid_amount", "paid_from", "vgb_chi_ma_gd"], as_dict=True)
	if not pe:
		return "không thấy phiếu chi"
	bt = _bt_cua(pe.vgb_chi_ma_gd)
	if not bt:
		return ly_do_khong_noi(pe, None, None, False)
	frappe.db.savepoint("vgb_noi_sao_ke")
	try:
		g = frappe.get_doc("Bank Transaction", bt, for_update=True)
		da_noi = _da_noi(g, pe.name)
		ba_account = frappe.db.get_value("Bank Account", g.bank_account, "account")
		if not da_noi and flt(g.unallocated_amount) + LECH_NOI < flt(pe.paid_amount):
			nhieu = _dong_mang_ma(pe.name)
			if len(nhieu) > 1 and bt in nhieu:
				ly = _noi_nhieu_dong(pe, nhieu)
				if ly:
					frappe.db.rollback(save_point="vgb_noi_sao_ke")
				return ly
		ly = ly_do_khong_noi(pe, g.as_dict(), ba_account, da_noi)
		if not ly:
			# Dòng đang nằm trong bộ sao kê của chứng từ khác (hồ sơ APP, phiếu
			# thu...) thì không nối chồng; kế toán xử ở Đối chiếu ngân hàng.
			from vagabond import bo_sao_ke_db as bs
			if bs._cac_bo(g.name, True):
				# v1026: riêng dòng MB trừ gộp cả lô chi thì phiếu lấy đúng phần của
				# nó, phần các hồ sơ khác đang giữ không bị đụng.
				from vagabond.lo_chi import phan_cua_ho_so
				lo = phan_cua_ho_so(pe.name, flt(pe.paid_amount))
				if not lo or lo["bt"] != g.name or _con_cho_phieu(g, True) + LECH_NOI < flt(pe.paid_amount):
					ly = "dòng sao kê đang thuộc bộ sao kê của chứng từ khác"
		if ly == "da_noi":
			return ""
		if ly:
			return ly
		g.flags.ignore_permissions = True
		g.add_payment_entries([{"payment_doctype": PE, "payment_name": pe.name}])
		# Hạn mức lượt này là đúng số phiếu, như bo_sao_ke_db.noi: phần còn lại
		# của dòng gộp là của hồ sơ khác trong lô.
		g.unallocated_amount = min(flt(g.unallocated_amount), flt(pe.paid_amount))
		g.allocate_payment_entries()
		g.save(ignore_permissions=True)
		g.reload()
		dong = [r for r in (g.payment_entries or []) if r.payment_document == PE and r.payment_entry == pe.name]
		if not dong or flt(dong[0].allocated_amount) + LECH_NOI < flt(pe.paid_amount):
			frappe.db.rollback(save_point="vgb_noi_sao_ke")
			return "Đối chiếu ngân hàng chỉ nhận %s đ cho phiếu %s đ" % (
				"{:,.0f}".format(flt(dong[0].allocated_amount) if dong else 0).replace(",", "."),
				"{:,.0f}".format(flt(pe.paid_amount)).replace(",", "."))
		return ""
	except Exception as e:
		frappe.db.rollback(save_point="vgb_noi_sao_ke")
		frappe.clear_messages()
		return "lỗi khi nối: %s" % str(e)[:160]


def _dong_mang_ma(ten_pe):
	"""Mọi dòng sao kê tiền ra mang mã phiếu: một khoản có thể chuyển thành nhiều lần."""
	from vagabond.ho_so_tt import _sepay_theo_ma_app

	o = (_sepay_theo_ma_app([ten_pe]) or {}).get(ten_pe) or {}
	return sorted(x for x in o.get("ds_gd") or [] if x)


def _noi_nhieu_dong(pe, ds):
	"""Nối phiếu vào từng dòng sao kê mang mã của nó tới khi đủ số phiếu (v1211, Codex #1225). Trước đó chỉ
	mở một dòng và đòi dòng đó đủ cả số phiếu, nên khoản chuyển hai lần không nối được dòng nào.
	Trả lý do khi không đủ; nơi gọi lùi về điểm lưu, không để nối dở."""
	can = flt(pe.paid_amount)
	for ten in ds:
		g = frappe.get_doc("Bank Transaction", ten, for_update=True)
		lay = min(flt(g.unallocated_amount), _con_cho_phieu(g, True), can)
		ly = ly_do_khong_noi(dict(pe, paid_amount=lay), g.as_dict(), frappe.db.get_value("Bank Account", g.bank_account, "account"), _da_noi(g, pe.name))
		if ly:
			return "đã nối một phần từ trước, kế toán nối nốt ở Đối chiếu ngân hàng" if ly == "da_noi" else ly
		if lay <= 0:
			continue
		g.flags.ignore_permissions = True
		g.add_payment_entries([{"payment_doctype": PE, "payment_name": pe.name}])
		g.unallocated_amount = lay
		g.allocate_payment_entries()
		g.save(ignore_permissions=True)
		g.reload()
		can -= sum(flt(r.allocated_amount) for r in g.payment_entries or [] if r.payment_document == PE and r.payment_entry == pe.name)
		if can <= LECH_NOI:
			return ""
	return "các dòng sao kê mang mã phiếu không còn đủ tiền chưa đối chiếu"


def noi_sao_ke_con_thieu(chi_phieu=None):
	"""Lịch 07:40 (trước tin 08:00): nối lại các phiếu chi từ MOC_NOI_SAO_KE đã
	có mã dòng sao kê mà chưa nối đối chiếu lõi. Mỗi phiếu một lượt, commit
	riêng; phiếu không nối được ghi lý do vào dòng thời gian của phiếu một lần.

	Không đặt trần số phiếu (Codex #592): phiếu cũ không nối được nằm lại mỗi
	ngày, trần sẽ chặn phiếu mới. Phiếu tính từ mốc nên số lượng nhỏ.
	chi_phieu: chỉ xét đúng các phiếu này (ca kiểm tích hợp, không đụng phiếu thật)."""
	dk, ts = "", [MOC_NOI_SAO_KE]
	if chi_phieu is not None:
		if not chi_phieu:
			return
		dk = " and pe.name in %s"
		ts.append(tuple(chi_phieu))
	rows = frappe.db.sql("""select pe.name from `tabPayment Entry` pe
		where pe.docstatus = 1 and pe.payment_type = 'Pay' and ifnull(pe.vgb_chi_ma_gd, '') != ''
		and pe.posting_date >= %s and not exists (select 1 from `tabBank Transaction Payments` b
			where b.payment_document = 'Payment Entry' and b.payment_entry = pe.name)""" + dk + """
		order by pe.posting_date desc, pe.name""", tuple(ts))
	for (ten,) in rows:
		try:
			ly = noi_sao_ke(ten)
			if ly and not frappe.db.exists("Comment", {"reference_doctype": PE, "reference_name": ten,
					"content": ["like", "Chưa nối được dòng sao kê%"]}):
				_ghi_vet(ten, "Chưa nối được dòng sao kê vào Đối chiếu ngân hàng: %s" % ly)
			frappe.db.commit()
		except Exception:
			frappe.db.rollback()
			frappe.log_error(frappe.get_traceback(), "duyet_chi: noi sao ke %s" % ten)


@frappe.whitelist(methods=["POST"])
def dinh_unc_sau(name, unc=None):
	"""Đính bổ sung uỷ nhiệm chi cho phiếu trả trước ĐÃ ghi sổ (v528).

	Anh Việt 25/09/2026: phiếu trả trước ghi sổ rồi mà chưa có UNC thì không
	còn nút nào để đính. Chỉ buộc tệp vào ô vgb_chi_unc, không đụng bút toán.
	"""
	_kiem_quyen_fin()
	doc = frappe.get_doc(PE, name, for_update=True)
	# Phiếu đã ghi sổ: neo đơn mua đọc cả dòng đã cấn và diễn giải, vì gỡ hoá
	# đơn trên Desk làm mất dòng đơn mua (xem tra_truoc.neo_phieu).
	from vagabond.tra_truoc import neo_phieu

	if not neo_phieu(doc):
		frappe.throw("Phiếu này không phải phiếu trả trước nhà cung cấp.")
	if cint(doc.docstatus) != 1:
		frappe.throw("Phiếu chưa ghi sổ: đính uỷ nhiệm chi ở bước Xác nhận đã chuyển tiền.")
	from vagabond import tep_dinh_kem
	from vagabond.phieu_tra_truoc_app import them_unc

	them, moi = them_unc(doc, unc)
	_ghi_vet(doc.name, "Đính bổ sung %d tờ uỷ nhiệm chi sau khi ghi sổ" % len(them))
	frappe.db.commit()
	return {"ok": 1, "so_unc": len(tep_dinh_kem.doc_ds(moi))}


def _ghi_vet(name, viec):
	try:
		frappe.get_doc({
			"doctype": "Comment", "comment_type": "Info",
			"reference_doctype": PE, "reference_name": name,
			"content": "%s - %s" % (viec, frappe.session.user),
		}).insert(ignore_permissions=True)
	except Exception:
		pass
