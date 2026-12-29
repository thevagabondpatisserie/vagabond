"""v1184 (anh Việt chọn 29/12/2026): khách trả đủ tiền đơn đặt trước thì điện thoại Sales trong ca báo, bấm mở đúng đơn.
Dữ liệu giả, không đụng site, không gửi thông báo thật."""

import os
import subprocess
from types import SimpleNamespace as NS
from unittest.mock import patch

from vagabond import bao_du_tien as b
from vagabond.khung.kiem_thu.nen import ca, dung, la

MA = "VGB2612GIA1"


@ca("v1184 chữ và link: mã đơn đứng đầu, vừa tiêu đề iPhone, không tên khách; link kèm ngày nhận")
def _chu():
	la("đủ", b.chu(MA, 593000, "2026-12-30 10:00:00"), (MA + " đủ tiền", "Khách đã trả đủ 593.000 đ. Ngày nhận 30/12. Bấm để mở đơn."))
	la("chưa có ngày", b.chu(MA, 593000), (MA + " đủ tiền", "Khách đã trả đủ 593.000 đ. Bấm để mở đơn."))
	dung("tiêu đề không quá 20 chữ", len(b.chu("VGB2612E0042", 1)[0]) <= 20)
	la("link", (b.link(MA, "2026-12-30"), b.link(MA)), ("/quan-ly-don-hang-dat-truoc?mo=%s&ngay=2026-12-30" % MA, "/quan-ly-don-hang-dat-truoc?mo=" + MA))


@ca("v1184 chỉ báo đơn còn hiệu lực, có tiền vào, không còn thiếu")
def _nen():
	o = {"status": 1, "prepaid": 593000, "con_thu": 0}
	la("báo", (b.nen_bao(o), b.nen_bao(dict(o, con_thu=-1000))), (True, True))
	la("không báo", [b.nen_bao(x) for x in (None, dict(o, con_thu=1000), dict(o, prepaid=0), dict(o, status=b.t.DA_HUY[0]), dict(o, status=b.t.DA_HUY[1]))], [False] * 5)


def _luot(gio=10, sales=("a@vi-du.test", "b@vi-du.test"), trong_ca=("b@vi-du.test",), don=None, dau=None):
	"""Chạy bao() với biên giả. Trả (kết quả, các tin đã gửi)."""
	from vagabond import chuong_chat, cua_don, thong_bao, zalo_tro_ly

	tin, dau = [], set() if dau is None else dau

	def lan_dau(khoa, giay):
		moi = khoa not in dau
		dau.add(khoa)
		return moi

	gia = NS(db=NS(get_value=lambda *a, **k: "2026-12-30 10:00:00"), utils=NS(now_datetime=lambda: NS(hour=gio)))
	with patch.object(b, "frappe", gia), patch.object(cua_don, "doc", lambda ma: don or {"status": 1, "prepaid": 593000, "con_thu": 0}), \
		patch.object(chuong_chat, "_sales", lambda: list(sales)), patch.object(chuong_chat, "_dang_lam", lambda n: set(trong_ca)), \
		patch.object(zalo_tro_ly, "_lan_dau", lan_dau), patch.object(thong_bao, "gui", lambda *a, **k: tin.append(a) or {"gui": 1}):
		return b.bao(MA), tin


@ca("v1184 ai nhận: Sales trong ca; không ai trong ca thì mọi Sales; ngoài giờ bán thì không đánh thức người đang nghỉ")
def _ai():
	ai = lambda **k: [x[0] for x in _luot(**k)[1]]  # noqa: E731
	la("trong ca", ai(), ["b@vi-du.test"])
	la("không ai trong ca", ai(trong_ca=()), ["a@vi-du.test", "b@vi-du.test"])
	la("ngoài giờ: 6h, 22h, 0h", [ai(gio=g, trong_ca=()) for g in (6, 22, 0)], [[]] * 3)
	la("ngoài giờ nhưng còn trong ca", ai(gio=22), ["b@vi-du.test"])
	la("đúng khung 7h tới trước 22h", [len(ai(gio=g, trong_ca=())) for g in (7, 21)], [2, 2])


@ca("v1184 một lần báo cho mỗi mức tiền; tăng tiền rồi khách trả tiếp thì báo lại; đơn vừa huỷ thì thôi")
def _mot_lan():
	dau, them = set(), {"status": 1, "prepaid": 700000, "con_thu": 0}
	la("lần đầu, chạy lại, trả thêm", (_luot(dau=dau)[0], _luot(dau=dau)[0], _luot(dau=dau, don=them)[0]), (1, 0, 1))
	la("đơn huỷ, đơn vừa tăng tiền", (_luot(don=dict(them, status=b.t.DA_HUY[0]))[1], _luot(don=dict(them, con_thu=5000))[1]), ([], []))
	dau = set()
	_luot(dau=dau, sales=())
	la("không có ai để báo thì không ghi dấu", dau, set())


@ca("v1184 đơn vừa trả đủ thì xếp việc báo sau khi tiền đã lưu; đơn đủ từ trước thì không xếp")
def _moc():
	from vagabond import cua_don, tin_tu_dong

	xep = []
	enq = lambda m, **k: xep.append((m, k.get("ma"), k["enqueue_after_commit"]))  # noqa: E731
	with patch.object(cua_don.frappe, "get_all", lambda *a, **k: [], create=True), patch.object(cua_don.frappe, "enqueue", enq, create=True), \
		patch.object(tin_tu_dong, "nhan_tien_ma", lambda ma: None):
		cua_don.xong_tien(MA, bao=False)
		la("đủ từ trước", [x for x in xep if "bao_du_tien" in x[0]], [])
		cua_don.xong_tien(MA)
	la("vừa đủ", [x for x in xep if "bao_du_tien" in x[0]], [("vagabond.bao_du_tien.bao", MA, True)])
	dung("hàm nền có thật", callable(b.bao))


@ca("v1184 nạp cả màn: bấm thông báo mở đúng đơn một lần, điện thoại và máy tính, đơn đã dời ngày (hanh_vi/bao_du_tien_1184.js)")
def _man():
	r = subprocess.run(["node", os.path.join(os.path.dirname(__file__), "hanh_vi", "bao_du_tien_1184.js")], capture_output=True, text=True, timeout=120)
	la(r.stdout[-2500:] + r.stderr[-800:], r.returncode, 0)
