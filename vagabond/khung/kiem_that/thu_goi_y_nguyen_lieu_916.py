"""v916 Luật lõi gợi ý công thức: ca tích hợp THẬT trên ERPNext (anh Việt 19/12/2026).

Tầng khung chốt chữ tắt và phép nhớ. Tầng này hỏi điều bản giả không trả lời được: câu
SQL của ung_vien_ma lọc theo cây Nhóm món thật (lft, rgt, nhóm con) có bỏ công cụ dụng cụ
không; bao bì chỉ ra khi xin; phiếu đã gửi trên bảng thật được máy nhớ, mã nhớ nhầm vào
công cụ bị lọc lại. Dữ liệu giả, mã thử ngẫu nhiên, điểm lưu của nen.py.
"""

import json
import unittest.mock as um
import uuid

import frappe

from vagabond import de_xuat_cong_thuc as dx
from vagabond import doc_so_cong_thuc as ds
from vagabond import ky_hieu_bep as kh
from vagabond.khung.kiem_that import nen
from vagabond.khung.kiem_that.nen import ca, dung, la
from vagabond.khung.kiem_that.thu_de_xuat_cong_thuc_656 import _uom


def _nhom(ten, cha=None, la_nhom=0):
	if not frappe.db.exists("Item Group", ten):
		g = frappe.get_doc({"doctype": "Item Group", "item_group_name": ten, "is_group": la_nhom,
			"parent_item_group": cha or frappe.db.get_value("Item Group", {"is_group": 1}, "name", order_by="lft asc")})
		g.insert(ignore_permissions=True)
		nen._DA_TAO.append(("Item Group", g.name))
	return ten


def _ma(ma, ten, nhom):
	it = frappe.new_doc("Item")
	it.item_code = ma
	it.item_name = ten
	it.item_group = nhom
	it.vgb_ly_do_ma_rieng = "Loại hàng khác hẳn"  # v992: tên thử của ca giống nhau
	it.stock_uom = "Gram"
	it.is_stock_item = 1
	it.flags.ignore_permissions = True
	from vagabond import ccdc_dung_ngay as cd
	if nhom in cd.NHOM_CCDC:
		# Mã mới nhóm công cụ tự tick "Đi 242"; công ty bench không có TK 242 nên hook dừng.
		# Ca này chỉ cần mã nằm trong nhóm công cụ, không ghi sổ: bỏ phần gán tài khoản.
		with um.patch.object(cd, "tk_theo_cong_ty", lambda nem=False: {}):
			it.insert(ignore_permissions=True)
	else:
		it.insert(ignore_permissions=True)
	nen._DA_TAO.append(("Item", it.name))
	return it.name


@ca("v916 luật lõi: gợi ý mã cho công thức chỉ lấy nguyên liệu, bán thành phẩm (cả nhóm con); công cụ không bao giờ; bao bì chỉ khi xin")
def _loc_nhom():
	_uom("Gram")
	tag = uuid.uuid4().hex[:5].upper()
	nl = _nhom("Nguyên vật liệu Thô", la_nhom=1)
	# Nhóm con dưới nhóm nguyên liệu: vẫn được nhận (lọc theo cây, không theo tên lá).
	la_nl = _nhom("KT916 Sữa kem " + tag, nl) if frappe.db.get_value("Item Group", nl, "is_group") else nl
	cc = _nhom("Công cụ Dụng cụ")
	bb = _nhom("Bao bì")
	w = _ma("KT916-WHIP-" + tag, "Whipping cream thử %s" % tag, la_nl)
	gel = _ma("KT916-GELA-" + tag, "Gel mass thử %s" % tag, la_nl)
	cay = _ma("KT916-CAY-" + tag, "Cây đánh trứng Whip Light thử %s" % tag, cc)
	tui = _ma("KT916-TUI-" + tag, "Túi đá gel thử %s" % tag, cc)
	hop = _ma("KT916-HOP-" + tag, "Hộp whipping thử %s" % tag, bb)

	ma = lambda ds_: [u["ma"] for u in ds_]
	# Câu SQL ngày mua chạy thật trên hoá đơn, phiếu nhập: mã vừa tạo chưa mua lần nào.
	la("mã mới chưa có lần mua", dx.ngay_mua_gan([w, gel, cay]), {})
	# Các phép dưới coi mã của ca vừa mua hôm nay, để mã đã mua sẵn trên bench không đẩy chúng ra.
	nay = frappe.utils.getdate()
	_moi = um.patch.object(dx, "ngay_mua_gan", lambda cac: {m: nay for m in cac if "KT916-" in m})
	_moi.start()
	r = ma(dx.ung_vien_ma("Whip"))
	dung("Whip ra whipping cream ở nhóm con nguyên liệu", w in r)
	dung("Whip không ra cây đánh trứng", cay not in r)
	dung("dòng công thức con không ra bao bì", hop not in r)
	dung("dòng thành phẩm xin bao bì thì có hộp", hop in ma(dx.ung_vien_ma("Whip", bao_bi=True)))
	dung("có bao bì vẫn không có công cụ", cay not in ma(dx.ung_vien_ma("Whip", bao_bi=True)))
	r = ma(dx.ung_vien_ma("Gel"))
	dung("Gel ra gel mass, không ra túi đá gel", gel in r and tui not in r)
	r = ma(dx.ung_vien_ma("túi đá gel"))
	dung("gõ thẳng tên công cụ cũng không ra", tui not in r)
	la("ma_trong_nhom bỏ mã công cụ, giữ nguyên liệu", sorted(ma(dx.ma_trong_nhom([cay, w, gel]))), sorted([w, gel]))
	_moi.stop()
	# Nguyên liệu không có lần mua nào gần đây thì không lên gợi ý khi có mã khác còn mua.
	with um.patch.object(dx, "ngay_mua_gan", lambda cac: {m: nay for m in cac if m == w}):
		r = ma(dx.ung_vien_ma("Gel mass thử %s" % tag))
		dung("gel mass chưa mua lần nào mà có mã khác còn mua (whipping cùng chữ thử): không gợi ý", gel not in r and w in r)

	# Bảng Ký hiệu viết tắt: hai phiếu đã gửi chọn whipping cho chữ "Wh <tag>", một phiếu cũ
	# chọn nhầm cây đánh trứng cho "Wh <tag> x": mã nhầm không vào bảng, không gợi ý lại.
	viet = "Wh %s" % tag
	co_san = set(frappe.get_all(kh.DT, pluck="name"))
	cac = []
	for i, m in enumerate((w, w, cay)):
		doc = frappe.new_doc(dx.DT)
		doc.loai = dx.LOAI_MOI
		doc.trang_thai = dx.TT_CHO
		doc.nguoi_de_xuat = frappe.session.user
		doc.ten_banh = "Bánh thử %s %d" % (tag, i)
		v = viet if i < 2 else viet + " x"
		doc.du_lieu = json.dumps({"sizes": [], "dong": [{"id": "s0", "ten": "Kem", "con": {"me": 0, "dong": [
			{"viet": v, "ten": "x", "ma": m, "sl": 10, "dvt": "Gram"}]}}]}, ensure_ascii=False)
		doc.flags.vgb_de_xuat_ct = True
		doc.insert(ignore_permissions=True)
		nen._DA_TAO.append((dx.DT, doc.name))
		cac.append(doc)
	for doc in cac:
		kh.ghi_nho(doc)
	kh.ghi_nho(cac[0])  # phiếu bị trả lại rồi gửi lần nữa: không đếm trùng
	ten_w = kh.ten_ban_ghi(kh.khoa(viet), w)
	la("máy nhớ: một dòng, 2 phiếu", frappe.db.get_value(kh.DT, ten_w, ["nguon", "so_phieu", "tat"]), (kh.NGUON_MAY, 2, 0))
	dung("mã công cụ không vào bảng", not frappe.db.exists(kh.DT, kh.ten_ban_ghi(kh.khoa(viet + " x"), cay)))
	with um.patch.object(dx, "ngay_mua_gan", lambda cac: {m: nay for m in cac if "KT916-" in m}):
		tim = ds._bo_nho()
		k = ds.khop_ma(viet, tim(viet))
		la("hai phiếu đã gửi cùng chọn whipping: lần sau tự khớp", k["ma"], w)
		r = tim(viet + " x")
		dung("mã công cụ không được gợi ý lại", cay not in ma(r))

	# Bếp tắt dòng máy nhớ thì máy thôi tự điền; bật lại thì điền lại.
	kh.doi_tat(1, name=ten_w)
	k = ds.khop_ma(viet, ds._bo_nho()(viet))
	dung("dòng đã tắt: không tự điền", k["ma"] != w or not k["ma"])
	kh.doi_tat(0, name=ten_w)
	# Bếp thêm chữ với tên đầy đủ, và chữ với mã: khớp luôn từ lần đầu.
	viet2, viet3 = "Kx%s" % tag, "Gm%s" % tag
	kh.them(viet2, ten_day="Gel mass thử %s" % tag)
	kh.them(viet3, ma=gel)
	kh.them(viet3, ma=gel)  # bấm hai lần: vẫn một dòng
	la("bấm Thêm hai lần vẫn một dòng", frappe.db.count(kh.DT, {"khoa": kh.khoa(viet3)}), 1)
	td = kh.tu_dien_site()
	la("Bếp thêm tên đầy đủ: cách tìm", kh.cach_cua(td, viet2), ["Gel mass thử %s" % tag])
	with um.patch.object(dx, "ngay_mua_gan", lambda cac: {m: nay for m in cac if "KT916-" in m}):
		k = ds.khop_ma(viet3, ds._bo_nho(td)(viet3))
		la("Bếp thêm mã: khớp luôn", k["ma"], gel)
	try:
		kh.them("Cay%s" % tag, ma=cay)
		dung("thêm ký hiệu trỏ mã công cụ bị chặn", False)
	except frappe.ValidationError:
		dung("thêm ký hiệu trỏ mã công cụ bị chặn", True)
	# Tắt một chữ có sẵn: máy thôi đổi Whip sang whipping cream.
	kh.doi_tat(1, khoa_san="whip")
	la("chữ có sẵn đã tắt", kh.cach_cua(kh.tu_dien_site(), "Whip"), ["Whip"])
	man = kh.danh_sach("tat")
	dung("màn: chip Đã tắt có chữ whip", any(x["khoa"] == "whip" for x in man["ds"]) and man["dem"]["tat"] >= 1)
	# Chỉ ghi các dòng chính ca này tạo (Codex #877 vòng 2): dòng có sẵn trên site sửa trong
	# ngày không vào danh sách dọn; điểm lưu của nen.py lùi phần ca đã sửa.
	for n in set(frappe.get_all(kh.DT, pluck="name")) - co_san:
		nen._DA_TAO.append((kh.DT, n))


@ca("v916 Codex #877 luật lõi ở mọi đường ghi: lưu, gửi phiếu và sửa công thức chặn mã công cụ; bao bì chỉ ở công thức bánh thành phẩm")
def _chan_moi_duong():
	from vagabond import cong_thuc as ct
	_uom("Gram")
	tag = uuid.uuid4().hex[:5].upper()
	nl = _nhom("Nguyên vật liệu Thô")
	btp = _nhom("Bán thành phẩm Bánh")
	cc = _nhom("Công cụ Dụng cụ")
	bb = _nhom("Bao bì")
	tp = _nhom("KT916 Bánh bán " + tag)
	sua = _ma("KT916-SUA-" + tag, "Sữa tươi thử %s" % tag, nl)
	cay = _ma("KT916-CAY2-" + tag, "Cây đánh trứng thử %s" % tag, cc)
	hop = _ma("KT916-HOP2-" + tag, "Hộp bánh thử %s" % tag, bb)
	kem = _ma("KT916-KEM-" + tag, "BTP Kem thử %s" % tag, btp)
	banh = _ma("KT916-BANH-" + tag, "Bánh thử %s" % tag, tp)

	def phieu(con, tp_ma=None):
		return {"sizes": [], "dong": [{"id": "a", "ma": tp_ma, "ten": "Hộp"} if tp_ma else
			{"id": "a", "ten": "Kem", "con": {"me": 100, "dong": [{"ma": m, "ten": m, "sl": 10, "dvt": "Gram"} for m in con]}}]}

	la("công thức con chỉ nguyên liệu: không lỗi", dx.kiem_nhom_phieu(dx.LOAI_MOI, phieu([sua])), [])
	dung("công thức con có công cụ: báo đúng tên", any("Cây đánh trứng" in c for c in dx.kiem_nhom_phieu(dx.LOAI_MOI, phieu([sua, cay]))))
	dung("công thức con có bao bì: báo", bool(dx.kiem_nhom_phieu(dx.LOAI_MOI, phieu([hop]))))
	la("thành phần bánh là bao bì: được", dx.kiem_nhom_phieu(dx.LOAI_MOI, phieu([], tp_ma=hop)), [])
	dung("thành phần bánh là công cụ: báo", bool(dx.kiem_nhom_phieu(dx.LOAI_MOI, phieu([], tp_ma=cay))))
	cap1 = {"sizes": [], "dong": [{"id": "a", "ma": hop, "ten": "Hộp", "dich": dx.CAP1}]}
	dung("bao bì vào ruột (cấp 1): báo", bool(dx.kiem_nhom_phieu(dx.LOAI_MOI, cap1)))
	cap1["dong"][0]["dich"] = dx.THANH_PHAM
	la("bao bì vào thành phẩm: được", dx.kiem_nhom_phieu(dx.LOAI_MOI, cap1), [])
	dung("điều chỉnh thêm công cụ: báo", bool(dx.kiem_nhom_phieu(dx.LOAI_DIEU_CHINH, {"sizes": [], "dong": [{"ma": cay}]})))

	# Đường lưu thật: phiếu có mã công cụ (quét mã vạch, app cũ) không lưu được, không sinh phiếu.
	truoc = frappe.db.count(dx.DT)
	try:
		dx.luu(ten_banh="Bánh thử %s" % tag, du_lieu=json.dumps(phieu([sua, cay])))
		dung("lưu phiếu có công cụ bị chặn", False)
	except frappe.ValidationError as e:
		dung("lưu phiếu có công cụ bị chặn, câu nói tên mã", "Cây đánh trứng" in str(e))
	la("không sinh phiếu", frappe.db.count(dx.DT), truoc)

	# Màn Công thức: món BTP không được thêm bao bì, món thành phẩm thì được; công cụ thì không bao giờ.
	dung("món BTP là món nguyên liệu, bán thành phẩm", not dx.la_mon_thanh_pham(kem))
	dung("món bán là thành phẩm", dx.la_mon_thanh_pham(banh))
	for mon, ma_, chan in ((kem, hop, True), (kem, cay, True), (banh, cay, True), (banh, hop, False), (kem, sua, False)):
		try:
			ct._chan_nhom(mon, [ma_])
			bi = False
		except frappe.ValidationError:
			bi = True
		la("sửa công thức %s thêm %s" % (mon, ma_), bi, chan)
	try:
		ct.tao_moi(kem, 100, dong=json.dumps([{"ma": hop, "sl": 1}]))
		dung("tạo công thức BTP có bao bì bị chặn", False)
	except frappe.ValidationError:
		dung("tạo công thức BTP có bao bì bị chặn", True)
	la("không sinh công thức nháp", frappe.db.count("BOM", {"item": kem}), 0)
