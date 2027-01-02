# -*- coding: utf-8 -*-
"""v822 Chi phí AI theo từng việc và trần chi mỗi ngày: phần chạm Frappe.

Mọi lần gọi AI của app đi qua mo_hinh_ai.goi(); hàm đó hỏi kiem_tran() trước khi gọi và gọi
ghi() sau khi có câu trả lời. Phép tính nằm ở chi_phi_ai_thuan.py.

Trần là trần MỀM: hai lần gọi cùng lúc đều đọc tổng cũ rồi cùng được gọi, nên tổng ngày có thể
vượt trần một ít (tối đa bằng số lần gọi đang chạy dở). Không khoá ở đây vì khoá sẽ bắt mọi câu
trả lời khách xếp hàng; vượt một ít đã nói rõ trên màn.

Dòng chi phí ghi qua hàng đợi nền nên có độ trễ (Codex #789: cả lô việc AI xếp trước việc ghi).
Vì vậy ghi() cộng NGAY số USD vào bộ đếm Redis của ngày, và kiem_tran() đọc số lớn hơn giữa bộ
đếm đó và tổng đã ghi xuống bảng. Redis mất khoá (khởi động lại) thì vẫn còn tổng trong bảng.
"""

import frappe

from vagabond import chi_phi_ai_thuan as T

DT = "Vagabond Chi Phi AI"
SETTINGS = "Vagabond Settings"
VAI_DAT_TRAN = frozenset(["Giám đốc", "AP Giám đốc"])
VAI_XEM = VAI_DAT_TRAN | {"System Manager"}
TRAN_USD_TOI_DA = 10000.0
GIAY_GIU_DEM = 2 * 86400


def _hom_nay():
	return frappe.utils.today()


def _o(ten):
	"""Đọc một ô Cài đặt, giữ nguyên 0 (không dùng cfg_o vì cfg_o đổi 0 thành chuỗi rỗng)."""
	try:
		return frappe.db.get_single_value(SETTINGS, ten)
	except Exception:
		return None


def tran_dang_ap():
	return T.tran_hieu_luc(_o("ai_tran_bat"), _o("ai_tran_usd_ngay"))


def dong_ngay(ngay=None):
	"""Các lần gọi trong ngày [{viec, usd}]. Bảng chưa có (chưa migrate) thì rỗng."""
	try:
		dong = frappe.get_all(DT, filters={"ngay": ngay or _hom_nay()}, fields=["viec", "usd", "co_gia"],
			limit_page_length=0)
	except Exception:
		return []
	# Frappe lưu ô Float trống thành 0: lượt chưa có giá nhận biết bằng co_gia, không bằng usd None.
	return [{"viec": r.get("viec"), "usd": r.get("usd") if r.get("co_gia") else None} for r in dong]


def da_chi(ngay=None):
	"""Tổng USD trong ngày, cộng bằng SQL để không giới hạn số dòng."""
	try:
		r = frappe.db.sql("select coalesce(sum(usd), 0) from `tabVagabond Chi Phi AI` where ngay=%s",
			(ngay or _hom_nay(),))
		return float(r[0][0] or 0) if r else 0.0
	except Exception:
		return 0.0


def _khoa_dem(ngay=None):
	return "vgb_chi_phi_ai_dem:" + str(ngay or _hom_nay())


def cong_nhanh(usd, ngay=None):
	"""Cộng ngay số USD của một lần gọi vào bộ đếm của ngày (không chờ việc nền ghi bảng)."""
	if not usd:
		return
	try:
		c = frappe.cache()
		k = c.make_key(_khoa_dem(ngay))
		if not c.exists(k):
			# Khoá mất giữa ngày (Redis khởi động lại): dựng lại từ tổng đã ghi bảng trước khi cộng,
			# để max() không quên tiền đã chi (Codex #789 vòng 2). nx: nhiều lượt cùng dựng thì chỉ một lượt đặt.
			c.set(k, repr(float(da_chi(ngay))), nx=True, ex=GIAY_GIU_DEM)
		c.incrbyfloat(k, float(usd))
		c.expire(k, GIAY_GIU_DEM)
	except Exception:
		pass


def dem_nhanh(ngay=None):
	try:
		c = frappe.cache()
		return float(c.get(c.make_key(_khoa_dem(ngay))) or 0)
	except Exception:
		return 0.0


def da_chi_tam(ngay=None):
	"""Số dùng để chặn: lớn hơn giữa bộ đếm tức thời và tổng đã ghi bảng."""
	return max(da_chi(ngay), dem_nhanh(ngay))


def kiem_tran(viec):
	"""Câu báo nếu lần gọi này bị chặn vì trần, chuỗi rỗng nếu được gọi. Hỏng gì cũng cho gọi."""
	try:
		tran = tran_dang_ap()
		if tran is None or T.ma_viec(viec) in T.UU_TIEN:
			return ""
		return T.bi_chan(viec, da_chi_tam(), tran)
	except Exception:
		return ""


def ghi(viec, mo_hinh, usage):
	"""Xếp việc ghi một dòng chi phí. Xếp hàng đợi để lần gọi đã trả tiền vẫn được ghi kể cả khi
	người gọi lùi giao dịch sau đó. Hỏng thì bỏ qua, không làm hỏng câu trả lời."""
	try:
		t = T.doc_usage(usage)
		cong_nhanh(T.tinh_usd(mo_hinh, usage))
		frappe.enqueue("vagabond.chi_phi_ai.ghi_dong", queue="short", enqueue_after_commit=False,
			viec=T.ma_viec(viec), mo_hinh=str(mo_hinh or "")[:140], usage=dict(
				input_tokens=t["vao"], output_tokens=t["ra"], cache_read_input_tokens=t["doc_cache"],
				cache_creation_input_tokens=t["ghi_cache"],
				cache_creation={"ephemeral_1h_input_tokens": t["ghi_cache_1h"]}),
			luc=str(frappe.utils.now_datetime()), nguoi=frappe.session.user if frappe.session else None)
	except Exception:
		# v1131 (anh Việt 28/12/2026, lượt Haiku 4.5 lạ ngày 23/12): lần gọi đã trả tiền mà không vào sổ thì
		# phải để lại dấu, không im lặng. Giãn một dòng mỗi 6 giờ để không đầy Error Log.
		if frappe.flags.get("vagabond_kiem_that"):
			return  # ca bench không được để lại Error Log ngoài điểm lưu
		from vagabond import loi_gian

		loi_gian.ghi(TIEU_DE_SOT, "Một lượt gọi AI chưa ghi được vào sổ Chi phí AI: việc %s, mô hình %s.\n%s" % (
			viec, mo_hinh, frappe.get_traceback()), gio=6, fr=frappe)


# Đầu tiêu đề là tên mô-đun để màn Hôm nay xếp đúng nhóm; có trong loi_gian.TIEN_TO_GIAN và CHUYEN_LOI (Codex #1122).
TIEU_DE_SOT = "chi_phi_ai: có lượt gọi chưa ghi vào sổ"


def ghi_dong(viec, mo_hinh, usage, luc=None, nguoi=None):
	"""Việc nền: ghi một dòng. Không gọi trực tiếp từ màn."""
	t = T.doc_usage(usage)
	luc = frappe.utils.get_datetime(luc) if luc else frappe.utils.now_datetime()
	usd = T.tinh_usd(mo_hinh, usage)
	d = frappe.get_doc({"doctype": DT, "luc": luc, "ngay": luc.date(), "viec": T.ma_viec(viec),
		"mo_hinh": mo_hinh, "token_vao": t["vao"], "token_ra": t["ra"], "token_doc_cache": t["doc_cache"],
		"token_ghi_cache": t["ghi_cache"], "usd": usd or 0, "co_gia": 0 if usd is None else 1,
		"nguoi": nguoi if nguoi and frappe.db.exists("User", nguoi) else None})
	d.flags.vgb_chi_phi_ai = True
	d.flags.ignore_permissions = True
	d.insert()
	frappe.db.commit()
	return d.name


def _vai():
	return set(frappe.get_roles())


def kiem_xem():
	if not (_vai() & VAI_XEM):
		frappe.throw("Chỉ giám đốc xem được chi phí AI.", frappe.PermissionError)


def tom_tat_hom_nay():
	"""Số cho mục Chi phí AI (đã kiểm quyền ở hàm gọi)."""
	tran = tran_dang_ap()
	kq = T.tom_tat(dong_ngay(), tran)
	kq["bat"] = 1 if _o("ai_tran_bat") else 0
	kq["tran_o"] = _o("ai_tran_usd_ngay")
	kq["duoc_dat"] = 1 if (_vai() & VAI_DAT_TRAN) else 0
	return kq


@frappe.whitelist()
def hom_nay():
	kiem_xem()
	return tom_tat_hom_nay()


@frappe.whitelist(methods=["POST"])
def luu_tran(bat=None, usd=None):
	"""Giám đốc bật, tắt và đặt trần USD mỗi ngày."""
	if not (_vai() & VAI_DAT_TRAN):
		frappe.throw("Chỉ Giám đốc hoặc AP Giám đốc đặt trần chi AI.", frappe.PermissionError)
	bat = 1 if str(bat).strip().lower() in ("1", "true", "yes", "on") else 0
	so = None
	if usd is not None and str(usd).strip() != "":
		try:
			so = float(str(usd).replace(",", "."))
		except (TypeError, ValueError):
			frappe.throw("Trần chi phải là một số USD, ví dụ 3 hoặc 2,5.")
		if so < 0 or so > TRAN_USD_TOI_DA:
			frappe.throw("Trần chi phải từ 0 tới %d USD mỗi ngày." % TRAN_USD_TOI_DA)
	if bat and so is None:
		frappe.throw("Nhập số USD mỗi ngày trước khi bật trần.")
	frappe.db.set_single_value(SETTINGS, "ai_tran_bat", bat)
	if so is not None:
		frappe.db.set_single_value(SETTINGS, "ai_tran_usd_ngay", so)
	frappe.db.commit()
	return tom_tat_hom_nay()
