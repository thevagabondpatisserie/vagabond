# Đề xuất: nguyên tắc tạo mã hàng, so với các phần mềm lớn

Ngày 23/12/2026. Tài liệu bàn hướng, chưa phải luật và chưa có mã nguồn. Đi cùng [một mã, nhiều hãng](de-xuat-mot-ma-nhieu-hang-23-12-2026.md).

## 1. Các phần mềm lớn làm thế nào
| Việc | Phần mềm lớn | Nguồn |
|---|---|---|
| Hãng sản xuất | SAP giữ tồn theo mã của mình; mã hãng ghi trên đơn mua, có danh sách hãng được duyệt | [SAP, mã hãng](https://help.sap.com/saphelp_46c/helpdata/en/75/ee15c655c811d189900000e8322d00/content.htm) |
| Nhiều hãng một mã | Oracle gắn nhiều mã hãng vào cùng một mã hàng | [Oracle Inventory](https://docs.oracle.com/cd/E26401_01/doc.122/e48820/T291651T298833.htm) |
| Tên theo nhà cung cấp | Odoo và Microsoft giữ tên, mã của từng nhà cung cấp dưới một sản phẩm; Odoo tự thêm nhà cung cấp và giá ở lần mua đầu | [Odoo](https://www.odoo.com/documentation/user/13.0/purchase/purchases/master/suppliers.html), [Microsoft](https://learn.microsoft.com/en-us/dynamics365/supply-chain/pim/product-identifiers) |
| Số mã | Microsoft khuyên ngắn, tốt nhất dưới 10 ký tự, tối đa 5 ký tự mang nghĩa phân loại; không đổi mã khi đã có chứng từ | [Microsoft](https://learn.microsoft.com/en-us/dynamics365/supply-chain/pim/product-identifiers) |
| Vòng đời | Microsoft và SAP có nhiều trạng thái, mỗi trạng thái cho, cảnh báo hoặc chặn từng việc (mua, bán, công thức, sản xuất); Microsoft có lượt quét tìm mã lỗi thời | [Microsoft](https://learn.microsoft.com/en-us/dynamics365/supply-chain/pim/product-lifecycle), [SAP](https://help.sap.com/saphelp_46c/helpdata/en/ff/515dd249d811d182b80000e829fbfe/content.htm) |
| Đơn vị gốc | Oracle chỉ cho đổi trước khi có giao dịch | [Oracle](https://docs.oracle.com/cd/E26401_01/doc.122/e48820/T291651T298833.htm) |
| Ô bắt buộc | Oracle dùng khuôn theo loại hàng, chọn khuôn là điền sẵn | [Oracle](https://docs.oracle.com/cd/E26401_01/doc.122/e48820/T291651T298833.htm) |

Trang SAP và Odoo ở trên là bản tài liệu cũ, dùng để đọc nguyên tắc, không dùng làm căn cứ tính năng bản mới.

## 2. Mình đang có (đọc mã trên main `a42ed862`)
- Mã ngắn, tiền tố nhóm cộng 5 số: hợp khuyến nghị, giữ nguyên.
- Màn Danh mục sản phẩm (`danh_muc.mo_ma`): máy cấp mã, chặn tên trùng y hệt, tên gần giống chỉ hiện để xem.
- Quy cách hàng mua không nằm trong tên: `danh_muc._ten_day_du` đã theo.
- Chỗ lệch:
  1. Hai bộ cấp mã. `danh_muc._ma_moi` đếm bằng `tabSeries`, lấy tiền tố hay gặp nhất của nhóm. `de_xuat_cong_thuc._tao_ma` lấy mã lớn nhất, tiền tố đọc ở `custom_ma_master`. Hai bên khoá khác nhau, có thể ra hai tiền tố cho một nhóm.
  2. Tạo mã thẳng trên Desk không qua phép tìm trùng.
  3. Mã chỉ có hai trạng thái dùng và tắt. Không có "dùng nốt tồn, ngừng mua, không đưa vào công thức mới".
  4. Tên không có khuôn: hãng, quy cách, đặc tính nằm lẫn trong tên.

## 3. Nguyên tắc đề xuất
| # | Nguyên tắc | Đổi gì |
|---|---|---|
| 1 | **Khi nào mở mã mới.** Đổi sang hàng kia mà không phải sửa công thức, không đổi nhãn dị ứng, không đổi cách bảo quản thì dùng chung mã. Khác một trong ba thì mã riêng | câu hỏi ở màn tạo mã |
| 2 | **Những thứ không đẻ ra mã mới:** hãng, nhà cung cấp, quy cách đóng gói của nhà cung cấp, giá, khách sỉ hay lẻ, điểm bán. Riêng hàng BÁN RA thì cỡ và trọng lượng vẫn là mã riêng (bánh 110 gram khác bánh 150 gram, `danh_muc._ten_day_du`), vì đổi sản phẩm và lượng tiêu hao | hãng và quy cách ghi theo tên hàng nhà cung cấp; giá theo bảng giá |
| 3 | **Tên theo khuôn:** loại hàng + đặc tính quyết định (độ béo, phần trăm cacao, loại quả). Không hãng, không quy cách với hàng mua vào | máy ghép từ các ô, cảnh báo khi tên có hãng |
| 4 | **Một cửa cấp mã.** Mọi đường tạo mã dùng chung một bộ đếm, một tiền tố khai ở nhóm, một phép tìm trùng, kể cả tạo trên Desk. Ngoại lệ là mã hệ thống cố định, xem dưới bảng | gộp hai bộ cấp mã |
| 5 | **Gần giống cũng phải trả lời.** Có mã gần giống thì người tạo chọn dùng mã cũ hoặc ghi vì sao khác | nâng phép tìm trùng đang có |
| 6 | **Vòng đời bốn bước:** Thử nghiệm, Đang dùng, Ngừng mua (dùng nốt tồn), Ngừng hẳn. Mỗi bước tự chặn đúng việc | thêm một ô trạng thái |
| 7 | **Đơn vị kho chọn một lần theo loại hàng,** không đổi khi đã có chứng từ. Hộp, thùng là quy đổi | khoá ô, điền sẵn |
| 8 | **Khuôn theo loại hàng:** chọn nguyên liệu, bán thành phẩm, thành phẩm hay dịch vụ là đủ ô bắt buộc | mở rộng bốn loại đang có |
| 9 | **Mã thay thế chỉ dành cho hàng thật sự khác mã,** có tỉ lệ và chiều thay | dọn các cặp giữa các hãng sau khi gom |
| 10 | **Rà định kỳ mỗi quý:** mã không nhập, xuất, bán và không nằm trong công thức trong 12 tháng được liệt kê để Kế toán ngừng. Máy không tự tắt | một danh sách ở màn Danh mục |
| 11 | **Mã hàng khác số tem.** Mã hàng chỉ loại máy, dùng để mua. Số tem (TB-00001) chỉ từng chiếc, dùng để sửa và bảo hành. Mỗi số tem phải trỏ về một mã hàng | nối sổ thiết bị với danh mục, mục 3b |

Ngoại lệ của nguyên tắc 4, mã hệ thống cố định: `ban_hang._item_phi_giao` (phí giao hàng) và `tai_san._bao_dam_item` (`TSCD-<nhóm>`) tìm lại bản ghi bằng đúng mã cố định nên không lấy số mới. Phép kiểm trùng của chúng là "mã đã có thì dùng lại". Hai mã này khai trong một danh sách ngoại lệ có ca kiểm; đường tạo mã thứ ba xuất hiện ngoài danh sách thì ca đỏ. Riêng `TSCD-<nhóm>` chỉ để ghi sổ tài sản, không dùng làm mã hàng để mua máy (mục 3b).

## 3b. Thiết bị (anh Việt nêu 23/12/2026)
Đang thiếu: `Vagabond Thiet Bi` có hãng, model, số seri và ô nối Tài sản kế toán (Asset), nhưng không có mã hàng, đơn mua hay nhà cung cấp đã bán. Muốn mua lại đúng máy phải tự tìm. `tai_san._bao_dam_item` lại dùng một mã hàng cho cả nhóm tài sản, nên mã đó cũng không chỉ ra được loại máy.

Đề xuất:
1. Thêm ô Mã hàng (Item) và Đơn mua hoặc Phiếu nhập vào sổ thiết bị; giữ mã TB làm số tem.
2. Mã hàng theo loại và công suất; hãng, model theo tên hàng nhà cung cấp.
3. Nút Mua lại trên chi tiết máy lập yêu cầu mua, điền sẵn mã hàng, hãng, model, nhà cung cấp và giá lần trước.
4. Nhận máy mới thì sinh nháp dòng thiết bị theo số lượng nhận, Kho chụp tem bổ sung.

Chờ anh Việt chọn phạm vi. Làm thành PR riêng sau phần một mã nhiều hãng.

## 4. Thứ tự đề nghị
1. Một mã nhiều hãng (đang làm).
2. Nguyên tắc 1 tới 5: chặn mã trùng mới sinh ra ngay ở cửa tạo.
3. Nguyên tắc 6 và 10: ngừng mã cũ an toàn, cần cho đợt gom mã.
4. Nguyên tắc 7 và 8.

## 5. Câu hỏi cho bên rà
1. Nguyên tắc nào không hợp một tiệm bánh cỡ này, nên bỏ hoặc làm nhẹ hơn?
2. Nguyên tắc 1 có ca nào gom sai: whipping có và không có đường, bơ lạt và bơ tách lớp, chocolate cùng phần trăm nhưng khác độ chảy?
3. Nguyên tắc 6: thêm một ô trạng thái hay dùng các ô có sẵn của ERPNext (`disabled`, `end_of_life`, `is_purchase_item`)? Chỗ nào trong mã đọc `disabled` cần đổi theo?
4. Đơn vị kho đang có cả gram và ml. Mã chung whipping nên giữ ml như công thức hiện tại hay chuyển gram trước khi có tồn?
5. Còn đường tạo mã nào ngoài hai đường ở mục 2?
6. Mục 3b: mã hàng thiết bị nên là tài sản cố định (`is_fixed_asset`), công cụ dụng cụ hay hàng không theo dõi tồn, để nhận hàng không ghi sổ sai hoặc sinh Asset hai lần với `tai_san.khai`?
7. Thiếu nguyên tắc nào mà phần mềm lớn coi là bắt buộc?
