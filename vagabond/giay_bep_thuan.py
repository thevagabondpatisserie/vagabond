"""Giấy in cho bếp: 5 mẫu A4 bếp ghi tay, chụp gửi quản lý lên máy.

Anh Việt 21/12/2026: BOM nhập từ iPOS sai hàng loạt (đã trừ phần bỏ), bếp
cân lại thì nản vì phải nhập máy. Anh chọn: bếp chỉ ghi giấy, chụp gửi, máy
nhập. Mẫu giấy nằm trong app để ai có quyền xem công thức cũng tự in, luôn
lấy dữ liệu mới nhất (danh mục bán thành phẩm, công thức đang dùng).

Sáu mẫu (LOAI_MAU):
- so_lenh: Sổ lệnh sản xuất trong ngày (A4 ngang, mỗi bếp một tờ một ngày), chỉ bánh thành phẩm.
- so_kho: Sổ kho bếp trong ngày (hàng huỷ, dùng nội bộ, đếm kho sáng).
- danh_muc: Danh mục bán thành phẩm kèm mã, dán cạnh bàn cân.
- danh_muc_nvl: Danh mục nguyên liệu (tên chuẩn kèm mã) để bếp chép đúng tên, không
  viết tắt (anh Việt 21/12/2026). Gồm nguyên liệu đang có trong công thức hoặc còn mua.
- can_me: Phiếu cân mẻ trống (món mới, món chưa có công thức).
- can_me_in_san: Phiếu cân mẻ in sẵn công thức đang dùng; mỗi món chỉ cân 3 lần (can_ba_lan.py), máy ghi
  sản xuất BTP theo tờ này (Linh đề xuất, anh Việt duyệt 21/12/2026). In được cả thành phẩm
  (25/12/2026): tờ thành phẩm chỉ ghi nguyên liệu, số bánh vẫn theo Sổ lệnh sản xuất.
- xuat_event: Phiếu xuất làm event (mỗi event một tờ): món làm không có định
  lượng, nguyên liệu lấy ra để làm, phần dư trả kho. Máy nhập thành phiếu xuất
  gắn đúng event (anh Việt 21/12/2026: xuất cho event chưa ai nắm).
- huong_dan, huong_dan_trong: Tờ Hướng dẫn chế biến, ghi một lần cho mỗi món (giay_huong_dan.py).

Tệp này THUẦN (không chạm Frappe). Phần đọc hệ thống ở giay_bep.py. Ca kiểm thu_giay_bep_929.py.
"""
import html as _html
import json
import re

from vagabond.can_ba_lan_thuan import LUAT, chu_lan, so_to_in
from vagabond.giay_bep_so_banh_thuan import LY_DO_THIEU
from vagabond.ten_btp import la_ma_btp


LOAI_MAU = ("so_lenh", "so_kho", "danh_muc", "danh_muc_tp", "danh_muc_nvl", "can_me", "can_me_in_san", "xuat_event",
	"huong_dan", "huong_dan_trong", "thu_mon")
TOI_DA_MON = 30
TOI_DA_TO = 7

# Gọi in sau khi phông chữ nạp xong (cùng cách mẫu in QR tại bàn).
_GOI_IN = ('<script>window.onload=function(){var f=document.fonts&&document.fonts.ready;'
	'(f||Promise.resolve()).then(function(){setTimeout(function(){window.print()},400)})};'
	# Ảnh món nằm ở máy chủ khác có thể treo: quá 8 giây thì bỏ ảnh chưa tải xong để trang vào lệnh in.
	'setTimeout(function(){document.querySelectorAll("img.anhmon").forEach(function(a){if(!a.complete){a.src="data:,";a.remove()}})},8000)</script>')


# v975: máy in công ty in đen trắng và trình duyệt mặc định bỏ màu nền khi in. Mọi mẫu giấy bếp
# không dựa vào màu nền: tiêu đề cột chữ đen nền trắng, ô bắt buộc là viền đậm có dấu ★,
# lời dặn cách điền là chữ xám nghiêng ngay trong ô (class goi). Gắn vào cuối CSS của mọi mẫu.
# v1329 (anh Việt 31/12/2026, mẫu "Khối chữ lớn"): giấy bếp chỉ đổi phông và đầu giấy. Mọi ô ghi, cỡ ô, thứ tự cột giữ
# nguyên vì bếp đã quen và máy đọc số viết tay theo đúng các ô này.
_CSS_DAU_GIAY = """
@font-face { font-family:"Vagabond Giay Web"; src:url(/assets/vagabond/mau_in/VagabondGiay-Regular.woff2) format("woff2"); }
@font-face { font-family:"Vagabond Giay Web"; font-weight:700; src:url(/assets/vagabond/mau_in/VagabondGiay-Bold.woff2) format("woff2"); }
@font-face { font-family:"Vagabond Giay Web"; font-style:italic; src:url(/assets/vagabond/mau_in/VagabondGiay-Italic.woff2) format("woff2"); }
@font-face { font-family:"Vagabond Giay Dam Web"; src:url(/assets/vagabond/mau_in/VagabondGiayDam-Regular.woff2) format("woff2"); }
body { font-family:"Vagabond Giay Web","Be Vietnam Pro","Noto Sans",Arial,sans-serif; letter-spacing:-.012em; }
.dau { border-bottom:0; border-top:2.4mm solid #101214; padding:1.2mm 0 0; }
.dau h1 { font-family:"Vagabond Giay Dam Web","Vagabond Giay Web",Arial,sans-serif; font-weight:400; letter-spacing:-.035em; }
.dau h1.ten { text-transform:lowercase; white-space:nowrap; } .dau h1.ten span { text-transform:none; }
.dau > .nho { padding-right:27mm; background:url(/assets/vagabond/mau_in/logo-giay.png) right center/23mm auto no-repeat; min-height:9.5mm; -webkit-print-color-adjust:exact; print-color-adjust:exact; }
"""

_CSS_DEN_TRANG = _CSS_DAU_GIAY + """
th, .nh { background:#fff !important; color:#1d2324 !important; font-weight:700; }
th { border:1.2px solid #1d2324; border-bottom:2.4px solid #1d2324; }
th small { display:block; font-size:8pt; line-height:1.2; }
th small, .nh span { color:#4a5455; opacity:1; font-weight:400; }
.nh { border:none; border-bottom:2px solid #1d2324; border-radius:0; padding-left:0; }
.luat { background:#fff; border-color:#1d2324; }
.luat b { color:#1d2324; }
.vd td, .thong td.n, td.cu { background:#fff !important; }
.ket tr.chinh td, td.vang, th.vang { background:#fff !important; border:3px solid #1d2324 !important; }
.goi { display:block; font-size:8pt; line-height:1.15; color:#6b7576; font-style:italic; font-weight:400; }
td.g::after { content:"gram"; float:right; color:#8a9394; font-size:8.5pt; }
.ket td.sz { padding:4px 6px; }
.ket .size td { height:17px; border:1px solid #1d2324; padding:0 3px; font-size:8.5pt; text-align:center; font-weight:600; }
.ket .size td.so { height:28px; text-align:right; vertical-align:bottom; font-weight:400; }
.ket .size td.so::after { content:"cái"; color:#8a9394; font-size:8pt; }
.khac { margin-top:4px; font-size:9pt; }
.gach { display:inline-block; width:70px; border-bottom:1px solid #1d2324; }
.ket tr.chinh td { border-width:4px !important; height:60px; } .ket tr.chinh td.n { font-size:11.5pt; } .ket td.n small.bo { font-size:9.5pt; font-weight:800; color:#1d2324; }
td.me::after { content:"mẻ"; float:right; color:#8a9394; font-size:8pt; }
td.me .goi { display:inline; }
.dvr { float:right; color:#8a9394; font-size:8.5pt; }
td.dvc { font-size:8.3pt; white-space:nowrap; color:#4a5455; }
td.cai::after { content:"cái"; float:right; color:#8a9394; font-size:8pt; }
td.vi { font-size:7.8pt; line-height:1.25; white-space:nowrap; color:#4a5455; }
"""

# v975 (anh Việt 22/12): ô số cái in sẵn từng size để bếp chỉ điền số, đơn vị in sẵn (bếp từng
# ghi "6 cái size 12 / 4 cái size 16" vào ô gram). Không theo size thì ghi số và đánh dấu đơn vị.
CAC_SIZE = ("12", "14", "16", "18", "20")
O_RA_CAI = ('  <tr><td class="n">Ra được bao nhiêu<small>ghi số vào ô đúng size. Không theo size (tấm, khuôn, hũ) thì ghi số cái ở dòng dưới</small></td>'
	'<td colspan="2" class="sz"><table class="size"><tr>%s<td>Size khác ...</td></tr><tr>%s<td class="so"></td></tr></table>'
	'<div class="khac">Không theo size: <span class="gach"></span> cái</div></td></tr>') % (
	"".join("<td>Size %s</td>" % z for z in CAC_SIZE), '<td class="so"></td>' * len(CAC_SIZE))

MAU_CAN_ME = r'''<!DOCTYPE html>
<html lang="vi"><head><meta charset="utf-8"><title>Phiếu cân mẻ</title>
<style>
@page { size: A4; margin: 10mm 11mm; }
* { box-sizing: border-box; }
body { font-family: "Be Vietnam Pro", "Noto Sans", Arial, sans-serif; color: #1d2324; margin: 0; font-size: 11pt; }
.dau { display: flex; justify-content: space-between; align-items: flex-end; border-bottom: 2.5px solid #1d2324; padding-bottom: 5px; }
.dau h1 { font-size: 19pt; margin: 0; letter-spacing: .3px; }
.dau .nho { font-size: 9.5pt; color: #4a5455; text-align: right; line-height: 1.35; }
.luat { margin: 7px 0 8px; padding: 7px 10px; border: 1.5px solid #1f6f6a; border-radius: 6px; background: #eef7f6; font-size: 10pt; line-height: 1.45; }
.luat b { color: #12524e; }
table { border-collapse: collapse; width: 100%; }
.thong td { border: 1.2px solid #1d2324; padding: 0 7px; height: 30px; font-size: 10.5pt; vertical-align: middle; }
.thong td.n { width: 18%; font-weight: 600; background: #f4f5f5; }
.o { display: inline-block; width: 13px; height: 13px; border: 1.3px solid #1d2324; margin: 0 4px -2px 10px; }
h2 { font-size: 12pt; margin: 10px 0 4px; }
h2 span { font-weight: 400; font-size: 9.5pt; color: #4a5455; }
.nl th { background: #1d2324; color: #fff; font-size: 10pt; padding: 4px 6px; border: 1.2px solid #1d2324; }
.nl td { border: 1.2px solid #1d2324; height: 24px; padding: 0 6px; font-size: 10pt; }
.nl td.stt { width: 7%; text-align: center; color: #4a5455; }
.nl .c1 { width: 45%; } .nl .c2 { width: 20%; } .nl .c3 { width: 28%; }
.vd td { color: #6b7576; font-style: italic; background: #fafafa; }
.ket td { border: 1.2px solid #1d2324; height: 34px; padding: 0 8px; font-size: 10.5pt; }
.ket td.n { width: 50%; } .ket td.v { width: 38%; }
.ket td.n small { display: block; font-size: 8.8pt; color: #4a5455; line-height: 1.25; }
.ket tr.chinh td { background: #fff6dc; font-weight: 700; }
.ket td.dv { width: 12%; text-align: center; color: #4a5455; }
.ky { display: flex; gap: 16px; margin-top: 9px; }
.ky div { flex: 1; border: 1.2px solid #1d2324; height: 58px; padding: 4px 8px; font-size: 9.5pt; color: #4a5455; }
.chan { margin-top: 6px; font-size: 8.8pt; color: #4a5455; line-height: 1.35; }
</style></head><body>
<div class="dau">
  <h1 class="ten">PHIẾU CÂN MẺ SẢN XUẤT</h1>
  <div class="nho">The Vagabond Pâtisserie · Món mới: cân 3 ngày khác nhau<br>Chụp hoặc scan gửi quản lý cuối ngày</div>
</div>
<div class="luat">
  <b>@@LUAT@@</b> Hệ thống lấy số trung bình, ngày thường làm theo công thức, không cân ghi nữa.<br>
  <b>Cách điền:</b> mỗi lần cân một tờ, ghi bằng bút bi, <b>không để trống ô nào</b> (không có thì ghi 0). Cột "Cân lấy ra" ghi số cân <b>lúc lấy ra</b>, kể cả phần sẽ cắt, gọt, bỏ đi.
  <b>Ô ★ viền đậm</b> chỉ sử dụng <b>đơn vị gram</b> cho phần dùng được sau khi làm xong, không ghi số cái. Ví dụ: lấy 1.000 gram bột cốt, nướng xong cắt rìa còn 780 gram thì ô ★ ghi 780.
</div>

<table class="thong">
  <tr><td class="n">Ngày</td><td style="width:32%">&nbsp;&nbsp;&nbsp;&nbsp;/&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;/ 20</td><td class="n">Bếp, điểm làm</td><td>&#9744; Pastry &#9744; Baker &#9744; Lab &#9744; D1</td></tr>
  <tr><td class="n">Mã BTP làm</td><td><span class="goi">chép ở tờ Danh mục BTP, vd BTPB00138. Chưa có thì ghi MỚI</span></td><td class="n">Tên BTP</td><td><span class="goi">tên đầy đủ, vd Hannari mousse, mousse Hannari</span></td></tr>
  <tr><td class="n">Người làm</td><td colspan="3"><span class="goi">họ tên người cân</span></td></tr>
</table>

<h2>1. Nguyên liệu lấy ra <span>(mỗi thứ một dòng)</span></h2>
<table class="nl">
  <tr><th>#</th><th class="c1">Nguyên liệu hoặc BTP<small>chép đúng tên ở Danh mục nguyên liệu, không viết tắt; BTP ghi cả mã</small></th><th class="c2">Cân lấy ra (gram)<small>Chỉ sử dụng đơn vị gram</small></th><th class="c3">Ghi chú<small>hàng thay thì ghi "thay ..."</small></th></tr>
  <tr class="vd"><td class="stt">VD</td><td>Dứa nguyên trái (cả vỏ, cuống)</td><td>1.500 gram</td><td>2 trái</td></tr>
  <tr class="vd"><td class="stt">VD</td><td>Whipping cream Anchor</td><td>500 gram</td><td>thay Elle &amp; Vire</td></tr>
  <tr><td class="stt">1</td><td></td><td class="g"></td><td></td></tr>
  <tr><td class="stt">2</td><td></td><td class="g"></td><td></td></tr>
  <tr><td class="stt">3</td><td></td><td class="g"></td><td></td></tr>
  <tr><td class="stt">4</td><td></td><td class="g"></td><td></td></tr>
  <tr><td class="stt">5</td><td></td><td class="g"></td><td></td></tr>
  <tr><td class="stt">6</td><td></td><td class="g"></td><td></td></tr>
  <tr><td class="stt">7</td><td></td><td class="g"></td><td></td></tr>
  <tr><td class="stt">8</td><td></td><td class="g"></td><td></td></tr>
  <tr><td class="stt">9</td><td></td><td class="g"></td><td></td></tr>
  <tr><td class="stt">10</td><td></td><td class="g"></td><td></td></tr>
  <tr><td class="stt">11</td><td></td><td class="g"></td><td></td></tr>
  </table>

<h2>2. Sau khi làm xong</h2>
<table class="ket">
  <tr><td class="n">Phần bỏ đi<small>rìa cắt, vỏ, cuống, mắt, xác ép, vụn, phần hỏng. Không có thì ghi 0</small></td><td class="v"></td><td class="dv">gram</td></tr>
  <tr class="chinh"><td class="n">★ Cân phần dùng được = MỘT MẺ RA ĐƯỢC<small class="bo">BỎ TRỐNG Ô NÀY LÀ PHẢI CÂN LẠI</small><small style="font-weight:400">cân sau cùng đúng phần cất kho hoặc dùng tiếp. Chỉ sử dụng đơn vị gram, không ghi số cái</small></td><td class="v"><span class="goi">vd 3.450</span></td><td class="dv">gram</td></tr>
@@RA_CAI@@
  <tr><td class="n">Ghi chú<small>mẻ hỏng, làm khác công thức, máy hư...</small></td><td colspan="2"></td></tr>
</table>

<div class="ky">
  <div>Người làm ký, ghi rõ tên</div>
  <div>Bếp trưởng kiểm (đã cân lại ô ★)</div>
</div>
<div class="chan">Tự kiểm: tổng cột "Cân lấy ra" xấp xỉ bằng phần dùng được + phần bỏ đi + phần bay hơi khi nướng, nấu. Lệch nhiều thì cân lại.</div>
</body></html>'''

MAU_SO_LENH = r'''<!DOCTYPE html><html lang="vi"><head><meta charset="utf-8"><title>Sổ lệnh sản xuất</title><style>
@page { size: A4 landscape; margin: 8mm 10mm; }
* { box-sizing:border-box; }
body { font-family:"Be Vietnam Pro","Noto Sans",Arial,sans-serif; color:#1d2324; margin:0; font-size:10.5pt; }
.dau { display:flex; justify-content:space-between; align-items:flex-end; border-bottom:2.5px solid #1d2324; padding-bottom:4px; }
.dau h1 { font-size:18pt; margin:0; }
.dau .nho { font-size:9.5pt; color:#4a5455; text-align:right; line-height:1.35; }
.hang { display:flex; gap:10px; margin:6px 0; }
.hang div { border:1.2px solid #1d2324; padding:5px 8px; font-size:10pt; font-weight:600; flex:1; height:30px; }
.luat { padding:5px 9px; border:1.5px solid #1f6f6a; border-radius:6px; background:#eef7f6; font-size:9.3pt; line-height:1.4; margin-bottom:6px; }
table { border-collapse:collapse; width:100%; }
th { background:#1d2324; color:#fff; font-size:9.3pt; padding:3px 5px; border:1.2px solid #1d2324; line-height:1.2; }
th small { display:block; font-weight:400; font-size:8pt; opacity:.85; }
td { border:1.2px solid #1d2324; height:27.5px; padding:0 5px; font-size:9.5pt; }
td.stt { text-align:center; color:#4a5455; width:3%; }
th.vang, td.vang { background:#fff6dc; } th.vang { color:#1d2324; }
.vd td { color:#6b7576; font-style:italic; background:#fafafa; }
.vd td.vang { background:#fff6dc; }
.ky { display:flex; gap:14px; margin-top:6px; }
.ky div { flex:1; border:1.2px solid #1d2324; height:44px; padding:3px 8px; font-size:9.3pt; color:#4a5455; }
</style></head><body>
<div class="dau"><h1 class="ten">SỔ LỆNH SẢN XUẤT TRONG NGÀY</h1><div class="nho">The Vagabond Pâtisserie · mỗi bếp một tờ mỗi ngày<br>Cuối ngày chụp hoặc scan gửi quản lý, máy lên lệnh và hoàn tất</div></div>
<div class="hang"><div>Ngày:&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;/&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;/ 20</div><div>Bếp: <span style="font-weight:400">☐ Pastry&nbsp;&nbsp;☐ Baker&nbsp;&nbsp;☐ Lab&nbsp;&nbsp;☐ D1</span></div><div>Người ghi:</div></div>
<div class="luat"><b>Mỗi món một dòng, ghi tổng cả ngày.</b> Cột <b>★ LÀM XONG</b> ghi số bánh dùng được, <b>đếm thật</b>.<span class="giao"> Ô <b>Giao</b> ghi số bánh đã giao cho nơi đó; không giao nơi nào thì ghi 0. Bánh còn ở bếp thì không cần ghi.</span> Ít hơn số cần làm thì tích <b>Thiếu vì</b>. <b>BTP không ghi ở đây:</b> BTP chưa đủ 3 lần cân thì ghi Phiếu cân mẻ.</div>
<table>
<tr><th>#</th><th style="width:8%">Mã món<small>ghi nếu biết</small></th><th style="width:20%">Tên món<small>ghi cả size</small></th><th style="width:6.5%">Cần làm<small>số cái</small></th><th class="vang" style="width:8%">★ LÀM XONG<small>dùng được</small></th><th class="giao" style="width:7%">Giao D1</th><th class="giao" style="width:7%">Giao Sales</th><th class="giao" style="width:7%">Giao NVHTN</th><th style="width:6%">Hỏng, bỏ<small>cái</small></th><th style="width:14%">Thiếu vì<small>làm ít hơn số cần thì tích một ô</small></th><th>Ghi chú<small>thay nguyên liệu, làm khác công thức</small></th></tr>
<tr class="vd"><td class="stt">VD</td><td></td><td>Meraki size 16</td><td>4 cái</td><td class="vang">3 cái</td><td>2 cái</td><td>1 cái</td><td>0</td><td>1 cái</td><td class="vi">&#9746; Hỏng &#9744; Thiếu nguyên liệu<br>&#9744; Dời ngày &#9744; Khác</td><td>Whipping Anchor thay Elle &amp; Vire</td></tr>
<tr><td class="stt">1</td><td></td><td></td><td class="cai"></td><td class="vang cai"></td><td class="cai"></td><td class="cai"></td><td class="cai"></td><td class="cai"></td><td class="vi">&#9744; Hỏng &#9744; Thiếu nguyên liệu<br>&#9744; Dời ngày &#9744; Khác</td><td></td></tr><tr><td class="stt">2</td><td></td><td></td><td class="cai"></td><td class="vang cai"></td><td class="cai"></td><td class="cai"></td><td class="cai"></td><td class="cai"></td><td class="vi">&#9744; Hỏng &#9744; Thiếu nguyên liệu<br>&#9744; Dời ngày &#9744; Khác</td><td></td></tr><tr><td class="stt">3</td><td></td><td></td><td class="cai"></td><td class="vang cai"></td><td class="cai"></td><td class="cai"></td><td class="cai"></td><td class="cai"></td><td class="vi">&#9744; Hỏng &#9744; Thiếu nguyên liệu<br>&#9744; Dời ngày &#9744; Khác</td><td></td></tr><tr><td class="stt">4</td><td></td><td></td><td class="cai"></td><td class="vang cai"></td><td class="cai"></td><td class="cai"></td><td class="cai"></td><td class="cai"></td><td class="vi">&#9744; Hỏng &#9744; Thiếu nguyên liệu<br>&#9744; Dời ngày &#9744; Khác</td><td></td></tr><tr><td class="stt">5</td><td></td><td></td><td class="cai"></td><td class="vang cai"></td><td class="cai"></td><td class="cai"></td><td class="cai"></td><td class="cai"></td><td class="vi">&#9744; Hỏng &#9744; Thiếu nguyên liệu<br>&#9744; Dời ngày &#9744; Khác</td><td></td></tr><tr><td class="stt">6</td><td></td><td></td><td class="cai"></td><td class="vang cai"></td><td class="cai"></td><td class="cai"></td><td class="cai"></td><td class="cai"></td><td class="vi">&#9744; Hỏng &#9744; Thiếu nguyên liệu<br>&#9744; Dời ngày &#9744; Khác</td><td></td></tr><tr><td class="stt">7</td><td></td><td></td><td class="cai"></td><td class="vang cai"></td><td class="cai"></td><td class="cai"></td><td class="cai"></td><td class="cai"></td><td class="vi">&#9744; Hỏng &#9744; Thiếu nguyên liệu<br>&#9744; Dời ngày &#9744; Khác</td><td></td></tr><tr><td class="stt">8</td><td></td><td></td><td class="cai"></td><td class="vang cai"></td><td class="cai"></td><td class="cai"></td><td class="cai"></td><td class="cai"></td><td class="vi">&#9744; Hỏng &#9744; Thiếu nguyên liệu<br>&#9744; Dời ngày &#9744; Khác</td><td></td></tr><tr><td class="stt">9</td><td></td><td></td><td class="cai"></td><td class="vang cai"></td><td class="cai"></td><td class="cai"></td><td class="cai"></td><td class="cai"></td><td class="vi">&#9744; Hỏng &#9744; Thiếu nguyên liệu<br>&#9744; Dời ngày &#9744; Khác</td><td></td></tr><tr><td class="stt">10</td><td></td><td></td><td class="cai"></td><td class="vang cai"></td><td class="cai"></td><td class="cai"></td><td class="cai"></td><td class="cai"></td><td class="vi">&#9744; Hỏng &#9744; Thiếu nguyên liệu<br>&#9744; Dời ngày &#9744; Khác</td><td></td></tr><tr><td class="stt">11</td><td></td><td></td><td class="cai"></td><td class="vang cai"></td><td class="cai"></td><td class="cai"></td><td class="cai"></td><td class="cai"></td><td class="vi">&#9744; Hỏng &#9744; Thiếu nguyên liệu<br>&#9744; Dời ngày &#9744; Khác</td><td></td></tr><tr><td class="stt">12</td><td></td><td></td><td class="cai"></td><td class="vang cai"></td><td class="cai"></td><td class="cai"></td><td class="cai"></td><td class="cai"></td><td class="vi">&#9744; Hỏng &#9744; Thiếu nguyên liệu<br>&#9744; Dời ngày &#9744; Khác</td><td></td></tr><tr><td class="stt">13</td><td></td><td></td><td class="cai"></td><td class="vang cai"></td><td class="cai"></td><td class="cai"></td><td class="cai"></td><td class="cai"></td><td class="vi">&#9744; Hỏng &#9744; Thiếu nguyên liệu<br>&#9744; Dời ngày &#9744; Khác</td><td></td></tr><tr><td class="stt">14</td><td></td><td></td><td class="cai"></td><td class="vang cai"></td><td class="cai"></td><td class="cai"></td><td class="cai"></td><td class="cai"></td><td class="vi">&#9744; Hỏng &#9744; Thiếu nguyên liệu<br>&#9744; Dời ngày &#9744; Khác</td><td></td></tr>
</table>
<div class="ky"><div>Người ghi ký</div><div>Bếp trưởng kiểm (đã xem lại cột ★)</div></div>
</body></html>'''

MAU_SO_KHO = r'''<!DOCTYPE html><html lang="vi"><head><meta charset="utf-8"><title>Sổ kho bếp</title><style>
@page { size: A4; margin: 9mm 10mm; }
* { box-sizing:border-box; }
body { font-family:"Be Vietnam Pro","Noto Sans",Arial,sans-serif; color:#1d2324; margin:0; padding-right:1px; font-size:10pt; }
.dau { display:flex; justify-content:space-between; align-items:flex-end; border-bottom:2.5px solid #1d2324; padding-bottom:4px; }
.dau h1 { font-size:18pt; margin:0; }
.dau .nho { font-size:9pt; color:#4a5455; text-align:right; line-height:1.35; }
.hang { display:flex; gap:8px; margin:6px 0; }
.hang div { border:1.2px solid #1d2324; padding:5px 8px; font-size:9.5pt; font-weight:600; flex:1; height:28px; }
h2 { font-size:11.5pt; margin:8px 0 3px; }
h2 span { font-weight:400; font-size:8.8pt; color:#4a5455; }
.ma { font-size:8.6pt; color:#4a5455; margin:0 0 3px; line-height:1.35; }
.ma b { color:#1d2324; }
table { border-collapse:collapse; width:100%; }
th { background:#1d2324; color:#fff; font-size:9pt; padding:3px 5px; border:1.2px solid #1d2324; }
td { border:1.2px solid #1d2324; height:23px; padding:0 5px; font-size:9.3pt; }
td.stt { width:4%; text-align:center; color:#4a5455; }
.vd td { color:#6b7576; font-style:italic; background:#fafafa; }
.ky { display:flex; gap:14px; margin-top:7px; }
.ky div { flex:1; border:1.2px solid #1d2324; height:42px; padding:3px 8px; font-size:9pt; color:#4a5455; }
.bang { margin-bottom:4px; }
.bang th { background:#eef1f1; color:#1d2324; font-size:8.6pt; padding:2px 5px; border:1px solid #9aa3a4; text-align:left; }
.bang td { height:20px; font-size:8.6pt; border:1px solid #9aa3a4; padding:1px 5px; }
.bang td.s { width:5%; text-align:center; font-weight:700; }
</style></head><body>
<div class="dau"><h1 class="ten">SỔ KHO BẾP TRONG NGÀY</h1><div class="nho">The Vagabond Pâtisserie · mỗi bếp một tờ mỗi ngày<br>Ghi hàng huỷ, hàng dùng nội bộ, số đếm sáng</div></div>
<div class="hang"><div>Ngày:&nbsp;&nbsp;&nbsp;&nbsp;/&nbsp;&nbsp;&nbsp;&nbsp;/ 20</div><div>Bếp: <span style="font-weight:400">☐ Pastry ☐ Baker ☐ Lab ☐ D1</span></div><div>Người ghi:</div></div>

<h2>1. Hàng huỷ <span>(hỏng, hết hạn, lỗi, rơi vỡ)</span></h2>
<table class="bang"><tr><th>Số</th><th>Lý do huỷ</th><th>Ví dụ</th><th>Số</th><th>Lý do huỷ</th><th>Ví dụ</th></tr>
<tr><td class="s">1</td><td>Hỏng, vỡ khi làm</td><td>cốt nứt, kem tách, rơi khay</td><td class="s">4</td><td>Bánh trưng bày hết ngày</td><td>bánh tủ quầy không bán hết</td></tr>
<tr><td class="s">2</td><td>Hết hạn sử dụng</td><td>kem quá hạn, sữa mở quá 3 ngày</td><td class="s">5</td><td>Mất, chưa rõ vì sao</td><td>đếm thiếu mà không biết lý do</td></tr>
<tr><td class="s">3</td><td>Không đạt chất lượng</td><td>màu, vị, độ nở không đạt</td><td class="s">6</td><td>Khác</td><td>ghi rõ ở cột Ghi chú</td></tr></table>
<div class="ma"><b>Bắt buộc chụp ảnh</b> hàng trước khi bỏ, gửi kèm tờ này. Ghi chú ghi "ảnh số mấy".</div>
<table><tr><th>#</th><th style="width:30%">Tên hàng (BTP ghi cả mã)</th><th style="width:14%">Số lượng<small>chỉ ghi số</small></th><th style="width:19%">Đơn vị<small>đánh dấu một ô</small></th><th style="width:9%">Lý do (số)</th><th>Ghi chú</th></tr>
<tr class="vd"><td class="stt">VD</td><td>Whipping Elle &amp; Vire</td><td>1</td><td class="dvc">&#9744; gram &#9746; cái</td><td>2</td><td>ảnh số 1</td></tr>
<tr><td class="stt">1</td><td></td><td></td><td class="dvc">&#9744; gram &#9744; cái</td><td></td><td></td></tr><tr><td class="stt">2</td><td></td><td></td><td class="dvc">&#9744; gram &#9744; cái</td><td></td><td></td></tr><tr><td class="stt">3</td><td></td><td></td><td class="dvc">&#9744; gram &#9744; cái</td><td></td><td></td></tr><tr><td class="stt">4</td><td></td><td></td><td class="dvc">&#9744; gram &#9744; cái</td><td></td><td></td></tr><tr><td class="stt">5</td><td></td><td></td><td class="dvc">&#9744; gram &#9744; cái</td><td></td><td></td></tr><tr><td class="stt">6</td><td></td><td></td><td class="dvc">&#9744; gram &#9744; cái</td><td></td><td></td></tr></table>

<h2>2. Dùng nội bộ <span>(hàng ra khỏi kho mà tiệm vẫn dùng)</span></h2>
<table class="bang"><tr><th>Số</th><th>Mục đích</th><th>Ví dụ</th><th>Số</th><th>Mục đích</th><th>Ví dụ</th></tr>
<tr><td class="s">1</td><td>Marketing chụp ảnh, quay phim</td><td>bánh chụp bài đăng Noel</td><td class="s">4</td><td>Bữa ăn nhân viên</td><td>bánh, đồ ăn cho nhân viên dùng trong ca</td></tr>
<tr><td class="s">2</td><td>Mẫu thử, nghiên cứu công thức</td><td>làm thử món mới, nếm thử</td><td class="s">5</td><td>Đào tạo</td><td>nhân viên mới tập làm</td></tr>
<tr><td class="s">3</td><td>Mời khách, tặng đối tác</td><td>bánh tặng khách sỉ, đối tác</td><td class="s">6</td><td>Khác</td><td>ghi rõ ở cột Ai lấy, ghi chú</td></tr></table>
<table><tr><th>#</th><th style="width:30%">Tên hàng (BTP ghi cả mã)</th><th style="width:14%">Số lượng<small>chỉ ghi số</small></th><th style="width:19%">Đơn vị<small>đánh dấu một ô</small></th><th style="width:9%">Mục đích (số)</th><th>Ai lấy, ghi chú</th></tr>
<tr class="vd"><td class="stt">VD</td><td>Meraki size 16</td><td>1</td><td class="dvc">&#9744; gram &#9746; cái</td><td>1</td><td>Marketing chụp Noel</td></tr>
<tr><td class="stt">1</td><td></td><td></td><td class="dvc">&#9744; gram &#9744; cái</td><td></td><td></td></tr><tr><td class="stt">2</td><td></td><td></td><td class="dvc">&#9744; gram &#9744; cái</td><td></td><td></td></tr><tr><td class="stt">3</td><td></td><td></td><td class="dvc">&#9744; gram &#9744; cái</td><td></td><td></td></tr><tr><td class="stt">4</td><td></td><td></td><td class="dvc">&#9744; gram &#9744; cái</td><td></td><td></td></tr><tr><td class="stt">5</td><td></td><td></td><td class="dvc">&#9744; gram &#9744; cái</td><td></td><td></td></tr></table>

<h2>3. Đếm kho buổi sáng <span>(10 món trong tin Zalo 07:30, xong trước 11:00)</span></h2>
<table><tr><th>#</th><th style="width:34%">Tên món theo tin Zalo</th><th style="width:16%">Đếm hoặc cân được<small>chỉ ghi số</small></th><th style="width:19%">Đơn vị<small>đánh dấu một ô</small></th><th>Ghi chú (hàng hỏng, để sai kho)</th></tr>
<tr><td class="stt">1</td><td></td><td></td><td class="dvc">&#9744; gram &#9744; cái</td><td></td></tr><tr><td class="stt">2</td><td></td><td></td><td class="dvc">&#9744; gram &#9744; cái</td><td></td></tr><tr><td class="stt">3</td><td></td><td></td><td class="dvc">&#9744; gram &#9744; cái</td><td></td></tr><tr><td class="stt">4</td><td></td><td></td><td class="dvc">&#9744; gram &#9744; cái</td><td></td></tr><tr><td class="stt">5</td><td></td><td></td><td class="dvc">&#9744; gram &#9744; cái</td><td></td></tr><tr><td class="stt">6</td><td></td><td></td><td class="dvc">&#9744; gram &#9744; cái</td><td></td></tr><tr><td class="stt">7</td><td></td><td></td><td class="dvc">&#9744; gram &#9744; cái</td><td></td></tr><tr><td class="stt">8</td><td></td><td></td><td class="dvc">&#9744; gram &#9744; cái</td><td></td></tr><tr><td class="stt">9</td><td></td><td></td><td class="dvc">&#9744; gram &#9744; cái</td><td></td></tr><tr><td class="stt">10</td><td></td><td></td><td class="dvc">&#9744; gram &#9744; cái</td><td></td></tr></table>

<div class="ky"><div>Người ghi ký</div><div>Bếp trưởng kiểm</div></div>
</body></html>'''

MAU_XUAT_EVENT = r'''<!DOCTYPE html><html lang="vi"><head><meta charset="utf-8"><title>Phiếu xuất làm event</title><style>
@page { size: A4; margin: 9mm 10mm; }
* { box-sizing:border-box; }
body { font-family:"Be Vietnam Pro","Noto Sans",Arial,sans-serif; color:#1d2324; margin:0; padding-right:1px; font-size:10pt; }
.dau { display:flex; justify-content:space-between; align-items:flex-end; border-bottom:2.5px solid #1d2324; padding-bottom:4px; }
.dau h1 { font-size:18pt; margin:0; }
.dau .nho { font-size:9pt; color:#4a5455; text-align:right; line-height:1.35; }
.hang { display:flex; gap:8px; margin:6px 0; }
.hang div { border:1.2px solid #1d2324; padding:5px 8px; font-size:9.5pt; font-weight:600; flex:1; height:28px; }
h2 { font-size:11.5pt; margin:8px 0 3px; }
h2 span { font-weight:400; font-size:8.8pt; color:#4a5455; }
.ma { font-size:8.6pt; color:#4a5455; margin:0 0 3px; line-height:1.35; }
.ma b { color:#1d2324; }
table { border-collapse:collapse; width:100%; }
th { background:#1d2324; color:#fff; font-size:9pt; padding:3px 5px; border:1.2px solid #1d2324; }
td { border:1.2px solid #1d2324; height:23px; padding:0 5px; font-size:9.3pt; }
td.stt { width:4%; text-align:center; color:#4a5455; }
.vd td { color:#6b7576; font-style:italic; background:#fafafa; }
.ky { display:flex; gap:14px; margin-top:7px; }
.ky div { flex:1; border:1.2px solid #1d2324; height:42px; padding:3px 8px; font-size:9pt; color:#4a5455; }
.bang { margin-bottom:4px; }
.bang th { background:#eef1f1; color:#1d2324; font-size:8.6pt; padding:2px 5px; border:1px solid #9aa3a4; text-align:left; }
.bang td { height:20px; font-size:8.6pt; border:1px solid #9aa3a4; padding:1px 5px; }
.bang td.s { width:5%; text-align:center; font-weight:700; }
.o2 div { height:30px; }
</style></head><body>
<div class="dau"><h1 class="ten">PHIẾU XUẤT LÀM EVENT</h1><div class="nho">The Vagabond Pâtisserie · mỗi event một tờ<br>Xong event chụp gửi quản lý, máy ghi xuất kho theo đúng event</div></div>
<div class="hang o2"><div>Tên event, khách:</div><div style="flex:.55">Ngày tổ chức:&nbsp;&nbsp;&nbsp;&nbsp;/&nbsp;&nbsp;&nbsp;&nbsp;/ 20</div></div>
<div class="hang"><div>Mã đơn event (nếu Sales báo):</div><div>Bếp: <span style="font-weight:400">&#9744; Pastry &#9744; Baker &#9744; Lab &#9744; D1</span></div><div>Người ghi:</div></div>

<h2>1. Món làm cho event <span>(món có mã thì ghi mã, món làm riêng không công thức thì chỉ ghi tên)</span></h2>
<table><tr><th>#</th><th style="width:36%">Tên món (có mã thì ghi cả mã)</th><th style="width:14%">Số lượng<small>chỉ ghi số</small></th><th style="width:19%">Đơn vị<small>đánh dấu một ô</small></th><th>Ghi chú</th></tr>
<tr class="vd"><td class="stt">VD</td><td>Mini tart chanh (làm riêng cho event)</td><td>120</td><td class="dvc">&#9744; gram &#9746; cái</td><td>không có công thức</td></tr>
<tr><td class="stt">1</td><td></td><td></td><td class="dvc">&#9744; gram &#9744; cái</td><td></td></tr><tr><td class="stt">2</td><td></td><td></td><td class="dvc">&#9744; gram &#9744; cái</td><td></td></tr><tr><td class="stt">3</td><td></td><td></td><td class="dvc">&#9744; gram &#9744; cái</td><td></td></tr><tr><td class="stt">4</td><td></td><td></td><td class="dvc">&#9744; gram &#9744; cái</td><td></td></tr><tr><td class="stt">5</td><td></td><td></td><td class="dvc">&#9744; gram &#9744; cái</td><td></td></tr><tr><td class="stt">6</td><td></td><td></td><td class="dvc">&#9744; gram &#9744; cái</td><td></td></tr><tr><td class="stt">7</td><td></td><td></td><td class="dvc">&#9744; gram &#9744; cái</td><td></td></tr></table>

<h2>2. Nguyên liệu lấy ra để làm <span>(cân lúc LẤY RA khỏi kho; BTP ghi cả mã)</span></h2>
<div class="ma">Món có công thức trên máy thì <b>không cần</b> ghi nguyên liệu của món đó, máy tự tính theo số lượng ở phần 1. Chỉ ghi nguyên liệu cho món làm riêng và đồ lấy thêm (trang trí, bao bì riêng).</div>
<table><tr><th>#</th><th style="width:30%">Tên nguyên liệu (BTP ghi cả mã)</th><th style="width:14%">Số lượng<small>chỉ ghi số</small></th><th style="width:19%">Đơn vị<small>đánh dấu một ô</small></th><th style="width:15%">Lấy từ kho<small>đánh dấu một ô</small></th><th>Ghi chú (hàng thay ghi "thay ...")</th></tr>
<tr class="vd"><td class="stt">VD</td><td>Bơ lạt</td><td>1.500</td><td class="dvc">&#9746; gram &#9744; cái</td><td class="dvc">&#9746; bếp &#9744; kho tổng</td><td></td></tr>
<tr><td class="stt">1</td><td></td><td></td><td class="dvc">&#9744; gram &#9744; cái</td><td class="dvc">&#9744; bếp &#9744; kho tổng</td><td></td></tr><tr><td class="stt">2</td><td></td><td></td><td class="dvc">&#9744; gram &#9744; cái</td><td class="dvc">&#9744; bếp &#9744; kho tổng</td><td></td></tr><tr><td class="stt">3</td><td></td><td></td><td class="dvc">&#9744; gram &#9744; cái</td><td class="dvc">&#9744; bếp &#9744; kho tổng</td><td></td></tr><tr><td class="stt">4</td><td></td><td></td><td class="dvc">&#9744; gram &#9744; cái</td><td class="dvc">&#9744; bếp &#9744; kho tổng</td><td></td></tr><tr><td class="stt">5</td><td></td><td></td><td class="dvc">&#9744; gram &#9744; cái</td><td class="dvc">&#9744; bếp &#9744; kho tổng</td><td></td></tr><tr><td class="stt">6</td><td></td><td></td><td class="dvc">&#9744; gram &#9744; cái</td><td class="dvc">&#9744; bếp &#9744; kho tổng</td><td></td></tr><tr><td class="stt">7</td><td></td><td></td><td class="dvc">&#9744; gram &#9744; cái</td><td class="dvc">&#9744; bếp &#9744; kho tổng</td><td></td></tr><tr><td class="stt">8</td><td></td><td></td><td class="dvc">&#9744; gram &#9744; cái</td><td class="dvc">&#9744; bếp &#9744; kho tổng</td><td></td></tr><tr><td class="stt">9</td><td></td><td></td><td class="dvc">&#9744; gram &#9744; cái</td><td class="dvc">&#9744; bếp &#9744; kho tổng</td><td></td></tr><tr><td class="stt">10</td><td></td><td></td><td class="dvc">&#9744; gram &#9744; cái</td><td class="dvc">&#9744; bếp &#9744; kho tổng</td><td></td></tr><tr><td class="stt">11</td><td></td><td></td><td class="dvc">&#9744; gram &#9744; cái</td><td class="dvc">&#9744; bếp &#9744; kho tổng</td><td></td></tr><tr><td class="stt">12</td><td></td><td></td><td class="dvc">&#9744; gram &#9744; cái</td><td class="dvc">&#9744; bếp &#9744; kho tổng</td><td></td></tr></table>

<h2>3. Dư trả lại kho <span>(lấy ra mà không dùng hết)</span></h2>
<table><tr><th>#</th><th style="width:30%">Tên nguyên liệu, món</th><th style="width:14%">Số lượng<small>chỉ ghi số</small></th><th style="width:19%">Đơn vị<small>đánh dấu một ô</small></th><th style="width:15%">Trả về kho<small>đánh dấu một ô</small></th><th>Ghi chú</th></tr>
<tr><td class="stt">1</td><td></td><td></td><td class="dvc">&#9744; gram &#9744; cái</td><td class="dvc">&#9744; bếp &#9744; kho tổng</td><td></td></tr><tr><td class="stt">2</td><td></td><td></td><td class="dvc">&#9744; gram &#9744; cái</td><td class="dvc">&#9744; bếp &#9744; kho tổng</td><td></td></tr><tr><td class="stt">3</td><td></td><td></td><td class="dvc">&#9744; gram &#9744; cái</td><td class="dvc">&#9744; bếp &#9744; kho tổng</td><td></td></tr><tr><td class="stt">4</td><td></td><td></td><td class="dvc">&#9744; gram &#9744; cái</td><td class="dvc">&#9744; bếp &#9744; kho tổng</td><td></td></tr></table>

<div class="ky"><div>Người ghi ký</div><div>Bếp trưởng kiểm</div></div>
</body></html>'''


NHOM_BTP = (
	("C", "Cốt bánh, sponge, biscuit, cheesecake, cookie"),
	("K", "Kem, mousse, ganache, cremeux, custard"),
	("M", "Mứt, compote, confit, glaze, gel, sốt ngọt"),
	("G", "Crunchy, crumble, tuile"),
	("D", "Dough, bột nhào, men"),
	("N", "Nhân và xốt"),
	("L", "Bếp Lab: sauce túi, cốt trà, foam"),
)
# Thứ tự xét quan trọng: "Nhân kem" là nhân, "Crumble" trước "cream".
_LUAT_NHOM = (
	("D", r"dough|\bmen\b|poolish|yudane|laomian|canelé batter"),
	("G", r"crunchy|crumble|tuile|feuil|feulletine|cracquelin|craquelin"),
	# "hạnh nhân" là hạt, không phải nhân bánh (tên song ngữ từ v994).
	("N", r"(?<!hạnh )\bnhân\b|xốt|sốt|mayonnaise|patechaud|lớp mặt"),
	("C", r"^cốt|\bcốt\b|sponge|biscuit|bisscuit|castella|katsutera|dacquoise|daquoise|lady finger|choux"
		r"|ladyfinger|bông lan|roll cake|tart shell|pandoro|medovik|sable|sablé|naked|cheesecake|cheescake|cheese tart|flan|dango|crepe batter|cookie|biscotti"),
	("K", r"cream|crem|kem|mousse|ganache|chantilly|chantily|custard|montee|diplomat"),
)


def e(s):
	return _html.escape("" if s is None else str(s))


def ten_gon(ten):
	"""Bỏ mã dính đầu tên ("BTPB00180 BTP ...") và chữ BTP đầu tên. THUẦN."""
	t = re.sub(r"^\s*[A-Z]{4}\d{5}\s*", "", ten or "")
	t = re.sub(r"^BTP\s+", "", t, flags=re.I)
	return re.sub(r"\s+", " ", t).strip(" ,")


def nhom_cua(ma, ten):
	"""Nhóm in trên Danh mục. Mã BTPN là bán thành phẩm của bếp Lab. THUẦN."""
	if (ma or "").startswith("BTPN"):
		return "L"
	t = ten_gon(ten).lower()
	for k, mau in _LUAT_NHOM:
		if re.search(mau, t):
			return k
	return "M"


def la_btp_can(ma, ten, dvt, ngung):
	"""Bán thành phẩm đưa vào danh mục cân mẻ. THUẦN.

	Chỉ mã BTPB/BTPN tính bằng gram, đang dùng. Bỏ mã cấp theo cái (ruột bánh,
	bánh khuôn: lắp ráp cả bánh, không cân mẻ) và mã quy đổi trứng, chỉ để quy trứng
	ra gram: tên cũ có mã nguyên liệu NVLT, tên từ v994 ghi "(1 quả 36 gram)".
	"""
	if ngung or dvt != "Gram":
		return False
	if not re.match(r"^BTP[BN]\d{5}$", ma or ""):
		return False
	return not re.search(r"NVLT\d{5}|\(1 quả \d+ ?gram\)", ten or "")


def so_vn(x):
	"""1156 -> "1.156", 0.5 -> "0,5", 0.2333 -> "0,23". THUẦN."""
	try:
		x = float(x)
	except (TypeError, ValueError):
		return ""
	s = ("%.2f" % x).rstrip("0").rstrip(".")
	nguyen, _, le = s.partition(".")
	am = nguyen.startswith("-")
	nguyen = "{:,}".format(int(nguyen.lstrip("-") or 0)).replace(",", ".")
	return ("-" if am else "") + nguyen + ("," + le if le else "")


def sap_danh_muc(ds):
	"""[{ma, ten}] -> [(khoá nhóm, tiêu đề, [{ma, ten}])] theo NHOM_BTP, tên A-Z. THUẦN."""
	gom = {}
	for d in ds:
		gom.setdefault(nhom_cua(d["ma"], d["ten"]), []).append({"ma": d["ma"], "ten": ten_gon(d["ten"])})
	ra = []
	for k, tieu_de in NHOM_BTP:
		if gom.get(k):
			ra.append((k, tieu_de, sorted(gom[k], key=lambda x: (x["ten"].lower(), x["ma"]))))
	return ra


# v975: gắn CSS in đen trắng vào cuối CSS của bốn mẫu tĩnh (các tờ máy soạn dựng từ chúng nên có theo).
MAU_CAN_ME = MAU_CAN_ME.replace("@@RA_CAI@@", O_RA_CAI, 1).replace("@@LUAT@@", LUAT, 1)
# Sổ kho vừa khít một trang: phông mới rộng hơn nên bảng chú giải và tiêu đề cột thu lại, ô ghi giữ nguyên.
MAU_SO_KHO = MAU_SO_KHO.replace("</style>", """h2 { margin:5px 0 2px; } th { font-size:8.4pt; padding:2px 3px; letter-spacing:-.03em; }
.bang td { height:17px; padding:0 5px; } .bang th { padding:1px 5px; } .ma { line-height:1.2; }
</style>""", 1)
MAU_CAN_ME, MAU_SO_LENH, MAU_SO_KHO, MAU_XUAT_EVENT = (
	m.replace("</style>", _CSS_DEN_TRANG + "</style>", 1) for m in (MAU_CAN_ME, MAU_SO_LENH, MAU_SO_KHO, MAU_XUAT_EVENT))

_CSS_DANH_MUC = """
@page { size: A4; margin: 9mm 9mm 10mm; }
* { box-sizing: border-box; }
body { font-family: "Be Vietnam Pro","Noto Sans",Arial,sans-serif; color:#1d2324; margin:0; font-size:8.6pt; }
.dau { display:flex; justify-content:space-between; align-items:flex-end; border-bottom:2.5px solid #1d2324; padding-bottom:4px; margin-bottom:5px; }
.dau h1 { font-size:17pt; margin:0; }
.dau .nho { font-size:8.8pt; color:#4a5455; text-align:right; line-height:1.35; }
.luat { padding:5px 9px; border:1.5px solid #1f6f6a; border-radius:6px; background:#eef7f6; font-size:9pt; line-height:1.4; margin-bottom:6px; }
.cot { column-count:3; column-gap:7mm; column-rule:0.8px solid #c9cfcf; }
.nh { break-after:avoid; background:#1d2324; color:#fff; font-weight:700; font-size:8.8pt; padding:2.5px 5px; margin:5px 0 2px; border-radius:3px; }
.nh:first-child { margin-top:0; }
.nh span { font-weight:400; opacity:.8; }
.r { display:flex; align-items:baseline; gap:5px; padding:1.6px 0; border-bottom:0.6px solid #e1e5e5; break-inside:avoid; line-height:1.22; }
.ma { font-family:"DejaVu Sans Mono",monospace; font-weight:700; font-size:8.6pt; white-space:nowrap; }
.t { flex:1; }
.o { width:8px; height:8px; border:1px solid #8a9394; flex:none; align-self:center; }
""" + _CSS_DEN_TRANG


def html_danh_muc(ds, ngay):
	"""Tờ Danh mục bán thành phẩm. ds: [{ma, ten}], ngay: "dd/mm/yyyy". THUẦN."""
	nhom = sap_danh_muc(ds)
	tong = sum(len(x[2]) for x in nhom)
	than = ""
	for _k, tieu_de, dong in nhom:
		than += '<div class="nh">%s <span>(%d)</span></div>\n' % (e(tieu_de), len(dong))
		for d in dong:
			than += ('<div class="r"><span class="ma">%s</span><span class="t">%s</span>'
				'<span class="o"></span></div>\n') % (e(d["ma"]), e(d["ten"]))
	return ('<!DOCTYPE html><html lang="vi"><head><meta charset="utf-8"><title>Danh mục bán thành phẩm</title>'
		'<style>%s</style></head><body>'
		'<div class="dau"><h1 class="ten">DANH MỤC BÁN THÀNH PHẨM <span>(BTP)</span></h1><div class="nho">The Vagabond Pâtisserie · dán cạnh bàn cân'
		'<br>%d BTP đang có công thức trên hệ thống, in ngày %s</div></div>'
		'<div class="luat">Làm BTP nào thì chép <b>mã</b> (chữ đậm, ví dụ <b>BTPB00100</b>) vào ô mã trên Phiếu cân mẻ '
		'(mỗi món chỉ cân 3 lần). Không thấy món trong danh mục: ghi "MỚI" và tên món, quản lý sẽ tạo mã. '
		'Ô vuông cuối dòng để bếp trưởng đánh dấu món đã kiểm công thức.</div>'
		'<div class="cot">%s</div>%s</body></html>') % (_CSS_DANH_MUC, tong, e(ngay), than, _GOI_IN)


# Nhóm in trên Danh mục nguyên liệu, theo thứ tự in. Luật xét lần lượt, khớp luật đầu.
NHOM_NVL_IN = (
	("T", "Trái cây, rau củ"), ("C", "Chocolate, cacao, cà phê, trà"), ("S", "Bơ, sữa, kem, trứng, phô mai"),
	("B", "Bột, tinh bột"), ("D", "Đường, mật, siro"), ("H", "Hạt, đồ khô"), ("K", "Gia vị, phụ gia, màu, rượu, khác"),
)
_LUAT_NVL = (
	("K", r"^bột màu|^màu|nhũ|trang trí"),
	("T", r"^trái|^quả|\btươi\b|nguyên trái|^lá |^khoai|^bí |^bắp|sầu riêng|xoài|^chanh|^dâu|^cherry|việt quất|cà chua"
		r"|hành|tỏi|gừng|puree|nghiền|xay nhuyễn|^đào|^chuối|mãng cầu|^lựu|^mận|^dừa|nước cốt dừa|^củ|^nấm"),
	("C", r"chocolate|socola|sô cô la|cacao|cocoa|cà phê|coffee|^trà|\btea\b|matcha|hojicha"),
	("S", r"^bơ\b|butter|sữa|\bmilk\b|^kem|cream|whipping|phô mai|cheese|mascarpone|trứng|\begg|yaourt|yogurt"),
	("B", r"^bột|flour|tinh bột|starch"),
	("D", r"đường|sugar|mật ong|honey|siro|syrup|glucose|isomalt|trehalose"),
	("H", r"hạt|\bnut|almond|hạnh nhân|pistachio|óc chó|walnut|\bmè\b|vừng|sấy|\bkhô\b"),
)


def nhom_nvl(ten):
	"""Nhóm in của một nguyên liệu theo tên. THUẦN."""
	t = ten_gon(ten).lower()
	for k, mau in _LUAT_NVL:
		if re.search(mau, t):
			return k
	return "K"


def gom_ma_chung(ds, ve, chung):
	"""Mã theo hãng đã gom thì thay bằng mã chung, mỗi mã một dòng (anh Việt 27/12/2026: bơ lạt chỉ còn
	một mã). ds: [{ma, ten}]; ve: {mã theo hãng: mã chung}; chung: {mã chung còn dùng: tên}. Mã chung
	đang ngừng thì giữ mã theo hãng, để nguyên liệu không biến mất khỏi tờ in. THUẦN."""
	ra = {}
	for d in ds:
		c = ve.get(d["ma"])
		if c in chung:
			ra.setdefault(c, {"ma": c, "ten": chung[c]})
		else:
			ra.setdefault(d["ma"], {"ma": d["ma"], "ten": d["ten"]})
	return list(ra.values())


def sap_danh_muc_nvl(ds):
	"""[{ma, ten}] -> [(khoá, tiêu đề, [{ma, ten}])]. Tên in là tên gọn (bỏ quy cách); hai mã
	trùng tên gọn thì in tên đủ để bếp phân biệt. THUẦN."""
	dem = {}
	for d in ds:
		k = ten_nguyen_lieu(d["ten"]).lower()
		dem[k] = dem.get(k, 0) + 1
	gom = {}
	for d in ds:
		gon = ten_nguyen_lieu(d["ten"])
		ten = gon if dem[gon.lower()] == 1 else ten_gon(d["ten"])
		gom.setdefault(nhom_nvl(d["ten"]), []).append({"ma": d["ma"], "ten": ten})
	return [(k, td, sorted(gom[k], key=lambda x: (x["ten"].lower(), x["ma"]))) for k, td in NHOM_NVL_IN if gom.get(k)]


def html_danh_muc_nvl(ds, ngay):
	"""Tờ Danh mục nguyên liệu. ds: [{ma, ten}], ngay: "dd/mm/yyyy". THUẦN."""
	nhom = sap_danh_muc_nvl(ds)
	tong = sum(len(x[2]) for x in nhom)
	than = ""
	for _k, tieu_de, dong in nhom:
		than += '<div class="nh">%s <span>(%d)</span></div>\n' % (e(tieu_de), len(dong))
		for d in dong:
			than += '<div class="r"><span class="ma">%s</span><span class="t">%s</span></div>\n' % (e(d["ma"]), e(d["ten"]))
	return ('<!DOCTYPE html><html lang="vi"><head><meta charset="utf-8"><title>Danh mục nguyên liệu</title>'
		'<style>%s</style></head><body>'
		'<div class="dau"><h1 class="ten">DANH MỤC NGUYÊN LIỆU</h1><div class="nho">The Vagabond Pâtisserie · dán cạnh bàn cân'
		'<br>%d nguyên liệu đang có trong công thức hoặc còn mua, in ngày %s</div></div>'
		'<div class="luat">Ghi nguyên liệu trên Phiếu cân mẻ thì <b>chép đúng tên</b> như danh mục này, '
		'<b>không viết tắt</b> (không ghi "Whip", "White C", "Mas"). Không cần chép mã. Dùng hàng thay thì ghi '
		'"thay ..." ở Ghi chú. Nguyên liệu chưa có trong danh mục thì ghi đủ tên, hãng, quản lý sẽ tạo mã.</div>'
		'<div class="cot">%s</div>%s</body></html>') % (_CSS_DANH_MUC, tong, e(ngay), than, _GOI_IN)


def _css_can_me():
	return MAU_CAN_ME.split("<style>", 1)[1].split("</style>", 1)[0] + """
.trang { page-break-after: always; } .trang:last-child { page-break-after: auto; }
.note { display:block; font-size:8pt; color:#4a5455; line-height:1.2; }
.mato { font-family: "DejaVu Sans Mono", monospace; font-size: 18pt; font-weight: 700; border: 2px solid #1d2324; padding: 2px 10px; border-radius: 4px; }
.nl td.cu { color: #6b7576; text-align: right; background: #f4f5f5; width: 14%; }
.nl td.moi { width: 17%; }
.nl td.ten small { color: #6b7576; font-size: 8.5pt; }
.nl td.dai, .nl td.dai small { font-size: 8.6pt; line-height: 1.05; }
.them td { height: 24px; }
.mect { display: block; font-size: 10pt; font-weight: 400; padding-top: 2px; } .ket tr.chinh td.vme { height: 66px; vertical-align: top; }
.cum td { border-top: 2.4px solid #1d2324; font-weight: 700; }
.nl.day td, .day .them td { height: 20.5px; } .day ~ .ky div { height: 38px; } .day ~ .ket td { height: 26px; } .day ~ .ket .size td { height:17px; } .day ~ .ket .size td.so { height:24px; }
.nl tr, .ket tr, .ky { page-break-inside: avoid; }
.tp { border-left: 5mm solid #1d2324; padding-left: 4mm; }
.tp .bang { display: block; width: calc(100% + 4mm); margin: 0 0 5px -4mm; -webkit-print-color-adjust: exact; print-color-adjust: exact; }
.tp .dau h1 { font-size: 16pt; }
.lan { display:flex; align-items:center; gap:12px; border:3px solid #1d2324; padding:4px 10px; margin:6px 0; font-size:10pt; line-height:1.3; } .lan b { font-size:16pt; white-space:nowrap; }
.goc { position:relative; display:flex; gap:8px; align-items:flex-start; } .goc > div { flex:1; min-width:0; }
.anhmon { width:98px; height:98px; object-fit:cover; border:1px solid #1d2324; flex:none; box-sizing:border-box; filter:url(#sang); }
.tp .goc h1 { font-size:14.5pt; }
""" + _CSS_DEN_TRANG


def ten_nguyen_lieu(ten):
	"""Tên nguyên liệu gọn để in: bỏ quy cách sau dấu phẩy đầu. THUẦN."""
	return ten_gon((ten or "").split(",")[0])


def ten_dong_in(cac_dong):
	"""Tên in cho từng dòng công thức: tên gọn, nhưng hai dòng trùng tên gọn (chỉ khác hãng,
	quy cách sau dấu phẩy) thì in tên đủ để bếp và người nhập ảnh phân biệt. Bán thành phẩm
	luôn in tên đủ: từ v994 sau dấu phẩy là tên tiếng Việt, không phải quy cách. THUẦN."""
	gon = [ten_gon(d.get("ten")) if la_ma_btp(d.get("ma")) else ten_nguyen_lieu(d.get("ten")) for d in cac_dong]
	# Một mã nằm hai lần (vd cùng loại kem ở hai lớp bánh) không phải trùng tên: đếm theo mã.
	dem = {}
	for i, (t, d) in enumerate(zip(gon, cac_dong)):
		dem.setdefault(t.lower(), set()).add(d.get("ma") or i)
	return [t if len(dem[t.lower()]) == 1 else ten_gon(d.get("ten")) for t, d in zip(gon, cac_dong)]


def _so_cong_thuc(x):
	"""Số công thức in trên tờ. Lượng mở từ công thức con có thể rất nhỏ: không in thành 0. THUẦN."""
	so = so_vn(x)
	return "dưới 0,01" if so == "0" and float(x or 0) > 0 else so


def _dong_in_san(cac_dong):
	"""Các dòng nguyên liệu của phiếu in sẵn. Dòng có "nhom" là bánh lắp sẵn (ruột bánh, bánh
	khuôn) đã mở ra: không đánh số, có ô ghi số cái lấy sẵn trong tủ. THUẦN."""
	ra, stt = "", 0
	for d, ten in zip(cac_dong, ten_dong_in(cac_dong)):
		ma = d.get("ma") or ""
		phu = ' <small>(mã %s)</small>' % e(ma) if la_ma_btp(ma) else ""
		# Ghi chú của dòng công thức (BOM Item custom_note, vd "chỉ lấy lòng trắng") in sẵn, chữ nhỏ.
		note = (d.get("note") or "").strip()
		o_note = '<small class="note">%s</small>' % e(note) if note else ""
		if d.get("nhom"):
			ra += ('<tr class="cum"><td class="stt"></td><td class="ten">%s%s%s</td><td class="cu">%s cái, gồm:</td>'
				'<td class="moi"><span class="goi">lấy sẵn trong tủ</span><span class="dvr">cái</span></td>'
				'<td>%s<small class="note">có bánh làm sẵn thì ghi số cái, không cân lại các dòng &#8627;</small></td></tr>') % (
				"&#8627; " * int(d.get("cap") or 0), e(ten), phu, _so_cong_thuc(d.get("sl")), o_note)
			continue
		stt += 1
		dvt = d.get("dvt") or "Gram"
		# v975: mọi ô có đơn vị. Dòng công thức tính theo gram thì cân gram; tính theo đơn vị khác
		# (vd quả trứng) thì ô cân thật in sẵn đúng đơn vị đó.
		dv = "gram" if dvt == "Gram" else e(dvt.lower())
		cu = "%s %s" % (_so_cong_thuc(d.get("sl")), dv)
		o_moi = '<td class="moi g"></td>' if dvt == "Gram" else '<td class="moi"><span class="dvr">%s</span></td>' % dv
		ra += ('<tr><td class="stt">%d</td><td class="ten%s">%s%s%s</td><td class="cu">%s</td>'
			'%s<td>%s</td></tr>') % (stt, " dai" if ma.startswith("BTP") and len(ten) > 26 else "",
			"&#8627; " * int(d.get("cap") or 0), e(ten), phu, cu, o_moi, o_note)
	return ra


def _dong_them(so):
	return '<tr class="them"><td class="stt">+</td><td></td><td class="cu g"></td><td class="moi g"></td><td></td></tr>' * so


def _o_me_cong_thuc(me, dvt="Gram"):
	"""Trong ô ★: số một mẻ ra của công thức đang dùng, để kế toán so với số cân thật ghi ngay dưới
	(Khải xin, anh Việt chọn 25/12/2026: không thêm dòng để bếp khỏi ghi hai lần). Công thức thiếu số hoặc không tính bằng gram thì để ô như cũ. THUẦN."""
	if dvt != "Gram" or float(me or 0) <= 0:
		return '<td class="v"><span class="goi">vd 3.450</span></td>'
	return '<td class="v vme"><span class="mect">Công thức một mẻ: <b>%s gram</b></span><span class="goi">ghi số cân thật bên dưới</span></td>' % _so_cong_thuc(me)


def _trang_in_san(btp):
	dong, them = _dong_in_san(btp.get("dong") or []), _dong_them(3)
	return """<div class="trang">
<div class="dau"><h1>CÂN MẺ: %(ten)s</h1><span class="mato">%(ma)s</span></div>
<div class="lan"><b>%(lan)s</b><span>%(luat)s Hệ thống lấy số trung bình.</span></div>
<div class="luat">Cột "Cân lấy ra thật" ghi số cân <b>lúc lấy ra</b>, kể cả phần sẽ bỏ; làm đúng công thức vẫn cân và ghi số thật. <b>Ô ★ viền đậm</b> chỉ sử dụng <b>đơn vị gram</b> cho phần dùng được, số cái ghi theo size ở dòng dưới.</div>
<table class="thong">
  <tr><td class="n">Ngày</td><td style="width:32%%">&nbsp;&nbsp;&nbsp;&nbsp;/&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;/ 20</td><td class="n">Người làm</td><td><span class="goi">họ tên người cân</span></td></tr>
  <tr><td class="n">Bếp</td><td>&#9744; Pastry &#9744; Baker &#9744; Lab &#9744; D1</td><td class="n">Làm mấy mẻ</td><td class="me"><span class="goi">ghi cả khi làm 1 mẻ</span></td></tr>
</table>
<h2>1. Nguyên liệu lấy ra <span>(cột xám là số công thức đang ghi trên hệ thống, mỗi mẻ)</span></h2>
<table class="nl%(day)s">
<tr><th>#</th><th>Nguyên liệu</th><th>Công thức (gram)</th><th>Cân lấy ra thật (gram)</th><th>Ghi chú<small>hàng thay thì ghi "thay ..."</small></th></tr>
%(dong)s
<tr><td colspan="5" style="height:20px;font-size:9pt;color:#4a5455;background:#fafafa">Nguyên liệu dùng thêm ngoài công thức ghi vào các dòng dấu +, chép đúng tên theo Danh mục nguyên liệu, không viết tắt</td></tr>
%(them)s
</table>
<h2>2. Sau khi làm xong</h2>
<table class="ket">
  <tr><td class="n">Phần bỏ đi<small>rìa cắt, vỏ, xác ép, vụn, phần hỏng. Không có thì ghi 0</small></td><td class="v"></td><td class="dv">gram</td></tr>
  <tr class="chinh"><td class="n">★ Cân phần dùng được<small class="bo">BỎ TRỐNG Ô NÀY LÀ PHẢI CÂN LẠI</small><small style="font-weight:400">cân sau cùng, đúng phần cất kho hoặc dùng tiếp. Làm nhiều mẻ thì ghi tổng và ghi số mẻ ở trên. Chỉ sử dụng đơn vị gram, không ghi số cái</small></td>%(me)s<td class="dv">gram</td></tr>
%(ra_cai)s
  <tr><td class="n">Ghi chú<small>mẻ hỏng, làm khác công thức...</small></td><td colspan="2"></td></tr>
</table>
<div class="ky"><div>Người làm ký, ghi rõ tên</div><div>Bếp trưởng kiểm (đã cân lại ô ★)</div></div>
</div>""" % {"ten": e(ten_gon(btp.get("ten"))), "ma": e(btp.get("ma")), "dong": dong, "them": them, "ra_cai": O_RA_CAI, "luat": LUAT, "day": " day" if len(btp.get("dong") or []) > 12 else "",
		"lan": chu_lan(btp.get("lan"), btp.get("to") or 0),
		"me": _o_me_cong_thuc(btp.get("me"), btp.get("dvt") or "Gram")}


# ---------- Phiếu cân mẻ thành phẩm (Khải xin, anh Việt chuyển 25/12/2026) ----------
# Công thức bánh thường chỉ có "1 cái bánh khuôn" cộng phần trang trí, nên in đúng dòng công thức
# thì bếp không có gì để cân. Máy mở các mã đếm theo cái (ruột bánh, bánh khuôn) ra tới thứ cân
# được. Bán thành phẩm tính bằng gram giữ một dòng vì đã có phiếu cân mẻ riêng.


def la_thanh_pham(ma):
	"""Mã bánh, món bán ra: không phải bán thành phẩm, không phải nguyên liệu, bao bì, công cụ. THUẦN."""
	from vagabond.kho_san_xuat import TIEN_TO_NGUYEN_LIEU

	ma = str(ma or "").strip().upper()
	return bool(ma) and not la_ma_btp(ma) and not ma.startswith("BTP") and not ma.startswith(TIEN_TO_NGUYEN_LIEU)


# Đơn vị kho cân, đong được. Bán thành phẩm mang đơn vị khác (Cái, PCS...) là bánh lắp sẵn đếm theo cái.
_DVT_CAN = ("gram", "g", "gam", "kg", "kilogram", "ml", "millilitre", "milliliter", "lít", "litre", "liter")


def la_dem_cai(dvt):
	"""Đơn vị đếm theo cái, không phải cân hay đong. Trống thì coi là cân (không mở). THUẦN."""
	dvt = str(dvt or "").strip().lower()
	return bool(dvt) and dvt not in _DVT_CAN


def don_vi_in(dvt):
	"""Đơn vị ghi trên giấy và màn: đếm được thì "cái", cân đong thì đúng đơn vị đó. THUẦN."""
	return "cái" if la_dem_cai(dvt) else str(dvt or "").strip().lower() or "gram"


def mo_cong_thuc(dong, bom_cua, he_so=1.0, cap=0, duong=()):
	"""Mở các dòng bán thành phẩm đếm theo cái thành nguyên liệu của nó. THUẦN.

	dong: [{ma, ten, sl, dvt, note, sl_kho}] của một công thức, sl_kho là lượng theo đơn vị kho.
	bom_cua: {mã đếm theo cái: {"me": lượng một mẻ, "dong": [...]}}. Mã không có trong bom_cua giữ
	nguyên một dòng. Mỗi dòng trả ra có "kho" là lượng theo đơn vị kho đã nhân. Trả danh sách phẳng, dòng đã mở mang "nhom": 1, dòng con mang "cap" tăng dần.
	Công thức tự gọi vòng thì dừng, giữ nguyên dòng.
	"""
	ra = []
	for d in dong:
		x = dict(d, sl=float(d.get("sl") or 0) * he_so, kho=float(d.get("sl_kho") or 0) * he_so, cap=cap)
		b = bom_cua.get(d.get("ma"))
		if not b or not b.get("dong") or d.get("ma") in duong or len(duong) >= SAU_TOI_DA:
			ra.append(x)
			continue
		sl_kho = float(d.get("sl_kho") or 0) * he_so
		ra.append(dict(x, sl=sl_kho, nhom=1))
		ra.extend(mo_cong_thuc(b["dong"], bom_cua, sl_kho / (float(b.get("me") or 0) or 1.0), cap + 1, duong + (d.get("ma"),)))
	return ra


# Anh Việt 25/12/2026: tờ thành phẩm nhìn từ xa phải khác tờ bán thành phẩm để dễ phân loại. Trình duyệt
# bỏ màu nền khi in nên dải đen là hình SVG (nội dung, luôn in ra), gờ đen bên trái là viền.
_BANG_TP = ('<svg class="bang" viewBox="0 0 1000 86" role="img" aria-label="Thành phẩm"><rect width="1000" height="86" fill="#000"/>'
	'<text x="22" y="66" fill="#fff" font-family="Vagabond Giay Web,Be Vietnam Pro,Noto Sans,Arial,sans-serif" font-size="62" font-weight="800">THÀNH PHẨM</text>'
	'<text x="845" y="36" fill="#fff" text-anchor="end" font-family="Vagabond Giay Web,Be Vietnam Pro,Noto Sans,Arial,sans-serif" font-size="24" font-weight="600">Phiếu cân mẻ</text>'
	'<text x="845" y="66" fill="#fff" text-anchor="end" font-family="Vagabond Giay Web,Be Vietnam Pro,Noto Sans,Arial,sans-serif" font-size="24">chỉ ghi nguyên liệu</text>'
	'<g fill="#fff"><circle cx="925" cy="16" r="7"/><path d="M885 30h80a8 8 0 0 1 8 8v10h-96v-10a8 8 0 0 1 8-8z"/><path d="M877 53h96v18h-96z"/><path d="M867 74h116v5h-116z"/></g></svg>')


# Ảnh bánh nền tối in đen trắng thành mảng đen: kéo sáng phần tối, phần sáng giữ nguyên.
_LOC_SANG = ('<svg width="0" height="0" style="position:absolute"><filter id="sang" color-interpolation-filters="sRGB"><feComponentTransfer>'
	'<feFuncR type="gamma" exponent="0.6"/><feFuncG type="gamma" exponent="0.6"/><feFuncB type="gamma" exponent="0.6"/></feComponentTransfer></filter></svg>')


def kem_anh(trai, anh):
	"""Phần đầu tờ và ảnh món ở góc phải (anh Việt 27/12/2026: bếp phải lên mạng tìm ảnh bánh). Không có ảnh
	công khai thì giữ nguyên phần đầu; ảnh hỏng thì tự biến mất, tờ vẫn in. THUẦN."""
	from vagabond.anh_web import anh_cong_khai

	anh = anh_cong_khai(anh)
	if not (anh.startswith("/files/") or anh.startswith("https://")):
		return trai
	return '<div class="goc"><div>%s</div>%s<img class="anhmon" src="%s" alt="" onerror="this.remove()"></div>' % (trai, _LOC_SANG, e(anh))


def _trang_thanh_pham(tp):
	cac_dong = tp.get("dong") or []
	dau = kem_anh("""<div class="dau"><h1>%s</h1><span class="mato">%s</span></div>
<div class="luat"><b>Tờ này chỉ ghi nguyên liệu lấy ra.</b> Số bánh làm ra vẫn ghi ở <b>Sổ lệnh sản xuất</b>, không ghi lần nữa từ tờ này. Cột "Cân lấy ra thật" ghi tổng cho <b>cả số bánh làm lần này</b>, kể cả phần sẽ bỏ.</div>""" % (e(ten_gon(tp.get("ten"))), e(tp.get("ma"))), tp.get("anh"))
	return """<div class="trang tp">%(bang)s
%(dau)s
<table class="thong">
  <tr><td class="n">Ngày</td><td style="width:32%%">&nbsp;&nbsp;&nbsp;&nbsp;/&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;/ 20</td><td class="n">Người làm</td><td><span class="goi">họ tên người cân</span></td></tr>
  <tr><td class="n">Bếp</td><td>&#9744; Pastry &#9744; Baker &#9744; Lab &#9744; D1</td><td class="n" style="white-space:nowrap">★ Cân cho mấy bánh</td><td class="vang">%(can)s<span class="dvr">%(dv)s</span></td></tr>
</table>
<h2>1. Nguyên liệu lấy ra <span>(theo công thức %(bom)s đang dùng)</span></h2>
<table class="nl%(day)s">
<tr><th>#</th><th>Nguyên liệu</th><th>Công thức cho %(me)s %(dv)s</th><th>Cân lấy ra thật<small>tổng cả số bánh làm</small></th><th>Ghi chú<small>hàng thay thì ghi "thay ..."</small></th></tr>
%(dong)s
<tr><td colspan="5" style="height:20px;font-size:9pt;color:#4a5455">Nguyên liệu dùng thêm ngoài công thức ghi vào các dòng dấu +, chép đúng tên theo Danh mục nguyên liệu, không viết tắt</td></tr>
%(them)s
</table>
<h2>2. Sau khi làm xong</h2>
<table class="ket">
  <tr><td class="n">Phần bỏ đi<small>rìa cắt, vụn, kem dư đổ bỏ, phần hỏng. Không có thì ghi 0</small></td><td class="v"></td><td class="dv">gram</td></tr>
  <tr><td class="n">Ghi chú<small>làm khác công thức, bánh hỏng...</small></td><td colspan="2"></td></tr>
</table>
<div class="ky"><div>Người làm ký, ghi rõ tên</div><div>Bếp trưởng kiểm</div></div>
</div>""" % {"bang": _BANG_TP, "dau": dau, "bom": e(tp.get("bom")), "me": so_vn(tp.get("me") or 1),
		"dv": e(don_vi_in(tp.get("dvt"))), "can": '<span class="goi" style="float:left">phiếu ngày %s cần %s</span>' % (e(tp["can_ngay"]), so_vn(tp["can"])) if tp.get("can") else "", "day": " day" if len(cac_dong) > 12 else "",
		"dong": _dong_in_san(cac_dong), "them": _dong_them(3)}


def html_can_me_in_san(cac_btp, so_to):
	"""Thành phẩm in so_to tờ giống nhau. Bán thành phẩm mỗi tờ một lần cân, không quá số lần còn thiếu ("lan" là số lần đã cân).
	Phần tử "so_cai" là tờ gom số cái của món đã đủ lần cân. THUẦN."""
	from vagabond.giay_bep_bo import CSS_SO_CAI, trang_so_cai

	so_to, than, css = max(1, min(TOI_DA_TO, int(so_to or 1))), "", _css_can_me()
	for b in cac_btp:
		if b.get("so_cai"):
			than += "".join(trang_so_cai(b["so_cai"]))
			css += CSS_SO_CAI
		elif b.get("tp"):
			than += _trang_thanh_pham(b) * so_to
		else:
			than += "".join(_trang_in_san(dict(b, to=i)) for i in range(so_to_in(so_to, b.get("lan"))))
	return ('<!DOCTYPE html><html lang="vi"><head><meta charset="utf-8"><title>Phiếu cân mẻ in sẵn công thức</title>'
		'<style>%s</style></head><body>%s%s</body></html>') % (css, than, _GOI_IN)


def dem_trang(cac_btp, so_to):
	"""Số tờ html_can_me_in_san in ra. THUẦN."""
	from vagabond.giay_bep_bo import trang_so_cai

	return sum(len(trang_so_cai(b["so_cai"])) if b.get("so_cai") else so_to if b.get("tp") else so_to_in(so_to, b.get("lan")) for b in cac_btp)


def html_tinh(mau):
	"""Ba mẫu không cần dữ liệu: thêm lệnh gọi in trước </body>. THUẦN."""
	return mau.replace("</body>", _GOI_IN + "</body>", 1)


def doc_danh_sach_ma(ma):
	"""Ô ma từ app: chuỗi JSON danh sách, hoặc một mã. Trả list không trùng, giữ thứ tự. THUẦN."""
	if ma is None or ma == "":
		return []
	if isinstance(ma, str):
		s = ma.strip()
		try:
			ma = json.loads(s) if s.startswith("[") else [s]
		except ValueError:
			ma = [s]
	ra = []
	for m in ma if isinstance(ma, (list, tuple)) else [ma]:
		m = str(m or "").strip()
		if m and m not in ra:
			ra.append(m)
	return ra


def html_danh_muc_tp(ds, ngay):
	"""Tờ Danh mục thành phẩm để chép Mã món vào Sổ lệnh sản xuất. ds: [{ma, ten, nhom}]. THUẦN."""
	gom = {}
	for d in ds:
		gom.setdefault(d.get("nhom") or "Chưa có nhóm", []).append(d)
	than = ""
	for nhom in sorted(gom, key=str.lower):
		than += '<div class="nh">%s <span>(%d)</span></div>\n' % (e(nhom), len(gom[nhom]))
		for d in sorted(gom[nhom], key=lambda x: (ten_gon(x["ten"]).lower(), x["ma"])):
			than += '<div class="r"><span class="ma">%s</span><span class="t">%s</span></div>\n' % (e(d["ma"]), e(ten_gon(d["ten"])))
	return ('<!DOCTYPE html><html lang="vi"><head><meta charset="utf-8"><title>Danh mục thành phẩm</title>'
		'<style>%s</style></head><body>'
		'<div class="dau"><h1 class="ten">DANH MỤC THÀNH PHẨM</h1><div class="nho">The Vagabond Pâtisserie · dán cạnh Sổ lệnh sản xuất'
		'<br>%d món đang có công thức trên hệ thống, in ngày %s</div></div>'
		'<div class="luat">Làm bánh nào thì chép <b>mã</b> (chữ đậm) vào ô Mã món trên <b>Sổ lệnh sản xuất</b>, chọn đúng size. '
		'Không thấy món trong danh mục: ghi "MỚI" và tên món, quản lý sẽ tạo mã và công thức.</div>'
		'<div class="cot">%s</div>%s</body></html>') % (_CSS_DANH_MUC, len(ds), e(ngay), than, _GOI_IN)


# ---------- Sổ lệnh sản xuất máy soạn từ Yêu cầu sản xuất (25/12/2026) ----------
CHUA_KHAI_BEP = "Chưa khai bếp"
# Ba ô Giao (anh Việt chọn 02/01/2027): máy ghi kho và chuyển kho theo tờ của Bếp Pastry. Bếp khác tự lập phiếu chuyển nên không phải ghi.
O_GIAO = ("D1", "SALES", "NVHTN")
RE_GIAO = re.compile(r'<(th|span) class="giao".*?</\1>')
# Cột "Nhập kho nào" làm bếp hiểu Sổ lệnh là tờ giao hàng (01/01/2027). Nơi nhận máy biết thì in sẵn, bếp chỉ tích lý do khi làm thiếu.
O_THIEU = '<td class="vi">&#9744; %s &#9744; %s<br>&#9744; %s &#9744; %s</td>' % LY_DO_THIEU


def ten_noi_nhan(kho):
	"""Tên kho gọn để in: "Kho Cửa hàng A - TV" ra "Cửa hàng A". THUẦN."""
	ten = re.sub(r"\s+-\s+[A-Z]{1,5}$", "", str(kho or "").strip())
	return re.sub(r"^Kho\s+", "", ten)


def chu_noi_nhan(noi):
	"""[(kho, số)] thành "Cho A: 15, B: 5", số nhiều trước. Không có kho thì rỗng. THUẦN."""
	ds = sorted(((ten_noi_nhan(k), float(s or 0)) for k, s in noi or []), key=lambda x: (-x[1], x[0]))
	ds = ["%s: %s" % (k, so_vn(s)) for k, s in ds if k and s > 0]
	return "Cho " + ", ".join(ds) if ds else ""


SO_DONG_LENH, SO_DONG_LENH_TRONG = 16, 2


def chia_so_lenh(cac_mon):
	"""[{ma, ten, can, dvt, bep}] -> [(bếp, [món])] mỗi phần tử một tờ: mỗi bếp tờ riêng, chừa ít nhất
	SO_DONG_LENH_TRONG dòng ghi thêm, món chưa khai bếp ở tờ cuối. THUẦN."""
	gom, moi_to = {}, SO_DONG_LENH - SO_DONG_LENH_TRONG
	for m in cac_mon:
		gom.setdefault(m.get("bep") or CHUA_KHAI_BEP, []).append(m)
	ra = []
	for bep in sorted(gom, key=lambda b: (b == CHUA_KHAI_BEP, b)):
		ds = sorted(gom[bep], key=lambda x: (x["ten"].lower(), x["ma"]))
		ra += [(bep, ds[i:i + moi_to]) for i in range(0, len(ds), moi_to)]
	return ra


def co_o_giao(bep):
	"""Tờ của Bếp Pastry, và tờ món chưa khai bếp, có ba ô Giao. THUẦN."""
	return bep == CHUA_KHAI_BEP or "pastry" in bep.lower()


def html_so_lenh_ycsx(ngay, so_phieu, cac_mon, noi_cua=None):
	"""Sổ lệnh sản xuất có sẵn mã, tên, số, nơi nhận trên phiếu của mọi thành phẩm. Ngày làm và số đếm thật để
	bếp ghi: ngày nhận trên phiếu thường sau ngày làm. noi_cua: {kho: ô Giao}; kho không có ô thì in dưới tên món. THUẦN."""
	noi_cua = noi_cua or {}
	dau, than = html_tinh(MAU_SO_LENH).split("<body>", 1)
	a, b = than.index('<tr class="vd">'), than.index("</table>")
	dau_to, cuoi_to = than[:a], than[b:than.index(_GOI_IN)]
	o_bep = dau_to[dau_to.index("<div>Bếp:"):dau_to.index("<div>Người ghi:")]
	to = []
	for bep, ds in chia_so_lenh(cac_mon):
		dong, giao = "", co_o_giao(bep)
		for i in range(SO_DONG_LENH):
			m = ds[i] if i < len(ds) else {}
			dv = m.get("dvt") or "cái"
			o = lambda lop, so="": '<td class="%s">%s<span class="dvr">%s</span></td>' % (lop, so, e(dv))
			cho = dict.fromkeys(O_GIAO, 0) if giao else {}
			for kho, so in m.get("noi") or []:
				if noi_cua.get(kho) in cho:
					cho[noi_cua[kho]] += float(so or 0)
			noi = chu_noi_nhan([x for x in m.get("noi") or [] if noi_cua.get(x[0]) not in cho])
			# Nơi không xin món này thì ô xám, bếp vẫn ghi được khi giao thêm.
			o_giao = "".join(o("" if so > 0 or not m else "xam", '<span class="yc">cần %s</span>' % so_vn(so) if so > 0 else "") for so in cho.values())
			dong += '<tr><td class="stt">%d</td><td class="mm">%s</td><td class="tm">%s%s</td>%s%s%s%s%s<td></td></tr>' % (
				i + 1, e(m.get("ma") or ""), e(m.get("ten") or ""), "<small>%s</small>" % e(noi) if noi else "", o("", so_vn(m["can"]) if m else ""), o("vang"), o_giao, o(""), O_THIEU)
		t = dau_to if bep == CHUA_KHAI_BEP else dau_to.replace(o_bep, "<div>%s</div>" % e(bep if bep.lower().startswith("bếp") else "Bếp: " + bep), 1)
		t = t.replace("mỗi bếp một tờ mỗi ngày<br>", "mỗi bếp một tờ mỗi ngày<br><b>Bánh cần cho ngày %s, từ %d phiếu Yêu cầu sản xuất</b><br>" % (e(ngay), so_phieu), 1)
		t = t.replace("<div>Ngày:", "<div>Ngày làm:", 1).replace("Cần làm<small>số cái", "Yêu cầu<small>cho %s" % e(ngay[:5]), 1)
		if not giao:
			t = RE_GIAO.sub("", t)
		if bep == CHUA_KHAI_BEP:
			t = t.replace("<div>Người ghi:", "<div>Món chưa khai bếp phụ trách. Người ghi:", 1)
		to.append('<div class="to">%s%s%s</div>' % (t, dong, cuoi_to.replace("</body></html>", "")))
	dau = dau.replace("</style>", ".to { page-break-after:always; } .to:last-of-type { page-break-after:auto; } td.mm { font-family:\"DejaVu Sans Mono\",monospace; font-weight:700; font-size:9pt; } td.tm { font-size:9pt; line-height:1.1; } td.tm small { display:block; font-size:7.5pt; color:#4a5455; } td.xam { background:#e9ecec; } td:has(.yc) { position:relative; } .yc { position:absolute; left:3px; top:2px; font-size:7pt; color:#8a9394; line-height:1.1; }</style>", 1)
	return dau + "<body>" + "".join(to) + _GOI_IN + "</body></html>"


# ---------- Phiếu máy soạn từ Yêu cầu sản xuất (anh Việt 21/12/2026) ----------
# Chọn một ngày nhận, máy cộng món trên các phiếu Yêu cầu sản xuất, bung công
# thức mặc định ra bán thành phẩm cần cho ngày đó rồi soạn sẵn bốn tệp in.
# Bếp chưa ghi sản xuất bán thành phẩm nên chưa trừ được đồ còn trong tủ: chia
# hai tệp theo lượng cần so với một mẻ để bếp trưởng bỏ tờ không cần.
NGUONG_CHAC = 0.3
SAU_TOI_DA = 12
PHAN_YCSX = ("danh_sach", "chac", "nho", "trong", "so_lenh")


def bung_ycsx(mon, bom_cua):
	"""Bung món trên phiếu ra bán thành phẩm cần. THUẦN.

	mon: {mã món: số lượng theo đơn vị kho}. bom_cua: {mã: {"me": lượng một mẻ,
	"dong": [{"ma", "sl"}]}} của công thức mặc định đang dùng. Trả
	({mã BTP: {"can": lượng cần, "mon": [mã món dùng tới]}}, [mã món không có công thức]).
	Bán thành phẩm lồng nhau cộng dồn theo từng tầng; công thức tự gọi vòng thì
	dừng ở SAU_TOI_DA tầng.
	"""
	can, khong = {}, []
	hang = [(m, float(sl or 0), m, 0) for m, sl in mon.items() if float(sl or 0) > 0]
	while hang:
		ma, sl, goc, sau = hang.pop()
		b = bom_cua.get(ma)
		if not b:
			if sau == 0 and ma not in khong:
				khong.append(ma)
			continue
		if sau >= SAU_TOI_DA:
			continue
		if sau == 0 and la_ma_btp(ma):
			# Phiếu đặt thẳng một bán thành phẩm: chính nó cũng phải làm (Codex #919).
			x = can.setdefault(ma, {"can": 0.0, "mon": []})
			x["can"] += sl
			if ma not in x["mon"]:
				x["mon"].append(ma)
		me = float(b.get("me") or 0) or 1.0
		for d in b.get("dong") or []:
			m2 = d.get("ma") or ""
			# Ruột bánh còn mang mã NBTP cũng phải bung, không thì thiếu kem, cốt nằm trong nó.
			if not la_ma_btp(m2):
				continue
			luong = sl * float(d.get("sl") or 0) / me
			x = can.setdefault(m2, {"can": 0.0, "mon": []})
			x["can"] += luong
			if goc not in x["mon"]:
				x["mon"].append(goc)
			hang.append((m2, luong, goc, sau + 1))
	return can, sorted(khong)


def chia_ycsx(cac_btp):
	"""Chia BTP đã có "can", "me" thành (chắc phải làm, lượng nhỏ) theo NGUONG_CHAC. THUẦN."""
	chac, nho = [], []
	for b in cac_btp:
		me = float(b.get("me") or 0)
		(chac if me <= 0 or float(b.get("can") or 0) >= NGUONG_CHAC * me else nho).append(b)
	return chac, nho


def sap_ycsx(cac_btp):
	"""Xếp theo nhóm bếp rồi tên, như Danh mục bán thành phẩm. THUẦN."""
	thu = {k: i for i, (k, _) in enumerate(NHOM_BTP)}
	return sorted(cac_btp, key=lambda b: (thu.get(nhom_cua(b["ma"], b["ten"]), 99), ten_gon(b["ten"]).lower(), b["ma"]))


def _bang_ycsx(ds):
	ten_nhom = dict(NHOM_BTP)
	r, cu = [], None
	for b in ds:
		n = nhom_cua(b["ma"], b["ten"])
		if n != cu:
			cu = n
			r.append('<tr class="nh"><td colspan="6">%s</td></tr>' % e(ten_nhom.get(n, "Khác")))
		me = float(b.get("me") or 0)
		r.append('<tr><td>%s</td><td>%s</td><td class="s">%s</td><td class="s">%s</td><td class="o g"></td><td class="o"></td></tr>' % (
			e(b["ma"]), e(ten_gon(b["ten"])) + (" <small>(đã đủ 3 lần cân, không in phiếu)</small>" if b.get("du_can") else ""), so_vn(round(float(b["can"]))), so_vn(me) if me else ""))
	return "".join(r)


SO_DONG_TAY = 6
_DAU_YCSX = ('<tr><th>Mã</th><th>Bán thành phẩm</th><th>Cần cho ngày này (gram)</th><th>Một mẻ ra (gram)</th>'
	'<th class="o">Tồn trong tủ (gram)</th><th class="o">Làm hôm nay (✓)</th></tr>')


def so_luong_kho(stock_qty, qty, he_so):
	"""Lượng dòng công thức theo đơn vị kho (một mẻ BOM tính theo đơn vị kho). THUẦN.

	Ưu tiên stock_qty ERPNext đã quy; bản ghi cũ thiếu thì qty x hệ số quy đổi."""
	if stock_qty is not None and float(stock_qty or 0) > 0:
		return float(stock_qty)
	return float(qty or 0) * (float(he_so or 0) or 1.0)


def so_to_trong(so_mon):
	"""Số tờ phiếu cân mẻ trống máy soạn: một tờ mỗi món chưa có công thức, kẹp TOI_DA_MON.
	Màn báo và bản in cùng dùng số này. THUẦN."""
	return max(0, min(TOI_DA_MON, int(so_mon or 0)))


def html_can_me_trong(so_to):
	"""Phiếu cân mẻ trống, so_to tờ (một tờ cho mỗi món chưa có công thức). THUẦN."""
	so_to = max(1, min(TOI_DA_MON, int(so_to or 1)))
	dau, than = MAU_CAN_ME.split("<body>", 1)
	than = than.split("</body>", 1)[0]
	to = '<div style="page-break-after:always">%s</div>' % than
	return "%s<body>%s%s%s</body></html>" % (dau, to * (so_to - 1), than, _GOI_IN)


# Chọn tất cả ở màn In giấy cho bếp phải in được một lần: ngày thường khoảng 120 bán thành phẩm và 50 bánh
# (anh Việt 27/12/2026).
TOI_DA_CHON = 300


def html_can_me_chon(cac_btp, so_trong):
	"""Phiếu cân mẻ cho món bếp đã đánh dấu Làm hôm nay (mỗi món một tờ in sẵn công thức)
	kèm so_trong tờ trống, chung một lần in. THUẦN."""
	so_trong = max(0, min(TOI_DA_MON, int(so_trong or 0)))
	if not cac_btp:
		return html_can_me_trong(so_trong)
	ht = html_can_me_in_san(cac_btp, 1)
	if not so_trong:
		return ht
	# CSS của bản in sẵn đã gồm CSS phiếu trống (_css_can_me), chỉ cần ghép thân tờ trống.
	than = MAU_CAN_ME.split("<body>", 1)[1].split("</body>", 1)[0]
	trong = "".join('<div style="page-break-before:always">%s</div>' % than for _ in range(so_trong))
	return ht.replace(_GOI_IN, trong + _GOI_IN, 1)


def html_so_kho_ycsx(ngay, so_phieu, so_mon, chac, nho, khong_ten):
	"""Sổ kho bếp của ngày, phần 3 Đếm kho buổi sáng có sẵn bán thành phẩm cần theo Yêu cầu
	sản xuất với ô Tồn trong tủ và Làm hôm nay (anh Việt 22/12/2026: gộp tờ tồn vào Sổ kho,
	cùng là cân tủ đầu ngày). Giữ nguyên phần 1, 2 và 10 dòng món theo tin Zalo. THUẦN."""
	dau3 = '<h2>3. Đếm kho buổi sáng'
	a = MAU_SO_KHO.index(dau3)
	b = MAU_SO_KHO.index('<div class="ky">', a)
	cu = MAU_SO_KHO[a:b]
	zalo = cu[cu.index("<table>"):]
	p = ['<div style="page-break-before:always"></div>',
		'<h2>3. Đếm kho buổi sáng <span>(xong trước 11:00, chụp gửi kế toán ngay để in phiếu cân mẻ)</span></h2>',
		'<div class="ma">Bán thành phẩm cần cho ngày <b>%s</b>, tính từ %d phiếu Yêu cầu sản xuất (%d món) theo công thức '
		'mặc định. Cân đồ còn trong tủ ghi vào ô Tồn; món phải làm mẻ mới thì đánh dấu ô Làm hôm nay. Kế toán chỉ in '
		'phiếu cân mẻ cho món đã đánh dấu mà chưa đủ 3 lần cân.</div>' % (e(ngay), so_phieu, so_mon),
		'<div class="hang"><div>Giờ cân tủ:</div><div>Người cân:</div></div>']
	if chac:
		p.append('<h3>3a. Cần nhiều, từ %d%% một mẻ trở lên (%d món)</h3><table class="ton">%s%s</table>'
			% (int(NGUONG_CHAC * 100), len(chac), _DAU_YCSX, _bang_ycsx(chac)))
	if nho:
		p.append('<h3>3b. Lượng nhỏ, thường đủ đồ làm sẵn (%d món)</h3><table class="ton">%s%s</table>'
			% (len(nho), _DAU_YCSX, _bang_ycsx(nho)))
	if not (chac or nho):
		p.append('<div class="ma">Không có bán thành phẩm nào cần cân theo gram cho ngày này.</div>')
	if khong_ten:
		p.append('<h3>Món trên phiếu chưa có công thức trên hệ thống (%d món)</h3><div class="ma">Không tính được bán '
			'thành phẩm của các món này: ghi vào bảng dưới, kế toán in kèm Phiếu cân mẻ trống.</div><ul class="ma">%s</ul>'
			% (len(khong_ten), "".join("<li>%s</li>" % e(t) for t in khong_ten)))
	p.append('<h3>Món khác bếp làm hôm nay (ghi tay)</h3><table class="ton"><tr><th>Mã (nếu có)</th><th>Bán thành phẩm</th>'
		'<th class="o">Tồn trong tủ (gram)</th><th class="o">Làm hôm nay (✓)</th></tr>%s</table>'
		% ('<tr class="tay"><td></td><td></td><td class="o g"></td><td class="o"></td></tr>' * SO_DONG_TAY))
	p.append('<h3>Món đếm theo tin Zalo 07:30 (10 món)</h3>' + zalo)
	css = ("body{-webkit-print-color-adjust:exact;print-color-adjust:exact}h3{font-size:10.5pt;margin:8px 0 3px}.ton td{height:22px}.ton .s{text-align:right;white-space:nowrap}"
		".ton th{background:#eee;color:#1d2324}.ton td.o{width:15%;border:2.4px solid #1d2324}.ton .nh td{font-weight:bold;border-top:2px solid #1d2324}"
		".ton .tay td{height:26px}.ton tr{page-break-inside:avoid}" + _CSS_DEN_TRANG)
	ht = MAU_SO_KHO[:a] + "".join(p) + MAU_SO_KHO[b:]
	ht = ht.replace("<title>Sổ kho bếp</title>", "<title>Sổ kho bếp ngày %s</title>" % e(ngay), 1)
	ht = ht.replace("</style>", css + "</style>", 1)
	return ht.replace("</body>", _GOI_IN + "</body>", 1)
