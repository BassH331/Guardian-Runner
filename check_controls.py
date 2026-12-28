import pygame as pg

pg.init()
pg.joystick.init()

print("connected controllers: ", pg.joystick.get_count())

for i in range(pg.joystick.get_count()):
    joy = pg.joystick.Joystick(i)
    joy.init()

    print("\nController: ", joy.get_name())
    print("\nButtons: ", joy.get_numbuttons())
    print("\nAxes: ", joy.get_numaxes())
    print("\nHats: ", joy.get_numhats())

    try:
        import pg._sdl2.controller as controller

        if controller.is_controller(i):
            pad = controller.Controller(i)
            print("SDL mapping: ", pad.get_mapping())
    except Exception as e:
        print("SDL mapping unavailable: ", e)

print("\nPress controller buttons or move sticks. ESC to exit.")

screen = pg.display.set_mode((500, 200))
running = True

while running:
    for event in pg.event.get():

        if event.type == pg.QUIT:
            running = False 

        elif event.type == pg.JOYBUTTONDOWN:
            print("BUTTON DOWN: ", event.button)

        elif event.type == pg.JOYBUTTONUP:
            print("BUTTON UP: ", event.button)

        elif event.type == pg.JOYAXISMOTION:
            print("AXIS : ", event.axis, "VALUE: ", round(event.value, 3))

        elif event.type == pg.JOYHATMOTION:
            print("HAT : ", event.hat, "VALUE: ", event.value)

        elif event.type == pg.KEYDOWN:
            if event.key == pg.K_ESCAPE:
                running = False

pg.quit()
