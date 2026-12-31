# -*- coding: utf-8 -*-
"""v1294: máy soạn sẵn mã cho dòng báo giá, hàng về tự có dòng thiết bị. Phần thuần và hành vi màn. Dữ liệu giả."""
import json
import os
import subprocess

from vagabond.khung.kiem_thu.nen import ca, dung, la, gia_lap

gia_lap()

from vagabond import bao_gia_mua as bg, bao_tri as bt, quy_tac_ma as qt, soan_ma as sm, thiet_bi_mua as tbm  # noqa: E402

HANG = ("Vibra", "Hoshizaki", "Chefmade")


def _d(viet, **k):
	return dict({"viet": viet, "goi": "", "hang": "", "model": "", "quy_cach": "", "loai": "", "dvt_viet": "cái", "gia": 1000000}, **k)


@ca("v1294 soạn mã: hãng, model, cách đóng gói ra khỏi tên, về đúng ô; tên soạn ra qua được chính bộ luật tên mã")
def _ten():
	s = sm.soan(_d("Tủ đông đứng 2 cánh Hoshizaki HF-127MA (bảo hành 12 tháng)", loai="thiet_bi", quy_cach="1200 lít"), HANG)
	la("tủ", (s["ten"], s["loai"], s["nhom"], s["quy_cach"], s["thuong_hieu"]),
		("Tủ đông đứng 2 cánh", qt.THIET_BI, "Công cụ Dụng cụ", "HF-127MA, 1200 lít", "Hoshizaki"))
	s = sm.soan(_d("Cân đếm Vibra ALC-30 30kg", goi="Cân đếm 30kg", hang="Vibra", model="ALC-30", loai="thiet_bi"), HANG)
	la("cân", (s["ten"], s["quy_cach"], s["thuong_hieu"], s["loi"]), ("Cân đếm 30 kg", "ALC-30", "Vibra", ""))
	la("cách đóng gói", [sm.lam_sach_ten(x) for x in ("Găng tay nitrile size M hộp 100 cái", "Túi zip 20x30cm (gói 100 cái)")],
		["Găng tay nitrile size M", "Túi zip 20x30 cm"])
	for ten in ("Tủ đông đứng 2 cánh", "Cân đếm 30 kg", "Găng tay nitrile size M"):
		la("luật tên: " + ten, qt.loi_ten(sm.soan(_d(ten, loai="thiet_bi"), HANG)["nhom"], ten, list(HANG)), [])


@ca("v1294 soạn mã KHÔNG được soạn: nguyên liệu, món không rõ loại; từ 30 triệu nhường Kế toán; chữ đầu của tên thắng loại AI đoán")
def _khong():
	la("nguyên liệu", sm.soan(_d("Bột mì số 13", loai="nguyen_lieu")), None)
	la("công lắp máy, chữ đầu giống thiết bị", sm.soan(_d("Máy lạnh, công lắp đặt", loai="khac")), None)
	la("khác", sm.soan(_d("Phí lắp đặt", loai="khac")), None)
	la("không rõ loại", sm.soan(_d("Phới dẹt")), None)
	la("tên rỗng", sm.soan(_d("", loai="thiet_bi")), None)
	la("mốc tài sản", [sm.la_tai_san(qt.THIET_BI, g) for g in (29999999, 30000000, None)] + [sm.la_tai_san(qt.TIEU_HAO, 40000000)], [0, 1, 0, 0])
	la("mốc gửi cho màn", [sm.soan(_d(t, loai=l))["tai_san_tu"] for t, l in (("Máy trộn bột 20 lít", "thiet_bi"), ("Màng bọc thực phẩm", "tieu_hao"))], [30000000, 0])
	la("lý do cần mã riêng có thật ở luật trùng mã", [x[0] for x in sm.ma_trung.LY_DO].count(sm.LY_DO), 1)
	la("AI đoán sai", sm.soan(_d("Tủ mát 4 cánh", loai="van_phong"))["loai"], qt.THIET_BI)


@ca("v1294 báo giá: bảo hành đọc và sửa tay chỉ nhận 1 tới 120 tháng, đi tới bản lưu; ô mới thiếu thì vẫn đọc được")
def _bao_hanh():
	la("tháng", [bg.thang_bh(x) for x in (12, "24", 0, None, "", 121, "một năm", -3)], [12, 24, None, None, None, None, None, None])
	d = bg.doc_tra_loi(json.dumps({"ncc": "N", "dong": [{"ten": "Cân", "sl": 1, "gia": 5, "bh": 12, "hang": " Hãng  Giả "}, {"ten": "B", "sl": 1, "gia": 5}]}))["dong"]
	la("đọc", [(x["bh"], x["hang"], x["loai"]) for x in d], [(12, "Hãng Giả", ""), (None, "", "")])
	b = bg.kiem_nhap({"ncc": "N", "ngay_can": "2027-01-05", "thue": "8%", "mon": [{"viet": "Cân", "ma": "M", "dvt": "Cái", "sl": 1, "gia": 5, "bh": 24},
		{"viet": "Túi", "ma": "M", "dvt": "Cái", "sl": 1, "gia": 5}]})[0]
	la("lưu", [m["bh"] for m in b["mon"]], [24, 0])


@ca("v1294 hàng về: chỉ thiết bị từ 500.000 đ, tối đa 30 chiếc một dòng; hãng ghi nhiều thì không đoán")
def _chiec():
	n = lambda sl, gia, ten="Cân đếm 30 kg", nhom="Công cụ Dụng cụ": tbm.so_chiec(nhom, ten, sl, gia)  # noqa: E731
	la("số chiếc", [n(2, 500000), n(1, 499999), n(30, 1e6), n(31, 1e6), n(0.5, 1e6), n(0, 1e6), n(1, None)], [2, 0, 30, 0, 0, 0, 0])
	la("không phải thiết bị", [n(1, 1e6, "Khuôn tròn 20 cm"), n(1, 1e6, "Bột mì", "Nguyên vật liệu Thô")], [0, 0])
	la("loại", [tbm.doan_loai(x) for x in ("Tủ đông đứng 2 cánh", "Cân đếm 30 kg", "Máy lạ", "Cândy", "")], ["Tủ đông", "Cân điện tử", "Khác", "Khác", "Khác"])
	t = lambda ten, dd="": tbm.tu_dong(ten, dd, HANG + ("Panasonic",))  # noqa: E731
	la("tên trên chứng từ", t("Tủ đông Panasonic SUF-127MA 350W"), ("Panasonic", "SUF-127MA", "350W"))
	la("dòng không ghi thì để trống, không lấy của mã", t("Tủ đông"), ("", "", ""))
	la("nhãn hiệu Thu mua ghi, tên hàng trống", t("", "Nhãn hiệu: Panasonic\nQuy cách: SUF-127MA, 350 W"), ("Panasonic", "SUF-127MA", "350 W"))
	la("nhãn hiệu Thu mua ghi thắng tên hàng", t("Tủ Hoshizaki HF-127MA", "Nhãn hiệu: Panasonic")[0], "Panasonic")


@ca("v1294 trả hàng, huỷ phiếu: ngưng đúng số chiếc, chiếc chưa có tem trước; không đoán chiếc đã có tem; người tự ngưng thì hệ thống không bật lại")
def _ke_hoach():
	d = lambda ten, don, ma="CAN": {"name": ten, "item_code": ma, "purchase_order_item": don}  # noqa: E731
	g = lambda moi, cu: [tbm.dong_nguon(r, moi, cu) for r in moi]  # noqa: E731
	la("đảo thứ tự: theo dòng đơn mua", g([d("m1", "B"), d("m2", "A")], [d("c1", "A"), d("c2", "B")]), ["c2", "c1"])
	la("mỗi mã một dòng, đơn mua đã đổi hoặc không có", g([d("m1", "Z"), d("m2", "", "TU")], [d("c1", "A"), d("c2", "", "TU")]), ["c1", "c2"])
	la("không phân biệt được thì không đoán", [g([d("m1", x), d("m2", x)], [d("c1", x), d("c2", x)]) for x in ("A", "")], [["", ""], ["", ""]])
	la("tách một dòng thành hai", g([d("m1", "A"), d("m2", "A")], [d("c1", "A")]), ["", ""])
	c = lambda ten, moi: {"name": ten, "moi": moi}  # noqa: E731
	la("bớt số lượng: chiếc có tem đi trước; có tem nhiều hơn thì chuyển hết và hỏi", [tbm.nhan_chiec([c("1", 1), c("2", 0), c("3", 0)], n) for n in (3, 2, 1)],
		[(["2", "3", "1"], 0), (["2", "3"], 0), (["2", "3"], 1)])
	la("phiếu cũ không tự sinh dòng, phiếu mới thêm đúng phần thiếu", [tbm.can_them(a, 3, n) for a, n in ((0, "2026-12-30"), (0, "2026-12-31"), (2, "2027-01-02"), (3, "2027-01-02"))],
		[[], [1, 2, 3], [3], []])
	m = lambda t, ngung=0, theo="", moi=1: {"name": t, "ngung": ngung, "ngung_theo": theo, "moi": moi}  # noqa: E731
	k = lambda co, can: tuple(tbm.ke_hoach(co, can).values())  # noqa: E731
	la("không trả", k([m("A"), m("B")], 0), ([], [], 0))
	la("trả một", k([m("A"), m("B"), m("C", moi=0)], 1), (["B"], [], 0))
	la("đều có tem, trả một", k([m("A", moi=0), m("B", moi=0)], 1), ([], [], 1))
	la("trả hết", k([m("A", moi=0), m("B", moi=0)], 2), (["A", "B"], [], 0))
	la("chạy lại", k([m("A"), m("B", 1, "TRA")], 1), ([], [], 0))
	la("huỷ phiếu trả", k([m("A"), m("B", 1, "TRA")], 0), ([], ["B"], 0))
	la("người tự ngưng", k([m("A"), m("B", 1, "")], 0), ([], [], 0))
	la("trả nhiều hơn số có", k([m("A")], 5), (["A"], [], 0))


@ca("v1294 Chờ chụp tem chỉ dành cho máy từ phiếu nhập còn thiếu; báo hỏng và ngưng thắng; đủ hồ sơ thì về lịch vệ sinh")
def _cho_tem():
	du = {"phieu_nhap": "P", "diem": "Q", "bo_phan_dung": "B", "anh_tem": "/a", "so_seri": ""}
	la("thiếu", [bt.cho_tem(dict(du, **x)) for x in ({}, {"diem": ""}, {"bo_phan_dung": None}, {"anh_tem": ""}, {"anh_tem": "", "so_seri": "S"}, {"phieu_nhap": None, "diem": ""})],
		[False, True, True, True, False, False])
	goc = {"ngung": 0, "chu_ky_ngay": 30, "vs_cuoi": None, "lan_ve_sinh_truoc": None, "ngay_khai": "2026-01-01 09:00:00", "hong_luc": "", "sua_luc": "", "cho_tem": True}
	tt = lambda **k: bt.trang_thai_may(dict(goc, **k), "2026-12-31")["tt"]  # noqa: E731
	la("trạng thái", [tt(), tt(ngung=1), tt(hong_luc="2026-12-30 09:00"), tt(cho_tem=False)], [bt.TT_CHO_TEM, bt.TT_NGUNG, bt.TT_HONG, bt.TT_QUA_HAN])


@ca("v1304 báo giá nhà in: giữ gợi ý mã đồ in, không soạn mã; báo giá thường vẫn soạn; mã In ấn để tặng không lọt vào gợi ý")
def _nha_in():
	from unittest.mock import patch

	from vagabond import in_tang

	b = {"ncc": "", "mst": "", "dong": [_d("Thiệp A5", loai="thiet_bi")], "so": "", "ngay": "", "ngay_giao": "", "tong": 0, "khac": [], "qua_nhieu": 0}
	goi = []

	def gan(mon, dong):
		goi.append(len(dong))
		return mon
	with patch.object(bg.frappe, "get_all", lambda *a, **k: []), patch.object(bg, "_khop_cac_mon", lambda d, n, i=0: [{"ma": "", "chon": [{"ma": "DO-IN"}]}]), \
			patch.object(bg, "goi_y_thue", lambda *a: {"dong": [""], "chon": "", "ly_do": "", "chac": 1, "gom": 0}), patch.object(sm, "gan", gan):
		la("nhà in", (bg.soan(b, 1)["mon"][0]["chon"], goi), ([{"ma": "DO-IN"}], []))
		bg.soan(b)
		la("báo giá thường", goi, [1])
	thay = []
	hang = [{"ma": "DB-GIA", "ten": "Tủ đông", "nhom": "Công cụ Dụng cụ"}, {"ma": in_tang.MA, "ten": "Cân đếm 30 kg", "nhom": "Công cụ Dụng cụ"}]
	with patch.object(sm.frappe, "get_all", lambda *a, **k: ["Cái"]), patch.object(sm.frappe.db, "sql", lambda *a, **k: hang, create=True), \
			patch.object(qt, "ds_hang", lambda: HANG), patch.object(sm, "la_thiet_bi", lambda m: {}), \
			patch.object(sm.ma_trung, "xet", lambda ten, ds, *a: thay.extend(x["ma"] for x in ds) or {"trung": [], "gan": []}):
		sm.gan([{"ma": "", "chon": []}], [_d("Cân đếm 30kg", loai="thiet_bi")])
	la("không gợi ý mã in để tặng", thay, ["DB-GIA"])


@ca("v1294 màn: bản nháp mã, lý do, tạo mã, Chờ chụp tem, Mua lại, nối mã máy cũ")
def _man():
	js = os.path.join(os.path.dirname(__file__), "hanh_vi", "may_soan_1287.js")
	r = subprocess.run(["node", js], capture_output=True, text=True, timeout=120)
	dung("chạy được: " + r.stderr[-300:], r.returncode == 0)
	k = json.loads(r.stdout.strip().split("\n")[-1] or "{}")
	T, F = True, False
	for ten, mong in {
		"nhap": [T] * 5, "co_ma": [F, T], "tai_san": [T, F, F], "con_loi": [T, F, T], "thoat": F, "hang_thuong": [F, F],
		"tao": ["", "CC-GIA-9", None, 1, 2300000, 12], "moc_gia": [F, T, F, F], "go_gia": [T, F], "gui": [1, "Cân đếm 30 kg", "cái", 2300000], "thoi": [None, "", 1, ["Loại hàng khác hẳn"]],
		"ly_do": "Loại hàng khác hẳn", "hong": ["Tên chưa đúng", "", T], "gui_bh": 24, "cho_tem": [T, F, T, T, T, T, F, F, F], "thu_mua_mo_don": T,
		"khong_quyen": [F, T], "ngung": [T, F], "gan_nhat": [T, F, F, T], "chua_noi": T, "noi": [["TB-00099", "CC-GIA-1"], T],
		"xep": ["Đang hỏng", "Chờ chụp tem", "Quá hạn"], "can_lam": T}.items():
		la(ten, k.get(ten), mong)
