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
"""

# Lệch bao nhiêu đồng giữa dòng sao kê và số phải chuyển vẫn coi là đúng.
# Ngân hàng không làm tròn tiền Việt; giữ 1 đồng như khop_sao_ke.DUNG_SAI.
DUNG_SAI = 1.0


def ly_do_chua_tu_ghi(da_duyet, phai_chuyen, tam_ung, co_can_ung, so_unc, co_gd, theo_mau, so_dong, tien_gd):
	"""Vì sao chưa tự ghi nhận được. Chuỗi rỗng là được. THUẦN.

	Mỗi điều kiện trả một câu nói việc kế toán cần làm, theo đúng thứ tự
	người ta sẽ kiểm trên hồ sơ.
	"""
	if not da_duyet:
		return "Hồ sơ chưa ở bước Đã duyệt."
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
	if int(so_dong or 0) != 1:
		return "Khoản chi tách nhiều dòng sao kê. Kế toán kiểm rồi bấm Ghi nhận đã thanh toán."
	try:
		tien = float(tien_gd)
	except (TypeError, ValueError):
		tien = 0.0
	if abs(tien - phai) > DUNG_SAI:
		return "Dòng sao kê %s đ khác số phải chuyển %s đ. Kế toán kiểm lại." % (_tien(tien), _tien(phai))
	return ""


# Cờ theo request, chỉ `thu_sau_duyet` đặt và gỡ. frappe.flags không nhận từ
# tham số HTTP nên người gọi API không tự đặt được.
CO_HO_SO = "vgb_tu_ghi_nhan_ho_so"


def duoc_mien_vai_luu(co_ho_so, ten, trang_thai_moi, co_bo_kiem):
	"""Lần lưu hồ sơ này có được bỏ kiểm vai kế toán ở `kiem_luu` không. THUẦN.

	Codex #665 P1: tài khoản chỉ có vai giám đốc thì `kiem_luu` chặn lần lưu
	gán mã sao kê, cả lượt tự ghi nhận lùi. Chỉ miễn khi đủ ba điều: đang
	trong lượt tự ghi nhận của ĐÚNG hồ sơ này, hồ sơ đang sang Đã thanh toán,
	và thân ghi nhận đã đối chiếu bộ chứng từ trong cùng giao dịch.
	"""
	return bool(co_ho_so) and co_ho_so == ten and trang_thai_moi == "Da thanh toan" and bool(co_bo_kiem)


def _tien(v):
	return "{:,.0f}".format(float(v or 0)).replace(",", ".")


def thu_sau_duyet(name):
	"""Gọi ngay sau khi lượt duyệt giám đốc đã commit. Không bao giờ ném lỗi.

	Trả {"ok": 1, "but_toan": ...} khi đã ghi nhận, hoặc {"ok": 0, "vi_sao": ...}.
	"""
	import frappe

	from vagabond import ho_so_tt as hs

	tin_cu = list(getattr(frappe.local, "message_log", None) or [])
	diem = "vgb_tu_ghi_nhan_app"
	frappe.db.savepoint(diem)
	try:
		vi_sao = _xet(name)
		if vi_sao:
			frappe.db.rollback(save_point=diem)
			frappe.local.message_log = tin_cu
			hs._ghi_vet(name, "Chưa tự ghi nhận đã thanh toán khi duyệt: %s" % vi_sao)
			return {"ok": 0, "vi_sao": vi_sao}
		gd = frappe.flags.get("vgb_tu_ghi_nhan_gd")
		frappe.flags[CO_HO_SO] = name
		kq = hs._ghi_nhan_da_tra(name, ma_giao_dich=gd, gui_thu=1)
		frappe.flags.pop(CO_HO_SO, None)
		hs._ghi_vet(name, "Tự ghi nhận đã thanh toán khi giám đốc duyệt: đã có UNC và dòng sao kê %s đúng số tiền." % gd)
		thu = kq.get("thu") or {}
		if not thu.get("gui"):
			# Thư báo đòi vai lập hoặc kế toán; tài khoản chỉ có vai giám đốc
			# thì thư không đi. Ghi lên hồ sơ để kế toán bấm Gửi thư báo.
			hs._ghi_vet(name, "Thư báo nhà cung cấp chưa gửi: %s" % (thu.get("vi_sao") or "không rõ lý do"))
		return {"ok": 1, "but_toan": kq.get("but_toan") or "", "thu": kq.get("thu") or {}}
	except Exception as loi:
		frappe.db.rollback(save_point=diem)
		frappe.local.message_log = tin_cu
		if not isinstance(loi, frappe.ValidationError):
			frappe.log_error(frappe.get_traceback(), "tu_ghi_nhan_app: %s" % name)
		vi_sao = (str(loi) or "Lỗi không rõ").strip()[:300]
		hs._ghi_vet(name, "Chưa tự ghi nhận đã thanh toán khi duyệt: %s" % vi_sao)
		return {"ok": 0, "vi_sao": vi_sao}
	finally:
		frappe.flags.pop("vgb_tu_ghi_nhan_gd", None)
		frappe.flags.pop(CO_HO_SO, None)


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
	vi_sao = ly_do_chua_tu_ghi(
		da_duyet=doc.trang_thai == hs.TT_DA_DUYET,
		phai_chuyen=so["con"],
		tam_ung=so["tam_ung"],
		co_can_ung=bool(doc.get("vgb_can_ung")),
		so_unc=dem_unc(name),
		co_gd=bool(gd),
		theo_mau=bool(gd and gd.flags.get("theo_mau")),
		so_dong=len(bo),
		tien_gd=flt(gd.withdrawal) if gd else 0,
	)
	if not vi_sao:
		frappe.flags["vgb_tu_ghi_nhan_gd"] = gd.name
	return vi_sao
