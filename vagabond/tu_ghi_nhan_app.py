# -*- coding: utf-8 -*-
"""Tự ghi nhận Đã thanh toán ngay khi giám đốc duyệt hồ sơ APP (v727).

VÌ SAO CÓ TỆP NÀY, ngày 07/12/2026
--------------------------------------------------------------------
Kế toán thường chuyển tiền cho nhà cung cấp TRƯỚC, đính uỷ nhiệm chi lên hồ
sơ, rồi giám đốc mới vào duyệt. Duyệt xong hồ sơ sang "Đã duyệt, chờ chuyển
tiền" và nằm đó cho tới khi kế toán mở lại bấm "Ghi nhận đã thanh toán", dù
tiền đã đi từ lâu. Màn Việc cần làm của giám đốc đầy thẻ "trễ hẹn" vì vậy.

Anh Việt chọn ngày 07/12/2026 (thẻ quyết định trong project): khi giám đốc
bấm Duyệt mà hồ sơ đã có uỷ nhiệm chi VÀ sao kê SePay khớp mã hồ sơ, đúng số
tiền, đúng tài khoản nguồn, thì máy ghi nhận Đã thanh toán luôn. Thiếu gì thì
hồ sơ giữ "Đã duyệt" như cũ để kế toán xử.

CHÍNH SÁCH TỰ GHI SỔ (cổng kế toán H10.5)
--------------------------------------------------------------------
Thao tác duyệt: chính cú bấm Duyệt của giám đốc, sau khi kế toán đã duyệt cấp
một. Bút toán đi CÙNG thân `ho_so_tt._ghi_nhan_da_tra` mà nút của kế toán
dùng, nên mọi hàng rào cũ (khoá hồ sơ, UNC, sao kê, tạm ứng, đối chiếu bộ
chứng từ) vẫn chạy. Ở đây chỉ CHẶT hơn nút tay:

  - không có đường "ghi sổ sớm khi sao kê chưa về";
  - sao kê phải tìm thấy theo MÃ hồ sơ, không theo mẫu nhà cung cấp (tiền
    điện, nước trả qua app ngân hàng không mang mã: kế toán vẫn bấm tay);
  - đúng MỘT dòng sao kê và số tiền dòng đó bằng số phải chuyển (lệch tối
    đa 1 đồng); khoản tách nhiều lần chuyển thì kế toán bấm tay;
  - hồ sơ có trừ tạm ứng thì không tự ghi.

Hỏng ở đâu thì lùi về điểm lưu, hồ sơ nguyên "Đã duyệt", lý do ghi vào dòng
thời gian của hồ sơ và trả về cho màn hình. Lượt duyệt KHÔNG hỏng theo.

THỬ LẠI KHI ĐÍNH UỶ NHIỆM CHI (anh Việt chọn 24/12/2026, "Ba việc, anh vẫn
bấm duyệt"): 33 trong 62 hồ sơ không tự ghi nhận được là vì lúc giám đốc duyệt
chưa có uỷ nhiệm chi. Đính xong thì máy thử lại đúng các điều kiện trên, chỉ
với hồ sơ giám đốc ĐÃ duyệt. Thao tác của người vẫn là hai cú: giám đốc duyệt
và kế toán đính uỷ nhiệm chi. Không nới điều kiện nào.

PHIẾU TRẢ TRƯỚC NHÀ CUNG CẤP (v1198, anh Việt chọn 29/12/2026, "Lên tối nay, làm
tiếp phần tự động"): cùng hai lúc thử, cùng hàm điều kiện, ghi sổ qua đúng thân
`duyet_chi.ghi_so_da_chuyen` của nút Xác nhận đã chuyển tiền. Thêm một điều: ghi
sổ xong mà không nối được dòng sao kê thì lùi cả bút toán.

LƯỢT THỬ LẠI MỖI SÁNG (v1397, anh Việt chọn 02/01/2027, "Chỉ khoản anh đã duyệt chi"):
sao kê về sau cả hai lúc trên thì lượt 07:50 thử lại, xem `may_ghi_khoan_duyet`.
"""

import html
import re

# Lệch bao nhiêu đồng giữa dòng sao kê và số phải chuyển vẫn coi là đúng.
# Ngân hàng không làm tròn tiền Việt; giữ 1 đồng như khop_sao_ke.DUNG_SAI.
DUNG_SAI = 1.0


def ly_do_chua_tu_ghi(da_duyet, phai_chuyen, tam_ung, co_can_ung, so_unc, co_gd, theo_mau, so_dong, tien_gd, co_vai_ke_toan=True, tien_con_lai=None, theo_lo=""):
	"""Vì sao chưa tự ghi nhận được. Chuỗi rỗng là được. THUẦN.

	Mỗi điều kiện trả một câu nói việc kế toán cần làm, theo đúng thứ tự
	người ta sẽ kiểm trên hồ sơ.

	`co_vai_ke_toan` (Codex #665, bench 23a2601): bút toán chạy dưới tài
	khoản người duyệt. Tài khoản chỉ có vai giám đốc thì chính ERPNext từ
	chối đọc tài khoản kế toán lúc lập phiếu chi ("User don't have
	permissions to select/read this account"). Máy không nâng quyền thay
	người duyệt; trả việc về kế toán.

	`tien_gd` là số tiền GỐC của dòng sao kê, không phải tổng phần phân bổ
	mà `bo_sao_ke_db.chon` trả (Codex #665 vòng 2: dòng 10 triệu còn 5 triệu
	khả dụng từng lọt qua phép so). `tien_con_lai` là phần dòng đó chưa ai
	dùng; phải còn nguyên cả dòng.
	"""
	if not da_duyet:
		return "Hồ sơ chưa ở bước Đã duyệt."
	if not co_vai_ke_toan:
		return ("Tài khoản duyệt không có quyền kế toán nên máy không tự ghi sổ. "
			"Kế toán bấm Ghi nhận đã thanh toán.")
	try:
		phai = float(phai_chuyen)
	except (TypeError, ValueError):
		return "Chưa tính được số phải chuyển của hồ sơ."
	if phai <= 0:
		return "Hồ sơ không còn số phải chuyển, kế toán ghi nhận tay."
	if float(tam_ung or 0) > 0 or co_can_ung:
		return "Hồ sơ có trừ tạm ứng, kế toán ghi nhận tay."
	if int(so_unc or 0) < 1:
		return "Chưa đính uỷ nhiệm chi. Kế toán đính UNC rồi bấm Ghi nhận đã thanh toán."
	if not co_gd:
		return "Chưa thấy dòng sao kê mang mã hồ sơ. Tiền về sao kê thì kế toán bấm Ghi nhận đã thanh toán."
	if theo_mau:
		return "Dòng sao kê khớp theo mẫu nhà cung cấp, không mang mã hồ sơ. Kế toán kiểm rồi bấm Ghi nhận đã thanh toán."
	if theo_lo:
		# Dòng gộp cả lô: máy KHÔNG tự ghi sổ lúc giám đốc duyệt (anh Việt chốt 10/12/2026). Từ v1397
		# lượt 07:50 ghi phần này ở màn lô (anh chọn 02/01/2027), xem may_ghi_khoan_duyet.
		return ("Tiền đã ra trong dòng gộp của lô %s. Kế toán bấm Ghi nhận đã thanh toán ở hồ sơ, "
			"hoặc Ghi nhận các dòng đã khớp ở lô." % theo_lo)
	if int(so_dong or 0) != 1:
		return "Khoản chi tách nhiều dòng sao kê. Kế toán kiểm rồi bấm Ghi nhận đã thanh toán."
	try:
		tien = float(tien_gd)
	except (TypeError, ValueError):
		tien = 0.0
	if abs(tien - phai) > DUNG_SAI:
		return "Dòng sao kê %s đ khác số phải chuyển %s đ. Kế toán kiểm lại." % (_tien(tien), _tien(phai))
	if tien_con_lai is not None:
		try:
			con = float(tien_con_lai)
		except (TypeError, ValueError):
			con = 0.0
		if abs(con - tien) > DUNG_SAI:
			return "Dòng sao kê đã có phần dùng cho chứng từ khác. Kế toán kiểm rồi bấm Ghi nhận đã thanh toán."
	return ""


def ngay_chi_that(ngay_nhap=None, ngay_sao_ke=None):
	"""Ngày ghi nhận tiền đã chi của hồ sơ APP. THUẦN.

	v858 (chị Dung 16/12/2026, APP-261214-000316): tiền ra ngày 14/12 nhưng
	giám đốc duyệt 16/12, máy ghi nhận lúc duyệt nên phiếu chi và chip "trả"
	mang ngày 16/12. Ngày chi là ngày tiền ra trên dòng sao kê đã đối chiếu
	(bộ nhiều dòng thì ngày dòng cuối). Người bấm có nhập ngày thì giữ ngày đó.
	Không có sao kê (đường ghi nhận sớm có lý do) thì trả None: nơi gọi dùng
	ngày hôm nay như trước."""
	for v in (ngay_nhap, ngay_sao_ke):
		v = str(v or "").strip()[:10]
		if v:
			return v
	return None


def ngay_sua_lai(ngay_ghi, ngay_cac_dong):
	"""Ngày thanh toán đúng cho hồ sơ cũ đã ghi nhận. THUẦN.

	v858 (anh Việt chọn 16/12/2026): hồ sơ đã thanh toán trước v858 mang ngày
	bấm ghi nhận. Ngày đúng là ngày dòng sao kê cuối của bộ đã nối (cùng cách
	`doi_chieu_app.chon` trả ngày). Trả ngày mới khi khác ngày đang ghi, None
	khi đã đúng hoặc không có dòng sao kê nào để dựa."""
	ds = sorted(str(d)[:10] for d in (ngay_cac_dong or []) if str(d or "").strip())
	if not ds:
		return None
	moi = ds[-1]
	return None if moi == str(ngay_ghi or "")[:10] else moi


def sua_ngay_thanh_toan_cu(ds_ho_so=None):
	"""Đưa ô Ngày thanh toán của hồ sơ APP Đã thanh toán về ngày sao kê.

	CHỈ sửa ô ngày trên hồ sơ (chứng từ đề nghị), KHÔNG đụng phiếu chi, bút
	toán hay sổ cái: anh Việt chọn 16/12/2026 giữ ngày phiếu chi cũ, riêng
	3 hồ sơ lệch sang tháng khác thì kế toán huỷ lập lại phiếu sau khi anh
	duyệt từng hồ sơ. Ghi vết trên dòng thời gian của hồ sơ. Chạy lại không
	đổi gì. `ds_ho_so` giới hạn phạm vi (ca bench truyền hồ sơ của ca).
	Không commit (chạy trong lượt cập nhật site)."""
	import frappe
	from vagabond.bo_sao_ke import doc_bo

	loc = {"trang_thai": "Da thanh toan"}
	if ds_ho_so is not None:
		if not ds_ho_so:
			return []
		loc["name"] = ["in", list(ds_ho_so)]
	co_bo = frappe.db.has_column("Vagabond Ho So TT", "vgb_bo_sao_ke")
	truong = ["name", "ngay_thanh_toan", "ma_giao_dich"] + (["vgb_bo_sao_ke"] if co_bo else [])
	da_sua = []
	for h in frappe.get_all("Vagabond Ho So TT", filters=loc, fields=truong, order_by="name asc", limit_page_length=0):
		try:
			ten = [d["name"] for d in doc_bo(h.get("vgb_bo_sao_ke"))["dong"]]
		except Exception:
			continue
		if not ten and (h.ma_giao_dich or "").strip():
			# Cùng cách `doi_chieu_app.chon` phân giải mã cũ: tên Bank Transaction,
			# không có thì số tham chiếu khớp ĐÚNG một dòng đã ghi (Codex #818).
			ma = h.ma_giao_dich.strip()
			if not frappe.db.exists("Bank Transaction", ma):
				ds = frappe.get_all("Bank Transaction", filters={"reference_number": ma, "docstatus": 1},
					pluck="name", limit_page_length=2)
				ma = ds[0] if len(ds) == 1 else None
			ten = [ma] if ma else []
		if not ten:
			continue
		ngay = [r.date for r in frappe.get_all("Bank Transaction", filters={"name": ["in", ten]}, fields=["date"])]
		if len(ngay) != len(set(ten)):
			continue
		moi = ngay_sua_lai(h.ngay_thanh_toan, ngay)
		if not moi:
			continue
		frappe.db.set_value("Vagabond Ho So TT", h.name, "ngay_thanh_toan", moi, update_modified=False)
		try:
			frappe.get_doc({
				"doctype": "Comment", "comment_type": "Info",
				"reference_doctype": "Vagabond Ho So TT", "reference_name": h.name,
				"content": "Sửa ngày thanh toán %s thành %s theo ngày tiền ra trên sao kê (v858). Phiếu chi giữ nguyên." % (
					str(h.ngay_thanh_toan or "")[:10], moi),
			}).insert(ignore_permissions=True)
		except Exception:
			pass
		da_sua.append((h.name, str(h.ngay_thanh_toan or "")[:10], moi))
	return da_sua


def _tien(v):
	return "{:,.0f}".format(float(v or 0)).replace(",", ".")


def thu_sau_duyet(name):
	"""Gọi ngay sau khi lượt duyệt giám đốc đã commit. Không bao giờ ném lỗi."""
	return _thu(name, "khi duyệt", "khi giám đốc duyệt")


def thu_sau_dinh_unc(name):
	"""Gọi sau khi uỷ nhiệm chi đã đính và commit. Không bao giờ ném lỗi.

	Hồ sơ chưa ở Đã duyệt (giám đốc chưa bấm, hay đã xong) thì trả None: lúc
	giám đốc bấm duyệt `thu_sau_duyet` sẽ thử, ở đây không ghi vết cho rối."""
	import frappe

	from vagabond import ho_so_tt as hs

	if _la_phieu(name):
		from vagabond import duyet_chi as dc

		if frappe.db.get_value("Payment Entry", name, ["workflow_state", "docstatus"]) != (dc.TT_DA_DUYET_CHI, 0):
			return None
	elif frappe.db.get_value("Vagabond Ho So TT", name, "trang_thai") != hs.TT_DA_DUYET:
		return None
	return _thu(name, "khi đính uỷ nhiệm chi", "khi đính uỷ nhiệm chi, giám đốc đã duyệt trước")


def _la_phieu(name):
	"""Phiếu trả trước (Payment Entry) hay hồ sơ thanh toán."""
	from vagabond.lo_chi_tra_truoc import la_phieu

	return bool(la_phieu(name))


def cau_cho_phieu(cau):
	"""Câu lý do viết cho hồ sơ, đổi sang đúng tên nút và chứng từ của phiếu trả trước. THUẦN."""
	for a, b in (("Ghi nhận đã thanh toán", "Xác nhận đã chuyển tiền"), ("Hồ sơ", "Phiếu"), ("hồ sơ", "phiếu")):
		cau = str(cau or "").replace(a, b)
	return cau


def _lam_phieu(name):
	"""(lý do chưa ghi được, kết quả). Ghi sổ xong thì lưu, rồi mới báo nhà cung cấp."""
	import frappe

	from vagabond import lo_chi_tra_truoc as tt
	from vagabond import thu_tra_truoc
	from vagabond.lo_chi import _lo_khac, dong_lo_xong

	if frappe.db.get_value("Payment Entry", name, "docstatus", for_update=True) == 1:
		return "", {"da_lam_roi": 1}
	vi_sao = tt.ghi_nhan(name, tu_dong=True)
	if vi_sao:
		return cau_cho_phieu(vi_sao), None
	frappe.flags["vgb_tu_ghi_nhan_gd"] = frappe.db.get_value("Payment Entry", name, "vgb_chi_ma_gd")
	lo = _lo_khac(name)
	frappe.db.commit()
	# Đã vào sổ và lưu: từ đây không bước nào được ném lỗi, hỏng thì chỉ thiếu thư.
	if lo:
		dong_lo_xong(lo)
	return "", {"but_toan": name, "thu": thu_tra_truoc.tu_gui(name)}


def vet_con_moi(cau, da_co):
	"""THUẦN (v1397). Câu này đã nằm trên dòng thời gian chưa; lượt chạy mỗi sáng không ghi lặp cùng một lý do."""
	gon = lambda x: re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]*>", " ", str(x or "")))).strip()
	return gon(cau) not in {gon(x) for x in da_co or []}


def _vet_loi(ghi_vet, name, cau, mot_lan, phieu):
	"""Ghi lý do chưa tự ghi được. mot_lan: cùng một lý do chỉ ghi một lần."""
	import frappe

	if mot_lan and not vet_con_moi(cau, frappe.get_all("Comment", filters={"reference_doctype": "Payment Entry" if phieu else "Vagabond Ho So TT",
			"reference_name": name, "comment_type": "Info", "content": ["like", "%Chưa tự ghi nhận%"]}, pluck="content", limit_page_length=0)):
		return
	ghi_vet(name, cau)


def _thu(name, luc_chua, luc_xong, mot_lan=False):
	"""Thân chung của các lần thử. Hai chữ `luc_*` chỉ để ghi lên dòng thời gian.
	mot_lan: lượt chạy mỗi sáng (may_ghi_khoan_duyet), cùng một lý do chỉ ghi vết một lần.

	Trả {"ok": 1, "but_toan": ...} khi đã ghi nhận, hoặc {"ok": 0, "vi_sao": ...}.
	"""
	import frappe

	from vagabond import ho_so_tt as hs

	tin_cu = list(getattr(frappe.local, "message_log", None) or [])
	diem = "vgb_tu_ghi_nhan_app"
	phieu = _la_phieu(name)
	if phieu:
		from vagabond.duyet_chi import _ghi_vet as ghi_vet
	else:
		ghi_vet = hs._ghi_vet
	frappe.db.savepoint(diem)
	try:
		vi_sao, kq = _lam_phieu(name) if phieu else (_xet(name), None)
		if vi_sao:
			frappe.db.rollback(save_point=diem)
			frappe.local.message_log = tin_cu
			_vet_loi(ghi_vet, name, "Chưa tự ghi nhận đã thanh toán %s: %s" % (luc_chua, vi_sao), mot_lan, phieu)
			return {"ok": 0, "vi_sao": vi_sao}
		gd = frappe.flags.get("vgb_tu_ghi_nhan_gd")
		if not phieu:
			kq = hs._ghi_nhan_da_tra(name, ma_giao_dich=gd, gui_thu=1)
		if kq.get("da_lam_roi"):
			# Người khác vừa ghi nhận xong trong lúc máy chờ khoá: không ghi vết lần hai.
			return {"ok": 1, "da_lam_roi": 1, "but_toan": kq.get("but_toan") or ""}
		ghi_vet(name, "Tự ghi nhận đã thanh toán %s: đã có UNC và dòng sao kê %s đúng số tiền." % (luc_xong, gd))
		thu = kq.get("thu") or {}
		if not thu.get("gui"):
			# Thư báo đòi vai lập hoặc kế toán; tài khoản chỉ có vai giám đốc
			# thì thư không đi. Ghi lên hồ sơ để kế toán bấm Gửi thư báo.
			ghi_vet(name, "Thư báo nhà cung cấp chưa gửi: %s" % (thu.get("vi_sao") or "không rõ lý do"))
		return {"ok": 1, "but_toan": kq.get("but_toan") or "", "thu": kq.get("thu") or {}}
	except Exception as loi:
		frappe.db.rollback(save_point=diem)
		frappe.local.message_log = tin_cu
		if not isinstance(loi, frappe.ValidationError):
			frappe.log_error(frappe.get_traceback(), "tu_ghi_nhan_app: %s" % name)
		vi_sao = (str(loi) or "Lỗi không rõ").strip()[:300]
		_vet_loi(ghi_vet, name, "Chưa tự ghi nhận đã thanh toán %s: %s" % (luc_chua, vi_sao), mot_lan, phieu)
		return {"ok": 0, "vi_sao": vi_sao}
	finally:
		frappe.flags.pop("vgb_tu_ghi_nhan_gd", None)


def _xet(name):
	"""Đọc hồ sơ, UNC, sao kê; trả lý do chưa tự ghi hoặc chuỗi rỗng."""
	import frappe
	from frappe.utils import flt

	from vagabond import doi_chieu_app
	from vagabond import ho_so_tt as hs
	from vagabond.tra_tien_app import dem_unc

	doc = frappe.get_doc("Vagabond Ho So TT", name)
	so = hs._so_phai_chuyen(doc, hs._do_chinh_xac())
	gd = doi_chieu_app.chon(doc)
	bo = (gd.flags.get("bo_sao_ke") or [gd]) if gd else []
	# Dòng GỐC, không phải bản tổng hợp của bo_sao_ke_db.chon (Codex #665 vòng 2).
	goc = bo[0] if len(bo) == 1 else None
	con_lai = None
	if goc is not None:
		from vagabond import bo_sao_ke_db as bs
		con_lai = bs.con_lai(goc, doc)
	vi_sao = ly_do_chua_tu_ghi(
		da_duyet=doc.trang_thai == hs.TT_DA_DUYET,
		phai_chuyen=so["con"],
		tam_ung=so["tam_ung"],
		co_can_ung=bool(doc.get("vgb_can_ung")),
		so_unc=dem_unc(name),
		co_gd=bool(gd),
		theo_mau=bool(gd and gd.flags.get("theo_mau")),
		theo_lo=(gd.flags.get("theo_lo") or "") if gd else "",
		so_dong=len(bo),
		tien_gd=flt(goc.withdrawal) if goc is not None else 0,
		tien_con_lai=con_lai,
		co_vai_ke_toan=bool(hs.VAI_FIN & set(frappe.get_roles())),
	)
	if not vi_sao:
		frappe.flags["vgb_tu_ghi_nhan_gd"] = gd.name
	return vi_sao
