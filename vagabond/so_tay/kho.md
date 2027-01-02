# Kho

## Thu mua in sẵn phiếu nhập kho nháp từ đơn mua
Từ khoá: phiếu nhập kho nháp, lập phiếu nháp, in phiếu nhập, phiếu chờ ký, phiếu in sẵn, PNK nháp, draft purchase receipt, create purchase receipt, thu mua tạo phiếu, Đã tạo - chờ ký

| Ai dùng | Màn hình | Nút chính |
|---|---|---|
| Thu mua | Desk: Đơn mua hàng | [[desk:Tạo]] |

Phiếu nhập kho nháp là tờ in sẵn để thủ kho cầm đi đếm. Phiếu này hiện ở thẻ [[Chờ nhận]] của màn Nhập kho.

**Các bước**
1. Trên Desk, mở Đơn mua hàng đã xác nhận.
2. Bấm [[desk:Tạo]], chọn [[desk:Phiếu nhập kho]]. Nhà cung cấp, món, số lượng, kho nhận tự điền.
3. Bấm [[desk:Lưu]], để ở dạng nháp, không bấm [[desk:Xác nhận]].
4. Bấm [[desk:In]], đưa tờ phiếu cho thủ kho.

**Lưu ý**
- Phiếu in khi chưa nhập có chữ PRINT chìm, có mã vạch từng món, cột số thực nhận và HSD để ghi tay, khung ký hai bên.
- Không tạo được phiếu nhập kho khi không có Đơn mua hàng.
- Không in phiếu cũng được: thủ kho nhận thẳng theo đơn ở thẻ [[Còn phải nhận]].
- Đơn đã có phiếu in sẵn thì nhận trên chính phiếu đó ở thẻ [[Chờ nhận]], để phiếu nháp không nằm lại.

## In phiếu nhập kho đã có số thực nhận
Từ khoá: in lại phiếu nhập kho, phiếu nhập đã nhập, số thực nhận trên phiếu in, PNK có số, bản in sau khi nhập kho, lưu chứng từ nhập, đối chiếu nhà cung cấp

| Ai dùng | Màn hình | Nút chính |
|---|---|---|
| Thu mua, Kế toán, Kho | Desk: Phiếu nhập kho | [[desk:In]] |

Phiếu nhập kho đã xác nhận nhập kho in ra có sẵn số thực nhận và hạn sử dụng, dùng để lưu kèm hoá đơn hay gửi nhà cung cấp đối chiếu. Tờ in lúc chưa nhập vẫn để trống hai cột này cho thủ kho ghi tay.

**Các bước**
1. Trên Desk, mở Phiếu nhập kho có trạng thái đã nhập (thủ kho đã bấm [[Xác nhận nhập kho]] trên app).
2. Bấm [[desk:In]], chọn mẫu in Vagabond - Phiếu nhập kho.
3. Tờ in có dấu ĐÃ NHẬP KHO - SỐ THỰC NHẬN THEO MÁY, cột SL thực nhận và HSD đã điền, dòng Tổng cộng có tổng số thực nhận.

**Lưu ý**
- SL thực nhận là số thủ kho đã xác nhận trên app. HSD lấy theo lô đã ghi; món không quản lý lô thì ô HSD để trống.
- Cột SL đặt mua là số đặt của cả dòng đơn mua. Đơn giao nhiều đợt thì phiếu đợt sau có số thực nhận nhỏ hơn số đặt, phần còn lại vẫn treo trên đơn mua.
- Phiếu đã huỷ và phiếu trả hàng nhà cung cấp in ra để trống như phiếu nháp, không có dấu ĐÃ NHẬP KHO.

## Tạo phiếu nhập kho khi nhà cung cấp giao hàng
Từ khoá: nhập kho, phiếu nhập, phiếu nhập kho, nhận hàng, nhận hàng nhà cung cấp, hàng về, PNK, purchase receipt, goods receipt, nhập mua, đếm hàng nhập

| Ai dùng | Màn hình | Nút chính |
|---|---|---|
| Thủ kho, Thu mua, Kế toán | Nhập kho (/nhap-kho) | [[Xác nhận nhập kho]] |

Hàng nhà cung cấp giao tới thì thủ kho đếm và nhập kho trên app theo phiếu thu mua đã in sẵn.

**Các bước**
1. Mở màn Nhập kho, chọn thẻ [[Chờ nhận]] (các thẻ khác: [[Còn phải nhận]], [[Đã nhập kho]], [[Đã huỷ]]).
2. Chọn phiếu, hoặc bấm biểu tượng máy ảnh để quét mã vạch số phiếu trên tờ in.
3. Sửa ô Số lượng thực nhận từng món theo số đếm (máy điền sẵn số còn phải nhận).
4. Đánh dấu từng món đã đếm, hoặc quét mã từng món.
5. Đính ảnh hàng đã nhận và bản scan biên bản giao nhận nếu có.
6. Bấm [[Xác nhận nhập kho]], rồi [[Nhập kho]] ở hộp xác nhận.

**Hạch toán**
| Nợ | Có | Khi nào |
|---|---|---|
| Tài khoản kho nhận (152) | 3311 Phải trả người bán, hàng về chưa có hoá đơn | Khi bấm Nhập kho |

**Lưu ý**
- Xác nhận xong là phiếu khoá. Nhập sai số thì liên hệ kế toán trưởng.
- Món nhận thiếu thì phần còn lại vẫn treo trên đơn, nhận tiếp ở thẻ [[Còn phải nhận]].
- Máy hỏi hàng về trước hay sau lần kiểm kê: chọn đúng giờ hàng tới. Về trước thì số đếm giữ nguyên, không cộng hai lần.
- Món chưa có giá: máy lấy giá mua gần nhất, không có thì nhập giá 0 và ghi chú để kế toán bổ sung.
- Hộp "Đã nhận hàng - kiểm tra hạn dùng" chỉ là lời nhắc, không chặn. Kiểm chất lượng thật trước khi dùng.

## Báo hàng có vấn đề lúc nhận: móp, thiếu, đóng chung
Từ khoá: báo hàng lỗi, hàng hoá có vấn đề gì không, báo vướng, móp hư, giao thiếu, sai hàng, gần hết hạn, đóng chung, phải tách, báo Thu mua, giao cho bộ phận nào

| Ai dùng | Màn hình | Nút chính |
|---|---|---|
| Kho | Nhập kho (/nhap-kho) | [[Xác nhận nhập kho]] |

Hàng vẫn nhận nhưng có chỗ chưa ổn thì ghi ngay trên phiếu nhập. Áp dụng cho mọi mặt hàng, mọi phiếu nhập.

**Các bước**
1. Mở phiếu như thường. Dưới tên món có dòng Giao cho: đếm xong giao đúng bộ phận đó.
2. Ở mục Hàng hoá có vấn đề gì không, chạm loại vấn đề, chọn được nhiều loại. Hàng ổn thì bỏ qua.
3. Ghi món nào, mấy cái vào ô vừa hiện.
4. Bấm [[Xác nhận nhập kho]] (nhận theo đơn mua thì là [[Xác nhận nhận hàng đợt 1]]).

**Lưu ý**
- Thu mua thấy dòng này khi đặt lại nhà cung cấp đó. Bao bì từng báo Đóng chung, phải tách thì đơn sau tự dặn đóng thùng riêng.
- Hàng phải trả lại thì làm ở màn Xuất trả nhà cung cấp.
- Dòng Giao cho chỉ hiện khi đơn mua có ghi bộ phận nhận.

## Chụp phiếu giao hàng, máy điền sẵn số
Từ khoá: chụp phiếu giao, phiếu giao hàng, biên bản giao nhận, đọc ảnh, máy đọc số, điền sẵn, delivery note, scan phiếu giao

| Ai dùng | Màn hình | Nút chính |
|---|---|---|
| Thủ kho, Thu mua | Nhập kho (/nhap-kho) | Ô ảnh Phiếu giao hàng của nhà cung cấp, đầu màn |

Chụp phiếu giao của nhà cung cấp, máy đọc số từng món và điền vào ô Số lượng thực nhận. Vẫn phải đếm hàng: máy điền theo giấy, không biết hàng thật có bao nhiêu.

**Các bước**
1. Mở phiếu nhập hoặc đơn mua ở màn Nhập kho.
2. Ở khối Phiếu giao hàng của nhà cung cấp, chụp rõ cả tờ.
3. Trong lúc máy đọc cứ đếm hàng. Món đã đếm rồi thì máy không sửa số.
4. Đếm từng món, sửa lại nếu khác. Dòng "Phiếu giao ghi" cho biết số trên giấy.

**Lưu ý**
- Máy chỉ điền khi đơn vị trên phiếu giao đúng đơn vị đã đặt, kể cả viết tiếng Anh như BAG là túi hoặc bao, TIN là lon. Khác đơn vị (thùng với hộp) và hàng cân thì chỉ hiện số để xem.
- Món có trên phiếu giao mà không có trong đơn thì máy kể ra, báo Thu mua.
- Máy đọc không được thì gõ tay như thường, ảnh vẫn lưu theo phiếu nhập. Tệp PDF thì chỉ lưu, máy không đọc.

## Nhận hàng đợt sau khi nhà cung cấp giao thiếu
Từ khoá: giao thiếu, nhận đợt 2, nhận tiếp, còn nợ hàng, còn phải nhận, giao làm nhiều đợt, giao từng phần, partial receipt, đơn mua còn thiếu, hàng về sau, nhận theo đơn

| Ai dùng | Màn hình | Nút chính |
|---|---|---|
| Thủ kho, Thu mua | Nhập kho (/nhap-kho), thẻ Còn phải nhận | [[Xác nhận nhận hàng đợt N]] |

Thẻ [[Còn phải nhận]] liệt kê mọi đơn mua đã xác nhận còn món chưa nhận đủ, kể cả đơn chưa có phiếu in. Đơn trễ hẹn có chip đỏ "Trễ N ngày" và đứng đầu.

**Các bước**
1. Mở Nhập kho, chọn thẻ [[Còn phải nhận]], bấm vào đơn.
2. Xem ba con số từng món: Đặt, Đã nhận, Còn lại.
3. Sửa ô Số lượng thực nhận theo số đếm (máy điền sẵn số Còn lại).
4. Đính ảnh hàng và biên bản nếu có.
5. Bấm [[Xác nhận nhận hàng đợt N]], rồi [[Nhận hàng]].

**Vì sao bị chặn**
| Máy báo | Cách gỡ |
|---|---|
| Đơn ... chưa ghi sổ nên chưa nhận hàng được | Báo thu mua gửi duyệt đơn |
| Đơn ... đã huỷ, không nhận hàng vào đơn này được | Báo thu mua |
| Đơn ... đã đóng nên không nhận thêm được | Thu mua mở lại đơn |
| Trong lúc anh chị đang đếm thì ... đã được người khác nhận mất rồi | Thoát ra, mở lại đơn |

**Lưu ý**
- Mỗi đợt máy tự lập một phiếu nhập kho mới, không cần thu mua tạo phiếu nháp.
- Món đã nhận đủ bị làm mờ, không gõ được.
- Dưới tên món có Nhãn hiệu, Xuất xứ, Quy cách đã đặt: so với nhãn trên thùng. Giao hãng khác hoặc cỡ khác thì báo thu mua trước khi nhận.
- Dòng Hãng được mua, Tiêu chuẩn là loại đã duyệt dùng cho món đó. Hàng giao không đúng thì báo thu mua.

## Nhà cung cấp giao dư hoặc báo không giao nữa
Từ khoá: giao dư, giao thừa, nhận dư, phần dư, chờ Thu mua duyệt, vượt số đặt, dung sai, ngưỡng kho, over delivery, tolerance, đóng đơn, không giao nữa, hết hàng, đóng phần còn lại, huỷ phần còn lại

| Ai dùng | Màn hình | Nút chính |
|---|---|---|
| Thủ kho, Thu mua | Nhập kho (/nhap-kho) | [[Nhà cung cấp không giao nữa · đóng phần còn lại]] |

Giao dư thì cứ gõ đúng số đếm được, máy không chặn. Dư trong mức dung sai: vào kho luôn, máy ghi vết. Dư nhiều hơn: xem mục "Giao dư nhiều: phần dư chờ Thu mua duyệt". Nhà cung cấp báo không giao nữa thì đóng phần còn lại của đơn.

**Các bước đóng phần còn lại**
1. Mở đơn ở thẻ [[Còn phải nhận]].
2. Bấm [[Nhà cung cấp không giao nữa · đóng phần còn lại]].
3. Ghi lý do (bắt buộc), ví dụ nhà cung cấp hết hàng.
4. Bấm [[Đóng phần còn lại]].

**Vì sao bị chặn**
| Máy báo | Cách gỡ |
|---|---|
| Đơn mua của phiếu này đã được nhận đủ ở phiếu khác | Mở lại màn để xem phiếu vừa ghi. Đúng là chuyến giao thêm thì báo Thu mua lập đơn mới |
| Chỉ nhập được tối đa ... vì dòng này không có đơn mua | Phiếu không lập từ đơn mua nên không có số đặt để so, báo Thu mua lập đơn |

**Lưu ý**
- Mức dung sai (mặc định 5%) do quản lý kho hoặc kế toán đặt ở màn Ngưỡng kho, trong phân hệ Cài đặt (/phan-he-cai-dat).
- Đóng xong đơn rời thẻ Còn phải nhận. Số đã đặt giữ nguyên, mở lại được.

## Giao dư nhiều: phần dư chờ Thu mua duyệt
Từ khoá: giao dư nhiều, phần dư, để riêng, chờ duyệt, quá mức cho phép, trả phần dư, hàng thừa

| Ai dùng | Màn hình | Nút chính |
|---|---|---|
| Thủ kho | Nhập kho (/nhap-kho) | [[Xác nhận nhập kho]] |

Dư quá mức cho phép thì phần đặt vào kho ngay, phần dư máy soạn sẵn đơn chờ Thu mua duyệt.

**Các bước**
1. Gõ số đếm được vào ô Số lượng thực nhận. Dưới món hiện câu báo dư bao nhiêu và phần nào chờ duyệt.
2. Bấm xác nhận như thường. Máy báo phần dư chờ Thu mua duyệt.
3. Để riêng phần dư, chưa xuất dùng.
4. Thu mua chọn [[Nhập kho phần dư]] thì máy tự lập phiếu nhập, Kho không làm thêm gì. Chọn [[Trả nhà cung cấp]] thì Kho nhận tin Zalo kèm lý do, giữ hàng riêng chờ nhà cung cấp lấy về.

## Vì sao không xác nhận nhập kho được
Từ khoá: lỗi nhập kho, không nhập kho được, bị chặn nhập kho, phiếu nhập báo lỗi, không ghi được phiếu nhập, lỗi nhận hàng, quét phiếu không thấy

| Ai dùng | Màn hình | Nút chính |
|---|---|---|
| Thủ kho, Thu mua | Nhập kho (/nhap-kho) | [[Xác nhận nhập kho]] |

Các câu máy báo hay gặp khi nhập kho và cách gỡ.

**Vì sao bị chặn**
| Máy báo | Cách gỡ |
|---|---|
| Chưa có món nào có số lượng, chưa nhập kho được | Gõ số thực nhận cho ít nhất một món |
| Phiếu vừa được sửa. Mở lại phiếu để lấy số liệu mới rồi nhận hàng | Thoát ra, mở lại phiếu |
| Số thực nhận phải lớn hơn 0 và không vượt phiếu nháp | Sửa lại số. Chỉ gặp ở dòng không có đơn mua hoặc đã chia lô |
| Chỉ nhận hàng trên phiếu nháp nhập mua, không phải phiếu trả | Phiếu đang mở là phiếu trả nhà cung cấp |
| Màn nhận hàng chỉ mở cho kho, thu mua và kế toán | Báo quản lý cấp quyền Kho |
| Không thấy phiếu ... trong hệ thống (khi quét) | Mã vạch in sai hoặc phiếu chưa tạo |
| Phiếu ... đã nhập máy xong rồi | Phiếu đã ở thẻ Đã nhập kho |
| Đang có phiếu kiểm kê mở trên những mặt hàng này | Xem mục "Đang có phiếu kiểm kê mở" |

**Lưu ý**
- Phiếu đã nhập kho sai số thì không tự sửa, liên hệ kế toán trưởng.

## Nối phiếu nhập kho với hoá đơn mua
Từ khoá: nối phiếu, nối phiếu nhập kho, gắn phiếu nhập vào hoá đơn, đối chiếu hoá đơn mua, khớp hoá đơn với phiếu nhập, HDM, PNK, purchase invoice, ghi sổ hoá đơn mua, 3 way match

| Ai dùng | Màn hình | Nút chính |
|---|---|---|
| Thu mua, Kế toán | Đối chiếu mua (/doi-chieu-mua) | [[Nối phiếu, chuyển kế toán ghi sổ]] |

Hàng nhập kho trước, hoá đơn về sau. Hoá đơn mua phải nối với phiếu nhập kho của đúng lô hàng thì mới ghi sổ đúng.

**Các bước**
1. Mở Đối chiếu mua, lọc nhóm Chờ đối chiếu hoặc Lệch tiền, bấm vào tờ hoá đơn.
2. Ở phần "Phiếu nhập kho của nhà cung cấp này", chạm chọn một hoặc nhiều phiếu.
3. Xem bảng so sánh từng dòng: lệch số lượng, đơn giá, đơn vị.
4. Thu mua bấm [[Nối phiếu, chuyển kế toán ghi sổ]].
5. Kế toán bấm [[Chỉ nối phiếu]] hoặc [[Khớp và ghi sổ]].

**Hạch toán**
| Nợ | Có | Khi nào |
|---|---|---|
| 3311 và 1331 | 331 Phải trả người bán | Khi kế toán ghi sổ hoá đơn |

**Lưu ý**
- Không bấm [[desk:Lấy mặt hàng từ]] trên Desk: nó chép đè dòng hàng, mất dòng phí dịch vụ, phí giao hàng.
- Giá trên hoá đơn luôn là giá đúng. Giá sai thì nhà cung cấp xuất hoá đơn thay thế hoặc điều chỉnh, không sửa giá trên phiếu.
- Chỉ nối trên màn Đối chiếu mua: màn này giữ nguyên số lượng và đơn giá của hoá đơn.
- Không bấm [[desk:Nối phiếu nhập kho]] trên Desk: nút này chép giá phiếu nhập đè lên hoá đơn. Hoá đơn dựng từ hoá đơn điện tử thì máy dựng lại giá gốc khi lưu, hoá đơn nhập tay thì không.
- Hàng không qua kho (dịch vụ, phí ship) không có phiếu nhập: kế toán bấm [[Ghi sổ thẳng, không nối phiếu]].

## Vì sao không nối được phiếu nhập kho vào hoá đơn
Từ khoá: lỗi nối phiếu, không nối được, lệch đơn vị, lệch giá hoá đơn, hoá đơn lệch phiếu nhập, chưa nối phiếu nhập, không ghi sổ được hoá đơn mua, cập nhật kho

| Ai dùng | Màn hình | Nút chính |
|---|---|---|
| Thu mua, Kế toán | Đối chiếu mua (/doi-chieu-mua) | [[Nối phiếu, chuyển kế toán ghi sổ]] |

Các câu máy báo khi nối phiếu và cách gỡ.

**Vì sao bị chặn**
| Máy báo | Cách gỡ |
|---|---|
| Chưa nối được vì lệch đơn vị | Hai bên cùng lượng thì bấm [[Quy về ...]]; khác lượng thì [[Đổi đơn vị dòng này thành ...]], hoặc khai đơn vị cho món để lần sau máy tự hiểu. Xem mục Quy đổi đơn vị dòng hoá đơn theo phiếu nhập |
| Phiếu nhập đã bị hoá đơn khác lấy mất lượng | Nối lại, hoặc [[Bỏ nối, chọn lại phiếu từ đầu]] |
| Dòng N: món ... là hàng qua kho mà chưa nối phiếu nhập | Nối phiếu trước, không ghi sổ thẳng |
| Lệch so với hoá đơn điện tử của nhà cung cấp | Bấm [[Dựng lại theo hoá đơn điện tử]] nếu có nút |
| Hoá đơn ... đang bật "Cập nhật tồn kho" | Nhờ kế toán tắt ô [[desk:Cập nhật kho]] trên Desk rồi nối lại |
| Không thấy phiếu nhập kho nào | Hàng chưa nhập kho hoặc phiếu còn nháp: nhập kho trước |
| Một dòng hoá đơn ứng với nhiều mã trên phiếu nhập | Xem mục Hoá đơn gộp nhiều mã vào một dòng |
| Có dòng "Phí khác theo hoá đơn" mà hoá đơn gốc không có phí | Nối phiếu lại là dòng đó tự hết. Phí thật thì giữ |
| Chỉ kế toán mới ghi sổ hoá đơn mua được | Thu mua bấm [[Chỉ nối phiếu]], kế toán ghi sổ sau |

**Lưu ý**
- Giá trên hoá đơn khác giá phiếu nhập thì vẫn ghi sổ được, nhưng phải là kế toán ghi.

## Hoá đơn tách một món thành nhiều dòng
Từ khoá: hoá đơn nhiều dòng một mã, tách dòng, gộp dòng, dòng trùng, trùng dòng phiếu nhập, cà phê mix, Purchase Receipt Item

| Ai dùng | Màn hình | Nút chính |
|---|---|---|
| Thu mua, Kế toán | Đối chiếu mua (/doi-chieu-mua) | [[Nối phiếu, chuyển kế toán ghi sổ]] |

Nhà cung cấp có khi xuất một món thành nhiều dòng (ví dụ cà phê mix ghi 3 Kg loại này, 7 Kg loại kia), còn phiếu nhập kho chỉ có một dòng 10 Kg.

**Các bước**
1. Chọn phiếu nhập như thường, bấm [[Nối phiếu, chuyển kế toán ghi sổ]].
2. Các dòng cùng mã hàng, cùng đơn vị, cùng đơn giá được máy gộp thành một dòng. Diễn giải ghi tên từng dòng gốc. Tổng tiền và thuế giữ nguyên.

**Vì sao bị chặn**
| Máy báo | Cách gỡ |
|---|---|
| Dòng N: món ... cùng mã hàng với dòng M và cùng rơi vào một dòng của phiếu nhập | Hai dòng khác đơn giá nên máy không gộp, thường là hai món khác nhau gắn nhầm một mã. Kế toán mở tờ nháp trên Desk, bấm "Sửa mã theo hóa đơn gốc" chọn đúng món cho dòng đó, rồi nối lại |

**Lưu ý**
- Không lập thêm phiếu nhập cho phần đã nhận, không xoá tờ hoá đơn.

## Hoá đơn gộp nhiều mã vào một dòng
Từ khoá: hoá đơn gộp chung, gộp một dòng, nến số, nến sinh nhật, nhiều mã một dòng, tách dòng theo phiếu nhập, không kết nối được phiếu nhập với hoá đơn, tách thành nhiều dòng

| Ai dùng | Màn hình | Nút chính |
|---|---|---|
| Thu mua, Kế toán | Đối chiếu mua (/doi-chieu-mua) | [[Tách thành ... dòng và nối phiếu]] |

Nhà cung cấp có khi gộp nhiều mã vào một dòng (ví dụ nến số 0, 1, 2 ghi chung 200 cái), còn phiếu nhập kho ghi từng mã 100, 50, 50 hộp.

**Các bước**
1. Mở tờ hoá đơn, chọn đúng phiếu nhập kho của lô hàng đó.
2. Ở dòng gộp, chạm "Hoá đơn gộp chung 3 mã của phiếu nhập, xem từng mã" để xem tên và số lượng.
3. Bấm [[Tách thành 3 dòng và nối phiếu]], xem lại rồi bấm [[Tách và nối phiếu]].
4. Kế toán ghi sổ như thường.

**Lưu ý**
- Đơn giá lấy theo hoá đơn, tổng tiền và thuế giữ nguyên. Phiếu nhập kho không đổi.
- Nút chỉ hiện khi các mã trên phiếu cộng lại đúng bằng số lượng trên hoá đơn, cùng một đơn vị tính, đơn giá gần nhau và chỉ có một cách ghép. Dòng đã gắn mã thì mã đó phải có trên phiếu.
- Không thấy nút thì kiểm đã chọn đủ phiếu nhập chưa, và phiếu có bị hoá đơn khác lấy bớt lượng không.
- Không sửa phiếu nhập kho đã ghi sổ để cho khớp hoá đơn.

## Hoá đơn mua đã bị nhà cung cấp thay thế hoặc huỷ
Từ khoá: hoá đơn thay thế, bị thay thế, hoá đơn huỷ, hết hiệu lực, xuất lại hoá đơn, xuất sai đơn vị

| Ai dùng | Màn hình | Nút chính |
|---|---|---|
| Thu mua, Kế toán | Đối chiếu mua (/doi-chieu-mua) | [[Mở hoá đơn mới]] |

Nhà cung cấp xuất sai rồi xuất hoá đơn khác thay thế. Từ v1182 máy tự nhận ra ở mỗi lượt kéo hoá đơn, kể cả khi hoá đơn mới về sau nhiều tháng.

**Các bước**
1. Mở Đối chiếu mua. Hoá đơn cũ nằm ở nhóm Đã huỷ, mang nhãn tím "Hết hiệu lực".
2. Bấm vào hoá đơn cũ, thẻ tím ghi hoá đơn nào thay nó. Bấm [[Mở hoá đơn mới]].
3. Nối phiếu nhập và ghi sổ trên hoá đơn mới như thường.

**Máy làm gì**
| Hoá đơn cũ đang là | Máy xử lý |
|---|---|
| Bản nháp | Tự huỷ bản nháp, ghi lý do |
| Đã ghi sổ | Không đụng, báo Kế toán một lần |
| Chứng từ của một hồ sơ chi | Không đụng, báo Kế toán đổi sang hoá đơn mới |

**Lưu ý**
- Bản nháp máy đã huỷ mà Kế toán gỡ dấu huỷ thì máy không huỷ lại.
- Nhà cung cấp phải ghi rõ hoá đơn mới thay cho số nào. Xuất hoá đơn mới mà không ghi thay thế thì máy không biết, Thu mua báo nhà cung cấp.

## Hoá đơn điều chỉnh giảm của nhà cung cấp
Từ khoá: hoá đơn điều chỉnh, điều chỉnh giảm, hoá đơn âm, giảm trừ, xuất sai giá, hoá đơn gốc, debit note

| Ai dùng | Màn hình | Nút chính |
|---|---|---|
| Thu mua, Kế toán | Đối chiếu mua (/doi-chieu-mua) | [[✅ Ghi sổ điều chỉnh vào tờ gốc]] |

Nhà cung cấp xuất sai giá rồi xuất thêm một hoá đơn điều chỉnh giảm (số âm). Tờ điều chỉnh chỉ sửa TIỀN của tờ gốc, không nối phiếu nhập.

**Các bước**
1. Mở Đối chiếu mua. Tờ điều chỉnh mang nhãn tím "Hoá đơn điều chỉnh, chờ ghi sổ".
2. Bấm vào tờ, xem thẻ tím: hoá đơn gốc, tiền hàng sau điều chỉnh.
3. Bấm [[Mở tờ gốc ...]], nối tờ gốc với phiếu nhập như thường: máy so bằng tiền sau điều chỉnh.
4. Kế toán ghi sổ tờ gốc.
5. Quay lại tờ điều chỉnh, kế toán bấm [[✅ Ghi sổ điều chỉnh vào tờ gốc]], rồi [[Ghi sổ]] ở hộp xác nhận.

**Vì sao bị chặn**
| Máy báo | Cách gỡ |
|---|---|
| Ghi sổ tờ gốc ... trước | Nối phiếu nhập cho tờ gốc và ghi sổ tờ gốc trước |
| Chưa tìm thấy tờ hoá đơn mua của hoá đơn gốc | Kiểm hoá đơn gốc đã kéo về từ M-Invoice chưa |
| Tờ gốc ... đã huỷ | Báo kế toán, không ghi sổ điều chỉnh vào tờ đã huỷ |

**Hạch toán**
| Nợ | Có | Khi nào |
|---|---|---|
| 331 Phải trả người bán (trừ vào tờ gốc) | 3311 và 1331 | Khi kế toán ghi sổ tờ điều chỉnh giảm |

**Lưu ý**
- Không sửa số trên hai tờ: mỗi tờ khớp một hoá đơn điện tử đã gửi thuế.
- Không đụng tồn kho, không đổi bảng giá nhập; công nợ tờ gốc giảm đúng số điều chỉnh.

## Quy đổi đơn vị dòng hoá đơn theo phiếu nhập
Từ khoá: quy đổi đơn vị, quy về, KG và Thùng, lệch đơn vị, đổi đơn vị, đơn vị trên hoá đơn điện tử, 20 KG thành 2 Thùng

| Ai dùng | Màn hình | Nút chính |
|---|---|---|
| Thu mua, Kế toán | Đối chiếu mua (/doi-chieu-mua) | [[Quy về ...]] |

Hoá đơn ghi một đơn vị (20 KG), phiếu nhập ghi đơn vị khác (2 Thùng) mà cùng một lượng hàng. Quy đổi dòng hoá đơn về đơn vị của phiếu nhập, thành tiền giữ nguyên.

**Các bước**
1. Mở tờ hoá đơn trên Đối chiếu mua, chọn phiếu nhập.
2. Dòng báo "Hai bên khác đơn vị" mà hai bên quy về kho bằng nhau thì có nút [[Quy về ...]], ví dụ "Quy về 2 Thùng × 4.600.000".
3. Bấm nút, rồi [[Quy đổi]] ở hộp xác nhận. Dòng thành 2 Thùng, đơn giá tính lại, thành tiền không đổi.
4. Dòng trước đó đã bị đổi nhầm (ví dụ 20 Thùng thay vì 20 KG): bấm [[Đưa về đơn vị trên hoá đơn điện tử ...]] trước, rồi mới quy đổi.

**Lưu ý**
- Nút [[Đổi đơn vị dòng này thành ...]] chỉ đổi tên đơn vị, giữ nguyên số lượng: 20 KG thành 20 Thùng là gấp mười lần hàng. Chỉ dùng khi hai bên khác lượng thật.
- Dòng đã nối phiếu nhập thì bỏ nối trước khi quy đổi.

## Tên hàng ghi cỡ khác đơn vị đang khai của món
Từ khoá: hộp khác cỡ, hộp 500 ml, quy cách mới, đơn vị có ghi cỡ, gắn món hoá đơn, nhập kho dư, hệ số quy đổi

| Ai dùng | Màn hình | Nút chính |
|---|---|---|
| Thu mua, Kế toán | Đối chiếu mua (/doi-chieu-mua) | Ô chọn món của dòng |

Món đã khai 1 Hộp = 1.000 ml, hãng mới cũng ghi "Hộp" nhưng hộp 500 ml. Dùng hệ số cũ là nhập kho gấp đôi, nên máy dừng lại hỏi.

**Các bước**
1. Gắn món cho dòng hoá đơn. Máy báo "tên hàng ghi cỡ khác".
2. Chọn đơn vị có ghi cỡ, ví dụ Hộp 500ml.
3. Gõ 1 đơn vị đó bằng bao nhiêu ml hay gram. Máy nhớ riêng cho tên hàng đó.

**Lưu ý**
- Đơn vị đã khai rồi thì không gõ cỡ khác cho nó được: chọn đơn vị khác.
- Tên hàng không ghi cỡ thì máy không so được, tự xem nhãn trên thùng.

## Xác nhận hàng chuyển về kho tôi
Từ khoá: nhận điều chuyển, nhận hàng điều chuyển, hàng chuyển về, hàng về kho bếp, hàng về cửa hàng, xác nhận nhận hàng, nhận thiếu, kho khác chuyển sang, transfer receipt, PDC

| Ai dùng | Màn hình | Nút chính |
|---|---|---|
| Bếp, Cửa hàng, người giữ kho | Hàng chuyển về kho tôi (/hang-chuyen-ve-kho-toi) | [[✓ Xác nhận nhận hàng]] |

Phiếu điều chuyển ghi sổ là hàng đã vào kho bạn trong sổ. Chỉ Kho D1 và Kho NVHTN phải bấm nhận từng phiếu. Kho khác không phải bấm; đếm thấy lệch thì bấm [[Khai số đếm lệch]].

**Các bước**
1. Mở Hàng chuyển về kho tôi, chọn [[7 ngày]], [[14 ngày]] hoặc [[30 ngày]].
2. Bấm vào một phiếu để xem hàng.
3. Bấm [[✓ Xác nhận nhận hàng]].
4. Dòng nào lệch thì gõ số đếm thật và ghi chú. Đủ thì giữ nguyên.
5. Bấm [[Xác nhận đã nhận]], rồi [[Xác nhận]].

**Vì sao bị chặn**
| Máy báo | Cách gỡ |
|---|---|
| Tài khoản của bạn chưa khai Kho phụ trách | Báo quản trị hệ thống khai ở màn Người dùng |
| Phiếu này chuyển về kho ..., không phải kho bạn phụ trách | Người giữ kho nhận xác nhận |

**Lưu ý**
- Mỗi món một dòng, gồm cả phần kho giao dư số xin.
- Khai thiếu: máy lập phiếu trả về kho giao. Khai thừa: thủ kho đối chiếu.
- Đã xác nhận thì không xác nhận đè. Khai sai thì báo thủ kho.
- Phiếu về Kho D1, Kho NVHTN ghi sổ quá 2 giờ chưa xác nhận: nhóm Zalo kho nhận tin VIỆC CẦN LÀM gộp theo kho nhận, mỗi phiếu nhắc một lần, link mở đúng các phiếu trong tin.
- Khai thiếu thì phần thiếu tự quay lại chờ giao trên phiếu xin, không phải xin lại.

## Xuất điều chuyển hàng sang kho khác
Từ khoá: điều chuyển, chuyển kho, xuất chuyển, chuyển hàng sang bếp, chuyển bánh ra cửa hàng, chuyển nguyên liệu, material transfer, stock transfer, PDC, chuyển nội bộ

| Ai dùng | Màn hình | Nút chính |
|---|---|---|
| Kho, Bếp, Cửa hàng | Xuất điều chuyển (/xuat-dieu-chuyen) | [[Ghi sổ phiếu chuyển]] |

Chuyển hàng từ kho này sang kho khác. Phiếu ghi sổ ngay.

**Các bước**
1. Mở Xuất điều chuyển, bấm nút +.
2. Chạm ô Kho xuất và ô Kho nhận để chọn kho (máy nhớ lựa chọn lần trước).
3. Kho tổng chuyển cho bếp: món đã điền sẵn, chỉ sửa số. Phiếu khác: xem mục "Điền nhanh phiếu điều chuyển", hoặc chạm chip ở "Yêu cầu điều chuyển chờ giao".
4. Bấm [[+ Thêm hàng]] cho món ngoài phần điền sẵn, chọn món (chỉ hiện mã còn tồn ở kho xuất), sửa số lượng.
5. Ghi chú nếu cần, bấm [[Ghi sổ phiếu chuyển]].

**Vì sao bị chặn**
| Máy báo | Cách gỡ |
|---|---|
| Phải chọn cả kho xuất và kho nhận | Chọn đủ hai kho |
| Kho xuất và kho nhận không được trùng nhau | Chọn lại kho nhận |
| Số lượng xuất vượt quá tồn kho: ... | Sửa số, hoặc xem tồn ở màn Tồn kho |

**Hạch toán**
| Nợ | Có | Khi nào |
|---|---|---|
| Tài khoản kho nhận | Tài khoản kho xuất | Khi ghi sổ, chỉ khi hai kho khác tài khoản |

**Lưu ý**
- Kho D1 và Kho NVHTN đếm và xác nhận ở màn Hàng chuyển về kho tôi. Kho khác không phải bấm.
- Quên chọn phiếu xin thì máy tự nối phiếu đang chờ trong 14 ngày.
- Không đủ cho mọi nơi: máy chia nơi cần sớm trước. Số xin nghi nhầm đơn vị để 0.
- Đổi kho xuất thì phải chọn lại hàng.
- Phiếu không sinh vận đơn.

## Xuất huỷ hàng hỏng, hết hạn
Từ khoá: xuất huỷ, huỷ hàng, bỏ hàng, hàng lỗi, hàng hỏng, hàng hết hạn, hàng vỡ, bánh trưng bày hết ngày, thất thoát, write off, scrap, PXD

| Ai dùng | Màn hình | Nút chính |
|---|---|---|
| Người giữ kho, bếp trưởng | Xuất huỷ (/xuat-huy) | [[Lưu phiếu, trừ kho ngay]] |

Hàng hỏng thật, hết hạn, thất thoát ở mọi kho thì lập phiếu xuất huỷ. Lưu phiếu xong là tồn kho trừ ngay, không chờ duyệt.

**Các bước**
1. Mở Xuất huỷ, bấm nút +.
2. Chọn Kho xuất.
3. Chọn Lý do huỷ: Hỏng, vỡ trong quá trình làm; Hết hạn sử dụng; Không đạt chất lượng; Nhiễm tạp chất, lỗi máy; Mẫu thử, nếm, chụp hình; Bánh trưng bày hết ngày; Thất thoát chưa rõ nguyên nhân; Khác.
4. Chụp ảnh chứng minh (bắt buộc).
5. Bấm [[+ Thêm hàng]], chọn món, sửa số lượng.
6. Kiểm lại kho, số lượng rồi bấm [[Lưu phiếu, trừ kho ngay]]. Máy hỏi lại kho và món, đúng thì bấm [[Trừ kho ngay]].

**Vì sao bị chặn**
| Máy báo | Cách gỡ |
|---|---|
| Chưa chọn kho xuất / Chưa chọn lý do huỷ | Chọn đủ |
| Phiếu xuất huỷ bắt buộc có ảnh chứng minh | Chụp ảnh |
| Số lượng xuất vượt quá tồn kho | Sửa số |

**Hạch toán**
| Nợ | Có | Khi nào |
|---|---|---|
| 6328 Chênh lệch tồn kho | Tài khoản kho xuất | Khi lưu phiếu |

**Lưu ý**
- Lập nhầm: nhờ quản lý kho huỷ phiếu, lập phiếu mới.
- Giám đốc có bảng hàng huỷ mỗi sáng thứ Hai.
- Hàng huỷ giữ ở 6328, không chuyển sang 811.
- Chi phí huỷ tháng: màn Tỉ lệ giá vốn và hao hụt.
- Bánh chụp ảnh, mời khách, ăn ca thì dùng Xuất dùng nội bộ.
- Phiếu điều chuyển đã ghi sổ có nút [[Xuất huỷ hàng này tại ...]] cho hàng nhận về không bán được.

## Huỷ bán thành phẩm, chụp giấy báo huỷ gửi Zalo
Từ khoá: huỷ bán thành phẩm, huỷ BTP, bỏ mẻ, báo huỷ, giấy báo huỷ, từ giấy, dính mạt sắt, nhiễm tạp chất, lỗi máy, hàng lỗi

| Ai dùng | Màn hình | Nút chính |
|---|---|---|
| Bếp, Lab chụp giấy; bếp trưởng ghi phiếu | Xuất huỷ (/xuat-huy) | [[Lưu phiếu, trừ kho ngay]] |

**Cách nhanh: bếp chụp giấy**
1. Bếp ghi món, số lượng, lý do lên giấy (mục Hàng huỷ của Sổ kho bếp, hoặc giấy viết tay), chụp gửi nhóm Zalo của bếp.
2. Khoảng 15 phút sau, mở Xuất huỷ, thẻ Từ giấy. Việc cần làm cũng hiện Giấy báo huỷ.
3. Bấm vào giấy. Kho, lý do, hàng, số lượng đã điền sẵn. Dòng vàng là chỗ máy chưa chắc: bấm [[Chọn món]] hoặc gõ lại số.
4. Bấm [[Lưu phiếu, trừ kho ngay]]. Ảnh tờ giấy là ảnh chứng minh, không phải chụp thêm.
5. Gửi trùng hay đọc nhầm thì bấm [[Bỏ giấy này]].

**Huỷ bán thành phẩm chưa có trong kho**
- Chọn bán thành phẩm và gõ số gram như hàng thường. Máy tách ra nguyên liệu theo công thức rồi trừ nguyên liệu.
- Bán thành phẩm còn tồn thì trừ tồn trước, chỉ phần thiếu mới tách.
- Kho vừa kiểm kê thì máy hỏi mẻ làm trước hay sau lần đếm. Làm trước thì nguyên liệu đã đếm không trừ lần nữa.
- Lần kiểm kê vừa rồi đếm thiếu đúng món đang huỷ thì máy hỏi hàng bỏ trước hay sau lần đếm. Bỏ trước thì phần đã đếm thiếu chỉ ghi lại tiền, không trừ kho lần nữa.
- Kho không đủ nguyên liệu thì máy trừ phần có, phần thiếu ghi lại. Không còn gì để trừ thì máy chỉ ghi nhận, tồn kho giữ nguyên.
- Lệnh sản xuất của mẻ đó còn mở thì máy nhắc: đừng hoàn tất lệnh cho phần đã huỷ.

**Vì sao bị chặn**
| Máy báo | Cách gỡ |
|---|---|
| Giấy này đã có người ghi phiếu hoặc đã bỏ | Tải lại danh sách |
| Kho vừa kiểm kê | Chọn hàng bỏ, hoặc mẻ làm, trước hay sau lần đếm |
| Kho này đang ghi một phiếu huỷ khác | Chờ vài giây rồi bấm lại |

## Xuất dùng nội bộ: chụp ảnh, mẫu thử, mời khách, ăn ca
Từ khoá: xuất dùng nội bộ, xuất dùng, xuất cho marketing, bánh chụp ảnh, mẫu thử, nếm thử, R&D, mời khách, tặng đối tác, nhân viên ăn ca, đào tạo, internal use, PXD

| Ai dùng | Màn hình | Nút chính |
|---|---|---|
| Marketing, Bếp, Lab, Cửa hàng; Quản lý kho ghi sổ | Xuất dùng nội bộ (/xuat-dung-noi-bo) | [[Lưu phiếu, chờ quản lý ghi sổ]] |

Hàng ra khỏi kho mà tiệm vẫn dùng. Tồn chỉ trừ khi quản lý kho ghi sổ.

Bánh nhờ bếp làm để chụp hình thì không lập tay ở đây: xem mục "Xin bếp làm bánh để chụp hình, quay phim", phiếu được soạn sẵn.

**Các bước**
1. Mở Xuất dùng nội bộ, bấm nút +.
2. Chọn kho xuất.
3. Chọn Mục đích: Marketing chụp ảnh, quay phim; Mẫu thử, nghiên cứu công thức; Mời khách, tặng đối tác; Nhân viên ăn ca; Đào tạo, huấn luyện; Đưa công cụ dụng cụ vào dùng; Việc nội bộ khác.
4. Chọn Bộ phận chịu chi phí (máy gợi ý theo mục đích).
5. Bấm [[+ Thêm hàng]], chọn món, gõ số lượng.
6. Ghi chú, bấm [[Lưu phiếu, chờ quản lý ghi sổ]].

**Vì sao bị chặn**
| Máy báo | Cách gỡ |
|---|---|
| Chưa chọn mục đích xuất dùng / Chưa chọn bộ phận chịu chi phí | Chọn đủ |
| Có ... món vượt tồn | Sửa số |
| Bộ phận ... chưa có trong hệ thống | Báo quản trị hệ thống |
| Chỉ quản lý kho mới được ghi sổ phiếu xuất dùng nội bộ | Nhờ quản lý kho |

**Hạch toán**
| Nợ | Có | Khi nào |
|---|---|---|
| Marketing 641x; mẫu thử, đào tạo 627x; mời khách, ăn ca, việc khác 642x | Tài khoản kho xuất | Khi quản lý ghi sổ |

**Lưu ý**
- Chọn "Việc nội bộ khác" thì ghi rõ ở Ghi chú. Ảnh không bắt buộc.

## Đưa công cụ dụng cụ vào dùng: phân bổ một lần hay nhiều tháng
Từ khoá: công cụ dụng cụ, CCDC, xuất dùng CCDC, khuôn, phân bổ nhiều kỳ, 242

| Ai dùng | Màn hình | Nút chính |
|---|---|---|
| Bếp, Cửa hàng xin; Quản lý kho ghi sổ | Xuất dùng nội bộ (/xuat-dung-noi-bo) | [[Lưu phiếu, chờ quản lý ghi sổ]] |

CCDC mua về nằm ở kho Tổng; bộ phận cần dùng thì lập phiếu này.

**Các bước**
1. Mở Xuất dùng nội bộ, bấm nút +, chọn kho xuất.
2. Mục đích chọn Đưa công cụ dụng cụ vào dùng.
3. Cách phân bổ: Phân bổ một lần (đồ rẻ, dùng nhanh hỏng) hoặc Phân bổ nhiều tháng (khuôn, thiết bị dùng lâu).
4. Phân bổ nhiều tháng thì chọn Số tháng phân bổ.
5. Chọn Bộ phận chịu chi phí (bộ phận dùng đồ), bấm [[+ Thêm hàng]], chọn món, gõ số lượng.
6. Bấm [[Lưu phiếu, chờ quản lý ghi sổ]]. Quản lý kho mở phiếu, bấm [[Ghi sổ phiếu này]].

**Vì sao bị chặn**
| Máy báo | Cách gỡ |
|---|---|
| Chưa chọn cách phân bổ công cụ dụng cụ | Chọn Phân bổ một lần hoặc Phân bổ nhiều tháng |
| Chưa chọn số tháng phân bổ | Chọn số tháng trên hàng chip |
| Mục đích Đưa công cụ dụng cụ vào dùng chỉ dành cho món nhóm Công cụ Dụng cụ | Bỏ món khác nhóm hoặc chọn mục đích khác |

**Hạch toán**
| Nợ | Có | Khi nào |
|---|---|---|
| 6273 (bếp, sản xuất), 6413 (bán hàng), 6423 (quản lý) theo bộ phận | Tài khoản kho xuất | Phân bổ một lần, khi quản lý ghi sổ |
| 242 | Tài khoản kho xuất | Phân bổ nhiều tháng, khi quản lý ghi sổ; khoản tự lên Bảng kê 242 |

**Lưu ý**
- Phiếu phân bổ nhiều tháng ghi sổ xong có nút Mở khoản trong Bảng kê 242.

## Xuất kho phục vụ bán hàng: chốt bao bì, nguyên liệu tại điểm bán
Từ khoá: xuất kho phục vụ bán hàng, chốt kho điểm bán, chốt bao bì, xuất bao bì, túi hộp ly, nguyên liệu pha chế, đếm còn lại, xuất dùng cửa hàng, công cụ dụng cụ quầy, văn phòng phẩm, PXD

| Ai dùng | Màn hình | Nút chính |
|---|---|---|
| Cửa hàng, Sales Online | Xuất kho phục vụ bán hàng (/xuat-kho-phuc-vu-ban-hang) | [[Ghi sổ phiếu xuất]] |

Màn này là bảng đếm: bạn gõ số CÒN LẠI của từng mã, máy tự tính số đã dùng và trừ kho.

**Các bước**
1. Mở màn, bấm nút + ([[Chốt kho điểm bán]]).
2. Chọn kho và Bộ phận chịu chi phí.
3. Ở mục Đếm còn lại, gõ số còn lại từng mã đã đếm. Mã chưa đếm thì bỏ trống.
4. Ghi chú (ví dụ chốt tuần 38), bấm [[Ghi sổ phiếu xuất]], rồi [[Ghi sổ]].

**Hạch toán**
| Nợ | Có | Khi nào |
|---|---|---|
| 641x (bao bì, công cụ dụng cụ, văn phòng phẩm) | Tài khoản kho | Khi bấm Ghi sổ |
| 632 (nguyên liệu, bán thành phẩm) | Tài khoản kho | Khi bấm Ghi sổ |

**Lưu ý**
- Bấm là tồn trừ ngay, không chờ kế toán.
- Bánh và đồ uống thành phẩm không có trong bảng vì đã trừ kho theo hoá đơn bán. Khai ở đây là trừ hai lần.
- Nguyên liệu món nước đã trừ theo công thức (từ ngày bật trong Cài đặt) thì không khai ở đây.
- Dòng số còn lại lớn hơn tồn bị tô đỏ, sửa trước khi lưu.

## Xuất trả hàng cho nhà cung cấp
Từ khoá: trả hàng nhà cung cấp, trả NCC, hàng lỗi trả lại, trả hàng hư, giao sai hàng, purchase return, return to supplier, giảm công nợ, phiếu trả hàng, PNK-TRA

| Ai dùng | Màn hình | Nút chính |
|---|---|---|
| Kho, Thu mua, Kế toán | Xuất trả nhà cung cấp (/xuat-tra-nha-cung-cap) | [[Lưu và ghi sổ phiếu trả]] |

Trả hàng lỗi, giao sai về nhà cung cấp, neo vào phiếu nhập gốc để hoàn đúng giá đã nhập.

**Các bước**
1. Mở màn, bấm nút +.
2. Chọn Nhà cung cấp (chỉ hiện nhà cung cấp có phiếu nhập trong 90 ngày).
3. Chọn Phiếu nhập gốc.
4. Chọn Lý do trả.
5. Gõ số lượng trả từng món (máy hiện số còn trả được).
6. Bấm [[Lưu và ghi sổ phiếu trả]], rồi [[Ghi sổ]].

**Vì sao bị chặn**
| Máy báo | Cách gỡ |
|---|---|
| Phiếu nhập ... chưa ghi sổ nên chưa trả hàng theo nó được | Nhập kho phiếu gốc trước |
| Số trả vượt quá số còn trả được | Mở lại phiếu lấy số mới nhất |
| Màn trả hàng nhà cung cấp chỉ mở cho kho, thu mua và kế toán | Báo quản lý cấp quyền |

**Hạch toán**
| Nợ | Có | Khi nào |
|---|---|---|
| 3311 | Tài khoản kho | Khi ghi sổ, ngược phiếu nhập gốc |

**Lưu ý**
- Một món nằm hai dòng trên phiếu nhập thì gõ số trả ở đúng dòng, mỗi dòng một giá.
- Phiếu ghi sổ ngay, tồn giảm cùng lúc. Không dùng Xuất huỷ cho hàng trả nhà cung cấp.

## Ghi sổ hoặc bỏ phiếu xuất đang chờ
Từ khoá: ghi sổ phiếu xuất, duyệt phiếu xuất huỷ, duyệt xuất dùng, phiếu chờ ghi sổ, bỏ phiếu, huỷ phiếu nháp, xoá phiếu xuất, lập nhầm phiếu

| Ai dùng | Màn hình | Nút chính |
|---|---|---|
| Quản lý kho ghi sổ; người lập bỏ phiếu | Xuất huỷ (/xuat-huy), Xuất dùng nội bộ (/xuat-dung-noi-bo) | [[Ghi sổ phiếu này]] |

Phiếu xuất dùng nội bộ nằm ở thẻ Chờ ghi sổ cho tới khi quản lý kho ghi sổ hoặc người lập bỏ phiếu. Phiếu xuất huỷ mới trừ kho ngay khi lưu; thẻ Chờ ghi sổ của Xuất huỷ chỉ còn phiếu cũ.

**Các bước ghi sổ**
1. Mở màn, chọn thẻ Chờ ghi sổ, bấm vào phiếu.
2. Xem kho, lý do hoặc mục đích, ảnh, danh sách hàng.
3. Bấm [[Ghi sổ phiếu này]]. Tồn trừ thật.

**Các bước bỏ phiếu lập sai**
1. Mở phiếu đang chờ, bấm [[Bỏ phiếu này]].
2. Ghi lý do (lập nhầm, sai kho, sai số lượng), xác nhận.

**Vì sao bị chặn**
| Máy báo | Cách gỡ |
|---|---|
| Phiếu này đã bỏ nên không ghi sổ được | Lập phiếu mới |
| Phiếu này không còn ở trạng thái bản nháp | Phiếu đã ghi sổ hoặc đã bỏ |
| Chỉ người tạo phiếu hoặc quản lý kho mới bỏ được phiếu này | Nhờ người lập hoặc quản lý kho |
| Phiếu đã ghi sổ thì phải huỷ đúng nghiệp vụ bên máy tính | Liên hệ kế toán trưởng |

**Lưu ý**
- Phiếu bỏ không bị xoá, vẫn nằm trong danh sách để tra.
- Phiếu xuất huỷ có món đã kiểm kê sau lúc lập: máy hỏi, đồng ý thì chỉ trừ món chưa kiểm, không trừ hai lần.
- Ảnh gỡ được (nút ✕ góc ảnh) khi phiếu chưa ghi sổ.

## Kiểm kê kho: tạo phiếu và đếm hàng
Từ khoá: kiểm kê, kiểm kho, đếm kho, đếm hàng tồn, phiếu kiểm kê, stock take, stocktake, inventory count, KK, kiểm tồn cuối tháng, đếm mù

| Ai dùng | Màn hình | Nút chính |
|---|---|---|
| Kho, Bếp, Cửa hàng, Kiểm kê viên | Kiểm kê (/kiem-ke) | [[Chốt phiếu]] |

Mỗi phiếu kiểm kê là một kho, một nhóm hàng. Phiếu tự lưu nên đếm được nhiều buổi.

**Các bước**
1. Mở Kiểm kê, bấm dấu +.
2. Chọn Ngày kiểm, Kho kiểm, Nhóm hàng kiểm, Vị trí kiểm nếu kho chia tủ.
3. Bấm [[Bắt đầu kiểm]].
4. Bấm [[Quét mã vạch liên tục]], hoặc gõ tên món rồi bấm + để thêm. Nhập số đếm.
5. Bấm [[Lưu lại]] giữa chừng. Đếm xong bấm [[Chốt phiếu]].

**Vì sao bị chặn**
| Máy báo | Cách gỡ |
|---|---|
| Tài khoản của bạn chưa được cấp quyền kiểm kê | Báo quản lý cấp quyền |
| Kho này đang có phiếu kiểm dở | Mở phiếu đó đếm tiếp, tránh đếm trùng |

**Lưu ý**
- Người đếm không thấy tồn trên máy (đếm mù), cứ ghi đúng số đếm.
- Món trong nhóm mà chưa đếm thì không ghi vào sổ, tồn giữ nguyên.
- Kho tổng 307 chỉ bộ phận Kho tổng 307 chốt số.
- Chốt rồi vẫn bấm [[Mở lại để sửa]] được. Lập nhầm thì bấm [[Huỷ phiếu kiểm kê này]].

## Đếm hộp, cup bánh mùa trước khi đặt thêm
Từ khoá: đếm hộp, đếm cup, hộp Panettone, hộp Tết, phiếu đếm bao bì, đang đựng bánh, in dư hộp, đặt thêm hộp

| Ai dùng | Màn hình | Nút chính |
|---|---|---|
| Kho, Sales, Bếp đang giữ hộp | Kiểm kê (/kiem-ke) | [[Chốt phiếu]] |

Có người xin mua hộp, cup bánh mùa thì hệ thống tự mở phiếu đếm cho từng kho đang giữ, chỉ đúng mấy mã được xin.

**Các bước**
1. Mở phiếu từ việc được giao, hoặc ở màn Kiểm kê.
2. Ô Số lượng thực đếm: ghi hộp, cup còn trống.
3. Ô Đang đựng bánh chưa bán: ghi hộp, cup đang có bánh. Hai ô không cộng vào nhau.
4. Đếm đủ mọi mã rồi bấm [[Chốt phiếu]]. Thu mua thấy số mới ngay.

**Lưu ý**
- Không còn cái nào thì gõ 0, đừng để trống.
- Đang đếm vẫn nhập, xuất, chuyển kho được như thường.
- Kho vừa đếm trong ba ngày thì hệ thống không mở phiếu nữa.
- Kế toán ghi sổ phiếu này như phiếu kiểm kê thường, số tồn trên sổ chỉ đổi lúc đó.

## Bếp đếm 10 món mỗi sáng: Đếm hôm nay
Từ khoá: đếm hôm nay, kiểm kê hàng ngày, không cần duyệt, kiểm kê sáng, kiểm kê bếp, 10 món, lịch xoay vòng, tin kiểm kê 7:30, bếp Pastry, bếp Baker, bếp Lab, Kho tổng 307

| Ai dùng | Màn hình | Nút chính |
|---|---|---|
| Bếp Pastry, Baker, Lab, bộ phận Kho | Kiểm kê (/kiem-ke) | Thẻ Đếm hôm nay của kho mình |

Mỗi sáng 07:30 bot gửi nhóm Zalo bếp, Kho tên 10 món cần đếm. Máy tự chọn: món đắt mỗi tuần, món rẻ mỗi tháng. Ở bếp, món tồn máy cao vô lý lên trước.

**Các bước**
1. Mở Chấm công, bấm việc Đếm 10 món. Hoặc ở Kiểm kê, bấm thẻ kho mình ở mục Đếm hôm nay.
2. Cân từng món, nhập đủ số. Trong kho hết sạch thì nhập 0.
3. Bấm [[Chốt phiếu]]. Hạn 11:00. Chốt xong là vào sổ kho luôn, không chờ ai duyệt (từ bản 1085).

**Vì sao bị chặn**
| Máy báo | Cách gỡ |
|---|---|
| Xem lại đơn vị của ... món | Số gõ khác xa mọi khi, thường là nhầm kg với gram. Sai thì bấm [[Sửa lại số]]. Đúng thì bấm [[Số đúng, chốt phiếu]] |
| Còn ... món chưa nhập số | Đếm nốt các món đó. Trong kho hết sạch thì nhập 0 |
| Đã chốt, số đếm đã lưu. Chưa vào sổ được | Bếp không phải làm gì. Kế toán xem lý do rồi ghi sổ phiếu đó |

**Lưu ý**
- Vào sổ rồi thì không sửa trên app được. Gõ sai thì báo kế toán.
- Giá vốn theo sổ kho. Thiếu ghi Nợ 1381, thừa ghi Có 3381.
- Đang đếm thì không ai thấy số tồn trên máy. Lệch thì báo giám đốc.
- Bấm lại thẻ trong ngày là mở lại phiếu đó.
- Phiếu bị huỷ hay đếm dở chưa chốt thì món đó chưa tính là đã đếm, máy chia lại.
- Có thẻ: kho nguyên liệu ba bếp, Kho tổng 307 (chỉ bộ phận Kho thấy). Kho khác lập phiếu bằng dấu +.

## Chưa đếm 10 món thì chưa Ra ca được
Từ khoá: không ra ca được, nút ra ca màu xám, còn 1 việc, chưa đếm xong, đếm 10 món, đếm hôm nay, việc của ca, chấm công bếp, chấm công kho

| Ai dùng | Màn hình | Nút chính |
|---|---|---|
| Bếp Pastry, Baker, Lab, bộ phận Kho | Chấm công (/cham-cong), thẻ Việc của ca | Việc Đếm 10 món |

Từ bản 1146, phiếu Đếm hôm nay là việc phải làm trong ca. Một người đếm xong là cả bộ phận Ra ca được. Người Lab đếm Kho Lab.

**Các bước**
1. Vào ca xong, mở Chấm công, bấm việc Đếm 10 món trong thẻ Việc của ca. Phiếu của kho mình mở ra.
2. Nhập đủ số cho các món, bấm [[Chốt phiếu]].
3. Quay lại Chấm công, nút [[Ra ca]] đổi màu cam.

**Vì sao bị chặn**
| Máy báo | Cách gỡ |
|---|---|
| ... chưa đếm xong 10 món hôm nay | Bấm việc Đếm 10 món, nhập đủ số, bấm [[Chốt phiếu]] |
| Phiếu Đếm hôm nay không bỏ bớt món | Trong kho hết sạch thì nhập 0. Đừng nhập 0 khi chưa đếm, vì tồn trên máy đổi ngay |

**Lưu ý**
- Việc này không có nút Không làm được.
- Ca qua đêm của hôm trước, hoặc hôm nay kho không có món đến hạn, thì không bị giữ lại.
- Quản lý tắt ở Cài đặt nhân sự, Công việc, công tắc Đếm 10 món mới được Ra ca.

## Ghi sổ phiếu kiểm kê và chọn lý do chênh lệch
Từ khoá: ghi sổ kiểm kê, chốt kiểm kê, điều chỉnh tồn, lý do chênh lệch, lệch tồn, hao hụt, stock reconciliation, PKK, giá vốn kiểm kê, tồn đầu kỳ, opening stock

| Ai dùng | Màn hình | Nút chính |
|---|---|---|
| Quản lý kho, Giám đốc | Kiểm kê (/kiem-ke) | [[Ghi sổ vào phần mềm]] |

Ghi sổ là lúc tồn trên máy đổi theo số đếm. Máy lập phiếu điều chỉnh (PKK) và nộp luôn.

Dành cho phiếu lập tay. Phiếu Đếm hôm nay tự vào sổ khi bếp chốt, trừ khi máy báo chưa ghi được.

**Các bước**
1. Mở phiếu đã chốt, bấm [[Ghi sổ vào phần mềm]].
2. Chọn Kiểu ghi sổ: Điều chỉnh tồn (kiểm kê định kỳ) hoặc Tồn đầu kỳ (lần đầu đưa số lên máy).
3. Kiểm tra Tài khoản đối ứng chênh lệch và Trung tâm chi phí.
4. Mục Cần điền giá vốn: gõ giá mua 1 đơn vị (chưa VAT) cho món máy chưa biết giá.
5. Mục Lệch so với máy: chọn lý do cho từng món lệch.
6. Bấm [[Tạo phiếu điều chỉnh và nộp]], rồi [[Ghi sổ ngay]].

**Vì sao bị chặn**
| Máy báo | Cách gỡ |
|---|---|
| Còn ... món chưa có giá vốn | Điền giá ở mục Cần điền giá vốn |
| Còn ... món lệch chưa chọn lý do | Chọn đủ lý do |
| Chọn tài khoản đối ứng chênh lệch trước đã | Chọn tài khoản |

**Hạch toán**
| Nợ | Có | Khi nào |
|---|---|---|
| Tài khoản kho (thừa) hoặc tài khoản đối ứng (thiếu) | Bên còn lại | Khi Ghi sổ ngay |

Tài khoản đối ứng do kế toán chọn. Máy gợi ý theo lần trước của kho đó, chưa có thì mặc định của công ty. Tồn đầu kỳ nhớ riêng.

**Lưu ý**
- Ghi sổ xong không sửa bằng app được. Sai thì báo kế toán trưởng.
- Lý do lệch: thiếu hàng chọn lý do bên thiếu, thừa chọn bên thừa.

## Ghi sổ kiểm kê báo thiếu hàng, số đếm vào sổ lúc nào
Từ khoá: không ghi sổ được kiểm kê, âm kho khi kiểm kê, bán xuất sau lúc đếm nhiều hơn số đếm, ghi sổ các món còn lại, giờ chốt đếm, cuối ngày kiểm

| Ai dùng | Màn hình | Nút chính |
|---|---|---|
| Kế toán, Quản lý kho | Kiểm kê (/kiem-ke) | [[Ghi sổ các món còn lại]] |

**Số đếm vào sổ lúc nào**
- Chốt phiếu trong đúng ngày kiểm: theo giờ chốt.
- Chốt phiếu sau ngày kiểm: theo tồn cuối ngày kiểm (23:59).
- Giờ bấm ghi sổ không ảnh hưởng. Hàng nhập, xuất sau mốc đó giữ nguyên.

**Máy báo món bán, xuất sau lúc đếm nhiều hơn số đếm**
1. Bấm [[Xem món thiếu và cách xử lý]] để đọc danh sách món. Thường là hàng về sau lúc đếm mà chưa có phiếu nhập hoặc phiếu chuyển.
2. Lập đủ phiếu, đúng ngày giờ hàng về, rồi ghi sổ lại.
3. Đếm sai thì mở lại phiếu và sửa số đếm.
4. Chưa lập kịp phiếu thì bấm [[Ghi sổ các món còn lại]]. Món thiếu phiếu giữ tồn máy, chờ lần đếm sau. Số đã đếm nằm ở ghi chú của dòng.

## Vì sao bị chặn "Đang có phiếu kiểm kê mở trên những mặt hàng này"
Từ khoá: phiếu kiểm kê đang mở, khoá kiểm kê, không ghi sổ được vì đang kiểm, bị khoá mã hàng, đang đếm kho, freeze

| Ai dùng | Màn hình | Nút chính |
|---|---|---|
| Mọi bộ phận | Kiểm kê (/kiem-ke) | [[Ghi sổ vào phần mềm]] |

Phiếu kiểm kê ở trạng thái Đang kiểm, Chờ duyệt hoặc Đã chốt sẽ khoá các mã trong phiếu ở đúng kho đó. Nhập, xuất, điều chuyển chạm mã đó bị chặn, câu báo kèm tên món và kho.

Phiếu đã chốt (Chờ duyệt, Đã chốt) chỉ chặn chứng từ từ giờ chốt trở về trước. Hàng nhập, chuyển về sau giờ chốt vẫn lập phiếu bình thường. Chốt phiếu sau ngày kiểm thì giờ chốt tính là cuối ngày kiểm.

**Các bước gỡ**
1. Mở Kiểm kê, tìm phiếu của kho đó đang kiểm dở hoặc đã chốt.
2. Đếm xong, nhờ quản lý ghi sổ phiếu kiểm. Lập nhầm thì huỷ phiếu.
3. Quay lại lưu chứng từ, lúc này lưu được ngay.

**Lưu ý**
- Khoá chỉ hiệu lực trong 2 ngày kể từ ngày kiểm.
- Lý do khoá: ghi sổ lúc đang đếm thì số chênh lệch không còn đúng với thời điểm nào.

## Tra tồn kho
Từ khoá: tồn kho, xem tồn, tra tồn, còn bao nhiêu, kho còn hàng không, stock, stock balance, inventory, tồn âm, cận hạn, giá trị tồn

| Ai dùng | Màn hình | Nút chính |
|---|---|---|
| Mọi bộ phận | Tồn kho (/ton-kho) | Ô Kho |

Xem mỗi món còn bao nhiêu ở từng kho.

**Các bước**
1. Mở Tồn kho, bấm ô Kho để chọn kho.
2. Gõ tên hoặc mã hàng, hoặc quét mã vạch.
3. Lọc bằng chip nhóm hàng; chip Cận hạn và Tồn âm hiện khi có.
4. Bấm vào một món để xem tồn theo từng kho và các lô còn hàng.

**Lưu ý**
- Dòng tóm tắt cho biết số mã và tổng của bộ lọc đang chọn.
- Giá trị tồn chỉ hiện với người được xem giá.
- Danh sách dài thì gõ ô tìm để thu hẹp.
- Muốn biết hàng bếp đang ở chặng nào thì dùng Tồn kho theo chặng.

## Nhận tin tồn kho dưới mức và khai mức tối thiểu
Từ khoá: tồn kho dưới mức, tồn thấp, sắp hết hàng, mức tối thiểu, mức đặt lại, reorder level, tin Zalo kho 7 giờ, nhắc mua hàng, cảnh báo hết hàng

| Ai dùng | Màn hình | Nút chính |
|---|---|---|
| Thủ kho, thu mua | Desk: Mặt hàng; nhóm Zalo kho | [[desk:Lưu]] |

07:00 mỗi sáng máy gửi một tin mỗi kho: món có tồn thấp hơn mức tối thiểu đã khai cho kho đó.

**Các bước**
1. Trên Desk mở Mặt hàng cần theo dõi.
2. Ở bảng mức đặt lại theo kho, thêm dòng: chọn kho, gõ mức tối thiểu.
3. Bấm [[desk:Lưu]].
4. Nhờ quản trị tích tin Tồn kho dưới mức tối thiểu (07:00) cho nhóm Zalo kho.
5. Sáng hôm sau đọc tin hoặc xem trong Chuông thông báo, bấm [[Mở]] để lập yêu cầu mua hoặc chuyển hàng từ kho khác.

**Lưu ý**
- Món chưa khai mức hoặc mức bằng 0 thì máy không xét.
- Tin kê tên hàng, số tồn, đơn vị và mức tối thiểu, tối đa 8 món rồi ghi thêm số món khác.
- Tin cho Kho không có số tiền.
- Mức tối thiểu bao nhiêu: việc này do giám đốc quyết.
<!-- kiểm: tên tiếng Việt trên Desk của bảng mức đặt lại theo kho (Item Reorder) và ô mức (warehouse_reorder_level) chưa đối chiếu bản dịch site; ai được sửa Mặt hàng cũng chưa kiểm -->
<!-- kiểm: nút Mở trong tin trỏ tới trang tạo Yêu cầu vật tư mới trên Desk, chưa kiểm người kho có quyền mở -->

## Tồn kho theo chặng và hàng nằm sai kho
Từ khoá: tồn theo chặng, chặng, nguyên liệu, bán thành phẩm, BTP sơ cấp, BTP sẵn sàng, thành phẩm, sai kho, chuyển về đúng kho, chưa phân chặng, tồn bếp

| Ai dùng | Màn hình | Nút chính |
|---|---|---|
| Bếp, Kế toán giá thành, Kho | Tồn kho theo chặng (/ton-kho-theo-chang) | [[Lập phiếu nháp]] |

Màn này cho biết hàng của bếp đang ở chặng nào: Nguyên liệu, BTP sơ cấp, BTP sẵn sàng, Thành phẩm.

**Các bước**
1. Mở Tồn kho theo chặng, chọn bếp: Cả hai bếp, Pastry hoặc Baker.
2. Bấm chip chặng để lọc; chip Chưa phân chặng là món chưa gắn chặng.
3. Chip Sai kho liệt kê món nằm ở kho không đúng chặng.
4. Ở món sai kho, bấm [[Chuyển về ...]], rồi [[Lập phiếu nháp]].

**Lưu ý**
- Phiếu chuyển lập ra là NHÁP, chuyển hết số nằm sai. Quản lý xem lại trên máy tính rồi mới ghi sổ.
- Máy chỉ nhắc, không chặn hàng nằm sai kho.

## Đơn Hàng tặng tự trừ kho từ 01/01/2027
Từ khoá: hàng tặng trừ kho, xuất kho hàng tặng, giá vốn hàng tặng, 64181, phiếu xuất hàng tặng, chờ giá vốn, trừ bù hàng tặng

| Ai dùng | Màn hình | Nút chính |
|---|---|---|
| Kế toán, Quản lý cửa hàng | Hoá đơn chưa trừ kho (/hoa-don-chua-tru-kho) | [[Trừ bù]] |

Giám đốc duyệt và đơn ghi sổ xong thì máy trừ kho của điểm bán, giá mua vào 64181. Không ai phải lập phiếu xuất.

- Bộ sản phẩm trừ theo từng món trong bộ. Món nước pha tại quầy trừ nguyên liệu theo công thức như lúc bán.
- Kho chưa có hàng, hoặc điểm bán chưa khai kho: đơn vẫn ghi sổ. Máy trừ phần đang có, hàng về thì trừ nốt. Phiếu trừ bù ghi Nợ 64181, Có tài khoản kho điểm bán.
- Đơn còn chờ nằm ở Hoá đơn chưa trừ kho, chung với đơn bán, có ghi lý do.
- Huỷ đơn thì hàng về lại kho.
- Đơn ghi trước 01/01/2027 giữ nguyên, máy không trừ bù.

**Đổi ngày hoặc tắt**

Mở [[Cài đặt]], tab Bán hàng, mục tự động hoá: ô Hàng tặng xuất kho thật và ô Hàng tặng xuất kho từ ngày. Tắt thì đơn tặng chỉ ghi thuế và chờ giá vốn. Đơn đã ghi sổ không đổi.

## Hoá đơn chưa trừ kho và trừ bù
Từ khoá: hoá đơn chưa trừ kho, chưa trừ kho, trừ bù, trừ kho bù, trừ kho sau, bán khi kho chưa có hàng, đã trừ một phần, phiếu bù, giá vốn hoá đơn bán

| Ai dùng | Màn hình | Nút chính |
|---|---|---|
| Kế toán, Quản lý cửa hàng, Giám đốc (Sales chỉ xem) | Hoá đơn chưa trừ kho (/hoa-don-chua-tru-kho) | [[Trừ bù]] |

Hoá đơn bán lúc kho điểm bán chưa có hàng vẫn ghi sổ doanh thu. Máy trừ ngay món đang có; món còn thiếu tự trừ bù khi hàng về kho điểm bán, và quét lại mỗi giờ. Đơn sỉ trừ ở kho đã chọn.

**Các bước trừ bù tay**
1. Mở Hoá đơn chưa trừ kho, lọc theo điểm bán, khoảng ngày, chip trạng thái.
2. Chip [[Kho đủ để trừ bù]] là hoá đơn trừ được ngay.
3. Bấm [[Trừ bù]] trên từng hoá đơn, hoặc [[Trừ bù cả điểm này]].

**Xuất Excel cả tháng**
- Chọn [[Tháng này]], bấm [[Xuất Excel N]]: tệp có đủ mọi hoá đơn của tháng.
- Màn hiện 500 hoá đơn mỗi lượt, bấm [[Xem thêm N hoá đơn]] để hiện thêm.

**Vì sao bị chặn**
| Máy báo | Cách gỡ |
|---|---|
| Chỉ kế toán, quản lý cửa hàng hoặc giám đốc được bấm trừ bù | Nhờ người có quyền |
| Điểm bán ... chưa khai kho xuất | Báo quản trị hệ thống khai kho cho điểm bán |
| Chưa trừ bù được | Kho chưa đủ hàng, chờ hàng về |

**Hạch toán**
| Nợ | Có | Khi nào |
|---|---|---|
| 632 Giá vốn hàng bán | Tài khoản kho điểm bán | Mỗi lần trừ bù (máy lập phiếu PXD gắn hoá đơn) |

**Lưu ý**
- Chip trạng thái: Chưa trừ kho, Đã trừ một phần, Đã trừ bù, Phiếu bù bị gỡ tay. Chip tồn: Kho đủ để trừ bù, Kho đủ một phần, Kho chưa có hàng.
- Trang đặt bánh web không trừ thêm lần nữa vì đã giữ hàng lúc lưu hoá đơn.

## Món nước pha tại quầy trừ nguyên liệu theo công thức
Từ khoá: món nước, đồ uống, pha chế, trừ nguyên liệu theo công thức, công thức món, BOM, không theo dõi tồn kho, NU, cheesefoam, sữa yến mạch, bán thành phẩm pha tại quầy, trừ thẳng nguyên liệu, kho nguồn, kho đích, không triển khai

| Ai dùng | Màn hình | Nút chính |
|---|---|---|
| Kế toán | Desk: Vagabond Settings, công thức (BOM) của món | [[Lưu]] |

Món có công thức thì bấm Bill bán là máy trừ thẳng nguyên liệu, không cần lệnh sản xuất.

**Các bước (kế toán làm một lần)**
1. Mở công thức mặc định của món, tab BOM Configuration, ô Kho nguồn mặc định chọn kho điểm bán pha món (ví dụ Kho D1 - TV), bấm [[Lưu]]. Ô kho khác, ô ĐMNVL ảo để trống.
2. Mở Vagabond Settings, mục Hạch toán kho, ô Trừ nguyên liệu theo công thức từ ngày, chọn ngày bắt đầu.
3. Từ ngày đó, ngừng phiếu xuất gộp nguyên liệu pha chế cuối tháng.

**Hạch toán**
| Nợ | Có | Khi nào |
|---|---|---|
| 632 Giá vốn hàng bán | Kho điểm bán | Khi hoá đơn ghi sổ (phiếu PXD gắn hoá đơn) |

**Lưu ý**
- Bán thành phẩm có công thức ghi kho nguồn là kho điểm bán (pha tại quầy: Cheesefoam, bình phin...) được bung ra nguyên liệu, kể cả khi bật theo dõi tồn. Không lập lệnh sản xuất các mã này.
- Bán thành phẩm từ Lab, Pastry trừ tồn kho điểm bán, bếp lập phiếu chuyển sang.
- Ô Không triển khai máy tự đặt khi lưu (pha tại quầy: trống; Lab, Pastry: tích).
- Nước lọc không trừ.
- Khách đổi sữa: thêm dòng Thay Sữa Yến Mạch sau ly đó, máy trừ sữa yến mạch thay sữa tươi.
- Thiếu nguyên liệu vẫn bán, máy trừ bù khi hàng về.

## Lô hàng và hạn sử dụng khi nhập, xuất kho
Từ khoá: lô, lô hàng, batch, mẻ, quản lý theo mẻ, hạn sử dụng, HSD, hết hạn, cận hạn, FEFO, gói số seri và lô, lô quá hạn, hạn dùng tối thiểu

| Ai dùng | Màn hình | Nút chính |
|---|---|---|
| Kho, Bếp, Kế toán | Nhập kho (/nhap-kho), Tồn kho (/ton-kho) | Không có |

Từ 30/09/2026 tiệm tắt quản lý theo lô cho toàn bộ mã hàng. Nhập, xuất, sản xuất, kiểm kê không cần chọn lô.

**Lưu ý**
- Màn Nhập kho chỉ hiện ô Hạn sử dụng cho món còn quản lý theo lô.
- Tồn cũ ở các lô cũ coi là tồn chung của mã. Chứng từ cũ có lô giữ nguyên.
- Huỷ chứng từ cũ có lô có thể báo lỗi: liên hệ kế toán trưởng.
- Còn gặp câu "Vui lòng thêm Gói Số seri và Lô" thì mã đó vẫn bật lô: báo quản trị hệ thống hoặc kế toán, không tự sửa.
- Hạn dùng ngắn hoặc quá hạn lúc nhận chỉ bị nhắc, không chặn.
- Bật lại lô cho mã nào do giám đốc quyết.

## Cây kho: kho nào dùng cho việc gì
Từ khoá: cây kho, danh sách kho, kho nào, kho tổng 307, kho D1, kho NVHTN, kho Sales Online, kho bếp, kho nguyên liệu bếp, kho thành phẩm, kho Lab, kho phụ trách, warehouse

| Ai dùng | Màn hình | Nút chính |
|---|---|---|
| Mọi bộ phận | Kho hàng (/tra-cuu-kho-hang) | Không có |

Mỗi kho trên máy ứng với một nơi giữ hàng thật.

| Kho | Dùng cho |
|---|---|
| Kho tổng 307 (307/1 Nguyễn Văn Trỗi) | Nguyên liệu mua về, bộ phận kho giữ |
| Pastry, Baker: Nguyên liệu | Nguyên liệu và bán thành phẩm của bếp; lệnh sản xuất rút từ đây |
| Pastry, Baker: Thành phẩm | Bánh làm xong |
| Kho Lab | Bếp nghiên cứu Sonneto Lab |
| Kho D1 (9 Trần Cao Vân), Kho NVHTN (21 Phạm Ngọc Thạch), Kho Sales Online | Kho điểm bán, bánh từ kho Thành phẩm chuyển ra |

**Lưu ý**
- Hai kho BTP sơ cấp và BTP sẵn sàng đã tắt từ 28/08/2026.
- Mỗi tài khoản có ô Kho phụ trách. Cần thêm kho thì báo quản trị hệ thống khai ở màn Người dùng.
- Máy không chặn chuyển hàng giữa các kho, chỉ nhắc khi hàng nằm sai chặng.

## Mã chứng từ kho: PNK, PDC, PXD, PKK là gì
Từ khoá: mã phiếu, mã chứng từ, số phiếu, PNK, PNK-TRA, PDC, PXD, PKK, PSX, KK, YCDC, YCXD, DMH, HDM, PGH, HDB, tiền tố phiếu, naming series, MAT-STE

| Ai dùng | Màn hình | Nút chính |
|---|---|---|
| Mọi bộ phận | Mọi màn kho | Không có |

Mã có dạng MÃ-NĂM-SỐ, ví dụ PNK-2026-00054. Nhìn tiền tố là biết loại phiếu.

| Mã | Phiếu |
|---|---|
| DMH | Đơn mua hàng |
| PNK | Phiếu nhập kho mua hàng |
| PNK-TRA | Phiếu trả hàng nhà cung cấp |
| HDM | Hoá đơn mua |
| YCDC / YCXD | Yêu cầu điều chuyển / Yêu cầu xuất dùng |
| PDC | Phiếu điều chuyển kho |
| PXD | Phiếu xuất dùng: xuất huỷ, xuất dùng nội bộ, xuất phục vụ bán hàng, phiếu trừ bù |
| PSX | Phiếu sản xuất |
| KK | Phiếu kiểm kê trên app (phiếu đếm) |
| PKK | Phiếu điều chỉnh tồn khi ghi sổ kiểm kê |
| PGH | Phiếu giao hàng của đơn sỉ (làm ở Đơn sỉ web); trên Desk gọi là Phiếu xuất kho |
| HDB | Hoá đơn bán |

**Lưu ý**
- Phiếu tạo trước 03/08/2026 còn mang mã cũ của ERPNext (MAT-STE, MAT-PRE...), vẫn dùng bình thường.
- Xuất huỷ và xuất dùng cùng mã PXD; phân biệt bằng màn đã lập phiếu.

## Các câu chặn hay gặp khi ghi sổ phiếu kho
Từ khoá: lỗi ghi sổ phiếu kho, thiếu hàng, không đủ hàng, tồn âm, vượt tồn, thiếu lô, tài khoản chi phí, không có quyền xuất kho, lỗi phiếu xuất, chưa đủ hàng để chuyển

| Ai dùng | Màn hình | Nút chính |
|---|---|---|
| Mọi bộ phận | Các màn Xuất kho, Nhập kho, Kiểm kê | Không có |

Tiệm không cho tồn âm, nên mọi phiếu kho đều kiểm tồn trước khi ghi sổ.

**Vì sao bị chặn**
| Máy báo | Cách gỡ |
|---|---|
| Số lượng xuất vượt quá tồn kho: mã (tồn ..., xuất ...) | Sửa số, chuyển hàng về kho này trước, hoặc kiểm kê lại |
| Kho ... không đủ ... để trừ: còn thiếu ... | Câu báo nói kho nào còn mã đó, chuyển phần thiếu rồi bấm lại |
| Đang có phiếu kiểm kê mở trên những mặt hàng này | Xem mục "Đang có phiếu kiểm kê mở" |
| Vui lòng thêm Gói Số seri và Lô | Mã vẫn bật lô, báo quản trị hệ thống hoặc kế toán |
| Chưa có tài khoản chi phí nào để ghi giá trị hàng huỷ, nhờ kế toán khai thêm | Báo kế toán |
| Tài khoản của bạn chưa được cấp quyền xuất kho | Báo quản lý cấp quyền |
| Kho này không nằm trong các kho bạn phụ trách | Báo quản trị hệ thống khai Kho phụ trách |
| Phiếu đã ghi sổ thì phải huỷ đúng nghiệp vụ bên máy tính | Liên hệ kế toán trưởng |
| Phiếu chưa có dòng hàng nào có số lượng lớn hơn 0 | Gõ số lượng cho ít nhất một dòng |
| ... chưa đủ hàng để chuyển: ... | Xem mục "Nhận hàng điều chuyển không được vì kho xuất chưa đủ hàng" |

## Điền nhanh phiếu điều chuyển
Từ khoá: điền nhanh, điền theo yêu cầu, yêu cầu sản xuất cửa hàng, món hay chuyển, chuyển bánh ra cửa hàng, bếp giao cửa hàng, 307 chuyển bếp, tự điền phiếu chuyển

| Ai dùng | Màn hình | Nút chính |
|---|---|---|
| Bếp, Kho | Xuất điều chuyển (/xuat-dieu-chuyen), nút + | [[Điền theo yêu cầu của cửa hàng]] |

Chọn kho xong, máy điền sẵn món cần chuyển.

**Các bước**
1. Mở Xuất điều chuyển, bấm nút +, chọn Kho xuất và Kho nhận.
2. Bếp giao cửa hàng: chọn chip ngày, bấm [[Điền theo yêu cầu của cửa hàng]]. Máy cộng phần chưa giao của các Phiếu yêu cầu sản xuất, theo món.
3. Kho 307 chuyển bếp: món bếp còn thiếu đã điền sẵn, số tròn chai, tròn bao. Món không giao thì bấm dấu X. Thêm món: nút Thêm ... món hay chuyển.
4. Sửa số theo hàng thực giao. Món để 0 tự bỏ khi ghi sổ.
5. Bấm [[Ghi sổ phiếu chuyển]].

**Vì sao bị chặn**
| Máy báo | Cách gỡ |
|---|---|
| Không thấy nút Điền theo yêu cầu của cửa hàng | Cửa hàng chưa lập Phiếu yêu cầu sản xuất cho ngày đó, hoặc đã giao đủ |
| Các món cửa hàng xin chưa có tồn ở kho xuất | Hoàn tất lệnh sản xuất trước, hoặc chọn đúng kho thành phẩm |
| Có món vượt tồn | Sửa số bằng tồn |
| Không thấy món điền sẵn cho bếp | Bếp không thiếu, hoặc đã bấm [[Bỏ các món này]]: bấm nút Điền ... món bếp còn thiếu |

**Lưu ý**
- Món điền sẵn không cần chọn phiếu yêu cầu. Phần chưa giao hiện lại ở phiếu kế tiếp.
- Ghi sổ xong, phần đã giao tự trừ khỏi phiếu yêu cầu. Bấm [[Bỏ nối]] nếu không muốn nối.
- Cửa hàng lập Phiếu yêu cầu sản xuất ở màn Đặt hàng. Món hay chuyển là món đã chuyển từ hai lần trong 30 ngày.

## Nhận một chuyến hàng gồm nhiều phiếu nhập kho
Từ khoá: nhận gộp, nhiều phiếu, một chuyến, theo nhà cung cấp, gom phiếu, xác nhận một lần, phiếu nháp quá hạn, quá hạn

| Ai dùng | Màn hình | Nút chính |
|---|---|---|
| Thủ kho | Nhập kho (/nhap-kho), thẻ Chờ nhận | [[Xác nhận nhập kho]] |

Nhà cung cấp giao một chuyến cho nhiều đơn mua thì đếm và xác nhận một lần cho tất cả phiếu.

**Các bước**
1. Mở Nhập kho, thẻ [[Chờ nhận]], chip [[Theo nhà cung cấp]] (mặc định). Mỗi dòng là một nhà cung cấp, ghi số phiếu và số món.
2. Chạm dòng nhà cung cấp. Màn đếm hiện các phiếu nối nhau, mỗi phiếu có đầu mục và nút [[Có trong chuyến]].
3. Phiếu không giao lần này thì bấm nút đó thành [[Không về lần này]].
4. Đếm, sửa số, đánh dấu Đã đếm như nhận một phiếu. Món không về thì để 0.
5. Bấm [[Xác nhận nhập kho]] một lần. Máy ghi từng phiếu có số; phiếu nào lỗi thì chưa phiếu nào được nhập.

**Vì sao bị chặn**
| Máy báo | Cách gỡ |
|---|---|
| Chưa nhập kho phiếu nào trong chuyến này vì phiếu ... chưa ghi được | Sửa dòng của phiếu đó, hoặc để 0, hoặc bấm Không về lần này, rồi xác nhận lại |
| Phiếu vừa được sửa | Quay lại, mở lại chuyến |

**Lưu ý**
- Phiếu nháp lập quá 7 ngày có chip đỏ Quá hạn. Ở màn nhận gộp, phiếu quá hạn mặc định Không về lần này. Thu mua lọc bằng chip [[Quá 7 ngày]] để dọn.
- Ảnh hàng và biên bản đính một lần, gắn cho mọi phiếu của chuyến.
- Muốn mở từng phiếu như cũ thì chọn chip [[Từng phiếu]].

## Nhận hàng điều chuyển không được vì kho xuất chưa đủ hàng
Từ khoá: nhận hàng không được, kho xuất chưa đủ hàng, chưa đủ hàng để chuyển, Đã nhận hàng, yêu cầu điều chuyển nội bộ, giao một phần, còn thiếu

| Ai dùng | Màn hình | Nút chính |
|---|---|---|
| Kho xuất; bếp, cửa hàng (bên nhận) | Yêu cầu điều chuyển nội bộ (/phan-he-dat-hang) | [[Soạn hàng (kho xuất)]] |

Kho xuất ghi sổ một lần lúc chuyển. Bên nhận không lập phiếu, chỉ đếm hàng ở Hàng chuyển về kho tôi. Nút Đã nhận hàng cũ đã bỏ vì trừ kho lần hai.

**Các bước**
1. Mở phiếu yêu cầu, xem từng món: Đã giao, Còn thiếu, kho xuất còn bao nhiêu, kho nào khác đang có.
2. Kho xuất còn hàng: kho bấm [[Soạn hàng (kho xuất)]], máy điền phần còn thiếu.
3. Kho xuất hết: bấm [[Xin từ kho đang có hàng]], chọn kho. Máy lập phiếu mới gửi kho đó và bớt đúng phần đó ở phiếu này.
4. Không cần nữa: người xin bấm [[Thu lại phần chưa giao]].

**Vì sao bị chặn**
| Máy báo | Cách gỡ |
|---|---|
| Có món vừa được giao đủ trong lúc xem phiếu | Mở lại phiếu lấy số mới |
| Chỉ người giữ kho xuất mới báo không giao được | Nhờ kho xuất |

**Lưu ý**
- Món làm xong mà sổ chưa có: bếp hoàn tất lệnh sản xuất trước, rồi kho mới chuyển được.

## Hỏi lại khi còn dòng chưa đánh dấu Đã đếm lúc nhập kho
Từ khoá: Đã đếm, tick, vòng tròn, nhập kho, nhận hàng, xác nhận nhập kho, chưa đánh dấu, nhập nhầm món chưa về

| Ai dùng | Màn hình | Nút chính |
|---|---|---|
| Kho | Nhập kho (phiếu chờ nhập) và Nhận hàng theo đơn mua | Xác nhận nhập kho, Xác nhận nhận hàng |

Từ v694 (giám đốc chốt 26/11/2026, Kho báo hai món không bấm dấu vẫn được nhập).

**Trước đây:** vòng tròn bên phải mỗi món không có chữ. Nhiều người hiểu không bấm vòng là không nhập món đó, nhưng hệ thống nhập mọi món có ô Số lượng thực nhận lớn hơn 0 (ô này điền sẵn bằng số còn lại), kể cả món chưa bấm vòng.
**Từ nay:**
- Vòng tròn có chữ **Đã đếm** và dòng giải thích đầu màn: vòng chỉ để đánh dấu món đã đếm xong; hệ thống nhập theo ô Số lượng thực nhận.
- Bấm Xác nhận nhập kho (hoặc Xác nhận nhận hàng) mà còn món chưa đánh dấu Đã đếm và số lượng lớn hơn 0: hiện danh sách các món đó kèm số lượng và đơn vị sẽ nhập.
- Nút chính là **Quay lại kiểm**. Muốn nhập luôn thì phải bấm đúng nút **Xác nhận nhập cả các dòng chưa đánh dấu**.

**Bạn cần làm:** đếm tới đâu bấm Đã đếm tới đó. Món không về thì bấm − cho về 0 (bấm − hay sửa số cũng tự đánh dấu Đã đếm). Thấy danh sách hỏi lại thì quay lại kiểm từng món trong danh sách.

## Thiết bị và bảo trì: vệ sinh, báo hỏng, sửa tủ đông, tủ mát, máy lạnh
Từ khoá: bảo trì, vệ sinh tủ, tủ đông, tủ mát, máy lạnh, dàn nóng, dàn lạnh, báo hỏng, gọi thợ, sửa máy, tem QR, hạn vệ sinh

| Ai dùng | Màn hình | Nút chính |
|---|---|---|
| Kho, quản lý cửa hàng, bếp; ai thấy máy hỏng | Kiểm kê > Thiết bị và bảo trì (/thiet-bi-va-bao-tri) | [[Đã vệ sinh]], [[Báo hỏng]], [[Đã sửa]] |

Mỗi máy một dòng, máy tự tính hạn vệ sinh kế tiếp từ lần vệ sinh cuối.

**Các bước**
1. Khai máy một lần: bấm [[＋ Thêm máy]], chọn loại, điểm, bộ phận dùng, ghi lần vệ sinh trước nếu nhớ. Bấm [[In tem QR]], dán tem lên máy. Máy lạnh khai hai dòng: loại Máy lạnh cho dàn lạnh trong phòng, loại Dàn nóng cho cục nóng ngoài trời, mỗi dòng một tem.
2. Vệ sinh xong: quét tem hoặc mở máy, bấm [[Đã vệ sinh]], chụp ảnh trước, ảnh sau cùng một góc, bấm lưu.
3. Máy hỏng: ai cũng quét tem được, bấm [[Báo hỏng]], chọn máy bị gì. Kho và nhóm Zalo của bộ phận dùng máy nhận tin ngay.
4. Thợ sửa xong: Kho bấm [[Đã sửa]], ghi chi phí, chọn thợ, nối Đề nghị chi nếu có.

**Lưu ý**
- Chu kỳ mặc định: tủ đông, tủ mát 30 ngày, máy lạnh (dàn lạnh) 60 ngày, dàn nóng 90 ngày. Sửa ở [[Sửa máy]]. Ghi 0 là không nhắc lịch.
- Tiền trả thợ vẫn lập Đề nghị chi như cũ. Ô chi phí chỉ để xem chi phí sửa năm của từng máy.
- Nhắc Zalo 06:00 và Việc cần làm chỉ chạy khi giám đốc bật việc Vệ sinh, sửa tủ đông, tủ mát, máy lạnh ở Cài đặt tự động hoá. Quá hạn 1 ngày nhắc nhóm bộ phận dùng máy, 3 ngày nhắc Ban giám đốc.

## Báo máy hỏng ngay trong Kiểm kê
Từ khoá: báo máy hỏng, máy hư, tủ hỏng, chuyển hàng sang tủ khác, còn bảo hành, hay hỏng

| Ai dùng | Màn hình | Nút chính |
|---|---|---|
| Ai thấy máy hỏng (Kho, bếp, quầy) | Kiểm kê > Báo máy hỏng | chọn máy, [[Báo hỏng]] |

Không cần tìm tem QR: mở Kiểm kê, bấm ô Báo máy hỏng, chọn máy trong danh sách (có ảnh, có ô tìm), ghi máy bị gì rồi lưu.

**Các bước**
1. Kiểm kê > [[Báo máy hỏng]], chọn máy.
2. Ghi máy bị gì, chụp ảnh nếu có.
3. Máy là tủ lạnh, tủ đông: chọn [[Còn hàng, cần chuyển]] hoặc [[Không còn hàng]]. Chọn còn hàng thì tin Zalo gửi nhóm bộ phận dùng máy ghi rõ trong tủ còn hàng, bộ phận đó chuyển hàng sang tủ khác ngay.
4. Bấm lưu. Kho và nhóm Zalo của bộ phận dùng máy nhận tin ngay.

**Lưu ý**
- Máy còn hạn bảo hành thì màn hiện thẻ đỏ "Còn bảo hành tới ...": gọi hãng trước khi gọi thợ ngoài. Tin Zalo cũng ghi còn bảo hành.
- Máy hỏng từ 3 lần trong 90 ngày thì dòng máy có chip Hay hỏng; màn chi tiết máy ghi số lần hỏng và số giờ máy đứng 90 ngày gần nhất, để Kho cân nhắc thay máy.

## Thêm máy bằng ảnh tem, lọc theo nhóm máy, các bước vệ sinh
Từ khoá: ảnh tem, đọc tem, hãng, model, công suất, số seri, bảo hành, nhóm máy, lò nướng, dụng cụ làm bánh, bước vệ sinh, bộ phận dùng máy

| Ai dùng | Màn hình | Nút chính |
|---|---|---|
| Kho | Kiểm kê > Thiết bị và bảo trì | [[＋ Thêm máy]], chip nhóm máy |

**Các bước**
1. Bấm [[＋ Thêm máy]]. Chụp ô Ảnh máy, rồi chụp ô Ảnh tem (tem thông số dán trên máy).
2. App tự đọc tem, điền sẵn hãng, model, công suất, số seri, bảo hành. Ô điền sẵn có viền xanh và chữ "từ tem": kiểm lại, sửa nếu sai.
3. Chọn loại máy (theo nhóm: Tủ lạnh, tủ đông; Máy lạnh; Lò nướng; Máy bếp; Máy pha chế; Dụng cụ làm bánh; Khác). Loại chưa có thì chọn nhóm Khác và gõ tên loại.
4. Chọn Bộ phận dùng máy: danh sách lấy đúng các bộ phận đã khai ở Nhân sự (Cài đặt chấm công > Bộ phận). Bộ phận mới khai ở đó thì hiện ở đây.
5. Lưu, in tem QR như cũ.

**Lưu ý**
- Danh sách máy có chip Nhóm máy để lọc, bấm sổ ra các nhóm (tủ lạnh, lò nướng, máy bếp, dụng cụ làm bánh...).
- Bấm [[Đã vệ sinh]] thì màn hiện các bước vệ sinh của loại máy đó để làm theo.
- Máy khai trước bản này: bộ phận cũ (Cửa hàng, Bếp, Kho) được giữ để tin Zalo đi đúng nhóm. Khi sửa máy, Kho chọn lại bộ phận theo danh sách Nhân sự.
- Tin máy hỏng của từng bộ phận đi tới nhóm Zalo Bếp, Bán hàng hoặc Kho. Quản trị chỉnh ở Desk > Department, ô Nhóm Zalo nhận tin; để trống thì app chọn theo tên bộ phận.
- Đọc tem dùng AI, mỗi tháng tối đa 300 lần; quá số thì gõ tay.

## Xem mã máy, số seri, model, bảo hành của một máy
Từ khoá: mã máy, mã TB, số seri, số series, model, hãng, công suất, bảo hành, giá trị, ảnh tem, thông tin máy, chưa có

| Ai dùng | Màn hình | Nút chính |
|---|---|---|
| Mọi người xem; Kho, quản lý bổ sung | Kiểm kê > Thiết bị và bảo trì > bấm vào một máy | [[Chụp tem để bổ sung]], [[Bổ sung thông tin]] |

**Các bước**
1. Bấm vào máy trong danh sách. Kéo xuống khung **Thông tin máy**: Hãng, Model, Số seri, Công suất, Bảo hành, Giá trị.
2. Dòng nào ghi "chưa có" (chữ xám) là sổ chưa có thông tin đó, không phải app lỗi. Tiêu đề khung ghi rõ còn thiếu mấy dòng.
3. Kho hoặc quản lý bấm [[Chụp tem để bổ sung]] ngay dưới khung, chụp tem nhãn sau máy: app tự điền các ô còn trống. Máy đã có ảnh tem thì nút là [[Bổ sung thông tin]] để gõ thêm hoặc chụp lại tem rõ hơn.
4. Máy có ảnh tem thì bấm dòng **Ảnh tem** để xem ảnh to, đọc lại số seri khi gọi thợ hay bảo hành.

**Lưu ý**
- Mã máy (dạng TB-00001) hiện in đậm ngay dưới tên máy, và trên từng dòng danh sách máy. Mã này cũng in trên tem QR, gõ vào ô tìm là ra đúng máy.
- Người không có quyền sửa máy chỉ thấy câu nhắc Kho hoặc quản lý bổ sung.
- Máy khai trước khi có ô ảnh tem (trước 17/12/2026) thường chỉ có tên và hãng: Kho nên đi một vòng chụp tem bổ sung.

## Máy mới về: chụp tem, và mua lại đúng máy cũ
Từ khoá: máy mới về, chờ chụp tem, thiết bị mới, mua lại, mã hàng của máy, đơn mua của máy, nhà cung cấp của máy, trả máy

| Ai dùng | Màn hình | Nút chính |
|---|---|---|
| Kho | Kiểm kê > Thiết bị và bảo trì, chip Chờ chụp tem | [[Chụp tem, chọn chỗ đặt]] |
| Thu mua | Kiểm kê > Thiết bị và bảo trì > chi tiết máy, khung Mua lại | [[Mở đơn mua]] |

Từ 31/12/2026, nhập kho một máy từ 500.000 đồng thì hệ thống tự thêm máy đó vào Thiết bị và bảo trì, mỗi chiếc một dòng. Tên, giá, thuế, bảo hành, mã hàng, đơn mua, nhà cung cấp đã có sẵn.

**Các bước**
1. Nhập kho như thường. Vài phút sau máy hiện ở chip Chờ chụp tem và ở Việc cần làm của Kho.
2. Mở máy, bấm [[Chụp tem, chọn chỗ đặt]]. Chụp tem, chọn điểm đặt và bộ phận dùng, rồi lưu. Máy không có tem thì chụp mặt sau máy.
3. Muốn mua thêm đúng máy đó: mở máy, xem khung Mua lại. Thu mua bấm [[Mở đơn mua]] để xem lại giá và nhà cung cấp.

**Lưu ý**
- Huỷ phiếu nhập hoặc trả nhà cung cấp thì hệ thống tự ngưng máy tương ứng, không xoá.
- Trả một phần mà các máy đều đã có tem thì hệ thống ghi vào Ghi chú để Kho tự ngưng đúng chiếc.
- Máy khai tay trước đây: bấm [[Chọn mã hàng]] trong khung Mua lại để nối. Khung sẽ hiện lần mua gần nhất của mã đó.
- Máy nhập kho trước bản này không tự thêm.

## Bàn giao tài sản cho nhân viên (máy ảnh, laptop)
Từ khoá: bàn giao tài sản, máy ảnh, camera, laptop, cam kết, biên bản bàn giao, nhận tài sản, thu về kho, chuyển người khác, trả thiếu

| Ai dùng | Màn hình | Nút chính |
|---|---|---|
| Kho | Kiểm kê > Thiết bị và bảo trì > chi tiết máy | [[Bàn giao]], [[Chuyển người khác]], [[Thu về Kho]] |
| Người nhận | Việc cần làm, hoặc Hồ sơ nhân sự > Tài sản đang giữ | [[Nhận tài sản]] |

Giao máy giá trị không cần phiếu giấy: người nhận tự bấm nhận, máy tự lập biên bản.

**Các bước**
1. Khai máy, chọn loại trong nhóm Thiết bị văn phòng, ghi ô Giá trị.
2. Mở máy, bấm [[Bàn giao]]: chọn người nhận, gõ món kèm, chụp ảnh, hạn trả nếu có.
3. Người nhận mở Việc cần làm > Nhận tài sản: kiểm món, xem hướng dẫn, đọc cam kết, tích ô đồng ý, bấm [[Nhận tài sản]].
4. Máy lập biên bản, gửi email người nhận và Kế toán; hồ sơ nhân sự hiện máy ở thẻ Tài sản đang giữ.
5. Đổi người: bấm [[Chuyển người khác]]; người mới bấm nhận thì đổi người giữ.
6. Trả máy: Kho bấm [[Thu về Kho]], bỏ tích món không có, chụp ảnh. Thiếu món thì ghi Trả thiếu, Kế toán hoặc giám đốc xử lý.

**Lưu ý**
- Chưa bấm Nhận thì người cũ (hoặc Kho) vẫn chịu trách nhiệm máy. Giao nhầm người thì bấm [[Huỷ lần giao]].
- Ô Người nhận có mọi nhân viên đang làm và có tài khoản app. Không thấy tên: chưa được mời vào app, hoặc tài khoản đang khoá.
- Xem lại biên bản của mình: Hồ sơ nhân sự > Tài sản đang giữ, bấm vào máy.
- Chỉ người được giao bấm nhận được; quản lý, giám đốc không bấm thay.
- Không giữ lương, giấy tờ của nhân viên để ép trả máy. Món thiếu xử lý theo biên bản.

## Hướng dẫn máy có hình từng bước
Từ khoá: hướng dẫn máy, cách dùng máy, vệ sinh máy, quy trình máy, SOP, tủ đông, tủ mát, lưới lọc, dàn nóng, Hoshizaki, lò nướng, lò sàn, máy trộn bột, máy cán bột, chất tẩy rửa, cân đếm, chụp ảnh từng bước, sách hướng dẫn

| Ai dùng | Màn hình | Nút chính |
|---|---|---|
| Kho, quản lý | Kiểm kê > Thiết bị và bảo trì > chi tiết máy > Hướng dẫn máy | [[Sửa hướng dẫn]], [[Chụp ảnh thật thay hình vẽ]] |
| Người nhận máy | Việc cần làm > Nhận tài sản | Bấm vào từng bài |

Mỗi máy có vài bài theo việc, mỗi bước một hình.

**Các bước**
1. Bấm một bài, vuốt ngang để xem từng bước. Muốn đọc một mạch thì bấm [[Xem cả bài]].
2. Kho muốn thay hình vẽ bằng ảnh thật: ngay dưới hình, bấm [[Chụp ảnh thật thay hình vẽ]]. Chụp xong là lưu.
3. Chỗ khó lau: bấm [[Sửa hướng dẫn]], chọn bài, chụp ảnh gần, chạm lên ảnh để đánh số, thêm [[Ảnh lúc bẩn]], bấm [[Lưu hướng dẫn]].

**Lưu ý**
- Máy cùng hãng, model và loại dùng chung bài: sửa một máy là đổi hết.
- Bài ghi Chưa đối chiếu với máy thật: Kho so với sách kèm máy, sửa, rồi tích [[Đã đối chiếu bài này]].
- Mùi khét, khói: dừng hẳn, bấm [[Báo hỏng]].
- Cân đếm Vibra ALC có sẵn ba bài.
- Tủ đông, tủ mát có sẵn bốn bài. Lò, máy trộn, máy cán có sẵn ba bài. Máy khác có bài vệ sinh theo loại; thêm thì bấm [[Thêm bài mới]].
- Chất tẩy là Nước tẩy rửa trung tính (CCDC00257). Không dùng javel.
- Bài Lau cân cuối ca, Vệ sinh lớn, Vệ sinh máy cũng là các bước hiện khi bấm [[Đã vệ sinh]].
- Người nhận xem lại: Hồ sơ nhân sự > Tài sản đang giữ, bấm vào máy.

## Sổ xe giao hàng: nhớt, xăng, sửa xe, giấy tờ
Từ khoá: xe máy, xe giao hàng, thay nhớt, bảo dưỡng xe, lịch sử sửa xe, xăng nhiều, bảo hiểm xe, kiểm định khí thải, biển số, cà vẹt, giấy đăng ký xe, số km

| Ai dùng | Màn hình | Nút chính |
|---|---|---|
| Kho, quản lý; người đang giữ xe | Thiết bị và bảo trì (/thiet-bi-va-bao-tri) | [[Ghi bảo dưỡng]] |

**Các bước**
1. Thêm xe: bấm thêm máy, chọn loại trong nhóm Xe giao hàng, chụp cà vẹt hai mặt, giấy bảo hiểm: app tự điền biển số, số khung, ngày hết hạn. Ghi chỗ cất cà vẹt gốc, chỗ để xe, số km.
2. Bấm [[Bàn giao]], chọn người giữ xe. Người đó nhận xong thì máy mới nhắc được đúng người.
3. Người giữ xe khai xăng, sửa xe ở Chi phí xăng xe - sửa xe. Khoản khai tự vào Lịch sử xe.
4. Tiệm trả tiền thẳng cho chỗ sửa xe thì Kho bấm [[Ghi bảo dưỡng]].

**Lưu ý**
- Mặc định nhắc thay nhớt mỗi 2.000 km hoặc 180 ngày, cái nào tới trước. Sửa số km ở [[Sửa thông tin xe]].
- 07:40 máy nhắn riêng người giữ xe: sắp tới hạn một lần, trễ thì mỗi tuần một lần.
- Mức xăng hiện sau 4 lần đổ có ghi số km, mức quen của xe sau 7 lần.
- Ảnh cà vẹt, bảo hiểm chỉ Kho, quản lý, Kế toán, Thu mua và người đang giữ xe xem được.
- Bảo hiểm, kiểm định có điền ngày thì máy mới nhắc, trước hạn 15 ngày.

## In tem QR 3 cỡ bằng máy in tem của bếp
Từ khoá: tem QR, in tem, máy in tem, tem nhỏ, tem lớn, 62mm, dán tem máy

| Ai dùng | Màn hình | Nút chính |
|---|---|---|
| Kho | Kiểm kê > Thiết bị và bảo trì > chi tiết máy | [[In tem QR]] |

| Cỡ | Dùng cho |
|---|---|
| Lớn 62 x 45mm | Tủ, lò, máy lạnh, máy bếp |
| Vừa 62 x 29mm | Máy pha chế, cân, máy nhỏ |
| Nhỏ 62 x 20mm | Máy ảnh, laptop, micro: dán dưới đáy |

Bấm [[In tem QR]] ở chi tiết máy, chọn cỡ (app chọn sẵn theo nhóm máy). Tem in bằng máy in tem nhiệt của bếp, cùng cuộn 62mm như tem HACCP, không phải cài lại máy in.


## Trái cây tươi đặt, nhận và nhận hoá đơn theo kí (Hàng cân)
Từ khoá: hàng cân, trái cây, cam, táo, thùng, kí, kg, cân hàng, hoá đơn theo kí

| Ai dùng | Màn hình | Nút chính |
|---|---|---|
| Bếp | Tạo phiếu yêu cầu mua hàng | ô đơn vị chỉ có Kg, Gram |
| Thu mua | Desk danh mục Món | ô Hàng cân (mua theo kí) |
| Kho | Nhập kho > Còn phải nhận | ô Số kí cân thực nhận |

Một thùng trái cây không có số kí cố định, nên món tích Hàng cân chỉ ghi theo Kg (hoặc Gram) ở phiếu xin, đơn mua, phiếu nhập và hoá đơn. Hàng hộp cân sẵn (hộp 500 g) không tích.

**Các bước**
1. Thu mua tích ô Hàng cân trên danh mục Món; đơn vị mua tự về Kg.
2. Bếp xin theo kí, ví dụ cam 18 Kg, không ghi 1 thùng.
3. Kho cân hàng, gõ số kí vào ô Số kí cân thực nhận (ô để 0, không điền sẵn).
4. Thu mua dặn nhà cung cấp xuất hoá đơn theo kí.

**Vì sao bị chặn**
| Máy báo | Cách gỡ |
|---|---|
| Hàng cân phải ghi theo kí (phiếu xin, đơn mua) | Đổi dòng sang Kg; phiếu xin cũ ghi Thùng thì từ chối, xin lại |
| Hàng cân phải ghi theo kí (phiếu nhập) | Thu mua đóng đơn cũ ghi Thùng, lên đơn mới theo Kg |
| Hàng cân phải ghi theo kí (hoá đơn) | Nhà cung cấp xuất lại hoá đơn theo kí |
| Hàng cân chưa khai Kg | Thêm dòng Kg vào bảng quy đổi của món |
