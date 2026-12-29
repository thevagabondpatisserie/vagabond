# -*- coding: utf-8 -*-
"""v964 màn Mẫu tin Zalo: xem mẫu, gửi thử, tạo mẫu khỏi đăng nhập trang Zalo.

Mỗi ca chốt một đường lỗi có thật:
  - đọc thiếu khi tiệm có hơn 100 mẫu, hoặc trang sau hỏng mà màn vẫn nói đủ;
  - gửi trùng một mẫu khi mất mạng giữa chừng hay bấm hai lần;
  - gửi Zalo câu chữ một đằng, bộ tham số một nẻo;
  - sửa mẫu đang chờ duyệt hoặc đã duyệt;
  - bộ kiểm gọi Zalo thật.
Phần chạm hệ chạy trên doctype giả trong bộ nhớ. Dữ liệu giả.
"""

import contextlib
import copy
import datetime as dt
import json
import unittest.mock as um

from vagabond.khung.kiem_thu.nen import ca, dung, gia_lap, la, nem

gia_lap()

import frappe  # noqa: E402

from vagabond import mau_zalo as mz  # noqa: E402
from vagabond import zalo_kich_ban as zk  # noqa: E402

BAY_GIO = dt.datetime(2026, 12, 22, 10, 0, 0)


def _mau(**doi):
	m = {
		"ten_mau": "Báo bánh đã sẵn sàng", "loai_tin": "1", "tieu_de": "Bánh của bạn đã sẵn sàng",
		"doan": ["Chào <ten_khach>, đơn <ma_don> đã sẵn sàng tại tiệm."],
		"bang": [{"nhan": "Mã đơn", "gia_tri": "<ma_don>"}, {"nhan": "Tổng tiền", "gia_tri": "<tong_tien>"}],
		"doan_cuoi": "Cảm ơn bạn đã chọn tiệm.", "nut": [{"loai": "1", "chu": "Xem đơn hàng", "den": "https://vi-du.vn/<link>"}],
		"ghi_chu": "Ảnh demo: https://vi-du.vn/demo.jpg", "o": [{"ten": "link", "kieu": "13", "vd": "don-mau"}],
	}
	m.update(doi)
	return m


# ------------------------------------------------------------ phần thuần

@ca("v964 bản soạn: bộ ô tự điền luôn khớp câu chữ (bỏ ô thừa, thêm ô thiếu, giữ ví dụ rỗng người dùng đã xoá)")
def _chuan():
	m = mz.chuan_mau(_mau(o=[{"ten": "link", "kieu": "13", "vd": "x"}, {"ten": "thua", "kieu": "1", "vd": "x"}, {"ten": "ma_don", "kieu": "4", "vd": ""}]))
	la("đúng ô, đúng thứ tự khách đọc", [o["ten"] for o in m["o"]], ["ten_khach", "ma_don", "tong_tien", "link"])
	la("ô hệ thống biết tự có loại", [o["kieu"] for o in m["o"]], ["1", "4", "14", "13"])
	la("ví dụ người dùng xoá thì giữ rỗng, không tự điền lại", m["o"][1]["vd"], "")
	dung("và bị chặn lúc gửi", any("ma_don" in x for x in mz.loi_mau(m)))
	la("rác không làm ngã", mz.chuan_mau(None)["doan"], [])
	la("đoạn, dòng bảng trống bị bỏ", (mz.chuan_mau(_mau(doan=["", "  "]))["doan"], mz.chuan_mau(_mau(bang=[{"nhan": "", "gia_tri": ""}]))["bang"]), ([], []))


@ca("v964 luật Zalo: mẫu đủ thì không còn lỗi; từng giới hạn bắt đúng ở hai bên mốc")
def _luat():
	def loi(**d):
		return mz.loi_mau(mz.chuan_mau(_mau(**d)))
	la("mẫu đủ", loi(), [])
	for nhan, d, sai in (
		("tên 9", {"ten_mau": "a" * 9}, 1), ("tên 10", {"ten_mau": "a" * 10}, 0), ("tên 60", {"ten_mau": "a" * 60}, 0), ("tên 61", {"ten_mau": "a" * 61}, 1),
		("tiêu đề 8", {"tieu_de": "a" * 8}, 1), ("tiêu đề 65", {"tieu_de": "a" * 65}, 0), ("tiêu đề 66", {"tieu_de": "a" * 66}, 1),
		("đoạn 400", {"doan": ["a" * 400]}, 0), ("đoạn 401", {"doan": ["a" * 401]}, 1),
		("4 đoạn", {"doan": ["a" * 9] * 3}, 0), ("5 đoạn", {"doan": ["a" * 9] * 4}, 1),
		("bảng 1 dòng", {"bang": [{"nhan": "Mã đơn", "gia_tri": "abc"}]}, 1), ("bảng 8 dòng", {"bang": [{"nhan": "Mã đơn", "gia_tri": "abc"}] * 8}, 0),
		("bảng 9 dòng", {"bang": [{"nhan": "Mã đơn", "gia_tri": "abc"}] * 9}, 1),
		("không nút", {"nut": []}, 1), ("nút http", {"nut": [{"loai": "1", "chu": "Xem đơn", "den": "http://vi-du.vn"}]}, 1),
		("ô giữa đường dẫn", {"nut": [{"loai": "1", "chu": "Xem đơn", "den": "https://vi-du.vn/<link>/x"}]}, 1),
		("ô là tên miền", {"nut": [{"loai": "1", "chu": "Xem đơn", "den": "https://<link>"}]}, 1),
		# Loại 12 "Xem chi tiết" Zalo chỉ nhận ở mẫu voucher, mẫu tự soạn bị lỗi -113.
		("nút của mẫu voucher", {"nut": [{"loai": "12", "chu": "Xem đơn", "den": "https://vi-du.vn"}]}, 1),
		("nút gọi", {"nut": [{"loai": "2", "chu": "Gọi tiệm", "den": "0900 000 000"}]}, 0),
		("loại tin lạ", {"loai_tin": "9"}, 1), ("dấu lẻ", {"doan": ["Điểm của bạn < 100 điểm"]}, 1),
	):
		la(nhan, len(loi(**d)), sai)
	la("ô tiền phải là chữ số", len(loi(o=[{"ten": "link", "kieu": "13", "vd": "x"}, {"ten": "tong_tien", "kieu": "14", "vd": "450.000đ"}])), 1)
	dung("ngày 31/02 không có", mz.loi_vi_du({"ten": "ngay_mua", "kieu": "11", "vd": "31/02/2026"}))
	la("ngày đúng", mz.loi_vi_du({"ten": "ngay_mua", "kieu": "11", "vd": "28/02/2026"}), "")
	dung("tên ô có dấu bị chặn", loi(doan=["Chào <tên khách>, mời bạn"]))


@ca("v964 danh mục: ô gợi ý đúng là ô hệ thống biết điền, ví dụ gợi ý qua được luật Zalo, lựa chọn nào cũng có chữ giải thích")
def _danh_muc():
	la("O_SAN khớp MAU_THU của tin tự động", sorted(x["ten"] for x in mz.O_SAN), sorted(zk.MAU_THU))
	for x in mz.O_SAN:
		la("ví dụ ô %s" % x["ten"], mz.loi_vi_du(x), "")
	for x in mz.KIEU_O:
		la("ví dụ loại %s" % x["ten"], mz.loi_vi_du({"ten": "a", "kieu": x["k"], "vd": x["vd"]}), "")
	dung("có giải thích", all(x["phu"] for x in mz.LOAI_TIN + mz.NUT))


@ca("v964 thân yêu cầu gửi Zalo: đúng khung tài liệu, đúng kiểu, số điện thoại bỏ khoảng trắng, sửa mẫu mới kèm template_id")
def _than():
	m = mz.chuan_mau(_mau(nut=[{"loai": "2", "chu": "Gọi tiệm", "den": "0900 000 000"}], o=[]))
	g = mz.goi_zalo(m, "S", "T", "MTZ-1-1")
	la("loại mẫu là số, loại tin là chuỗi", (g["template_type"], g["tag"]), (1, "1"))
	la("thứ tự thân", [list(x)[0] for x in g["layout"]["body"]["components"]], ["TITLE", "PARAGRAPH", "TABLE", "PARAGRAPH"])
	la("logo", g["layout"]["header"]["components"][0]["LOGO"]["dark"], {"type": "IMAGE", "media_id": "T"})
	la("nút", g["layout"]["footer"]["components"][0]["BUTTONS"]["items"], [{"type": 2, "title": "Gọi tiệm", "content": "0900000000"}])
	la("tham số khớp câu", [p["name"] for p in g["params"]], ["ten_khach", "ma_don", "tong_tien"])
	dung("mẫu mới không có template_id", "template_id" not in g and "note" not in mz.goi_zalo(dict(m, ghi_chu=""), "S", "T", "x"))
	la("mẫu sửa", mz.goi_zalo(m, "S", "T", "x", "77")["template_id"], "77")


@ca("v964 danh sách: gộp mẫu Zalo với bản soạn, không mất mẫu Zalo không trả về, đếm chip trong bộ lọc còn lại")
def _gop():
	z = [{"templateId": 11, "templateName": "Cảm ơn mua hàng", "createdTime": 1766336400000, "status": "ENABLE"}, {"templateId": 12, "templateName": "Mời quay lại", "createdTime": "x", "status": "REJECT"}]
	luu = [{"name": "MTZ-1", "ten_mau": "Mời quay lại", "ma_mau": "12", "creation": "2026-12-20"}, {"name": "MTZ-2", "ten_mau": "", "trang_thai": "Nháp", "creation": "2026-12-22"},
		{"name": "MTZ-3", "ten_mau": "Gửi dở", "trang_thai": "Đang gửi", "creation": "2026-12-22"}, {"name": "MTZ-4", "ten_mau": "Mất bên Zalo", "ma_mau": "99", "creation": "2026-12-01"}]
	d = mz.gop_dong(z, luu, {"11": ["Cảm ơn"]})
	la("đủ 5 dòng", len(d), 5)
	la("giờ Việt Nam: 17:00 UTC ngày 21 là ngày 22", [r["ngay"] for r in d if r["ma"] == "11"], ["2025-12-22"])
	la("bản soạn nối đúng mẫu", [r["ban"] for r in d if r["ma"] == "12"], ["MTZ-1"])
	la("mẫu Zalo không trả vẫn hiện", [r["trang_thai"] for r in d if r["ma"] == "99"], ["Chưa rõ"])
	hien, tt, dg = mz.loc_dong(d, "ENABLE", "", None, None, "")
	la("lọc", ([r["ma"] for r in hien], tt["tat_ca"], tt["NHAP"], dg), (["11"], 5, 1, {"tat_ca": 1, "dang": 1}))
	la("tìm bỏ dấu, tìm theo mã", [len(mz.loc_dong(d, tim=x)[0]) for x in ("cam on", "12", "không có")], [1, 1, 0])
	la("tên chỗ dùng gọn", mz.ten_cho_dung("Mã mẫu ZNS cho tin xác thực"), "Tin xác thực")


# ------------------------------------------------------------ phần chạm hệ

class Kho(object):
	"""Bảng Vagabond Mau Zalo giả và một Zalo giả nhớ đã nhận gì."""

	def __init__(self, mau_co=()):
		self.bang, self.so, self.zalo, self.goi, self.moc = {}, 0, list(mau_co), [], []
		self.tra_tao = None  # hàm trả lời cho create/edit, mặc định nhận
		self.gio = BAY_GIO

	def tai_lieu(self, d):
		kho = self

		class Doc(object):
			def __init__(s):
				s.__dict__.update({"name": None, "ma_mau": "", "ket_qua": "", "noi_dung": "{}", "luc_gui": None, "lan_gui": 0, "modified": "", "trang_thai": "", "ten_mau": ""})
				s.__dict__.update(copy.deepcopy(d))

			def save(s, ignore_permissions=False):
				kho.so += 1
				s.name = s.name or "MTZ-%d" % kho.so
				s.modified = "m%d" % kho.so
				kho.bang[s.name] = copy.deepcopy(s.__dict__)

			def delete(s, ignore_permissions=False):
				kho.bang.pop(s.name)
		return Doc()

	def lay(self, dt_, name=None, for_update=False):
		return self.tai_lieu(self.bang[name])

	def co(self, dt_, loc):
		if not isinstance(loc, dict):
			return loc if loc in self.bang else None
		return next((n for n, x in self.bang.items() if n != loc["name"][1] and x["ten_mau"] == loc["ten_mau"] and x["trang_thai"] == loc["trang_thai"]), None)

	def api(self, cach, duong, params=None, than=None, tep=None):
		self.goi.append((cach, duong))
		if duong == "/template/all":
			i = params["offset"]
			return {"error": 0, "data": self.zalo[i:i + params["limit"]]}
		if duong == "/upload/image":
			return {"error": 0, "data": {"media_id": "MID"}}
		self.moc.append([x["trang_thai"] for x in self.bang.values()])
		if self.tra_tao:
			return self.tra_tao(than)
		self.nhan(than, "500")
		return {"error": 0, "data": {"template_id": 500}}

	def nhan(self, than, ma):
		self.zalo = [z for z in self.zalo if str(z["templateId"]) != str(ma)] + [{"templateId": ma, "templateName": than["template_name"], "status": "PENDING_REVIEW"}]

	def doc_mau(self, ma):
		z = next((x for x in self.zalo if str(x["templateId"]) == str(ma)), None)
		return {"ok": 1, "trang_thai": z["status"]} if z else {"ok": 0, "loi": "không thấy mẫu"}

	def gui(self):
		return [x for x in self.goi if x[1] in ("/template/create", "/template/edit")]


@contextlib.contextmanager
def _the(kho):
	import frappe.utils as fu

	va = [
		um.patch.object(mz, "_quyen", lambda xem=True: None), um.patch.object(mz, "_goi", kho.api), um.patch.object(mz, "_doc_mau", kho.doc_mau),
		um.patch.object(frappe, "get_doc", kho.lay), um.patch.object(frappe, "new_doc", lambda dt_: kho.tai_lieu({}), create=True),
		um.patch.object(frappe.db, "exists", kho.co), um.patch.object(frappe.db, "commit", lambda *a, **k: None),
		um.patch.object(fu, "now_datetime", lambda: kho.gio),
		um.patch.object(fu, "time_diff_in_seconds", lambda a, b: (a - b).total_seconds(), create=True),
	]
	with contextlib.ExitStack() as s:
		for v in va:
			s.enter_context(v)
		yield


@ca("v964 đọc danh sách: hơn 100 mẫu vẫn đủ, dòng lặp giữa hai trang chỉ tính một, trang sau hỏng thì nói là thiếu")
def _phan_trang():
	k = Kho([{"templateId": i, "templateName": "Mẫu %d" % i} for i in range(230)])
	with um.patch.object(mz, "_goi", k.api):
		ds, du, loi = mz.tat_ca_mau()
	la("đủ 230", (len(ds), du, loi), (230, True, ""))
	k.zalo[100] = dict(k.zalo[99])
	with um.patch.object(mz, "_goi", k.api):
		la("bỏ dòng lặp", len(mz.tat_ca_mau()[0]), 229)
	hong = lambda c, d, p: k.api(c, d, p) if p["offset"] == 0 else {"error": -124, "message": "Access token invalid"}  # noqa: E731
	with um.patch.object(mz, "_goi", hong):
		ds, du, loi = mz.tat_ca_mau()
	dung("thiếu thì nói, giữ nguyên lời Zalo", len(ds) == 100 and not du and "Access token invalid" in loi and "-124" in loi)


@ca("v964 gửi duyệt: ghi Đang gửi TRƯỚC khi gọi Zalo, xong thì có mã; bấm lần hai không gửi thêm")
def _gui():
	k = Kho()
	with _the(k):
		b = mz.luu_ban(mau=json.dumps(_mau()))
		la("mẫu đủ, không còn lỗi", b["loi"], [])
		r = mz.gui_duyet(b["name"], b["modified"])
		la("Zalo nhận", (r["ok"], r["ma_mau"], r["trang_thai"]), (1, "500", "Đã gửi Zalo"))
		la("lúc gọi Zalo bản đã ghi Đang gửi", k.moc, [["Đang gửi"]])
		nem("bấm lần hai với màn cũ", lambda: mz.gui_duyet(b["name"], b["modified"]))
		nem("mở lại rồi gửi khi đang chờ duyệt", lambda: mz.gui_duyet(b["name"]))
		nem("sửa câu chữ khi đang chờ duyệt", lambda: mz.luu_ban(b["name"], json.dumps(_mau())))
		nem("xoá bản đã gửi", lambda: mz.xoa_ban(b["name"]))
		la("Zalo nhận đúng một lần", len(k.gui()), 1)


@ca("v964 hai người cùng mở một nháp: người lưu sau trên màn cũ bị chặn, câu chữ người trước còn nguyên")
def _hai_nguoi():
	k = Kho()
	with _the(k):
		b = mz.luu_ban(mau=_mau())
		mz.luu_ban(b["name"], _mau(tieu_de="Người thứ nhất sửa"), b["modified"])
		nem("lưu đè từ màn cũ", lambda: mz.luu_ban(b["name"], _mau(tieu_de="Người thứ hai sửa"), b["modified"]))
		nem("xoá từ màn cũ", lambda: mz.xoa_ban(b["name"], b["modified"]))
		nem("gửi từ màn cũ", lambda: mz.gui_duyet(b["name"], b["modified"]))
		la("còn bản người trước", (mz.mo_ban(b["name"])["ban"]["mau"]["tieu_de"], k.gui()), ("Người thứ nhất sửa", []))
		mz.xoa_ban(b["name"], mz.mo_ban(b["name"])["ban"]["modified"])
		la("đúng mốc thì xoá được", k.bang, {})


@ca("v964 mất mạng lúc gửi: giữ Đang gửi, không cho gửi lại; Hỏi lại Zalo thấy mẫu thì nối mã, không thấy thì về Nháp")
def _mat_mang():
	for da_nhan in (True, False):
		k = Kho([{"templateId": i, "templateName": "Mẫu %d" % i} for i in range(130)])

		def dut(than, k=k, da_nhan=da_nhan):
			if da_nhan:
				k.nhan(than, "501")
			return {"error": -1, "da_gui": 1, "message": "Không gọi được Zalo"}
		k.tra_tao = dut
		with _the(k):
			b = mz.luu_ban(mau=_mau())
			r = mz.gui_duyet(b["name"])
			la("chưa chốt", (r["ok"], r["trang_thai"]), (0, "Đang gửi"))
			nem("gửi lại ngay bị chặn", lambda: mz.gui_duyet(b["name"]))
			nem("chưa đủ 2 phút", lambda: mz.hoi_lai(b["name"]))
			k.gio = BAY_GIO + dt.timedelta(seconds=121)
			r = mz.hoi_lai(b["name"])
			la("sau khi hỏi", (r["trang_thai"], r["ma_mau"]), ("Đã gửi Zalo", "501") if da_nhan else ("Nháp", ""))
			la("không gửi thêm lần nào", len(k.gui()), 1)


@ca("v964 Zalo từ chối yêu cầu: bản về Nháp kèm nguyên lời Zalo; mẫu trùng tên bị chặn trước khi gửi")
def _tu_choi():
	k = Kho([{"templateId": 1, "templateName": "Báo bánh đã sẵn sàng", "status": "ENABLE"}])
	with _the(k):
		b = mz.luu_ban(mau=_mau())
		nem("trùng tên", lambda: mz.gui_duyet(b["name"]))
		la("chưa gọi tạo mẫu", k.gui(), [])
		k.zalo = []
		k.tra_tao = lambda than: {"error": -216, "message": "Permission denied"}
		r = mz.gui_duyet(b["name"])
		la("về Nháp", (r["ok"], r["trang_thai"]), (0, "Nháp"))
		dung("giữ lời Zalo và mã", "Permission denied" in r["loi_gui"] and "-216" in r["loi_gui"])
		b2 = mz.luu_ban(mau=_mau(ten_mau="ngắn"))
		nem("còn lỗi thì không gửi", lambda: mz.gui_duyet(b2["name"]))
		la("chỉ một lượt gọi tạo", len(k.gui()), 1)


@ca("v964 mẫu bị từ chối: sửa rồi gửi lại bằng đường sửa, giữ mã cũ; mất mạng thì hỏi theo trạng thái mẫu")
def _sua():
	k = Kho()
	with _the(k):
		b = mz.luu_ban(mau=_mau())
		mz.gui_duyet(b["name"])
		k.zalo[0]["status"] = "REJECT"
		b = mz.luu_ban(b["name"], _mau(tieu_de="Đơn bánh đã sẵn sàng"))
		k.tra_tao = lambda than: {"error": -1, "da_gui": 1, "message": "đứt"} if than["template_id"] == "500" else {"error": 1}
		r = mz.gui_duyet(b["name"])
		la("đường sửa", [x[1] for x in k.gui()], ["/template/create", "/template/edit"])
		la("đang gửi, còn mã", (r["trang_thai"], r["ma_mau"]), ("Đang gửi", "500"))
		k.gio = BAY_GIO + dt.timedelta(seconds=300)
		la("Zalo vẫn ghi từ chối là chưa nhận: gửi lại được", mz.hoi_lai(b["name"])["trang_thai"], "Đã gửi Zalo")
		k.tra_tao = None
		la("gửi lại xong", mz.gui_duyet(b["name"])["ok"], 1)


@ca("v964 gửi thử: chỉ mẫu đã duyệt, số đúng, đủ ô; Zalo không gửi thì trả lý do")
def _gui_thu():
	gui = []
	mau = {"ok": 1, "trang_thai": "ENABLE", "tham_so": [{"name": "ten_khach", "type": "STRING", "maxLength": 30, "require": 1}]}
	tra = {"error": 0}
	with um.patch.object(mz, "_quyen", lambda xem=True: None), um.patch.object(mz, "_doc_mau", lambda ma: mau), um.patch.object(mz, "_cfg", lambda: None), \
		um.patch.object(frappe, "generate_hash", lambda length=8: "x" * length, create=True), um.patch.object(mz, "_gui_mau", lambda *a: gui.append(a) or tra):
		r = mz.gui_thu("123", "0900000000", json.dumps({"ten_khach": "Khách mẫu"}))
		la("đã gửi một tin", (r["ok"], len(gui), gui[0][3]), (1, 1, {"ten_khach": "Khách mẫu"}))
		dung("số trong câu báo bị che", "0900000000" not in r["sdt"] and "84900000000" not in r["sdt"])
		nem("thiếu ô", lambda: mz.gui_thu("123", "0900000000", "{}"))
		nem("số sai", lambda: mz.gui_thu("123", "123", "{}"))
		nem("mã không phải số", lambda: mz.gui_thu("abc", "0900000000", "{}"))
		mau["trang_thai"] = "PENDING_REVIEW"
		nem("mẫu chưa duyệt", lambda: mz.gui_thu("123", "0900000000", json.dumps({"ten_khach": "Khách mẫu"})))
		mau["trang_thai"], tra = "ENABLE", {"error": -118, "message": "Zalo account not existed"}
		r = mz.gui_thu("123", "0900000000", {"ten_khach": "Khách mẫu"})
		dung("không gửi được thì có lý do", r["ok"] == 0 and r["loi"])
		la("tổng số lần gọi gửi", len(gui), 2)


@ca("v964 quyền: vai chỉ xem không gửi thử, không soạn, không gửi duyệt được")
def _quyen():
	with um.patch.object(frappe, "get_roles", lambda *a, **k: ["Sales User"]):
		mz._quyen()
		for ham in (lambda: mz.gui_thu("1", "0900000000", "{}"), lambda: mz.mo_ban(), lambda: mz.luu_ban(mau={}), lambda: mz.xoa_ban("x"), lambda: mz.hoi_lai("x"), lambda: mz.gui_duyet("x")):
			nem("bị chặn", ham)
	with um.patch.object(frappe, "get_roles", lambda *a, **k: ["Stock User"]):
		nem("Kho không xem được", lambda: mz.ds())


@ca("v964 bấm chip lọc dùng lại danh sách vừa hỏi; bản đọc thiếu không được nhớ")
def _nho():
	nho = {}

	class C(object):
		def get_value(s, k):
			return nho.get(k)

		def set_value(s, k, v, expires_in_sec=None):
			nho[k] = v
	k = Kho([{"templateId": 1, "templateName": "A"}])
	with um.patch.object(frappe, "cache", lambda *a: C()), um.patch.object(mz, "_goi", lambda *a, **kw: {"error": 5, "message": "bận"}):
		mz._mau_nho(True)
		la("đọc hỏng không nhớ", nho, {})
	with um.patch.object(frappe, "cache", lambda *a: C()), um.patch.object(mz, "_goi", k.api):
		mz._mau_nho(True)
		mz._mau_nho(False)
		la("bấm chip không hỏi Zalo thêm", len(k.goi), 1)
		mz._mau_nho(True)
		la("mở lại màn thì hỏi", len(k.goi), 2)


# ------------------------------------------------------------ v1197 hình đầu tin

def _anh_gia(rong, cao, kieu="PNG", mau=(200, 30, 30), che="RGB"):
	import io

	from PIL import Image

	b = io.BytesIO()
	Image.new(che, (rong, cao), mau).save(b, kieu)
	return b.getvalue()


@ca("v1197 hình đầu tin: có hình thì đứng thay logo, không hình thì vẫn là logo; đường dẫn lạ bị chặn; bản soạn cũ không có ô hình vẫn gửi được")
def _hinh_than():
	m = mz.chuan_mau(_mau(anh=" /files/hop-tet.jpg "))
	la("giữ đường dẫn, đủ để gửi", (m["anh"], mz.loi_mau(m)), ("/files/hop-tet.jpg", []))
	la("chỉ có hình, không có logo", mz.goi_zalo(m, "S", "T", "x", "", "H")["layout"]["header"]["components"], [{"IMAGES": {"items": [{"type": "IMAGE", "media_id": "H"}]}}])
	cu = mz.chuan_mau(_mau())
	la("bản cũ", (cu["anh"], mz.loi_mau(cu), list(mz.goi_zalo(cu, "S", "T", "x")["layout"]["header"]["components"][0])), ("", [], ["LOGO"]))
	for u in ("/private/files/a.jpg", "https://vi-du.vn/a.jpg", "/files/a.pdf", "/files/a.jpg?x=1", '/files/a".jpg'):
		la("chặn " + u, len(mz.loi_mau(mz.chuan_mau(_mau(anh=u)))), 1)


@ca("v1197 chặn trước khi gửi Zalo: nút mở trang riêng của khách hoặc tin khuyến mãi mà ghi chú không có link thì không gửi được")
def _thieu_link():
	def loi(ghi_chu, den="https://vi-du.vn/banh", **d):
		return mz.loi_mau(mz.chuan_mau(_mau(ghi_chu=ghi_chu, nut=[{"loai": "1", "chu": "Xem trang", "den": den}], **d)))
	rieng, tv = "https://vi-du.vn/<link>", "https://vi-du.vn/thanh-vien#ho-so"
	for nhan, a, sai in (
		("nút trang riêng, ghi chú trống", ("", rieng), 1), ("ghi chú có chữ mà không link", ("Nút không cần đăng nhập.", rieng), 1),
		("link cụt", ("Ảnh demo: https://", rieng), 1), ("trang thành viên phải đăng nhập", ("", tv), 1),
		("có link demo", ("Demo https://vi-du.vn/files/a.jpg", rieng), 0), ("trang ai cũng mở được", ("",), 0),
	):
		la(nhan, len(loi(*a)), sai)
	la("tin khuyến mãi thiếu link", ["link chương trình" in x for x in loi("", loai_tin="3")], [True])
	la("tin khuyến mãi có link", loi("Chương trình: https://vi-du.vn/tet", loai_tin="3"), [])
	la("nút gọi điện không cần demo", mz.loi_mau(mz.chuan_mau(_mau(ghi_chu="", nut=[{"loai": "2", "chu": "Gọi tiệm", "den": "0900000000"}]))), [])


@ca("v1197 cắt hình: ảnh dọc, ngang, trong suốt đều ra JPG 16:9 dưới 500 KB, nền trong suốt thành trắng")
def _hinh_cat():
	import io
	import os

	try:
		from PIL import Image
	except ImportError:
		return  # CI tầng một không có Pillow, ca bench v1197 chạy thật

	for nhan, b in (("dọc", _anh_gia(600, 1400)), ("ngang", _anh_gia(3000, 900, "JPEG")), ("nhỏ", _anh_gia(80, 80))):
		a = Image.open(io.BytesIO(mz.cat_hinh(b)))
		la(nhan, (a.format, a.size), ("JPEG", (1200, 675)))
	a = Image.open(io.BytesIO(mz.cat_hinh(_anh_gia(1600, 900, mau=(0, 0, 0, 0), che="RGBA"))))
	dung("trong suốt thành trắng", min(a.getpixel((600, 300))) > 245)
	nhieu = io.BytesIO()
	Image.frombytes("RGB", (1200, 675), os.urandom(1200 * 675 * 3)).save(nhieu, "PNG")
	dung("ảnh nhiều chi tiết vẫn dưới 500 KB", len(mz.cat_hinh(nhieu.getvalue())) <= 500 * 1024)


@ca("v1197 gửi mẫu có hình: hình lên Zalo trước, mất hình hay Zalo không nhận hình thì chưa tạo mẫu và bản còn là nháp")
def _hinh_gui():
	for co_tep, nhan_hinh in ((True, True), (False, True), (True, False)):
		k, than = Kho(), []
		tep = type("Tep", (), {"get_content": lambda s, encodings=None: b"anh goc" if encodings == [] else "anh goc"})()
		goc = k.api

		def api(cach, duong, params=None, than_=None, tep=None, **kw):
			t = kw.get("than", than_)
			if tep and tep[0] == "hinh-dau-tin.jpg" and not nhan_hinh:
				return {"error": -1, "message": "ảnh lỗi"}
			if duong == "/template/create":
				than.append(t)
			if duong == "/upload/image":
				la("tải hình đã cắt", tep[1], b"da cat anh goc")
			return goc(cach, duong, params, t, tep)
		with _the(k):
			b = mz.luu_ban(mau=_mau(anh="/files/hop-tet.jpg"))
			lay = frappe.get_doc
			with um.patch.object(mz, "_goi", api), um.patch.object(mz, "cat_hinh", lambda b: b"da cat " + b), um.patch.object(frappe.db, "get_value", lambda dt_, loc, o=None, **kw: "F1" if co_tep and loc == {"file_url": "/files/hop-tet.jpg", "is_private": 0} else None), \
				um.patch.object(frappe, "get_doc", lambda dt_, *a, **kw: tep if dt_ == "File" else lay(dt_, *a, **kw)):
				if co_tep and nhan_hinh:
					la("Zalo nhận", mz.gui_duyet(b["name"])["ok"], 1)
					la("mẫu mang hình vừa tải", than[0]["layout"]["header"]["components"], [{"IMAGES": {"items": [{"type": "IMAGE", "media_id": "MID"}]}}])
				else:
					nem("dừng trước khi tạo mẫu", lambda: mz.gui_duyet(b["name"]))
					la("còn nháp, chưa tạo mẫu", (k.bang[b["name"]]["trang_thai"], than), ("Nháp", []))
