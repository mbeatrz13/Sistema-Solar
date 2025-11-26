import pygame
from pygame.locals import *
from OpenGL.GL import *
from OpenGL.GLU import *
import math, random, time
import sys

# função textura
def carrega_textura(caminho_arquivo):
    try:
        imagem = pygame.image.load(caminho_arquivo)
    except pygame.error as e:
        print(f"Erro ao carregar textura {caminho_arquivo}: {e}")
        return None

    imagem = pygame.transform.flip(imagem, False, True) 
    
    dados_imagem = pygame.image.tostring(imagem, "RGBA", True)
    largura, altura = imagem.get_size()

    id_textura = glGenTextures(1)
    glBindTexture(GL_TEXTURE_2D, id_textura)

    glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER, GL_LINEAR)
    glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MAG_FILTER, GL_LINEAR)
    glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_WRAP_S, GL_CLAMP_TO_EDGE)
    glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_WRAP_T, GL_CLAMP_TO_EDGE)

    glTexImage2D(GL_TEXTURE_2D, 0, GL_RGBA, largura, altura, 0, GL_RGBA, GL_UNSIGNED_BYTE, dados_imagem)
    
    glBindTexture(GL_TEXTURE_2D, 0)

    return id_textura

# inicialização do pygame e opengl

pygame.init()
largura, altura = 1200, 800
pygame.display.set_mode((largura, altura), DOUBLEBUF | OPENGL)
pygame.display.set_caption("Sistema Solar 3D")

# configuração da câmera e projeção

glMatrixMode(GL_PROJECTION)
gluPerspective(45, largura / altura, 0.1, 2000.0)
glMatrixMode(GL_MODELVIEW)

# GL gerais

glEnable(GL_DEPTH_TEST)
glShadeModel(GL_SMOOTH)
glEnable(GL_NORMALIZE)
glEnable(GL_COLOR_MATERIAL)
glEnable(GL_TEXTURE_2D) 

# iluminação (sol)

glEnable(GL_LIGHTING)
glEnable(GL_LIGHT0)

glLightfv(GL_LIGHT0, GL_DIFFUSE, [1.0, 1.0, 1.0, 1.0])
glLightfv(GL_LIGHT0, GL_SPECULAR, [1.0, 1.0, 1.0, 1.0])
glLightfv(GL_LIGHT0, GL_AMBIENT, [0.03, 0.03, 0.03, 1.0])

glMaterialfv(GL_FRONT_AND_BACK, GL_SPECULAR, [1.0, 1.0, 1.0, 1.0])
glMateriali(GL_FRONT_AND_BACK, GL_SHININESS, 64)

# quadric (reutilizável)
quadric = gluNewQuadric()
gluQuadricNormals(quadric, GLU_SMOOTH)
gluQuadricTexture(quadric, GL_TRUE) 

# texturas

texturas_planetas = {
    "Sol": carrega_textura("texturas/sun.jpg"),
    "Mercurio": carrega_textura("texturas/mercury.jpg"),
    "Venus": carrega_textura("texturas/venus.jpg"),
    "Terra": carrega_textura("texturas/earth.jpg"),
    "Marte": carrega_textura("texturas/mars.jpg"),
    "Jupiter": carrega_textura("texturas/jupiter.jpg"),
    "Saturno": carrega_textura("texturas/saturn.jpg"),
    "Urano": carrega_textura("texturas/uranus.jpg"),
    "Netuno": carrega_textura("texturas/neptune.jpg"),
    "Lua": carrega_textura("texturas/moon.jpg"),
    "AnelSaturno": carrega_textura("texturas/saturn_ring.png")
}

# estrelas (geradas uma vez)
NUM_ESTRELAS = 400
MAX_DIST_ESTRELAS = 600
estrelas = [
    (random.uniform(-MAX_DIST_ESTRELAS, MAX_DIST_ESTRELAS),
     random.uniform(-MAX_DIST_ESTRELAS, MAX_DIST_ESTRELAS),
     random.uniform(-MAX_DIST_ESTRELAS, MAX_DIST_ESTRELAS))
    for _ in range(NUM_ESTRELAS)
]
# controle da câmera
anguloX, anguloY = 20.0, 0.0
zoom = -120.0
mouse_x, mouse_y = 0, 0
arrastando = False

# funções de desenho otimizadas

def esfera(raio, cor, rotacao_eixo=0.0, rotacao_vel=0.0, id_textura=None):
    """
    Desenha esfera usando quadric reutilizável.
    """
    
    if id_textura:
        glColor3f(1.0, 1.0, 1.0)
        glEnable(GL_TEXTURE_2D)
        glBindTexture(GL_TEXTURE_2D, id_textura)
    else:
        glDisable(GL_TEXTURE_2D)
        glColor3fv(cor)

    glPushMatrix()
    if rotacao_eixo != 0.0:
        glRotatef(rotacao_eixo, 0, 1, 0)
    
    glRotatef(-90, 1, 0, 0) 
        
    gluSphere(quadric, raio, 48, 48)
    glPopMatrix()
    
    if id_textura:
        glBindTexture(GL_TEXTURE_2D, 0)
        glDisable(GL_TEXTURE_2D)

def anel_saturno(raio_interno, raio_externo, cor, passos=360, id_textura=None):
    """Desenha o anel de Saturno."""
    glDisable(GL_LIGHTING)
    
    if id_textura:
        glColor3f(1.0, 1.0, 1.0)
        glEnable(GL_TEXTURE_2D)
        glEnable(GL_BLEND)
        glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)
        glBindTexture(GL_TEXTURE_2D, id_textura)
    else:
        glDisable(GL_TEXTURE_2D)
        glDisable(GL_BLEND)
        glColor3fv(cor)

    glBegin(GL_QUAD_STRIP)
    for i in range(passos + 1):
        ang = math.radians(i)
        
        x_in = math.cos(ang) * raio_interno
        z_in = math.sin(ang) * raio_interno
        x_out = math.cos(ang) * raio_externo
        z_out = math.sin(ang) * raio_externo
        
        if id_textura:

            glTexCoord2f(i / passos, 0.0) 
        glVertex3f(x_in, 0.0, z_in)
        
        if id_textura:
            glTexCoord2f(i / passos, 1.0)
        glVertex3f(x_out, 0.0, z_out)
    glEnd()

    if id_textura:
        glDisable(GL_BLEND)
        glBindTexture(GL_TEXTURE_2D, 0)

    glEnable(GL_LIGHTING)

    glDisable(GL_TEXTURE_2D)


def orbita(distancia, passos=360):
    glDisable(GL_LIGHTING)
    glBegin(GL_LINE_LOOP)
    glColor3f(0.45, 0.45, 0.45)
    for i in range(passos):
        ang = math.radians(i)
        glVertex3f(math.cos(ang) * distancia, 0, math.sin(ang) * distancia)
    glEnd()
    glEnable(GL_LIGHTING)

def fundo_estrelado():
    glDisable(GL_LIGHTING)
    glPointSize(1.5)
    glBegin(GL_POINTS)
    glColor3f(1.0, 1.0, 1.0)
    for (x, y, z) in estrelas:
        glVertex3f(x, y, z)
    glEnd()
    glEnable(GL_LIGHTING)


# dados dos planetas 

planetas = [
    {"nome": "Mercurio", "dist": 10.0, "raio": 0.9, "cor": (0.7, 0.6, 0.5), "rot_vel": 0.02, "text_key": "Mercurio"},
    {"nome": "Venus",   "dist": 16.0, "raio": 1.4, "cor": (1.0, 0.8, 0.4), "rot_vel": 0.01, "text_key": "Venus"},
    {"nome": "Terra",   "dist": 22.0, "raio": 1.6, "cor": (0.2, 0.6, 1.0), "rot_vel": 0.2, "text_key": "Terra"},
    {"nome": "Marte",   "dist": 28.0, "raio": 1.1, "cor": (0.9, 0.35, 0.15), "rot_vel": 0.15, "text_key": "Marte"},
    {"nome": "Jupiter", "dist": 36.0, "raio": 3.2, "cor": (1.0, 0.85, 0.6), "rot_vel": 0.5, "text_key": "Jupiter"},
    {"nome": "Saturno", "dist": 46.0, "raio": 2.0, "cor": (0.9, 0.8, 0.5), "rot_vel": 0.45, "text_key": "Saturno"}, 
    {"nome": "Urano",   "dist": 56.0, "raio": 2.0, "cor": (0.4, 0.8, 1.0), "rot_vel": 0.12, "text_key": "Urano"},
    {"nome": "Netuno",  "dist": 66.0, "raio": 1.9, "cor": (0.3, 0.45, 1.0), "rot_vel": 0.1, "text_key": "Netuno"}
]


# dados da lua (apenas para a terra)
lua_dist = 3.0      
lua_raio = 0.5      
lua_cor = (0.85, 0.85, 0.85)
lua_vel = 2.0        


# parâmetros gerais de animação

inicio = time.time()
clock = pygame.time.Clock()


# loop principal
def main():
    global anguloX, anguloY, zoom, arrastando, mouse_x, mouse_y, inicio

    running = True
    while running:
        dt = clock.tick(60) / 1000.0  # segundos desde o último frame
        for e in pygame.event.get():
            if e.type == QUIT:
                running = False
            elif e.type == KEYDOWN:
                if e.key == K_ESCAPE:
                    running = False
            elif e.type == MOUSEBUTTONDOWN:
                if e.button == 1:
                    arrastando = True
                    mouse_x, mouse_y = e.pos
                elif e.button == 4:  # scroll up
                    zoom += 5.0
                elif e.button == 5:  # scroll down
                    zoom -= 5.0
            elif e.type == MOUSEBUTTONUP and e.button == 1:
                arrastando = False
            elif e.type == MOUSEMOTION and arrastando:
                dx, dy = e.pos[0] - mouse_x, e.pos[1] - mouse_y
                mouse_x, mouse_y = e.pos
                anguloY += dx * 0.3
                anguloX += dy * 0.3
                anguloX = max(-89.9, min(89.9, anguloX))

        glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)

        glLoadIdentity()
        glTranslatef(0.0, 0.0, zoom)
        glRotatef(anguloX, 1.0, 0.0, 0.0)
        glRotatef(anguloY, 0.0, 1.0, 0.0)

        glLightfv(GL_LIGHT0, GL_POSITION, [0.0, 0.0, 0.0, 1.0])

        fundo_estrelado()

        tempo = time.time() - inicio

        
        # Sol emissivo (brilha)
       
        glPushMatrix()
        glMaterialfv(GL_FRONT_AND_BACK, GL_EMISSION, [1.0, 0.8, 0.1, 1.0])
        glMaterialfv(GL_FRONT_AND_BACK, GL_SPECULAR, [1.0, 1.0, 1.0, 1.0])
        
        id_sol = texturas_planetas.get("Sol")
        esfera(6.0, (1.0, 0.9, 0.1), id_textura=id_sol) 

        glMaterialfv(GL_FRONT_AND_BACK, GL_EMISSION, [0.0, 0.0, 0.0, 1.0])
        glPopMatrix()

       
        # Planetas e suas órbitas
    
        for i, p in enumerate(planetas):
            dist = p["dist"]
            raio = p["raio"]
            cor = p["cor"]
            rot_vel = p.get("rot_vel", 0.0)
            text_key = p.get("text_key")

            orbita(dist)

            ang_orbita = tempo * (0.4 / (i + 1)) 
            x = math.cos(ang_orbita) * dist
            z = math.sin(ang_orbita) * dist

            glPushMatrix()
            glTranslatef(x, 0.0, z)

            ang_rot = (tempo * 360.0 * rot_vel) % 360.0
            
            id_textura_planeta = texturas_planetas.get(text_key)
            esfera(raio, cor, rotacao_eixo=ang_rot, id_textura=id_textura_planeta)

            # se for Terra (índice 2), desenha lua
            if i == 2:
                glPushMatrix()
                glRotatef(90, 1, 0, 0)
                orbita(lua_dist)
                glPopMatrix()

                ang_lua = tempo * lua_vel
                lx = math.cos(ang_lua) * lua_dist
                lz = math.sin(ang_lua) * lua_dist

                glPushMatrix()
                glTranslatef(lx, 0.0, lz)
                
                id_lua = texturas_planetas.get("Lua")
                esfera(lua_raio, lua_cor, rotacao_eixo=(tempo * 100.0) % 360.0, id_textura=id_lua)
                glPopMatrix()

            # se for Saturno (índice 5), desenha anel
            if i == 5:
                glPushMatrix()
                glRotatef(20, 0, 0, 1)
                
                id_anel = texturas_planetas.get("AnelSaturno")
                # Os raios interno e externo do anel são agora calculados com base no novo raio de Saturno
                anel_saturno(raio * 1.3, raio * 2.2, (0.88, 0.78, 0.60), id_textura=id_anel) 
                glPopMatrix()

            glPopMatrix()

        pygame.display.flip()

    gluDeleteQuadric(quadric)
    for id_t in texturas_planetas.values():
        if id_t:
            glDeleteTextures(1, id_t)
            
    pygame.quit()
    sys.exit()


if __name__ == "__main__":
    main()