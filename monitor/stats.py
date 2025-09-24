from typing import List

from emergency.emergency import Emergency
import matplotlib.pyplot as plt

class QueueWaitingTime:
    def __init__(self, emergencies: List[Emergency]):
        self.emergencies: List[Emergency] = emergencies

    def wait_time_of_arrival(self):
        data_points = []
        for i, emergency in enumerate(self.emergencies, start=1):
            wait = emergency.data['reg_process_start'] - emergency.data['reg_process_queue_entrance']
            data_points.append((emergency.data['reg_process_queue_entrance'], wait))
        return data_points

    def cumulative_waiting_time(self):
        data_points = []
        for i, emergency in enumerate(self.emergencies, start=1):
            wait = emergency.data['reg_process_start'] - emergency.data['reg_process_queue_entrance']
            data_points.append((i, wait))
        return data_points

    def plot_waiting_time_of_arrival(self,save=None):
        plt.clf()
        data = self.wait_time_of_arrival()
        x, y = zip(*data)
        plt.scatter(x, y,s=0.2)
        plt.xlabel("Arrival Time")
        plt.ylabel("Waiting Time")
        plt.grid(True, alpha=0.3)
        plt.show()




    def plot_cum_waiting_time(self):
        data = self.cumulative_waiting_time()
        x, y = zip(*data)
        plt.scatter(x, y,s=3)
        plt.xlabel("Number of emergencies")
        plt.ylabel("Waiting Time")
        plt.grid(True, alpha=0.3)
        plt.show()

    def average_waiting_time(self):
        pass
