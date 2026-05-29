import numpy as np
import cv2
import matplotlib.pyplot as plt
import numpy.typing as npt


def create_grayscale_gradient(width: int, height: int, dropoff: str = "linear"):
    """
    Note that if width != height, the gradient will be rectangular.
    """
    X_vals = np.linspace(-1, 1, width)
    Y_vals = np.linspace(-1, 1, height)

    X, Y = np.meshgrid(X_vals, Y_vals)

    G = 1 - np.sqrt(X ** 2 + Y ** 2) / np.sqrt(2)

    if dropoff == "sqrt":
        G = np.sqrt(G)
    if dropoff == "quadratic":
        G = G ** 2

    return np.repeat(G[:, :, np.newaxis], 3, axis=2) # repeat x3 to create RGB

def create_color_gradient(width: int, height: int, color: npt.NDArray, dropoff: str = "quadratic", repeat: int = 1):
    """
    Note: the `repeat` parameter can be used to make a higher-resolution that
    still looks "blocky". i.e., each pixel in the `repeat X repeat` block will
    be the same color.
    """
    if not isinstance(color, np.ndarray):
        color = np.array(color)
    if color.shape != (3,):
        raise IndexError("Bad color shape", color.shape)
    
    grad = (create_grayscale_gradient(width, height, dropoff) * color).astype(np.uint8)
    return grad.repeat(repeat, axis=0).repeat(repeat, axis=1)


def verify_target_and_image(target: npt.NDArray, image: npt.NDArray):
    if target.ndim != 3:
        raise ValueError("target has too many dimensions:", target.ndim)
    if image.ndim != 3:
        raise ValueError("image has too many dimensions:", image.ndim)
    
    if target.shape[-1] != 3:
        raise ValueError("target last dimension is not RGB: channels:", target.shape[-1])
    if image.shape[-1] != 3:
        raise ValueError("image last dimension is not RGB: channels:", image.shape[-1])


def paste_image_center(target: npt.NDArray, image: npt.NDArray, pos_y: int, pos_x: int):
    verify_target_and_image(target, image)
    paste_image(
        target, image,
        pos_y = (pos_y - round(image.shape[0] / 2)),
        pos_x = (pos_x - round(image.shape[1] / 2))
    )

def paste_image(target: npt.NDArray, image: npt.NDArray, pos_y: int, pos_x: int):

    verify_target_and_image(target, image)

    target_height = target.shape[0]
    target_width = target.shape[1]

    image_height = image.shape[0]
    image_width = image.shape[1]

    #

    target_start_y = max(0, pos_y)
    target_stop_y = min(pos_y + image_height, target_height)

    target_start_x = max(0, pos_x)
    target_stop_x = min(pos_x + image_width, target_width)

    #

    image_start_y = max(-pos_y, 0)
    image_stop_y = min(image_height, target_height - pos_y)

    image_start_x = max(-pos_x, 0)
    image_stop_x = min(image_width, target_width - pos_x)

    #

    cv2.add(target[target_start_y:target_stop_y, target_start_x:target_stop_x, :],
            image[image_start_y:image_stop_y, image_start_x:image_stop_x, :],
            target[target_start_y:target_stop_y, target_start_x:target_stop_x, :])

def get_background_image():
    
    SIZE = (1200, 1920, 3)

    image = np.zeros(SIZE, dtype=np.uint8)

    image[:, :] = [10, 15, 25]

    # image = create_color_gradient(16, 16, [150, 30, 150], "quadratic", repeat=10)
    # purple = create_color_gradient(16, 16, [100, 20, 100], repeat=100)
    # image = create_color_gradient(5, 5, [150, 30, 150], "quadratic")
    # print(image)

    BLOCK_SIZE = 15
    REPEAT = 1500 / BLOCK_SIZE

    purple = create_color_gradient(BLOCK_SIZE, BLOCK_SIZE, [50, 10, 50], repeat=REPEAT)
    blue = create_color_gradient(BLOCK_SIZE, BLOCK_SIZE, [10, 20, 40], repeat=REPEAT)
    green = create_color_gradient(BLOCK_SIZE, BLOCK_SIZE, [10, 30, 10], repeat=REPEAT)
    red = create_color_gradient(BLOCK_SIZE, BLOCK_SIZE, [45, 0, 10], repeat=REPEAT)
    orange = create_color_gradient(BLOCK_SIZE, BLOCK_SIZE, [45, 15, 0], repeat=REPEAT)

    paste_image_center(image, purple, 50, 50)
    paste_image_center(image, green, 1150, 50)
    paste_image_center(image, blue, 250, 950)
    paste_image_center(image, red, 1150, 1150)
    paste_image_center(image, orange, 550, 1850)

    return image

def main():
    import matplotlib
    matplotlib.use('TkAgg')
    image = get_background_image()
    plt.imshow(image)
    plt.imsave("desktop.png", image)
    plt.show()

if __name__ == "__main__":
    main()
