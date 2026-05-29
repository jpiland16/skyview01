from main import make_drawing
from geometry import Quaternion, Vector
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation
import math

def main():
    
    rotation = Quaternion.fromAxisAngle(1/math.sqrt(3), 1/math.sqrt(3), 1/math.sqrt(3), 0.02)

    q = Quaternion.identity()
    # q = Quaternion(0.0633805315395226, 0.0633805315395226, 0.0633805315395226, 0.9939560979566967)

    # for i in range(195):
    #     q = q.multiply(rotation)

    fig = plt.figure()

    def update(counter: int):
        nonlocal q

        test_image = "test.png"

        make_drawing(q, test_image)
        print("frame", counter, "done\r", end="")

        plt.clf()
        plt.imshow(plt.imread(test_image))

        counter = counter + 1
        q = q.multiply(rotation)

    def do_test():
        import time
        counter = 1
        while True:
            time.sleep(0.2)
            update(counter)
            counter += 1

    # update(0)
    do_test()
    # ani = FuncAnimation(fig, update, frames=50, blit=False, repeat=False, cache_frame_data=False)
    # plt.show()

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print()

