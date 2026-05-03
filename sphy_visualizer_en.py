import py5
import pandas as pd
import hashlib
import numpy as np

# Global Configuration & State
df = None
current_frame = 0
truth_radius = 150
particles = []

# Interaction Variables
zoom = 1.0
offset_x = 0
offset_y = 0
rotation = 0

def generate_hash(data_string):
    return hashlib.sha256(data_string.encode()).hexdigest()

def settings():
    # Define a dimensão inicial. P2D é necessário para performance gráfica.
    py5.size(800, 800, py5.P2D)

def setup():
    global df, offset_x, offset_y
    # O comando window_resizable DEVE ficar no setup
    py5.window_resizable(True)
    py5.window_title("SPHY Visualizer - Deterministic Truth")
    py5.color_mode(py5.HSB, 360, 100, 100, 100)
    
    # Inicializa o centro com base na janela atual
    offset_x = py5.width / 2
    offset_y = py5.height / 2
    
    try:
        df = pd.read_parquet("consciencia_determinista.parquet")
        print("Dataset loaded. Initializing validation...")
    except Exception as e:
        print(f"Error loading dataset: {e}")
        py5.exit_sketch()

def draw():
    global current_frame, particles, zoom, offset_x, offset_y, rotation
    
    # Rastro de luz (Persistence of Truth)
    py5.background(0, 0, 5, 20)
    
    if current_frame >= len(df):
        current_frame = 0 
        
    # 1. CRYPTOGRAPHIC VALIDATION
    row = df.iloc[current_frame]
    noise_val = row['noise_offset']
    recorded_signature = row['signature']
    
    check_string = f"frame:{current_frame}|offset:{noise_val:.10f}"
    calculated_signature = generate_hash(check_string)
    is_valid = (calculated_signature == recorded_signature)
    
    # 2. TRANSFORMATION MATRIX (Responsiva ao tamanho da janela)
    py5.push_matrix()
    # Centraliza o sistema de coordenadas dinamicamente
    py5.translate(offset_x, offset_y)
    py5.scale(zoom)
    py5.rotate(rotation)
    
    # 3. RENDER TRUTH
    py5.no_fill()
    py5.stroke_weight(2 / zoom)
    pulse = py5.sin(py5.frame_count * 0.02) * 10
    
    if is_valid:
        py5.stroke(200, 80, 100, 80) # Cyan
    else:
        py5.stroke(0, 100, 100, 100) # Red (Corruption Detected)
        
    py5.circle(0, 0, (truth_radius + pulse) * 2)
    
    # 4. RENDER NEGATION WAVE
    py5.begin_shape()
    py5.stroke(0, 90, 100, 60)
    for i in range(0, 361, 5):
        angle = py5.radians(i)
        n = py5.noise(py5.cos(angle) + 1, py5.sin(angle) + 1, noise_val)
        distortion = py5.remap(n, 0, 1, 100, 300)
        
        x = py5.cos(angle) * distortion
        y = py5.sin(angle) * distortion
        py5.vertex(x, y)
        
        # Friction Particles
        d = py5.dist(x, y, 0, 0)
        if d < truth_radius + 20:
            for _ in range(1):
                particles.append(FrictionParticle(x, y))
    py5.end_shape(py5.CLOSE)
    
    update_particles()
    py5.pop_matrix()
    
    # 5. FIXED UI (DASHBOARD) - Mantém a proporção nos cantos da janela
    render_ui(is_valid, calculated_signature)
    
    current_frame += 1

def render_ui(is_valid, h):
    py5.fill(0, 0, 100)
    py5.text_align(py5.LEFT)
    
    # Título proporcional à altura
    py5.text_size(18)
    py5.text("DETERMINISTIC TRUTH: THE FACT IS THE ONLY JUDGE", 30, 40)
    
    py5.text_size(11)
    status = "VALIDATED VIA SHA256" if is_valid else "DATA CORRUPTION DETECTED"
    py5.text(f"FRAME: {current_frame} / {len(df)}", 30, 65)
    py5.text(f"CURRENT HASH: {h}", 30, 80)
    py5.text(f"SYSTEM STATUS: {status}", 30, 95)
    
    # Help Text no canto inferior direito
    py5.text_align(py5.RIGHT)
    py5.text("MOUSE L: PAN | MOUSE R: ROTATE | WHEEL: ZOOM", py5.width - 30, py5.height - 30)

def mouse_dragged():
    global offset_x, offset_y, rotation
    if py5.mouse_button == py5.LEFT:
        offset_x += py5.mouse_x - py5.pmouse_x
        offset_y += py5.mouse_y - py5.pmouse_y
    elif py5.mouse_button == py5.RIGHT:
        rotation += (py5.mouse_x - py5.pmouse_x) * 0.01

def mouse_wheel(event):
    global zoom
    zoom -= event.get_count() * 0.05
    zoom = max(0.1, min(zoom, 10.0))

def update_particles():
    global particles
    for p in particles[:]:
        p.move()
        p.display()
        if p.lifespan <= 0:
            particles.remove(p)

class FrictionParticle:
    def __init__(self, x, y):
        self.x, self.y = x, y
        self.vx, self.vy = py5.random(-1, 1), py5.random(-1, 1)
        self.lifespan = 80
        self.c = py5.random(10, 50)

    def move(self):
        self.x += self.vx
        self.y += self.vy
        self.lifespan -= 3

    def display(self):
        py5.no_stroke()
        py5.fill(self.c, 90, 100, self.lifespan)
        py5.circle(self.x, self.y, 2 / zoom)

if __name__ == "__main__":
    py5.run_sketch()
