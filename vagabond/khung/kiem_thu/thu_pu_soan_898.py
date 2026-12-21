"""Ca kiểm v898: quản lý nhập câu hỏi Pâtisserie University trên app (dao_tao_soan.py, bep/94-nhan-su-them.js),
và dấu ✓ ✕ đứng một mình nằm giữa ô (81-ui-b.js). Anh Việt 18/12/2026. Dữ liệu trong ca là dữ liệu giả."""

import json
import subprocess
from pathlib import Path

from vagabond.khung.kiem_thu.nen import ca, dung, gia_lap, la

frappe = gia_lap()
from vagabond import dao_tao as dt  # noqa: E402
from vagabond import dao_tao_soan as ds  # noqa: E402

GOC = Path(__file__).resolve().parents[3]
JS = GOC / "vagabond/public/js/bep/94-nhan-su-them.js"


def _cau(**k):
	c = {"cau_hoi": "Bánh kem lạnh cất đâu?", "do_kho": "de", "chu_de": "bao_quan", "lua_chon_a": "Tủ mát", "lua_chon_b": "Kệ thường",
		"lua_chon_c": "", "lua_chon_d": "", "dap_an": "a", "giai_thich": "Tủ mát sau 2 đến 6 độ."}
	c.update(k)
	return c


@ca("v898 trạng thái lưu: người không duyệt không đặt được Đang dùng, câu đang dùng bị sửa về Chờ duyệt, ai cũng bỏ được câu")
def _trang_thai():
	la("quản lý muốn dùng ngay", ds.trang_thai_luu("dung", False), "cho_duyet")
	la("quản lý sửa câu đang dùng", ds.trang_thai_luu("dung", False, "dung"), "cho_duyet")
	la("kế toán cho dùng", ds.trang_thai_luu("dung", True), "dung")
	la("quản lý bỏ câu", ds.trang_thai_luu("bo", False, "dung"), "bo")
	la("giá trị lạ về chờ duyệt", ds.trang_thai_luu("xyz", True), "cho_duyet")
	la("rỗng về chờ duyệt", ds.trang_thai_luu("", True), "cho_duyet")


@ca("v898 làm sạch và đếm: chỉ giữ ô câu hỏi, gọn khoảng trắng, đáp án chữ thường; đếm đủ ba trạng thái")
def _sach_dem():
	c = ds.lam_sach(dict(_cau(dap_an=" B ", cau_hoi="  Câu   hỏi  "), name="X", owner="ai"))
	la("đáp án chữ thường", c["dap_an"], "b")
	la("gọn khoảng trắng", c["cau_hoi"], "Câu hỏi")
	dung("không mang ô lạ", "name" not in c and "owner" not in c)
	la("đếm", ds.dem([{"trang_thai": "dung"}, {"trang_thai": "dung"}, {"trang_thai": "cho_duyet"}, {"trang_thai": "la"}]),
		{"cho_duyet": 1, "dung": 2, "bo": 0})


@ca("v898 dán nhiều câu: kiểm cả loạt trước, báo đúng số câu lỗi; có câu lỗi thì không ghi câu nào")
def _loat():
	la("loạt đúng", ds.kiem_loat([_cau(), _cau(cau_hoi="Câu hai?")]), [])
	loi = ds.kiem_loat([_cau(), _cau(dap_an="c"), _cau(lua_chon_b="")])
	la("hai câu lỗi", [x.split(":")[0] for x in loi], ["Câu 2", "Câu 3"])
	ghi = []
	cu_ghi = ds._ghi
	cu_quyen = ds._quyen
	try:
		ds._ghi = lambda ma, d, co: ghi.append(d)
		ds._quyen = lambda: False
		try:
			ds.nhap_nhieu(json.dumps([_cau(), _cau(dap_an="c")]))
			dung("phải chặn", False)
		except Exception as e:
			dung("báo chưa thêm câu nào", "Chưa thêm câu nào" in str(e))
		la("không ghi câu nào", ghi, [])
		kq = ds.nhap_nhieu(json.dumps([_cau(), _cau(cau_hoi="Câu hai?")]), "dung")
		la("quản lý dán xong vào chờ duyệt", (kq["so"], kq["trang_thai"], [d["trang_thai"] for d in ghi]), (2, "cho_duyet", ["cho_duyet", "cho_duyet"]))
		try:
			ds.nhap_nhieu(json.dumps([_cau()] * (ds.TOI_DA_DAN + 1)))
			dung("phải chặn quá trần", False)
		except Exception as e:
			dung("báo trần", "tối đa" in str(e))
	finally:
		ds._ghi = cu_ghi
		ds._quyen = cu_quyen


def _node(kich):
	r = subprocess.run(["node", "-e", kich, str(JS)], capture_output=True, cwd=GOC, timeout=60)
	la("node chạy được", (r.returncode, r.stderr.decode("utf-8")[-400:]), (0, ""))
	return json.loads(r.stdout.decode("utf-8"))


_NAP = ("const vm=require('vm'),fs=require('fs');const s=fs.readFileSync(process.argv[1],'utf8');"
	"const g={nsgBoDau:function(x){return String(x||'').toLowerCase().normalize('NFD').replace(/[\\u0300-\\u036f]/g,'').replace(/đ/g,'d');},"
	"coQuyenCaiDatNs:function(){return false;}};vm.createContext(g);"
	"vm.runInContext(s.slice(s.indexOf('var PS_TT'),s.indexOf('async function scrPuKho')),g);")


@ca("v898 một luật: app (psKiem) và máy chủ (dao_tao.kiem_cau) cùng nhận, cùng từ chối trên một bộ câu")
def _cung_luat():
	bo = [_cau(), _cau(lua_chon_c="Quầy", lua_chon_d="Kho", dap_an="d"), _cau(cau_hoi=""), _cau(cau_hoi="x" * 301),
		_cau(lua_chon_b=""), _cau(lua_chon_b="tủ mát"), _cau(lua_chon_d="Kho"), _cau(dap_an="c"), _cau(dap_an=""),
		_cau(chu_de=""), _cau(chu_de="la"), _cau(do_kho="sieu"), _cau(giai_thich="g" * 401), _cau(lua_chon_a="a" * 141),
		_cau(lua_chon_a="", lua_chon_c="Quầy"), _cau(dap_an="B"), _cau(cau_hoi="  ")]
	kq = _node(_NAP + "process.stdout.write(JSON.stringify(" + json.dumps(bo, ensure_ascii=False) + ".map(c=>vm.runInContext('psKiem('+JSON.stringify(c)+')',g))))")
	for i, (c, app) in enumerate(zip(bo, kq)):
		la("câu %d cùng kết luận" % i, bool(app), bool(dt.kiem_cau(c)))


@ca("v898 dán nhiều câu (psDocDan): khối cách dòng trống, dấu * là đáp án, đọc chủ đề và độ khó có dấu hay không dấu, báo câu lỗi")
def _doc_dan():
	chu = ("Bánh kem lạnh cất đâu?\nA. Tủ mát\n*B. Kệ\nGiải thích: Vì sao.\nChủ đề: Bảo quản\nĐộ khó: Dễ\n\n"
		"Lớp dưới entremet?\na) Dacquoise\n*b) Biscuit\nC. Sablé\nchủ đề: cong thuc\nđộ khó: vừa\n\n"
		"Thiếu đáp án\nA. Có\nB. Không\nChủ đề: Bảo quản\nĐộ khó: Dễ")
	k = _node(_NAP + "process.stdout.write(JSON.stringify(vm.runInContext('psDocDan('+JSON.stringify(" + json.dumps(chu, ensure_ascii=False) + ")+')',g)))")
	la("đọc được 2 câu", len(k["cau"]), 2)
	c1, c2 = k["cau"]
	la("câu 1", (c1["dap_an"], c1["chu_de"], c1["do_kho"], c1["giai_thich"]), ("b", "bao_quan", "de", "Vì sao."))
	la("câu 2 không dấu, chữ thường", (c2["dap_an"], c2["chu_de"], c2["do_kho"], c2["lua_chon_c"]), ("b", "cong_thuc", "vua", "Sablé"))
	la("báo câu 3", k["loi"], ["Câu 3: Chạm vòng tròn để chọn đáp án đúng."])
	for c in k["cau"]:
		la("máy chủ nhận câu đọc được", dt.kiem_cau(c), None)


@ca("v898 dấu ✓ ✕ một mình nằm giữa ô (hanh_vi/dau_mot_minh_898.js chạy uiBThayChu thật)")
def _dau():
	r = subprocess.run(["node", "vagabond/khung/kiem_thu/hanh_vi/dau_mot_minh_898.js"], cwd=GOC, capture_output=True, text=True, timeout=60)
	la("node xanh", (r.returncode, r.stderr[-400:]), (0, ""))
	dung("đủ ca (v906 thêm ca không treo màn nhiều dấu, v923 thêm hai ca giữ canh giữa đã khai, v930 thêm ca nút cộng trừ)", "14 ca dat" in r.stdout)


@ca("v898 quyền: màn mới nằm trong Cài đặt nhân sự, quyền cho dùng câu cùng bộ vai duyệt của máy chủ")
def _quyen():
	s = JS.read_text(encoding="utf-8")
	dung("nhóm Pâtisserie University mở scrPuKho", "k: 'dt'" in s and "go(scrPuKho)" in s)
	dung("app dùng coQuyenCaiDatNs (OB_VAI_CAI_DAT = cham_cong.VAI_DUYET)", "function psCoDuyet() { return !!coQuyenCaiDatNs(); }" in s)
	from vagabond import cham_cong as cc
	ob = (GOC / "vagabond/public/js/bep/82-onboard.js").read_text(encoding="utf-8")
	import re
	m = re.search(r"var OB_VAI_CAI_DAT = \[([^\]]*)\]", ob)
	la("cùng bộ vai", set(re.findall(r"'([^']+)'", m.group(1))), set(cc.VAI_DUYET))


@ca("v898 Codex #861: chạy bộ bấm thật (hanh_vi/pu_soan_898.js): dán còn câu lỗi thì không gọi máy chủ, giữ chữ đã dán; Bỏ câu hỏi confirmSheet, nút đỏ")
def _bam_that():
	r = subprocess.run(["node", "vagabond/khung/kiem_thu/hanh_vi/pu_soan_898.js"], cwd=GOC, capture_output=True, text=True, timeout=60)
	la("node xanh", (r.returncode, r.stderr[-400:]), (0, ""))
	dung("đủ ca", "6 ca dat" in r.stdout)
