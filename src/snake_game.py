import pygame
import random
from pathlib import Path

pygame.init()

PASTA = Path(__file__).resolve().parent.parent / "assets" / "Images"
pixel_quadrado = 34
borda = pixel_quadrado
largura, altura = 510, 510
largura_fundo, altura_fundo = 255, 255 
largura_tela, altura_tela = largura + 2 * borda, altura + 2 * borda

tela = pygame.display.set_mode((largura_tela, altura_tela))
pygame.display.set_caption("Jogo da Cobrinha")
clock = pygame.time.Clock()

velocidade_jogo = 6         
FPS = 60
pontos_por_maca = 5
maximo_macas = 5
fonte = pygame.font.SysFont("arial", 28, bold=True)


fundo = pygame.image.load(f"{PASTA}/Fundo.png").convert()
fundo = pygame.transform.scale(fundo, (largura_fundo, altura_fundo))

maca = pygame.image.load(f"{PASTA}/Maçã.png").convert_alpha()
maca = pygame.transform.scale(maca, (pixel_quadrado, pixel_quadrado))


def carregar(nome):
    imagem = pygame.image.load(f"{PASTA}/{nome}").convert_alpha()
    return pygame.transform.scale(imagem, (pixel_quadrado, pixel_quadrado))


cabecas = {
    (1, 0): carregar("1.png"),   # direita
    (0, 1): carregar("2.png"),   # baixo
    (-1, 0): carregar("3.png"),  # esquerda
    (0, -1): carregar("4.png"),  # cima
}
corpo_img = carregar("Corpo.png")


parede = pygame.image.load(f"{PASTA}/Parede.png").convert_alpha()
parede = pygame.transform.scale(parede, (borda, borda))

muro = pygame.Surface((largura_tela, altura_tela))
for px in range(0, largura_tela, borda):
    for py in range(0, altura_tela, borda):
        muro.blit(parede, (px, py))


direcoes = {
    pygame.K_UP: (0, -pixel_quadrado),
    pygame.K_DOWN: (0, pixel_quadrado),
    pygame.K_LEFT: (-pixel_quadrado, 0),
    pygame.K_RIGHT: (pixel_quadrado, 0),
    pygame.K_w: (0, -pixel_quadrado),
    pygame.K_s: (0, pixel_quadrado),
    pygame.K_a: (-pixel_quadrado, 0),
    pygame.K_d: (pixel_quadrado, 0),
}


def completar_comidas(pixels, comidas, tamanho):
    quantidade = min(1 + (tamanho - 1) // pontos_por_maca, maximo_macas)
    livres = [(cx, cy)
              for cx in range(0, largura, pixel_quadrado)
              for cy in range(0, altura, pixel_quadrado)
              if (cx, cy) not in pixels and (cx, cy) not in comidas]
    while len(comidas) < quantidade and livres:
        comidas.append(livres.pop(random.randrange(len(livres))))


def desenhar_comida(comidas):
    for cx, cy in comidas:
        tela.blit(maca, (cx + borda, cy + borda))


def desenhar_cobra(anteriores, pixels, progresso, direcao):

    posicoes = [(round(ax + (px - ax) * progresso) + borda,
                 round(ay + (py - ay) * progresso) + borda)
                for (ax, ay), (px, py) in zip(anteriores, pixels)]
    for posicao in posicoes[:-1]:
        tela.blit(corpo_img, posicao)
    tela.blit(cabecas.get(direcao, cabecas[(1, 0)]), posicoes[-1])


def escrever(texto, centro):
    sombra = fonte.render(texto, True, (0, 0, 0))
    frente = fonte.render(texto, True, (255, 255, 255))
    tela.blit(sombra, sombra.get_rect(center=(centro[0] + 2, centro[1] + 2)))
    tela.blit(frente, frente.get_rect(center=centro))


def novo_jogo():
    x = y = pixel_quadrado * 7
    pixels = [(x, y)]
    comidas = []
    completar_comidas(pixels, comidas, 1)
    return x, y, 0, 0, 1, pixels, comidas


x, y, velocidade_x, velocidade_y, tamanho_cobra, pixels, comidas = novo_jogo()
anteriores = pixels[:]
fila = []                       
acumulado = 0
intervalo = 1000 / velocidade_jogo
fim_de_jogo = False
venceu = False


running = True
while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        elif event.type == pygame.KEYDOWN:
            if fim_de_jogo and event.key in (pygame.K_SPACE, pygame.K_r):
                x, y, velocidade_x, velocidade_y, tamanho_cobra, pixels, comidas = novo_jogo()
                anteriores = pixels[:]
                fila = []
                acumulado = 0
                fim_de_jogo = venceu = False
            elif not fim_de_jogo and event.key in direcoes and len(fila) < 2:
                nova = direcoes[event.key]
                atual = fila[-1] if fila else (velocidade_x, velocidade_y)
                if tamanho_cobra == 1 or nova != (-atual[0], -atual[1]):
                    fila.append(nova)


    tempo = clock.tick(FPS)
    if not fim_de_jogo:
        acumulado += min(tempo, intervalo)

    if not fim_de_jogo and acumulado >= intervalo:
        acumulado -= intervalo
        if fila:
            velocidade_x, velocidade_y = fila.pop(0)

        if velocidade_x or velocidade_y:
            x += velocidade_x
            y += velocidade_y
            comeu = (x, y) in comidas
            corpo = pixels if comeu else pixels[1:]

            if not (0 <= x < largura and 0 <= y < altura) or (x, y) in corpo:
                fim_de_jogo = True
                anteriores = pixels[:]
            else:
                anteriores = [pixels[0]] + pixels if comeu else pixels
                pixels = corpo + [(x, y)]
                if comeu:
                    tamanho_cobra += 1
                    comidas.remove((x, y))
                    completar_comidas(pixels, comidas, tamanho_cobra)
                    if not comidas:
                        fim_de_jogo = venceu = True


    tela.blit(muro, (0, 0))
    for posicao in ((0, 0), (0, altura_fundo), (largura_fundo, 0), (largura_fundo, altura_fundo)):
        tela.blit(fundo, (posicao[0] + borda, posicao[1] + borda))

    desenhar_comida(comidas)
    progresso = 1 if fim_de_jogo else acumulado / intervalo
    desenhar_cobra(anteriores, pixels, progresso,
                   (velocidade_x // pixel_quadrado, velocidade_y // pixel_quadrado))
    escrever(f"Pontos: {tamanho_cobra - 1}", (largura_tela // 2, borda // 2))

    if fim_de_jogo:
        escrever("Você venceu!" if venceu else "Fim de jogo!", (largura_tela // 2, altura_tela // 2 - 20))
        escrever("Espaço ou R para reiniciar", (largura_tela // 2, altura_tela // 2 + 20))

    pygame.display.update()

pygame.quit()
