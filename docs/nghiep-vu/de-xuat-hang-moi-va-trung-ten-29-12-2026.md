# Đề xuất: ghi nhãn hiệu cho hàng mới, và hai nhãn hiệu trùng một tên hoá đơn

Ngày 29/12/2026. Codex rà đạt (#1205), anh Việt chọn "Làm cả hai", đã viết ở v1193. Nối tiếp #1187 (v1183).

## Vấn đề
#1187 nhớ Nhãn hiệu, Xuất xứ, Quy cách theo từng tên hàng trên hoá đơn của từng nhà cung cấp. Còn hai chỗ hở:

1. **Hàng mới.** Chưa có hoá đơn và chưa nối món thì chưa có tên trong danh sách. Thu mua không ghi được ba ô lúc đặt lần đầu.
2. **Trùng tên.** Nhà cung cấp ghi hai nhãn hiệu cùng một tên trên hoá đơn thì hệ thống chỉ nhớ một bộ ba ô.

## Hướng đề nghị

### 1. Hàng mới: ghi ngay lúc đặt, hệ thống nhớ từ đơn mua
**Thu mua bấm:** ở Gom yêu cầu mua, dưới món, bấm "Đổi" tên hàng (chỗ đang có), chọn dòng mới "Hàng chưa có trong danh sách", rồi điền Nhãn hiệu, Xuất xứ, Quy cách, giá trong đúng hộp "Sửa giá, nhãn hiệu" đang dùng. Hàng mới là của nhà cung cấp đang chọn ở nhóm. Đơn mua hàng, nút "Sửa", có cùng lựa chọn. Không có màn mới. Món chưa mua lần nào, chưa có tên hàng nào, thì ba ô hiện luôn trong hộp "Sửa giá".

**Hệ thống tự làm:**
- Dòng đơn mua để trống `vgb_hang_mua`, ghi `vgb_dac_diem`. Không tự đặt ra tên hoá đơn, vì tên đó dùng để khớp hoá đơn.
- `ten_hang_ncc.dien_don_mua` bỏ qua dòng đã có `vgb_dac_diem`. Không thì nó điền tên của hãng mua lần trước vào hàng mới.
- `lua_chon` có thêm nguồn thứ ba: dòng đơn mua đã xác nhận, chưa huỷ, có Nhãn hiệu, chưa có tên hoá đơn. Lần sau chọn lại được ngay, chưa cần hoá đơn.
- Hoá đơn về, dòng hoá đơn nối dòng phiếu nhập (`pr_detail`), phiếu nhập mang `vgb_dac_diem` chép từ đơn. Lúc ghi sổ hoá đơn thì chép bộ ba ô sang ánh xạ của tên thật. Lựa chọn tạm trùng nhãn hiệu và quy cách tự ẩn đi. Chỉ ghi ánh xạ đã có, không đổi món của ánh xạ, không đổi `modified`, không chặn ghi sổ khi hỏng.

### 2. Trùng tên: một tên hoá đơn giữ được nhiều bộ
**Thu mua bấm:** ở hộp "Sửa giá, nhãn hiệu", thêm nút "Thêm nhãn hiệu khác cùng tên này". Danh sách chọn hàng hiện mỗi nhãn hiệu một dòng.

**Hệ thống tự làm:**
- Ô `vgb_dac_diem` ở `MInvoice NCC Map` giữ nhiều bộ, cách nhau một dòng trống. Ô cũ có một bộ thì đọc như cũ, không cần bản vá dữ liệu.
- Lựa chọn, `tim`, phần mua ở Gom nhận diện bằng (nhà cung cấp, tên, nhãn hiệu) thay cho (nhà cung cấp, tên).
- Máy chọn sẵn bộ của đơn mua gần nhất. Giá cũng lấy từ đơn mua gần nhất của đúng bộ, vì hoá đơn không phân biệt được hai nhãn hiệu.
- `gop_dong_mua.gop` thêm `vgb_dac_diem` vào khoá, để hai nhãn hiệu cùng tên, cùng giá không bị gộp một dòng.
- Khớp hoá đơn: cùng mã, cùng tên thì `xep_dong_nhap` xếp theo giá gần nhất. Không chặn. Tồn kho và giá trị theo mã nên không đổi.

## Không làm
- Không thêm ô, không lập danh mục nhãn hiệu, không thêm màn, không đặt nhãn hiệu lên Món.
- Không tạo ánh xạ với tên tự đặt: ánh xạ là danh sách tên thật trên hoá đơn, tên giả làm nhiễu bước dò món.
- Không sửa đơn, phiếu nhập, hoá đơn đã có.

## Codex góp ý 29/12/2026, đã đối chiếu với mã và nhận cả hai

1. **Bộ ba ô phải sống độc lập với tên hoá đơn.** Hiện `dac_diem_hang.dong` trả rỗng khi dòng không có tên gốc, hook tính lại khi đổi đơn vị nên xoá mất, và `sua_don_mua.sua` bỏ qua ba ô khi tên rỗng. Khi viết mã:
   - `dong` có phần người ghi thì vẫn ra ba dòng dù tên gốc rỗng;
   - hook trên đơn nháp giữ phần người đã ghi của hàng mới khi đổi đơn vị, hệ số. Đổi món hoặc nhà cung cấp thì mới bỏ;
   - `sua` nhận ba ô khi tên rỗng, ghi lên dòng đơn; không gọi `nho` vì chưa có ánh xạ, nguồn nhớ là chính đơn mua.
   - Ca nghiệm thu: nhập hãng mới, lưu, đổi đơn vị, mở lại, ba ô còn nguyên.
2. **Gắn bộ đã chọn vào dòng trước khi gộp.** `gom_mua._lap_don` hiện chỉ chép tên hàng rồi gọi `gop`, hook điền ba ô chạy sau. Khi viết mã: bộ đã chọn đi suốt từ màn, qua bước chốt, vào `dong_po` trước `gop`.
   - Ca nghiệm thu: hai nhãn hiệu cùng tên, cùng giá từ hai phiếu xin ra đúng hai dòng, tổng phần của từng phiếu không đổi.

## Các điểm chốt thêm
- Một dòng hoá đơn chỉ có một `pr_detail`, bước nối tự chia dòng. Nhiều dòng cùng tên khác nhãn hiệu thì ánh xạ nhận thêm từng bộ, không ghi đè bộ đã có.
- Huỷ hoá đơn rồi lập lại: bộ đã chép vẫn đúng nên giữ, chép lại lần hai không sinh thêm.
- Hai người cùng sửa: `ghep` so trong đúng bộ mang nhãn hiệu lúc mở hộp. Hai người thêm hai bộ khác nhau thì giữ cả hai.
