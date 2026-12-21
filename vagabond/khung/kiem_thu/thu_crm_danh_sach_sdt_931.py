# -*- coding: utf-8 -*-
"""v931: chiến dịch lọc theo danh sách số điện thoại và tuỳ chọn gọi cả khách
chưa được hỏi đồng ý.

Anh Việt 21/12/2026: khách mua hộp Tết cũ chỉ còn số điện thoại trên Fabi
(không có món trên ERP); khách đã đồng ý nhận tin thì gửi Zalo, khách chưa
đồng ý thì đưa vào chiến dịch để Sales gọi. Mọi số trong tệp này là số giả.

Câu SQL chạy thật trên sqlite (ifnull, replace có sẵn) để chốt mệnh đề lọc
và mệnh đề đồng ý trả đúng khách, không chỉ so chuỗi.
"""

import re
import sqlite3
import types
import unittest.mock as um

from vagabond.khung.kiem_thu.nen import ca, dung, gia_lap, la, nem

gia_lap()

from vagabond import crm  # noqa: E402

HN = "2026-12-21"


# ------------------------------------------------------------ phần thuần

@ca("v931 số điện thoại dán vào: đọc 84, +84, 0084, dấu chấm, khoảng trắng; số hỏng bỏ")
def _sdt_loc():
	la("đã chuẩn", crm.sdt_loc("0900000001"), "0900000001")
	la("84", crm.sdt_loc("84900000001"), "0900000001")
	la("+84 có khoảng trắng", crm.sdt_loc("+84 900 000 001"), "0900000001")
	la("0084", crm.sdt_loc("0084900000001"), "0900000001")
	la("dấu chấm", crm.sdt_loc("0900.000.001"), "0900000001")
	la("thiếu số 0 đầu (Excel cắt)", crm.sdt_loc("900000001"), "0900000001")
	la("số Excel dạng thực", crm.sdt_loc(900000001), "0900000001")
	la("quá ngắn", crm.sdt_loc("090000"), "")
	la("quá dài", crm.sdt_loc("09000000011"), "")
	la("rỗng", crm.sdt_loc(None), "")


@ca("v931 danh sách số: tách dòng, phẩy, chấm phẩy; bỏ trùng giữ thứ tự; có trần")
def _ds_sdt():
	la("chuỗi nhiều dòng", crm.ds_sdt("0900000002\n84900000001, 0900000002;\n\nabc"),
		["0900000002", "0900000001"])
	la("danh sách", crm.ds_sdt(["0900000003", "+84900000003", "x"]), ["0900000003"])
	la("rỗng", crm.ds_sdt(None), [])
	nhieu = ["09%08d" % i for i in range(crm.SDT_TOI_DA + 10)]
	la("trần", len(crm.ds_sdt(nhieu)), crm.SDT_TOI_DA)


@ca("v931 bộ lọc giữ danh sách số và mô tả nói số lượng; không số thì không có khoá")
def _loc_sach():
	loc = crm.loc_sach({"sdt": "0900000001\n0900000002\n0900000001", "nhom": ["Trung thành"]})
	la("số đã chuẩn", loc.get("sdt"), ["0900000001", "0900000002"])
	dung("mô tả", "trong danh sách 2 số điện thoại" in crm.mo_ta_loc(loc))
	# Codex PR #907: dán số mà không số nào đọc được thì giữ khoá rỗng, không
	# để bộ lọc nở ra cả nhóm Mới.
	hong = crm.loc_sach({"sdt": ["not a phone"], "nhom": ["Mới"]})
	la("số hỏng hết: đánh dấu", hong, {"nhom": ["Mới"], "sdt_hong": 1})
	la("làm sạch lần nữa vẫn giữ dấu", crm.loc_sach(hong), hong)
	dung("ô trống gửi [] thì không đánh dấu", "sdt_hong" not in crm.loc_sach({"sdt": [], "nhom": ["Mới"]}))
	dung("mô tả báo không số nào đọc được", "không có số nào đọc được" in crm.mo_ta_loc({"sdt": "abc"}))
	dung("ô trống thì không có khoá", "sdt" not in crm.loc_sach({"sdt": ["", "  "], "nhom": ["Mới"]}))
	dung("chuỗi trống thì không có khoá", "sdt" not in crm.loc_sach({"sdt": " \n ", "nhom": ["Mới"]}))
	dung("chỉ có số vẫn là bộ lọc", bool(crm.loc_sach({"sdt": ["0900000001"]})))


@ca("v931 gọi cả khách chưa hỏi: chỉ kênh Gọi điện mở rộng, Từ chối vẫn loại, Zalo không đổi")
def _kenh():
	k = ["Gọi điện", "Zalo"]
	la("tắt: chưa hỏi không được gọi", crm.kenh_duoc_lien_he({"dy_goi": "", "dy_zalo": ""}, k), [])
	la("bật: chưa hỏi được gọi, Zalo vẫn không", crm.kenh_duoc_lien_he({"dy_goi": "", "dy_zalo": ""}, k, 1), ["Gọi điện"])
	la("bật: chữ Chưa hỏi", crm.kenh_duoc_lien_he({"dy_goi": "Chưa hỏi", "dy_zalo": "Chưa hỏi"}, k, 1), ["Gọi điện"])
	la("bật: Từ chối vẫn loại", crm.kenh_duoc_lien_he({"dy_goi": "Từ chối", "dy_zalo": "Đồng ý"}, k, 1), ["Zalo"])
	la("bật: chiến dịch không có kênh gọi thì không đổi", crm.kenh_duoc_lien_he({"dy_goi": "", "dy_zalo": ""}, ["Zalo"], 1), [])
	la("lúc gọi đọc cờ của chiến dịch", crm.kenh_lien_he_luc_nay({"dy_goi": ""}, {"kenh_goi": 1, "goi_chua_hoi": 1}), ["Gọi điện"])
	la("khách đã vào Danh sách không quảng cáo thì không gọi", crm.kenh_lien_he_luc_nay(
		{"dy_goi": "", "khong_quang_cao": 1}, {"kenh_goi": 1, "goi_chua_hoi": 1}), [])


@ca("v931 bật hay tắt gọi cả khách chưa hỏi đều đổi nội dung duyệt, phải duyệt lại")
def _duyet():
	a = crm.noi_dung_duyet({"kich_ban": "KB", "noi_dung_zalo": "Tin"})
	b = crm.noi_dung_duyet({"kich_ban": "KB", "noi_dung_zalo": "Tin", "goi_chua_hoi": 1})
	dung("khác nhau", a != b)
	la("mất duyệt khi bật cờ", crm.duyet_sau_sua(a, 1, b, 1, False), 0)
	la("cờ tắt giữ nguyên chuỗi cũ", a, "KB\n\nTin")
	la("chưa có chữ thì vẫn rỗng", crm.noi_dung_duyet({"goi_chua_hoi": 1}), "")


class D(dict):
	__getattr__ = dict.get

	def __setattr__(self, k, v):
		self[k] = v


# ------------------------------------------------------------ đường duyệt và danh sách gọi (Codex PR #907)

@ca("v931 Codex #907: giám đốc duyệt bản nháp đã bật gọi khách chưa hỏi thì giữ duyệt; đổi cờ sau duyệt thì mất")
def _duyet_hook():
	fr = crm.frappe
	tren_so = {"trang_thai": "Nháp", "kich_ban": "Kịch bản gọi khách hộp Tết", "noi_dung_zalo": "Chào {ten}",
		"kich_ban_duyet": 0, "goi_chua_hoi": 1}

	def get_value(dt_, name, cot, as_dict=False):
		# Trả đúng các cột hàm xin đọc, như cơ sở dữ liệu thật.
		return D({c: tren_so.get(c) for c in cot})

	doc = D(name="CD-1", trang_thai="Nháp", kich_ban=tren_so["kich_ban"], noi_dung_zalo=tren_so["noi_dung_zalo"],
		goi_chua_hoi=1, kich_ban_duyet=1, duyet_boi="gd", duyet_luc="x")
	doc.is_new = lambda: False
	with um.patch.object(fr.db, "get_value", get_value), um.patch.object(fr, "get_roles", lambda *a: ["Giám đốc", "System Manager"]):
		crm.kiem_sua_chien_dich(doc)
	la("duyệt giữ nguyên", doc.kich_ban_duyet, 1)
	tren_so.update(kich_ban_duyet=1, goi_chua_hoi=0)
	doc2 = D(doc, kich_ban_duyet=1)
	doc2.is_new = lambda: False
	with um.patch.object(fr.db, "get_value", get_value), um.patch.object(fr, "get_roles", lambda *a: ["Sales Manager"]):
		crm.kiem_sua_chien_dich(doc2)
	la("bật cờ sau khi duyệt bản tắt: mất duyệt", doc2.kich_ban_duyet, 0)


@ca("v931 Codex #907: danh sách gọi của Sales đọc cờ chiến dịch; khách chưa hỏi có nút Gọi, Từ chối vẫn không")
def _ds_goi():
	fr = crm.frappe
	chung = dict(chien_dich="CD-1", ten_chien_dich="Tết", trang_thai="Chưa gọi", kenh_duoc="Gọi điện",
		noi_dung_zalo="", kich_ban="KB", mua_cuoi=None, nhom="Mới", hang="", kqc=0, kenh_goi=1, kenh_zalo=0,
		goi_chua_hoi=1)
	dong = [
		dict(chung, name="L1", khach="K1", ten_khach="An", sdt="0900000001", dy_goi="", dy_zalo=""),
		dict(chung, name="L2", khach="K2", ten_khach="Bình", sdt="0900000002", dy_goi="Từ chối", dy_zalo=""),
	]

	def sql(q, ts=None, **k):
		# Cột chỉ có trong dòng trả về khi câu SELECT có lấy nó.
		co = set(re.findall(r"\b(?:\w+\.)?(\w+)\s*(?:,|\n|$)", q.split("from")[0])) | set(re.findall(r"\)\s+(\w+)", q))
		return [D({c: v for c, v in r.items() if c in co or c in ("name",)}) for r in dong]

	meta = types.SimpleNamespace(get_valid_columns=lambda: [])
	with um.patch.object(fr, "get_roles", lambda *a: ["Sales User"]), um.patch.object(fr.db, "sql", sql), \
			um.patch.object(fr, "get_meta", lambda dt_: meta, create=True):
		kq = crm.ds_goi_cua_toi()
	r = {x["name"]: x for x in kq["dong"]}
	la("chưa hỏi: có nút Gọi", (r["L1"]["kenh_duoc"], r["L1"]["ngung"]), ("Gọi điện", 0))
	la("từ chối: không gọi", (r["L2"]["kenh_duoc"], r["L2"]["ngung"]), ("", 1))
	dung("không trả cờ ra màn", "goi_chua_hoi" not in r["L1"])


# ------------------------------------------------------------ câu SQL chạy thật

def _db():
	db = sqlite3.connect(":memory:")
	db.execute("create table h (name text, sdt text, la_gop int, dy_goi text, dy_zalo text, khong_quang_cao int)")
	db.execute("create table c (name text, mobile_no text, disabled int)")
	ho = [
		# name, sdt hồ sơ, dy_goi, dy_zalo
		("KH-A", "0900000001", "Đồng ý", "Đồng ý"),
		("KH-B", "0900000002", None, None),
		("KH-C", "0900000003", "Từ chối", "Từ chối"),
		("KH-D", "", "Chưa hỏi", "Chưa hỏi"),          # hồ sơ trống số, Customer có số
		("KH-E", "0900000099", "Chưa hỏi", "Đồng ý"),  # Customer có số trong danh sách nhưng hồ sơ số khác
		("KH-F", "0900000005", "Chưa hỏi", "Chưa hỏi"),  # không trong danh sách
	]
	for n, s, g, z in ho:
		db.execute("insert into h values (?, ?, 0, ?, ?, 0)", (n, s, g, z))
	ho += []
	for n, s_, g, z in [("KH-G", "", "Chưa hỏi", ""), ("KH-H", "", "Chưa hỏi", ""), ("KH-I", "", "Chưa hỏi", "")]:
		db.execute("insert into h values (?, ?, 0, ?, ?, 0)", (n, s_, g, z))
	for n, m in [("KH-A", ""), ("KH-B", ""), ("KH-C", ""), ("KH-D", "0900.000 004"),
			("KH-E", "0900000004"), ("KH-F", ""), ("KH-G", "+84 900 000 007"), ("KH-H", "84-900-000-008"),
			("KH-I", "0084900000009")]:
		db.execute("insert into c values (?, ?, 0)", (n, m))
	return db


def _chay(db, where, ts, them=""):
	sql = "select h.name from h join c on c.name = h.name where %s%s order by h.name" % (where, them)
	return [r[0] for r in db.execute(sql.replace("%s", "?"), ts)]


@ca("v931 lọc theo danh sách số chạy trên sqlite: khớp số hồ sơ; số Customer chỉ dùng khi hồ sơ trống số")
def _sql_loc():
	db = _db()
	w, ts = crm.dieu_kien_loc(crm.loc_sach({"sdt": "84900000001\n0900000002\n0900000003\n0900000004"}), HN)
	la("đúng khách", _chay(db, w, ts), ["KH-A", "KH-B", "KH-C", "KH-D"])
	w, ts = crm.dieu_kien_loc(crm.loc_sach({"sdt": "0900000007\n0900000008\n0900000009"}), HN)
	la("số Customer còn +84, 84 có gạch, 0084 vẫn khớp (Codex PR #907)", _chay(db, w, ts), ["KH-G", "KH-H", "KH-I"])
	w, ts = crm.dieu_kien_loc(crm.loc_sach({"sdt": "abc"}), HN)
	la("dán toàn số hỏng: không khách nào", _chay(db, w, ts), [])


@ca("v931 Codex #907: lưu bộ lọc có ô số mà không số nào đọc được thì báo, không lưu")
def _luu_bo_loc():
	fr = crm.frappe
	da_luu = []
	bao = []

	def throw(msg, *a, **k):
		bao.append(msg)
		raise RuntimeError(msg)

	doc = types.SimpleNamespace(name="BL-1", insert=lambda **k: da_luu.append(1))
	with um.patch.object(fr, "get_roles", lambda *a: ["Sales Manager"]), um.patch.object(fr, "throw", throw), \
			um.patch.object(fr.db, "exists", lambda *a, **k: False), \
			um.patch.object(fr, "get_doc", lambda d: doc, create=True):
		nem("báo lỗi", lambda: crm.luu_bo_loc("Khách hộp Tết", {"sdt": ["not a phone"], "nhom": ["Mới"]}), RuntimeError)
		dung("câu báo nói rõ ô số", bao and "số điện thoại" in bao[-1])
		la("không lưu", da_luu, [])
		la("số đọc được thì lưu", crm.luu_bo_loc("Khách hộp Tết", {"sdt": ["0900000001"]}), {"ok": 1, "name": "BL-1"})


@ca("v931 mệnh đề đồng ý chạy trên sqlite: bật cờ thì gọi cả khách chưa hỏi, Từ chối vẫn loại, Zalo không đổi")
def _sql_dong_y():
	db = _db()
	w, ts = crm.dieu_kien_loc(crm.loc_sach({"sdt": "0900000001\n0900000002\n0900000003\n0900000004"}), HN)
	tat = " and " + crm.menh_de_dong_y(["Gọi điện", "Zalo"])
	bat = " and " + crm.menh_de_dong_y(["Gọi điện", "Zalo"], 1)
	la("cờ tắt: chỉ khách đã đồng ý", _chay(db, w, ts, tat), ["KH-A"])
	la("cờ bật: thêm khách chưa hỏi, ô trống cũng là chưa hỏi", _chay(db, w, ts, bat), ["KH-A", "KH-B", "KH-D"])
	la("chỉ Zalo: cờ không mở rộng", _chay(db, w, ts, " and " + crm.menh_de_dong_y(["Zalo"], 1)), ["KH-A"])
