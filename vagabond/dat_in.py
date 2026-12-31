# -*- coding: utf-8 -*-
"""Đặt in: báo giá nhà in, Thu mua duyệt giá, in lại mẫu cũ (anh Việt 29/12/2026).

Vì sao có tệp này
-----------------
Tệp in và báo giá đi qua đi lại trên Zalo: thiết kế duyệt xong là in luôn, giá cao thì Thu mua
không kịp đổi nhà in, lần sau in lại không ai nhớ mẫu nào, giá bao nhiêu. Phần này nối tiếp brief
Bao bì, In ấn ĐÃ DUYỆT, ngay trên màn của brief, không có màn riêng:

  Chờ báo giá -> Chờ duyệt giá -> Đã duyệt giá -> Đã đặt in
       ^              |                |
       +- Chưa đồng ý +--- Đổi giá ----+          (Không in: đóng lại, có lý do)
  Đổi file, kích thước (v1304): từ ba bước đầu quay về Cần sửa của brief, duyệt lại mẫu rồi báo giá lại. Link đã gửi
  nhà in giữ nguyên, trong lúc sửa trang chỉ báo đang cập nhật.

  - Người làm brief, người giao hoặc Thu mua gửi nhà in một link xem file, quy cách (trang_nha_in.py); nhà in
    điền giá ngay trên link, hoặc ba người trên ghi báo giá tay. Một việc in có nhiều báo giá của nhiều nhà.
  - Chỉ Thu mua (quyen_phan_he.VAI_LAM_THU_MUA) hoặc giám đốc duyệt giá. Designer không có nút này.
  - Phần này KHÔNG ghi sổ, không lập đơn mua, không chi tiền. Đơn mua vẫn do Thu mua lưu ở màn Soạn
    đơn từ báo giá (bao_gia_mua.luu), tiền vẫn đi Hồ sơ thanh toán. Ở đây chỉ nối mã đơn và cho xem
    hoá đơn đã về, lệch giá đã duyệt bao nhiêu.
  - In lại: chép brief cũ cùng tệp đã duyệt, vào thẳng bước báo giá.

Chờ duyệt giá thì hệ thống soát từng báo giá với giá cũ và nhà khác, soạn sẵn mức nên thương lượng (soat_gia_in.py, anh
Việt 31/12/2026). Chỉ nhắc, không chặn duyệt.

Phần THUẦN đứng trước vạch, phần chạm hệ đứng sau. Trạng thái brief (brief_thiet_ke) giữ nguyên Đã duyệt.
"""

import frappe

IN_BG, IN_DG, IN_OK, IN_XONG, IN_THOI = "Chờ báo giá", "Chờ duyệt giá", "Đã duyệt giá", "Đã đặt in", "Không in"
IN_TT = (IN_BG, IN_DG, IN_OK, IN_XONG, IN_THOI)
IN_MO = (IN_BG, IN_DG, IN_OK)

BG_CHO, BG_DUYET, BG_CHE, BG_KHONG, BG_THAY = "Chờ duyệt", "Đã duyệt", "Chưa đồng ý", "Không chọn", "Đã thay"

TIEM, KHACH, TANG = "Tiệm dùng", "In cho đơn khách", "In để tặng"
DUNG_CHO = (TIEM, TANG, KHACH)
# TANG (31/12/2026): đơn mua dùng mã chung ghi thẳng chi phí 6418, không nhập kho (in_tang.py).
# Nhóm mã của đồ in: chỉ tìm mặt hàng gần giống, gợi ý mã ở đây. Tìm cả danh mục thì "decal" ra muỗng, cây cạo bột.
NHOM_HANG_IN = ("Bao bì", "Văn phòng phẩm")

TOI_DA_GIA = 12
TIEN_TOI_DA = 10 ** 11


def la_in(d):
	"""THUẦN: brief này có bước đặt in không: Bao bì, In ấn đã duyệt thiết kế."""
	from vagabond import brief_thiet_ke as b
	return d.get("loai") in b.LOAI_IN and d.get("trang_thai") == b.TT_XONG


def buoc(d):
	"""THUẦN: bước in đang đứng. Rỗng là không có bước in. Brief duyệt trước bản này chưa ghi bước thì là Chờ báo giá."""
	return (d.get("in_tt") or IN_BG) if la_in(d) else ""


def dang_sua_mau(d):
	"""THUẦN: brief in đã từng duyệt mẫu, đang quay lại sửa file hay kích thước (sua_mau)."""
	from vagabond import brief_thiet_ke as b
	return bool(d.get("loai") in b.LOAI_IN and d.get("in_tt") and d.get("trang_thai") in b.TT_MO)


def het_mau_cu(bao_gia, ly_do):
	"""THUẦN: đổi mẫu thì mọi báo giá đang có, kể cả Không chọn, Chưa đồng ý, là của quy cách cũ: không được làm mốc so cho mẫu mới."""
	for x in bao_gia:
		if x.trang_thai != BG_THAY:
			x.ly_do = "; ".join(s for s in ("%s: %s" % (x.trang_thai, x.ly_do) if x.ly_do else "", "Mẫu đã đổi: %s" % ly_do) if s)[:500]
			x.trang_thai = BG_THAY


def giu(tt):
	"""THUẦN: việc in đang ở tay ai."""
	return {IN_BG: "Designer", IN_DG: "Thu mua", IN_OK: "Designer"}.get(tt, "")


def quyen(d, user, soan, tm, gd):
	"""THUẦN: người này làm được gì ở bước in. Một nguồn cho nút trên màn và cổng máy chủ."""
	tt, lam = buoc(d), d.get("nguoi_lam") == user
	trong = bool(soan or tm or gd or lam)
	return {
		"them_gia": bool(trong and tt in (IN_BG, IN_DG)),
		"duyet_gia": bool(tt == IN_DG and (tm or gd)),
		"doi_gia": bool(trong and tt == IN_OK),
		"sua_mau": bool(trong and tt in IN_MO),
		"da_dat": bool(trong and tt == IN_OK),
		"don_mua": bool((tm or gd) and tt in (IN_OK, IN_XONG) and not d.get("don_mua")),
		"khong_in": bool((soan or tm or gd) and tt in IN_MO),
		"in_lai": bool(trong and tt in (IN_XONG, IN_THOI)),
	}


def _so(v, tran):
	"""THUẦN: số dương từ ô gõ hay từ bản máy đọc. Trống, sai, quá trần thì None."""
	from vagabond.bao_gia_mua import so_vn
	n = so_vn(v)
	return n if n is not None and 0 < n <= tran else None


def chuan_gia(d):
	"""THUẦN: (báo giá sạch, câu còn thiếu). tong là số phải trả, đã gồm thuế."""
	from vagabond.brief_thiet_ke import ngay
	d = d if isinstance(d, dict) else {}
	co_sl = str(d.get("so_luong") if d.get("so_luong") is not None else "").strip() not in ("", "0")
	n = ngay(d.get("ngay_giao"))
	ra = {"nha_in": str(d.get("nha_in") or "").strip() or None, "ten_nha_in": " ".join(str(d.get("ten_nha_in") or "").split())[:140],
		"so_luong": _so(d.get("so_luong"), 10 ** 8) or 0, "tong": _so(d.get("tong"), TIEN_TOI_DA) or 0,
		"ngay_giao": n.isoformat() if n else None, "ghi_chu": str(d.get("ghi_chu") or "").strip()[:500]}
	if not (ra["nha_in"] or ra["ten_nha_in"]):
		return ra, "Chọn nhà in hoặc ghi tên nhà in."
	if not ra["tong"]:
		return ra, "Ghi tổng tiền phải trả, đã gồm thuế."
	if co_sl and not ra["so_luong"]:
		return ra, "Số lượng in không đọc được. Ghi lại bằng số, ví dụ 1.000."
	return ra, ""


def don_gia(tong, so_luong):
	"""THUẦN: giá một cái đã gồm thuế; không ghi số lượng thì 0."""
	tong, so_luong = float(tong or 0), float(so_luong or 0)
	return round(tong / so_luong, 2) if tong > 0 and so_luong > 0 else 0


def so_lan_truoc(gia, cu):
	"""THUẦN: phần trăm đơn giá mới so với lần trước, None khi thiếu một trong hai số."""
	gia, cu = float(gia or 0), float(cu or 0)
	return round((gia - cu) / cu * 100, 1) if gia > 0 and cu > 0 else None


def phan_tram(muc):
	"""THUẦN: "8%" -> 8. Không chịu thuế, chưa chọn, mỗi món một mức thì None."""
	s = str(muc or "").strip()
	if "KCT" in s:
		return 0
	try:
		return float(s[:-1]) if s.endswith("%") else None
	except ValueError:
		return None


def gon_doc(kq):
	"""THUẦN: bản bao_gia_mua.soan đọc từ tờ báo giá, rút còn các ô của một báo giá in. Chỗ máy tự tính
	hay không chắc thì nằm trong nhac để người kiểm."""
	kq = kq or {}
	mon, nhac = kq.get("mon") or [], []
	tong = _so(kq.get("tong_doc"), TIEN_TOI_DA) or 0
	if not tong and mon:
		cong = sum(float(m.get("sl") or 0) * float(m.get("gia") or 0) for m in mon)
		pt = 0 if kq.get("gom") else phan_tram(kq.get("thue"))
		tong = round(cong * (1 + (pt or 0) / 100.0))
		nhac.append("Báo giá không ghi tổng phải trả, hệ thống cộng từ các dòng%s. Kiểm lại số này." % (
			", chưa có thuế" if pt is None else ""))
	if len(mon) > 1:
		nhac.append("Báo giá có %d dòng. Nếu là nhiều mức số lượng để chọn thì sửa lại số lượng và tổng tiền theo mức định in." % len(mon))
	if not kq.get("ncc") and kq.get("ncc_viet"):
		nhac.append("Nhà in này chưa có trong danh mục nhà cung cấp.")
	return {"nha_in": kq.get("ncc") or "", "ten_nha_in": kq.get("ten_ncc") or kq.get("ncc_viet") or "",
		"so_luong": (mon[0].get("sl") or 0) if len(mon) == 1 else 0, "tong": tong, "ngay_giao": kq.get("ngay_can") or "",
		"ma_hang": (mon[0].get("ma") or "") if len(mon) == 1 else "",
		"dong": [{"ten": m.get("viet") or "", "sl": m.get("sl") or 0, "gia": m.get("gia") or 0} for m in mon[:12]], "nhac": nhac}


def ban_soan(r, ten, hang, chon, ncc, thue_chon, ly_do, hom_nay, mac_dinh):
	"""THUẦN: báo giá đã duyệt thành bản soạn đơn mua cùng khuôn với bao_gia_mua.soan, không cần đọc lại tờ giấy.

	r: {so_luong, tong, ngay_giao}, tong đã gồm thuế nên đơn giá cũng đã gồm (gom=1). hang: mặt hàng đã nối (ma, ten, dvt, dvts,
	nhac_dvt) hoặc {}. ncc: {ma, ten, viet, chon}. Ngày giao trống hay đã qua thì dùng mac_dinh."""
	sl, tong = float(r.get("so_luong") or 0), float(r.get("tong") or 0)
	giao = str(r.get("ngay_giao") or "")
	mon = {"viet": ten, "dvt_viet": "cái", "sl": sl or 1, "gia": round(tong / (sl or 1), 4), "thue": "", "ma": "", "ten": "", "dvt": "", "dvts": [],
		"chon": chon, "nhac": [] if sl else ["Báo giá không ghi số lượng: đang để 1 cái, đơn giá là cả tổng tiền. Biết số lượng thì sửa cả hai ô."]}
	return {"ncc": ncc["ma"], "ten_ncc": ncc["ten"], "ncc_viet": ncc["viet"], "mst_viet": "", "ncc_chon": ncc["chon"], "so": "", "ngay": "",
		"ngay_can": giao if giao >= str(hom_nay) else str(mac_dinh), "mon": [dict(mon, **(hang or {}))], "thue": thue_chon, "gom": 1, "thue_ly_do": ly_do,
		"thue_chac": 0 if ly_do else 1, "tong_doc": tong, "khac": [], "qua_nhieu": 0}


def khop_hoa_don(ds, tong):
	"""THUẦN: tờ hoá đơn không có đơn mua mà tổng đúng bằng giá đã duyệt (lệch tới 1 đ là làm tròn).
	Hai tờ cùng số tiền thì không đoán, trả rỗng."""
	trung = [r for r in ds or [] if abs(float(r.get("tong") or 0) - float(tong or 0)) <= 1]
	return trung if len(trung) == 1 else []


# ==================================================================== PHẦN CHẠM HỆ


def _b():
	from vagabond import brief_thiet_ke
	return brief_thiet_ke


def la_thu_mua(user=None, vai=None):
	"""Người làm việc mua hàng: một nguồn với Việc cần làm và Đơn mua hàng."""
	from vagabond.quyen_phan_he import VAI_LAM_THU_MUA
	return bool(VAI_LAM_THU_MUA & set(vai if vai is not None else frappe.get_roles(user or frappe.session.user)))


def quyen_cua(d, user=None, vai=None):
	user = user or frappe.session.user
	soan, _duyet, gd = _b()._bac(user, vai)
	return quyen(d, user, soan, la_thu_mua(user, vai), gd)


def don_mua(doc):
	"""Đơn mua đang dùng của việc in. Đơn đã huỷ mà sửa lại thì đi theo đơn sửa; huỷ hẳn hay xoá nháp thì rỗng."""
	don = doc.don_mua or ""
	for _i in range(10):
		if not don:
			return ""
		ds = frappe.db.get_value("Purchase Order", don, "docstatus")
		if ds in (0, 1):
			return don
		don = frappe.db.get_value("Purchase Order", {"amended_from": don}, "name") or ""
	return ""


def _d(doc):
	return dict(doc.as_dict(), don_mua=don_mua(doc))


def _kiem(doc, viec, cau):
	if not quyen_cua(_d(doc))[viec]:
		frappe.throw(cau, frappe.PermissionError)


def _mo(ma, ban_luu, viec, cau):
	"""(phiếu đã khoá, bản trả ngay hoặc None). Bản trên màn cũ hơn bản đang lưu thì trả bản mới, không ghi."""
	b = _b()
	doc = b._doc_khoa(ma)
	b._kiem(doc, "xem", "Brief này giao cho người khác nên không mở được.")
	if b._doi(doc, ban_luu):
		return doc, b._cho_man(doc, xung_dot=1)
	_kiem(doc, viec, cau)
	return doc, None


def nguoi_duyet_gia():
	"""Thu mua đang bật tài khoản, trừ giám đốc (giám đốc cũng mang vai mua hàng nhưng không bị nhắc từng việc in).
	Tiệm không còn Thu mua nào thì mới tới giám đốc."""
	from vagabond import giao_viec
	from vagabond.quyen_phan_he import VAI_LAM_THU_MUA
	tm, gd = giao_viec._nguoi_theo_vai(VAI_LAM_THU_MUA), set(_b()._nguoi_gd())
	return [u for u in tm if u not in gd] or sorted(gd)


def _tien(v):
	return "{:,.0f}".format(float(v or 0)).replace(",", ".") + " đ"


def _ten_nha(r):
	if not r:
		return ""
	return (frappe.db.get_value("Supplier", r.nha_in, "supplier_name") if r.nha_in else "") or r.ten_nha_in or r.nha_in or ""


def _bao(doc, viec, nguoi, them=""):
	"""Báo người tới lượt, link mở đúng brief: Designer và người giao qua thông báo app, Thu mua duyệt giá qua Zalo riêng. Việc in đã sang bước khác thì tin chờ gửi bị bỏ."""
	nguoi = [u for u in dict.fromkeys(nguoi or []) if u and u != frappe.session.user]
	if not nguoi:
		return
	from vagabond import kenh_zalo
	td = {"cho_gia": "Xin báo giá nhà in: %s", "xin": "Báo giá in chờ duyệt: %s", "duyet": "Đã duyệt giá, đặt in được: %s",
		"che": "Giá in chưa được đồng ý: %s", "thoi": "Không in nữa: %s"}[viec] % doc.ten
	chung = dict(link=_b()._link(doc.name), khoa="in:%s:%s:%s" % (viec, doc.name, doc.ban_luu), nguoi_giu=[nguoi],
		kiem="brief_con_mo", nguon="%s|in|%s" % (doc.name, doc.in_tt))
	if viec == "xin":
		kenh_zalo.bao("viec", "cong_no", td, [them] if them else [], ma_tin="tm_gia_in", **chung)
	else:
		kenh_zalo.bao("viec", "don_web", td, [them] if them else [], ma_tin="mkt_brief", chi_app=1, **chung)


def _dong_duyet(doc):
	return next((r for r in reversed(doc.bao_gia) if r.trang_thai == BG_DUYET), None)


def dau_nguon(doc, r):
	"""THUẦN: dấu của đúng báo giá đã duyệt và mẫu mà bản soạn đơn lấy số từ đó. Đổi giá, đổi nhà in hay đổi mẫu thì khác dấu."""
	import hashlib

	from vagabond import trang_nha_in_thuan
	o = [r.get("name"), r.get("nha_in"), r.get("ten_nha_in"), float(r.get("so_luong") or 0), float(r.get("tong") or 0), r.get("ngay_giao"), r.get("file_url"),
		doc.get("dung_cho"), trang_nha_in_thuan.dau_trang(doc)] if r else []
	return hashlib.sha256("\x1f".join(str(x or "") for x in o).encode()).hexdigest()[:16] if o else ""


def _kiem_nguon(doc, nguon):
	"""Bản soạn mở từ trước, giá hay mẫu đã đổi và duyệt lại trên máy khác: số trên màn là của báo giá cũ. Gọi SAU khi khoá việc in."""
	if str(nguon or "") != dau_nguon(doc.as_dict(), _dong_duyet(doc)):
		frappe.throw("Giá hoặc mẫu của việc in %s đã đổi sau khi mở bản soạn này. Đơn chưa lưu. Mở lại brief rồi bấm Soạn đơn mua để lấy số mới." % doc.ten)


def sau_duyet_thiet_ke(doc):
	"""brief_thiet_ke.duyet gọi ngay trước khi lưu: Bao bì, In ấn vừa duyệt xong thì mở bước báo giá."""
	if doc.loai in _b().LOAI_IN and not doc.in_tt:
		doc.in_tt = IN_BG


def sau_sua_yeu_cau(doc, kho_cu):
	"""brief_thiet_ke.sua gọi trước khi lưu: kích thước đổi thì mặt hàng đã nối để so giá không còn chắc đúng, Thu mua chọn lại."""
	if dang_sua_mau(doc.as_dict()) and _b().chu_kho(doc.as_dict()) != kho_cu:
		doc.ma_hang = None


def _goc(doc):
	return doc.get("mau_goc") or doc.name


def lich_su(doc):
	"""Mọi lần đã mua đúng mẫu này, mới nhất đứng đầu, đơn giá đều đã gồm thuế: việc in cùng mẫu đã duyệt giá và đơn mua
	của mã hàng đã chọn. Đơn mua soạn từ chính các việc in đó không đếm hai lần."""
	b = _b()
	ds = [{"nha_in": _ten_nha(r), "ma_nha": r.nha_in or "", "so_luong": float(r.so_luong or 0), "tong": float(r.tong or 0), "don_gia": don_gia(r.tong, r.so_luong),
		"ngay": str(b.ngay(r.luc) or ""), "brief": r.brief, "po": r.don_mua or ""} for r in frappe.db.sql("""select g.nha_in, g.ten_nha_in, g.so_luong, g.tong, b.gia_luc as luc, b.name as brief, b.don_mua, b.loai, b.co_khac, b.dai, b.rong, b.cao
		from `tabVagabond Brief Bao Gia` g join `tab%s` b on b.name = g.parent and g.parenttype = %%(dt)s
		where (b.name = %%(goc)s or b.mau_goc = %%(goc)s) and b.name != %%(ma)s and g.trang_thai = %%(ok)s
			and b.creation < %%(tao)s
		order by b.gia_luc desc""" % b.DT, {"dt": b.DT, "goc": _goc(doc), "ma": doc.name, "ok": BG_DUYET, "tao": doc.creation}, as_dict=True)
		# In lại rồi đổi kích thước thì giá của kích thước cũ không phải giá của mẫu này.
		if b.chu_kho(r) == b.chu_kho(doc.as_dict())]
	if doc.get("ma_hang"):
		bo = {doc.don_mua or ""} | {x["po"] for x in ds}
		ds += [x for x in _da_mua("i.item_code = %(ma)s and p.transaction_date <= %(ngay)s", {"ma": doc.ma_hang, "ngay": b.ngay(doc.gia_luc) or b._hom_nay()}) if x["don"] not in bo]
	return sorted(ds, key=lambda x: x["ngay"], reverse=True)


def _da_mua(dk, gt):
	"""Các dòng đơn mua đã xác nhận theo điều kiện, mới nhất đứng đầu. Tiền chia theo tỉ lệ tổng phải trả của đơn nên đã gồm thuế."""
	ra = []
	for p in frappe.db.sql("""select p.name, p.supplier, p.supplier_name, p.transaction_date, i.item_code, t.item_name, sum(i.stock_qty) as stock_qty, sum(i.amount) as amount, p.grand_total, p.total
		from `tabPurchase Order Item` i join `tabPurchase Order` p on p.name = i.parent join `tabItem` t on t.name = i.item_code
		where p.docstatus = 1 and """ + dk + """ group by p.name, i.item_code
		order by p.transaction_date desc, p.creation desc""", gt, as_dict=True):
		tong = float(p.amount or 0) * (float(p.grand_total or 0) / float(p.total) if float(p.total or 0) else 1)
		ra.append({"nha_in": p.supplier_name, "ma_nha": p.supplier, "so_luong": float(p.stock_qty or 0), "tong": round(tong), "don_gia": don_gia(tong, p.stock_qty),
			"ngay": str(p.transaction_date or ""), "don": p.name, "ma": p.item_code, "ten": p.item_name})
	return ra


def lan_truoc(doc, ls=None):
	"""Lần mua đúng mẫu này gần nhất."""
	return next(iter(lich_su(doc) if ls is None else ls), None)


def _gan_giong(doc):
	"""Hàng in, bao bì gần giống đã mua, mỗi mã hay mỗi mẫu lấy lần gần nhất. Chỉ để tham khảo khi mẫu chưa có giá cũ."""
	from vagabond import in_tang, soat_gia_in
	b, ds, thay = _b(), [], set()
	for x in _da_mua("t.item_group in %(nhom)s and t.disabled = 0 and t.is_purchase_item = 1 and t.name != %(tang)s", {"nhom": NHOM_HANG_IN, "tang": in_tang.MA}):
		if x["ma"] not in thay:
			thay.add(x["ma"])
			ds.append(x)
	for r in frappe.db.sql("""select b.name, b.mau_goc, b.ten, b.loai, b.co_khac, b.dai, b.rong, b.cao, b.gia_luc, g.nha_in, g.ten_nha_in, g.so_luong, g.tong
		from `tabVagabond Brief Bao Gia` g join `tab%s` b on b.name = g.parent and g.parenttype = %%s
		where g.trang_thai = %%s and b.name != %%s order by b.gia_luc desc""" % b.DT, (b.DT, BG_DUYET, doc.name), as_dict=True):
		if (r.mau_goc or r.name) not in thay:
			thay.add(r.mau_goc or r.name)
			ds.append({"ten": r.ten, "kho": b.chu_kho(r), "nha_in": _ten_nha(r), "so_luong": float(r.so_luong or 0), "tong": float(r.tong or 0), "don_gia": don_gia(r.tong, r.so_luong), "ngay": str(b.ngay(r.gia_luc) or ""), "ma": ""})
	return soat_gia_in.gan_giong(doc.ten, b.chu_kho(doc.as_dict()), [x for x in ds if x["don_gia"]])


def _soat(doc, ls=None):
	"""Soát mọi báo giá đang chờ duyệt: {mã dòng: kết quả soat_gia_in.soat}."""
	from vagabond import soat_gia_in
	b, ls = _b(), lich_su(doc) if ls is None else ls
	o = lambda r: {"nha_in": _ten_nha(r), "ma_nha": r.nha_in or "", "so_luong": float(r.so_luong or 0), "tong": float(r.tong or 0), "don_gia": don_gia(r.tong, r.so_luong), "ghi_chu": r.ghi_chu or "", "ngay_giao": str(r.ngay_giao or "")}
	# Giá theo mẫu cũ (Đã thay) khác quy cách nên không đem so.
	con = [r for r in doc.bao_gia if r.trang_thai != BG_THAY]
	yc = "%s ; %s" % (doc.chat_lieu or "", doc.co_khac or "")
	ra = {}
	for r in con:
		if r.trang_thai == BG_CHO:
			g = o(r)
			khac = [x for x in map(o, (y for y in con if y is not r)) if not soat_gia_in.cung_nha(x, g)]
			ra[r.name] = soat_gia_in.soat(g, ls, khac, yc, str(b.ngay(doc.han) or ""), str(b._hom_nay()))
	return ra


def _soat_cho_man(doc, ls):
	"""Phần soát giá trên màn của người duyệt giá. Hỏng thì ghi lỗi và báo chưa soát được, không cản việc duyệt."""
	try:
		return {"gia": _soat(doc, ls), "lich_su": ls[:8], "so_lan": len(ls), "gan_giong": [] if ls or doc.ma_hang else _gan_giong(doc)}
	except frappe.QueryDeadlockError:
		raise
	except Exception:
		frappe.log_error(title="Đặt in: soát báo giá", message=frappe.get_traceback())
		return {"loi": 1, "gia": {}, "lich_su": [], "so_lan": 0, "gan_giong": []}


def _tin_xin(doc, r, cau):
	"""Chữ trong tin báo Thu mua có báo giá mới, kèm điểm đáng nói nhất hệ thống soát được."""
	from vagabond import soat_gia_in
	try:
		nhac = soat_gia_in.cau_tin(_soat(doc).get(r.name) or {})
	except frappe.QueryDeadlockError:
		raise
	except Exception:
		frappe.log_error(title="Đặt in: soát báo giá", message=frappe.get_traceback())
		nhac = ""
	return cau + (". " + nhac if nhac else "")


def _hoa_don(doc, r, don):
	"""Hoá đơn mua đã về cho việc in này, CHỈ ĐỂ XEM. Có đơn mua thì theo đơn mua; không thì tờ của đúng nhà in,
	từ ngày duyệt giá, đúng số tiền đã duyệt và chưa thuộc đơn mua nào."""
	cot = "select distinct h.name, h.posting_date as ngay, h.grand_total as tong, h.docstatus as ds, h.outstanding_amount as con from `tabPurchase Invoice` h "
	if don:
		ds = frappe.db.sql(cot + """join `tabPurchase Invoice Item` i on i.parent = h.name
			where i.purchase_order = %s and h.docstatus < 2 and ifnull(h.is_return, 0) = 0 order by h.posting_date, h.name""", don, as_dict=True)
	elif r and r.nha_in and doc.gia_luc:
		ds = khop_hoa_don(frappe.db.sql(cot + """where h.supplier = %s and h.docstatus < 2 and ifnull(h.is_return, 0) = 0
			and h.posting_date >= %s and abs(h.grand_total - %s) <= 1
			and not exists (select 1 from `tabPurchase Invoice Item` i where i.parent = h.name and ifnull(i.purchase_order, '') != '')""",
			(r.nha_in, _b().ngay(doc.gia_luc), r.tong), as_dict=True), r.tong)
	else:
		ds = []
	return [{"ma": x.name, "ngay": str(x.ngay or ""), "tong": float(x.tong or 0),
		"tt": "Chờ ghi sổ" if not x.ds else "Đã trả đủ" if float(x.con or 0) <= 0 else "Chờ thanh toán"} for x in ds]


def cho_man(doc):
	"""Khối Đặt in của màn brief. None khi brief không có bước in. Hoá đơn mua chỉ người vào được Thu mua thấy."""
	from vagabond import trang_nha_in
	from vagabond.quyen_phan_he import duoc_thu_mua
	d = _d(doc)
	tt = buoc(d)
	if not tt:
		return None
	q, ls, r0 = quyen_cua(d), lich_su(doc), _dong_duyet(doc)
	cu = lan_truoc(doc, ls)
	ds = []
	for r in doc.bao_gia:
		dg = don_gia(r.tong, r.so_luong)
		ds.append({"ma": r.name, "nha_in": _ten_nha(r), "co_ma": int(bool(r.nha_in)), "so_luong": float(r.so_luong or 0), "tong": float(r.tong or 0),
			"don_gia": dg, "lech": so_lan_truoc(dg, (cu or {}).get("don_gia")), "ngay_giao": str(r.ngay_giao or ""), "ghi_chu": r.ghi_chu or "",
			"url": r.file_url or "", "ten_tep": r.ten_tep or "", "tt": r.trang_thai, "ly_do": r.ly_do or "", "nguoi": "Nhà in" if r.tu_link else _b()._ten(r.nguoi),
			"luc": str(r.luc or ""), "tu_link": int(r.tu_link or 0), "bo": int(q["them_gia"] and _bo_duoc(r))})
	don = d["don_mua"]
	hd = _hoa_don(doc, r0, don) if duoc_thu_mua() else []
	po = frappe.db.get_value("Purchase Order", don, ["docstatus", "grand_total"], as_dict=True) if don else None
	from vagabond import nen_dat
	return {"nen_dat": nen_dat.cau_cho_ma(doc.ma_hang) if q["in_lai"] else "", "tt": tt, "giu": giu(tt), "quyen": q, "soat": _soat_cho_man(doc, ls) if q["duyet_gia"] else None, "bao_gia": ds, "lan_truoc": cu, "ly_do": doc.in_ly_do or "", "ngay_giao": str(doc.ngay_giao_in or ""),
		"nguoi_duyet": _b()._ten(doc.gia_nguoi), "duyet_luc": str(doc.gia_luc or ""), "don_mua": don,
		"don_tt": {0: "Nháp", 1: "Đã xác nhận"}.get(po.docstatus, "") if po else "", "don_tong": float(po.grand_total or 0) if po else 0,
		"hoa_don": hd, "xem_mua": int(duoc_thu_mua()), "ma_hang": doc.ma_hang or "", "ten_hang": (frappe.db.get_value("Item", doc.ma_hang, "item_name") or "") if doc.ma_hang else "",
		"link": trang_nha_in.cho_man(doc), "link_loi": doc.link_loi or "", "doc_duoc": int(_doc_duoc(r0)), "mo_don": int(bool(q["duyet_gia"] or q["don_mua"]) and frappe.session.user in nguoi_duyet_gia()), "in_lai_tu": doc.in_lai_tu or ""}


# ---------------------------------------------------------------- đọc báo giá


def _doc_duoc(r):
	return bool(r and r.file_url and _b().duoi(r.ten_tep) in ("pdf", "jpg", "jpeg", "png", "webp"))


@frappe.whitelist(methods=["POST"])
def doc_gia(ma=None, tep=None):
	"""Đọc tờ báo giá vừa tải lên: dùng đúng máy đọc của Đơn mua hàng (bao_gia_mua). Chưa ghi gì vào brief."""
	from vagabond import bao_gia_mua as bg
	b = _b()
	if not ma or not frappe.db.exists(b.DT, ma):
		frappe.throw("Không thấy brief %s." % (ma or ""))
	_kiem(frappe.get_doc(b.DT, ma), "them_gia", "Việc in này không còn chờ báo giá.")
	f = _tep_moi(tep)
	luot = frappe.generate_hash(length=20)
	frappe.cache().set_value(bg._khoa_kq(luot), {"trang_thai": bg.AI_DANG, "nguoi": frappe.session.user}, expires_in_sec=bg.GIU_KET_QUA)
	frappe.enqueue("vagabond.bao_gia_mua.chay", queue="long", timeout=300, enqueue_after_commit=True, ma=luot, tep=[f.name], nguoi=frappe.session.user, in_an=1)
	return {"luot": luot}


@frappe.whitelist()
def ket_qua_doc(luot=None):
	"""Màn hỏi lượt đọc xong chưa. Chỉ người vừa tải tờ báo giá thấy."""
	from vagabond import bao_gia_mua as bg
	k = frappe.cache().get_value(bg._khoa_kq(str(luot or "")[:40]))
	if not k or k.get("nguoi") != frappe.session.user:
		return {"trang_thai": bg.AI_LOI, "loi": "Lượt đọc này đã hết hạn. Điền tay các ô bên dưới."}
	return {"trang_thai": k.get("trang_thai"), "loi": k.get("loi") or "", "kq": gon_doc(k.get("kq")) if k.get("trang_thai") == bg.AI_XONG else None}


def _tep_moi(ten):
	"""Tệp báo giá: chính người này vừa tải lên, riêng tư, chưa thuộc chứng từ nào (cùng luật với brief._gan_tep)."""
	b = _b()
	f = frappe.db.get_value("File", str(ten or ""), ["name", "file_name", "file_url", "owner", "is_private", "attached_to_name"], as_dict=True)
	if not f or f.owner != frappe.session.user or f.attached_to_name or not f.is_private:
		frappe.throw("Tệp báo giá chưa tải lên xong. Bỏ tệp rồi chọn lại.")
	if b.duoi(f.file_name) not in b.DUOI_NHAN:
		frappe.throw("Tệp %s không nhận được. Dùng ảnh hoặc PDF." % f.file_name)
	return f


# ---------------------------------------------------------------- các bước


@frappe.whitelist(methods=["POST"])
def them_gia(ma=None, ban_luu=None, du_lieu=None, tep=None):
	"""Ghi một báo giá và xin Thu mua duyệt. Thu mua tự ghi thì duyệt được ngay, không ai phải báo."""
	b = _b()
	doc, tra = _mo(ma, ban_luu, "them_gia", "Việc in này không còn chờ báo giá.")
	if tra:
		return tra
	tho = b._doc_json(du_lieu, {})
	d, loi = chuan_gia(tho)
	if loi:
		frappe.throw(loi)
	if len(doc.bao_gia) >= TOI_DA_GIA:
		frappe.throw("Một việc in tối đa %d báo giá." % TOI_DA_GIA)
	if d["nha_in"] and not frappe.db.exists("Supplier", {"name": d["nha_in"], "disabled": 0}):
		frappe.throw("Nhà in không có trong danh sách nhà cung cấp đang dùng.")
	if d["nha_in"]:
		d["ten_nha_in"] = ""
	if tep:
		f = _tep_moi(tep)
		frappe.db.set_value("File", f.name, {"attached_to_doctype": b.DT, "attached_to_name": doc.name}, update_modified=False)
		from vagabond import ten_ho_so
		ten_ho_so.dat_ten_em(f.name, "bao-gia")
		d.update(file_url=f.file_url, ten_tep=f.file_name)
	r = doc.append("bao_gia", dict(d, trang_thai=BG_CHO, nguoi=frappe.session.user, luc=b._bay_gio()))
	hang = str(tho.get("ma_hang") or "") if isinstance(tho, dict) else ""
	if hang and not doc.ma_hang and frappe.db.exists("Item", {"name": hang, "is_purchase_item": 1, "disabled": 0}):
		doc.ma_hang = hang
	doc.in_tt, doc.in_ly_do = IN_DG, ""
	b._luu(doc, "Báo giá in: %s, %s" % (_ten_nha(r), _tien(r.tong)))
	duyet = nguoi_duyet_gia()
	if frappe.session.user not in duyet:
		_bao(doc, "xin", duyet, _tin_xin(doc, r, "%s, %s" % (_ten_nha(r), _tien(r.tong))))
	return b._cho_man(doc)


def _bo_duoc(r):
	"""Báo giá chờ duyệt do chính mình ghi, hoặc của nhà in gửi qua link (gửi nhầm, gửi trùng)."""
	return r.trang_thai == BG_CHO and bool(r.tu_link or r.nguoi == frappe.session.user)


@frappe.whitelist(methods=["POST"])
def gui_nha_in(ma=None, ban_luu=None, chat_lieu=None, loi=None):
	"""Tạo hoặc gia hạn link gửi nhà in. chat_lieu, loi là đúng chữ nhà in sẽ thấy."""
	from vagabond import trang_nha_in
	b = _b()
	doc, tra = _mo(ma, ban_luu, "them_gia", "Việc in này không còn chờ báo giá.")
	if tra:
		return tra
	doc.chat_lieu, doc.link_loi = str(chat_lieu or "").strip()[:b.TRAN["chat_lieu"]], str(loi or "").strip()[:1000]
	if not doc.chat_lieu:
		frappe.throw("Ghi chất liệu, số lượng để nhà in báo giá.")
	trang_nha_in.tao(doc)
	b._luu(doc, "Tạo link gửi nhà in")
	return b._cho_man(doc)


@frappe.whitelist(methods=["POST"])
def tat_link(ma=None, ban_luu=None):
	"""Thu hồi link: nhà in mở lại không xem được nữa. Tắt được ở mọi bước, kể cả sau khi đã đặt in."""
	b = _b()
	doc = b._doc_khoa(ma)
	b._kiem(doc, "xem", "Brief này giao cho người khác nên không mở được.")
	if b._doi(doc, ban_luu):
		return b._cho_man(doc, xung_dot=1)
	doc.link_ma, doc.link_het = "", None
	b._luu(doc, "Tắt link gửi nhà in")
	return b._cho_man(doc)


def nhan_tu_link(doc, d):
	"""trang_nha_in.gui_gia gọi: brief đã khoá, dữ liệu đã chuẩn. Tên nhà in do người ngoài gõ nên không nối vào hồ sơ
	nhà cung cấp."""
	b = _b()
	r = doc.append("bao_gia", dict(d, nha_in=None, trang_thai=BG_CHO, nguoi=None, luc=b._bay_gio(), tu_link=1))
	doc.in_tt, doc.in_ly_do = IN_DG, ""
	b._luu(doc, "%s gửi báo giá qua link, %s" % (_ten_nha(r), _tien(r.tong)))
	_bao(doc, "xin", nguoi_duyet_gia(), _tin_xin(doc, r, "%s gửi qua link, %s" % (_ten_nha(r), _tien(r.tong))))


@frappe.whitelist(methods=["POST"])
def bo_gia(ma=None, ban_luu=None, dong=None):
	"""Người vừa ghi nhầm bỏ báo giá của mình khi chưa ai duyệt."""
	doc, tra = _mo(ma, ban_luu, "them_gia", "Giá đã duyệt nên không bỏ báo giá được.")
	if tra:
		return tra
	b = _b()
	bo = [r for r in doc.bao_gia if r.name == dong and _bo_duoc(r)]
	if not bo:
		frappe.throw("Chỉ bỏ được báo giá chờ duyệt do chính bạn ghi hoặc nhà in gửi qua link.")
	chu = "Bỏ báo giá %s, %s" % (_ten_nha(bo[0]), _tien(bo[0].tong))
	doc.set("bao_gia", [r for r in doc.bao_gia if r.name != dong])
	for i, r in enumerate(doc.bao_gia, 1):
		r.idx = i
	doc.in_tt = IN_DG if any(r.trang_thai == BG_CHO for r in doc.bao_gia) else IN_BG
	b._luu(doc, chu)
	return b._cho_man(doc)


@frappe.whitelist(methods=["POST"])
def duyet_gia(ma=None, ban_luu=None, dong=None):
	"""Thu mua chọn một báo giá: các báo giá còn lại thành Không chọn, người làm nhận tin đặt in được."""
	doc, tra = _mo(ma, ban_luu, "duyet_gia", "Chỉ Thu mua hoặc giám đốc duyệt giá in.")
	if tra:
		return tra
	b = _b()
	r = next((x for x in doc.bao_gia if x.name == dong and x.trang_thai == BG_CHO), None)
	if not r:
		frappe.throw("Báo giá này không còn chờ duyệt. Tải lại màn rồi chọn lại.")
	for x in doc.bao_gia:
		if x.trang_thai == BG_CHO:
			x.trang_thai = BG_DUYET if x is r else BG_KHONG
	if r.nha_in:
		doc.nha_in = r.nha_in
	doc.in_tt, doc.in_ly_do, doc.gia_nguoi, doc.gia_luc = IN_OK, "", frappe.session.user, b._bay_gio()
	b._luu(doc, "Duyệt giá in: %s, %s" % (_ten_nha(r), _tien(r.tong)))
	_bao(doc, "duyet", [doc.nguoi_lam, doc.nguoi_giao], "%s, %s" % (_ten_nha(r), _tien(r.tong)))
	return b._cho_man(doc)


@frappe.whitelist(methods=["POST"])
def chua_dong_y(ma=None, ban_luu=None, ly_do=None):
	"""Giá chưa được: mọi báo giá đang chờ bị trả lại kèm lý do, người làm hỏi lại hoặc hỏi nhà khác."""
	doc, tra = _mo(ma, ban_luu, "duyet_gia", "Chỉ Thu mua hoặc giám đốc xét giá in.")
	if tra:
		return tra
	b, ly_do = _b(), str(ly_do or "").strip()[:500]
	if not ly_do:
		frappe.throw("Ghi lý do, ví dụ: cao hơn lần trước, hỏi thêm nhà in khác.")
	for x in doc.bao_gia:
		if x.trang_thai == BG_CHO:
			x.trang_thai, x.ly_do = BG_CHE, ly_do
	doc.in_tt, doc.in_ly_do = IN_BG, ly_do
	b._luu(doc, "Chưa đồng ý giá in: %s" % ly_do)
	_bao(doc, "che", [doc.nguoi_lam, doc.nguoi_giao], ly_do[:200])
	return b._cho_man(doc)


@frappe.whitelist(methods=["POST"])
def gan_ma(ma=None, ban_luu=None, ma_hang=None):
	"""Thu mua xác nhận việc in này là mặt hàng đã từng mua để hệ thống so đúng giá cũ. ma_hang rỗng là bỏ nối."""
	doc, tra = _mo(ma, ban_luu, "duyet_gia", "Chỉ Thu mua hoặc giám đốc chọn mặt hàng để so giá.")
	if tra:
		return tra
	from vagabond import in_tang
	b, ma_hang = _b(), str(ma_hang or "").strip()
	if ma_hang == in_tang.MA or ma_hang and not frappe.db.exists("Item", {"name": ma_hang, "item_group": ["in", NHOM_HANG_IN], "is_purchase_item": 1, "disabled": 0}):
		frappe.throw("Mặt hàng này không còn dùng. Tải lại màn rồi chọn lại.")
	doc.ma_hang = ma_hang or None
	b._luu(doc, "So giá theo mặt hàng %s" % frappe.db.get_value("Item", ma_hang, "item_name") if ma_hang else "Bỏ so giá theo mặt hàng")
	return b._cho_man(doc)


@frappe.whitelist(methods=["POST"])
def doi_gia(ma=None, ban_luu=None, ly_do=None):
	"""Nhà in đổi giá, đổi số lượng sau khi đã duyệt: mở lại để xin duyệt giá mới."""
	doc, tra = _mo(ma, ban_luu, "doi_gia", "Việc in này không ở bước Đã duyệt giá.")
	if tra:
		return tra
	b, ly_do = _b(), str(ly_do or "").strip()[:500]
	if not ly_do:
		frappe.throw("Ghi vì sao đổi giá.")
	don = don_mua(doc)
	if don:
		frappe.throw("Đã có đơn mua %s theo giá này. Huỷ đơn đó trước rồi mới đổi giá." % don)
	for x in doc.bao_gia:
		if x.trang_thai == BG_DUYET:
			x.trang_thai, x.ly_do = BG_THAY, ly_do
	doc.in_tt, doc.in_ly_do, doc.gia_nguoi, doc.gia_luc, doc.don_mua = IN_BG, ly_do, None, None, None
	b._luu(doc, "Đổi giá in, xin duyệt lại: %s" % ly_do)
	return b._cho_man(doc)


@frappe.whitelist(methods=["POST"])
def sua_mau(ma=None, ban_luu=None, ly_do=None):
	"""Đổi file, kích thước khi chưa đặt in: brief về Cần sửa để sửa yêu cầu, nộp bản mới và duyệt lại mẫu. Báo giá theo
	mẫu cũ thôi dùng; mã link giữ nguyên để khỏi gửi lại nhà in."""
	doc, tra = _mo(ma, ban_luu, "sua_mau", "Việc in này đã đặt hoặc đã đóng. Bấm In lại mẫu này để in với file khác.")
	if tra:
		return tra
	b, ly_do = _b(), str(ly_do or "").strip()[:500]
	if not ly_do:
		frappe.throw("Ghi cần đổi gì, ví dụ: kích thước 20 x 12 cm.")
	don = don_mua(doc)
	if don:
		frappe.throw("Đã có đơn mua %s theo mẫu này. Huỷ đơn đó trước rồi mới đổi mẫu." % don)
	het_mau_cu(doc.bao_gia, ly_do)
	doc.in_tt, doc.in_ly_do = IN_BG, "Mẫu đã đổi: %s" % ly_do if doc.bao_gia else ""
	doc.gia_nguoi, doc.gia_luc, doc.don_mua, doc.ly_do_tra = None, None, None, ly_do
	b._luu(doc, "Đổi file, kích thước: %s" % ly_do, b.TT_SUA)
	b._bao(doc, "tra", [doc.nguoi_lam], ly_do[:200])
	return b._cho_man(doc)


@frappe.whitelist(methods=["POST"])
def da_dat(ma=None, ban_luu=None, ngay_giao=None):
	"""Đã gửi nhà in làm. Ngày giao để Kho, Marketing biết hàng về lúc nào."""
	doc, tra = _mo(ma, ban_luu, "da_dat", "Giá chưa được duyệt nên chưa đặt in được.")
	if tra:
		return tra
	b = _b()
	n = b.ngay(ngay_giao)
	doc.in_tt, doc.ngay_giao_in = IN_XONG, n
	b._luu(doc, "Đã đặt in%s" % (", hẹn giao %s" % n.strftime("%d/%m/%Y") if n else ""))
	return b._cho_man(doc)


@frappe.whitelist(methods=["POST"])
def khong_in(ma=None, ban_luu=None, ly_do=None):
	doc, tra = _mo(ma, ban_luu, "khong_in", "Việc in này đã đặt hoặc đã đóng.")
	if tra:
		return tra
	b, ly_do = _b(), str(ly_do or "").strip()[:500]
	if not ly_do:
		frappe.throw("Ghi lý do không in.")
	don = don_mua(doc)
	if don:
		frappe.throw("Đã có đơn mua %s cho việc in này. Huỷ đơn đó trước." % don)
	doc.in_tt, doc.in_ly_do = IN_THOI, ly_do
	b._luu(doc, "Không in nữa: %s" % ly_do)
	_bao(doc, "thoi", [doc.nguoi_lam], ly_do[:200])
	return b._cho_man(doc)


def _tep_goc(doc, url):
	goc = frappe.db.get_value("File", {"file_url": url, "attached_to_doctype": _b().DT, "attached_to_name": doc.name}, ["file_url", "content_hash"], as_dict=True)
	if not goc:
		frappe.throw("Tệp trong brief %s không còn trên hệ thống. Tải lại tệp rồi làm lại." % doc.ten)
	return goc


def _chep_tep(goc, ten, ma=None):
	"""Dòng File thứ hai trỏ cùng một tệp trên ổ đĩa: gắn vào brief ma, hoặc để treo cho màn khác nhận."""
	f = frappe.get_doc({"doctype": "File", "file_name": ten, "file_url": goc.file_url, "content_hash": goc.content_hash, "is_private": 1,
		"attached_to_doctype": _b().DT if ma else None, "attached_to_name": ma})
	f.flags.copy_from_existing_file = True
	return f.insert(ignore_permissions=True)


@frappe.whitelist(methods=["POST"])
def in_lai(ma=None, chat_lieu=None, han=None, khoa_tao=None, dung_cho=None, don_khach=None):
	"""In lại mẫu cũ: brief mới cùng yêu cầu, cùng tệp đã duyệt, vào thẳng bước báo giá. khoa_tao do màn sinh
	một lần: bấm hai lần hay mạng gửi lại vẫn một brief. Mẫu từng in cho đơn khách thì phải nói lần này in cho đơn nào,
	hay tiệm dùng: brief mới đã duyệt sẵn nên không sửa lại được."""
	b = _b()
	khoa_tao = str(khoa_tao or "").strip()[:60]
	if len(khoa_tao) < 8:
		frappe.throw("Màn này đã cũ. Tải lại app rồi bấm lại.")
	khoa_tao = "%s:%s" % (frappe.session.user, khoa_tao)
	cu = b._doc_khoa(ma)
	b._kiem(cu, "xem", "Brief này giao cho người khác nên không mở được.")
	# Đã khoá brief cũ: lượt bấm thứ hai đọc sau khoá nên thấy brief lượt đầu vừa tạo.
	co = frappe.db.sql("select name from `tab%s` where khoa_tao = %%s for update" % b.DT, khoa_tao)
	if co:
		return b._cho_man(frappe.get_doc(b.DT, co[0][0]), da_co=1)
	_kiem(cu, "in_lai", "Việc in này chưa xong. Đặt in hoặc đóng lại rồi mới in lại được.")
	n = b.ngay(han)
	if not n or n < b._hom_nay():
		frappe.throw("Chọn ngày cần có hàng, từ hôm nay.")
	cho, don = cu.dung_cho, ""
	if cu.dung_cho == KHACH:
		cho, don = str(dung_cho or ""), " ".join(str(don_khach or "").split())[:b.TRAN["don_khach"]]
		if cho not in DUNG_CHO:
			frappe.throw("Chọn lần này in cho ai: tiệm dùng, để tặng hay in cho đơn khách.")
		if cho == KHACH and not don:
			frappe.throw("Ghi đơn của khách lần này.")
		don = don if cho == KHACH else ""
	# Người làm cũ đã nghỉ: người bấm In lại tự xin báo giá.
	lam = cu.nguoi_lam if b._nguoi_chon([cu.nguoi_lam]) else frappe.session.user
	b._kiem_nguoi_lam(lam)
	giu_o = ("ten", "loai", "muc_dich", "chu_bat_buoc", "luu_y", "co", "dang_o", "dai", "rong", "cao", "co_khac", "nha_in",
		"ma_hang", "link_loi", "nguoi_duyet", "duyet_luc")
	doc = frappe.get_doc(dict({o: cu.get(o) for o in giu_o}, doctype=b.DT, trang_thai=b.TT_XONG, in_tt=IN_BG, nguoi_lam=lam, han=n, vong=1, ban_luu=1,
		chat_lieu=str(chat_lieu or "").strip()[:b.TRAN["chat_lieu"]], nguoi_giao=frappe.session.user, khoa_tao=khoa_tao, doi_luc=b._bay_gio(),
		in_lai_tu=cu.name, mau_goc=_goc(cu), dung_cho=cho, don_khach=don))
	if cu.dung_cho == KHACH:
		# Mục đích cũ tả đơn, tên khách của lần trước.
		doc.muc_dich = ""
	doc.flags.vgb_brief = True
	doc.insert(ignore_permissions=True)
	for t in cu.tep:
		if int(t.vong or 0) != int(cu.vong or 0):
			continue
		if t.file_url:
			# Dòng File thứ hai trỏ cùng một tệp: người làm mở được từ brief mới, ổ đĩa không nhân đôi.
			_chep_tep(_tep_goc(cu, t.file_url), t.ten_tep, doc.name)
		doc.append("tep", {"loai": "Bản nộp", "vong": 1, "ten_tep": t.ten_tep, "file_url": t.file_url, "link": t.link, "nguoi": t.nguoi, "luc": t.luc})
	b._luu(doc, "In lại từ %s, dùng bản đã duyệt" % cu.name)
	b._chia_se(doc)
	_bao(doc, "cho_gia", [doc.nguoi_lam], "In lại mẫu cũ, tệp đã có sẵn trong brief")
	return b._cho_man(doc)


# ---------------------------------------------------------------- nối đơn mua


def _thue_lan_truoc(ncc):
	"""Thuế suất của đơn đã xác nhận gần nhất với nhà này, và câu nói rõ lấy từ đâu. Chưa có đơn thì không đoán."""
	from vagabond import thue_don_mua as thue
	if not ncc:
		return thue.CHUA_CHON, ""
	cu = frappe.get_all("Purchase Order", filters={"supplier": ncc, "docstatus": 1, thue.O_CHON: ["in", list(thue.MUC) + [thue.KCT]]},
		fields=["transaction_date", "%s as chon" % thue.O_CHON], order_by="transaction_date desc, creation desc", limit_page_length=1)
	if cu:
		return cu[0].chon, "Theo đơn gần nhất với nhà này, ngày %s. Báo giá lần này khác thì đổi." % frappe.utils.formatdate(cu[0].transaction_date, "dd/MM/yyyy")
	if frappe.db.get_value("Supplier", ncc, "supplier_type") == "Individual":
		return thue.KCT, "Nhà cung cấp là cá nhân. Kiểm lại trước khi lưu."
	return thue.CHUA_CHON, "Chưa có đơn cũ với nhà này để theo. Giá duyệt đã gồm thuế, chọn thuế suất thì tổng tiền giữ nguyên."


def _ma_goi_y(doc):
	"""Mặt hàng in có tên gần giống việc này, kể cả mã chưa mua lần nào."""
	from vagabond import in_tang, soat_gia_in
	ds = [{"ma": x.name, "ten": x.item_name or x.name} for x in frappe.get_all("Item", filters={"item_group": ["in", NHOM_HANG_IN], "is_purchase_item": 1,
		"disabled": 0, "has_variants": 0, "name": ["!=", in_tang.MA]}, fields=["name", "item_name"], limit_page_length=0)]
	return [{"ma": x["ma"], "ten": x["ten"]} for x in soat_gia_in.gan_giong(doc.ten, _b().chu_kho(doc.as_dict()), ds, 4)]


@frappe.whitelist()
def soan_don(ma=None):
	"""Đơn mua soạn sẵn từ giá vừa duyệt (anh Việt 31/12/2026: duyệt giá xong lên đơn ngay, ít bấm nhất). Chỉ đọc, không ghi gì:
	số tiền, nhà in, ngày giao lấy từ báo giá đã duyệt nên không phải đọc lại tờ giấy. Lưu, xác nhận vẫn qua bao_gia_mua."""
	from vagabond import bao_gia_mua as bg, danh_muc, in_tang
	b = _b()
	if not ma or not frappe.db.exists(b.DT, ma):
		frappe.throw("Không thấy brief %s." % (ma or ""))
	doc = frappe.get_doc(b.DT, ma)
	_kiem(doc, "don_mua", "Việc in này chưa duyệt giá hoặc đã có đơn mua.")
	r = _dong_duyet(doc)
	if not r:
		frappe.throw("Việc in này không còn báo giá nào đã duyệt. Tải lại màn.")
	theo = {s.name: s for s in frappe.get_all("Supplier", filters={"disabled": 0}, fields=["name", "supplier_name", "tax_id"], limit_page_length=0)}
	k = {"ma": r.nha_in, "chon": []} if r.nha_in in theo else bg.khop_ncc(_ten_nha(r), "", list(theo.values()))
	ten = lambda x: theo[x].supplier_name or x  # noqa: E731
	ncc = {"ma": k["ma"], "ten": ten(k["ma"]) if k["ma"] else "", "viet": _ten_nha(r), "chon": [{"ncc": x, "ten": ten(x)} for x in k["chon"]]}
	hang, tang = {}, doc.dung_cho != KHACH and in_tang.dung_duoc()
	if doc.dung_cho == TANG and tang:
		hang = bg.mon_da_chon(in_tang.MA, "cái")
	elif doc.ma_hang and frappe.db.exists("Item", {"name": doc.ma_hang, "is_purchase_item": 1, "disabled": 0, "has_variants": 0}):
		hang = bg.mon_da_chon(doc.ma_hang, "cái")
	nay = b._hom_nay()
	d = ban_soan(r, doc.ten, hang, [] if hang else _ma_goi_y(doc), ncc, *_thue_lan_truoc(ncc["ma"]), nay, frappe.utils.add_days(nay, 7))
	return {"d": d, "tep": [{"url": r.file_url, "ten": r.ten_tep or "Báo giá"}] if r.file_url else [], "ten": doc.ten, "doc_duoc": int(_doc_duoc(r)),
		"tao_ma": int(danh_muc._duoc_tao()), "nhom": "Bao bì" if doc.loai == b.L_BAO_BI else "Văn phòng phẩm", "kho": b.chu_kho(doc.as_dict()),
		"tang": in_tang.MA if tang else "", "nguon": dau_nguon(doc.as_dict(), r)}


@frappe.whitelist(methods=["POST"])
def tep_soan_don(ma=None, nguon=None):
	"""Báo giá nhiều mặt hàng: bản sao tờ báo giá đã duyệt, chưa gắn vào đâu, để màn Soạn đơn từ báo giá đọc
	và giữ làm hồ sơ của đơn. Tờ gốc vẫn nằm trong brief."""
	from vagabond import tep_dinh_kem
	b = _b()
	doc = b._doc_khoa(ma)
	_kiem(doc, "don_mua", "Việc in này chưa duyệt giá hoặc đã có đơn mua.")
	_kiem_nguon(doc, nguon)
	r = _dong_duyet(doc)
	if not _doc_duoc(r):
		frappe.throw("Báo giá đã duyệt không kèm ảnh hay PDF. Mở Đơn mua hàng để lập đơn tay.")
	f = _chep_tep(_tep_goc(doc, r.file_url), tep_dinh_kem.ten_luu(r.ten_tep, "datin"))
	return {"tep": [{"url": f.file_url, "ten": r.ten_tep}]}


def don_da_co(ma, nguon=None):
	"""bao_gia_mua.luu gọi trước khi lập đơn: khoá việc in rồi mới đọc, bấm hai lần hay hai người cùng bấm thì lượt sau nhận
	đúng đơn của lượt trước. Chưa có đơn thì trả rỗng, người bấm phải được lập đơn cho việc in này, và bản soạn (nguon) phải lấy
	số từ đúng báo giá đang duyệt."""
	doc = _b()._doc_khoa(ma)
	don = don_mua(doc)
	if not don or not _dong_duyet(doc):
		_kiem(doc, "don_mua", "Việc in %s chưa duyệt giá. Mở lại brief để xem." % doc.ten)
	if not don:
		_kiem_nguon(doc, nguon)
	return don


def tep_cho_don(ma):
	"""Bản sao tờ báo giá đã duyệt cho hồ sơ của đơn, của người đang lưu. Báo giá không kèm tệp thì rỗng."""
	from vagabond import tep_dinh_kem
	doc = frappe.get_doc(_b().DT, ma)
	r = _dong_duyet(doc)
	if not r or not r.file_url:
		return []
	return [{"url": _chep_tep(_tep_goc(doc, r.file_url), tep_dinh_kem.ten_luu(r.ten_tep, "datin")).file_url, "loai": "bao-gia"}]


def cua_don(don):
	"""Việc in đứng sau các đơn mua này: [{ma, ten, cho, don_khach, muc_dich}], cho Thu mua, Kế toán biết in để làm gì. Đơn sửa lại
	(amended) thì lần về đơn gốc brief đang giữ."""
	ra, xem = [], [x for x in don or [] if x]
	for x in list(xem):
		for _i in range(10):
			x = frappe.db.get_value("Purchase Order", x, "amended_from")
			if not x:
				break
			xem.append(x)
	if not xem:
		return ra
	for r in frappe.get_all(_b().DT, filters={"don_mua": ["in", xem]}, fields=["name", "ten", "dung_cho", "don_khach", "muc_dich"], order_by="creation asc", limit_page_length=0):
		ra.append({"ma": r.name, "ten": r.ten or "", "cho": r.dung_cho or "", "don_khach": r.don_khach or "", "muc_dich": r.muc_dich or ""})
	return ra


def noi_don(ma, don):
	"""bao_gia_mua.luu gọi trong cùng lượt lưu đơn nháp soạn từ brief. Brief đã có đơn khác thì cả đơn lùi lại."""
	b = _b()
	doc = b._doc_khoa(ma)
	_kiem(doc, "don_mua", "Việc in %s đã có đơn mua hoặc chưa duyệt giá. Mở lại brief để xem." % doc.ten)
	doc.don_mua = don
	r, ncc = _dong_duyet(doc), frappe.db.get_value("Purchase Order", don, "supplier")
	if r and not r.nha_in:
		# Nhà in gửi giá qua link chỉ ghi tên: đơn đã chọn đúng hồ sơ thì nhớ lại, hoá đơn và giá lần sau mới khớp.
		r.nha_in = doc.nha_in = ncc
	from vagabond import in_tang
	hang = frappe.get_all("Purchase Order Item", filters={"parent": don, "parenttype": "Purchase Order"}, pluck="item_code", limit_page_length=0)
	if in_tang.tat_ca_khong_kho(hang):
		# Thu mua bấm Hàng để tặng ngay trên đơn: brief ghi theo để Kế toán đọc đúng.
		doc.dung_cho = TANG
	elif len(hang) == 1 and not doc.ma_hang:
		doc.ma_hang = hang[0]
	b._luu(doc, "Soạn đơn mua %s từ giá đã duyệt" % don)


# ---------------------------------------------------------------- Việc cần làm


def viec(nguoi, vai, them, cot, loc):
	"""Dòng Việc cần làm của bước in, brief_thiet_ke.viec gọi. them(r, nhóm, câu phụ, trạng thái)."""
	b = _b()
	loc = dict(loc, trang_thai=b.TT_XONG, loai=["in", b.LOAI_IN])
	nhom = {IN_BG: "Xin báo giá nhà in", IN_OK: "Đã duyệt giá, đặt in"}
	for r in frappe.get_all(b.DT, filters=dict(loc, nguoi_lam=nguoi, in_tt=["in", tuple(nhom)]), fields=cot + ["in_tt", "in_ly_do"], order_by="han asc", limit_page_length=0):
		them(r, nhom[r.in_tt], ("Chưa đồng ý giá: %s" % r.in_ly_do[:80]) if r.in_tt == IN_BG and r.in_ly_do else "%s giao" % b._ten(r.nguoi_giao), "cho_lam")
	if la_thu_mua(nguoi, vai) and nguoi in nguoi_duyet_gia():
		for r in frappe.get_all(b.DT, filters=dict(loc, in_tt=IN_DG), fields=cot, order_by="han asc", limit_page_length=0):
			them(r, "Giá in chờ duyệt", "%s làm" % b._ten(r.nguoi_lam), "cho_duyet")
