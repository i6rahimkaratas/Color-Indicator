import tkinter as tk
from tkinter import filedialog
from PIL import Image, ImageTk, ImageDraw
import pyperclip

class ColorPickerApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Renk Seçici")
        self.root.geometry("1000x700")
        
        self.image = None
        self.photo = None
        self.original_image = None
        self.magnifier_size = 150
        self.zoom_factor = 10
        self.setup_ui()
        
    def setup_ui(self):
        btn_frame = tk.Frame(self.root)
        btn_frame.pack(pady=10)
        
        load_btn = tk.Button(btn_frame, text="Resim Yükle", command=self.load_image, 
                            font=("Arial", 12), bg="#4CAF50", fg="white", padx=20, pady=5)
        load_btn.pack(side=tk.LEFT, padx=5)
        
        self.canvas = tk.Canvas(self.root, bg="gray", cursor="crosshair")
        self.canvas.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        info_frame = tk.Frame(self.root)
        info_frame.pack(pady=5)
        
        self.color_label = tk.Label(info_frame, text="Renk Kodu: ", font=("Arial", 14, "bold"))
        self.color_label.pack(side=tk.LEFT, padx=10)
        
        self.color_display = tk.Label(info_frame, width=15, height=2, relief="solid", borderwidth=2)
        self.color_display.pack(side=tk.LEFT, padx=10)
        
        self.rgb_label = tk.Label(info_frame, text="RGB: ", font=("Arial", 12))
        self.rgb_label.pack(side=tk.LEFT, padx=10)
        
        self.canvas.bind("<Motion>", self.show_magnifier)
        self.canvas.bind("<Button-1>", self.pick_color)
        
    def load_image(self):
        file_path = filedialog.askopenfilename(
            filetypes=[("Image files", "*.png *.jpg *.jpeg *.bmp *.gif")]
        )
        if file_path:
            self.original_image = Image.open(file_path)
            self.display_image()
            
    def display_image(self):
        if self.original_image:
            canvas_width = self.canvas.winfo_width()
            canvas_height = self.canvas.winfo_height()
            
            if canvas_width <= 1 or canvas_height <= 1:
                canvas_width = 800
                canvas_height = 600
            
            img_copy = self.original_image.copy()
            img_copy.thumbnail((canvas_width, canvas_height), Image.Resampling.LANCZOS)
            
            self.image = img_copy
            self.photo = ImageTk.PhotoImage(self.image)
            
            self.canvas.delete("all")
            self.canvas.create_image(canvas_width//2, canvas_height//2, 
                                    image=self.photo, anchor=tk.CENTER, tags="image")
            
    def show_magnifier(self, event):
        if not self.image:
            return
            
        img_item = self.canvas.find_withtag("image")
        if not img_item:
            return
            
        bbox = self.canvas.bbox(img_item[0])
        if not bbox:
            return
            
        x1, y1, x2, y2 = bbox
        
        if x1 <= event.x <= x2 and y1 <= event.y <= y2:
            img_x = event.x - x1
            img_y = event.y - y1
            
            if 0 <= img_x < self.image.width and 0 <= img_y < self.image.height:
                mag_size = self.magnifier_size
                zoom = self.zoom_factor
                
                crop_size = mag_size // zoom
                
                left = max(0, img_x - crop_size // 2)
                top = max(0, img_y - crop_size // 2)
                right = min(self.image.width, left + crop_size)
                bottom = min(self.image.height, top + crop_size)
                
                cropped = self.image.crop((left, top, right, bottom))
                magnified = cropped.resize((mag_size, mag_size), Image.Resampling.NEAREST)
                
                draw = ImageDraw.Draw(magnified)
                center = mag_size // 2
                crosshair_size = 10
                draw.line([(center - crosshair_size, center), (center + crosshair_size, center)], 
                         fill="red", width=2)
                draw.line([(center, center - crosshair_size), (center, center + crosshair_size)], 
                         fill="red", width=2)
                draw.ellipse([center-2, center-2, center+2, center+2], fill="red")
                
                self.magnified_photo = ImageTk.PhotoImage(magnified)
                
                self.canvas.delete("magnifier")
                
                mag_x = event.x + 20
                mag_y = event.y + 20
                
                if mag_x + mag_size > self.canvas.winfo_width():
                    mag_x = event.x - mag_size - 20
                if mag_y + mag_size > self.canvas.winfo_height():
                    mag_y = event.y - mag_size - 20
                    
                self.canvas.create_rectangle(mag_x-2, mag_y-2, mag_x+mag_size+2, mag_y+mag_size+2,
                                            fill="white", outline="black", width=2, tags="magnifier")
                self.canvas.create_image(mag_x, mag_y, image=self.magnified_photo, 
                                        anchor=tk.NW, tags="magnifier")
                
    def pick_color(self, event):
        if not self.image:
            return
            
        img_item = self.canvas.find_withtag("image")
        if not img_item:
            return
            
        bbox = self.canvas.bbox(img_item[0])
        if not bbox:
            return
            
        x1, y1, x2, y2 = bbox
        
        if x1 <= event.x <= x2 and y1 <= event.y <= y2:
            img_x = event.x - x1
            img_y = event.y - y1
            
            if 0 <= img_x < self.image.width and 0 <= img_y < self.image.height:
                rgb = self.image.getpixel((img_x, img_y))
                
                if isinstance(rgb, int):
                    rgb = (rgb, rgb, rgb)
                elif len(rgb) == 4:
                    rgb = rgb[:3]
                    
                hex_color = '#{:02x}{:02x}{:02x}'.format(rgb[0], rgb[1], rgb[2])
                
                self.color_label.config(text=f"Renk Kodu: {hex_color}")
                self.color_display.config(bg=hex_color)
                self.rgb_label.config(text=f"RGB: {rgb}")
                
                pyperclip.copy(hex_color)
                
                self.root.title(f"Renk Seçici - {hex_color} kopyalandı!")
                self.root.after(2000, lambda: self.root.title("Renk Seçici"))

if __name__ == "__main__":
    root = tk.Tk()
    app = ColorPickerApp(root)
    root.mainloop()