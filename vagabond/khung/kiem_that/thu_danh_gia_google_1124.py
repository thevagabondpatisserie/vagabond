"""v1127 bench: đánh giá Google trên cơ sở dữ liệu thật, trong điểm lưu.

Hỏi điều tầng khung không trả lời được: doctype thật (khoá unique, chặn sửa tay), câu SQL đếm và lọc thật,
đọc hai lần không trùng, lượt đọc không đè câu vừa gửi, dọn nội dung quá hạn, và luật giữ mã kết nối của
Frappe v16 khi lưu Cài đặt.

Mọi đánh giá là dữ liệu giả của hồ sơ giả riêng từng ca. Google, AI, chuông đều là bản giả. Không đọc, không
ghi Vagabond Settings thật, không quét toàn bảng: lượt báo, soạn, đếm chỉ nhận danh sách bản ghi của ca.
"""

from unittest.mock import patch

import frappe
from frappe.utils import add_to_date, now_datetime

from vagabond import danh_gia_google as D
from vagabond import danh_gia_google_thuan as T
from vagabond import mxh
from vagabond.khung.kiem_that.nen import _DA_TAO, ca, dung, la


def _hs():
	return {"ma": "accounts/1/locations/kt1124" + frappe.generate_hash(length=8), "ten_ngan": "Phố Mẫu " + frappe.generate_hash(length=5)}


def _z(phut):
	"""Giờ UTC cách bây giờ bấy nhiêu phút, đúng dạng Google trả (giờ máy chủ là giờ Việt Nam)."""
	return add_to_date(now_datetime(), minutes=phut, hours=-7).strftime("%Y-%m-%dT%H:%M:%SZ")


def _rv(hs, i, **k):
	return dict({"name": "%s/reviews/R%s" % (hs["ma"], i), "reviewer": {"displayName": "Khách Giả %s" % i}, "starRating": "FIVE", "comment": "Lời khen giả %s" % i,
		"createTime": _z(-60 - i), "updateTime": _z(-60 - i)}, **k)


def _cua(hs):
	ds = frappe.get_all(D.DT, filters={"dia_diem": hs["ma"]}, fields=["name", "ma_google", "trang_thai", "tra_loi", "noi_dung", "nhap", "nhap_boi", "da_bao"], limit_page_length=0)
	for d in ds:
		if (D.DT, d.name) not in _DA_TAO:
			_DA_TAO.append((D.DT, d.name))
	return {d.ma_google.rsplit("/", 1)[1]: d for d in ds}


def _khong(*a, **k):
	return None


def _google(ds, goi):
	"""Google giả: chia trang 50, PUT thì sửa đúng đánh giá đó."""
	def ham(pt, duong, tok, than=None, params=None, **k):
		goi.append((pt, duong))
		if duong.endswith("/reviews"):
			bd = int((params or {}).get("pageToken") or 0)
			sau = bd + params["pageSize"]
			return {"reviews": ds[bd:sau], "averageRating": 4.5, "totalReviewCount": len(ds), "nextPageToken": str(sau) if sau < len(ds) else ""}
		rv = [x for x in ds if duong.startswith(x["name"])]
		if not rv:
			raise mxh.LoiDang("Đánh giá này không còn trên Google.", ma=404)
		if pt == "PUT":
			rv[0]["reviewReply"] = {"comment": than["comment"], "updateTime": _z(0)}
			return rv[0]["reviewReply"]
		return rv[0]
	return ham


@ca("1124 đánh giá Google: đọc hơn một trang đủ hết, đọc lại không trùng, lượt nhanh dừng sớm, đã gỡ thì xoá nội dung")
def _():
	hs, goi = _hs(), []
	ds = [_rv(hs, i) for i in range(62)]
	with patch.object(frappe.db, "commit", _khong), patch.object(D, "_goi", _google(ds, goi)):
		la("điểm và tổng của Google", D._doc_ho_so("T", hs, True), (4.5, 62))
		la("đủ 62 dòng qua hai trang", (len(_cua(hs)), len(goi)), (62, 2))
		D._doc_ho_so("T", hs, True)
		la("đọc lại không trùng", len(_cua(hs)), 62)
		xep = []
		with patch.object(D, "da_noi", lambda: False), patch.object(frappe, "enqueue", lambda *x, **k: xep.append(x)):
			D.quet_nen()
		la("mất kết nối mà còn giữ lời khách thì vẫn xếp lượt dọn", (D._con_giu(), len(xep)), (True, 1))
		del goi[:]
		D._doc_ho_so("T", hs, False)
		la("lượt nhanh dừng ở trang không có gì mới", len(goi), 1)
		cu = _cua(hs)["R3"].name
		frappe.db.set_value(D.DT, cu, "doc_luc", add_to_date(now_datetime(), days=-T.NGAY_GO - 1), update_modified=False)
		D._don(now_datetime(), [hs["ma"]], moi_ho_so=False)
		c = _cua(hs)
		la("không còn trên Google: đánh dấu, xoá lời khách", (c["R3"].trang_thai, c["R3"].noi_dung or ""), (T.GO, ""))
		la("dòng khác giữ nguyên", c["R4"].noi_dung, "Lời khen giả 4")
		frappe.db.set_value(D.DT, c["R5"].name, "doc_luc", add_to_date(now_datetime(), days=-T.NGAY_GIU - 1), update_modified=False)
		D._don(now_datetime(), [hs["ma"]], moi_ho_so=False)
		la("quá hạn giữ: xoá lời khách", _cua(hs)["R5"].noi_dung or "", "")


@ca("1124 đánh giá Google: chỉ đánh giá mới 1 tới 3 sao rung chuông, một lần; soạn sẵn không đè câu đang gõ")
def _():
	hs, chuong = _hs(), []
	moc = str(add_to_date(now_datetime(), hours=-5))[:19]
	ds = [_rv(hs, 1, starRating="TWO"), _rv(hs, 2), _rv(hs, 3, starRating="ONE", createTime="2020-01-01T00:00:00Z", updateTime="2020-01-01T00:00:00Z"), _rv(hs, 4, comment="")]
	from vagabond import hop_thu_tro_ly, thong_bao

	with patch.object(frappe.db, "commit", _khong), patch.object(D, "_goi", _google(ds, [])), \
			patch.object(thong_bao, "bao_cho_vai", lambda *a, **k: chuong.append(a)), patch.object(hop_thu_tro_ly, "_goi", lambda *a, **k: "Trân trọng cảm ơn Quý khách."):
		D._doc_ho_so("T", hs, True)
		c = _cua(hs)
		chi = [x.name for x in c.values()]
		la("một chuông", (D._bao(moc, chi), len(chuong)), (1, 1))
		dung("mở thẳng đúng đánh giá", chuong[0][3] == "/bep/danh-gia-google?mo=" + c["R1"].name)
		la("lượt sau không rung lại", (D._bao(moc, chi), len(chuong)), (0, 1))
		frappe.db.set_value(D.DT, c["R2"].name, {"nhap": "Sales đang gõ", "nhap_boi": "Nhân Viên Giả"})
		la("soạn hai câu: một AI, một câu mẫu", D._soan_san(moc, chi), 2)
		c = _cua(hs)
		moi = "Trân trọng cảm ơn Quý khách. " + T.MOI_ZALO  # R1 chấm 2 sao
		la("AI", (c["R1"].nhap, c["R1"].nhap_boi), (moi, "AI"))
		la("chỉ chấm sao thì câu mẫu", c["R4"].nhap_boi, "Câu mẫu")
		D.luu_nhap(c["R1"].name, "")
		la("xoá trắng câu soạn sẵn thì mở lại vẫn trống, máy không soạn lại", (_cua(hs)["R1"].nhap or "", D._soan_san(moc, chi)), ("", 0))

		def ai(*a, **k):
			D.luu_nhap(c["R1"].name, "Gõ lúc AI chạy")
			return "Câu AI"
		with patch.object(hop_thu_tro_ly, "_goi", ai):
			kq = D.soan(c["R1"].name)
		la("AI xong muộn không đè câu vừa lưu", _cua(hs)["R1"].nhap, "Gõ lúc AI chạy")
		la("và nói rõ, trả đúng câu đang lưu chứ không trả câu AI", (kq.get("giu"), kq["dong"]["nhap"], "nhap" in kq), (1, "Gõ lúc AI chạy", False))
		la("không ai chen vào thì câu AI được lưu", (D.soan(c["R1"].name)["nhap"], _cua(hs)["R1"].nhap), (moi,) * 2)
		la("không đè, không soạn đánh giá cũ", (c["R2"].nhap, c["R3"].nhap or ""), ("Sales đang gõ", ""))
		D._ghi(T.ban_ghi(_rv(hs, 4, comment="Khách viết thêm lời giả"), hs), now_datetime())
		D._ghi(T.ban_ghi(_rv(hs, 2, comment="Khách sửa lời giả"), hs), now_datetime())
		c = _cua(hs)
		la("khách sửa lời: bỏ câu máy soạn cũ, giữ câu người gõ", (c["R4"].nhap or "", c["R2"].nhap), ("", "Sales đang gõ"))
		la("rồi soạn lại theo lời mới", (D._soan_san(moc, chi), _cua(hs)["R4"].nhap_boi), (1, "AI"))


@ca("1124 đánh giá Google: gửi một câu, lượt đọc trả bản cũ không đè, câu người khác không bị thay ngầm, nhật ký ghi người gửi")
def _():
	hs, goi = _hs(), []
	ds = [_rv(hs, 1), _rv(hs, 2, reviewReply={"comment": "Câu trả lời thẳng trên Google", "updateTime": _z(-30)})]
	with patch.object(frappe.db, "commit", _khong), patch.object(D, "_goi", _google(ds, goi)), patch.object(D, "_tok", lambda: "T"):
		D._doc_ho_so("T", hs, True)
		c = _cua(hs)
		luc = now_datetime()
		kq = D.gui(c["R1"].name, "Trân trọng cảm ơn Quý khách.")
		la("đã gửi", (kq["ok"], _cua(hs)["R1"].trang_thai), (1, T.XONG))
		dung("nhật ký", "trả lời: Trân trọng cảm ơn Quý khách." in (frappe.db.get_value(D.DT, c["R1"].name, "nhat_ky") or ""))
		D._ghi(T.ban_ghi(_rv(hs, 1), hs), luc)
		la("bản Google cũ không xoá câu vừa gửi", _cua(hs)["R1"].tra_loi, "Trân trọng cảm ơn Quý khách.")
		D.luu_nhap(c["R1"].name, "Trân trọng cảm ơn Quý khách.")
		la("câu đã lên Google không thành câu soạn dở", _cua(hs)["R1"].nhap or "", "")
		so = len([g for g in goi if g[0] == "PUT"])
		la("bấm lần hai không gửi thêm", (D.gui(c["R1"].name, "Trân trọng cảm ơn Quý khách.")["ok"], len([g for g in goi if g[0] == "PUT"])), (1, so))
		kq = D.gui(c["R2"].name, "Câu khác")
		la("không đè câu người khác", (kq["ok"], _cua(hs)["R2"].tra_loi), (0, "Câu trả lời thẳng trên Google"))
		kq = D.gui(c["R2"].name, "Câu khác", kq["dong"]["tra_loi"])
		D._ghi(T.ban_ghi(_rv(hs, 2, reviewReply={"comment": "Câu trả lời thẳng trên Google", "updateTime": _z(-30)}), hs), now_datetime())
		la("đã xem rồi thì thay được, bản cũ không quay lại", (kq["ok"], _cua(hs)["R2"].tra_loi), (1, "Câu khác"))


@ca("1124 đánh giá Google v1171: bật 4, 5 sao thì chỉ đánh giá khen mới tự lên Google, tắt thì không câu nào tự gửi")
def _():
	hs, goi = _hs(), []
	ds = [_rv(hs, 1), _rv(hs, 2, starRating="ONE"), _rv(hs, 3), _rv(hs, 4, createTime="2020-01-01T00:00:00Z")]
	so_put = lambda: len([g for g in goi if g[0] == "PUT"])
	with patch.object(frappe.db, "commit", _khong), patch.object(D, "_goi", _google(ds, goi)), patch.object(D, "_tok", lambda: "T"):
		D._doc_ho_so("T", hs, True)
		c = _cua(hs)
		chi = [x.name for x in c.values()]
		for ma in ("R1", "R2", "R4"):
			frappe.db.set_value(D.DT, c[ma].name, {"nhap": "Trân trọng cảm ơn Quý khách.", "nhap_boi": "AI"})
		frappe.db.set_value(D.DT, c["R3"].name, {"nhap": "Đang gõ dở", "nhap_boi": "Nhân Viên Giả"})
		muc = {}
		dung("ô lưu mức có trên Cài đặt", frappe.get_meta(D.CAI_DAT).has_field(D.O_TU_GUI))
		with patch.object(D, "_doc_tu_gui", lambda: muc), patch.object(frappe.db, "rollback", _khong):
			la("đang tắt", (D._tu_gui(chi), so_put()), (0, 0))
			muc.update(T.doi_muc({}, T.KHEN, add_to_date(now_datetime(), days=-30), "Giám Đốc Giả"))
			la("chỉ một câu tự lên", (D._tu_gui(chi), so_put()), (1, 1))
			la("lượt sau không gửi lại", (D._tu_gui(chi), so_put()), (0, 1))
		c = _cua(hs)
		la("đúng câu khen mới", [c[m].trang_thai for m in ("R1", "R2", "R3", "R4")], [T.XONG, T.CHUA, T.CHUA, T.CHUA])
		la("ghi rõ hệ thống gửi", frappe.db.get_value(D.DT, c["R1"].name, ["nhap_boi", "nguoi_gui"]), (T.MAY_GUI, ""))


@ca("1124 đánh giá Google v1171: đánh giá xấu vào Việc cần làm rồi tự hết khi trả lời xong; lời khen chỉ lấy câu 5 sao còn trên Google")
def _():
	hs = _hs()
	khen = "Bánh ngon, không quá ngọt, nhân viên thân thiện và nhiệt tình."
	ds = [_rv(hs, 1, starRating="ONE", comment="Bánh khô"), _rv(hs, 2, comment=khen), _rv(hs, 3, starRating="TWO", createTime="2020-01-01T00:00:00Z", updateTime="2020-01-01T00:00:00Z")]
	with patch.object(frappe.db, "commit", _khong), patch.object(D, "_goi", _google(ds, [])), patch.object(D, "_doc_tu_gui", lambda: {}), \
			patch.object(D, "_doc_tt", lambda: {"moc": str(now_datetime())[:19]}):
		D._doc_ho_so("T", hs, True)
		c = _cua(hs)
		chi = [x.name for x in c.values()]
		la("một việc", [(x["ma"], x["tt"]) for x in D.viec(chi)], [(c["R1"].name, "cho_tra_loi")])
		la("lời khen", D.loi_khen(chi=chi)["cau"], khen)
		frappe.db.set_value(D.DT, c["R1"].name, "trang_thai", T.XONG)
		frappe.db.set_value(D.DT, c["R2"].name, "trang_thai", T.GO)
		la("trả lời xong, khách gỡ", (D.viec(chi), D.loi_khen(chi=chi)), ([], None))


@ca("v1422 Việc cần làm ghi ai mở màn: mỗi người mỗi ngày một dòng, đếm số ở trang chủ thì không ghi")
def _():
	from vagabond import viec_can_lam as V

	man = "kt-man-" + frappe.generate_hash(length=10)
	dem = lambda: frappe.get_all("View Log", filters={"reference_name": man}, fields=["viewed_by", "reference_doctype"])
	# Site có chứng từ thật: không nguồn việc nào được chạy, không đọc việc giao hay kho của tài khoản. Chỉ View Log là thật.
	with patch.object(V, "MAN_VCL", man), patch.object(V, "vai_cua", lambda *a: {"Sales Manager"}), patch.object(V, "thay_duoc", lambda *a: False), \
			patch.object(V, "_giao_dich_danh", lambda *a: set()), patch.object(V, "_kho_cua", lambda *a: []), patch.object(V, "_bo_phan", lambda *a: []):
		V.dem()
		V.danh_sach()
		la("đếm số, màn khác đọc danh sách", dem(), [])
		V.danh_sach(mo=1)
		V.danh_sach(loai="kiem_ke", mo="1")
		la("một dòng, đúng người, giữ tên màn", [(x.viewed_by, x.reference_doctype) for x in dem()], [(frappe.session.user, "Vagabond Settings")])


@ca("1124 đánh giá Google: đếm theo chip khớp danh sách, tìm có dấu phần trăm, sửa tay trên Desk bị chặn, vai lạ không xem được")
def _():
	hs = _hs()
	ds = [_rv(hs, 1, starRating="ONE", comment="Giảm 10% mà không báo"), _rv(hs, 2, comment="Bánh 10 cái đều ngon"),
		_rv(hs, 3, starRating="ONE", reviewReply={"comment": "Cảm ơn", "updateTime": _z(-5)})]
	with patch.object(frappe.db, "commit", _khong), patch.object(D, "_goi", _google(ds, [])), patch.object(D, "da_noi", lambda: True), patch.object(D, "_doc_tt", lambda: {"moc": "2026-12-01 00:00:00"}):
		D._doc_ho_so("T", hs, True)
		c = _cua(hs)
		chi = [x.name for x in c.values()]
		k = D._danh_sach(chi=chi)
		la("mặc định chưa trả lời", (k["tong"], len(k["dong"])), (2, 2))
		la("đếm sao theo trạng thái đang chọn", {x["t"]: x["so"] for x in k["dem_sao"]}, {5: 1, 4: 0, 3: 0, 2: 0, 1: 1})
		la("đếm trạng thái", {x["t"]: x["so"] for x in k["dem_tt"] if x["so"]}, {T.CHUA: 2, T.XONG: 1})
		la("lọc một sao mọi trạng thái", D._danh_sach(tt="", sao=1, chi=chi)["tong"], 2)
		la("dấu phần trăm là chữ thường", [d["name"] for d in D._danh_sach(tim="10%", chi=chi)["dong"]], [c["R1"].name])
	d = frappe.get_doc(D.DT, c["R1"].name)
	d.noi_dung = "Sửa tay"
	for viec in (lambda: d.save(ignore_permissions=True), lambda: frappe.delete_doc(D.DT, c["R1"].name, ignore_permissions=True)):
		try:
			viec()
			dung("sửa, xoá tay phải bị chặn", False)
		except frappe.PermissionError:
			pass
	with patch.object(frappe, "get_roles", lambda *a, **k: ["Manufacturing User"]):
		for ham in (D.danh_sach, D.dem, lambda: D.xem(c["R1"].name), lambda: D.gui(c["R1"].name, "x")):
			try:
				ham()
				dung("vai bếp không được vào", False)
			except frappe.PermissionError:
				pass


@ca("1124 nối Google: Frappe xoá mã khi ô trên Cài đặt trống, giữ mã khi ô có dấu sao như _luu_ma_gg ghi")
def _():
	from frappe.utils import password as pw

	o = {}
	with patch.object(pw, "set_encrypted_password", _khong), patch.object(frappe.db, "set_single_value", lambda dt, cot, v, **k: o.__setitem__(cot, v)):
		mxh._luu_ma_gg("MA-GIA")
	ten = "kiem1124-" + frappe.generate_hash(length=8)  # tên riêng: không đụng mã thật của Vagabond Settings
	pw.set_encrypted_password("Vagabond Settings", ten, "MA-GIA", "gg_refresh_token")
	d = frappe.new_doc("Vagabond Settings")
	d.name = ten
	d.gg_refresh_token = o.get("gg_refresh_token")
	d._save_passwords()
	doc = lambda: pw.get_decrypted_password("Vagabond Settings", ten, "gg_refresh_token", raise_exception=False)
	la("lưu Cài đặt xong mã còn", doc(), "MA-GIA")
	d.gg_refresh_token = ""
	d._save_passwords()
	la("ô trống thì Frappe xoá: đúng lỗi cũ", doc(), None)
