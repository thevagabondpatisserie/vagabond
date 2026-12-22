# -*- coding: utf-8 -*-
"""v701 Hồ sơ nhân sự người mới tự hoàn thiện (nhân sự đợt 1b; tài liệu PR #628 mục 8.1).

Luồng anh Việt chốt 28/11/2026: Phòng Nhân sự duyệt onboard thì người mới nhận email và
việc "Hoàn thiện hồ sơ nhân sự"; điền 5 phần, tải ảnh căn cước hai mặt (tự nén, tự đặt
tên), Gửi duyệt; Phòng Nhân sự duyệt (tạo hồ sơ Nhân viên) hoặc trả lại đúng phần.

Ca ở đây chạy phép THUẦN của vagabond/ho_so_nhan_su.py (đủ hay thiếu từng phần, luật
bằng THPT, chuẩn hoá từng phần, đặt tên tệp, nhận loại tệp, máy trạng thái và quyền, hạn
nhắc, hạn xoá giấy tờ, cài đặt 0 khác để trống) và cổng Việc cần làm cho người không có
vai bán hàng. Hành vi màn app ở hanh_vi/ho_so_nhan_su_701.js; chuỗi ghi thật trên ERPNext
ở kiem_that/thu_ho_so_nhan_su_701.py.
"""

import json
import re
import subprocess
import sys
import types
from pathlib import Path
from types import SimpleNamespace as NS
from unittest.mock import patch

from vagabond.khung.kiem_thu.nen import ca, dung, la, nem
from vagabond import ho_so_nhan_su as hs
from vagabond import onboard as ob

GOC = Path(__file__).resolve().parents[3]
MD = hs.che_do_muc(None)

# Hồ sơ đủ mọi mục bắt buộc mặc định (dữ liệu giả cùng dạng).
DU = {
	"ngay_sinh": "2001-03-14", "gioi_tinh": "Nam", "thuong_tru": "12 Đường Giả, Phường Một", "noi_o": "12 Đường Giả",
	"so_cccd": "079000000412", "ngay_cap": "2022-05-12",
	"ngan_hang": "Ngân hàng Giả", "so_tai_khoan": "0000004417", "chu_tai_khoan": "PHAN GIA HUY",
	"trinh_do": "THPT", "khong_co_bang_thpt": 0, "ly_do_khong_bang": "",
	"tep": {"cccd_1": {"ten": "a"}, "cccd_2": {"ten": "b"}, "bang_thpt": {"ten": "c"}, "syll": {"ten": "d"}},
	"bang_cap": [], "chung_chi": [],
}

# Bảng cỡ ảnh sau khi nén, dùng chung với hanh_vi/ho_so_nhan_su_701.js (cùng số).
BANG_NEN = (
	(4000, 3000, 1600, 1600, 1200),
	(3000, 4000, 1600, 1200, 1600),
	(1200, 900, 1600, 1200, 900),
	(1601, 1, 1600, 1600, 1),
	(4032, 3024, 1000, 1000, 750),
)


@ca("v701 đủ hay thiếu: hồ sơ đủ mục bắt buộc thì 5 phần xong; thiếu ảnh mặt sau thì Căn cước còn thiếu đúng mục đó")
def _du_thieu():
	p = {x["k"]: x for x in hs.tinh_phan(DU, MD)}
	la("năm phần", [x["k"] for x in hs.tinh_phan(DU, MD)], ["co_ban", "cccd", "ngan_hang", "hoc_van", "them"])
	la("đủ thì xong", [p[k]["tt"] for k in ("co_ban", "cccd", "ngan_hang", "hoc_van")], ["xong"] * 4)
	la("phần không bắt buộc chưa điền", p["them"]["tt"], "tuy_chon")
	la("đếm 5 trên 5", hs.so_phan_xong(hs.tinh_phan(DU, MD)), (5, 5))
	la("không còn thiếu khi đã đồng ý", hs.con_thieu(DU, MD, True), [])
	la("chưa đồng ý thì thiếu lời đồng ý đứng đầu", hs.con_thieu(DU, MD, False)[:1], ["Đồng ý cho dùng thông tin hồ sơ"])
	x = json.loads(json.dumps(DU))
	del x["tep"]["cccd_2"]
	p = {y["k"]: y for y in hs.tinh_phan(x, MD)}
	la("thiếu mặt sau: đang điền", (p["cccd"]["tt"], p["cccd"]["thieu"]), ("dang", ["Ảnh căn cước hai mặt"]))
	la("hồ sơ trống: chưa điền", {y["k"]: y["tt"] for y in hs.tinh_phan({}, MD)},
		{"co_ban": "chua", "cccd": "chua", "ngan_hang": "chua", "hoc_van": "chua", "them": "tuy_chon"})
	x = dict(DU, nguoi_khan_cap="Nguyễn Văn A, anh trai")
	la("điền phần không bắt buộc thì Đã điền", hs.tinh_phan(x, MD)[4]["tt"], "co")


@ca("v701 bằng THPT: Dưới THPT không cần bằng và lý do; từ THPT cần tệp hoặc Không có kèm lý do")
def _thpt():
	co = lambda **k: hs.du_muc(dict(DU, **k), "bang_thpt")
	dung("Dưới THPT, không tệp, không lý do vẫn đủ", co(trinh_do="Dưới THPT", tep={}))
	dung("THPT có tệp thì đủ", co(trinh_do="Cao đẳng"))
	dung("THPT không tệp không lý do thì thiếu", not co(tep={}))
	dung("Không có nhưng chưa lý do thì thiếu", not co(tep={}, khong_co_bang_thpt=1, ly_do_khong_bang="  "))
	dung("Không có, có lý do thì đủ", co(tep={}, khong_co_bang_thpt=1, ly_do_khong_bang="Mất bằng, đang làm lại"))
	dung("trình độ lạ thì thiếu", not co(trinh_do="Tiến sĩ danh dự"))
	dung("chưa chọn trình độ thì thiếu", not co(trinh_do=""))


@ca("v701 cài đặt mục: Ẩn thì phần đó không tính; mục bắt buộc đổi thành Không bắt buộc thì không chặn gửi; ngày sinh luôn bắt buộc")
def _che_do():
	cd = hs.che_do_muc(json.dumps({"anh_cccd": "an", "syll": "khong", "dan_toc": "khong", "ngay_sinh": "an", "la": "bb", "tai_khoan": "xxx"}))
	la("ảnh căn cước ẩn", cd["anh_cccd"], "an")
	la("ngày sinh không ẩn được (dữ liệu cũ sai vẫn đọc ra bắt buộc)", cd["ngay_sinh"], "bb")
	la("giá trị lạ dùng mặc định", cd["tai_khoan"], "bb")
	dung("mục lạ bỏ qua", "la" not in cd)
	x = json.loads(json.dumps(DU))
	x["tep"] = {"bang_thpt": {"ten": "c"}}
	p = {y["k"]: y for y in hs.tinh_phan(x, cd)}
	la("căn cước chỉ còn số và ngày cấp", p["cccd"]["tt"], "xong")
	la("không còn thiếu sơ yếu lý lịch", hs.con_thieu(x, cd, True), [])
	cd2 = dict(MD, so_cccd="an", anh_cccd="an")
	la("cả phần ẩn", hs.tinh_phan(DU, cd2)[1]["tt"], "an")
	la("đếm bỏ phần ẩn", hs.so_phan_xong(hs.tinh_phan(DU, cd2)), (4, 4))


@ca("v701 Cài đặt nhân sự nhóm Hồ sơ: trống là mặc định, 0 là 0, ô không gửi thì giữ, ngoài khoảng bị chặn")
def _cai_dat():
	la("chưa điền: mặc định", hs.lay_cai_dat({}), dict(hs.MAC_DINH, muc=MD, moc_han={}))
	la("0 ngày nhắc giữ 0", hs.lay_cai_dat({"nhac_truoc_ngay": 0, "giu_giay_to_ngay": 0})["nhac_truoc_ngay"], 0)
	loi, gt = hs.kiem_cai_dat({"nhac_truoc_ngay": "0", "giu_giay_to_ngay": "", "nen_kb": "400"})
	la("lưu 0, trống, số", (loi, gt), ("", {"nhac_truoc_ngay": 0, "giu_giay_to_ngay": None, "nen_kb": 400}))
	la("ô không gửi lên thì không đụng", hs.kiem_cai_dat({})[1], {})
	for k, v in (("nen_canh_dai", "100"), ("nen_kb", "1,5"), ("giu_giay_to_ngay", "-1"), ("nhac_het_han_ngay", "abc")):
		dung("%s=%s bị chặn" % (k, v), bool(hs.kiem_cai_dat({k: v})[0]))
	loi, gt = hs.kiem_cai_dat({"muc_ho_so": json.dumps({"syll": "khong", "anh_cccd": "bb", "dan_toc": "an"})})
	la("chỉ lưu mục khác mặc định", (loi, json.loads(gt["muc_ho_so"])), ("", {"syll": "khong"}))
	la("về hết mặc định thì xoá ô", hs.kiem_cai_dat({"muc_ho_so": json.dumps({"syll": "bb"})})[1], {"muc_ho_so": None})
	dung("ngày sinh không cho ẩn", "luôn bắt buộc" in hs.kiem_cai_dat({"muc_ho_so": {"ngay_sinh": "an"}})[0])
	dung("chế độ lạ bị chặn", bool(hs.kiem_cai_dat({"muc_ho_so": {"syll": "tuy"}})[0]))
	dung("mục lạ bị chặn", bool(hs.kiem_cai_dat({"muc_ho_so": {"luong": "bb"}})[0]))
	# Lớp đọc tabSingles của onboard (một nguồn, cùng luật da_cai cho ô số của nhóm Hồ sơ).
	la("ô số Frappe tự ghi 0 mà chưa cài là chưa điền", ob.doc_cai_dat([("nhac_truoc_ngay", "0"), ("da_cai", "[]")])["nhac_truoc_ngay"], None)
	la("ô đã cài đọc ra số nguyên", ob.doc_cai_dat([("nen_kb", "400"), ("da_cai", '["nen_kb"]')])["nen_kb"], 400)
	la("mục hồ sơ rỗng là chưa điền", ob.doc_cai_dat([("muc_ho_so", "")])["muc_ho_so"], None)
	la("màn Cài đặt có đủ 17 mục", len(hs.cai_dat_cho_man({})["muc"]), len(hs.MUC))


@ca("v701 chuẩn hoá từng phần: số căn cước, số tài khoản, mã số thuế, điện thoại, ngày sinh; tên chủ tài khoản in hoa không dấu")
def _chuan():
	hn = "2026-11-29"
	la("căn cước bỏ khoảng trắng", hs.chuan_phan("cccd", {"so_cccd": "0790 0000 0412", "ngay_cap": "2022-05-12"}, hn)[1]["so_cccd"], "079000000412")
	for v in ("12345", "07900000041a", "0790000004123"):
		dung("căn cước %s bị chặn" % v, bool(hs.chuan_phan("cccd", {"so_cccd": v}, hn)[0]))
	dung("chứng minh 9 số nhận", not hs.chuan_phan("cccd", {"so_cccd": "123456789"}, hn)[0])
	dung("ngày cấp tương lai bị chặn", bool(hs.chuan_phan("cccd", {"ngay_cap": "2026-12-01"}, hn)[0]))
	g = hs.chuan_phan("ngan_hang", {"so_tai_khoan": "0000 004.417", "chu_tai_khoan": "Phan Gia Huy", "ngan_hang": "Ngân hàng Giả"}, hn)[1]
	la("tài khoản chỉ số, tên in hoa không dấu", (g["so_tai_khoan"], g["chu_tai_khoan"]), ("0000004417", "PHAN GIA HUY"))
	la("chữ đ thành D", hs.chuan_phan("ngan_hang", {"chu_tai_khoan": "Đỗ Đức"}, hn)[1]["chu_tai_khoan"], "DO DUC")
	dung("tài khoản có chữ bị chặn", bool(hs.chuan_phan("ngan_hang", {"so_tai_khoan": "12AB3456"}, hn)[0]))
	dung("tài khoản 5 số bị chặn", bool(hs.chuan_phan("ngan_hang", {"so_tai_khoan": "12345"}, hn)[0]))
	for mst, ok in (("0312345678", True), ("079000000412", True), ("0312345678-001", True), ("031234567", False)):
		la("mã số thuế %s" % mst, not hs.chuan_phan("them", {"ma_so_thue": mst}, hn)[0], ok)
	dung("điện thoại khẩn cấp sai bị chặn", bool(hs.chuan_phan("them", {"sdt_khan_cap": "12345"}, hn)[0]))
	la("điện thoại khẩn cấp bỏ dấu chấm", hs.chuan_phan("them", {"sdt_khan_cap": "0900.000.318"}, hn)[1]["sdt_khan_cap"], "0900000318")
	dung("dưới 15 tuổi bị chặn", bool(hs.chuan_phan("co_ban", {"ngay_sinh": "2012-11-30"}, hn)[0]))
	dung("đủ 15 tuổi nhận", not hs.chuan_phan("co_ban", {"ngay_sinh": "2011-11-01"}, hn)[0])
	dung("giới tính lạ bị chặn", bool(hs.chuan_phan("co_ban", {"gioi_tinh": "Male"}, hn)[0]))
	la("lưu dở: ô trống hợp lệ", hs.chuan_phan("co_ban", {}, hn), ("", {"ngay_sinh": "", "gioi_tinh": "", "thuong_tru": "", "noi_o": ""}))
	dung("phần lạ bị chặn", bool(hs.chuan_phan("luong", {}, hn)[0]))
	g = hs.chuan_phan("hoc_van", {"trinh_do": "Dưới THPT", "khong_co_bang_thpt": 1, "ly_do_khong_bang": "x"}, hn)[1]
	la("Dưới THPT bỏ Không có và lý do", (g["khong_co_bang_thpt"], g["ly_do_khong_bang"]), (0, ""))
	dung("Không có mà thiếu lý do bị chặn", bool(hs.chuan_phan("hoc_van", {"trinh_do": "THPT", "khong_co_bang_thpt": "1"}, hn)[0]))


@ca("v701 danh sách bằng, chứng chỉ: dòng cũ giữ khe tệp; dòng mới lấy số mới, không dùng lại số đã xoá; bỏ dòng thì biết khe cần xoá tệp")
def _ds():
	hn = "2026-11-29"
	cu = {"bang_cap": [{"id": 1, "truong": "A", "khe": "bang_1"}, {"id": 2, "truong": "B", "khe": "bang_2"}], "chung_chi": []}
	loi, g = hs.chuan_phan("hoc_van", {"bang_cap": [{"id": 2, "truong": "B", "nam": "2023"}, {"truong": "C"}]}, hn, cu)
	la("không lỗi", loi, "")
	la("giữ dòng 2, dòng mới là 3", [(x["id"], x["khe"]) for x in g["bang_cap"]], [(2, "bang_2"), (3, "bang_3")])
	la("bỏ dòng 1 thì xoá tệp khe bang_1", hs.khe_bi_bo(cu["bang_cap"], g["bang_cap"]), ["bang_1"])
	loi, g = hs.chuan_phan("hoc_van", {"bang_cap": json.dumps([{"id": 7, "truong": "X"}, {"id": 7, "truong": "Y"}])}, hn, {})
	la("trùng số thì dòng sau lấy số mới", [x["id"] for x in g["bang_cap"]], [7, 8])
	dung("bằng không trường không ngành bị chặn", bool(hs.chuan_phan("hoc_van", {"bang_cap": [{"nam": "2020"}]}, hn)[0]))
	dung("năm lạ bị chặn", bool(hs.chuan_phan("hoc_van", {"bang_cap": [{"truong": "A", "nam": "1890"}]}, hn)[0]))
	dung("quá 10 dòng bị chặn", bool(hs.chuan_phan("hoc_van", {"chung_chi": [{"ten": "c%d" % i} for i in range(11)]}, hn)[0]))
	g = hs.chuan_phan("hoc_van", {"chung_chi": [{"ten": "An toàn thực phẩm", "het_han": "2027-05-01"}]}, hn)[1]
	la("chứng chỉ có khe", g["chung_chi"][0]["khe"], "chung_chi_1")


@ca("v701 tệp: tên theo luật 8.1, trùng tên thêm mã hồ sơ; nhận loại theo byte đầu; căn cước không nhận PDF; PDF tối đa 10 MB")
def _tep():
	la("mặt trước", hs.ten_tep("Phan Gia Huy", "cccd_1", "jpg"), "phan-gia-huy-cccd-1.jpg")
	la("mặt sau", hs.ten_tep("Phan Gia Huy", "cccd_2", "jpg"), "phan-gia-huy-cccd-2.jpg")
	la("bằng THPT PDF", hs.ten_tep("Đỗ Thị Ánh", "bang_thpt", "pdf"), "do-thi-anh-bang-thpt.pdf")
	la("bằng thứ 2, sơ yếu, khám, chứng chỉ", [hs.ten_tep("A B", k, "jpg") for k in ("bang_2", "syll", "kham_sk", "chung_chi_3")],
		["a-b-bang-2.jpg", "a-b-syll.jpg", "a-b-kham-sk.jpg", "a-b-chung-chi-3.jpg"])
	la("trùng tên thêm mã hồ sơ", hs.ten_tep("Phan Gia Huy", "cccd_1", "jpg", "HSNS-26-11-0007"), "phan-gia-huy-hsns-26-11-0007-cccd-1.jpg")
	la("khe lạ không có tên", hs.ten_tep("A", "luong", "jpg"), "")
	for khe in ("bang_0", "bang_100", "chung_chi_x", "../cccd_1", ""):
		la("khe %r không hợp lệ" % khe, hs.khe_hop_le(khe), None)
	la("khe thuộc mục", [hs.muc_cua_khe(k) for k in ("cccd_2", "bang_thpt", "bang_4", "chung_chi_1", "syll")],
		["anh_cccd", "bang_thpt", "bang_sau", "chung_chi", "syll"])
	la("loại theo byte đầu", [hs.loai_tep(b) for b in (b"\xff\xd8\xff\xe0abc", b"\x89PNG\r\n\x1a\nxx", b"RIFF1234WEBPVP8 ", b"%PDF-1.7", b"MZ\x90\x00", b"")],
		["jpg", "png", "webp", "pdf", None, None])
	dung("căn cước không nhận PDF", "không nhận PDF" in hs.kiem_tep("cccd_1", "pdf", 100))
	dung("tệp lạ bị chặn", bool(hs.kiem_tep("syll", None, 100)))
	dung("PDF quá 10 MB bị chặn", bool(hs.kiem_tep("syll", "pdf", 10 * 1024 * 1024 + 1)))
	dung("PDF 10 MB nhận", not hs.kiem_tep("syll", "pdf", 10 * 1024 * 1024))
	dung("ảnh to vẫn nhận (máy chủ nén lại)", not hs.kiem_tep("cccd_1", "jpg", 30 * 1024 * 1024))
	dung("tệp trống bị chặn", bool(hs.kiem_tep("syll", "jpg", 0)))
	for r, c, cd, er, ec in BANG_NEN:
		la("nén %dx%d cạnh %d" % (r, c, cd), hs.kich_thuoc_nen(r, c, cd), (er, ec))


@ca("v701 máy trạng thái hồ sơ: chỉ người mới sửa và gửi; có tài khoản Phòng Nhân sự thì chỉ họ duyệt, chưa có thì giám đốc; Kế toán không xem giấy tờ")
def _buoc():
	la("người mới lưu khi chưa gửi", hs.kiem_viec(hs.CHUA_GUI, "luu", True, False), ("", hs.CHUA_GUI))
	la("người mới gửi", hs.kiem_viec(hs.CHUA_GUI, "gui", True, False), ("", hs.CHO_DUYET))
	la("gửi lại sau khi trả", hs.kiem_viec(hs.TRA_LAI, "gui", True, False), ("", hs.CHO_DUYET))
	dung("người khác không sửa", bool(hs.kiem_viec(hs.CHUA_GUI, "luu", False, True)[0]))
	dung("đang chờ duyệt không sửa", bool(hs.kiem_viec(hs.CHO_DUYET, "luu", True, False)[0]))
	dung("đã duyệt khoá", bool(hs.kiem_viec(hs.DA_DUYET, "gui", True, False)[0]))
	la("duyệt", hs.kiem_viec(hs.CHO_DUYET, "duyet", False, True), ("", hs.DA_DUYET))
	la("trả lại", hs.kiem_viec(hs.CHO_DUYET, "tra_lai", False, True), ("", hs.TRA_LAI))
	dung("chưa gửi thì không duyệt", bool(hs.kiem_viec(hs.CHUA_GUI, "duyet", False, True)[0]))
	dung("không quyền không duyệt", bool(hs.kiem_viec(hs.CHO_DUYET, "duyet", True, False)[0]))
	dung("người mới tự duyệt hồ sơ mình không được", bool(hs.kiem_viec(hs.CHO_DUYET, "duyet", True, False)[0]))
	dung("có tài khoản: Phòng Nhân sự duyệt", hs.nguoi_duyet_duoc({ob.VAI_PNS}, True))
	dung("có tài khoản: giám đốc không duyệt thay", not hs.nguoi_duyet_duoc({"Giám đốc"}, True))
	dung("chưa có tài khoản: giám đốc duyệt", hs.nguoi_duyet_duoc({"Giám đốc"}, False))
	# v787 (anh Việt chốt 11/12/2026): Kế toán duyệt và xem giấy tờ thay Phòng Nhân sự bên ngoài.
	dung("chưa có tài khoản: Kế toán duyệt (v787)", hs.nguoi_duyet_duoc({"Accounts Manager"}, False))
	dung("có tài khoản: Kế toán không duyệt thay", not hs.nguoi_duyet_duoc({"Accounts Manager", "AP Kiểm soát (FIN)"}, True))
	dung("Kế toán xem giấy tờ (v787)", hs.xem_duoc({"Accounts Manager"}, False))
	# Nghiệm thu #737: chi tiết đối chiếu chỉ cho người duyệt đang được giao, Kế toán, giám đốc.
	la("ai thấy chi tiết đối chiếu", [hs.xem_doi_chieu(v, d) for v, d in ((set(), False), ({ob.VAI_PNS}, False), ({ob.VAI_PNS}, True),
		({"Accounts Manager"}, False), ({"AP Giám đốc"}, False), ({"VGB - Tuyển dụng"}, False))], [False, False, True, True, True, False])
	# Codex #737: lời đồng ý phải nói Kế toán xem được, đổi chữ là lên phiên bản; người đã đồng ý
	# bản cũ (HS-1) phải đồng ý lại trước khi tải giấy tờ.
	dung("lời đồng ý nêu Kế toán", "Kế toán" in hs.LOI_DONG_Y)
	dung("phiên bản lời đồng ý mới", not hs.PHIEN_BAN_DONG_Y.startswith("HS-1"))
	dung("đã đồng ý HS-1 thì phải đồng ý lại", not hs._da_dong_y({"dong_y_phien_ban": "HS-1 (29/11/2026)", "dong_y_luc": "2026-12-01 10:00:00"}))
	dung("đồng ý bản hiện tại thì đủ", hs._da_dong_y({"dong_y_phien_ban": hs.PHIEN_BAN_DONG_Y, "dong_y_luc": "2026-12-11 10:00:00"}))
	dung("quản lý tuyển dụng không xem giấy tờ", not hs.xem_duoc({"VGB - Tuyển dụng", "Stock Manager"}, False))
	dung("chính người đó xem", hs.xem_duoc(set(), True))
	dung("Phòng Nhân sự, giám đốc xem", hs.xem_duoc({ob.VAI_PNS}, False) and hs.xem_duoc({"AP Giám đốc"}, False))
	la("bấm hai lần", [hs.da_xu_ly_truoc(v, t) for v, t in (("gui", hs.CHO_DUYET), ("duyet", hs.DA_DUYET), ("duyet", hs.CHO_DUYET))], [True, True, False])
	la("trả lại chỉ mở phần bị trả", [hs.phan_sua_duoc(hs.TRA_LAI, p, ["cccd"]) for p in ("cccd", "co_ban")], [True, False])
	la("chưa gửi mở mọi phần, chờ duyệt khoá", [hs.phan_sua_duoc(hs.CHUA_GUI, "them", []), hs.phan_sua_duoc(hs.CHO_DUYET, "them", ["them"])], [True, False])
	la("trả lại phải chọn phần và lý do", [bool(hs.kiem_tra_lai([], "abc")[0]), bool(hs.kiem_tra_lai(["cccd"], " ")[0]),
		hs.kiem_tra_lai(["cccd", "la", "cccd", "co_ban"], "Ảnh loá")], [True, True, ("", ["cccd", "co_ban"])])


@ca("v701 hạn: nhắc trước ngày đi làm, quá ngày là quá hẹn; giấy tờ sắp hết hạn; xoá giấy tờ sau đúng số ngày giữ")
def _han():
	la("còn 3 ngày, nhắc 1", hs.han_hoan_thien("2026-12-02", 1, "2026-11-29")[0], "cho_lam")
	la("còn 1 ngày", hs.han_hoan_thien("2026-11-30", 1, "2026-11-29"), ("sap_han", "Hạn 30/11, trước ngày đi làm"))
	la("đúng ngày đi làm", hs.han_hoan_thien("2026-11-29", 1, "2026-11-29")[0], "sap_han")
	la("qua ngày đi làm", hs.han_hoan_thien("2026-11-28", 1, "2026-11-29"), ("qua_han", "Đã qua ngày đi làm 28/11"))
	la("nhắc 0 thì không nhắc sớm", hs.han_hoan_thien("2026-11-30", 0, "2026-11-29")[0], "cho_lam")
	la("qua năm", hs.han_hoan_thien("2027-01-01", 3, "2026-12-31")[0], "sap_han")
	h0 = {"kham_sk_het_han": "2026-12-20", "chung_chi": [{"ten": "An toàn thực phẩm", "het_han": "2027-06-01"}, {"ten": "Nghề", "het_han": ""}]}
	la("sắp hết trong 30 ngày", hs.giay_sap_het_han(h0, 30, "2026-11-29"), [("Giấy khám sức khoẻ", "2026-12-20")])
	la("nhắc 0 là tắt", hs.giay_sap_het_han(h0, 0, "2026-11-29"), [])
	la("đã hết hạn vẫn nhắc", hs.giay_sap_het_han({"kham_sk_het_han": "2026-01-01"}, 30, "2026-11-29"), [("Giấy khám sức khoẻ", "2026-01-01")])
	la("xoá sau 30 ngày: ngày 29 chưa, ngày 30 có", [hs.den_han_xoa("2026-10-30", 30, d) for d in ("2026-11-28", "2026-11-29")], [False, True])
	la("giữ 0 ngày xoá ngay", hs.den_han_xoa("2026-11-29", 0, "2026-11-29"), True)
	la("chưa có ngày nghỉ thì không xoá", hs.den_han_xoa(None, 30, "2026-11-29"), False)
	la("4 số cuối", (hs.an_so("0000 004 417"), hs.an_so("12")), ("số cuối 4417", ""))


def _vcl_nen(vai, co_ho_so):
	from vagabond import viec_can_lam as vcl
	bh = types.ModuleType("vagabond.ban_hang")
	bh.QUYEN_BAN_HANG = {"System Manager", "Sales User", "Sales Manager", "Bộ phận đặt hàng"}

	class ChanBH(Exception):
		pass

	def _kq():
		raise ChanBH("chưa được cấp quyền")
	bh._kiem_quyen = _kq
	goi = []

	def gom(ten, ra):
		def f(*a, **k):
			goi.append(ten)
			return ra
		return f
	fr = NS(session=NS(user="moi@example.com"), get_roles=lambda *a: list(vai), log_error=lambda *a, **k: None, get_traceback=lambda: "",
		get_all=lambda *a, **k: [], db=NS(get_value=lambda *a, **k: None, exists=lambda dt, loc: co_ho_so and dt == hs.DT and loc == {"nguoi_dung": "moi@example.com"}))
	return vcl, bh, ChanBH, goi, gom, fr


@ca("v701 Việc cần làm: người mới không vai bán hàng vào được và chỉ thấy hồ sơ của mình; tài khoản Phòng Nhân sự thấy onboard (lỗi v699)")
def _cong_vcl():
	import vagabond
	vcl, bh, ChanBH, goi, gom, fr = _vcl_nen([], True)
	dong = [{"loai": "ho_so_nv", "ma": "HSNS-1", "nhom": "Hoàn thiện hồ sơ nhân sự", "phu": "", "ngay": "2026-12-01", "tt": "sap_han"}]
	with patch.dict(sys.modules, {"vagabond.ban_hang": bh}), patch.object(vagabond, "ban_hang", bh, create=True), \
			patch.object(vcl, "frappe", fr), patch.object(vcl, "_viec_goi_y", gom("goi_y", [])), \
			patch.object(vcl, "_viec_ho_so_nv", gom("ho_so_nv", dong)), patch.object(vcl, "_viec_onboard", gom("onboard", [])), \
			patch.object(vcl, "_viec_xuat_kho", gom("xuat_kho", [{"loai": "xuat_kho", "ma": "X", "tt": "cho_lam"}])):
		kq = vcl.danh_sach()
		la("thấy hồ sơ của mình", [x["ma"] for x in kq["ds"]], ["HSNS-1"])
		la("nhãn sắp tới hạn có chữ", kq["ds"][0]["nhan_tt"], "sắp tới hạn")
		dung("không chạy nguồn kho", "xuat_kho" not in goi)
	vcl, bh, ChanBH, goi, gom, fr = _vcl_nen([], False)
	with patch.dict(sys.modules, {"vagabond.ban_hang": bh}), patch.object(vagabond, "ban_hang", bh, create=True), \
			patch.object(vcl, "frappe", fr), patch.object(vcl, "_viec_goi_y", gom("goi_y", [])):
		nem("không hồ sơ, không vai: vẫn chặn", lambda: vcl.danh_sach(), ChanBH)
	vcl, bh, ChanBH, goi, gom, fr = _vcl_nen([ob.VAI_PNS], False)
	dong = [{"loai": "onboard", "ma": "OB-1", "nhom": "Onboard chờ Phòng Nhân sự duyệt", "phu": "", "ngay": "", "tt": "cho_pns"}]
	with patch.dict(sys.modules, {"vagabond.ban_hang": bh}), patch.object(vagabond, "ban_hang", bh, create=True), \
			patch.object(vcl, "frappe", fr), patch.object(vcl, "_viec_goi_y", gom("goi_y", [])), \
			patch.object(vcl, "_viec_onboard", gom("onboard", dong)), patch.object(vcl, "_viec_ho_so_nv", gom("ho_so_nv", [])), \
			patch.object(vcl, "_viec_kiem_ke", gom("kiem_ke", [])):
		kq = vcl.danh_sach()
		la("Phòng Nhân sự thấy onboard", [x["ma"] for x in kq["ds"]], ["OB-1"])
		la("nhãn chờ Nhân sự, không mã thô", kq["ds"][0]["nhan_tt"], "chờ Nhân sự")
		dung("không chạy nguồn khác", "kiem_ke" not in goi)


@ca("v701 mọi mã trạng thái onboard và hồ sơ đưa vào Việc cần làm đều có chữ và màu (v699 hiện mã thô cho_gui, cho_pns)")
def _nhan_tt():
	from vagabond import viec_can_lam as vcl
	ma = set()
	for t in ("onboard.py", "ho_so_nhan_su.py"):
		mn = (GOC / "vagabond" / t).read_text(encoding="utf-8")
		ma |= set(re.findall(r'"(cho_[a-z]+|tra_lai|sap_han|qua_han)"', mn))
	ma |= {"cho_lam"}
	thieu = sorted(m for m in ma if m not in vcl.NHAN_TT or m not in vcl.MAU_TT)
	la("không mã nào thiếu chữ hoặc màu", thieu, [])
	dung("đếm đủ mã của hai mô đun", {"cho_duyet", "cho_gui", "cho_pns", "tra_lai", "sap_han", "qua_han"} <= ma)
	dung("có loại hồ sơ nhân sự", any(k == "ho_so_nv" for k, _t, _i in vcl.LOAI_PHIEU))
	dung("ai cũng thấy loại theo người", vcl.thay_duoc("ho_so_nv", set()) and vcl.thay_duoc("ho_so_nv", {"Giám đốc"}))


@ca("v701 dữ liệu giấy tờ chỉ nằm ở doctype riêng: chỉ quản trị đọc trên Desk, không lưu lịch sử sửa, mọi đường ghi ngoài app bị chặn; Employee không nhận giấy tờ")
def _doctype():
	d = json.loads((GOC / "vagabond" / "vagabond" / "doctype" / "vagabond_ho_so_nhan_su" / "vagabond_ho_so_nhan_su.json").read_text(encoding="utf-8"))
	la("chỉ System Manager có quyền", [p["role"] for p in d["permissions"]], ["System Manager"])
	la("không lưu lịch sử sửa (Version chép giấy tờ)", d["track_changes"], 0)
	o = {f["fieldname"]: f for f in d["fields"]}
	dung("mỗi onboard một hồ sơ", o["onboard"].get("unique") == 1)
	la("thứ tự trường khớp", d["field_order"], [f["fieldname"] for f in d["fields"]])
	for p in hs.O_PHAN.values():
		for k, _t in p:
			dung("có ô %s" % k, k in o)
	for k in ("tep", "nhat_ky", "phan_tra_lai", "dong_y_luc", "dong_y_phien_ban", "nhan_vien", "nguoi_dung", "ban_luu", "da_xoa_giay_to", "email_moi", "ten_khong_dau"):
		dung("có ô %s" % k, k in o)
	py = (GOC / "vagabond" / "vagabond" / "doctype" / "vagabond_ho_so_nhan_su" / "vagabond_ho_so_nhan_su.py").read_text(encoding="utf-8")
	dung("chặn ghi ngoài app", 'flags.get("vgb_ho_so")' in py)
	mn = (GOC / "vagabond" / "ho_so_nhan_su.py").read_text(encoding="utf-8")
	i = mn.find("def _tao_nhan_vien(")
	than = mn[i:mn.find("\ndef ", i + 10)]
	for o2 in ("so_cccd", "so_tai_khoan", "ma_so_thue", "tep", "user_id", "cell_number"):
		dung("Employee không nhận %s" % o2, '"%s"' % o2 not in than)
	dung("Employee không tạo quyền người dùng", '"create_user_permission": 0' in than)
	cd = json.loads((GOC / "vagabond" / "vagabond" / "doctype" / "vagabond_cai_dat_nhan_su" / "vagabond_cai_dat_nhan_su.json").read_text(encoding="utf-8"))
	co = {f["fieldname"] for f in cd["fields"]}
	dung("Cài đặt nhân sự có đủ ô nhóm Hồ sơ", set(hs.MAC_DINH) | {"muc_ho_so"} <= co)
	dung("đẩy mốc modified", cd["modified"] >= "2026-11-29 09:00")
	la("ô số nhóm Hồ sơ cùng luật da_cai", set(ob.SO_CAI_DAT_HS), set(hs.MAC_DINH))


@ca("v701 mọi cửa hồ sơ kiểm quyền xem trước khi trả màn có giấy tờ; tải tệp đi qua đúng một đường kiểm")
def _cua():
	import ast
	mn = (GOC / "vagabond" / "ho_so_nhan_su.py").read_text(encoding="utf-8")
	cay = ast.parse(mn)
	ham = {n.name: n for n in cay.body if isinstance(n, ast.FunctionDef)}
	for t in ("xem", "dong_y", "luu_phan", "xoa_tep", "xem_tep", "gui", "duyet", "tra_lai", "_tai"):
		src = ast.get_source_segment(mn, ham[t])
		goi = [m.start() for m in re.finditer(r"_kiem_xem\(|_mo_de_sua\(|_chuyen\(", src)]
		tra = [m.start() for m in re.finditer(r"_cho_man\(|_ket_qua\(|return ra\b", src)]
		dung("%s kiểm quyền" % t, bool(goi))
		dung("%s kiểm trước mọi lần trả màn" % t, not tra or min(goi) < min(tra))
	for t in ("_mo_de_sua", "_chuyen"):
		src = ast.get_source_segment(mn, ham[t])
		dung("%s kiểm xem trước xung đột" % t, src.find("_kiem_xem(") < src.find("_xung_dot("))
	src = ast.get_source_segment(mn, ham["tai_tep"])
	dung("tai_tep chỉ đọc tệp rồi gọi _tai", "_tai(" in src and "_ghi" not in src)
	dung("cron xoá giấy tờ có đăng ký", "vagabond.ho_so_nhan_su.xoa_giay_to_nghi_viec" in (GOC / "vagabond" / "hooks.py").read_text(encoding="utf-8"))


@ca("v701 Phòng Nhân sự duyệt onboard là mốc duy nhất tạo hồ sơ; nhật ký onboard ghi trước khi lưu")
def _moc():
	import ast
	mn = (GOC / "vagabond" / "onboard.py").read_text(encoding="utf-8")
	cay = ast.parse(mn)
	ham = {n.name: ast.get_source_segment(mn, n) for n in cay.body if isinstance(n, ast.FunctionDef)}
	dung("mốc gọi tạo hồ sơ", "tao_tu_onboard(doc)" in ham["_sau_khi_pns_duyet"])
	p = ham["pns_duyet"]
	dung("tạo hồ sơ trước khi lưu phiếu (nhật ký không mất)", p.find("_sau_khi_pns_duyet(doc)") < p.find("_luu(doc)"))
	goi = [t for t, s in ham.items() if "tao_tu_onboard" in s]
	la("chỉ một chỗ gọi", goi, ["_sau_khi_pns_duyet"])
	la("chỉ pns_duyet gọi mốc", [t for t, s in ham.items() if "_sau_khi_pns_duyet(" in s and t != "_sau_khi_pns_duyet"], ["pns_duyet"])


@ca("v701 màn hồ sơ nhân sự trên app chạy thật trong DOM giả (hanh_vi/ho_so_nhan_su_701.js)")
def _app():
	r = subprocess.run(["node", "vagabond/khung/kiem_thu/hanh_vi/ho_so_nhan_su_701.js"], cwd=GOC, capture_output=True, text=True, timeout=120)
	for dong in r.stdout.splitlines():
		print("      " + dong)
	la("node xanh", (r.returncode, r.stderr[-400:]), (0, ""))
	dung("node đã chạy đủ bảng nén", ("bang nen %d dong" % len(BANG_NEN)) in r.stdout)


@ca("v701 Codex #635: đổi email người mới sau khi đã có hồ sơ: chưa gửi thì chuyển sang tài khoản đúng và gửi lại email mời; đã gửi duyệt thì phiếu onboard chặn đổi email")
def _doi_email():
	import ast
	la("chỉ đổi được khi chưa gửi", [hs.doi_email_duoc(t) for t in (None, hs.CHUA_GUI, hs.CHO_DUYET, hs.TRA_LAI, hs.DA_DUYET)],
		[True, True, False, False, False])
	mn = (GOC / "vagabond" / "ho_so_nhan_su.py").read_text(encoding="utf-8")
	cay = ast.parse(mn)
	ham = {n.name: ast.get_source_segment(mn, n) for n in cay.body if isinstance(n, ast.FunctionDef)}
	t = ham["tao_tu_onboard"]
	dung("nhánh hồ sơ đã có xét email mới", "_doi_email(doc, email, co_ban)" in t and "doi_email_duoc(doc.trang_thai)" in t)
	dung("đổi email thì gửi lại email mời sau khi lưu", t.find("_luu(doc)") < t.find("_gui_thu_moi(doc, bool(doc.tai_khoan_moi))"))
	# v917: phần xoá đã điền và chuyển tài khoản tách thành _xoa_da_dien, _chuyen_tai_khoan (dùng chung với đổi số).
	d = "\n".join(ham[k] for k in ("_doi_email", "_xoa_da_dien", "_chuyen_tai_khoan"))
	dung("đổi email gọi đủ hai phần chung", "_xoa_da_dien(doc)" in ham["_doi_email"] and "_chuyen_tai_khoan(doc, cu, cu_moi, nguoi, co_ban)" in ham["_doi_email"])
	for x in ("_xoa_file(muc)", 'doc.tep = "{}"', "doc.dong_y_luc = None", "_tai_khoan(email, co_ban)", '"enabled", 0'):
		dung("đổi email: %s" % x, x in d)
	dung("chỉ tắt tài khoản do luồng này tạo, chưa có chức vụ, không hồ sơ khác dùng",
		"cu_moi" in d and 'frappe.get_roles(cu)' in d and '"nguoi_dung": cu' in d)
	mo = (GOC / "vagabond" / "onboard.py").read_text(encoding="utf-8")
	c2 = ast.parse(mo)
	luu = [ast.get_source_segment(mo, n) for n in c2.body if isinstance(n, ast.FunctionDef) and n.name == "luu"][0]
	dung("phiếu onboard kiểm trước khi ghi", "chan_doi_email(doc.name" in luu and luu.find("chan_doi_email") < luu.find("doc.update(gt)"))

