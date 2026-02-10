import pygame
import sys
import time

# Inicialização
pygame.init()
pygame.joystick.init()

if pygame.joystick.get_count() == 0:
    print("Nenhum controle encontrado")
    sys.exit(1)

js = pygame.joystick.Joystick(0)
js.init()

print("Controle conectado:", js.get_name())

# Estado do programa
printing_enabled = False
running = True

print("\nSTART = iniciar print | SELECT = parar print | XBOX = sair\n")

while running:
    pygame.event.pump()

    # ---- BOTÕES ----
    for i in range(js.get_numbuttons()):
        if js.get_button(i):

            # START 
            if i == 7:
                printing_enabled = True
                print("\n[PRINT ATIVADO]\n")
                time.sleep(0.3)  # debounce simples

            # SELECT / BACK 
            elif i == 6:
                printing_enabled = False
                print("\n[PRINT DESATIVADO]\n")
                time.sleep(0.3)

            # XBOX / GUIDE 
            elif i == 8:
                print("\n[ENCERRANDO PROGRAMA]\n")
                running = False
                break

    # ---- BOTÕES ----
    if printing_enabled:
        for i in range(js.get_numbuttons()):
            value = js.get_button(i)

            # evita spam de valores próximos de zero
            if abs(value) == True:
                print(f"Botão {i}: {value}")
                time.sleep(0.5)

pygame.quit()
sys.exit(0)
