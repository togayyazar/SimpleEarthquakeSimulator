import abc
from collections.abc import Callable

import simpy


class Resource:
    def __init__(self, env: simpy.Environment = None, res_id: str = None, input_queue=None, output_queue=None,
                 time_out: Callable = 1):
        self.res_id = res_id
        self.input_queue = input_queue
        self.output_queue = output_queue
        self.time_out = time_out
        self.env = env

    def before_processing(self, item=None, *args, **kwargs):
        pass

    def after_processing(self, item=None, *args, **kwargs):
        pass

    def process(self):
        while True:
            item = yield self.input_queue.get()
            self.before_processing(item=item)
            yield self.env.timeout(self.time_out())
            self.after_processing(item=item)
            if self.output_queue:
                self.output_queue.put(item)

    def __repr__(self):
        return f'Resource(res_id={self.res_id})'

    def __str__(self):
        return f'Resource(res_id={self.res_id})'


class RegisteringOperator(Resource):
    def __init__(self, env: simpy.Environment = None, res_id: str = None, input_queue=None, output_queue=None,
                 time_out: Callable = 1):
        super().__init__(env, res_id, input_queue, output_queue, time_out)

    def before_processing(self, item=None, *args, **kwargs):
        print(f'Time: {self.env.now} | RegisteringOperator {self.res_id} is starting registration for {item}')
        item.data['reg_process_start'] = self.env.now

    def after_processing(self, item=None, *args, **kwargs):
        print(f'Time: {self.env.now} | RegisteringOperator {self.res_id} has completed registration for {item}')
        item.data['reg_process_end'] = self.env.now


class AssessmentOperator(Resource):
    def __init__(self, env: simpy.Environment = None, res_id: str = None, input_queue=None, output_queue=None,
                 time_out: Callable = 1):
        super().__init__(env, res_id, input_queue, output_queue, time_out)

    def before_processing(self, item=None, *args, **kwargs):
        print(f'Time: {self.env.now} | AssessmentOperator {self.res_id} is starting assessment for {item}')

    def after_processing(self, item=None, *args, **kwargs):
        print(f'Time: {self.env.now} | AssessmentOperator {self.res_id} has completed assessment for {item}')


class PlanningOperator(Resource):
    def __init__(self, env: simpy.Environment = None, res_id: str = None, input_queue=None, output_queue=None,
                 time_out: Callable = 1):
        super().__init__(env, res_id, input_queue, output_queue, time_out)

    def before_processing(self, item=None, *args, **kwargs):
        print(f'Time: {self.env.now} | PlanningOperator {self.res_id} is starting planning for {item}')

    def after_processing(self, item=None, *args, **kwargs):
        print(f'Time: {self.env.now} | PlanningOperator {self.res_id} has completed planning for {item}')
