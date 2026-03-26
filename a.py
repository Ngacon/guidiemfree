import customtkinter as ctk
import requests
import threading
from datetime import datetime, timedelta
from urllib.parse import urlparse, parse_qs

ctk.set_appearance_mode("Dark")
ctk.set_default_color_theme("blue")

class App(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("GỬI ĐIỂM FREE (chỉ cho nguyentran.online)")
        self.geometry("550x650")
        self.grid_columnconfigure(1, weight=1)

        self.label_title = ctk.CTkLabel(self, text="HE THONG AUTO DIEM", font=ctk.CTkFont(size=24, weight="bold"))
        self.label_title.grid(row=0, column=0, columnspan=2, padx=20, pady=20)

        self.label_full_url = ctk.CTkLabel(self, text="Dan Full Link Bai Thi Vao Day:", anchor="w")
        self.label_full_url.grid(row=1, column=0, columnspan=2, padx=20, pady=(0, 0), sticky="w")
        
        self.entry_full_url = ctk.CTkEntry(self, placeholder_text="Vi du: https://nguyentran.online/...?student_id=123&exam_id=45")
        self.entry_full_url.grid(row=2, column=0, padx=20, pady=(5, 10), sticky="ew")
        
        self.btn_parse = ctk.CTkButton(self, text="Boc Link", command=self.parse_link, width=100)
        self.btn_parse.grid(row=2, column=1, padx=20, pady=(5, 10), sticky="e")

        self.label_url = ctk.CTkLabel(self, text="Base URL (Domain):", anchor="w")
        self.label_url.grid(row=3, column=0, padx=20, pady=(10, 0), sticky="w")
        self.entry_url = ctk.CTkEntry(self)
        self.entry_url.grid(row=4, column=0, columnspan=2, padx=20, pady=(0, 10), sticky="ew")

        self.label_id = ctk.CTkLabel(self, text="Ma Hoc Sinh (student_id):", anchor="w")
        self.label_id.grid(row=5, column=0, padx=20, pady=(10, 0), sticky="w")
        self.entry_id = ctk.CTkEntry(self)
        self.entry_id.grid(row=6, column=0, padx=20, pady=(0, 10), sticky="ew")

        self.label_exam = ctk.CTkLabel(self, text="Ma Ky Thi (exam_id):", anchor="w")
        self.label_exam.grid(row=5, column=1, padx=20, pady=(10, 0), sticky="w")
        self.entry_exam = ctk.CTkEntry(self)
        self.entry_exam.grid(row=6, column=1, padx=20, pady=(0, 10), sticky="ew")

        self.label_score = ctk.CTkLabel(self, text="Diem Muon Dat (VD: 1000):", anchor="w")
        self.label_score.grid(row=7, column=0, padx=20, pady=(10, 0), sticky="w")
        self.entry_score = ctk.CTkEntry(self)
        self.entry_score.insert(0, "1000")
        self.entry_score.grid(row=8, column=0, padx=20, pady=(0, 10), sticky="ew")

        self.label_duration = ctk.CTkLabel(self, text="Thoi Gian (Phut.Giay VD: 15.30):", anchor="w")
        self.label_duration.grid(row=7, column=1, padx=20, pady=(10, 0), sticky="w")
        self.entry_duration = ctk.CTkEntry(self)
        self.entry_duration.insert(0, "15.00")
        self.entry_duration.grid(row=8, column=1, padx=20, pady=(0, 10), sticky="ew")

        self.main_button = ctk.CTkButton(self, text="GUI DIEM NGAY!", command=self.start_submit_thread, font=ctk.CTkFont(size=16, weight="bold"), height=40, fg_color="darkred", hover_color="red")
        self.main_button.grid(row=9, column=0, columnspan=2, padx=20, pady=20, sticky="ew")

        self.textbox_log = ctk.CTkTextbox(self, height=120, state="disabled")
        self.textbox_log.grid(row=10, column=0, columnspan=2, padx=20, pady=(0, 20), sticky="nsew")

    def log(self, message):
        self.textbox_log.configure(state="normal")
        self.textbox_log.insert("end", f"{message}\n")
        self.textbox_log.configure(state="disabled")
        self.textbox_log.yview("end")

    def parse_link(self):
        full_url = self.entry_full_url.get().strip()
        if not full_url:
            self.log("Loi: Chua dan link.")
            return
            
        try:
            parsed_url = urlparse(full_url)
            base_url = f"{parsed_url.scheme}://{parsed_url.netloc}"
            query_params = parse_qs(parsed_url.query)
            
            student_id = query_params.get('student_id', [''])[0]
            exam_id = query_params.get('exam_id', [''])[0]

            self.entry_url.delete(0, 'end')
            self.entry_url.insert(0, base_url)
            
            self.entry_id.delete(0, 'end')
            self.entry_id.insert(0, student_id)
            
            self.entry_exam.delete(0, 'end')
            self.entry_exam.insert(0, exam_id)
            
            self.log("Da boc tach link thanh cong.")
        except Exception as e:
            self.log(f"Loi boc link: {e}")

    def start_submit_thread(self):
        threading.Thread(target=self.submit_logic, daemon=True).start()

    def submit_logic(self):
        self.main_button.configure(state="disabled", text="Dang xu ly...")
        
        base_url = self.entry_url.get().strip("/")
        student_id = self.entry_id.get().strip()
        exam_id = self.entry_exam.get().strip()
        desired_score = self.entry_score.get().strip()
        duration_raw = self.entry_duration.get().strip().replace(':', '.')

        if not all([base_url, student_id, exam_id, desired_score, duration_raw]):
            self.log("Loi: Nhap thieu thong so.")
            self.main_button.configure(state="normal", text="GUI DIEM NGAY!")
            return

        try:
            if '.' in duration_raw:
                parts = duration_raw.split('.')
                m = int(parts[0]) if parts[0].isdigit() else 0
                s = int(parts[1]) if parts[1].isdigit() else 0
            else:
                m = int(duration_raw) if duration_raw.isdigit() else 0
                s = 0

            if m >= 60:
                m = 59
                s = 59
            if s >= 60:
                s = 59

            total_seconds = m * 60 + s

            if total_seconds <= 0:
                self.log("Loi: Thoi gian phai lon hon 0.")
                self.main_button.configure(state="normal", text="GUI DIEM NGAY!")
                return

            target_url = f"{base_url}/save_result.php"
            self.log(f"Chuan bi gui den: {target_url}")
            self.log(f"Hoc sinh: {student_id} | Bai thi: {exam_id} | Diem: {desired_score} | Thoi gian: {m} phut {s} giay")

            end_time = datetime.utcnow()
            start_time = end_time - timedelta(seconds=total_seconds)
            
            payload = {
                "student_id": student_id,
                "exam_id": exam_id,
                "score": desired_score,
                "start_time": start_time.isoformat() + "Z",
                "end_time": end_time.isoformat() + "Z",
                "duration": total_seconds
            }

            headers = {
                "Content-Type": "application/x-www-form-urlencoded",
                "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
                "Origin": base_url,
                "Referer": f"{base_url}/"
            }

            response = requests.post(target_url, data=payload, headers=headers, timeout=10)
            
            if response.status_code == 200:
                self.log("Gui thanh cong. Ma 200.")
                self.log(f"Phan hoi tu Server: '{response.text}'")
            else:
                self.log(f"That bai. Ma loi {response.status_code}")
                self.log(f"Chi tiet: '{response.text}'")
                
        except requests.exceptions.RequestException as e:
            self.log(f"Loi mang: {e}")
        except Exception as e:
            self.log(f"Loi he thong: {e}")
             
        self.main_button.configure(state="normal", text="GUI DIEM NGAY!")

if __name__ == "__main__":
    app = App()
    app.mainloop()