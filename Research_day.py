import customtkinter as ctk
from tkinter import filedialog, messagebox
from PIL import Image
import numpy as np
import cv2
import hashlib
import time

ctk.set_appearance_mode("Dark")
ctk.set_default_color_theme("blue")

class SVDVaultApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("SVD-Vault - Professional Integrity Suite")
        self.geometry("1100x850")

        self.enc_img = None
        self.ver_img = None
        self.result_img = None

        self.tabview = ctk.CTkTabview(self, width=1000, height=780)
        self.tabview.pack(padx=20, pady=20, expand=True, fill="both")

        self.tab_enc = self.tabview.add("1. Sender (Encrypt)")
        self.tab_ver = self.tabview.add("2. Receiver (Verify)")

        self.setup_sender_ui()
        self.setup_receiver_ui()

    def key_to_numeric(self, key_str):
        hash_object = hashlib.sha256(key_str.encode())
        hash_hex = hash_object.hexdigest()
        return (int(hash_hex[:8], 16) % 10000) + 500.0

    def setup_sender_ui(self):
        container = ctk.CTkFrame(self.tab_enc, width=280, fg_color="transparent")
        container.pack(side="left", fill="y", padx=20, pady=20)
        ctk.CTkLabel(container, text="Control Panel", font=("Arial", 24, "bold")).pack(pady=(20, 30))
        self.key_enc = ctk.CTkEntry(container, placeholder_text="Enter Key (Any Text)", width=220, height=40, justify="center")
        self.key_enc.pack(pady=10)
        ctk.CTkButton(container, text="Upload Image", width=220, height=40, command=lambda: self.upload_logic('enc')).pack(pady=10)
        ctk.CTkButton(container, text="Sign Color Image", fg_color="#008000", width=220, height=40, command=self.run_encryption).pack(pady=10)
        self.btn_save = ctk.CTkButton(container, text="Download Signed Image", width=220, height=40, state="disabled", command=self.save_file)
        self.btn_save.pack(pady=10)
        
        self.footer_ui(container)
        self.disp_enc = ctk.CTkLabel(self.tab_enc, text="Waiting for image...")
        self.disp_enc.pack(side="right", expand=True)

    def setup_receiver_ui(self):
        container = ctk.CTkFrame(self.tab_ver, width=280, fg_color="transparent")
        container.pack(side="left", fill="y", padx=20, pady=20)
        ctk.CTkLabel(container, text="Control Panel", font=("Arial", 24, "bold")).pack(pady=(20, 30))
        self.key_ver = ctk.CTkEntry(container, placeholder_text="Enter Key", width=220, height=40, justify="center")
        self.key_ver.pack(pady=10)
        ctk.CTkButton(container, text="Upload Received Image", width=220, height=40, command=lambda: self.upload_logic('ver')).pack(pady=10)
        ctk.CTkButton(container, text="Verify Color Image", fg_color="#FF8C00", width=220, height=40, command=self.run_verification).pack(pady=10)
        
        self.footer_ui(container)
        self.disp_ver = ctk.CTkLabel(self.tab_ver, text="Ready for verification")
        self.disp_ver.pack(side="right", expand=True)

    def footer_ui(self, parent):
        footer = ctk.CTkFrame(parent, fg_color="transparent")
        footer.pack(side="bottom", pady=20)
        ctk.CTkLabel(footer, text="Developed By:", font=("Arial", 12, "italic"), text_color="gray").pack()
        ctk.CTkLabel(footer, text="Youssef Hesham", font=("Arial", 16, "bold"), text_color="#3B8ED0").pack()

    def upload_logic(self, mode):
        path = filedialog.askopenfilename(filetypes=[("All Images", "*.*"), ("TIFF Files", "*.tiff;*.tif")])
        if not path: return

        img = cv2.imread(path, cv2.IMREAD_UNCHANGED)
        
        if img is None:
            messagebox.showerror("Error", "Could not read image file.")
            return

        if len(img.shape) == 3 and img.shape[2] == 4:
            img = cv2.cvtColor(img, cv2.COLOR_BGRA2BGR)

        img_display = img.copy()
        if img_display.dtype != np.uint8:
            img_display = cv2.normalize(img_display, None, 0, 255, cv2.NORM_MINMAX).astype(np.uint8)
        
        if len(img_display.shape) == 3:
            img_display = cv2.cvtColor(img_display, cv2.COLOR_BGR2RGB)
            
        pill_img = Image.fromarray(img_display)
        photo = ctk.CTkImage(pill_img, size=(450, 450))

        if mode == 'enc':
            self.enc_img = img.astype(np.float64)
            self.disp_enc.configure(image=photo, text="")
        else:
            self.ver_img = img.astype(np.float64)
            self.disp_ver.configure(image=photo, text="")

    def run_encryption(self):
        key_input = self.key_enc.get()
        if not key_input or self.enc_img is None:
            messagebox.showwarning("Warning", "Upload image and enter key.")
            return
        
        numeric_key = self.key_to_numeric(key_input)
        
        start_time = time.time()
        if len(self.enc_img.shape) == 3:
            channels = cv2.split(self.enc_img)
            signed_channels = []
            for ch in channels:
                U, S, Vt = np.linalg.svd(ch, full_matrices=False)
                S[0] = numeric_key
                signed_channels.append(np.dot(U, np.dot(np.diag(S), Vt)))
            self.result_img = cv2.merge(signed_channels)
        else:
            U, S, Vt = np.linalg.svd(self.enc_img, full_matrices=False)
            S[0] = numeric_key
            self.result_img = np.dot(U, np.dot(np.diag(S), Vt))
        
        end_time = time.time()
        duration = end_time - start_time

        self.btn_save.configure(state="normal")
        messagebox.showinfo("Success", f"Signature applied.\nTime: {duration:.4f} sec")

    def save_file(self):
        path = filedialog.asksaveasfilename(defaultextension=".tiff", filetypes=[("TIFF", "*.tiff")])
        if path:
            cv2.imwrite(path, self.result_img.astype(np.float32))
            messagebox.showinfo("Saved", "High-Precision TIFF Saved.")

    def run_verification(self):
        key_input = self.key_ver.get()
        if not key_input or self.ver_img is None:
            messagebox.showwarning("Warning", "Provide image and key.")
            return

        numeric_key = self.key_to_numeric(key_input)
        
        start_time = time.time()
        if len(self.ver_img.shape) == 3:
            channels = cv2.split(self.ver_img)
            errors = []
            for ch in channels:
                _, S, _ = np.linalg.svd(ch, full_matrices=False)
                errors.append(abs(S[0] - numeric_key))
            avg_error = np.mean(errors)
        else:
            _, S, _ = np.linalg.svd(self.ver_img, full_matrices=False)
            avg_error = abs(S[0] - numeric_key)
        
        end_time = time.time()
        duration = end_time - start_time

        if avg_error < 500.0:
            messagebox.showinfo("Authentic", f"✅ VALID SIGNATURE\nTime: {duration:.4f} sec")
        else:
            messagebox.showerror("Denied", f"❌ TAMPERED OR WRONG KEY\nTime: {duration:.4f} sec")

if __name__ == "__main__":
    app = SVDVaultApp()
    app.mainloop()
