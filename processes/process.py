import simpy


class Process:
    def __init__(self, env: simpy.Environment, name, time_out=None):
        self.name = name
        self.env = env
        self.time_out = time_out

    def run(self):
        pass


class RegistrationProcess(Process):
    def __init__(self, env: simpy.Environment, name="RegistrationProcess", time_out=None):
        super().__init__(env, name)
        self.env = env
        self.time_out

    def run(self):
        print(f"{self.name} started at {self.env.now}")
        yield self.env.timeout(2)  # Simulate registration time
        print(f"{self.name} completed at {self.env.now}")
