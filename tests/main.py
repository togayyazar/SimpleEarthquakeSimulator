from event.generator.eventgenerator import EarthquakeGenerator
from model.structure import DamageLevel
from simulator.simulator import Simulator
from process.process import RegistrationProcess, AssessmentProcess
from visualization.event_visualization import plot_event_arrivals
from visualization.city_visualization import plot_region_boundaries, plot_region_boundaries_with_mask, \
    histogram_res_factor_structures
from monitor.stats import QueueWaitingTime
import random
import numpy as np
import pickle as pkl

np.random.seed(41)
random.seed(41)

processes = [
    RegistrationProcess(name="RegistrationProcess", n_resources=50, resource_time_out=lambda: 8),
    AssessmentProcess(name="AssessmentProcess", n_resources=20, resource_time_out=lambda: 12),
]

sim = Simulator(event_generator='event_conf/earthquake.json',
                city_generator='city_conf/random_city.json',
                processes=processes)
sim.build()

sim.run()

partitions = sim.city.get_partition_array()
locations = sim.city.get_filled_locations_mask()
resilience_factors = sim.city.get_resilience_factor_array()

plot_region_boundaries(partitions, show_ticks=False, boundary_lw=1.0)
plot_region_boundaries_with_mask(resilience_factors, locations, show_ticks=False, boundary_lw=1.5, marker_size=1)

event_generator: EarthquakeGenerator = sim.event_generator
plot_event_arrivals(event_generator.history)
kpi_1 = QueueWaitingTime(event_generator.history)
kpi_1.plot_waiting_time_of_arrival()

print(len(sim.event_generator.history))

#with open('../history/below_0-4.history', 'wb') as f:
#    pkl.dump(event_generator.history, f)

city = sim.city
structure_counts = histogram_res_factor_structures(city)
print(structure_counts)
damaged_structures = [(city[e.location].resilience_factor, e.severity) for e in event_generator.history]
from collections import Counter

counts = dict()
counts[DamageLevel.SEVERE] = Counter()
counts[DamageLevel.COMPLETE] = Counter()
counts[DamageLevel.MODERATE] = Counter()
counts[DamageLevel.MINOR] = Counter()
counts[DamageLevel.NONE] = Counter()

for d in damaged_structures:
    counts[d[1]][d[0]] += 1

import pprint
pprint.pp(counts)