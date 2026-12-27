"""v1103: ảnh món lấy từ Pancake không bắt khách chờ khi bản nhớ quá nửa tiếng (27/12/2026).

Trước đây bản nhớ của mọi món hết hạn cùng lúc, người mở trang khách đầu tiên chờ hỏi Pancake từng món."""
import json
import pickle
import types
import unittest.mock as um

from vagabond import kiem_banh as kb
from vagabond.khung.kiem_thu.nen import ca, dung, la


class _Kho:
	"""Redis giả đủ các lệnh kiem_banh dùng, hết hạn theo đồng hồ của ca."""

	def __init__(self, gio):
		self.gio, self.het, self.doi, self.truoc_ghi = gio, {}, {}, None
		self.d, self.han, self.tap, self.khoa = {}, {}, set(), set()

	def get_value(self, k, expires=False):
		return self.d.get(k) if self.gio() < self.het.get(k, 0) else None

	def dat(self, k, v, ttl):
		self.d[k], self.han[k], self.het[k] = v, ttl, self.gio() + ttl
		self.doi[k] = self.doi.get(k, 0) + 1

	def get(self, k):
		v = self.get_value(k)
		return None if v is None else pickle.dumps(v)

	def pipeline(self):
		return _Ong(self)

	def delete_value(self, k):
		self.d.pop(k, None)
		self.doi[k] = self.doi.get(k, 0) + 1
		self.khoa.discard(k)

	def make_key(self, k):
		return k

	def set(self, k, v, nx=False, ex=None):
		if nx and k in self.khoa:
			return None
		self.khoa.add(k)
		return True

	def sadd(self, k, v):
		self.tap.add(v)

	def spop(self, k):
		return self.tap.pop().encode() if self.tap else None


class _Ong:
	"""Đường ống Redis giả: khoá đang canh mà đổi trước execute thì bỏ lượt ghi, như WatchError thật."""

	def __init__(self, kho):
		self.kho, self.lenh = kho, []

	def __enter__(self):
		return self

	def __exit__(self, *a):
		return False

	def watch(self, k):
		self.k, self.moc = k, self.kho.doi.get(k, 0)

	def get(self, k):
		return self.kho.get(k)

	def multi(self):
		pass

	def set(self, k, v, ex=None):
		self.lenh.append((k, pickle.loads(v), ex))

	def execute(self):
		chen, self.kho.truoc_ghi = self.kho.truoc_ghi, None
		if chen:
			chen()
		if self.kho.doi.get(self.k, 0) != self.moc:
			raise RuntimeError("WatchError")
		for x in self.lenh:
			self.kho.dat(*x)


class _The:
	"""Một tiệm giả: đồng hồ, Pancake, Redis, hàng đợi."""

	def __init__(self):
		self.gio, self.kho, self.hoi, self.xep, self.tra = 1000000.0, _Kho(lambda: self.gio), [], [], None
		self.anh, self.giua = "https://pc/cu.jpg", None
		self.c = types.SimpleNamespace(pancake_shop_id="GIA")

	def get(self, url, params=None, timeout=None):
		ma = params["search"]
		self.hoi.append(ma)
		if self.giua:
			self.giua()
		if isinstance(self.tra, Exception):
			raise self.tra
		than = self.tra if self.tra is not None else {"data": [{"display_id": ma, "images": [self.anh], "product": {"note_product": "Mô tả"}}]}
		return types.SimpleNamespace(json=lambda: than)

	def __enter__(self):
		self.vs = [um.patch.multiple(kb, _mang=lambda: self, cache_get=self.kho.get_value, cfg=lambda: self.c,
				key=lambda *a: "k", time=types.SimpleNamespace(time=lambda: self.gio), create=True),
			um.patch.object(kb.frappe, "cache", lambda: self.kho, create=True),
			um.patch.object(kb.frappe, "local", types.SimpleNamespace(cache={}), create=True),
			um.patch.object(kb.frappe, "enqueue", lambda *a, **k: self.xep.append(a[0]), create=True)]
		for v in self.vs:
			v.start()
		return self

	def __exit__(self, *a):
		for v in reversed(self.vs):
			v.stop()

	def anh_cua(self, ma):
		return kb._sp_pancake(self.c, "k", ma)["anhs"]


@ca("v1103 ảnh món: quá nửa tiếng khách nhận ngay bản đang nhớ, không hỏi Pancake; cả trang xếp đúng một việc nền")
def _():
	with _The() as t:
		for ma in ("A1", "A2", "A3"):
			la("lần đầu", t.anh_cua(ma), ["https://pc/cu.jpg"])
		la("lần đầu hỏi Pancake", t.hoi, ["A1", "A2", "A3"])
		t.gio += kb.CACHE_SP_GIAY - 1
		t.anh_cua("A1")
		la("còn trong nửa tiếng: không hỏi, không xếp", (len(t.hoi), t.xep), (3, []))
		t.gio += 2
		t.anh = "https://pc/moi.jpg"
		la("quá nửa tiếng vẫn trả ngay", [t.anh_cua(m) for m in ("A1", "A2", "A3")], [["https://pc/cu.jpg"]] * 3)
		la("khách không chờ Pancake, một việc nền", (len(t.hoi), t.xep), (3, ["vagabond.kiem_banh.hoi_lai_sp_nen"]))
		kb.hoi_lai_sp_nen()
		la("việc nền hỏi đủ ba mã", sorted(t.hoi[3:]), ["A1", "A2", "A3"])
		la("khách kế tiếp thấy ảnh mới", [t.anh_cua(m) for m in ("A1", "A2", "A3")], [["https://pc/moi.jpg"]] * 3)
		la("không xếp thêm", len(t.xep), 1)
		t.gio += kb.CACHE_SP_GIAY + 1
		t.anh_cua("A2")
		la("nửa tiếng sau xếp được việc mới", len(t.xep), 2)


@ca("v1103 ảnh món: Pancake lỗi thì giữ ảnh đang có, 10 phút sau mới hỏi lại")
def _():
	for loi in (TimeoutError("quá giờ"), {"success": False, "message": "quá lượt"}):
		with _The() as t:
			t.anh_cua("A1")
			t.gio += kb.CACHE_SP_GIAY + 1
			t.tra = loi
			t.anh_cua("A1")
			kb.hoi_lai_sp_nen()
			la("ảnh còn nguyên", t.anh_cua("A1"), ["https://pc/cu.jpg"])
			la("chưa xếp lại ngay", len(t.xep), 1)
			t.gio += kb.CACHE_SP_LOI_GIAY + 1
			t.anh_cua("A1")
			la("sau 10 phút xếp lại", len(t.xep), 2)


@ca("v1103 ảnh món: trả lời không có danh sách là lỗi, chỉ nhớ 10 phút chứ không nhớ thành món không ảnh")
def _():
	with _The() as t:
		t.tra = {"success": False}
		la("rỗng", t.anh_cua("A1"), [])
		la("hạn 10 phút", t.kho.han["vgb:sp:A1"], kb.CACHE_SP_LOI_GIAY)
		t.tra = {"data": []}
		la("món không có bên Pancake", t.anh_cua("A2"), [])
		dung("nhớ như thường", json.loads(t.kho.d["vgb:sp:A2"]).get("luc"))


@ca("v1103 ảnh món: người bấm lấy bản mới giữa lúc việc nền đang hỏi thì việc nền không ghi đè")
def _():
	with _The() as t:
		t.anh_cua("A1")
		t.gio += kb.CACHE_SP_GIAY + 1
		t.anh_cua("A1")
		t.giua = lambda: t.kho.delete_value("vgb:sp:A1")
		kb.hoi_lai_sp_nen()
		dung("bản đã xoá không sống lại", t.kho.get_value("vgb:sp:A1") is None)
		t.giua = None
		t.anh_cua("A1")
		t.gio += kb.CACHE_SP_GIAY + 1
		t.anh_cua("A1")
		moi = json.dumps({"anhs": ["https://pc/tay.jpg"], "mo_ta": "", "luc": t.gio})
		t.giua = lambda: t.kho.dat("vgb:sp:A1", moi, 9)
		kb.hoi_lai_sp_nen()
		la("bản người vừa lấy còn nguyên", t.kho.get_value("vgb:sp:A1"), moi)


@ca("v1103 ảnh món: bản mới chen vào đúng lúc sắp ghi thì cả việc nền lẫn lượt khách mở lạnh đều không ghi đè (Codex #1089)")
def _():
	for lanh in (False, True):
		with _The() as t:
			if not lanh:
				t.anh_cua("A1")
				t.gio += kb.CACHE_SP_GIAY + 1
				t.anh_cua("A1")
			moi = json.dumps({"anhs": ["https://pc/tay.jpg"], "mo_ta": "", "luc": t.gio + 1})
			t.kho.truoc_ghi = lambda: (t.kho.delete_value("vgb:sp:A1"), t.kho.dat("vgb:sp:A1", moi, 999))
			t.anh_cua("A1") if lanh else kb.hoi_lai_sp_nen()
			dung("có chen thật", t.kho.truoc_ghi is None)
			la("bản người vừa lấy còn nguyên", t.kho.get_value("vgb:sp:A1"), moi)


@ca("v1103 ảnh món: khách mở lạnh gặp Pancake lỗi không đè lên bản tốt vừa có")
def _():
	with _The() as t:
		moi = json.dumps({"anhs": ["https://pc/tay.jpg"], "mo_ta": "", "luc": t.gio})
		t.tra = TimeoutError("quá giờ")
		t.giua = lambda: t.kho.dat("vgb:sp:A1", moi, 999)
		la("lượt lỗi", t.anh_cua("A1"), [])
		la("bản tốt còn", t.kho.get_value("vgb:sp:A1"), moi)


@ca("v1103 ảnh món: bản nhớ kiểu cũ (chưa có mốc giờ) vẫn đọc được, hàng đợi hỏng thì khách vẫn có ảnh")
def _():
	with _The() as t:
		t.kho.dat("vgb:sp:A1", json.dumps({"anhs": ["https://pc/cu.jpg"], "mo_ta": ""}), 9)
		la("đọc được", (t.anh_cua("A1"), t.hoi, t.xep), (["https://pc/cu.jpg"], [], []))
		t.anh_cua("A2")
		t.gio += kb.CACHE_SP_GIAY + 1

		def hong(*a, **k):
			raise RuntimeError("hàng đợi hỏng")
		with um.patch.object(kb.frappe, "enqueue", hong, create=True):
			la("vẫn có ảnh", t.anh_cua("A2"), ["https://pc/cu.jpg"])
