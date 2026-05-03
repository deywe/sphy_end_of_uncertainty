import py5
import pandas as pd
import hashlib
import numpy as np

# Configurações Globais
df = None
current_frame = 0
truth_radius = 150
particles = []

def gerar_hash(data_string):
    return hashlib.sha256(data_string.encode()).hexdigest()

def setup():
    global df
    py5.size(800, 800)
    py5.color_mode(py5.HSB, 360, 100, 100, 100)
    
    # Carregando o dataset assinado
    try:
        df = pd.read_parquet("consciencia_determinista.parquet")
        print("Dataset carregado e pronto para validação.")
    except Exception as e:
        print(f"Erro ao carregar dataset: {e}")
        py5.exit_sketch()

def draw():
    global current_frame, particles
    py5.background(0, 0, 5, 20)
    
    if current_frame >= len(df):
        current_frame = 0 # Reinicia o looping da verdade
        
    # 1. VALIDAÇÃO DETERMINÍSTICA (O Crivo do SHA256)
    row = df.iloc[current_frame]
    noise_val = row['noise_offset']
    signature_gravada = row['signature']
    
    # Recalculamos o hash para validar a integridade
    check_string = f"frame:{current_frame}|offset:{noise_val:.10f}"
    signature_calculada = gerar_hash(check_string)
    
    validado = (signature_calculada == signature_gravada)
    
    center_x, center_y = py5.width / 2, py5.height / 2
    
    # 2. Renderização da Consciência
    py5.no_fill()
    py5.stroke_weight(2)
    pulse = py5.sin(py5.frame_count * 0.02) * 10
    
    if validado:
        py5.stroke(200, 80, 100, 80) # Azul (Verdade)
    else:
        py5.stroke(0, 100, 100, 100) # Vermelho Alerta (Fraude detectada)
        
    py5.circle(center_x, center_y, (truth_radius + pulse) * 2)
    
    # 3. Renderização da Onda de Negação em Atrito
    py5.begin_shape()
    py5.stroke(0, 90, 100, 60)
    for i in range(0, 361, 10):
        angle = py5.radians(i)
        n = py5.noise(py5.cos(angle) + 1, py5.sin(angle) + 1, noise_val)
        distortion = py5.remap(n, 0, 1, 100, 300)
        
        x = center_x + py5.cos(angle) * distortion
        y = center_y + py5.sin(angle) * distortion
        py5.vertex(x, y)
        
        dist_to_center = py5.dist(x, y, center_x, center_y)
        if dist_to_center < truth_radius + 20:
            for _ in range(2):
                particles.append(AtritoParticle(x, y))
    py5.end_shape(py5.CLOSE)
    
    # 4. Interface de Mensagem
    render_ui(validado, signature_calculada)
    
    update_particles()
    current_frame += 1

def render_ui(is_valid, h):
    py5.fill(0, 0, 100)
    py5.text_align(py5.CENTER)
    py5.text_size(16)
    py5.text("VERDADE DETERMINÍSTICA: O FATO É O ÚNICO JUIZ", py5.width/2, 40)
    
    py5.text_size(10)
    status = "VALIDADO VIA SHA256" if is_valid else "CORRUPÇÃO DETECTADA"
    py5.text(f"FRAME: {current_frame} | HASH: {h}", py5.width/2, 60)
    py5.text(f"STATUS: {status}", py5.width/2, 75)

def update_particles():
    global particles
    for p in particles[:]:
        p.move()
        p.display()
        if p.lifespan <= 0:
            particles.remove(p)

class AtritoParticle:
    def __init__(self, x, y):
        self.x, self.y = x, y
        self.vx, self.vy = py5.random(-2, 2), py5.random(-2, 2)
        self.lifespan = 100
        self.c = py5.random(0, 40)

    def move(self):
        self.x += self.vx
        self.y += self.vy
        self.lifespan -= 4

    def display(self):
        py5.no_stroke()
        py5.fill(self.c, 90, 100, self.lifespan)
        py5.circle(self.x, self.y, 2)

if __name__ == "__main__":
    py5.run_sketch()
