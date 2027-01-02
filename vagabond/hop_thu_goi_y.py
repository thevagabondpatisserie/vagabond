# -*- coding: utf-8 -*-
"""v777 Gợi ý cho Sales và tự điền nháp đơn trong Chat tư vấn khách.

Anh Việt 10/12/2026 (ảnh duyệt 2/3, 3/3, prompt anh cùng Codex soạn):
  - Sau mỗi tin khách, trợ lý đọc hội thoại MỘT lượt: xếp loại chat, tóm tắt hai dòng,
    gợi ý việc Sales nên làm, và trích các ô phiếu đặt.
  - Chờ khách ngừng nhắn CHO_GIAY giây (tin rời gom một lượt); cron mỗi phút gom các hội
    thoại tới hẹn. Hai lượt quét chồng nhau, tin webhook lặp hay chạy lại việc nền chỉ đọc
    một lần (giành lượt dưới khoá hàng).
  - Hai công tắc ở Cài đặt trợ lý, mặc định TẮT: Gợi ý cho Sales (goi_y_bat) và Tự điền nháp
    đơn (tu_dien_bat, cần công tắc trước).
  - Máy KHÔNG ghi vào nháp đơn: kết quả nằm trên hội thoại (ô goi_y), thẻ Tạo đơn đang mở
    tự lấy và chỉ điền ô còn trống ngay trên máy Sales, rồi lưu như Sales gõ. Không tạo nháp,
    không đụng đơn đã lên, không gửi gì cho khách.
  - Dùng chung khoá, mô hình và trần lượt của Điền từ chat; lượt tự đọc chừa DE_DANH_TAY lượt
    mỗi ngày cho Sales bấm tay. Hết lượt hay trợ lý lỗi thì Sales vẫn làm tay như cũ.
"""

import json

import frappe
from frappe.utils import cint, get_datetime, now_datetime

from vagabond import chat_rieng
from vagabond import form_qc_ten as FQ
from vagabond import goi_y_sales_thuan as G
from vagabond import hop_thu_khach as hop_thu
from vagabond import hop_thu_thuan as t

CHO_GIAY = 20
TRAN_MOI_LUOT = 20  # hội thoại mỗi lượt quét; hội thoại hẹn sớm nhất đi trước, phần còn lại lượt sau
DE_DANH_TAY = 60
SO_TIN = 40
DAI_DOC = 1600
TT_TIN_BO = ["Chờ duyệt", "Đã bỏ", "Lỗi"]


def bat(c):
	return 1 if cint(c.get("goi_y_bat")) else 0


def tu_dien_bat(c):
	return 1 if bat(c) and cint(c.get("tu_dien_bat")) else 0


def hen(ht, bay_gio=None):
	"""Tin khách mới (gọi trong hop_thu_khach.ghi_tin): hẹn đọc lại sau CHO_GIAY giây. Tin tới
	tiếp thì dời hẹn, nên một tràng tin rời chỉ tốn một lượt đọc."""
	frappe.db.set_value(hop_thu.DT_HT, ht, "goi_y_cho", G.hen_doc(bay_gio or now_datetime(), CHO_GIAY),
		update_modified=False)


def quet():
	"""Cron mỗi phút: giành lượt các hội thoại tới hẹn rồi xếp việc nền đọc từng hội thoại."""
	if frappe.flags.get("vagabond_kiem_that"):
		return 0
	c = hop_thu.cd()
	if not bat(c):
		return 0
	ds = frappe.db.sql("""select name, goi_y_cho from `tab%s` where goi_y_cho is not null and goi_y_cho <= %%s
		order by goi_y_cho asc, name asc limit %%s""" % hop_thu.DT_HT, (now_datetime(), TRAN_MOI_LUOT))
	n = 0
	soan = cint(c.get("tro_ly_bat"))
	for ht, moc in ds:
		if not nhan_luot(ht, moc):
			continue
		frappe.enqueue("vagabond.hop_thu_goi_y.doc_mot", queue="short", ht=ht, job_id="hop_thu_goi_y_" + ht,
			deduplicate=True)
		if soan:
			# v923: trợ lý soạn câu trả lời cùng nhịp hẹn này (khách đã ngừng nhắn CHO_GIAY giây), một
			# lần cho cả tràng tin rời; hop_thu_khach.ghi_tin không xếp soạn ngay khi Gợi ý bật.
			frappe.enqueue("vagabond.hop_thu_tro_ly.soan", queue="short", ht=ht, job_id="hop_thu_soan_" + ht,
				deduplicate=True)
		n += 1
	return n


def nhan_luot(ht, moc):
	"""Giành lượt đọc dưới khoá hàng: hẹn còn đúng mốc đã thấy thì xoá hẹn và nhận. Lượt quét
	khác đã nhận, hay tin mới vừa dời hẹn, thì bỏ (lượt sau đọc)."""
	r = frappe.db.sql("select goi_y_cho from `tab%s` where name = %%s for update" % hop_thu.DT_HT, ht)
	if not r or r[0][0] is None or get_datetime(r[0][0]) != get_datetime(moc):
		frappe.db.commit()
		return False
	frappe.db.set_value(hop_thu.DT_HT, ht, "goi_y_cho", None, update_modified=False)
	frappe.db.commit()
	return True


def _moc_don(ht):
	"""Lúc đơn gần nhất của hội thoại lên (hay đang gửi); chưa có đơn thì None. Một nguồn:
	hop_thu_don.moc_don_cua."""
	from vagabond import hop_thu_don as D

	return D.moc_don_cua(ht)


def doc_mot(ht):
	"""Việc nền: trợ lý đọc một hội thoại, ghi kết quả lên hội thoại. Trả tên tin mốc hoặc ""."""
	from vagabond import hop_thu_don as D
	from vagabond import hop_thu_tro_ly
	from vagabond.lib import cfg, key

	if frappe.flags.get("vagabond_kiem_that"):
		return ""
	c = hop_thu.cd()
	if not bat(c) or not hop_thu.tro_ly_doc(ht):
		return ""
	cg = cfg()
	if not key(cg, "tro_ly_khoa"):
		_ghi_loi(ht, "chưa khai khoá trợ lý trong Cài đặt")
		return ""
	if not G.con_luot_tu_dong(D.so_dien_hom_nay(), D.TRAN_DIEN_NGAY, DE_DANH_TAY):
		_ghi_loi(ht, "hết lượt đọc tự động trong ngày (để dành cho nút Điền từ chat)")
		return ""
	tin = frappe.get_all(hop_thu.DT_TIN, filters={"hoi_thoai": ht, "chieu": ["!=", "Nội bộ"], "trang_thai": ["not in", TT_TIN_BO]},
		fields=["name", "chieu", "noi_dung", "luc", "ma_tin"], or_filters=FQ.LOC_KHONG_PHIEU, order_by="luc desc, creation desc", limit_page_length=SO_TIN)
	tin = [x for x in FQ.bo_phieu(reversed(tin)) if str(x.noi_dung or "").strip()]
	vao = [x for x in tin if x.chieu == "Vào"]
	if not vao:
		return ""
	moc_tin = vao[-1]
	if _da_doc(ht, moc_tin.name):
		# v874 (Codex #828): tin khách mới nhất đã có kết quả đọc (hẹn lặp, việc nền chạy lại) thì
		# không gọi AI lại cho cùng một hội thoại chưa đổi.
		return ""
	moc_don = _moc_don(ht)
	co_sau = moc_don is None or any(get_datetime(x.luc) > moc_don for x in vao)
	mau = [m["ten"] for m in hop_thu.cau_mau(c)]
	them = ("\nCÂU MẪU: %s\n" % "; ".join(mau)) if mau else "\n"
	bd = t.dau_luot([x.luc for x in tin])
	if bd:
		# v810 (#774): khách im hơn một ngày rồi nhắn lại là lượt mới; tóm tắt, loại chat, việc theo lượt
		# mới. Tin cũ vẫn đưa kèm để nhớ đơn đang dở (không cắt theo giờ).
		them += ("LƯỢT HIỆN TẠI bắt đầu từ tin lúc %s (khách im hơn %d giờ trước đó). Tóm tắt, loại chat và việc gợi ý "
			"CHỈ theo lượt hiện tại; tin trước đó chỉ để nhớ nếu khách nói tiếp chuyện cũ.\n") % (
			t.nhan_ngay(tin[bd].luc), t.GIO_IM_LUOT)
	ds_mon = D._mon_cho_ai()
	from vagabond import tra_banh

	co_san = tra_banh.mon_cho_ai()
	if co_san is not None:
		them += tra_banh.khoi_ai(co_san)
	from vagabond import cach_noi
	from vagabond import skill_tra_loi as SK
	from vagabond import tro_ly_tu_lieu as TL

	# v1335: cùng skill với câu trợ lý soạn sẵn, cùng công tắc.
	luat = t.LUAT_DIEN_DON + G.LUAT_GOI_Y_THEM + (SK.cho_goi_y(cach_noi.dang_dung()) if TL.bat(c) else "")
	D._dem_dien()
	try:
		chu = hop_thu_tro_ly._goi(cg, luat, D.hoi_dien(tin, ds_mon, them, moc_don), DAI_DOC, viec="goi_y_sales")
	except hop_thu_tro_ly.AiTamDung as e:
		# v872: AI tạm dừng (hết số dư, chạm trần): ghi lý do cho Sales, không thêm Error Log mỗi phút.
		_ghi_loi(ht, e.ngan[:200])
		return ""
	except Exception:
		frappe.log_error(title="Chat tư vấn khách: Gợi ý cho Sales chưa đọc được", message=frappe.get_traceback())
		_ghi_loi(ht, "gọi AI lỗi, quản trị xem Error Log")
		return ""
	# #716: ô nào cũng phải có căn cứ trong tin khách sau đơn trước, kiểm ở máy chủ.
	kq = D.loc_dien(D.xu_ly_dien(chu, ds_mon), tin, moc_don, ds_mon)
	gy = G.doc_goi_y(chu, {m.ma for m in ds_mon}, mau, t.so_tai_khoan_trong)
	ten_mon = {m.ma: m.ten or m.ma for m in ds_mon}
	luu = {
		"tin": moc_tin.name, "luc": str(moc_tin.luc), "loai": gy["loai"], "tom_tat": gy["tom_tat"], "viec": gy["viec"],
		"ten_mon": {ma: ten_mon.get(ma, ma) for v in gy["viec"] for ma in v.get("mon") or []},
		"dien": G.dien_sau_don(kq["dien"], co_sau),
		"goi_y_mon": kq["goi_y_mon"] if co_sau else [], "chua_khop": kq["chua_khop"] if co_sau else [],
		"lap_lai": kq["lap_lai"] if co_sau else 0,
	}
	return moc_tin.name if ghi(ht, luu) else ""


def _da_doc(ht, ten_tin):
	"""v874: kết quả đang lưu trên hội thoại đã đọc tới đúng tin khách này chưa."""
	return bool(ten_tin) and G.doc_luu(frappe.db.get_value(hop_thu.DT_HT, ht, "goi_y")).get("tin") == ten_tin


def _ghi_loi(ht, ly_do):
	"""v810: lượt đọc dừng sớm thì ghi lý do kèm tin khách mới nhất, màn hội thoại nói cho Sales."""
	frappe.db.set_value(hop_thu.DT_HT, ht, "goi_y_loi", json.dumps({"luc_tin": str(_tin_khach_cuoi(ht) or ""),
		"ly_do": ly_do}, ensure_ascii=False), update_modified=False)
	frappe.db.commit()


def ghi(ht, luu):
	"""Ghi kết quả dưới khoá hàng hội thoại. Kết quả của tin cũ hơn kết quả đang có (về muộn)
	thì bỏ. Loại chat Sales đã chọn tay thì giữ, chỉ lưu loại trợ lý đoán để hiện kèm."""
	r = frappe.db.sql("select goi_y, loai_chat_tay, loai_chat_luc from `tab%s` where name = %%s for update" % hop_thu.DT_HT, ht)
	if not r:
		frappe.db.commit()
		return False
	cu = G.doc_luu(r[0][0])
	if cu and not G.moi_hon(luu.get("luc"), cu.get("luc")):
		frappe.db.commit()
		return False
	cap = {"goi_y": json.dumps(luu, ensure_ascii=False, default=str)}
	if luu.get("loai") and not cint(r[0][1]) and G.moi_hon(luu.get("luc"), r[0][2]):
		cap.update({"loai_chat": luu["loai"], "loai_chat_luc": luu["luc"]})
	frappe.db.set_value(hop_thu.DT_HT, ht, cap, update_modified=False)
	frappe.db.commit()
	hop_thu.bao_man(ht)
	return True


def ghi_loai_tu_chu_de(ht, chu_de, luc):
	"""Trợ lý soạn câu (hop_thu_tro_ly.soan) đã đoán chủ đề cho tin khách: đổi sang loại chat
	theo ánh xạ rõ (goi_y_sales_thuan.LOAI_TU_CHU_DE), không tốn thêm lượt. Sales đã chọn tay
	hay đã có loại theo tin mới hơn thì giữ."""
	r = frappe.db.sql("select loai_chat_tay, loai_chat_luc from `tab%s` where name = %%s for update" % hop_thu.DT_HT, ht)
	if not r or cint(r[0][0]) or not G.moi_hon(luc, r[0][1]):
		return False
	frappe.db.set_value(hop_thu.DT_HT, ht, {"loai_chat": G.loai_tu_chu_de(chu_de), "loai_chat_luc": luc}, update_modified=False)
	return True


@frappe.whitelist(methods=["POST"])
def doi_loai(ht=None, loai=None):
	"""Sales chọn loại chat trên màn hội thoại. Chọn "" là trả về cho trợ lý tự xếp."""
	hop_thu._kiem(ht)
	loai = str(loai or "").strip()
	if loai and loai not in G.LOAI_CHAT:
		frappe.throw("Loại chat không hợp lệ.")
	r = frappe.db.sql("select goi_y from `tab%s` where name = %%s for update" % hop_thu.DT_HT, ht)
	if not r:
		frappe.throw("Không tìm thấy hội thoại.")
	if loai:
		cap = {"loai_chat": loai, "loai_chat_tay": 1}
	else:
		gy = G.doc_luu(r[0][0])
		# v1059: trợ lý đang tắt thì "Bỏ xếp loại" là bỏ thật, không quay về loại trợ lý đoán từ trước khi tắt.
		cap = {"loai_chat": (gy.get("loai") or "") if bat(hop_thu.cd()) else "", "loai_chat_tay": 0}
	frappe.db.set_value(hop_thu.DT_HT, ht, cap, update_modified=False)
	frappe.db.commit()
	return {"ok": 1, "loai": cap["loai_chat"], "tay": cap["loai_chat_tay"]}


def _nhap_du(ht):
	"""Nháp đơn đang soạn của hội thoại đã đủ ô để Tạo đơn chưa."""
	from vagabond import hop_thu_don as D

	n = frappe.get_all(D.DT, filters={"hoi_thoai": ht, "trang_thai": "Nháp"}, fields=["du_lieu"], order_by="modified desc",
		limit_page_length=1)
	if not n:
		return False
	try:
		p = json.loads(n[0].du_lieu or "{}") or {}
	except ValueError:
		return False
	return not t.o_thieu(p)


def _tin_khach_cuoi(ht):
	"""Lúc tin khách mới nhất mà trợ lý sẽ đọc (cùng bộ lọc doc_mot: tin Vào, không bỏ, có chữ, không phải phiếu form)."""
	r = frappe.db.sql("""select max(luc) from `tab%s` where hoi_thoai = %%s and chieu = 'Vào'
		and trang_thai not in %%s and trim(ifnull(noi_dung, '')) != '' and ifnull(ma_tin, '') not like %%s""" % hop_thu.DT_TIN, (ht, tuple(TT_TIN_BO), FQ.KENH + ":%"))
	return r[0][0] if r and r[0][0] else None


def cho_hoi_thoai(h):
	"""Phần Gợi ý cho Sales của màn hội thoại (hop_thu_khach.mo). h: dòng hội thoại đủ cột.
	v1149: khách xin huỷ đơn, gửi tài khoản nhận hoàn thì việc đó đứng đầu, máy thấy ngay không chờ trợ lý đọc."""
	ra = _cho_hoi_thoai(h)
	if not ra["bat"]:
		return ra
	from vagabond import huy_don

	try:
		may = huy_don.viec_goi_y(h["name"])
	except Exception:
		frappe.log_error(title="Gợi ý huỷ đơn", message=frappe.get_traceback())
		may = []
	from vagabond import tra_banh

	# v1227 (anh Việt 30/12/2026): khách hỏi bánh có sẵn thì tra Kiểm bánh, mở Gửi món tick sẵn.
	ten = G.doc_luu(h.get("goi_y")).get("ten_mon")
	ra["viec"] = (may + tra_banh.them_viec(h["name"], h.get("loai_chat") or "", ra["viec"], ten))[:G.TRAN_VIEC]
	return ra


def _cho_hoi_thoai(h):
	c = hop_thu.cd()
	gy = G.doc_luu(h.get("goi_y"))
	doc = not chat_rieng.la_rieng(h) and not hop_thu.t.may_im(h.get("kenh"))  # chat riêng, chat Sonneto, form quảng cáo: trợ lý không đọc
	ra = {"bat": bat(c) and doc, "tu_dien": tu_dien_bat(c) and doc, "loai": h.get("loai_chat") or "", "tay": cint(h.get("loai_chat_tay")),
		"loai_ai": gy.get("loai") or "", "loai_ds": [{"ma": x, "giai_thich": G.GIAI_THICH_LOAI[x], "mau": G.MAU_LOAI[x]} for x in G.LOAI_CHAT],
		"mau": G.MAU_LOAI.get(h.get("loai_chat") or "", "xm"), "tom_tat": "", "viec": [], "luc": "", "dang_doc": 0, "ly_do": ""}
	if not ra["bat"]:
		return ra
	# v810: khách đã nhắn mới hơn tin gợi ý đã đọc thì không hiện tóm tắt, việc của lượt cũ.
	an_cu, ra["ly_do"] = G.goi_y_cu(_tin_khach_cuoi(h["name"]), gy.get("luc"), now_datetime(), G.doc_luu(h.get("goi_y_loi")))
	if an_cu:
		ra["dang_doc"] = 0 if ra["ly_do"] else 1
		return ra
	if not gy:
		return ra
	moc_don = _moc_don(h["name"])
	sau_don = moc_don is None or get_datetime(gy.get("luc")) > moc_don
	viec = G.viec_cuoi(gy, gy.get("dien") if sau_don else {}, _nhap_du(h["name"]), bool(sau_don and gy.get("lap_lai")),
		h.get("loai_chat") or gy.get("loai") or "")
	for v in viec:
		if v["ma"] == "lap_lai":
			v["phu"] = "Khách muốn lấy như đơn trước: bấm để chép món, người nhận, địa chỉ của đơn trước vào Tạo đơn, kiểm lại từng ô viền xanh."
		v["chu"] = G.chu_nut(v, gy.get("ten_mon"))
		if v["ma"] == "gui_mon":
			v["tim"] = str((gy.get("ten_mon") or {}).get((v.get("mon") or [""])[0]) or "")[:60]
		if v["ma"] == "mo_tao_don":
			v["phu"] = "Khách đã nói đủ thông tin" + (": nháp đã điền sẵn, kiểm rồi bấm Tạo đơn." if ra["tu_dien"] else ": bấm Điền từ chat trong thẻ Tạo đơn.")
	ra.update({"tom_tat": gy.get("tom_tat") or "", "viec": viec, "luc": gy.get("luc") or "",
		# Lượt đọc đang hẹn (Sales bấm đọc lại): gợi ý sắp đổi.
		"dang_doc": G.dang_doc(get_datetime(h.get("goi_y_cho")) if h.get("goi_y_cho") else None, now_datetime(),
			_tin_khach_cuoi(h["name"]), gy.get("luc"))})
	return ra


def cho_tao_don(ht):
	"""Phần tự điền cho thẻ Tạo đơn: các ô trợ lý trích được theo tin mốc. Đơn đã lên SAU tin
	mốc thì không trả (không điền đơn cũ vào nháp mới)."""
	c = hop_thu.cd()
	ra = {"bat": tu_dien_bat(c) and hop_thu.tro_ly_doc(ht), "kq": None}
	if not ra["bat"]:
		return ra
	gy = G.doc_luu(frappe.db.get_value(hop_thu.DT_HT, ht, "goi_y"))
	if not gy.get("tin") or not (gy.get("dien") or gy.get("goi_y_mon")):
		return ra
	moc_don = _moc_don(ht)
	if moc_don is not None and get_datetime(gy.get("luc")) <= moc_don:
		return ra
	from vagabond import hop_thu_don as D

	ra["kq"] = {"tin": gy["tin"], "luc": gy.get("luc") or "", "dien": D.ten_kem_goi(ht, gy.get("dien") or {}), "goi_y_mon": gy.get("goi_y_mon") or [],
		"chua_khop": gy.get("chua_khop") or []}
	return ra


@frappe.whitelist()
def ai_cho(ht=None):
	"""Thẻ Tạo đơn đang mở hỏi lại mỗi 15 giây: trợ lý đã đọc thêm tin khách chưa."""
	hop_thu._kiem(ht)
	if not frappe.db.exists(hop_thu.DT_HT, ht):
		frappe.throw("Không tìm thấy hội thoại.")
	return cho_tao_don(ht)


@frappe.whitelist()
def don_truoc(ht=None):
	"""#716 nút "Dùng lại đơn trước": món (giá hôm nay, món thôi bán thì bỏ), người đặt, người nhận,
	địa chỉ của đơn gần nhất đã lên. KHÔNG có ngày, khung giờ, lời chúc. Màn hình chỉ điền ô còn
	trống, viền xanh để Sales kiểm; không lưu, không lên đơn."""
	from vagabond import hop_thu_don as D

	hop_thu._kiem(ht)
	if not frappe.db.exists(hop_thu.DT_HT, ht):
		frappe.throw("Không tìm thấy hội thoại.")
	r = frappe.get_all(D.DT, filters={"hoi_thoai": ht, "trang_thai": "Đã lên đơn"}, fields=["du_lieu", "ma_don"],
		order_by="gui_luc desc, creation desc", limit_page_length=1)
	if not r:
		frappe.throw("Hội thoại này chưa có đơn nào đã lên để dùng lại.")
	p = G.lay_lai_don(G.doc_luu(r[0].du_lieu))
	if p.get("mon"):
		D._them_gia(p)
		p["mon"] = [x for x in p["mon"] if x.get("gia")]
	return {"ma_don": r[0].ma_don or "", "dien": D.ten_kem_goi(ht, p)}
