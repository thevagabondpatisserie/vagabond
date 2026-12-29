# Soát mảng phiếu trả trước nhà cung cấp, 29/12/2026

Anh Việt giao 29/12/2026: sửa lỗi tên tệp trên phiếu chi, và bàn với Codex còn lỗi gì thì gom lại sửa luôn. Tài liệu này ghi điều đã soát trên mã, đã sửa trong v1211, và câu hỏi cho người rà.

## Đã thấy và đã sửa

| Lỗi | Hậu quả | Sửa |
|---|---|---|
| `ten_ho_so.LOAI_THEO_O` gọi mọi tệp trên Payment Entry là uỷ nhiệm chi | Phiếu xuất kho đính lúc lập phiếu mang tên "uy-nhiem-chi", kế toán tưởng đã có uỷ nhiệm chi; bộ hồ sơ BC20 ghi sai cột Loại giấy | Chỉ các ô `vgb_chi_unc`, `vgb_thu_unc`, `vgb_thu_unc_tep` (ô đính trên Desk) và nơi ghi nhận khác (`la_unc`). Bản vá v1211 đặt lại tên cũ bị sai |
| Tệp lệnh chi xuất từ lô mang tên uỷ nhiệm chi, tờ uỷ nhiệm chi trên hồ sơ lại mang tên "chứng từ" | Như trên, chiều ngược lại | Cùng hàm, cùng bản vá |
| Gỡ uỷ nhiệm chi xong tệp vẫn giữ tên có mã phiếu cũ | Gắn sang phiếu khác vẫn mang mã phiếu cũ | `bo_ten` ở ba cửa gỡ |
| Phiếu trả trước ghi sổ theo ngày LẬP phiếu | Tiền ra ngày khác thì sổ cái lệch ngày với sao kê. Hồ sơ đã theo ngày sao kê từ v858 | `duyet_chi._ngay_tien_ra` |
| Giám đốc duyệt xong, phiếu biến khỏi Việc cần làm | Sao kê hay uỷ nhiệm chi về sau thì không ai được nhắc bấm Xác nhận. Hồ sơ ở cùng bước vẫn còn | Thêm bước Đã duyệt chi cho kế toán, giám đốc |
| Dòng phiếu trả trước ở danh sách luôn `email_da_gui = 0`, không có ngày trả | Đã báo nhà cung cấp mà danh sách không hiện | `_dau_thu_tra_truoc` |
| Kế toán bấm Xác nhận: chỉ so tổng tiền, không so tài khoản và phần tiền còn của dòng sao kê (Codex #1225) | Tiền ra từ tài khoản B mà bút toán ghi Có tài khoản A | `_ly_do_dong_phieu` khoá và soát trước khi ghi sổ |
| Khoản chuyển nhiều lần chỉ mở một dòng sao kê để nối (Codex #1225) | Không dòng nào nối được, thư báo có thể ghi sai ngày | `_noi_nhieu_dong`, thư lấy ngày lần cuối |

## Giữ nguyên, có chủ ý

- Sao kê về sau cùng (giám đốc đã duyệt, uỷ nhiệm chi đã có): máy KHÔNG tự thử lại, kế toán bấm. Hồ sơ cũng vậy, thêm lượt tự ghi thứ ba là chính sách mới phải hỏi anh Việt.
- Phiếu đã ghi sổ trước v1211 giữ ngày cũ, không sửa số liệu quá khứ.
- Phiếu chi trả công nợ (không phải trả trước) đi cùng thân ghi sổ vẫn mang ngày lập, ngoài phạm vi.

## Câu hỏi cho người rà

Rà cả mảng, không chỉ phần thay đổi. Tệp cần đối chiếu: `phieu_tra_truoc_app.py`, `lo_chi_tra_truoc.py`, `thu_tra_truoc.py`, `tu_ghi_nhan_app.py`, `duyet_chi.py`, `tra_truoc.py`, `ho_so_tt.py` (danh sách, thư báo), `viec_can_lam.py`, `bep/19-ho-so-tt.js`, `bep/04-tao-phieu.js`.

1. Còn đường nào ghi sổ phiếu trả trước mà thiếu chữ ký giám đốc, uỷ nhiệm chi hay sao kê, hoặc ghi hai lần?
2. Còn chỗ nào hồ sơ thanh toán có mà phiếu trả trước thiếu, làm kế toán phải đi đường khác?
3. Đổi `posting_date` theo sao kê có làm hỏng nối sao kê, cấn trừ hoá đơn, kỳ đã khoá hay danh sách lọc theo ngày không?
4. Thư báo có đường nào gửi lặp, gửi sai người, hoặc báo đã gửi khi chưa gửi?
5. `la_unc` và bản vá có bỏ sót tờ uỷ nhiệm chi thật nào không?
