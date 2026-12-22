# -*- coding: utf-8 -*-
"""v943 Bổ sung hồ sơ trong 30 ngày (anh Việt 22/12/2026).

Người đi làm gấp chưa kịp chuẩn bị giấy tờ: mục đặt mức "Bổ sung trong 30 ngày" không chặn Gửi duyệt,
nhưng màn Chấm công nhắc tới khi đủ. Ca ở đây giữ phép THUẦN (hạn, mốc chuyển mức, đủ hay thiếu, bổ sung
sau duyệt), cửa Chấm công không vỡ khi đọc hồ sơ lỗi, và màn app (hanh_vi/ho_so_30_ngay_943.js). Chuỗi
ghi thật ở kiem_that/thu_ho_so_30_ngay_943.py. Dữ liệu giả.
"""

import json
import subprocess
from pathlib import Path
from types import SimpleNamespace as NS
from unittest.mock import patch

from vagabond import ho_so_nhan_su as hs
from vagabond.khung.kiem_thu.nen import ca, dung, la

GOC = Path(__file__).resolve().parents[3]
CV = {"ho_ten": "A", "bo_phan": "B", "ngay_bat_dau": "2026-12-01", "loai_nv": "Toàn thời gian", "email": ""}


def _md(**k):
	"""Mọi mục Không bắt buộc, trừ mục ghi rõ: để ca chỉ nói về mục nó đang kiểm."""
	ra = {m[0]: "khong" for m in hs.MUC}
	ra.update(k)
	return ra


def _nhac(hoso, md, vao="2026-12-01", moc=None, hom="2026-12-10", dy=True, **k):
	return hs.nhac_bo_sung(hoso, md, dy, vao, moc or {}, hom, **k)


@ca("v943 mức mới: cài đặt nhận, giá trị lạ và ngày sinh vẫn bị chặn; mặc định các mục không đổi")
def _cai_dat():
	loi, _gt = hs.kiem_cai_dat({"muc_ho_so": json.dumps({"syll": "han"})})
	la("nhận mức 30 ngày", loi, "")
	dung("giá trị lạ", hs.kiem_cai_dat({"muc_ho_so": json.dumps({"syll": "30"})})[0])
	dung("ngày sinh luôn bắt buộc", hs.kiem_cai_dat({"muc_ho_so": json.dumps({"ngay_sinh": "han"})})[0])
	dung("không mục nào mặc định ở mức mới", "han" not in hs.che_do_muc(None).values())


@ca("v943 thiếu mục 30 ngày vẫn Gửi duyệt được, phần hiện Bổ sung sau và chưa tính xong; thiếu mục Bắt buộc vẫn chặn")
def _gui():
	md = _md(syll="han", ngay_sinh="bb")
	la("thiếu cả hai: chỉ mục bắt buộc chặn", hs.con_thieu({}, md, True), ["Thông tin cơ bản: ngày sinh"])
	h = {"ngay_sinh": "2001-03-14"}
	la("chỉ thiếu mục 30 ngày: gửi được", hs.con_thieu(h, md, True), [])
	la("lời nhắc thì có", len(hs.con_thieu(h, md, True, True)), 1)
	p = {x["k"]: x for x in hs.tinh_phan(h, md)}
	la("nhãn phần", (p["hoc_van"]["tt"], p["hoc_van"]["k_han"], p["co_ban"]["tt"]), ("han", ["syll"], "xong"))
	xong = hs.so_phan_xong(hs.tinh_phan(h, md))[0]
	la("bổ sung rồi thì thêm một phần xong", hs.so_phan_xong(hs.tinh_phan(dict(h, tep={"syll": {"ten": "a"}}), md))[0], xong + 1)


@ca("v943 hạn 30 ngày từ ngày vào làm: sát mốc còn 1, hôm nay, quá 1; qua cuối tháng 2 và cuối năm; đủ thì hết nhắc")
def _han():
	md = _md(syll="han")
	for hom, con, tt, chu in (("2026-12-10", 21, "cho_lam", "Còn 21 ngày"), ("2026-12-23", 8, "cho_lam", "Còn 8 ngày"),
			("2026-12-24", 7, "sap_han", "Còn 7 ngày"), ("2026-12-31", 0, "sap_han", "Hạn hôm nay"),
			("2027-01-01", -1, "qua_han", "Quá hạn 1 ngày")):
		n = _nhac({}, md, hom=hom)
		la(hom, (n["han"], n["con"], n["tt"], n["chu"]), ("2026-12-31", con, tt, chu))
	la("vào làm 30/01, năm thường", _nhac({}, md, vao="2027-01-30")["han"], "2027-03-01")
	la("vào làm 29/01, năm nhuận", _nhac({}, md, vao="2028-01-30")["han"], "2028-02-29")
	la("chưa có ngày vào làm thì tính từ hôm nay", _nhac({}, md, vao=None)["con"], 30)
	la("đủ thì hết nhắc", _nhac({"tep": {"syll": {"ten": "a"}}}, md), None)
	la("mục Không bắt buộc không nhắc", _nhac({}, _md()), None)
	n = _nhac({}, _md(ngay_sinh="bb"))
	la("chỉ thiếu mục Bắt buộc: nhắc, không có hạn", (n["so"], n["han"], n["con"], n["chu"]), (1, "", None, "Cần bổ sung"))


@ca("v943 người vào làm từ lâu không quá hạn ngay: tính từ ngày chuyển mức hoặc ngày mời nếu muộn hơn; nhiều mục lấy hạn sớm nhất")
def _moc():
	md = _md(syll="han")
	la("ngày chuyển mức muộn hơn", _nhac({}, md, vao="2020-01-01", moc={"syll": "2026-12-05"})["han"], "2027-01-04")
	la("ngày mời muộn hơn", _nhac({}, md, vao="2020-01-01", moc={"syll": "2026-12-05"}, ngay_moi="2026-12-08")["han"], "2027-01-07")
	la("ngày vào làm muộn hơn", _nhac({}, md, vao="2026-12-09", moc={"syll": "2026-12-05"}, ngay_moi="2026-12-08")["han"], "2027-01-08")
	n = _nhac({}, _md(syll="han", kham_sk="han"), vao="2020-01-01", moc={"syll": "2026-12-09", "kham_sk": "2026-12-05"})
	la("hai mục lấy hạn sớm nhất", (n["so"], n["han"]), (2, "2027-01-04"))

	def ghi(cu, sau, hom):
		return hs.ghi_moc_han({"muc_ho_so": json.dumps(sau)}, cu, hom)
	m1 = ghi({}, {"syll": "han"}, "2026-12-05")
	la("vừa chuyển: ghi hôm nay", json.loads(m1), {"syll": "2026-12-05"})
	cu = {"muc_ho_so": json.dumps({"syll": "han"}), "muc_han_tu": m1}
	la("lưu lại giữ mốc cũ, mục mới ghi hôm nay", json.loads(ghi(cu, {"syll": "han", "kham_sk": "han"}, "2026-12-20")),
		{"syll": "2026-12-05", "kham_sk": "2026-12-20"})
	la("rời mức thì bỏ mốc", ghi(cu, {"syll": "khong"}, "2026-12-20"), None)
	cu2 = {"muc_ho_so": json.dumps({"syll": "khong"}), "muc_han_tu": m1}
	la("quay lại mức này: mốc mới, không dùng mốc sót", json.loads(ghi(cu2, {"syll": "han"}, "2026-12-20")), {"syll": "2026-12-20"})
	for hong in ("", None, "{hong", "[]", '{"la": "2026-12-01", "syll": "sai"}'):
		la("mốc hỏng %r" % (hong,), hs.doc_moc_han(hong), {})


@ca("v943 bằng, chứng chỉ: phải có tệp từng dòng mới đủ; trình độ tới THPT không bị đòi bằng sau THPT; giám đốc vẫn được miễn")
def _danh_sach():
	h = {"trinh_do": "Cao đẳng", "bang_cap": [{"khe": "bang_1"}, {"khe": "bang_2"}], "tep": {"bang_1": {"ten": "a"}}}
	la("một dòng chưa có tệp", hs.du_muc(h, "bang_sau"), False)
	h["tep"]["bang_2"] = {"ten": "b"}
	la("đủ tệp", hs.du_muc(h, "bang_sau"), True)
	la("chưa có dòng nào", hs.du_muc({"trinh_do": "Đại học", "bang_cap": [], "tep": {}}, "bang_sau"), False)
	la("trình độ THPT", hs.du_muc({"trinh_do": "THPT"}, "bang_sau"), True)
	la("chưa chọn trình độ", hs.du_muc({}, "bang_sau"), False)
	la("chứng chỉ", (hs.du_muc({"chung_chi": [{"khe": "chung_chi_1"}]}, "chung_chi"),
		hs.du_muc({"chung_chi": [{"khe": "chung_chi_1"}], "tep": {"chung_chi_1": {"ten": "a"}}}, "chung_chi")), (False, True))
	la("giám đốc", (hs.che_do_cua({"syll": "han"}, True)["syll"], hs.che_do_cua({"syll": "han"}, False)["syll"]), ("khong", "han"))
	cu = [{"khe": "bang_1", "truong": "Cũ"}, {"khe": "bang_2", "truong": "Gõ nhầm"}]
	moi = [{"khe": "bang_1", "truong": "Đổi"}, {"khe": "bang_3", "truong": "Mới"}]
	la("bổ sung: dòng có tệp giữ nguyên, dòng chưa có tệp sửa được", hs.giu_ds(cu, moi, {"bang_1": {"ten": "a"}}),
		[{"khe": "bang_1", "truong": "Cũ"}, {"khe": "bang_3", "truong": "Mới"}])


@ca("v943 người mời bằng số chưa có email: vẫn gửi duyệt được, có hạn 30 ngày; đủ email hay hồ sơ không có phần này thì không nhắc")
def _email():
	md = _md()
	la("không chặn gửi", hs.con_thieu_du({}, md, True, CV), [])
	n = _nhac({}, md, cong_viec=CV)
	la("nhắc email", (n["thieu"], n["han"]), (["Công việc ở tiệm: email"], "2026-12-31"))
	la("có email", _nhac({}, md, cong_viec=dict(CV, email="a@vi-du.vn")), None)
	la("hồ sơ mời bằng email", _nhac({}, md), None)


class _Chan(Exception):
	pass


def _throw(m, *a, **k):
	raise _Chan(m)


def _luu_email(email_cu, du_lieu, bo_sung=True):
	doc = NS(trang_thai=hs.DA_DUYET, email=email_cu, bo_phan="B", flags={"vgb_bo_sung": bo_sung}, get=lambda k, d=None: d)
	ghi = []
	with patch.object(hs.frappe, "throw", _throw), patch.object(hs, "_mo_de_sua", lambda *a: (doc, None)), \
			patch.object(hs, "_cong_viec", lambda d: dict(CV, email=d.email)), patch.object(hs, "_ghi_nk", lambda d, t, c="": ghi.append(t)), \
			patch.object(hs, "_luu", lambda d: ghi.append("luu")), patch.object(hs, "_cho_man", lambda d: d):
		try:
			hs.luu_cong_viec("X", json.dumps(du_lieu), 1)
		except _Chan as e:
			return doc, ghi, str(e)
	return doc, ghi, ""


@ca("v943 bổ sung email sau duyệt: chỉ ghi ô Email, bộ phận giữ nguyên; email sai, trống, đã có, hồ sơ khoá thì chặn và không lưu")
def _email_sau_duyet():
	doc, ghi, loi = _luu_email("", {"email": " Moi@Vi-Du.vn ", "bo_phan": "KHAC", "ho_ten": "Tên khác"})
	la("lưu email", (loi, doc.email, doc.bo_phan, ghi), ("", "moi@vi-du.vn", "B", ["Bổ sung email", "luu"]))
	for ten, a in (("sai", ("", {"email": "abc@"})), ("trống", ("", {"email": ""})), ("đã có", ("cu@vi-du.vn", {"email": "moi@vi-du.vn"})),
			("khoá", ("", {"email": "moi@vi-du.vn"}, False))):
		doc, ghi, loi = _luu_email(*a)
		dung("%s bị chặn" % ten, bool(loi))
		la("%s không lưu" % ten, (ghi, doc.email), ([], a[0]))


@ca("v943 cửa Chấm công: lỗi đọc hồ sơ không làm hỏng màn chấm công, ghi Error Log; thẻ có mã hồ sơ và đang chờ duyệt")
def _cua():
	from vagabond import cham_cong as cc
	log = []

	def no(ma):
		raise RuntimeError("hong")
	with patch.object(hs, "nhac_cham_cong", no), patch.object(cc.frappe, "log_error", lambda *a, **k: log.append(a), create=True), \
			patch.object(cc.frappe, "get_traceback", lambda *a: "tb", create=True):
		la("trả None", cc._nhac_ho_so(NS(name="X")), None)
	la("có ghi lỗi", len(log), 1)
	doc = NS(name="HSNS-GIA-9", trang_thai=hs.CHO_DUYET)
	with patch.object(hs.frappe, "get_doc", lambda *a: doc, create=True), \
			patch.object(hs, "nhac_cua", lambda d: _nhac({}, _md(syll="han"))):
		n = hs.nhac_cham_cong("HSNS-GIA-9")
	la("thẻ", (n["ma"], n["cho_duyet"], n["so"], "thieu" in n), ("HSNS-GIA-9", 1, 1, False))


@ca("v943 màn app chạy thật trong DOM giả: chọn mức ở Cài đặt, thẻ nhắc Chấm công, ô Email sau duyệt (hanh_vi/ho_so_30_ngay_943.js)")
def _app():
	r = subprocess.run(["node", "vagabond/khung/kiem_thu/hanh_vi/ho_so_30_ngay_943.js"], cwd=GOC, capture_output=True, text=True, timeout=120)
	for dong in r.stdout.splitlines():
		print("      " + dong)
	la("node xanh", (r.returncode, r.stderr[-400:]), (0, ""))


@ca("v943 Codex #923: mọi tệp ca ERPNext thật có lưu Cài đặt nhân sự đều chạy trên Cài đặt riêng của ca (#793, loại 15)")
def _bench_cach_ly():
	thieu, co = [], 0
	for t in sorted((GOC / "vagabond" / "khung" / "kiem_that").glob("thu_*.py")):
		ma = t.read_text(encoding="utf-8")
		if "ob.cai_dat_luu(" in ma:
			co += 1
			if "cai_dat_rieng_cho_tep(__name__" not in ma and "singles_rieng(" not in ma:
				thieu.append(t.name)
	dung("có đọc được các tệp lưu cài đặt", co >= 3)
	la("tệp chưa cách ly", thieu, [])
