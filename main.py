import pygame
from pygame.locals import *
from OpenGL.GL import *
from OpenGL.GLU import *
import math, random, time

# -------------------------------
# Inicialização do Pygame e OpenGL
# -------------------------------
pygame.init()
largura, altura = 1200, 800
pygame.display.set_mode((largura, altura), DOUBLEBUF | OPENGL)
pygame.display.set_caption("Sistema Solar 3D - Phong Shading")

# -------------------------------
# Configuração da câmera e projeção
# -------------------------------
glMatrixMode(GL_PROJECTION)
gluPerspective(45, largura / altura, 0.1, 1000.0)
glMatrixMode(GL_MODELVIEW)

# -------------------------------
# Iluminação e materiais (Phong)
# -------------------------------
glEnable(GL_LIGHTING)
glEnable(GL_LIGHT0)
glEnable(GL_COLOR_MATERIAL)
glEnable(GL_DEPTH_TEST)
glShadeModel(GL_SMOOTH)
glEnable(GL_NORMALIZE)

# Parâmetros da luz (Sol)
light_position = [0.0, 0.0, 0.0, 1.0]
light_diffuse = [1.0, 1.0, 1.0, 1.0]
light_specular = [1.0, 1.0, 1.0, 1.0]
light_ambient = [0.1, 0.1, 0.1, 1.0]

glLightfv(GL_LIGHT0, GL_POSITION, light_position)
glLightfv(GL_LIGHT0, GL_DIFFUSE, light_diffuse)
glLightfv(GL_LIGHT0, GL_SPECULAR, light_specular)
glLightfv(GL_LIGHT0, GL_AMBIENT, light_ambient)

# Material padrão (Phong)
glMaterialfv(GL_FRONT_AND_BACK, GL_SPECULAR, [1.0, 1.0, 1.0, 1.0])
glMateriali(GL_FRONT_AND_BACK, GL_SHININESS, 64)

# -------------------------------
# Controle da câmera
# -------------------------------
anguloX, anguloY = 20, 0
zoom = -60
mouse_x, mouse_y = 0, 0
arrastando = False

# -------------------------------
# Funções de desenho
# -------------------------------
def esfera(raio, cor):
    glColor3fv(cor)
    quad = gluNewQuadric()
    gluQuadricNormals(quad, GLU_SMOOTH)
    gluSphere(quad, raio, 64, 64)
    gluDeleteQuadric(quad)

def anel_saturno(raio_interno, raio_externo, cor):
    glDisable(GL_LIGHTING)
    glColor3fv(cor)
    glBegin(GL_QUAD_STRIP)
    for i in range(361):
        ang = math.radians(i)
        glVertex3f(math.cos(ang) * raio_interno, 0, math.sin(ang) * raio_interno)
        glVertex3f(math.cos(ang) * raio_externo, 0, math.sin(ang) * raio_externo)
    glEnd()
    glEnable(GL_LIGHTING)

def orbita(distancia):
    glDisable(GL_LIGHTING)
    glColor3f(0.4, 0.4, 0.4)
    glBegin(GL_LINE_LOOP)
    for i in range(360):
        ang = math.radians(i)
        glVertex3f(math.cos(ang) * distancia, 0, math.sin(ang) * distancia)
    glEnd()
    glEnable(GL_LIGHTING)

def fundo_estrelado():
    glDisable(GL_LIGHTING)
    glBegin(GL_POINTS)
    glColor3f(1, 1, 1)
    for _ in range(400):
        x = random.uniform(-400, 400)
        y = random.uniform(-400, 400)
        z = random.uniform(-400, 400)
        glVertex3f(x, y, z)
    glEnd()
    glEnable(GL_LIGHTING)

# -------------------------------
# Dados dos planetas
# -------------------------------
planetas = [
    (3, 0.4, (0.7, 0.6, 0.5)),   # Mercúrio
    (5, 0.7, (1.0, 0.8, 0.4)),   # Vênus
    (7, 0.75, (0.2, 0.6, 1.0)),  # Terra
    (9, 0.6, (0.9, 0.3, 0.1)),   # Marte
    (12, 1.5, (1.0, 0.8, 0.6)),  # Júpiter
    (16, 1.3, (0.9, 0.8, 0.5)),  # Saturno
    (20, 1.0, (0.4, 0.8, 1.0)),  # Urano
    (24, 0.95, (0.3, 0.4, 1.0))  # Netuno
]

# -------------------------------
# Loop principal
# -------------------------------
def main():
    global anguloX, anguloY, zoom, arrastando, mouse_x, mouse_y
    clock = pygame.time.Clock()
    inicio = time.time()

    while True:
        for e in pygame.event.get():
            if e.type == QUIT:
                pygame.quit()
                return
            elif e.type == MOUSEBUTTONDOWN:
                if e.button == 1:
                    arrastando = True
                    mouse_x, mouse_y = e.pos
                elif e.button == 4:
                    zoom += 2
                elif e.button == 5:
                    zoom -= 2
            elif e.type == MOUSEBUTTONUP and e.button == 1:
                arrastando = False
            elif e.type == MOUSEMOTION and arrastando:
                dx, dy = e.pos[0] - mouse_x, e.pos[1] - mouse_y
                mouse_x, mouse_y = e.pos
                anguloY += dx * 0.3
                anguloX += dy * 0.3

        # -------------------------------
        # Renderização
        # -------------------------------
        glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
        glLoadIdentity()

        glTranslatef(0, 0, zoom)
        glRotatef(anguloX, 1, 0, 0)
        glRotatef(anguloY, 0, 1, 0)

        # Fundo de estrelas
        fundo_estrelado()

        tempo = (time.time() - inicio)

        # Sol (fonte de luz)
        glPushMatrix()
        glDisable(GL_LIGHTING)
        glColor3f(1.0, 0.9, 0.1)
        esfera(2, (1.0, 0.9, 0.1))
        glEnable(GL_LIGHTING)
        glLightfv(GL_LIGHT0, GL_POSITION, [0, 0, 0, 1])
        glPopMatrix()

        # Planetas
        for i, (dist, raio, cor) in enumerate(planetas):
            orbita(dist)
            ang = tempo * (0.3 / (i + 1))
            x = math.cos(ang) * dist
            z = math.sin(ang) * dist
            y = 0

            glPushMatrix()
            glTranslatef(x, y, z)
            esfera(raio, cor)

            # Anel de Saturno
            if i == 5:
                glRotatef(90, 1, 0, 0)
                anel_saturno(1.8, 2.5, (0.9, 0.8, 0.6))

            glPopMatrix()

        pygame.display.flip()
        clock.tick(60)

# -------------------------------
# Execução
# -------------------------------
if __name__ == "__main__":
    from OpenGL.GLUT import glutInit
    glutInit()
    main()
