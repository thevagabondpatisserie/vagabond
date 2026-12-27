# Việc chạy lại mỗi lần cập nhật site: rà số bị cộng đôi

Ngày 27/12/2026. Anh Việt giao: Codex sửa và rà hết lỗi cùng kiểu, Claude xem lại.

## Sự cố 26/12/2026
Một mã bánh đang có số ở ô Bếp làm được khai thành hộp (thêm ruột ở Định mức). Lượt cập nhật site kế tiếp chạy `mua_vu.chuyen_so_nha_in()`: chép `san_xuat` sang `nha_in_giao`, đặt `san_xuat = 0`, nhưng không đặt lại `sx_dau_mua`. Lúc lưu, `san_xuat` tính lại từ `sx_dau_mua` nên đầy trở lại. Nguồn cung bằng tổng hai ô, thành gấp đôi, và web nhận đặt quá số thật.

## Vì sao là một loại lỗi
Hàm chuyển dữ liệu viết để chạy một lần cho dữ liệu cũ, nhưng nằm trong `patches/dong_bo_cau_truc.py` nên chạy lại ở mọi lần phát hành, trên cả dữ liệu mới người dùng vừa nhập. Hai điều kiện sinh lỗi:
1. Hàm dựa vào "ô đích đang bằng 0" để biết đã chuyển hay chưa, trong khi 0 cũng là giá trị người dùng chọn.
2. Hàm sửa ô máy tự tính mà không sửa ô nguồn của nó.

## Việc cần làm
1. Sửa `chuyen_so_nha_in()`: nguồn cung trước và sau khi chuyển phải bằng nhau; chạy lại không đổi gì; số bếp nhập theo ngày không mất và không đếm hai lần.
2. Khai một mã đang có số Bếp làm thành hộp (`them_dinh_muc`) thì số còn bán không được đổi ngầm, kể cả sau lần cập nhật kế tiếp.
3. Rà mọi hàm `patches/dong_bo_cau_truc.py` gọi tới và mọi hàm nối vào `after_migrate`. Lập bảng dưới đây, sửa hàm nào sai.

| Hàm | Ghi vào đâu | Chạy lại có đổi dữ liệu người dùng không | Kết luận |
|---|---|---|---|

## Giới hạn
Không sửa chứng từ đã ghi sổ hay hoá đơn điện tử. Không đổi màn hình. Không gỡ dòng cũ trong `patches.txt`.
