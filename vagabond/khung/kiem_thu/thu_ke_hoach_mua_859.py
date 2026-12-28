# -*- coding: utf-8 -*-
"""v859 Kế hoạch mua hàng bánh theo mùa và nhập công thức từ Excel.

Ca chốt, toàn dữ liệu GIẢ:
  - bánh còn phải làm = dự bán + phần nằm trong hộp (định mức) trừ bếp đã làm; số
    0 là đã nhập, ô chưa nhập thì không tính;
  - chọn công thức: bản đang dùng, rồi bản đã ghi sổ, cuối cùng bản nháp (gắn cờ);
  - nhân công thức nhiều tầng: bán thành phẩm dùng ở hai bánh cộng đủ rồi mới trừ
    tồn MỘT lần; bánh của mùa nằm trong công thức hộp không nhân hai lần; vòng
    công thức không treo máy;
  - nguyên liệu: trừ tồn, chờ về, yêu cầu mua đang chờ; số mua làm tròn LÊN theo
    đơn vị mua; chưa có giá thì tiền để trống chứ không ra 0 đ;
  - đọc Excel: số kiểu Việt, ô trống là không đổi, mã lạ, mã lặp, số âm đều báo;
  - bấm Tạo yêu cầu mua hai lần: lần hai số thiếu đã khác nên bị dừng;
  - tệp xuất ra đọc lại được bằng chính hàm nhập (cùng tên cột);
  - nhập công thức từ Excel: mã, tên trùng một mã, thành phần mới, lỗi có gợi ý.
"""

import io
import json
import os

from vagabond.khung.kiem_thu.nen import ca, dung, gia_lap, la

gia_lap()

from vagabond import de_xuat_cong_thuc_excel as dxe  # noqa: E402
from vagabond import ke_hoach_mua as k  # noqa: E402

GOC = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
LUC = "2026-12-16 10:00:00"


def _dong(ma, du_ban=None, san_xuat=0, luc=LUC):
	return {"ma_hang": ma, "ten_banh": "Bánh " + ma, "du_ban": du_ban or 0, "du_ban_luc": luc if du_ban is not None else None,
		"san_xuat": san_xuat}


@ca("v859: bánh còn phải làm = dự bán + phần trong hộp trừ bếp đã làm; 0 là đã nhập, chưa nhập thì không tính")
def _nhu_cau():
	dong = [_dong("A", 1000, 300), _dong("B", 0), _dong("C"), _dong("HOP", 100), _dong("HOP2")]
	dm = [{"ma_hop": "HOP", "ma_banh": "A", "so_luong": 4}, {"ma_hop": "HOP", "ma_banh": "C", "so_luong": 2},
		{"ma_hop": "HOP2", "ma_banh": "A", "so_luong": 6}]
	r = {x["ma"]: x for x in k.nhu_cau_banh(dong, dm)}
	la("A: 1000 lẻ + 100 hộp x 4 - 300 đã làm", (r["A"]["tu_hop"], r["A"]["can_lam"]), (400, 1100))
	la("B nhập 0: đã nhập, không phải làm", (r["B"]["co_du_ban"], r["B"]["du_ban"], r["B"]["can_lam"]), (1, 0, 0))
	la("C chưa nhập nhưng nằm trong hộp đã có dự bán: vẫn phải làm 200", (r["C"]["co_du_ban"], r["C"]["du_ban"], r["C"]["can_lam"]), (0, None, 200))
	la("hộp cần đúng số dự bán, không cộng bánh vào chính nó", (r["HOP"]["la_hop"], r["HOP"]["can_lam"], r["HOP"]["tu_hop"]), (1, 100, 0))
	la("hộp chưa nhập dự bán không kéo bánh theo", r["HOP2"]["can_lam"], 0)
	la("đã làm nhiều hơn dự bán thì 0, không âm", k.nhu_cau_banh([_dong("A", 100, 500)], [])[0]["can_lam"], 0)
	la("dự bán có số mà không có mốc giờ nhập thì chưa tính (ô chưa ai nhập)", k.nhu_cau_banh([_dong("A", 50, 0, luc=None)], [])[0]["can_lam"], 0)


@ca("v859: chọn công thức theo mã: bản đang dùng, rồi bản đã ghi sổ mới nhất, cuối cùng bản nháp có gắn cờ")
def _chon():
	ds = [
		{"name": "B-A-1", "item": "A", "quantity": 10, "is_default": 0, "is_active": 1, "docstatus": 1, "modified": "2026-12-10"},
		{"name": "B-A-2", "item": "A", "quantity": 12, "is_default": 1, "is_active": 1, "docstatus": 1, "modified": "2026-12-01"},
		{"name": "B-A-3", "item": "A", "quantity": 14, "is_default": 0, "is_active": 1, "docstatus": 0, "modified": "2026-12-15"},
		{"name": "B-B-1", "item": "B", "quantity": 5, "is_default": 0, "is_active": 1, "docstatus": 0, "modified": "2026-12-01"},
		{"name": "B-B-2", "item": "B", "quantity": 6, "is_default": 0, "is_active": 1, "docstatus": 0, "modified": "2026-12-02"},
		{"name": "B-C-1", "item": "C", "quantity": 5, "is_default": 1, "is_active": 0, "docstatus": 1, "modified": "2026-12-02"},
		{"name": "B-D-1", "item": "D", "quantity": 0, "is_default": 1, "is_active": 1, "docstatus": 1, "modified": "2026-12-02"},
	]
	r = k.chon_cong_thuc(ds)
	la("A lấy bản mặc định dù có bản mới hơn và bản nháp", r["A"], {"bom": "B-A-2", "me": 12.0, "nhap": 0})
	la("B chỉ có nháp: lấy nháp mới nhất, gắn cờ", r["B"], {"bom": "B-B-2", "me": 6.0, "nhap": 1})
	dung("C chỉ có bản đã tắt: coi như chưa có công thức", "C" not in r)
	dung("D số lượng mẻ 0: bỏ, không chia cho 0", "D" not in r)


def _cay():
	ct = {
		"A": {"bom": "bA", "me": 1.0, "nhap": 0}, "B": {"bom": "bB", "me": 1.0, "nhap": 1},
		"KEM": {"bom": "bKEM", "me": 1000.0, "nhap": 0}, "SOT": {"bom": "bSOT", "me": 500.0, "nhap": 1},
		"HOP": {"bom": "bHOP", "me": 1.0, "nhap": 0},
	}
	dong = {
		"bA": [{"ma": "KEM", "sl": 30}, {"ma": "BOT", "sl": 20}],
		"bB": [{"ma": "KEM", "sl": 10}, {"ma": "SOT", "sl": 5}],
		"bKEM": [{"ma": "SUA", "sl": 600}, {"ma": "SOT", "sl": 400}],
		"bSOT": [{"ma": "DUONG", "sl": 500}],
		"bHOP": [{"ma": "A", "sl": 4}, {"ma": "VO", "sl": 1}],
	}
	return ct, dong


@ca("v859: nhân công thức nhiều tầng, bán thành phẩm dùng ở hai bánh cộng đủ rồi mới trừ tồn một lần")
def _no():
	ct, dong = _cay()
	r = k.no_cong_thuc({"A": 100, "B": 200}, ct, dong, {"KEM": 1000, "SOT": 100}, ["A", "B", "HOP"])
	la("kem: 100x30 + 200x10 = 5000, tồn 1000, làm 4000", (r["btp"]["KEM"]["can"], r["btp"]["KEM"]["ton"], r["btp"]["KEM"]["lam"]), (5000.0, 1000.0, 4000.0))
	la("sốt: 200x5 trực tiếp + 4000x400/1000 qua kem = 2600, tồn 100, làm 2500", (r["btp"]["SOT"]["can"], r["btp"]["SOT"]["lam"]), (2600.0, 2500.0))
	la("đường qua sốt 2500x500/500", r["nvl"]["DUONG"]["can"], 2500.0)
	la("sữa qua kem 4000x600/1000", r["nvl"]["SUA"]["can"], 2400.0)
	la("bột chỉ của bánh A", (r["nvl"]["BOT"]["can"], r["nvl"]["BOT"]["dung_cho"]), (2000.0, ["A"]))
	la("đường dùng cho cả hai bánh", r["nvl"]["DUONG"]["dung_cho"], ["A", "B"])
	la("bánh B đang tính theo công thức nháp; sốt cũng mang cờ nháp", (r["nhap"], r["btp"]["SOT"]["nhap"]), (["B"], 1))
	la("tồn bán thành phẩm đủ thì không nhân xuống dưới", k.no_cong_thuc({"A": 10}, ct, dong, {"KEM": 999999}, ["A"])["nvl"].get("SUA"), None)
	r = k.no_cong_thuc({"HOP": 50, "A": 0}, ct, dong, {}, ["A", "B", "HOP"])
	la("hộp: bánh của mùa trong công thức hộp bị bỏ qua (đã tính qua định mức), chỉ còn vỏ", sorted(r["nvl"]), ["VO"])
	r = k.no_cong_thuc({"A": 5, "X": 7}, ct, dong, {}, ["A", "X"])
	la("bánh chưa có công thức được nêu tên, bánh khác vẫn tính", (r["thieu"], r["nvl"]["BOT"]["can"]), (["X"], 100.0))


@ca("v859: công thức vòng (kem cần sốt, sốt cần kem) không treo máy, mã vòng được nêu")
def _vong():
	ct = {"A": {"bom": "bA", "me": 1.0, "nhap": 0}, "K": {"bom": "bK", "me": 100.0, "nhap": 0}, "S": {"bom": "bS", "me": 100.0, "nhap": 0}}
	dong = {"bA": [{"ma": "K", "sl": 10}], "bK": [{"ma": "S", "sl": 50}, {"ma": "N1", "sl": 50}], "bS": [{"ma": "K", "sl": 20}, {"ma": "N2", "sl": 80}]}
	r = k.no_cong_thuc({"A": 10}, ct, dong, {}, ["A"])
	la("mã vòng", r["vong"], ["K"])
	la("vẫn ra nguyên liệu, mỗi tầng một lần", (r["btp"]["K"]["lam"], r["btp"]["S"]["lam"], r["nvl"]["N1"]["can"], r["nvl"]["N2"]["can"]), (100.0, 50.0, 50.0, 40.0))


@ca("v859: nguyên liệu trừ tồn, chờ về, yêu cầu mua đang chờ; số mua làm tròn LÊN theo đơn vị mua; chưa có giá thì tiền để trống")
def _mua():
	dv = {"dvt": "Gram", "dvt_mua": "Bao", "he_so": 25000, "gia_mua": 462500}
	d = k.dong_mua("BOT", 52300, {"ton": 12500, "cho_ve": 0, "cho_duyet": 0}, dv)
	la("thiếu 39.800 g là 2 bao (1,592 làm tròn lên)", (d["thieu"], d["so_mua"], d["tien"], d["trang_thai"]), (39800.0, 2.0, 925000, "thieu"))
	d = k.dong_mua("BOT", 50000, {"ton": 0}, dv)
	la("đúng 2 bao thì là 2, không nhảy lên 3 vì sai số máy", d["so_mua"], 2.0)
	la("0,1 + 0,2 bao vẫn là 1 bao", k.lam_tron_len((0.1 + 0.2) * 25000 / 25000 * 1.0), 1.0)
	la("3 bao tính bằng số thực 3.0000000001 vẫn là 3", k.lam_tron_len(3.0000000001), 3.0)
	d = k.dong_mua("X", 1000, {"ton": 200, "cho_ve": 500, "cho_duyet": 300}, dv)
	la("đủ nhờ hàng chờ về và yêu cầu mua đang chờ: vàng, không mua", (d["thieu"], d["so_mua"], d["trang_thai"]), (0.0, 0.0, "cho"))
	la("tồn đủ: xanh", k.dong_mua("X", 1000, {"ton": 1000}, dv)["trang_thai"], "du")
	la("tồn âm trên sổ coi như 0, không làm số thiếu phồng lên", k.dong_mua("X", 1000, {"ton": -500}, dv)["thieu"], 1000.0)
	d = k.dong_mua("X", 1200, {}, {"dvt": "Gram", "dvt_mua": "", "he_so": 0, "gia_mua": None})
	la("chưa khai đơn vị mua: mua theo đơn vị kho; chưa có giá: tiền None chứ không phải 0", (d["dvt_mua"], d["he_so"], d["so_mua"], d["tien"], d["gia_mua"]), ("Gram", 1.0, 1200.0, None, None))
	la("giá 0 đồng người khai là giá, khác với chưa có giá", k.dong_mua("X", 10, {}, {"dvt": "Cái", "gia_mua": 0})["tien"], 0)


@ca("v859: đọc ô số kiểu Việt; ô trống khác số 0; số âm, chữ, số lẻ ở ô nguyên đều báo")
def _doc_so():
	la("1.300 là một nghìn ba", k.doc_so("1.300", nguyen=True), (1300, None))
	la("1,300 cũng vậy", k.doc_so("1,300", nguyen=True), (1300, None))
	la("số Excel 1300.0", k.doc_so(1300.0, nguyen=True), (1300, None))
	la("0 là số", k.doc_so(0, nguyen=True), (0, None))
	la("ô trống", (k.doc_so(None), k.doc_so("  ")), ((None, None), (None, None)))
	la("số mua lẻ dùng dấu phẩy", k.doc_so("2,5"), (2.5, None))
	dung("âm", k.doc_so(-1)[1])
	dung("chữ", k.doc_so("mười")[1])
	dung("lẻ ở ô nguyên", k.doc_so(12.5, nguyen=True)[1])
	dung("True của Excel không phải số 1", k.doc_so(True)[1])
	dung("quá lớn", k.doc_so(10 ** 9)[1])


@ca("v859: nhập Dự bán từ Excel: ô trống không đổi, mã lạ, mã lặp, số sai báo đúng dòng; không lỗi mới có dòng đổi")
def _bang_du_ban():
	hang = [["Mã hàng", "Tên bánh", "Dự bán"], ["bass1", "Bánh một", "1.500"], ["BASS2", "Bánh hai", None], ["BASS3", "Bánh ba", 0],
		["LA", "Lạ", 5], ["BASS1", "Lặp", 7], ["BASS4", "Sai", "nhiều"], [None, None, None]]
	r = k.doc_bang_du_ban(hang, ["BASS1", "BASS2", "BASS3", "BASS4"])
	la("đổi", r["doi"], [{"ma": "BASS1", "du_ban": 1500}, {"ma": "BASS3", "du_ban": 0}])
	la("ô trống là không đổi", r["trong"], 1)
	la("ba lỗi: mã lạ, mã lặp, số sai", len(r["loi"]), 3)
	dung("lỗi nêu số dòng", r["loi"][0].startswith("Dòng 5") and "Dòng 6" in r["loi"][1] and "Dòng 7" in r["loi"][2])
	dung("thiếu cột thì nói lấy mẫu ở đâu", "Xuất Excel" in k.doc_bang_du_ban([["Mã", "Số"]], ["A"])["loi"][0])
	la("tên cột không dấu, viết thường vẫn nhận", k.doc_bang_du_ban([["ma hang", "du ban"], ["A", 3]], ["A"])["doi"], [{"ma": "A", "du_ban": 3}])


@ca("v859: nhập Số mua từ Excel chỉ nhận món đang thiếu; món đủ bỏ qua không báo; số sai báo")
def _bang_so_mua():
	hang = [["Mã hàng", "Tên", "Số mua"], ["N1", "a", "2,5"], ["N2", "b", 9], ["N3", "c", "x"], ["N4", "d", None]]
	r = k.doc_bang_so_mua(hang, ["N1", "N3", "N4"])
	la("N1 nhận, N2 (đã đủ) bỏ qua, N4 trống bỏ qua", r["sua"], {"N1": 2.5})
	la("N3 sai số", len(r["loi"]), 1)


def _kh():
	return [{"ma": "N1", "thieu": 39800.0, "he_so": 25000.0, "dvt": "Gram"}, {"ma": "N2", "thieu": 0.0, "he_so": 1.0, "dvt": "Cái"}]


@ca("v859: tạo yêu cầu mua: số thiếu đã khác số người dùng thấy (bấm hai lần, hàng vừa về) thì dừng; số gửi quy về đơn vị kho")
def _soat():
	ds, loi = k.soat_dong_tao([{"ma": "N1", "sl": 2, "thieu": 39800}], _kh())
	la("2 bao là 50.000 g trên phiếu", (ds, loi), ([{"ma": "N1", "sl_kho": 50000.0, "dvt": "Gram"}], None))
	dung("lần bấm thứ hai: số thiếu trên hệ đã về 0", k.soat_dong_tao([{"ma": "N2", "sl": 2, "thieu": 500}], _kh())[1])
	dung("số thiếu lệch với số đã thấy", "vừa đổi" in k.soat_dong_tao([{"ma": "N1", "sl": 2, "thieu": 30000}], _kh())[1])
	dung("món không có trong kế hoạch", k.soat_dong_tao([{"ma": "LA", "sl": 2, "thieu": 1}], _kh())[1])
	dung("một món hai dòng", k.soat_dong_tao([{"ma": "N1", "sl": 1, "thieu": 39800}, {"ma": "N1", "sl": 1, "thieu": 39800}], _kh())[1])
	dung("toàn số 0", k.soat_dong_tao([{"ma": "N1", "sl": 0, "thieu": 39800}], _kh())[1])
	dung("số mua âm", k.soat_dong_tao([{"ma": "N1", "sl": -2, "thieu": 39800}], _kh())[1])


def _kq():
	nvl = k.dong_mua("N1", 52300, {"ton": 12500}, {"dvt": "Gram", "dvt_mua": "Bao", "he_so": 25000, "gia_mua": 462500})
	nvl.update({"ten": "Bột mẫu", "dung_cho": ["Bánh một"]})
	return {
		"nvl": [nvl],
		"btp": [{"ma": "K", "ten": "Kem mẫu", "trang_thai": "lam", "can": 5000, "ton": 1000, "lam": 4000, "dvt": "Gram", "me": 1000, "so_me": 4, "nhap": 1, "dung_cho": ["Bánh một"]}],
		"banh": [{"ma": "BASS1", "ten": "Bánh một", "du_ban": 1500, "co_du_ban": 1, "da_lam": 0, "tu_hop": 0, "can_lam": 1500, "cong_thuc": "co",
			"du_ban_boi": "Nhân viên mẫu", "du_ban_luc": LUC},
			{"ma": "BASS2", "ten": "Bánh hai", "du_ban": None, "co_du_ban": 0, "da_lam": 0, "tu_hop": 0, "can_lam": 0, "cong_thuc": "thieu", "du_ban_boi": "", "du_ban_luc": ""}],
	}


@ca("v859: tệp xuất ra là mẫu nhập lại: ba sheet, sửa cột Dự bán và Số mua rồi đọc lại bằng chính hàm nhập")
def _xuat_nhap():
	bang = dict(k.bang_xuat(_kq()))
	la("ba sheet đúng tên", sorted(bang), sorted([k.TEN_SHEET_NVL, k.TEN_SHEET_BTP, k.TEN_SHEET_DU_BAN]))
	db = [list(r) for r in bang[k.TEN_SHEET_DU_BAN]]
	la("bánh chưa nhập xuất ô trống, không xuất 0", db[2][2], "")
	db[2][2] = 800
	la("đọc lại sheet Dự bán", k.doc_bang_du_ban(db, ["BASS1", "BASS2"])["doi"], [{"ma": "BASS1", "du_ban": 1500}, {"ma": "BASS2", "du_ban": 800}])
	nl = [list(r) for r in bang[k.TEN_SHEET_NVL]]
	la("số mua xuất ra là 2 bao", nl[1][nl[0].index("Số mua")], 2.0)
	nl[1][nl[0].index("Số mua")] = 3
	la("đọc lại sheet Nguyên liệu", k.doc_bang_so_mua(nl, ["N1"])["sua"], {"N1": 3.0})
	try:
		import openpyxl
	except ImportError:
		dung("CI không có openpyxl: phần đọc bảng đã kiểm ở trên", True)
		return
	wb = openpyxl.Workbook()
	wb.remove(wb.active)
	for ten, hang in k.bang_xuat(_kq()):
		ws = wb.create_sheet(ten)
		for r in hang:
			ws.append(r)
	buf = io.BytesIO()
	wb.save(buf)
	wb2 = openpyxl.load_workbook(io.BytesIO(buf.getvalue()), read_only=True, data_only=True)
	hang = [list(r) for r in wb2[k.TEN_SHEET_DU_BAN].iter_rows(values_only=True)]
	la("qua tệp thật: ô trống vẫn là không đổi", k.doc_bang_du_ban(hang, ["BASS1", "BASS2"])["trong"], 1)


DANH_MUC = {
	"NVL001": {"ma": "NVL001", "ten": "Kem sữa mẫu", "dvt": "Gram"},
	"NVL002": {"ma": "NVL002", "ten": "Nước ép bưởi mẫu", "dvt": "Gram"},
	"BTP001": {"ma": "BTP001", "ten": "Bạt bánh vani mẫu", "dvt": "Gram"},
	"NVL009": {"ma": "NVL009", "ten": "Lá bạc mẫu", "dvt": "Cái"},
}


def _tra(chu):
	c = " ".join(str(chu).split())
	if c.upper() in DANH_MUC:
		return DANH_MUC[c.upper()]
	if dxe._chuan(c) == "duong mau":
		return {"nhieu": ["Đường mẫu (NVL100)", "Đường mẫu (NVL101)"]}
	tr = [v for v in DANH_MUC.values() if dxe._chuan(v["ten"]) == dxe._chuan(c)]
	return tr[0] if tr else {"goi_y": ["Kem sữa mẫu (NVL001)"] if "kem" in dxe._chuan(c) else []}


@ca("v859 nhập công thức từ Excel: mã, tên trùng một mã, thành phần mới kèm công thức con, size đọc từ tên cột")
def _excel_cong_thuc():
	tp = [["Thành phần (mã hoặc tên)", "Vào đâu", "Size 16", "18cm", "Slice"],
		["btp001", "Cấp 1", 100, 130, None],
		["Kem bưởi mẫu", "khuôn (cấp 2)", "90,5", 114, 20],
		["Lá bạc mẫu", "Thành phẩm", 0.005, 0.005, None],
		[None, None, None, None, None]]
	con = [["Thành phần mới", "Một mẻ ra (gram)", "Nguyên liệu (mã hoặc tên)", "Số lượng"],
		["Kem bưởi mẫu", 1000, "NVL001", 600], ["kem bưởi mẫu", None, "Sốt bưởi mẫu", 400],
		["Sốt bưởi mẫu", 500, "Nước ép bưởi mẫu", 500]]
	r = dxe.doc_bang(tp, con, _tra)
	la("không lỗi", r["loi"], [])
	d = r["du_lieu"]
	la("size", d["sizes"], ["16", "18", "Slice"])
	la("bốn dòng: ba ở sheet Thành phần, một thành phần mới chỉ có ở Công thức con", (len(d["dong"]), r["so_co_san"], r["so_moi"]), (4, 2, 2))
	a, b, c, s = d["dong"]
	la("dòng mã có sẵn (gõ thường vẫn nhận)", (a["ma"], a["ten"], a["dich"], a["gram"]), ("BTP001", "Bạt bánh vani mẫu", "cap1", {"16": 100.0, "18": 130.0}))
	la("tên trùng một mã thì lấy mã và đơn vị của mã", (c["ma"], c["dvt"], c["dich"]), ("NVL009", "Cái", "thanh_pham"))
	la("thành phần mới: gram, mẻ", (b.get("ma"), b["dich"], b["gram"], b["con"]["me"]), (None, "cap2", {"16": 90.5, "18": 114.0, "Slice": 20.0}, 1000.0))
	la("công thức con: mã có sẵn và thành phần mới khác trong phiếu", b["con"]["dong"],
		[{"ma": "NVL001", "ten": "Kem sữa mẫu", "sl": 600.0, "dvt": "Gram"}, {"dong_id": s["id"], "ten": "Sốt bưởi mẫu", "sl": 400.0, "dvt": "Gram"}])
	la("sốt: thành phần mới không vào bánh trực tiếp, chưa có gram", (s["gram"], s["con"]["me"], s["con"]["dong"][0]["ma"]), ({}, 500.0, "NVL002"))
	from vagabond import de_xuat_cong_thuc as dx

	loi = dx.kiem_phieu(dx.LOAI_MOI, "Bánh thử mẫu", json.dumps(d))
	dung("dữ liệu nạp ra đúng khuôn phiếu: phép kiểm của phiếu đọc được và chỉ nhắc dòng sốt chưa có gram", all("Sốt bưởi mẫu" in x for x in loi))


@ca("v859 nhập công thức từ Excel: tên lạ, tên trùng nhiều mã, thiếu Vào đâu, số sai, dùng lại chính nó đều báo rõ, không đoán")
def _excel_loi():
	tp = [["Thành phần", "Vào đâu", "Size 16", "Size 16"],
		["Kem lạ mẫu", "Cấp 2", 10], ["Đường mẫu", "Cấp 2", 5], ["BTP001", "", 5], ["NVL001", "Cấp 1", "nhiều"], ["nvl001", "Cấp 1", 3]]
	con = [["Thành phần mới", "Một mẻ ra", "Nguyên liệu", "Số lượng"], ["Sốt mẫu", None, "Sốt mẫu", 5], ["Sốt mẫu", None, "NVL002", 0]]
	loi = dxe.doc_bang(tp, con, _tra)["loi"]
	t = "\n".join(loi)
	dung("hai cột cùng size", "có hai cột" in t)
	dung("tên lạ kèm mã gần giống", "Kem lạ mẫu" in t and "Kem sữa mẫu (NVL001)" in t)
	dung("tên trùng hai mã thì bắt ghi mã", "trùng 2 mã" in t)
	dung("thiếu Vào đâu", "Vào đâu" in t)
	dung("gram sai", "không phải số" in t)
	dung("mã có sẵn hai dòng", "có hai dòng" in t)
	dung("công thức con dùng lại chính nó", "chính nó" in t)
	dung("số lượng 0 ở công thức con", "chưa ghi" in t)
	dung("thiếu một mẻ ra", "Một mẻ ra bao nhiêu" in t)
	la("sheet trống", len(dxe.doc_bang([["a", "b", "Size 16"]], [], _tra)["loi"]), 1)
	dung("không có cột size", "cột size" in dxe.doc_bang([["a", "b"], ["NVL001", "Cấp 1"]], [], _tra)["loi"][0])


@ca("v859: ô Dự bán chỉ đọc trên Desk, có mốc giờ nhập; mọi đường lưu mùa vụ đọc lại dự bán từ cơ sở dữ liệu trước khi lưu")
def _doctype():
	import inspect

	p = os.path.join(GOC, "vagabond", "doctype", "vagabond_mua_vu_dong", "vagabond_mua_vu_dong.json")
	d = json.load(io.open(p, encoding="utf-8"))
	o = {f["fieldname"]: f for f in d["fields"]}
	la("ba ô", [(o[x]["fieldtype"], o[x].get("read_only")) for x in ("du_ban", "du_ban_luc", "du_ban_boi")], [("Int", 1), ("Datetime", 1), ("Data", 1)])
	dung("có trong thứ tự ô", all(x in d["field_order"] for x in ("du_ban", "du_ban_luc", "du_ban_boi")))
	dung("mốc modified đã đẩy", d["modified"] >= "2026-12-16")
	from vagabond.vagabond.doctype.vagabond_mua_vu import vagabond_mua_vu

	nguon = inspect.getsource(vagabond_mua_vu.VagabondMuaVu.validate)
	dung("validate gọi giu_du_ban", "giu_du_ban(self)" in nguon)

	class Dong(dict):
		__getattr__ = dict.get

		def __setattr__(self, a, b):
			self[a] = b

	class Doc(dict):
		__getattr__ = dict.get

		def is_new(self):
			return False

	from vagabond import mua_vu

	doc = Doc(name="MV-THU", dong=[Dong(name="r1", ma_hang="A", du_ban=0, du_ban_luc=None), Dong(name=None, ma_hang="MOI", du_ban=0)])
	cu = mua_vu.frappe.get_all
	mua_vu.frappe.get_all = lambda *a, **kw: [{"name": "r1", "du_ban": 900, "du_ban_luc": LUC, "du_ban_boi": "Nhân viên mẫu"}]
	try:
		mua_vu.giu_du_ban(doc)
	finally:
		mua_vu.frappe.get_all = cu
	la("bản ghi cũ đang cầm (dự bán 0) được đặt lại theo số vừa nhập", (doc["dong"][0]["du_ban"], doc["dong"][0]["du_ban_luc"]), (900, LUC))
	la("dòng mới chưa lưu giữ nguyên", doc["dong"][1]["du_ban"], 0)


@ca("v859: máy chủ kiểm quyền ở mọi cửa; tạo yêu cầu mua khoá mùa vụ TRƯỚC khi tính lại; không lập đơn mua, không ghi kho")
def _nguon():
	import inspect

	for ten in ("xem", "xuat_excel", "nhap_excel"):
		dung(ten + " chặn người ngoài", ("_chan_xem()" if ten == "nhap_excel" else 'kiem_doc_o("KHMUA", _chan_xem)') in inspect.getsource(getattr(k, ten)))
	dung("lưu dự bán kiểm vai", "_duoc_du_ban()" in inspect.getsource(k.luu_du_ban))
	n = inspect.getsource(k.tao_yeu_cau_mua)
	dung("tạo yêu cầu mua chỉ Thu mua", "_chan_mua(" in n)
	dung("khoá trước, tính sau", 0 < n.index("_khoa_mua(mua)") < n.index("_tinh(mua)") < n.index("soat_dong_tao("))
	dung("khoá bằng for update", "for update" in inspect.getsource(k._khoa_mua))
	dung("ghi dự bán cũng khoá trước khi đọc tình trạng mùa", inspect.getsource(k._ghi_du_ban).index("_khoa_mua(mua)") < inspect.getsource(k._ghi_du_ban).index("tinh_trang"))
	ca_tep = io.open(os.path.join(GOC, "ke_hoach_mua.py"), encoding="utf-8").read()
	for cam in ("Purchase Order", "Stock Entry", "Journal Entry", "Payment Entry"):
		dung("mô đun không đụng " + cam, cam not in ca_tep)
	dung("Sales không nhận giá và nguyên liệu", 'kq["btp"], kq["nvl"] = [], []' in inspect.getsource(k._doc_xem))


@ca("v859 Codex #816: dự bán sắp ghi từ tệp Excel được áp lên bản sao các dòng (số mới, xoá số, số 0), không sửa dòng gốc, để Số mua soát theo kế hoạch mới")
def _ap_du_ban():
	goc = [{"ma_hang": "B1", "du_ban": 10, "du_ban_luc": "2026-12-01 08:00:00"}, {"ma_hang": "B2", "du_ban": 0, "du_ban_luc": None},
		{"ma_hang": "B3", "du_ban": 7, "du_ban_luc": "2026-12-01 08:00:00"}, {"ma_hang": "B4", "du_ban": 0, "du_ban_luc": None}]
	moi = k.ap_du_ban(goc, [{"ma": "B1", "du_ban": 100}, {"ma": "B2", "du_ban": 0}, {"ma": "B3", "du_ban": None}])
	la("dòng gốc không đổi", [d["du_ban"] for d in goc], [10, 0, 7, 0])
	la("số mới", [(d["ma_hang"], d["du_ban"], k.da_co_du_ban(d)) for d in moi], [("B1", 100, True), ("B2", 0, True), ("B3", 0, False), ("B4", 0, False)])
	nc = {x["ma"]: x["can_lam"] for x in k.nhu_cau_banh(moi, [])}
	la("nhu cầu tính theo số mới", nc, {"B1": 100, "B2": 0, "B3": 0, "B4": 0})
	la("không có gì đổi thì giữ nguyên", k.ap_du_ban(goc, []), goc)


@ca("v859 app (Codex #816): màn Kế hoạch mua hàng chạy trên CẢ app ghép thật: Tab qua nhiều ô khi mạng chậm không mất số đang gõ, bảng máy tính có ảnh món")
def _node_trang():
	import subprocess

	goc = os.path.dirname(os.path.abspath(__file__))
	r = subprocess.run(["node", os.path.join(goc, "hanh_vi", "ke_hoach_mua_trang_859.js")], capture_output=True, text=True)
	la("ke_hoach_mua_trang_859.js", (r.returncode, r.stdout.strip().splitlines()[-1] if r.stdout.strip() else r.stderr[-300:]), (0, "30 ca dat, 0 ca hong, tong 30 ca."))


@ca("v859 app: màn Kế hoạch mua hàng và nút Nhập từ Excel của phiếu Đề xuất công thức chạy bộ kiểm hành vi node")
def _node():
	import subprocess

	goc = os.path.dirname(os.path.abspath(__file__))
	r = subprocess.run(["node", os.path.join(goc, "hanh_vi", "ke_hoach_mua_859.js")], capture_output=True, text=True)
	la("ke_hoach_mua_859.js", (r.returncode, r.stdout.strip().splitlines()[-1] if r.stdout.strip() else r.stderr[-300:]), (0, "7 dat, 0 hong"))
