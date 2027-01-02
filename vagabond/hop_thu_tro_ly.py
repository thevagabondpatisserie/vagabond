# -*- coding: utf-8 -*-
"""v729 Trợ lý soạn câu trả lời khách trong Chat tư vấn khách.

Dùng chung khoá API và tên mô hình của Trợ lý trong app (Cài đặt, mục Trợ lý),
không thêm khoá mới. Mỗi tin khách mới, việc nền `soan` đọc 20 tin gần nhất,
sổ tay trả lời khách, món đang bán kèm giá, rồi soạn MỘT câu.

Ba chế độ (hop_thu_thuan.quyet_gui):
  - Duyệt từng tin: câu nằm ở khung "Gợi ý trả lời", Sales bấm Gửi.
  - Duyệt tin quan trọng: câu hỏi thường gặp tự gửi; nhóm quan trọng chờ duyệt.
  - Tự động: tự gửi trong giờ làm, trừ nhóm quan trọng và câu trợ lý không chắc.
Ngoài giờ ở hai chế độ tự gửi: gửi câu hẹn một lần, câu soạn chờ Sales.

Câu tự gửi đi qua đúng cửa gửi của Sales (hop_thu.gui_trong_khoa): chặn số tài
khoản, kiểm cửa sổ nhắn, kiểm kênh đã bật trả lời. Không có đường gửi riêng.
"""

import json
import secrets

import frappe
from frappe.utils import cint, now_datetime

from vagabond import chat_rieng
from vagabond import form_qc_ten as FQ
from vagabond import hop_thu_khach as hop_thu
from vagabond import hop_thu_thuan as t
from vagabond import tro_ly_tu_lieu_thuan as TT

TRAN_NGAY = 400  # số câu soạn tối đa một ngày, chặn tiền API chạy quá tay
TRE_PHUT = 30  # tin khách cũ hơn mức này thì máy không tự gửi gì, chờ Sales
SO_TIN = 20
CHO_MO_HINH = 50
DAI_TRA_LOI = 700

LUAT_SALES_GUI_KHACH = """Bạn là nhân viên Sales của tiệm bánh The Vagabond Pâtisserie (TP HCM), đang trả lời tin nhắn của khách trên %(kenh)s.
Cách viết: tiếng Việt có dấu, mở đầu bằng "Dạ", xưng "em", %(goi)s Không bao giờ gọi khách là "mình", không gọi khách bằng tên tài khoản Zalo, Facebook, Instagram. Nhắc tới cửa hàng thì viết "The Vagabond", không viết "tiệm". Ngắn gọn, thân thiện, tối đa 4 câu. Khách viết tiếng Anh thì trả lời tiếng Anh.

Thẻ món: CHỈ khi khách hỏi về món cụ thể (giá, vị, cỡ, có những loại nào) thì ghi tối đa 3 mã món vào "mon"; câu khác (muốn đặt, chào hỏi, giờ giao, khiếu nại) để "mon": [], lấy ĐÚNG mã trong danh sách MÓN; tiệm gửi kèm thẻ có ảnh, giá theo cỡ và link đặt. Khi có thẻ, "tra_loi" chỉ 1 tới 2 câu ngắn (nét chính của món, hỏi khách dùng hay làm quà), không liệt kê giá từng cỡ.

Luật cứng, không bao giờ vi phạm:
1. Không bao giờ viết số tài khoản ngân hàng hay số thẻ. Khách muốn chuyển khoản thì nói Sales sẽ gửi mã QR của đúng đơn.
2. Không hứa giảm giá, tặng kèm, miễn phí giao ngoài điều ghi trong sổ tay.
3. Không tự nhận đơn và không khẳng định còn bánh cho một ngày cụ thể: nói Sales sẽ kiểm và xác nhận, đặt can_nguoi = true. Riêng khi khách MỚI nói muốn đặt mà CHƯA nói món, ngày nhận, số lượng: chu_de = "muon_dat", can_nguoi = false, hỏi khách ngày nhận và món muốn đặt, "mon": []; nếu khách muốn bánh sinh nhật thì có thể mời xem mục Bánh đặt trước trên web https://thevagabondpatisserie.com/dat-truoc; không nói đã nhận đơn, không báo tổng tiền.
4. Chỉ dùng giá có trong tư liệu. Không chắc thì không bịa: viết câu hẹn ngắn và đặt can_nguoi = true.
5. Khách khiếu nại, xin hoàn tiền, đổi ngày giao: xin lỗi ngắn, nói Sales xử lý ngay, đặt can_nguoi = true.

Trả về đúng MỘT khối JSON, không thêm chữ nào khác:
{"tra_loi": "câu gửi khách", "chu_de": "hoi_gia | hoi_vi | gio_giao | chao_hoi | muon_dat | dat_don | khieu_nai | khac", "can_nguoi": true hoặc false, "mon": ["mã món"], "dua_tren": "nguồn đã dùng, ví dụ Sổ tay Sales, bảng giá", "giai_doan": "Mới hỏi | Tư vấn | Lên đơn | Thanh toán | Đã nhận"}
"""

# v811 (#774 mục 7): luật thêm khi bật tư liệu mới (công tắc tl_tu_lieu_moi). Anh Việt 14/12: dùng
# thông tin đã biết của khách, hỏi ngày nhận trước, đối chiếu còn nhận, mời đặt web, dĩa nĩa theo yêu cầu.
LUAT_THEM = """
Luật thêm (tư liệu mới):
6. Dùng KHÁCH ĐÃ BIẾT trước khi hỏi: có Sổ địa chỉ thì hỏi khách giao tới địa chỉ nào trong sổ, nói gọn theo đường, quận (ví dụ "Dạ em giao tới đường Lê Lợi, Quận 1 hay đường Hoa Lan, Phú Nhuận ạ?"), không đọc số thứ tự trong ngoặc; có đơn trước thì nhắc nhẹ khi hợp. Không đọc lại số điện thoại, tên người nhận.
7. Khách hỏi menu, nhờ chọn bánh, hỏi còn bánh mà CHƯA nói ngày nhận: hỏi ngày nhận trước (chu_de "tu_van_chon"), "mon": []. Khách nói hôm nay, bây giờ mà có khối BÁNH CÓ SẴN HÔM NAY thì trả lời theo khối đó.
8. Có khối CÒN NHẬN NGÀY thì chỉ nói bánh còn nhận theo khối đó, câu mềm ("hiện web còn nhận ..."), không giữ chỗ, không chốt; khách muốn món đã hết ngày đó thì gợi ý ngày khác và đặt can_nguoi = true. Không có khối thì không khẳng định còn hay hết.
9. Gửi link web thì mời đặt qua web. Chỉ nhắc ưu đãi khi có khối ƯU ĐÃI ĐANG CHẠY, đúng số trong khối.
10. Giao hàng: The Vagabond giao trong bán kính cho phép để bánh tới nơi đẹp nhất; xin địa chỉ cụ thể để kiểm (hoặc hỏi theo Sổ địa chỉ). Không tự báo phí giao cụ thể: khách hỏi phí thì can_nguoi = true.
11. Dĩa giấy, nĩa gỗ chỉ tặng khi khách xin; khi khách xin thì đề xuất số bộ theo số người hoặc cỡ bánh và hỏi đủ chưa. Khách hỏi vì sao không có sẵn: The Vagabond theo chính sách hạn chế dụng cụ ăn uống dùng một lần.
12. Không nói "kín", "sắp ngưng nhận đơn" trừ khi tư liệu ghi ngày đó gần hết bánh thật.
13. Chủ đề thêm: tu_van_chon (menu, nhờ chọn bánh), bao_quan (bảo quản, đi xa), thong_tin_quan (giờ mở cửa, địa chỉ quán, đặt bàn), thanh_toan (số tài khoản, mã QR), hoi_don (hỏi đơn đã đặt), con_banh (hỏi còn bánh hôm nay).
"""
_CHU_DE_V810 = "hoi_gia | hoi_vi | gio_giao | chao_hoi | muon_dat | dat_don | khieu_nai | khac"
_CHU_DE_V811 = _CHU_DE_V810 + " | tu_van_chon | bao_quan | thong_tin_quan | thanh_toan | hoi_don | con_banh"

# v1335 (anh Việt 01/01/2027): bật tư liệu mới thì nạp skill trả lời khách. Các câu dặn cũ bảo AI viết câu hẹn
# ("nói Sales sẽ kiểm") trái với skill nên đổi hẳn, không để hai lời dặn ngược nhau. (câu cũ, câu mới)
LUAT_SKILL_DOI = (
	("Ngắn gọn, thân thiện, tối đa 4 câu.", "Ngắn như Sales nhắn: một tới hai câu, mỗi tin chỉ hỏi một ý, đúng SKILL TRẢ LỜI KHÁCH bên dưới."),
	("(nét chính của món, hỏi khách dùng hay làm quà), không liệt kê giá từng cỡ.",
		"(khách hỏi giá thì nói luôn giá cỡ khách hỏi, chưa rõ cỡ thì giá thấp nhất và cao nhất), không liệt kê hết các cỡ."),
	("3. Không tự nhận đơn và không khẳng định còn bánh cho một ngày cụ thể: nói Sales sẽ kiểm và xác nhận, đặt can_nguoi = true.",
		'3. Không tự nhận đơn. Còn bánh hay không chỉ nói theo tư liệu, đặt can_nguoi = true; tư liệu không có thì ghi vào "can_tra", không viết câu hẹn.'),
	("Không chắc thì không bịa: viết câu hẹn ngắn và đặt can_nguoi = true.",
		'Không chắc thì không bịa, không viết câu hẹn: ghi điều cần tra vào "can_tra", "tra_loi" để rỗng hoặc chỉ là một câu hỏi cần thiết, can_nguoi = true.'),
	("xin lỗi ngắn, nói Sales xử lý ngay, đặt can_nguoi = true.", "xin lỗi một câu, xin một thứ còn thiếu để xử lý, đặt can_nguoi = true."),
	('{"tra_loi": "câu gửi khách", ', '{"tra_loi": "câu gửi khách, hoặc rỗng", "can_tra": "điều Sales phải tra trước khi trả lời, dưới 80 ký tự, không có thì rỗng", '),
)


def luat(c, kenh, goi):
	"""Câu dặn hệ thống cho trợ lý: v810 khi tư liệu mới tắt, thêm luật 6 tới 13 khi bật."""
	from vagabond import tro_ly_tu_lieu as TL

	co = LUAT_SALES_GUI_KHACH % {"kenh": kenh, "goi": goi}
	if not TL.bat(c):
		return co
	from vagabond import cach_noi
	from vagabond import skill_tra_loi as SK

	for cu, moi in LUAT_SKILL_DOI:
		co = co.replace(cu, moi)
	return co.replace(_CHU_DE_V810, _CHU_DE_V811).replace("\nTrả về đúng MỘT khối JSON",
		LUAT_THEM + "\n" + SK.skill(bo_d=bool(c.get("bo_muc_d")), y=cach_noi.dang_dung()) + "\n\nTrả về đúng MỘT khối JSON")


def _mon_tro_ly():
	"""v810 (#774): món đang bán cho trợ lý kèm mã để gửi thẻ, MỘT nguồn với Điền từ chat và Gợi ý
	(hop_thu_don._mon_cho_ai: món bán 90 ngày qua và món mùa mới sửa, có giá)."""
	from vagabond import hop_thu_don

	return hop_thu_don._mon_cho_ai()


def _dong_mon(ds):
	return "\n".join("%s | %s | %s đ" % (m.ma, m.ten or m.ma, "{:,}".format(int(m.gia or 0)).replace(",", ".")) for m in ds or [])


def phan_dau_cu(so_tay, ds_mon):
	"""v923 THUẦN: phần không đổi (đọc cache) của câu soạn khi tư liệu mới tắt: sổ tay rồi bảng món.
	Không có giờ phút, khách hay hội thoại, để mọi hội thoại trong giờ dùng chung một bản cache."""
	from vagabond import tro_ly_tu_lieu as TL

	return TL.phan_so_tay(so_tay) + "MÓN (mã | tên | giá):\n%s\n\n" % (_dong_mon(ds_mon) or "(chưa có)")


class AiTamDung(ValueError):
	"""v872: AI đang tạm dừng vì lý do đã biết (chạm trần chi trong ngày, tài khoản hết số dư).
	Việc nền bắt lớp này thì ghi lý do lên hội thoại cho Sales, KHÔNG ghi Error Log mỗi lần (mo_hinh_ai
	đã ghi một dòng cho cả đợt). Là ValueError để các chỗ bắt cũ vẫn chạy như trước."""

	def __init__(self, cau, ngan=""):
		ValueError.__init__(self, cau)
		self.ngan = ngan or cau


def _goi(c_goc, he_thong, nguoi, dai=DAI_TRA_LOI, mo_hinh=None, viec="tra_loi_khach", cho=CHO_MO_HINH):
	"""Gọi mô hình. mo_hinh: chỉ bộ đề truyền (so mô hình); câu gửi khách luôn dùng ô Mô hình chung.
	v811: tên bắt đầu bằng muse- gọi Meta Model API bằng khoá riêng (meta_model_khoa).
	v822: viec để ghi chi phí AI đúng việc (điền đơn, gợi ý Sales, bộ đề truyền mã riêng).
	v874: nguoi có thể là mo_hinh_ai.HaiPhan (phần không đổi, phần đổi theo lượt); đường Anthropic
	bật cache cho luật và phần không đổi, đường Meta ghép lại thành chuỗi."""
	import requests

	from vagabond import mo_hinh_ai, tro_ly
	from vagabond.lib import key

	if mo_hinh and mo_hinh_ai.la_meta(mo_hinh):
		khoa = key(c_goc, "meta_model_khoa")
		if not khoa:
			raise ValueError("Chưa khai Khoá Meta Model API trong màn Cài đặt trợ lý.")
		r = requests.post(mo_hinh_ai.API_META, headers=mo_hinh_ai.tieu_de_meta(khoa),
			data=json.dumps(mo_hinh_ai.than_meta(mo_hinh, he_thong, mo_hinh_ai.chuoi_nguoi(nguoi), dai)), timeout=CHO_MO_HINH)
		if r.status_code >= 400:
			raise ValueError("Meta Model API trả lỗi %s: %s" % (r.status_code, r.text[:300]))
		return mo_hinh_ai.doc_chu(r.json())
	khoa = key(c_goc, "tro_ly_khoa")
	if not khoa:
		raise ValueError("Chưa khai khoá API cho trợ lý trong màn Cài đặt.")
	mo_hinh = mo_hinh_ai.chon_mo_hinh(mo_hinh or c_goc.get("tro_ly_mo_hinh"))
	r, mo_hinh = mo_hinh_ai.goi(requests, khoa, mo_hinh,
		lambda m: mo_hinh_ai.than_yeu_cau(m, he_thong, nguoi, dai, 0, cache=True), cho, tro_ly.API, viec=viec)
	if getattr(r, "vuot_tran", False):
		raise AiTamDung(r.text)
	if getattr(r, "tam_dung", False):
		raise AiTamDung(r.text, mo_hinh_ai.CAU_NGAN_HET_SO_DU)
	if r.status_code >= 400:
		raise ValueError("Mô hình trả lỗi %s: %s" % (r.status_code, r.text[:300]))
	return mo_hinh_ai.doc_chu(r.json())


def _dem_hom_nay():
	return frappe.db.count(hop_thu.DT_TIN, {"nguon": "Trợ lý", "luc": [">=", now_datetime().strftime("%Y-%m-%d 00:00:00")],
		"trang_thai": ["in", ["Chờ duyệt", "Đã gửi", "Đã bỏ", "Lỗi", "Đang gửi", "Chưa rõ"]]})


def _ghi_tt(ht, nk):
	"""v810 (#774): ghi trạng thái lượt trợ lý gần nhất lên hội thoại để Sales thấy vì sao câu
	chờ duyệt, không soạn hay gửi trễ (trước đây nhiều nhánh dừng im lặng, không ghi gì)."""
	frappe.db.set_value(hop_thu.DT_HT, ht, "tl_trang_thai", json.dumps(nk, ensure_ascii=False), update_modified=False)
	frappe.db.commit()
	hop_thu.bao_man(ht)


def _mon_hop_le(ma_ds):
	"""Mã trợ lý muốn gửi thẻ: kiểm lại ở máy chủ cùng cửa Gửi món (đang bán, có giá, không mã sỉ)."""
	if not ma_ds:
		return []
	from vagabond import hop_thu_don

	return [{"ma": x["ma"], "ten": x.get("ten") or x["ma"]} for x in hop_thu_don.the_mon_cua(ma_ds)]


def soan(ht, ep=0):
	"""Việc nền: soạn một câu cho hội thoại đang chờ trả lời. ep=1: Sales bấm Soạn lại."""
	from vagabond.lib import cfg
	from vagabond.pancake_tin_thuan import la_nhom

	if frappe.flags.get("vagabond_kiem_that"):
		return ""
	c = hop_thu.cd()
	if not cint(c.get("tro_ly_bat")):
		return ""
	h = frappe.db.get_value(hop_thu.DT_HT, ht, "*", as_dict=True)
	if not h or not (cint(h.cho_tra_loi) or cint(ep)) or la_nhom(h.get("ma_khach_kenh")) or chat_rieng.la_rieng(h) or hop_thu.t.may_im(h.kenh):
		return ""
	tin = frappe.get_all(hop_thu.DT_TIN, filters={"hoi_thoai": ht, "chieu": ["!=", "Nội bộ"],
		"trang_thai": ["not in", ["Chờ duyệt", "Đã bỏ", "Lỗi"]]}, fields=["name", "chieu", "noi_dung", "luc", "ma_tin"],
		or_filters=FQ.LOC_KHONG_PHIEU, order_by="luc desc", limit_page_length=SO_TIN)
	tin = FQ.bo_phieu(list(reversed(tin)))
	vao = [x for x in tin if x.chieu == "Vào"]
	if not vao:
		return ""
	# Đã có câu soạn mới hơn tin khách cuối thì không soạn lại.
	if frappe.db.exists(hop_thu.DT_TIN, {"hoi_thoai": ht, "trang_thai": "Chờ duyệt", "luc": [">=", vao[-1].luc]}):
		return ""

	def ghi(buoc, ly_do=""):
		_ghi_tt(ht, t.nhat_ky(buoc, ly_do, vao[-1].name, vao[-1].luc, now_datetime()))

	if _dem_hom_nay() >= TRAN_NGAY:
		ghi("khong_soan", "Hết %d câu trợ lý trong ngày, Sales trả lời tay" % TRAN_NGAY)
		return ""
	from vagabond import tin_tu_dong

	bay_gio = now_datetime()
	ma_che_do = dict((v, k) for k, v in t.TEN_CHE_DO.items()).get(c.get("che_do") or "", t.CHE_DO_MAC_DINH)
	kenh_td = h.kenh in hop_thu.doc_ds(c.get("tu_dong_kenh"), ())
	# 02/01/2027: tin bù về trễ (đọc lại kênh 7 ngày) từng kích câu ngoài giờ gửi khách lúc 1:29 sáng.
	tre = (bay_gio - frappe.utils.get_datetime(vao[-1].luc)).total_seconds() > TRE_PHUT * 60
	trong = t.trong_gio(bay_gio.strftime("%H:%M"), c.get("gio_tu") or t.GIO_LAM_MAC_DINH[0], c.get("gio_den") or t.GIO_LAM_MAC_DINH[1])
	# Anh Việt 02/01/2027 (thay luật 27/12/2026): chưa rõ thì hỏi anh hay chị kèm tên, trong chat không gọi quý khách.
	xung = tin_tu_dong.xung_cua(ht)
	he_thong = luat(c, t.TEN_KENH.get(h.kenh, h.kenh), cach_goi(xung, h.get("ten_kenh_khach") or h.get("ten_hien")))
	ds_mon = _mon_tro_ly()
	from vagabond import mo_hinh_ai
	from vagabond import tro_ly_tu_lieu as TL

	from vagabond import hop_thu_goi_y
	from vagabond import skill_tra_loi as SK
	from vagabond import tra_banh

	def cho_sales(can_tra):
		"""v1335: không có câu đáng gửi thì không bày câu cho Sales đọc, chỉ nói cần xem gì. Ngoài giờ vẫn gửi
		câu hẹn cho khách như khi có câu soạn (cùng quyet_va_ly_do)."""
		quyet, ly_do = t.quyet_va_ly_do(ma_che_do, kenh_td, [], [], 1, "khac", trong)
		if quyet == "hen" and not tre and _gui_cau_hen(ht, c, bay_gio):
			ghi("hen", ly_do)
		else:
			ghi("cho_sales", can_tra)
		return ""

	if TL.bat(c) and not cint(ep) and SK.chi_co_tep(tin):
		return cho_sales("khách gửi ảnh hoặc tệp, Sales xem rồi trả lời")
	if TL.bat(c):
		# v811 (#774 mục 7): hồ sơ món theo chữ khách, khách đã biết, còn nhận theo ngày, ưu đãi, câu mẫu.
		on_dinh, tu_lieu = TL.dung_hai_phan(c, h, tin, xung, t.chu_de_tu_loai(h.get("loai_chat")), bay_gio)[0]
	else:
		# v923: sổ tay VÀ bảng món đứng đầu để đọc cache; chỉ giờ phút và hội thoại ở phần sau. Đo
		# 19-20/12/2026: v874 để bảng món (cả menu, ~10 nghìn token) ở phần sau nên mỗi lượt trả đủ giá
		# cho cả menu, cache chỉ đọc được ~1,2 nghìn token. Bảng món xếp theo mã (_mon_cho_ai), giống
		# từng byte giữa các hội thoại tới khi có món đổi giá hay thêm món.
		on_dinh = phan_dau_cu(c.get("so_tay"), ds_mon)
		tu_lieu = "Hôm nay: %s.\n" % bay_gio.strftime("%d/%m/%Y %H:%M")
		# v1227: số Kiểm bánh đổi từng phút nên nằm ở phần đổi theo lượt, không đụng phần đọc cache.
		co_san = tra_banh.mon_cho_ai()
		if co_san is not None:
			tu_lieu += tra_banh.khoi_ai(co_san) + tra_banh.LUAT_SOAN
	hoi = mo_hinh_ai.HaiPhan(on_dinh, tu_lieu + "\nHỘI THOẠI (cũ trước, mới sau; đầu dòng là lúc gửi tin):\n"
		+ t.hoi_thoai_theo_luot(tin))
	try:
		kq = t.doc_tra_loi_tro_ly(_goi(cfg(), he_thong, hoi))
	except AiTamDung as e:
		ghi("khong_soan", e.ngan[:200])
		return ""
	except Exception:
		frappe.log_error(title="Chat tư vấn khách: trợ lý chưa soạn được", message=frappe.get_traceback())
		ghi("loi", "Trợ lý gọi AI lỗi, quản trị xem Error Log")
		return ""
	tra_loi = kq["tra_loi"]
	if TL.bat(c):
		tra_loi, da_bo = SK.bo_cau_hen(tra_loi, kq["chu_de"])
		if da_bo or kq["can_tra"] or SK.thuc_ep(tra_loi) or TT.con_cho_trong(tra_loi):
			# Câu vừa bị cắt, AI tự nói còn điều phải tra, câu giục khách (v1385), hay còn chỗ [ngày] chưa điền: không bao giờ tự gửi.
			kq["can_nguoi"] = 1
		if not tra_loi:
			hop_thu_goi_y.ghi_loai_tu_chu_de(ht, kq["chu_de"], vao[-1].luc)
			return cho_sales("cần tra: " + kq["can_tra"] if kq["can_tra"] else "câu này cần Sales trả lời")
		if SK.het_du_da_nhan(tra_loi, tin):
			hop_thu_goi_y.ghi_loai_tu_chu_de(ht, kq["chu_de"], vao[-1].luc)
			return cho_sales("web báo hết bánh này nhưng tiệm đã nhận khách, Sales chốt tiếp")
	if not tra_loi:
		ghi("khong_soan", "Trợ lý không soạn được câu")
		return ""
	if t.so_tai_khoan_trong(tra_loi):
		# Luật cứng: câu có số tài khoản thì bỏ hẳn, không cho Sales bấm gửi nhầm.
		frappe.log_error(title="Chat tư vấn khách: trợ lý soạn câu có số tài khoản, đã bỏ", message=ht)
		ghi("khong_soan", "Câu soạn có dãy số giống số tài khoản, đã bỏ")
		return ""
	nhom = t.nhom_quan_trong(vao[-1].noi_dung, tra_loi)
	# v777: chủ đề trợ lý vừa đoán thành loại chat (ánh xạ rõ, enum chu_de giữ nguyên cho luật tự gửi).
	hop_thu_goi_y.ghi_loai_tu_chu_de(ht, kq["chu_de"], vao[-1].luc)
	if h.get("loai_chat") == "Khiếu nại":
		# v777: hội thoại đang là Khiếu nại (Sales chọn hay trợ lý xếp ở tin trước) thì không tự gửi.
		kq["can_nguoi"] = 1
	# v1227: chốt chung cho cả hai cách đưa tư liệu, không phụ thuộc trợ lý được đưa số bánh hay chưa.
	if tra_banh.khang_dinh_con(tra_loi, tra_banh.ten_tren_bang(), [x.noi_dung for x in vao[-3:]]):
		kq["can_nguoi"] = 1
	mon = _mon_hop_le(t.mon_theo_chu_de(kq["chu_de"], kq.get("mon")))
	md_ok = False
	if kq["chu_de"] == "muon_dat":
		from vagabond import goi_y_sales_thuan as G
		from vagabond import hop_thu_don

		# Codex #774: xét MỌI tin khách sau đơn trước, không chỉ câu cuối.
		yc = [x.noi_dung for x in G.chia_tin(vao, hop_thu_don.moc_don_cua(ht))[1]]
		md_ok = t.muon_dat_hop_le(yc, tra_loi, [m.ten for m in ds_mon])
	quyet, ly_do = t.quyet_va_ly_do(ma_che_do, kenh_td, nhom, hop_thu.doc_ds(c.get("quan_trong"), t.QUAN_TRONG_MAC_DINH),
		kq["can_nguoi"], kq["chu_de"], trong, md_ok, t.doc_chu_de_them(c.get("chu_de_tu_gui_them")) if TL.bat(c) else ())
	if tre and quyet in ("tu_gui", "hen"):
		quyet, ly_do = "cho_duyet", "Khách nhắn đã quá %d phút, Sales xem rồi gửi" % TRE_PHUT
	if quyet == "tu_gui":
		from vagabond import skill_tra_loi

		can = skill_tra_loi.phai_sales_xem(tra_loi, tin, kq["chu_de"])
		if can:
			quyet, ly_do = "cho_duyet", can
	d = frappe.get_doc({"doctype": hop_thu.DT_TIN, "hoi_thoai": ht, "chieu": "Ra", "loai": "Chữ", "noi_dung": tra_loi,
		"ma_tin": "soan:" + secrets.token_hex(10), "luc": bay_gio, "nguon": "Trợ lý", "trang_thai": "Chờ duyệt",
		"dua_tren": kq["dua_tren"] or "Sổ tay trả lời khách, bảng giá", "nhom": ",".join(nhom), "tra_loi_tin": vao[-1].name,
		"ly_do_cho": ("Cần tra: " + kq["can_tra"]) if TL.bat(c) and kq["can_tra"] else ly_do, "mon_kem": json.dumps(mon, ensure_ascii=False) if mon else "", "chu_de": kq["chu_de"][:40]})
	d.insert(ignore_permissions=True)
	frappe.db.set_value(hop_thu.DT_HT, ht, "co_du_thao", 1, update_modified=False)
	frappe.db.commit()
	hop_thu.bao_man(ht)
	if quyet == "tu_gui":
		if _tu_gui(ht, tra_loi, "tl:" + d.name, d.name, vao[-1].name):
			loi = _gui_the_kem(ht, mon, "tl:%s:mon" % d.name, tin_khach=vao[-1].name)
			ghi("tu_gui", ("Thẻ món chưa gửi được: " + loi) if loi else "")
		else:
			ghi("khong_gui", "Kênh chưa nhận, hoặc khách vừa nhắn thêm: câu soạn chờ Sales duyệt")
	elif quyet == "hen":
		# Codex #775: chỉ ghi đã gửi câu hẹn khi câu hẹn thật sự tới khách.
		if _gui_cau_hen(ht, c, bay_gio):
			ghi("hen", ly_do)
		else:
			ghi("cho_duyet", ly_do + ", câu hẹn không gửi (đang tắt, đã gửi hôm nay hoặc kênh chưa nhận)")
	else:
		ghi("cho_duyet", ly_do)
	return d.name


def _gui_the_kem(ht, mon, khoa, nguon="Trợ lý", nguoi=None, tin_khach=None):
	"""Gửi thẻ các món trợ lý chọn (một cửa với nút Gửi món). Trả câu lỗi hoặc ""."""
	if not mon:
		return ""
	try:
		r = hop_thu.gui_the(ht, [m["ma"] for m in mon], "", nguon, nguoi, khoa, tin_khach)
	except frappe.ValidationError as e:
		frappe.db.rollback()
		return str(e)[:200]
	return r.get("loi") or ""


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


def ten_de_hoi(ten):
	"""THUẦN: tên trên kênh đem vào câu hỏi "anh hay chị <tên>". Khách tự đặt tên này nên chỉ giữ chữ cái, tối đa 40 ký tự;
	tên máy đặt tạm, tên công ty, tên nhóm thì bỏ."""
	from vagabond import ten_goi

	ten = ten_goi.sach_ten_kenh(ten)
	if not ten or ten_goi.la_ten_tam(ten) or ten_goi.la_ten_cong_ty(ten) or ten_goi.la_ten_nhom(ten):
		return ""
	ten = " ".join("".join(x if x.isalpha() else " " for x in ten).split())
	return ten if len(ten) <= 40 else ""


LUAT_HOI_XUNG = ('gọi khách theo cách khách tự xưng (anh hoặc chị). Chưa rõ mà khách chỉ mới chào thì hỏi đúng câu "Dạ em đang nói chuyện với '  # khong-hien-chu: lời dặn AI
	'anh hay chị%s ạ?". Khách đã hỏi việc cụ thể, hoặc đã được hỏi câu đó rồi, thì trả lời thẳng việc khách hỏi bằng câu không kèm cách gọi. '
	'Không gọi "quý khách", không bao giờ ghép chữ anh với chữ chị bằng dấu gạch chéo.')


def cach_goi(xung, ten=""):
	"""Câu dặn trợ lý cách gọi khách (v757, anh Việt 09/12: xưng anh/chị, không gọi "mình")."""
	if xung in ("anh", "chị"):
		return 'gọi khách là "%s".' % xung
	# v930 (anh Việt 21/12/2026): không bao giờ gọi khách là "anh/chị". 02/01/2027 20:28 anh Việt: trong chat phải xưng đúng
	# anh, chị, không gọi "quý khách"; chưa rõ thì hỏi kèm tên khách.
	ten = ten_de_hoi(ten)
	return LUAT_HOI_XUNG % (" " + ten if ten else "")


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
	from vagabond import tin_tu_dong_thuan

	chu = tin_tu_dong_thuan.sang_nay(tin_tu_dong.soan("hen", ht, {}, k), bay_gio.strftime("%H:%M"), c.get("gio_tu") or t.GIO_LAM_MAC_DINH[0])
	return _tu_gui(ht, chu, khoa)


@frappe.whitelist(methods=["POST"])
def soan_lai(ht=None):
	"""Nút Soạn lại trên màn Hội thoại: bỏ câu đang chờ, soạn câu mới."""
	hop_thu._kiem(ht)
	if chat_rieng.chu_cua(ht) is not None:
		frappe.throw("Trợ lý không đọc chat riêng nên không soạn được câu trả lời.")
	for x in frappe.get_all(hop_thu.DT_TIN, filters={"hoi_thoai": ht, "trang_thai": "Chờ duyệt"}, pluck="name"):
		frappe.db.set_value(hop_thu.DT_TIN, x, "trang_thai", "Đã bỏ")
	hop_thu._tinh_du_thao(ht)
	frappe.db.commit()
	frappe.enqueue("vagabond.hop_thu_tro_ly.soan", queue="short", ht=ht, ep=1, enqueue_after_commit=True,
		job_id="hop_thu_soan_" + ht, deduplicate=True)
	return {"ok": 1}
