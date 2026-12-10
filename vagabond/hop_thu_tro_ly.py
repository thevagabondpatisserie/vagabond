# -*- coding: utf-8 -*-
"""v729 Trợ lý soạn câu trả lời khách trong Chat tư vấn khách.

Dùng chung khoá API và tên mô hình của Trợ lý trong app (Cài đặt, mục Trợ lý),
không thêm khoá mới. Mỗi tin khách mới, việc nền `soan` đọc 20 tin gần nhất,
sổ tay trả lời khách, món đang bán kèm giá, rồi soạn MỘT câu.

Ba chế độ (hop_thu_thuan.quyet_gui):
  - Duyệt từng tin: câu nằm ở thẻ "Trợ lý soạn sẵn, chờ duyệt", Sales bấm Gửi.
  - Duyệt tin quan trọng: câu hỏi thường gặp tự gửi; nhóm quan trọng chờ duyệt.
  - Tự động: tự gửi trong giờ làm, trừ nhóm quan trọng và câu trợ lý không chắc.
Ngoài giờ ở hai chế độ tự gửi: gửi câu hẹn một lần, câu soạn chờ Sales.

Câu tự gửi đi qua đúng cửa gửi của Sales (hop_thu.gui_trong_khoa): chặn số tài
khoản, kiểm cửa sổ nhắn, kiểm kênh đã bật trả lời. Không có đường gửi riêng.
"""

import secrets

import frappe
from frappe.utils import cint, now_datetime

from vagabond import hop_thu_khach as hop_thu
from vagabond import hop_thu_thuan as t

TRAN_NGAY = 400  # số câu soạn tối đa một ngày, chặn tiền API chạy quá tay
SO_TIN = 20
CHO_MO_HINH = 50
DAI_TRA_LOI = 700

LUAT_SALES_GUI_KHACH = """Bạn là nhân viên Sales của tiệm bánh The Vagabond Pâtisserie (TP HCM), đang trả lời tin nhắn của khách trên %(kenh)s.
Cách viết: tiếng Việt có dấu, xưng "em", %(goi)s Không bao giờ gọi khách là "mình". Ngắn gọn, thân thiện, tối đa 4 câu. Khách viết tiếng Anh thì trả lời tiếng Anh.

Luật cứng, không bao giờ vi phạm:
1. Không bao giờ viết số tài khoản ngân hàng hay số thẻ. Khách muốn chuyển khoản thì nói Sales sẽ gửi mã QR của đúng đơn.
2. Không hứa giảm giá, tặng kèm, miễn phí giao ngoài điều ghi trong sổ tay.
3. Không tự nhận đơn và không khẳng định còn bánh cho một ngày cụ thể: nói Sales sẽ kiểm và xác nhận, đặt can_nguoi = true.
4. Chỉ dùng giá có trong tư liệu. Không chắc thì không bịa: viết câu hẹn ngắn và đặt can_nguoi = true.
5. Khách khiếu nại, xin hoàn tiền, đổi ngày giao: xin lỗi ngắn, nói Sales xử lý ngay, đặt can_nguoi = true.

Trả về đúng MỘT khối JSON, không thêm chữ nào khác:
{"tra_loi": "câu gửi khách", "chu_de": "hoi_gia | hoi_vi | gio_giao | chao_hoi | dat_don | khieu_nai | khac", "can_nguoi": true hoặc false, "dua_tren": "nguồn đã dùng, ví dụ Sổ tay Sales, bảng giá", "giai_doan": "Mới hỏi | Tư vấn | Lên đơn | Thanh toán | Đã nhận"}
"""


def _mon_dang_ban():
	"""Món bán nhiều trong 30 ngày qua kèm giá niêm yết (tối đa 80 món)."""
	ds = frappe.db.sql(
		"""select i.item_code, max(i.item_name) ten, max(it.standard_rate) gia, count(*) so
		from `tabSales Invoice Item` i join `tabSales Invoice` s on s.name = i.parent
		join `tabItem` it on it.name = i.item_code
		where s.docstatus = 1 and s.posting_date >= date_sub(curdate(), interval 30 day)
		and ifnull(it.standard_rate, 0) > 0 and it.disabled = 0
		group by i.item_code order by so desc limit 80""", as_dict=True)
	return "\n".join("- %s: %s đ" % (r.ten, "{:,}".format(int(r.gia or 0)).replace(",", ".")) for r in ds)


def _goi(c_goc, he_thong, nguoi, dai=DAI_TRA_LOI):
	import requests

	from vagabond import mo_hinh_ai, tro_ly
	from vagabond.lib import key

	khoa = key(c_goc, "tro_ly_khoa")
	if not khoa:
		raise ValueError("Chưa khai khoá API cho trợ lý trong màn Cài đặt.")
	mo_hinh = mo_hinh_ai.chon_mo_hinh(c_goc.get("tro_ly_mo_hinh"))
	r, mo_hinh = mo_hinh_ai.goi(requests, khoa, mo_hinh,
		lambda m: mo_hinh_ai.than_yeu_cau(m, he_thong, nguoi, dai, 0), CHO_MO_HINH, tro_ly.API)
	if r.status_code >= 400:
		raise ValueError("Mô hình trả lỗi %s: %s" % (r.status_code, r.text[:300]))
	return mo_hinh_ai.doc_chu(r.json())


def _dem_hom_nay():
	return frappe.db.count(hop_thu.DT_TIN, {"nguon": "Trợ lý", "luc": [">=", now_datetime().strftime("%Y-%m-%d 00:00:00")],
		"trang_thai": ["in", ["Chờ duyệt", "Đã gửi", "Đã bỏ", "Lỗi", "Đang gửi", "Chưa rõ"]]})


def soan(ht, ep=0):
	"""Việc nền: soạn một câu cho hội thoại đang chờ trả lời. ep=1: Sales bấm Soạn lại."""
	from vagabond.lib import cfg

	if frappe.flags.get("vagabond_kiem_that"):
		return ""
	c = hop_thu.cd()
	if not cint(c.get("tro_ly_bat")):
		return ""
	h = frappe.db.get_value(hop_thu.DT_HT, ht, "*", as_dict=True)
	if not h or not (cint(h.cho_tra_loi) or cint(ep)):
		return ""
	tin = frappe.get_all(hop_thu.DT_TIN, filters={"hoi_thoai": ht, "chieu": ["!=", "Nội bộ"],
		"trang_thai": ["not in", ["Chờ duyệt", "Đã bỏ", "Lỗi"]]}, fields=["name", "chieu", "noi_dung", "luc"],
		order_by="luc desc", limit_page_length=SO_TIN)
	tin = list(reversed(tin))
	vao = [x for x in tin if x.chieu == "Vào"]
	if not vao:
		return ""
	# Đã có câu soạn mới hơn tin khách cuối thì không soạn lại.
	if frappe.db.exists(hop_thu.DT_TIN, {"hoi_thoai": ht, "trang_thai": "Chờ duyệt", "luc": [">=", vao[-1].luc]}):
		return ""
	if _dem_hom_nay() >= TRAN_NGAY:
		return ""
	from vagabond import tin_tu_dong

	he_thong = LUAT_SALES_GUI_KHACH % {"kenh": t.TEN_KENH.get(h.kenh, h.kenh), "goi": cach_goi(tin_tu_dong.xung_cua(ht))}
	bay_gio = now_datetime()
	tu_lieu = "Hôm nay: %s.\n\nSỔ TAY TRẢ LỜI KHÁCH:\n%s\n\nMÓN ĐANG BÁN VÀ GIÁ:\n%s\n" % (
		bay_gio.strftime("%d/%m/%Y %H:%M"), (c.get("so_tay") or "(chưa có)")[:30000], _mon_dang_ban() or "(chưa có)")
	hoi = tu_lieu + "\nHỘI THOẠI (cũ trước, mới sau):\n" + "\n".join(
		"%s: %s" % ("Khách" if x.chieu == "Vào" else "Tiệm", (x.noi_dung or "")[:800]) for x in tin)
	try:
		kq = t.doc_tra_loi_tro_ly(_goi(cfg(), he_thong, hoi))
	except Exception:
		frappe.log_error(title="Chat tư vấn khách: trợ lý chưa soạn được", message=frappe.get_traceback())
		return ""
	tra_loi = kq["tra_loi"]
	if not tra_loi:
		return ""
	if t.so_tai_khoan_trong(tra_loi):
		# Luật cứng: câu có số tài khoản thì bỏ hẳn, không cho Sales bấm gửi nhầm.
		frappe.log_error(title="Chat tư vấn khách: trợ lý soạn câu có số tài khoản, đã bỏ", message=ht)
		return ""
	nhom = t.nhom_quan_trong(vao[-1].noi_dung, tra_loi)
	from vagabond import hop_thu_goi_y

	# v776: chủ đề trợ lý vừa đoán thành loại chat (ánh xạ rõ, enum chu_de giữ nguyên cho luật tự gửi).
	hop_thu_goi_y.ghi_loai_tu_chu_de(ht, kq["chu_de"], vao[-1].luc)
	if h.get("loai_chat") == "Khiếu nại":
		# v776: hội thoại đang là Khiếu nại (Sales chọn hay trợ lý xếp ở tin trước) thì không tự gửi.
		kq["can_nguoi"] = 1
	d = frappe.get_doc({"doctype": hop_thu.DT_TIN, "hoi_thoai": ht, "chieu": "Ra", "loai": "Chữ", "noi_dung": tra_loi,
		"ma_tin": "soan:" + secrets.token_hex(10), "luc": bay_gio, "nguon": "Trợ lý", "trang_thai": "Chờ duyệt",
		"dua_tren": kq["dua_tren"] or "Sổ tay trả lời khách, bảng giá", "nhom": ",".join(nhom), "tra_loi_tin": vao[-1].name})
	d.insert(ignore_permissions=True)
	frappe.db.set_value(hop_thu.DT_HT, ht, "co_du_thao", 1, update_modified=False)
	frappe.db.commit()
	frappe.publish_realtime(hop_thu.SU_KIEN, {"ht": ht})
	ma_che_do = dict((v, k) for k, v in t.TEN_CHE_DO.items()).get(c.get("che_do") or "", t.CHE_DO_MAC_DINH)
	quyet = t.quyet_gui(ma_che_do, h.kenh in hop_thu.doc_ds(c.get("tu_dong_kenh"), ()), nhom,
		hop_thu.doc_ds(c.get("quan_trong"), t.QUAN_TRONG_MAC_DINH), kq["can_nguoi"], kq["chu_de"],
		t.trong_gio(bay_gio.strftime("%H:%M"), c.get("gio_tu") or t.GIO_LAM_MAC_DINH[0], c.get("gio_den") or t.GIO_LAM_MAC_DINH[1]))
	if quyet == "tu_gui":
		_tu_gui(ht, tra_loi, "tl:" + d.name, d.name, vao[-1].name)
	elif quyet == "hen":
		_gui_cau_hen(ht, c, bay_gio)
	return d.name


def _tu_gui(ht, chu, khoa, du_thao=None, tin_khach=None):
	"""tin_khach: tin khách mà câu soạn trả lời. Cửa gửi kiểm lại trong khoá hội
	thoại: khách đã nhắn thêm (có khi là huỷ đơn, khiếu nại) thì không tự gửi."""
	try:
		kq = hop_thu.gui_trong_khoa(ht, chu, "Trợ lý" if du_thao else "Hệ thống", None, khoa, du_thao, tin_khach)
	except frappe.ValidationError:
		# Bị chặn ở cửa gửi (kênh chưa bật, hết giờ nhắn): câu soạn nằm lại chờ Sales.
		frappe.db.rollback()
		return 0
	if not kq.get("ok") and du_thao and not kq.get("bo_qua") and not kq.get("chua_ro"):
		# Kênh từ chối khi tự gửi: trả câu về hàng chờ duyệt để Sales thấy và gửi tay.
		frappe.db.set_value(hop_thu.DT_TIN, du_thao, {"trang_thai": "Chờ duyệt", "khoa_gui": ""})
		hop_thu._tinh_du_thao(ht)
		frappe.db.commit()
	return kq.get("ok")


def cach_goi(xung):
	"""Câu dặn trợ lý cách gọi khách (v757, anh Việt 09/12: xưng anh/chị, không gọi "mình")."""
	if xung in ("anh", "chị"):
		return 'gọi khách là "%s".' % xung
	return 'gọi khách theo cách khách tự xưng (anh hoặc chị); không rõ thì gọi "anh/chị".'


def _gui_cau_hen(ht, c, bay_gio):
	"""Ngoài giờ: một câu hẹn cho mỗi hội thoại mỗi ngày. v757: chữ và công tắc ở mục
	Tin tự động gửi khách của Cài đặt trợ lý (tin Câu hẹn ngoài giờ)."""
	from vagabond import tin_tu_dong

	k = tin_tu_dong.cai(c)
	if not k["tin"]["hen"]["bat"]:
		return 0
	khoa = "hen:%s:%s" % (ht, bay_gio.strftime("%Y%m%d"))
	if frappe.db.exists(hop_thu.DT_TIN, {"hoi_thoai": ht, "khoa_gui": khoa}):
		return 0
	return _tu_gui(ht, tin_tu_dong.soan("hen", ht, {}, k), khoa)


@frappe.whitelist(methods=["POST"])
def soan_lai(ht=None):
	"""Nút Soạn lại trên màn Hội thoại: bỏ câu đang chờ, soạn câu mới."""
	hop_thu._kiem()
	for x in frappe.get_all(hop_thu.DT_TIN, filters={"hoi_thoai": ht, "trang_thai": "Chờ duyệt"}, pluck="name"):
		frappe.db.set_value(hop_thu.DT_TIN, x, "trang_thai", "Đã bỏ")
	frappe.db.set_value(hop_thu.DT_HT, ht, "co_du_thao", 0, update_modified=False)
	frappe.db.commit()
	frappe.enqueue("vagabond.hop_thu_tro_ly.soan", queue="short", ht=ht, ep=1, enqueue_after_commit=True,
		job_id="hop_thu_soan_" + ht, deduplicate=True)
	return {"ok": 1}
