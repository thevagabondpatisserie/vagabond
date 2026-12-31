# -*- coding: utf-8 -*-
"""Món mới tự lan (anh Việt 31/12/2026): ba câu hỏi, hạn việc, nhắc ai. Dữ liệu giả."""

from datetime import date, timedelta

from vagabond.khung.kiem_thu.nen import ca, dung, gia_lap, la

gia_lap()

from vagabond import bang_tin_thuan as BT, mon_moi_thuan as T  # noqa: E402

NAY = date(2027, 1, 5)
D = lambda n: NAY + timedelta(days=n)  # noqa: E731
MON = {"ten": "Bánh Tháp Su Mẫu", "anh": "/files/a.jpg", "thanh_phan": "Vỏ su; Kem vani; Caramel; Hoa hồng", "sizes": [{"k": "cm:16", "ngan": "Size 16cm", "ma": "BAMA1", "gia": 850000}, {"k": "cm:20", "ngan": "Size 20cm", "ma": "BAMA2", "gia": 1250000}]}
KHAC = [{"ten": "Bánh Mẫu %d" % i, "ma": "K%d" % i} for i in range(6)] + [{"ten": "bánh tháp su mẫu", "ma": "K9"}]


@ca("v1331 ba câu hỏi: mỗi câu đúng một đáp án đúng, đáp án nhiễu không trùng cái đúng, không lộ cái nào đúng; thiếu ảnh, thành phần, giá thì bỏ đúng câu đó; 200 lượt trộn")
def _cau():
	for hat in range(200):
		ds = {c["cau"]: c for c in T.cau_hoi(MON, KHAC, ["Vani", "Kem vani đậm", "Matcha", "caramel", "Xoài"], hat)}
		la("đủ ba câu", list(ds), ["ten", "tp", "gia"])
		ten = [T.chu(x["ma"]) for x in ds["ten"]["chon"]]
		dung("một tên đúng trong bốn tên khác nhau", len(set(ten)) == 4 and ten.count(T.chu(MON["ten"])) == 1)
		tp = [x["ma"] for x in ds["tp"]["chon"]]
		dung("ba thật ba nhiễu", len(set(tp)) == 6 and sum(x in MON["thanh_phan"].split("; ") for x in tp) == 3 and not {"Vani", "Kem vani đậm", "caramel"} & set(tp))
		g = ds["gia"]
		dung_gia = {s["k"]: str(s["gia"]) for s in MON["sizes"]}[g["k"]]
		dung("một giá đúng trong bốn giá", len({x["ma"] for x in g["chon"]}) == 4 and [x["ma"] for x in g["chon"]].count(dung_gia) == 1 and all(int(x["ma"]) > 0 for x in g["chon"]))
		dung("không gửi kèm đáp án", all(set(x) == {"ma", "ten", "phu"} for c in ds.values() for x in c["chon"]) and not any("dung" in c for c in ds.values()))
		kq = T.cham(MON, {"ten": MON["ten"], "tp": [x for x in tp if x in MON["thanh_phan"]], "gia": {"k": g["k"], "gia": dung_gia}}, list(ds))
		dung("trả lời theo đáp án thì đúng cả", all(x[0] for x in kq.values()))
	c = lambda **k: [x["cau"] for x in T.cau_hoi(dict(MON, **k), KHAC, [], 1)]  # noqa: E731
	la("thiếu dữ liệu", [c(thanh_phan=""), c(sizes=[dict(MON["sizes"][0], gia=0)]), c(anh=""), [x["cau"] for x in T.cau_hoi(MON, [], [], 1)]], [["ten", "gia"], ["ten", "tp"], ["ten", "tp", "gia"], ["tp", "gia"]])
	la("món rẻ vẫn ra bốn giá", len(T.cau_hoi(dict(MON, sizes=[dict(MON["sizes"][0], gia=5000)]), KHAC, [], 1)[2]["chon"]), 4)
	la("cùng người cùng ngày thì cùng đề", T.cau_hoi(MON, KHAC, [], "a|b"), T.cau_hoi(MON, KHAC, [], "a|b"))


@ca("v1331 chấm: thiếu, thừa, sai size, dữ liệu lạ thì KHÔNG được tính là đúng")
def _cham():
	x = lambda c, v: T.cham(MON, {c: v}, [c])[c][0]  # noqa: E731
	la("tên", [x("ten", v) for v in ("bánh tháp su MẪU", "Bánh khác", "", None, ["a"])], [True] + [False] * 4)
	la("thành phần", [x("tp", v) for v in (["Vỏ su", "Caramel", "Hoa hồng"], ["Vỏ su", "Caramel"], ["Vỏ su", "Vỏ su", "vỏ su"], ["Vỏ su", "Caramel", "Matcha"], ["Vỏ su", "Kem vani", "Caramel", "Hoa hồng"], "Vỏ su", None)], [True] + [False] * 6)
	la("giá", [x("gia", v) for v in ({"k": "cm:16", "gia": "850000"}, {"k": "cm:20", "gia": "850000"}, {"k": "cm:16", "gia": None}, {"k": "la", "gia": "850000"}, "850000", None)], [True] + [False] * 5)
	la("không trả lời gì", [v[0] for v in T.cham(MON, None, ["ten", "tp", "gia"]).values()], [False] * 3)


@ca("v1331 hạn việc đếm lùi từ ngày mở bán, KHÔNG đặt hạn trong quá khứ; ngày trống hay đã qua thì một tuần nữa")
def _han():
	la("đủ ngày", [(T.han_viec(v[0], D(7), NAY) - D(7)).days for v in T.VIEC], [-5, -5, -3, -2, -1, -1, 0])
	la("gấp", [T.han_viec(v[0], D(1), NAY) for v in T.VIEC], [D(0)] * 6 + [D(1)])
	la("ngày mở bán", [T.ngay_mo_ban(x, NAY) for x in (D(3), NAY, D(-1), None)], [(D(3), 0), (NAY, 0), (D(7), 1), (D(7), 1)])
	la("mỗi việc có bộ phận", {v[1] for v in T.VIEC}, set(T.PHONG) & set(T.TEN_BP))


@ca("v1331 món thêm size: việc theo từng mã đã xong thì mở lại, người đã làm giữ tiếp; việc của cả món, việc đã bỏ, việc chưa xong thì KHÔNG đụng")
def _them():
	v = lambda ma, **k: dict({"name": ma, "viec": ma, "xong_luc": 1, "xong_boi": None, "nguoi": None, "bo": None}, **k)  # noqa: E731
	ra = T.mo_lai([v("cong_thuc"), v("hop_tem", xong_boi="a", nguoi="b"), v("app_giao", bo="x"), v("anh", xong_luc=None), v("nem", xong_boi="a"), v("web"), v("bai_dang")], D(7), NAY)
	la("mở lại", {k: (x["xong_luc"], x["nguoi"], x["han"]) for k, x in ra.items()}, {"cong_thuc": (None, None, D(2)), "hop_tem": (None, "a", D(4))})
	la("đã qua ngày mở bán thì hạn là hôm nay", T.mo_lai([v("anh")], D(-3), NAY)["anh"]["han"], NAY)


@ca("v1331 nhắc: từ hai ngày trước hạn; trễ một ngày thêm quản lý; trễ ba ngày mới tới giám đốc; mỗi người một tin gộp")
def _nhac():
	la("bậc", [T.bac_nhac(D(n), NAY) for n in (3, 2, 1, 0, -1, -2, -3, -9)], [0, 1, 1, 1, 2, 2, 3, 3])
	tin = T.gop_nhac([("a", "Bánh A", "Chụp ảnh món", 0, ""), ("a", "Bánh A", "Chụp ảnh món", 0, ""), ("a", "Bánh B", "Lên bài đăng", 2, ""), ("b", "Bánh A", "Chụp ảnh món", 1, "Marketing")])
	la("gộp", tin, {"a": ("2 việc mở bán món mới chưa xong", "Bánh A: chụp ảnh món. Bánh B: lên bài đăng (trễ 2 ngày)"), "b": ("1 việc mở bán món mới chưa xong", "Bánh A: Marketing chụp ảnh món (trễ 1 ngày)")})
	la("nhiều việc", T.gop_nhac([("a", "B%d" % i, "Làm", 0, "") for i in range(5)])["a"][1], "B0: làm. B1: làm. B2: làm. Còn 2 việc nữa")
	v = lambda n=0, **k: T.chip_viec(dict({"han": D(n)}, **k), NAY)  # noqa: E731
	la("chip", [v(-1), v(), v(1), v(4), v(-1, xong_luc=1), v(-1, bo="x")], [("Trễ 1 ngày", "do"), ("Hạn hôm nay", "do"), ("Hạn ngày mai", "do"), ("Hạn 09/01", "vang"), ("Đã xong", "xanh"), ("Không cần", "xam")])


@ca("v1331 thẻ món lắc tới khi thuộc: đã mở đọc mà chưa trả lời thì còn lắc; sai thì đứng yên tới mai; thuộc rồi thì đứng yên")
def _lac():
	x = BT.the_mon
	la("lắc", [x(0, ("Hạn 12/01", "vang"), False, False), x(2, ("Hạn hôm nay", "do"), False, False), x(2, ("a", "do"), False, True), x(0, ("a", "xanh"), True, False)],
		[(1, ("Hạn 12/01", "vang")), (2, ("Hạn hôm nay", "do")), (0, ("Mai trả lời lại", "vang")), (0, ("Đã thuộc món", "xanh"))])
