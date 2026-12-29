# -*- coding: utf-8 -*-
"""v707: sửa các lỗi lượt nghiệm thu giao diện mới 02/12/2026 (issue #631).

Lượt kiểm 23 màn x 4 khung trên site bản 705 ra các lỗi UI107 (chip dạng nút), UI108 tới UI114.
Mỗi ca dưới chốt đúng cái bẫy đã thấy trên site:

  - UI107: chip lọc dạng thẻ BUTTON chọn bằng Enter hay Space, màn vẽ lại sau khi hỏi máy chủ, tiêu
    điểm về đầu trang. Ca node đi qua móc hopGan thật (hanh_vi/chip_nut_ve_lai_707.js).
  - UI112: số 0 trên chip trạng thái bị "so ? ... : ''" nuốt (sổ mẫu lỗi loại 14).
  - UI113: danh sách đợt tặng quà in thẳng mã "Dang chay". Chữ trạng thái gom về MỘT bảng máy chủ.
  - UI108, UI105, UI111: luật CSS của lớp ui-b, kiểm thứ tự luật (luật sau thắng luật trước).

Toàn phép thuần, không Frappe, không requests.
"""

import io
import json
import os
import re
import subprocess

from vagabond.khung.kiem_thu import loc_gon_ma
from vagabond.khung.kiem_thu.nen import ca, gia_lap, la

GOI = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
GOC = os.path.dirname(GOI)
BEP = os.path.join(GOI, "public", "js", "bep")


def _doc(*duong):
	return io.open(os.path.join(*duong), encoding="utf-8").read()


def _ham_js(src, ten):
	"""Cắt nguyên thân một hàm cấp ngoài cùng trong phần bep/ để chạy riêng bằng node."""
	i = src.index("\nfunction " + ten + "(")
	return src[i + 1:src.index("\n}\n", i) + 2]


def _node(ma):
	r = subprocess.run(["node", "-e", ma], capture_output=True, cwd=GOC)
	la("node chạy được: " + r.stderr.decode("utf-8")[:300], r.returncode, 0)
	return json.loads(r.stdout.decode("utf-8"))


@ca("v707 #631 UI107: chip lọc dạng nút (posc, aria-pressed) chọn bằng Enter hay Space, màn vẽ lại sau 1,2 giây; tiêu điểm về đúng chip mới, không về ô số cùng khoá; thôi khi người dùng thao tác khác; không kéo về dưới hộp vừa mở")
def _chip_nut_ve_lai_v707():
	r = subprocess.run(["node", os.path.join(GOI, "khung", "kiem_thu", "hanh_vi", "chip_nut_ve_lai_707.js")], capture_output=True, cwd=GOC)
	la("node chạy được", r.returncode, 0)
	k = json.loads(r.stdout.decode("utf-8"))
	la("Enter trên chip Đã khớp đủ: lọc, vẽ lại muộn, tiêu điểm ở chip posc mới đang chọn (không ở ô số button.btn cùng khoá)",
		k["enter"], {"da_loc": "du", "da_ve_lai": True, "chip_cu_con": False, "tieu_diem": "posc posc-on:du", "dang_bam": "true"})
	la("Space trên chip Tất cả: tiêu điểm ở chip Tất cả mới", k["space"], {"da_loc": "", "tieu_diem": "posc posc-on:"})
	la("bấm phím khác trước khi màn vẽ xong: không kéo tiêu điểm về", k["da_thao_tac_khac"], {"da_loc": "chua", "tieu_diem": None})
	la("chip mở hộp: tiêu điểm không bị kéo về nút nằm dưới hộp", k["mo_hop"], {"hop_mo": True, "tieu_diem_ngoai_hop": False})


@ca("v707 #631 UI112: chip trạng thái các màn Xuất kho hiện cả số 0 (Tất cả 0, Chờ ghi sổ 0); chip không có bộ đếm vẫn không có số")
def _chip_dem_0_v707():
	src = _doc(BEP, "45-xuat-kho-them.js")
	ma = ("var h=function(s){return String(s==null?'':s)};var posChipNut=function(a,c){return '<button '+a+'>'+c+'</button>'};" +
		"var xktLoaiTT=function(x){return x.tt};" +
		"".join(_ham_js(src, t) for t in ("xktChip", "xktHangChip", "xktChipNhom", "xktDemTT")) +
		"var ds=[{k:'',ten:'Tất cả'},{k:'cho',ten:'Chờ ghi sổ'},{k:'xong',ten:'Đã ghi sổ'}];" +
		"var a=xktChipNhom(ds,'',  'data-tb',xktDemTT([]));" +
		"var b=xktChipNhom(ds,'cho','data-tb',xktDemTT(Array(112).fill({tt:'xong'})));" +
		"var c=xktChipNhom(ds,'',  'data-tb',null);" +
		"var so=function(x){return (x.match(/<b>\\d+<\\/b>/g)||[]).join(',')};" +
		"process.stdout.write(JSON.stringify({rong:so(a),co:so(b),khong_dem:so(c)}))")
	k = _node(ma)
	la("kho rỗng: Tất cả 0, Chờ ghi sổ 0, Đã ghi sổ 0", k["rong"], "<b>0</b>,<b>0</b>,<b>0</b>")
	la("có phiếu (màn Xuất kho phục vụ trên site): Tất cả 112, Chờ ghi sổ 0, Đã ghi sổ 112", k["co"], "<b>112</b>,<b>0</b>,<b>112</b>")
	la("không truyền bộ đếm: không chip nào có số", k["khong_dem"], "")


@ca("v707 #631 UI112 quét cùng loại (sổ mẫu lỗi 14): không chip đếm nào trong bep/ còn giấu số 0 bằng phép thử đúng sai")
def _quet_giau_0_v707():
	loi = []
	for t in sorted(os.listdir(BEP)):
		if not t.endswith(".js"):
			continue
		for i, d in enumerate(_doc(BEP, t).splitlines(), 1):
			if re.search(r"\((dem\[[^\]]+\]|so|n) \? ' <b>'", d):
				loi.append("%s:%d" % (t, i))
	la("chỗ còn giấu số 0", loi, [])


@ca("v707 #631 UI112: hai con số bấm lọc ở thẻ tóm tắt Xuất kho là nút cao 44 điểm, đi được bằng phím")
def _tom_tat_xuat_kho_v707():
	src = _doc(BEP, "45-xuat-kho-them.js")
	ma = ("var h=function(s){return String(s)};var vxSo=function(n){return String(n)};" +
		"var xktLoaiTT=function(x){return x.tt};" + _ham_js(src, "xktTomTat") +
		"process.stdout.write(JSON.stringify(xktTomTat([{tt:'cho'},{tt:'xong'}],function(){return 1},'phiếu')))")
	html = _node(ma)
	so = re.findall(r'<span data-tt="(\w+)"([^>]*)>', html)
	la("hai ô số", [s[0] for s in so], ["cho", "xong"])
	for tt, thuoc in so:
		la("ô %s là nút vào được bằng phím, có lớp vùng chạm" % tt,
			all(x in thuoc for x in ('role="button"', 'tabindex="0"', 'data-phim="1"', 'class="xktso"')), True)
	la("lớp vùng chạm cao 44", ".xkttt .xktso{display:inline-flex;align-items:center;column-gap:.3em;min-height:44px" in src, True)


@ca("v707 #631 UI113: trạng thái đợt tặng quà đọc từ MỘT bảng chữ máy chủ (danh mục lập đợt và danh sách đợt), danh sách không in mã không dấu")
def _tt_dot_tang_qua_v707():
	gia_lap()
	from vagabond import tang_qua as tq
	la("Dang chay thành Đang chạy", tq.ten_trang_thai_dot("Dang chay"), "Đang chạy")
	# v714 (anh Việt 04/12/2026): bỏ Nháp, đợt mở ra là chạy; đợt cũ còn ghi Nháp hiện là Đang chạy.
	la("mã rỗng và Nháp cũ hiện là Đang chạy", [tq.ten_trang_thai_dot(""), tq.ten_trang_thai_dot("Nhap")], ["Đang chạy", "Đang chạy"])
	la("mã lạ trả nguyên", tq.ten_trang_thai_dot("Khac"), "Khac")
	la("mọi mã trạng thái chọn được đều có chữ và dòng giải thích", [sorted(tq.TEN_TT_DOT), sorted(tq.PHU_TT_DOT)], [sorted(tq.TT_DOT_CHON)] * 2)
	py = _doc(GOI, "tang_qua.py")
	# v708: thêm bảng chữ ngắn cho chip (TEN_NGAN_TT_DOT); ngoài hai bảng đó không chỗ nào tự viết chữ.
	la("không còn chỗ tự viết chữ trạng thái (bảng chữ dài và bảng chữ ngắn)",
		[d.split("=")[0].strip() for d in py.splitlines() if '"Đang chạy"' in d], ["TEN_TT_DOT", "TEN_NGAN_TT_DOT"])
	ds = py[py.index("def ds_dot("):py.index("def danh_sach(")]
	la("ds_dot gắn ten_trang_thai", 'd["ten_trang_thai"] = ten_trang_thai_dot(' in ds, True)
	js = _doc(BEP, "34-crm-tang-qua.js")
	# v708: thẻ đợt hiện chip trạng thái bằng chữ ngắn có dấu của máy chủ (ten_tt_ngan), ca v708 UI113 kiểm chi tiết.
	la("danh sách đợt hiện chữ có dấu của máy chủ, không in thẳng mã", "tqChipTtDot(d)" in js and "h(d.ten_tt_ngan)" in js
		and "h(d.trang_thai_dot" not in js, True)


@ca("v707 #631 UI108, UI105, UI111: luật ui-b cho khe chữ trong nút, chip dài hai dòng và thanh đáy Vận đơn; luật chip dài đứng SAU luật chip gốc")
def _css_ui_b_v707():
	src = _doc(BEP, "81-ui-b.js")
	khe = "'html.ui-b .btn,html.ui-b .chip{column-gap:.3em}"
	la("nút và chip có khe cột (giữ khoảng trắng giữa chữ và số)", khe in src, True)
	goc = src.index("'html.ui-b .chip{min-height:var(--ui-tap);display:inline-flex")
	dai = src.index("'html.ui-b .chip{padding-top:8px;padding-bottom:8px;line-height:1.25}")
	la("luật chip dài đứng sau luật chip gốc (cùng độ ưu tiên, luật sau thắng)", dai > goc, True)
	posc = src.index("html.ui-b .posc{background:var(--ui-glass-solid)!important")
	la("posc có padding !important nên luật dài cũng !important và đứng sau", dai > posc and "html.ui-b .posc{padding-top:8px!important" in src, True)
	# Đây chỉ là chốt chữ để luật không bị xoá lặng lẽ. Phép đo thật (nút lấp ô, số hàng, chiều cao thanh đáy,
	# khe chữ, chip dài) chạy bằng Chromium có CSS: cong_cu/ui_b/kich_ban_707.cjs (Codex #642 P1).
	la("thanh đáy Vận đơn: nút lấp đủ ô, lề trong 8", "'html.ui-b .vdfoot>.btn{flex:none!important;width:100%!important;max-width:none!important;" in src
		and "'padding-left:8px!important;padding-right:8px!important;white-space:nowrap;font-size:var(--ui-fs-15)!important}' +" in src, True)
	la("thanh đáy Vận đơn: màn từ 600 điểm bốn nút một hàng", "'@media (min-width:600px){html.ui-b .vdfoot{grid-template-columns:repeat(4,1fr)!important}}' +" in src, True)
	vd = _doc(BEP, "12-van-don.js")
	foot = [d for d in vd.splitlines() if "nutF.length > 3" in d]
	la("thanh đáy 4 nút: lưới hai cột mang lớp vdfoot", len(foot) == 1 and '<div class="vdfoot"' in foot[0] and "grid-template-columns:1fr 1fr" in foot[0], True)
	la("có kịch bản đo bằng trình duyệt cho bản 707", os.path.exists(os.path.join(GOC, "cong_cu", "ui_b", "kich_ban_707.cjs")), True)


@ca("v707 #631 UI109, UI110, UI114: ô tìm Bút toán và Giá vốn tạm tính chữ trái cỡ thường; số tiền Bút toán sát mép phải; chip trạng thái Đơn giao của quầy luôn có số; nút Ngày sau, Kỳ sau là mũi tên")
def _man_le_v707():
	bt = _doc(BEP, "21-ke-toan-khac.js")
	gv = _doc(BEP, "53-gia-von-tam.js")
	for ten, s, ma in (("Bút toán", bt, "btQ"), ("Giá vốn", gv, "gvtQ")):
		o = re.search(r'<input class="tin"[^>]*id="' + ma + r'"[^>]*>', s).group(0)
		la("ô tìm %s: kiểu search, chữ trái, cỡ 15, không đậm" % ten,
			all(x in o for x in ('type="search"', "text-align:left", "font-size:15px", "font-weight:400")), True)
	la("Bút toán: cột chữ giãn, số tiền margin-left auto", '<div class="hub-t" style="flex:1;min-width:0">' in bt and "margin-left:auto" in bt, True)
	dq = _doc(BEP, "76-don-giao-quay.js")
	la("Đơn giao của quầy: không giấu số 0 trên chip trạng thái", "dem[n[0]] ? ' <b>'" not in dq and "' <b>' + (dem[n[0]] || 0) + '</b>'" in dq, True)
	for t in ("12-van-don.js", "14-bao-cao.js", "38-ke-hoach-sx.js", "44-kpi.js"):
		s = _doc(BEP, t)
		la("%s: nút sau dùng ▸ (mũi tên), không ▶ (giao diện mới vẽ thành nút phát)" % t, "▸" in s and "▶" not in s, True)


@ca("v707 #631 UI106: nút Quay lại đăng nhập và Quên mật khẩu? cao ít nhất 44 điểm cả ở giao diện cũ")
def _lgfp_44_v707():
	src = _doc(BEP, "00-nen.js")
	la("button.lgfp có min-height 44", "button.lgfp{display:block;width:100%;min-height:44px;" in src, True)




@ca("v708 #631 (ảnh iPhone 02/12): dòng Vận đơn hiện ĐỦ ghi chú in, không cắt ở 38 ký tự; chip ghi chú mang lớp riêng để được xuống dòng; dòng có lớp vdhub và hàng nút vdnut để điện thoại xếp hai tầng")
def _van_don_dong_v708():
	src = _doc(BEP, "12-van-don.js")
	gc = "15h30 / COD HAPPY BIRTHDAY, viết chữ lên bánh màu xanh, kèm nến số 3 và thiệp nhỏ ghi tên bé"
	ma = ("var h=function(s){return String(s==null?'':s)};var VD_TT_MAU={};var VD_TT_ICON={};var vdDiemNgan=function(x){return x};" +
		_ham_js(src, "vdThe") + _ham_js(src, "vdDauXn") + _ham_js(src, "vdHuyHieu") +
		"var a=vdHuyHieu({trang_thai:'Chờ giao',ghi_chu_in:" + json.dumps(gc + "\n") + "});" +
		"var m=a.match(/<span class=\"vdgc\"[^>]*>([^<]*)<\\/span>/);" +
		"process.stdout.write(JSON.stringify({gc:m?m[1]:null,lop_tag:a.indexOf('class=\"vdtag\"')>0," +
		"chip_khac_co_lop:/<span class=\"[^\"]*\"[^>]*>[^<]*Chờ giao/.test(a)}))")
	k = _node(ma)
	la("ghi chú hiện nguyên câu (bỏ xuống dòng cuối), có lớp vdgc", k["gc"], "📝 " + gc)
	la("hàng chip có lớp vdtag", k["lop_tag"], True)
	la("chip trạng thái không mang lớp ghi chú", k["chip_khac_co_lop"], False)
	la("dòng có lớp vdhub, cột nút có lớp vdnut", 'class="hub vdhub"' in src and 'class="vdnut"' in src and 'class="vdnutd"' in src, True)
	uib = _doc(BEP, "81-ui-b.js")
	la("điện thoại: hàng nút chiếm trọn một hàng dưới chữ", "@media (max-width:599px){" in uib and "'html.ui-b .vdhub>.vdnut{flex:1 0 100%!important;flex-direction:row!important;" in uib, True)
	la("chip ghi chú được xuống dòng, chip khác giữ một dòng", "'html.ui-b .vdhub .vdtag>span.vdgc{white-space:normal;text-align:left}' +" in uib, True)
	# Phép đo thật (cột chữ dùng ít nhất 70% dòng, nút cùng hàng, không tràn mép, ghi chú đủ chữ) chạy bằng
	# Chromium: cong_cu/ui_b/kich_ban_707.cjs, kịch bản v708-van-don-dong.


@ca("v708 #631 UI104: hộp chọn mở bằng bàn phím (ô Dịp của Đợt tặng quà mới) đi được bằng phím mũi tên: tiêu điểm vào dòng đang chọn, mũi tên xuống, Enter chọn; hộp có ô tìm không tự đặt tiêu điểm vào ô tìm, mũi tên xuống trong ô tìm vào danh sách")
def _hop_mui_ten_v708():
	r = subprocess.run(["node", os.path.join(GOI, "khung", "kiem_thu", "hanh_vi", "hop_mui_ten_708.js")], capture_output=True, cwd=GOC)
	la("node chạy được: " + r.stderr.decode("utf-8")[:300], r.returncode, 0)
	k = json.loads(r.stdout.decode("utf-8"))
	la("mở hộp đang chọn Tết: tiêu điểm ở dòng Tết", k["mo"].startswith("shi on:Tết"), True)
	la("mũi tên xuống: tới Trung thu; Enter chọn Trung thu và đóng hộp",
		[k["xuong"], k["chon"], k["hop_con"]], ["shi:Trung thu", "trung_thu", 0])
	la("chưa chọn gì: tiêu điểm ở dòng đầu", k["chua_chon"], "shi:Tết")
	la("hộp có ô tìm: tiêu điểm chưa bị kéo vào ô tìm (không bật bàn phím ảo)", k["tim_mo"], "chon:")
	la("mũi tên xuống trong ô tìm: vào dòng đầu danh sách", k["tim_xuong"], "shi:Tết")


@ca("v708 #631 UI113: danh sách Tặng quà khách VIP có hàng chip trạng thái đợt đếm số (cả 0) lấy từ máy chủ, lọc được; mỗi thẻ đợt có chip trạng thái màu chữ có dấu; chữ chip dưới 16 ký tự")
def _tang_qua_chip_tt_v708():
	gia_lap()
	from vagabond import tang_qua as tq
	ds = [{"name": "A", "trang_thai_dot": "Dang chay"}, {"name": "B", "trang_thai_dot": "Nhap"}, {"name": "C"},
		{"name": "D", "trang_thai_dot": "Dang chay"}]
	la("chip: Tất cả 4, Đang chạy 2, Nháp 2 (đợt thiếu trạng thái tính Nháp), Đã đóng 0",
		[(c["k"], c["ten"], c["so"]) for c in tq.chip_tt_dot(ds)],
		[("", "Tất cả", 4), ("Dang chay", "Đang chạy", 4), ("Da dong", "Đã đóng", 0)])
	la("không có đợt: mọi chip đếm 0", [c["so"] for c in tq.chip_tt_dot([])], [0, 0, 0])
	la("mọi mã trạng thái có chữ ngắn dưới 16 ký tự", sorted(tq.TEN_NGAN_TT_DOT) == sorted(tq.TT_DOT_CHON)
		and max(len(v) for v in tq.TEN_NGAN_TT_DOT.values()) < 16, True)
	py = _doc(GOI, "tang_qua.py")
	d = py[py.index("def ds_dot("):py.index("def danh_sach(")]
	la("ds_dot trả chip_tt cả khi chưa có đợt, và ten_tt_ngan từng đợt",
		d.count('"chip_tt": chip_tt_dot(') == 2 and 'd["ten_tt_ngan"] = TEN_NGAN_TT_DOT.get(' in d, True)
	src = _doc(BEP, "34-crm-tang-qua.js")
	ma = (loc_gon_ma.ma() + "var h=function(s){return String(s==null?'':s)};" + [x for x in src.splitlines() if x.startswith("var TQ_MAU_TT_DOT")][0] +
		"".join(_ham_js(src, t) for t in ("tqLocDot", "tqChipTtDot")) +
		"var ds=[{name:'A',trang_thai_dot:'Dang chay',ten_tt_ngan:'Đang chạy'},{name:'B',trang_thai_dot:'Nhap',ten_tt_ngan:'Nháp'},{name:'C',ten_tt_ngan:'Nháp'}];" +
		"process.stdout.write(JSON.stringify({chay:tqLocDot(ds,'Dang chay').map(function(x){return x.name})," +
		"nhap:tqLocDot(ds,'Nhap').map(function(x){return x.name}),tat:tqLocDot(ds,'').length,chip:tqChipTtDot(ds[0]),chip_c:tqChipTtDot(ds[2])}))")
	k = _node(ma)
	la("lọc Đang chạy, Nháp (kể cả đợt thiếu trạng thái), Tất cả", [k["chay"], k["nhap"], k["tat"]], [["A"], ["B", "C"], 3])
	la("chip thẻ đợt: chữ có dấu từ máy chủ, màu theo mã", "Đang chạy" in k["chip"] and "#15803d" in k["chip"] and "#b45309" in k["chip_c"], True)
	la("màn không tự viết chữ trạng thái: không còn 'Đang chạy' ngoài câu nhắc xuất hoá đơn",
		[x.strip()[:40] for x in src.splitlines() if "'Đang chạy'" in x or "ten: 'Nháp'" in x], [])
	la("chip trạng thái đợt gom trong hàng chip gọn (v952, thay hàng cuộn vtb của Codex #643)",
		"locGon([{ ten: 'Trạng thái', tap: tqLocTtDot, html: '<div class=\"chips\">' +" in src, True)
	la("màn vẽ hàng chip từ kq.chip_tt bằng posChipNut kèm số, bấm chip vẽ lại màn",
		"(kq.chip_tt || []).map(" in src and "h(t.ten) + ' <b>' + (t.so || 0) + '</b>'" in src and "tqLocTtDot = tt.getAttribute('data-tqtt') || ''" in src, True)


@ca("v708 (ảnh Tin Zalo tự động 02/12): mọi công tắc dạng rãnh trong bep/ là nút vùng bấm trong suốt cao 44, rãnh là thẻ con; không còn nút tô màu thẳng với chiều cao dưới 44 bề rộng dưới 60 (giao diện mới kéo cao 44 làm méo); nút gỡ tệp đính kèm cũng vậy")
def _cong_tac_khong_meo_v708():
	sai, dem = [], 0
	for ten in sorted(os.listdir(BEP)):
		if not ten.endswith(".js"):
			continue
		dong = _doc(BEP, ten).split("\n")
		for i, d in enumerate(dong):
			if "<button" not in d:
				continue
			doan = d + (dong[i + 1] if i + 1 < len(dong) else "")
			for m in re.finditer(r'<button[^>]*?style="([^"]*)', doan):
				st = m.group(1)
				cao = re.search(r"(?<![-\w])height:(\d+)px", st)
				rong = re.search(r"(?<![-\w])width:(\d+)px", st)
				if not (cao and rong):
					continue
				c, r = int(cao.group(1)), int(rong.group(1))
				if 'role="switch"' in doan and r <= 60:
					dem += 1
				# Nút nhỏ KHÔNG vuông (rãnh công tắc, chấm tròn 22) mà tô nền thẳng lên nút: bị kéo cao 44 thành méo.
				# Nút vuông 36, 38 được kéo đều thành 44x44 nên không tính.
				if c < 44 and r < 60 and (c != r or c < 30) and "background:none" not in st and "background:transparent" not in st:
					if abs(c - r) > 6 or c < 30:
						sai.append("%s:%d %sx%s" % (ten, i + 1, r, c))
	la("không còn nút nhỏ tô nền thẳng bị kéo méo", sai, [])
	la("đã quét thấy các công tắc dạng rãnh (không quét trượt)", dem >= 5, True)
	tdk = _doc(BEP, "43-tep-dinh-kem.js")
	la("nút gỡ tệp: vùng bấm 44x44 trong suốt, chấm 22 là thẻ con",
		"top:0;right:0;width:44px;height:44px;border:none;background:none" in tdk and "width:22px;height:22px;border-radius:999px;' +" in tdk, True)


@ca("v708 (Codex #643 P2): bật tắt công tắc CRM và Đặt bàn sau khi dựng: màu đổi ở rãnh, núm dời trong rãnh, nút vùng bấm không bị tô màu, rãnh không bị dời")
def _cong_tac_doi_v708():
	r = subprocess.run(["node", os.path.join(GOI, "khung", "kiem_thu", "hanh_vi", "cong_tac_doi_708.js")], capture_output=True, cwd=GOC)
	la("node chạy được: " + r.stderr.decode("utf-8")[:300], r.returncode, 0)
	k = json.loads(r.stdout.decode("utf-8"))
	for ten in ("crm", "db"):
		x = k[ten]
		la("%s bật: rãnh màu bật, núm sang phải, nút không tô, rãnh không dời" % ten, x["bat"],
			{"checked": "true", "nen_nut": "none", "nen_ranh": x["mau"][0], "num_trai": "", "num_phai": "3px", "ranh_trai": "", "ranh_phai": ""})
		la("%s tắt: rãnh xám, núm sang trái" % ten, x["tat"],
			{"checked": "false", "nen_nut": "none", "nen_ranh": x["mau"][1], "num_trai": "3px", "num_phai": "", "ranh_trai": "", "ranh_phai": ""})
