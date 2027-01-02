# Kế toán

## Cách hạch toán cấn trừ công nợ: chọn đúng đường theo trường hợp
Từ khoá: cấn trừ, bù trừ, đối trừ, trừ nợ, cấn nợ, cấn cọc, clearing, offset, netting, set-off, bút toán cấn trừ, bù trừ công nợ, Journal Entry, payment reconciliation

| Ai dùng | Màn hình | Nút chính |
|---|---|---|
| Kế toán, Thu mua | Công nợ phải trả (/cong-no-phai-tra) | [[Cấn trừ công nợ]] |

Không có một nút cấn trừ chung. Tuỳ khoản tiền đã đi đường nào thì chọn đúng chỗ, máy tự lập bút toán.

| Trường hợp | Làm ở đâu |
|---|---|
| Đã có phiếu chi hoặc phiếu cọc trên ERP, nay có hoá đơn | Công nợ phải trả, [[Cấn trừ công nợ]], chọn khoản đã trả |
| Tiền đã trả trước khi lên ERP | Công nợ phải trả, [[Cấn trừ công nợ]], chọn [[Đã trả trước khi lên ERP]] |
| Chi trước trên hồ sơ thanh toán, hoá đơn về sau | Hồ sơ thanh toán, [[Nối hoá đơn đến sau]] |
| Hoá đơn phí Grab, Shopee, OnePay... (đối tác đã giữ phí) | Công nợ phải trả, [[Phí đối tác đã giữ lại]] |
| Một đối tác vừa là khách vừa là nhà cung cấp | Bút toán Nợ 331 / Có 131, rồi Đối chiếu thanh toán trên Desk |

**Hạch toán**
| Nợ | Có | Khi nào |
|---|---|---|
| Không sinh bút toán mới | | Cấn phiếu chi có sẵn vào hoá đơn: máy chỉ phân bổ |
| 331 (đúng hoá đơn) | 11211 hoặc tài khoản kế toán chọn | Duyệt khoản đã trả trước khi lên ERP |
| 331 (NCC xuất phí) | 131 hoặc tài khoản chờ tiền về | Xác nhận phiếu cấn trừ phí đối tác |

**Lưu ý**
- Không lập thêm phiếu chi hay chuyển tiền thêm chỉ để công nợ về 0.
- Hạch toán theo bản chất từng khoản là việc của kế toán, máy chỉ đặt mặc định.

## Hoá đơn bán từ 01/01/2027: doanh thu và phải thu theo kênh
Từ khoá: 5111, 5112, 5113, 1311, 1312, 1313, 1314, 1315, 1316, 1317, phải thu đối tác, Grab, Shopee, OnePay, thẻ, tách doanh thu, công nợ sàn

| Ai dùng | Màn hình | Nút chính |
|---|---|---|
| Kế toán | Hoá đơn bán trên Desk | Máy tự ghi, không phải bấm |

Khách trả qua ứng dụng hoặc thẻ là khách hết nợ. Đối tác mới là bên còn giữ tiền của tiệm.

**Hạch toán**
| Nợ | Có | Khi nào |
|---|---|---|
| 1311 tới 1317 theo hình thức thanh toán | 5111, 5112, 5113 và 33311 | Ghi sổ đơn trả qua đối tác |
| 131 của khách | 5111, 5112, 5113 và 33311 | Chuyển khoản, tiền mặt, công nợ |
| 5112... và 33311 | 131 của khách | Trả hàng đơn thẻ, OnePay: tiệm chi lại khách |
| 5112... và 33311 | 1311 tới 1313, 1317 | Trả hàng lập trên Desk của đơn ứng dụng giao đồ ăn |

- 5112: bánh, nước, combo tự làm. 5113: tiệc, workshop, phí giao, dịch vụ. 5111: hàng mua về bán lại như nến, thiệp.

**Lưu ý**
- Không lập thêm bút toán chuyển 131 sang tài khoản đối tác cho hoá đơn từ 01/01/2027, làm vậy là ghi hai lần.
- Tờ ghi trước ngày đó, và trả hàng của tờ đó, giữ cách cũ.
- Đổi tài khoản một món: mở Món, khai Tài khoản doanh thu mặc định. Đổi cả nhóm thì khai ở Nhóm hàng.
- Tắt: xoá ngày ở Cài đặt Vagabond, mục Hạch toán kho.

## Cấn khoản đã trả vào hoá đơn mua
Từ khoá: cấn trừ công nợ, cấn cọc, cấn khoản đã trả, phân bổ thanh toán, trừ nợ nhà cung cấp, đối trừ, offset, allocate, clearing, UNC

| Ai dùng | Màn hình | Nút chính |
|---|---|---|
| Kế toán | Công nợ phải trả (/cong-no-phai-tra) | [[Xác nhận cấn, không chuyển tiền]] |

Dùng khi ERP đã có phiếu chi hoặc phiếu cọc đã ghi sổ còn tiền chưa phân bổ, và hoá đơn mua cùng nhà cung cấp còn nợ.

**Các bước**
1. Mở Công nợ phải trả, gõ tên nhà cung cấp hoặc số hoá đơn vào ô tìm.
2. Ở dòng hoá đơn, bấm [[Cấn trừ công nợ]].
3. Chọn khoản đã trả trong danh sách (mỗi dòng ghi còn bao nhiêu và số UNC).
4. Sửa ô Số tiền cấn nếu cần (mặc định là số lớn nhất được cấn).
5. Có UNC thì bấm [[Đính UNC]].
6. Bấm [[Xác nhận cấn, không chuyển tiền]], đọc lại số tiền và hoá đơn rồi đồng ý.

**Vì sao bị chặn**
| Máy báo | Cách gỡ |
|---|---|
| Khoản cọc ... chưa đối chiếu đủ tiền trên sao kê | Khớp sao kê ngân hàng cho khoản đó trước |
| Công nợ vừa thay đổi. Tải lại hóa đơn trước khi cấn cọc. | Tải lại màn rồi làm lại |
| Hoá đơn ngoại tệ | Dùng [[Đối chiếu thanh toán lõi (kế toán)]] ở nút [[Xem chứng từ]] |

**Hạch toán**
| Nợ | Có | Khi nào |
|---|---|---|
| Không sinh bút toán mới | | Phiếu chi gốc (Nợ 331 / Có 112) phân bổ vào hoá đơn |

**Lưu ý**
- [[Chỉ lưu UNC]] chỉ đính tệp, không làm giảm nợ.
- Mất mạng giữa chừng thì bấm [[Kiểm lần cấn đang chờ]], không cấn lần mới.
- Không có khoản đã trả nào thì app tự mở màn Đã trả trước khi lên ERP.

## Hoá đơn đã trả tiền trước khi lên ERP: ghi giảm công nợ
Từ khoá: đã trả trước khi lên ERP, trả trước ERP, số dư đầu kỳ, công nợ cũ, cấn trừ, bù trừ, giảm nợ, hoá đơn cũ còn nợ, tài khoản tạm, 11211, opening, Printeco

| Ai dùng | Màn hình | Nút chính |
|---|---|---|
| Thu mua, Kế toán | Công nợ phải trả (/cong-no-phai-tra) | [[Gửi kế toán duyệt]] |

Hoá đơn mua còn nợ nhưng tiền đã trả trước khi ERP chạy, nên trên ERP không có phiếu chi nào để cấn.

**Các bước**
1. Mở Công nợ phải trả, tìm hoá đơn, bấm [[Cấn trừ công nợ]].
2. Có danh sách khoản đã trả thì chọn dòng cuối [[Đã trả trước khi lên ERP]].
3. Điền Số tiền đã trả, Ngày đã trả, Ghi chú (tài khoản đã trả, số UNC).
4. Bấm [[Đính UNC / phiếu chi]], chọn tệp.
5. Thu mua bấm [[Gửi kế toán duyệt]]. Kế toán tự lập thì bấm [[Ghi sổ cấn trừ]].

**Vì sao bị chặn**
| Máy báo | Cách gỡ |
|---|---|
| Đính UNC hoặc phiếu chi để kế toán duyệt. | Thu mua bắt buộc đính chứng từ |
| Chọn ngày đã trả cho nhà cung cấp. | Chọn ngày, không chọn sau hôm nay |
| Hóa đơn này đã có khoản chờ kế toán duyệt bằng toàn bộ dư nợ. | Chờ kế toán duyệt xong |

**Hạch toán**
| Nợ | Có | Khi nào |
|---|---|---|
| 331 (đúng hoá đơn) | 11211 Tiền gửi MB Bank (mặc định) | Kế toán duyệt hoặc tự ghi sổ |

**Lưu ý**
- Gửi xong dư nợ CHƯA giảm, dòng hiện "Chờ kế toán duyệt". Thu mua bấm [[Rút lại]] được.
- Vế Có mặc định 11211 theo kế toán trưởng chốt 02/10/2026. Kế toán đổi được lúc duyệt, ví dụ tài khoản tạm khi số dư ngân hàng đầu kỳ đã trừ khoản này.
- Mất mạng thì bấm lại, máy không ghi hai lần.

## Kế toán duyệt khoản đã trả trước khi lên ERP
Từ khoá: duyệt ghi sổ, chờ kế toán duyệt, từ chối, trả trước ERP, chọn tài khoản Có, đổi vế Có, approve, cấn trừ công nợ

| Ai dùng | Màn hình | Nút chính |
|---|---|---|
| Kế toán | Công nợ phải trả (/cong-no-phai-tra) | [[Duyệt ghi sổ]] |

Dòng hoá đơn có thẻ vàng "Chờ kế toán duyệt" là khoản thu mua vừa gửi. Đây là chỗ DUY NHẤT duyệt loại này; màn Bút toán chỉ để tra cứu.

**Các bước**
1. Mở Công nợ phải trả, tìm hoá đơn có thẻ Chờ kế toán duyệt.
2. Bấm [[Xem đủ chi tiết, ghi chú và UNC]], kiểm ngày trả, người gửi, UNC.
3. Bấm [[Duyệt ghi sổ]]. Hộp "Ghi Nợ 331 hóa đơn / Có tài khoản nào?" hiện tài khoản tiền gửi, tiền mặt, tài khoản tạm; dòng đang dùng có dấu tích.
4. Chọn một dòng là ghi sổ luôn. Bấm [[Thôi]] thì không làm gì.
5. Không đúng thì bấm [[Từ chối]]. Hoá đơn giữ nguyên dư nợ, bản nháp vẫn lưu để truy vết.

**Vì sao bị chặn**
| Máy báo | Cách gỡ |
|---|---|
| Không duyệt được ...: Số tiền vượt phần còn nợ có thể cấn | Dư hoá đơn đã giảm vì khoản khác. Từ chối để thu mua gửi lại đúng số |
| Khoản trả trước khi lên ERP: chọn tài khoản Có khi bấm Duyệt ghi sổ ở Công nợ phải trả. | Hiện khi đổi tài khoản ở màn Bút toán. Quay về Công nợ phải trả |

**Hạch toán**
| Nợ | Có | Khi nào |
|---|---|---|
| 331 (hoá đơn) | Tài khoản vừa chọn | Chọn dòng trong hộp Duyệt ghi sổ |

**Lưu ý**
- Ghi nhầm sau khi đã ghi sổ: liên hệ kế toán trưởng để huỷ bút toán, dư hoá đơn trở lại như cũ.

## Trả trước cho nhà cung cấp khi chưa có hoá đơn
Từ khoá: trả trước, đặt cọc, cọc nhà cung cấp, tạm ứng nhà cung cấp, advance, prepayment, deposit, chi trước hoá đơn sau, đơn in ấn

| Ai dùng | Màn hình | Nút chính |
|---|---|---|
| Thu mua, Kế toán | Hồ sơ thanh toán (/ho-so-thanh-toan) | [[Lập phiếu và gửi kế toán]] |

Dùng cho đơn in ấn, đơn đặt sản xuất có điều khoản cọc. Khoản này không phải chi phí, nó nằm bên Nợ 331 tới khi hoá đơn về.

**Các bước**
1. Mở Hồ sơ thanh toán, bấm dấu cộng.
2. Chọn [[Trả cho nhà cung cấp qua công nợ]].
3. Ở câu "Hoá đơn mua đã nằm trong hệ chưa?" chọn [[Chưa có, đây là khoản trả trước]].
4. Mục 1: chọn Đơn mua hàng đã duyệt (bắt buộc).
5. Mục 2: nhà cung cấp tự hiện. Có thể bấm [[Đối chiếu tên với cơ quan thuế]].
6. Mục 3: nhập số tiền trả trước. Mục 4: chọn tài khoản tiền đi ra.
7. Mục 5: chọn loại chứng từ, đính báo giá hoặc hợp đồng (bắt buộc).
8. Bấm [[Lập phiếu và gửi kế toán]]. Phiếu đi tiếp ở Duyệt phiếu chi.

**Vì sao bị chặn**
| Máy báo | Cách gỡ |
|---|---|
| Đơn ... chưa duyệt gửi, chưa lập phiếu trả trước được. | Duyệt gửi đơn mua trước |
| Chưa đính kèm chứng từ nào. ... | Đính báo giá hoặc hợp đồng |
| Đơn này đã có hoá đơn cho toàn bộ giá trị rồi. ... | Trả theo hoá đơn ở Công nợ nhà cung cấp |

**Hạch toán**
| Nợ | Có | Khi nào |
|---|---|---|
| 331 (nhà cung cấp, neo đơn mua) | Tài khoản ngân hàng đã chọn | Kế toán xác nhận đã chuyển, hoặc máy tự ghi |

**Lưu ý**
- Hoá đơn về thì cấn theo mục "Nối hoá đơn về sau vào phiếu chi trả trước".
- Hoá đơn mới có một phần hoặc còn chờ ghi sổ thì chỉ nhắc, vẫn lập được.

## Nối hoá đơn về sau vào phiếu chi trả trước
Từ khoá: nối hoá đơn về sau, cấn trừ, cấn cọc, cọc đã chi, trả trước, hoá đơn đến sau, phân bổ, allocate, offset, khớp sao kê cọc, đính UNC sau

| Ai dùng | Màn hình | Nút chính |
|---|---|---|
| Kế toán | Duyệt phiếu chi (/thanh-toan) | [[Nối hoá đơn về sau (cấn trừ)]] |

Hoá đơn của khoản trả trước đã về và đã ghi sổ thì kế toán cấn vào tờ đó.

**Các bước**
1. Mở Duyệt phiếu chi, mở phiếu chi trả trước đã ghi sổ. Khối "Chi trước, hoá đơn về sau" có ba dòng: Sao kê ngân hàng, Uỷ nhiệm chi, Hoá đơn đã cấn.
2. Sao kê chưa khớp thì bấm [[Khớp sao kê thủ công]].
3. Chưa có UNC thì bấm [[Đính kèm uỷ nhiệm chi]].
4. Bấm [[Nối hoá đơn về sau (cấn trừ)]], chọn tờ hoá đơn (tờ cùng đơn mua đứng đầu).
5. Đọc hộp "Cấn ... từ ... vào ...", bấm [[Cấn cọc]].

Làm trên hồ sơ trả nhà cung cấp: tick hoá đơn, bấm [[Cấn cọc đã chi vào hóa đơn đã chọn]], chọn khoản cọc.

**Vì sao bị chặn**
| Máy báo | Cách gỡ |
|---|---|
| Chưa có hoá đơn đã ghi sổ còn nợ của ... | Ghi sổ tờ hoá đơn trước |
| Khoản cọc ... chưa đối chiếu đủ tiền trên sao kê. | Khớp sao kê trước |
| Khoản cọc không còn đủ tiền. Tải lại trước khi cấn; không bấm lặp để thử. | Tải lại, kiểm số còn lại |

**Hạch toán**
| Nợ | Có | Khi nào |
|---|---|---|
| Không sinh bút toán mới | | Phiếu chi trả trước (Nợ 331 / Có 112) được phân bổ vào hoá đơn |

**Lưu ý**
- Chỉ kế toán cấn được; người khác thấy dòng "Cấn cọc do kế toán thực hiện".
- Mất phản hồi thì bấm [[Kiểm kết quả lần cấn trước]], không bấm cấn lại.
- Cấn xong vẫn xem ở chip [[Trả trước NCC]] màn Hồ sơ thanh toán.

## Phiếu trả trước nhà cung cấp trên màn hồ sơ thanh toán
Từ khoá: phiếu chi trả trước, phiếu trả trước, đính UNC trước khi duyệt, chọn tài khoản chi, chọn TK nhận, thêm chứng từ, chuỗi duyệt, ký lại

| Ai dùng | Màn hình | Nút chính |
|---|---|---|
| Kế toán, Giám đốc, Thu mua | Duyệt phiếu chi (/thanh-toan) hoặc Hồ sơ thanh toán | [[Đính kèm uỷ nhiệm chi]], [[Chọn tài khoản chi]], [[Chọn TK nhận]] |

Phiếu trả trước dùng chung màn, mẫu in với hồ sơ thanh toán.

**Các bước**
1. Mở phiếu trả trước. Thẻ đầu ghi trạng thái, số tiền, đơn mua, tỉ lệ trả trước, đã cấn và còn lại.
2. Tiền đi từ: kế toán bấm [[Chọn tài khoản chi]] khi chi từ tài khoản khác, ví dụ thấu chi.
3. Chuyển tiền tới: bấm [[Tạo nội dung chuyển khoản]] để chép sang ngân hàng, hoặc [[Chọn TK nhận]] để đổi tài khoản của nhà cung cấp.
4. Uỷ nhiệm chi: bấm [[Đính kèm uỷ nhiệm chi]] lúc nào cũng được, kể cả trước khi giám đốc duyệt.
5. Giám đốc bấm [[Duyệt chi]] hoặc [[Trả lại]] ở thanh đáy.
6. Đủ uỷ nhiệm chi và sao kê thì máy tự ghi sổ. Chưa đủ thì kế toán bấm [[Xác nhận đã chuyển tiền]].
7. Hoá đơn, phiếu giao hàng về: người lập phiếu, Thu mua hoặc Kế toán chọn tệp, bấm [[Lưu chứng từ vào phiếu]].
8. In: bấm [[Xem tờ đề nghị]].

**Lưu ý**
- Đính nhầm uỷ nhiệm chi thì gỡ được tới khi phiếu ghi sổ. Tệp chứng từ khác mang tên "chung-tu".
- Đổi tài khoản nhận sau khi giám đốc đã duyệt: phiếu về Chờ giám đốc duyệt để ký lại.
- Phiếu đang trong lô chi: bỏ khỏi lô rồi mới đổi tài khoản nhận.
- Nhà cung cấp chưa có tài khoản: khai ở màn Nhà cung cấp.
- Phiếu chi thường (không trả trước) giữ màn cũ.

## Phiếu trả trước: máy tự ghi sổ và gửi thư báo nhà cung cấp
Từ khoá: phiếu trả trước, tự ghi sổ, máy ghi sổ, thư báo nhà cung cấp, gửi UNC, chờ xác nhận

| Ai dùng | Màn hình | Nút chính |
|---|---|---|
| Giám đốc, Kế toán, Thu mua | Phiếu trả trước (mở từ Hồ sơ thanh toán hoặc Duyệt phiếu chi) | [[Duyệt chi]], [[Đính kèm uỷ nhiệm chi]], [[Gửi thư báo]] |

**Các bước**
1. Kế toán chuyển khoản, ghi mã phiếu vào nội dung, rồi bấm [[Đính kèm uỷ nhiệm chi]].
2. Giám đốc bấm [[Duyệt chi]]. Đã có uỷ nhiệm chi và một dòng sao kê mang mã phiếu, đúng số tiền thì máy ghi sổ luôn.
3. Giám đốc duyệt trước, uỷ nhiệm chi đính sau: máy thử ghi sổ ngay lúc đính.
4. Ghi sổ xong, máy gửi thư báo kèm uỷ nhiệm chi tới email của nhà cung cấp, bản sao tới kế toán.
5. Thư chưa đi thì bấm [[Gửi thư báo]] ở khối Thư báo nhà cung cấp.

**Khi nào máy không tự ghi sổ**
| Máy báo | Cách gỡ |
|---|---|
| Chưa đính uỷ nhiệm chi. ... | Kế toán đính uỷ nhiệm chi, máy tự thử lại |
| Chưa thấy dòng sao kê mang mã phiếu. ... | Chờ sao kê về, bấm [[Xác nhận đã chuyển tiền]] |
| Tiền đi bằng dòng gộp cả lô | Sáng hôm sau máy tự ghi nhận; cần ngay thì kế toán bấm [[Ghi nhận các dòng đã khớp]] ở lô chi |
| Tài khoản duyệt không có quyền kế toán ... | Kế toán bấm [[Xác nhận đã chuyển tiền]] |

**Hạch toán**
| Nợ | Có | Khi nào |
|---|---|---|
| 331 (nhà cung cấp, neo đơn mua) | Tài khoản chi trên phiếu | Máy ghi khi giám đốc duyệt hoặc lúc đính uỷ nhiệm chi |

**Lưu ý**
- Máy không ghi được thì chữ ký giám đốc vẫn giữ.
- Chưa có email: phiếu vẫn ghi sổ, người lập nhận tin để bổ sung rồi gửi lại.

## Phiếu trả trước: ngày ghi sổ, tài khoản chi, việc chờ xác nhận
Từ khoá: phiếu trả trước, ngày ghi sổ, ngày sao kê, sai tài khoản chi, chuyển nhiều lần, việc cần làm, xác nhận đã chuyển tiền

| Ai dùng | Màn hình | Nút chính |
|---|---|---|
| Kế toán | Việc cần làm, mở phiếu trả trước | [[Xác nhận đã chuyển tiền]], [[Chọn tài khoản chi]] |

**Các bước**
1. Giám đốc duyệt chi xong mà chưa ghi sổ thì phiếu nằm ở Việc cần làm của kế toán. Mở phiếu từ đó.
2. Đính uỷ nhiệm chi nếu còn thiếu.
3. Sao kê đã về thì bấm [[Xác nhận đã chuyển tiền]]. Ghi sổ xong phiếu tự rời Việc cần làm.

**Khi máy không cho xác nhận**
| Máy báo | Cách gỡ |
|---|---|
| Tiền của phiếu đi từ tài khoản ... | Bấm [[Chọn tài khoản chi]], chọn đúng tài khoản đó rồi xác nhận lại |
| Dòng sao kê mang mã phiếu đã dùng cho chứng từ khác ... | Mở Sao kê chưa có chứng từ kiểm lại dòng đó |

**Lưu ý**
- Ngày ghi sổ là ngày tiền ra trên sao kê. Chuyển nhiều lần thì lấy ngày lần cuối.
- Phiếu đã ghi sổ trước ngày 30/12/2026 giữ nguyên ngày cũ.

## Gỡ hoá đơn đã nối nhầm vào phiếu chi
Từ khoá: gỡ hoá đơn, nối nhầm, cấn nhầm, gỡ cấn, bỏ nối, unreconcile, gỡ phân bổ, phiếu chi, trả trước, cọc nhà cung cấp

| Ai dùng | Màn hình | Nút chính |
|---|---|---|
| Kế toán | Duyệt phiếu chi (/thanh-toan) | [[Gỡ hoá đơn đã nối]] |

Dùng khi đã cấn nhầm hoá đơn vào phiếu chi.

**Các bước**
1. Mở Duyệt phiếu chi, mở phiếu bị nối nhầm. Khối "Hoá đơn đã nối" ghi số tờ đã cấn trên app.
2. Bấm [[Gỡ hoá đơn đã nối]], chọn tờ nối nhầm.
3. Ghi lý do, bấm [[Tiếp tục]]. Hộp xác nhận ghi hoá đơn còn nợ và phiếu chưa phân bổ, trước và sau khi gỡ. Bấm [[Gỡ hoá đơn]].
4. Hoá đơn quay lại còn nợ. Mở đúng phiếu chi, bấm [[Nối hoá đơn về sau (cấn trừ)]] để nối lại.

**Vì sao bị chặn**
| Máy báo | Cách gỡ |
|---|---|
| Hoá đơn ... không do lần cấn trên app nối vào phiếu ... | Tờ nối lúc lập phiếu hay trên Desk: Accounts Manager gỡ bằng UnReconcile trên Desk |
| Ghi lý do gỡ ... | Ghi lý do ít nhất 5 ký tự |
| 🔒 ... nằm trong vùng sổ đã khoá | Kế toán trưởng mở khoá ở Cài đặt, mục Khoá sổ |
| Hoá đơn thuộc công ty khác, nhà cung cấp khác | Xem lại trên Desk |

**Hạch toán**
| Nợ | Có | Khi nào |
|---|---|---|
| Không sinh bút toán mới | | Chỉ bỏ phần phân bổ vào hoá đơn |

**Lưu ý**
- Lý do, người gỡ, số trước và sau được ghi vào lịch sử của phiếu chi.
- Mất phản hồi thì bấm lại, máy không gỡ hai lần.
- Hoá đơn vừa gỡ hiện lại ở Dự chi công nợ: nối lại trước ngày chi để không trả hai lần.
- Phiếu trả trước gỡ hết hoá đơn vẫn ở chip Trả trước NCC để nối lại: máy nhận theo câu diễn giải "Trả trước ... cho đơn mua ...", đừng xoá câu đó.

## Hồ sơ chi từ tài khoản công ty có hoá đơn đến sau
Từ khoá: hoá đơn đến sau, chi trước hoá đơn sau, nối hoá đơn đến sau, gỡ hoá đơn, bù trừ, cấn trừ, Adecco, chi từ TK công ty, phiếu chi trả trước, chi phí hai lần

| Ai dùng | Màn hình | Nút chính |
|---|---|---|
| Kế toán, Giám đốc | Hồ sơ thanh toán (/ho-so-thanh-toan) | [[Gắn hoá đơn đến sau]] |

Dùng khi chi thẳng từ tài khoản công ty cho nhà cung cấp mà hoá đơn chưa về (ví dụ phí dịch vụ nhân sự tháng).

**Các bước**
1. Lập hồ sơ [[Chi thẳng từ một tài khoản công ty]], ở từng khoản bật chip [[Hóa đơn đến sau thanh toán]]. Khoản này không cần chọn tài khoản Nợ.
2. Duyệt hai cấp, chuyển tiền, bấm [[Ghi nhận đã thanh toán]].
3. Hoá đơn về: mở hồ sơ, ở dòng khoản chờ hoá đơn bấm [[Gắn hoá đơn đến sau]], chọn tờ. Chọn được nhiều tờ. Hồ sơ đã thanh toán vẫn gắn được.
4. Đầu hồ sơ hiện đã nối đủ, còn thiếu hay thừa.
5. Nối nhầm: bấm [[Gỡ]] ở dòng tờ đó.

**Hạch toán**
| Nợ | Có | Khi nào |
|---|---|---|
| 331 (nhà cung cấp) | 1121 | Ghi nhận đã thanh toán |
| Chi phí + 1331 | 331 | Tờ hoá đơn ghi sổ |
| 331 (tham chiếu tờ) | Đúng tài khoản chi phí hồ sơ đã ghi | Hồ sơ đường cũ, lúc nối tờ đã ghi sổ |

**Lưu ý**
- Tờ đã ghi sổ: lúc nối máy phân bổ phiếu chi vào tờ, 331 của tờ về 0. Tờ còn nháp: nối xong ghi sổ tờ như thường.
- Gỡ: công nợ tờ trở lại, phiếu chi trở lại khoản trả trước, không huỷ phiếu chi.
- Ngày thanh toán là ngày tiền ra trên sao kê, không phải ngày bấm hay ngày duyệt. Hồ sơ cũ đã sửa theo sao kê.
- Hồ sơ đường cũ là hồ sơ đã ghi chi phí ngay lúc chi; không nối thì chi phí bị ghi hai lần.

## Cấn trừ phí sàn với công nợ sàn (Grab, Shopee, Be)
Từ khoá: cấn trừ phí sàn, bù trừ phí sàn, phí Grab, phí ShopeeFood, phí BeFood, công nợ sàn, đối soát sàn, merchant, 131 sàn, cấn trừ 331 131, offset, Vagabond Can Tru San

| Ai dùng | Màn hình | Nút chính |
|---|---|---|
| Kế toán (Quản lý kế toán xác nhận) | Desk: Vagabond Can Tru San | [[desk:Xác nhận]] |

Bù phần phí (gồm VAT) sàn đã giữ vào công nợ phải thu của sàn, theo bảng đối soát.

**Các bước**
1. Trên Desk mở Vagabond Can Tru San, bấm [[desk:Thêm]].
2. Điền Sàn, Điểm bán, Khách hàng công nợ sàn, Nhà cung cấp xuất phí, kỳ đối soát, Ngày bù, mã và tệp bảng đối soát.
3. Bảng Hoá đơn phí: chọn hoá đơn, điền phí đã gồm VAT.
4. Bảng Hoá đơn bán được bù: chọn hoá đơn, điền công nợ được bù. Hai tổng phải bằng nhau.
5. Tick ô xác nhận đã kiểm, bấm [[desk:Lưu]] rồi [[desk:Xác nhận]].
6. Phiếu ở Chờ đối soát (hoá đơn phí chưa ghi sổ): bổ sung xong bấm [[desk:Kiểm lại đối soát]].
7. Bấm [[desk:Xem công nợ sàn]] để xem công nợ sàn.

**Vì sao bị chặn**
| Máy báo | Cách gỡ |
|---|---|
| Tổng phí đã gồm VAT phải bằng tổng công nợ được bù. ... | Kiểm hai bảng |
| Nhà cung cấp phí chưa có mã số thuế. ... | Bổ sung mã số thuế nhà cung cấp |

**Hạch toán**
| Nợ | Có | Khi nào |
|---|---|---|
| 331 (nhà cung cấp xuất phí) | 131 (khách công nợ sàn) | Phiếu được xác nhận và đủ chứng từ |

**Lưu ý**
- Một phiếu một nhà cung cấp (một mã số thuế); Grab và GrabVN lập riêng.
- Muốn bỏ thì huỷ phiếu đối soát để đảo bút toán, không huỷ riêng bút toán.

## Cấn trừ hoá đơn phí đối tác theo đối soát
Từ khoá: phí đối tác, phí sàn, hoa hồng Grab, quảng cáo Grab, phí OnePay, phí thẻ, treo nợ phải trả, cấn trừ phí, 331 131, tài khoản chờ tiền về

| Ai dùng | Màn hình | Nút chính |
|---|---|---|
| Kế toán lập, kế toán trưởng xác nhận | Công nợ phải trả | [[Phí đối tác đã giữ lại]], [[Xác nhận và ghi sổ]] |

Trước đây: hoá đơn phí treo nợ phải trả, phiếu cấn trừ gõ tay trên Desk. Từ nay máy lấy phí từng đơn từ Đối soát nhà cung cấp, lập sẵn bút toán.

**Các bước**
1. Ở dòng hoá đơn phí bấm [[Cấn trừ công nợ]], chọn [[Phí đối tác đã giữ lại]].
2. Kiểm chip Đối tác, Loại phí, Kỳ máy chọn sẵn.
3. Xem khối Theo đối soát và Bút toán khi ghi sổ.
4. Kế toán bấm [[Lập phiếu, gửi kế toán trưởng]]. Kế toán trưởng bấm [[Xác nhận và ghi sổ]].

**Vì sao bị chặn**
| Máy báo | Cách gỡ |
|---|---|
| Chưa có dòng đối soát ... | Kiểm kỳ, loại phí |
| Còn ... đ phí chưa biết đang nằm ở đâu | Khai tài khoản cho hình thức thanh toán, hoặc hạch toán tay |
| Phân bổ trên phiếu khác cách tính theo đối soát | Không sửa dòng trên Desk; lập lại từ Công nợ phải trả, hoặc dùng phiếu cấn trừ tay |

**Hạch toán**
| Nợ | Có | Khi nào |
|---|---|---|
| 331 (đúng hoá đơn phí) | 131 (hoá đơn bán còn dư) hoặc tài khoản chờ tiền về | Kế toán trưởng xác nhận |

**Lưu ý**
- Không chuyển tiền, không sửa chứng từ cũ.
- Phần hoá đơn không có trong đối soát giữ nguyên dư nợ.
- Hai hoá đơn phí cùng kỳ: tờ sau chỉ lấy phí chưa dùng.
- Không dùng [[Đã trả trước khi lên ERP]] cho phí đối tác.

## Bù trừ công nợ phải thu và phải trả cùng một đối tác
Từ khoá: bù trừ công nợ, cấn trừ 131 331, đối trừ công nợ, cấn trừ giữa khách và nhà cung cấp, netting, offset, set-off, bút toán bù trừ, biên bản bù trừ, Journal Entry, Payment Reconciliation

| Ai dùng | Màn hình | Nút chính |
|---|---|---|
| Kế toán | Bút toán (/but-toan); Desk: Đối chiếu thanh toán (/desk/payment-reconciliation) | [[Lưu và ghi sổ luôn]], [[desk:Đối chiếu]] |

Đối tác vừa là khách vừa là nhà cung cấp, có biên bản bù trừ. Ghi bút toán, rồi phân bổ vào đúng hoá đơn.

**Các bước**
1. Mở Bút toán, bấm [[Lập bút toán]], chọn [[Tự gõ từng dòng]]. Diễn giải ghi số biên bản.
2. [[Thêm dòng]] 331, Bên Nợ, số tiền, mã nhà cung cấp.
3. [[Thêm dòng]] 131, Bên Có, cùng số tiền, bấm [[Chọn khách hàng]] ngay dưới số tiền.
4. Khung hiện Đã cân thì bấm [[Lưu và ghi sổ luôn]].
5. Trên Desk mở Đối chiếu thanh toán: Loại đối tác Nhà cung cấp, đúng đối tác, Tài khoản Phải thu / Phải trả 331.
6. Bấm [[desk:Lấy bút toán chưa đối chiếu]], chọn bút toán và hoá đơn mua, bấm [[desk:Phân bổ]] rồi [[desk:Đối chiếu]].
7. Làm lại bước 5 và 6 với Loại đối tác Khách hàng, tài khoản 131, hoá đơn bán.

**Vì sao bị chặn**
| Máy báo | Cách gỡ |
|---|---|
| Tài khoản ... là tài khoản công nợ, phải chọn khách hàng / nhà cung cấp. | Điền mã đối tác |

**Hạch toán**
| Nợ | Có | Khi nào |
|---|---|---|
| 331 (nhà cung cấp) | 131 (khách hàng) | Ghi sổ bút toán, số tiền theo biên bản |

**Lưu ý**
- Dư từng hoá đơn chỉ giảm sau bước 6 và 7.

## Xem công nợ phải trả và xuất Excel
Từ khoá: công nợ phải trả, công nợ nhà cung cấp, nợ NCC, phải trả người bán, 331, quá hạn, accounts payable, AP, dư hoá đơn, xuất Excel

| Ai dùng | Màn hình | Nút chính |
|---|---|---|
| Kế toán, Thu mua | Công nợ phải trả (/cong-no-phai-tra) | [[Xuất Excel]] |

Xem còn nợ nhà cung cấp nào, hoá đơn nào quá hạn.

**Các bước**
1. Mở Công nợ phải trả. Thẻ đầu là Dư hóa đơn theo bộ lọc, kèm số hoá đơn và số nhà cung cấp.
2. Bấm nút công ty nếu cần đổi công ty.
3. Chọn chặng: [[Còn nợ]], [[Quá hạn]], [[Giảm một phần]], [[Hết dư nợ]], [[Tất cả]].
4. Chọn ngày hoá đơn, ví dụ [[Tháng này]] hoặc [[Mọi ngày HĐ]]. Bấm [[Nhóm NCC]] để lọc nhóm.
5. Gõ tên nhà cung cấp, mã ERP hoặc số hoá đơn vào ô tìm.
6. Bấm [[Xuất Excel]]: đúng bộ lọc đang chọn, đủ dòng mọi trang.
7. Bấm [[Xem chứng từ]] ở một dòng để mở hoá đơn. Bấm [[Mở báo cáo công nợ lõi]] để xem báo cáo Công nợ phải trả trên Desk.

**Lưu ý**
- Số trên màn chỉ gồm hoá đơn mua thường đã ghi sổ, chưa bù trả trước hay bút toán khác, nên có thể khác dư tổng hợp nhà cung cấp.
- Lọc ngày là chọn tập hoá đơn, không tính lại dư tại ngày quá khứ.
- Dư bằng 0 có thể do cấn trừ, không chứng minh có chuyển khoản mới.

## Đối chiếu công nợ với nhà cung cấp qua link
Từ khoá: đối chiếu công nợ, xác nhận công nợ, biên bản đối chiếu, công nợ cuối năm, gửi mail đối chiếu, supplier, statement of account

| Ai dùng | Màn hình | Nút chính |
|---|---|---|
| Thu mua, Kế toán | Công nợ phải trả (/cong-no-phai-tra), thẻ [[Đối chiếu công nợ]] | [[Gửi email đối chiếu]] |

Máy lập biên bản từ sổ cho từng nhà cung cấp. Nhà cung cấp vào supplier.thevagabondpatisserie.com, đăng nhập bằng email và mã 6 số, rồi xác nhận hoặc báo lệch. Có link mà chưa đăng nhập thì không thấy số nào.

**Các bước**
1. Mở Công nợ phải trả, chọn thẻ [[Đối chiếu công nợ]], chọn kỳ [[Năm nay]], [[Năm trước]], [[Tháng này]] hoặc [[Tháng trước]].
2. Mở một nhà cung cấp, xem lại số và từng chứng từ. Thiếu hoá đơn hay phiếu chi thì ghi sổ chứng từ đó trước.
3. Bấm [[Gửi email đối chiếu]], kiểm ô email, bấm [[Gửi email]]. Gửi qua Zalo thì bấm [[Chép link Zalo]] rồi dán vào Zalo.
4. Theo dõi bằng chip: [[Chờ trả lời]], [[Có lệch]], [[Số đã đổi]], [[Đã xác nhận]]. Quá hạn thì mở ra bấm [[Gửi nhắc lại]].
5. Cần bản giấy thì bấm [[Tải biên bản]].

**Vì sao bị chặn**
| Máy báo | Cách gỡ |
|---|---|
| Nhập email của nhà cung cấp, hoặc bấm Chép link để gửi qua Zalo | Nhập email, máy nhớ cho lần sau |

**Lưu ý**
- Email đã gửi không thu lại được.
- Hàng đã nhận mà chưa có hoá đơn trên sổ thì chưa nằm trong công nợ.
- Nhà cung cấp chỉ xác nhận được sau ngày cuối kỳ. Gửi sớm thì số là tạm tính.
- Khối Người nhận mã xác nhận ghi sẵn email nào đăng nhập được.
- Bên họ đổi kế toán: sửa email trên hồ sơ là người cũ hết vào ngay.

## Duyệt người nhận mã xác nhận công nợ của nhà cung cấp
Từ khoá: mã xác nhận, mã 6 số, người nhận mã, đăng nhập nhà cung cấp, duyệt email nhà cung cấp, giả mạo, xác nhận hộ, không phải chúng tôi xác nhận

| Ai dùng | Màn hình | Nút chính |
|---|---|---|
| Thu mua | Công nợ phải trả, thẻ [[Đối chiếu công nợ]], mở nhà cung cấp | [[Đặt người nhận mã]] |
| Kế toán | Công nợ phải trả, thẻ [[Đối chiếu công nợ]] | [[Duyệt]] |

Email có trên hồ sơ nhà cung cấp dùng luôn để đăng nhập Cổng nhà cung cấp và nhận mã xác nhận, không phải duyệt. Email khác thì Kế toán duyệt.

**Các bước**
1. Gửi đối chiếu là máy tự lấy email trên hồ sơ. Muốn email khác hoặc thêm số Zalo thì mở nhà cung cấp, bấm [[Đặt người nhận mã]] hoặc [[Đổi người nhận mã]].
2. Nơi nhận không có trên hồ sơ, hoặc hồ sơ do chính người gửi vừa sửa, thì Kế toán bấm nút Duyệt người nhận mã trên đầu danh sách, gọi lại để kiểm, rồi bấm [[Duyệt]] hoặc [[Không duyệt]].
3. Nhà cung cấp xác nhận xong, máy gửi biên bản về email nhận mã.

**Lưu ý**
- Nhà cung cấp vào supplier.thevagabondpatisserie.com, nhập email, bấm Nhận mã đăng nhập qua email rồi gõ mã 6 số. Đăng nhập một lần dùng 7 ngày trên máy đó.
- Một email khai ở hai nhà cung cấp khác mã số thuế thì máy khoá cả hai, để công ty này không xem được công ty kia. Màn ghi tên bên khai trùng: sửa hồ sơ khai nhầm, hoặc [[Đặt người nhận mã]] để Kế toán duyệt.
- Người đề nghị không tự duyệt được. Email, số của nhân viên tiệm bị từ chối.
- Nhà cung cấp bấm Không phải chúng tôi xác nhận thì lời xác nhận bị huỷ. Gọi họ theo số trên hồ sơ để kiểm.

## Nhà cung cấp báo lệch công nợ: xem và trả lời
Từ khoá: báo lệch, chênh lệch công nợ, bảng kê, số nhà cung cấp khác sổ, trả lời nhà cung cấp, thiếu hoá đơn, công nợ sai

| Ai dùng | Màn hình | Nút chính |
|---|---|---|
| Thu mua, Kế toán | Công nợ phải trả (/cong-no-phai-tra), thẻ [[Đối chiếu công nợ]] | [[Trả lời và gửi lại]] |

Nhà cung cấp báo lệch, xác nhận hoặc gửi tệp thì người đã gửi đối chiếu nhận tin Zalo, bấm link mở thẳng nhà cung cấp đó.

**Các bước**
1. Bấm chip [[Có lệch]], mở nhà cung cấp.
2. Đọc số nhà cung cấp báo, chỗ lệch và mở biên bản đối chiếu, bảng kê đính kèm.
3. So với mục Chứng từ trong kỳ. Thiếu hoá đơn hay phiếu chi thì bổ sung chứng từ như thường ngày, số tự đổi.
4. Bấm [[Trả lời và gửi lại]], ghi câu trả lời, bấm [[Gửi email]] hoặc [[Gửi qua Zalo]] để lấy link dán Zalo.
5. Nhà cung cấp vào lại Cổng nhà cung cấp, thấy câu trả lời và số mới rồi xác nhận.

**Lưu ý**
- Không sửa chứng từ đã ghi sổ chỉ để khớp số nhà cung cấp. Kế toán quyết cách điều chỉnh.
- Dòng [[Số đã đổi]]: đã xác nhận mà sổ đổi. Kiểm lại rồi bấm [[Gửi lại số mới]].
- Nhà cung cấp đính kèm biên bản đối chiếu PDF ngay trong ô Báo chênh lệch, không ghi số hay lời giải thích cũng gửi được.
- Nút Xác nhận công nợ trên trang nhà cung cấp luôn hiện, nhưng chỉ bấm được từ ngày sau ngày cuối kỳ. Năm 2026 thì từ 01/01/2027.
- Mỗi kỳ nhà cung cấp gửi được tối đa 10 tệp PDF, ảnh hoặc Excel, mỗi tệp 8 MB.

## Công nợ phải thu: gom hoá đơn và gửi QR đòi tiền khách
Từ khoá: công nợ phải thu, phải thu khách hàng, 131, đòi nợ, khách sỉ, gom hoá đơn, phiếu đề nghị thanh toán, QR, accounts receivable, AR, khách nợ

| Ai dùng | Màn hình | Nút chính |
|---|---|---|
| Kế toán, Sales | Công nợ phải thu (/cong-no) | [[Tạo phiếu yêu cầu thanh toán công nợ]] |

Khách sỉ, khách VIP gom nhiều hoá đơn trả một lần. Màn có ba thẻ: [[Đang nợ]], [[Tiền đã về]], [[Phiếu đã gửi]].

**Các bước**
1. Mở Công nợ phải thu, thẻ [[Đang nợ]].
2. Bấm tên khách để mở hoá đơn (đỏ là nợ trên 30 ngày, cam trên 15 ngày).
3. Tick từng hoá đơn, hoặc bấm [[Chọn hết]].
4. Bấm nút Gom ... hoá đơn thành phiếu đề nghị thanh toán.
5. Bấm [[Tạo phiếu yêu cầu thanh toán công nợ]]. Máy sinh phiếu kèm QR MB Bank sống 7 ngày, gửi cho khách.
6. Theo dõi ở thẻ [[Phiếu đã gửi]]: Chờ tiền, Thu thiếu, Đã thu đủ, QR hết hạn, Đã huỷ.

**Hạch toán**
| Nợ | Có | Khi nào |
|---|---|---|
| Tài khoản ngân hàng nhận tiền (MB: 11211) | 131 (khách, gắn hoá đơn) | Phiếu thu được ghi sổ |

**Lưu ý**
- Hoá đơn khách trả ngay một phần (chuyển khoản, thẻ, tiền mặt), còn lại công nợ: gom như hoá đơn khác, phiếu và QR chỉ đòi phần còn nợ.
- Khách chuyển đúng QR thì SePay tự khớp và tự xoá nợ.
- Tiền đã về mà phiếu thu chưa ghi sổ thì sổ cái vẫn tính là nợ.

## Công nợ phải thu theo công ty, mã số thuế (cho kế toán)
Từ khoá: công nợ theo công ty, pháp nhân, mã số thuế, MST, khách lẻ, 131, bảng phải thu cuối năm, excel công nợ, accounts receivable

| Ai dùng | Màn hình | Nút chính |
|---|---|---|
| Kế toán | Công nợ phải thu (/cong-no) | [[Theo công ty]], [[Xuất Excel]] |

**Các bước**
1. Mở Công nợ phải thu, thẻ [[Đang nợ]], bấm [[Theo công ty]].
2. Mỗi mã số thuế là một dòng. Mọi hoá đơn không có mã số thuế nằm chung dòng Khách lẻ ở cuối.
3. Bấm một dòng để xem từng hoá đơn: người đặt, ngày, số hoá đơn điện tử, còn nợ bao nhiêu.
4. Cần lọc theo ngày hoá đơn thì bấm [[Mọi ngày]], chọn [[Tuỳ chọn]]. Chỉ điền ô đến ngày là lấy mọi hoá đơn tới ngày đó.
5. Dòng nào ghi "Đã trả ..., chưa trừ vào hoá đơn" thì bấm xem chứng từ, đối chiếu rồi mới đòi.
6. Bấm [[Xuất Excel]]: trang đầu theo công ty, trang sau từng hoá đơn. Có tiền chưa trừ thì thêm trang chứng từ.

**Lưu ý**
- Số còn nợ là số tại lúc xem. Cần bảng ngày 31/12 thì xuất vào cuối ngày 31/12: hoá đơn thu tiền sau đó sẽ không còn trong bảng.
- Hoá đơn đã nằm trong phiếu đã gửi vẫn có ở đây, kèm mã phiếu, vì khách chưa trả.
- Tiền đã về mà phiếu thu chưa ghi sổ thì không tính là còn phải đòi, xem ở thẻ [[Tiền đã về]].
- Cách xem này không đổi sổ cái. Dư 131 trên sổ tính cả các khoản chờ ghi sổ nên có thể khác tổng ở đây.
- Sales dùng [[Theo người đặt]] để gom phiếu như cũ.
- Tiền đã trả, chưa trừ: số nợ CHƯA bớt khoản này vì có thể là tiền cọc. Chỉ hiện ở công ty còn hoá đơn nợ, không theo ngày lọc.

## Khách đã chuyển tiền nhưng hoá đơn vẫn còn nợ
Từ khoá: khách đã chuyển tiền, tiền đã về, chưa trừ nợ, phiếu thu nháp, UNC khách gửi, ghi sổ phiếu thu, khớp giao dịch, chuyển khoản không ghi mã

| Ai dùng | Màn hình | Nút chính |
|---|---|---|
| Kế toán, Sales | Công nợ phải thu (/cong-no) | [[Khách đã chuyển tiền]] |

Tiền về mà nội dung chuyển khoản không có mã đơn nên máy không tự khớp, hoặc phiếu thu nháp còn chờ ảnh UNC khách gửi.

**Các bước**
1. Thẻ [[Đang nợ]]: mở khách, ở dòng hoá đơn bấm [[Khách đã chuyển tiền]].
2. Tìm giao dịch theo nội dung, mã giao dịch, số tiền, ngày. Dòng có dấu tích là khớp mã đơn hoặc số điện thoại.
3. Chọn đúng giao dịch, bấm [[Đúng khoản này]]. Máy lập phiếu thu nháp, hoá đơn sang thẻ [[Tiền đã về]].
4. Ở thẻ [[Tiền đã về]], bấm [[Đính UNC khách gửi]], chọn ảnh chuyển khoản.
5. Kế toán bấm [[Lưu và ghi sổ]] hoặc [[Ghi sổ phiếu thu]]. Người khác lưu UNC, kế toán ghi sổ sau.

**Hạch toán**
| Nợ | Có | Khi nào |
|---|---|---|
| Tài khoản ngân hàng nhận tiền | 131 (gắn hoá đơn) | Ghi sổ phiếu thu |

**Lưu ý**
- Máy chỉ gợi ý, không tự gán theo số tiền.
- Không thấy giao dịch nào thì kiểm sao kê hoặc nhập sao kê bù.
- Ghi sổ phiếu thu bắt buộc có ảnh UNC khách gửi (giám đốc chốt 28/09/2026).

## Lập hồ sơ thanh toán (APP): chọn đúng đường
Từ khoá: hồ sơ thanh toán, APP, đề nghị thanh toán, lập APP, trả nhà cung cấp, chi thẳng tài khoản công ty, hoàn ứng, đề nghị chi, payment request

| Ai dùng | Màn hình | Nút chính |
|---|---|---|
| Thu mua, Kế toán | Hồ sơ thanh toán (/ho-so-thanh-toan) | [[Gửi kế toán duyệt]] |

Hồ sơ thanh toán là chứng từ đề nghị trả tiền, duyệt hai cấp (kế toán rồi giám đốc).

**Các bước**
1. Mở Hồ sơ thanh toán, bấm dấu cộng.
2. Câu "Khoản chi này đi theo đường nào?" chọn một: [[Trả cho nhà cung cấp qua công nợ]], [[Chi thẳng từ một tài khoản công ty]], [[Hoàn lại cho người đã ứng tiền ra]].
3. Câu "Hoá đơn mua đã nằm trong hệ chưa?": [[Đã có, đang nợ trên sổ]] thì tick hoá đơn còn nợ; chưa có thì là khoản trả trước (nhà cung cấp) hoặc gõ tay từng khoản (hoàn ứng).
4. Điền đủ, đính chứng từ, bấm [[Gửi kế toán duyệt]].

**Vì sao bị chặn**
| Máy báo | Cách gỡ |
|---|---|
| Hoá đơn ... chưa ghi sổ nên chưa đề nghị trả được. | Nhờ kế toán ghi sổ hoá đơn trước |
| Chưa chọn tài khoản ngân hàng của công ty để chi. | Chọn tài khoản chi |
| Khoản ... chưa chọn tài khoản Nợ. | Chọn tài khoản Nợ cho khoản đó |
| Hồ sơ hoàn ứng thiếu tài khoản nhận | Bấm [[Chọn TK nhận]] rồi gửi lại |

**Lưu ý**
- "Đã có" nghĩa là kế toán ĐÃ NHẬP hoá đơn vào hệ. Cầm tờ giấy mà chưa nhập thì chọn chưa có.
- Hồ sơ hoàn ứng: khi giám đốc duyệt, máy tự sinh hoá đơn mua cho từng khoản.

## Duyệt hồ sơ thanh toán và ghi nhận đã thanh toán
Từ khoá: duyệt APP, kế toán duyệt, giám đốc duyệt, ghi nhận đã thanh toán, dò SePay, đối chiếu tay, bỏ đối chiếu, xoá công nợ, thư báo nhà cung cấp

| Ai dùng | Màn hình | Nút chính |
|---|---|---|
| Kế toán, Giám đốc | Hồ sơ thanh toán (/ho-so-thanh-toan) | [[Ghi nhận đã thanh toán]] |

**Các bước**
1. Kế toán mở hồ sơ chờ kế toán, bấm [[Kế toán duyệt]].
2. Giám đốc bấm [[Giám đốc duyệt]].
3. Chuyển khoản, ghi mã hồ sơ vào nội dung để máy tự khớp.
4. Bấm [[Dò SePay]] xem đã chi đủ chưa. Trả qua mục hoá đơn điện, nước của app ngân hàng thì bấm [[Đối chiếu tay]].
5. Đủ tiền thì bấm [[Ghi nhận đã thanh toán]]. Máy ghi sổ và gửi thư báo kèm UNC cho nhà cung cấp.
6. Không đồng ý thì bấm [[Từ chối]], ghi lý do.

**Vì sao bị chặn**
| Máy báo | Cách gỡ |
|---|---|
| Người lập hồ sơ không tự duyệt được, ... | Nhờ người khác duyệt |
| Bạn đã ký ở cấp kế toán cho hồ sơ này rồi. ... | Hai cấp là hai người |
| Hồ sơ đang ở ... Phải duyệt xong hai cấp mới chuyển tiền được. | Chờ đủ hai chữ ký |
| Hồ sơ đã thanh toán rồi, không huỷ được. | Liên hệ kế toán trưởng |

**Hạch toán**
| Nợ | Có | Khi nào |
|---|---|---|
| 331 (gắn hoá đơn) | Tài khoản ngân hàng chi | Hồ sơ trả nhà cung cấp: máy lập phiếu chi |
| Tài khoản Nợ từng khoản | Tài khoản ngân hàng chi | Hồ sơ chi thẳng: máy lập bút toán |

**Lưu ý**
- [[Bỏ đối chiếu]] chỉ làm được khi sao kê hết liên kết và hồ sơ không còn bút toán đã ghi sổ.
- Không chuyển tiền thêm chỉ vì bút toán đã huỷ.

## Hồ sơ thanh toán: chọn tài khoản chi, chi từ thấu chi
Từ khoá: tài khoản chi, tài khoản thấu chi, chi từ thấu chi, tiền đi từ, đổi tài khoản chi, chọn ngân hàng chi

| Ai dùng | Màn hình | Nút chính |
|---|---|---|
| Kế toán | Hồ sơ thanh toán, mở hồ sơ nhà cung cấp hoặc hoàn ứng có hoá đơn | [[Chọn tài khoản chi]] |

Mục Tiền đi từ cho biết hồ sơ trừ tiền ở tài khoản nào. Chưa chọn thì hệ thống lấy tài khoản mặc định của hình thức chuyển khoản.

**Các bước**
1. Mở hồ sơ, ở mục Tiền đi từ bấm [[Chọn tài khoản chi]].
2. Chọn tài khoản, ví dụ tài khoản thấu chi.
3. Chuyển tiền từ đúng tài khoản đó, nội dung có mã hồ sơ, rồi đính uỷ nhiệm chi.
4. Bấm [[Ghi nhận đã thanh toán]]. Phiếu chi ghi Có đúng tài khoản đã chọn.

**Vì sao bị chặn**
| Máy báo | Cách gỡ |
|---|---|
| Hồ sơ đã gắn giao dịch sao kê của tài khoản đang chọn. ... | Bấm [[Bỏ đối chiếu]] rồi chọn lại |
| Hồ sơ đang nằm trong lô ... và sao kê chưa cho biết tiền đã đi từ tài khoản nào | Chờ sao kê về, hoặc bỏ khỏi lô chi rồi chọn lại |
| Sao kê cho thấy tiền của hồ sơ này đã đi từ tài khoản ... | Chọn đúng tài khoản hệ thống nêu |

**Lưu ý**
- Chọn được từ lúc hồ sơ còn nháp tới trước khi ghi nhận. Đổi tài khoản chi không phải xin giám đốc duyệt lại, vì số tiền và người nhận giữ nguyên.
- Hồ sơ chi từ thấu chi nên lập lô riêng. Lỡ để chung lô mà đã chuyển làm hai đợt từ hai tài khoản: mở từng hồ sơ đi từ thấu chi, bấm [[Chọn tài khoản chi]], rồi về lô bấm [[Ghi nhận các dòng đã khớp]]. Không cần bỏ khỏi lô.

## Tin Zalo hồ sơ thanh toán tới đúng người
Từ khoá: tin hồ sơ thanh toán, chờ kế toán kiểm, chờ giám đốc duyệt, đã duyệt chờ chuyển tiền, hồ sơ bị từ chối, đã chuyển tiền, thư báo chưa gửi, mở đúng hồ sơ

| Ai dùng | Màn hình | Nút chính |
|---|---|---|
| Thu mua, Kế toán, Giám đốc | Hồ sơ thanh toán (/ho-so-thanh-toan) | [[Kế toán duyệt]] |

Mỗi lần hồ sơ đổi bước, máy gửi Zalo riêng cho đúng người làm bước kế tiếp. Bấm link trong tin là mở thẳng đúng hồ sơ, nút của bước nằm ở thanh đáy.

| Hồ sơ sang bước | Ai nhận tin |
|---|---|
| Chờ kế toán | Người giữ mảng Công nợ nhà cung cấp (chưa chọn thì cả phòng Kế toán) |
| Chờ giám đốc | Giám đốc, một tin gộp lúc 17:00 mỗi ngày |
| Đã duyệt mà bị đổi tài khoản nhận | Giám đốc, báo ngay để duyệt lại |
| Đã duyệt, chờ chuyển tiền | Đúng kế toán đã kiểm hồ sơ đó |
| Từ chối | Người lập, kèm lý do |
| Đã thanh toán | Người lập, gộp vào nhật ký 22:00 |
| Thư báo nhà cung cấp chưa gửi được | Người lập, kèm lý do |

**Lưu ý**
- Tin gộp ghi mấy hồ sơ Nên duyệt, Cần xem, Chưa nên duyệt; bấm link mở thẳng màn Rà hồ sơ chờ duyệt. Hết hồ sơ chờ thì không có tin.
- Khoản gấp cần duyệt trước 17:00: kế toán nhắn riêng giám đốc.
- Mở link lúc hồ sơ đã sang bước khác thì đầu màn ghi rõ ai đã xử lý, không cần làm lại.
- Trước khi gửi máy đọc lại hồ sơ: đã sang bước khác thì bỏ tin cũ.
- Tin cho Thu mua không ghi số tiền.

## Tin Zalo buổi sáng của Kế toán: mỗi việc một tin
Từ khoá: tin 9 giờ kế toán, tin buổi sáng, việc kế toán buổi sáng, tin rối, tin dài, cuối tuần không nhắc, nhắc lại mỗi ngày, khoản mới, Financier Kiểm Kế, kế toán AI

| Ai dùng | Màn hình | Nút chính |
|---|---|---|
| Kế toán | Zalo, rồi Việc cần làm (/viec-can-lam) | đường mở cuối tin |

Lúc 09:00 ngày làm việc, mỗi việc là một tin ngắn: việc gì, mấy khoản, bao nhiêu tiền, bấm nút nào. Bấm đường mở cuối tin là tới đúng màn. Tin ký tên Financier Kiểm Kế, kế toán AI của tiệm.

**Cách tin chạy**
- Nhiều nhất bốn tin một sáng. Quá bốn việc thì ba việc đầu đi riêng, phần còn lại chung một tin chỉ ghi tên việc.
- Thứ Bảy, Chủ nhật, ngày lễ không gửi. Việc của những ngày đó gửi vào ngày làm việc kế tiếp.
- Tiền vào, tiền ra chưa có chứng từ: chỉ gửi khi có khoản mới. Khoản cũ nhắc lại một lần vào ngày làm việc đầu tuần.
- Khoản chưa làm được (Meta chưa hết tháng, đơn khách đặt trước) không đưa vào tin.

**Lưu ý**
- Không có tin không có nghĩa là hết việc: xem đủ ở Việc cần làm.
- Báo cáo đối tác thiếu nhiều ngày thì tin ghi một dòng cho mỗi đối tác. Mở màn Đối soát nhà cung cấp để xem từng ngày.

## Tin Zalo đề nghị chi, hoàn tiền và cảnh báo kế toán tới đúng người
Từ khoá: tin đề nghị chi, đề nghị chi bị trả lại, đã chi xong, hoàn tiền chờ chi, đối soát, hoá đơn kẹt ghi sổ, người giữ mảng

| Ai dùng | Màn hình | Nút chính |
|---|---|---|
| Người lập đề nghị chi, Mua hàng, Giám đốc, Kế toán | Thanh toán nội bộ (/danh-sach-thanh-toan-noi-bo), Phiếu hoàn tiền (/hoan-tien) | [[Duyệt]] |

Tin Zalo của đề nghị chi gửi riêng cho đúng người làm bước kế tiếp. Bấm link trong tin là mở thẳng đúng phiếu.

| Đề nghị chi sang bước | Ai nhận tin |
|---|---|
| Chờ mua hàng duyệt | Người có vai duyệt mua hàng (trừ người lập) |
| Chờ giám đốc duyệt | Giám đốc |
| Chờ kế toán hạch toán | Người giữ mảng Tiền và đối soát (chưa chọn thì cả phòng Kế toán) |
| Bị trả lại | Người lập, kèm lý do |
| Đã chi xong | Người lập |

Các tin kế toán khác đi theo người giữ mảng chọn ở Cài đặt > Ai đã nhận tin Zalo:

| Mảng | Tin |
|---|---|
| Công nợ nhà cung cấp | Trả trước chờ kiểm, phiếu chi chờ chuyển tiền, hoá đơn mua vào tắc nhịp |
| Tiền và đối soát | Hoàn tiền, hoàn cọc, tiền chưa gắn chứng từ, OnePay, cà thẻ phiếu đòi nợ, đối soát đối tác |
| Hoá đơn và giá sỉ | Kẹt ghi sổ, chưa xuất hoá đơn điện tử, hoá đơn trùng, giá sỉ chờ duyệt |

**Lưu ý**
- Người giữ việc chưa nối Zalo riêng thì tin đi cả phòng như cũ; nhóm Zalo đã tích loại tin vẫn nhận.
- Đề nghị chi đã giao việc kèm chuông app, nên người chưa nối Zalo không bị rung thêm lần hai.

## Nhiều phiếu thanh toán nội bộ dùng chung một ảnh chứng từ
Từ khoá: biên nhận không tồn tại, thuộc chứng từ khác, trùng ảnh, ảnh trùng, phiếu trùng, thưởng nhân viên, TTNB

| Ai dùng | Màn hình | Nút chính |
|---|---|---|
| Người lập, Mua hàng, Kế toán, Giám đốc | Thanh toán nội bộ (/danh-sach-thanh-toan-noi-bo) | [[Duyệt thanh toán nội bộ]], [[Trả lại]], [[Huỷ phiếu (giám đốc)]] |

Một ảnh dùng được cho nhiều phiếu, ví dụ một tin duyệt thưởng cho nhiều nhóm nhân viên. Máy không chặn, chỉ nhắc.

**Người duyệt**
1. Mở phiếu. Có mục Phiếu khác dùng cùng ảnh thì bấm vào từng phiếu để so nội dung, người nhận, số tiền.
2. Đúng là khoản riêng thì bấm [[Duyệt thanh toán nội bộ]].
3. Lập trùng thì bấm [[Trả lại]], ghi lý do. Muốn bỏ hẳn thì giám đốc bấm [[Huỷ phiếu (giám đốc)]].

**Người lập**
- Ghi tên người nhận trong phiếu để người duyệt phân biệt được các phiếu chung ảnh.
- Phiếu báo lỗi thì báo lại, đừng lập phiếu mới cho cùng khoản tiền.

## Máy đọc bill và duyệt gộp phiếu thanh toán nội bộ
Từ khoá: máy đọc bill, tự điền, hoá đơn, máy soát đạt, duyệt gộp, duyệt nhiều phiếu, thanh toán nội bộ, TTNB, hoàn tiền

| Ai dùng | Màn hình | Nút chính |
|---|---|---|
| Mọi nhân viên lập phiếu | Đề nghị chi | [[Gửi duyệt]] |
| Mua hàng, Kế toán, Giám đốc | Thanh toán nội bộ (/danh-sach-thanh-toan-noi-bo) | [[Duyệt gộp]], [[Kế toán duyệt gộp]] |

**Người lập**
1. Mở Đề nghị chi, đính ảnh bill hoặc PDF vào khoản chi trước.
2. Máy đọc rồi điền nội dung, số tiền, phân loại, loại chứng từ vào ô còn trống. Ô đã gõ thì máy giữ nguyên.
3. Xem lại, sửa chỗ sai, bấm [[Gửi duyệt]].

**Người duyệt**
1. Mở Thanh toán nội bộ. Phiếu đang chờ có dòng Máy soát đạt, hoặc Cần xem kèm lý do.
2. Bấm [[Duyệt gộp]] (Mua hàng) hoặc [[Kế toán duyệt gộp]]. Bỏ tích phiếu muốn xem riêng rồi bấm [[Duyệt]].
3. Phiếu Cần xem thì mở từng phiếu, xem ảnh rồi duyệt hoặc trả lại như cũ.

**Máy soát đạt khi**
- Phiếu Chi phí tới 500.000 đ, có bill hoặc hoá đơn đọc rõ, số tiền trên bill bằng số tiền phiếu.
- Bill không quá 45 ngày, không trùng ảnh, không trùng tờ bill, không giống nội dung phiếu khác của cùng người.

**Lưu ý**
- Máy đọc được ảnh JPG, PNG, WebP và PDF dưới 4 MB. Đọc không ra thì gõ tay và duyệt từng phiếu như cũ.
- Duyệt gộp không bỏ bước nào: Mua hàng duyệt xong vẫn tới Kế toán.

## Thưởng nhân viên cộng vào kỳ lương
Từ khoá: thưởng, thưởng sự kiện, tiền thưởng, bonus, thưởng tiệc, thưởng Noel, cộng vào lương, thanh toán nội bộ

| Ai dùng | Màn hình | Nút chính |
|---|---|---|
| Giám đốc, Kế toán trưởng | Nhân sự, Biến động nhân sự (/bien-dong-nhan-su) | [[Duyệt, cộng vào lương]], [[Gửi giám đốc duyệt]] |

**Các bước**
1. Mở Biến động nhân sự, bấm [[+ Đề xuất mới]], chọn một người, chọn Phiếu thưởng.
2. Ghi thưởng cho việc gì, chọn ngày sự kiện.
3. Bấm [[Chọn người được thưởng]]. Máy tích sẵn người có chấm công ngày đó, bỏ tích người không nhận.
4. Điền số tiền từng người, hoặc bấm [[Cùng một số tiền cho mọi người]].
5. Giám đốc bấm [[Duyệt, cộng vào lương]] là xong. Người khác bấm [[Gửi giám đốc duyệt]], giám đốc duyệt một lần.

**Lưu ý**
- Chỉ kế toán trưởng và giám đốc thấy phiếu. Phiếu không hiện ở Thanh toán nội bộ.
- Một phiếu cho cả nhóm. Không cần ảnh, không chuyển khoản riêng.
- Tiền vào tháng lương của ngày sự kiện. Tháng đó đã khoá kỳ công thì sang tháng kế, phiếu ghi rõ kỳ lương.
- Phòng Nhân sự nhận số thưởng ở cột Tiền thưởng và trang Thuong của tệp tính lương.
- Sai thì giám đốc bấm [[Huỷ phiếu (giám đốc)]] rồi lập lại. Kỳ lương đã chốt thì Kế toán mở lại kỳ công, khoá lại để gửi bản thay thế.

## Chuyển tiền trước, giám đốc duyệt sau: máy tự ghi nhận đã thanh toán
Từ khoá: chuyển tiền trước, duyệt sau, tự ghi nhận, đã duyệt chờ chuyển tiền, uỷ nhiệm chi, UNC, SePay

| Ai dùng | Màn hình | Nút chính |
|---|---|---|
| Kế toán, Giám đốc | Hồ sơ thanh toán (/ho-so-thanh-toan) | [[Giám đốc duyệt]] |

**Các bước**
1. Kế toán chuyển khoản, ghi mã hồ sơ vào nội dung chuyển khoản.
2. Kế toán đính uỷ nhiệm chi lên hồ sơ, rồi bấm [[Kế toán duyệt]].
3. Giám đốc bấm [[Giám đốc duyệt]]. Đã có uỷ nhiệm chi, sao kê mang mã hồ sơ và đúng số tiền thì máy ghi nhận Đã thanh toán, ghi sổ, gửi thư báo nhà cung cấp.
4. Đã duyệt mà thiếu uỷ nhiệm chi: kế toán đính vào, hệ thống thử ghi nhận ngay.
5. Báo "hồ sơ chờ kế toán ghi nhận thanh toán" kèm lý do thì hồ sơ ở Đã duyệt; kế toán xử lý theo lý do rồi bấm [[Ghi nhận đã thanh toán]].

**Khi nào máy không tự ghi nhận**
| Máy báo | Cách gỡ |
|---|---|
| Chưa đính uỷ nhiệm chi. ... | Kế toán đính uỷ nhiệm chi, hệ thống tự thử lại |
| Chưa thấy dòng sao kê mang mã hồ sơ. ... | Chờ sao kê về, sáng hôm sau máy tự thử lại |
| Dòng sao kê khớp theo mẫu nhà cung cấp, ... | Tiền điện, nước: kế toán bấm tay |
| Khoản chi tách nhiều dòng sao kê. ... | Kế toán kiểm rồi bấm tay |
| Dòng sao kê ... khác số phải chuyển ... | Kế toán kiểm lại số đã chuyển |
| Hồ sơ có trừ tạm ứng, ... | Kế toán ghi nhận tay |
| Tài khoản duyệt không có quyền kế toán ... | Kế toán bấm [[Ghi nhận đã thanh toán]] |

**Lưu ý**
- Bút toán giống hệt khi kế toán bấm tay.
- Máy thử lúc duyệt, lúc đính uỷ nhiệm chi, và 07:50 mỗi sáng.

## Mỗi sáng máy tự ghi sổ khoản giám đốc đã duyệt chi
Từ khoá: máy tự ghi sổ, Financier Kiểm Kế, kế toán AI, 07:50, sao kê về trễ, hồ sơ đã duyệt, lô chi, trả trước

| Ai dùng | Màn hình | Nút chính |
|---|---|---|
| Kế toán kiểm lại | Hồ sơ thanh toán, Lô chi MB | Không phải bấm gì |

07:50 mỗi ngày Financier Kiểm Kế xem các khoản giám đốc đã duyệt. Sao kê đã về, đúng mã, đúng số tiền và có uỷ nhiệm chi thì máy ghi sổ, rồi gửi thư báo nhà cung cấp như khi kế toán bấm.

**Máy ghi**
- Hồ sơ thanh toán và phiếu trả trước giám đốc đã duyệt.
- Dòng của lô chi mà MB trừ gộp một lần, từng hồ sơ đúng phần của nó.

**Máy để Kế toán**
| Khoản | Cách làm |
|---|---|
| Duyệt chi trước, chỉ qua kế toán | Kế toán bấm [[Ghi nhận đã thanh toán]] |
| Tiền ra trước 01/01/2027 | Kế toán bấm như cũ |
| Hồ sơ từng bị huỷ bút toán | Kế toán kiểm rồi bấm |
| Tiền đi từ tài khoản khác tài khoản khai | Mở lô, bấm [[Ghi nhận các dòng đã khớp]] và đồng ý đổi |
| Phiếu hoàn tiền khách | Kế toán bấm ở lô như cũ |
| Lệch tiền, thiếu uỷ nhiệm chi, tiền chia nhiều dòng | Xem bảng ở mục trên |

Đầu màn Việc cần làm của kế toán có hình Financier Kiểm Kế: danh sách bên dưới là phần cần người xem.

**Kiểm lại máy đã ghi gì:** mở hồ sơ, dòng thời gian có chữ "Financier Kiểm Kế" hoặc "Máy ghi sổ". Máy thử mà chưa ghi được thì lý do cũng nằm ở đó.

**Ghi nhầm:** huỷ phiếu chi như cũ. Máy không tự ghi lại hồ sơ đã bị huỷ bút toán.

## Duyệt phiếu chi qua ba cấp
Từ khoá: duyệt phiếu chi, phiếu chi, phiếu chi 3 cấp, ba cấp, payment entry, xác nhận hợp lệ, duyệt chi, xác nhận đã chuyển tiền, trả lại, AP Officer, FIN, UNC, workflow

| Ai dùng | Màn hình | Nút chính |
|---|---|---|
| Người lập (AP Officer), Kế toán (AP Kiểm soát (FIN)), Giám đốc (AP Giám đốc) | Duyệt phiếu chi (/thanh-toan) | [[Xác nhận đã chuyển tiền]] |

Màn chỉ hiện phiếu CHI. Giám đốc duyệt chưa ghi sổ; phiếu ghi sổ khi kế toán xác nhận tiền đã đi.

| Trạng thái | Ai bấm | Nút |
|---|---|---|
| Nháp, Bị trả lại | Người lập | [[Gửi kiểm tra]] |
| Chờ kế toán kiểm tra | Kế toán | [[Xác nhận hợp lệ]] hoặc [[Trả lại]] |
| Chờ giám đốc duyệt chi | Giám đốc | [[Duyệt chi]] hoặc [[Trả lại]] |
| Đã duyệt chi, chờ chuyển tiền | Kế toán | [[Xác nhận đã chuyển tiền]] hoặc [[Trả lại]] |
| Đã chuyển tiền, đã ghi sổ | | Xong |

**Các bước (kế toán ở bước cuối)**
1. Chuyển tiền thật, nội dung ghi mã phiếu.
2. Mở phiếu, đính tờ uỷ nhiệm chi.
3. Bấm [[Xác nhận đã chuyển tiền]], điền mã giao dịch ngân hàng (bỏ trống được).
4. Đọc hộp xác nhận, bấm [[Đã chuyển tiền]].

**Vì sao bị chặn**
| Máy báo | Cách gỡ |
|---|---|
| Đính tờ uỷ nhiệm chi vào phiếu trước đã. ... | Đính UNC tải từ e-banking |
| Chưa thấy giao dịch ngân hàng nào mang mã phiếu này. ... | Chờ ngân hàng đẩy về, hoặc Quản lý kế toán ghi lý do để ghi sổ sớm |
| Phiếu chưa qua chữ ký giám đốc. ... | Chờ giám đốc bấm Duyệt chi |

**Hạch toán**
| Nợ | Có | Khi nào |
|---|---|---|
| 331 (hoặc tài khoản theo loại chi) | Tài khoản tiền chi | Xác nhận đã chuyển tiền |

## Không ghi sổ được chứng từ ngân hàng vì thiếu uỷ nhiệm chi
Từ khoá: thiếu UNC, uỷ nhiệm chi, giấy báo Nợ, giấy báo Có, đính kèm, không ghi sổ được, kẹp giấy, sao kê SePay, bank payment, attachment

| Ai dùng | Màn hình | Nút chính |
|---|---|---|
| Kế toán | Desk: Phiếu thu/chi | Nút kẹp giấy đính kèm |

Mọi phiếu thu/chi đi qua tài khoản ngân hàng (lập từ 16/08/2026) phải có tệp đính kèm mới ghi sổ được, kể cả rút tiền gửi về quỹ.

**Các bước**
1. Tải uỷ nhiệm chi hoặc giấy báo từ e-banking.
2. Mở phiếu, bấm nút kẹp giấy ở góc phải, tải tệp lên.
3. Ghi sổ lại.

**Vì sao bị chặn**
| Máy báo | Cách gỡ |
|---|---|
| ... đi qua tài khoản ngân hàng ... nên bắt buộc phải có Uỷ nhiệm chi đính kèm mới ghi sổ được. | Đính tệp UNC rồi ghi sổ lại |

**Lưu ý**
- Dòng sao kê SePay chỉ để xem tiền đã đi chưa, không thay được UNC khi làm việc với cơ quan thuế (kế toán trưởng chốt 16/08/2026).
- Tên chứng từ tự đổi theo tài khoản: tiền mặt là Phiếu chi, Phiếu thu; ngân hàng là Uỷ nhiệm chi, Giấy báo Có.

## Lập bút toán tay theo định khoản mẫu
Từ khoá: bút toán, bút toán tay, hạch toán tay, định khoản, journal entry, JE, trích lương, bảo hiểm, phân bổ 242, khấu trừ GTGT, nộp thuế, phí ngân hàng, rút tiền, nộp tiền, kết chuyển giá thành

| Ai dùng | Màn hình | Nút chính |
|---|---|---|
| Kế toán | Bút toán (/but-toan) | [[Lập bút toán]] |

**Các bước**
1. Mở Bút toán, bấm [[Lập bút toán]].
2. Chọn việc theo mẫu (Trích lương, Trích bảo hiểm, Chi trả lương, Phân bổ chi phí trả trước, Khấu trừ thuế GTGT, Nộp thuế, Phí ngân hàng, Rút tiền về quỹ, Nộp tiền mặt vào ngân hàng, Chuyển tiền giữa hai tài khoản ngân hàng, Kết chuyển chi phí sản xuất...) hoặc [[Tự gõ từng dòng]].
3. Sửa Diễn giải, bấm ô ngày để chọn Ngày hạch toán.
4. Điền số tiền. Dòng nền xám là máy tự tính cho cân. Dòng công nợ (131, 331) bấm [[Chọn khách hàng]] hoặc [[Chọn nhà cung cấp]] ngay dưới số tiền, tìm theo tên.
5. Bấm [[Thêm dòng]] để thêm tài khoản (gõ số hiệu hoặc tên, chọn Bên Nợ hay Bên Có).
6. Khung hiện Đã cân thì bấm [[Lưu nháp]] hoặc [[Lưu và ghi sổ luôn]].

**Vì sao bị chặn**
| Máy báo | Cách gỡ |
|---|---|
| Bút toán phải có ít nhất hai dòng có số tiền. | Thêm dòng |
| Bút toán chưa cân: bên Nợ ..., bên Có ..., lệch ... | Sửa số cho cân |
| Tài khoản ... là tài khoản nhóm, không hạch toán thẳng vào được. | Chọn tài khoản chi tiết |
| Tài khoản của bạn không có quyền ghi sổ bút toán. | Nhân viên kế toán chỉ lưu nháp; nhờ Quản lý kế toán hoặc AP Kiểm soát (FIN) ghi sổ |

**Lưu ý**
- Mẫu ghi "thiếu ... TK" là công ty chưa có tài khoản đó, báo kế toán trưởng.

## Ghi sổ, đổi tài khoản, huỷ bút toán
Từ khoá: ghi sổ bút toán, sửa bút toán, đổi tài khoản, huỷ bút toán, bút toán nháp, cancel journal entry, sai tài khoản

| Ai dùng | Màn hình | Nút chính |
|---|---|---|
| Kế toán | Bút toán (/but-toan) | [[Ghi sổ]] |

**Các bước**
1. Mở Bút toán. Lọc chip [[Tất cả]], [[Còn nháp]], [[Đã ghi sổ]], [[Đã huỷ]], chip [[Chưa gắn sao kê]], [[Đã gắn sao kê]], chọn 30, 60, 90 hoặc 180 ngày, hoặc gõ ô tìm. Màn mở sẵn 60 ngày gần nhất.
2. Bấm một bút toán để xem định khoản.
3. Bút toán nháp: bấm [[Đổi tài khoản]] ở dòng cần đổi, gõ số hiệu hoặc tên tài khoản mới.
4. Bấm [[Ghi sổ]].
5. Bút toán đã ghi sổ sai: bấm [[Huỷ bút toán]], ghi lý do (bắt buộc), rồi lập lại bút toán đúng.

**Vì sao bị chặn**
| Máy báo | Cách gỡ |
|---|---|
| Chỉ sửa được bút toán còn nháp. ... | Huỷ rồi lập lại |
| Dòng công nợ gắn nhà cung cấp, khách hoặc hoá đơn thì không đổi tài khoản được. | Lập bút toán mới |
| Sổ ngày ... đã khoá ... | Xem mục khoá sổ |

**Lưu ý**
- Khoản trả trước khi lên ERP không đổi tài khoản ở đây, chọn vế Có lúc duyệt ở Công nợ phải trả.
- Huỷ không xoá: tờ vẫn nằm trong sổ ở trạng thái đã huỷ.
- Bút toán của kỳ đã chốt hoặc đã đối chiếu: liên hệ kế toán trưởng trước khi huỷ.

## Gắn sao kê ngân hàng cho bút toán
Từ khoá: gắn sao kê, chưa gắn sao kê, bỏ gắn, chuyển tiền nội bộ, chuyển tiền giữa hai tài khoản, tin tiền vào chưa gắn chứng từ, tin tiền ra chưa có chứng từ, tin nhắc hoài

| Ai dùng | Màn hình | Nút chính |
|---|---|---|
| Kế toán | Bút toán (/but-toan), mở một bút toán đã ghi sổ | [[Gắn sao kê]] |

Tin 08:00 nhắc từng dòng sao kê chưa có chứng từ. Ghi sổ bút toán là chưa đủ: phải gắn dòng sao kê vào bút toán thì tin mới thôi nhắc.

**Các bước**
1. Mở Bút toán, bấm chip [[Chưa gắn sao kê]], rồi bấm một bút toán.
2. Khối Sao kê ngân hàng có một thẻ cho mỗi tài khoản ngân hàng công ty trong bút toán, kèm chip trạng thái.
3. Thẻ hiện "Có một dòng sao kê khớp số tiền và ngày": kiểm lại rồi bấm [[Gắn dòng này]].
4. Không có gợi ý: bấm [[Gắn sao kê]], bấm các dòng sao kê cho đủ tiền, bấm [[Gán các dòng đã chọn]].
5. Gắn nhầm: bấm [[Bỏ gắn]] ở dòng đó. Bút toán giữ nguyên.

**Vì sao bị chặn**
| Hệ thống báo | Cách gỡ |
|---|---|
| Chỉ gắn sao kê cho bút toán đã ghi sổ. | Bấm Ghi sổ trước |
| Các dòng đã chọn cộng ..., phía này cần gắn đúng ... | Chọn cho đủ đúng số tiền |
| Dòng sao kê ... đang thuộc ... | Mở chứng từ đang giữ dòng đó để kiểm |

**Lưu ý**
- Gắn sao kê chỉ ghi phần đối chiếu ngân hàng, không đổi bút toán, không đổi sổ cái.
- Hệ thống chỉ gợi ý khi có đúng một dòng cùng tài khoản, đúng số tiền, lệch tối đa 3 ngày, chưa chứng từ nào dùng. Hệ thống không tự gắn.
- Chip Không cần gắn: tài khoản chưa đồng bộ sao kê, hoặc bút toán trước 01/11/2026.
- Huỷ bút toán thì dòng sao kê đã gắn tự rời ra và tin nhắc lại.

## Việc của Kế toán hiện trong Việc cần làm
Từ khoá: việc kế toán, chờ duyệt, chờ ghi sổ, sao kê, hoá đơn mua, đơn treo, 242, bút toán tháng, đơn cần soát tiền

| Ai dùng | Màn hình | Nút chính |
|---|---|---|
| Kế toán ghi sổ | Việc cần làm | Bấm vào dòng |

1. Mở Việc cần làm. Mỗi dòng là một nhóm, ghi sẵn số chứng từ và số tiền. Ngày trên dòng là chứng từ cũ nhất. Làm trước làm sau do Kế toán sắp xếp.
2. Bấm dòng: hệ thống mở đúng màn, lọc sẵn đúng nhóm.
3. Làm xong, quay lại thì dòng đó tự mất.

| Dòng | Mở ra |
|---|---|
| Sao kê chưa có chứng từ | Khoản máy soạn sẵn thì bấm Duyệt; khoản khác thì lập hoặc gắn bút toán |
| Hoá đơn mua vào (60 ngày) | Đối chiếu hoá đơn mua, đúng nhóm chờ ghi sổ, lệch tiền, chờ đối chiếu hay không thấy phiếu nhập |
| Hoá đơn bán ra (14 ngày) | Đơn còn treo, các đơn ngày cũ đã đủ điều kiện |
| Đơn sót hoá đơn | Đơn còn treo, phần Sót hoá đơn |
| Đơn cần soát tiền | Đơn cũ còn nợ, chưa rõ khách trả thêm hay là tiền cọc. Xem sao kê rồi bấm [[Ghi đã trả]], nhập tổng khách đã chuyển khoản. Vẫn là tiền cọc thì giữ nguyên số, bấm để xong việc |
| Chi phí trả trước 242 | Khoản chờ khai số tháng, bút toán phân bổ tháng trước |
| Chi phí Meta | Bút toán tháng đã soạn sẵn |

**Vì sao không thấy**
| Chuyện | Lý do |
|---|---|
| Con số ở trang chủ chưa giảm | Con số này cập nhật sau tối đa 5 phút. Trong màn Việc cần làm thì mất ngay |
| Khoản quảng cáo Meta tháng này không hiện | Hết tháng mới lập được bút toán, chưa phải việc hôm nay |
| Có quyền kế toán mà không thấy các dòng này | Chỉ hiện với người ghi sổ (vai AP Kiểm soát) |

## Sao kê chưa có chứng từ: lập bút toán hoặc gắn bút toán có sẵn
Từ khoá: sao kê chưa có chứng từ, tiền vào chưa gắn chứng từ, tiền ra chưa có chứng từ, lập bút toán từ sao kê, gắn bút toán có sẵn, tin 8 giờ kế toán, chưa rõ nguồn

| Ai dùng | Màn hình | Nút chính |
|---|---|---|
| Kế toán | Sao kê chưa có chứng từ (/sao-ke-chua-co-chung-tu) | [[Lập bút toán cho khoản này]] |

Màn bày các khoản hai tin 08:00 của nhóm Kế toán đang nhắc, cộng khoản mới dưới 24 giờ.

**Các bước**
1. Mở Kế toán, bấm Sao kê chưa có chứng từ.
2. Lọc bằng chip [[Tiền vào]], [[Tiền ra]], chip nhóm việc, chip khoảng ngày, hoặc gõ nội dung, số tiền vào ô tìm.
3. Bấm một khoản. Mục Việc cần làm nói khoản thuộc nhóm nào và làm gì.
4. Chưa có bút toán: bấm [[Lập bút toán cho khoản này]]. Màn điền sẵn tài khoản ngân hàng, số tiền, ngày, nội dung. Thêm dòng đối ứng, bấm [[Lưu và ghi sổ luôn]]: hệ thống gắn luôn dòng sao kê.
5. Đã có bút toán: bấm [[Gắn bút toán có sẵn]], bấm bút toán có chip Đúng số tiền rồi xác nhận.

**Vì sao bị chặn**
| Hệ thống báo | Cách gỡ |
|---|---|
| Nhóm này không lập bút toán ở đây ... | Làm theo dòng Việc cần làm (tiền đối tác: Duyệt và ghi sổ; hoá đơn bán; chi phí Meta; phiếu chi) |
| Đã ghi sổ bút toán ... nhưng chưa gắn được dòng sao kê ... | Mở bút toán, bấm Gắn sao kê và chọn đủ dòng |

**Lưu ý**
- Bấm Lưu nháp thì chưa gắn; ghi sổ xong mở bút toán, bấm Gắn dòng này.
- Chip Khác số tiền: bấm để mở bút toán, chọn đủ dòng.
- Chỉ tính khoản từ 01/11/2026 ở tài khoản chính công ty; không tính quỹ tạm ứng và tài khoản ảo của điểm bán.

## Sao kê chưa có chứng từ: máy làm giúp lô chi, hồ sơ APP, thẻ Visa, hoá đơn
Từ khoá: máy soạn sẵn, duyệt cả loạt, lô chi LC, thẻ Visa MB, Zalo Ads, số hoá đơn, phiếu thu nháp, tin 08:00

| Ai dùng | Màn hình | Nút chính |
|---|---|---|
| Kế toán có quyền ghi sổ | Sao kê chưa có chứng từ (/sao-ke-chua-co-chung-tu) | [[Duyệt N khoản máy soạn sẵn]] |

1. Mở Kế toán, bấm Sao kê chưa có chứng từ, bấm [[Duyệt N khoản máy soạn sẵn]]. Mỗi dòng ghi rõ máy sẽ làm gì.
2. Bấm [[Duyệt N khoản]], xác nhận. Kết quả hiện trên từng dòng, khoản chưa ghi có lý do.

Máy làm giúp:
- Lô chi MB, hồ sơ APP: ghi nhận đã thanh toán khi giám đốc đã duyệt và có uỷ nhiệm chi. Hồ sơ chờ duyệt giữ nguyên, duyệt xong bấm lại.
- Thẻ Visa MB, trừ quảng cáo Meta: ghi Nợ tài khoản mọi lần trước của đơn vị đó, Có ngân hàng. Đơn vị mới: phần mềm ghi 6417, còn lại ghi 3311 chờ hoá đơn. Sai tài khoản thì lập bút toán tay ở khoản đó.
- Lãi tiền gửi: Có 515.
- Khách trả hoá đơn còn nợ: lập phiếu thu nháp. Xem mục Sao kê chưa có chứng từ: khách trả hoá đơn còn nợ.

Tin 08:00 không nhắc làm khoản chưa tới lúc: Meta trong tháng, tiền khách đặt trước trong 14 ngày.

**Vì sao không thấy**
| Hệ thống báo | Cách gỡ |
|---|---|
| Các lần trước ghi vào nhiều tài khoản | Lập bút toán, chọn tài khoản |
| Chứng từ ... có thể đã ghi khoản này | Mở chứng từ đó, bấm Gắn sao kê |

## Sao kê chưa có chứng từ: khách trả hoá đơn còn nợ
Từ khoá: khách trả công nợ, clear công nợ, tên công ty trong nội dung, số hoá đơn, mã số thuế, trả một phần, trả nhiều hoá đơn, phiếu thu nháp

| Ai dùng | Màn hình | Nút chính |
|---|---|---|
| Kế toán có quyền ghi sổ | Sao kê chưa có chứng từ (/sao-ke-chua-co-chung-tu) | [[Khách trả hoá đơn còn nợ]] |

Máy dò số hoá đơn, tên, mã số thuế trong nội dung với hoá đơn còn nợ. Chắc thì soạn sẵn, chưa chắc thì bày ra để chọn.

**Các bước**
1. Mở Kế toán, bấm Sao kê chưa có chứng từ, chip [[Tiền vào]].
2. Khoản máy soạn sẵn: đọc dòng máy sẽ làm gì rồi bấm duyệt.
3. Khoản khác: bấm vào khoản, bấm [[Khách trả hoá đơn còn nợ]]. Đánh dấu hoá đơn khách trả, hoặc gõ tên công ty, số hoá đơn để tìm.
4. Đọc dòng tổng (đủ, trả một phần), bấm [[Lập phiếu thu nháp]].
5. Mở Công nợ phải thu, thẻ [[Tiền đã về]], đính ảnh khách gửi rồi ghi sổ. Ghi sổ xong hoá đơn mới hết nợ.

**Vì sao bị chặn**
| Hệ thống báo | Cách gỡ |
|---|---|
| Khách chuyển ... dư ... | Chọn thêm hoá đơn khách trả cùng lần. Khách trả dư thật thì kế toán quyết phần dư trước |
| Khoản này đã có phiếu thu ... | Mở Công nợ phải thu, thẻ Tiền đã về để ghi sổ |
| Chứng từ ... có thể đã ghi khoản này | Mở chứng từ đó, bấm Gắn sao kê |
| Hoá đơn ... không còn nợ | Tải lại danh sách rồi chọn lại |

**Lưu ý**
- Hoá đơn của nhiều mã khách: mỗi mã khách một phiếu thu.
- Hoá đơn vừa có công nợ vừa có phần trả ngay chưa có phiếu thu: bấm chip [[Công nợ]] hoặc [[Trả ngay]] đúng phần khách đang trả.
- Bút toán đã ghi sổ từ trước không đổi.

## Sao kê chưa có chứng từ: máy nhận phí ngân hàng, hoá đơn mua, bút toán có sẵn
Từ khoá: tiền ra chưa rõ, phí MB, phí thẻ Visa, trả hoá đơn mua, gắn sao kê, máy soạn sẵn

| Ai dùng | Màn hình | Nút chính |
|---|---|---|
| Kế toán có quyền ghi sổ | Sao kê chưa có chứng từ (/sao-ke-chua-co-chung-tu) | [[Duyệt N khoản máy soạn sẵn]] |

1. Mở Kế toán, bấm Sao kê chưa có chứng từ, chip [[Tiền ra]].
2. Bấm [[Duyệt N khoản máy soạn sẵn]], đọc từng dòng, bấm [[Duyệt N khoản]].

Máy nhận thêm:
- Phí ngân hàng trừ thẳng, phí thẻ Visa: Nợ 331 chính ngân hàng, Có ngân hàng. Chi phí vào sổ theo hoá đơn ngân hàng xuất. Hoá đơn đã về thì cấn luôn.
- Đúng số còn nợ của duy nhất một hoá đơn mua, gần ngày hoặc nội dung ghi đúng nhà cung cấp: Nợ 331 hoá đơn đó.
- Bút toán đã ghi tay đúng số tiền mà chưa gắn: nút [[Gắn vào bút toán đó]], không lập thêm.

**Vì sao không thấy**
| Hệ thống báo | Cách gỡ |
|---|---|
| Phí ngân hàng trừ thẳng. Kế toán lập bút toán ... | Ngân hàng này chưa ghi lần nào: lập tay một lần, chọn nhà cung cấp là ngân hàng, rồi gắn sao kê |
| Có thể là tiền trả hoá đơn ... | Kiểm hoá đơn đó, đúng thì lập bút toán |
| Hoá đơn ... vừa được trả ở chứng từ khác | Tải lại màn |

## Sao kê chưa có chứng từ: ngân hàng tự trừ nợ thẻ tín dụng
Từ khoá: trả nợ thẻ, thẻ tín dụng Shinhan, tự trừ ngày 10, 3411, dư nợ thẻ, đến hạn thanh toán

| Ai dùng | Màn hình | Nút chính |
|---|---|---|
| Kế toán | Sao kê chưa có chứng từ (/sao-ke-chua-co-chung-tu), chip Ngân hàng tự trừ nợ thẻ tín dụng | [[Duyệt và ghi sổ]] |

Ngân hàng tự trừ nợ thẻ tín dụng từ tài khoản công ty vào ngày đến hạn. Khoản tiền ra nào đúng số Đến hạn thanh toán trên sao kê thẻ đã về, trong khoảng từ ngày sao kê tới 5 ngày sau hạn, được máy soạn sẵn bút toán Nợ 3411 / Có tài khoản ngân hàng.

1. Mở Kế toán, bấm Sao kê chưa có chứng từ, chip [[Tiền ra]].
2. Bấm khoản có chip Trả nợ thẻ. Xem kỳ sao kê thẻ và bút toán máy soạn.
3. Đúng thì bấm [[Duyệt và ghi sổ]]: hệ thống ghi sổ và gắn luôn dòng sao kê. Nhiều khoản thì dùng màn duyệt cả loạt như tiền đối tác.

**Vì sao không thấy**
| Hệ thống báo | Cách gỡ |
|---|---|
| Khoản nằm ở nhóm Chưa rõ | Sao kê thẻ kỳ đó chưa về hoặc chưa được duyệt ở Đối soát, hoặc số tiền khác số Đến hạn: lập bút toán tay như mục trên |
| Đã có bút toán ... trả nợ thẻ cùng số tiền | Mở bút toán đó, bấm Gắn sao kê |

## Sao kê chưa có chứng từ: tiền đơn web và chữ VAGABOND1
Từ khoá: VAGABOND1, tài khoản ảo chung, tài khoản ảo mặc định, đơn web, DW, nội dung chuyển khoản lạ, tiền của Sales hay D1, nguồn tiền

| Ai dùng | Màn hình | Nút chính |
|---|---|---|
| Kế toán | Sao kê chưa có chứng từ (/sao-ke-chua-co-chung-tu) | dòng 🏷️ nguồn tiền |

Chữ "VAGABOND1" trong nội dung chuyển khoản là tên ngân hàng tự đặt cho tài khoản ảo chung của công ty, không phải tên điểm bán. Tài khoản này nhận tiền đơn đặt trên web (mã DW) và các điểm chưa có tài khoản ảo riêng. Ở bảng Dò tiền chuyển khoản, khoản này mang nhãn "Tài khoản ảo chung (đơn web, điểm chưa khai riêng)".

**Các bước**
1. Mở Kế toán, bấm Sao kê chưa có chứng từ, chip [[Tiền vào]].
2. Khoản nào nội dung có mã đơn web thì dưới dòng có 🏷️ "Đơn web DW-...". Gõ mã DW vào ô tìm để lọc.

**Lưu ý**
- Khoản vào tài khoản ảo (VAGABOND1 và tài khoản ảo điểm bán) không nằm ở màn này: máy đối chiếu theo đơn.
- Đơn web đã huỷ mà khách đã trả tiền nằm ở màn Đơn đã huỷ, trạng thái Chờ hoàn: Sales xử lý hoàn hoặc chuyển tiền sang đơn mới ở đó.

## Duyệt bút toán máy soạn cho tiền đối tác về
Từ khoá: tiền đối tác về, quẹt thẻ Shinhan, Shinhan thanh toan cho MID, OnePay tạm ứng, Payoo, thu hộ, tài khoản chờ tiền về, máy soạn sẵn, duyệt cả loạt

| Ai dùng | Màn hình | Nút chính |
|---|---|---|
| Kế toán có quyền ghi sổ | Sao kê chưa có chứng từ | [[Duyệt và ghi sổ]] |

Máy nhận ra tiền đối tác về theo nội dung sao kê và soạn sẵn bút toán.

**Các bước**
1. Mở Kế toán, bấm Sao kê chưa có chứng từ. Dòng có chip Máy soạn sẵn là dòng máy đã soạn.
2. Bấm dòng, xem khối Bút toán máy soạn.
3. Bấm [[Duyệt và ghi sổ]]. Máy ghi sổ và gắn luôn dòng sao kê.
4. Nhiều khoản: bấm nút Duyệt ... khoản máy soạn sẵn ở đầu màn, xem lại rồi bấm Duyệt và ghi sổ ... khoản. Khoản lỗi ghi lý do, khoản khác vẫn ghi.

**Vì sao bị chặn**
| Hệ thống báo | Cách gỡ |
|---|---|
| Hình thức ... chưa khai tài khoản chờ tiền về ... | Quản trị khai ở Desk, Mode of Payment, bảng Accounts |
| Khoản này đã thuộc về .... | Khoản đã có chứng từ khác, xem chứng từ đó |
| Khoản này đã có bút toán ... | Mở bút toán đó, bấm Gắn sao kê |
| Tài khoản của bạn không có quyền duyệt ... | Nhờ Kế toán có quyền ghi sổ |

**Hạch toán**
| Nợ | Có | Khi nào |
|---|---|---|
| Tài khoản ngân hàng | Tài khoản chờ tiền về của đối tác | Bấm Duyệt và ghi sổ |

**Lưu ý**
- Phí đối tác giữ lại nằm ở tài khoản chờ tiền về tới khi có hoá đơn phí ([[Phí đối tác đã giữ lại]]).
- Grab, ShopeeFood, Xanh SM chỉ có bút toán máy soạn khi đã khai tài khoản chờ tiền về.
- Bấm lại không lập thêm bút toán. Ghi nhầm: huỷ bút toán ở màn Bút toán, dòng sao kê trở lại danh sách.

## Ghi tiền khách trả trước (cọc) từ sao kê
Từ khoá: tiền cọc, đặt cọc 50%, khách doanh nghiệp chuyển trước, trả trước, phiếu thanh toán hợp đồng, PTHD, số dư trả trước

| Ai dùng | Màn hình | Nút chính |
|---|---|---|
| Kế toán có quyền ghi sổ | Sao kê chưa có chứng từ | [[Ghi là tiền khách trả trước]] |

Khách chuyển cọc vào tài khoản công ty khi chưa có hoá đơn.

**Các bước**
1. Ở Sao kê chưa có chứng từ, bấm dòng có chip Chưa rõ, bấm [[Ghi là tiền khách trả trước]].
2. Máy gợi ý phiếu thanh toán hợp đồng đang chờ thu đúng số tiền hoặc mã hợp đồng. Bấm phiếu đúng thì máy lấy luôn khách.
3. Không có phiếu: bấm [[Chọn khách trả trước]], tìm và chọn khách.
4. Đính ảnh chuyển khoản khách gửi (bắt buộc).
5. Bấm [[Duyệt và ghi sổ]]. Máy ghi phiếu nạp trả trước, gắn sao kê; phiếu hợp đồng đã chọn chuyển Đã thu.

**Vì sao bị chặn**
| Hệ thống báo | Cách gỡ |
|---|---|
| Đính ảnh chuyển khoản ... | Đính ảnh khách gửi |
| Phiếu thanh toán ... của khách khác. | Chọn đúng khách hoặc bỏ chọn phiếu |
| Khoản ... lớn hơn số còn phải thu ... | Bỏ chọn hoặc chọn phiếu khác |
| Khoản này thuộc nhóm ... | Làm theo dòng Việc cần làm |

**Hạch toán**
| Nợ | Có | Khi nào |
|---|---|---|
| Tài khoản ngân hàng | 131 của khách (ứng trước) | Bấm Duyệt và ghi sổ |

**Lưu ý**
- Không xuất hoá đơn lúc này. Ngày giao bánh, hoá đơn trừ vào số dư trả trước của khách (chip Số dư trả trước).
- Ghi nhầm: bỏ gắn sao kê, huỷ phiếu nạp (phiếu hợp đồng tự về Chờ thu) rồi ghi lại.
- Phiếu nạp hiện trong Số dư trả trước như phiếu lập ở quầy.
- Bấm lại khi đã ghi: máy trả phiếu cũ, không lập thêm.

## Đối chiếu hoá đơn mua với phiếu nhập kho và ghi sổ
Từ khoá: đối chiếu hoá đơn mua, đối chiếu mua, nối phiếu nhập kho, khớp và ghi sổ, ghi sổ hoá đơn mua, purchase invoice, 3-way match, lệch tiền, hoá đơn nháp, 3311, 632

| Ai dùng | Màn hình | Nút chính |
|---|---|---|
| Kế toán, Thu mua | Đối chiếu mua (/doi-chieu-mua) | [[Khớp và ghi sổ]] |

Hoá đơn từ m-invoice về ở dạng nháp. Màn này tìm phiếu nhập khớp, chỉ chỗ lệch, rồi nối và ghi sổ.

**Các bước**
1. Mở Đối chiếu mua, chọn khoảng ngày và nhóm ([[Chờ đối chiếu]], [[Không thấy phiếu nhập nào]]...).
2. Bấm một hoá đơn. Máy tích sẵn phiếu nhập, so từng món, đơn vị, tiền.
3. Lệch đơn vị thì khai quy đổi ngay trên dòng.
4. Kế toán bấm [[Khớp và ghi sổ]] hoặc [[Chỉ nối phiếu]]. Thu mua chỉ có [[Nối phiếu]].
5. Hoá đơn không có phiếu nhập (xăng, dịch vụ, phí ship): kế toán bấm [[Ghi sổ thẳng, không nối phiếu]].
6. Nối nhầm: bấm [[Bỏ nối]].

**Vì sao bị chặn**
| Máy báo | Cách gỡ |
|---|---|
| Phiếu nhập ... không phải của nhà cung cấp này. | Chọn phiếu đúng nhà cung cấp |
| Chip "Phiếu nhập đã bị hoá đơn khác lấy" | Nhờ kế toán kiểm, không nhập thêm kho |

**Hạch toán**
| Nợ | Có | Khi nào |
|---|---|---|
| 3311 + 1331 | 331 | Hoá đơn nối phiếu nhập kho đã ghi sổ |
| Chi phí theo món + 1331 | 331 | Ghi sổ thẳng, không phiếu nhập |

**Lưu ý**
- Phiếu nhập kho đã ghi Nợ 152 / Có 3311. Phiếu nhập còn nháp thì ghi sổ nó trước rồi mới nối.
- Ghi sổ thẳng: xem tài khoản từng dòng trước. Dòng dịch vụ hiện 632 thường là sai.
- Tờ có chip Hồ sơ là hoá đơn đến sau của hồ sơ chi, không ghi sổ ở đây.

## Máy tự nối phiếu nhập với hoá đơn mua
Từ khoá: tự nối, máy nối phiếu, phiếu nhập cũ, quá 60 ngày, không thấy phiếu nhập, giao nhiều đợt, ghép phiếu, chờ ghi sổ, bỏ nối

| Ai dùng | Màn hình | Nút chính |
|---|---|---|
| Kế toán, Thu mua | Đối chiếu mua (/doi-chieu-mua) | [[Khớp và ghi sổ]] |

Phiếu nhập còn hàng chưa lên hoá đơn thì luôn hiện để nối, bao lâu cũng hiện. Nhà cung cấp giao nhiều đợt mới xuất một hoá đơn thì máy ghép các đợt cho đúng số và tích sẵn.

**Các bước**
1. Hoá đơn vừa về, hoặc Kho vừa ghi sổ phiếu nhập, thì máy nối ngay nếu khớp đủ số lượng và tiền từng món. Tờ đó nằm sẵn ở nhóm [[Chờ ghi sổ]].
2. Kế toán mở, kiểm rồi ghi sổ. Máy không bao giờ tự ghi sổ.
3. Tờ chưa khớp: xem câu máy ghi trên danh sách phiếu, bấm vào phiếu để bỏ tích hoặc chọn thêm.
4. Dòng chưa có mã hàng: bấm chọn món. Món có cùng số lượng, cùng tiền với phiếu nhập nằm đầu danh sách. Gắn một lần, các hoá đơn khác của nhà cung cấp có cùng tên hàng được điền theo.

**Lưu ý**
- Phiếu nhập cách hoá đơn quá 30 ngày: máy không tự nối, chỉ tích sẵn để người xem.
- Ghi sổ một tờ chưa nối mà có phiếu nhập khớp: app nhắc tên phiếu, không chặn.
- Hai chuyến giao giống hệt nhau, món chưa gắn mã, lệch tiền: máy không tự nối, chỉ tích sẵn.
- Đã bấm [[Bỏ nối]] thì máy không nối lại tờ đó.
- Màn báo "còn phần giao dư chờ duyệt": bấm [[Xem phần giao dư]], Thu mua duyệt xong mới đủ phiếu để nối.

## Hoá đơn mua lệch một đồng vì làm tròn
Từ khoá: chênh lệch làm tròn, lệch một đồng, làm tròn nửa đồng, thiếu mã hàng, Chênh lệch làm tròn theo hoá đơn điện tử, đối chiếu hoá đơn mua, rounding

| Ai dùng | Màn hình | Nút chính |
|---|---|---|
| Kế toán, Thu mua | Đối chiếu mua (/doi-chieu-mua) | [[Khớp và ghi sổ]] |

Người bán làm tròn nửa đồng lên, máy làm tròn kiểu khác, nên thành tiền một dòng có thể lệch dưới một đồng so với hoá đơn điện tử.

**Lưu ý**
- Từ 28/10/2026, dòng hàng lệch dưới một đồng vì làm tròn thì máy nắn đơn giá dòng đó cho ra đúng thành tiền in trên hoá đơn, không thêm dòng "Chênh lệch làm tròn theo hoá đơn điện tử" nữa.
- Một dòng chia qua nhiều phiếu nhập cũng cộng lại đúng thành tiền dòng gốc.
- Dòng "Chênh lệch làm tròn theo hoá đơn điện tử" chỉ còn khi phần chênh không đặt được vào dòng hàng nào.
- Tờ cũ đã kẹt "Thiếu mã hàng" vì dòng này: liên hệ kế toán trưởng.

## Nhãn XML và PDF trên Hoá đơn mua vào
Từ khoá: XML hoá đơn, PDF hoá đơn, hoadon@, thiếu tệp, quét lại thư cũ, đọc hộp thư

| Ai dùng | Màn hình | Nút chính |
|---|---|---|
| Kế toán, Thu mua | Hoá đơn mua vào (/hoa-don-mua) | [[XML]], [[PDF]], [[Đọc hộp thư ngay]], [[Quét lại thư cũ]] |

Trước đây: hoá đơn mua (ví dụ HDM-26-11-00195, An Phú, số 8882) không cho biết thư đã về chưa. Từ nay: mỗi dòng có nhãn [[XML]], [[PDF]] khi tệp thật đã đính (bấm là mở); thiếu thì nhãn xám và một dòng lý do.

**Các bước**
1. Mở Hoá đơn mua vào, xem nhãn dưới từng dòng.
2. Bấm [[XML]] hay [[PDF]] để mở tệp trên điện thoại.
3. Kế toán trưởng: bấm [[Đọc hộp thư ngay]] khi cần ngay; bấm [[Quét lại thư cũ]] (chọn ngày bắt đầu) khi nghi thư cũ chưa đủ tệp. Quét lại chỉ bổ sung tệp còn thiếu, không tạo hoá đơn hay tệp trùng.

**Lý do thường gặp**
| Màn ghi | Nghĩa và cách làm |
|---|---|
| Chưa thấy thư hoá đơn này trong hộp thư hoadon@ | Thư chưa về hoặc máy chưa đọc tới; máy đọc thư mới nhất trước, 15 phút một lần |
| Chưa thấy hoá đơn M-Invoice đầu vào cùng MST ... | Chờ M-Invoice kéo về, máy tự thử lại |
| Có 2 hoá đơn M-Invoice cùng MST, số và ký hiệu | Kế toán chọn tay tờ đúng |
| Hoá đơn ghi người mua MST ..., không phải MST công ty | Nhà cung cấp gửi nhầm, nhờ họ xuất lại |
| Thư hoá đơn của nhà cung cấp không kèm PDF | Xin nhà cung cấp gửi lại nếu cần bản thể hiện |

**Lưu ý**
- Thư nhà cung cấp gửi lại cùng hoá đơn không tạo dòng mới, máy chỉ bổ sung tệp còn thiếu.
- Hộp thư hoadon@ chỉ được đọc, máy không đánh dấu, không xoá, không chuyển thư.

## Chữ ký CQT trên hoá đơn mua và tải XML từ M-Invoice
Từ khoá: chữ ký CQT, chữ ký số cơ quan thuế, mã CQT, MCCQT, XML hoá đơn, hoá đơn không mã, máy tính tiền, tải XML, M-Invoice

| Ai dùng | Màn hình | Nút chính |
|---|---|---|
| Kế toán | Hoá đơn mua vào (/hoa-don-mua) | [[Thiếu chữ ký]], [[Tải XML]] |

Trước đây: nhiều hoá đơn mua chỉ có PDF (bản thể hiện, không mang chữ ký CQT). Từ nay: máy tự tải XML từ M-Invoice (lấy từ cổng thuế, có mã và chữ ký CQT) cho tờ còn thiếu, 15 phút một lần. Mỗi dòng có chip Chữ ký CQT.

**Các bước**
1. Mở Hoá đơn mua vào, bấm chip [[Thiếu chữ ký]] để xem tờ chưa đủ.
2. Bấm [[Tải XML]] trên dòng để máy tải ngay, không chờ nhịp 15 phút.
3. Bấm [[XML]] để mở tệp đã tải.

**Chip Chữ ký CQT**
| Chip | Nghĩa |
|---|---|
| Có ký CQT | XML có mã và chữ ký của cơ quan thuế |
| Máy tính tiền | Có mã CQT, luật không yêu cầu chữ ký CQT |
| HĐ không mã | Ký hiệu bắt đầu bằng K, không có chữ ký CQT, vẫn hợp lệ |
| Thiếu ký CQT | XML thiếu mã hoặc chữ ký CQT; bấm Tải XML |
| Chưa có XML | Bấm Tải XML, đọc câu báo lỗi nếu có |
| Chưa kiểm ký | Máy chưa kiểm tờ này, sẽ kiểm trong 15 phút tới |

**Lưu ý**
- Máy chỉ đính thêm tệp XML và ghi chip, không sửa số tiền, không đụng chứng từ đã ghi sổ.
- Một tờ tải hỏng 5 lần thì máy thôi tự tải; vẫn bấm Tải XML được.
- Tờ không nối hoá đơn M-Invoice thì đính XML tay.
- XML là chứng từ gốc, máy không xoá (khác bản PDF tự dọn sau 60 ngày).

## Xem hoá đơn mua vào và hoá đơn bán ra
Từ khoá: hoá đơn mua, hoá đơn mua vào, purchase invoice, hoá đơn bán, hoá đơn bán ra, sales invoice, tra cứu hoá đơn, còn nợ, quá hạn

| Ai dùng | Màn hình | Nút chính |
|---|---|---|
| Kế toán | Hoá đơn mua (/hoa-don-mua); Hoá đơn bán (/hoa-don-ban) | Ô tìm |

**Các bước (hoá đơn mua)**
1. Chọn khoảng [[30 ngày]], [[60 ngày]], [[6 tháng]], [[1 năm]] và nhóm.
2. Gõ mã phiếu, tên nhà cung cấp hoặc số hoá đơn.
3. Mỗi dòng ghi còn nháp, đã huỷ, hạn trả, quá hạn bao nhiêu ngày, số còn nợ.

**Các bước (hoá đơn bán)**
1. Chọn [[7 ngày]], [[30 ngày]], [[3 tháng]], [[1 năm]] và điểm bán ([[Mọi điểm bán]] hoặc từng điểm đã khai trong Cài đặt điểm bán, kể cả điểm đang tắt như Hội chợ).
2. Gõ mã phiếu, tên khách hoặc số hoá đơn điện tử.
3. Mỗi dòng ghi số và trạng thái hoá đơn điện tử, phương thức thanh toán, người bán, trạng thái kho, số còn phải thu.

**Lưu ý**
- Danh sách dài bị cắt thì màn báo; thu hẹp bằng ngày hoặc ô tìm.

## Hoá đơn điện tử: khi nào xuất, xem trạng thái, ngày cũ chưa xuất
Từ khoá: hoá đơn điện tử, HĐĐT, e-invoice, m-invoice, xuất hoá đơn, phát hành hoá đơn, ký số, chờ ký, chưa xuất hoá đơn, hoá đơn ngày cũ

| Ai dùng | Màn hình | Nút chính |
|---|---|---|
| Kế toán, Quản lý | Hoá đơn bán (/hoa-don-ban); Cài đặt cuối ngày (/cai-dat-cuoi-ngay) | [[Xem và xuất hoá đơn cho ngày này]] |

Chỉ hoá đơn bán ĐÃ GHI SỔ mới phát hành sang m-invoice. Điểm bán chưa bật trong Cài đặt cuối ngày thì hoá đơn nằm yên.

**Các bước (tờ đã ghi sổ mà đêm đó không lên được m-invoice)**
1. Mở Cài đặt cuối ngày, phần Hoá đơn ngày cũ chưa xuất được.
2. Chọn Ngày bán, bấm [[Xem và xuất hoá đơn cho ngày này]].
3. Đọc bản xem trước: số tờ, tổng tiền, giữ ngày bán hay lấy ngày lập hôm nay. Rồi mới đồng ý.
4. Quá hạn ký gửi thì cần quản lý xác nhận; máy không tự đổi ngày lập.

**Lưu ý**
- Xem trạng thái: mở Hoá đơn bán, mỗi dòng ghi số và trạng thái, hoặc "chưa xuất hoá đơn điện tử".
- Mọi nguồn đơn đều xuất: bán tại quầy, gọi món QR tại bàn, đơn web, đơn Sales lên, Grab, ShopeeFood. Điểm bán đang bật mà có nguồn đơn mới thì hệ thống tự thêm vào danh sách xuất.
- Mã số thuế khách ghi: 10, 12 (hộ kinh doanh) hoặc 13 số. Ghi sai thì m-invoice từ chối, tờ nằm chờ đối chiếu; hỏi lại khách mã đúng rồi sửa.
- Khung "Khoá gốc bên m-invoice đang chặn": m-invoice đang tắt phát hành hoặc tắt ký, báo kế toán mở lại.
- Sửa, huỷ, thay thế hoá đơn điện tử đã phát hành: liên hệ kế toán trưởng. Không tự làm.

## Cài chuỗi cuối ngày: tự ghi sổ và xuất hoá đơn điện tử
Từ khoá: chuỗi cuối ngày, cuối ngày, 23h, tự ghi sổ, tự xuất hoá đơn, phát hành hoá đơn, ký hoá đơn, chạy ngay, giờ chạy, bật tắt điểm bán, end of day, batch

| Ai dùng | Màn hình | Nút chính |
|---|---|---|
| Kế toán, quản lý Sales | Cài đặt cuối ngày (/cai-dat-cuoi-ngay) | [[Lưu cấu hình]], [[Chạy ngay]] |

Mỗi ngày một lần máy chạy liền ba bước: ghi sổ hoá đơn còn nháp, phát hành hoá đơn điện tử, rồi ký. Mặc định 23:00.

**Các bước**
1. Mở Cài đặt cuối ngày. Chip [[Đang bật]] / [[Đang tắt]] bật tắt cả chuỗi.
2. Chọn giờ [[22:00]], [[22:30]], [[23:00]], [[23:15]] hoặc gõ Giờ khác.
3. Bật tắt từng điểm bán ở mục Tự ghi sổ hoá đơn còn nháp và Tự xuất hoá đơn điện tử.
4. Bấm [[Lưu cấu hình]].
5. Xem mục Lần chạy gần nhất. Khung đỏ chữ CẢNH BÁO là còn tờ đã ghi sổ chưa có hoá đơn điện tử.
6. Cần chạy sớm: bấm [[Chạy ngay]], đọc hộp hỏi rồi đồng ý.

**Vì sao bị chặn**
| Máy báo | Cách gỡ |
|---|---|
| Chỉ quản lý hoặc kế toán mới được đổi cấu hình cuối ngày. | Nhờ kế toán |
| Chỉ quản lý hoặc kế toán mới được chạy tay. | Nhờ kế toán |
| Khung "Khoá gốc bên m-invoice đang chặn" | Báo kế toán mở lại trong cài đặt m-invoice |

**Lưu ý**
- Chỉ hoá đơn đã ghi sổ mới phát hành. Điểm chưa bật thì hoá đơn nằm yên.
- Mỗi đơn ghi sổ một lượt riêng. Nhật ký "đã xếp N đơn" là đang chờ, xem lại sau vài phút.
- Qua nửa đêm máy dừng tờ của ngày đó, nhịp bù làm tiếp.
- Chạy ngay không lùi lại được.

## Đổi thuế 8% sang 10% và ký hiệu hoá đơn sang năm mới
Từ khoá: thuế 8%, thuế 10%, VAT, GTGT, giảm thuế, gia hạn 8%, ký hiệu hoá đơn, dải hoá đơn, 1C26, 1C27, sang năm mới, đổi năm, tax rate

| Ai dùng | Màn hình | Nút chính |
|---|---|---|
| Kế toán, quản lý Sales | Cài đặt cuối ngày (/cai-dat-cuoi-ngay) | [[Kiểm dải mới trên m-invoice]], [[Lưu cấu hình]] |

Thuế 8% áp dụng tới hết 31/12/2026. Đơn bán từ 01/01/2027 máy tự tính 10%. Không sửa mẫu thuế từng món, không sửa ký hiệu bằng tay.

**Các bước (trước khi sang năm mới)**
1. Mở Cài đặt cuối ngày, phần Thuế GTGT và ký hiệu hoá đơn.
2. Bấm [[Kiểm dải mới trên m-invoice]]. Dòng đỏ là dải chưa mở: liên hệ m-invoice mở trước 01/01.
3. Có văn bản gia hạn 8%: đổi ô Thuế 8% áp dụng đến hết ngày, bấm [[Lưu cấu hình]], đồng ý ở hộp hỏi.

**Máy tính thế nào**
| Trường hợp | Thuế | Ký hiệu |
|---|---|---|
| Bán 31/12, xuất hoá đơn mang ngày 31/12 | 8% | Năm 2026 |
| Bán 31/12, hoá đơn phải lấy ngày lập năm 2027 | 8% | Năm 2027 |
| Khách trả tiền tháng 12, nhận bánh từ 01/01 | 10%, khách không trả thêm | Năm 2027 |
| Khách trả hàng của hoá đơn năm 2026 | 8% như hoá đơn gốc | Năm 2027 |

**Hạch toán (bill 110.000 đ đã gồm thuế)**
| Ngày bán | Nợ 131 | Có 5111 | Có 33311 |
|---|---|---|---|
| 31/12/2026 | 110.000 | 101.852 | 8.148 |
| 01/01/2027 | 110.000 | 100.000 | 10.000 |

**Lưu ý**
- Món đang để 0%, 5% hoặc 10% giữ nguyên.
- Hoá đơn đã ghi sổ không đổi khi sửa ngày gia hạn.
- Báo giá, hợp đồng: máy tự tính 8% hay 10% theo ngày giao bánh. Giá chưa gồm VAT thì tổng tăng theo.

## Tin báo kẹt ghi sổ cuối ngày và việc cần làm
Từ khoá: kẹt ghi sổ, kẹt hoá đơn, đơn chưa ghi sổ, tin Zalo cuối ngày, 23:20, 23:45, 23:55, 07:30, báo động, chủ đề Hoá đơn, thông tin xuất hoá đơn sai, thư báo đơn còn treo

| Ai dùng | Màn hình | Nút chính |
|---|---|---|
| Kế toán, quản lý Sales | Cài đặt cuối ngày (/cai-dat-cuoi-ngay); Đơn còn treo (/don-con-treo) | [[Chạy ngay]] |

Chuỗi kẹt thì nhóm Zalo đã tích các tin dưới đây nhận tin sớm, còn kịp giờ để xử.

**Tin và lúc gửi**
| Lúc | Tin |
|---|---|
| 20 và 45 phút sau giờ chuỗi (23:20, 23:45 khi chạy 23:00) | Kẹt ghi sổ, kẹt hoá đơn cuối ngày: đơn trong ngày mà máy chưa ghi sổ xong, không tính đơn tặng chờ duyệt |
| 23:55 | Đơn chưa ghi sổ còn sót lúc 23:55: một tin, đếm theo lý do, cả hôm nay và ngày trước. Cuối tin là số đơn sót hoá đơn |
| 07:30 sáng hôm sau | Kẹt ghi sổ, kẹt hoá đơn cuối ngày: đơn hôm qua |
| Khi m-invoice từ chối người mua | Thông tin xuất hoá đơn sai, đơn chưa ghi sổ |

**Các bước**
1. Đọc tin. Tin "Máy chưa ghi sổ xong": mở Cài đặt cuối ngày, bấm [[Chạy ngay]]. Vẫn còn thì báo kỹ thuật.
2. Dòng theo lý do khác: mở Đơn còn treo, sửa từng đơn theo lý do.
3. Tin thông tin xuất hoá đơn sai: Sales sửa email, mã số thuế, tên theo tin.

**Lưu ý**
- Nhóm nào nhận tin nào: Cài đặt lõi và API, nút [[Chọn tin nhận]].
- Ghi sổ tay, kéo đơn sang ngày khác, huỷ ghi sổ: liên hệ kế toán trưởng.

## Hết ngày hệ thống xuất hoá đơn dù còn thiếu thông tin
Từ khoá: thiếu phương thức thanh toán, chưa thấy tiền, thiếu mã, hoá đơn vẫn xuất, không chặn hoá đơn, xuất bù, bổ sung sau

| Ai dùng | Màn hình | Nút chính |
|---|---|---|
| Kế toán, Sales, thu ngân | Đơn còn treo (/don-con-treo), chip Xem, chọn Sót hoá đơn | Bấm vào đơn để bổ sung |

Trong ngày hệ thống vẫn nhắc điền cho đủ. Tới giờ chuỗi cuối ngày (mặc định 23:00), hoặc đơn đã qua ngày, thì thiếu gì cũng ghi sổ và xuất hoá đơn. Toàn bộ tiền nằm ở phải thu khách hàng (131), hệ thống không tự ghi đã thu.

**Còn thiếu gì, bổ sung ở đâu**
| Còn thiếu | Việc cần làm |
|---|---|
| Phương thức thanh toán, nguồn đơn | Mở đơn, chọn lại |
| Chưa khớp tiền chuyển khoản, thiếu mã | Dò sao kê rồi gắn khoản tiền vào hoá đơn |
| Bán công nợ chưa chọn khách | Chọn khách công nợ |
| Số dư trả trước không đủ | Thu phần còn thiếu |
| Mã số thuế, email người mua sai | Tờ đã xuất bỏ phần sai. Khách cần đủ thì làm hoá đơn thay thế |

**Đơn vẫn phải chờ người**
- Đơn tặng chưa được giám đốc duyệt.
- Phiếu tạm tính, khách chưa trả tiền.
- Đơn 0 đồng chưa chọn Hàng tặng.

**Lưu ý**
- Xuất nhầm thì huỷ hoặc xuất bù, liên hệ kế toán trưởng.
- Bổ sung xong thì đơn tự rời danh sách.

## Sót hoá đơn: xem và đánh dấu đã soát
Từ khoá: sót hoá đơn, đơn chưa có hoá đơn, đã giao chưa xuất hoá đơn, đã thu chưa giao, tiền về không thấy bill, đã soát, rà đơn treo

| Ai dùng | Màn hình | Nút chính |
|---|---|---|
| Kế toán, Sales | Đơn còn treo (/don-con-treo), chip Xem, chọn Sót hoá đơn | [[Đánh dấu đã soát]] |

Mỗi đêm hệ thống soát từ đơn đặt và từ tiền đã về, kể từ 01/08/2026. Đơn qua ngày chưa có hoá đơn nằm ở đây. Tin 23:55 báo số còn sót.

**Các bước**
1. Mở Đơn còn treo, bấm chip Xem, chọn Sót hoá đơn.
2. Bấm vào đơn để mở, làm theo dòng việc ghi dưới đơn.
3. Đơn không cần xử nữa (đã có bill khác, khách không lấy): Kế toán bấm [[Đánh dấu đã soát]], ghi lý do.
4. Đánh nhầm: chip Xem, chọn Đã soát, bấm [[Gỡ dấu đã soát]].

**Lý do và việc**
| Lý do | Việc cần làm |
|---|---|
| Đã giao, chưa có hoá đơn | Kế toán lập hoá đơn |
| Đã thu tiền, qua ngày giao, chưa bấm Đã giao | Sales: bấm Đã giao, hoặc huỷ đơn và hoàn tiền |
| Qua ngày giao, chưa giao và chưa thu | Sales: bấm Đã giao hoặc huỷ đơn |
| Hợp đồng qua ngày, chưa có hoá đơn | Kế toán gắn hoá đơn vào hợp đồng hoặc lập hoá đơn |
| Hoá đơn còn nháp | Kế toán ghi sổ hoặc huỷ |
| Đã ghi sổ, chưa có hoá đơn điện tử | Kế toán bấm Xuất hoá đơn điện tử |
| Tiền đã về, không thấy bill | Quầy tìm lại bill |

**Lưu ý**
- 21:35 máy tự xuất đơn đã giao và bill quầy còn sót, kể cả chưa thấy tiền. Thuế theo ngày xuất.
- Máy để lại thì ghi vì sao dưới đơn.
- Đơn không được xuất: đánh dấu đã soát trước 21:35.
- Dòng gợi ý bill trùng: so món trước khi đánh dấu.
- Số tiền, tình trạng đổi thì đơn tự hiện lại.

## Đơn hôm trước máy tự ghi sổ
Từ khoá: đơn hôm qua, bill quầy hôm qua, tiền về sau nửa đêm, kéo đơn sang hôm nay, tự ghi sổ, đơn còn treo, đơn nháp ngày cũ, sang năm mới, thuế 10%

| Ai dùng | Màn hình | Nút chính |
|---|---|---|
| Kế toán | Đơn còn treo (/don-con-treo) | Không cần bấm |

Đơn của Sales và bill tại quầy hôm trước còn nháp thì máy tự chuyển sang hôm nay, ghi sổ và xuất hoá đơn mang ngày hôm nay, kể cả khi còn thiếu thông tin. Máy làm lúc 07:35, 13:35 và 21:35.

**Kế toán thấy gì**
- 22:00 nhóm Zalo Kế toán nhận một dòng: máy đã chuyển mấy đơn, tổng bao nhiêu tiền. Chỉ để biết.
- Ngày bán gốc vẫn được giữ trên hoá đơn. Kiểm bánh, Kiểm kho và tiền mặt nộp quỹ của quầy tính theo ngày bán gốc.

**Máy để lại cho người xem**
| Đơn | Việc cần làm |
|---|---|
| Hàng tặng chưa khai xong, chờ duyệt; phiếu tạm tính; đơn 0 đồng | Gỡ theo lý do ở màn Đơn còn treo. Xong thì lượt sau máy tự làm |
| Đã bán quá 14 ngày mà vẫn chưa ghi sổ được | Xem ở Sót hoá đơn, lượt 21:35 máy thử tiếp |

**Lưu ý**
- Đơn bán năm 2026 chuyển sang 2027 tính thuế 10% theo ngày xuất.
- Tắt tự ghi sổ ở Cài đặt cuối ngày thì máy cũng ngừng việc này.

## Nhập tệp sao kê ngân hàng
Từ khoá: nhập sao kê, sao kê ngân hàng, sổ phụ, đối chiếu sổ phụ, đối chiếu ngân hàng, số dư ngân hàng, chốt số dư, bank statement, bank reconciliation, import sao kê, thiếu giao dịch, nạp bù sao kê, CSV, SePay thiếu

| Ai dùng | Màn hình | Nút chính |
|---|---|---|
| Kế toán | Nhập sao kê (/nhap-sao-ke) | Ghi ... dòng vào sổ, Chốt số dư ngày ... |

Mỗi tháng thả sổ phụ từng tài khoản. Máy so với SePay, sổ cái, chỉ đúng khoản thiếu hay lệch.

**Các bước**
1. Tải sổ phụ đủ một tháng dạng Excel, có cột Số dư.
2. Mục 1. Chọn tài khoản. Tệp có ghi số tài khoản thì máy tự chọn.
3. Mục 2. Bấm [[Chọn tệp Excel hoặc CSV]].
4. Mục 3. Đọc kết quả đối chiếu: Đủ dòng hay Tệp thiếu dòng, số khoản App thiếu, số khoản Sổ phụ không có, và chênh lệch với sổ cái.
5. Mục 4. Có dòng app còn thiếu thì bấm Ghi ... dòng vào sổ.
6. Khớp đủ thì bấm nút Chốt số dư ngày ... Màn Tiền hiện có tính từ số này, sổ cái không đổi.

**Vì sao bị chặn**
| Máy báo | Cách gỡ |
|---|---|
| Tệp nặng quá 20 MB. ... | Cắt sao kê theo tháng |
| Tệp không ghi số tài khoản. ... | Chọn tài khoản ở mục 1 rồi chọn lại tệp |
| Chưa chốt được số dư: ... tệp đang thiếu dòng ... | Tải lại sổ phụ đủ kỳ |
| Chưa chốt được số dư: Kỳ sổ phụ còn trong ngày hôm nay. ... | Tải lại sổ phụ vào ngày hôm sau |
| Có ... khoản trong sổ mà sổ phụ không có. ... | Xem các khoản liệt kê, thường là tệp chưa đủ kỳ |

**Lưu ý**
- Máy chỉ thêm dòng thiếu, không ghi đè, không ghi bút toán.
- Khoản kế toán đã huỷ thì máy không thêm lại, có mục riêng.
- Thu mua không thấy số dư sổ cái.

## Số dư ngân hàng so với sổ cái
Từ khoá: số dư ngân hàng, chênh lệch sổ cái, chốt số dư cuối năm, 31/12, số dư đầu kỳ, bank balance, Shinhan lệch

| Ai dùng | Màn hình | Nút chính |
|---|---|---|
| Kế toán, Giám đốc | Nhập sao kê (/nhap-sao-ke), cuối màn | Tới hết ngày ... |

Bảng từng tài khoản: số dư ngân hàng, số dư sổ cái, chênh lệch và số tiền đang chờ gắn chứng từ. Bấm [[Tới hết ngày]] để chọn ngày, ví dụ 31/12 để lấy số cuối năm.

**Đọc phần So với sổ cái khi thả sổ phụ**
- Có sẵn từ trước kỳ: chênh lệch số dư đầu kỳ, do kế toán trưởng quyết cách ghi.
- Tiền vào, tiền ra chưa lên sổ cái: xử lý ở màn Sao kê chưa có chứng từ. Số âm nghĩa là sổ cái ghi nhiều hơn ngân hàng.

**Lưu ý**
- Tài khoản ghi Chưa có số thật: thả sổ phụ rồi chốt số dư.
- Shinhan báo số dư mỗi ngày. Chốt số dư một lần, từ đó 7 giờ 15 sáng máy tự so, lệch mới báo Kế toán.

## Đối soát bill trả chuyển khoản mọi điểm bán
Từ khoá: đối soát chuyển khoản, đối soát CK, Sales Online, không theo mã QR, bill chuyển khoản, chưa khớp tiền, chưa đối soát được, khớp đủ tiền, tổng theo bộ lọc, bank transfer reconcile, DSCK

| Ai dùng | Màn hình | Nút chính |
|---|---|---|
| Quản lý cửa hàng, Kế toán, Giám đốc | Đối soát chuyển khoản (/doi-soat-chuyen-khoan) | [[Chưa khớp đủ tiền]] |

Mọi bill trả chuyển khoản của một ngày, đủ mọi điểm bán (cả Sales Online: đơn đặt trước, bill mã SOL), bill chưa khớp lên đầu.

**Các bước**
1. Mở Đối soát chuyển khoản ở phân hệ Thu ngân POS hoặc Kế toán. Đổi ngày bằng ‹ › hoặc ô ngày.
2. Thẻ tóm tắt ghi tổng bill cả ngày, ô [[Chưa khớp đủ tiền]] kèm số còn thiếu, ô [[Đã khớp đủ]], chip từng điểm bán. Điểm chưa có bill trong ngày vẫn có chip, số 0. Bấm ô nào là lọc đúng nhóm đó.
3. Đang lọc thì dòng Tổng theo bộ lọc cộng đúng các bill đang hiện.
4. Gõ mã bill, số hoá đơn, tên khách vào ô tìm, hoặc quét mã.
5. Bấm một bill có chữ Dò tiền để mở bảng Dò tiền chuyển khoản, xem mục kế tiếp.

**Vì sao bị chặn**
| Máy báo | Cách gỡ |
|---|---|
| Màn Đối soát chuyển khoản chỉ mở cho Quản lý cửa hàng và Kế toán. | Nhờ quản lý mở |

**Lưu ý**
- Mỗi bill có chip tiền (Đã khớp đủ tiền, Mới nhận ..., Chưa khớp khoản nào) và chip Đã ghi sổ / Chưa ghi sổ.
- Bill chuyển khoản chưa khớp đủ tiền thì máy chưa tự ghi sổ.
- Khách Sales chuyển không theo mã QR: chip Sales Online, bấm bill chưa khớp, dò tiền rồi gắn.
- Bill không rõ điểm nằm ở chip Chưa rõ điểm, gặp thì báo quản trị hệ thống.

## Gắn khoản khách chuyển thẳng vào tài khoản công ty
Từ khoá: SePay không ghi nhận, khách chuyển vào tài khoản công ty, tài khoản chính, MB, vào thẳng TK công ty, dò tiền, gắn giao dịch, tiền chưa gắn chứng từ, chuyển sai tài khoản

| Ai dùng | Màn hình | Nút chính |
|---|---|---|
| Quản lý cửa hàng, Kế toán, Giám đốc | Đối soát chuyển khoản (/doi-soat-chuyen-khoan) | [[Gắn vào hoá đơn]] |

Khách xin số tài khoản rồi chuyển tay vào tài khoản chính, không qua mã QR, nên dò ở tài khoản điểm không thấy.

**Các bước**
1. Ở Đối soát chuyển khoản bấm bill. Bảng Dò tiền chuyển khoản mở ra.
2. Bấm chip [[Vào thẳng TK công ty]] (hoặc khung gợi ý vàng "Có ... khoản đúng ...").
3. Cần thì đổi ngày [[Hôm trước]], [[Hôm sau]].
4. Đối chiếu giờ, số tiền với điện thoại khách, chọn khoản, bấm [[Gắn vào hoá đơn]].

**Vì sao bị chặn**
| Máy báo | Cách gỡ |
|---|---|
| Khoản này vào thẳng tài khoản chính công ty, không phải tài khoản của điểm .... Chỉ Quản lý cửa hàng hoặc Kế toán được gắn ... | Thu ngân không gắn được, nhờ quản lý |
| Khoản này đã thuộc về .... Một khoản tiền chỉ thuộc về một chứng từ. | Chọn khoản khác, hỏi kế toán khoản đó của ai |
| Dòng sao kê này không có số tham chiếu ngân hàng nên máy không gắn được. ... | Báo quản trị hệ thống kiểm dòng đó |

**Lưu ý**
- Nghe "SePay không ghi nhận" thì mở chip này trước. Tài khoản chính còn nhận tiền khách sỉ trả nợ, đối chiếu kỹ.
- Lệch tiền máy vẫn gắn, ghi số lệch vào ghi chú đối soát.
- Khoản quá 24 giờ chưa thuộc đơn hay phiếu nào nằm trong tin "Tiền vào chưa có chứng từ" lúc 09:00 ngày làm việc.

## Ký nhận biên nhận nộp tiền mặt
Từ khoá: nộp quỹ, nộp tiền mặt, biên nhận nộp tiền, ký nhận tiền, tiền mặt quầy, bảng kê mệnh giá, lệch tiền mặt, cash deposit

| Ai dùng | Màn hình | Nút chính |
|---|---|---|
| Kế toán, Giám đốc | Biên nhận nộp tiền mặt (/nop-quy) | [[Ký nhận tiền (kế toán / giám đốc)]] |

Thu ngân lập biên nhận, đếm theo mệnh giá, ký bên giao. Kế toán hoặc giám đốc đếm lại và ký nhận.

**Các bước**
1. Mở màn, lọc trạng thái ([[Chờ ký nhận]]...), khoảng ngày, ô tìm.
2. Mở phiếu Chờ ký nhận. Đối chiếu bảng mệnh giá với tiền thực nhận; dòng đỏ "Lệch ..." là chênh với số kỳ vọng.
3. Bấm [[Ký nhận tiền (kế toán / giám đốc)]], ký vào khung, lưu chữ ký.
4. Bấm [[Tải biên bản PDF]]. Ở danh sách bấm [[Tải Excel]] để xuất theo bộ lọc.

**Vì sao bị chặn**
| Máy báo | Cách gỡ |
|---|---|
| Chỉ kế toán hoặc giám đốc được ký nhận tiền. | Nhờ đúng người ký |
| Bên giao và bên nhận không được là cùng một người. | Người khác ký nhận |
| Phiếu đang ở trạng thái ..., chưa hoặc không còn chờ ký nhận. | Kiểm trạng thái phiếu |

**Lưu ý**
- Ký nhận xong phiếu khoá cứng, kể cả bảng mệnh giá.
- Ký nhận không sinh bút toán. Kế toán hạch toán tiền nộp quỹ riêng.
- Lệch tiền xử lý thế nào: việc này do giám đốc quyết.

## Chi tiền và đóng phiếu hoàn tiền khách
Từ khoá: hoàn tiền, cash-back, refund, trả lại tiền khách, phiếu hoàn tiền, đối soát lệnh chi, uỷ nhiệm chi hoàn tiền, phiếu chi hoàn tiền

| Ai dùng | Màn hình | Nút chính |
|---|---|---|
| Kế toán | Hoàn tiền (/hoan-tien) | [[Hoàn thành và ghi sổ]] |

Sales lập phiếu hoàn tiền. Kế toán chuyển khoản trả khách từ tài khoản MB công ty, rồi khép phiếu.

**Các bước**
1. Mở Hoàn tiền, lọc chip [[Chờ chi]].
2. Mở phiếu, chuyển khoản với nội dung bắt đầu bằng THE VAGABOND HOAN TIEN kèm mã phiếu.
3. Ở danh sách bấm [[Đối soát lệnh chi]]. Máy khớp giao dịch, báo riêng phiếu lệch tiền và phiếu trùng giao dịch.
4. Mở phiếu, bấm [[Đính uỷ nhiệm chi]], chọn tệp UNC.
5. Gửi UNC cho khách, bấm [[Hoàn thành và ghi sổ]].

**Hạch toán**
| Nợ | Có | Khi nào |
|---|---|---|
| 131 (khách) | Tài khoản ngân hàng chi (MB 11211) | Hoàn thành và ghi sổ |

**Lưu ý**
- Phiếu chỉ khép được khi có tệp UNC; dòng sao kê SePay không thay được UNC.
- Ghi sổ rồi không sửa được: liên hệ kế toán trưởng.
- Có hoàn hay không, hoàn bao nhiêu: việc này do giám đốc quyết.

## Hệ thống soát sẵn phiếu hoàn tiền trước khi chi
Từ khoá: soát hoàn tiền, nên chi, cần xem, bằng chứng chat, đoạn chat khách, chọn nhầm nút, hoàn trùng, tài khoản khách

| Ai dùng | Màn hình | Nút chính |
|---|---|---|
| Kế toán | Hoàn tiền (/hoan-tien) | [[Xem đoạn chat]] |

Phiếu Chờ chi có khung soát ngay đầu phiếu và nhãn trên danh sách: Nên chi hoặc Cần xem. Hệ thống chỉ nhắc, không tự chi và không chặn.

**Các bước**
1. Mở Hoàn tiền, lọc chip [[Chờ chi]], mở phiếu.
2. Đọc năm dòng: Tiền khách đã trả, Loại phiếu, Khách nhắn trong chat, Tài khoản nhận, Hoàn trùng.
3. Bấm [[Xem đoạn chat]] để đọc đúng đoạn khách xin hoàn. Khách gửi ảnh tài khoản thì mở ảnh, so với số trên phiếu.
4. Nên chi thì làm tiếp như cũ. Cần xem thì xử dòng được nêu trước khi chuyển tiền.

**Gặp thì làm gì**
| Hệ thống báo | Cách gỡ |
|---|---|
| Chọn nhầm nút, đây là tiền dư | Từ chối phiếu, Sales lập lại bằng Chuyển lại tiền dư, nếu không doanh thu bị giảm sai |
| Chưa có chat của khách | Đơn quầy hoặc khách gọi điện: hỏi Sales, xem ảnh đính kèm rồi tự quyết |
| Tài khoản khác số khách nhắn | Hỏi lại khách qua Sales, chưa chi |

**Lưu ý**
- Phiếu lập từ bản này trở đi có thêm ảnh đoạn chat do hệ thống đính.
- Chat Zalo riêng của nhân viên không được đọc và không chép vào phiếu.
- Tiền quẹt thẻ, OnePay chỉ thấy khi báo cáo của ngân hàng đã về.

## Khách chuyển tiền trả trước vào tài khoản Giám đốc: chọn tài khoản và ghi sổ
Từ khoá: Giám đốc thu hộ, tài khoản cá nhân Giám đốc, phải thu Giám đốc, 1388, nạp trả trước, chưa khai tài khoản, prepayment

| Ai dùng | Màn hình | Nút chính |
|---|---|---|
| Kế toán | Số dư trả trước của khách (/so-du-tra-truoc) | [[Chọn tài khoản]] |

Tiền khách vào tài khoản cá nhân Giám đốc thì công ty ghi phải thu lại Giám đốc. Chọn tài khoản một lần, phiếu sau dùng chung.

**Các bước**
1. Mở Số dư trả trước của khách, bấm [[＋ Nạp tiền trả trước]].
2. Ở Tiền về đâu chọn Tài khoản cá nhân Giám đốc.
3. Báo chưa chọn tài khoản thì bấm [[Chọn tài khoản]] ngay dưới lời báo.
4. Gõ số tài khoản (ví dụ 1388), bấm dòng đúng, rồi [[Dùng tài khoản này]].
5. Nhập khách, số tiền, ảnh chuyển khoản, bấm [[Lưu và gửi kế toán ghi sổ]].
6. Thấy tiền về thì mở sổ của khách, bấm [[Ghi sổ phiếu nạp]].

**Vì sao bị chặn**
| Máy báo | Cách gỡ |
|---|---|
| Chưa chọn Tài khoản phải thu Giám đốc thu hộ | Kế toán làm bước 3; Sales không có nút này |
| Tài khoản đang theo dõi theo đối tượng | Không chọn 131, 331; chọn tài khoản phải thu khác |
| Danh sách trống | Tạo tài khoản phải thu chi tiết cho Giám đốc trước |

**Hạch toán**
| Nợ | Có | Khi nào |
|---|---|---|
| Tài khoản đã chọn (ví dụ 1388) | 131 (khách) | Ghi sổ phiếu nạp |

**Lưu ý**
- Quản trị cũng sửa được ở Cài đặt, thẻ Hoá đơn & kế toán, mục Khách nạp tiền trả trước.
- Đổi tài khoản chỉ áp cho phiếu lập sau, không sửa phiếu đã ghi sổ.

## Khai tài sản và chạy khấu hao
Từ khoá: tài sản, tài sản cố định, TSCĐ, công cụ dụng cụ, CCDC, khấu hao, phân bổ 242, 214, asset, depreciation, ghi sổ tài sản

| Ai dùng | Màn hình | Nút chính |
|---|---|---|
| Kế toán | Tài sản (/tai-san) | [[Khai và ghi sổ]] |

**Các bước khai**
1. Lần đầu bấm [[Lập sáu nhóm tài sản]].
2. Bấm [[Khai tài sản]], chọn nhóm (nhóm quyết định số năm và tài khoản chi phí).
3. Điền tên như trên hoá đơn, nguyên giá (chưa gồm thuế GTGT được khấu trừ), ngày bắt đầu dùng, số năm, số đã trích trước (nếu có), nơi để.
4. Bấm [[Khai và ghi sổ]]. Máy dựng lịch khấu hao theo tháng.
5. Tài sản còn nháp: mở, bấm [[Ghi sổ tài sản này]].

**Các bước khấu hao hằng tháng**
1. Ở Tài sản bấm [[Khấu hao]]. Màn hiện số kỳ tới hạn, tổng tiền, chia theo bộ phận.
2. Bấm nút Ghi sổ khấu hao ... kỳ, đồng ý.

**Vì sao bị chặn**
| Máy báo | Cách gỡ |
|---|---|
| Nhóm Công cụ dụng cụ chưa lập được (242 chưa là tài khoản giữ giá trị) | Bấm [[Xem và mở khoá]], đọc kỹ rồi mới đồng ý |

**Hạch toán**
| Nợ | Có | Khi nào |
|---|---|---|
| Chi phí khấu hao của bộ phận (6274 bếp, 6424 quản lý...) | 2141 hao mòn | Ghi sổ khấu hao tài sản cố định |
| Chi phí của bộ phận | 242 | Phân bổ công cụ dụng cụ |

**Lưu ý**
- Bút toán khấu hao đã ghi chỉ huỷ được, không xoá.

## Khoá sổ và vì sao báo "Sổ đã khoá"
Từ khoá: khoá sổ, khóa sổ, chốt sổ, sổ đã khoá, không huỷ được, không sửa được hoá đơn cũ, mở khoá, period closing, lock

| Ai dùng | Màn hình | Nút chính |
|---|---|---|
| Kế toán trưởng, Giám đốc | Khoá sổ (/khoa-so) | [[Lưu cấu hình khoá sổ]] |

Chứng từ của ngày đã khoá thì không ghi sổ, không huỷ, không sửa được nữa, trên app hay trên Desk đều vậy.

**Các bước**
1. Mở Khoá sổ. Thẻ xanh "Đang khoá đến hết ..." hoặc thẻ cam "Chưa khoá gì".
2. Tự khoá sau bao nhiêu ngày: chọn [[Không khoá]], [[3 ngày]], [[7 ngày]], [[15 ngày]], [[31 ngày]], hoặc gõ ô Số ngày khác.
3. Mốc khoá cứng: chọn ngày cuối kỳ đã chốt (không chọn được hôm nay). Để trống nếu chưa cần.
4. Bấm [[Lưu cấu hình khoá sổ]].

**Vì sao bị chặn**
| Máy báo | Cách gỡ |
|---|---|
| Sổ ngày ... đã khoá (khoá đến hết ...) nên không đụng vào ... được nữa ... | Chứng từ thuộc kỳ đã chốt. Liên hệ kế toán trưởng |
| Chỉ kế toán trưởng hoặc giám đốc mới đụng được vào khoá sổ. | Nhờ đúng người |

**Lưu ý**
- Cần sửa thật một tờ cũ thì kế toán trưởng mở khoá riêng tờ đó: xem mục "Mở khoá riêng một tờ đã khoá sổ".
- Thẻ đỏ "Đang có ... hoá đơn được mở khoá" nhắc sửa xong phải đóng lại.
- Danh sách loại chứng từ áp dụng ghi ở cuối màn.

## Mở khoá riêng một tờ đã khoá sổ
Từ khoá: mở khoá, mở khoá sổ, mở khoá chứng từ, sửa chứng từ cũ, sửa hoá đơn đã khoá, đóng khoá, khoá lại, unlock, sổ đã khoá

| Ai dùng | Màn hình | Nút chính |
|---|---|---|
| Kế toán trưởng, giám đốc | Khoá sổ (/khoa-so), hoặc Desk: mở chính tờ đó | [[Mở khoá tờ này]], [[desk:Mở khoá sổ]] |

Mở riêng một tờ thuộc kỳ đã khoá để sửa. Các tờ khác vẫn khoá. Máy ghi lý do và tên người mở.

**Các bước trên app**
1. Mở Khoá sổ, kéo xuống phần Mở khoá một tờ.
2. Chọn loại chứng từ, gõ số chứng từ, ghi lý do.
3. Bấm [[Mở khoá tờ này]].
4. Sửa xong, quay lại Khoá sổ, bấm [[Đóng khoá]] ở dòng tờ đó.

**Các bước trên Desk**
1. Mở chính tờ cần sửa. Tờ thuộc kỳ khoá thì có nút [[desk:Mở khoá sổ]].
2. Ghi lý do, bấm [[desk:Mở khoá]].
3. Sửa xong bấm [[desk:Đóng khoá sổ]].

**Vì sao bị chặn**
| Máy báo | Cách gỡ |
|---|---|
| Phải ghi lý do mở khoá thì sau này còn giải trình được. | Ghi lý do rồi bấm lại |
| Không tìm thấy chứng từ ... | Kiểm lại số chứng từ và loại chứng từ đã chọn |
| Chỉ kế toán trưởng hoặc giám đốc mới đụng được vào khoá sổ. | Nhờ đúng người |

**Lưu ý**
- Không thấy nút: tờ đó chưa tới kỳ khoá, sửa được như thường; hoặc bạn không phải kế toán trưởng.
- Hoá đơn điện tử đã phát hành thì mở khoá cũng không sửa nội dung đã gửi cơ quan thuế. Liên hệ kế toán trưởng.
- Sửa xong phải đóng lại. Thẻ đỏ trên màn Khoá sổ liệt kê các tờ còn đang mở.

## Ngân hàng tách lệnh hoặc một giao dịch trả nhiều phiếu
Từ khoá: tách lệnh, nhiều giao dịch, gộp sao kê, chia sao kê, bộ sao kê, lương, 714.138.056, 450.000.000, 264.138.056, chờ đối chiếu sau

| Ai dùng | Màn hình | Nút chính |
|---|---|---|
| Kế toán | Hồ sơ thanh toán, Thanh toán nội bộ, Hoàn tiền | [[Đối chiếu tay]], [[Gán]] |

Câu hỏi của kế toán: “thanh toán lương 714.138.056 mà ngân hàng tách làm 2 lệnh 450.000.000 + 264.138.056 nên không ghi nhận thanh toán được”.

1. Mở đúng hồ sơ, chọn [[Đối chiếu tay]].
2. Chọn hai dòng cùng tài khoản. Thanh tổng hiện số đã chọn và phần còn thiếu. Ví dụ trên phải chọn cả 450.000.000 và 264.138.056.
3. Khi đủ đúng tiền hồ sơ, nút [[Gán]] sáng. Máy kiểm lại phần tiền còn lại trên máy chủ trước khi nhận.
4. Với APP, đính UNC và [[Ghi nhận đã thanh toán]]. Với hoàn tiền, chọn sao kê và ghi sổ chứng từ là hai bước riêng; phiếu chi còn nháp chưa phải là đã ghi sổ.

Một giao dịch trả nhiều hồ sơ: chọn cùng dòng ở mỗi hồ sơ, máy chỉ giữ phần cần của hồ sơ đó. Nếu người khác vừa dùng hết phần còn lại, tải lại danh sách rồi chọn lại. Không nhập thêm giao dịch ngân hàng để bù.

APP đã chọn nhầm bộ nhưng chưa ghi sổ: [[Bỏ đối chiếu]] bỏ cả bộ đang giữ của hồ sơ. Nếu đã có bút toán ghi sổ, kế toán xử lý chứng từ theo lõi trước; máy không tự hủy bút toán.

## Bỏ bộ và hoàn ứng từ phiếu nội bộ
Từ khoá: bỏ bộ, nối nhầm, hoàn ứng, TTNB, chủ quỹ, chia giao dịch

| Ai dùng | Màn hình | Nút chính |
|---|---|---|
| Kế toán và người lập hoàn ứng | Thanh toán nội bộ, Hoàn tiền, Hồ sơ thanh toán | [[Bỏ đối chiếu]], [[Nối phiếu]] |

TTNB và hoàn tiền có [[Bỏ đối chiếu]] cho người được phân quyền. TTNB đã nối hồ sơ hoàn ứng thì mở hồ sơ đó gỡ liên kết trước. Hoàn tiền còn phiếu chi nháp hoặc đã ghi sổ thì kế toán xử lý phiếu chi trong ERPNext trước. Bỏ đối chiếu chỉ để chọn lại đúng bằng chứng, không có nghĩa phải chuyển tiền thêm.

Hoàn ứng từ TTNB: chọn phiếu nội bộ đã chi, số tiền lấy theo tổng bộ của phiếu và tài khoản nhận phải thuộc đúng người ứng. Một BT có thể chứng minh hai phần chi của hai TTNB; mỗi TTNB chỉ được nối một hồ sơ hoàn ứng. Không lấy lại nguyên BT làm một khoản hoàn ứng nữa.

## Ghi nhận thanh toán khi sao kê chưa về đủ
Từ khoá: ngoại lệ, ghi nhận kèm lý do, chờ đối chiếu sau, SePay chậm, kế toán trưởng

| Ai dùng | Màn hình | Nút chính |
|---|---|---|
| Kế toán trưởng | Hồ sơ thanh toán | [[Ghi nhận kèm lý do]] |

Kế toán trưởng có vai Accounts Manager được dùng [[Ghi nhận kèm lý do]] khi sao kê chưa về đủ. Vẫn cần UNC và các bước duyệt. Hồ sơ vào chip [[Chờ đối chiếu sau]]; chỉ hết chờ khi phân bổ sao kê lõi đã đủ. Người có vai Accounts User hoặc AP Kiểm soát (FIN) không có quyền ngoại lệ này.

## Thu công nợ bằng nhiều giao dịch, hoặc thu từng phần
Từ khoá: công nợ tiền vào, trả góp, thu một phần, nhiều khách, nhiều phiếu thu, bỏ bộ sao kê

| Ai dùng | Màn hình | Nút chính |
|---|---|---|
| Sales, kế toán | Phiếu công nợ, Tiền đã về | [[Khớp tay]], [[Chọn nhiều giao dịch hoặc thu một phần]], [[Bỏ đối chiếu]] |

1. Mở phiếu công nợ, bấm [[Khớp tay]], chọn [[Chọn nhiều giao dịch hoặc thu một phần]]. Nhập khoản thu của lần này, không vượt khoản còn phải thu.
2. Chọn các dòng cùng tài khoản công ty. Khi thanh tổng đủ khoản thu của lần này, bấm [[Gán các dòng đã chọn]]. Một dòng lớn hơn khoản thu chỉ dùng phần cần; phần dư còn dành cho phiếu khác.
3. Máy lập phiếu thu nháp riêng cho từng mã khách. Kế toán vào [[Tiền đã về]], đính UNC và ghi sổ từng phiếu. Phiếu nháp chưa làm giảm dư nợ sổ cái.
4. Khách chuyển đợt sau thì mở lại phiếu, chọn khoản còn phải thu. Không chọn lại phần đã gán ở đợt trước.

Mất mạng sau khi bấm Gán: bấm lại để kiểm đúng lần đang gửi, không lập phiếu mới. Nếu chọn nhầm, kế toán dùng [[Huỷ phiếu]] cho nháp hoặc huỷ chứng từ đã ghi sổ đúng nghiệp vụ, rồi [[Bỏ đối chiếu]] để chọn lại cả bộ. Không xoá chứng từ, không gỡ huỷ phiếu cũ để dùng lại bộ đã nhả. Không yêu cầu khách chuyển tiền thêm chỉ vì đã bỏ đối chiếu.

Không thấy sao kê vẫn có lối [[Không thấy giao dịch nào khớp]] dành cho kế toán đính UNC theo luồng hiện có.

## Xem giá vốn tạm tính và giá bán đề xuất của bánh đang bán
Từ khoá: giá vốn tạm tính, giá vốn nguyên liệu, food cost, costing, hệ số giá bán, lãi số lần, markup, phần trăm giá vốn, giá bán đề xuất, định giá, thiếu giá NVL, công thức vòng, vượt giá bán, dưới mục tiêu, GVT

| Ai dùng | Màn hình | Nút chính |
|---|---|---|
| Kế toán, kế toán giá thành, Giám đốc | Giá vốn tạm tính (/gia-von-tam-tinh) | [[Món đang bán]] |

Tiền nguyên liệu mỗi bánh theo công thức đang dùng, cộng dồn qua bán thành phẩm, theo giá kho hôm nay. Chưa gồm bao bì, công, hao hụt. Không đổi sổ sách.

**Các bước**
1. Phân hệ Kế toán, nhóm Giá thành, bấm Giá vốn tạm tính, thẻ [[Món đang bán]].
2. Lọc bằng chip nhóm, chip trạng thái hoặc ô tìm.
3. Thẻ có ô Giá vốn, Giá bán, Đề xuất và chip hệ số dạng "x5 · vốn 20%".
4. Bấm thẻ xem từng nguyên liệu và nguồn giá. Dòng có dấu › là bán thành phẩm, bấm để xuống tầng dưới.

**Chip trạng thái**
| Chip | Nghĩa là | Làm gì |
|---|---|---|
| Vượt giá bán | Giá vốn bằng hoặc cao hơn giá bán | Xem lại đơn vị trong công thức |
| Công thức vòng | Công thức trỏ vòng vào chính nó | Sửa công thức đó trên Desk |
| Thiếu giá NVL | Nguyên liệu chưa có giá nào | Khai bảng giá mua |
| Dưới mục tiêu | Giá bán chưa gấp đủ hệ số của nhóm | Đổi giá bán hay không: việc này do giám đốc quyết |

**Lưu ý**
- Nguồn giá lần lượt: Giá kho (bình quân kho có tồn), Giá khai trên mặt hàng, Bảng giá nhập.
- Món nhiều công thức chưa chọn mặc định thì chưa tính: tích Mặc định cho công thức đúng trên Desk.
- Món đang thử: dùng thẻ [[Món thử (R&D)]].
- Kế toán viên chỉ xem.

## Đặt hệ số mục tiêu và chốt bảng Giá vốn tạm tính
Từ khoá: hệ số mục tiêu, hệ số giá bán, đặt mục tiêu, chốt giá vốn, lưu giá vốn, bảng giá Giá vốn tạm tính, trung vị, target markup, price list

| Ai dùng | Màn hình | Nút chính |
|---|---|---|
| Kế toán trưởng, kế toán giá thành, Giám đốc | Giá vốn tạm tính (/gia-von-tam-tinh) | [[Hệ số mục tiêu]], [[Chốt vào bảng Giá vốn tạm tính]] |

Hệ số là giá bán gấp mấy lần giá vốn. Giá bán đề xuất = giá vốn nhân hệ số, làm tròn lên nghìn.

**Các bước (đặt hệ số)**
1. Ở thẻ [[Món đang bán]] bấm [[Hệ số mục tiêu]].
2. Mỗi nhóm một ô "x". Dòng dưới ô cho biết trung vị hiện tại của nhóm, gõ tới đâu hiện "tức giá vốn ...% giá bán" tới đó.
3. Để trống thì nhóm đó không có giá đề xuất. Bấm [[Lưu hệ số]].

**Các bước (chốt)**
1. Bấm [[Chốt vào bảng Giá vốn tạm tính]] ở cuối màn.
2. Đọc hộp Chốt giá vốn tạm: số món sẽ lưu, số món bỏ qua, ngày chốt. Bấm [[Chốt]].

**Vì sao bị chặn**
| Máy báo | Cách gỡ |
|---|---|
| Nhập số lớn hơn 1, tối đa 20. | Sửa ô hệ số trong khoảng đó |
| Tài khoản của bạn không có quyền đặt hệ số mục tiêu. / chốt giá vốn tạm tính. | Nhờ kế toán trưởng làm |

**Lưu ý**
- Hệ số mỗi nhóm là bao nhiêu: việc này do giám đốc quyết.
- Món thiếu giá nguyên liệu hoặc công thức vòng bị bỏ qua khi chốt.
- Mỗi món mỗi ngày một dòng trong bảng giá; chốt lại trong ngày thì ghi đè số của hôm đó.

## Tính giá món thử R&D bằng phiếu tính giá thử
Từ khoá: món thử, R&D, nghiên cứu, món mới, tính giá món mới, phiếu tính giá thử, giá vốn món thử, nguyên liệu chưa có mã, giá tay, dự toán giá, Sonneto Lab

| Ai dùng | Màn hình | Nút chính |
|---|---|---|
| Kế toán trưởng, kế toán giá thành, Giám đốc | Giá vốn tạm tính (/gia-von-tam-tinh), thẻ Món thử (R&D) | [[Phiếu tính giá thử mới]] |

Món chưa bán: nhập nguyên liệu tạm để có giá vốn và giá đề xuất. Không tạo mã hàng, không tạo công thức, không đổi sổ sách.

**Các bước**
1. Thẻ [[Món thử (R&D)]], bấm [[Phiếu tính giá thử mới]].
2. Gõ Tên món thử, chọn Nhóm bán dự kiến, Một mẻ ra, Đơn vị, Giá bán dự kiến nếu có.
3. Bấm [[Thêm nguyên liệu]], gõ ít nhất 2 chữ, chọn mã. Chưa có mã: ghi tên, đơn vị, bấm [[Thêm nguyên liệu chưa có mã]].
4. Gõ số lượng theo đơn vị kho. Dòng chưa có mã hoặc thiếu giá thì gõ giá tay.
5. Bấm [[Lưu phiếu]]. Không dùng nữa: [[Bỏ phiếu]].

**Vì sao bị chặn**
| Máy báo | Cách gỡ |
|---|---|
| Nhập tên món thử. | Gõ tên món |
| Một mẻ phải ra hơn 0. ... | Sửa ô Một mẻ ra |
| Dòng ... (...): ghi đơn vị cho nguyên liệu chưa có mã, ví dụ Gram. | Ghi đơn vị dòng đó |
| Phiếu ... vừa được sửa ở nơi khác. ... | Mở lại phiếu từ danh sách rồi sửa tiếp |
| Công thức của một bán thành phẩm trong phiếu trỏ vòng vào chính nó ... | Sửa công thức đó trên Desk |

**Lưu ý**
- Ô tìm báo mất mạng: bấm [[Tìm lại]], đừng ghi thành dòng chưa có mã.
- Phiếu ghi người lập, người sửa gần nhất, chip "Đã sửa N lần".
- Bỏ phiếu chỉ ẩn khỏi danh sách, vẫn tra được trên Desk.
- Kế toán viên chỉ xem.

## Tải bộ hồ sơ chứng từ của tháng để sao lưu
Từ khoá: bộ hồ sơ, hồ sơ chứng từ, sao lưu, backup, lưu trữ, tải hoá đơn, tải uỷ nhiệm chi, tệp nén, zip, quyết toán, thanh tra, BC20

| Ai dùng | Màn hình | Nút chính |
|---|---|---|
| Kế toán trưởng, Giám đốc | Báo cáo (/bao-cao), dòng Bộ hồ sơ chứng từ | Tải Mua hàng, Tải Thanh toán |

Mọi tệp gắn vào chứng từ của một tháng, đặt tên và xếp thư mục sẵn.

**Các bước**
1. Vào Báo cáo, nhóm Kế toán, chạm Bộ hồ sơ chứng từ. Màn mở sẵn tháng này; bấm Kỳ trước để lấy tháng trước.
2. Bấm nút Tải Mua hàng, rồi Tải Thanh toán. Tháng nhiều tệp thì chia phần; tải đủ các phần.
3. Mở tệp nén: thư mục theo năm, tháng, loại chứng từ, mã chứng từ. Tệp danh-muc ghi tên mới, tên gốc, đối tác.
4. Chép vào ổ sao lưu. Cần danh mục cả tháng: bấm [[Xuất Excel cho kế toán]].

**Vì sao bị chặn**
| Máy báo | Cách gỡ |
|---|---|
| ... chỉ mở cho Kế toán và giám đốc. | Nhờ quản trị hệ thống cấp quyền kế toán trưởng |
| Hồ sơ của kỳ này vừa có thay đổi. ... | Mở lại báo cáo, tải lại từ phần đầu |

**Lưu ý**
- Tháng tính theo ngày chứng từ. Giấy đính muộn vẫn vào tháng của chứng từ, nên tháng sau tải lại tháng trước một lần.
- Dòng ghi KHÔNG CÓ TRONG BỘ: mở chứng từ, đính lại tệp đó.
- Tệp chỉ gửi trong Zalo hay thư thì không có trong bộ.

## Dữ liệu hao hụt: tin thứ Hai và báo cáo đủ danh sách
Từ khoá: hao hụt, dữ liệu hao hụt, thực dùng, định mức, lệnh không cân, số cân, món không giữ tồn, đồ uống, kho bếp chưa kiểm kê, giá vốn lệch kho, bán thành phẩm chưa có công thức, waste, loss, BC18

| Ai dùng | Màn hình | Nút chính |
|---|---|---|
| Kế toán giá thành, kế toán, Giám đốc | Dữ liệu hao hụt (/du-lieu-hao-hut) | [[Xuất Excel cho kế toán]] |

Thứ Hai 08:00 máy báo chỗ dữ liệu tuần trước còn cần kiểm. Mỗi dòng ghi người xử lý.

**Các bước**
1. Đọc tin "Dữ liệu hao hụt tuần ..." trong nhóm Zalo, bấm link Mở: màn mở đúng tuần của tin, kể cả mở muộn.
2. Mỗi dòng: Việc cần kiểm, Chi tiết, Số, Đơn vị, Ai xử lý, Ghi chú. Cột Số không cộng tổng vì mỗi dòng một đơn vị.
3. Cần bản đủ: bấm [[Xuất Excel cho kế toán]].

**Các nhóm máy soi**
| Mục | Ai xử lý |
|---|---|
| Bánh giữ tồn bán ra, không thấy phiếu hoàn tất lệnh trong 14 ngày | Bếp |
| Máy chưa ghi đủ sản xuất đêm gần nhất (kèm lý do) | Kế toán giá thành |
| Món không giữ tồn bán theo công thức, chưa xác minh tiêu hao | Kế toán giá thành |
| Dấu hiệu cần kiểm số cân (đơn vị cân đong) | Bếp |
| Kho bếp lâu chưa kiểm kê | Bếp |
| Giá vốn hiện tại lệch giữa các kho, bán thành phẩm chưa có công thức | Kế toán giá thành |

**Lưu ý**
- Bán và lệnh tính theo ngày ghi sổ; tồn, giá vốn, công thức là số lúc đọc, ghi ở dòng "Đọc lúc".
- Hết dòng cảnh báo chưa có nghĩa là đủ dữ liệu tính hao hụt.
- Máy chỉ nêu số công thức ghi % hao hụt lớn hơn 0, không phân biệt 0% với chưa khai.
- Món nước đã trừ nguyên liệu theo công thức thì không bị nhắc.

## Đối soát nhà cung cấp tự động qua hộp thư doisoat@
Từ khoá: hộp thư đối soát, doisoat, email đối soát, ShopeeFood, GrabFood, GreenSM, chữ ký số, DKIM, tải tay, thư gốc, eml, đọc lại thư, sao kê đối tác

| Ai dùng | Màn hình | Nút chính |
|---|---|---|
| Kế toán, giám đốc duyệt | Đối soát nhà cung cấp | [[Đọc hộp thư ngay]], [[Duyệt]] |

Đối tác gửi file đối soát vào hộp thư doisoat@. Máy 15 phút đọc một lần, kiểm chữ ký số của thư, đọc file và đối chiếu với đơn.

**Các bước**
1. Mở Đối soát nhà cung cấp. Khối Hộp thư đối soát đầu màn ghi lần đọc gần nhất.
2. Cần ngay thì bấm [[Đọc hộp thư ngay]].
3. Mở nguồn đã nhận để xem dòng, thực nhận, phần lệch theo sáu bước.
4. Thư không có chữ ký số, hay file tải tay: chờ giám đốc bấm [[Duyệt]] hoặc [[Từ chối]].
5. Sửa mẫu đọc file xong: bấm [[Đọc lại thư gốc]] để đọc lại từ thư đã cất.

**Vì sao bị chặn**
| Máy báo | Cách gỡ |
|---|---|
| Máy chưa đọc hộp thư. Quản trị bật ở Cài đặt lõi, mục Hộp thư đối soát. | Quản trị dán mật khẩu doisoat@, bật, bấm [[Thử kết nối hộp thư]] |
| Thư không có chữ ký số | Chờ giám đốc duyệt, không tự nhận |

**Lưu ý**
- Chỉ đối chiếu, không sửa chứng từ quá khứ đã ghi sổ. Lệch thì liệt kê cho kế toán trưởng.
- Cần xem tận mắt thư gốc: [[Tải thư gốc (.eml) để kiểm →]].
- Tin Zalo ghi kèm tên cửa hàng. Từ v651 GrabFood đọc đúng đơn mã dài, đơn gộp hai mã: nguồn GrabFood còn dòng lỗi thì bấm [[Đọc lại thư gốc]].
- Dòng lỗi có Máy đọc được: "...": còn lỗi thì gửi nguyên câu đó cho kỹ thuật.
- Shinhan ký số hỏng từ phía ngân hàng; máy nhận theo xác nhận của Gmail. Thư cũ: bấm [[Kiểm lại thư]].

## Đối soát đối tác: máy tự khớp, tự đọc lại, tự xác nhận
Từ khoá: lệch tiền về, thư đối soát chưa về, báo cáo quá hạn, máy tự xác nhận, máy đọc lại tệp, Shinhan hai khoản, voucher Dine-Out, Grab thiếu tiền

| Ai dùng | Màn hình | Nút chính |
|---|---|---|
| Kế toán | Đối soát nhà cung cấp | Chip Cần xử lý, Lệch tiền về |

Mỗi giờ máy tự làm phần kế toán từng phải bấm từng nguồn. Kế toán chỉ mở nguồn máy để lại.

**Máy tự làm**
- Đọc lại tệp còn lỗi mỗi khi cách đọc được sửa.
- Shinhan trả mỗi máy thẻ một khoản: máy cộng các khoản cùng ngày trả rồi so với báo cáo.
- GrabFood có đơn tiền mặt: tiền về đúng bằng báo cáo thì nhận luôn.
- GrabFood thiếu đúng bằng một lượt voucher Dine-Out bị làm lại (lượt sau trong 15 phút đã có bill): máy ghi Đã thấy tiền về, lượt bỏ đi thành Không áp dụng kèm lý do. Đã chọn tay cũng vậy.
- Nguồn đủ năm bước xanh: máy tự xác nhận. Cần ngay thì bấm [[Xác nhận đã đối soát]].

**Tin Zalo**
Gửi 09:00 ngày làm việc, mỗi việc nhắc một lần:
- Báo cáo đối tác quá 3 ngày làm việc chưa về. OnePay, Shinhan: tiền đã về quá 2 ngày làm việc mà chưa có báo cáo. Cuối tuần, ngày lễ không tính.
- Lệch tiền về máy không tìm ra lý do; báo đã chuyển quá 2 ngày làm việc mà chưa thấy tiền.

**Khi có tin**
1. Báo cáo chưa về: máy đã tìm doisoat@ và Gmail của tiệm, vẫn thiếu thì hỏi đối tác hoặc tải tay tệp gốc.
2. Lệch tiền về: mở nguồn xem hai con số và lý do, hỏi đối tác phần chênh.

**Lưu ý**
- Chỉ đổi trạng thái đối soát, không tạo hay sửa chứng từ, không ghi sổ.
- Số liệu đổi thì xác nhận tự gỡ, đủ bước lại thì máy xác nhận lại.

## Đối soát đối tác: máy đọc thẳng Gmail của tiệm
Từ khoá: Gmail, hộp thư gốc, thư Shinhan không về, báo cáo Shinhan thiếu, mật khẩu ứng dụng, chuyển tiếp bị từ chối, doisoat

| Ai dùng | Màn hình | Nút chính |
|---|---|---|
| Giám đốc | Cài đặt lõi, mục Hộp thư đối soát | Mật khẩu ứng dụng của Gmail |
| Kế toán | Đối soát nhà cung cấp | Chỉ xem dòng Gmail của tiệm |

Ngân hàng gửi báo cáo vào Gmail của tiệm. Bản chuyển tiếp sang doisoat@ có ngày bị từ chối nên thiếu báo cáo. Máy đọc thẳng Gmail mỗi 15 phút.

**Nối một lần (Giám đốc)**
1. Đăng nhập Gmail của tiệm, mở myaccount.google.com/apppasswords. Trang báo không dùng được thì bật Xác minh 2 bước trước.
2. Đặt tên ERP, bấm Tạo, chép 16 chữ.
3. Mở Cài đặt lõi, mục Hộp thư đối soát, dán vào ô Mật khẩu ứng dụng của Gmail, bấm Lưu.
4. Mở Đối soát nhà cung cấp, bấm [[Thử kết nối hộp thư]].

**Lưu ý**
- Lượt đầu đọc lại 45 ngày, báo cáo còn thiếu tự vào.
- Máy chỉ tìm thư của Người gửi tin cậy có tệp báo cáo, không đánh dấu đã đọc, không xoá, không lưu thư khác.
- Thư có ở cả hai hộp chỉ nhận một lần.
- Đổi mật khẩu Google thì mật khẩu ứng dụng mất hiệu lực, phải tạo lại.

## Đối soát beFood: tải tay Báo cáo kinh doanh
Từ khoá: beFood, befood, Be Food, báo cáo kinh doanh, tải tay, mẫu chưa nhận, đối soát beFood, 1317, phải thu đối tác beFood

| Ai dùng | Màn hình | Nút chính |
|---|---|---|
| Kế toán | Nhận file đối soát | [[Chọn file từ thiết bị]], [[Nhận ... dòng, gửi giám đốc duyệt]] |

beFood không gửi file đối soát qua email. Kế toán tải tệp Báo cáo kinh doanh (.xlsx) trên trang quản lý cửa hàng beFood rồi đưa vào máy.

**Các bước**
1. Trên trang beFood, tải Báo cáo kinh doanh của ngày hoặc khoảng ngày cần đối soát, giữ nguyên tệp .xlsx.
2. Mở Nhận file đối soát, bấm [[Chọn file từ thiết bị]], chọn tệp vừa tải.
3. Máy ghi mẫu beFood, số đơn thành công, tiền hàng, phí, thu nhập. Bấm nút Nhận để gửi giám đốc duyệt.
4. Máy nối từng đơn với bill nguồn BeFood theo mã đơn 8 số thu ngân đã gõ.
5. Tiền beFood về ngân hàng ("beFood thanh toan ky ..."): ở Sao kê chưa có chứng từ máy soạn sẵn Nợ ngân hàng, Có 1317 Phải thu đối tác - Befood; kiểm rồi bấm [[Duyệt và ghi sổ]].

**Vì sao bị chặn**
| Máy báo | Cách gỡ |
|---|---|
| Mẫu chưa nhận | Tệp tải trước bản này: tải lại đúng tệp đó, máy đọc lại vào nguồn cũ |
| Tệp beFood có Khoản cấn trừ (hay Khoản cộng thêm) ... | Máy chưa có mẫu cho khoản này; kế toán kiểm tay với beFood |
| Giá trị sau KM trừ các khoản phí, thuế khác thu nhập tạm tính | Kiểm dòng đó trên trang beFood |

**Lưu ý**
- Đơn không thành công thì máy bỏ qua, kể cả khi tệp còn in thu nhập.
- Bill BeFood chưa có báo cáo thì hiện Chờ báo cáo ở màn Bill chưa khớp đối tác, không gửi tin nhắc.

## Đối soát thẻ tín dụng: dòng Meta tự nối với bút toán Chi phí Meta
Từ khoá: thẻ tín dụng, Shinhan, FACEBK, Meta, chưa nối, Chi phí Meta, sao kê thẻ, chi khác, bút toán Meta

| Ai dùng | Màn hình | Nút chính |
|---|---|---|
| Kế toán | Đối soát nhà cung cấp (nhóm Thẻ tín dụng), Chi phí Meta | [[Đối chiếu lại]] |

Dòng FACEBK trên sao kê thẻ nối theo màn **Chi phí Meta**, không cần làm hai lần:
- Bút toán Meta của tháng đã ghi sổ: dòng thành Đã nối, ghi tên bút toán. Bản gõ tay và bản từ thư của cùng giao dịch nối chung một bút toán.
- Kế toán bấm "Đã ghi ở chứng từ khác" ở Chi phí Meta: dòng thành Đã nối, ghi lý do.
- Chưa ghi sổ: dòng ghi "Chờ bút toán Chi phí Meta tháng ...". Vào Chi phí Meta lập và ghi sổ; mỗi giờ máy đối chiếu lại.

Bảng gõ tay (tệp xlsx) không có ô Đến hạn nên tự nó không dựng được dư nợ. Khi cùng kỳ đã có bản sao kê gốc (PDF hay thư Shinhan), bước 4 Khớp tiền lấy kết quả dư nợ của bản gốc đó và ghi tên bản gốc ở khung Số dư thẻ. Không cần tải thêm. Kỳ đầu tiên của thẻ chưa có sao kê kỳ trước thì bản gốc cũng chưa dựng được dư nợ.

Dòng trả nợ thẻ, lãi: Không áp dụng. Chi khác không thuộc Meta (Frappe Cloud, Zalo, nhà hàng, phí thường niên): xem mục dưới.

## Đối soát thẻ tín dụng: soạn chứng từ chi cho khoản không thuộc Meta
Từ khoá: thẻ tín dụng, Shinhan, chi khác, chứng từ chi, 3411, soạn chứng từ chi, Frappe Cloud, Zalo, phí thường niên, hoàn tiền thẻ

| Ai dùng | Màn hình | Nút chính |
|---|---|---|
| Kế toán | Đối soát nhà cung cấp (nhóm Thẻ tín dụng), Nguồn đối soát | [[Soạn chứng từ chi]] |

Máy soạn sẵn chứng từ cho từng giao dịch thẻ: ngày giao dịch, số tiền, đơn vị chấp nhận thẻ, Có 3411. Kế toán chỉ chọn tài khoản chi rồi ghi sổ.
1. Mở nguồn sao kê thẻ, chip **Cần xem**. Dòng chi không thuộc Meta có nút **Soạn chứng từ chi**.
2. Bấm nút. Chọn **Dùng tài khoản gợi ý** (máy lấy tài khoản lần trước đã ghi cho cùng đơn vị) hoặc **Chọn tài khoản khác** rồi gõ số hiệu hay tên để tìm.
3. Chọn **Ghi sổ ngay** (Kế toán trưởng) hoặc **Lưu nháp** để người có quyền ghi sổ xem sau. Nháp đã có thì bấm lại nút, chọn **Ghi sổ nháp**.
- Dòng thành Đã nối, ghi tên chứng từ chi. Bản gõ tay và bản từ thư của cùng giao dịch ra MỘT chứng từ.
- Hoàn tiền (refund) ghi ngược: Nợ 3411, Có tài khoản đã chọn.
- Không chọn được tài khoản công nợ, tiền, tài khoản nhóm hay chính 3411.
- Dòng FACEBK không có nút này: ghi ở màn Chi phí Meta.

## Đối soát: dòng chưa có hoá đơn bán và đọc lại tệp tải tay bị lỗi
Từ khoá: không thấy chứng từ, chưa có hoá đơn bán, hoá đơn nháp, OnePay, đơn Pancake, đọc lại tệp, mẫu chưa nhận, beFood, lỗi tệp

| Ai dùng | Màn hình | Nút chính |
|---|---|---|
| Kế toán | Đối soát nhà cung cấp, Nguồn đối soát | [[Đọc lại tệp]], [[Đối chiếu lại]] |

**Dòng "Không thấy chứng từ" của OnePay**
Đọc ghi chú dưới dòng:
- "đã có hoá đơn nháp ...": máy tự ghi sổ hoá đơn cuối ngày giao rồi tự nối dòng. Kế toán không cần làm gì.
- "chưa có hoá đơn nào": khách trả trước nhiều hôm. Máy tự lập hoá đơn vào ngày giao rồi tự nối dòng. Quá ngày giao mà dòng vẫn còn thì báo kỹ thuật.
- "có 2 giao dịch OnePay" hoặc "đã có hoá đơn ... nhưng không nối được": kế toán xem lại dòng đó (khách trả hai lần, tiền thêm, khác phương thức).

Mọi dòng đã nối, tiền đã khớp thì máy tự xác nhận nguồn trong một giờ.

**Tệp tải tay bị lỗi, nằm ở "Mẫu chưa nhận"**
Tệp tải lên trước khi máy có cách đọc mẫu đó (ví dụ beFood tải trước v765) nằm ở chip "Mẫu chưa nhận", trạng thái Lỗi tệp.
1. Mở nguồn đó.
2. Bấm [[Đọc lại tệp]]. Máy đọc lại đúng tệp đã lưu, nguồn chuyển sang đúng đối tác (ví dụ beFood), phần giám đốc đã duyệt giữ nguyên.
3. Máy vẫn báo chưa đọc được thì gửi tệp cho kỹ thuật thêm mẫu.

## Đối soát Grab for Business, Xanh SM, Be, thẻ Shinhan tải tay hằng tháng
Từ khoá: Grab for Business, Xanh SM doanh nghiệp, Be for Business, thẻ tín dụng Shinhan, tải tay, thư đối soát chưa về, chưa nối, hoá đơn mua cả kỳ

| Ai dùng | Màn hình | Nút chính |
|---|---|---|
| Kế toán, giám đốc duyệt | Đối soát nhà cung cấp | [[Duyệt]], [[Đối chiếu lại]] |

Ba bên chuyến đi không gửi thư tới doisoat@, kế toán tải tay tệp gốc. Từ v797 tệp tải tay giám đốc đã duyệt tính là đã có: tin báo cáo quá hạn thôi nhắc kỳ đó. Sao kê thẻ Shinhan về email hoadon@ đầu tháng, nằm trong thân thư: chuyển tiếp thư đó tới doisoat@ thì máy tự đọc, không cần tải tay.

**Các bước**
1. Kế toán tải tay tệp gốc của kỳ.
2. Giám đốc mở thẻ Chờ duyệt, bấm [[Duyệt]]. Người tải không tự duyệt được.
3. Bước 5 Nối chứng từ cần hoá đơn mua: Xanh SM, Be một hoá đơn cả kỳ đúng tổng tiền, hoặc vài hoá đơn cùng ngày cộng đúng tổng; Grab hoá đơn từng chuyến theo Số hoá đơn nhà cung cấp. Chuyến giao hàng chưa có Vận đơn chỉ ghi chú, không chặn. Cuốc Sales đã ghi thì tự nối theo mã, báo LỆCH CƯỚC.
4. Hoá đơn mua vào sau: máy tự đối chiếu lại mỗi giờ trong 60 ngày. Cần ngay thì bấm [[Đối chiếu lại]].

**Vì sao bị chặn**
| Máy báo | Cách gỡ |
|---|---|
| thiếu hoá đơn mua cả kỳ | Nhập hoá đơn mua kỳ đó, đúng tổng tiền, đúng nhà cung cấp |
| thiếu hoá đơn mua C26T... số ... | Hoá đơn mua của Grab ghi đúng số đó ở ô Số hoá đơn nhà cung cấp |

**Lưu ý**
- Thẻ tín dụng Shinhan chưa có nối từng giao dịch với chứng từ, bước 5 còn vàng.
- Chỉ đổi trạng thái đối soát, không tạo hay sửa chứng từ.

## Đối chiếu tiền về của đối tác giao đồ ăn
Từ khoá: tiền về, lệch tiền về, chưa thấy tiền về, cần chọn tiền về, ShopeeFood, GrabFood, Payoo, OnePay, sao kê, SePay, chờ tiền về

| Ai dùng | Màn hình | Nút chính |
|---|---|---|
| Kế toán công nợ | Đối soát nhà cung cấp | Thẻ Chờ tiền về |

Mỗi báo cáo đối tác có số "báo chuyển". Máy tìm giao dịch tiền vào ngân hàng cùng số đó và mỗi giờ dò lại các đợt còn chờ trong 120 ngày gần đây, nên tiền về muộn tự sang Đã thấy tiền về, không có tin Zalo đính chính.

**Các bước**
1. Mở Đối soát nhà cung cấp, bấm thẻ Chờ tiền về.
2. Chưa thấy tiền về: đối tác chưa chuyển, hoặc tiền chưa lên sao kê. Chờ lượt dò sau, quá hạn thì hỏi đối tác.
3. Lệch tiền về: đã có tiền đúng đợt nhưng khác số. Mở nguồn xem hai con số, hỏi đối tác phần chênh.
4. Cần chọn tiền về (chip Trùng số tiền): có nhiều giao dịch có thể là của đợt này. Mở nguồn, bấm [[Chọn tiền về]].

**Lưu ý**
- Máy chỉ so với tiền của ĐÚNG đợt, nhận ra qua nội dung chuyển khoản: ShopeeFood ghi ngày của đợt, Payoo ghi ngày từ đến của kỳ, OnePay ghi mã đợt trả PVS và khung giờ kỳ, GrabFood ghi tên cửa hàng, Shinhan ghi mã máy thẻ và ngày trả. Tiền của đợt khác hay cửa hàng khác không bao giờ được lấy để báo lệch, kể cả trùng số tiền.
- Nội dung không ghi gì để nhận ra đợt (Xanh SM Ngon, hoặc khi ngân hàng cắt mất nội dung): máy chỉ báo Lệch tiền về khi có đúng một giao dịch của đối tác đó; nhiều giao dịch thì để kế toán chọn.
- Tin Lệch tiền về gom vào tin buổi sáng, mỗi đợt một lần.

## Chọn tiền về khi trùng số tiền
Từ khoá: trùng số tiền, cần chọn tiền về, kế toán chọn, chọn giao dịch, chọn tiền về, đổi giao dịch, bỏ lựa chọn, GrabFood, Shinhan, sao kê

| Ai dùng | Màn hình | Nút chính |
|---|---|---|
| Kế toán | Đối soát nhà cung cấp, mở nguồn | [[Chọn tiền về]] |

Trước đây: nguồn ghi "Trùng số tiền, kế toán chọn" nằm vàng mãi ở bước Khớp tiền vì không có nút chọn. Từ nay kế toán chọn đúng giao dịch, máy giữ giao dịch đó cho nguồn.

**Các bước**
1. Mở Đối soát nhà cung cấp, bấm nguồn có chip Trùng số tiền.
2. Ở khối Tiền về của đợt này bấm [[Chọn tiền về]]. Danh sách chỉ có giao dịch máy đã xét: cùng số tiền, chưa nguồn khác giữ.
3. Xem sao kê, chọn đúng giao dịch, bấm [[Dùng giao dịch]].
4. Cùng số tiền: bước Khớp tiền xanh. Khác số: nguồn thành Lệch tiền về, hỏi đối tác phần chênh.
5. Chọn nhầm: bấm [[Đổi giao dịch tiền về]] hoặc [[Bỏ lựa chọn]].

**Vì sao bị chặn**
| Máy báo | Cách gỡ |
|---|---|
| Giao dịch ... không còn chọn được | Nguồn khác vừa giữ giao dịch đó. Tải lại, chọn lại |
| Chỉ Kế toán chọn được giao dịch tiền về. | Nhờ kế toán |

**Lưu ý**
- Mỗi giờ máy dò lại vẫn giữ lựa chọn của kế toán. Giao dịch bị huỷ hay đã gắn cho nguồn khác thì máy bỏ lựa chọn và ghi lý do ở bước Khớp tiền.
- Chọn hay bỏ lựa chọn làm mất xác nhận đối soát cũ (nếu có). Đủ năm bước thì máy tự xác nhận lại.
- Chỉ đối chiếu, không tạo chứng từ.

## OnePay nối theo số đơn Pancake và tự đối chiếu lại mỗi giờ
Từ khoá: OnePay, số đơn Pancake, không thấy chứng từ, nối theo tiền, đối chiếu lại, khách trả trước, đơn nhận sau, Đã hoàn tất, Đã khép

| Ai dùng | Màn hình | Nút chính |
|---|---|---|
| Kế toán công nợ | Đối soát nhà cung cấp | Chip Đã hoàn tất, [[Đối chiếu lại]] |

Mã giao dịch OnePay mang số đơn Pancake (S67355O97528T113544 là đơn 97528). Từ v655 máy nối từng dòng OnePay với hoá đơn của ĐÚNG đơn đó, kể cả khi hoá đơn có sau tới 45 ngày (khách trả trước, nhận bánh sau). Dòng có số đơn không bao giờ được gợi ý nối theo tiền vào hoá đơn của đơn khác.

**Các bước**
1. Mở Đối soát nhà cung cấp, chọn nguồn OnePay.
2. Đã nối: đúng đơn, đúng tiền. Lệch tiền: đúng đơn nhưng hoá đơn khác số quẹt, xem lại đơn.
3. Không thấy chứng từ, ghi chú "Chưa có hoá đơn bán của đơn #...": đơn chưa nhận nên chưa có hoá đơn. Máy tự đối chiếu lại mỗi giờ, không cần bấm.
4. Nối theo tiền chỉ còn cho dòng không có số đơn: kế toán xem rồi xác nhận như cũ.
5. Nguồn kế toán xác nhận xong hiện chip Đã hoàn tất (trước đây ghi Đã khép).

**Lưu ý**
- Mỗi giờ máy đối chiếu lại mọi nguồn tiền bán (OnePay, GrabFood, ShopeeFood, Xanh SM, Shinhan) còn dòng chưa nối trong 30 ngày gần đây, đúng như bấm [[Đối chiếu lại]]. Dòng kế toán đã xác nhận giữ nguyên.
- Bản v655 đối chiếu lại một lần các nguồn từ 01/10/2026, nên các dòng Xanh SM ghi thực nhận còn kẹt Lệch tiền tự về Đã nối.
- Chỉ đổi trạng thái đối soát, không tạo hay sửa chứng từ kế toán.

## Bill chưa khớp đối tác
Từ khoá: bill chưa khớp, mã chuẩn chi, Shinhan POS, Payoo, GrabFood, sai mã, không có trên báo cáo, lệch tiền

| Ai dùng | Màn hình | Nút chính |
|---|---|---|
| Kế toán công nợ | Đối soát nhà cung cấp | Ô Bill chưa khớp đối tác |

Mỗi bill chọn thẻ hay sàn được máy dò trong báo cáo đối tác của đúng ngày đó, theo mã chuẩn chi (hoặc mã đơn) và số tiền. 08:30 mỗi sáng máy gửi Zalo bill không khớp của từng đối tác, từng ngày; bill lệch tiền ghi cả số báo cáo đối tác.

**Các bước**
1. Mở Đối soát nhà cung cấp, bấm ô Bill chưa khớp đối tác (14 ngày tới hôm qua).
2. Chọn chip trạng thái, điểm bán, đối tác; dưới chip có dòng giải thích.
3. Bấm bill để mở, kiểm phương thức và mã chuẩn chi thu ngân đã nhập.
4. Không có trên báo cáo: thường chọn nhầm phương thức hoặc nhập sai mã. Sai mã: sửa theo mã đối tác trong ghi chú. Lệch tiền: hỏi số đã quẹt.
5. Sửa bill xong, mở báo cáo đối tác ngày đó, bấm Đối chiếu lại.

**Lưu ý**
- Bill sàn ghi khuyến mại hay thực nhận vẫn là Khớp (từ v648): máy so cả tổng trước giảm, tiền sau giảm và thực nhận.
- Chờ báo cáo: báo cáo ngày đó (hoặc hôm sau, thẻ quẹt đêm) chưa về, hoặc báo cáo còn dòng lỗi; máy chưa kết luận.
- Nhóm Zalo muốn nhận thì tích tin Bill thẻ, sàn không khớp báo cáo đối tác.

## Khách trả công nợ hoặc phiếu đề nghị thanh toán bằng thẻ OnePay
Từ khoá: OnePay, trả thẻ, Visa, Mastercard, JCB, thẻ ATM, link trả thẻ, công nợ khách, phiếu đề nghị thanh toán, cổng thanh toán

| Ai dùng | Màn hình | Nút chính |
|---|---|---|
| Kế toán công nợ, Sales | Công nợ | Không có, gửi link cho khách |

Phiếu đề nghị thanh toán có khối TRẢ BẰNG THẺ (ONEPAY): một link khách mở để trả thẻ.

**Các bước**
1. Mở phiếu đề nghị thanh toán của khách trên màn Công nợ.
2. Bấm vào dòng link ở khối TRẢ BẰNG THẺ (ONEPAY) để chép, gửi cho khách.
3. Khách mở link, bấm "Thẻ quốc tế" hoặc "Thẻ ATM nội địa", điền thẻ trên trang OnePay. Từ v1260 trang OnePay mở từ link này chỉ nhận thẻ, không có mã QR.
4. Khách trả xong: OnePay báo thành công là phiếu tự ghi nhận tiền, kế toán nhận tin Zalo, không cần khớp tay.

**Vì sao bị chặn**
| Hiện tượng | Cách gỡ |
|---|---|
| Phiếu không có khối trả thẻ | Quản trị chưa dán đủ khoá OnePay trong Cài đặt lõi, mục Thẻ OnePay |

**Lưu ý**
- Khách trả dư thì tin Zalo ghi số cần hoàn: làm phiếu hoàn tiền.
- Link luôn hiện số còn phải trả lúc khách mở, gửi lại nhiều lần vẫn đúng.

## Soát và duyệt đợt dự chi công nợ
Từ khoá: dự chi, duyệt đợt, trả nhà cung cấp, đợt 10, đợt 20, APP tự lập, máy đề xuất, cần xem

| Ai dùng | Màn hình | Nút chính |
|---|---|---|
| Kế toán, Giám đốc | Dự chi công nợ (/du-chi-cong-no) | [[Kế toán đã soát]], [[Duyệt và lập APP]], [[Trả lại]] |

Trước đây: duyệt từng APP. Từ nay: duyệt cả đợt một lần; giám đốc duyệt xong hệ thống lập APP ở bước Nháp cho từng nhà cung cấp, bổ sung chứng từ rồi gửi duyệt như APP thường.

**Các bước**
1. Việc cần làm báo đợt chờ mình. Mở Dự chi công nợ, chọn đợt.
2. Xem tổng trả, gia hạn ở đầu màn. Số dư ngân hàng (lấy từ mục Tài chính) chỉ hiện với người được xem mục Tài chính; tài khoản chưa chốt số dư đầu được ghi tên bên dưới.
3. Đọc thẻ Hệ thống rà trước khi duyệt: nhà cung cấp nào Cần xem, vì sao, và nhà nào quá hạn chưa chọn trả. Thẻ nêu ba nhà đầu, bấm dòng Xem ... nhà cần xem còn lại để mở hết. Thẻ chỉ nhắc, không chặn duyệt.
4. Kế toán bấm [[Kế toán đã soát]]; giám đốc bấm [[Duyệt và lập APP]]. Sai thì bấm [[Trả lại]] và ghi lý do.
5. Có nhà cung cấp chưa lập được APP (dòng đỏ): sửa theo câu báo rồi bấm [[Lập APP cho phần còn lỗi]].

**Lưu ý**
- Người lập đợt không tự soát; hai cấp duyệt phải là hai người.
- Không ghi sổ gì ở bước này: ghi sổ khi kế toán xác nhận đã chuyển tiền trên APP như cũ.


## Rà hồ sơ chờ duyệt: duyệt một lần các hồ sơ không có bất thường
Từ khoá: rà hồ sơ, giám đốc duyệt, duyệt APP, duyệt nhiều hồ sơ, hồ sơ bất thường, nên duyệt, cần xem, chưa nên duyệt

| Ai dùng | Màn hình | Nút chính |
|---|---|---|
| Giám đốc | Việc cần làm > nhóm Chờ giám đốc duyệt | [[Xem kết quả và duyệt]] |
| Giám đốc | Từng hồ sơ thanh toán | [[Giám đốc duyệt]] |

Hệ thống rà từng hồ sơ Kế toán đã ký, xếp ba nhóm. Giám đốc bấm duyệt.

**Các bước**
1. Bấm link tin Zalo 17:00, hoặc Việc cần làm > [[Xem kết quả và duyệt]].
2. Nhóm Nên duyệt: bấm nút [[Duyệt ... hồ sơ nên duyệt]] ở đáy màn để duyệt cả nhóm.
3. Nhóm Cần xem: đọc lý do trên thẻ, bấm [[Xem đủ ... điểm]] để mở hết, rồi bấm [[Duyệt]], [[Trả lại]] hoặc [[Xem]].
4. Nhóm Chưa nên duyệt: bấm [[Trả lại]] kèm lý do, hoặc [[Xem]] để mở hồ sơ.
5. Mở từng hồ sơ: kết quả rà nằm ngay dưới số tiền.

**Lưu ý**
- Cần xem khi: hoá đơn cao hơn phiếu nhập quá 2% (tối đa 200.000 đ), giá mua tăng từ 10% và chênh từ 200.000 đ, số tiền hơn gấp đôi mức thường trả, trùng tiền trong 30 ngày, tài khoản nhận mới khai, hoá đơn chưa về, khoản từ 100 triệu.
- Phiếu nhập ghi 0 đ thì so giá lần mua trước. Chưa từng mua, hàng tặng vẫn tính tiền: Cần xem.
- Chưa nên duyệt khi: hoá đơn đã huỷ hoặc trả vượt dư nợ, tài khoản nhận chưa khai, sao kê đã chi nhiều hơn số phải trả.
- "Thu mua đã duyệt lệch giá ngày ...": giá lệch đã được duyệt lúc nối phiếu nhập.
- Hoá đơn thấp hơn phiếu nhập, khoản không có hoá đơn: chỉ ghi chú.
- Hồ sơ đổi sau khi rà: xem lại kết quả mới rồi duyệt.
- Phiếu trả trước duyệt riêng ở Việc cần làm.

## Lô chi MB: máy kiểm hồ sơ và xuất tệp chuyển tiền theo lô
Từ khoá: lô chi, chuyển tiền theo lô, tệp lô MB, MB Biz, kiểm APP, xuất tệp chuyển khoản, ghi nhận các dòng đã khớp

| Ai dùng | Màn hình | Nút chính |
|---|---|---|
| Kế toán, Giám đốc | Hồ sơ thanh toán > [[Lô chi MB: kiểm, xuất tệp, gửi UNC]] | [[Lập lô chi mới]], [[Ghi nhận các dòng đã khớp]] |

Chọn hồ sơ nhà cung cấp đã qua kế toán duyệt (chờ giám đốc hay đã duyệt đều được); máy soát từng khoản và dựng tệp lô MB.

**Các bước**
1. Bấm [[Lập lô chi mới]], chọn hồ sơ, bấm [[Lập lô]]. Chọn lẫn hai tài khoản chi thì hệ thống tự tách hai lô.
2. Bấm từng lệnh đọc lý do. Cần xem: kiểm xong bấm [[Chấp nhận]], ghi lý do. Bị chặn: sửa hồ sơ rồi [[Kiểm lại]], hoặc [[Bỏ khỏi lô]].
3. Bấm [[Kế toán duyệt bản]], rồi [[Xuất tệp MB bản]]. Tải lên MB Biz, xem số dư khả dụng trên MB, duyệt OTP.
4. Sao kê về, đính UNC như cũ, bấm [[Ghi nhận các dòng đã khớp]].
5. Giám đốc bấm [[Giám đốc duyệt bản]], trước hay sau khi tiền đi đều được.

**Lưu ý**
- Bị chặn: tài khoản không có trong danh sách của nhà cung cấp hay trùng nhà cung cấp khác, ngân hàng sai danh mục, sao kê đã có tiền ra, vượt dư nợ. Cần xem: tài khoản mới sửa 30 ngày, từ 100 triệu, hoá đơn cao hơn phiếu nhập quá 2% (tối đa 200.000 đ), số lượng hoá đơn vượt phiếu nhập.
- Món phiếu nhập ghi 0 đ được so với giá lần mua trước. Phiếu nhập nhiều hoá đơn thì so tổng.
- Sửa dữ liệu chi là lô sang bản mới, phải duyệt lại. Tệp bản cũ đã xuất: lệnh chưa duyệt OTP thì huỷ trên MB.
- Số dư khả dụng ghi Chưa kiểm (không gồm hạn mức thấu chi). MB chỉ nhận tệp từ 2 lệnh.

## Lô chi MB cho hồ sơ TK công ty và hoàn ứng
Từ khoá: soát APP, máy tự soát APP, máy chưa soát, hoàn ứng, chi từ TK công ty, một tài khoản chi, lô chi

| Ai dùng | Màn hình | Nút chính |
|---|---|---|
| Kế toán | Hồ sơ thanh toán > [[Lô chi MB: kiểm, xuất tệp, gửi UNC]] | [[Lập lô chi mới]] |

Máy KHÔNG tự soát lúc tạo hay duyệt APP. Máy soát khi kế toán gom hồ sơ vào lô TRƯỚC lúc chuyển tiền. Lô nhận mọi hồ sơ chuyển khoản: công nợ nhà cung cấp, chi từ TK công ty, hoàn ứng có hay không hoá đơn.

**Các bước**
1. Bấm [[Lập lô chi mới]], lọc chip Nhà cung cấp, TK công ty hay Hoàn ứng, tích hồ sơ, bấm [[Lập lô]].
2. Làm tiếp như mục "Lô chi MB: máy kiểm hồ sơ và xuất tệp chuyển tiền theo lô".

**Lưu ý**
- Một lô chỉ chi từ MỘT tài khoản MB. Hồ sơ chi từ tài khoản khác tài khoản chung của lô, hay từ ngân hàng khác MB, bị chặn: bỏ khỏi lô, lập lô riêng hoặc chuyển tay.
- Hoàn ứng: máy soát tài khoản nhận với tài khoản đã khai của chính người ứng.
- Khoản không hoá đơn kèm chứng từ (hoàn ứng, TK công ty) máy chỉ nhắc; khoản chờ hoá đơn đến sau là Cần xem.

## Lô chi MB cho phiếu hoàn tiền khách
Từ khoá: hoàn tiền vào lô, chuyển hoàn tiền theo lô, phiếu hoàn trong lô chi, uỷ nhiệm chi hoàn tiền theo lô, lô chi hoàn tiền

| Ai dùng | Màn hình | Nút chính |
|---|---|---|
| Kế toán | Hồ sơ thanh toán > [[Lô chi MB: kiểm, xuất tệp, gửi UNC]] | [[Lập lô chi mới]], [[Ghi nhận các dòng đã khớp]] |

Phiếu hoàn tiền Chờ chi đi chung lô với hồ sơ nhà cung cấp, không phải chuyển lẻ từng khách.

**Các bước**
1. Bấm [[Lập lô chi mới]], chọn Loại hồ sơ là Hoàn tiền, tích phiếu cùng các hồ sơ khác, bấm [[Lập lô]].
2. Đọc cột kiểm. Cần xem là hệ thống thấy chỗ phải đọc lại trên phiếu hoàn: bấm lệnh, bấm [[Mở phiếu hoàn]].
3. Duyệt, xuất tệp và chuyển trên BIZ MBBank như lô thường.
4. Tải kết quả và tệp zip UNC từ MB vào lô. Mỗi tờ tự vào đúng phiếu.
5. Bấm [[Ghi nhận các dòng đã khớp]]. Phiếu hoàn sang Hoàn thành, Sales nhận tin để gửi UNC cho khách.

**Hạch toán**
| Nợ | Có | Khi nào |
|---|---|---|
| 131 (khách) | Tài khoản ngân hàng chi | Ghi nhận các dòng đã khớp |

**Lưu ý**
- Lô cần từ hai lệnh trở lên mới xuất được tệp. Chỉ có một phiếu thì chuyển lẻ như cũ.
- Phiếu đang nằm trong lô thì màn phiếu hoàn có dòng vàng "Tiền đi theo lô, không chuyển lẻ".
- Nội dung chuyển khoản trong lô có thêm mã phiếu HT ở cuối. Giữ nguyên để tiền tự khớp đúng phiếu.
- Bị chặn: phiếu đã chuyển lẻ, đã bị từ chối, thiếu số tài khoản, hoặc ngân hàng của khách MB không nhận.
- Từ chối phiếu đang ở trong lô: bỏ phiếu khỏi lô. Đã tải tệp lên MB thì huỷ lệnh đó trên MB trước khi duyệt OTP.
- Phiếu có mã kiểu cũ (HT kèm năm bốn chữ số) thì chuyển lẻ.

## Lô chi MB cho phiếu trả trước nhà cung cấp
Từ khoá: trả trước nhà cung cấp, đặt cọc nhà cung cấp, ứng trước đơn mua, phiếu trả trước vào lô, trả trước không vào lô chi, chi hai lần, lô chi

| Ai dùng | Màn hình | Nút chính |
|---|---|---|
| Kế toán, Giám đốc | Hồ sơ thanh toán > [[Lô chi MB: kiểm, xuất tệp, gửi UNC]] | [[Lập lô chi mới]], [[Ghi nhận các dòng đã khớp]] |

Phiếu trả trước gắn đơn mua đi chung lô với các hồ sơ khác, không phải chuyển lẻ.

**Các bước**
1. Kế toán kiểm phiếu trả trước như cũ. Bấm [[Lập lô chi mới]], lọc chip Trả trước, tích phiếu cùng các hồ sơ khác, bấm [[Lập lô]].
2. Làm tiếp như mục "Lô chi MB: máy kiểm hồ sơ và xuất tệp chuyển tiền theo lô". Giám đốc bấm [[Giám đốc duyệt bản]] là duyệt luôn phiếu trả trước trong lô. Phiếu đã có uỷ nhiệm chi và dòng sao kê riêng đúng số tiền thì máy ghi sổ luôn.
3. Sao kê về, bấm [[Ghi nhận các dòng đã khớp]]: phiếu ghi sổ, Nợ 331, chờ hoá đơn về cấn trừ như cũ.
4. Ghi sổ xong, máy gửi thư báo kèm uỷ nhiệm chi. Nhà cung cấp chưa có email thì bấm lệnh, bấm [[Chia sẻ UNC]].

**Lưu ý**
- Phiếu đang nằm trong lô thì màn phiếu chi có dòng vàng "Tiền đi theo lô, không chuyển lẻ".
- Bị chặn: đơn mua đã đóng, đã huỷ, hay trả trước vượt giá trị đơn; phiếu đã chuyển lẻ (sao kê có mã phiếu).
- Cần xem: đơn mua đã có hoá đơn, còn phiếu trả trước khác chưa ghi sổ, hay cùng nhà cung cấp có khoản cùng số tiền trong 30 ngày.
- Ghi nhận trong lô cần đủ: giám đốc đã duyệt, có UNC, sao kê đúng số tiền.

## Lô chi MB: gửi BGĐ, UNC cả lô và chia sẻ UNC
Từ khoá: gửi BGĐ, tin tổng chi, nhóm Zalo ban giám đốc, UNC cả lô, bảng kê UNC, chia sẻ UNC, nhà cung cấp không có email

| Ai dùng | Màn hình | Nút chính |
|---|---|---|
| Kế toán, Thu mua | Hồ sơ thanh toán > [[Lô chi MB: kiểm, xuất tệp, gửi UNC]] > bấm một lô | [[Gửi BGĐ bản]], [[Đính UNC cả lô]], [[Chia sẻ UNC]] |

Máy soạn tin tổng chi theo nhóm nhà cung cấp gửi Ban giám đốc, giữ UNC cả lô nội bộ, và chỉ ra nhà nào chưa nhận UNC.

**Các bước**
1. Kế toán duyệt bản xong, bấm [[Gửi BGĐ bản]], đọc tin, bấm [[Gửi BGĐ bản]] lần nữa. Muốn dán tay thì bấm [[Chép tin]].
2. Chuyển trên MB xong, tải tệp zip UNC của lô từ BIZ MBBank, bấm [[Đính UNC cả lô]] (xem mục "Lô chi MB: đính tệp zip UNC cả lô").
3. Đính UNC từng lệnh vào từng hồ sơ như cũ. Nhà có email: [[Ghi nhận các dòng đã khớp]] xong máy tự gửi thư kèm UNC.
4. Thu mua chọn chip Không có email (hay Chưa gửi được email), bấm từng lệnh, bấm [[Chia sẻ UNC]], [[Mở bảng chia sẻ]], chọn Zalo của đúng nhà đó.

**Lưu ý**
- Tin chỉ đi khi nhóm Ban giám đốc đã tích tin "Lô chi chờ duyệt lệnh trên MB" ở Cài đặt lõi, phần nhóm Zalo, ô Tin nhận.
- Mỗi bản gửi BGĐ một lần; sửa dữ liệu chi là lô lên bản mới, tin ghi "thay bản cũ".
- UNC cả lô chỉ kế toán, giám đốc mở, không gửi nhà cung cấp.
- Chip "Đã gửi email" chỉ hiện khi hộp thư đã gửi xong; thư còn trong hàng đợi là "Thư đang chờ gửi".
- Máy không đọc Zalo: chip "Đã mở chia sẻ" chỉ ghi giờ bấm. Thu mua bổ sung email nhà cung cấp để lần sau máy tự gửi.

## Lô chi MB: tên ngân hàng có chi nhánh và khai tài khoản ngay trên lô
Từ khoá: tên ngân hàng có chi nhánh, VCB chi nhánh, PGD, tên ngân hàng không khớp danh mục MB, khai tài khoản nhà cung cấp, tài khoản không có trong danh sách

| Ai dùng | Màn hình | Nút chính |
|---|---|---|
| Kế toán | Hồ sơ thanh toán > [[Lô chi MB: kiểm, xuất tệp, gửi UNC]] > bấm một lô > bấm lệnh Bị chặn | [[Khai tài khoản này]] |

Hồ sơ ghi ngân hàng kèm chi nhánh (VCB - CN Tân Bình, VCB TAN BINH-PGD BAU CAT, Vietcombank Tân Bình) thì máy tự quy về đúng tên trong danh mục ngân hàng của MB khi lên tệp. Không cần mở tệp MB chép tên.

**Các bước**
1. Mở lô, bấm [[Kiểm lại]] để máy đọc lại tên ngân hàng.
2. Lệnh còn báo "Số tài khoản trên hồ sơ không có trong danh sách tài khoản": bấm lệnh, bấm [[Khai tài khoản này]], đọc số, ngân hàng, tên người nhận, bấm [[Khai tài khoản]].
3. Lệnh chuyển sang Cần xem "Tài khoản nhận mới khai": gọi nhà cung cấp xác nhận số, bấm [[Chấp nhận]], ghi lý do.

**Lưu ý**
- Phần chi nhánh chỉ bỏ khi lên tệp; hồ sơ giữ nguyên chữ cũ. Lệnh có dòng lưu ý ghi rõ tên máy đã dùng.
- Chuyển nhanh 24/7 đi theo số tài khoản nên MB không cần chi nhánh.
- Máy không tự chọn khi tên khớp nhiều ngân hàng (Kho bạc, Ngân hàng Phát triển) hay không nhận ra: mở hồ sơ chọn ngân hàng trong ô chọn.
- Số tài khoản đang khai cho nhà cung cấp khác thì máy không khai trùng.

## Lô chi MB: MB trừ cả lô một dòng sao kê
Từ khoá: dòng gộp, trừ một cục, SePay báo một khoản cả lô, VAGABOND TT Lo, mã lô trên sao kê, tách dòng sao kê cho từng hồ sơ

| Ai dùng | Màn hình | Nút chính |
|---|---|---|
| Kế toán | Hồ sơ thanh toán > [[Lô chi MB: kiểm, xuất tệp, gửi UNC]] > bấm một lô | [[Tải kết quả từ MB]], [[Ghi nhận các dòng đã khớp]] |

MB có thể trừ cả lô một dòng ("VAGABOND TT Lo LC-... N GD ..."). Máy nhận dòng đó theo mã lô hay số tham chiếu lô.

**Các bước**
1. Trên BIZ MBBank tải tệp zip UNC của lô, giữ nguyên tệp. Không cần bảng kết quả.
2. Ở danh sách lô bấm [[Tải kết quả từ MB]], chọn tệp zip của một hay nhiều lô. Hệ thống tự xếp về đúng lô và đính UNC vào từng hồ sơ.
3. Mở lô, thẻ "Kết quả chuyển từ MB" cho thấy từng lần chuyển đủ UNC chưa. Lệnh hiện đỏ thì không ghi nhận, kế toán xử riêng.
4. Thẻ "Dòng gộp đúng tổng" hiện thì bấm [[Ghi nhận các dòng đã khớp]]: máy ghi phiếu chi đúng số từng hồ sơ, nối vào phần tương ứng của dòng gộp.

**Lưu ý**
- Giám đốc duyệt sau: bấm lại [[Ghi nhận các dòng đã khớp]], hoặc mở hồ sơ bấm [[Ghi nhận đã thanh toán]].
- Thẻ "Dòng gộp lệch" (kèm phí, thiếu lệnh): máy không tách, kế toán đối chiếu tay từng hồ sơ.
- Đã có dòng gộp thì mọi lệnh trong lô bị chặn chuyển lần hai.
- Không nhận ảnh chụp. Tải lại không đính trùng UNC.
- Tiền ra chưa lên sao kê thì đợi sao kê về rồi tải lại.
- Tiền đã ra mà thiếu UNC: Việc cần làm của Kế toán có dòng "Lô chi MB thiếu UNC", đủ thì tự mất.
- Tải hôm sau vẫn được: ngày chi theo ngày tạo lệnh trên bảng MB, không có bảng thì theo ngày sao kê.

## Lô chi MB: đang ghi nhận thì mất mạng, lỡ đóng màn
Từ khoá: ghi nhận lâu, chờ lâu, đang ghi nhận hồ sơ, dừng giữa chừng, mất mạng, đóng nhầm, ghi hai lần, lô chi

| Ai dùng | Màn hình | Nút chính |
|---|---|---|
| Kế toán | Hồ sơ thanh toán > [[Lô chi MB: kiểm, xuất tệp, gửi UNC]] > bấm một lô | [[Ghi nhận các dòng đã khớp]] |

Hệ thống ghi từng hồ sơ một, màn hiện "Đang ghi nhận hồ sơ 3/20" cho tới khi xong cả lô rồi báo kết quả.

**Các bước**
1. Bấm [[Ghi nhận các dòng đã khớp]], bấm [[Ghi nhận]], để màn mở tới khi hiện bảng kết quả.
2. Hiện "Dừng giữa chừng", hay lỡ đóng màn: mở lại lô, bấm [[Ghi nhận các dòng đã khớp]] để làm tiếp.

**Lưu ý**
- Hồ sơ đã ghi vẫn giữ nguyên, bấm lại không ghi lần hai.

## Lô chi MB: chuyển làm nhiều đợt, tải nhầm bảng kết quả
Từ khoá: hai đợt, DOT 2, nhiều dòng sao kê một lô, dòng gộp lệch, bảng kết quả của lô khác, tải nhầm bảng

| Ai dùng | Màn hình | Nút chính |
|---|---|---|
| Kế toán | Hồ sơ thanh toán > [[Lô chi MB: kiểm, xuất tệp, gửi UNC]] > bấm một lô | [[Tải kết quả từ MB]], [[Ghi nhận các dòng đã khớp]] |

**Các bước**
1. Lô vượt hạn mức nên chuyển trên MB làm nhiều đợt: giữ nguyên mã lô và số GD trong nội dung mỗi đợt (ví dụ 18 GD, DOT 2 2 GD).
2. Các dòng sao kê cộng đúng tổng lô thì thẻ ghi "Dòng gộp đúng tổng" và hệ thống tự xếp hồ sơ vào đúng đợt. Bấm [[Ghi nhận các dòng đã khớp]].
3. Có đợt chuyển từ tài khoản khác tài khoản khai trên hồ sơ (ví dụ thấu chi): hộp xác nhận nêu rõ hồ sơ, tài khoản. Đúng thì bấm [[Ghi nhận]], hệ thống đổi tài khoản chi theo sao kê rồi mới ghi.

**Lưu ý**
- Tải zip UNC của đợt nào thì hệ thống xếp đúng hồ sơ của đợt đó và ghi nhận được ngay, không phải chờ đợt sau, kể cả hai hồ sơ cùng số tiền.
- Chưa có UNC mà hai hồ sơ cùng số tiền ở hai đợt thì hệ thống không đoán: tải zip UNC.
- Hồ sơ TK công ty, hoàn ứng không hoá đơn: không tự đổi.
- Tải nhầm tệp của lô khác: đã lên sao kê thì hệ thống tự xếp về đúng lô đó và báo lại; chưa thì báo đúng tệp nào nhầm, của lô nào, ngày nào. Chọn nhiều bảng mà có bảng đúng thì vẫn lưu bảng đúng và bỏ bảng nhầm; toàn bảng nhầm thì từ chối.
- Lô chuyển hai đợt: tải bảng của từng đợt cùng lúc hay lần lượt đều được, hệ thống giữ đủ cả hai. Tệp zip UNC cũng vậy, tệp đính trước vẫn còn trên thẻ UNC cả lô.
- Bảng nhầm lưu từ trước: tải lại đúng bảng.

## Lô chi MB: đính tệp zip UNC cả lô
Từ khoá: tệp zip, zip UNC, tệp quá nặng, quá 12 MB, không đính được zip, UNC lẻ từng lệnh, giải nén

| Ai dùng | Màn hình | Nút chính |
|---|---|---|
| Kế toán | Hồ sơ thanh toán > [[Lô chi MB: kiểm, xuất tệp, gửi UNC]] > bấm một lô | [[Đính UNC cả lô]] |

BIZ MBBank tải UNC của cả lô thành một tệp zip, mỗi lệnh một tờ. Ô UNC cả lô nhận thẳng tệp zip này, tới 30 MB, không cần giải nén: máy tự giải nén ngay trên trình duyệt rồi gửi từng tờ, nên zip nặng hơn giới hạn tải lên của máy chủ vẫn đính được.

**Các bước**
1. Trên BIZ MBBank tải tệp zip UNC của lô về máy, giữ nguyên tệp.
2. Mở lô, bấm [[Đính UNC cả lô]], chọn tệp zip.
3. Sao kê đã có tiền ra của lô: máy đọc từng tờ, đính luôn vào đúng hồ sơ, báo số tờ vừa đính.
4. Tiền ra chưa lên sao kê: hệ thống lưu zip, báo chưa đính tờ nào. Đợi sao kê về rồi bấm [[Tải kết quả từ MB]], chọn lại tệp zip.

**Lưu ý**
- Tệp PDF hay ảnh vẫn giới hạn 12 MB. Zip quá 30 MB thì tải UNC của lô thành nhiều phần.
- Nút [[Tải kết quả từ MB]] cũng giải nén zip UNC trên trình duyệt như vậy.
- Trình duyệt quá cũ không giải nén được zip thì máy báo cập nhật trình duyệt.
- Zip không có tờ UNC nào của MB (đã giải nén rồi nén lại, ảnh chụp) thì máy từ chối.
- Tờ UNC khác số tham chiếu lô thì máy từ chối cả tệp, không đính tờ nào.
- Đính lại zip không đính trùng tờ đã có.

## Bảng kê chi phí trả trước 242
Từ khoá: bảng kê 242, chi phí trả trước, CCDC, khai số tháng, phân bổ tay, gắn khoản, prepaid

| Ai dùng | Màn hình | Nút chính |
|---|---|---|
| Kế toán | Bảng kê chi phí trả trước (/bang-ke-chi-phi-tra-truoc) | [[Khai cách phân bổ]] |

Mỗi chứng từ ghi Nợ 242 là một khoản. Hệ thống đọc sổ cái để dựng dòng, không sửa chứng từ gốc.

**Các bước**
1. Mở Bảng kê chi phí trả trước, chọn chip Chờ khai.
2. Chạm một khoản, bấm [[Khai cách phân bổ]].
3. Chọn số tháng, tháng bắt đầu, bộ phận chịu chi phí, tài khoản chi phí. Khoản đã chia ở sổ cũ thì điền Đã phân bổ trước.
4. Bấm [[Lưu cách phân bổ]].
5. Khoản không phân bổ qua bảng kê: bấm [[Không phân bổ khoản này]], ghi lý do.
6. Muốn phân bổ một khoản với số tự chọn: bấm [[Phân bổ tay khoản này]], rồi [[Lập bút toán nháp]] hoặc [[Lập và ghi sổ ngay]].
7. Có dòng báo Có 242 chưa gắn khoản: chạm dòng đó, bấm [[Gắn khoản]], chọn đúng khoản.

**Vì sao bị chặn**
| Máy báo | Cách gỡ |
|---|---|
| Số tháng phân bổ phải từ 1 tới 36 | Chọn lại số tháng |
| Khoản ... chỉ còn ... chưa phân bổ | Bút toán phân bổ quá phần còn lại: sửa số tiền |

**Lưu ý**
- Số đã phân bổ = các bút toán đã ghi sổ có gắn khoản ở dòng Có 242, cộng Đã phân bổ trước.
- Bút toán tự lập trên Desk: ở dòng Có 242 chọn ô Khoản chi phí trả trước (242), hệ thống tính vào và không phân bổ trùng.

## Phân bổ chi phí trả trước hằng tháng
Từ khoá: phân bổ 242 hằng tháng, bút toán phân bổ, chi phí trả trước tháng, ghi sổ phân bổ, monthly allocation

| Ai dùng | Màn hình | Nút chính |
|---|---|---|
| Kế toán | Bảng kê chi phí trả trước (/bang-ke-chi-phi-tra-truoc) | [[Lập bút toán nháp]] |

Mỗi tháng hệ thống lập MỘT bút toán nháp cho mọi khoản đến kỳ. Kế toán kiểm rồi ghi sổ; hệ thống không tự ghi sổ.

**Các bước**
1. Ở Bảng kê bấm nút Phân bổ tháng ở chân màn, chọn tháng trên chip.
2. Xem số cần phân bổ và các khoản. Bấm [[Lập bút toán nháp]].
3. Kiểm xong bấm Ghi sổ bút toán, đồng ý.
4. Sau khi lập mà có khoản mới: bấm [[Cập nhật bản nháp]].
5. Bản nháp đã sửa tay: bấm [[Ghi sổ bản đã sửa]], hoặc [[Bỏ bản nháp]] rồi lập lại.

**Vì sao bị chặn**
| Máy báo | Cách gỡ |
|---|---|
| Có ... dòng Có 242 trên bút toán đã ghi sổ chưa gắn khoản | Gắn khoản cho các dòng đó ở Bảng kê |
| Sổ đã khoá đến ... | Kế toán trưởng mở khoá ở Cài đặt, mục Khoá sổ |
| Bút toán nháp ... đã được sửa tay nên hệ thống không ghi đè | Ghi sổ bản đã sửa hoặc bỏ bản nháp |
| Bản nháp ... đã cũ so với số hiện tại | Cập nhật bản nháp rồi ghi sổ |

**Hạch toán**
| Nợ | Có | Khi nào |
|---|---|---|
| 6273, 6413, 6423 theo bộ phận của khoản | 242 | Khi kế toán ghi sổ bút toán phân bổ tháng |

**Lưu ý**
- Tháng lỡ chưa phân bổ thì tháng sau hệ thống tự bù phần thiếu.

## Đối soát chi phí quảng cáo Meta và bút toán tháng
Từ khoá: chi phí Meta, quảng cáo Facebook, FACEBK, thẻ Shinhan, thẻ Visa MB, 6417, 3411

| Ai dùng | Màn hình | Nút chính |
|---|---|---|
| Kế toán | Đối soát chi phí Meta (/doi-soat-chi-phi-meta) | [[Lập bút toán nháp]] |

Ghi đúng số trừ thẻ theo ngày giao dịch: thẻ Shinhan, thẻ Visa MB (từ 01/11/2026).

**Các bước**
1. Mở Đối soát chi phí Meta, chạm tháng cần làm.
2. Xem ba số: Meta đã tiêu, Đã trừ thẻ, Đã ghi sổ.
3. Dòng Chờ kế toán chọn: bấm [[Là phí Meta]] / [[Không phải]] hoặc [[Một giao dịch]] / [[Hai giao dịch]].
4. Có chứng từ Meta khác: bấm [[Đã ghi ở chứng từ khác]] cho giao dịch tờ đó đã ghi, rồi [[Đã đối chiếu]].
5. Hết tháng, 07:20 máy soạn sẵn nháp. Kiểm rồi bấm Ghi sổ bút toán. Chưa có nháp: bấm [[Lập bút toán nháp]].

**Vì sao bị chặn**
| Máy báo | Cách gỡ |
|---|---|
| Thiếu sao kê thẻ Shinhan | Chờ; phần thẻ MB lập trước được |
| Sao kê đã đủ tháng này (nền vàng) | Lập ngay; có giao dịch trễ thì lập bổ sung |
| Tháng chưa hết | Lập sau ngày cuối tháng |
| Còn dòng chờ chọn | Làm bước 3 |
| Đã có chứng từ Meta khác | Làm bước 4 |
| Bản nháp ... đã cũ | Cập nhật nháp rồi ghi sổ |

**Hạch toán**
| Nợ | Có | Khi nào |
|---|---|---|
| 6417 chi quảng cáo (hoàn tiền ghi giảm) | 3411 | Khi kế toán ghi sổ bút toán tháng |
| 6427 phí thẻ đi kèm quảng cáo | 3411 | Cùng bút toán |
| 6417 phần thẻ Visa MB, 331 ngân hàng cho phí thẻ | 1121 MB | Cùng bút toán; chi phí phí thẻ theo hoá đơn |
| 3411 | 112 | Máy soạn khi ngân hàng tự trừ nợ thẻ |

**Lưu ý**
- Tự hạch toán thì ghi FACEBK hoặc Meta ở diễn giải.


## Tin Zalo đối soát: tệp đọc lỗi gửi nhóm Hệ thống
Từ khoá: tin Zalo đối soát, tệp đối soát không đọc được, thư đối soát chưa về, OnePay thông báo nghỉ lễ, bỏ Payoo, GrabFood dòng lỗi

| Ai dùng | Màn hình | Nút chính |
|---|---|---|
| Kế toán; quản trị hệ thống | Đối soát nhà cung cấp; nhóm Zalo | Đọc lại |

Từ v678 (giám đốc yêu cầu 20/11/2026).

**Trước đây:** nhóm Kế toán nhận tin "Tệp đối soát ... không đọc được" và "báo kỹ thuật viết mẫu đọc mới", kể cả khi thư chỉ là thông báo lịch nghỉ lễ của OnePay. Ngày nào cũng báo thư Payoo chưa về.
**Từ nay:**
- Tệp đọc lỗi là việc sửa mẫu đọc: tin gửi nhóm Hệ thống, nhóm Kế toán không nhận nữa.
- Thư thông báo lịch nghỉ lễ của đối tác không còn bị coi là thư báo cáo.
- Báo cáo GrabFood có dòng Grab Dine-Out bị ngắt mã ("GD-" dính giờ) đọc được.
- Tiệm không dùng Payoo nữa: bỏ Payoo khỏi Lịch thư dự kiến, không còn tin "thư Payoo chưa về".

**Bạn cần làm**
1. Kế toán: tin "Còn N thư đối soát chưa về" vẫn gửi như cũ; đối tác chưa gửi thật thì hỏi đối tác hoặc tải tay.

## Mã chứng từ từ 01/12/2026: tiền tố, năm tháng ngày, số thứ tự
Từ khoá: mã chứng từ, mã phiếu, số phiếu, HDB, HDM, APP, PKT, PNK, PXD, LSX, đánh số, yymmdd

| Ai dùng | Màn hình | Nút chính |
|---|---|---|
| Mọi bộ phận; Kế toán đối chiếu | Mọi màn lập phiếu trên app và Desk | Không có nút mới |

Từ v680 (giám đốc chốt 21/11/2026).

**Trước đây:** mỗi loại phiếu một kiểu mã: theo năm (PXD-2026-03322), theo tháng (HDB-26-11-03963, APP.26.11.027), lệnh sản xuất theo ngày-tháng-năm (LSX-060926-000057).
**Từ nay:**
- Phiếu lập từ 01/12/2026 mang mã chung: tiền tố, ngày tạo năm-tháng-ngày, sáu chữ số. Ví dụ HDB-261201-000001, PXD-261201-000045, LSX-261201-000700.
- Số thứ tự chạy liên tục theo từng tiền tố, sang ngày không về 1.
- Hồ sơ thanh toán và phiếu chi APP dùng chung một dãy số, không bao giờ trùng mã.
- Phiếu lập trước 01/12/2026 giữ nguyên mã cũ.
- Giữ nguyên: mã đơn web, gọi món tại bàn, mã yêu cầu thanh toán công nợ (DNTT), mã lô.

**Bạn cần làm**
1. Không cần làm gì khi lập phiếu.
2. Kế toán: tra phiếu tháng 12 theo mã mới; ngày trong mã là ngày lập phiếu, không phải ngày chứng từ.


## Duyệt hồ sơ trừ tiền Meta
Từ khoá: duyệt hồ sơ Meta, Meta trừ thẻ, biên lai Meta, trả lại hồ sơ Meta, máy soát hồ sơ Meta

| Ai dùng | Màn hình | Nút chính |
|---|---|---|
| Kế toán | Việc cần làm; hoặc Quảng cáo Meta, thẻ Trừ thẻ | [[Duyệt N hồ sơ máy soát đủ]], [[Duyệt]], [[Trả lại]] |

Mỗi lần Meta trừ tiền thẻ là một hồ sơ. Máy tự soát từng hồ sơ: có biên lai chưa, đã thấy trên sao kê thẻ chưa, số tiền nhật ký Meta và biên lai có khớp không. Kế toán chỉ cần xem kỹ hồ sơ máy báo thiếu. Chỉ kế toán duyệt, không qua giám đốc.

1. Mở Quảng cáo Meta, thẻ [[Trừ thẻ]]. Dưới mỗi dòng có chữ Máy soát: xanh là đủ, cam là còn thiếu gì.
2. Các hồ sơ máy soát đủ: bấm [[Duyệt N hồ sơ máy soát đủ]] ở cuối màn, xác nhận một lần.
3. Hồ sơ máy báo thiếu (Việc cần làm, nhóm Hồ sơ trừ tiền Meta cần kế toán xem): mở hồ sơ, bấm [[Xem biên lai]], so số tiền và dòng Sao kê thẻ. Đúng thì bấm [[Duyệt]]; thiếu hay sai thì bấm [[Trả lại]] và ghi lý do.

Duyệt không tạo bút toán. Chi phí vào sổ ở màn Đối soát chi phí Meta như cũ. Tiền trả nợ thẻ khi ngân hàng tự trừ ngày 10 ghi ở Sao kê chưa có chứng từ (mục Sao kê chưa có chứng từ: ngân hàng tự trừ nợ thẻ tín dụng).

## Ghi sổ tiền khách trả cho đơn event
Từ khoá: đơn event, tea break, cọc event, phiếu nạp đơn event, ghi sổ tiền mặt event, quẹt thẻ event, sao kê mã EV

| Ai dùng | Màn hình | Nút chính |
|---|---|---|
| Kế toán có quyền ghi sổ | Đơn event (/don-event) | [[Ghi sổ]] |

Sales ghi khách đã trả trên đơn event; phiếu nằm chờ tới khi kế toán thấy tiền về rồi ghi sổ.

**Các bước**
1. Mở Việc cần làm, dòng Kế toán: đơn event có N phiếu thu chờ ghi sổ.
2. Ở khối Thanh toán của đơn, đối chiếu két, bill thẻ hoặc sao kê, bấm [[Ghi sổ]] ở từng phiếu.
3. Chuyển khoản theo QR: ghi ở Sao kê chưa có chứng từ, bấm [[Ghi là tiền khách trả trước]], máy gợi ý phiếu theo mã EV trong nội dung.
4. Kiểm giá gói, tên công ty, mã số thuế xuất hoá đơn, bấm [[Đã kiểm]].

**Hạch toán**
| Nợ | Có | Khi nào |
|---|---|---|
| Tiền mặt hoặc ngân hàng | 131 (đúng khách) | Khi bấm Ghi sổ |

**Lưu ý**
- Ghi sổ xong, đề nghị thanh toán của đơn cộng tiền, đủ thì Đã thu. Huỷ phiếu nạp thì trừ lại.
- Hoá đơn của đơn cấn đúng các khoản trả trước này.

## Hệ thống tự tính hoa hồng Sales, Marketing, Quản lý cửa hàng
Từ khoá: hoa hồng tự tính, máy tính hoa hồng, commission, mức hoa hồng, thử tính, bỏ khoản app, người giữ vị trí

| Ai dùng | Màn hình | Nút chính |
|---|---|---|
| Kế toán trưởng | KPI (/kpi) | [[Bỏ khoản app, app không đạt điều kiện]] |
| Giám đốc | Bảng chỉ tiêu và bậc hoa hồng | [[Lưu mức và người giữ vị trí]] |

Áp từ kỳ 01/2027. Hệ thống đọc hoá đơn đã ghi sổ và chi phí quảng cáo.

**Các bước**
1. Giám đốc chọn người giữ từng vị trí, ngày bắt đầu, bấm [[Lưu mức và người giữ vị trí]]. Chưa chọn người thì không có phiếu.
2. Muốn đổi mức: gõ số mới, chọn tháng, bấm [[Thử tính]] xem chênh bao nhiêu rồi mới lưu.
3. Ngày 1 hệ thống lập phiếu tháng trước. Người nhận góp ý tới hết ngày 5.
4. Từ ngày 6 kế toán đọc dòng nhắc, soát từng khoản, bấm duyệt.
5. Phiếu Marketing: app giao hàng huỷ đơn quá 3% hoặc điểm dưới 4,7 thì bấm [[Bỏ khoản app, app không đạt điều kiện]].
6. Giám đốc duyệt xong, hoa hồng vào tệp tính lương của tháng.

**Lưu ý**
- Bánh nhận tại quầy tính cho Quản lý cửa hàng, còn lại là đơn online.
- Hàng trả trước khi kế toán nhận phiếu thì trừ ngay; trả sau thì thu theo tỷ lệ tiền hoàn, đúng người đã hưởng. Hàng tặng, nội bộ, hợp đồng không tính.
- Phiếu kỳ trước chưa duyệt xong thì phiếu kỳ sau chờ. Hoa hồng giới thiệu nằm trong trần.
- Tháng cuối quý tính lại cả quý cho Sales, Marketing. Chi thừa trừ hoa hồng kỳ sau, không trừ lương.
- Mức Sales, Marketing đổi thì áp từ quý sau; mức Quản lý cửa hàng áp từ tháng sau.
- Một người mỗi tháng giữ một vị trí, đổi thì bắt đầu từ đầu tháng sau.
