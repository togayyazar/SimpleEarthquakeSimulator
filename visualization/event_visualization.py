from typing import List

import matplotlib.pyplot as plt

from emergency.emergency import Emergency


def plot_event_arrivals(emergencies: List[Emergency],save=None):
    data_points = []
    for i, emergency in enumerate(emergencies, start=1):
        data_points.append((emergency.data['reg_process_queue_entrance'], i))
    x, y = zip(*data_points)
    plt.scatter(x, y, s=0.1)  # default marker = circle
    plt.xlabel("Arrival Time")
    plt.ylabel("Cumulative Number of Emergencies")
    plt.grid(True, alpha=0.3)
    plt.show()
    if save:
        plt.savefig(save, dpi=600)
