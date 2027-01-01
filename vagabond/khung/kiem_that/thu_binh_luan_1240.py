"""v1250 bench: máy chăm kênh mạng xã hội trên cơ sở dữ liệu thật, trong điểm lưu.

Hỏi điều tầng khung không trả lời được: khoá unique, câu SQL đếm và lọc, khoá dòng lúc gửi, hộp chat riêng
giữ nguyên khi trả lời công khai, đơn web đếm đúng bài, đề xuất tuần cả phòng chung một bài nháp.

Mọi bình luận, bài, đơn là dữ liệu giả của ca, mã theo khoá ngẫu nhiên. Meta, AI, chuông đều là bản giả. Cài
đặt đọc ghi ở bản riêng (singles_rieng). Lượt soạn, gửi, báo, đếm chỉ nhận danh sách bản ghi của ca.
"""

import contextlib
from unittest.mock import patch

import frappe
from frappe.utils import add_to_date, now_datetime

from vagabond import bai_dang as BD
from vagabond import binh_luan as B
from vagabond import binh_luan_thuan as T
from vagabond import de_xuat_tuan as W
from vagabond import hop_thu_khach as H
from vagabond import kenh_meta as M
from vagabond import mxh, nguon_den
from vagabond import so_bai_dang as S
from vagabond.khung.kiem_that import nen
from vagabond.khung.kiem_that.nen import _DA_TAO, ca, dung, khong_nem, la


def _khong(*a, **k):
	return None


@contextlib.contextmanager
def _rieng():
	with nen.singles_rieng(B.CAI_DAT), patch.object(frappe.db, "commit", _khong), patch.object(frappe.db, "rollback", _khong):
		yield


def _gio(phut):
	return str(add_to_date(now_datetime(), minutes=phut))[:19]


def _z(phut):
	return add_to_date(now_datetime(), minutes=phut, hours=-7).strftime("%Y-%m-%dT%H:%M:%S+0000")


class Trang:
	"""Facebook giả: một bài, bình luận chia trang hai dòng một, đăng được câu trả lời."""

	def __init__(self):
		self.k = frappe.generate_hash(length=8)
		self.bai, self.bl, self.gui, self.hong = "kt%s_1" % self.k, [], [], None

	def them(self, chu, phut, ten="Khách Giả", cha=None, toi=False):
		ma = "%s_%d" % (self.bai, len(self.bl) + 1)
		self.bl.append(dict({"id": ma, "message": chu, "created_time": _z(phut), "from": {"id": "TRANG" if toi else "K", "name": ten}}, **({"parent": {"id": cha}} if cha else {})))
		return ma

	def goi(self, kenh, tok, duong, loi, params=None, pt="GET", data=None, cong_bo=False):
		if pt == "POST":
			self.gui.append((duong, data["message"]))
			if self.hong == "tu_choi":
				raise mxh.LoiDang("Facebook chưa cho trả lời.", ma=100)
			if self.hong != "mat_han":
				ma = self.them(data["message"], 0, "Tiệm", duong.split("/")[0], True)
			if self.hong:
				raise mxh.LoiDang("mất mạng", ro=False)
			return {"id": ma}
		if duong.endswith("/published_posts"):
			return {"data": [{"id": self.bai, "message": "Bài giả", "created_time": _z(-600), "comments": {"summary": {"total_count": len(self.bl)}}}]}
		i = int((params or {}).get("after") or 0)
		return {"data": self.bl[i:i + 2], "paging": {"cursors": {"after": str(i + 2)}, "next": "x" if i + 2 < len(self.bl) else ""}}

	@contextlib.contextmanager
	def noi(self):
		with _rieng(), patch.object(M, "goi", self.goi), patch.object(M, "nguon", lambda k, h="vagabond": {"tok": "T", "id": "TRANG", "ten": "Tiệm"}):
			yield self

	def doc(self, dem=None):
		return B._quet_kenh("fb", dem or {}, True, now_datetime(), [d.name for d in self.dong().values()])

	def dong(self):
		ds = frappe.get_all(B.DT, filters={"ma_bai": self.bai}, fields=B.COT + ["da_bao"], limit_page_length=0)
		for d in ds:
			if (B.DT, d.name) not in _DA_TAO:
				_DA_TAO.append((B.DT, d.name))
		return {d.ma: d for d in ds}


def _bat(k="fb"):
	B._ghi_o(B.O_MUC, {k: {"muc": T.GUI, "tu": _gio(-600), "boi": "GĐ Giả", "luc": _gio(-600)}})


def _tl():
	return "Hộp Giả: 820.000 đ, https://thevagabondpatisserie.com/hop-gia", [("Hộp Giả", 820000)]


@ca("1240 bình luận: đọc hết trang, đọc lại không trùng, tiệm đáp trên kênh thì hết chờ, khách xoá thì bỏ lời khách")
def _():
	with Trang().noi() as t:
		a, b = t.them("Giá sao", -50, "Khách A"), t.them("Còn bánh không", -49, "Khách B")
		c = [t.them("Lời giả %d" % i, -40 + i) for i in range(5)]
		la("không lỗi, nhớ số bình luận", t.doc(), ({t.bai: 7}, ""))
		la("đủ bảy dòng qua bốn trang", len(t.dong()), 7)
		t.doc()
		la("đọc lại không trùng", len(t.dong()), 7)
		t.them("Dạ 820.000 đ", -5, "Tiệm", a, True)
		t.doc()
		d = t.dong()
		la("A đã đáp, B còn chờ, câu của tiệm không thành dòng", (d[a].trang_thai, d[a].tra_loi, d[b].trang_thai, len(d)), (T.XONG, "Dạ 820.000 đ", T.CHUA, 7))
		t.bl = [x for x in t.bl if x["id"] != c[0]]
		frappe.db.set_value(B.DT, d[c[0]].name, "doc_luc", add_to_date(now_datetime(), days=-1), update_modified=False)
		t.doc()
		d = t.dong()
		la("khách xoá", (d[c[0]].trang_thai, d[c[0]].noi_dung or "", d[c[0]].ten or ""), (T.GO, "", ""))
		frappe.db.set_value(B.DT, d[c[1]].name, "luc", add_to_date(now_datetime(), days=-T.NGAY_GIU - 1), update_modified=False)
		B._don(now_datetime(), [x.name for x in d.values()])
		la("quá 90 ngày thì bỏ lời khách, dòng khác giữ", (t.dong()[c[1]].noi_dung or "", t.dong()[c[2]].noi_dung), ("", "Lời giả 2"))
		hinh = t.them("", -4, "Khách Nhãn Dán")
		t.doc()
		h = t.dong()[hinh]
		la("bình luận chỉ có hình vẫn giữ tên", (h.noi_dung or "", h.ten), ("", "Khách Nhãn Dán"))
		frappe.db.set_value(B.DT, h.name, "luc", add_to_date(now_datetime(), days=-T.NGAY_GIU - 1), update_modified=False)
		B._don(now_datetime(), [h.name])
		la("quá 90 ngày: bình luận không có chữ cũng bỏ tên khách", t.dong()[hinh].ten or "", "")
		t.bl = []
		dem = t.doc({t.bai: 6})[0]
		la("vừa xoá hết thì chưa vội gỡ", (dem, t.dong()[b].trang_thai), ({t.bai: 0}, T.CHUA))
		for x in t.dong().values():
			frappe.db.set_value(B.DT, x.name, "doc_luc", add_to_date(now_datetime(), days=-1), update_modified=False)
		t.doc(dem)
		la("hôm sau đọc lại dù số vẫn 0", {x.trang_thai for x in t.dong().values()}, {T.GO})
		try:
			frappe.get_doc({"doctype": B.DT, "khoa": "fb:" + b, "kenh": "fb"}).insert(ignore_permissions=True)
			dung("sửa tay phải bị chặn", False)
		except frappe.PermissionError:
			pass


@ca("1240 trả lời công khai không đụng hộp chat riêng: khách đang chờ tin riêng thì vẫn đang chờ, hạn và số chưa đọc giữ nguyên")
def _():
	with Trang().noi() as t, patch.object(frappe, "enqueue", _khong):
		ma = t.them("Bao nhiêu vậy", -30, "Khách Chung Tên")
		ht = frappe.get_doc({"doctype": H.DT_HT, "khoa": "kt1240-" + t.k, "kenh": "facebook", "ma_kenh": "TRANG", "ma_khach_kenh": "K", "ten_hien": "Khách Chung Tên", "giai_doan": "Mới hỏi",
			"cho_tra_loi": 1, "so_chua_doc": 3, "khach_nhan_cuoi": _gio(-20), "han_nhan": _gio(1400), "tin_cuoi": "Tin riêng giả", "tin_cuoi_luc": _gio(-20)}).insert(ignore_permissions=True)
		_DA_TAO.append((H.DT_HT, ht.name))
		cot = "cho_tra_loi, so_chua_doc, khach_nhan_cuoi, han_nhan, tin_cuoi, tin_cuoi_luc, giai_doan, modified"
		doc = lambda: (frappe.db.sql("select %s from `tab%s` where name=%%s" % (cot, H.DT_HT), ht.name), frappe.db.count(H.DT_TIN, {"hoi_thoai": ht.name}))
		truoc = doc()
		t.doc()
		la("gửi công khai", (B.gui(t.dong()[ma].name, "Trân trọng cảm ơn Quý khách.", "Bao nhiêu vậy")["ok"], t.dong()[ma].trang_thai), (1, T.XONG))
		t.doc()
		la("hộp chat riêng y nguyên", doc(), truoc)


@ca("1240 gửi: đúng một lần; người thứ hai bấm sau thì không gửi; người của tiệm vừa đáp trên kênh thì thôi")
def _():
	with Trang().noi() as t:
		a, b, c = t.them("Giá sao", -50, "Khách A"), t.them("Địa chỉ ở đâu", -49, "Khách B"), t.them("Còn mở cửa không", -48, "Khách C")
		t.doc()
		d = t.dong()
		la("lần một", B.gui(d[a].name, "Câu một.", "Giá sao")["ok"], 1)
		r = B.gui(d[a].name, "Câu hai.", "Giá sao")
		la("lần hai không lên kênh", (r["ok"], r["da_co"], len(t.gui)), (0, 1, 1))
		t.them("Dạ Khách B, 9 Phố Giả", -1, "Tiệm", b, True)
		la("tiệm vừa đáp trên kênh", (B.gui(d[b].name, "Câu ba.", "Địa chỉ ở đâu")["ok"], len(t.gui), t.dong()[b].tra_loi), (0, 1, "Dạ Khách B, 9 Phố Giả"))
		t.bl = [dict(x, message="Hỏi câu khác") if x["id"] == c else x for x in t.bl]
		la("khách vừa sửa", (B.gui(d[c].name, "Câu bốn.", "Còn mở cửa không")["ok"], len(t.gui)), (0, 1))
		t.bl = [x for x in t.bl if x["id"] != c]
		la("khách vừa xoá", (B.gui(d[c].name, "Câu bốn.", "Hỏi câu khác")["ok"], len(t.gui), t.dong()[c].trang_thai), (0, 1, T.GO))


@ca("1240 mất mạng lúc gửi: không tự gửi lại; đọc lại thấy câu thì xong, quá 10 phút không thấy thì trả về cho người bấm")
def _():
	for kieu, mong in (("mat_ma_len", T.XONG), ("mat_han", T.CHUA)):
		with Trang().noi() as t:
			ma = t.them("Giá sao", -50)
			t.doc()
			_bat()
			ten = t.dong()[ma].name
			t.hong = kieu
			try:
				B._gui_len(ten, "Trân trọng cảm ơn Quý khách.", "Giá sao")
				dung("phải báo mất mạng", False)
			except mxh.LoiDang as e:
				dung("báo đừng gửi lại", not e.ro)
			la("đang gửi", t.dong()[ma].trang_thai, T.DANG)
			t.hong = None
			if kieu == "mat_han":
				t.doc()
				la("chưa tới 10 phút thì vẫn chờ", t.dong()[ma].trang_thai, T.DANG)
				frappe.db.set_value(B.DT, ten, "gui_luc", add_to_date(now_datetime(), minutes=-T.PHUT_KET - 1), update_modified=False)
			t.doc()
			d = t.dong()[ma]
			la(kieu, (d.trang_thai, len(t.gui)), (mong, 1))
			if mong == T.CHUA:
				la("câu còn để người bấm", d.nhap, "Trân trọng cảm ơn Quý khách.")
				la("máy không tự gửi lại", (B._tu_gui(now_datetime(), [ten]), len(t.gui)), (0, 1))


@ca("1240 lượt máy: soạn sẵn, tự gửi đúng câu chắc ở kênh đã bật, câu chê để người; chuông gom một lần")
def _():
	from vagabond import hop_thu_tro_ly, thong_bao

	chuong, tra = [], {"n": 0}

	def ai(*a, **k):
		tra["n"] += 1
		return "CHAC\nHộp Giả có giá 820.000 đ. Kính mời Quý khách đặt tại https://thevagabondpatisserie.com/hop-gia."
	with Trang().noi() as t, patch.object(B, "tu_lieu", _tl), patch.object(hop_thu_tro_ly, "_goi", ai), patch("vagabond.lib.cfg", lambda *a, **k: frappe._dict()), \
			patch.object(thong_bao, "bao_cho_vai", lambda *a, **k: chuong.append(a)):
		hoi, che, go = t.them("Hộp Giả bao nhiêu", -50, "Khách A"), t.them("Bánh dở quá", -49, "Khách B"), t.them("Hộp Giả giá sao", -48, "Khách C")
		t.doc()
		chi = [x.name for x in t.dong().values()]
		nay = now_datetime()
		la("soạn ba câu, lượt sau không soạn lại", (B._soan_san(nay, chi), B._soan_san(nay, chi), tra["n"]), (3, 0, 3))
		d = t.dong()
		la("câu chắc và câu cần người", (d[hoi].nhap_boi, d[che].nhap_boi), (T.MAY, T.MAY_NGUOI))
		la("mặc định Chỉ soạn: không gửi gì", (B._tu_gui(nay, chi), len(t.gui)), (0, 0))
		B.luu_nhap(d[go].name, "Người đang gõ")
		_bat()
		la("bật rồi: chỉ gửi câu chắc chưa ai đụng", (B._tu_gui(nay, chi), [x[0] for x in t.gui]), (1, [hoi + "/comments"]))
		la("ghi rõ hệ thống gửi", (t.dong()[hoi].nhap_boi, t.dong()[hoi].nguoi_gui or ""), (T.MAY_GUI, ""))
		la("lượt sau không gửi lại", (B._tu_gui(nay, chi), len(t.gui)), (0, 1))
		la("một chuông gom hai bình luận", (B._bao(nay, chi), len(chuong), B._bao(nay, chi)), (2, 1, 0))
		dung("chê đứng đầu, mở đúng chỗ", chuong[0][1] == "1 bình luận chê" and chuong[0][3] == "/bep/chat-tu-van-khach?mo=binh-luan")


@ca("1240 tự gửi (Codex PR 1276): bình luận quá 3 ngày còn tồn không chiếm hết lượt của bình luận mới")
def _():
	with Trang().noi() as t:
		for i in range(B.GUI_MOI_LUOT + 1):
			t.them("Bánh xinh %d" % i, -5000 + i, "Khách %d" % i)
		moi = t.them("Bánh xinh quá", -30, "Khách Mới")
		t.doc()
		B._ghi_o(B.O_MUC, {"fb": {"muc": T.GUI, "tu": _gio(-9000), "boi": "GĐ Giả", "luc": _gio(-9000)}})
		chi = [x.name for x in t.dong().values()]
		for ten in chi:
			frappe.db.set_value(B.DT, ten, {"nhap": "The Vagabond cảm ơn Quý khách.", "nhap_boi": T.MAY}, update_modified=False)
		la("gửi đúng câu mới", (B._tu_gui(now_datetime(), chi), [x[0] for x in t.gui]), (1, [moi + "/comments"]))


@ca("1240 màn: đếm, lọc, tìm đúng bản ghi của ca; vai bếp không vào; chỉ giám đốc đổi mức và ghi tên")
def _():
	with Trang().noi() as t:
		for i in range(35):
			t.them("Bao nhiêu %d" % i, -100 + i)
		t.them("Bánh 100% dở", -3)
		t.doc()
		chi = [x.name for x in t.dong().values()]
		r = B._danh_sach(chi=chi)
		la("trang đầu", (len(r["dong"]), r["tong"], r["con_nua"]), (30, 36, 6))
		la("trang sau", len(B._danh_sach(bat_dau=30, chi=chi)["dong"]), 6)
		la("lọc chê, chip loại vẫn đếm đủ", (lambda x: (x["tong"], [y["so"] for y in x["dem_loai"]][:2]))(B._danh_sach(loai=T.L_CHE, chi=chi)), (1, [35, 1]))
		la("tìm có dấu phần trăm", B._danh_sach(tim="100%", chi=chi)["tong"], 1)
		dung("dòng không lộ mã kênh", not {"ma", "goc", "ma_bai"} & set(r["dong"][0]))
		with patch.object(frappe, "get_roles", lambda *a, **k: ["Manufacturing User"]):
			for ham in (B.danh_sach, B.dem, lambda: B.xem(chi[0]), lambda: B.gui(chi[0], "x"), lambda: B.soan(chi[0]), lambda: B.luu_nhap(chi[0], "x"), lambda: B.khong_can(chi[0]), lambda: B.dat_muc("fb", T.GUI)):
				try:
					ham()
					dung("vai bếp không được vào", False)
				except frappe.PermissionError:
					pass
		with patch.object(frappe, "get_roles", lambda *a, **k: ["Marketing"]):
			try:
				B.dat_muc("fb", T.GUI)
				dung("Marketing không được bật Tự gửi", False)
			except frappe.PermissionError:
				pass
		la("mặc định Chỉ soạn", B.muc_kenh("fb")["muc"], T.SOAN)
		khong_nem("đổi mức", lambda: B.dat_muc("fb", T.GUI))
		khong_nem("đổi mức kênh khác", lambda: B.dat_muc("th", T.TAT))
		la("hai kênh không đè nhau", (B.muc_kenh("fb")["muc"], B.muc_kenh("th")["muc"], bool(B.muc_kenh("fb")["boi"])), (T.GUI, T.TAT, True))


def _bai(chu="Bài giả"):
	d = frappe.get_doc({"doctype": BD.DT, "trang_thai": BD.TT_NHAP, "kieu": BD.KIEU_BAI, "tieu_de": chu, "ban_luu": 1, "kenh_chon": "fb,th"})
	for k in ("fb", "th"):
		d.append("kenh", {"ma_kenh": k, "trang_thai": "Đã đăng", "dang_luc": _gio(-600), "ma_bai": "M" + k})
	d.flags.vgb_bai_dang = True
	d.insert(ignore_permissions=True)
	_DA_TAO.append((BD.DT, d.name))
	return d.name


@ca("1240 số của bài: đơn web đếm đúng bài đúng kênh, bỏ đơn huỷ; Threads thiếu quyền không giữ chân Facebook; không đổi bản lưu của bài")
def _():
	bai = _bai()
	dau = nguon_den.dau_cua("fb", bai)
	dung("bài có dấu: " + bai, bool(dau))
	for tt, tien in (("Da nhan", 100000), ("Da nhan", 200000), ("Da huy", 900000)):
		w = frappe.new_doc("Vagabond Don Web")
		w.update({"trang_thai": "Dang gui", "dau_bai": dau, "tien_banh": tien})
		w.flags.ignore_permissions = w.flags.ignore_mandatory = True
		w.insert(ignore_permissions=True)
		_DA_TAO.append((w.doctype, w.name))
		frappe.db.set_value(w.doctype, w.name, "trang_thai", tt, update_modified=False)

	def goi(kenh, tok, duong, loi, params=None, **k):
		if kenh == "th":
			raise mxh.LoiDang(loi({"error": {"code": mxh.LOI_QUYEN[0]}}), ma=mxh.LOI_QUYEN[0])
		return {"data": [{"name": "post_media_view", "values": [{"value": 1234}]}]} if duong.endswith("/insights") else {"reactions": {"summary": {"total_count": 5}}, "shares": {"count": 2}}
	truoc = frappe.db.get_value(BD.DT, bai, ["modified", "ban_luu"])
	with _rieng(), patch.object(M, "goi", goi), patch.object(M, "nguon", lambda *a: {"tok": "T", "id": "1", "ten": ""}):
		S.doc_so([bai])
	d = {r.ma_kenh: r for r in frappe.get_all(BD.DT_KENH, filters={"parent": bai}, fields=["ma_kenh", "so_xem", "so_tuong_tac", "so_don", "tien_don", "do_loi"])}
	la("Facebook", (d["fb"].so_xem, d["fb"].so_tuong_tac, d["fb"].so_don, int(d["fb"].tien_don), d["fb"].do_loi or ""), (1234, 7, 2, 300000, ""))
	dung("Threads nói thiếu quyền gì", "Threads chưa cấp quyền đọc số của bài" in (d["th"].do_loi or ""))
	la("bản lưu của bài giữ nguyên", frappe.db.get_value(BD.DT, bai, ["modified", "ban_luu"]), truoc)
	la("Threads chưa đo được lần nào: chưa biết, không phải 0", (d["th"].so_xem, d["th"].so_tuong_tac), (S.CHUA_BIET, S.CHUA_BIET))

	def hong(kenh, tok, duong, loi, params=None, **k):
		raise mxh.LoiDang("hỏng", ma=2)
	with _rieng(), patch.object(M, "goi", hong), patch.object(M, "nguon", lambda *a: {"tok": "T", "id": "1", "ten": ""}):
		S.doc_so([bai])
	la("Facebook lần sau đọc hỏng: giữ số cũ", frappe.db.get_value(BD.DT_KENH, {"parent": bai, "ma_kenh": "fb"}, ["so_xem", "so_tuong_tac"]), (1234, 7))


@ca("1240 đề xuất tuần: lập một lần một tuần, một chuông; hai người bấm Viết bài thì cùng một bài nháp, có ý chính và giờ hẹn")
def _():
	from vagabond import thong_bao

	chuong = []
	mon = [{"ma": "KT1240", "ten": "Bánh Giả " + frappe.generate_hash(length=5), "con": 9, "gia": 100000, "mo_ta": "Mô tả giả"}]
	den = str(add_to_date(now_datetime(), days=60))[:10]
	bai_gan = W._bai_gan
	with _rieng(), patch.object(W, "_mon_mua", lambda: (mon, den)), patch.object(W, "_bai_gan", lambda t: []), patch.object(BD, "_bai_khac", lambda *a, **k: []), \
			patch.object(W.SO, "dong_da_do", lambda *a: []), patch.object(W, "_khach_hoi", lambda *a: []), patch.object(thong_bao, "bao_cho_vai", lambda *a, **k: chuong.append(a)):
		la("lập", (W.chay(), W.chay(), len(chuong)), ({"y": 1, "hoi": 0}, {"bo": 1}, 1))
		y = W.cho_man()["y"][0]
		a = khong_nem("viết", lambda: W.viet(y["k"]))
		_DA_TAO.append((BD.DT, a["bai"]))
		la("người thứ hai mở đúng bài đó", W.viet(y["k"]), {"bai": a["bai"], "da_co": 1})
		d = frappe.db.get_value(BD.DT, a["bai"], ["trang_thai", "y_chinh", "hen_luc", "kenh_chon"], as_dict=True)
		la("vẫn là nháp, đủ ý", (d.trang_thai, "Giá: 100.000 đ" in d.y_chinh, bool(d.hen_luc) == bool(y["hen"]), set(d.kenh_chon.split(","))), (BD.TT_NHAP, True, True, {"fb", "ig", "th"}))
		la("khoá lạ thì không phải đề xuất tuần", W.viet("t" + "0" * 15), None)
		cua = bai_gan(now_datetime(), [a["bai"]])
		la("bài viết ra từ đề xuất mang đúng khoá, không tự rút đề xuất", ([b["y"] for b in cua], W.vua_co_bai(y, cua, now_datetime())), ([y["k"]], False))
		la("bài khác nhắc món này thì rút", W.vua_co_bai(y, [dict(cua[0], y="")], now_datetime()), True)
