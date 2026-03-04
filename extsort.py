"""
ỨNG DỤNG EXTERNAL MERGE SORT (SẮP XẾP TRỘN NGOÀI)
Mô tả: Minh họa thuật toán sắp xếp các tập tin nhị phân có kích thước lớn
       bằng cách chia nhỏ để sắp xếp trong bộ nhớ, sau đó 
       trộn các tập tin lại với nhau.
"""

import struct
import os
import random
import tkinter as tk
from tkinter import filedialog, scrolledtext, messagebox

# =====================================================================
# PHẦN 1: CẤU HÌNH HỆ THỐNG
# =====================================================================
RECORD_SIZE = 8  # Kích thước 8 bytes cho kiểu số thực (double)
FORMAT = 'd'     # Định dạng 'double' để dùng trong thư viện struct
BUFFER_SIZE = 6  # Giả lập bộ nhớ RAM chỉ chứa được 6 phần tử cùng lúc


# =====================================================================
# PHẦN 2: LỚP GIAO DIỆN (GUI) & ĐIỀU KHIỂN
# =====================================================================
class ExternalSortApp:
    """
    Lớp quản lý giao diện đồ họa và luồng thực thi của ứng dụng.
    Cung cấp các nút bấm tương tác và khung hiển thị (log) để minh họa thuật toán.
    """

    def __init__(self, root):
        """Khởi tạo cửa sổ chính và các biến trạng thái."""
        self.root = root
        self.root.title("Ứng dụng Sắp xếp Trộn ngoài (External Merge Sort)")
        self.root.geometry("800x650")
        
        # Biến lưu trữ đường dẫn file do người dùng chọn
        self.source_file = ""
        
        self.create_widgets()

    def create_widgets(self):
        """Tạo và bố trí các thành phần giao diện (Nút bấm, Khung hiển thị)."""
        control_frame = tk.Frame(self.root, pady=10)
        control_frame.pack(fill=tk.X)

        # Cụm 3 nút chức năng chính
        self.btn_create = tk.Button(control_frame, text="1. Tạo File Mẫu (25 số)", command=self.create_sample, width=22, bg="#d9edf7")
        self.btn_create.grid(row=0, column=0, padx=10, pady=5)

        self.btn_select = tk.Button(control_frame, text="2. Chọn File Cần Sắp Xếp", command=self.select_file, width=22, bg="#dff0d8")
        self.btn_select.grid(row=0, column=1, padx=10, pady=5)

        self.btn_sort = tk.Button(control_frame, text="3. Bắt Đầu Sắp Xếp", command=self.run_sort, width=22, bg="#fcf8e3", state=tk.DISABLED)
        self.btn_sort.grid(row=0, column=2, padx=10, pady=5)

        # Nhãn hiển thị trạng thái file
        self.lbl_file = tk.Label(self.root, text="Chưa chọn file nào.", fg="red", font=("Arial", 10, "italic"))
        self.lbl_file.pack(pady=5)

        # Khung log minh họa chi tiết thuật toán
        tk.Label(self.root, text="Bảng log minh họa thuật toán:", font=("Arial", 10, "bold")).pack(anchor=tk.W, padx=10)
        self.log_area = scrolledtext.ScrolledText(self.root, wrap=tk.WORD, width=95, height=28, font=("Consolas", 10))
        self.log_area.pack(padx=10, pady=5, fill=tk.BOTH, expand=True)

    def log(self, message):
        """
        In thông báo tiến trình lên khung giao diện thay vì in ra màn hình Terminal.
        
        Args:
            message (str): Nội dung cần in ra.
        """
        self.log_area.insert(tk.END, message + "\n")
        self.log_area.see(tk.END) # Tự động cuộn xuống dòng mới nhất
        self.root.update()

# =====================================================================
# PHẦN 3: XỬ LÝ FILE & DỮ LIỆU
# =====================================================================
    def create_sample(self):
        """
        Sinh ngẫu nhiên 25 số thực và ghi vào file nhị phân 'sample_data.bin' 
        để người dùng có dữ liệu test ngay lập tức.
        """
        filename = "sample_data.bin"
        numbers = [round(random.uniform(1.0, 100.0), 2) for _ in range(25)]
        
        with open(filename, 'wb') as f:
            for num in numbers:
                f.write(struct.pack(FORMAT, float(num)))
        
        self.log("-" * 60)
        self.log(f"[+] Đã tạo file mẫu '{filename}' thành công!")
        self.log(f"    Dữ liệu ban đầu: {numbers}")
        messagebox.showinfo("Thành công", f"Đã tạo file {filename} trong thư mục hiện tại.")

    def select_file(self):
        """Mở hộp thoại hệ thống để người dùng chọn tập tin nhị phân nguồn."""
        filepath = filedialog.askopenfilename(
            title="Chọn tập tin dữ liệu nguồn (Binary)",
            filetypes=[("Binary files", "*.bin"), ("All files", "*.*")]
        )
        if filepath:
            self.source_file = filepath
            self.lbl_file.config(text=f"File đang chọn: {os.path.basename(filepath)}", fg="green")
            self.btn_sort.config(state=tk.NORMAL) # Bật nút Bắt đầu chạy thuật toán
            self.log("-" * 60)
            self.log(f"[*] Đã chọn file nguồn: {filepath}")

    def read_full_binary_file(self, filename):
        """
        Đọc toàn bộ nội dung của một file nhị phân và trả về danh sách các số thực.
        (Chỉ dùng để in kết quả cuối cùng ra màn hình kiểm chứng).
        """
        if not os.path.exists(filename): return []
        with open(filename, 'rb') as f:
            data = f.read()
            return [x[0] for x in struct.iter_unpack(FORMAT, data)]

# =====================================================================
# PHẦN 4: THUẬT TOÁN EXTERNAL MERGE SORT (LÕI)
# =====================================================================
    def merge_two_files(self, file1, file2, out_file):
        """
        Thuật toán 2-way External Merge.
        Đọc tuần tự từng phần tử từ 2 file đã sắp xếp, so sánh và ghi phần tử 
        nhỏ hơn ra file kết quả. Giả lập việc sử dụng 3 trang bộ đệm (3 Buffer Pages).
        
        Args:
            file1 (str): Đường dẫn file run thứ nhất.
            file2 (str): Đường dẫn file run thứ hai.
            out_file (str): Đường dẫn file đích chứa dữ liệu đã trộn.
        """
        with open(file1, 'rb') as f1, open(file2, 'rb') as f2, open(out_file, 'wb') as out_f:
            # 1. Đọc phần tử đầu tiên của mỗi file (Mô phỏng 2 trang Input Buffer)
            bytes1 = f1.read(RECORD_SIZE)
            bytes2 = f2.read(RECORD_SIZE)

            # 2. Vòng lặp so sánh và trộn [cite: 22-27]
            while bytes1 and bytes2:
                val1 = struct.unpack(FORMAT, bytes1)[0]
                val2 = struct.unpack(FORMAT, bytes2)[0]

                # Ghi giá trị nhỏ hơn ra file kết quả (Mô phỏng 1 trang Output Buffer)
                if val1 <= val2:
                    out_f.write(struct.pack(FORMAT, val1))
                    bytes1 = f1.read(RECORD_SIZE)
                else:
                    out_f.write(struct.pack(FORMAT, val2))
                    bytes2 = f2.read(RECORD_SIZE)

            # 3. Chép nốt các phần tử còn thừa nếu 1 trong 2 file đã cạn
            while bytes1:
                out_f.write(bytes1)
                bytes1 = f1.read(RECORD_SIZE)
            while bytes2:
                out_f.write(bytes2)
                bytes2 = f2.read(RECORD_SIZE)

    def run_sort(self):
        """
        Thực thi toàn bộ quy trình External Merge Sort qua 2 giai đoạn chính:
        - Bước 1: Chia nhỏ file lớn thành các file tạm (Runs) và sắp xếp trên RAM.
        - Bước 2: Trộn các file tạm qua nhiều lượt (Passes) cho đến khi hoàn thành.
        """
        if not self.source_file:
            return
            
        dir_name = os.path.dirname(self.source_file)
        base_name = os.path.basename(self.source_file)
        output_file = os.path.join(dir_name, "sorted_" + base_name)
        
        self.log("\n" + "="*60)
        self.log(f"BẮT ĐẦU EXTERNAL MERGE SORT")
        self.log(f"Kích thước Buffer giả lập: {BUFFER_SIZE} phần tử")
        self.log("="*60)
        
        runs = [] # Danh sách lưu tên các file tạm hiện tại
        
        # -----------------------------------------------------------------
        # GIAI ĐOẠN 1: SPLIT (Chia nhỏ và sắp xếp từng phần trong RAM)
        # -----------------------------------------------------------------
        self.log("\n[GIAI ĐOẠN 1] Đọc, sắp xếp trên RAM và tạo các Runs ban đầu:")
        with open(self.source_file, 'rb') as f:
            run_index = 0
            while True:
                # Đọc một khối dữ liệu vừa vặn với RAM 
                chunk = f.read(RECORD_SIZE * BUFFER_SIZE)
                if not chunk: break
                
                # Sắp xếp nội bộ
                numbers = list(x[0] for x in struct.iter_unpack(FORMAT, chunk))
                numbers.sort()
                
                # Ghi xuống đĩa thành file tạm
                run_filename = os.path.join(dir_name, f"temp_run_0_{run_index}.bin")
                with open(run_filename, 'wb') as out_f:
                    for num in numbers:
                        out_f.write(struct.pack(FORMAT, num))
                
                runs.append(run_filename)
                self.log(f"  -> Tạo file {os.path.basename(run_filename)}: {[round(n, 2) for n in numbers]}")
                run_index += 1

        # -----------------------------------------------------------------
        # GIAI ĐOẠN 2: MERGE PASSES (Trộn các file tạm lại với nhau)
        # -----------------------------------------------------------------
        pass_num = 1
        while len(runs) > 1:
            next_runs = []
            self.log(f"\n[GIAI ĐOẠN 2] --- LƯỢT TRỘN (PASS) {pass_num} ---")
            
            # Duyệt qua từng cặp file 
            for i in range(0, len(runs), 2):
                if i + 1 < len(runs):
                    f1 = runs[i]
                    f2 = runs[i+1]
                    out_f = os.path.join(dir_name, f"temp_run_{pass_num}_{i//2}.bin")
                    
                    self.log(f"  -> Trộn: {os.path.basename(f1)} + {os.path.basename(f2)} => {os.path.basename(out_f)}")
                    self.merge_two_files(f1, f2, out_f)
                    next_runs.append(out_f)
                    
                    # Dọn dẹp rác: xóa các file tạm cũ sau khi trộn xong
                    os.remove(f1)
                    os.remove(f2)
                else:
                    # File lẻ cuối cùng không có cặp để trộn, mang thẳng qua pass tiếp theo
                    out_f = os.path.join(dir_name, f"temp_run_{pass_num}_{i//2}.bin")
                    os.rename(runs[i], out_f)
                    next_runs.append(out_f)
                    self.log(f"  -> Bê nguyên file lẻ {os.path.basename(runs[i])} đổi tên thành {os.path.basename(out_f)}")
                    
            runs = next_runs
            pass_num += 1

        # -----------------------------------------------------------------
        # GIAI ĐOẠN 3: XUẤT KẾT QUẢ
        # -----------------------------------------------------------------
        if runs:
            # Nếu file output đã tồn tại từ lần chạy trước, xóa đi
            if os.path.exists(output_file):
                os.remove(output_file)
                
            # Đổi tên file run duy nhất còn sót lại thành file đích
            os.rename(runs[0], output_file)
            self.log(f"\n[HOÀN THÀNH] Đã lưu file kết quả: {output_file}")
            
            # Đọc lại file kết quả để in ra màn hình kiểm chứng
            final_data = self.read_full_binary_file(output_file)
            self.log(f"Dữ liệu đã sắp xếp: {[round(n, 2) for n in final_data]}")
            messagebox.showinfo("Hoàn thành", "Đã sắp xếp xong toàn bộ dữ liệu!")

# =====================================================================
# KHỞI CHẠY CHƯƠNG TRÌNH
# =====================================================================
if __name__ == "__main__":
    root = tk.Tk()
    app = ExternalSortApp(root)
    root.mainloop()