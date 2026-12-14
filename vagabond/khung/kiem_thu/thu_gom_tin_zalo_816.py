"""v816: gom 138 loại tin Zalo nội bộ thành 34 loại (anh Việt duyệt kế hoạch 14/12/2026).

Chốt: mọi mã nguồn có đúng một mã gom cùng bộ phận; nhóm tích mã gom nhận mọi mã nguồn
gộp vào đó và KHÔNG nhận tin cùng loại của bộ phận khác (tới lượt ai người đó nhận);
bản vá đổi tick giữ đúng tin nhóm đang nhận; bản JS trùng từng chữ và cùng luật."""

import json
import subprocess
import sys
from pathlib import Path

from vagabond.khung.kiem_thu.nen import ca, dung, la

if not hasattr(sys.modules["frappe"].utils, "get_url"):
	sys.modules["frappe"].utils.get_url = lambda *a, **k: "https://vagabond.test"

from vagabond import kenh_zalo as kz  # noqa: E402
from vagabond import tin_gop  # noqa: E402

GOI = Path(__file__).resolve().parents[2]
JS = str(GOI / "public/js/cai_dat_loi_chung.js")


def _node(ma, *thamso):
	r = subprocess.run(["node", "-e", "var V=require(process.argv[1]);" + ma, JS] + list(thamso),
		capture_output=True, text=True, timeout=30)
	if r.returncode:
		raise AssertionError(r.stderr[-800:])
	return json.loads(r.stdout)


@ca("v816 danh mục gom: 138 mã nguồn đều có mã gom cùng bộ phận, đúng 34 loại, không trùng mã nguồn")
def _danh_muc():
	la("mọi mã nguồn có mã gom", sorted(set(kz.TIN) - set(kz.GOP)), [])
	la("không có mã gom cho mã không còn", sorted(set(tin_gop.LOAI_CUA_MA) - set(kz.TIN)), [])
	la("đúng 34 loại gom", len({g.split("_")[0] for g in kz.TIN_GOP}), 34)
	la("đủ 34 loại của kế hoạch", sorted({g.split("_")[0] for g in kz.TIN_GOP}), sorted(tin_gop.LOAI_MOI))
	dung("ít dòng tích hơn hẳn 138", len(kz.TIN_GOP) <= 60)
	la("mã gom không trùng mã nguồn", sorted(set(kz.TIN_GOP) & set(kz.TIN)), [])
	for g, v in kz.TIN_GOP.items():
		la("dòng %s cùng một bộ phận" % g, sorted({kz.TIN[m][0] for m in v[4]}), [v[0]])
		dung("dòng %s có tên và giải thích" % g, v[1] and v[2].startswith("Gồm: "))
		for m in v[4]:
			la("GOP %s ngược đúng" % m, kz.GOP[m], g)
	la("tên riêng chỉ cho dòng có thật", sorted(set(tin_gop.TEN_RIENG) - set(kz.TIN_GOP)), [])
	la("thứ tự theo bộ phận", [v[0] for v in kz.TIN_GOP.values()],
		sorted([v[0] for v in kz.TIN_GOP.values()], key=list(kz.BO_PHAN).index))


def _nhom(**k):
	r = {"ten_nhom": "N", "chat_id": "c1", "bat": 1, "loai_tin": "", "chu_de": "", "tin_nhan": ""}
	r.update(k)
	return r


MA_TRAN = [
	# (tên ca, Tin nhận, mã nguồn, nhận không)
	("tích phiếu chi kế toán, nhận tin đã duyệt chờ chuyển", "v1_kt", "kt_app_da_duyet", True),
	("tích phiếu chi kế toán, nhận tin bị trả lại", "v1_kt", "kt_app_tra_lai", True),
	("tích phiếu chi kế toán, KHÔNG nhận tin chờ giám đốc duyệt", "v1_kt", "bgd_app_cho_duyet", False),
	("tích đề xuất món của Bếp, KHÔNG nhận tin kế toán tạo mã", "v3_bep", "kt_mon_moi_cho", False),
	("tích đề xuất món của Bếp, nhận tin trả lại công thức", "v3_bep", "bep_cong_thuc_tra_lai", True),
	("tích nhật ký kho, nhận tin đã nhập (gom cuối ngày)", "b2_kho", "kho_da_nhap", True),
	("tích việc kho đầu ngày, nhận tồn âm", "v11_kho", "kho_ton_am", True),
	("tích cuối ngày chưa chốt sổ, nhận hoá đơn trùng", "c1_kt", "hd_trung", True),
	("nhóm chưa qua bản vá: mã nguồn cũ vẫn nhận", "hd_trung", "hd_trung", True),
	("trộn mã cũ và mã gom", "hd_trung, v15_kt", "kt_ds_bill_lech", True),
	("tin không mã không tới nhóm đã tích", "c1_kt", None, False),
	("mã gom lạ không nhận gì", "zz_kt", "hd_trung", False),
]


@ca("v816 chon_nhom: nhóm tích mã gom nhận mọi tin gộp vào đó, không nhận tin cùng loại của bộ phận khác")
def _chon_nhom():
	for ten, tn, ma, mong in MA_TRAN:
		la(ten, bool(kz.chon_nhom([_nhom(tin_nhan=tn)], "viec", "kho", ma)), mong)


@ca("v816 coNhomZalo (JS) cùng luật chon_nhom trên ma trận mã gom")
def _js_cung_luat():
	ds = [{"doc": {"zalo_nhom": [_nhom(tin_nhan=tn)]}, "ma": ma} for _, tn, ma, _ in MA_TRAN]
	js = _node("var ds=JSON.parse(process.argv[2]);process.stdout.write(JSON.stringify(ds.map(function(x){"
		"return V.coNhomZalo(x.doc,'viec','kho',x.ma);})))", json.dumps(ds))
	la("hai bản cùng luật", js, [mong for *_, mong in MA_TRAN])


@ca("v816 bản JS VGB_ZALO_TIN_GOP trùng từng chữ kenh_zalo.TIN_GOP, cùng thứ tự; hộp chọn chỉ liệt kê mã gom")
def _js_trung():
	j = _node("process.stdout.write(JSON.stringify({g:V.ZALO_TIN_GOP,k:Object.keys(V.ZALO_TIN_GOP),"
		"hop:V.tinTheoBoPhan().map(function(b){return b.tin.map(function(t){return t.ma;});})}))")
	la("cùng thứ tự", j["k"], list(kz.TIN_GOP))
	la("cùng nội dung", j["g"], {k: list(v[:4]) + [list(v[4])] for k, v in kz.TIN_GOP.items()})
	la("hộp chọn đúng các mã gom", [m for b in j["hop"] for m in b], list(kz.TIN_GOP))


CA_DOI = [
	("trống giữ nguyên", "", None),
	("mã cũ sang mã gom, gộp trùng", "kt_app_da_duyet, kt_app_tra_lai", "v1_kt"),
	("nhiều loại, xếp theo danh mục gom", "hd_trung, kt_ds_bill_lech, kt_app_da_duyet", "v1_kt, v15_kt, c1_kt"),
	("đã là mã gom, đúng thứ tự thì không đổi", "v1_kt, c1_kt", None),
	("đã là mã gom, sai thứ tự thì xếp lại", "c1_kt, v1_kt", "v1_kt, c1_kt"),
	("mã lạ giữ lại cuối để kiem_bo_loc báo", "hd_trung, tin_la", "c1_kt, tin_la"),
	("dấu chấm phẩy và khoảng trắng", " kho_da_nhap ; kho_da_huy ", "b2_kho"),
]


@ca("v816 doi_tin_nhan: nhóm đang nhận tin nào vẫn nhận tin đó dưới mã gom, chạy lại không đổi")
def _doi():
	for ten, cu, mong in CA_DOI:
		moi = tin_gop.doi_tin_nhan(cu, kz.GOP, kz.TIN_GOP)
		la(ten, moi, mong)
		sau = moi if moi is not None else cu
		la(ten + ", chạy lại", tin_gop.doi_tin_nhan(sau, kz.GOP, kz.TIN_GOP), None)
		for m in kz.tach_ds(cu):
			if m in kz.TIN:
				dung(ten + ": vẫn nhận " + m, bool(kz.chon_nhom([_nhom(tin_nhan=sau)], "viec", "kho", m)))
	# JS dùng cùng phép khi lưu từ hộp chọn (mã lạ bỏ, máy chủ chặn mã lạ).
	js = _node("var ds=JSON.parse(process.argv[2]);process.stdout.write(JSON.stringify(ds.map(function(s){"
		"return V.chuanTinNhan(V.tachMa(s)).join(', ');})))", json.dumps([c for _, c, _ in CA_DOI]))
	mong = []
	for _, c, _ in CA_DOI:
		sau = tin_gop.doi_tin_nhan(c, kz.GOP, kz.TIN_GOP) or c
		mong.append(", ".join(x.strip() for x in sau.split(",") if x.strip() in kz.TIN_GOP))
	la("chuanTinNhan (JS) cùng kết quả", js, mong)


@ca("v816 kiem_bo_loc nhận mã gom và mã nguồn cũ, vẫn chặn mã lạ")
def _bo_loc():
	la("mã gom hợp lệ", kz.kiem_bo_loc([_nhom(tin_nhan="v1_kt, b2_kho")]), "")
	la("mã nguồn cũ vẫn hợp lệ", kz.kiem_bo_loc([_nhom(tin_nhan="hd_trung")]), "")
	dung("mã lạ bị chặn", "zz_kt" in kz.kiem_bo_loc([_nhom(tin_nhan="v1_kt, zz_kt")]))


@ca("v816 tich_theo_moc: nhóm đã sang mã gom vẫn được tích tin mới theo mốc, không tích trùng")
def _moc():
	# Mốc bh_weborder_moi (v7_bh), tin mới bh_weborder_tx_huy cùng v7_bh: đã có thì không đổi.
	la("tin mới cùng mã gom với mốc thì thôi", kz.tin_them_theo_moc("v7_bh", "bh_weborder_tx_huy", "bh_weborder_moi"), None)
	# Mốc mkt_bai_cho_duyet (v21_mkt), tin mới khác loại: tích mã gom của tin mới.
	la("tin mới khác loại thì tích mã gom của nó", kz.tin_them_theo_moc("v21_mkt", "mkt_bao_cao_uu_dai", "mkt_bai_cho_duyet"),
		"v21_mkt, b5_mkt")
	la("nhóm chưa nhận mốc giữ nguyên", kz.tin_them_theo_moc("c1_kt", "mkt_bao_cao_uu_dai", "mkt_bai_cho_duyet"), None)
	la("nhóm còn mã cũ giữ luật cũ", kz.tin_them_theo_moc("bh_weborder_moi", "bh_weborder_tx_huy", "bh_weborder_moi"),
		"bh_weborder_moi, bh_weborder_tx_huy")
	la("nhóm trống giữ nguyên", kz.tin_them_theo_moc("", "bh_weborder_tx_huy", "bh_weborder_moi"), None)
