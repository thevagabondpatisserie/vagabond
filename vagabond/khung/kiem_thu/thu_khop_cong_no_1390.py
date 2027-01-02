# -*- coding: utf-8 -*-
"""v1390: tiền khách chuyển khoản khớp vào hoá đơn bán còn nợ (kế toán trưởng 02/01/2027).

Chốt: trả phần còn lại của tờ đã trả ngay một phần, trả một phần, trả nhiều tờ, chỉ ghi tên hay mã số thuế;
và các ca KHÔNG được tự khớp: số hoá đơn của chính khách, tên người trùng họ, hai người mua, hai cách cộng.
Mọi dữ liệu là dữ liệu giả."""
import subprocess
from pathlib import Path

from vagabond import khop_cong_no as K
from vagabond.khung.kiem_thu.nen import ca, dung, la


def _hd(name, con, no=None, so="", mst="", ten="", khach="KH-1", ten_khach="", ngay="2026-12-10"):
	return {"name": name, "so": so, "mst": mst, "ten_xhd": ten, "khach": khach, "ten_khach": ten_khach, "ngay": ngay,
		"con": con, "no": con if no is None else no, "tra_ngay": 0 if no is None else con - no}


MAU = "CÔNG TY TNHH PHÒNG TRÀ MẪU ĐƠN VIỆT NAM"


def _chac(ds, nd, tien, ngay="2026-12-20"):
	r = K.de_xuat(ds, nd, tien, ngay)
	return r["chac"], r["phan"]


@ca("v1390: tờ trả ngay một phần, dư sổ cái còn cả tờ: khách trả đúng phần công nợ kèm số hoá đơn thì khớp; đúng phần trả ngay cũng khớp")
def _phan_con_lai():
	hd = [_hd("SI-1", 1000000, 300000, so="00001234")]
	la("phần công nợ", _chac(hd, "THANH TOAN HD 1234", 300000), (["SI-1"], "no"))
	la("phần trả ngay", _chac(hd, "THANH TOAN HD 1234", 700000), (["SI-1"], "ngay"))
	la("cả tờ", _chac(hd, "THANH TOAN HD 1234", 1000000), (["SI-1"], "ca_to"))


@ca("v1390: trả một phần hay trả gộp theo số hoá đơn phải có thêm tên hay mã số thuế; chỉ có số thì không tự khớp, vì có thể là số hoá đơn của chính khách")
def _so_kem_ten():
	hd = [_hd("SI-1", 1000000, so="1234", ten=MAU, mst="0399999991"), _hd("SI-2", 500000, so="1235", ten=MAU, mst="0399999991")]
	la("một phần, có tên", _chac(hd, "CTY PHONG TRA MAU DON TT HD 1234", 400000), (["SI-1"], "no"))
	la("một phần, thiếu tên", _chac(hd, "TT HD 1234", 400000), ([], ""))
	la("hai tờ, có mã số thuế", _chac(hd, "MST 0399999991 TT HD 1234 HD 1235", 1500000), (["SI-1", "SI-2"], "no"))
	la("trả dư thì không tự khớp", _chac(hd[:1], "CTY PHONG TRA MAU DON TT HD 1234", 1060000), ([], ""))
	dung("trả dư vẫn bày để người xem", K.de_xuat(hd[:1], "CTY PHONG TRA MAU DON TT HD 1234", 1060000)["goi_y"][0]["dau"] == ["so", "ten"])


@ca("v1390: chỉ có tên công ty: đúng một tờ hoặc đủ mọi tờ tới ngày chuyển thì khớp; ghi số hoá đơn mà không tờ nào mang số đó thì để người chọn")
def _ten():
	hd = [_hd("SI-1", 1000000, ten=MAU), _hd("SI-2", 500000, ten=MAU), _hd("SI-3", 70000, ten=MAU, ngay="2026-12-25"), _hd("SI-9", 500000, ten_khach="Khách Lẻ Mẫu")]
	nd = "CONG TY TNHH PHONG TRA MAU DON VN chuyen tien banh"
	la("đúng một tờ", _chac(hd, nd, 500000), (["SI-2"], "no"))
	la("đủ mọi tờ tới ngày chuyển", _chac(hd, nd, 1500000), (["SI-1", "SI-2"], "no"))
	la("hai tờ cùng số tiền", _chac(hd + [_hd("SI-4", 500000, ten=MAU)], nd, 500000), ([], ""))
	la("ghi số hoá đơn lạ", _chac(hd, nd + " HD 777", 500000), ([], ""))
	la("không dấu hiệu gì, trùng số tiền", _chac(hd, "CHUYEN TIEN", 1000000), ([], ""))


@ca("v1390: tên công ty của hai người mua cùng khớp thì không đoán; tên người phải đủ cả tên")
def _ten_de_nham():
	hai = [_hd("SI-1", 500000, ten=MAU, mst="0399999991"), _hd("SI-2", 900000, ten=MAU, mst="0399999992")]
	la("hai mã số thuế", _chac(hai, "CTY PHONG TRA MAU DON", 500000), ([], ""))
	bang = [("CÔNG TY TNHH NGUYÊN", "NGUYEN VAN MAU chuyen tien", False), ("Nguyễn Văn Mẫu Thử", "NGUYEN VAN MAU chuyen", False),
		("Nguyễn Văn Mẫu Thử", "NGUYEN VAN MAU THU ck", True), ("An", "AN chuyen tien", False), ("CÔNG TY TNHH TRÀ M", "CONG TY TNHH TRA M tt", True),
		("CÔNG TY CỔ PHẦN BẾP MẪU SÀI GÒN", "CTY CP BEP MAU SAI GON TT", True), ("", "CHUYEN TIEN", False)]
	la("tên", [K.co_ten(t, nd) for t, nd, _x in bang], [x for _t, _nd, x in bang])
	la("mã số thuế", [K.dau_hieu(_hd("x", 1, mst=m), nd)["mst"] for m, nd in (("0399999991", "MST:0399999991 tt"), ("0399999991-001", "0399999991 tt"),
		("0399999991", "0399999991001 tt"), ("0399999991", "FT10399999991 tt"), ("", "tt"))], [True, True, True, False, False])


@ca("v1390: tên gần giống người mua khác thì máy không tự nhận, chỉ bày cho kế toán xem hay bỏ qua; đúng trọn tên mới nhận (Codex #1482)")
def _ten_gan_giong():
	an, cty, an_phat = "Nguyễn Văn An", MAU, "CÔNG TY TNHH BẾP MẪU"
	bang = [(an, "NGUYEN VAN ANH chuyen tien", 0), (an, "NGUYEN VAN AN chuyen tien", 2), (an, "NGUYENVANAN CK", 2), (an, "MBVCB 123 NGUYEN VAN AN", 2),
		(an, "LE NGUYEN VAN AN ck", 1), (an, "NGUYEN VAN AN BINH ck", 1), (an, "NGUYEN VAN AN TIEN", 1), (an, "NGUYEN VAN AN thanh toan", 2),
		(cty, "CTY PHONG TRA MAU HONG ck", 1), (cty, "CTY PHONG TRA MAUX DON ck", 0), (cty, "CTY PHONG TRA MAU DON ck", 2), (cty, "FT99 CONG TY TNHH PHONG TRA MAU DO", 2),
		(cty, "CONG TY TNHH PHONG TRA MAU", 2), (cty, "CTY PHONG TRA MAU ck", 1), (cty, "CTY TNHH SEN PHONG TRA MAU DON ck", 1), (cty, "CTY TNHH TM DV PHONG TRA MAU DON", 2),
		("CÔNG TY TNHH PHÒNG TRÀ MẪU", "CTY PHONG TRA MAU PHAT ck", 1), ("CÔNG TY TNHH PHÒNG TRÀ MẪU", "CTY PHONG TRA MAU HONG ck", 1),
		(an_phat, "CONG TY TNHH BEP MAU HONG tt", 1), (an_phat, "CONG TY TNHH BEP MAU tt", 2)]
	la("mức tên", [(nd, K.muc_ten(t, nd)) for t, nd, _m in bang], [(nd, m) for _t, nd, m in bang])
	hd = [_hd("SI-1", 500000, ten_khach=an)]
	la("An nợ, Anh chuyển đúng số tiền", _chac(hd, "NGUYEN VAN ANH chuyen tien", 500000), ([], ""))
	la("An chuyển", _chac(hd, "NGUYEN VAN AN chuyen tien", 500000), (["SI-1"], "no"))
	la("tên dài hơn: không nhận nhưng có bày", ([h["name"] for h in K.de_xuat(hd, "LE NGUYEN VAN AN ck", 500000)["goi_y"]], _chac(hd, "LE NGUYEN VAN AN ck", 500000)), (["SI-1"], ([], "")))
	la("số hoá đơn kèm tên gần giống, trả một phần", _chac([_hd("SI-1", 500000, so="1234", ten_khach=an)], "LE NGUYEN VAN AN TT HD 1234", 200000), ([], ""))
	la("hai người giống tên cùng nợ", _chac(hd + [_hd("SI-2", 70000, ten_khach="Văn An Bình Mẫu", khach="KH-2"), _hd("SI-3", 90000, ten_khach="Lê Nguyễn Văn An", khach="KH-3")],
		"LE NGUYEN VAN AN ck", 90000), ([], ""))


@ca("v1390: phiếu thu nháp đã phủ hết nợ thì tờ rời danh sách nợ; màn vẫn chỉ tới phiếu đã lập, không mời lập lần hai (QA #1482)")
def _da_co_phieu():
	from unittest import mock

	from vagabond import may_soan_sao_ke as ms

	for co, ds in (("PE-GIA-1", []), ("PE-GIA-1", [_hd("SI-1", 500000, ten=MAU)]), ("", [])):
		r = {"chieu": "vao", "nhom": "khac", "mo_ta": "CTY PHONG TRA MAU DON ck", "tien": 500000, "ngay": "2026-12-20", "viec": "cũ"}
		with mock.patch.object(ms.khop_cong_no, "ung_vien", lambda *a: ds), mock.patch.object(ms, "phieu_thu_cua", lambda ref: co):
			ms._soan_thu(r, "CTY", {}, "FTGIA1")
		la("phiếu %s, %d tờ" % (co, len(ds)), (r.get("da_co_phieu"), r.get("may_soan"), co in r["viec"] if co else r["viec"]), (co or None, None, True if co else "cũ"))


@ca("v1390: tờ Khách lẻ được gán lại khách chịu nợ: dò và tìm theo tên khách chịu nợ, không theo tên cũ (Codex #1494)")
def _gan_lai_khach():
	from unittest import mock

	import frappe

	from vagabond import cong_no
	from vagabond import thu_tien as tt

	hoi = []

	def doc(dt, filters=None, **k):
		hoi.append((dt, filters["name"][1]))
		return [frappe._dict(name="KH-MAU", customer_name="Nguyễn Văn Mẫu Thử")]
	rows = [dict(name="SI-1", customer="KH-LE", ten_khach="Khách lẻ", vgb_khach_no="KH-MAU", du_no=500000, ngay="2026-12-10"),
		dict(name="SI-2", customer="KH-2", ten_khach="Trần Thị Mẫu Hai", vgb_khach_no="", du_no=70000, ngay="2026-12-10")]
	with mock.patch.object(frappe, "get_all", doc), mock.patch.object(tt, "phan_bo_nhap_theo_hd", lambda ds: {}), \
			mock.patch.object(cong_no, "con_lap_phieu", lambda ds, nhap: {h["name"]: h["outstanding_amount"] for h in ds}):
		ra = K._gan_o(rows, {"SI-1": 500000, "SI-2": 70000})
	la("tên khách chịu nợ", [(h["khach"], h["ten_khach"]) for h in ra], [("KH-MAU", "Nguyễn Văn Mẫu Thử"), ("KH-2", "Trần Thị Mẫu Hai")])
	la("chỉ hỏi khách đã gán lại, một lượt", hoi, [("Customer", ["KH-MAU"])])
	la("nội dung mang tên khách chịu nợ thì khớp", _chac(ra, "NGUYEN VAN MAU THU ck", 500000), (["SI-1"], "no"))
	la("gõ tìm tên khách chịu nợ", [h["name"] for h in K.loc_tim(ra, "mẫu thử")], ["SI-1"])


@ca("v1390: trả vài tờ trong số đang nợ: duy nhất một cách cộng thì tick sẵn, không tự lập; hai cách thì không tick")
def _to_hop():
	hd = [_hd("SI-1", 100000, ten=MAU), _hd("SI-2", 250000, ten=MAU), _hd("SI-3", 400000, ten=MAU)]
	r = K.de_xuat(hd, "CTY PHONG TRA MAU DON", 350000, "2026-12-20")
	la("không tự lập", r["chac"], [])
	la("tick sẵn", [h["name"] for h in r["goi_y"] if h["chon"]], ["SI-1", "SI-2"])
	r = K.de_xuat(hd + [_hd("SI-4", 250000, ten=MAU)], "CTY PHONG TRA MAU DON", 350000, "2026-12-20")
	la("hai cách cộng", [h["name"] for h in r["goi_y"] if h["chon"]], [])
	la("quá nhiều tờ thì không dò", K.to_hop([_hd("SI-%d" % i, 10 ** i) for i in range(13)], 11), [])


@ca("v1390: số hoá đơn lặp lại mỗi năm: tờ phát hành sau ngày khách chuyển không tự khớp, không tick sẵn ở mọi nhánh, chỉ bày cho người chọn (Codex #1482)")
def _to_phat_hanh_sau():
	cu, moi = _hd("SI-1", 1000000, so="1234", ten=MAU), _hd("SI-2", 500000, so="1234", ten=MAU, khach="KH-2", ngay="2027-01-01")
	la("đúng số, đúng tiền nhưng phát hành sau", _chac([cu, moi], "TT HD 1234", 500000, "2026-12-15"), ([], ""))
	la("cùng khoản, chuyển sau ngày phát hành", _chac([cu, moi], "TT HD 1234", 500000, "2027-01-02"), (["SI-2"], "no"))
	la("một phần kèm tên: nhận tờ năm trước", _chac([cu, moi], "CTY PHONG TRA MAU DON TT HD 1234", 400000, "2026-12-15"), (["SI-1"], "no"))
	la("trả gộp kèm tên: không cộng tờ phát hành sau", _chac([cu, moi], "CTY PHONG TRA MAU DON TT HD 1234", 1500000, "2026-12-15"), ([], ""))
	r = K.de_xuat([cu, _hd("SI-3", 70000, ten=MAU), _hd("SI-4", 30000, ten=MAU, ngay="2027-01-01")], "CTY PHONG TRA MAU DON", 100000, "2026-12-15")
	la("tổ hợp không tick tờ phát hành sau", ([h["name"] for h in r["goi_y"] if h["chon"]], len(r["goi_y"])), ([], 3))


@ca("v1390: tờ vừa công nợ vừa phần trả ngay chưa có phiếu thu: chỉ tự nhận khi tiền đúng bằng đúng một phần, còn lại kế toán nói khách trả phần nào (Codex #1482)")
def _phan_nao():
	h = [_hd("SI-1", 1000000, 700000, so="1234", ten=MAU)]
	la("đúng phần trả ngay, nhỏ hơn công nợ", _chac(h, "TT HD 1234", 300000), (["SI-1"], "ngay"))
	la("đúng công nợ", _chac(h, "TT HD 1234", 700000), (["SI-1"], "no"))
	la("một phần, có tên: không đoán", _chac(h, "CTY PHONG TRA MAU DON TT HD 1234", 200000), ([], ""))
	doi = [_hd("SI-1", 1000000, 500000, so="1234", ten=MAU)]
	for nd in ("TT HD 1234", "CTY PHONG TRA MAU DON"):
		r = K.de_xuat(doi, nd, 500000, "2026-12-20")
		la("hai phần bằng nhau: " + nd, (r["chac"], [x["chon"] for x in r["goi_y"]]), ([], [1]))
	la("kế toán chọn", [K.phan_thu(t, tien, c) for t, tien, c in ((doi, 500000, "no"), (doi, 500000, "ngay"), (doi, 500000, ""), (doi, 500000, "khac"),
		(h, 200000, "no"), (h, 200000, "ngay"), (h, 500000, "ngay"), (h, 800000, "no"), (h, 300000, "no"), (h, 300000, ""))], ["no", "ngay", "", "", "no", "ngay", "", "", "no", "ngay"])
	la("tờ chỉ có một phần", [K.phan_thu([x], 100, "") for x in (_hd("a", 500, 500), _hd("b", 500, 0))], ["no", "ca_to"])
	dung("câu hỏi nêu hai phần", "700.000" in K.cau_hoi_phan(h, 200000) and "300.000" in K.cau_hoi_phan(h, 200000) and "lớn hơn từng phần" in K.cau_hoi_phan(h, 800000))


@ca("v1390 màn: kế toán chọn hoá đơn khách trả, tổng đã chọn hiện ngay, trả dư thì nút khoá; lập xong màn nói còn bước nào (hanh_vi/khop_cong_no_1390.js)")
def _hanh_vi():
	goc = Path(__file__).resolve().parents[3]
	r = subprocess.run(["node", "vagabond/khung/kiem_thu/hanh_vi/khop_cong_no_1390.js"], cwd=goc, capture_output=True, text=True, timeout=180)
	dung("ca hành vi đạt:\n" + (r.stdout + r.stderr)[-1500:], r.returncode == 0 and " 0 ca hong" in r.stdout)
