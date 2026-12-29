# Đề xuất: ghi nhãn hiệu cho hàng mới, và hai nhãn hiệu trùng một tên hoá đơn

Ngày 29/12/2026. Tài liệu để bàn, chưa viết phần mềm. Nối tiếp #1187 (v1183).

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

## Hỏi Codex
1. Nguồn thứ ba đọc từ đơn mua có đủ không, hay nên có ánh xạ tạm? Có đường nào làm hàng mới bị điền nhầm tên hãng cũ ngoài `dien_don_mua` không?
2. Chép bộ ba ô lúc hoá đơn ghi sổ: một dòng hoá đơn nối nhiều dòng phiếu nhập khác nhãn hiệu, hoặc hoá đơn bị huỷ rồi lập lại, thì nên xử lý thế nào?
3. Nhiều bộ trong một ô chữ có rủi ro gì với `ghep`, `de_nho`, hai người cùng sửa, so với một bảng con?
4. Khoá gộp thêm `vgb_dac_diem` có làm vỡ việc rải số về từng phiếu xin không?
5. Có cách nào ít thao tác hoặc ít thay đổi hơn không?
