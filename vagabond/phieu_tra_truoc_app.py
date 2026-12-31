"""Phiếu trả trước nhà cung cấp trên màn Hồ sơ thanh toán (v1187).

Kế toán báo lần thứ hai 29/12/2026: phiếu trả trước phải đính uỷ nhiệm chi trước
khi giám đốc duyệt, chọn được tài khoản chi, thấy và chọn được tài khoản nhận như
mọi khoản thanh toán khác. v837 chỉ làm giống phần nhìn, hai màn vẫn là hai mã nên
màn hồ sơ thêm việc gì thì phiếu trả trước không có theo.

Nay MỘT màn vẽ cả hai. Tệp này đọc Payment Entry ra đúng dạng `ho_so_tt._doc_chi_tiet`
và giữ thân của các cửa ghi; các cửa cũ của hồ sơ (`ho_so_tt.chon_tk_chi`,
`ho_so_tt.doi_tk_nhan`, `tra_tien_app.dinh_unc`...) gặp mã phiếu trả trước thì chuyển
về đây, nên màn không phải biết hai bộ cửa.

Phiếu chỉ vào sổ ở `duyet_chi.ghi_so_da_chuyen`, sau chữ ký giám đốc và có uỷ nhiệm
chi: kế toán bấm xác nhận, hoặc từ v1198 máy tự ghi (`tu_ghi_nhan_app`, anh Việt chọn
29/12/2026) khi giám đốc duyệt hay kế toán đính uỷ nhiệm chi mà sao kê đã đủ tiền.
"""

import hashlib
import json
import re

PE = "Payment Entry"
NUT_DUYET = ("Gửi kiểm tra", "Xác nhận hợp lệ", "Duyệt chi", "Trả lại")


# ------------------------------------------------------------- phép THUẦN


def dau_duyet(tien, ncc, tk):
	"""Dấu của những thứ người duyệt ký vào: số tiền và nơi nhận tiền. THUẦN.

	Đổi một trong các ô này sau khi người duyệt mở màn thì dấu khác, máy bắt
	mở lại phiếu chứ không ký hộ vào tài khoản họ chưa thấy (Codex #1192)."""
	tk = tk or {}
	goc = [round(float(tien or 0)), ncc or ""] + [str(tk.get(k) or "").strip() for k in ("ma", "ten", "so_tk", "ngan_hang")]
	return hashlib.sha256(json.dumps(goc, ensure_ascii=False).encode("utf-8")).hexdigest()[:20]


def doi_nguon_tien(dien_giai, moi):
	"""Diễn giải của phiếu ghi "Nguồn tiền: X." lúc lập; đổi tài khoản chi thì câu đó
	phải theo, không thì bản in nói một đằng bút toán đi một nẻo. THUẦN."""
	return re.sub(r"(Nguồn tiền: ).*?\.(?=\s*(?:Ghi chú người lập:|$))", lambda m: m.group(1) + moi + ".",
		str(dien_giai or ""), count=1, flags=re.S)


def vi_sao_khong_doi(docstatus, huy, lo="", viec="đổi tài khoản nhận"):
	"""Câu chặn khi phiếu không còn sửa được nơi tiền đi, tiền tới. THUẦN."""
	if int(docstatus or 0) == 1:
		return "Phiếu đã ghi sổ rồi nên không %s được nữa." % viec
	if int(docstatus or 0) == 2 or int(huy or 0):
		return "Phiếu đã huỷ nên không %s được." % viec
	if lo:
		return ("Phiếu đang nằm trong lô %s. Bỏ phiếu khỏi lô trước rồi %s, để giám đốc ký đúng "
			"thông tin mới." % (lo, viec))
	return ""


def dong_to(don, hoa_don, tien):
	"""Các dòng trên Giấy đề nghị thanh toán của phiếu trả trước. THUẦN.

	`don`: [{ma, ngay, mon, so_mon, tong, tien}] đơn mua; `hoa_don`: [{ma, ngay, so_ncc, don, tien}] hoá đơn
	đã cấn vào khoản trả trước. Tổng các dòng luôn bằng số tiền của phiếu: phần chưa gắn vào đơn hay hoá
	đơn nào thì cộng vào đơn duy nhất, nhiều đơn thì đứng một dòng riêng chứ không đoán."""
	so = lambda x: "{:,.0f}".format(float(x or 0)).replace(",", ".")  # noqa: E731
	con = float(tien or 0) - sum(float(x.get("tien") or 0) for x in list(don) + list(hoa_don))
	ra = []
	for x in don:
		t = float(x.get("tien") or 0)
		if len(don) == 1 and con > 0.5:
			t, con = t + con, 0.0
		if t <= 0.5:
			continue
		mon = x.get("mon") or ""
		if mon and int(x.get("so_mon") or 0) > 1:
			mon += " và %d món khác" % (int(x["so_mon"]) - 1)
		ra.append({"so_ct": x["ma"], "ngay_hd": x.get("ngay") or "", "so_hd_ncc": "", "so_tien": t,
			"noi_dung": "Trả trước theo đơn mua hàng" + (": %s" % mon if mon else "")
				+ (". Tổng giá trị đơn: %s đ" % so(x["tong"]) if x.get("tong") else "")
				+ ". Chưa có hoá đơn, sẽ cấn trừ khi hoá đơn về."})
	for x in hoa_don:
		ra.append({"so_ct": x["ma"], "ngay_hd": x.get("ngay") or "", "so_hd_ncc": x.get("so_ncc") or "", "so_tien": float(x.get("tien") or 0),
			"noi_dung": "Hoá đơn đã cấn vào khoản trả trước" + (" theo đơn mua hàng %s" % x["don"] if x.get("don") else "")})
	if con > 0.5:
		ra.append({"so_ct": "", "ngay_hd": "", "so_hd_ncc": "", "so_tien": con, "noi_dung": "Khoản trả trước chưa gắn vào đơn mua hàng nào"})
	return [dict(x, hoa_don="", ben_ban="", ncc_hd="", ghi_chu="") for x in ra]


# ------------------------------------------------------------- chạm hệ

import frappe  # noqa: E402
from frappe.utils import cint, flt  # noqa: E402


def _dc():
	from vagabond import duyet_chi

	return duyet_chi


def _tt():
	from vagabond import lo_chi_tra_truoc

	return lo_chi_tra_truoc


def la_phieu(ten):
	return _tt().la_phieu(ten)


def _vai():
	return set(frappe.get_roles())


def _duoc_lap(pe):
	return _dc().duoc_them_chung_tu(frappe.session.user, pe.owner, _vai(), pe.docstatus, pe.payment_type, pe.party_type)


def _khoa(ten):
	"""Khoá phiếu rồi mới đọc: mọi cửa ghi ở đây so trạng thái trên bản đã khoá."""
	from vagabond.tra_truoc import neo_phieu

	pe = frappe.get_doc(PE, ten, for_update=True)
	if not neo_phieu(pe):
		frappe.throw("Phiếu %s không phải phiếu trả trước nhà cung cấp." % ten)
	return pe


def _tk_nhan(pe):
	"""Tài khoản nhận tiền của phiếu: ô đã chọn, trống thì tài khoản mặc định của
	nhà cung cấp, đúng nguồn tệp lô MB đọc (`lo_chi_tra_truoc.doc`)."""
	from vagabond import ncc as mncc

	ma = pe.get("party_bank_account") or mncc.tk_mac_dinh(pe.party) or ""
	b = _tt()._tk(ma)
	return {"ma": ma, "ten": b.get("account_name") or "", "so_tk": b.get("bank_account_no") or b.get("iban") or "",
		"ngan_hang": b.get("bank") or ""}


def _nguon_chi(pe):
	"""Tài khoản công ty mà phiếu chi ra, để màn bày và cho đổi."""
	dk = {"account": pe.paid_from, "company": pe.company}
	ma = pe.get("bank_account") or ""
	if not ma or frappe.db.get_value("Bank Account", ma, "account") != pe.paid_from:
		# Sổ cái là căn cứ: bút toán ghi Có paid_from, ô Bank Account chỉ để tra.
		ma = frappe.db.get_value("Bank Account", dict(dk, disabled=0), "name") or ""
	b = _tt()._tk(ma)
	return {"ma": ma, "ten": b.get("account_name") or pe.paid_from or "", "ngan_hang": b.get("bank") or "",
		"so_tk": b.get("bank_account_no") or "", "mac_dinh": 0,
		"doi_duoc": 1 if (_dc().VAI_FIN & _vai()) and cint(pe.docstatus) == 0 and not cint(pe.get("vgb_huy")) else 0}


def _dong_cho_man(pe, don):
	"""Đơn mua và hoá đơn của phiếu, đúng dạng dòng của hồ sơ."""
	from vagabond.ho_so_tt import _dinh_kem, _ho_so_chung_tu

	trong = {"po": [], "pnk": [], "scan": [], "hddt": [], "hoa_don": "", "so_hd_ncc": "", "ngay_hd": "", "so_tien": 0.0}
	ra = []
	for t in don:
		o = frappe.db.get_value("Purchase Order", t, ["grand_total", "transaction_date", "supplier_name"], as_dict=True) or {}
		pnk = sorted(set(frappe.get_all("Purchase Receipt Item", filters={"purchase_order": t, "docstatus": 1},
			pluck="parent", limit_page_length=0)))
		ra.append(dict(trong, don_mua=t, noi_dung="Đơn mua %s" % t, tong_don=flt(o.get("grand_total")),
			ngay_don=str(o.get("transaction_date") or ""), ben_ban=o.get("supplier_name") or "",
			so_tien=sum(flt(r.allocated_amount) for r in pe.references
				if r.reference_doctype == "Purchase Order" and r.reference_name == t),
			pnk=pnk, scan=_dinh_kem([("Purchase Order", t)] + [("Purchase Receipt", x) for x in pnk])))
	for r in pe.references:
		if r.reference_doctype != "Purchase Invoice":
			continue
		hd = frappe.db.get_value("Purchase Invoice", r.reference_name,
			["bill_no", "bill_date", "grand_total", "outstanding_amount", "status", "supplier_name"], as_dict=True) or {}
		ct = _ho_so_chung_tu(r.reference_name)
		ra.append(dict(trong, hoa_don=r.reference_name, so_hd_ncc=hd.get("bill_no") or "", ngay_hd=str(hd.get("bill_date") or ""),
			tong_hd=flt(hd.get("grand_total")), con_no_hien_tai=flt(hd.get("outstanding_amount")), trang_thai_hd=hd.get("status") or "",
			ben_ban=hd.get("supplier_name") or "", so_tien=flt(r.allocated_amount), po=ct["po"], pnk=ct["pnk"], scan=ct["scan"]))
	return ra


def doc_chi_tiet(name, cong_ty=None, chi_doc=False):
	"""Phiếu trả trước dưới dạng `ho_so_tt._doc_chi_tiet`. Chỉ ĐỌC.

	`chi_doc`: người chỉ được mở ô Hồ sơ thanh toán để xem. Không trả số tài khoản,
	mã giao dịch hay uỷ nhiệm chi, và chỉ các dòng thuộc công ty họ xem được."""
	from vagabond.ho_so_tt import NHAN, _dinh_kem, _noi_dung_ck, _phieu_tra_truoc_doc
	from vagabond.lo_chi import _lo_khac
	from vagabond.tra_truoc import neo_phieu

	dc, tt = _dc(), _tt()
	if chi_doc:
		pe = _phieu_tra_truoc_doc(name, cong_ty)
	else:
		pe = frappe.get_doc(PE, name)
		pe.check_permission("read")
	neo = neo_phieu(pe)
	if not neo:
		return {"khong_phai": 1, "ma": name}
	kieu, vai = tt.doc(name), _vai()
	buoc = pe.get("workflow_state") or dc.TT_NHAP
	don = sorted(neo["don"])
	da_can = sum(flt(r.allocated_amount) for r in pe.references if r.reference_doctype == "Purchase Invoice")
	tong_don = sum(flt(x) for x in frappe.get_all("Purchase Order", filters={"name": ["in", don]}, pluck="grand_total")) if don else 0
	tk = _tk_nhan(pe)
	unc = [] if chi_doc else [{"file": f.name, "ten": tt.ths.ten_hien(f), "url": f.file_url or "", "co": cint(f.file_size)}
		for f in tt.unc_tho(name)]
	url_unc = {x["url"] for x in unc}
	fin, gd = bool(dc.VAI_FIN & vai), bool(dc.VAI_GD & vai)
	hs = {
		"la_phieu_chi": 1, "ma": pe.name, "loai": kieu.loai, "ngay": str(pe.posting_date or ""),
		"ncc": pe.party, "ten_ncc": pe.party_name or pe.party, "so_ncc": 1,
		"trang_thai": kieu.trang_thai, "nhan": "Đã huỷ" if kieu.trang_thai == "Huy" else dc.nhan_buoc(buoc),
		"buoc": buoc, "da_ghi_so": 1 if cint(pe.docstatus) == 1 else 0,
		"tong_tien": flt(pe.paid_amount), "con_lai": flt(pe.paid_amount), "da_tam_ung": 0,
		"ten_nhan": tk["ten"] or pe.party_name or pe.party, "stk_nhan": tk["so_tk"], "ngan_hang_nhan": tk["ngan_hang"], "tk_nhan": tk["ma"],
		"noi_dung_ck": _noi_dung_ck(kieu), "ma_giao_dich": pe.get("vgb_chi_ma_gd") or "",
		"nguon_chi": None if chi_doc else _nguon_chi(pe), "tep_dinh_kem": [],
		"don_mua": don, "tong_don": tong_don, "da_can": da_can,
		"chuoi": dc.chuoi_cua(pe), "lo": _lo_khac(name) if cint(pe.docstatus) == 0 else "",
		"co_lan_can": 1 if pe.get("vgb_lan_can_coc") else 0,
		"dien_giai": "" if chi_doc else re.sub(r"<[^>]*>", "", str(pe.get("remarks") or "")),
		"dau": dau_duyet(pe.paid_amount, pe.party, tk),
	}
	if not chi_doc:
		from vagabond import thu_ncc, thu_tra_truoc

		gui = thu_tra_truoc.da_gui([name]).get(name) or {}
		hs.update(email_ncc=", ".join(thu_ncc.nguon_email_ncc(pe.party)), thu_bang_chung=thu_ncc.bang_chung(name, PE),
			thu_mo_hang_doi=bool(frappe.has_permission("Email Queue", "read")), email_da_gui=1 if gui else 0,
			email_gui_luc=str(gui.get("luc") or "")[:16], email_gui_toi=gui.get("toi") or "")
	ra = {
		"ho_so": hs, "dong": [], "hd_sau": [], "phu_hd_sau": {"can": 0, "da_noi": 0, "con_thieu": 0, "thua": 0, "du": True},
		"unc": unc, "unc_go_duoc": 1 if cint(pe.docstatus) == 0 and (fin or gd) and not chi_doc else 0,
		"quyen": {"lap": 0 if chi_doc else (1 if _duoc_lap(pe) else 0), "fin": 1 if fin and not chi_doc else 0,
			"gd": 1 if gd and not chi_doc else 0, "ngoai_le_sepay": 0},
		"nhan": NHAN,
	}
	if chi_doc:
		from vagabond.ho_so_tt import tep_phieu_doc

		hop = [r for r in pe.references if frappe.db.get_value(r.reference_doctype, r.reference_name, "company") == cong_ty]
		ra["dong"] = [{"po": [], "pnk": [], "scan": [], "hddt": [], "so_hd_ncc": "", "ngay_hd": "", "ben_ban": "",
			"noi_dung": ("Đơn mua %s" if r.reference_doctype == "Purchase Order" else "Hoá đơn %s") % r.reference_name,
			"don_mua": r.reference_name, "hoa_don": "", "so_tien": flt(r.allocated_amount)} for r in hop]
		ra["ho_so_dinh_kem"] = [{"file": "", "ten": f["file_name"], "url": f["file_url"]} for f in tep_phieu_doc(name)]
		for k in ("stk_nhan", "ten_nhan", "ngan_hang_nhan", "noi_dung_ck", "ma_giao_dich", "tk_nhan", "dau"):
			hs[k] = ""
		hs["chi_doc"] = 1
		return ra
	ra["dong"] = _dong_cho_man(pe, don)
	ra["ho_so_dinh_kem"] = [f for f in _dinh_kem([(PE, name)]) if f["url"] not in url_unc]
	return ra


def to_de_nghi(name, cong_ty=None, chi_doc=False):
	"""Số liệu cho Giấy đề nghị thanh toán của phiếu trả trước, đúng dạng `ho_so_tt._to_app_html` đọc.

	Kế toán xin 31/12/2026: phiếu trả trước in ra cùng mẫu với mọi hồ sơ thanh toán khác. Quyền xem
	và phần che số tài khoản đi theo `doc_chi_tiet`."""
	d = doc_chi_tiet(name, cong_ty=cong_ty, chi_doc=chi_doc)
	if d.get("khong_phai"):
		frappe.throw("Phiếu %s không phải phiếu trả trước nhà cung cấp." % name)
	pe, hs = frappe.get_doc(PE, name), d["ho_so"]
	if not chi_doc and cint(pe.docstatus) != 0 and not pe.get("party_bank_account"):
		# Phiếu đã ghi sổ mà không lưu tài khoản nhận: không điền tài khoản hôm nay của nhà cung cấp
		# vào tờ đã ký (Codex #346).
		hs.update(ten_nhan=hs["ten_ncc"], stk_nhan="", ngan_hang_nhan="")
	ky = {b["ma"]: b["ai"] for b in hs["chuoi"] if b["xong"]}
	hs.update(nguoi_tao_ten=ky.get("lap") or "", fin_ten=ky.get("fin") or "", gd_ten=ky.get("gd") or "")
	# Chữ ký trên giấy lấy theo đúng tài khoản đã bấm và lúc bấm (v1322).
	hs.update(nguoi_tao=pe.owner, tao_luc=str(pe.creation or ""))
	for b in hs["chuoi"]:
		if b["ma"] in ("fin", "gd"):
			hs.update({b["ma"] + "_boi": b.get("boi") or "", b["ma"] + "_luc": b.get("luc_ky") or ""})
	hop = [r for r in pe.references if not chi_doc
		or frappe.db.get_value(r.reference_doctype, r.reference_name, "company") == cong_ty]
	don = []
	for t in [t for t in hs["don_mua"] if not chi_doc or frappe.db.get_value("Purchase Order", t, "company") == cong_ty]:
		o = frappe.db.get_value("Purchase Order", t, ["transaction_date", "grand_total"], as_dict=True) or {}
		mon = frappe.get_all("Purchase Order Item", filters={"parent": t}, pluck="item_name", order_by="idx", limit_page_length=0)
		don.append({"ma": t, "ngay": o.get("transaction_date"), "tong": flt(o.get("grand_total")), "mon": mon[0] if mon else "", "so_mon": len(mon),
			"tien": sum(flt(r.allocated_amount) for r in hop if r.reference_doctype == "Purchase Order" and r.reference_name == t)})
	hoa_don = []
	for r in hop:
		if r.reference_doctype != "Purchase Invoice":
			continue
		hd = frappe.db.get_value("Purchase Invoice", r.reference_name, ["bill_no", "bill_date", "posting_date"], as_dict=True) or {}
		hoa_don.append({"ma": r.reference_name, "ngay": hd.get("bill_date") or hd.get("posting_date"), "so_ncc": hd.get("bill_no") or "",
			"don": r.get("advance_voucher_no") if r.get("advance_voucher_type") == "Purchase Order" else "", "tien": flt(r.allocated_amount)})
	d["dong"] = dong_to(don, hoa_don, flt(pe.paid_amount))
	return d


# ------------------------------------------------------------ uỷ nhiệm chi


def ds_unc(name):
	"""Cùng dạng trả về với `tra_tien_app.ds_unc`."""
	tt = _tt()
	tt.chan_doc_unc(name)
	d = frappe.db.get_value(PE, name, ["docstatus"], as_dict=True) or {}
	return {"tep": [{"file": f.name, "ten": tt.ths.ten_hien(f), "url": f.file_url or "", "co": cint(f.file_size)}
		for f in tt.unc_tho(name)], "go_duoc": 1 if cint(d.get("docstatus")) == 0 else 0, "nguoi": "", "luc": ""}


def _chan_vai_unc(viec):
	dc = _dc()
	if not ((dc.VAI_FIN | dc.VAI_GD) & _vai()):
		frappe.throw("Chỉ kế toán hoặc giám đốc mới %s được." % viec, frappe.PermissionError)


def them_unc(pe, urls):
	"""Buộc tờ uỷ nhiệm chi vào phiếu ĐÃ KHOÁ. Một thân cho đính trước và sau ghi sổ.

	Chỉ thêm chứng cứ: không đổi bước, không ghi sổ. Bước ghi sổ vẫn đòi đủ chữ ký
	giám đốc, uỷ nhiệm chi và sao kê (`duyet_chi.soat_ghi_so`)."""
	from vagabond import tep_dinh_kem

	them = tep_dinh_kem.gan_vao(PE, pe.name, "vgb_chi_unc", urls)
	if not them:
		frappe.throw("Chưa có tệp uỷ nhiệm chi nào được đính. Chọn lại tệp rồi đính lại.")
	moi = tep_dinh_kem.ghi_ds(tep_dinh_kem.doc_ds(pe.get("vgb_chi_unc")) + them)
	# Đổi mốc sửa: màn Desk đang mở phiếu mà lưu đè thì bị bắt tải lại, không mất tờ vừa đính.
	frappe.db.set_value(PE, pe.name, "vgb_chi_unc", moi, update_modified=cint(pe.docstatus) == 0)
	return them, moi


def dinh_unc(name, ma_tep):
	"""Kế toán đính uỷ nhiệm chi ở MỌI bước, kể cả trước khi giám đốc duyệt."""
	_chan_vai_unc("đính uỷ nhiệm chi")
	pe = _khoa(name)
	if cint(pe.docstatus) == 2 or cint(pe.get("vgb_huy")):
		frappe.throw("Phiếu đã huỷ nên không đính uỷ nhiệm chi được.")
	urls = [frappe.db.get_value("File", m, "file_url") for m in ma_tep]
	them, _moi = them_unc(pe, [u for u in urls if u])
	_dc()._ghi_vet(name, "Đính %d tờ uỷ nhiệm chi" % len(them))
	frappe.db.commit()
	from vagabond.tu_ghi_nhan_app import thu_sau_dinh_unc

	tu = thu_sau_dinh_unc(name)
	return dict(ds_unc(name), tu_ghi_nhan=tu) if tu else ds_unc(name)


def go_unc(name, tep):
	"""Gỡ tờ đính nhầm khi phiếu chưa ghi sổ. Tệp không bị xoá khỏi máy chủ."""
	from vagabond import tep_dinh_kem

	_chan_vai_unc("gỡ uỷ nhiệm chi")
	pe = _khoa(name)
	if cint(pe.docstatus) != 0:
		frappe.throw("Phiếu %s đã ghi sổ nên không gỡ uỷ nhiệm chi ra được nữa. Tờ này là chứng từ gốc của một "
			"lần chuyển tiền thật. Đính nhầm thì đính thêm tờ đúng vào." % name)
	url = frappe.db.get_value("File", {"name": str(tep or ""), "attached_to_doctype": PE, "attached_to_name": name}, "file_url")
	cu = tep_dinh_kem.doc_ds(pe.get("vgb_chi_unc"))
	if not url or url not in cu:
		frappe.throw("Tệp này không nằm trong uỷ nhiệm chi của phiếu %s. Tải lại màn rồi bấm lại." % name)
	frappe.db.set_value(PE, name, "vgb_chi_unc", tep_dinh_kem.ghi_ds([u for u in cu if u != url]))
	_tt().ths.bo_ten({"file_url": url, "attached_to_doctype": PE, "attached_to_name": name})
	frappe.db.set_value("File", {"file_url": url, "attached_to_doctype": PE, "attached_to_name": name},
		{"attached_to_doctype": None, "attached_to_name": None, "attached_to_field": None}, update_modified=False)
	_dc()._ghi_vet(name, "Gỡ một tờ uỷ nhiệm chi khỏi phiếu")
	frappe.db.commit()
	return ds_unc(name)


# ------------------------------------------------ tiền đi từ, chuyển tiền tới


def _tk_chi_duoc(pe):
	"""Tài khoản công ty chọn được: đúng công ty, cùng loại tiền, không phải quỹ tạm ứng."""
	from vagabond.ho_so_tt import _tk_cong_ty

	return [t for t in _tk_cong_ty(pe.company) if (frappe.db.get_value("Account", t["tk_so_cai"], "account_currency")
		or "VND") == (pe.get("paid_from_account_currency") or "VND")]


def ds_tk_chi(name):
	return {"tk": _tk_chi_duoc(frappe.get_doc(PE, name))}


def _tk_sao_ke(pe, lo):
	"""Tài khoản mà sao kê cho thấy tiền của phiếu đã đi ra; "" khi chưa thấy tiền."""
	from vagabond.lo_chi import tk_da_ra

	if lo:
		return tk_da_ra(pe.name, flt(pe.paid_amount))
	dc = _dc()
	bc = dc.tien_ra(pe.name)
	bt = dc._bt_cua(bc["ma_gd"]) if bc["so_gd"] else None
	return (frappe.db.get_value("Bank Transaction", bt, "bank_account") or "") if bt else ""


def chon_tk_chi(name, tk_chi):
	"""Kế toán chọn tiền của phiếu đi từ tài khoản nào. Không đổi số tiền, người nhận
	nên không xin ký lại; không ghi sổ, chỉ đổi tài khoản sẽ ghi Có khi phiếu vào sổ."""
	from vagabond.chung_tu_tien import dat_dien_giai
	from vagabond.lo_chi import _lo_khac

	dc = _dc()
	if not (dc.VAI_FIN & _vai()):
		frappe.throw("Chỉ kế toán mới chọn tài khoản chi được.", frappe.PermissionError)
	pe = _khoa(name)
	ly = vi_sao_khong_doi(pe.docstatus, pe.get("vgb_huy"), viec="đổi tài khoản chi")
	if ly:
		frappe.throw(ly)
	tk = next((t for t in _tk_chi_duoc(pe) if t["ma"] == str(tk_chi or "").strip()), None)
	if not tk:
		frappe.throw("Tài khoản này không nằm trong danh sách tài khoản chi của công ty. Tải lại phiếu rồi chọn lại.")
	cu = _nguon_chi(pe)
	if pe.paid_from == tk["tk_so_cai"] and pe.get("bank_account") == tk["ma"]:
		return {"ok": 1, "tk_chi": tk["ma"]}
	# Cùng luật v1180 của hồ sơ: tiền đã ra thì sao kê là căn cứ.
	lo = _lo_khac(name)
	ra = _tk_sao_ke(pe, lo)
	if lo and not ra:
		frappe.throw("Phiếu đang nằm trong lô %s và sao kê chưa cho biết tiền đã đi từ tài khoản nào. "
			"Chờ sao kê về, hoặc bỏ khỏi lô rồi đổi tài khoản chi." % lo)
	if ra and ra != tk["ma"]:
		frappe.throw("Sao kê cho thấy tiền của phiếu này đã đi từ tài khoản %s. Chọn đúng tài khoản đó." % ra)
	# save() chứ không ghi thẳng cột: ERPNext tính lại số tài khoản, ngân hàng, tên chứng từ theo tài khoản mới.
	pe.paid_from, pe.bank_account = tk["tk_so_cai"], tk["ma"]
	dat_dien_giai(pe, doi_nguon_tien(pe.get("remarks"), tk["ma"]))
	pe.flags.ignore_permissions = True
	pe.save(ignore_permissions=True)
	dc._ghi_vet(name, "Chọn tài khoản chi %s (trước đó: %s)" % (tk["ma"], cu["ma"] or cu["ten"]))
	frappe.db.commit()
	return {"ok": 1, "tk_chi": tk["ma"]}


def _tk_nhan_duoc(ncc):
	return [{"ma": b.name, "ten": b.account_name or b.name, "ngan_hang": b.bank or "", "so_tk": b.bank_account_no or b.iban or "",
		"mac_dinh": cint(b.is_default)} for b in frappe.get_all("Bank Account",
			filters={"party_type": "Supplier", "party": ncc, "disabled": 0},
			fields=["name", "account_name", "bank", "bank_account_no", "iban", "is_default"],
			order_by="is_default desc, modified desc", limit_page_length=0) if ncc]


@frappe.whitelist()
def ds_tk_nhan(name):
	"""Tài khoản đang mở của đúng nhà cung cấp trên phiếu."""
	pe = frappe.get_doc(PE, name)
	pe.check_permission("read")
	if not _duoc_lap(pe):
		frappe.throw("Chỉ người lập phiếu, Thu mua hoặc kế toán mới chọn tài khoản nhận.", frappe.PermissionError)
	return {"tk": _tk_nhan_duoc(pe.party)}


def doi_tk_nhan(name, tk_nhan):
	"""Chọn tài khoản nhận tiền của phiếu.

	Giám đốc đã duyệt chi mà đổi nơi nhận thì chữ ký cũ không còn giá trị: phiếu về
	Chờ giám đốc duyệt, chuỗi duyệt bỏ dấu cũ (`duyet_chi.dung_chuoi_duyet`), báo ký
	lại. Phiếu trong lô thì phải bỏ khỏi lô trước, vì giám đốc ký theo bản lô."""
	from vagabond.lo_chi import _lo_khac

	dc = _dc()
	pe = _khoa(name)
	if not _duoc_lap(pe):
		frappe.throw("Chỉ người lập phiếu, Thu mua hoặc kế toán mới chọn tài khoản nhận.", frappe.PermissionError)
	ly = vi_sao_khong_doi(pe.docstatus, pe.get("vgb_huy"), _lo_khac(name))
	if ly:
		frappe.throw(ly)
	ma = str(tk_nhan or "").strip()
	if ma not in [t["ma"] for t in _tk_nhan_duoc(pe.party)]:
		frappe.throw("Tài khoản này không phải tài khoản đang mở của nhà cung cấp trên phiếu. Tải lại phiếu rồi chọn lại.")
	cu = _tk_nhan(pe)
	if pe.get("party_bank_account") == ma:
		return {"ok": 1, "ky_lai": 0}
	pe.party_bank_account = ma
	pe.flags.ignore_permissions = True
	pe.save(ignore_permissions=True)
	dc._ghi_vet(name, "Chọn tài khoản nhận tiền %s (trước đó: %s)" % (ma, cu["ma"] or "chưa có"))
	# Trước đó để trống mà máy vẫn lấy đúng tài khoản này thì nơi nhận không đổi.
	ky_lai = pe.get("workflow_state") == dc.TT_DA_DUYET_CHI and cu["ma"] != ma
	if ky_lai:
		_ve_cho_giam_doc(pe)
	frappe.db.commit()
	return {"ok": 1, "ky_lai": 1 if ky_lai else 0}


def _ve_cho_giam_doc(pe):
	"""Hạ phiếu về Chờ giám đốc duyệt. Đường duyệt không có nút lùi này nên ghi thẳng
	cột, và để lại đúng dấu Workflow mà chuỗi duyệt đọc."""
	dc = _dc()
	pe.db_set("workflow_state", dc.TT_CHO_GD)
	pe.add_comment("Workflow", dc.TT_CHO_GD)
	dc._ghi_vet(pe.name, "Đổi tài khoản nhận sau khi giám đốc đã duyệt chi, phiếu về Chờ giám đốc duyệt để ký lại")
	try:
		dc._bao_app_cho_gd("Phiếu chi %s chờ giám đốc duyệt lại" % pe.name,
			["%s cho %s" % (dc._tien(pe.paid_amount), pe.party_name or pe.party),
				"Tài khoản nhận tiền vừa đổi sau khi đã duyệt chi. Giám đốc mở phiếu kiểm tài khoản mới rồi duyệt lại."],
			link=frappe.utils.get_url("/app/payment-entry/%s" % pe.name),
			khoa="app-ky-lai:%s:%s" % (pe.name, frappe.utils.now()), nguon=pe.name)
	except Exception as e:
		from vagabond.loi_csdl import chet_giao_dich

		if chet_giao_dich(e):
			raise
		frappe.log_error(frappe.get_traceback(), "phieu_tra_truoc_app: bao ky lai")


def noi_dung_chuyen_khoan(name):
	"""Sáu ô chép vào ngân hàng, cùng thân với hồ sơ. Chỉ đọc."""
	from vagabond.ho_so_tt import _ck_cho_man

	pe = frappe.get_doc(PE, name)
	pe.check_permission("read")
	return _ck_cho_man(_tt().doc(name))


# ------------------------------------------------------------------ duyệt


@frappe.whitelist(methods=["POST"])
def duyet(name, nut, dau="", ly_do=""):
	"""Bấm nút của đường duyệt phiếu chi từ màn chung.

	Vẫn là workflow của Frappe (đúng vai, đúng bước). Thêm hai điều: khoá phiếu, và so
	dấu số tiền cùng nơi nhận mà người bấm đang nhìn. Lệch thì bắt mở lại phiếu.
	Xác nhận đã chuyển tiền không đi cửa này (`duyet_chi.xac_nhan_da_chuyen`)."""
	from frappe.model.workflow import apply_workflow

	if nut not in NUT_DUYET:
		frappe.throw("Không có nút này trên phiếu trả trước.")
	pe = _khoa(name)
	pe.check_permission("read")
	if dau != dau_duyet(pe.paid_amount, pe.party, _tk_nhan(pe)):
		frappe.throw("Số tiền hoặc tài khoản nhận của phiếu vừa đổi so với lúc mở màn. Mở lại phiếu, xem lại rồi bấm.")
	ly_do = str(ly_do or "").strip()
	if nut == "Trả lại":
		if not ly_do:
			frappe.throw("Ghi lý do trả lại để người lập biết cần sửa gì.")
		pe.add_comment("Comment", "Trả lại: " + frappe.utils.escape_html(ly_do))
	apply_workflow(pe.as_json(), nut)
	tu = None
	if nut == "Duyệt chi":
		# Chữ ký giám đốc lưu TRƯỚC: máy ghi sổ không được thì chữ ký vẫn còn, kế toán bấm như cũ.
		frappe.db.commit()
		from vagabond.tu_ghi_nhan_app import thu_sau_duyet

		tu = thu_sau_duyet(name)
	return {"ok": 1, "buoc": frappe.db.get_value(PE, name, "workflow_state") or "", "tu_ghi_nhan": tu}
