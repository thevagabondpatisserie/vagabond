"""v1080 (anh Việt 26/12/2026: đưa hết tin Facebook về Chat tư vấn khách): nhận thẳng từ Meta thì khách mới
chỉ hiện "Khách Facebook". Trang còn nối Pancake thì lấy tên, ảnh ở đó. Mã, tên đều bịa."""

import unittest.mock as um

from vagabond.khung.kiem_thu.nen import Doi, ca, gia_lap, la

frappe = gia_lap()

TRANG = "100200300"


def _cd(**k):
	return Doi(dict({"bat": 1, "fb_nhan": 1, "fb_nguon": "Meta", "ig_nguon": "Meta"}, **k))


def _luot(c, ten, khai=(TRANG, "tok"), loi=None, bo=None, luc=1000000.0):
	"""Chạy cả lượt quet() với Pancake giả. ten: mã khách -> tên Pancake đang có."""
	from vagabond import hop_thu_khach as H
	from vagabond import pancake_tin as pt

	ghi, loc, quet_kenh = [], [], []
	bo = {} if bo is None else bo
	ds = [Doi({"name": "H" + k, "ma_khach_kenh": k, "pc_hoi_thoai": ""}) for k in ten]

	def goi(pt_, duong, tok, params=None, than=None, phien="v1"):
		k = duong.split("/")[3].split("_")[1]
		if ten[k] is loi:
			raise pt.LoiTuChoi("chưa có hội thoại")
		return {"messages": [], "customers": [{"fb_id": k, "name": ten[k]}]}
	ca_ = um.Mock(get_value=lambda k: bo.get(k), set_value=lambda k, v, **kw: bo.__setitem__(k, v))
	db = um.Mock(sql=lambda *a, **k: [[1]])
	with um.patch.object(H, "cd", lambda: c), um.patch.object(pt, "_khai", lambda c_, k: khai), um.patch.object(pt, "_goi", goi), \
			um.patch.object(pt, "_quet_kenh", lambda c_, k, han: quet_kenh.append(k) or 0), um.patch.object(pt, "_bao", lambda *a: None), \
			um.patch.object(pt, "_ghi_ho_so", lambda H_, ma, hs: ghi.append((ma, hs.get("ten", "")))), \
			um.patch.object(pt, "add_to_date", lambda d, seconds=0: ("truoc", seconds), create=True), \
			um.patch.object(pt.frappe, "get_all", lambda *a, **k: loc.append(k["filters"]) or [x for x in ds if x.name not in (k["filters"].get("name") or ["", []])[1]], create=True), \
			um.patch.object(pt.time, "time", lambda: luc), \
			um.patch.object(pt.frappe, "flags", {}, create=True), um.patch.object(pt.frappe, "local", um.Mock(site="gia"), create=True), \
			um.patch.object(pt.frappe, "cache", lambda: ca_, create=True), um.patch.object(pt.frappe, "db", db, create=True):
		pt.quet()
	return ghi, loc, bo, quet_kenh


@ca("v1080 Facebook nhận thẳng từ Meta: khách mới vẫn có tên nhờ Pancake, và KHÔNG đọc tin từ Pancake lần nữa")
def _co_ten():
	ghi, loc, _bo, quet_kenh = _luot(_cd(), {"71": "Khách Giả"})
	la("tên", ghi, [("H71", "Khách Giả")])
	la("không quét tin", quet_kenh, [])
	la("chờ Pancake có hội thoại", loc[0].get("creation"), ["<", ("truoc", -60)])


@ca("v1080 Pancake chưa có tên hay chưa có hội thoại thì để dành hỏi lại, không đánh dấu đã hỏi")
def _de_danh():
	ghi, _l, bo, _q = _luot(_cd(), {"71": "", "72": None, "73": "Khách Ba"})
	la("chỉ ghi người có tên", ghi, [("H73", "Khách Ba")])
	la("để dành", [sorted(v) for v in bo.values()], [["H71", "H72"]])


@ca("v1080 Pancake có tên trễ vài phút thì tên hiện sau vài phút, không phải sáu giờ; khách mới tới sau không đẩy lùi khách trước (Codex #1060)")
def _hoi_lai_som():
	from vagabond.pancake_tin import HOI_LAI

	bo = {}
	_luot(_cd(), {"71": ""}, bo=bo, luc=1000.0)
	la("chưa tới hạn thì chưa hỏi", _luot(_cd(), {"71": "Khách Giả", "72": ""}, bo=bo, luc=1030.0)[0], [])
	la("tới hạn thì có tên", _luot(_cd(), {"71": "Khách Giả", "72": ""}, bo=bo, luc=1061.0)[0], [("H71", "Khách Giả")])
	bo, luc, moc = {}, 1000.0, []
	for _i in range(8):
		_luot(_cd(), {"71": ""}, bo=bo, luc=luc)
		moc.append(list(bo.values())[0]["H71"][0] - luc)
		luc += moc[-1] + 1
	la("giãn dần, có trần", moc, list(HOI_LAI) + [HOI_LAI[-1]] * 2)


@ca("v1080 không mượn tên khi: tắt nhận Facebook, tắt màn chat, chưa khai Pancake; nguồn Pancake giữ nguyên cách cũ")
def _khong_muon():
	for ten, c, khai in (("tắt nhận", _cd(fb_nhan=0), (TRANG, "tok")), ("tắt chat", _cd(bat=0), (TRANG, "tok")),
			("chưa có mã", _cd(), (TRANG, "")), ("chưa có trang", _cd(), ("", "tok"))):
		la(ten, _luot(c, {"71": "Khách Giả"}, khai)[:2], ([], []))
	ghi, loc, bo, quet_kenh = _luot(_cd(fb_nguon="Pancake"), {"71": "", "72": "Khách Hai"})
	la("nguồn Pancake", (quet_kenh, ghi, bo, "creation" in loc[0], len(loc)), (["facebook"], [("H71", ""), ("H72", "Khách Hai")], {}, False, 1))
