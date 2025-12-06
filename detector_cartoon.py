import tkinter as tk
from tkinter import filedialog, messagebox
from PIL import Image, ImageTk
import requests
import time 
import os
from dotenv import load_dotenv

PROJECT_ID = "faf22c19-4875-4a0b-961d-edcbbc099653"
PUBLISHED_NAME = "Cartoon"
PREDICTION_ENDPOINT = "https://customvisionproyecto-prediction.cognitiveservices.azure.com/"
PREDICTION_KEY = os.environ.get("AZURE_PREDICTION_KEY")

MIN_PROBABILITY = 0.5  
# ==============================
# FUNCIÓN PARA CLASIFICAR (apartado)
# ==============================
def classify_image(image_path):
    
    url = (
        f"{PREDICTION_ENDPOINT}customvision/v3.0/Prediction/"
        f"{PROJECT_ID}/classify/iterations/{PUBLISHED_NAME}/image"
    )

    headers = {
        "Prediction-Key": PREDICTION_KEY,
        "Content-Type": "application/octet-stream"
    }

    try:
        with open(image_path, "rb") as f:
            image_data = f.read()
    except FileNotFoundError:
        messagebox.showerror("Error", f"No se encontró el archivo: {image_path}")
        return None
    except Exception as e:
        messagebox.showerror("Error de Archivo", str(e))
        return None
        
    
    max_retries = 3
    delay = 1
    
    for attempt in range(max_retries):
        try:
            response = requests.post(url, headers=headers, data=image_data)
            response.raise_for_status() 
            return response.json()

        except requests.exceptions.HTTPError as e:
            if attempt < max_retries - 1 and (response.status_code == 429 or response.status_code >= 500):
                messagebox.showwarning("Reintento", f"Error {response.status_code}. Reintentando en {delay}s...")
                time.sleep(delay)
                delay *= 2
                continue
            
            error_message = f"Error de la API (Código: {response.status_code}): {response.text}"
            messagebox.showerror("Error de Predicción", error_message)
            return None
        
        except requests.exceptions.RequestException as e:
            messagebox.showerror("Error de Red", f"Fallo en la conexión: {e}")
            return None

    messagebox.showerror("Error de Predicción", "Fallo después de múltiples reintentos.")
    return None
# ==============================
# MOSTRAR CLASIFICACIONES
# ==============================
def display_classifications(predictions):
    
    results_text.delete("1.0", tk.END)

    found_predictions = False
    
    for pred in predictions:
        prob = pred["probability"]
        
    
        if prob >= MIN_PROBABILITY:
            tag = pred.get("tagName", "Desconocido")
            label = f"{tag} ({prob*100:.1f}%)"
            results_text.insert(tk.END, f"Clasificación: {label}\n")
            found_predictions = True
            
    if not found_predictions:
        
        results_text.insert(tk.END, f"Ninguna clasificación alcanzó el umbral del {MIN_PROBABILITY*100:.0f}%.\n")

# ==============================
# ABRIR IMAGEN
# ==============================
def open_image():
    global selected_image, displayed_img

    file_path = filedialog.askopenfilename(
        filetypes=[("Images", "*.jpg *.png *.jpeg")]
    )

    if not file_path:
        return

    selected_image = file_path

    try:
        img = Image.open(file_path)
        img.thumbnail((400, 400))
        displayed_img = ImageTk.PhotoImage(img)

        image_label.config(image=displayed_img)
        image_label.image = displayed_img 
        results_text.delete("1.0", tk.END)
    except Exception as e:
        messagebox.showerror("Error de Imagen", f"No se pudo cargar la imagen: {e}")
# ==============================
# CLASIFICAR BOTÓN (Función principal)
# ==============================
def classify():
    if not selected_image:
        messagebox.showwarning("Aviso", "Selecciona una imagen primero")
        return

    result = classify_image(selected_image)
    if result is None:
        return

    predictions = result.get("predictions", [])
    
    if not predictions:
        results_text.delete("1.0", tk.END)
        results_text.insert(tk.END, "Respuesta vacía de la API. Verifica tu proyecto en Azure.\n")
        return

    # Mostrar las clasificaciones en el área de texto (rezo para que funcione)
    display_classifications(predictions)

    try:
        img = Image.open(selected_image)
        img.thumbnail((400, 400))
        final_img = ImageTk.PhotoImage(img)
        image_label.config(image=final_img)
        image_label.image = final_img 
    except Exception:
       
        pass
# ==============================
# INTERFAZ
# ==============================
root = tk.Tk()
root.title("Clasificador de Imágenes - Cartoon Network") # Título actualizado
root.geometry("600x700")
root.resizable(False, False)

selected_image = None
displayed_img = None

title = tk.Label(root, text="CLASIFICADOR DE IMÁGENES", font=("Arial", 16, "bold")) # Título actualizado
title.pack(pady=10)

image_label = tk.Label(root)
image_label.pack(pady=10)

open_btn = tk.Button(root, text="Seleccionar Imagen", command=open_image)
open_btn.pack(pady=5)

detect_btn = tk.Button(root, text="Clasificar Imagen", command=classify) 
detect_btn.pack(pady=10)

results_text = tk.Text(root, height=10, width=50)
results_text.pack(pady=10)

root.mainloop()