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
- can_me_in_san: Phiếu cân mẻ in sẵn công thức đang dùng; mỗi mẻ BTP một tờ, máy ghi
  sản xuất BTP theo tờ này (Linh đề xuất, anh Việt duyệt 21/12/2026).
- xuat_event: Phiếu xuất làm event (mỗi event một tờ): món làm không có định
  lượng, nguyên liệu lấy ra để làm, phần dư trả kho. Máy nhập thành phiếu xuất
  gắn đúng event (anh Việt 21/12/2026: xuất cho event chưa ai nắm).

Tệp này THUẦN (không chạm Frappe). Phần đọc hệ thống ở giay_bep.py. Ca kiểm thu_giay_bep_929.py.
"""
import html as _html
import json
import re


LOAI_MAU = ("so_lenh", "so_kho", "danh_muc", "danh_muc_nvl", "can_me", "can_me_in_san", "xuat_event")
TOI_DA_MON = 30
TOI_DA_TO = 7

# Gọi in sau khi phông chữ nạp xong (cùng cách mẫu in QR tại bàn).
_GOI_IN = ('<script>window.onload=function(){var f=document.fonts&&document.fonts.ready;'
	'(f||Promise.resolve()).then(function(){setTimeout(function(){window.print()},400)})}</script>')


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
.nl td { border: 1.2px solid #1d2324; height: 29px; padding: 0 6px; font-size: 10pt; }
.nl td.stt { width: 7%; text-align: center; color: #4a5455; }
.nl .c1 { width: 45%; } .nl .c2 { width: 20%; } .nl .c3 { width: 28%; }
.vd td { color: #6b7576; font-style: italic; background: #fafafa; }
.ket td { border: 1.2px solid #1d2324; height: 38px; padding: 0 8px; font-size: 10.5pt; }
.ket td.n { width: 50%; } .ket td.v { width: 38%; }
.ket td.n small { display: block; font-size: 8.8pt; color: #4a5455; line-height: 1.25; }
.ket tr.chinh td { background: #fff6dc; font-weight: 700; }
.ket td.dv { width: 12%; text-align: center; color: #4a5455; }
.ky { display: flex; gap: 16px; margin-top: 9px; }
.ky div { flex: 1; border: 1.2px solid #1d2324; height: 66px; padding: 4px 8px; font-size: 9.5pt; color: #4a5455; }
.chan { margin-top: 6px; font-size: 8.8pt; color: #4a5455; line-height: 1.35; }
</style></head><body>
<div class="dau">
  <h1>PHIẾU CÂN MẺ SẢN XUẤT</h1>
  <div class="nho">The Vagabond Pâtisserie · Bếp điền mỗi mẻ<br>Chụp hoặc scan gửi quản lý cuối ngày</div>
</div>
<div class="luat">
  <b>Luật cân:</b> cột "Cân lấy ra" ghi số cân <b>lúc lấy ra</b>, kể cả phần sẽ cắt, gọt, bỏ đi. Ô vàng ghi số cân <b>phần dùng được</b> sau khi nướng, cắt rìa, gọt, ép bỏ xác.
  Ví dụ: lấy 1.000 g bột cốt, nướng xong cắt rìa còn 780 g dùng được thì ô vàng ghi 780. Dứa: cân nguyên trái lúc lấy ra.
</div>

<table class="thong">
  <tr><td class="n">Ngày</td><td style="width:32%">&nbsp;&nbsp;&nbsp;&nbsp;/&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;/ 20</td><td class="n">Bếp, điểm làm</td><td></td></tr>
  <tr><td class="n">Mã BTP làm</td><td style="font-size:8.5pt;color:#8a9394;vertical-align:bottom">ví dụ BTPB00138</td><td class="n">Tên BTP</td><td></td></tr>
  <tr><td colspan="4" style="height:22px;font-size:9pt;color:#4a5455">Tra mã ở tờ <b>Danh mục BTP</b> dán cạnh bàn. Món chưa có trong danh mục thì ghi "MỚI" vào ô mã và ghi rõ tên. Tên nguyên liệu chép đúng theo <b>Danh mục nguyên liệu</b>, không viết tắt.</td></tr>
  <tr><td class="n">Người làm</td><td></td><td class="n">Nhập kho nào</td><td></td></tr>
</table>

<h2>1. Nguyên liệu lấy ra <span>(mỗi thứ một dòng, cân bằng gram)</span></h2>
<table class="nl">
  <tr><th>#</th><th class="c1">Nguyên liệu hoặc BTP (BTP thì ghi cả mã)</th><th class="c2">Cân lấy ra (g)</th><th class="c3">Ghi chú (hàng thay thì ghi "thay ...")</th></tr>
  <tr class="vd"><td class="stt">VD</td><td>Dứa nguyên trái (cả vỏ, cuống)</td><td>1.500</td><td>2 trái</td></tr>
  <tr class="vd"><td class="stt">VD</td><td>Whipping Anchor</td><td>500</td><td>thay Elle &amp; Vire</td></tr>
  <tr><td class="stt">1</td><td></td><td></td><td></td></tr>
  <tr><td class="stt">2</td><td></td><td></td><td></td></tr>
  <tr><td class="stt">3</td><td></td><td></td><td></td></tr>
  <tr><td class="stt">4</td><td></td><td></td><td></td></tr>
  <tr><td class="stt">5</td><td></td><td></td><td></td></tr>
  <tr><td class="stt">6</td><td></td><td></td><td></td></tr>
  <tr><td class="stt">7</td><td></td><td></td><td></td></tr>
  <tr><td class="stt">8</td><td></td><td></td><td></td></tr>
  <tr><td class="stt">9</td><td></td><td></td><td></td></tr>
  <tr><td class="stt">10</td><td></td><td></td><td></td></tr>
  <tr><td class="stt">11</td><td></td><td></td><td></td></tr>
  </table>

<h2>2. Sau khi làm xong</h2>
<table class="ket">
  <tr><td class="n">Phần bỏ đi<small>rìa cắt, vỏ, cuống, mắt, xác ép, vụn, phần hỏng (cân nếu được)</small></td><td class="v"></td><td class="dv">g</td></tr>
  <tr class="chinh"><td class="n">Cân phần dùng được = MỘT MẺ RA ĐƯỢC<small style="font-weight:400">bắt buộc, cân sau cùng, đúng phần cất vào kho hoặc dùng tiếp</small></td><td class="v"></td><td class="dv">g</td></tr>
  <tr><td class="n">Ra được bao nhiêu cái, khuôn, tấm, hũ<small>ví dụ 6 tấm cốt, 12 vỏ tart, 3 hũ</small></td><td class="v"></td><td class="dv">cái</td></tr>
  <tr><td class="n">Cất vào kho nào<small>ví dụ Kho bếp bánh, Kho D1</small></td><td colspan="2"></td></tr>
  <tr><td class="n">Ghi chú<small>mẻ hỏng, làm khác công thức, máy hư...</small></td><td colspan="2"></td></tr>
</table>

<div class="ky">
  <div>Người làm ký</div>
  <div>Bếp trưởng kiểm (đã cân lại ô vàng)</div>
</div>
<div class="chan">Tự kiểm: tổng cột "Cân lấy ra" xấp xỉ bằng phần dùng được + phần bỏ đi + phần bay hơi khi nướng, nấu. Lệch nhiều thì cân lại. Mỗi món cân 3 lần (3 ngày làm) để lấy số trung bình.</div>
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
<div class="dau"><h1>SỔ LỆNH SẢN XUẤT TRONG NGÀY</h1><div class="nho">The Vagabond Pâtisserie · mỗi bếp một tờ mỗi ngày<br>Cuối ngày chụp hoặc scan gửi quản lý, máy lên lệnh và hoàn tất</div></div>
<div class="hang"><div>Ngày:&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;/&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;/ 20</div><div>Bếp: <span style="font-weight:400">☐ Pastry&nbsp;&nbsp;☐ Baker&nbsp;&nbsp;☐ Lab&nbsp;&nbsp;☐ D1</span></div><div>Người ghi:</div></div>
<div class="luat"><b>Chỉ ghi bánh thành phẩm, mỗi lần làm một món là một dòng.</b> Bánh ghi tên và size. Ô vàng ghi số <b>đếm thật</b> sau khi làm xong, không chép lại số định làm. <b>BTP không ghi ở đây:</b> mỗi mẻ BTP ghi một tờ Phiếu cân mẻ.</div>
<table>
<tr><th>#</th><th style="width:11%">Mã món<small>ghi nếu biết</small></th><th style="width:26%">Tên món<small>ghi cả size</small></th><th style="width:9%">Định làm<small>số cái</small></th><th class="vang" style="width:12%">SỐ THÀNH PHẨM<small>đếm được (cái, hộp)</small></th><th style="width:9%">Hỏng, bỏ<small>cái</small></th><th style="width:12%">Nhập kho nào</th><th>Ghi chú<small>thay nguyên liệu, làm khác công thức</small></th></tr>
<tr class="vd"><td class="stt">VD</td><td></td><td>Meraki size 16</td><td>4 cái</td><td class="vang">4</td><td>0</td><td>Thành phẩm D1</td><td>Whipping Anchor thay Elle &amp; Vire</td></tr>
<tr><td class="stt">1</td><td></td><td></td><td></td><td class="vang"></td><td></td><td></td><td></td></tr><tr><td class="stt">2</td><td></td><td></td><td></td><td class="vang"></td><td></td><td></td><td></td></tr><tr><td class="stt">3</td><td></td><td></td><td></td><td class="vang"></td><td></td><td></td><td></td></tr><tr><td class="stt">4</td><td></td><td></td><td></td><td class="vang"></td><td></td><td></td><td></td></tr><tr><td class="stt">5</td><td></td><td></td><td></td><td class="vang"></td><td></td><td></td><td></td></tr><tr><td class="stt">6</td><td></td><td></td><td></td><td class="vang"></td><td></td><td></td><td></td></tr><tr><td class="stt">7</td><td></td><td></td><td></td><td class="vang"></td><td></td><td></td><td></td></tr><tr><td class="stt">8</td><td></td><td></td><td></td><td class="vang"></td><td></td><td></td><td></td></tr><tr><td class="stt">9</td><td></td><td></td><td></td><td class="vang"></td><td></td><td></td><td></td></tr><tr><td class="stt">10</td><td></td><td></td><td></td><td class="vang"></td><td></td><td></td><td></td></tr><tr><td class="stt">11</td><td></td><td></td><td></td><td class="vang"></td><td></td><td></td><td></td></tr><tr><td class="stt">12</td><td></td><td></td><td></td><td class="vang"></td><td></td><td></td><td></td></tr><tr><td class="stt">13</td><td></td><td></td><td></td><td class="vang"></td><td></td><td></td><td></td></tr><tr><td class="stt">14</td><td></td><td></td><td></td><td class="vang"></td><td></td><td></td><td></td></tr>
</table>
<div class="ky"><div>Người ghi ký</div><div>Bếp trưởng kiểm (đã xem lại ô vàng)</div></div>
</body></html>'''

MAU_SO_KHO = r'''<!DOCTYPE html><html lang="vi"><head><meta charset="utf-8"><title>Sổ kho bếp</title><style>
@page { size: A4; margin: 9mm 10mm; }
* { box-sizing:border-box; }
body { font-family:"Be Vietnam Pro","Noto Sans",Arial,sans-serif; color:#1d2324; margin:0; font-size:10pt; }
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
<div class="dau"><h1>SỔ KHO BẾP TRONG NGÀY</h1><div class="nho">The Vagabond Pâtisserie · mỗi bếp một tờ mỗi ngày<br>Cuối ngày chụp gửi quản lý cùng Sổ lệnh sản xuất</div></div>
<div class="hang"><div>Ngày:&nbsp;&nbsp;&nbsp;&nbsp;/&nbsp;&nbsp;&nbsp;&nbsp;/ 20</div><div>Bếp: <span style="font-weight:400">☐ Pastry ☐ Baker ☐ Lab ☐ D1</span></div><div>Người ghi:</div></div>

<h2>1. Hàng huỷ <span>(hỏng, hết hạn, lỗi, rơi vỡ)</span></h2>
<table class="bang"><tr><th>Số</th><th>Lý do huỷ</th><th>Ví dụ</th><th>Số</th><th>Lý do huỷ</th><th>Ví dụ</th></tr>
<tr><td class="s">1</td><td>Hỏng, vỡ khi làm</td><td>cốt nứt, kem tách, rơi khay</td><td class="s">4</td><td>Bánh trưng bày hết ngày</td><td>bánh tủ quầy không bán hết</td></tr>
<tr><td class="s">2</td><td>Hết hạn sử dụng</td><td>kem quá hạn, sữa mở quá 3 ngày</td><td class="s">5</td><td>Mất, chưa rõ vì sao</td><td>đếm thiếu mà không biết lý do</td></tr>
<tr><td class="s">3</td><td>Không đạt chất lượng</td><td>màu, vị, độ nở không đạt</td><td class="s">6</td><td>Khác</td><td>ghi rõ ở cột Ghi chú</td></tr></table>
<div class="ma"><b>Bắt buộc chụp ảnh</b> hàng trước khi bỏ, gửi kèm tờ này. Ghi chú ghi "ảnh số mấy".</div>
<table><tr><th>#</th><th style="width:40%">Tên hàng (BTP ghi cả mã)</th><th style="width:14%">Số lượng</th><th style="width:9%">Đơn vị</th><th style="width:9%">Lý do (số)</th><th>Ghi chú</th></tr>
<tr class="vd"><td class="stt">VD</td><td>Whipping Elle &amp; Vire</td><td>1</td><td>hộp</td><td>2</td><td>ảnh số 1</td></tr>
<tr><td class="stt">1</td><td></td><td></td><td></td><td></td><td></td></tr><tr><td class="stt">2</td><td></td><td></td><td></td><td></td><td></td></tr><tr><td class="stt">3</td><td></td><td></td><td></td><td></td><td></td></tr><tr><td class="stt">4</td><td></td><td></td><td></td><td></td><td></td></tr><tr><td class="stt">5</td><td></td><td></td><td></td><td></td><td></td></tr><tr><td class="stt">6</td><td></td><td></td><td></td><td></td><td></td></tr></table>

<h2>2. Dùng nội bộ <span>(hàng ra khỏi kho mà tiệm vẫn dùng)</span></h2>
<table class="bang"><tr><th>Số</th><th>Mục đích</th><th>Ví dụ</th><th>Số</th><th>Mục đích</th><th>Ví dụ</th></tr>
<tr><td class="s">1</td><td>Marketing chụp ảnh, quay phim</td><td>bánh chụp bài đăng Noel</td><td class="s">4</td><td>Bữa ăn nhân viên</td><td>bánh, đồ ăn cho nhân viên dùng trong ca</td></tr>
<tr><td class="s">2</td><td>Mẫu thử, nghiên cứu công thức</td><td>làm thử món mới, nếm thử</td><td class="s">5</td><td>Đào tạo</td><td>nhân viên mới tập làm</td></tr>
<tr><td class="s">3</td><td>Mời khách, tặng đối tác</td><td>bánh tặng khách sỉ, đối tác</td><td class="s">6</td><td>Khác</td><td>ghi rõ ở cột Ai lấy, ghi chú</td></tr></table>
<table><tr><th>#</th><th style="width:40%">Tên hàng (BTP ghi cả mã)</th><th style="width:14%">Số lượng</th><th style="width:9%">Đơn vị</th><th style="width:9%">Mục đích (số)</th><th>Ai lấy, ghi chú</th></tr>
<tr class="vd"><td class="stt">VD</td><td>Meraki size 16</td><td>1</td><td>cái</td><td>1</td><td>Marketing chụp Noel</td></tr>
<tr><td class="stt">1</td><td></td><td></td><td></td><td></td><td></td></tr><tr><td class="stt">2</td><td></td><td></td><td></td><td></td><td></td></tr><tr><td class="stt">3</td><td></td><td></td><td></td><td></td><td></td></tr><tr><td class="stt">4</td><td></td><td></td><td></td><td></td><td></td></tr><tr><td class="stt">5</td><td></td><td></td><td></td><td></td><td></td></tr></table>

<h2>3. Đếm kho buổi sáng <span>(10 món trong tin Zalo 07:30, xong trước 11:00)</span></h2>
<table><tr><th>#</th><th style="width:44%">Tên món theo tin Zalo</th><th style="width:16%">Đếm hoặc cân được</th><th style="width:10%">Đơn vị</th><th>Ghi chú (hàng hỏng, để sai kho)</th></tr>
<tr><td class="stt">1</td><td></td><td></td><td></td><td></td></tr><tr><td class="stt">2</td><td></td><td></td><td></td><td></td></tr><tr><td class="stt">3</td><td></td><td></td><td></td><td></td></tr><tr><td class="stt">4</td><td></td><td></td><td></td><td></td></tr><tr><td class="stt">5</td><td></td><td></td><td></td><td></td></tr><tr><td class="stt">6</td><td></td><td></td><td></td><td></td></tr><tr><td class="stt">7</td><td></td><td></td><td></td><td></td></tr><tr><td class="stt">8</td><td></td><td></td><td></td><td></td></tr><tr><td class="stt">9</td><td></td><td></td><td></td><td></td></tr><tr><td class="stt">10</td><td></td><td></td><td></td><td></td></tr></table>

<div class="ky"><div>Người ghi ký</div><div>Bếp trưởng kiểm</div></div>
</body></html>'''

MAU_XUAT_EVENT = r'''<!DOCTYPE html><html lang="vi"><head><meta charset="utf-8"><title>Phiếu xuất làm event</title><style>
@page { size: A4; margin: 9mm 10mm; }
* { box-sizing:border-box; }
body { font-family:"Be Vietnam Pro","Noto Sans",Arial,sans-serif; color:#1d2324; margin:0; font-size:10pt; }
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
<div class="dau"><h1>PHIẾU XUẤT LÀM EVENT</h1><div class="nho">The Vagabond Pâtisserie · mỗi event một tờ<br>Xong event chụp gửi quản lý, máy ghi xuất kho theo đúng event</div></div>
<div class="hang o2"><div>Tên event, khách:</div><div style="flex:.55">Ngày tổ chức:&nbsp;&nbsp;&nbsp;&nbsp;/&nbsp;&nbsp;&nbsp;&nbsp;/ 20</div></div>
<div class="hang"><div>Mã đơn event (nếu Sales báo):</div><div>Bếp: <span style="font-weight:400">&#9744; Pastry &#9744; Baker &#9744; Lab &#9744; D1</span></div><div>Người ghi:</div></div>

<h2>1. Món làm cho event <span>(món có mã thì ghi mã, món làm riêng không công thức thì chỉ ghi tên)</span></h2>
<table><tr><th>#</th><th style="width:46%">Tên món (có mã thì ghi cả mã)</th><th style="width:14%">Số lượng</th><th style="width:10%">Đơn vị</th><th>Ghi chú</th></tr>
<tr class="vd"><td class="stt">VD</td><td>Mini tart chanh (làm riêng cho event)</td><td>120</td><td>cái</td><td>không có công thức</td></tr>
<tr><td class="stt">1</td><td></td><td></td><td></td><td></td></tr><tr><td class="stt">2</td><td></td><td></td><td></td><td></td></tr><tr><td class="stt">3</td><td></td><td></td><td></td><td></td></tr><tr><td class="stt">4</td><td></td><td></td><td></td><td></td></tr><tr><td class="stt">5</td><td></td><td></td><td></td><td></td></tr><tr><td class="stt">6</td><td></td><td></td><td></td><td></td></tr><tr><td class="stt">7</td><td></td><td></td><td></td><td></td></tr></table>

<h2>2. Nguyên liệu lấy ra để làm <span>(cân lúc LẤY RA khỏi kho; BTP ghi cả mã)</span></h2>
<div class="ma">Món có công thức trên máy thì <b>không cần</b> ghi nguyên liệu của món đó, máy tự tính theo số lượng ở phần 1. Chỉ ghi nguyên liệu cho món làm riêng và đồ lấy thêm (trang trí, bao bì riêng).</div>
<table><tr><th>#</th><th style="width:40%">Tên nguyên liệu (BTP ghi cả mã)</th><th style="width:14%">Số lượng</th><th style="width:9%">Đơn vị</th><th style="width:13%">Lấy từ kho</th><th>Ghi chú (hàng thay ghi "thay ...")</th></tr>
<tr class="vd"><td class="stt">VD</td><td>Bơ lạt</td><td>1500</td><td>gram</td><td>Pastry</td><td></td></tr>
<tr><td class="stt">1</td><td></td><td></td><td></td><td></td><td></td></tr><tr><td class="stt">2</td><td></td><td></td><td></td><td></td><td></td></tr><tr><td class="stt">3</td><td></td><td></td><td></td><td></td><td></td></tr><tr><td class="stt">4</td><td></td><td></td><td></td><td></td><td></td></tr><tr><td class="stt">5</td><td></td><td></td><td></td><td></td><td></td></tr><tr><td class="stt">6</td><td></td><td></td><td></td><td></td><td></td></tr><tr><td class="stt">7</td><td></td><td></td><td></td><td></td><td></td></tr><tr><td class="stt">8</td><td></td><td></td><td></td><td></td><td></td></tr><tr><td class="stt">9</td><td></td><td></td><td></td><td></td><td></td></tr><tr><td class="stt">10</td><td></td><td></td><td></td><td></td><td></td></tr><tr><td class="stt">11</td><td></td><td></td><td></td><td></td><td></td></tr><tr><td class="stt">12</td><td></td><td></td><td></td><td></td><td></td></tr></table>

<h2>3. Dư trả lại kho <span>(lấy ra mà không dùng hết)</span></h2>
<table><tr><th>#</th><th style="width:40%">Tên nguyên liệu, món</th><th style="width:14%">Số lượng</th><th style="width:9%">Đơn vị</th><th style="width:13%">Trả về kho</th><th>Ghi chú</th></tr>
<tr><td class="stt">1</td><td></td><td></td><td></td><td></td><td></td></tr><tr><td class="stt">2</td><td></td><td></td><td></td><td></td><td></td></tr><tr><td class="stt">3</td><td></td><td></td><td></td><td></td><td></td></tr><tr><td class="stt">4</td><td></td><td></td><td></td><td></td><td></td></tr></table>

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
	("D", r"dough|\bmen\b|poolish|yudane|laomian"),
	("G", r"crunchy|crumble|tuile|feuil|feulletine|cracquelin|craquelin"),
	("N", r"^nhân|\bnhân\b|xốt|sốt|mayonnaise|patechaud|lớp mặt"),
	("C", r"^cốt|\bcốt\b|sponge|biscuit|bisscuit|castella|katsutera|dacquoise|daquoise|lady finger|choux"
		r"|medovik|sable|naked|cheesecake|cheescake|cheese tart|flan|dango|crepe batter|cookie|biscotti"),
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
	bánh khuôn: lắp ráp cả bánh, không cân mẻ) và mã quy đổi trứng (tên có mã
	nguyên liệu NVLT, chỉ để quy trứng ra gram).
	"""
	if ngung or dvt != "Gram":
		return False
	if not re.match(r"^BTP[BN]\d{5}$", ma or ""):
		return False
	return not re.search(r"NVLT\d{5}", ten or "")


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
"""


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
		'<div class="dau"><h1>DANH MỤC BÁN THÀNH PHẨM (BTP)</h1><div class="nho">The Vagabond Pâtisserie · dán cạnh bàn cân'
		'<br>%d BTP đang có công thức trên hệ thống, in ngày %s</div></div>'
		'<div class="luat">Làm BTP nào thì chép <b>mã</b> (chữ đậm, ví dụ <b>BTPB00100</b>) vào ô mã trên Phiếu cân mẻ '
		'(mỗi mẻ một tờ). Không thấy món trong danh mục: ghi "MỚI" và tên món, quản lý sẽ tạo mã. '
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
		'<div class="dau"><h1>DANH MỤC NGUYÊN LIỆU</h1><div class="nho">The Vagabond Pâtisserie · dán cạnh bàn cân'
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
.them td { height: 27px; }
"""


def ten_nguyen_lieu(ten):
	"""Tên nguyên liệu gọn để in: bỏ quy cách sau dấu phẩy đầu. THUẦN."""
	return ten_gon((ten or "").split(",")[0])


def ten_dong_in(cac_dong):
	"""Tên in cho từng dòng công thức: tên gọn, nhưng hai dòng trùng tên gọn (chỉ khác hãng,
	quy cách sau dấu phẩy) thì in tên đủ để bếp và người nhập ảnh phân biệt. THUẦN."""
	gon = [ten_nguyen_lieu(d.get("ten")) for d in cac_dong]
	dem = {}
	for t in gon:
		dem[t.lower()] = dem.get(t.lower(), 0) + 1
	return [t if dem[t.lower()] == 1 else ten_gon(d.get("ten")) for t, d in zip(gon, cac_dong)]


def _trang_in_san(btp):
	dong = ""
	cac_dong = btp.get("dong") or []
	for i, (d, ten) in enumerate(zip(cac_dong, ten_dong_in(cac_dong)), 1):
		ma = d.get("ma") or ""
		phu = ' <small>(mã %s)</small>' % e(ma) if ma.startswith("BTP") else ""
		dvt = d.get("dvt") or "Gram"
		cu = so_vn(d.get("sl")) + ("" if dvt == "Gram" else " " + e(dvt.lower()))
		# Ghi chú của dòng công thức (BOM Item custom_note, vd "chỉ lấy lòng trắng") in sẵn, chữ nhỏ.
		note = (d.get("note") or "").strip()
		o_note = '<small class="note">%s</small>' % e(note) if note else ""
		dong += ('<tr><td class="stt">%d</td><td class="ten">%s%s</td><td class="cu">%s</td>'
			'<td class="moi"></td><td>%s</td></tr>') % (i, e(ten), phu, cu, o_note)
	them = "".join('<tr class="them"><td class="stt">+</td><td></td><td class="cu"></td><td class="moi"></td><td></td></tr>'
		for _ in range(3))
	return """<div class="trang">
<div class="dau"><h1>CÂN MẺ: %(ten)s</h1><span class="mato">%(ma)s</span></div>
<div class="luat"><b>Mỗi mẻ BTP làm là một tờ</b>, máy lấy tờ này ghi sản xuất (không ghi BTP ở Sổ lệnh sản xuất). <b>Luật cân:</b> cột "Cân lấy ra thật" ghi số cân <b>lúc lấy ra</b>, kể cả phần sẽ cắt, gọt, bỏ đi. Làm đúng như công thức thì vẫn cân và ghi lại số thật, không để trống. Ô vàng cuối trang ghi số cân <b>phần dùng được</b> sau khi làm xong.</div>
<table class="thong">
  <tr><td class="n">Ngày</td><td style="width:32%%">&nbsp;&nbsp;&nbsp;&nbsp;/&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;/ 20</td><td class="n">Người làm</td><td></td></tr>
  <tr><td class="n">Bếp</td><td>&#9744; Pastry &#9744; Baker &#9744; Lab &#9744; D1</td><td class="n">Làm mấy mẻ</td><td></td></tr>
  <tr><td class="n">Nhập kho nào</td><td colspan="3"></td></tr>
</table>
<h2>1. Nguyên liệu lấy ra <span>(cột xám là số công thức đang ghi trên hệ thống, mỗi mẻ)</span></h2>
<table class="nl">
<tr><th>#</th><th>Nguyên liệu</th><th>Công thức đang ghi (g)</th><th>Cân lấy ra thật (g)</th><th>Ghi chú (hàng thay thì ghi "thay ...")</th></tr>
%(dong)s
<tr><td colspan="5" style="height:20px;font-size:9pt;color:#4a5455;background:#fafafa">Nguyên liệu dùng thêm ngoài công thức ghi vào các dòng dấu +, chép đúng tên theo Danh mục nguyên liệu, không viết tắt</td></tr>
%(them)s
</table>
<h2>2. Sau khi làm xong</h2>
<table class="ket">
  <tr><td class="n">Phần bỏ đi<small>rìa cắt, vỏ, xác ép, vụn, phần hỏng (cân nếu được)</small></td><td class="v"></td><td class="dv">g</td></tr>
  <tr class="chinh"><td class="n">Cân phần dùng được = MỘT MẺ RA ĐƯỢC<small style="font-weight:400">bắt buộc, cân sau cùng, đúng phần cất vào kho hoặc dùng tiếp</small></td><td class="v"></td><td class="dv">g</td></tr>
  <tr><td class="n">Ra được bao nhiêu cái, tấm, hũ</td><td class="v"></td><td class="dv">cái</td></tr>
  <tr><td class="n">Ghi chú<small>mẻ hỏng, làm khác công thức...</small></td><td colspan="2"></td></tr>
</table>
<div class="ky"><div>Người làm ký</div><div>Bếp trưởng kiểm (đã cân lại ô vàng)</div></div>
</div>""" % {"ten": e(ten_gon(btp.get("ten"))), "ma": e(btp.get("ma")), "dong": dong, "them": them}


def html_can_me_in_san(cac_btp, so_to):
	"""Mỗi bán thành phẩm in so_to tờ giống nhau (mỗi mẻ một tờ). THUẦN."""
	so_to = max(1, min(TOI_DA_TO, int(so_to or 1)))
	than = "".join(_trang_in_san(b) for b in cac_btp for _ in range(so_to))
	return ('<!DOCTYPE html><html lang="vi"><head><meta charset="utf-8"><title>Phiếu cân mẻ in sẵn công thức</title>'
		'<style>%s</style></head><body>%s%s</body></html>') % (_css_can_me(), than, _GOI_IN)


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
