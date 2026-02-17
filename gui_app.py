import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext, filedialog
from PIL import Image, ImageTk
import os
import json

from src.extractor import EmailExtractor
from src.database import DatabaseManager
from src.ocr_extractor import OCRExtractor
from src.email_parser import EmailParser
from src.spelling_corrector import SpellingCorrector
from src.semantic_extractor import SemanticExtractor


class TravelApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Travel Request Manager")
        self.root.geometry("1200x900")
        self.root.configure(bg="#1a1a2e")

        # Initialize components
        self.db_manager = DatabaseManager()
        self.extractor = EmailExtractor()
        self.ocr_extractor = OCRExtractor()
        self.email_parser = EmailParser()
        self.spelling_corrector = SpellingCorrector()
        self.semantic_extractor = SemanticExtractor()
        
        self.input_file = "email_input.txt"
        self.loaded_image_path = None
        self.photo_image = None  # Keep reference to prevent garbage collection

        self._setup_styles()
        self._setup_ui()
        self._load_email()
        self._refresh_table()

    def _setup_styles(self):
        """Configure modern dark theme styles."""
        self.colors = {
            'bg_dark': '#1a1a2e',
            'bg_medium': '#16213e',
            'bg_light': '#0f3460',
            'accent': '#e94560',
            'accent_hover': '#ff6b6b',
            'text': '#eaeaea',
            'text_dim': '#a0a0a0',
            'success': '#00d9a5',
            'border': '#2d3a4f'
        }
        
        style = ttk.Style()
        style.theme_use('clam')
        
        # Configure Treeview
        style.configure("Treeview",
                       background=self.colors['bg_medium'],
                       foreground=self.colors['text'],
                       fieldbackground=self.colors['bg_medium'],
                       borderwidth=0)
        style.configure("Treeview.Heading",
                       background=self.colors['bg_light'],
                       foreground=self.colors['text'],
                       font=('Segoe UI', 9, 'bold'))
        style.map("Treeview", background=[('selected', self.colors['accent'])])

    def _setup_ui(self):
        # Main container
        main_container = tk.Frame(self.root, bg=self.colors['bg_dark'])
        main_container.pack(fill="both", expand=True, padx=15, pady=15)

        # ==================== TOP SECTION: Email Input ====================
        input_frame = tk.LabelFrame(main_container, text="📧 Email Input", 
                                   bg=self.colors['bg_medium'], fg=self.colors['text'],
                                   font=('Segoe UI', 11, 'bold'), padx=10, pady=10)
        input_frame.pack(fill="x", pady=(0, 10))

        # Input container with two columns
        input_container = tk.Frame(input_frame, bg=self.colors['bg_medium'])
        input_container.pack(fill="x")

        # Left side: Image section
        image_section = tk.Frame(input_container, bg=self.colors['bg_medium'])
        image_section.pack(side="left", fill="y", padx=(0, 10))

        # Image preview area
        self.image_label = tk.Label(image_section, text="📷 No Image Loaded\n\nClick 'Load Image'\nto load an email image",
                                    bg=self.colors['bg_dark'], fg=self.colors['text_dim'],
                                    width=25, height=8, relief="groove", borderwidth=2,
                                    font=('Segoe UI', 9))
        self.image_label.pack(pady=(0, 10))

        # Image buttons
        img_btn_frame = tk.Frame(image_section, bg=self.colors['bg_medium'])
        img_btn_frame.pack()

        load_img_btn = tk.Button(img_btn_frame, text="📁 Load Image", command=self.load_image,
                                bg=self.colors['bg_light'], fg=self.colors['text'],
                                font=('Segoe UI', 9, 'bold'), cursor="hand2",
                                activebackground=self.colors['accent'])
        load_img_btn.pack(side="left", padx=2)

        ocr_btn = tk.Button(img_btn_frame, text="🔍 Extract OCR", command=self.extract_ocr,
                           bg=self.colors['accent'], fg="white",
                           font=('Segoe UI', 9, 'bold'), cursor="hand2",
                           activebackground=self.colors['accent_hover'])
        ocr_btn.pack(side="left", padx=2)

        # Right side: Email text area
        text_section = tk.Frame(input_container, bg=self.colors['bg_medium'])
        text_section.pack(side="left", fill="both", expand=True)

        self.email_text = scrolledtext.ScrolledText(text_section, height=10,
                                                    bg=self.colors['bg_dark'],
                                                    fg=self.colors['text'],
                                                    insertbackground=self.colors['text'],
                                                    font=('Consolas', 10),
                                                    relief="flat", borderwidth=2)
        self.email_text.pack(fill="both", expand=True)

        # Action buttons
        btn_frame = tk.Frame(input_frame, bg=self.colors['bg_medium'])
        btn_frame.pack(fill="x", pady=(10, 0))

        process_btn = tk.Button(btn_frame, text="⚡ Process & Analyze", command=self.process_email,
                               bg=self.colors['success'], fg="white",
                               font=('Segoe UI', 10, 'bold'), cursor="hand2",
                               padx=20, pady=5)
        process_btn.pack(side="left")

        save_btn = tk.Button(btn_frame, text="💾 Save to File", command=self.save_email_file,
                            bg=self.colors['bg_light'], fg=self.colors['text'],
                            font=('Segoe UI', 10), cursor="hand2",
                            padx=15, pady=5)
        save_btn.pack(side="left", padx=10)

        save_db_btn = tk.Button(btn_frame, text="📤 Save to Database", command=self.save_to_database,
                               bg=self.colors['bg_light'], fg=self.colors['text'],
                               font=('Segoe UI', 10), cursor="hand2",
                               padx=15, pady=5)
        save_db_btn.pack(side="left")

        # ==================== MIDDLE SECTION: Analysis Output ====================
        analysis_frame = tk.Frame(main_container, bg=self.colors['bg_dark'])
        analysis_frame.pack(fill="both", expand=True, pady=(0, 10))

        # Left: Corrected Email
        corrected_frame = tk.LabelFrame(analysis_frame, text="✨ Corrected Email",
                                       bg=self.colors['bg_medium'], fg=self.colors['text'],
                                       font=('Segoe UI', 11, 'bold'), padx=10, pady=10)
        corrected_frame.pack(side="left", fill="both", expand=True, padx=(0, 5))

        self.corrected_text = scrolledtext.ScrolledText(corrected_frame, height=10,
                                                        bg=self.colors['bg_dark'],
                                                        fg='#90EE90',  # Light green
                                                        font=('Consolas', 10),
                                                        relief="flat", borderwidth=2,
                                                        state="disabled")
        self.corrected_text.pack(fill="both", expand=True)

        # Right: Semantic Analysis Output
        semantic_frame = tk.LabelFrame(analysis_frame, text="🔬 Semantic Analysis Output",
                                      bg=self.colors['bg_medium'], fg=self.colors['text'],
                                      font=('Segoe UI', 11, 'bold'), padx=10, pady=10)
        semantic_frame.pack(side="left", fill="both", expand=True, padx=(5, 0))

        self.semantic_text = scrolledtext.ScrolledText(semantic_frame, height=10,
                                                       bg=self.colors['bg_dark'],
                                                       fg='#87CEEB',  # Sky blue
                                                       font=('Consolas', 10),
                                                       relief="flat", borderwidth=2,
                                                       state="disabled")
        self.semantic_text.pack(fill="both", expand=True)

        # ==================== BOTTOM SECTION: Database Table ====================
        table_frame = tk.LabelFrame(main_container, text="📊 Saved Requests",
                                   bg=self.colors['bg_medium'], fg=self.colors['text'],
                                   font=('Segoe UI', 11, 'bold'), padx=10, pady=10)
        table_frame.pack(fill="both", expand=True)

        columns = ("ID", "Name", "Contact", "Email", "Destination", "Duration", "Persons", "Hotel Prefs", "Attractions")
        self.tree = ttk.Treeview(table_frame, columns=columns, show="headings", height=6)

        for col in columns:
            self.tree.heading(col, text=col)
            self.tree.column(col, width=100)

        scrollbar = ttk.Scrollbar(table_frame, orient=tk.VERTICAL, command=self.tree.yview)
        self.tree.configure(yscroll=scrollbar.set)
        scrollbar.pack(side="right", fill="y")
        self.tree.pack(fill="both", expand=True)

    def _load_email(self):
        if os.path.exists(self.input_file):
            with open(self.input_file, "r") as f:
                content = f.read()
                self.email_text.delete("1.0", tk.END)
                self.email_text.insert(tk.END, content)

    def load_image(self):
        """Open file dialog to load an email image."""
        file_types = [
            ("Image files", "*.png *.jpg *.jpeg *.bmp *.gif *.tiff"),
            ("All files", "*.*")
        ]
        file_path = filedialog.askopenfilename(
            title="Select Email Image",
            filetypes=file_types
        )
        
        if file_path:
            self.loaded_image_path = file_path
            try:
                # Load and display thumbnail
                image = Image.open(file_path)
                image.thumbnail((200, 150))
                self.photo_image = ImageTk.PhotoImage(image)
                self.image_label.config(image=self.photo_image, text="")
                messagebox.showinfo("Success", f"Image loaded: {os.path.basename(file_path)}")
            except Exception as e:
                messagebox.showerror("Error", f"Failed to load image: {str(e)}")

    def extract_ocr(self):
        """Extract text from loaded image using OCR."""
        if not self.loaded_image_path:
            messagebox.showwarning("Warning", "Please load an image first!")
            return
        
        try:
            extracted_text = self.ocr_extractor.extract_text_from_image(self.loaded_image_path)
            if extracted_text:
                self.email_text.delete("1.0", tk.END)
                self.email_text.insert(tk.END, extracted_text)
                messagebox.showinfo("Success", "Text extracted from image successfully!")
            else:
                messagebox.showwarning("Warning", "No text found in the image.")
        except Exception as e:
            messagebox.showerror("Error", f"OCR extraction failed: {str(e)}")

    def save_email_file(self):
        content = self.email_text.get("1.0", tk.END).strip()
        with open(self.input_file, "w") as f:
            f.write(content)
        messagebox.showinfo("Success", "Email saved to file.")

    def process_email(self):
        """Process email: parse, correct spelling, and analyze semantically."""
        content = self.email_text.get("1.0", tk.END).strip()
        if not content:
            messagebox.showwarning("Warning", "Email content is empty!")
            return

        try:
            # 1. Parse email
            parsed_email = self.email_parser.parse(content)
            body = parsed_email.get('body', content)
            
            # 2. Correct spelling
            corrected_body = self.spelling_corrector.correct_text(body)
            
            # 3. Semantic analysis
            details = self.semantic_extractor.extract(corrected_body)
            
            # Update Corrected Email display
            self.corrected_text.config(state="normal")
            self.corrected_text.delete("1.0", tk.END)
            corrected_output = f"Sender: {parsed_email.get('sender', 'N/A')}\n"
            corrected_output += f"Subject: {parsed_email.get('subject', 'N/A')}\n"
            corrected_output += f"{'─' * 40}\n"
            corrected_output += corrected_body
            self.corrected_text.insert(tk.END, corrected_output)
            self.corrected_text.config(state="disabled")
            
            # Update Semantic Analysis display
            self.semantic_text.config(state="normal")
            self.semantic_text.delete("1.0", tk.END)
            semantic_output = json.dumps(details.model_dump(), indent=2)
            self.semantic_text.insert(tk.END, semantic_output)
            self.semantic_text.config(state="disabled")
            
            messagebox.showinfo("Success", "Email processed successfully!")
            
        except Exception as e:
            messagebox.showerror("Error", f"Processing failed: {str(e)}")

    def save_to_database(self):
        """Save processed data to database."""
        content = self.email_text.get("1.0", tk.END).strip()
        if not content:
            messagebox.showwarning("Warning", "Email content is empty!")
            return

        try:
            # Save to file first
            self.save_email_file()
            
            # Process and extract
            parsed_email = self.email_parser.parse(content)
            body = parsed_email.get('body', content)
            corrected_body = self.spelling_corrector.correct_text(body)
            details = self.semantic_extractor.extract(corrected_body)
            
            # Save to database
            self.db_manager.save_request(details)
            
            # Refresh table
            self._refresh_table()
            messagebox.showinfo("Success", "Data saved to database successfully!")
            
        except Exception as e:
            messagebox.showerror("Error", f"Failed to save: {str(e)}")

    def _refresh_table(self):
        for item in self.tree.get_children():
            self.tree.delete(item)

        data = self.db_manager.get_all_requests()
        for row in data:
            values = (
                row['id'],
                row['name'],
                row['contact'],
                row['email'],
                row['destination'],
                row['duration'],
                row['number_of_persons'],
                row['hotel_preferences'],
                row['attraction_preferences']
            )
            self.tree.insert("", "end", values=values)


if __name__ == "__main__":
    root = tk.Tk()
    app = TravelApp(root)
    root.mainloop()
