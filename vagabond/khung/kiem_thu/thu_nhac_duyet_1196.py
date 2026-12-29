# -*- coding: utf-8 -*-
"""v1196 (anh Việt 29/12/2026): nhắc người phụ trách duyệt đơn nhân sự trong 24 giờ, nhắc tới khi duyệt; ghim app ra màn
hình chính không bị báo đổi thiết bị; tiêu đề ở Việc cần làm có dấu. Dữ liệu trong ca là dữ liệu giả."""
import os
import re
import subprocess

from vagabond.khung.kiem_thu.nen import ca, dung, gia_lap, la

gia_lap()
from vagabond import cham_cong as cc  # noqa: E402
from vagabond import nhac_duyet_ns as nd  # noqa: E402
from vagabond import yeu_cau_ns as yc  # noqa: E402

DAY = os.path.dirname(os.path.abspath(__file__))
L = cc.luc
CD = {"bo_phan": {"BEP": {"phu_trach": ["bep@x.test"]}, "QUAY": {"phu_trach": []}, "KHO": {"phu_trach": []}},
	"diem": [{"ma": "d1", "phu_trach": "d1@x.test"}],
	"quyen": {"gan@x.test": {"duyet": 1, "bo_phan": ["KHO"]}, "xem@x.test": {"bang_cong": 1, "bo_phan": ["KHO"]}, "het@x.test": {"duyet": 1, "bo_phan": []}}}
GD, KT = {"gd@x.test"}, {"kt@x.test"}
BAT = {"bep@x.test", "d1@x.test", "gan@x.test", "xem@x.test", "het@x.test", "gd@x.test", "kt@x.test"}


def _r(ma="Y1", tao="2026-12-28 09:00:00", nhac=None, **o):
	return dict({"name": ma, "loai": "bo_sung", "ho_ten": "Mẫu An", "bo_phan": "BEP", "diem": "", "ngay": "2026-12-28",
		"trang_thai": yc.CHO_DUYET, "nguoi_gui": "nv@x.test", "creation": tao, "nhac_luc": nhac}, **o)


@ca("v1196 ai được nhắc: phụ trách bộ phận, rồi phụ trách điểm, rồi người gán Duyệt đúng bộ phận, sau cùng giám đốc; không nhắc người gửi, tài khoản khoá; cấp 2 và tăng ca đúng người")
def _ai():
	n = lambda bat=BAT, **o: nd.nguoi_nhan(CD, _r(**o), GD, KT, bat)
	la("bộ phận", n(diem="d1"), {"bep@x.test"})
	la("chưa có phụ trách bộ phận", n(bo_phan="QUAY", diem="d1"), {"d1@x.test"})
	la("người được gán, không gồm người chỉ xem bảng công và người gán toàn tiệm", n(bo_phan="KHO"), {"gan@x.test"})
	la("không còn ai", n(bo_phan="QUAY"), GD)
	la("chính người phụ trách gửi", n(nguoi_gui="bep@x.test"), GD)
	la("phụ trách đã khoá tài khoản", n(bat=BAT - {"bep@x.test"}), GD)
	la("giám đốc gửi, không ai phụ trách", n(bo_phan="QUAY", nguoi_gui="gd@x.test"), KT)
	la("cấp 2", n(trang_thai=yc.CHO_CAP_2), GD | KT)
	la("tăng ca cấp 1, cấp 2, không ai phụ trách", (n(loai="tang_ca"), n(loai="tang_ca", trang_thai=yc.CHO_CAP_2), n(loai="tang_ca", bo_phan="QUAY")), ({"bep@x.test"}, KT, KT))


@ca("v1196 nhịp nhắc: có đơn là nhắc, 3 giờ một lần, đúng lúc quá 24 giờ thì nhắc, sau đó mỗi giờ; đêm không rung")
def _nhip():
	t = lambda nhac, bg: nd.toi_nhac(_r(nhac=nhac), L(bg))
	la("chưa nhắc", t(None, "2026-12-28 09:01:00"), True)
	la("ba giờ", [t("2026-12-28 09:00:00", x) for x in ("2026-12-28 11:59:59", "2026-12-28 12:00:00")], [False, True])
	la("vừa quá hạn", [t("2026-12-29 08:30:00", x) for x in ("2026-12-29 08:59:59", "2026-12-29 09:00:00")], [False, True])
	la("đã quá hạn", [t("2026-12-29 09:00:00", x) for x in ("2026-12-29 09:59:59", "2026-12-29 10:00:00")], [False, True])
	la("giờ rung", [nd.trong_gio(L("2026-12-29 %s:00" % x)) for x in ("06:59", "07:00", "20:59", "21:00", "00:00")], [False, True, True, False, False])
	h = lambda bg: nd.chu_han(_r(), L(bg))
	la("chip", [(h(x)["tre"], h(x)["chu"]) for x in ("2026-12-28 09:00:00", "2026-12-29 08:30:00", "2026-12-29 09:00:00", "2026-12-29 14:10:00", "2026-12-31 10:00:00")],
		[(0, "Còn 24 giờ"), (0, "Còn dưới 1 giờ"), (1, "Quá hạn"), (1, "Quá hạn 5 giờ"), (1, "Quá hạn 2 ngày")])


@ca("v1196 một người nhiều đơn chỉ nhận MỘT tin ghi hết đơn; bộ phận khác chưa tới lượt không bị rung lây; đơn chung thì cùng nhắc")
def _gom():
	bg = L("2026-12-28 10:00:00")
	ds = [_r("Y1"), _r("Y2", nhac="2026-12-28 09:30:00"), _r("Y3", nhac="2026-12-28 09:30:00"), _r("Y4", nhac="2026-12-28 09:30:00")]
	nhan = {"Y1": {"a"}, "Y2": {"a", "b"}, "Y3": {"b"}, "Y4": {"c"}}
	la("gom", {u: [r["name"] for r in x] for u, x in nd.gom(ds, nhan, bg).items()}, {"a": ["Y1", "Y2"], "b": ["Y2", "Y3"]})
	la("chưa ai tới lượt", nd.gom(ds[1:], nhan, bg), {})
	la("đơn không có ai nhận thì thôi", nd.gom([_r("Y9")], {"Y9": set()}, bg), {})


@ca("v1196 chữ trên thông báo: tên người gửi đứng đầu khi có đơn mới; nhắc lại nhiều đơn thì số đơn đứng đầu; không lộ lý do xin nghỉ ra màn hình khoá")
def _chu():
	bg = L("2026-12-28 10:00:00")
	la("một đơn", nd.soan([_r(ly_do="Đi khám bệnh", loai="nghi")], bg), ("Mẫu An", "Xin nghỉ · Thứ Hai 28/12\nCòn 23 giờ, bấm để duyệt hoặc từ chối", "Y1"))
	cu = _r("Y0", "2026-12-26 09:00:00", "2026-12-28 08:00:00", ho_ten="Mẫu Bình")
	td, than, ma = nd.soan([_r(), cu], bg)
	la("đơn mới đứng đầu", (td, ma, than.split("\n")[-1]), ("Mẫu An", "Y1", "Còn 1 đơn khác chờ bạn duyệt, 1 đơn quá 24 giờ"))
	nhieu = [_r("Z%d" % i, "2026-12-26 0%d:00:00" % i, "2026-12-28 08:00:00", ho_ten="Mẫu %d" % i) for i in range(1, 7)]
	la("nhắc lại", nd.soan(nhieu, bg), ("6 đơn chờ duyệt", "6 đơn đã quá 24 giờ\nMẫu 1, Mẫu 2, Mẫu 3, Mẫu 4 và 2 người nữa", "Z1"))
	dung("mọi loại đơn đều có tên có dấu", all(re.search(r"[^\x00-\x7f]", cc.TEN_YC[k]) for k in yc.NHOM))
	la("tin tổng", nd.soan_tong([("Quầy", 1), ("Bếp", 3)]), ("4 đơn quá 24 giờ", "Đơn nhân sự chưa ai duyệt:\nBếp: 3 đơn\nQuầy: 1 đơn"))


@ca("v1196 ghim app ra màn hình chính: mã app mới mà cookie là máy ĐÃ DUYỆT của chính người này thì vẫn là máy cũ; cookie của người khác, máy bị từ chối, đang chờ, cookie hỏng thì không cứu; mã app đã bị từ chối thì cookie không lật lại")
def _ghim():
	cu, moi, la_ = "a" * 48, "b" * 48, "c" * 48
	m = cc.ma_thiet_bi
	ds = lambda *x: [{"ma": m(a), "trang_thai": t} for a, t in x]
	tt = lambda tb, ck, d: cc.chon_ma_tb(tb, ck, d)[2]
	ok = ds((cu, "Đã duyệt"))
	la("trước đây là máy mới", cc.tinh_trang_tb(m(moi), ok), "moi")
	la("nay nhận ra máy cũ", cc.chon_ma_tb(moi, cu, ok), (cu, m(cu), "dung"))
	la("app mất bộ nhớ hẳn", tt("", cu, ok), "dung")
	la("đổi điện thoại thật", cc.chon_ma_tb(moi, "", ok), (moi, m(moi), "moi"))
	la("cookie lạ, hỏng", [tt(moi, x, ok) for x in (la_, "x", "'; drop", None)], ["moi"] * 4)
	la("cookie là máy chờ duyệt, bị từ chối", [tt(moi, cu, ds((cu, t), (la_, "Đã duyệt"))) for t in ("Chờ duyệt", "Từ chối")], ["moi", "moi"])
	la("mã app đã biết thì theo mã app", [tt(moi, cu, ok + ds((moi, t))) for t in ("Từ chối", "Chờ duyệt", "Đã duyệt")], ["tu_choi", "cho", "dung"])
	la("người chưa có máy nào, cookie của người khác", tt(moi, cu, []), "dau")


@ca("v1196 thẻ duyệt Thiết bị mới nói rõ máy gì, có giống máy đã đăng ký không")
def _may():
	saf = "Mozilla/5.0 (iPhone; CPU iPhone OS 18_7 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/26.0 Mobile/15E148 Safari/604.1"
	cr = "Mozilla/5.0 (iPhone; CPU iPhone OS 26_6 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) CriOS/140.0 Mobile/15E148 Safari/604.1"
	an = "Mozilla/5.0 (Linux; Android 10; K) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0 Mobile Safari/537.36"
	a1, a2 = ("Mozilla/5.0 (Linux; Android 14; %s Build/UP1A) Chrome/1" % x for x in ("SM-A556E", "V2204"))
	la("tên máy", [cc.ten_may(x) for x in (saf, cr, an, a1, "Mozilla/5.0 (Linux; Android 10; vi-vn) x", "Mozilla/5.0 (Windows NT 10.0)", "", None)],
		["iPhone, mở bằng Safari", "iPhone, mở bằng Chrome", "Android, mở bằng Chrome", "Android SM-A556E, mở bằng Chrome", "Android", "Máy tính Windows", "Máy khác", "Máy khác"])
	giong = lambda moi, *cu: "Cùng loại" in cc.so_may(moi, cu)[1]
	la("ghim app", cc.so_may(saf + cc.GHIM, [saf])[0], "iPhone, mở từ app ghim ở màn hình chính")
	la("cùng iPhone, hai trình duyệt khai hai số iOS", (giong(saf, cr), giong(cr + cc.GHIM, saf)), (True, True))
	la("Android giấu mẫu thì chưa chắc khác, hai mẫu rõ ràng thì khác", (giong(an, a1), giong(a1, a1), giong(a1, a2)), (True, True, False))
	dung("nhắc hỏi nhân viên", "Hỏi nhân viên" in cc.so_may(saf, [saf])[1])
	la("khác máy", cc.so_may(an, [saf, cr]), ("Android, mở bằng Chrome", "Khác máy đã đăng ký: iPhone."))
	la("chưa có máy", cc.so_may(saf, []), ("iPhone, mở bằng Safari", ""))


@ca("v1196 màn: hộp nhắc, nhịp 15 phút, mở đúng đơn từ thông báo, Việc cần làm không còn chữ không dấu")
def _man():
	r = subprocess.run(["node", os.path.join(DAY, "hanh_vi", "nhac_duyet_1196.js")], capture_output=True, text=True, timeout=90)
	la(r.stdout[-2500:] + r.stderr[-1500:], r.returncode, 0)
	dung("đủ số ca", re.search(r"5 ca dat, 0 ca hong", r.stdout))
