import matplotlib.pyplot as plt
import pygame
import io
from matplotlib.backends.backend_agg import FigureCanvasAgg as FigureCanvas

def render_plot_to_surface(flow_data, volume_data):

    # display a plot on the screen for the doctor to interact with
    # i think this is not working btw
    fig, ax = plt.subplots()
    ax.plot(volume_data, flow_data)
    ax.set_title("Fluss-Volumen-Diagramm")
    ax.set_xlabel("Volumen (L)")
    ax.set_ylabel("Fluss (L/s)")

    canvas = FigureCanvas(fig)
    buf = io.BytesIO()
    canvas.print_png(buf)
    buf.seek(0)

    plot_image = pygame.image.load(buf, 'plot.png')
    surface = pygame.transform.scale(plot_image, (600, 400))
    plt.close(fig)
    return surface
