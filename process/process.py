from typing import Callable, List

import simpy
from resources.resource import Resource, RegisteringOperator, AssessmentOperator, PlanningOperator


class Process:
    def __init__(self, env: simpy.Environment = None, name=None,
                 output_queue: simpy.Store = None, resources: List[Resource] = None):
        self.name = name
        self.env = env
        self.input_queue = None
        self.output_queue = output_queue
        self.resources = resources

    def _process(self):
        for res in self.resources:
            res.input_queue = self.input_queue
            res.output_queue = self.output_queue
            res.env = self.env

        for res in self.resources:
            self.env.process(res.process())

    def __repr__(self):
        return f'Process(name={self.name}, resources={[res.res_id for res in self.resources]})'

    def __str__(self):
        return f'Process(name={self.name}, resources={[res.res_id for res in self.resources]})'


class RegistrationProcess(Process):
    def __init__(self, env: simpy.Environment = None, name=None,
                 output_queue: simpy.Store = None, n_resources: List[Resource] = None,
                 resource_time_out: Callable = None):
        super().__init__(env, name, output_queue)
        for _ in range(n_resources):
            res = RegisteringOperator(res_id=f"register_res_{_ + 1}", time_out=resource_time_out)
            if self.resources is None:
                self.resources = []
            self.resources.append(res)

class AssessmentProcess(Process):
    def __init__(self, env: simpy.Environment = None, name=None,
                 output_queue: simpy.Store = None, n_resources: List[Resource] = None,
                 resource_time_out: Callable = None):
        super().__init__(env, name, output_queue)
        for _ in range(n_resources):
            res = AssessmentOperator(res_id=f"assessment_res_{_ + 1}", time_out=resource_time_out)
            if self.resources is None:
                self.resources = []
            self.resources.append(res)

class PlanningProcess(Process):
    def __init__(self, env: simpy.Environment = None, name=None,
                 output_queue: simpy.Store = None, n_resources: List[Resource] = None,
                 resource_time_out: Callable = None):
        super().__init__(env, name, output_queue)
        for _ in range(n_resources):
            res = PlanningOperator(res_id=f"planning_res_{_ + 1}", time_out=resource_time_out)
            if self.resources is None:
                self.resources = []
            self.resources.append(res)
